# 実機検証計画 / Hardware test plan

## English

Use a trusted and locally permitted network. Before transmitting, verify
the equipment, antenna and operating conditions for both endpoints.
Record the source revision, sensor, radio and antenna models, OS, channel,
width, distance, obstacles, lighting, duration and whether recording was on.

1. Flash the camera, capture its serial startup messages, and verify Wi-Fi,
   the live viewer, telemetry CSV, and AVI recording and playback. Keep the
   viewer open during AP interruption and camera reboot tests, and record
   the time to the first recovered frame. Start a new viewer and CSV to
   measure relative delay after a reboot.
2. Repeat a 60 s baseline three times, then run a 30-minute session.
   Record received and displayed FPS, ID gaps, overwritten frames, decode
   failures, JPEG bytes, RSSI, interruptions and their duration. Record
   p50, p95 and p99 for relative delay. Report the received telemetry
   subset separately from any independently counted sender total.
3. For outdoor range, document both antenna heights and line of sight, and
   change one condition at a time. Record stalls and recovery as well as
   reception. To measure absolute camera-to-display latency, film an LED
   and its image on the display together with a high-speed camera. Count
   frames between the visible changes, divide by the capture rate, and
   report timing resolution and display refresh rate.

See the [indoor results and experimental setup](hardware_test_results.md).
Controlled outdoor measurements and absolute display latency remain open.

## 日本語

この計画は合成 JPEG のホストテストとは別に実施します。記録項目は、コミット、
カメラ基板・センサ型番、対象のアンテナと技適番号、AP と PC、OS、チャネル、
帯域幅、距離と遮蔽物、試験時間、録画の有無です。撮影にはテストチャートを使います。
両端の使用機器・アンテナと運用条件は試験前に確認し、適法で信頼できるネットワークを使用します。

## 起動・通信

1. [日本語 README](../README_ja.md) に従い、USB で書き込み、115200 baud で起動ログ
   を確認します。カメラの初期化エラーの有無、Wi-Fi への接続、PC の宛先を記録します。
2. 受信許可を試験インターフェースに限定し、PC でライブ映像を開きます。
   明暗や動きの異なるチャートで、映像の方向、連続性、デコード失敗数を確認します。
   60 秒間の AVI と CSV を収録し、終了後に AVI を再生して CSV の各イベントを確認します。
3. カメラを再起動し、ビューアーを起動したまま映像復帰を確認します。
   次に AP との接続を一時的に切断し、再接続から映像が戻るまでの時間とログを記録します。
   再起動後の相対遅延の計測ではビューアーを開き直し、新しい CSV に記録します。

## 通信品質と相対遅延

1. 近距離の見通し条件を基準にし、距離・遮蔽物を一つずつ変更します。
   各条件で同じチャートを 60 秒ずつ 3 回撮影します。録画を有効・無効にした測定も行い、
   受信 FPS、表示 FPS、`gaps`、`superseded`、デコード失敗数、JPEG バイト数、
   映像の途絶時間と復帰を記録します。30 分の連続試験も行います。屋外では両端の
   アンテナ高と見通し条件を記録します。
2. CSV の `vid` 行で `send_ok=0` の割合と RSSI の分布を記録します。
   `send_ok=1` の受信済み `vid` 行のうち `match` が得られた割合を計算し、
   テレメトリが届いたフレームを母数とした到達・再構成の指標として扱います。
   `match` がない `frame` 行も数え、テレメトリ欠損や照合条件の影響を確認します。
   正確な UDP パケット欠損率を求める場合は送受信側のパケット記録が必要です。
3. `match` の `relative_delay_ms` から各回の p50、p95、p99、最大値、サンプル数を報告します。
   基準は毎回の最初の照合フレームです。別試行の基準点や長時間のクロックドリフトを
   絶対値として比較しないでください。

## 絶対的な映像表示遅延

カメラの画角に点滅 LED を入れ、実物の LED と PC 画面内の LED が同時に写るよう
別の高速度カメラを設置します。点灯の時間差を撮影フレーム数と撮影 FPS から換算し、
少なくとも 30 回のサンプルから中央値、p95、最大値を出します。
高速度カメラの時間分解能、モニターのリフレッシュレート、LED と画面内の測定位置、
照明・露光条件を併記します。撮影から表示までの遅延にはセンサの読み出し、
カメラバッファ、ネットワーク、描画とディスプレイ更新が含まれます。

[室内実機結果と実験機器構成](hardware_test_results.md)を参照してください。条件をそろえた
屋外通信距離の測定と絶対表示遅延の測定は未実施です。
