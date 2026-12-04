# ESP32-S3 radio settings / 無線設定

The firmware target is `seeed_xiao_esp32s3` with PlatformIO Espressif32 7.0.1,
Arduino-ESP32 2.0.17 and its bundled ESP-IDF 4.4.7. These versions were checked
against the build packages and ESP-IDF metadata in the tested image.
[PlatformIO release details](https://github.com/platformio/platform-espressif32/releases/tag/v7.0.1)

| Topic | Firmware and SDK behavior |
| --- | --- |
| Station and channel selection | Core uses `WIFI_STA` and `WiFi.begin(ssid, password)`. The Arduino channel argument defaults to 0, leaving channel selection to the SDK and the AP it joins. Core performs no channel or BSSID selection and starts no AP. |
| Default country and channel range | The ESP-IDF 4.4.7 documentation and header describe `CN`, start channel 1, 13 channels and `WIFI_COUNTRY_POLICY_AUTO` as the factory SDK defaults. This describes the default country record. Available channels depend on the effective country and hardware. |
| AP country information | The documented AUTO policy takes the connected AP's Country Information Element when present and uses the configured station country when absent or disconnected. The driver documents passive scanning on channels 12–14 where available under AUTO. Core neither supplies a country record nor disables the SDK's regional controls. |
| Transmit power | The packaged ESP32-S3 `sdkconfig` has `CONFIG_ESP_PHY_MAX_WIFI_TX_POWER=20`. This is the PHY build-time maximum in dBm. Actual power depends on the PHY, channel, data rate, calibration and applicable radio configuration. The effective runtime cap, conducted power and EIRP were not measured. |
| Application overrides | Core has no calls to `WiFi.setTxPower`, `esp_wifi_set_max_tx_power`, `esp_wifi_set_country`, `esp_wifi_set_country_code` or `esp_wifi_set_channel`. Its `WiFi.setSleep(false)` call selects `WIFI_PS_NONE` for traffic latency. This controls modem sleep. |

The documented fallback country and the SDK power ceiling are not evidence
that a particular configuration meets local regulations. Verify the
certified module and antenna combination, power limits and operating
conditions with the manufacturer and applicable authority. For deployments
where compatibility with the SDK defaults is uncertain, confirm effective
country, channel and power through the vendor's supported procedures
before operating. The SDK's read-only country, channel and maximum-power
queries can help verify driver state before and after association. A
reported power limit still leaves actual output and antenna gain to be
checked separately. [ESP-IDF Wi-Fi API](https://docs.espressif.com/projects/esp-idf/en/v4.4.7/esp32s3/api-reference/network/esp_wifi.html) ·
[Country policy and scanning](https://docs.espressif.com/projects/esp-idf/en/v4.4.7/esp32s3/api-guides/wifi.html#wi-fi-country-code) ·
[PHY configuration](https://docs.espressif.com/projects/esp-idf/en/v4.4.7/esp32s3/api-reference/kconfig.html#config-esp-phy-max-wifi-tx-power) ·
[Arduino station declaration](https://github.com/espressif/arduino-esp32/blob/2.0.17/libraries/WiFi/src/WiFiSTA.h) ·
[Arduino Wi-Fi implementation](https://github.com/espressif/arduino-esp32/blob/2.0.17/libraries/WiFi/src/WiFiGeneric.cpp) ·
[Seeed's board certification notes](https://files.seeedstudio.com/wiki/XIAO/Seeed_Studio_XIAO_ESP32-S3_Series_Datasheet-26.11.3.pdf#page=97)

## 日本語

PlatformIO Espressif32 7.0.1 の Arduino-ESP32 2.0.17 と、それに組み込まれた
ESP-IDF 4.4.7 を使用しています。Core は STA として接続し、チャネル引数の既定値 0 に
より、SDK の探索と接続先 AP にチャネル選択を委ねます。

ESP-IDF 4.4.7 の既定の国情報は `CN`、1〜13 チャネル、`WIFI_COUNTRY_POLICY_AUTO` です。
接続先 AP が国情報を通知する場合は SDK がその情報を使用し、通知がない場合や切断後は
端末の設定に戻ります。使用可能なチャネルは有効な地域設定と機器によって決まります。

同梱 SDK の ESP32-S3 構成では `CONFIG_ESP_PHY_MAX_WIFI_TX_POWER=20` が設定されています。
これは dBm で表した PHY のビルド時上限です。試験時に有効だった出力上限、実際の伝導電力、
アンテナを含む EIRP は測定していません。Core は送信出力や国・チャネルの変更 API を
呼び出しません。`WiFi.setSleep(false)` は通信遅延を抑えるための Wi-Fi モデム省電力設定です。

SDK の既定値から各国の法令適合性は判断できません。使用するモジュールとアンテナの
認証条件を機器メーカーや管轄当局の情報で確認してください。整合が不明な場合は、
利用前にメーカーが提供する手順で実効国設定、チャネル、出力を確認します。
SDK の読み取り専用 API で接続前後の国・チャネル・最大出力設定を確認できます。
出力上限の取得に加え、実際の出力とアンテナ利得は別途確認が必要です。
[ESP-IDF 4.4.7 の国設定とスキャン仕様](https://docs.espressif.com/projects/esp-idf/en/v4.4.7/esp32s3/api-guides/wifi.html#wi-fi-country-code) ·
[Seeed の認証資料](https://files.seeedstudio.com/wiki/XIAO/Seeed_Studio_XIAO_ESP32-S3_Series_Datasheet-26.11.3.pdf#page=97)
