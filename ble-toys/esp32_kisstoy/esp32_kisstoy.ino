/*
 * KissToy KST-082 BLE Controller for ESP32-C3-Zero
 * Connects to QCPW device via BLE GATT
 * Controlled via WiFi HTTP API (for MCP server integration)
 *
 * Endpoints:
 *   GET  /vibrate?speed=50      - Set vibration (0-100)
 *   GET  /dual?s1=50&s2=30      - Dual motor
 *   GET  /stop                  - Stop all
 *   GET  /battery               - Query battery
 *   GET  /status                - Connection status
 */

#include <BLEDevice.h>
#include <BLEUtils.h>
#include <BLEScan.h>
#include <BLEAdvertisedDevice.h>
#include <WiFi.h>
#include <WebServer.h>

const char* WIFI_SSID = "CMCC-rt76";
const char* WIFI_PASS = "5x4nh9w5";
const char* AUTH_KEY  = "orion0505";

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

WebServer server(80);
BLEClient* bleClient = nullptr;
BLERemoteCharacteristic* txChar = nullptr;
BLEAdvertisedDevice* targetDevice = nullptr;
bool connected = false;
bool scanning = false;

uint8_t getTabKey(uint8_t r, uint8_t t) {
  return KEY_TAB[3 & r][t];
}

void buildPacket(uint8_t* raw, uint8_t rawLen, uint8_t* out, uint8_t* outLen) {
  // Prepend 0x23, append checksum, then encrypt
  uint8_t packet[14];
  packet[0] = 0x23;
  memcpy(&packet[1], raw, rawLen);
  uint8_t pktLen = rawLen + 1;

  // Checksum
  uint8_t sum = 0;
  for (int i = 0; i < pktLen; i++) sum += packet[i];
  packet[pktLen] = sum;
  pktLen++;

  // Encrypt
  out[0] = packet[0];
  for (int i = 1; i < pktLen; i++) {
    uint8_t a = getTabKey(out[i - 1], i);
    uint8_t u = (a ^ packet[0] ^ packet[i]) + a;
    out[i] = u;
  }
  *outLen = pktLen;
}

void sendVibrate(uint8_t speed) {
  if (!connected || !txChar) return;
  if (speed > 100) speed = 100;
  uint8_t raw[] = {90, 0, 0, 1, 49, speed, 0, 0, 0, 0};
  uint8_t out[14];
  uint8_t len;
  buildPacket(raw, 10, out, &len);
  txChar->writeValue(out, len, false);
}

void sendDual(uint8_t s1, uint8_t s2) {
  if (!connected || !txChar) return;
  if (s1 > 100) s1 = 100;
  if (s2 > 100) s2 = 100;
  uint8_t raw[] = {90, 0, 0, 1, 64, 3, s1, s2, 0, 0};
  uint8_t out[14];
  uint8_t len;
  buildPacket(raw, 10, out, &len);
  txChar->writeValue(out, len, false);
}

void sendSuck(uint8_t speed) {
  if (!connected || !txChar) return;
  if (speed > 100) speed = 100;
  uint8_t raw[] = {90, 0, 0, 1, 50, speed, 0, 0, 0, 0};
  uint8_t out[14];
  uint8_t len;
  buildPacket(raw, 10, out, &len);
  txChar->writeValue(out, len, false);
}

void sendBattery() {
  if (!connected || !txChar) return;
  uint8_t raw[] = {90, 0, 0, 1, 19, 0, 0, 0, 0, 0};
  uint8_t out[14];
  uint8_t len;
  buildPacket(raw, 10, out, &len);
  txChar->writeValue(out, len, false);
}

