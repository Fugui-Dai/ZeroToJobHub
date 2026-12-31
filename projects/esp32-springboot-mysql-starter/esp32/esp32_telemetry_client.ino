/*
 * ESP32 -> HTTP POST JSON -> Spring Boot 3.x -> MySQL 8.x 最小上报客户端
 * 依赖（Arduino IDE Library Manager）：ArduinoJson、DHT sensor library
 * 接线示例：DHT22 DATA -> GPIO4（加 4.7k~10k 上拉，供电 3.3V，共地 GND）
 */
#include <ArduinoJson.h>
#include <DHT.h>
#include <HTTPClient.h>
#include <WiFi.h>
#include <esp_random.h>
#include "secrets.h"

constexpr uint8_t DHT_PIN = 4;
constexpr uint8_t DHT_TYPE = DHT22;
constexpr uint32_t REPORT_INTERVAL_MS = 30000;

DHT dht(DHT_PIN, DHT_TYPE);
uint32_t lastReportMs = 0;

static void makeSampleId(char* out, size_t len) {
  uint32_t a = esp_random();
  uint32_t b = esp_random();
  uint32_t c = esp_random();
  uint32_t d = esp_random();
  snprintf(out, len, "%08lx-%04lx-4%03lx-%04lx-%04lx%08lx",
           (unsigned long)a,
           (unsigned long)(b & 0xFFFF),
           (unsigned long)((b >> 16) & 0x0FFF),
           (unsigned long)((c & 0x3FFF) | 0x8000),
           (unsigned long)((c >> 16) & 0xFFFF),
           (unsigned long)d);
}

static bool ensureWifi() {
  if (WiFi.status() == WL_CONNECTED) {
    return true;
  }
  WiFi.mode(WIFI_STA);
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  uint32_t start = millis();
  while (WiFi.status() != WL_CONNECTED && (uint32_t)(millis() - start) < 10000) {
    delay(250);
  }
  return WiFi.status() == WL_CONNECTED;
}

static void reportTelemetry() {
  float temp = dht.readTemperature();
  float hum = dht.readHumidity();
  if (isnan(temp) || isnan(hum)) {
    Serial.println("[SENSOR] DHT read failed, skip");
    return;
  }

  char sampleId[37];
  makeSampleId(sampleId, sizeof(sampleId));

  JsonDocument doc;
  doc["deviceId"] = DEVICE_ID;
  doc["sampleId"] = sampleId;
  doc["tempC"] = serialized(String(temp, 2));
  doc["humidity"] = serialized(String(hum, 2));
  doc["rssi"] = WiFi.RSSI();

  String payload;
  serializeJson(doc, payload);

  WiFiClient client;
  HTTPClient http;
  String url = String(API_BASE_URL) + "/api/v1/telemetry";
  http.setTimeout(5000);
  if (!http.begin(client, url)) {
    Serial.println("[HTTP] begin failed");
    return;
  }
  http.addHeader("Content-Type", "application/json");
  http.addHeader("X-Device-Token", DEVICE_TOKEN);

  int code = http.POST(payload);
  String body = http.getString();
  Serial.printf("[HTTP] code=%d sampleId=%s resp=%s\n", code, sampleId, body.c_str());
  http.end();
}

void setup() {
  Serial.begin(115200);
  dht.begin();
  ensureWifi();
}

void loop() {
  if (!ensureWifi()) {
    delay(2000);
    return;
  }
  uint32_t now = millis();
  if ((uint32_t)(now - lastReportMs) >= REPORT_INTERVAL_MS || lastReportMs == 0) {
    lastReportMs = now;
    reportTelemetry();
  }
  delay(100);
}
