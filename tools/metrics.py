# SPDX-License-Identifier: MIT
"""Bounded correlation of camera VID telemetry and completed UDP JPEGs."""

from collections import OrderedDict
from dataclasses import dataclass
import csv


@dataclass(frozen=True)
class VideoMeta:
    frame_id: int
    camera_ms: int
    jpeg_bytes: int
    acquire_ms: int
    send_ms: int
    send_ok: int
    rssi_dbm: int | None


def parse_vid(data: bytes) -> VideoMeta | None:
    if len(data) > 256:
        return None
    try:
        label, *tokens = data.decode("ascii").split()
        if label != "VID":
            return None
        values = dict(token.split("=", 1) for token in tokens)
        meta = VideoMeta(*(int(values[key]) for key in ("id", "ts", "len", "enc", "send", "ok")),
                         rssi_dbm=int(values["rssi"]) if "rssi" in values else None)
    except (ValueError, KeyError):
        return None
    if (not 0 <= meta.frame_id < 1 << 16
            or not 0 <= meta.jpeg_bytes < 1 << 32
            or not all(0 <= value < 1 << 32 for value in
                       (meta.camera_ms, meta.acquire_ms, meta.send_ms))
            or meta.send_ok not in (0, 1)
            or meta.rssi_dbm is not None and not -127 <= meta.rssi_dbm <= 0):
        return None
    return meta


@dataclass
class Observation:
    created: float
    rx: float | None = None
    size: int | None = None
    meta: VideoMeta | None = None


class MetricsLog:
    """CSV with one row per observation and an additional row per matched pair."""

    window = 2.0
    capacity = 128

    def __init__(self, output):
        self.writer = csv.writer(output)
        self.writer.writerow(("event", "source_ip", "frame_id", "pc_monotonic_ms",
                              "jpeg_bytes", "camera_ms", "acquire_ms", "send_ms",
                              "send_ok", "rssi_dbm", "relative_delay_ms"))
        self.pending: OrderedDict[tuple[str, int], Observation] = OrderedDict()
        self.baseline: tuple[str, float, int] | None = None

    def observe(self, ip: str, frame_id: int, now: float, *,
                size: int | None = None, meta: VideoMeta | None = None) -> None:
        while self.pending and next(iter(self.pending.values())).created + self.window <= now:
            self.pending.popitem(last=False)
        key = ip, frame_id
        if key not in self.pending:
            if len(self.pending) == self.capacity:
                self.pending.popitem(last=False)
            self.pending[key] = Observation(now)
        entry = self.pending[key]
        if meta is None:
            if entry.rx is not None:
                return
            entry.rx, entry.size = now, size
            self.writer.writerow(("frame", ip, frame_id, round(now * 1000, 3),
                                  size, "", "", "", "", "", ""))
        else:
            if entry.meta is not None:
                return
            entry.meta = meta
            self.write_meta("vid", ip, now, meta)

        if entry.rx is None or entry.meta is None:
            return
        matched = entry.meta
        if not matched.send_ok or matched.jpeg_bytes != entry.size:
            return
        if self.baseline is None or self.baseline[0] != ip:
            self.baseline = ip, entry.rx, matched.camera_ms
        _, base_rx, base_camera = self.baseline
        # Signed modular difference handles camera millis() wrap in short runs.
        camera_elapsed = ((matched.camera_ms - base_camera + (1 << 31)) %
                          (1 << 32)) - (1 << 31)
        relative = (entry.rx - base_rx) * 1000 - camera_elapsed
        self.write_meta("match", ip, entry.rx, matched, round(relative, 3))

    def write_meta(self, event, ip, now, meta, relative=None):
        self.writer.writerow((event, ip, meta.frame_id, round(now * 1000, 3),
                              meta.jpeg_bytes, meta.camera_ms, meta.acquire_ms,
                              meta.send_ms, meta.send_ok, meta.rssi_dbm, relative))
