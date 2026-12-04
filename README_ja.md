# OpenFPV Core

[English](README.md)

Seeed Studio XIAO ESP32-S3 Sense と PC で構成する、カメラ専用のデジタル FPV 映像伝送基盤です。
VGA の JPEG 画像を Wi-Fi と IPv4 UDP で送り、Python/OpenCV で最新の完成フレームを表示します。
MJPEG 録画と通信評価用 CSV を保存できます。初期目標バージョンは **v0.1.0** です。

## 必要機材

- Seeed Studio XIAO ESP32-S3 **Sense**、カメラ拡張基板とカメラモジュール、使用条件に合った
  Wi-Fi アンテナ。基板の電源を切った状態で取り付けてください。
  [Seeed のカメラ接続手順](https://wiki.seeedstudio.com/xiao_esp32s3_camera_usage/)
- 書き込み・給電用の USB-C データケーブルと、Python 3.10〜3.13 が使える PC。
  ライブ表示にはデスクトップ環境と OpenCV の GUI バックエンドが必要です。
- 信頼できる 2.4 GHz の Wi-Fi。カメラから PC へ通信できる既存のアクセスポイントまたは
  PC の 2.4 GHz ホットスポットを利用できます。PC は同じ LAN に有線接続しても構いません。

## ビルドと書き込み

リポジトリのルートで実行します。Windows では `python3` を `py -3` に、
`.venv/bin/` 以下のコマンドを
`.venv\Scripts\python.exe` と `.venv\Scripts\pio.exe` に読み替えてください。
PowerShell では `cp` の代わりに `Copy-Item` を使えます。

```sh
python3 -m venv .venv
.venv/bin/python -m pip install platformio==6.1.18 -r tools/requirements.txt
cp include/wifi_config.h.example include/wifi_config.h
```

1. PC を使用する LAN に接続し、そのインターフェースの IPv4 アドレスを確認します。
   Linux なら `ip addr`、Windows なら `ipconfig` が使えます。
2. Git 管理対象外の `include/wifi_config.h` を編集します。2.4 GHz Wi-Fi の
   `WIFI_SSID`、`WIFI_PASSWORD` と、PC の IPv4 アドレス `UDP_TARGET_IP` を設定します。
   PC の IP が変わった場合は設定を更新して書き込み直します。
3. USB で基板を接続し、下記のコマンドを実行します。ポートを自動選択できない場合は
   `pio device list` で確認し、`--upload-port PORT` を指定します。必要なら BOOT を
   押したまま RESET を押して放し、最後に BOOT を放して書き込みモードにします。
   115200 baud のシリアルモニターに、カメラ側の IPv4 や起動診断が出ます。
   表示を見逃した場合はモニターを開いたまま基板をリセットします。

```sh
.venv/bin/pio run -j 2
.venv/bin/pio run -j 2 -t upload
.venv/bin/pio device monitor
```

## 表示と録画

信頼できるインターフェースでカメラからの受信 UDP **5000** を許可します。
テレメトリを記録する場合は UDP **8890** も許可します。端末間通信を遮断する
ゲスト Wi-Fi や AP の設定を確認してください。次を実行し、終了時は **q** または
**Esc** を押します。受信・表示 FPS は端末に表示されます。

```sh
.venv/bin/python -m tools.udp_viewer
```

時間を決めて収録する例です。`--source` にはカメラの実際の IPv4 を指定してください。
`--bind` には受信に使う PC 側の IPv4 を指定できます。GUI が不要なら
`--headless` を追加してください。

```sh
.venv/bin/python -m tools.udp_viewer --source 192.0.2.2 --duration 60 \
  --record trial.avi --record-fps 20 --metrics trial.csv
```

録画するのはビューアーが取り出してデコードしたフレームです。AVI の再生 FPS は
指定値に固定されるため、実際の収録時間と再生時間は一致しない場合があります。
録画やデコードの負荷は表示 FPS に影響します。出力先には新規ファイル名を指定します。

CSV には完成フレーム、受信した `VID` テレメトリ、両者を対応付けた観測値が入ります。
相対遅延は最初の対応フレームを基準とした到着タイミングの変化で、機器間の
クロックドリフトを含みます。絶対的な片道伝送遅延や撮影から画面表示までの遅延を
求めるには別の計測が必要です。[通信仕様書](docs/udp_stream_spec.md)と
[実機検証計画](docs/hardware_test_plan.md)を参照してください。

## 無線・セキュリティ・プライバシー

信頼できる隔離ネットワークで運用してください。映像とテレメトリの UDP 通信には
アプリケーション層の暗号化と認証がありません。ファイアウォールの受信許可は
試験用ネットワークに限定し、ポートをインターネットに公開しないでください。
人が映る撮影や録画では同意を得て、認証情報・録画・ログを Git に含めないでください。
送信前に両端の無線機器の利用条件を確認します。日本国内では実機の技適表示・番号と、
アンテナの組み合わせ・運用設定が認証条件に合うことを確認してください。
[セキュリティと無線の詳細](SECURITY.md)

## 検証状況とライセンス

合成 JPEG による PC 側の検証を用意しています。書き込み、カメラ、Wi-Fi 再接続、
電波環境での性能、絶対的な表示遅延は実機試験が必要です。性能は測定条件に依存します。

自作コードは [MIT](LICENSE) です。参照元のコミット、著作権表示、依存ライセンスは
[第三者通知](THIRD_PARTY_NOTICES.md)に記載しています。一般公開前に所有者が権利を確認します。
