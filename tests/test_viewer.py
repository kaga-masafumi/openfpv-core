# SPDX-License-Identifier: MIT
import csv
import io
import os
from pathlib import Path
import socket
import subprocess
import sys
from tempfile import TemporaryDirectory
import time
import unittest

import cv2

from test_udp import packets, synthetic_jpeg
from tools.metrics import MetricsLog, parse_vid


def vid(frame, timestamp, size):
    return f"VID id={frame} ts={timestamp} len={size} enc=2 send=8 ok=1 rssi=-55\n".encode()


class MetricsTest(unittest.TestCase):
    def test_pairing_and_clock_wrap(self):
        output = io.StringIO()
        log = MetricsLog(output)
        ip = "127.0.0.1"
        first = parse_vid(vid(65535, (1 << 32) - 10, 100))
        second = parse_vid(vid(0, 10, 200))
        log.observe(ip, first.frame_id, 2.0, size=100)
        log.observe(ip, first.frame_id, 2.01, meta=first)
        log.observe(ip, second.frame_id, 2.02, meta=second)
        log.observe(ip, second.frame_id, 2.035, size=200)
        log.observe(ip, second.frame_id, 2.04, meta=second)
        rows = list(csv.DictReader(io.StringIO(output.getvalue())))
        self.assertEqual([r["event"] for r in rows], ["frame", "vid", "match", "vid", "frame", "match"])
        self.assertEqual(float(rows[-1]["relative_delay_ms"]), 15.0)

    def test_missing_wrong_source_and_wrong_length(self):
        output = io.StringIO()
        log = MetricsLog(output)
        meta = parse_vid(vid(1, 100, 200))
        log.observe("192.0.2.1", 1, 2.0, meta=meta)
        log.observe("192.0.2.2", 1, 2.1, size=200)
        log.observe("192.0.2.1", 1, 2.2, size=100)
        log.observe("192.0.2.2", 2, 3.0, size=200)
        log.observe("192.0.2.2", 2, 5.1, meta=parse_vid(vid(2, 200, 200)))
        for frame_id in range(1000, 2000):
            log.observe("192.0.2.2", frame_id, 6.0, size=200)
        self.assertLessEqual(len(log.pending), log.capacity)
        self.assertNotIn("match,", output.getvalue())
        self.assertIsNone(parse_vid(b"VID id=0\xff"))
        self.assertIsNone(parse_vid(vid(65536, 0, 1)))
        self.assertIsNone(parse_vid(vid(0, -1, 1)))


class ViewerTest(unittest.TestCase):
    def test_cli_record_and_metrics(self):
        with TemporaryDirectory() as temp, socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sender:
            movie = Path(temp) / "test.avi"
            stats = Path(temp) / "test.csv"
            args = [sys.executable, "-m", "tools.udp_viewer", "--bind", "127.0.0.1",
                    "--source", "127.0.0.1", "--duration", "1.5",
                    "--record", str(movie), "--metrics", str(stats)]
            if os.environ.get("OPENFPV_GUI_TEST") != "1":
                args.append("--headless")
            jpeg = synthetic_jpeg()
            with subprocess.Popen(args, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                  text=True) as viewer:
                try:
                    deadline = time.monotonic() + 5
                    while not stats.exists() and viewer.poll() is None and time.monotonic() < deadline:
                        time.sleep(0.01)
                    for fid in range(18):
                        for chunk in packets(fid, jpeg):
                            sender.sendto(chunk, ("127.0.0.1", 5000))
                        sender.sendto(vid(fid, fid * 50, len(jpeg)), ("127.0.0.1", 8890))
                        time.sleep(0.05)
                    output, _ = viewer.communicate(timeout=5)
                finally:
                    if viewer.poll() is None:
                        viewer.kill()
                        viewer.communicate()
            self.assertEqual(viewer.returncode, 0, output)
            self.assertIn("decode failures 0", output)
            capture = cv2.VideoCapture(str(movie))
            try:
                ok, image = capture.read()
                self.assertTrue(ok, output)
                self.assertEqual(image.shape, (96, 128, 3))
            finally:
                capture.release()
            with stats.open(newline="") as stream:
                events = list(csv.DictReader(stream))
            matched = [row for row in events if row["event"] == "match"]
            self.assertGreaterEqual(len(matched), 2, output)
            self.assertEqual(matched[0]["relative_delay_ms"], "0.0")
