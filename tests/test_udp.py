# SPDX-License-Identifier: MIT
import os
import socket
import subprocess
import time
import unittest

import cv2
import numpy as np

from tools.udp_frames import CHUNK_SIZE, HEADER, FrameBuffer, parse_packet
from tools.udp_viewer import Receiver

PEER = ("192.0.2.1", 3456)
MARKERS = b"\xff\xd8\xff\xd9"


def packets(frame_id, jpeg=MARKERS):
    parts = [jpeg[i:i + CHUNK_SIZE] for i in range(0, len(jpeg), CHUNK_SIZE)]
    return [HEADER.pack(frame_id, i, len(parts), len(chunk), 0, 0) + chunk
            for i, chunk in enumerate(parts)]


def synthetic_jpeg(seed=17):
    rng = np.random.default_rng(seed)
    image = rng.integers(0, 256, (96, 128, 3), dtype=np.uint8)
    ok, encoded = cv2.imencode(".jpg", image)
    assert ok
    return encoded.tobytes()


class ProtocolTest(unittest.TestCase):
    def test_cpp_wire_compatibility(self):
        binary = os.environ.get("OPENFPV_PROTOCOL_TEST")
        if not binary:
            self.skipTest("set OPENFPV_PROTOCOL_TEST to the compiled C++ test")
        data = subprocess.check_output([binary])
        self.assertEqual(data, bytes.fromhex("ffff0000010004000000000000000000ffd8ffd9"))
        self.assertEqual(parse_packet(data), (65535, 0, 1, MARKERS))

    def test_invalid_packet_fields(self):
        for fields in ((0, 0, 0, 4, 0, 0), (0, 0, 513, 4, 0, 0), (0, 1, 1, 4, 0, 0),
                       (0, 0, 1, 1401, 0, 0), (0, 0, 2, 4, 0, 0), (0, 0, 1, 0, 0, 0),
                       (0, 0, 1, 4, 1, 0), (0, 0, 1, 4, 0, 1), (0, 0, 1, 3, 0, 0)):
            with self.subTest(fields=fields):
                self.assertIsNone(parse_packet(HEADER.pack(*fields) + MARKERS))
        self.assertIsNone(parse_packet(b"\0" * 15))
        self.assertIsNone(FrameBuffer().add_datagram(packets(7, b"xxxx")[0], PEER))

    def test_loss_duplicates_reverse_order_and_newest(self):
        old = packets(8, synthetic_jpeg())
        newest_jpeg = synthetic_jpeg()
        newest = packets(9, newest_jpeg)
        buffer = FrameBuffer()
        for part in old[1:]:
            self.assertIsNone(buffer.add_datagram(part, PEER, now=10))
        for part in reversed(newest[1:]):
            self.assertIsNone(buffer.add_datagram(part, PEER, now=10.1))
            self.assertIsNone(buffer.add_datagram(part, PEER, now=10.1))
        self.assertEqual(buffer.add_datagram(newest[0], PEER, now=10.1), (9, newest_jpeg))
        self.assertEqual(buffer.frames, {})
        self.assertIsNone(buffer.add_datagram(old[0], PEER, now=10.2))
        self.assertIsNone(buffer.add_datagram(newest[0], PEER, now=10.2))

    def test_wrap_and_ambiguous_half_range(self):
        buffer = FrameBuffer()
        for fid in (65534, 65535, 0, 1):
            self.assertEqual(buffer.add_datagram(packets(fid)[0], PEER, now=4), (fid, MARKERS))
        for fid in (65535, 32769, 1):
            self.assertIsNone(buffer.add_datagram(packets(fid)[0], PEER, now=4.1))
        self.assertEqual(buffer.add_datagram(packets(0)[0], PEER, now=4.5), (0, MARKERS))

    def test_expiry_capacity_and_source_isolation(self):
        buffer = FrameBuffer(max_frames=2, gc_seconds=0.5)
        jpeg = b"\xff\xd8" + b"x" * CHUNK_SIZE + b"\xff\xd9"
        for i in range(3):
            buffer.add_datagram(packets(i, jpeg)[0], PEER, now=2.5 + i * 0.125)
        self.assertEqual(set(buffer.frames), {(PEER, 1), (PEER, 2)})
        buffer.expire(3.125)
        self.assertEqual(set(buffer.frames), {(PEER, 2)})
        other = (PEER[0], PEER[1] + 1)
        tail = packets(2, jpeg)[1]
        self.assertIsNone(buffer.add_datagram(tail, other, now=3.125))
        self.assertEqual(buffer.add_datagram(tail, PEER, now=3.125), (2, jpeg))
        self.assertIsNone(buffer.add_datagram(packets(3)[0], other, now=3.25))
        self.assertEqual(buffer.add_datagram(packets(0)[0], other, now=3.625), (0, MARKERS))


class LoopbackTest(unittest.TestCase):
    def test_udp_faults_and_one_slot_before_decode(self):
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as inbound, \
                socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sender:
            inbound.bind(("127.0.0.1", 0))
            dest = inbound.getsockname()
            receiver = Receiver(inbound, source="127.0.0.1")
            receiver.start()
            self.addCleanup(receiver.close)
            jpeg = synthetic_jpeg()
            newest_jpeg = synthetic_jpeg(seed=18)
            for fid, data in ((65535, jpeg), (0, jpeg), (1, MARKERS), (2, newest_jpeg)):
                chunks = packets(fid, data)
                # Omit frame 0's first packet, repeat a chunk and reverse the order.
                for chunk in reversed(chunks[1:] if fid == 0 else chunks):
                    sender.sendto(chunk, dest)
                sender.sendto(chunks[-1], dest)
            end = time.monotonic() + 2
            while receiver.snapshot().complete < 3 and time.monotonic() < end:
                time.sleep(0.005)
            stats = receiver.snapshot()
            self.assertEqual((stats.complete, stats.gaps, stats.superseded), (3, 1, 2))
            newest = receiver.take_latest()
            self.assertEqual(newest, newest_jpeg)
            self.assertIsNone(receiver.take_latest())
            image = cv2.imdecode(np.frombuffer(newest, dtype=np.uint8), cv2.IMREAD_COLOR)
            self.assertEqual(image.shape, (96, 128, 3))
