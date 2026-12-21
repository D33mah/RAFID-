import os
import re
import time
import numpy as np
import pandas as pd
import serial

PORT = "COM3"
BAUD = 921600
OUT_XLSX = "pipe_tdoa_dev_dataset_v11.xlsx"
LOG_DIR = "logs"

SAMPLE_PERIOD_US = 350.0
MAX_LAG_NARROW = 8
MIN_PEAK_EACH = 600
MIN_PEAK_CORR = 0.80

LOCATIONS = {
    "1": ("5cm_from_A_right", "session_5cm.log"),
    "2": ("14cm_center", "session_14cm.log"),
    "3": ("20cm_from_A_right", "session_20cm.log"),
}

LINE_RE = re.compile(r"(?:(\S+)\s*->\s*)?(\d+),(\d+),(\d+)$")
STATS_RE = re.compile(
    r"^STATS,energyA=(\d+),energyB=(\d+),ratio=([0-9.]+),dt_first_us=(-?\d+),max_gap_us=(\d+)$"
)


def narrow_xcorr(a: np.ndarray, b: np.ndarray, max_lag: int = MAX_LAG_NARROW):
    if len(a) < 10 or len(b) < 10:
        return 0, np.nan, 0.0
    a_z = a - np.mean(a)
    b_z = b - np.mean(b)
    denom = np.linalg.norm(a_z) * np.linalg.norm(b_z)
    if denom == 0:
        return 0, np.nan, 0.0
    corr = np.correlate(a_z, b_z, mode="full") / denom
    lags = np.arange(-len(a) + 1, len(a))
    mask = np.abs(lags) <= max_lag
    sub_lags = lags[mask]
    sub_corr = corr[mask]
    idx = int(np.argmax(sub_corr))
    lag = int(sub_lags[idx])
    return lag, float(lag * SAMPLE_PERIOD_US), float(sub_corr[idx])


def parse_session(session_id, location, wiring_state, tension_note, raw_text, swap_ab=0, torque_a=35.0, torque_b=34.0):
    rows = []
    for line in raw_text.strip().splitlines():
        line = line.strip()
        if " -> " in line:
            wt_part, payload = line.split(" -> ", 1)
        else:
            wt_part, payload = "", line
        m = LINE_RE.match(payload)
        if m:
            wt_inline, t_us, c1, c2 = m.groups()
            wt = wt_part or (wt_inline or "")
            rows.append((
                session_id, location, wiring_state, tension_note,
                swap_ab, torque_a, torque_b, wt, int(t_us), int(c1), int(c2)
            ))
    df = pd.DataFrame(rows, columns=[
        "session_id", "location", "wiring_state", "tension_note",
        "swap_ab", "torque_a", "torque_b", "wall_time", "t_us", "ch1_GPIO32", "ch2_GPIO34"
    ])
    if df.empty:
        df["dt_us"] = pd.Series(dtype=float)
        df["dt_ms"] = pd.Series(dtype=float)
        df["burst_id"] = pd.Series(dtype=int)
        return df

    df["dt_us"] = df["t_us"].diff()
    df["dt_ms"] = df["dt_us"] / 1000.0
    df["burst_id"] = (df["dt_ms"].fillna(0) > 500).cumsum()
    return df


def classify_bursts(burst_df: pd.DataFrame, samples_df: pd.DataFrame, min_bursts: int = 3):
    clean = burst_df[
        (burst_df["valid_for_tdoa"] == True)
        & (burst_df["peak_ch1"] >= MIN_PEAK_EACH)
        & (burst_df["peak_ch2"] >= MIN_PEAK_EACH)
        & (burst_df["xcorr_peak_corr"] >= MIN_PEAK_CORR)
    ].copy()

    if len(clean) < min_bursts:
        return {
            "status": "NEED_MORE_CLEAN_BURSTS",
            "clean_count": int(len(clean)),
            "required": min_bursts,
        }

    narrow_rows = []
    for uid in clean["unique_burst_id"]:
        g = samples_df[samples_df["unique_burst_id"] == uid]
        a = g["ch1_GPIO32"].to_numpy(dtype=np.float64)
        b = g["ch2_GPIO34"].to_numpy(dtype=np.float64)
        lag, tdoa_us, corr = narrow_xcorr(a, b)
        narrow_rows.append({
            "unique_burst_id": uid,
            "lag_narrow": lag,
            "tdoa_narrow_us": tdoa_us,
            "corr_narrow": corr,
        })
    clean = clean.merge(pd.DataFrame(narrow_rows), on="unique_burst_id", how="left")

    take_n = min(len(clean), 3)
    sub3 = clean.iloc[:take_n]
    med_log = float(np.median(sub3["log_norm_ratio"].to_numpy(dtype=np.float64)))
    med_tdoa_narrow = float(sub3["tdoa_narrow_us"].median())

    if med_log >= 1.2:
        pred = "5cm_from_A_right"
        confidence = "high"
    elif med_log <= -0.55:
        pred = "20cm_from_A_right"
        confidence = "medium-high"
    else:
        if len(clean) >= 5:
            sub5 = clean.iloc[:5]
            med_log_5 = float(np.median(sub5["log_norm_ratio"].to_numpy(dtype=np.float64)))
            med_tdoa_5 = float(sub5["tdoa_narrow_us"].median())
            if med_log_5 < -0.15:
                pred = "20cm_from_A_right"
            else:
                pred = "14cm_center"
            confidence = "escalated_5_bursts"
            med_log = med_log_5
            med_tdoa_narrow = med_tdoa_5
            take_n = len(sub5)
        else:
            return {
                "status": "AMBIGUOUS_14_VS_20_NEED_MORE_BURSTS",
                "clean_count": int(len(clean)),
                "median_log_norm_ratio": round(med_log, 4),
                "median_tdoa_narrow_us": med_tdoa_narrow,
            }

    return {
        "status": "OK",
        "prediction": pred,
        "confidence": confidence,
        "bursts_used": int(take_n),
        "median_log_norm_ratio": round(med_log, 4),
        "median_tdoa_narrow_us": med_tdoa_narrow,
    }


