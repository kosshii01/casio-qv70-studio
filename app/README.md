# QV70 Studio 0.5.0

[日本語](#日本語) / [English](#english)

## 日本語

CASIO QV-70をWindows 11から直接読み出す、読み出し専用のGUI（公開ベータ版）です。VMware、Windows XP、QV-LINKは不要です。

### ダウンロード / Download

**[Windows x64ポータブル版 / Portable Windows x64 build](https://github.com/kosshii01/casio-qv70-studio/releases/tag/v0.5.0)** — ZIPを展開して QV70Studio.exe を起動してください。Python不要、変換器ドライバーは必要です。未署名の公開ベータです。 / Extract the ZIP and run QV70Studio.exe; no Python installation required. Adapter driver is still required. Unsigned public beta. v0.5.0はWindows 11とQV-70実機での画像取り込み・Exif出力を検証済みです。 / v0.5.0 has passed offline and Windows CI tests and hardware verification of image import and EXIF output.

v0.5.0の初回配布版は実機検証済みですが、350ms待機の修正版は実機再検証が未実施です。ソースタグは初回版を保持し、修正版のビルド元は同梱の `BUILD-SOURCE.txt` で確認できます。 / The original v0.5.0 was hardware-verified; the revised 350 ms build has not yet been hardware-retested. Its exact build source is identified in `BUILD-SOURCE.txt`; the original source tag is retained.

以下はPython版の導入手順です。 / The instructions below are for the alternative Python source distribution.

[ソースコード / Source code](https://github.com/kosshii01/casio-qv70-studio/archive/refs/heads/main.zip)

- ZIPを展開して `app` フォルダーを開いてください。
- 日本語とEnglishは画面上部の言語メニューから再起動なしで切り替えられます。言語と画像処理設定は保存されます。
- 本ソフトは非公式です。CASIOの提供・サポートによるものではありません。

### 準備

- QV-70本体、純正シリアルケーブル、USB–RS-232C変換器（検証済みの通信経路はBUFFALO BSUSRC0705BS/N）。
- Windows 11側のFTDIドライバーでCOMポートを認識していること。VMwareや他のシリアル通信ソフトからUSBデバイスを切断してください。
- Python 3.10以上（tkinterを含む通常のWindows版）。[Python公式配布ページ](https://www.python.org/downloads/windows/)。

PowerShellで、このディレクトリに移動して以下を実行します。

```powershell
python -m pip install Pillow pyserial
python qv70_studio.py
```

### 操作

1. カメラをPLAYモードで起動し、USB変換器を接続します。
2. COMポートを選択して「カメラを読み込む」を押します。接続時に取得するのは枚数のみです。未取り込みの画像は番号で表示します。
3. 保存先と通信速度を指定し、読み込み時に全てチェックされた画像から不要なもののチェックを外して取り込みます。一括選択・解除、Spaceキー、Ctrl+Aに対応しています。保存できた画像のチェックは自動的に外れます。
4. 撮影データはタイムスタンプ付きの新しいフォルダーに、320×240のPNGのみで保存されます。既存のBIN/JPEGを削除することはありません。
5. 取り込んだ画像はプレビューできます。プレビューはウィンドウや仕切りのサイズに追従し、4:3を保ったまま表示可能な最大サイズへ拡大・縮小します。最近傍補間を使用し、保存画像には影響しません。既存BINおよび検証済みのQV-LINK 2.6E/QV-70 CAMファイルも「BIN / CAMを開く」から変換できます。

PNGは先行実験で好評だった独自デコード（480×240 JPEG復元→RGB→Lanczosで320×240）を採用しています。機種固有補正は適用しません。CAM形式への再パッケージ、事前サムネイル取得はまだ実装していません。画像処理は従来の独自デコード（初期値）、QV-LINK無補正近似、QV-LINK標準補正近似から選択できます。終了時にウィンドウの通常サイズ・位置・最大化状態、COMポート、速度、保存先、言語、画像処理モードを記憶します。Ver0.1.0以前のウィンドウサイズは記録されていないため今回の初回起動は標準サイズになる場合があります。

### 検証・注意事項

- 利用者提供の3枚のCAMペイロードでPNG出力を確認。独立取得した1枚は前回のBIN、復元JPEGおよびPNGの画素に完全一致しました。これらの撮影データはリポジトリに含みません。
- 疑似シリアル通信で応答、ブロック検証、終端ACK、破損時の中断、データ保護をテストしました。
- **v0.2.0、v0.4.0、v0.5.0はWindows 11とQV-70実機での画像取り込みを利用者が確認済みです。v0.5.0では全19件の単体テストにも合格し、実機から取り込んだPNG全3枚のExifを確認しました。**
- 9600bpsで接続確認後、選択速度（9600/19200/38400/57600/115200bps、初期値57600）にCBコマンドで一時的に切り替え、画像枚数を再確認します。正常終了時または画像間での中止時に9600bpsへ戻します。8N1、DTR有効、RTS無効。速度の切り替え・復帰は疑似通信で確認済みで、実機の高速通信は利用者の実機で115200bpsが1成功・2エラー、57600bpsが3成功（試行数は少ない）でした。57600bpsを推奨します。通信エラー時はカメラを電源OFF/ONしてから、速度を下げて再試行してください。20KBのデータを送る理論最短時間は9600bpsで約21秒、115200bpsで約1.7秒（プロトコルやUSB遅延は別）。実際の各画像の受信時間と実効速度を画面に表示します。通信速度復帰の失敗は、画像保存の失敗と区別して警告します。切り替え後に残る可能性のあるノイズは次のコマンド送信前に受信バッファから除去します。カメラ内の画像を変更・削除するコマンドはありません。
- 中止は現在の画像転送が終わってから行います。通信エラー後はカメラを再起動して再読み込みしてください。成功したデータは残ります。
- v0.5.0以降はExifを自動付与します。撮影日時・生成日時・更新日時にはPCの各画像の取り込み時刻（BIN/CAMは変換時刻）を使用し、タイムゾーンも記録します。元の撮影時刻ではないことをImageDescriptionとUserCommentに明記します。保存フォルダー名も取込日時です。
- 画像のアップロードや外部ネットワークへの通信はありません。Windows標準ダイアログのボタンやOS由来のエラー文はシステム言語になる場合があります。

テスト:

```powershell
python -m unittest -v
```

## English

A read-only public beta GUI for importing photos directly from a CASIO QV-70 into Windows 11 without VMware or QV-LINK. Requires the original serial cable, a working USB–RS-232 adapter and host driver, and Python 3.10+ with Tk.

Download and extract the source ZIP linked above, then open PowerShell in the `app` folder. Install [Python 3.10 or newer](https://www.python.org/downloads/windows/) with Tk support and run:

```powershell
python -m pip install -r requirements.txt
python qv70_studio.py
```

Select **English** or **日本語** from the language selector in the top toolbar. Switching is immediate and preserves selections, imported previews and rendering mode; language selection is saved. Native Windows dialog controls and OS error messages may still follow the system language. This is an unofficial project, not supported by CASIO.

 Close competing serial applications and release any VMware USB passthrough. Select the COM port and read the camera in PLAY mode. Check or uncheck individual entries or use the master checkbox; image previews appear after downloading. Successfully saved entries are automatically unchecked. The preview fits the available panel continuously without cropping or changing the stored pixels; nearest-neighbor scaling preserves the pixel-art-like texture. Outputs are 320×240 PNG files only in a unique timestamped folder. Window geometry, maximized state, COM port, transfer speed, output folder, rendering mode and language are remembered. The default pipeline preserves the previously validated independent rendering (480×240 JPEG reconstruction, RGB decoding, Lanczos resize). No camera-specific enhancement is applied.

Three private CAM payloads were tested offline; the independently transferred first payload reproduces the earlier BIN, JPEG and PNG pixels exactly. The mock serial and error-handling tests pass. The user has confirmed operation with a physical QV-70 on Windows 11 for v0.2.0, v0.4.0 and v0.5.0 (three imported PNGs with verified EXIF). Unit tests cover language transitions, settings migration and preview calculations. No delete/write commands or cloud upload. From v0.5.0, EXIF dates use the local per-image import/conversion time, explicitly identified as a proxy in ImageDescription and UserComment; the actual capture time remains unknown. The CAM offset is only supported for the verified QV-70/QV-LINK 2.6E files. The app offers three render modes: the original independent decoder (default), approximate QV-LINK uncorrected, and approximate QV-LINK normal model correction. Prefetched thumbnails are not implemented. Baud negotiation temporarily switches from 9600 to the selected rate (up to 115200 bps; 57600 bps default) and confirms the count, then restores 9600 after normal completion or cancellation between photos. User hardware trials: 115200 bps 1 success / 2 errors; 57600 bps 3 successes / 0 errors. Small sample only. Return-to-9600 errors after saving are reported separately; power-cycle and select a lower speed if needed. Per-image elapsed time and throughput are displayed. The mock negotiation/restore tests pass.

## QV-LINK 画像処理の検証 / rendering validation

同じQV-70画像3枚のQV-LINK 2.6EのBMP（Normal correction by model ON/OFF）の比較から、RGB各成分に同一の256階調LUTを適用していると確認した。3枚の691,200成分、入力値0～255の全範囲でON/OFF変換が完全一致した。圧縮データからの再現では、Y（480×240）、Cb/Cr（各160×120）のJPEGスキャンを個別のグレースケール画像として復元し、輝度は3点中の最初の点と後ろ2点の平均、色差は2×2で共有し、R=Y+Cr、G=Y+floor((-3Cb-8Cr)/16)、B=Y+Cb（色差は128を引いた値）、0～255に制限する。標準補正には上述のLUTを重ねる。

| 画像 | 無補正 MAE (0–255) | 標準補正 MAE (0–255) | 標準補正 RGB完全一致画素率 |
|---|---:|---:|---:|
| 001 | 0.08085 | 0.09172 | 89.47% |
| 002 | 0.07933 | 0.07928 | 90.31% |
| 003 | 0.08500 | 0.08382 | 89.02% |

参考画像は推定にも使った同じ3枚であり、未見画像や他機種での一般化は未確認。残差は無補正で最大2、標準補正で最大4（RGB成分単位）。JPEGのIDCTや丸め等の差が考えられるが未確定。LUT自体の完全一致と総合デコードの近似を区別する。画像はリポジトリに公開しない。

The common 256-level RGB tone LUT exactly maps all 691,200 components in three paired QV-LINK OFF/ON BMP exports. All 256 input values were observed. Separate grayscale decoding of the three compressed JPEG scans and the inferred luma/chroma reconstruction produces the above near-match. Both inference and evaluation use the same three images, so independent generalization is not yet confirmed. The complete decoder is not bit-exact; the LUT itself is exact on the supplied pairs. No personal images are published.

## References / attribution

- Ken-ichi HAYASHI, [QV-10 Serial Communications Protocol](https://www.asahi-net.or.jp/~xg2k-hys/qvprotocol-e.html), 1998 (unofficial protocol specification).
- [libgphoto2 CASIO driver](https://github.com/gphoto/libgphoto2/tree/master/camlibs/casio), especially `cam2jpgtab.h` and `camtojpeg.c`.
- This software has QVplay's source code (the JPEG framing/table constants adapted from QVplay 0.95 through libgphoto2). QVplay authors: Ken-ichi HAYASHI and Jun-ichiro “itojun” Itoh. Original converter/table notice: Jun-ichiro Itoh, freely redistributable; source may be used at one's own risk, with BSD-style or LGPL licensing as described in the original header. The imported constants are used under the BSD-style permission. See [original notice](https://github.com/gphoto/libgphoto2/blob/master/camlibs/casio/cam2jpgtab.h).

## Exif metadata / Exif情報 (v0.5.0)

- CASIO / QV-70, 5.2 mm focal length, maximum aperture f/2.8 (APEX), aperture-priority AE, center-weighted metering, auto white balance, no flash function, pixel dimensions, software version. / メーカー・機種・焦点距離・開放F値・露出方式・測光方式・WB・フラッシュ非搭載・画像寸法・ソフトウェア情報。
- Per-image host local import time (including time-zone offset) is used for DateTimeOriginal, DateTimeDigitized and DateTime. The original shooting time is unknown. / 撮影日時は各画像のPC取込日時で代用し、実際の撮影日時ではない旨を記録。
- Actual shutter speed, F-number (f/2.8 or f/8), ISO, exposure compensation, GPS and 35mm-equivalent focal length are not fabricated. / 実際のシャッター速度、絞り値、ISO、露出補正、GPS、35mm換算焦点距離は不明のため記録しません。
- Metadata is added to the PNG eXIf chunk; the existing image rendering and pixel values are unchanged. / PNGのeXIfチャンクを追加し、画像処理および画素値は変更しません。

The 11 privately supplied CAM files had an identical 87-byte header except for two bytes encoding the compressed payload length. The remaining data matched thumbnail and compressed image regions; one CAM payload matched the independent BIN byte-for-byte. The documented CV query for QV-700/770 returned only 06 and then timed out on the tested QV-70, so no capture-specific metadata was recovered. No private sample files are included. / CAM 11枚の比較では87バイトのヘッダー中の差分は画像長2バイトのみでした。QV-700/770向けCVコマンドはQV-70実機で06のみを返してタイムアウトしたため、撮影ごとの情報は取得できませんでした。試験画像は公開していません。

### 実機検証結果 / Hardware verification (2027-01-03)

2027年1月3日、Windows 11とQV-70実機を用い、v0.5.0で3枚の画像を直接取り込みました。保存されたPNG全3枚からメーカー・機種名、画像寸法、焦点距離等の仕様、ソフトウェアバージョン、および各画像の取り込み日時とタイムゾーン（UTC+09:00）を読み出せることを確認しました。取り込み時刻は7秒間隔で記録され、実際の撮影日時ではない旨の注記も全3枚に含まれていました。

On January 3, 2027, the user imported three photographs directly from a physical QV-70 on Windows 11 with v0.5.0. All three resulting PNG files were independently inspected and contained the expected maker/model, dimensions, optical specifications, software version, per-image import timestamps and time-zone offsets (UTC+09:00). The timestamps were seven seconds apart, and all three files explicitly identified import time as a substitute for the unknown original capture time.

No personal photographs are published. The test confirms serial import and metadata output, not the accuracy of an original shooting timestamp or all camera modes.
