# OpenFPV Core v0.1.0 release notes / リリースノート

The first experimental version streams VGA JPEGs from a XIAO ESP32-S3
Sense over standard Wi-Fi and IPv4 UDP. The Python/OpenCV viewer
reassembles frames, displays the latest complete image, records MJPEG AVI,
and logs received JPEG and telemetry measurements.

- Local and CI tests cover wire format, UDP reassembly under loss,
  duplication and reordering, frame sequence rollover, bounded buffering,
  scheduling and recording. PlatformIO builds the camera firmware.
- An indoor hardware test verified camera-to-display streaming, Wi-Fi
  recovery, camera restart and recording. In one 30-minute test, the mean
  receive rate was 21.3 FPS, decode failures were zero, and the longest
  complete-frame interval was 3.17 s. [Conditions and results](hardware_test_results.md)
- The display retains the last frame during an interruption without an
  on-screen warning. Do not use it for remote operation that relies solely
  on video. Start a new viewer and CSV after a camera restart. Absolute display
  latency, outdoor range for this version and an overall frame-loss rate remain
  unmeasured.
- Use a user-managed, locally permitted network. Radio hardware selection,
  configuration and certification are outside project support. Experimental
  hardware names describe the measurement setup. [Support and radio policy](../SECURITY.md)

## 日本語

初期実験版では、XIAO ESP32-S3 Sense から VGA JPEG を標準 Wi-Fi/IP ネットワーク上の
UDP で送信します。Python/OpenCV ビューアーは JPEG を再構成して最新フレームを表示し、
MJPEG AVI の保存と、受信フレーム・テレメトリの計測に対応します。

- ローカルと CI で通信形式、欠損・重複・順序逆転、番号循環、バッファ制限、
  最新フレーム優先、録画を検証します。PlatformIO でカメラファームウェアをビルドします。
- 室内で映像表示、Wi-Fi 再接続、カメラ再起動後の復帰、録画を確認しました。30 分の試行では
  平均受信 21.3 FPS、復号失敗 0 件、完成フレームの最長到着間隔 3.17 秒でした。
  [実験機器構成と実測値](hardware_test_results.md)
- 途絶時は画面に警告が出ず、最後の画像が残ります。映像だけに依存した遠隔操縦には使用しないでください。
  カメラの再起動後はビューアーを開き直し、新しい CSV に
  記録してください。絶対表示遅延、この版の屋外通信距離、全送信試行に対する欠損率は未測定です。
- 無線機器・ネットワークは利用者が使用地域の法令に従って用意します。実験機器の情報は
  計測条件の記録です。[無線とサポート方針](../SECURITY.md)

[MIT License / MIT ライセンス](../LICENSE) · [Third-party notices / 第三者通知](../THIRD_PARTY_NOTICES.md)
