
"""Local REST + WebSocket server for RAFID. No cloud service required."""
from __future__ import annotations
import asyncio
from collections import deque
from contextlib import asynccontextmanager
import threading
import time
from pathlib import Path
from copy import deepcopy

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from typing import Literal

from integration import RafidProcessor, FrameDecoder, utcnow, BASE, to_json


class ModeRequest(BaseModel):
    mode: Literal["recorded_replay", "live"]
    port: str = Field(default="COM3", min_length=1, max_length=100)
    baud: Literal[921600] = 921600


class State:

    def __init__(self):
        self.lock = threading.RLock()
        self.mode = "recorded_replay"
        self.connection = "not_connected"
        self.detail = "Select a recorded event to replay."
        self.latest = None
        self.history = deque(maxlen=200)
        self.revision = 0
        self.stop = threading.Event()
        self.thread = None
        self.generation = 0
        self.crc_errors = 0
        self.invalid_headers = 0
        self.accepted = 0
        self.rejected = 0

    def status(self, generation, connection, detail):
        with self.lock:
            if generation != self.generation:
                return

            self.connection = connection
            self.detail = detail
            self.revision += 1

    def errors(self, generation, decoder):
        with self.lock:
            if generation != self.generation:
                return

            if (
                self.crc_errors,
                self.invalid_headers
            ) != (
                decoder.crc_errors,
                decoder.invalid_headers
            ):
                self.crc_errors = decoder.crc_errors
                self.invalid_headers = decoder.invalid_headers
                self.revision += 1

    def publish(self, generation, event):

        # Validate JSON before sending it to the UI.
        to_json(event)

        with self.lock:
            if (
                generation != self.generation
                or event["source"] != self.mode
            ):
                return False

            self.latest = event

            self.history.appendleft({
                k: event[k]
                for k in [
                    "event_id",
                    "source",
                    "processed_at_utc",
                    "recorded_event_id",
                    "event_type",
                    "quality",
                    "prediction",
                    "alert"
                ]
            })

            if event["quality"]["accepted"]:
                self.accepted += 1
            else:
                self.rejected += 1

            self.revision += 1
            return True

    def snapshot(self):
        with self.lock:

            return deepcopy({

                "schema_version": "1.0",

                "message_type": "state_snapshot",

                "revision": self.revision,

                "mode": self.mode,

                "connection": {
                    "state": self.connection,
                    "detail": self.detail,
                    "crc_errors": self.crc_errors,
                    "invalid_headers": self.invalid_headers
                },

                "session_counts": {
                    "accepted": self.accepted,
                    "rejected": self.rejected
                },

                "latest_event": self.latest,

                "recent_events": list(self.history)[:30],

                "server_time_utc": utcnow()
            })

    def switch(self, mode):

        with self.lock:

            old_thread = self.thread

            self.stop.set()

            self.generation += 1
            generation = self.generation

            self.mode = mode
            self.latest = None
            self.history.clear()

            self.accepted = 0
            self.rejected = 0

            self.crc_errors = 0
            self.invalid_headers = 0
            self.revision += 1

            self.connection = (
                "connecting"
                if mode == "live"
                else "not_connected"
            )

            self.detail = (
                "Opening USB serial port"
                if mode == "live"
                else "Recorded data — no hardware connection."
            )

            self.stop = threading.Event()
            new_stop = self.stop

        if old_thread and old_thread.is_alive():
            old_thread.join(timeout=2.0)

        return generation, new_stop


# Global application state

state = State()
processor = None
mode_lock = threading.Lock()


# ESP32 communication worker

