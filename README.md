# IoT Vehicle Tracking & Theft Prevention System

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Platform: ESP32](https://img.shields.io/badge/Platform-ESP32-blue.svg)](https://www.espressif.com/en/products/socs/esp32)
[![Language: Python](https://img.shields.io/badge/Language-Python-green.svg)](https://www.python.org/)
[![UI: Streamlit](https://img.shields.io/badge/UI-Streamlit-red.svg)](https://streamlit.io/)

A complete, production-grade IoT-enabled vehicle telematics and anti-theft security system. This project features a dual-implementation model:
1. **Physical Hardware Implementation**: ESP32 microcontroller, NEO-6M GPS receiver, and remote relay ignition control over MQTT.
2. **Interactive Virtual Simulation**: A Python-based simulation engine representing multiple vehicle behaviors, visualized on a web-based Streamlit dashboard with interactive Folium maps, speed charts, and automated PDF report generation.

---

## 📁 Repository Folder Structure

```text
IoT-Vehicle-Tracking-Theft-Prevention-System/
├── arduino_code/
│   └── vehicle_tracker/
│       └── vehicle_tracker.ino      # ESP32 C++ firmware sketch (Wi-Fi, MQTT, Relay)
├── python_simulation/
│   ├── gps_reader.py                # Telemetry scenario generator (Normal, Parked, Stolen, Breach)
│   ├── geofence.py                  # Geofence boundary engine (500m radius checker)
│   ├── theft_detector.py            # Security status evaluation logic
│   ├── alerts.py                    # Alert formatting and logging module
│   ├── logger.py                    # CSV telemetry logger
│   └── report_generator.py          # Programmatic PDF report compiler (ReportLab)
├── dashboard/
│   └── app.py                       # Streamlit web application (Map, charts, controls)
├── data/
│   ├── gps_data.csv                 # Generated baseline GPS coordinates
│   └── vehicle_control.json         # Simulated engine lock state exchange file
├── outputs/
│   ├── location_log.csv             # Telemetry logging outputs
│   └── vehicle_report.pdf           # Programmatically compiled PDF report
├── circuit_diagram/
│   ├── circuit_diagram.png          # Hardware wiring connection diagram
│   └── README.md                    # In-depth pin wiring explanation guide
├── images/
│   └── circuit_diagram.png          # Duplicate image asset for markdown rendering
├── docs/
│   └── project_documentation.md     # In-depth theoretical and industry relevance docs
├── requirements.txt                 # Python libraries list
├── main.py                          # CLI simulation entry point
└── LICENSE                          # MIT License file
```

---

## 🚨 Problem Statement & Industry Relevance

### The Problem
Vehicle theft is a multi-billion dollar problem globally. Traditional vehicle alarms are local (can be ignored) and lack tracking capabilities. On the other hand, commercial vehicle tracking units can be expensive, rely on proprietary software, and lack active countermeasures like remote engine immobilization.

### Industry Relevance
Modern fleet operators (e.g., DHL, FedEx), rideshare giants (e.g., Uber, Ola), and public transport networks rely heavily on telematics. Real-time location tracking enables route optimization (saving up to 25% in fuel costs), geofencing secures assets inside construction yards or school bus routes, and remote engine cutoff circuits allow recovery of stolen assets. This project mirrors these industry standards.

---

## 🛠️ System Architecture

The system operates on an edge-to-cloud structure, reading coordinates from space-based satellites and transmitting them over networks to a dashboard where active command signals are returned.

```text
  [GPS Satellites] 
        │ (Radio Signals)
        ▼
  [NEO-6M GPS Module]
        │ (NMEA Data over Serial RX2/TX2)
        ▼
  [ESP32 Microcontroller (Edge Node)] <─── [Relay Immobilizer / Buzzer / LED]
        │ (Wi-Fi & MQTT Payload JSON)
        ▼
  [Cloud Broker / Simulation Engine]
        │ (Geofence Distance Evaluation)
        ▼
  [Streamlit Dashboard / PDF Reports] ─── (Send Lock/Unlock Command) ───► ESP32 Relay
```

---

## 🔌 Hardware Wiring Connections

For a detailed schematic diagram, refer to [circuit_diagram/README.md](file:///c:/IOT%20EDC/Vehicle%20Tracking%20and%20Theft%20Prevention/circuit_diagram/README.md).

![Circuit Connections](file:///c:/IOT%20EDC/Vehicle%20Tracking%20and%20Theft%20Prevention/circuit_diagram/circuit_diagram.png)

### Pin Mapping Overview:
- **NEO-6M GPS**: TX → GPIO 16 (RX2), RX → GPIO 17 (TX2), VCC → 3.3V, GND → GND.
- **Relay Module (COM / NC)**: IN → GPIO 25, VCC → 5V (Buck Converter), GND → GND.
- **Active Buzzer**: Positive (+) → GPIO 26, Negative (-) → GND.
- **Status Indicator LED**: Anode (+) → GPIO 27 (via 220Ω resistor), Cathode (-) → GND.
- **Power supply**: 12V Car Battery → LM2596 Buck Converter (Regulated 5V output) → ESP32 VIN & Relay VCC.

---

## 🚀 Virtual Simulation Setup & Execution

You can run the full system simulation on your computer without hardware. The simulation engine reproduces the exact telemetry paths of a moving vehicle under various conditions.

### Prerequisites
Make sure Python 3.9+ is installed.

### 1. Installation
Clone the repository and install the dependencies:
```bash
# Navigate to the project directory
cd "Vehicle Tracking and Theft Prevention"

# Install required dependencies
pip install -r requirements.txt
```

### 2. Run via Command-Line Interface (CLI)
You can run the interactive simulation CLI to log coordinates and compile PDF reports:
```bash
# Start the simulation runner
python main.py
```
You will be prompted to select one of the following scenarios:
- **Normal**: Vehicle moves randomly inside the 500m safe zone (Status: SAFE).
- **Parked**: Vehicle remains parked.
- **Stolen**: Vehicle lock is set to `LOCKED` (toggled in config) but it is moved, triggering theft alarms.
- **Geofence Breach**: Vehicle is driven far away outside the 500m safe boundary.

Alternatively, execute a scenario directly with command-line arguments:
```bash
python main.py --scenario Stolen --steps 15 --locked
```

### 3. Run the Interactive Streamlit Web Dashboard
For a premium, visual dashboard experience:
```bash
streamlit run dashboard/app.py
```
This opens a web dashboard in your browser (`http://localhost:8501`), featuring:
- **Map Viewer**: Displays the safe zone (green circle), simulated route (indigo line), and vehicle pin.
- **Engine Control Center**: Click the button to toggle the simulated engine ignition relay lock.
- **Simulation Launcher**: Select a scenario directly from the UI and run the simulator.
- **Real-Time Analytics**: Visualizes speed trends in Plotly line graphs.
- **Report Downloads**: Download the raw telemetry CSV log or the professionally styled PDF report.

---

## 📊 Sample Output (PDF Report Layout)

The programmatically generated PDF report (`outputs/vehicle_report.pdf`) contains:
- **Summary Metrics Table**: Total points logged, average speed, geofence violations, and final position.
- **Detailed Coordinate Log**: Listing exact timestamps, latitude, longitude, speed, and security status.
- **Visual Color-coding**: Violations and theft statuses are colored in light red, geofence exits in orange, and normal tracking in white/grey.

---

## 🎓 Placement & Interview Preparation

Here are the top 10 interview questions and answers prepared specifically to help you explain this project to placement recruiters:

### 1. Project Explanation.
**Answer:** 
"I developed an IoT-based Vehicle Tracking & Theft Prevention System designed to monitor a vehicle’s geographical coordinates in real time and prevent unauthorized theft. The system uses an ESP32 edge node interfaced with a NEO-6M GPS module to read GPS data (latitude, longitude, speed) and transmit it to a dashboard. It includes a virtual geofence engine that checks if the vehicle remains within a safe radius (e.g., 500 meters). If the vehicle moves while the engine is set to 'Locked' status, or exits the safe zone, it flags a theft alarm, triggers local sirens, and sends alerts to the owner. It also features a remote command listener that can actuate an ignition cutoff relay to immobilize the engine remotely."

---
## Author 
**SHRAVANI HANDE**
---

## 📄 License
This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
