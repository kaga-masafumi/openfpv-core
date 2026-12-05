# OpenFPV Core

[日本語](README_ja.md)

OpenFPV Core is experimental, open-source digital video streaming software
for standard Wi-Fi/IP networks. The camera sends VGA JPEG frames over IPv4
UDP. The Python/OpenCV viewer displays the latest complete frame and can save
MJPEG video and link measurements. The first release is **v0.1.0**.

> [!WARNING]
> If the stream stops, the viewer retains the last image without an on-screen
> warning. Do not use OpenFPV Core for remote operation that relies solely on
> the video feed.

## Hardware

- The camera firmware supports the **Seeed Studio XIAO ESP32-S3 Sense**, its
  camera expansion board, a compatible camera module and a Wi-Fi antenna
  covered by the applicable equipment certification. Assemble with the board
  powered off. Use a USB-C data cable for flashing and USB power.
  [Seeed camera setup](https://wiki.seeedstudio.com/xiao_esp32s3_camera_usage/)
- Use a PC or single-board computer with Python 3.10–3.13 and OpenCV on a
  supported OS such as Linux or Windows. Live display requires a working OpenCV
  GUI backend. The indoor hardware test used Linux.
- Provide a trusted IPv4 network with 2.4 GHz Wi-Fi for the camera and UDP
  reachability to the receiver. A standard AP or a user-managed network can
  provide that connection. The receiver can use Wi-Fi or Ethernet. Use radio
  equipment and antennas permitted in the region of use.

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

1. Connect the receiver to the chosen LAN. Find its IPv4 address on that LAN
   (for example with `ip addr` on Linux or `ipconfig` on Windows).
2. Edit the ignored `include/wifi_config.h` file. Set `WIFI_SSID` and
   `WIFI_PASSWORD` for the 2.4 GHz network and `UDP_TARGET_IP` to the receiver's
   IPv4 address. If that address changes, update the file and flash again.
3. Plug in the board and run the commands below. If PlatformIO cannot pick a
   port, use `pio device list` and pass `--upload-port PORT`. If needed, hold
   BOOT while pressing and releasing RESET, then release BOOT to enter the
   bootloader. Open the monitor at 115200 baud for the camera's IPv4 address
   and startup diagnostics. If the board is still in download mode after a
   successful upload, press RESET with BOOT released. Reopen the monitor if
   the serial device reconnects under a different port.

```sh
.venv/bin/pio run -j 2
.venv/bin/pio run -j 2 -t upload
.venv/bin/pio device monitor
```

## View and record

Allow inbound UDP **5000** from the camera on the trusted interface. Also allow
UDP **8890** if collecting telemetry. Avoid guest/client isolation between the
camera and receiver. Run the viewer and press **q** or **Esc** to exit. The
terminal reports received and viewed FPS.

```sh
.venv/bin/python -m tools.udp_viewer
```

For a timed test, substitute the real camera address in this example. Use
`--bind` with the receiver's LAN IPv4 to listen on a specific interface,
`--source` with the camera IPv4 to filter datagrams, and `--headless` on a host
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
matched sample and includes clock drift. Start a new viewer and CSV after
rebooting the camera. Synchronized one-way delay and camera-to-screen
latency require separate measurements. See the
[protocol](docs/udp_stream_spec.md) for interpretation and the
[hardware test plan](docs/hardware_test_plan.md) for absolute delay measurement.

## Radio compliance and support scope

Support covers camera capture, JPEG processing, UDP streaming and reassembly,
display, recording and link measurements. The receiver works with standard
IPv4 sockets and has no specific ground-station adapter or antenna requirement.
Users select the radio equipment, antennas and drivers, configure the AP and
OS network, and operate the equipment according to local regulations and its
certification conditions. Consult the equipment, OS and driver vendors for
these tasks, including transmit-power configuration and device-specific faults.
OpenFPV Core provides experimental software and gives no assurance of range,
link quality, reliability, regulatory compliance or suitability for safety-critical use.
[Security and support policy](SECURITY.md) · [Firmware radio settings](docs/radio_settings.md)

## Security and privacy

Use a trusted, isolated network. UDP video and telemetry have no
application-layer encryption or authentication. Restrict inbound firewall
rules to the test network and keep these ports off the public internet.
Obtain consent before filming or recording people and keep credentials,
recordings and logs out of Git. [Security details](SECURITY.md)

## Status and license

Host tests use synthetic JPEGs. One indoor hardware setup verified VGA video,
recording and recovery after Wi-Fi interruption and camera reboot, with
variable frame rates and occasional stalls. Absolute display latency and
controlled outdoor performance remain unmeasured for v0.1.0.
[Indoor results and Experimental Setup](docs/hardware_test_results.md)

The developer recalls receiving video at up to about 150 m in an earlier
outdoor test of the FPV Rover prototype, with clear line of sight and the base
station antenna about 2 m above ground. Detailed logs and equipment records are
incomplete. This observation is a historical reference for future controlled
range tests, with no verified v0.1.0 range or reliability at that distance.

Project code is [MIT licensed](LICENSE). See [third-party notices](THIRD_PARTY_NOTICES.md)
for the Rover source revision, attribution and dependency licenses. The
project owner has completed the rights review for this release.
[Changelog](CHANGELOG.md) · [v0.1.0 release notes](docs/release-notes-v0.1.0.md)
