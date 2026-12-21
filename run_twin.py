from collections import deque
from dataclasses import dataclass
import json
from pathlib import Path
import re
import time
import numpy as np

try:
    import serial
except ImportError:
    serial = None


STATS_RE = re.compile(
    r"STATS,energyA=(\d+),energyB=(\d+),ratio=([0-9.eE+-]+),dt_first_us=(-?\d+),max_gap_us=(\d+)"
)


@dataclass
class TwinConfig:
    serial_port: str = "COM3"
    baudrate: int = 921600
    window_size: int = 3
    expected_samples: int = 256
    max_gap_us_limit: float = 2000.0   # 2 ms
    min_peak_each: float = 120.0       # نفس TRIGGER_THRESH في كود ESP32
    min_peak_corr: float = 0.50
    near_a_log_th: float = 1.00
    mid_far_log_th: float = -1.50
    center_ratio_ref: float = 1.00701
    allow_exact_14_20_cm: bool = False
    disable_reset_on_open: bool = True


class PipeDigitalTwin:
    def __init__(self, cfg: TwinConfig = TwinConfig()):
        self.cfg = cfg
        self.clean_window = deque(maxlen=cfg.window_size)
        self.pulse_seq = 0
        self.total_received = 0
        self.total_accepted = 0
        self.total_rejected = 0
        self.last_zone = "WAITING_FOR_TAP"
        self.last_median = None
        self.last_corr = None
        self.last_conf = None
        self.last_exact_cm = None
        self.last_burst = None

    def write_state(self, state_path: Path, status: str, reason: str):
        snap = {
            "mode": "SERIAL",
            "pulse_seq": self.pulse_seq,
            "timestamp": time.strftime("%H:%M:%S"),
            "status": status,
            "reason": reason,
            "stream_pos": self.cfg.serial_port,
            "total_received": self.total_received,
            "total_accepted": self.total_accepted,
            "total_rejected": self.total_rejected,
            "last_burst": self.last_burst,
            "clean_count": len(self.clean_window),
            "required_count": self.cfg.window_size,
            "zone": self.last_zone,
            "median_log_norm_ratio": self.last_median,
            "mean_corr": self.last_corr,
            "confidence": self.last_conf,
            "exact_distance_cm": self.last_exact_cm,
        }
        state_path.write_text(json.dumps(snap, ensure_ascii=False, indent=2), encoding="utf-8")

    @staticmethod
    def calc_peak_corr(samples: list[tuple[int, int]]) -> float:
        if len(samples) < 8:
            return 0.0
        a = np.array([x[0] for x in samples], dtype=float)
        b = np.array([x[1] for x in samples], dtype=float)
        a -= a.mean()
        b -= b.mean()
        denom = np.linalg.norm(a) * np.linalg.norm(b)
        if denom <= 1e-9:
            return 0.0
        xc = np.correlate(a, b, mode="full") / denom
        return float(np.max(np.abs(xc)))

    def ingest_burst(self, stats: dict, samples: list[tuple[int, int]], state_path: Path):
        self.pulse_seq += 1
        self.total_received += 1
        now_str = time.strftime("%H:%M:%S")
        burst_id = f"TAP_{self.total_received}"

        n_samp = len(samples)
        peak_a = max((x[0] for x in samples), default=0)
        peak_b = max((x[1] for x in samples), default=0)
        corr = self.calc_peak_corr(samples)
        gap_us = float(stats["max_gap_us"])
        ratio = float(stats["ratio"])

        reasons = []
        if n_samp != self.cfg.expected_samples:
            reasons.append(f"n={n_samp}")
        if gap_us >= self.cfg.max_gap_us_limit:
            reasons.append(f"gap={gap_us:.0f}us")
        if peak_a < self.cfg.min_peak_each and peak_b < self.cfg.min_peak_each:
            reasons.append(f"low_peak({peak_a},{peak_b})")
        if corr < self.cfg.min_peak_corr:
            reasons.append(f"corr={corr:.2f}")
        if ratio <= 0.0 or self.cfg.center_ratio_ref <= 0.0:
            reasons.append("bad_ratio")

        accepted = len(reasons) == 0
        reason = "ok" if accepted else ",".join(reasons)

        if not accepted:
            self.total_rejected += 1
            status = "REJECTED_BURST"
        else:
            self.total_accepted += 1
            norm_ratio = ratio / self.cfg.center_ratio_ref
            log_norm = float(np.log(norm_ratio))
            self.clean_window.append((log_norm, corr))
            status = "ACCEPTED_BURST"

        self.last_burst = {
            "id": burst_id,
            "accepted": accepted,
            "corr": round(corr, 3),
            "time": now_str,
        }

        n = len(self.clean_window)
        if n < self.cfg.window_size:
            self.last_zone = "COLLECTING_READINGS"
            self.last_median = None
            self.last_corr = None
            self.last_conf = round(n / self.cfg.window_size, 2)
            self.last_exact_cm = None
        else:
            vals = np.array([x[0] for x in self.clean_window], dtype=float)
            corrs = np.array([x[1] for x in self.clean_window], dtype=float)
            med_log = float(np.median(vals))
            spread = float(np.max(vals) - np.min(vals))
            mean_corr = float(np.mean(corrs))
            conf = float(np.clip(0.6 * mean_corr + 0.4 * np.exp(-spread), 0.0, 1.0))

            if med_log >= self.cfg.near_a_log_th:
                self.last_zone = "5cm_near_A"
                self.last_exact_cm = 5.0 if self.cfg.allow_exact_14_20_cm else None
            elif med_log >= self.cfg.mid_far_log_th:
                self.last_zone = "14cm_20cm_mid_far"
                self.last_exact_cm = None
            else:
                self.last_zone = "far_or_reversed_zone"
                self.last_exact_cm = None

            self.last_median = round(med_log, 4)
            self.last_corr = round(mean_corr, 3)
            self.last_conf = round(conf, 2)

        self.write_state(state_path, status=status, reason=reason)
        print(
            f"[{now_str}] #{self.pulse_seq} {'OK ' if accepted else 'REJ'} "
            f"{burst_id} ({reason}) -> {self.last_zone} ({n}/{self.cfg.window_size})"
        )


