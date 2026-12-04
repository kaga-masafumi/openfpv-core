#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Receive, display and optionally record an OpenFPV UDP/MJPEG stream."""

import argparse
from contextlib import ExitStack
from dataclasses import dataclass
from ipaddress import IPv4Address
import math
import os
from pathlib import Path
import select
import socket
import sys
import threading
import time

os.environ.setdefault("OPENCV_IO_MAX_IMAGE_PIXELS", str(4096 * 2160))

import cv2
import numpy as np

if __package__:
    from .metrics import MetricsLog, parse_vid
    from .udp_frames import FrameBuffer
else:
    from metrics import MetricsLog, parse_vid
    from udp_frames import FrameBuffer


@dataclass
class ReceiverStats:
    complete: int = 0
    gaps: int = 0
    superseded: int = 0


class Receiver(threading.Thread):
    """Drain sockets on a dedicated thread and overwrite the single display slot."""

    def __init__(self, video, telemetry=None, source=None, metrics=None):
        super().__init__()
        self.video = video
        self.telemetry = telemetry
        self.source = source
        self.metrics = metrics
        self.frames = FrameBuffer()
        self.stopping = threading.Event()
        self.lock = threading.Lock()
        self.latest: bytes | None = None
        self.stats = ReceiverStats()
        self.error: Exception | None = None

    def take_latest(self):
        with self.lock:
            jpeg, self.latest = self.latest, None
            return jpeg

    def snapshot(self):
        with self.lock:
            return ReceiverStats(self.stats.complete, self.stats.gaps, self.stats.superseded)

    def run(self):
        sockets = [self.video]
        if self.telemetry is not None:
            sockets.append(self.telemetry)
        try:
            while not self.stopping.is_set():
                readable, _, _ = select.select(sockets, [], [], 0.1)
                self.frames.expire(time.monotonic())
                for sock in readable:
                    data, peer = sock.recvfrom(2048)
                    if self.source is not None and self.source != peer[0]:
                        continue
                    now = time.monotonic()
                    if sock is self.video:
                        self.receive_video(data, peer, now)
                    else:
                        meta = parse_vid(data)
                        if meta is not None:
                            self.metrics.observe(peer[0], meta.frame_id, now, meta=meta)
        except (OSError, ValueError) as error:
            self.error = error
            self.stopping.set()

    def receive_video(self, data, peer, now):
        previous = self.frames.last
        frame = self.frames.add_datagram(data, peer, now=now)
        if frame is None:
            return
        frame_id, jpeg = frame
        gap = 0
        # Count forward discontinuities only within the active stream.
        if (previous is not None and previous[0] == peer
                and now < previous[2] + self.frames.gc_seconds):
            gap = ((frame_id - previous[1]) & 0xffff) - 1
        with self.lock:
            self.stats.complete += 1
            self.stats.gaps += gap
            self.stats.superseded += self.latest is not None
            self.latest = jpeg
        if self.metrics is not None:
            self.metrics.observe(peer[0], frame_id, now, size=len(jpeg))

    def close(self):
        self.stopping.set()
        self.join()


def positive(value):
    number = float(value)
    if not math.isfinite(number) or number <= 0:
        raise argparse.ArgumentTypeError("expected a finite positive number")
    return number


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bind", type=IPv4Address, default="0.0.0.0", help="local IPv4 address")
    parser.add_argument("--source", type=IPv4Address, help="accept only this camera IPv4 address")
    parser.add_argument("--headless", action="store_true", help="decode without opening a window")
    parser.add_argument("--duration", type=positive, help="exit after this many seconds")
    parser.add_argument("--record", type=Path, help="new output .avi file (MJPEG)")
    parser.add_argument("--record-fps", type=positive, default=20.0, help="AVI playback FPS")
    parser.add_argument("--metrics", type=Path, help="new CSV file for video and VID observations")
    args = parser.parse_args()
    if args.record and args.record.suffix.lower() != ".avi":
        parser.error("--record requires an .avi filename")
    return args


def listen(stack, host, port):
    sock = stack.enter_context(socket.socket(socket.AF_INET, socket.SOCK_DGRAM))
    sock.bind((str(host), port))
    return sock


def open_recording(stack, path, fps, shape):
    # Reserve the name without replacing an existing recording.
    with path.open("xb"):
        pass
    height, width = shape[:2]
    writer = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"MJPG"), fps, (width, height))
    stack.callback(writer.release)
    if not writer.isOpened():
        raise OSError(f"could not open MJPEG recorder: {path}")
    return writer


def show_stream(args, receiver, stack):
    window = "OpenFPV Core"
    if not args.headless:
        cv2.namedWindow(window, cv2.WINDOW_AUTOSIZE)
        stack.callback(cv2.destroyAllWindows)

    start = last_report = time.monotonic()
    decoded = previous_decoded = failures = 0
    last_stats = ReceiverStats()
    writer = None
    record_shape = None
    while not receiver.stopping.is_set():
        now = time.monotonic()
        if args.duration is not None and now - start >= args.duration:
            break
        jpeg = receiver.take_latest()
        if jpeg is not None:
            try:
                image = cv2.imdecode(np.frombuffer(jpeg, dtype=np.uint8), cv2.IMREAD_COLOR)
            except cv2.error:
                image = None
            if image is None:
                failures += 1
            else:
                decoded += 1
                if not args.headless:
                    cv2.imshow(window, image)
                if args.record is not None:
                    if writer is None:
                        record_shape = image.shape
                        writer = open_recording(stack, args.record, args.record_fps, image.shape)
                    if image.shape != record_shape:
                        raise OSError("JPEG size changed; restart recording with a new output file")
                    writer.write(image)
        if not args.headless:
            key = cv2.waitKey(1) & 0xff
            if key in (27, ord("q")) or cv2.getWindowProperty(window, cv2.WND_PROP_VISIBLE) < 1:
                break
        if jpeg is None:
            receiver.stopping.wait(0.005)
        if now - last_report >= 1:
            stats = receiver.snapshot()
            elapsed = now - last_report
            received_fps = (stats.complete - last_stats.complete) / elapsed
            decoded_fps = (decoded - previous_decoded) / elapsed
            print(f"RX {received_fps:.1f} FPS | {'decode' if args.headless else 'view'} "
                  f"{decoded_fps:.1f} FPS | gaps {stats.gaps} | "
                  f"superseded {stats.superseded} | decode failures {failures}", flush=True)
            last_report, last_stats, previous_decoded = now, stats, decoded

    stats = receiver.snapshot()
    print(f"Completed {stats.complete} | decoded {decoded} | gaps {stats.gaps} | "
          f"superseded {stats.superseded} | decode failures {failures}", flush=True)


def main():
    args = parse_args()
    try:
        with ExitStack() as stack:
            video = listen(stack, args.bind, 5000)
            telemetry = None
            metrics = None
            if args.metrics is not None:
                telemetry = listen(stack, args.bind, 8890)
                metrics = MetricsLog(stack.enter_context(args.metrics.open("x", newline="")))
            receiver = Receiver(video, telemetry, str(args.source) if args.source else None, metrics)
            receiver.start()
            stack.callback(receiver.close)
            print(f"Listening on {args.bind}:5000/udp", flush=True)
            show_stream(args, receiver, stack)
        if receiver.error is not None:
            raise receiver.error
    except KeyboardInterrupt:
        return 0
    except (OSError, ValueError, cv2.error) as error:
        print(f"OpenFPV Core: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
