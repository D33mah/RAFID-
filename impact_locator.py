import argparse
import glob
import json
import os
import queue
import struct
import threading
import time
import warnings
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Tuple

warnings.filterwarnings("ignore", category=UserWarning, module="sklearn.utils.parallel")

import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from matplotlib.patches import Circle, Rectangle
import numpy as np
import pandas as pd
from sklearn.calibration import CalibratedClassifierCV
from sklearn.ensemble import ExtraTreesClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix, f1_score
from sklearn.model_selection import LeaveOneOut, RepeatedStratifiedKFold
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

try:
    import serial
except ImportError:
    serial = None


CLASSES_DEFAULT = ["near_B_left", "center", "near_A_right"]
CLASS_POS_PLOT_CM = {
    "near_B_left": 5.0,
    "center": 50.0,
    "near_A_right": 95.0,
}
CLASS_COLOR = {
    "near_B_left": "#e74c3c",
    "center": "#f39c12",
    "near_A_right": "#2ecc71",
}
CLASS_TO_CMD = {
    "near_B_left": b"1",
    "center": b"2",
    "near_A_right": b"3",
}
CMD_TO_CLASS = {
    "1": "near_B_left",
    "2": "center",
    "3": "near_A_right",
}

HDR_STRUCT = struct.Struct("<4sBBHIIIH")
PAIR_STRUCT = struct.Struct("<HH")


def crc16_ccitt(data: bytes) -> int:
    crc = 0xFFFF
    for b in data:
        crc ^= b << 8
        for _ in range(8):
            crc = ((crc << 1) ^ 0x1021) & 0xFFFF if (crc & 0x8000) else ((crc << 1) & 0xFFFF)
    return crc


def read_pipe_frame(buf: bytearray):
    idx = buf.find(b"PIPE")
    if idx == -1:
        if len(buf) > 4:
            del buf[:-4]
        return None
    if idx > 0:
        del buf[:idx]
    if len(buf) < HDR_STRUCT.size:
        return None

    magic, loc_cmd, flags, n_pairs, rate_hz, t0_us, drops, crc_rx = HDR_STRUCT.unpack_from(buf, 0)
    if magic != b"PIPE" or n_pairs == 0 or n_pairs > 4096:
        del buf[:4]
        return "CRC_ERR"

    total_len = HDR_STRUCT.size + n_pairs * PAIR_STRUCT.size
    if len(buf) < total_len:
        return None

    payload = bytes(buf[HDR_STRUCT.size:total_len])
    if crc16_ccitt(payload) != crc_rx:
        del buf[:4]
        return "CRC_ERR"

    del buf[:total_len]
    pairs = np.frombuffer(payload, dtype="<u2").reshape(n_pairs, 2)
    ch_a = pairs[:, 0].astype(int)
    ch_b = pairs[:, 1].astype(int)
    label = CMD_TO_CLASS.get(chr(loc_cmd), "unknown")
    return label, chr(loc_cmd), int(flags), int(n_pairs), int(rate_hz), int(t0_us), int(drops), ch_a, ch_b


def validate_burst(ch_a, ch_b, min_peak=80.0, max_peak=3800.0, min_std=3.0, max_clip_frac=0.25) -> Tuple[bool, str]:
    a = np.asarray(ch_a, dtype=float)
    b = np.asarray(ch_b, dtype=float)
    if a.size == 0 or b.size == 0 or a.size != b.size:
        return False, "empty_or_mismatch"
    if float(np.max(a)) <= min_peak or float(np.max(b)) <= min_peak:
        return False, "low_peak"
    if float(np.max(a)) >= max_peak or float(np.max(b)) >= max_peak:
        return False, "high_peak"
    if float(np.std(a)) < min_std or float(np.std(b)) < min_std:
        return False, "flatline"
    if float(np.mean(a >= 4095)) > max_clip_frac or float(np.mean(b >= 4095)) > max_clip_frac:
        return False, "clipped"
    return True, "ok"


def remove_dc_robust(x: np.ndarray) -> Tuple[np.ndarray, str]:
    arr = np.asarray(x, dtype=float)
    if arr.size == 0:
        return arr, "empty"
    clip_mask = arr >= 4095
    if np.any(clip_mask) and np.mean(clip_mask) > 0.05:
        med = float(np.median(arr[~clip_mask])) if np.any(~clip_mask) else float(np.median(arr))
        return arr - med, "median_clipped"
    return arr - float(np.median(arr)), "median"


