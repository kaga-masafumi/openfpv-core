# Security and responsible operation

- Use a trusted, isolated LAN. Restrict inbound UDP 5000 and optional UDP
  8890 to its interface and the camera's address. The viewer's `--source`
  option filters by IP. The UDP payload has no authentication, encryption or
  replay protection. A host with network access can read or inject traffic.
- Keep Wi-Fi credentials in the ignored `include/wifi_config.h`. Firmware
  built with real settings contains those credentials. Keep that binary,
  recordings and metrics private. Check both capture and sharing permissions.
- Before transmitting, verify local radio requirements at both ends. In
  Japan, check the actual equipment's technical conformity (Giteki) marking
  and number, the permitted antenna combination, frequency/channel, power
  and operating conditions. The exact units and antennas have yet to be
  verified. [MIC equipment search](https://www.tele.soumu.go.jp/giteki/SearchServlet?pageID=js01)

Send vulnerability reports privately to the repository owner, or use GitHub
private vulnerability reporting when enabled. Include the affected commit,
impact and reproduction steps with synthetic footage and dummy credentials.

## 日本語

信頼できる隔離ネットワークを使用し、UDP 5000 と、使用する場合は 8890 の受信許可を
カメラに限定してください。UDP ペイロードには認証・暗号化・リプレイ防止がありません。
Wi-Fi 設定ファイル、実設定で作成したファームウェア、録画、ログは非公開で管理してください。
撮影・録画・共有前に、被写体の同意や取り扱い条件を確認してください。

日本国内では送信前に、両端の無線機器について技適表示・番号を確認し、アンテナ、
周波数・チャネル、出力および運用条件が認証範囲に合うことを確認してください。
脆弱性は所有者に非公開で連絡してください。報告では合成映像とダミー認証情報を使ってください。
