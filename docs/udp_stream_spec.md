# OpenFPV UDP video protocol

The sender unicasts JPEG frames to a statically configured IPv4 receiver on
UDP **5000**. Each complete JPEG is an independent MJPEG frame. The datagram
format matches the OpenFPV Rover revision identified in the
[third-party notices](../THIRD_PARTY_NOTICES.md). A Rover sender with a fixed
target configured can use this viewer. The Core firmware uses static
configuration and has no inbound application protocol.

This protocol runs over standard IPv4 UDP. Users provide IP reachability
between sender and receiver. AP setup, radio devices and regulatory
configuration are outside the [software support scope](../SECURITY.md).
See the [firmware radio settings](radio_settings.md) for the camera's use of
the SDK.

## UDP 5000

| Offset | Bytes | Unsigned little-endian field |
| --- | ---: | --- |
| 0 | 2 | Frame ID, advances once per camera attempt, wraps 65535 → 0 |
| 2 | 2 | Zero-based chunk index |
| 4 | 2 | Total chunks for the frame, 1–512 |
| 6 | 2 | Number of payload bytes in this datagram, 1–1400 |
| 8 | 4 | Reserved, zero |
| 12 | 4 | Reserved CRC slot, zero |
| 16 | variable | JPEG bytes |

The UDP payload is exactly the 16-byte header plus the declared data. All
chunks except the last contain 1400 bytes. The last may also be full. Thus
the maximum datagram payload is 1416 bytes and the maximum JPEG is 716800
bytes. Plan for an IPv4 path MTU of at least 1444 bytes without IP options.
There are no application-level retries, acknowledgments or checksums.

The PC viewer accepts one stream. It groups chunks by source IPv4, source
UDP port and frame ID, keeps the first chunk for a repeated index and checks
the reconstructed JPEG's SOI and EOI markers. OpenCV validates and decodes
the selected JPEG. The first completed frame selects its source endpoint.
A newer ID satisfies `0 < ((id - last_id) & 0xffff) < 32768`. Completion of a
newer frame removes pending older frames. After 500 ms without a completed
frame, a new sequence or endpoint can be selected. The viewer holds at most
eight pending frames (at most about 5.5 MiB of chunk payload, plus object and
assembly overhead). A partial frame expires 500 ms after its first chunk.
When full, the buffer evicts the oldest partial frame by first arrival.

A separate receiver thread reassembles UDP datagrams. The renderer consumes
a single slot that is overwritten when a newer complete JPEG arrives. The
kernel UDP receive queue, in-flight decode, OpenCV event loop, optional
recording and monitor refresh can all contribute delay.

## UDP 8890

The camera sends one ASCII `VID` line after a frame attempt if Wi-Fi is
connected. It sends to the same configured IPv4 address. Example:

```text
VID id=42 ts=105032 len=45317 enc=4 send=31 ok=1 rssi=-56
```

| Key | Meaning |
| --- | --- |
| `id` | Same 16-bit frame ID as on UDP 5000 |
| `ts` | Sender millis() at camera framebuffer acquisition return, wraps modulo 2³² |
| `len` | Framebuffer length in bytes, zero if acquisition failed |
| `enc` | Elapsed time spent acquiring the buffer, in ms. The key is inherited and this does not isolate JPEG encoding |
| `send` | Elapsed time in local video send path, in ms, including chunk pacing |
| `ok` | 1 if all chunks were accepted locally, 0 on camera, size or local send failure |
| `rssi` | Wi-Fi receive signal strength reported by the camera, in dBm |

Telemetry itself can be lost. Local send acceptance does not confirm
delivery. The viewer accepts legacy `VID` lines that omit `rssi` and ignores
extra fields. CSV correlation uses source IPv4, frame ID, and equal JPEG
length with `ok=1`. Pending observations expire after two seconds and are
limited to 128 keys. Capture one camera per run. Restart the viewer with a
new CSV after a camera reboot or source change. Reusing a viewer session
across a reboot at the same source IP can retain the old delay reference.

## Measurement

The terminal reports complete JPEG FPS and decoded/viewed FPS. `gaps`
counts forward ID gaps between completed frames in an active sequence;
it includes incomplete frames and any earlier frames suppressed by a newer
completion. It excludes gaps across the 500 ms sequence reset. `superseded`
counts complete JPEGs overwritten in the one-frame display slot.

CSV `frame` rows record completed JPEGs, `vid` rows record received sender
reports including failures, and `match` rows carry paired clock samples.
`pc_monotonic_ms` is sampled in userspace at completed-frame arrival for
`frame`/`match`, or telemetry receipt for `vid`. For a matched frame i,

```text
relative_delay_ms(i) = (pc_rx_ms(i) - pc_rx_ms(reference))
                      - modular_difference(camera_ts(i), camera_ts(reference))
```

The reference is the first matched observation. Negative values are
possible. The calculation covers 32-bit clock rollover in a test shorter
than half the timer period. Report short runs to limit drift. The value
describes variation from the baseline between framebuffer acquisition
return and completed JPEG receipt. It includes sender pacing and receiver
scheduling. Absolute one-way delay requires a synchronized reference.
Camera-to-screen delay also includes camera buffering, decode, render and
display effects. See the [hardware test plan](hardware_test_plan.md).
