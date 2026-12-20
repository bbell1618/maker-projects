#include <Arduino.h>
#include <WiFi.h>
#include <Wire.h>
#include <Adafruit_SHT31.h>
#include <BH1750.h>
#include <PubSubClient.h>
#include "config.h"

constexpr int PIR = 27;
WiFiClient socketClient;
PubSubClient mqtt(socketClient);
Adafruit_SHT31 climate;
BH1750 light;
bool hasClimate = false, hasLight = false;
String node, root, availability;
uint32_t lastReport;
int previousMotion = -1;

struct Entity {
  const char *key;
  const char *label;
  const char *unit;  // nullptr selects a binary sensor
};
const Entity entities[] = {
  {"temperature", "Temperature", "°C"}, {"humidity", "Humidity", "%"},
  {"illuminance", "Light", "lx"}, {"motion", "Motion", nullptr}
};

bool announce() {
  for (const auto &e : entities) {
    String component = e.unit ? "sensor" : "binary_sensor";
    String id = node + "_" + e.key;
    String topic = "homeassistant/" + component + "/" + id + "/config";
    String config = String("{\"name\":\"") + e.label + "\",\"unique_id\":\"" + id +
      "\",\"state_topic\":\"" + root + e.key + "\",\"availability_topic\":\"" + availability +
      "\",\"device_class\":\"" + e.key + "\",\"device\":{\"identifiers\":[\"" + node +
      "\"],\"name\":\"Sensor Box " + node.substring(4) + "\"}";
    if (e.unit) {
      config += String(",\"unit_of_measurement\":\"") + e.unit +
                "\",\"state_class\":\"measurement\",\"expire_after\":100";
    }
    config += "}";
    if (!mqtt.publish(topic.c_str(), config.c_str(), true)) return false;
  }
  return mqtt.publish(availability.c_str(), "online", true);
}

bool connectBroker() {
  const char *user = USERNAME[0] ? USERNAME : nullptr;
  if (!mqtt.connect(node.c_str(), user, PASSWORD, availability.c_str(), 1, true, "offline"))
    return false;
  if (!announce()) {
    socketClient.stop();  // let the broker deliver the will
    return false;
  }
  previousMotion = -1;
  lastReport = millis() - 30000;
  return true;
}

bool report(const char *key, const String &value) {
  return mqtt.publish((root + key).c_str(), value.c_str(), false);
}

void environment() {
  if (!hasClimate) hasClimate = climate.begin(0x44);
  if (hasClimate) {
    float t = climate.readTemperature(), h = climate.readHumidity();
    if (isfinite(t)) report("temperature", String(t, 2));
    if (isfinite(h)) report("humidity", String(h, 1));
    hasClimate = isfinite(t) && isfinite(h);
  }
  if (!hasLight) {
    hasLight = light.begin(BH1750::CONTINUOUS_HIGH_RES_MODE);
  } else if (light.measurementReady()) {
    float lux = light.readLightLevel();
    if (isfinite(lux) && lux >= 0) report("illuminance", String(lux, 1));
    else hasLight = false;
  }
}

void setup() {
  Serial.begin(115200);
  pinMode(PIR, INPUT_PULLDOWN);
  Wire.begin(21, 22);
  hasClimate = climate.begin(0x44);
  hasLight = light.begin(BH1750::CONTINUOUS_HIGH_RES_MODE);
  if (!SSID[0] || !BROKER[0]) {
    Serial.println("Configure src/secrets.h before use.");
    return;
  }
  WiFi.mode(WIFI_STA);
  String mac = WiFi.macAddress();
  mac.replace(":", "");
  node = "box_" + mac;
  root = "maker/" + node + "/";
  availability = root + "availability";
  mqtt.setServer(BROKER, PORT);
  mqtt.setBufferSize(768);
  mqtt.setSocketTimeout(3);
  WiFi.begin(SSID, WIFI_PASSWORD);
}

void loop() {
  static uint32_t retry = -10000UL;
  if (!SSID[0] || !BROKER[0]) {
    delay(1000);
    return;
  }
  uint32_t now = millis();
  if (WiFi.status() != WL_CONNECTED || !mqtt.connected()) {
    if (now - retry >= 10000) {
      retry = now;
      if (WiFi.status() != WL_CONNECTED) WiFi.reconnect();
      else connectBroker();
    }
    delay(20);
    return;
  }
  mqtt.loop();
  bool periodic = now - lastReport >= 30000;
  int motion = digitalRead(PIR);
  if ((periodic || motion != previousMotion) && report("motion", motion ? "ON" : "OFF"))
    previousMotion = motion;
  if (periodic) {
    lastReport = now;
    environment();
  }
  delay(10);
}