def build_excel(sessions, out_path=OUT_XLSX):
    samples_list, burst_rows = [], []
    for s in sessions:
        sdf = parse_session(
            s["session_id"], s["location"], s["wiring_state"], s["tension_note"], s["raw"],
            swap_ab=s.get("swap_ab", 0),
            torque_a=s.get("torque_a", 35.0),
            torque_b=s.get("torque_b", 34.0),
        )
        if sdf.empty:
            continue
        sdf["unique_burst_id"] = sdf["session_id"].astype(str) + "_B" + sdf["burst_id"].astype(str).str.zfill(3)
        samples_list.append(sdf)

        for bid, g in sdf.groupby("burst_id"):
            a = g["ch1_GPIO32"].to_numpy(dtype=np.float64)
            b = g["ch2_GPIO34"].to_numpy(dtype=np.float64)
            e1 = float((a ** 2).sum())
            e2 = float((b ** 2).sum())
            dt_vals = g["dt_us"].dropna()
            gap_11 = int(((g["dt_us"] > 10000) & (g["dt_us"] < 13000)).sum())
            max_gap_ms = float(dt_vals.max() / 1000.0) if len(dt_vals) else 0.0
            alt_zeros = int((((a == 0) & (b > 0)) | ((a > 0) & (b == 0))).sum())
            n_samp = int(len(g))
            peak1 = int(a.max()) if len(a) else 0
            peak2 = int(b.max()) if len(b) else 0

            lag, tdoa_us, peak_corr = narrow_xcorr(a, b)
            valid_tdoa = bool((gap_11 == 0) and (max_gap_ms < 2.0) and (n_samp >= 200))
            valid_calib = bool(
                valid_tdoa and (peak1 >= MIN_PEAK_EACH) and (peak2 >= MIN_PEAK_EACH) and (peak_corr >= MIN_PEAK_CORR)
            )

            burst_rows.append({
                "session_id": s["session_id"],
                "unique_burst_id": g["unique_burst_id"].iloc[0],
                "burst_id": int(bid),
                "location": s["location"],
                "wiring_state": s["wiring_state"],
                "tension_note": s["tension_note"],
                "swap_ab": int(g["swap_ab"].iloc[0]),
                "torque_a": g["torque_a"].iloc[0],
                "torque_b": g["torque_b"].iloc[0],
                "start_wall_time": g["wall_time"].iloc[0],
                "duration_ms": round((g["t_us"].iloc[-1] - g["t_us"].iloc[0]) / 1000.0, 3),
                "n_samples": n_samp,
                "median_dt_us": float(dt_vals.median()) if len(dt_vals) else np.nan,
                "max_internal_gap_ms": round(max_gap_ms, 3),
                "gaps_11ms_count": gap_11,
                "alt_zero_rows": alt_zeros,
                "peak_ch1": peak1,
                "peak_ch2": peak2,
                "energy_ch1": e1,
                "energy_ch2": e2,
                "raw_energy_ratio_1_to_2": (e1 / e2) if e2 > 0 else np.nan,
                "xcorr_lag_samples": lag,
                "xcorr_tdoa_us": tdoa_us,
                "xcorr_peak_corr": peak_corr,
                "valid_for_tdoa": valid_tdoa,
                "valid_for_calib": valid_calib,
            })

    if not samples_list:
        print("No valid samples found.")
        return

    samples_df = pd.concat(samples_list, ignore_index=True)
    bursts_df = pd.DataFrame(burst_rows)

    center_clean = bursts_df[(bursts_df["location"] == "14cm_center") & (bursts_df["valid_for_calib"])]
    if len(center_clean) > 0:
        center_ref = (
            center_clean.groupby(["wiring_state", "tension_note"])["raw_energy_ratio_1_to_2"]
            .median()
            .rename("center_ratio_ref")
            .reset_index()
        )
    else:
        center_ref = (
            bursts_df[bursts_df["location"] == "14cm_center"]
            .groupby(["wiring_state", "tension_note"])["raw_energy_ratio_1_to_2"]
            .median()
            .rename("center_ratio_ref")
            .reset_index()
        )

    bursts_df = bursts_df.merge(center_ref, on=["wiring_state", "tension_note"], how="left")
    bursts_df["norm_ratio_vs_center"] = bursts_df["raw_energy_ratio_1_to_2"] / bursts_df["center_ratio_ref"]
    bursts_df["log_norm_ratio"] = np.log(bursts_df["norm_ratio_vs_center"].replace(0, np.nan))

    cal_df = (
        bursts_df.groupby(["wiring_state", "tension_note", "location"], dropna=False)
        .agg(
            n_bursts=("unique_burst_id", "count"),
            valid_calib_bursts=("valid_for_calib", "sum"),
            mean_ratio=("raw_energy_ratio_1_to_2", "mean"),
            median_ratio=("raw_energy_ratio_1_to_2", "median"),
            median_norm_ratio=("norm_ratio_vs_center", "median"),
            median_log_norm_ratio=("log_norm_ratio", "median"),
            median_tdoa_us=("xcorr_tdoa_us", "median"),
        )
        .reset_index()
    )

    cls_rows = []
    for loc, g in bursts_df.groupby("location", sort=False):
        res = classify_bursts(g, samples_df, min_bursts=3)
        res["location"] = loc
        cls_rows.append(res)
    cls_df = pd.DataFrame(cls_rows)

    with pd.ExcelWriter(out_path, engine="openpyxl") as writer:
        bursts_df.to_excel(writer, sheet_name="bursts_summary", index=False)
        cal_df.to_excel(writer, sheet_name="calibration_summary", index=False)
        cls_df.to_excel(writer, sheet_name="classification_summary", index=False)
        samples_df.to_excel(writer, sheet_name="raw_samples", index=False)

    print(f"Saved Excel to {out_path}")


