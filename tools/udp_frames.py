# SPDX-License-Identifier: MIT
"""Bounded reassembly of the OpenFPV little-endian UDP JPEG protocol."""

from dataclasses import dataclass, field
import struct
import time

HEADER = struct.Struct("<HHHHII")
CHUNK_SIZE = 1400
MAX_PACKETS = 512


def parse_packet(data: bytes) -> tuple[int, int, int, bytes] | None:
    if len(data) < HEADER.size:
        return None
    frame, index, count, size, reserved, crc = HEADER.unpack_from(data)
    if (not 0 <= index < count <= MAX_PACKETS
            or not 1 <= size <= CHUNK_SIZE
            or len(data) != HEADER.size + size
            or (index < count - 1 and size != CHUNK_SIZE)
            or reserved or crc):
        return None
    return frame, index, count, data[HEADER.size:]


def newer(frame: int, previous: int) -> bool:
    return 0 < ((frame - previous) & 0xffff) < 0x8000


@dataclass
class PartialFrame:
    created: float
    count: int
    parts: dict[int, bytes] = field(default_factory=dict)


class FrameBuffer:
    def __init__(self, max_frames: int = 8, gc_seconds: float = 0.5):
        if not 1 <= max_frames <= 32 or not 0 < gc_seconds <= 5:
            raise ValueError("Frame buffer requires 1–32 slots and a timeout of 0–5 seconds")
        self.max_frames = max_frames
        self.gc_seconds = gc_seconds
        self.frames: dict[tuple[tuple[str, int], int], PartialFrame] = {}
        self.last: tuple[tuple[str, int], int, float] | None = None

    def expire(self, now: float) -> None:
        while self.frames:
            oldest = next(iter(self.frames))
            if now < self.frames[oldest].created + self.gc_seconds:
                break
            del self.frames[oldest]

    def add_datagram(
        self, data: bytes, peer: tuple[str, int], *, now: float | None = None
    ) -> tuple[int, bytes] | None:
        packet = parse_packet(data)
        if packet is None:
            return None
        frame, index, count, payload = packet
        now = time.monotonic() if now is None else now
        self.expire(now)

        if self.last is not None:
            last_peer, last_frame, completed = self.last
            if now >= completed + self.gc_seconds:
                self.last = None  # A camera reboot can restart its frame counter.
            elif peer != last_peer or not newer(frame, last_frame):
                return None

        key = (peer, frame)
        pending = self.frames.get(key)
        if pending is None:
            if len(self.frames) == self.max_frames:
                del self.frames[next(iter(self.frames))]
            pending = self.frames[key] = PartialFrame(now, count)
        if count != pending.count:
            return None
        pending.parts.setdefault(index, payload)
        if len(pending.parts) != count:
            return None

        del self.frames[key]
        jpeg = b"".join(pending.parts[i] for i in range(count))
        if not jpeg.startswith(b"\xff\xd8") or not jpeg.endswith(b"\xff\xd9"):
            return None
        self.last = (peer, frame, now)
        self.frames = {key: value for key, value in self.frames.items()
                       if key[0] == peer and newer(key[1], frame)}
        return frame, jpeg
