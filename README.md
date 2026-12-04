# OpenFPV Core

[日本語](README_ja.md)

A camera-only digital FPV link for the Seeed Studio XIAO ESP32-S3 Sense and a PC.
The camera sends VGA JPEG frames over Wi-Fi and IPv4 UDP. The Python/OpenCV
viewer shows the most recent complete frame and can save MJPEG video and
link measurements. The initial target is **v0.1.0**.

## Hardware

- Seeed Studio XIAO ESP32-S3 **Sense** with its camera expansion board, camera
  module, and appropriate Wi-Fi antenna. Install them with the board powered
  off. [Seeed camera setup](https://wiki.seeedstudio.com/xiao_esp32s3_camera_usage/)
- USB-C data cable for flashing and power, and a PC with Python 3.10–3.13.
  Live display requires a desktop and working OpenCV GUI backend.
- A trusted 2.4 GHz Wi-Fi network. An existing access point or a PC-hosted
  2.4 GHz hotspot works if it allows camera-to-PC traffic. The PC can also
  use Ethernet to the same LAN.

## Build and flash

Run from the repository root. On Windows, use `py -3` in place of `python3`,
`.venv\Scripts\python.exe` and
`.venv\Scripts\pio.exe` in place of the commands under `.venv/bin/`. In
PowerShell use `Copy-Item` in place of `cp`.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install platformio==6.1.18 -r tools/requirements.txt
cp include/wifi_config.h.example include/wifi_config.h
```

1. Connect the PC to the chosen LAN. Find its IPv4 address on that LAN
   (for example with `ip addr` on Linux or `ipconfig` on Windows).
2. Edit the ignored `include/wifi_config.h` file. Set `WIFI_SSID` and
   `WIFI_PASSWORD` for the 2.4 GHz network and `UDP_TARGET_IP` to the PC's IPv4
   address. If the PC's address changes, update the file and flash again.
3. Plug in the board and run the commands below. If PlatformIO cannot pick a
   port, use `pio device list` and pass `--upload-port PORT`. If needed, hold
   BOOT while pressing and releasing RESET, then release BOOT to enter the
   bootloader. Open the monitor at 115200 baud for the camera's IPv4 address
   and startup diagnostics. Reset the board with the monitor open if needed.

```sh
.venv/bin/pio run -j 2
.venv/bin/pio run -j 2 -t upload
.venv/bin/pio device monitor
```

## View and record

Allow inbound UDP **5000** from the camera on the trusted interface. Also allow
UDP **8890** if collecting telemetry. Avoid guest/client isolation between the
camera and PC. Run the viewer and press **q** or **Esc** to exit. The terminal
reports received and viewed FPS.

```sh
.venv/bin/python -m tools.udp_viewer
```

For a timed test, substitute the real camera address in this example. Use
`--bind` with the PC's LAN IPv4 to listen on a specific interface,
`--source` with the camera IPv4 to filter datagrams, and `--headless` on a PC
without a GUI.

```sh
.venv/bin/python -m tools.udp_viewer --source 192.0.2.2 --duration 60 \
  --record trial.avi --record-fps 20 --metrics trial.csv
```

Recordings contain the decoded frames consumed by the viewer. The AVI uses
the selected fixed playback FPS, so elapsed playback time can differ from
the measured duration. Recording and decoding can lower viewer FPS. Each
output path must be new.

The CSV contains completed network frames, received `VID` telemetry, and
matched observations. Relative delay compares arrival timing to the first
matched sample and includes clock drift. It measures neither synchronized
one-way delay nor camera-to-screen latency. See the
[protocol](docs/udp_stream_spec.md) for interpretation and the
[hardware test plan](docs/hardware_test_plan.md) for absolute delay measurement.

## Security, radio and privacy

Use a trusted, isolated network. UDP video and telemetry have no
application-layer encryption or authentication. Restrict inbound firewall
rules to the test network and keep these ports off the public internet.
Obtain consent before filming or recording people and keep credentials,
recordings and logs out of Git. Check the local radio rules for both endpoints.
In Japan, verify the actual equipment's Giteki marking and certification
number, the covered antenna combination and operating conditions before use.
[Security details](SECURITY.md)

## Status and license

Host-side tests use synthetic JPEGs. Flashing, the camera module, Wi-Fi
recovery, RF performance and absolute display latency require hardware tests.
Measured performance depends on the test setup.

Project code is [MIT licensed](LICENSE). See [third-party notices](THIRD_PARTY_NOTICES.md)
for the Rover source revision, attribution and dependency licenses. Owner
rights review is required before public distribution.