def open_serial_clean(cfg: TwinConfig):
    ser = serial.Serial()
    ser.port = cfg.serial_port
    ser.baudrate = cfg.baudrate
    ser.timeout = 1
    if cfg.disable_reset_on_open:
        ser.dtr = False
        ser.rts = False
    ser.open()
    time.sleep(0.2)
    ser.reset_input_buffer()
    return ser


def main():
    base = Path(__file__).resolve().parent
    state_path = base / "twin_state.json"
    cfg = TwinConfig(serial_port="COM3", baudrate=921600)
    twin = PipeDigitalTwin(cfg)

    if serial is None:
        raise RuntimeError("ثبّتي pyserial أولاً: pip install pyserial")

    while True:
        try:
            print(f"Opening {cfg.serial_port} @ {cfg.baudrate}...")
            with open_serial_clean(cfg) as ser:
                twin.write_state(state_path, "SERIAL_CONNECTED", f"متصل بـ {cfg.serial_port} @ {cfg.baudrate}")
                current_stats = None
                samples: list[tuple[int, int]] = []

                while True:
                    raw = ser.readline()
                    if not raw:
                        continue
                    line = raw.decode("utf-8", errors="ignore").strip()
                    if not line:
                        continue

                    m = STATS_RE.search(line)
                    if m:
                        current_stats = {
                            "energyA": int(m.group(1)),
                            "energyB": int(m.group(2)),
                            "ratio": float(m.group(3)),
                            "dt_first_us": int(m.group(4)),
                            "max_gap_us": int(m.group(5)),
                        }
                        samples = []
                        continue

                    if line == "END_BURST":
                        if current_stats is not None:
                            twin.ingest_burst(current_stats, samples, state_path)
                        current_stats = None
                        samples = []
                        continue

                    if current_stats is not None:
                        parts = line.split(",")
                        if len(parts) == 3:
                            try:
                                a = int(parts[1])
                                b = int(parts[2])
                                samples.append((a, b))
                            except ValueError:
                                pass
        except PermissionError:
            msg = f"{cfg.serial_port} مشغول ببرنامج آخر (أغلقي Serial Monitor)"
            print("Serial busy:", msg)
            twin.write_state(state_path, "SERIAL_BUSY", msg)
            time.sleep(2.5)
        except Exception as e:
            print(f"Serial error on {cfg.serial_port}: {e}")
            twin.write_state(state_path, "SERIAL_DISCONNECTED", str(e))
            time.sleep(2.0)


if __name__ == "__main__":
    main()