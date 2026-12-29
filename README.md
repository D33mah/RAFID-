# RAFID | رافد

**Smart Sensing for Continuous Monitoring and Water Efficiency**

An IoT-based water-network monitoring and vibration-source localization prototype for HDPE pipelines, developed for the IoThon **Water Efficiency & Security** track.

> **Project status:** Functional local prototype. Controlled laboratory vibration events have been classified and replayed through the local digital-twin dashboard. Real water-leak detection, live end-to-end hardware integration with the web dashboard, and field deployment have not yet been validated.

## 1. Problem

HDPE pipelines attenuate acoustic signals, making hidden water leaks difficult to detect and locate with conventional inspection approaches. Delayed identification can increase water loss, maintenance costs, and unnecessary excavation. RAFID aims to support earlier, non-invasive inspection and more targeted maintenance through fixed sensing and continuous monitoring.

## 2. Proposed Solution

RAFID combines externally mounted acoustic sensing, ESP32-based data acquisition, signal processing, machine learning, and a local digital-twin application. The prototype uses two acoustic channels on an HDPE test span to estimate the zone of a controlled vibration event. Dynamic pressure sensing and field-scale connected sensor nodes are proposed extensions, not validated capabilities of the current prototype.

Potential beneficiaries include water utilities, network operators, and infrastructure maintenance teams.

## 3. System Architecture

### Implemented prototype

```mermaid
flowchart LR
    P["HDPE test span + two piezoelectric channels"] --> E["ESP32: ADC / DMA / trigger"]
    E -. "USB serial; live dashboard validation pending" .-> I["Binary decoder / integration"]
    R["Recorded laboratory Excel data"] --> S["Python signal processing + ML"]
    I --> S
    S --> J["Structured JSON events"]
    J --> A["Local FastAPI server"]
    A -->|"REST + WebSocket"| D["Dashboard + digital twin"]
    F["Illustrative field simulation"] --> A
```

| Layer | Current implementation |
| --- | --- |
| Physical & sensing | HDPE laboratory test span; two acoustic channels, 27 cm apart |
| Edge acquisition | ESP32 firmware, dual-channel ADC with DMA, DC calibration, event triggering, buffered samples and CRC-16 |
| Communication & integration | Binary serial frame decoder and JSON event mapping; USB live path implemented in software, end-to-end test pending |
| Signal processing & intelligence | Python filtering, energy and timing feature analysis, gain calibration and logistic-regression zone classification |
| Application & digital twin | Local FastAPI REST/WebSocket service; browser dashboard with replay, live-input option and clearly labelled field simulation |

### Proposed field architecture

Future work includes dynamic pressure instrumentation, distributed fixed sensor nodes, synchronized clocks (e.g., GNSS/PPS or TCXO where appropriate), wireless communication such as LoRaWAN, and remote ingestion (e.g., MQTT). These choices require validation for underground HDPE installations, connectivity, power, cost and timing. They are not part of the validated local deployment.

## 4. Physical Prototype and Signal Processing

- Channel A (right): GPIO 32; Channel B (left): GPIO 35.
- Nominal sampling rate: 20 kHz per channel; 512 sample pairs per captured event; 64 pre-trigger pairs configured.
- Event-triggered acquisition with DC-baseline calibration, binary framing and CRC-16 payload integrity checking.
- Test-span length: 27 cm between the two sensors.
- Three classification zones: `near_A_right`, `center`, `near_B_left`.
- Signal analysis evaluates calibrated energy patterns and timing-related features. The selected model uses energy-ratio features rather than a physical distance estimate.

Time Difference of Arrival (TDOA) is considered for future localization once acoustic velocity, synchronization and signal quality are independently established. For an ideal straight span of length L and uniform propagation velocity v, with Δt = tB − tA, the position measured from sensor B is (L + vΔt)/2. This physical model is not the current validated localization method.

## 5. Laboratory Results

The experimental dataset contains 60 controlled vibration events (20 per zone). The supplied results compare feature configurations and classifiers.

| Metric | Recorded laboratory result |
| --- | --- |
| Selected model | Logistic regression (`LogReg_C2.0_bal`) |
| Selected feature mode | `energy_cal_ratio_only` |
| Calibration gain (B to A) | 0.5 (−6.02 dB), 20 references |
| Leave-one-out cross-validation accuracy | 100% |
| Leave-one-out macro F1 | 1.00 |
| Repeated stratified cross-validation mean accuracy | 100% |
| Repeated stratified cross-validation standard deviation | 0.00 |
| Fisher separability, selected energy features | 23.417 |
| Fisher separability, timing-only features | 0.093 |

These figures are internal cross-validation results for the provided controlled dataset. They do not establish independent generalization, real-leak detection accuracy, physical localization error, field reliability, or false-alarm performance. Further testing with independent sessions and actual controlled water leaks is required.

See [results.json](results.json), [results.xlsx](results.xlsx) and [data.xlsx](data.xlsx).

## 6. RAFID Local Monitoring Platform

The application layer is a locally hosted functional prototype, not a deployed commercial platform. It processes recorded laboratory samples and displays event-level predictions, signals, source status, and a digital representation of the pipeline.

### Data sources