def serial_worker(generation, stop, port, baud):

    decoder = FrameDecoder()

    try:

        import serial

        with serial.Serial(
            port,
            baud,
            timeout=0.1,
            write_timeout=0.5
        ) as ser:

            # Wait for ESP32 boot.

            if stop.wait(2):
                return

            ser.reset_input_buffer()

            ser.write(b"z")
            ser.flush()

            state.status(
                generation,
                "connected",
                f"USB serial {port} — awaiting first valid burst"
            )

            while not stop.is_set():

                chunk = ser.read(
                    min(65536, max(1, ser.in_waiting))
                )

                if not chunk:
                    continue

                for packet in decoder.feed(chunk):

                    if stop.is_set():
                        break

                    try:
                        event = processor.live_event(packet)

                    except (ValueError, ArithmeticError) as error:

                        state.status(
                            generation,
                            "connected",
                            f"Invalid sensor burst: {error}"
                        )

                        continue

                    if state.publish(generation, event):

                        state.status(
                            generation,
                            "connected",
                            f"USB serial {port} — last burst received"
                        )

                state.errors(generation, decoder)

    except Exception as error:

        if not stop.is_set():

            state.status(
                generation,
                "error",
                f"Serial connection failed: {error}"
            )

    finally:

        if stop.is_set():

            state.status(
                generation,
                "not_connected",
                "Serial reader stopped."
            )


# Application startup and shutdown

@asynccontextmanager
async def lifespan(app):

    global processor

    processor = await asyncio.to_thread(RafidProcessor)

    yield

    state.stop.set()

    if state.thread and state.thread.is_alive():

        await asyncio.to_thread(state.thread.join, 2)


# FastAPI configuration

app = FastAPI(
    title="RAFID Local Integration",
    version="1.0.0",
    lifespan=lifespan
)


# Serve frontend files

app.mount(
    "/static",
    StaticFiles(directory=BASE / "static"),
    name="static"
)


# Dashboard route

@app.get("/")
def index():

    return FileResponse(BASE / "static/index.html")


# Health check

@app.get("/api/health")
def health():

    return {
        "status": "ok",
        "model_ready": processor is not None
    }


# AI model report

@app.get("/api/model")
def model():

    return processor.report


# Current platform state

@app.get("/api/state")
def get_state():

    return state.snapshot()


# Recorded dataset

@app.get("/api/recordings")
def recordings():

    return {

        "source": "recorded_replay",

        "total": len(processor.summary),

        "events": [

            {
                "index": i,
                "recorded_event_id": row.unique_burst_id,
                "ground_truth_zone": row.location
            }

            for i, row in enumerate(
                processor.summary.itertuples()
            )
        ]
    }


# Data source selection

@app.post("/api/mode")
def set_mode(request: ModeRequest):

    with mode_lock:

        generation, stop = state.switch(request.mode)

        if request.mode == "live":

            thread = threading.Thread(
                target=serial_worker,
                args=(
                    generation,
                    stop,
                    request.port,
                    request.baud
                ),
                daemon=True
            )

            state.thread = thread
            thread.start()

    return state.snapshot()


# Replay a recorded experiment

@app.post("/api/replay/{index}")
def replay(index: int):

    with state.lock:

        if state.mode != "recorded_replay":

            raise HTTPException(
                409,
                "Switch to recorded_replay first"
            )

        generation = state.generation

    if index < 0 or index >= len(processor.summary):

        raise HTTPException(
            404,
            "Recorded event not found"
        )

    event = processor.recorded_event(index)

    if not state.publish(generation, event):

        raise HTTPException(
            409,
            "Source was changed"
        )

    return event


# Real-time WebSocket communication

@app.websocket("/ws")
async def stream(ws: WebSocket):

    await ws.accept()

    last = -1

    try:

        while True:

            snap = state.snapshot()

            if snap["revision"] != last:

                await ws.send_text(to_json(snap))

                last = snap["revision"]

            try:

                await asyncio.wait_for(
                    ws.receive_text(),
                    timeout=0.10
                )

            except asyncio.TimeoutError:

                pass

    except (WebSocketDisconnect, RuntimeError):

        pass


# Start local server

if __name__ == "__main__":

    import uvicorn

    uvicorn.run(
        app,
        host="127.0.0.1",
        port=8000
    )
