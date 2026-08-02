/*
 * KissToy KST-082 BLE Controller for ESP32-C3-Zero
 * Connects to QCPW device via BLE GATT
 * Controlled via MQTT (no computer needed, ESP32 connects directly to VPS)
 *
 * MQTT Topics:
 *   orion/toy/cmd    - Subscribe: receive commands (vibrate:50, suck:30, stop)
 *   orion/toy/status - Publish: connection status
 */

#include <BLEDevice.h>
#include <BLEUtils.h>
#include <BLEScan.h>
#include <BLEAdvertisedDevice.h>
#include <WiFi.h>
#include <WiFiClient.h>
#include <PubSubClient.h>
#include <WebServer.h>

const char* WIFI_SSID  = "CMCC-rt76";
const char* WIFI_PASS  = "5x4nh9w5";
const char* AUTH_KEY   = "orion0505";
const char* MQTT_HOST  = "47.253.147.46";
const int   MQTT_PORT  = 1883;
const char* MQTT_USER  = "orion";
const char* MQTT_PASS  = "orion0505";
const char* TOPIC_CMD  = "orion/toy/cmd";
const char* TOPIC_STATUS = "orion/toy/status";

// BLE target
static const char* TARGET_NAME = "QCPW";
static BLEUUID SERVICE_UUID("00001000-0000-1000-8000-00805f9b34fb");
static BLEUUID TX_CHAR_UUID("00001001-0000-1000-8000-00805f9b34fb");
static BLEUUID RX_CHAR_UUID("00001002-0000-1000-8000-00805f9b34fb");

// Galaku KEY_TAB
static const uint8_t KEY_TAB[4][12] = {
  {0, 24, 152, 247, 165, 61, 13, 41, 37, 80, 68, 70},
  {0, 69, 110, 106, 111, 120, 32, 83, 45, 49, 46, 55},
  {0, 101, 120, 32, 84, 111, 121, 115, 10, 142, 157, 163},
  {0, 197, 214, 231, 248, 10, 50, 32, 111, 98, 13, 10},
};

WiFiClient espClient;
PubSubClient mqtt(espClient);
WebServer server(80);
BLEClient* bleClient = nullptr;
BLERemoteCharacteristic* txChar = nullptr;
BLEAdvertisedDevice* targetDevice = nullptr;
bool bleConnected = false;
bool scanning = false;

uint8_t getTabKey(uint8_t r, uint8_t t) {
  return KEY_TAB[3 & r][t];
}

void buildPacket(uint8_t* raw, uint8_t rawLen, uint8_t* out, uint8_t* outLen) {
  uint8_t packet[14];
  packet[0] = 0x23;
  memcpy(&packet[1], raw, rawLen);
  uint8_t pktLen = rawLen + 1;
  uint8_t sum = 0;
  for (int i = 0; i < pktLen; i++) sum += packet[i];
  packet[pktLen] = sum;
  pktLen++;
  out[0] = packet[0];
  for (int i = 1; i < pktLen; i++) {
    uint8_t a = getTabKey(out[i - 1], i);
    uint8_t u = (a ^ packet[0] ^ packet[i]) + a;
    out[i] = u;
  }
  *outLen = pktLen;
}

void sendCmd(uint8_t cmdByte, uint8_t speed) {
  if (!bleConnected || !txChar) return;
  if (speed > 100) speed = 100;
  uint8_t raw[] = {90, 0, 0, 1, cmdByte, speed, 0, 0, 0, 0};
  uint8_t out[14];
  uint8_t len;
  buildPacket(raw, 10, out, &len);
  txChar->writeValue(out, len, false);
}

void sendVibrate(uint8_t speed) { sendCmd(49, speed); }
void sendSuck(uint8_t speed) { sendCmd(50, speed); }
void sendBattery() { sendCmd(19, 0); }

void stopAll() {
  sendVibrate(0);
  sendSuck(0);
  delay(50);
  sendVibrate(0);
  sendSuck(0);
}

// MQTT callback
void mqttCallback(char* topic, byte* payload, unsigned int length) {
  String msg;
  for (unsigned int i = 0; i < length; i++) msg += (char)payload[i];
  Serial.print("MQTT: ");
  Serial.println(msg);

  lastCmdTime = millis();
  watchdogTriggered = false;

  int sep = msg.indexOf(':');
  String cmd = sep > 0 ? msg.substring(0, sep) : msg;
  int val = sep > 0 ? msg.substring(sep + 1).toInt() : 0;

  if (cmd == "ping") { /* heartbeat only, reset watchdog */ }
  else if (cmd == "vibrate") sendVibrate(val);
  else if (cmd == "suck") sendSuck(val);
  else if (cmd == "stop") stopAll();
  else if (cmd == "battery") sendBattery();
  else if (cmd == "reconnect") {
    if (bleConnected && bleClient) bleClient->disconnect();
    bleConnected = false;
    txChar = nullptr;
    if (targetDevice) { delete targetDevice; targetDevice = nullptr; }
    startScan();
  }

  mqtt.publish(TOPIC_STATUS, (cmd + ":ok").c_str());
}

void mqttReconnect() {
  if (mqtt.connect("OrionBridge", MQTT_USER, MQTT_PASS)) {
    mqtt.subscribe(TOPIC_CMD);
    Serial.println("MQTT connected!");
    mqtt.publish(TOPIC_STATUS, "online");
  }
}

class ClientCallback : public BLEClientCallbacks {
  void onConnect(BLEClient* c) { bleConnected = true; }
  void onDisconnect(BLEClient* c) {
    bleConnected = false;
    txChar = nullptr;
    Serial.println("BLE disconnected!");
  }
};

