// SPDX-License-Identifier: MIT
#pragma once

#include <stddef.h>
#include <stdint.h>

namespace video {
constexpr size_t kChunk = 1400;
constexpr size_t kHeaderSize = 16;
constexpr size_t kMaxPackets = 512;

inline size_t packetCount(size_t bytes) {
  return bytes / kChunk + (bytes % kChunk != 0);
}

inline void encodeHeader(uint8_t (&out)[kHeaderSize], uint16_t frame_id,
                         uint16_t index, uint16_t count, uint16_t size) {
  const uint16_t fields[] = {frame_id, index, count, size};
  for (size_t i = 0; i < 4; ++i) {
    out[i * 2] = static_cast<uint8_t>(fields[i]);
    out[i * 2 + 1] = static_cast<uint8_t>(fields[i] >> 8);
  }
  for (size_t i = 8; i < kHeaderSize; ++i) out[i] = 0;
}
}  // namespace video
