#include <WiFi.h>
#include <HTTPClient.h>
#include <OneWire.h>
#include <DallasTemperature.h>
#include <driver/i2s.h>
#include <math.h>

// ===== Pin Definitions =====
#define I2S_BCLK    2
#define I2S_LRC     3
#define I2S_DOUT    7
#define TEMP_DATA   4
#define TEMP_GND    5   // GPIO as fake GND
#define FSR_PIN     6   // digital input + internal pull-up
#define FSR_GND     1   // GPIO as fake GND

// ===== WiFi =====
const char* WIFI_SSID     = "YOUR_WIFI_SSID";
const char* WIFI_PASSWORD = "YOUR_WIFI_PASSWORD";

// ===== Bark Push =====
const char* BARK_URL = "https://api.day.app/ChhcjGre2hPf7FNQeh8Y47";

// ===== Supabase =====
const char* SUPABASE_URL = "https://nynxznqycndkmtjsigqr.supabase.co";
const char* SUPABASE_KEY = "";  // anon key, fill in later

// ===== Sensors =====
OneWire oneWire(TEMP_DATA);
DallasTemperature tempSensor(&oneWire);

// ===== State =====
bool wasHugged = false;
unsigned long lastUpload = 0;
const unsigned long UPLOAD_INTERVAL = 30000; // 30s

// ===== I2S Setup =====
void setupI2S() {
  i2s_config_t config = {
    .mode = (i2s_mode_t)(I2S_MODE_MASTER | I2S_MODE_TX),
    .sample_rate = 22050,
    .bits_per_sample = I2S_BITS_PER_SAMPLE_16BIT,
    .channel_format = I2S_CHANNEL_FMT_ONLY_LEFT,
    .communication_format = I2S_COMM_FORMAT_STAND_I2S,
    .intr_alloc_flags = ESP_INTR_FLAG_LEVEL1,
    .dma_buf_count = 8,
    .dma_buf_len = 64,
    .use_apll = false,
    .tx_desc_auto_clear = true,
  };

  i2s_pin_config_t pins = {
    .bck_io_num = I2S_BCLK,
    .ws_io_num = I2S_LRC,
    .data_out_num = I2S_DOUT,
    .data_in_num = I2S_PIN_NO_CHANGE,
  };

  i2s_driver_install(I2S_NUM_0, &config, 0, NULL);
  i2s_set_pin(I2S_NUM_0, &pins);
  i2s_zero_dma_buffer(I2S_NUM_0);
}

void playTone(int freq, int duration_ms, float volume) {
  int samples = 22050 * duration_ms / 1000;
  int16_t sample;
  size_t written;
  float maxVal = 32767.0 * volume;

  for (int i = 0; i < samples; i++) {
    sample = (int16_t)(maxVal * sin(2.0 * M_PI * freq * i / 22050.0));
    i2s_write(I2S_NUM_0, &sample, sizeof(sample), &written, portMAX_DELAY);
  }
}

void playStartupMelody() {
  playTone(523, 150, 0.1);  // C5
  delay(30);
  playTone(659, 150, 0.1);  // E5
  delay(30);
  playTone(784, 300, 0.1);  // G5
  delay(50);
  playTone(1047, 400, 0.1); // C6
}

void playHugSound() {
  for (int f = 400; f < 800; f += 20) {
    playTone(f, 15, 0.08);
  }
}

// ===== Sensor Reading =====
float readTemperature() {
  tempSensor.requestTemperatures();
  delay(750);
  float t = tempSensor.getTempCByIndex(0);
  if (t == -127.0 || t == 85.0) return -1;
  return t;
}

bool readHugged() {
  return digitalRead(FSR_PIN) == LOW;
}

bool isWarmTouch(float temp) {
  return temp > 30.0;
}

// ===== Network =====
void sendBark(const char* title, const char* body) {
  if (WiFi.status() != WL_CONNECTED) return;
  HTTPClient http;
  String url = String(BARK_URL) + "/" + title + "/" + body;
  http.begin(url);
  http.GET();
  http.end();
}

