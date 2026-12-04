# Hardware test results / 実機試験結果

## Experimental Setup（実験機器構成）

Indoor test on 2026-12-04 JST, using source revision
`345d9a643cfbbbf894fac98d35ad735a16821ac5`.

| Component / 項目 | Observed configuration / 確認できた構成 |
| --- | --- |
| Camera board / カメラ側 | Seeed Studio XIAO ESP32-S3 Sense |
| Camera module / カメラセンサ | Camera fitted to the Sense expansion board. Exact sensor model unconfirmed. / Sense 拡張基板のカメラを使用。センサ型番は未確認。 |
| Receiver / 基地局 | Raspberry Pi 4 Model B Rev 1.5, HDMI display / HDMI 表示 |
| Receiver OS and runtime / 基地局 OS と実行環境 | Debian GNU/Linux 13 (trixie), Linux aarch64, Python 3.13.5, OpenCV 4.12.0. OS confirmed on the test receiver. / 試験機の OS を実機で確認。 |
| AP radio / AP 用 USB 無線 LAN | USB ID `148f:5572` (Ralink RT5572 USB identification), Linux `rt2800usb` driver. Retail model and hardware revision unconfirmed. / 市販型番とハードウェアリビジョンは未確認。 |
| Antennas / アンテナ | Antennas were fitted. Exact models and whether they shipped with the devices are unconfirmed in the test records. / 装着済み。型番と付属品かどうかは試験記録から未確認。 |
| Network / ネットワーク | Receiver hosted the AP through its USB radio, 2.4 GHz channel 6, 20 MHz, IPv4. / 受信機の USB 無線機で AP を構成。 |
| Stream / 映像伝送 | UDP/MJPEG, VGA 640×480, JPEG quality 12 |

USB identification and AP interface records confirm which device acted as the
radio. USB descriptors do not establish a retail model or hardware revision.
The owner confirmed that the actual equipment and antenna combinations used in
this Japan-based experiment met the applicable certification conditions.

The listed products describe an experiment for reproducibility. They carry no
purchase or use recommendation, general compatibility guarantee or regulatory
approval. Device-specific drivers and configuration are outside
[project support](../SECURITY.md).

USB の識別情報と AP インターフェースの記録を照合しました。USB ID から市販型番や
リビジョンは断定していません。日本国内で実験した機器とアンテナの組み合わせについては、
当該構成の技適条件を満たすことを所有者が確認済みです。

掲載機材は再現性のための実験記録です。購入・使用の推奨、他環境での動作保証や法令適合性の
保証はありません。製品固有のドライバと設定は[サポート範囲](../SECURITY.md)外です。

## Indoor results / 室内実機結果

Flashing, camera capture, Wi-Fi association, UDP reassembly, live HDMI display,
telemetry, and VGA AVI recording and playback were verified. The recording
smoke test produced 1,492 frames and included a lighting change. The three
60-second runs and the 30-minute run used room lighting and disabled AVI
recording. Exact distance, scene motion and sensor model were not recorded.

書き込み、カメラ取得、Wi-Fi 接続、UDP 再構成、HDMI ライブ表示、テレメトリ受信、
VGA AVI の録画・再生を確認しました。録画の動作確認では照明条件が途中で変わり、
1,492 フレームを保存しました。照明点灯後の 60 秒×3 回と 30 分の試験は録画なしで実施しました。
正確な距離、被写体の動き、センサ型番は記録されていません。

| Run / 試行 | Mean RX FPS / 受信 | Mean viewer FPS / 表示 | ID gaps / 欠番 | Superseded / 上書き | Decode failures / 復号失敗 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 60 s (1) | 6.08 | 5.90 | 0 | 11 | 0 |
| 60 s (2) | 23.76 | 23.63 | 2 | 8 | 0 |
| 60 s (3) | 27.87 | 27.73 | 0 | 7 | 0 |
| 30 min / 30 分 | 21.29 | 21.23 | 1,387 | 108 | 0 |

In 30 minutes, the viewer reported 38,309 complete frames. CSV observations
recorded about 611 MB of complete JPEG payload at 2.715 Mbit/s, a median
RSSI of −56 dBm and a longest complete-frame interval of 3.17 s. Ten
approximately one-second reporting windows had zero received FPS. Of 39,113
received telemetry reports, 830 indicated a local send failure. The
independent total of sender attempts across the observation window is unknown.
The frame ID gap count and received telemetry subset cannot establish an
overall frame-loss rate. The 30-minute run's relative-delay p50, p95 and p99
were −57.4, −7.9 and 87.4 ms, referenced to its first matched frame. Absolute
camera-to-display latency was not measured.

The first complete JPEG arrived 1.35 s after the AP reactivation command
returned, and the first matched frame arrived 4.33 s after the board reset
was requested in a separate trial. A single capture spanning a camera reboot
retained its original relative-delay reference. Start a fresh viewer and CSV
for each camera boot. The viewer retains its last image during interruptions.

30 分ではビューアーが完成フレーム 38,309 枚を報告しました。CSV 集計では完成 JPEG
ペイロードが約 611 MB、受信レートが 2.715 Mbit/s、RSSI 中央値が −56 dBm、
完成フレームの最長到着間隔が 3.17 秒でした。約 1 秒ごとの集計で受信 0 FPS は 10 区間あり、
受信したテレメトリ 39,113 件のうち 830 件が送信側の失敗を報告しました。送信総数の独立した
記録がないため、欠番や受信済みテレメトリだけでは全試行の欠損率を算出できません。
相対遅延の p50・p95・p99 は、最初の照合フレームを基準として −57.4、−7.9、87.4 ms でした。
撮影から画面発光までの絶対遅延は未測定です。

AP の再有効化コマンドが戻ってから 1.35 秒で最初の完成 JPEG を取得し、別試行では
カメラの再起動要求から 4.33 秒で最初の照合フレームを取得しました。カメラ再起動を
またぐと CSV の相対遅延基準が残るため、再起動後はビューアーを開き直し、新しい CSV に
記録してください。映像途絶時に最後の画像が画面に残ります。

## Historical outdoor observation / 過去の屋外参考実績

The developer recalls receiving video at up to approximately 150 m with an
earlier FPV Rover prototype in clear outdoor line of sight, with the base
station antenna about 2 m above ground. Detailed logs, conditions and equipment
records are incomplete. This historical observation provides neither a
verified v0.1.0 result nor evidence of steady reception at that distance.
Controlled outdoor measurements on v0.1.0 remain future work. Range and
stability vary with equipment and RF conditions.

開発者による過去の FPV ローバー試作機の屋外試験では、基地局アンテナを地上約 2 m に
設置し、見通しのよい場所で最大約 150 m まで映像受信を確認しました。当時の詳細ログ・
条件・機器構成は十分に確認できておらず、Core v0.1.0 での再現およびその距離での連続受信は
未検証です。距離や安定性は機器と無線環境によって変わります。条件をそろえた
[屋外測定](hardware_test_plan.md)は今後の課題です。
