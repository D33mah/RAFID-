"""RAFID local integration adapter. Original acquisition/ML functions stay intact."""

from __future__ import annotations

import json
import math
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

import numpy as np
import pandas as pd
from sklearn.model_selection import LeaveOneOut

import rafid_engine as engine


BASE = Path(__file__).resolve().parent

CLASSES = engine.CLASSES_DEFAULT

MODEL = "SVC_RBF_cal"
FEATURE_MODE = "onset_time_hybrid"

RATE = 20000
PAIRS = 512
SPAN_CM = 27.0

ZONE_MARKERS = {
    "near_B_left": 0.15,
    "center": 0.5,
    "near_A_right": 0.85,
}

CONFIG = {
    "burst_win": 96,
    "decay_tau": 48.0,
    "decay_floor": 0.2,
}

FEATURE_NAMES = [
    "xcorr_lag",
    "xcorr_peak_corr_dc",
    "lag_peak_ab",
    "lag_onset_ab",
    "cent_diff_ab",
    "calibrated_early_log_energy_ratio",
]


def utcnow():
    return datetime.now(timezone.utc).isoformat(
        timespec="milliseconds"
    )


def finite(value):
    val = float(value)

    if not math.isfinite(val):
        raise ValueError("Non-finite numeric value")

    return val


def to_json(data):
    return json.dumps(
        data,
        ensure_ascii=False,
        allow_nan=False,
    )


# =========================================
# Binary Frame Decoder
# =========================================

class FrameDecoder:
    """Stream decoder with strict contract checks before using the original CRC parser."""

    def __init__(self):
        self.buffer = bytearray()
        self.crc_errors = 0
        self.invalid_headers = 0

    def feed(self, chunk):

        self.buffer.extend(chunk)
        frames = []

        while True:

            idx = self.buffer.find(b"PIPE")

            if idx < 0:

                if len(self.buffer) > 3:
                    del self.buffer[:-3]

                break

            if idx:
                del self.buffer[:idx]

            if len(self.buffer) < engine.HDR_STRUCT.size:
                break

            fields = engine.HDR_STRUCT.unpack_from(
                self.buffer
            )

            if fields[3] != PAIRS or fields[4] != RATE:

                self.invalid_headers += 1
                del self.buffer[:4]

                continue

            if len(self.buffer) < (
                engine.HDR_STRUCT.size
                + PAIRS * engine.PAIR_STRUCT.size
            ):
                break

            frame = engine.read_pipe_frame(
                self.buffer
            )

            if frame == "CRC_ERR":

                self.crc_errors += 1

            elif frame is not None:

                frames.append(frame)

            else:

                break

        return frames


# =========================================
# RAFID Signal Processing and AI Integration
# =========================================

