/*
 * IoT Vehicle Tracking & Theft Prevention System
 * Target Board: ESP32 Dev Module
 * 
 * Hardware Connections:
 * 1. NEO-6M GPS Module:
 *    - VCC -> 3.3V (or 5V if supported by module regulator)
 *    - GND -> GND
 *    - TX  -> GPIO 16 (ESP32 RX2)
 *    - RX  -> GPIO 17 (ESP32 TX2)
 * 2. 5V Relay Module (Ignition Cutoff):
 *    - VCC -> 5V
 *    - GND -> GND
 *    - IN  -> GPIO 25 (Active Low or Active High depending on module)
 * 3. Active Piezo Buzzer (Theft Alarm):
 *    - Pos (+) -> GPIO 26
 *    - Neg (-) -> GND
 * 4. Status Indicator LED:
 *    - Anode (+) -> GPIO 27 (through 220 Ohm resistor)
 *    - Cathode (-) -> GND
 */

#include <WiFi.h>
#include <PubSubClient.h>
#include <TinyGPSPlus.h>

// Wi-Fi Configuration
const char* ssid = "Your_WiFi_SSID";
const char* password = "Your_WiFi_Password";

// MQTT Broker Configuration (Using HiveMQ Public Broker for testing)
const char* mqtt_server = "broker.hivemq.com";
const int mqtt_port = 1883;

// MQTT Topic Definitions
const char* topic_publish_data   = "iot/vehicle/data";
const char* topic_publish_status = "iot/vehicle/status";
const char* topic_subscribe_ctrl = "iot/vehicle/control";

// Pin Definitions
#define GPS_RX_PIN 16
#define GPS_TX_PIN 17
#define RELAY_PIN  25
#define BUZZER_PIN 26
#define LED_PIN    27

// Safe Boundary Coordinates (Geofence Center Point)
const double SAFE_LAT = 21.1458;
const double SAFE_LON = 79.0882;
const double GEOFENCE_RADIUS_METERS = 500.0;

// System States
bool isLocked = false;
bool theftAlarmActive = false;

// Instance Declarations
WiFiClient espClient;
PubSubClient mqttClient(espClient);
TinyGPSPlus gps;
HardwareSerial gpsSerial(2); // Use UART2 on ESP32

// Forward Declarations
void setupWiFi();
void mqttCallback(char* topic, byte* payload, unsigned int length);
void reconnectMQTT();
void processGPS();
void checkTheftConditions(double currentLat, double currentLon, double speedKmph);
void triggerLocalAlarm(bool active);

void setup() {
  // Initialize USB Serial for debugging
  Serial.begin(115200);
  delay(1000);
  Serial.println("\n--- IoT Vehicle Tracker Initialization Start ---");

  // Initialize Pin Modes
  pinMode(RELAY_PIN, OUTPUT);
  pinMode(BUZZER_PIN, OUTPUT);
  pinMode(LED_PIN, OUTPUT);

  // Default Hardware States (Relay ON = Engine Unlocked, Buzzer OFF, LED OFF)
  digitalWrite(RELAY_PIN, HIGH); 
  digitalWrite(BUZZER_PIN, LOW);
  digitalWrite(LED_PIN, LOW);

  // Initialize GPS UART Interface (NEO-6M default baud rate is 9600)
  gpsSerial.begin(9600, SERIAL_8N1, GPS_RX_PIN, GPS_TX_PIN);
  Serial.println("[SUCCESS] GPS UART2 Configured at 9600 baud.");

  // Connect to Wi-Fi
  setupWiFi();

  // Setup MQTT client
  mqttClient.setServer(mqtt_server, mqtt_port);
  mqttClient.setCallback(mqttCallback);

  Serial.println("--- IoT Vehicle Tracker Initialization Complete ---\n");
}

void loop() {
  // Maintain Wi-Fi and MQTT connections
  if (WiFi.status() != WL_CONNECTED) {
    setupWiFi();
  }
  
  if (!mqttClient.connected()) {
    reconnectMQTT();
  }
  mqttClient.loop();

  // Parse GPS stream
  processGPS();
  
  delay(100); // Small delay to reduce processor load
}

// Function to handle Wi-Fi Connection
void setupWiFi() {
  Serial.print("[WIFI] Connecting to SSID: ");
  Serial.println(ssid);
  
  WiFi.begin(ssid, password);
  
  int connectionAttempts = 0;
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
    
    // Toggle Status LED while connecting
    digitalWrite(LED_PIN, !digitalRead(LED_PIN));
    
    connectionAttempts++;
    if (connectionAttempts > 30) { // Timeout after 15 seconds
      Serial.println("\n[ERROR] Wi-Fi Connection failed. Retrying in next loop...");
      return;
    }
  }
  
  digitalWrite(LED_PIN, HIGH); // Solid LED indicates Wi-Fi Connected
  Serial.println("\n[SUCCESS] Wi-Fi Connected!");
  Serial.print("[WIFI] IP Address: ");
  Serial.println(WiFi.localIP());
}