def record_session_com3(location: str, log_filename: str, max_bursts: int):
    os.makedirs(LOG_DIR, exist_ok=True)
    log_path = os.path.join(LOG_DIR, log_filename)
    burst_counter = 0
    with serial.Serial(PORT, baudrate=BAUD, timeout=1.0) as ser, open(log_path, "a", encoding="utf-8") as log_f:
        print(f"Listening on {PORT} @ {BAUD} -> {log_path}")
        try:
            while burst_counter < max_bursts:
                raw_line = ser.readline().decode("utf-8", errors="ignore").strip()
                if not raw_line:
                    continue
                ts = time.strftime("%H:%M:%S") + f".{int((time.time() % 1) * 1000):03d}"
                log_f.write(f"{ts} -> {raw_line}\n")
                log_f.flush()
                if raw_line == "END_BURST":
                    burst_counter += 1
                    print(f"  Captured burst #{burst_counter} ({location})")
        except KeyboardInterrupt:
            print("\nStopped recording.")


def build_from_logs():
    sessions = []
    for key, (loc, fname) in LOCATIONS.items():
        path = os.path.join(LOG_DIR, fname)
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                sessions.append({
                    "session_id": f"L{key}_{loc[:4]}",
                    "location": loc,
                    "wiring_state": "normal",
                    "tension_note": "A35_B34",
                    "raw": f.read(),
                })
    build_excel(sessions, OUT_XLSX)


def menu():
    while True:
        print("\n1) تسجيل 5cm (COM3) | 2) تسجيل 14cm (COM3) | 3) تسجيل 20cm (COM3) | 4) بناء الإكسل | 0) خروج")
        choice = input("الاختيار: ").strip()
        if choice in LOCATIONS:
            loc, fname = LOCATIONS[choice]
            n_str = input("عدد الضربات (افتراضي 15): ").strip()
            max_bursts = int(n_str) if n_str.isdigit() and int(n_str) > 0 else 15
            record_session_com3(loc, fname, max_bursts)
        elif choice == "4":
            build_from_logs()
        elif choice == "0":
            break


if __name__ == "__main__":
    menu()