def slice_burst_window(a_dc: np.ndarray, b_dc: np.ndarray, burst_win: int) -> Tuple[np.ndarray, np.ndarray]:
    n = min(len(a_dc), len(b_dc))
    if n == 0:
        return a_dc, b_dc
    idx0 = int(np.argmax(np.abs(a_dc[:n]) + np.abs(b_dc[:n])))
    start = max(0, idx0 - 8)
    end = min(n, start + burst_win)
    return a_dc[start:end], b_dc[start:end]


def weighted_energies(a_dc: np.ndarray, b_dc: np.ndarray, tau: float, floor: float) -> Tuple[float, float]:
    n = min(len(a_dc), len(b_dc))
    if n == 0:
        return 0.0, 0.0
    w = np.maximum(floor, np.exp(-np.arange(n, dtype=float) / max(tau, 1.0)))
    return float(np.sum(w * (a_dc[:n] ** 2))), float(np.sum(w * (b_dc[:n] ** 2)))


def extract_single_features(a_raw, b_raw, burst_win, decay_tau, decay_floor, rate_hz=20000.0) -> Dict:
    a_dc, mode_a = remove_dc_robust(a_raw)
    b_dc, mode_b = remove_dc_robust(b_raw)
    abs_a, abs_b = np.abs(a_dc), np.abs(b_dc)

    idx_a = int(np.argmax(abs_a)) if abs_a.size else 0
    idx_b = int(np.argmax(abs_b)) if abs_b.size else 0
    on_a = int(np.argmax(abs_a >= 0.25 * float(np.max(abs_a)))) if abs_a.size else 0
    on_b = int(np.argmax(abs_b >= 0.25 * float(np.max(abs_b)))) if abs_b.size else 0
    on0 = min(on_a, on_b)

    def win_e(x, s, w):
        seg = x[max(0, s):min(len(x), s + w)]
        return float(np.sum(seg ** 2)) + 1e-9

    e16_a, e16_b = win_e(a_dc, on0, 16), win_e(b_dc, on0, 16)
    e32_a, e32_b = win_e(a_dc, on0, 32), win_e(b_dc, on0, 32)
    idx_arr = np.arange(len(a_dc), dtype=float)
    cent_a = float(np.sum(idx_arr * (a_dc ** 2)) / (np.sum(a_dc ** 2) + 1e-9))
    cent_b = float(np.sum(idx_arr * (b_dc ** 2)) / (np.sum(b_dc ** 2) + 1e-9))

    a_win, b_win = slice_burst_window(a_dc, b_dc, burst_win)
    ea = float(np.sum(a_win ** 2)) + 1e-9
    eb = float(np.sum(b_win ** 2)) + 1e-9
    ea_w, eb_w = weighted_energies(a_win, b_win, decay_tau, decay_floor)
    ea_w += 1e-9
    eb_w += 1e-9

    half = max(1, len(a_win) // 2)
    ea_early = float(np.sum(a_win[:half] ** 2)) + 1e-9
    eb_early = float(np.sum(b_win[:half] ** 2)) + 1e-9

    if len(a_win) > 8:
        ac = a_win - np.mean(a_win)
        bc = b_win - np.mean(b_win)
        corr = np.correlate(ac, bc, mode="full") / ((np.linalg.norm(ac) * np.linalg.norm(bc)) + 1e-9)
        max_lag = min(20, len(a_win) // 2)
        mid = len(corr) // 2
        sub = corr[mid - max_lag:mid + max_lag + 1]
        lag = int(np.argmax(np.abs(sub)) - max_lag)
        peak_corr = float(sub[lag + max_lag])
        tdoa_us = float(lag * 1e6 / rate_hz)
    else:
        lag, peak_corr, tdoa_us = 0, 0.0, 0.0

    return {
        "dc_mode": f"{mode_a}/{mode_b}",
        "lag_peak_ab": int(idx_a - idx_b),
        "lag_onset_ab": int(on_a - on_b),
        "log_e16_ab": float(np.log(e16_a / e16_b)),
        "log_e32_ab": float(np.log(e32_a / e32_b)),
        "cent_diff_ab": float(cent_a - cent_b),
        "energy_a_dc": ea,
        "energy_b_dc": eb,
        "energy_a_decay": ea_w,
        "energy_b_decay": eb_w,
        "energy_a_early": ea_early,
        "energy_b_early": eb_early,
        "log_ratio_dc": float(np.log(ea / eb)),
        "decay_log_ratio": float(np.log(ea_w / eb_w)),
        "early_log_ratio_dc": float(np.log(ea_early / eb_early)),
        "xcorr_lag": lag,
        "xcorr_peak_corr_dc": peak_corr,
        "xcorr_tdoa_dc_us": tdoa_us,
        "a_dc": a_dc,
        "b_dc": b_dc,
    }


def extract_features(raw_df: pd.DataFrame, summary_df: pd.DataFrame, burst_win, decay_tau, decay_floor, rate_hz) -> pd.DataFrame:
    grouped = {k: g for k, g in raw_df.groupby("unique_burst_id")} if not raw_df.empty else {}
    rows = []
    for _, r in summary_df.iterrows():
        uid = r["unique_burst_id"]
        if uid in grouped:
            g = grouped[uid].sort_values("sample_idx")
            a_raw, b_raw = g["ch_a"].to_numpy(dtype=float), g["ch_b"].to_numpy(dtype=float)
        else:
            a_raw = np.array([float(r.get("peak_a_raw", 0.0))])
            b_raw = np.array([float(r.get("peak_b_raw", 0.0))])
        feats = extract_single_features(a_raw, b_raw, burst_win, decay_tau, decay_floor, rate_hz=rate_hz)
        feats.pop("a_dc", None)
        feats.pop("b_dc", None)
        row = dict(r)
        row.update(feats)
        rows.append(row)
    return pd.DataFrame(rows)


def compute_gain_b_to_a(df: pd.DataFrame, clamp_min=0.5, clamp_max=2.0) -> Dict:
    ref = df[(df["location"] == "center") & (df["clip_a_4095"] == 0) & (df["clip_b_4095"] == 0)]
    if len(ref) < 3:
        ref = df
    ratios = np.sqrt((ref["energy_a_decay"].to_numpy(dtype=float) + 1e-9) / (ref["energy_b_decay"].to_numpy(dtype=float) + 1e-9))
    g = float(np.clip(np.median(ratios), clamp_min, clamp_max))
    return {"g_b_to_a": g, "gain_db": float(20.0 * np.log10(max(g, 1e-9))), "ref_count": int(len(ref))}


def compute_center_bias(df: pd.DataFrame, g_b_to_a: float) -> Tuple[float, float, float]:
    ref = df[df["location"] == "center"]
    if ref.empty:
        ref = df
    ea = ref["energy_a_decay"].to_numpy(dtype=float) + 1e-9
    eb = (ref["energy_b_decay"].to_numpy(dtype=float) * (g_b_to_a ** 2)) + 1e-9
    ratio_bias = float(np.median(np.log(ea / eb)))

    ea_e = ref["energy_a_early"].to_numpy(dtype=float) + 1e-9
    eb_e = (ref["energy_b_early"].to_numpy(dtype=float) * (g_b_to_a ** 2)) + 1e-9
    early_bias = float(np.median(np.log(ea_e / eb_e)))

    e16_bias = float(np.median(ref["log_e16_ab"].to_numpy(dtype=float) - 2.0 * np.log(max(g_b_to_a, 1e-9))))
    return ratio_bias, early_bias, e16_bias


FEATURE_MODES = [
    "energy_cal_ratio_only",
    "energy_cal_sym",
    "early_onset_energy",
    "time_only_diag",
    "onset_time_hybrid",
    "all_fused",
]


def build_feature_matrix(df: pd.DataFrame, g_b_to_a: float, mode: str, biases=(0.0, 0.0, 0.0)) -> np.ndarray:
    ratio_bias, early_bias, e16_bias = biases
    ea = df["energy_a_decay"].to_numpy(dtype=float) + 1e-9
    eb = (df["energy_b_decay"].to_numpy(dtype=float) * (g_b_to_a ** 2)) + 1e-9
    ea_raw = df["energy_a_dc"].to_numpy(dtype=float) + 1e-9
    eb_raw = (df["energy_b_dc"].to_numpy(dtype=float) * (g_b_to_a ** 2)) + 1e-9

    ratio = np.log(ea / eb) - ratio_bias
    asym = (ea - eb) / (ea + eb)
    tot = np.log(ea + eb)
    diff_db = 10.0 * np.log10(ea / eb) - (ratio_bias * 4.3429448)
    early_ratio = (
        np.log(
            (df["energy_a_early"].to_numpy(dtype=float) + 1e-9)
            / ((df["energy_b_early"].to_numpy(dtype=float) * (g_b_to_a ** 2)) + 1e-9)
        )
        - early_bias
    )
    e16_cal = df["log_e16_ab"].to_numpy(dtype=float) - 2.0 * np.log(max(g_b_to_a, 1e-9)) - e16_bias
    e32_cal = df["log_e32_ab"].to_numpy(dtype=float) - 2.0 * np.log(max(g_b_to_a, 1e-9)) - e16_bias

    if mode == "energy_cal_ratio_only":
        return np.column_stack([ratio, diff_db, early_ratio])
    if mode == "energy_cal_sym":
        return np.column_stack([ratio, asym, tot, diff_db, early_ratio, np.log(ea_raw / eb_raw) - ratio_bias])
    if mode == "early_onset_energy":
        return np.column_stack([early_ratio, e16_cal, e32_cal, df["lag_onset_ab"].to_numpy(dtype=float), df["cent_diff_ab"].to_numpy(dtype=float)])
    if mode == "time_only_diag":
        return np.column_stack([
            df["xcorr_lag"].to_numpy(dtype=float),
            df["xcorr_tdoa_dc_us"].to_numpy(dtype=float),
            df["xcorr_peak_corr_dc"].to_numpy(dtype=float),
        ])
    if mode == "onset_time_hybrid":
        return np.column_stack([
            df["xcorr_lag"].to_numpy(dtype=float),
            df["xcorr_peak_corr_dc"].to_numpy(dtype=float),
            df["lag_peak_ab"].to_numpy(dtype=float),
            df["lag_onset_ab"].to_numpy(dtype=float),
            df["cent_diff_ab"].to_numpy(dtype=float),
            early_ratio,
        ])
    if mode == "all_fused":
        return np.column_stack([
            ratio, asym, diff_db, early_ratio, e16_cal, e32_cal,
            df["lag_onset_ab"].to_numpy(dtype=float),
            df["cent_diff_ab"].to_numpy(dtype=float),
            df["xcorr_peak_corr_dc"].to_numpy(dtype=float),
        ])
    raise ValueError(f"Unknown feature mode: {mode}")


def make_svc_calibrated():
    base_svc = SVC(C=2.0, kernel="rbf", class_weight="balanced")
    try:
        return CalibratedClassifierCV(base_svc, ensemble=False, cv=3)
    except TypeError:
        return CalibratedClassifierCV(base_svc, cv=3)


def get_models(n_jobs: int = 1) -> Dict[str, object]:
    return {
        "LogReg_C2.0_bal": Pipeline([("scaler", StandardScaler()), ("clf", LogisticRegression(C=2.0, class_weight="balanced", max_iter=1000))]),
        "SVC_RBF_cal": Pipeline([("scaler", StandardScaler()), ("clf", make_svc_calibrated())]),
        "KNN_5_dist": Pipeline([("scaler", StandardScaler()), ("clf", KNeighborsClassifier(n_neighbors=5, weights="distance"))]),
        "RF_150_bal": RandomForestClassifier(n_estimators=150, class_weight="balanced", random_state=42, n_jobs=n_jobs),
        "ET_150_bal": ExtraTreesClassifier(n_estimators=150, class_weight="balanced", random_state=42, n_jobs=n_jobs),
    }


def compute_separability_table(df: pd.DataFrame, g_b_to_a: float) -> pd.DataFrame:
    biases = compute_center_bias(df, g_b_to_a)
    y = df["location"].to_numpy()
    rows = []
    for mode in FEATURE_MODES:
        X = build_feature_matrix(df, g_b_to_a, mode, biases)
        Xs = StandardScaler().fit_transform(X)
        mu = Xs.mean(axis=0)
        sb = 0.0
        sw = 0.0
        for c in np.unique(y):
            Xc = Xs[y == c]
            mc = Xc.mean(axis=0)
            sb += len(Xc) * float(np.sum((mc - mu) ** 2))
            sw += float(np.sum((Xc - mc) ** 2))
        fisher_ratio = sb / (sw + 1e-9)
        rows.append({"feature_mode": mode, "n_features": X.shape[1], "fisher_sb_sw": fisher_ratio})
    return pd.DataFrame(rows).sort_values("fisher_sb_sw", ascending=False).reset_index(drop=True)


def run_comprehensive_analysis(df: pd.DataFrame, g_b_to_a: float, n_jobs: int = 1, repeats: int = 3):
    y = df["location"].to_numpy()
    classes = sorted(np.unique(y).tolist())
    models = get_models(n_jobs=n_jobs)
    loo = LeaveOneOut()
    rskf = RepeatedStratifiedKFold(n_splits=5, n_repeats=repeats, random_state=42)

    bench_rows = []
    best_rec = None
    best_oof = None
    best_key = None

    for mode in FEATURE_MODES:
        for mname, model in models.items():
            oof_pred = np.empty(len(df), dtype=object)
            for tr_idx, te_idx in loo.split(df, y):
                tr_df, te_df = df.iloc[tr_idx], df.iloc[te_idx]
                g = compute_gain_b_to_a(tr_df)["g_b_to_a"]
                biases = compute_center_bias(tr_df, g)
                X_tr = build_feature_matrix(tr_df, g, mode, biases)
                X_te = build_feature_matrix(te_df, g, mode, biases)
                model.fit(X_tr, y[tr_idx])
                oof_pred[te_idx] = model.predict(X_te)

            loocv_acc = float(np.mean(oof_pred == y))
            loocv_f1 = float(f1_score(y, oof_pred, average="macro"))

            r_scores = []
            for tr_idx, te_idx in rskf.split(df, y):
                tr_df, te_df = df.iloc[tr_idx], df.iloc[te_idx]
                g = compute_gain_b_to_a(tr_df)["g_b_to_a"]
                biases = compute_center_bias(tr_df, g)
                X_tr = build_feature_matrix(tr_df, g, mode, biases)
                X_te = build_feature_matrix(te_df, g, mode, biases)
                model.fit(X_tr, y[tr_idx])
                r_scores.append(float(np.mean(model.predict(X_te) == y[te_idx])))

            rec = {
                "feature_mode": mode,
                "model": mname,
                "loocv_acc": loocv_acc,
                "loocv_macro_f1": loocv_f1,
                "rskf_mean_acc": float(np.mean(r_scores)),
                "rskf_std_acc": float(np.std(r_scores)),
            }
            bench_rows.append(rec)
            key = (rec["loocv_acc"], rec["rskf_mean_acc"], rec["loocv_macro_f1"])
            if best_key is None or key > best_key:
                best_key = key
                best_rec = rec
                best_oof = oof_pred.copy()

            print(f"[BENCH] {mode:22s} | {mname:15s} | LOOCV={loocv_acc*100:5.1f}% | RSKF={np.mean(r_scores)*100:5.1f}%", flush=True)

    bench_df = pd.DataFrame(bench_rows).sort_values(
        by=["loocv_acc", "rskf_mean_acc", "loocv_macro_f1"], ascending=False
    ).reset_index(drop=True)
    sep_df = compute_separability_table(df, g_b_to_a)
    cm = confusion_matrix(y, best_oof, labels=classes)
    cm_df = pd.DataFrame(cm, index=[f"true_{c}" for c in classes], columns=[f"pred_{c}" for c in classes])
    report_txt = classification_report(y, best_oof, labels=classes, digits=2)
    return bench_df, sep_df, cm_df, report_txt, best_rec, best_oof, classes


def send_esp_cmd(ser, cmd: bytes):
    ser.write(cmd)
    ser.flush()
    time.sleep(0.05)


def save_raw_workbook(raw_path: Path, summary_rows: List[Dict], raw_rows: List[Dict], rejected_rows: List[Dict]):
    raw_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = raw_path.with_suffix(".tmp.xlsx")
    with pd.ExcelWriter(tmp_path, engine="openpyxl") as w:
        pd.DataFrame(summary_rows).to_excel(w, sheet_name="bursts_summary", index=False)
        pd.DataFrame(raw_rows).to_excel(w, sheet_name="raw_samples", index=False)
        pd.DataFrame(rejected_rows).to_excel(w, sheet_name="rejected_bursts", index=False)
    if raw_path.exists():
        raw_path.unlink()
    tmp_path.replace(raw_path)


def acquire_serial_27cm(args, raw_save_path: Path) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    if serial is None:
        raise RuntimeError("pyserial is not installed.")
    counts = {c: 0 for c in CLASSES_DEFAULT}
    summary_rows, raw_rows, rejected_rows = [], [], []
    burst_idx = 0
    rx_buf = bytearray()

    with serial.Serial(args.port, args.baud, timeout=0.05, write_timeout=0.5) as ser:
        ser.reset_input_buffer()
        send_esp_cmd(ser, b"z")
        active_idx = 0
        active_label = CLASSES_DEFAULT[active_idx]
        send_esp_cmd(ser, CLASS_TO_CMD[active_label])
        print(f"[COLLECT 27cm] ابدأ الضرب عند: {active_label} (الهدف {args.per_class} لكل فئة)", flush=True)
        print(f"[RAW TARGET] سيتم الحفظ التلقائي في: {raw_save_path}", flush=True)

        while any(counts[c] < args.per_class for c in CLASSES_DEFAULT):
            n_avail = ser.in_waiting
            if n_avail > 0:
                rx_buf.extend(ser.read(n_avail))
            else:
                time.sleep(0.005)
                continue

            frame = read_pipe_frame(rx_buf)
            if frame in (None, "CRC_ERR"):
                continue

            label, loc_cmd, flags, n_pairs, rate_hz, t0_us, drops, ch_a, ch_b = frame
            if label not in counts:
                label = active_label
            if counts[label] >= args.per_class:
                continue

            ok, reason = validate_burst(ch_a, ch_b, args.min_peak, args.max_peak, args.min_std, args.max_clip_frac)
            if not ok:
                rejected_rows.append({"location": label, "reason": reason, "peak_a_raw": int(np.max(ch_a)), "peak_b_raw": int(np.max(ch_b))})
                continue

            burst_idx += 1
            counts[label] += 1
            uid = f"b27_{burst_idx:04d}"
            summary_rows.append({
                "unique_burst_id": uid,
                "burst_num": burst_idx,
                "location": label,
                "sensor_span_cm": args.span_cm,
                "pipe_material": args.pipe_material,
                "loc_cmd": loc_cmd,
                "n_pairs": n_pairs,
                "rate_hz": float(rate_hz if rate_hz > 0 else args.rate_hz),
                "drops": drops,
                "peak_a_raw": int(np.max(ch_a)),
                "peak_b_raw": int(np.max(ch_b)),
                "clip_a_4095": int(np.sum(ch_a >= 4095)),
                "clip_b_4095": int(np.sum(ch_b >= 4095)),
            })
            for i in range(n_pairs):
                raw_rows.append({"unique_burst_id": uid, "sample_idx": i, "ch_a": int(ch_a[i]), "ch_b": int(ch_b[i])})
            print(f"[OK] {uid} ({label}) -> {counts}", flush=True)

            if burst_idx % 5 == 0:
                save_raw_workbook(raw_save_path, summary_rows, raw_rows, rejected_rows)
                print(f"[RAW CHECKPOINT] تم حفظ {burst_idx} ضربة خام.", flush=True)

            if counts[active_label] >= args.per_class and active_idx + 1 < len(CLASSES_DEFAULT):
                active_idx += 1
                active_label = CLASSES_DEFAULT[active_idx]
                send_esp_cmd(ser, CLASS_TO_CMD[active_label])
                print(f"[NEXT] انتقل إلى: {active_label}", flush=True)

    save_raw_workbook(raw_save_path, summary_rows, raw_rows, rejected_rows)
    print(f"[SAVED RAW FINAL] {raw_save_path}", flush=True)
    return pd.DataFrame(summary_rows), pd.DataFrame(raw_rows), pd.DataFrame(rejected_rows)


def resolve_input_path(arg_val: str | None, out_dir: Path) -> Path:
    script_dir = Path(__file__).resolve().parent
    if arg_val:
        p = Path(arg_val)
        if p.is_absolute() and p.exists():
            return p
        for cand in [Path.cwd() / p, script_dir / p, out_dir / p]:
            if cand.exists():
                return cand
        raise FileNotFoundError(f"لم يتم العثور على الملف: {arg_val}")

    candidates = []
    for folder in [Path.cwd(), script_dir, out_dir]:
        candidates.extend(glob.glob(str(folder / "pipe27_*.xlsx")))
    candidates = [c for c in candidates if not c.endswith(".tmp.xlsx")]
    if not candidates:
        raise FileNotFoundError("لم يتم العثور على أي ملف pipe27_*.xlsx.")
    return Path(max(candidates, key=os.path.getmtime))


def run_digital_twin(feat_df: pd.DataFrame, g_b_to_a: float, best_rec: Dict, args):
    if serial is None:
        raise RuntimeError("pyserial is not installed.")
    mode = best_rec["feature_mode"]
    mname = best_rec["model"]
    models = get_models(n_jobs=args.n_jobs)
    model = models.get(mname, models["ET_150_bal"])
    biases = compute_center_bias(feat_df, g_b_to_a)
    model.fit(build_feature_matrix(feat_df, g_b_to_a, mode, biases), feat_df["location"].to_numpy())

    q_events: queue.Queue = queue.Queue(maxsize=8)
    stop_event = threading.Event()

    def worker():
        rx_buf = bytearray()
        with serial.Serial(args.port, args.baud, timeout=0.05, write_timeout=0.5) as ser:
            ser.reset_input_buffer()
            send_esp_cmd(ser, b"z")
            send_esp_cmd(ser, b"2")
            while not stop_event.is_set():
                n_avail = ser.in_waiting
                if n_avail > 0:
                    rx_buf.extend(ser.read(n_avail))
                else:
                    time.sleep(0.005)
                    continue
                frame = read_pipe_frame(rx_buf)
                if frame in (None, "CRC_ERR"):
                    continue
                _, _, _, n_pairs, rate_hz, _, drops, ch_a, ch_b = frame
                ok, _ = validate_burst(ch_a, ch_b, args.min_peak, args.max_peak, args.min_std, args.max_clip_frac)
                if not ok:
                    continue
                feats = extract_single_features(ch_a.astype(float), ch_b.astype(float), args.burst_win, args.decay_tau, args.decay_floor, float(rate_hz or args.rate_hz))
                X_one = build_feature_matrix(pd.DataFrame([feats]), g_b_to_a, mode, biases)
                probs = model.predict_proba(X_one)[0] if hasattr(model, "predict_proba") else np.eye(3)[0]
                cls_list = list(getattr(model, "classes_", CLASSES_DEFAULT))
                prob_dict = {c: float(probs[i]) for i, c in enumerate(cls_list)}
                pred_cls = cls_list[int(np.argmax(probs))]
                pos_cm = sum(prob_dict.get(c, 0.0) * CLASS_POS_PLOT_CM[c] for c in CLASSES_DEFAULT)
                ev = {"pred": pred_cls, "pos_cm": pos_cm, "probs": prob_dict, "a_dc": feats["a_dc"], "b_dc": feats["b_dc"], "time": datetime.now().strftime("%H:%M:%S")}
                if q_events.full():
                    try:
                        q_events.get_nowait()
                    except queue.Empty:
                        pass
                q_events.put(ev)

    threading.Thread(target=worker, daemon=True).start()
    plt.style.use("dark_background")
    fig, (ax_pipe, ax_prob, ax_wav) = plt.subplots(3, 1, figsize=(11, 7), gridspec_kw={"height_ratios": [1.2, 1.0, 1.1]})
    ax_pipe.set_xlim(-5, 105); ax_pipe.set_ylim(-14, 18); ax_pipe.axis("off")
    ax_pipe.add_patch(Rectangle((0, -2.5), 100, 5, facecolor="#34495e", edgecolor="#95a5a6", lw=2))
    marker = Circle((50, 0), radius=4.0, facecolor="#f39c12", edgecolor="white", lw=2, visible=False)
    ax_pipe.add_patch(marker)
    bars = ax_prob.bar(CLASSES_DEFAULT, [0, 0, 0], color=[CLASS_COLOR[c] for c in CLASSES_DEFAULT])
    ax_prob.set_ylim(0, 1.05)
    la, = ax_wav.plot([], [], color="#2ecc71", label="Ch A")
    lb, = ax_wav.plot([], [], color="#e74c3c", label="Ch B")
    ax_wav.legend(loc="upper right")

    def update(_):
        ev = None
        while not q_events.empty():
            try:
                ev = q_events.get_nowait()
            except queue.Empty:
                break
        if ev:
            col = CLASS_COLOR.get(ev["pred"], "#f39c12")
            marker.center = (ev["pos_cm"], 0); marker.set_facecolor(col); marker.set_visible(True)
            ax_pipe.set_title(f"Span 27cm | {ev['pred']} (~{ev['pos_cm']:.1f} cm) | {ev['time']}", color=col)
            for i, c in enumerate(CLASSES_DEFAULT):
                bars[i].set_height(ev["probs"].get(c, 0.0))
            la.set_data(np.arange(len(ev["a_dc"])), ev["a_dc"])
            lb.set_data(np.arange(len(ev["b_dc"])), ev["b_dc"])
            ax_wav.set_xlim(0, max(len(ev["a_dc"]), 10))
            ym = max(500.0, float(np.max(np.abs(ev["a_dc"]))), float(np.max(np.abs(ev["b_dc"])))) * 1.15
            ax_wav.set_ylim(-ym, ym)
        return [marker, *bars, la, lb]

    _ani = FuncAnimation(fig, update, interval=100, blit=False, cache_frame_data=False)
    try:
        plt.show()
    finally:
        stop_event.set()


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--port", default="COM3")
    p.add_argument("--baud", type=int, default=921600)
    p.add_argument("--rate-hz", type=float, default=20000.0)
    p.add_argument("--per-class", type=int, default=20)
    p.add_argument("--span-cm", type=float, default=27.0)
    p.add_argument("--pipe-material", default="short_pipe_27cm")
    p.add_argument("--burst-win", type=int, default=96)
    p.add_argument("--decay-tau", type=float, default=48.0)
    p.add_argument("--decay-floor", type=float, default=0.2)
    p.add_argument("--min-peak", type=float, default=80.0)
    p.add_argument("--max-peak", type=float, default=3800.0)
    p.add_argument("--min-std", type=float, default=3.0)
    p.add_argument("--max-clip-frac", type=float, default=0.25)
    p.add_argument("--n-jobs", type=int, default=1)
    p.add_argument("--repeats", type=int, default=3)
    p.add_argument("--data", default=None)
    p.add_argument("--analyze-only", nargs="?", const="__AUTO__", default=None)
    p.add_argument("--digital-twin", action="store_true")
    p.add_argument("--out-dir", default=".")
    args = p.parse_args()

    out_dir = Path(args.out_dir)
    if not out_dir.is_absolute():
        out_dir = Path(__file__).resolve().parent / out_dir
    out_dir.mkdir(parents=True, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    raw_save_path = out_dir / f"pipe27_raw_{ts}.xlsx"

    src = args.analyze_only or (args.data if args.digital_twin else None)
    if src is not None:
        path = resolve_input_path(None if src == "__AUTO__" else src, out_dir)
        print(f"[LOAD] {path}", flush=True)
        summary_df = pd.read_excel(path, sheet_name="bursts_summary")
        raw_df = pd.read_excel(path, sheet_name="raw_samples")
        rejected_df = pd.DataFrame()
    else:
        summary_df, raw_df, rejected_df = acquire_serial_27cm(args, raw_save_path)

    feat_df = extract_features(raw_df, summary_df, args.burst_win, args.decay_tau, args.decay_floor, args.rate_hz)
    cal = compute_gain_b_to_a(feat_df)
    bench_df, sep_df, cm_df, report_txt, best_rec, best_oof, classes = run_comprehensive_analysis(
        feat_df, cal["g_b_to_a"], n_jobs=args.n_jobs, repeats=args.repeats
    )

    feat_df["oof_pred"] = best_oof
    feat_df["oof_correct"] = feat_df["oof_pred"] == feat_df["location"]

    base = out_dir / f"pipe27_cal_{ts}"
    xlsx_path, json_path = f"{base}.xlsx", f"{base}.json"

    with pd.ExcelWriter(xlsx_path, engine="openpyxl") as w:
        feat_df.to_excel(w, sheet_name="bursts_summary", index=False)
        raw_df.to_excel(w, sheet_name="raw_samples", index=False)
        rejected_df.to_excel(w, sheet_name="rejected_bursts", index=False)
        bench_df.to_excel(w, sheet_name="model_benchmark", index=False)
        sep_df.to_excel(w, sheet_name="separability", index=False)
        cm_df.to_excel(w, sheet_name="confusion_matrix")

    with open(json_path, "w", encoding="utf-8") as f:
        json.dump({
            "span_cm": args.span_cm,
            "calibration": cal,
            "best": best_rec,
            "classes": classes,
            "top_separability": sep_df.to_dict(orient="records"),
        }, f, indent=2, ensure_ascii=False)

    print("=== أفضل تقسيم ونموذج (27cm) ===", flush=True)
    print(best_rec)
    print("\n=== ترتيب مجموعات الخصائص حسب الفصل (Fisher sb/sw) ===")
    print(sep_df.to_string(index=False))
    print("\n=== Confusion Matrix ===")
    print(cm_df.to_string())
    print("\n=== Classification Report ===")
    print(report_txt)
    print(f"Saved: {xlsx_path}\nSaved: {json_path}", flush=True)

    if args.digital_twin:
        run_digital_twin(feat_df, cal["g_b_to_a"], best_rec, args)


if __name__ == "__main__":
    main()
