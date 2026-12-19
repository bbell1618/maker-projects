#include <Arduino.h>
#include <Preferences.h>
#include <WebServer.h>
#include <WiFi.h>
#include "ui.h"

constexpr int WARM = 25, AMBER = 26, CELL = 34;
constexpr uint32_t CUTOFF_MV = 3400;
WebServer server(80);
bool lit = true, low = false;
int level = 72, wind = 65;
uint32_t millivolts;

uint32_t readCell() {
  uint32_t sum = 0;
  for (int i = 0; i < 16; ++i) sum += analogReadMilliVolts(CELL);
  return sum * 2 / 16;  // equal resistors, ADC1 usable during Wi-Fi
}

void rest() {
  ledcWrite(0, 0);
  ledcWrite(1, 0);
  WiFi.mode(WIFI_OFF);
  esp_sleep_enable_timer_wakeup(300ULL * 1000000);
  esp_deep_sleep_start();
}

void monitor(uint32_t now) {
  static uint32_t last = 0;
  static int consecutive = 0;
  if (now - last < 1000) return;
  last = now;
  millivolts = readCell();
  low = millivolts < CUTOFF_MV;
  consecutive = low ? consecutive + 1 : 0;
  if (consecutive >= 8) rest();
}

float noise() {
  return random(-1000, 1001) * .001f;
}

void flicker(uint32_t now) {
  static uint32_t frame = 0, change = 0, interval = 0;
  static float slow = 0, target = 0, flutter = 0, gust = 0;
  if (now - frame < 16) return;
  frame = now;
  if (now - change >= interval) {
    change = now;
    interval = random(110, 540);
    target = noise();
    if (random(18) == 0) gust = .48f;
  }
  // Slow convection, faster correlated noise and an occasional sudden dip.
  slow += (target - slow) * .085f;
  flutter += (noise() - flutter) * .35f;
  gust *= .92f;
  float amount = wind / 100.f;
  float power = lit && !low ? level / 100.f : 0;
  float value = power * (.81f + amount * (.16f*slow + .20f*flutter - gust));
  float white = constrain(value, 0.f, 1.f);
  float orange = constrain(.7f*value + power*amount*(.12f - .16f*flutter), 0.f, 1.f);
  ledcWrite(0, roundf(4095*white*white));
  ledcWrite(1, roundf(4095*orange*orange));
}

void state() {
  char json[112];
  snprintf(json, sizeof(json), R"({"on":%s,"level":%d,"wind":%d,"mv":%u,"low":%s})",
           lit ? "true" : "false", level, wind, millivolts, low ? "true" : "false");
  server.sendHeader("Cache-Control", "no-store");
  server.send(200, "application/json", json);
}

bool valid(const char *name, int minimum, int maximum) {
  String s = server.arg(name);
  return s.length() && s.length() <= 3 && String(s.toInt()) == s &&
         s.toInt() >= minimum && s.toInt() <= maximum;
}

void update() {
  if (!valid("level", 1, 100) || !valid("wind", 0, 100) || !valid("on", 0, 1)) {
    server.send(400, "text/plain", "Invalid control");
    return;
  }
  lit = server.arg("on") == "1";
  level = server.arg("level").toInt();
  wind = server.arg("wind").toInt();
  state();
}

void setup() {
  Serial.begin(115200);
  for (int i = 0; i < 2; ++i) {
    ledcSetup(i, 4000, 12);
    ledcAttachPin(i ? AMBER : WARM, i);
    ledcWrite(i, 0);
  }
  delay(60);
  millivolts = readCell();
  if (millivolts < CUTOFF_MV ||
      (esp_sleep_get_wakeup_cause() == ESP_SLEEP_WAKEUP_TIMER && millivolts < 3650)) rest();

  WiFi.mode(WIFI_AP);
  Preferences store;
  store.begin("hearth", false);
  String pass = store.getString("key", "");
  if (pass.length() < 12) {
    char generated[17];
    snprintf(generated, sizeof(generated), "%08lx%08lx",
             (unsigned long)esp_random(), (unsigned long)esp_random());
    pass = generated;
    store.putString("key", pass);
  }
  store.end();
  WiFi.softAP("Hearth", pass.c_str());
  Serial.printf("Hearth password: %s\n", pass.c_str());
  server.on("/", HTTP_GET, [] { server.send_P(200, "text/html", page); });
  server.on("/api", HTTP_GET, state);
  server.on("/api", HTTP_POST, update);
  server.begin();
}

void loop() {
  server.handleClient();
  monitor(millis());
  flicker(millis());
  delay(1);
}
