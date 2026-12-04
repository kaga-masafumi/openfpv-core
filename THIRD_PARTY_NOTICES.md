# Source attribution and third-party notices

The camera wiring and setup, JPEG packet encoder and sender, Python
reassembler, and portions of the viewer, telemetry and host tests derive from
[OpenFPV Rover at f8538e02635bf985ed716890c840010bb6930e48](https://github.com/kaga-masafumi/openfpv-rover/tree/f8538e02635bf985ed716890c840010bb6930e48).
The source revision was distributed under the MIT permission and disclaimer
text included in [LICENSE](LICENSE). Its original copyright notice is retained
here.

```text
Copyright (c) 2025-2026 Masa_kg_fpv
```

Earlier Apache-2.0 grants continue to apply to versions distributed under
those terms. The project owner must review provenance and rights before
making the source public.

This repository distributes source and installs dependencies separately.
Dependencies retain their respective licenses and copyright notices.

| Component | Attribution and upstream license |
| --- | --- |
| PlatformIO Core 6.1.18 and Espressif32 7.0.1 | PlatformIO contributors. [Core, Apache-2.0](https://github.com/platformio/platformio-core/blob/v6.1.18/LICENSE), [platform, Apache-2.0](https://github.com/platformio/platform-espressif32/blob/v7.0.1/LICENSE). |
| Arduino-ESP32 2.0.17 | Espressif Systems and Arduino contributors. [LGPL-2.1 with component-specific terms](https://github.com/espressif/arduino-esp32/blob/2.0.17/LICENSE.md). |
| ESP-IDF 4.4.7, FreeRTOS, network stacks, toolchains and radio components | Espressif Systems and component authors. [ESP-IDF component notices](https://github.com/espressif/esp-idf/blob/v4.4.7/LICENSE). Toolchains, stacks and precompiled radio libraries retain their package-specific terms. |
| esp32-camera | Espressif Systems and contributors. [Apache-2.0](https://github.com/espressif/esp32-camera/blob/master/LICENSE). The pinned Arduino board package provides the camera SDK. |
| Camera connector pin assignments | Board wiring reference from [Seeed Studio](https://wiki.seeedstudio.com/xiao_esp32s3_camera_usage/). The XIAO pin constants in the source describe the hardware connections. |
| NumPy 2.2.6 | NumPy developers. [BSD-3-Clause and bundled component notices](https://github.com/numpy/numpy/blob/v2.2.6/LICENSE.txt). |
| opencv-python 4.12.0.88 | OpenCV-Python maintainers and OpenCV contributors. [MIT packaging](https://github.com/opencv/opencv-python/blob/88/LICENSE.txt), [Apache-2.0 OpenCV](https://github.com/opencv/opencv/blob/4.12.0/LICENSE). Binary wheels have [additional third-party notices](https://github.com/opencv/opencv-python/blob/88/LICENSE-3RD-PARTY.txt), including FFmpeg and, on Linux non-headless wheels, Qt. |
| Python | Python Software Foundation and contributors. [Python license](https://docs.python.org/3/license.html). |
| GitHub Actions checkout | GitHub and contributors. [MIT](https://github.com/actions/checkout/blob/3d3c42e5aac5ba805825da76410c181273ba90b1/LICENSE). |

Before distributing firmware binaries or packaged dependencies, inventory
the linked and bundled components, retain required notices and satisfy
applicable source, relinking and redistribution terms. PlatformIO packages
and OpenCV wheels may include additional components beyond the source
dependencies listed here.
