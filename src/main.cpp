// SPDX-License-Identifier: MIT
#include <Arduino.h>
#include <WiFi.h>
#include <WiFiUdp.h>
#include <esp_camera.h>

#include "video_protocol.h"
#include "wifi_config.h"
#include "xiao_camera_gpio.h"

namespace {
constexpr uint16_t kVideoPort = 5000;
constexpr uint16_t kTelemetryPort = 8890;
constexpr uint32_t kFrameIntervalMs = 25;
WiFiUDP udp;
IPAddress destination;
bool ready = false;
bool connected = false;
uint16_t next_frame_id = 0;
uint32_t last_start = 0;

esp_err_t initCamera() {
  camera_config_t config = {};
  config.ledc_channel = LEDC_CHANNEL_0;
  config.ledc_timer = LEDC_TIMER_0;
  config.pin_d0 = xiao_camera::data[0];
  config.pin_d1 = xiao_camera::data[1];
  config.pin_d2 = xiao_camera::data[2];
  config.pin_d3 = xiao_camera::data[3];
  config.pin_d4 = xiao_camera::data[4];
  config.pin_d5 = xiao_camera::data[5];
  config.pin_d6 = xiao_camera::data[6];
  config.pin_d7 = xiao_camera::data[7];
  config.pin_xclk = xiao_camera::xclk;
  config.pin_pclk = xiao_camera::pclk;
  config.pin_vsync = xiao_camera::vsync;
  config.pin_href = xiao_camera::href;
  config.pin_sccb_sda = xiao_camera::sda;
  config.pin_sccb_scl = xiao_camera::scl;
  config.pin_pwdn = xiao_camera::power_down;
  config.pin_reset = xiao_camera::reset;
  config.xclk_freq_hz = 20000000;
  config.pixel_format = PIXFORMAT_JPEG;
  config.frame_size = FRAMESIZE_VGA;
  config.jpeg_quality = 12;
  config.fb_count = 2;
  config.grab_mode = CAMERA_GRAB_LATEST;
  config.fb_location = CAMERA_FB_IN_PSRAM;
  return esp_camera_init(&config);
}

bool sendJpeg(uint16_t frame_id, const camera_fb_t &fb) {
  const size_t count = video::packetCount(fb.len);
  if (count == 0 || count > video::kMaxPackets) return false;

  for (uint16_t index = 0; index < count; ++index) {
    const size_t offset = static_cast<size_t>(index) * video::kChunk;
    const uint16_t length = min(video::kChunk, fb.len - offset);
    uint8_t header[video::kHeaderSize];
    video::encodeHeader(header, frame_id, index, count, length);

    if (!udp.beginPacket(destination, kVideoPort) ||
        udp.write(header, sizeof(header)) != sizeof(header) ||
        udp.write(fb.buf + offset, length) != length || !udp.endPacket()) {
      return false;
    }
    if (index + 1u < count) delay(1);
  }
  return true;
}

void streamFrame(uint32_t start) {
  last_start = start;
  const uint16_t frame_id = next_frame_id++;
  camera_fb_t *fb = esp_camera_fb_get();
  const uint32_t acquired = millis();
  const uint32_t send_start = millis();
  const size_t length = fb ? fb->len : 0;
  const bool sent = fb && sendJpeg(frame_id, *fb);
  const uint32_t send_ms = millis() - send_start;
  if (fb) esp_camera_fb_return(fb);

  if (WiFi.status() == WL_CONNECTED && udp.beginPacket(destination, kTelemetryPort)) {
    udp.printf("VID id=%u ts=%lu len=%u enc=%lu send=%lu ok=%u rssi=%d\n",
               static_cast<unsigned>(frame_id), static_cast<unsigned long>(acquired),
               static_cast<unsigned>(length), static_cast<unsigned long>(acquired - start),
               static_cast<unsigned long>(send_ms), sent ? 1u : 0u,
               static_cast<int>(WiFi.RSSI()));
    udp.endPacket();
  }
}
}  // namespace

void setup() {
  Serial.begin(115200);
  if (!destination.fromString(UDP_TARGET_IP) ||
      destination[0] == 0 || destination[0] >= 224) {
    Serial.println("Set UDP_TARGET_IP to the receiver's unicast IPv4 address");
    return;
  }
  const esp_err_t error = initCamera();
  if (error != ESP_OK) {
    Serial.printf("Camera initialization failed (0x%x)\n", static_cast<unsigned>(error));
    return;
  }
  WiFi.persistent(false);
  WiFi.mode(WIFI_STA);
  WiFi.setSleep(false);
  WiFi.setAutoReconnect(true);
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  Serial.println("Connecting to Wi-Fi...");
  ready = true;
}

void loop() {
  if (!ready || WiFi.status() != WL_CONNECTED) {
    if (connected) {
      udp.stop();
      Serial.println("Wi-Fi disconnected");
      connected = false;
    }
    delay(100);
    return;
  }
  if (!connected) {
    connected = true;
    Serial.printf("Wi-Fi connected, camera=%s receiver=%s:%u\n",
                  WiFi.localIP().toString().c_str(), destination.toString().c_str(),
                  static_cast<unsigned>(kVideoPort));
  }
  const uint32_t now = millis();
  if (now - last_start >= kFrameIntervalMs) streamFrame(now);
  delay(1);
}
