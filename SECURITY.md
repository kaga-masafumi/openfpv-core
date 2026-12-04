# Security, radio compliance and support scope

## Network and privacy

- Use a trusted, isolated network. Restrict inbound UDP 5000 and optional UDP
  8890 to the test interface and camera address. `--source` filters by IP.
  Video and telemetry have no application-layer authentication, encryption or
  replay protection. A host with network access can read or inject traffic.
- Keep Wi-Fi credentials in the ignored `include/wifi_config.h`. Firmware
  built with real settings contains those credentials. Store that binary,
  recordings and raw logs privately. Obtain any necessary permission before
  capturing or sharing footage.
- A stream interruption leaves the last image in the viewer window. Check
  the receiver status separately. Use this experimental software for
  applications where frozen or unavailable video can be tolerated.

## Radio compliance and support scope

OpenFPV Core provides experimental software for camera capture, JPEG
processing, UDP transmission and reassembly, display, recording and link
measurement. The receiver uses standard IP sockets and supports network
access through the operating system. The project scope is software and
excludes radio hardware development, sales, certification and endorsement.

Users select and configure wireless equipment, antennas, drivers, access
points and OS network settings, and operate them under applicable local law
and equipment certification conditions. Consult the manufacturers, OS and
driver suppliers for device-specific faults, setup and driver modifications.
Transmit-power changes, radio certification and regulatory assessments are
outside project support. Keep the regulatory controls provided by the OS,
drivers, SDK and equipment in effect.

Products in the [experimental setup](docs/hardware_test_results.md) appear
for transparency and reproducibility, with no product recommendation,
compatibility guarantee or regulatory approval. OpenFPV Core gives no
assurance of communication range, link quality, reliability, regulatory
compliance or suitability for safety-critical use. See the [MIT license](LICENSE)
for the software's warranty terms and the
[firmware radio audit](docs/radio_settings.md) for SDK behavior.

## 日本語

- 信頼できる隔離ネットワークで運用し、UDP 5000 と、使用する場合は 8890 の受信許可を
  試験用インターフェースとカメラのアドレスに限定してください。映像とテレメトリに
  アプリケーション層の認証・暗号化・リプレイ防止はありません。認証情報、実設定入り
  ファームウェア、録画、生ログは非公開で管理し、撮影・共有時は必要な許可を得てください。
- 映像途絶時は最後の画像が残ります。受信状況は端末でも確認してください。
  映像の停止・途絶が許容できる用途で使用してください。
- サポートの範囲は、カメラ取得、JPEG 処理、UDP 伝送・再構成、表示、録画、通信性能評価です。
  無線機器の開発・販売・認証・推奨はプロジェクトの範囲外です。無線機器やアンテナの
  選定、ドライバの導入・改造、AP や OS のネットワーク設定、機器固有の不具合、送信出力の
  調整・増強、認証取得、法令適合性の判断は利用者がメーカーなどの公式情報を参照して行います。
- 使用地域の法令と機器の認証条件に従い、OS、ドライバ、SDK、機器の地域別規制機構を尊重して
  ください。日本国内で送信する際は、両端の技適表示・番号と、周波数・チャネル、アンテナ、
  送信出力、使用条件が認証範囲に合うことを確認してください。
  [技適に関する TELEC の情報](https://www.telec.or.jp/faq/)
- [実験機器構成](docs/hardware_test_results.md)の製品情報は再現性のために掲載しています。
  特定機器の購入・使用を推奨せず、動作や法令適合性を保証しません。通信距離・品質・安定性や
  安全上重要な用途への適合性にも保証はありません。[MIT ライセンス](LICENSE) ·
  [ファームウェアの無線設定](docs/radio_settings.md)

## Reporting / 報告

Contact the repository owner privately, or use GitHub private vulnerability
reporting when enabled. Include the affected commit and reproduction steps
using synthetic footage and dummy credentials.

脆弱性は所有者に非公開で連絡してください。対象コミットと再現手順を記載し、
合成映像とダミー認証情報を使ってください。
