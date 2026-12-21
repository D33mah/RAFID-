
<div align="center">

# 💧 RAFID | رافد

### Listening to Leaks. Locating Every Drop.

![IoT](https://img.shields.io/badge/IoT-0078D4?style=for-the-badge)
![LoRaWAN](https://img.shields.io/badge/LoRaWAN-00695C?style=for-the-badge)
![Fog Computing](https://img.shields.io/badge/Fog_Computing-607D8B?style=for-the-badge)
![TDOA](https://img.shields.io/badge/TDOA-673AB7?style=for-the-badge)
![Digital Twin](https://img.shields.io/badge/Digital_Twin-1565C0?style=for-the-badge)
![MQTT](https://img.shields.io/badge/MQTT-660066?style=for-the-badge&logo=mqtt)
![Signal Processing](https://img.shields.io/badge/Signal_Processing-FF9800?style=for-the-badge)
![Sustainability](https://img.shields.io/badge/Sustainability-2E7D32?style=for-the-badge)

**Intelligent Water Leak Detection and Localization System**

</div>

---

## 📑 Table of Contents

- [Project Overview](#-project-overview)
- [Problem Statement](#-problem-statement)
- [Proposed Solution](#-proposed-solution)
- [Project Objectives](#-project-objectives)
- [Key Features](#-key-features)
- [System Architecture](#-system-architecture)
- [How It Works](#-how-it-works)
- [Leak Localization Algorithm](#-leak-localization-algorithm)
- [Core Technologies](#-core-technologies)
- [Digital Twin and Dashboard](#-digital-twin-and-dashboard)
- [Technical Innovation](#-technical-innovation)
- [Performance Evaluation](#-performance-evaluation)
- [Expected Impact](#-expected-impact)
- [Saudi Vision 2030](#-saudi-vision-2030)
- [Target Beneficiaries](#-target-beneficiaries)
- [Future Development](#-future-development)
- [Team RAFID](#-team-rafid)

---

## 📖 Project Overview

RAFID is an intelligent IoT-based water leak detection and localization system designed specifically for High-Density Polyethylene (HDPE) water distribution pipelines.

The system integrates acoustic sensing, dynamic pressure monitoring, precise time synchronization, LoRaWAN communication, fog computing, cloud services, and Digital Twin technology to continuously monitor water infrastructure and identify hidden water leaks.

Using advanced digital signal processing and Time Difference of Arrival (TDOA), RAFID estimates the physical location of leakage events and delivers actionable insights through a centralized monitoring dashboard.

RAFID aims to transform conventional water distribution networks into intelligent, proactive, and sustainable infrastructure.

---

## 🚨 Problem Statement

Water leakage in HDPE pipeline networks represents a significant environmental, economic, and operational challenge.

Unlike metallic pipelines, HDPE materials strongly attenuate acoustic signals, making conventional acoustic leak detection methods less effective, particularly in underground and non-visible environments.

### Main Challenges

- High acoustic signal attenuation in HDPE pipelines.
- Hidden underground water leakage.
- Difficulty in accurately locating leakage events.
- Delayed detection and maintenance response.
- Significant water and economic losses.
- Unnecessary excavation and maintenance costs.
- Dependence on periodic manual inspections.
- Limited continuous network monitoring.

These challenges highlight the need for an intelligent, continuous, and scalable water network monitoring solution.

---

## 💡 Proposed Solution

RAFID introduces a distributed IoT monitoring architecture based on fixed sensor nodes installed at accessible points along water distribution pipelines.

The field nodes capture leak-induced acoustic vibrations and timestamp detected signals using precise GNSS/PPS synchronization supported by TCXO technology.

Encrypted, timestamped event packets are transmitted through a low-power, long-range LoRaWAN network to a gateway connected to a Fog Processing Unit.

The fog processing engine performs signal filtering, packet matching, anomaly verification, cross-correlation, and TDOA-based leak localization.

Verified leakage events are transmitted to a cloud platform, where they are stored, analyzed, and visualized through an interactive Digital Twin dashboard.

The system is designed to minimize pipeline modifications and avoid unnecessary interruptions to water supply.

---

## 🎯 Project Objectives

- Detect hidden water leakage at an early stage.
- Estimate leak locations within HDPE pipeline networks.
- Enable continuous and automated network monitoring.
- Establish precise synchronization between distributed sensor nodes.
- Reduce communication overhead through fog computing.
- Enable low-power and long-range IoT communication.
- Provide real-time leakage alerts and visualization.
- Reduce water loss and unnecessary excavation.
- Support data-driven maintenance decisions.
- Promote sustainable water resource management.

---

## ✨ Key Features

| Feature | Description |
|---|---|
| Continuous Monitoring | Continuous surveillance of water distribution networks. |
| Acoustic Sensing | Detection of leak-induced vibrations using piezoelectric sensors or hydrophones. |
| Multi-Sensor Approach | Combining acoustic and complementary dynamic pressure measurements. |
| GNSS/PPS Synchronization | Providing a precise time reference for distributed detection nodes. |
| TCXO Technology | Supporting stable local clock operation and timestamping. |
| LoRaWAN Connectivity | Low-power, long-range wireless communication. |
| Encrypted Communication | Secure transmission of timestamped sensor event packets. |
| Fog Computing | Local event processing and anomaly verification near the network edge. |
| TDOA Localization | Estimating leak positions using differences in signal arrival times. |
| Cloud Integration | Centralized event storage, device management, and monitoring services. |
| Digital Twin | 2D or 3D visualization of the physical water distribution network. |
| Automated Alerts | Notifications for verified leakage events. |
| Scalability | Modular architecture designed for large water distribution networks. |

---

## 🏗️ System Architecture

RAFID follows a five-layer field deployment architecture designed to connect physical sensing infrastructure with intelligent processing, cloud services, and Digital Twin applications.

### Architecture Layers

| Layer | Main Components | Responsibility |
|---|---|---|
| Application and Digital Twin Layer | Digital Twin, Dashboard, Alerts | Visualization and decision support |
| Cloud Layer | MQTT, REST API, Time-Series Database | Data ingestion, storage, and management |
| Network and Fog Processing Layer | LoRaWAN Gateway, Fog Computing Unit | Signal analysis and leak localization |
| Connectivity Layer | LoRaWAN Wireless Communication | Secure transmission of sensor event packets |
| Physical Layer | Detection Nodes, Sensors, GNSS/PPS, TCXO | Data acquisition and precise timestamping |

### Architecture Diagram

```mermaid
flowchart BT

    subgraph L1["1. Physical Layer"]
        PIPE["HDPE Water Pipeline"]
        LEAK["Acoustic Leak Event"]
        A["Detection Node A"]
        B["Detection Node B"]
        TIME["GNSS/PPS and TCXO"]

        PIPE --- LEAK
        LEAK --> A
        LEAK --> B
        TIME --> A
        TIME --> B
    end

    subgraph L2["2. Connectivity Layer"]
        PA["Encrypted Timestamped Packet A"]
        PB["Encrypted Timestamped Packet B"]
        LORA["LoRaWAN Uplink"]

        A --> PA
        B --> PB
        PA --> LORA
        PB --> LORA
    end

    subgraph L3["3. Network and Fog Processing Layer"]
        GW["LoRaWAN Gateway"]
        FOG["Fog Computing Unit"]
        DSP["Signal Filtering and Anomaly Verification"]
        SYNC["Packet Matching and Time Synchronization"]
        TDOA["Cross-Correlation and TDOA"]
        LOC["Leak Position Estimation"]
        JSON["Edge Alert and JSON Event Report"]

        LORA --> GW
        GW --> FOG
        FOG --> DSP
        DSP --> SYNC
        SYNC --> TDOA
        TDOA --> LOC
        LOC --> JSON
    end

    subgraph L4["4. Cloud Layer"]
        HUB["IoT Ingestion Hub - MQTT / REST API"]
        DB["Time-Series Database and Event Logs"]
        DM["Data Storage and Device Management"]
        ALERT["Notification and Alert Engine"]

        JSON --> HUB
        HUB --> DB
        HUB --> DM
        HUB --> ALERT
    end

    subgraph L5["5. Application and Digital Twin Layer"]
        DASH["RAFID Smart Dashboard"]
        TWIN["2D / 3D Digital Twin"]
        MAP["Leak Location Visualization"]
        WAVE["Waveforms and Cross-Correlation"]
        NOTIFY["Real-Time Alerts"]

        DB --> DASH
        DM --> DASH
        ALERT --> DASH
        DASH --> TWIN
        DASH --> MAP
        DASH --> WAVE
        DASH --> NOTIFY
    end
```

---

### Layer 1 — Physical Layer

The Physical Layer represents the field sensing infrastructure deployed along the water distribution network.

It consists of fixed detection nodes installed at accessible pipeline chambers or valves.

#### Main Components

- Detection Node A.
- Detection Node B.
- Piezoelectric vibration sensors.
- Hydrophones as an alternative acoustic sensing option.
- Embedded processing units.
- GNSS/PPS synchronization modules.
- Temperature-Compensated Crystal Oscillators (TCXO).
- Wireless communication modules.

When a leakage event occurs, acoustic waves propagate through the pipeline and reach the detection nodes at different times.

Each node records the detected event and assigns a precise timestamp:

- Node A records timestamp `tA`.
- Node B records timestamp `tB`.

These timestamps provide the foundation for TDOA-based leak localization.

Dynamic pressure sensing may provide complementary measurements to support leakage verification.

---

### Layer 2 — Connectivity Layer

The Connectivity Layer enables communication between distributed detection nodes and the network gateway.

RAFID uses LoRaWAN technology to support low-power and long-range wireless communication.

#### Main Responsibilities

- Wireless transmission of detected events.
- Transmission of precise timestamps.
- Encrypted data communication.
- Low-power network connectivity.
- Long-range communication between field nodes and gateways.

Each detection node transmits an encrypted, timestamped event packet containing the information required for further processing.

To accommodate LoRaWAN bandwidth limitations, the system is designed to prioritize compact event data and extracted signal features rather than continuous raw acoustic streams.

---

### Layer 3 — Network and Fog Processing Layer

The Network and Fog Processing Layer represents the main computational intelligence of RAFID.

A LoRaWAN gateway receives the transmitted packets and forwards the application data through the appropriate network services to a Fog Computing Unit.

The fog processing engine performs local signal analysis and leak localization before forwarding verified results to the cloud.

#### Main Processing Operations

- Packet reception and matching.
- Timestamp alignment.
- Digital signal filtering.
- Noise reduction.
- Anomaly verification.
- Cross-correlation analysis.
- Time Difference of Arrival calculation.
- Leak position estimation.
- Edge alert generation.
- JSON event report generation.

By processing leakage events closer to the field infrastructure, RAFID aims to reduce cloud processing overhead and improve response time.

---

### Layer 4 — Cloud Layer

The Cloud Layer provides centralized infrastructure for data ingestion, storage, device management, and event distribution.

#### Main Components

| Component | Function |
|---|---|
| IoT Ingestion Hub | Receives processed events through MQTT or REST API. |
| Time-Series Database | Stores timestamped measurements and historical events. |
| Event Logs | Maintains records of detected leakage events. |
| Data Storage | Stores network and monitoring information. |
| Device Management | Manages distributed detection nodes. |
| Notification Engine | Generates and distributes leakage alerts. |

The cloud platform connects the fog processing infrastructure with the application and Digital Twin layer.

---

### Layer 5 — Application and Digital Twin Layer

The Application Layer provides a centralized interface for water network operators and maintenance teams.

A Digital Twin represents the physical water distribution network through an interactive 2D or 3D visualization.

#### Main Capabilities

- Water distribution network visualization.
- Detection node status monitoring.
- Active leak identification.
- Estimated leak location visualization.
- Distance from a reference detection node.
- Acoustic waveform visualization.
- Cross-correlation visualization.
- Historical leakage event tracking.
- Real-time alerts and notifications.
- Maintenance decision support.

This layer transforms processed technical data into actionable operational insights.

---

## ⚙️ How It Works

### Step 1 — Acoustic Leak Generation

A water leakage event generates acoustic vibrations that propagate through the pipeline.

### Step 2 — Event Detection

Detection Node A and Detection Node B capture the leak-induced acoustic signals.

### Step 3 — Precise Timestamping

GNSS/PPS and TCXO technologies provide a stable timing reference for recording signal arrival timestamps.

### Step 4 — Wireless Transmission

The detection nodes transmit encrypted, timestamped event packets through the LoRaWAN network.

### Step 5 — Gateway Reception

The LoRaWAN gateway receives the packets and forwards the event data for fog processing.

### Step 6 — Signal Processing

The Fog Computing Unit performs digital filtering, anomaly verification, packet matching, and cross-correlation when suitable signal data is available.

### Step 7 — Leak Localization

The TDOA engine calculates the difference between signal arrival times and estimates the physical leak location.

### Step 8 — Cloud Integration

Verified leakage events are converted into structured JSON reports and transmitted to the cloud platform.

### Step 9 — Digital Twin Visualization

The estimated leak location is displayed on the Digital Twin dashboard.

### Step 10 — Alert Generation

Maintenance teams receive actionable notifications containing the estimated leakage location and relevant event information.

---

## 📐 Leak Localization Algorithm

RAFID uses Time Difference of Arrival (TDOA) to estimate the location of leakage events between two detection nodes.

### Time Difference of Arrival

The difference between signal arrival timestamps is calculated as:

$$
\Delta t = t_B - t_A
$$

Where:

- `tA`: Signal arrival time at Detection Node A.
- `tB`: Signal arrival time at Detection Node B.
- `Δt`: Difference between the two arrival times.

### Leak Position Estimation

The estimated leak position is calculated using:

$$
d = \frac{L + v\Delta t}{2}
$$

Where:

| Parameter | Description |
|---|---|
| d | Estimated distance from Detection Node B |
| L | Distance between Detection Node A and Node B |
| v | Effective acoustic wave propagation velocity |
| Δt | Time difference between signal arrival timestamps |

To express the estimated distance from Detection Node A:

$$
d_A = \frac{L - v\Delta t}{2}
$$

These equations assume that the leak is located between the two detection nodes and that the effective propagation velocity is known.

### Physical Localization Model

```text
Detection Node A                              Detection Node B
       |                                             |
       |---------- dA -------- X -------- dB --------|
                               |
                          Acoustic Leak

       |--------------------- L ---------------------|

Arrival Time: tA                       Arrival Time: tB
```

### Cross-Correlation

Cross-correlation can be used to estimate the relative time delay between acoustic signals captured by the two detection nodes.

Combined with precise synchronization and calibrated propagation velocity, it supports TDOA-based leak localization.

The effective acoustic propagation velocity must be calibrated according to pipeline material, diameter, wall thickness, and operating conditions.

---

## 🛠️ Core Technologies

### Hardware and Sensing

- Piezoelectric Vibration Sensors
- Hydrophones
- Dynamic Pressure Sensors
- Embedded Microcontrollers
- GNSS/PPS Modules
- Temperature-Compensated Crystal Oscillators (TCXO)
- Fixed IoT Detection Nodes

### Wireless Communication

- Internet of Things (IoT)
- LoRaWAN
- Radio Frequency Communication
- Encrypted Event Transmission
- Low-Power Wireless Networking

### Signal Processing

- Digital Signal Processing (DSP)
- Digital Filtering
- Noise Reduction
- Fast Fourier Transform (FFT)
- Cross-Correlation
- Time Difference of Arrival (TDOA)
- Anomaly Verification

### Computing Infrastructure

- Edge Computing
- Fog Computing
- Cloud Computing
- Distributed Event Processing
- JSON Event Reports

### Cloud and Data Management

- MQTT
- REST API
- Time-Series Databases
- Event Logging
- IoT Device Management
- Notification and Alert Engines

### Application and Visualization

- Digital Twin Technology
- 2D / 3D Network Visualization
- Real-Time Monitoring Dashboard
- Acoustic Waveform Visualization
- Leak Location Mapping
- Data Analytics

---

## 🖥️ Digital Twin and Dashboard

The RAFID Digital Twin provides a virtual representation of the physical water distribution infrastructure.

It enables operators to monitor pipeline conditions, identify potential leakage events, and visualize their estimated physical locations.

### Dashboard Modules

| Module | Function |
|---|---|
| Network Overview | Displays the monitored water distribution network. |
| Digital Twin | Provides a virtual representation of pipeline infrastructure. |
| Sensor Monitoring | Displays detection node status and connectivity. |
| Leak Localization | Visualizes estimated leakage positions. |
| Signal Analysis | Displays acoustic waveforms and cross-correlation results. |
| Event History | Stores historical leakage events. |
| Alert Center | Displays active warnings and notifications. |
| Device Management | Supports monitoring and management of field nodes. |

The dashboard aims to reduce the gap between leakage detection and maintenance response by providing clear, actionable information.

---

## 🔬 Technical Innovation

RAFID introduces an integrated approach to water leak detection in acoustically challenging HDPE pipeline networks.

Its proposed technical innovations include:

### 01 — HDPE-Oriented Acoustic Monitoring

A sensing and signal processing approach designed to address acoustic attenuation in plastic pipelines.

### 02 — Precise Time Synchronization

GNSS/PPS and TCXO technologies support accurate timestamping across distributed detection nodes.

### 03 — TDOA-Based Leak Localization

Leak locations are estimated using the difference between acoustic signal arrival times.

### 04 — Low-Power LoRaWAN Infrastructure

Distributed field nodes communicate through a low-power, long-range wireless network.

### 05 — Distributed Fog Intelligence

Leakage verification and localization are performed closer to the field infrastructure rather than relying entirely on centralized cloud processing.

### 06 — Digital Twin Integration

A virtual representation of the water network transforms detected events into spatially meaningful maintenance information.

### 07 — Continuous Monitoring

Fixed detection nodes support continuous network surveillance instead of relying exclusively on periodic manual inspections.

---

## 📊 Performance Evaluation

The proposed RAFID system can be evaluated using the following performance metrics:

| Metric | Evaluation Purpose |
|---|---|
| Detection Accuracy | Measures overall leakage detection performance. |
| Precision | Measures the reliability of generated leakage alerts. |
| Recall | Measures the ability to detect actual leakage events. |
| F1-Score | Evaluates the balance between precision and recall. |
| False Alarm Rate | Measures the frequency of incorrect alerts. |
| Localization Error | Measures the difference between actual and estimated leak locations. |
| Synchronization Error | Measures timestamp alignment accuracy between nodes. |
| Detection Latency | Measures the time required to detect a leakage event. |
| End-to-End Latency | Measures the time from event detection to dashboard notification. |
| Packet Delivery Ratio | Evaluates LoRaWAN communication reliability. |
| Energy Consumption | Evaluates field node power efficiency. |
| Signal-to-Noise Ratio | Evaluates acoustic signal quality. |
| Communication Range | Evaluates wireless coverage between nodes and gateways. |

Actual performance results will depend on prototype implementation, calibration, and controlled field testing.

---

## 🌍 Expected Impact

### Environmental Impact

- Reduce water waste.
- Support water resource conservation.
- Promote sustainable water management.
- Improve water distribution efficiency.

### Economic Impact

- Reduce financial losses caused by undetected leakage.
- Minimize unnecessary excavation.
- Reduce inspection and maintenance costs.
- Improve infrastructure resource allocation.

### Operational Impact

- Enable faster leakage detection.
- Improve maintenance response time.
- Support continuous infrastructure monitoring.
- Enable data-driven maintenance decisions.
- Reduce dependence on periodic manual inspections.

### Technological Impact

- Promote intelligent water infrastructure.
- Support IoT adoption in utility networks.
- Enable distributed processing architectures.
- Encourage Digital Twin adoption in water management.

---

## 🇸🇦 Saudi Vision 2030

RAFID aligns with the objectives of Saudi Vision 2030 by supporting:

- Water resource sustainability.
- Environmental protection.
- Digital transformation.
- Smart city development.
- Infrastructure modernization.
- Operational efficiency.
- Adoption of emerging technologies.

### Sustainable Development Goals

RAFID also contributes to the following United Nations Sustainable Development Goals:

| SDG | Contribution |
|---|---|
| SDG 6 — Clean Water and Sanitation | Reducing water loss and improving water management. |
| SDG 9 — Industry, Innovation and Infrastructure | Supporting intelligent and resilient infrastructure. |
| SDG 11 — Sustainable Cities and Communities | Enabling smarter urban utility networks. |
| SDG 12 — Responsible Consumption and Production | Promoting efficient use of water resources. |

---

## 🏢 Target Beneficiaries

- Water Utility Companies
- Water Distribution Network Operators
- Municipalities
- Smart City Operators
- Industrial Facilities
- Infrastructure Management Organizations
- Environmental and Sustainability Organizations
- Maintenance and Asset Management Teams

---

## 🚀 Future Development

- Machine learning-based leak classification.
- Adaptive digital signal filtering.
- Automatic acoustic propagation velocity calibration.
- Advanced multi-sensor data fusion.
- Enhanced time synchronization techniques.
- Underground wireless communication optimization.
- Energy-efficient field node development.
- GIS-based water network integration.
- Advanced 3D Digital Twin visualization.
- Predictive maintenance analytics.
- Integration with existing water management platforms.
- Large-scale field testing and validation.

---

## 👥 Team RAFID

<div align="center">

| [D33mah](https://github.com/D33mah) | [aishaabdullh1169-crypto](https://github.com/aishaabdullh1169-crypto) | [norah-135](https://github.com/norah-135) |
|:---:|:---:|:---:|
| [<img src="https://github.com/D33mah.png" width="100px" alt="D33mah">](https://github.com/D33mah) | [<img src="https://github.com/aishaabdullh1169-crypto.png" width="100px" alt="aishaabdullh1169-crypto">](https://github.com/aishaabdullh1169-crypto) | [<img src="https://github.com/norah-135.png" width="100px" alt="norah-135">](https://github.com/norah-135) |
| Project Team Member | Project Team Member | Project Team Member |

</div>

---

## 💧 Our Vision

A future where every drop of water is valued, every hidden leak can be detected, and water infrastructure becomes smarter, more resilient, and more sustainable.

---

<div align="center">

# RAFID | رافد

**Listening to Leaks. Locating Every Drop.**

**نسمع التسرب، ونحدد موقعه.**

*Smart Technology for a Sustainable Water Future.*

</div>