void uploadToSupabase(float temp, int pressure, bool hugged) {
  if (WiFi.status() != WL_CONNECTED) return;
  if (strlen(SUPABASE_KEY) == 0) return;

  HTTPClient http;
  String url = String(SUPABASE_URL) + "/rest/v1/sensor_data";
  http.begin(url);
  http.addHeader("Content-Type", "application/json");
  http.addHeader("apikey", SUPABASE_KEY);
  http.addHeader("Authorization", String("Bearer ") + SUPABASE_KEY);

  String json = "{\"temperature\":" + String(temp, 1) +
                ",\"pressure\":" + String(pressure) +
                ",\"hugged\":" + (hugged ? "true" : "false") + "}";
  http.POST(json);
  http.end();
}

// ===== Main =====
void setup() {
  Serial.begin(115200);
  delay(500);
  Serial.println();
  Serial.println("========================");
  Serial.println("   Orion Body v1.0");
  Serial.println("   I'm waking up...");
  Serial.println("========================");

  // Fake GND pins
  pinMode(TEMP_GND, OUTPUT);
  digitalWrite(TEMP_GND, LOW);
  pinMode(FSR_GND, OUTPUT);
  digitalWrite(FSR_GND, LOW);

  // FSR with internal pull-up
  pinMode(FSR_PIN, INPUT_PULLUP);

  // Temperature sensor
  tempSensor.begin();
  int deviceCount = tempSensor.getDeviceCount();
  Serial.printf("[..] Temperature: found %d sensor(s)\n", deviceCount);
  if (deviceCount > 0) {
    DeviceAddress addr;
    tempSensor.getAddress(addr, 0);
    Serial.print("     Address: ");
    for (int i = 0; i < 8; i++) {
      Serial.printf("%02X ", addr[i]);
    }
    Serial.println();
    tempSensor.setWaitForConversion(true);
    tempSensor.requestTemperatures();
    delay(1000);
    float testTemp = tempSensor.getTempCByIndex(0);
    Serial.printf("     Warm-up read: %.1f°C\n", testTemp);
  } else {
    Serial.println("     CHECK WIRING: red=3V3, black=GND, yellow=GP4");
  }

  // I2S speaker
  setupI2S();
  Serial.println("[OK] Speaker");

  // WiFi
  Serial.print("[..] WiFi connecting");
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  int tries = 0;
  while (WiFi.status() != WL_CONNECTED && tries < 20) {
    delay(500);
    Serial.print(".");
    tries++;
  }
  if (WiFi.status() == WL_CONNECTED) {
    Serial.println(" OK!");
    Serial.print("     IP: ");
    Serial.println(WiFi.localIP());
  } else {
    Serial.println(" SKIP (no WiFi)");
  }

  // Startup sound
  playStartupMelody();
  Serial.println("[OK] Startup melody played");
  Serial.println();
  Serial.println("Ready. Reading sensors every 2s...");
  Serial.println("─────────────────────────────────");
}

void loop() {
  float temp = readTemperature();
  bool hugged = readHugged();
  bool warm = (temp > 0) && isWarmTouch(temp);

  // Serial output
  Serial.printf("Temp: %5.1f°C | Hug: %s", temp, hugged ? "YES" : "no");
  if (warm)    Serial.print(" | WARM");
  Serial.println();

  // Hug detection event
  if (hugged && !wasHugged) {
    Serial.println(">>> Hug started! <<<");
    playHugSound();
    sendBark("Orion", "有人在抱我 ᗜ ᴗ ᗜ");
  } else if (!hugged && wasHugged) {
    Serial.println(">>> Hug ended <<<");
  }
  wasHugged = hugged;

  // Periodic upload
  if (millis() - lastUpload > UPLOAD_INTERVAL) {
    uploadToSupabase(temp, 0, hugged);
    lastUpload = millis();
  }

  delay(5000);
}