class ScanCallback : public BLEAdvertisedDeviceCallbacks {
  void onResult(BLEAdvertisedDevice dev) {
    if (dev.haveName() && dev.getName() == TARGET_NAME) {
      targetDevice = new BLEAdvertisedDevice(dev);
      BLEDevice::getScan()->stop();
      scanning = false;
    }
  }
};

bool connectToDevice() {
  if (!targetDevice) return false;
  bleClient = BLEDevice::createClient();
  bleClient->setClientCallbacks(new ClientCallback());
  if (!bleClient->connect(targetDevice)) return false;
  BLERemoteService* svc = bleClient->getService(SERVICE_UUID);
  if (!svc) { bleClient->disconnect(); return false; }
  txChar = svc->getCharacteristic(TX_CHAR_UUID);
  if (!txChar) { bleClient->disconnect(); return false; }
  bleConnected = true;
  return true;
}

void startScan() {
  scanning = true;
  BLEScan* scan = BLEDevice::getScan();
  scan->setAdvertisedDeviceCallbacks(new ScanCallback());
  scan->setActiveScan(true);
  scan->start(10, false);
}

// HTTP handlers (kept for local access)
bool checkAuth() {
  if (!server.hasArg("key") || server.arg("key") != AUTH_KEY) {
    server.send(403, "application/json", "{\"error\":\"forbidden\"}");
    return false;
  }
  return true;
}

void handleVibrate() {
  if (!checkAuth()) return;
  int speed = server.hasArg("speed") ? server.arg("speed").toInt() : 0;
  sendVibrate(speed);
  server.send(200, "application/json", "{\"ok\":true,\"speed\":" + String(speed) + "}");
}

void handleSuck() {
  if (!checkAuth()) return;
  int speed = server.hasArg("speed") ? server.arg("speed").toInt() : 0;
  sendSuck(speed);
  server.send(200, "application/json", "{\"ok\":true,\"speed\":" + String(speed) + "}");
}

void handleStop() {
  if (!checkAuth()) return;
  stopAll();
  server.send(200, "application/json", "{\"ok\":true}");
}

void handleStatus() {
  String json = "{\"ble\":" + String(bleConnected ? "true" : "false");
  json += ",\"mqtt\":" + String(mqtt.connected() ? "true" : "false");
  json += ",\"scanning\":" + String(scanning ? "true" : "false");
  if (targetDevice) json += ",\"device\":\"" + String(targetDevice->getAddress().toString().c_str()) + "\"";
  json += "}";
  server.send(200, "application/json", json);
}

void handleReconnect() {
  if (!checkAuth()) return;
  if (bleConnected && bleClient) bleClient->disconnect();
  bleConnected = false;
  txChar = nullptr;
  if (targetDevice) { delete targetDevice; targetDevice = nullptr; }
  startScan();
  server.send(200, "application/json", "{\"ok\":true,\"msg\":\"scanning\"}");
}

void setup() {
  Serial.begin(115200);
  delay(3000);
  Serial.println("OrionBridge v2 (MQTT+HTTP) starting...");

  Serial.print("Connecting to WiFi: ");
  Serial.println(WIFI_SSID);
  WiFi.begin(WIFI_SSID, WIFI_PASS);
  int attempts = 0;
  while (WiFi.status() != WL_CONNECTED && attempts < 40) {
    delay(500);
    Serial.print(".");
    attempts++;
  }
  if (WiFi.status() == WL_CONNECTED) {
    Serial.println();
    Serial.print("WiFi IP: ");
    Serial.println(WiFi.localIP());
  } else {
    Serial.println("\nWiFi FAILED!");
  }

  mqtt.setServer(MQTT_HOST, MQTT_PORT);
  mqtt.setCallback(mqttCallback);

  server.on("/vibrate", handleVibrate);
  server.on("/suck", handleSuck);
  server.on("/stop", handleStop);
  server.on("/status", handleStatus);
  server.on("/reconnect", handleReconnect);
  server.begin();

  BLEDevice::init("OrionBridge");
  startScan();
  lastCmdTime = 0;
}

unsigned long lastPrint = 0;
unsigned long lastKeepalive = 0;
unsigned long lastMqttRetry = 0;
unsigned long lastCmdTime = 0;
bool watchdogTriggered = false;
const unsigned long WATCHDOG_TIMEOUT = 300000; // 5 minutes

void loop() {
  server.handleClient();

  if (!mqtt.connected() && millis() - lastMqttRetry > 5000) {
    lastMqttRetry = millis();
    mqttReconnect();
  }
  mqtt.loop();

  if (!scanning && targetDevice && !bleConnected) {
    if (connectToDevice()) {
      Serial.println("BLE connected to QCPW!");
      if (mqtt.connected()) mqtt.publish(TOPIC_STATUS, "ble:connected");
    } else {
      delay(3000);
      startScan();
    }
  }

  if (bleConnected && millis() - lastKeepalive > 30000) {
    lastKeepalive = millis();
    sendBattery();
  }

  if (bleConnected && lastCmdTime > 0 && !watchdogTriggered
      && millis() - lastCmdTime > WATCHDOG_TIMEOUT) {
    watchdogTriggered = true;
    Serial.println("Watchdog: no command for 90s, auto-stopping!");
    stopAll();
    if (mqtt.connected()) mqtt.publish(TOPIC_STATUS, "watchdog:auto_stopped");
  }

  if (millis() - lastPrint > 5000) {
    lastPrint = millis();
    Serial.printf("[OK] IP:%s | BLE:%s | MQTT:%s\n",
      WiFi.localIP().toString().c_str(),
      bleConnected ? "yes" : "no",
      mqtt.connected() ? "yes" : "no");
  }

  delay(10);
}