class RafidProcessor:

    def __init__(
        self,
        data_path=BASE / "data/data.xlsx",
        results_path=BASE / "data/results.xlsx",
    ):

        # Load laboratory dataset

        self.summary = pd.read_excel(
            data_path,
            sheet_name="bursts_summary",
        )

        self.raw = pd.read_excel(
            data_path,
            sheet_name="raw_samples",
        )

        # Dataset validation

        if set(self.summary.location) != set(CLASSES):
            raise ValueError("Unexpected dataset classes")

        if not self.summary.sensor_span_cm.eq(SPAN_CM).all():
            raise ValueError(
                "Dataset span differs from prototype"
            )

        if not self.summary.rate_hz.eq(RATE).all():
            raise ValueError(
                "Dataset sample rate differs from supported rate"
            )

        if not self.summary.unique_burst_id.is_unique:
            raise ValueError("Duplicate burst IDs")

        self.raw_groups = {
            uid: group.sort_values("sample_idx")
            for uid, group in self.raw.groupby(
                "unique_burst_id"
            )
        }

        self.signals = []

        for row in self.summary.itertuples():

            group = self.raw_groups[
                row.unique_burst_id
            ]

            if (
                len(group) != PAIRS
                or group.sample_idx.tolist()
                != list(range(PAIRS))
            ):
                raise ValueError(
                    f"Missing or duplicate samples: "
                    f"{row.unique_burst_id}"
                )

            a = group.ch_a.to_numpy(dtype=int)
            b = group.ch_b.to_numpy(dtype=int)

            if not engine.validate_burst(a, b)[0]:

                raise ValueError(
                    f"Invalid recorded burst "
                    f"{row.unique_burst_id}"
                )

            self.signals.append((a, b))

        # Feature extraction

        self.features = engine.extract_features(
            self.raw,
            self.summary,
            **CONFIG,
            rate_hz=RATE,
        )

        # Sensor calibration

        self.gain = engine.compute_gain_b_to_a(
            self.features
        )

        self.biases = engine.compute_center_bias(
            self.features,
            self.gain["g_b_to_a"],
        )

        # Train selected AI model

        self.model = engine.get_models()[MODEL]

        self.model.fit(
            engine.build_feature_matrix(
                self.features,
                self.gain["g_b_to_a"],
                FEATURE_MODE,
                self.biases,
            ),
            self.features.location.to_numpy(),
        )

        # =========================================
        # Leave-One-Out Cross-Validation
        # =========================================

        self.replay_preds = {}

        for tr, te in LeaveOneOut().split(
            self.features
        ):

            train = self.features.iloc[tr]
            test = self.features.iloc[te]

            gain = engine.compute_gain_b_to_a(
                train
            )

            biases = engine.compute_center_bias(
                train,
                gain["g_b_to_a"],
            )

            model = engine.get_models()[MODEL]

            model.fit(
                engine.build_feature_matrix(
                    train,
                    gain["g_b_to_a"],
                    FEATURE_MODE,
                    biases,
                ),
                train.location.to_numpy(),
            )

            vector = engine.build_feature_matrix(
                test,
                gain["g_b_to_a"],
                FEATURE_MODE,
                biases,
            )

            probs = dict(
                zip(
                    model.classes_,
                    map(
                        float,
                        model.predict_proba(vector)[0],
                    ),
                )
            )

            self.replay_preds[int(te[0])] = (
                probs,
                gain,
                vector[0].tolist(),
            )

        # =========================================
        # Model Evaluation Report
        # =========================================

        benchmark = pd.read_excel(
            results_path,
            sheet_name="model_benchmark",
        )

        matched = benchmark[
            (benchmark.feature_mode == FEATURE_MODE)
            & (benchmark.model == MODEL)
        ]

        if matched.empty:

            raise ValueError(
                f"No benchmark row found for "
                f"({FEATURE_MODE}, {MODEL})"
            )

        selected = matched.iloc[0]

        results = pd.read_excel(
            results_path,
            sheet_name="bursts_summary",
        )

        truth = dict(
            zip(
                results.unique_burst_id,
                results.oof_pred,
            )
        )

        self.report = {

            "source": "recorded_lab_report",

            "scope":
                "controlled_three_zone_vibration_classification",

            "model": MODEL,

            "feature_mode": FEATURE_MODE,

            "accepted_events": int(
                len(self.summary)
            ),

            "class_counts": {
                c: int(
                    (self.summary.location == c).sum()
                )
                for c in CLASSES
            },

            "sample_pairs": int(len(self.raw)),

            "sensor_span_cm": SPAN_CM,

            "nominal_sample_rate_hz": RATE,

            "loocv_accuracy": finite(
                selected.loocv_acc
            ),

            "macro_f1": finite(
                selected.loocv_macro_f1
            ),

            "rskf_mean_accuracy": finite(
                selected.rskf_mean_acc
            ),

            "rskf_std_accuracy": finite(
                selected.rskf_std_acc
            ),

            "benchmark_combinations": len(
                benchmark
            ),

            "gain_b_to_a": finite(
                self.gain["g_b_to_a"]
            ),

            "gain_db": finite(
                self.gain["gain_db"]
            ),

            "recomputed_oof_matches_report": sum(
                max(
                    self.replay_preds[i][0],
                    key=self.replay_preds[i][0].get,
                )
                == truth.get(uid)
                for i, uid in enumerate(
                    self.summary.unique_burst_id
                )
            ),

            "independent_test_validated": False,

            "field_leak_detection_validated": False,
        }

    # =========================================
    # Sensor Event Processing
    # =========================================

    def event(
        self,
        a,
        b,
        *,
        source,
        event_id,
        n_pairs=PAIRS,
        sample_rate_hz=RATE,
        flags=None,
        device_trigger_us=None,
        dma_read_errors=None,
        ground_truth=None,
        recorded_id=None,
        replay_index=None,
    ):

        if (
            n_pairs != PAIRS
            or sample_rate_hz != RATE
            or len(a) != PAIRS
            or len(b) != PAIRS
        ):
            raise ValueError(
                "Unexpected sample count/rate: "
                "retrain or update firmware contract"
            )

        a = np.asarray(a)
        b = np.asarray(b)

        # ADC range and quality validation

        if not (
            np.isfinite(a).all()
            and np.isfinite(b).all()
            and ((a >= 0) & (a <= 4095)).all()
            and ((b >= 0) & (b <= 4095)).all()
        ):

            raise ValueError(
                "ADC values outside 12-bit range"
            )

        valid, reason = engine.validate_burst(
            a, b
        )

        f = engine.extract_single_features(
            a,
            b,
            **CONFIG,
            rate_hz=sample_rate_hz,
        )

        probabilities = None
        features = None
        predicted = None
        gain = self.gain

        if flags is not None and not flags & 1:

            valid = False
            reason = "dc_not_ready"

        # Model inference

        if valid:

            if replay_index is not None:

                probabilities, gain, values = (
                    self.replay_preds[replay_index]
                )

                basis = "recomputed_leave_one_out"

            else:

                vector = engine.build_feature_matrix(
                    pd.DataFrame([f]),
                    self.gain["g_b_to_a"],
                    FEATURE_MODE,
                    self.biases,
                )

                values = vector[0].tolist()

                probabilities = dict(
                    zip(
                        self.model.classes_,
                        map(
                            float,
                            self.model.predict_proba(
                                vector
                            )[0],
                        ),
                    )
                )

                basis = (
                    "live_inference_full_lab_training"
                )

            features = dict(
                zip(
                    FEATURE_NAMES,
                    map(finite, values),
                )
            )

            predicted = max(
                probabilities,
                key=probabilities.get,
            )

        else:

            basis = None

        score = (
            probabilities[predicted]
            if predicted is not None
            else None
        )

        # Class score is not a leak probability

        low_score = (
            score is not None
            and score < 0.60
        )

        selected_zone = (
            predicted
            if valid and not low_score
            else None
        )

        timing_in_features = FEATURE_MODE in {
            "onset_time_hybrid",
            "time_only_diag",
        }

        # =========================================
        # RAFID JSON Payload
        # =========================================

        return {

            "schema_version": "1.0",

            "message_type": "sensor_event",

            "event_id": event_id,

            "source": source,

            "processed_at_utc": utcnow(),

            "recorded_event_id": recorded_id,

            "original_recorded_at_utc": None,

            "event_type": (
                "vibration_event"
                if valid and selected_zone
                else "unclassified_vibration"
            ),

            "leak_confirmed": False,

            # Signal quality

            "quality": {

                "accepted": bool(valid),

                "reason": reason,

                "dc_ready": (
                    None
                    if flags is None
                    else bool(flags & 1)
                ),

                "dma_read_errors_reported":
                    dma_read_errors,

                "crc16_verified": (
                    True
                    if source == "live"
                    else None
                ),
            },

            # Acquisition metadata

            "acquisition": {

                "sensor_span_cm": SPAN_CM,

                "sample_rate_hz": sample_rate_hz,

                "n_pairs": n_pairs,

                "sample_interval_us":
                    1e6 / sample_rate_hz,

                "window_duration_ms":
                    1000 * n_pairs / sample_rate_hz,

                "device_trigger_us":
                    device_trigger_us,

                "device_trigger_clock": (
                    "esp32_micros_at_software_trigger"
                    if device_trigger_us is not None
                    else None
                ),

                "channels": [
                    {
                        "id": "A",
                        "gpio": 32,
                        "side": "right",
                    },
                    {
                        "id": "B",
                        "gpio": 35,
                        "side": "left",
                    },
                ],
            },

            # Sensor measurements

            "sensors": {

                k: {

                    "adc_peak_counts":
                        int(np.max(x)),

                    "adc_min_counts":
                        int(np.min(x)),

                    "rms_dc_counts":
                        finite(
                            np.sqrt(np.mean(dc ** 2))
                        ),

                    "clip_count":
                        int(np.sum(x >= 4095)),

                }

                for k, x, dc in [
                    ("A", a, f["a_dc"]),
                    ("B", b, f["b_dc"]),
                ]
            },

            # Waveform data

            "signals": {

                "unit": "ADC_counts",

                "time_unit": "ms",

                "time_ms": (
                    1000
                    * np.arange(n_pairs)
                    / sample_rate_hz
                ).tolist(),

                "raw_a": a.astype(int).tolist(),

                "raw_b": b.astype(int).tolist(),

                "dc_removed_a":
                    f["a_dc"].tolist(),

                "dc_removed_b":
                    f["b_dc"].tolist(),
            },

            # Signal analysis

            "analysis": {

                "energy_a_counts_squared":
                    finite(f["energy_a_dc"]),

                "energy_b_counts_squared":
                    finite(f["energy_b_dc"]),

                "weighted_energy_a_counts_squared":
                    finite(f["energy_a_decay"]),

                "weighted_energy_b_counts_squared":
                    finite(f["energy_b_decay"]),

                "xcorr_lag_samples_ab":
                    int(f["xcorr_lag"]),

                "xcorr_peak":
                    finite(f["xcorr_peak_corr_dc"]),

                "xcorr_lag_us_ab":
                    finite(f["xcorr_tdoa_dc_us"]),

                "timing_used_for_prediction":
                    timing_in_features,

                "fft_available": False,

                "wave_velocity_mps": None,

                "pressure_kpa": None,

                "timing_note": (
                    "np.correlate(A,B) lag; "
                    "interleaved channel skew not "
                    "compensated; diagnostic only"
                ),
            },

            # Artificial intelligence results

            "prediction": {

                "model": MODEL,

                "feature_mode": FEATURE_MODE,

                "basis": basis,

                "candidate_zone": predicted,

                "zone": selected_zone,

                "zone_probabilities": probabilities,

                "max_class_score": score,

                "score_review_threshold": 0.60,

                "review_required":
                    bool(not valid or low_score),

                "calibrated_features": features,

                "gain_b_to_a":
                    finite(gain["g_b_to_a"]),

                "ground_truth_zone": ground_truth,

                "position_fraction_for_display":
                    ZONE_MARKERS.get(selected_zone),

                "distance_from_b_cm": None,

                "distance_error_cm": None,
            },

            # Alerts and events

            "alert": {

                "status": (
                    "review_required"
                    if valid
                    else "signal_rejected"
                ),

                "severity": (
                    "warning"
                    if valid
                    else "info"
                ),

                "title": (
                    "Vibration event — review recommended"
                    if valid
                    else "Signal quality rejection"
                ),

                "action": (
                    "Inspect the vibration source; "
                    "leak not confirmed."
                    if valid
                    else "Check sensor signal quality."
                ),
            },

            # Prototype limitations

            "limitations": [
                "Zone classification only",
                "Class score is not leak probability",
                "No verified water leak detection",
                "No calibrated physical distance",
            ],
        }

    # =========================================
    # Recorded Laboratory Replay
    # =========================================

    def recorded_event(self, index):

        row = self.summary.iloc[index]

        a, b = self.signals[index]

        return self.event(

            a,
            b,

            source="recorded_replay",

            event_id=str(uuid4()),

            ground_truth=row.location,

            recorded_id=row.unique_burst_id,

            replay_index=index,

            dma_read_errors=int(row.drops),
        )

    # =========================================
    # Live ESP32 Integration
    # =========================================

    def live_event(self, frame):

        (
            _,
            _,
            flags,
            pairs,
            rate,
            trigger,
            drops,
            a,
            b,
        ) = frame

        # Firmware location command is a
        # collection label, not an inference input.

        return self.event(

            a,
            b,

            source="live",

            event_id=str(uuid4()),

            n_pairs=pairs,

            sample_rate_hz=rate,

            flags=flags,

            device_trigger_us=trigger,

            dma_read_errors=drops,
        )