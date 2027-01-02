# QV70 Studio

日本語 | [English](README.en.md)

QV70 Studioは、QV-70の内蔵メモリーからシリアル通信で画像を読み出し、PNGとして保存する非公式のデスクトップアプリです。Windows XP、VMware、純正ソフトウェアQV-LINKを起動する必要はありません。

## ダウンロード

**[QV70 Studio v0.5.0のリリース・ダウンロード](https://github.com/kosshii01/casio-qv70-studio/releases/tag/v0.5.0)**

Windows x64ポータブル版（v0.5.0・公開ベータ・実機検証済み）はリリースのAssetsから入手できます。ZIPを展開して `QV70Studio.exe` を起動します。Pythonのインストールは不要です。EXEは未署名です。

[リリース一覧](https://github.com/kosshii01/casio-qv70-studio/releases) · [最新版](https://github.com/kosshii01/casio-qv70-studio/releases/latest) · [変更履歴](app/CHANGELOG.md)

旧版の[ポータブル版 v0.4.0](https://github.com/kosshii01/casio-qv70-studio/releases/tag/v0.4.0)も入手できます。

## 主な機能

- カメラ内の画像をチェックボックスで選択し、一括取り込み。
- 320×240ピクセルのPNG出力。機種情報などのExifを自動付与し、PCの取り込み日時を撮影日時の代用として記録します（実際の撮影日時ではありません）。
- 独自デコード（標準）とQV-LINKの無補正・標準補正を近似する計3種類の画像処理。
- ウィンドウや仕切りの大きさに追従する4:3プレビュー。
- 日本語・英語の即時切り替え。
- COMポート、保存先、通信速度、言語、画像処理、ウィンドウの位置・サイズを記憶。
- 検証済みのBIN/CAMファイルの変換。カメラ内画像の削除・書き込みや写真のアップロードは行いません。

## 必要なもの

| 項目 | 内容 |
| --- | --- |
| カメラ | CASIO QV-70 |
| 接続 | CASIO純正PC接続用シリアルケーブル |
| 変換器 | USB–RS-232C変換器（BUFFALO BSUSRC0705BS/Nで先行実験を実施） |
| PC | Windows 11 x64、変換器のドライバー |

## 使い方

1. 変換器をWindows 11に接続し、COMポートを認識させます。VMwareなどが変換器を使用している場合は切断します。
2. カメラをシリアルケーブルで接続し、PLAYモードで電源を入れます。
3. QV70 Studioを起動し、COMポートを選んで「カメラを読み込む」を押します。
4. 保存先を選び、必要な画像にチェックを入れて取り込みます。初期速度は57600bpsです。
5. 取得済み画像のプレビューが表示され、PNGが取込日時別のフォルダーに保存されます。

事前サムネイル取得は未実装です。通信エラーが発生した場合はカメラを再起動し、速度を下げて再試行してください。

詳しい導入手順、Python版の実行方法、通信や画像処理の検証結果は[アプリの操作・技術ガイド](app/README.md)にまとめています。

## 検証状況

- v0.2.0ではWindows 11上でのGUI操作と実機取り込みに成功しました。
- 先行実機試験では57600bpsで3回成功、115200bpsでは1回成功・2回エラーでした（少数試行）。
- v0.4.0は[Windows CIビルド](https://github.com/kosshii01/casio-qv70-studio/actions/runs/53158630708)および17件のオフラインテストに成功しました。Windows 11とQV-70実機での動作も利用者が確認済みです。
- v0.5.0は[Windows CIビルド](https://github.com/kosshii01/casio-qv70-studio/actions/runs/53322807525)と全19件の単体テストに成功しました。2027年1月3日、Windows 11とQV-70実機を用い、v0.5.0で3枚の画像を直接取り込みました。保存されたPNG全3枚からメーカー・機種名、画像寸法、焦点距離等の仕様、ソフトウェアバージョン、および各画像の取り込み日時とタイムゾーン（UTC+09:00）を読み出せることを確認しました。取り込み時刻は7秒間隔で記録され、実際の撮影日時ではない旨の注記も全3枚に含まれていました。 検証範囲は今回の画像取り込みとExif出力です。
- QV-LINK補正は近似再現であり、完全な画素一致を保証するものではありません。他のQV機種は未検証です。

## 開発の背景・研究資料

本ソフトウェアは、1997年発売のQV-70を現代のPCで継続利用するための事例研究から生まれました。純正QV-LINKを用いた画像取得、仮想マシンの復旧、画像形式の比較、電池警告についての従来の研究報告は独立した資料として保存しています。

- [純正QV-LINKの通信速度・切り替え処理の解析（日本語）](docs/qvlink-serial-analysis.ja.md)
- [研究報告（日本語）](docs/research-report.ja.md)
- [Technical report (English)](docs/research-report.en.md)
- [測定データ](data/measurements.csv)・[研究用スクリプト](scripts/)
- [ソフトウェアのソース](app/qv70_studio.py)・[技術ガイド・参照文献・謝辞](app/README.md)

本プロジェクトはCASIOの公式製品ではありません。CASIOによる提供・サポートを受けているものではありません。
