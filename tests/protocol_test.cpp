// SPDX-License-Identifier: MIT
#include "video_protocol.h"

#include <cassert>
#include <cstdio>

int main() {
  assert(video::packetCount(0) == 0);
  assert(video::packetCount(1) == 1);
  assert(video::packetCount(1400) == 1);
  assert(video::packetCount(1401) == 2);
  assert(video::packetCount(716800) == video::kMaxPackets);
  assert(video::packetCount(716801) == video::kMaxPackets + 1);

  uint8_t header[video::kHeaderSize];
  video::encodeHeader(header, 65535, 0, 1, 4);
  const uint8_t jpeg[] = {0xff, 0xd8, 0xff, 0xd9};
  std::fwrite(header, 1, sizeof(header), stdout);
  std::fwrite(jpeg, 1, sizeof(jpeg), stdout);
}
