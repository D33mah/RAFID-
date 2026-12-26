<div align="center">

# 💧 RAFID | رافد

### Intelligent Water Leak & Vibration Localization (Prototype + Vision)

![Python](https://img.shields.io/badge/Python-3.14-3776AB?style=for-the-badge&logo=python&logoColor=white)
![ESP32](https://img.shields.io/badge/ESP32-Serial_DAQ-000000?style=for-the-badge)
![scikit-learn](https://img.shields.io/badge/scikit--learn-ML-F7931E?style=for-the-badge)
![Digital Twin](https://img.shields.io/badge/Digital_Twin-Live-1565C0?style=for-the-badge)
![Sustainability](https://img.shields.io/badge/SDG_6-Water-2E7D32?style=for-the-badge)

</div>

## 📌 Overview

**RAFID (رافد)** is a water pipeline monitoring and leak localization prototype. While the long-term vision targets distributed networks with LoRaWAN, synchronization, and cloud telemetry, the current repository implements and benchmarks a **dual-channel short-pipe prototype (27 cm sensor span)** using an ESP32 binary `PIPE` stream, channel gain calibration, ML classification, and a real-time **Digital Twin** viewer.

## 🔄 Why We Shifted From TDOA to Calibrated Energy Ratios

On short spans (27 cm), arrival-time differences (`TDOA`) are easily masked by reflections, mounting variance, and noise. In our benchmark on `pipe27_cal_20261226_161824.json`:
- `time_only_diag` achieved **Fisher (`sb/sw`) = 0.093**.
- `energy_cal_ratio_only` achieved **Fisher (`sb/sw`) = 23.42**.

Therefore, the active pipeline prioritizes **gain-calibrated energy ratios** (with `g_b_to_a` clamped to `0.5`, `-6.02 dB` on the reference session) over pure TDOA[cite: 2].

## 🗂️ Repository Structure

```text
├── firmware/              # ESP32 DAQ firmware (binary PIPE protocol)
├── src/                   # Pipeline & ML benchmarking (ShortPipe27_Pipeline.py)
├── data/                  # Raw & calibrated Excel checkpoints (pipe27_raw_*.xlsx, pipe27_cal_*.xlsx)
├── results/               # Calibration & benchmark summaries (pipe27_cal_20261226_161824.json)
└── docs/                  # Project report (water_leak_detection_report.pdf)