| Mode | Meaning | Status |
| --- | --- | --- |
| Recorded lab replay | Original samples from the controlled experiment, replayed through the analysis engine | Local dashboard demonstrated |
| Live USB / ESP32 | Acquisition from the serial port using the existing binary protocol | Software path implemented; physical end-to-end dashboard test pending |
| Field simulation | Illustrative larger pipeline-network scenario | Simulated only; not field measurements |

### Application views

- **Overview:** network status, recent vibration events and source indicators.
- **Digital Twin:** 2D/isometric representation of the actual 27 cm test span; displays predicted zones. An illustrative network is available in simulation mode.
- **Signal Analysis:** dual-channel waveforms, spectral and correlation analysis.
- **AI Intelligence:** predicted zone, class score, selected model and laboratory evaluation metrics.
- **Sensor Nodes:** channel and connection information.
- **Alerts & Events:** vibration-event review and source-labelled event history.
- **Analytics & Reports:** session and laboratory result summaries.
- **Maintenance:** prototype inspection and review workflow.
- **Settings:** data-source selection and local connection settings.

The dashboard does not treat model class scores as proof of leakage. Location markers indicate relative zones, not validated centimeter-level locations. Simulated topology and recorded samples are clearly distinguished.

### Platform integration

The Python engine transforms acquired or replayed samples into structured JSON, including source metadata, acquisition and integrity indicators, signal features, prediction, and review alerts. The payload explicitly distinguishes event classification from leak confirmation (e.g., `leak_confirmed: false`); unavailable physical measurements must remain null rather than be invented.

The backend serves the dashboard locally and updates it over REST and WebSocket:

| Endpoint | Purpose |
| --- | --- |
| `GET /api/health` | Server and model readiness |
| `GET /api/model` | Model report |
| `GET /api/state` | Current dashboard state |
| `GET /api/recordings` | Recorded event index |
| `POST /api/mode` | Select data source |
| `POST /api/replay/{index}` | Replay a recorded event |
| `/ws` | WebSocket updates |
| `/docs` | Interactive API documentation |

## 7. Repository Structure

```text
RAFID-/
├── README.md          # Project documentation
├── RAFID_Demo.zip      # Packaged local platform demo
├── firmware.ino        # ESP32 acquisition firmware
├── impact_locator.py   # Laboratory analysis / localization application
├── data.xlsx           # Recorded laboratory data
├── results.xlsx        # Experiment results
└── results.json        # Model and feature evaluation summary
```

The local platform source developed by the team includes:

```text
RAFID/
├── data/
│   ├── data.xlsx
│   └── results.xlsx
├── static/
│   ├── index.html
│   ├── style.css
│   └── app.js
├── rafid_engine.py
├── integration.py
├── server.py
└── requirements.txt
```

## 8. Run the Local Demo (Windows)

1. Download [RAFID_Demo.zip](RAFID_Demo.zip) and extract it.
2. Install Python 3.12 if not already installed.
3. Open PowerShell in the extracted folder containing `server.py`.
4. If the package includes `START_RAFID.bat`, run it; otherwise execute:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe server.py
```

5. Open [http://127.0.0.1:8000](http://127.0.0.1:8000).
6. Select **Recorded lab replay**, choose a recorded event and select **Replay event**. Hardware is not required for replay or simulation.
7. To check the backend, open [http://127.0.0.1:8000/api/health](http://127.0.0.1:8000/api/health).
8. Stop the server with **Ctrl+C** in the terminal when finished.

First-time dependency installation requires internet access. The platform is intended for local use only; it is not configured as a secure public service.

## 9. Technology Stack

- **Hardware:** ESP32, piezoelectric acoustic sensors, HDPE laboratory test span.
- **Embedded:** Arduino/C++, ESP32 ADC continuous DMA.
- **Processing & ML:** Python, NumPy, SciPy, pandas, scikit-learn.
- **Integration:** PySerial, structured JSON, FastAPI, Uvicorn, REST, WebSocket.
- **Frontend:** HTML, CSS, JavaScript; local digital-twin visualization.

## 10. Expected Impact and Feasibility

RAFID aims to reduce the time needed to investigate suspicious events, support targeted inspection, and ultimately reduce avoidable water loss and excavation costs. These are intended benefits, not measured savings.

The next feasibility stage will estimate node hardware and installation costs, maintenance and calibration requirements, power and communication needs, and a water-utility pilot business model. Expected water and cost savings will be calculated using explicitly stated assumptions and evaluated against measured pilot performance.

## 11. Roadmap

### Before the hackathon demonstration

- Validate the complete ESP32 → USB → analysis → JSON → dashboard workflow.
- Record an end-to-end demo and retain recorded replay as a clearly labelled fallback.
- Test independent vibration events and document misclassifications and limitations.
- Finalize the as-built architecture diagram, hardware bill of materials, feasibility study, and pitch deck.

### Beyond the hackathon

- Validate against actual controlled leaks and non-leak disturbances across different pressures, distances and HDPE configurations.
- Evaluate dynamic pressure sensing, sensor synchronization, and practical TDOA localization.
- Test wireless connectivity, data reliability, energy use, and field-scale deployment.
- Develop persistent event storage and production-grade security appropriate to a utility pilot.

## 12. Project Team

- [D33mah](https://github.com/D33mah)
- [aishaabdullh1169-crypto](https://github.com/aishaabdullh1169-crypto)
- [norah-135](https://github.com/norah-135)

**RAFID | رافد — Smart Sensing for Continuous Monitoring and Water Efficiency**
