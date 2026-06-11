# IoT Vehicle Tracker & Theft Prevention System
## Hardware Pin Connections & Wiring Diagram Guide

This document explains the hardware configuration and pin connections between the **ESP32 microcontroller**, the **NEO-6M GPS module**, the **Relay module**, and local signaling peripherals (Buzzer/LED).

---

## 1. Complete Pin Wiring Mapping Table

| Component | Component Pin | ESP32 GPIO / Pin | Connection Wire Color (Recommended) | Description |
| :--- | :--- | :--- | :--- | :--- |
| **NEO-6M GPS** | VCC | 3.3V | Red | Power supply for GPS receiver (range 2.7V - 3.6V) |
| **NEO-6M GPS** | GND | GND | Black | Ground reference |
| **NEO-6M GPS** | TX | GPIO 16 (RX2) | Yellow / Orange | Transmits serial NMEA sentences to ESP32 |
| **NEO-6M GPS** | RX | GPIO 17 (TX2) | Green | Receives configuration commands from ESP32 |
| **5V Relay Module**| VCC | 5V / VIN | Red | Power supply for relay coil (needs stable 5V) |
| **5V Relay Module**| GND | GND | Black | Ground reference |
| **5V Relay Module**| IN | GPIO 25 | Brown | Control trigger (High = Engine Active, Low = Cutoff) |
| **Active Buzzer** | Positive (+) | GPIO 26 | Blue | High level sounds alarm, Low level silent |
| **Active Buzzer** | Negative (-) | GND | Black | Ground reference |
| **Status LED** | Anode (+) | GPIO 27 | Gray | Positive logic control through a 220Ω resistor |
| **Status LED** | Cathode (-) | GND | Black | Ground reference |

---

## 2. In-Depth Pin Connection Explanations

### A. NEO-6M GPS Module Interfacing
The NEO-6M GPS module communicates with microcontrollers using standard asynchronous serial UART protocol. 
- We use the ESP32's secondary hardware serial port (**UART2**). This avoids using `SoftwareSerial` (which is CPU-intensive and causes timing jitters on ESP32) and keeps the primary `Serial` (UART0 on GPIO 1 and 3) free for debugging and uploading firmware via USB.
- The ESP32 RX2 pin (**GPIO 16**) is connected to the GPS TX pin, and TX2 (**GPIO 17**) is connected to the GPS RX pin.
- **Note on Voltage**: The NEO-6M core chip operates at 3.3V. Interfacing its TX/RX directly with the ESP32 (which also uses 3.3V logic levels) is completely safe and does not require logic level shifters.

### B. 5V Relay Module (Engine Immobilizer Circuit)
The relay acts as a remote ignition cutoff switch.
- The control input (IN) is connected to **GPIO 25**.
- In the vehicle, the positive ignition coil supply line (which goes from the key switch to the spark plug or ECU ignition system) is cut.
- One end of the cut ignition line connects to the relay's **Common (COM)** contact, and the other end connects to the **Normally Closed (NC)** contact.
- **Immobilization Logic**: Under normal conditions, GPIO 25 is driven HIGH, keeping the NC contact closed, allowing current to flow to the ignition, and letting the vehicle start. When a `LOCK` command is received or theft is detected, the ESP32 drives GPIO 25 LOW, activating the relay, which pulls the contact to Normally Open (NO), breaking the ignition circuit and instantly disabling the engine.

### C. Active Piezo Buzzer & LED Indicator (Local Alarm)
- **Active Buzzer (GPIO 26)**: We select an active buzzer module (which contains its own built-in oscillator) so the ESP32 only needs to drive the pin HIGH to sound the alarm, rather than generating a tone frequency via code.
- **Indicator LED (GPIO 27)**: Connected through a 220 Ohm current-limiting resistor to prevent burning out the LED or drawing excessive current from the ESP32 GPIO pin (which has a safe output limit of 12mA).
- **Behavior**: Solid ON indicates a healthy state. Slow blinking indicates Wi-Fi searching. Rapid, alternating oscillation indicates a theft alarm.

---

## 3. Power Supply & Vehicle Battery Integration

A vehicle battery supplies a nominal 12V (or 24V in commercial trucks), which is highly unstable and contains voltage spikes (alternator load dumps).
- **Regulated Conversion**: We use an **LM2596 DC-DC buck converter** to step down the 12V/24V battery supply to a regulated, smooth 5.0V.
- **ESP32 Powering**: The 5.0V output of the buck converter connects directly to the **VIN (or 5V)** pin on the ESP32, which goes through the onboard AMS1117 regulator to provide 3.3V to the chip.
- **Relay Powering**: The relay coil draws significant current (around 70mA) when activated. It must be powered directly from the 5.0V output of the buck converter rather than the ESP32's 3.3V pin to avoid overloading the ESP32's onboard regulator and causing spontaneous resets.
- **Protection**: A **1A inline fuse** is placed between the positive terminal of the vehicle battery and the input of the buck converter to protect the system from short circuits.

---

## 4. Visual Connections Guide
A schematic block diagram illustrating this connection mapping is saved under [circuit_diagram.png](file:///c:/IOT%20EDC/Vehicle%20Tracking%20and%20Theft%20Prevention/circuit_diagram/circuit_diagram.png).