// Function to handle MQTT Commands (LOCK / UNLOCK)
void mqttCallback(char* topic, byte* payload, unsigned int length) {
  String command = "";
  for (int i = 0; i < length; i++) {
    command += (char)payload[i];
  }
  
  Serial.print("[MQTT] Command Received on topic [");
  Serial.print(topic);
  Serial.print("]: ");
  Serial.println(command);

  if (command.equalsIgnoreCase("LOCK")) {
    isLocked = true;
    digitalWrite(RELAY_PIN, LOW); // De-energize or open relay contacts (Engine Lock)
    mqttClient.publish(topic_publish_status, "Engine Locked via Dashboard");
    Serial.println("[CONTROL] Engine Locked remotely. Relay contact opened.");
    
    // LED short blink confirmation
    for(int i=0; i<3; i++) {
      digitalWrite(LED_PIN, LOW); delay(100);
      digitalWrite(LED_PIN, HIGH); delay(100);
    }
  } 
  else if (command.equalsIgnoreCase("UNLOCK")) {
    isLocked = false;
    theftAlarmActive = false;
    triggerLocalAlarm(false);
    digitalWrite(RELAY_PIN, HIGH); // Close relay contacts (Engine Unlock)
    mqttClient.publish(topic_publish_status, "Engine Unlocked via Dashboard");
    Serial.println("[CONTROL] Engine Unlocked remotely. Relay contact closed.");
  }
}

// Function to reconnect to MQTT Broker
void reconnectMQTT() {
  while (!mqttClient.connected()) {
    Serial.print("[MQTT] Attempting to connect to broker: ");
    Serial.println(mqtt_server);
    
    // Create a unique client ID based on ESP32 MAC address
    String clientId = "ESP32VehicleNode-";
    clientId += String(WiFi.macAddress());
    
    if (mqttClient.connect(clientId.c_str())) {
      Serial.println("[SUCCESS] Connected to MQTT Broker.");
      // Subscribe to control commands
      mqttClient.subscribe(topic_subscribe_ctrl);
      mqttClient.publish(topic_publish_status, "Tracker Connected & Online");
    } else {
      Serial.print("[ERROR] Connection failed, rc=");
      Serial.print(mqttClient.state());
      Serial.println(" - Retrying in 5 seconds...");
      delay(5000);
    }
  }
}

// Function to read and parse NMEA GPS sentences
void processGPS() {
  while (gpsSerial.available() > 0) {
    char rawChar = gpsSerial.read();
    gps.encode(rawChar);
    
    // Optional: Output raw NMEA to Serial Monitor for troubleshooting
    // Serial.write(rawChar); 
  }

  // Check if new location sentences have been parsed successfully
  if (gps.location.isUpdated() && gps.location.isValid()) {
    double lat = gps.location.lat();
    double lon = gps.location.lng();
    double speed = gps.speed.kmph();
    
    Serial.print("[GPS] LAT: "); Serial.print(lat, 6);
    Serial.print(" | LON: "); Serial.print(lon, 6);
    Serial.print(" | SPEED: "); Serial.print(speed); Serial.println(" km/h");

    // Format coordinates and telemetry as JSON payload
    char jsonPayload[256];
    snprintf(jsonPayload, sizeof(jsonPayload),
             "{\"lat\":%.6f,\"lon\":%.6f,\"speed\":%.2f,\"locked\":%s,\"alarm\":%s}",
             lat, lon, speed, isLocked ? "true" : "false", theftAlarmActive ? "true" : "false");

    // Publish telemetry data
    mqttClient.publish(topic_publish_data, jsonPayload);

    // Evaluate coordinates for theft triggers (locked movement or geofence exit)
    checkTheftConditions(lat, lon, speed);
  }
}

// Function to detect security violations
void checkTheftConditions(double currentLat, double currentLon, double speedKmph) {
  bool geofenceBreach = false;
  
  // Calculate geodesic distance to base coordinates using TinyGPS++ library utility
  double distanceMeters = TinyGPSPlus::distanceBetween(currentLat, currentLon, SAFE_LAT, SAFE_LON);
  
  if (distanceMeters > GEOFENCE_RADIUS_METERS) {
    geofenceBreach = true;
    Serial.print("[WARNING] Geofence Breach! Distance from safe zone: ");
    Serial.print(distanceMeters);
    Serial.println(" meters.");
  }

  // Theft Condition 1: Vehicle locked but moves (Speed > 5 km/h)
  // Theft Condition 2: Vehicle moves outside safe radius
  if ((isLocked && speedKmph > 5.0) || geofenceBreach) {
    if (!theftAlarmActive) {
      theftAlarmActive = true;
      mqttClient.publish(topic_publish_status, "🚨 THEFT DETECTED: Unauthorized movement!");
      Serial.println("[ALERT] SECURITY BREACH DETECTED!");
    }
    triggerLocalAlarm(true);
  } else {
    if (theftAlarmActive && !geofenceBreach && (!isLocked || speedKmph <= 5.0)) {
      theftAlarmActive = false;
      mqttClient.publish(topic_publish_status, "System returned to Safe State");
      triggerLocalAlarm(false);
    }
  }
}

// Function to activate/deactivate Buzzer & LED alarm
void triggerLocalAlarm(bool active) {
  if (active) {
    // Generate an oscillating audio alert and flash the LED
    digitalWrite(BUZZER_PIN, HIGH);
    digitalWrite(LED_PIN, HIGH);
    delay(150);
    digitalWrite(BUZZER_PIN, LOW);
    digitalWrite(LED_PIN, LOW);
    delay(150);
  } else {
    digitalWrite(BUZZER_PIN, LOW);
    digitalWrite(LED_PIN, HIGH); // Stay solid ON to indicate Wi-Fi connection is still active
  }
}