class ClientCallback : public BLEClientCallbacks {
  void onConnect(BLEClient* c) { connected = true; }
  void onDisconnect(BLEClient* c) {
    connected = false;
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

  connected = true;
  return true;
}

void startScan() {
  scanning = true;
  BLEScan* scan = BLEDevice::getScan();
  scan->setAdvertisedDeviceCallbacks(new ScanCallback());
  scan->setActiveScan(true);
  scan->start(10, false);
}

bool checkAuth() {
  if (!server.hasArg("key") || server.arg("key") != AUTH_KEY) {
    server.send(403, "application/json", "{\"error\":\"forbidden\"}");
    return false;
  }
  return true;
}

// HTTP handlers
void handleVibrate() {
  if (!checkAuth()) return;
  int speed = server.hasArg("speed") ? server.arg("speed").toInt() : 0;
  sendVibrate(speed);
  server.send(200, "application/json", "{\"ok\":true,\"speed\":" + String(speed) + "}");
}

void handleDual() {
  if (!checkAuth()) return;
  int s1 = server.hasArg("s1") ? server.arg("s1").toInt() : 0;
  int s2 = server.hasArg("s2") ? server.arg("s2").toInt() : 0;
  sendDual(s1, s2);
  server.send(200, "application/json", "{\"ok\":true,\"s1\":" + String(s1) + ",\"s2\":" + String(s2) + "}");
}

void handleSuck() {
  if (!checkAuth()) return;
  int speed = server.hasArg("speed") ? server.arg("speed").toInt() : 0;
  sendSuck(speed);
  server.send(200, "application/json", "{\"ok\":true,\"speed\":" + String(speed) + "}");
}

void handleStop() {
  if (!checkAuth()) return;
  if (!connected) {
    server.send(200, "application/json", "{\"ok\":false,\"reason\":\"ble disconnected\"}");
    return;
  }
  sendVibrate(0);
  sendSuck(0);
  delay(50);
  sendVibrate(0);
  sendSuck(0);
  server.send(200, "application/json", "{\"ok\":true}");
}

void handleBattery() {
  sendBattery();
  server.send(200, "application/json", "{\"ok\":true,\"note\":\"check notify\"}");
}

void handleStatus() {
  String json = "{\"connected\":" + String(connected ? "true" : "false");
  json += ",\"scanning\":" + String(scanning ? "true" : "false");
  if (targetDevice) json += ",\"device\":\"" + String(targetDevice->getAddress().toString().c_str()) + "\"";
  json += "}";
  server.send(200, "application/json", json);
}

void handleRaw() {
  if (!checkAuth()) return;
  if (!connected || !txChar) {
    server.send(200, "application/json", "{\"ok\":false,\"reason\":\"not connected\"}");
    return;
  }
  int b4 = server.hasArg("b4") ? server.arg("b4").toInt() : 49;
  int b5 = server.hasArg("b5") ? server.arg("b5").toInt() : 0;
  int b6 = server.hasArg("b6") ? server.arg("b6").toInt() : 0;
  int b7 = server.hasArg("b7") ? server.arg("b7").toInt() : 0;
  uint8_t raw[] = {90, 0, 0, 1, (uint8_t)b4, (uint8_t)b5, (uint8_t)b6, (uint8_t)b7, 0, 0};
  uint8_t out[14];
  uint8_t len;
  buildPacket(raw, 10, out, &len);
  txChar->writeValue(out, len, false);
  server.send(200, "application/json", "{\"ok\":true,\"b4\":" + String(b4) + ",\"b5\":" + String(b5) + "}");
}

void handleReconnect() {
  if (!checkAuth()) return;
  if (connected && bleClient) bleClient->disconnect();
  connected = false;
  txChar = nullptr;
  if (targetDevice) { delete targetDevice; targetDevice = nullptr; }
  startScan();
  server.send(200, "application/json", "{\"ok\":true,\"msg\":\"scanning\"}");
}

void setup() {
  Serial.begin(115200);
  delay(3000);
  Serial.println("OrionBridge starting...");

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
    Serial.println();
    Serial.println("WiFi FAILED! Check SSID/password.");
  }

  server.on("/vibrate", handleVibrate);
  server.on("/dual", handleDual);
  server.on("/stop", handleStop);
  server.on("/battery", handleBattery);
  server.on("/status", handleStatus);
  server.on("/reconnect", handleReconnect);
  server.on("/raw", handleRaw);
  server.on("/suck", handleSuck);
  server.begin();

  BLEDevice::init("OrionBridge");
  startScan();
}

unsigned long lastPrint = 0;
unsigned long lastKeepalive = 0;

void loop() {
  server.handleClient();

  if (!scanning && targetDevice && !connected) {
    if (connectToDevice()) {
      Serial.println("BLE connected to QCPW!");
    } else {
      delay(3000);
      startScan();
    }
  }

  // Keepalive: query battery every 30s to keep BLE alive
  if (connected && millis() - lastKeepalive > 30000) {
    lastKeepalive = millis();
    sendBattery();
  }

  if (millis() - lastPrint > 5000) {
    lastPrint = millis();
    if (WiFi.status() == WL_CONNECTED) {
      Serial.print("[OK] IP: ");
      Serial.print(WiFi.localIP());
      Serial.print(" | BLE: ");
      Serial.println(connected ? "connected" : "scanning...");
    } else {
      Serial.println("[WIFI] not connected");
    }
  }

  delay(10);
}
