// SPDX-License-Identifier: MIT
#pragma once

// XIAO ESP32S3 Sense expansion-board wiring, in camera data-bus order.
// Reference: https://wiki.seeedstudio.com/xiao_esp32s3_camera_usage/
namespace xiao_camera {
constexpr int data[] = {15, 17, 18, 16, 14, 12, 11, 48};
constexpr int xclk = 10;
constexpr int pclk = 13;
constexpr int vsync = 38;
constexpr int href = 47;
constexpr int sda = 40;
constexpr int scl = 39;
constexpr int power_down = -1;
constexpr int reset = -1;
}  // namespace xiao_camera
