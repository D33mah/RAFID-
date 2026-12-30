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
