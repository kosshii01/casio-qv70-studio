# -*- coding: utf-8 -*-
"""QV70 Studio — read-only Windows serial photo importer, v0.5.0.
Protocol reference: Ken-ichi Hayashi, QV-10 Serial Communications Protocol (1998).
https://www.asahi-net.or.jp/~xg2k-hys/qvprotocol-e.html
JPEG framing/table constants adapted from QVplay 0.95 via libgphoto2.
QVplay: Ken-ichi HAYASHI and Jun-ichiro "itojun" Itoh.
Original converter/table author: Jun-ichiro Itoh (freely redistributable).
Use at your own risk; BSD-style permission in upstream cam2jpgtab.h.
https://github.com/gphoto/libgphoto2/blob/master/camlibs/casio/cam2jpgtab.h
The default rendering reproduces the independently tested Pillow pipeline.
"""
import base64
import io
import json
import os
import queue
import re
import struct
import threading
import time
from datetime import datetime
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageTk, TiffImagePlugin

VERSION = "0.5.0"
BAUD_CODES = {9600: 46, 19200: 22, 38400: 11, 57600: 7, 115200: 3}
DEFAULT_BAUD = 57600
RENDER_MODES = {
    "独自デコード（従来）": "independent",
    "QV-LINK 無補正（近似）": "qv-off",
    "QV-LINK 標準補正（近似）": "qv-on",
}
DEFAULT_MODE = next(iter(RENDER_MODES))
ENGLISH = {'QV画像': 'QV image', 'すべてのファイル': 'All files', '言語 / Language': 'Language / 言語', '独自デコード（従来）': 'Independent decoder (original)',
 'QV-LINK 無補正（近似）': 'QV-LINK uncorrected (approx.)',
 'QV-LINK 標準補正（近似）': 'QV-LINK normal correction (approx.)',
 'プレビュー / 320×240': 'Preview / 320×240',
 '0枚選択': '0 selected',
 'カメラをPLAYモードにして接続してください。': 'Connect the camera in PLAY mode.',
 '未接続': 'Disconnected',
 '画像を選択するとプレビューを表示します。': 'Select an imported image to preview it.',
 'COMポート': 'COM port',
 '更新': 'Refresh',
 'カメラを読み込む': 'Read camera',
 'BIN / CAMを開く': 'Open BIN / CAM',
 'カメラ内の画像': 'Camera images',
 'すべて選択': 'Select all',
 '選択': 'Check',
 '画像番号': 'Photo #',
 '状態': 'Status',
 'チェックした画像を取り込む': 'Import checked photos',
 '画像なし': 'No image',
 '保存先': 'Output folder',
 '参照': 'Browse',
 'フォルダーを開く': 'Open folder',
 '保存形式：PNG（320×240）': 'Output: PNG (320×240)',
 '通信速度 (bps)': 'Baud rate (bps)',
 '57600bps推奨': '57600 bps recommended',
 '画像処理': 'Rendering',
 '取り込み時に適用': 'Applied on import',
 '中止': 'Stop',
 'COMポートがありません。USB接続を確認してください。': 'No COM ports found. Check the USB connection.',
 'pyserialが未導入です。起動手順に従ってください。': 'pyserial is not installed. Follow the setup instructions.',
 '{port}に接続中…': 'Connecting to {port}…',
 '接続確認中': 'Connecting',
 '{selected}/{total}枚選択': '{selected}/{total} selected',
 'プレビュー / {label}・320×240': 'Preview / {label} · 320×240',
 '#{i:03}  •  320×240  •  {size:,} bytes (受信データ)\n{filename}': '#{i:03}  •  320×240  •  {size:,} bytes '
                                                               '(received)\n'
                                                               '{filename}',
 '#{i:03} — 未取り込み。選択画像を取り込んでください。': '#{i:03} — Not imported. Import this photo to preview it.',
 'まだ保存先フォルダーがありません。': 'The output folder does not exist yet.',
 '画像選択': 'Select photos',
 '取り込む画像を選択してください。': 'Select photos to import.',
 '保存先を入力してください。': 'Enter an output folder.',
 'カメラ内の枚数が変化しました。再読み込みしてください。': 'Camera photo count changed. Read the camera again.',
 '高速通信への切り替えを確認できませんでした': 'Could not confirm the higher baud rate.',
 '画像枚数が一致しません': 'Photo count does not match.',
 '現在の画像の転送完了後に中止します。': 'Stopping after the current image transfer.',
 '未取り込み': 'Not imported',
 '{port} • {n}枚': '{port} • {n} photos',
 'カメラから{n}枚を確認しました。': 'Found {n} photos on the camera.',
 '{baud}bpsへ切替中': 'Switching to {baud} bps',
 '{baud}bpsで通信確認済み': 'Connection confirmed at {baud} bps.',
 '{baud}bpsを試行中…': 'Trying {baud} bps…',
 '転送中': 'Transferring',
 '画像 #{i:03} を受信中（{current}/{total}）': 'Receiving photo #{i:03} ({current}/{total})',
 '画像 #{i:03} 受信中：{size:,} bytes（{current}/{total}）': 'Receiving photo #{i:03}: {size:,} bytes '
                                                     '({current}/{total})',
 '保存済み': 'Saved',
 '#{i:03}  •  320×240  •  {size:,} bytes\n{elapsed:.1f}秒 / {rate:.1f} KiB/s  •  {filename}': '#{i:03}  •  '
                                                                                             '320×240  •  '
                                                                                             '{size:,} '
                                                                                             'bytes\n'
                                                                                             '{elapsed:.1f} '
                                                                                             's / {rate:.1f} '
                                                                                             'KiB/s  •  '
                                                                                             '{filename}',
 '{done}/{total}枚を保存しました。  {folder}': 'Saved {done}/{total} photos.  {folder}',
 '再接続が必要': 'Reconnect required',
 '{done}/{total}枚を保存済み。通信速度の復帰のみ失敗。カメラを再起動してください。': 'Saved {done}/{total} photos. Only baud-rate restoration '
                                                    'failed. Power-cycle the camera.',
 '保存完了・通信復帰の警告': 'Photos saved — connection warning',
 '{done}/{total}枚を保存しました。\n9600bpsへの復帰を確認できませんでした。\n{reason}\nカメラを電源OFF/ONしてください。': 'Saved {done}/{total} '
                                                                                    'photos.\n'
                                                                                    'Could not confirm '
                                                                                    'restoration to 9600 '
                                                                                    'bps.\n'
                                                                                    '{reason}\n'
                                                                                    'Power-cycle the camera.',
 '要再確認': 'Check connection',
 '失敗': 'Failed',
 '処理に失敗しました': 'Operation failed',
 '通信エラーの場合、VMware/QV-LINKを閉じ、カメラを電源OFF/ONして再読み込みしてください。速度を下げて再試行できます。保存済みの画像は消去されません。': 'For communication '
                                                                                        'errors, close '
                                                                                        'VMware/QV-LINK, '
                                                                                        'power-cycle the '
                                                                                        'camera and read it '
                                                                                        'again. Try a lower '
                                                                                        'baud rate. Already '
                                                                                        'saved images are '
                                                                                        'retained.',
 '現在の読み込みが終わってから閉じてください。': 'Wait for the current transfer to finish before closing.',
 '画像データが短すぎます': 'Image data is too short.',
 '画像ヘッダーとデータ長が一致しません': 'Image header and data length do not match.',
 '未対応の出力モード': 'Unsupported rendering mode.',
 '想定外の画像サイズ': 'Unexpected image dimensions.',
 '未対応のCAMヘッダーです': 'Unsupported CAM header.',
 '送信が完了しませんでした': 'Serial write did not complete.',
 '読み出し専用コマンド以外は使用できません': 'Only read-only camera commands are permitted.',
 '未対応の通信速度です': 'Unsupported baud rate.',
 '画像番号が範囲外です': 'Photo number out of range.',
 '画像ブロックの開始マーカーが不正です': 'Invalid image block start marker.',
 '画像ブロックが大きすぎます': 'Image block too large.',
 '画像ブロックのチェックサムまたは終端が不正です': 'Invalid image block checksum or terminator.',
 '空の画像ブロックが不正です': 'Invalid empty image block.',
 '画像ブロック数の上限に達しました': 'Image block limit exceeded.',
 '保存先フォルダーを作成できません': 'Could not create an output folder.'}
LANGUAGES = {"日本語": "ja", "English": "en"}

def translate(language, key, **values):
    return (ENGLISH.get(key, key) if language == "en" else key).format(**values)

def localize_error(language, message):
    if language != "en":
        return message
    return ENGLISH.get(message, message.replace("受信タイムアウト", "Receive timeout").replace("応答異常", "Unexpected response"))

def mode_id(value):
    if value in RENDER_MODES.values():
        return value
    for key, ident in RENDER_MODES.items():
        if value in (key, ENGLISH[key]):
            return ident
    return "independent"

# Empirically measured mapping, identical for all 256 input levels and RGB
# channels in three paired QV-70 exports (Normal correction by model ON/OFF).
QV_TONE = (
    0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 7, 7,
    8, 8, 9, 9, 10, 10, 11, 12, 12, 13, 13, 14, 15, 16, 17, 17,
    18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 33, 34,
    35, 36, 38, 39, 40, 42, 43, 45, 46, 48, 49, 51, 52, 54, 55, 57,
    59, 60, 62, 63, 65, 67, 68, 70, 72, 74, 75, 77, 79, 81, 82, 84,
    86, 88, 89, 91, 93, 95, 97, 98, 100, 102, 104, 106, 107, 109, 111, 113,
    115, 117, 118, 120, 122, 124, 125, 127, 129, 131, 133, 134, 136, 138, 139, 141,
    143, 145, 146, 148, 149, 151, 153, 154, 156, 157, 159, 161, 162, 163, 165, 166,
    168, 169, 170, 172, 173, 174, 176, 177, 178, 180, 181, 182, 184, 185, 186, 187,
    188, 190, 191, 192, 193, 194, 195, 196, 197, 198, 199, 201, 201, 202, 203, 204,
    205, 206, 207, 208, 209, 210, 211, 211, 212, 213, 214, 215, 215, 216, 217, 218,
    218, 219, 220, 221, 221, 222, 223, 223, 224, 225, 225, 226, 227, 227, 228, 229,
    229, 230, 230, 231, 231, 232, 233, 233, 234, 234, 235, 235, 236, 236, 237, 237,
    238, 238, 239, 239, 240, 240, 241, 241, 241, 242, 242, 243, 243, 243, 244, 244,
    245, 245, 245, 246, 246, 247, 247, 247, 248, 248, 248, 249, 249, 250, 250, 250,
    251, 251, 251, 252, 252, 252, 253, 253, 253, 254, 254, 254, 255, 255, 255, 255,
)
# Standard JFIF, baseline Huffman tables, 480x240 SOF with 3:2 luma sampling,
# and first scan marker. Quantization tables and all scans come from the camera.
HEAD = bytes.fromhex("ffd8ffe000104a46494600010101012c012c0000ffdb004300")
DQT2 = bytes.fromhex("ffdb004301")
FRAME = base64.b64decode(
    "/8AAEQgA8AHgAwEyAAIRAQMRAf/EAB8AAAEFAQEBAQEBAAAAAAAAAAABAgMEBQYHCAkKC//EALUQAAIBAwMCBAMFBQQEAAABfQECAwAEEQUSITFBBhNRYQcicRQygZGhCCNCscEVUtHwJDNicoIJChYXGBkaJSYnKCkqNDU2Nzg5OkNERUZHSElKU1RVVldYWVpjZGVmZ2hpanN0dXZ3eHl6g4SFhoeIiYqSk5SVlpeYmZqio6Slpqeoqaqys7S1tre4ubrCw8TFxsfIycrS09TV1tfY2drh4uPk5ebn6Onq8fLz9PX29/j5+v/EAB8BAAMBAQEBAQEBAQEAAAAAAAABAgMEBQYHCAkKC//EALURAAIBAgQEAwQHBQQEAAECdwABAgMRBAUhMQYSQVEHYXETIjKBCBRCkaGxwQkjM1LwFWJy0QoWJDThJfEXGBkaJicoKSo1Njc4OTpDREVGR0hJSlNUVVZXWFlaY2RlZmdoaWpzdHV2d3h5eoKDhIWGh4iJipKTlJWWl5iZmqKjpKWmp6ipqrKztLW2t7i5usLDxMXGx8jJytLT1NXW19jZ2uLj5OXm5+jp6vLz9PX29/j5+v/aAAgBAQAAPwA="
)
SCAN2 = bytes.fromhex("ffda0008010211003f00")
SCAN3 = bytes.fromhex("ffda0008010311003f00")
MAX_IMAGE = 1024 * 1024


class ProtocolError(Exception):
    pass


def reconstruct(raw):
    if len(raw) < 136:
        raise ValueError("画像データが短すぎます")
    y, cb, cr = struct.unpack(">HHH", raw[2:8])
    if not all((y, cb, cr)) or 136 + y + cb + cr != len(raw):
        raise ValueError("画像ヘッダーとデータ長が一致しません")
    return (HEAD + raw[8:72] + DQT2 + raw[72:136] + FRAME
            + raw[136:136+y] + SCAN2 + raw[136+y:136+y+cb]
            + SCAN3 + raw[136+y+cb:] + b"\xff\xd9")


def render(raw, mode="independent"):
    if mode in ("qv-off", "qv-on"):
        result = render_qv(raw)
        return result.point(QV_TONE * 3) if mode == "qv-on" else result
    if mode != "independent":
        raise ValueError("未対応の出力モード")
    with Image.open(io.BytesIO(reconstruct(raw))) as image:
        if image.size != (480, 240):
            raise ValueError("想定外の画像サイズ")
        return image.convert("RGB").resize((320, 240), Image.Resampling.LANCZOS)


def decode_plane(raw, width, height, table, scan):
    # Reframe each separate component scan as baseline grayscale JPEG.
    # This obtains the subsampled chroma without libjpeg RGB conversion/upsampling.
    quant = raw[8 + table*64:72 + table*64]
    dqt = bytes.fromhex("ffdb0043") + bytes((table,)) + quant
    sof = bytes.fromhex("ffc0000b08") + struct.pack(">HH", height, width) + bytes((1, 1, 0x11, table))
    sos = bytes.fromhex("ffda00080101") + bytes((0x11 if table else 0,)) + bytes.fromhex("003f00")
    data = b"\xff\xd8" + dqt + sof + FRAME[19:-10] + sos + scan + b"\xff\xd9"
    with Image.open(io.BytesIO(data)) as image:
        if image.mode != "L" or image.size != (width, height):
            raise ValueError("成分画像の復元に失敗しました")
        return image.tobytes()


def render_qv(raw):
    """Empirical near-match to QV-LINK 2.6E uncorrected export for QV-70."""
    reconstruct(raw)  # validate header and scan lengths
    ylen, cblen, _ = struct.unpack(">HHH", raw[2:8])
    y = decode_plane(raw, 480, 240, 0, raw[136:136+ylen])
    cb = decode_plane(raw, 160, 120, 1, raw[136+ylen:136+ylen+cblen])
    cr = decode_plane(raw, 160, 120, 1, raw[136+ylen+cblen:])
    rgb = bytearray(320*240*3)
    clamp = lambda x: min(255, max(0, x))
    cursor = 0
    for row in range(240):
        luma = row*480
        chroma = (row//2)*160
        for col in range(160):
            offset = luma + col*3
            u, v = cb[chroma+col]-128, cr[chroma+col]-128
            green = (-3*u-8*v)//16
            for light in (y[offset], (y[offset+1]+y[offset+2])//2):
                rgb[cursor:cursor+3] = bytes((clamp(light+v), clamp(light+green), clamp(light+u)))
                cursor += 3
    return Image.frombytes("RGB", (320, 240), bytes(rgb))


def read_local(path):
    raw = Path(path).read_bytes()
    if Path(path).suffix.lower() == ".cam":
        # This offset is verified only for the supplied QV-LINK 2.6E/QV-70 CAMs.
        if raw[:2] != b"\x07\x20":
            raise ValueError("未対応のCAMヘッダーです")
        raw = raw[5703:]
    reconstruct(raw)
    return raw


class QV:
    """Read-only image commands plus temporary baud-rate negotiation (CB)."""
    def __init__(self, port=None, serial_obj=None):
        if serial_obj is None:
            import serial
            serial_obj = serial.Serial(port=None, baudrate=9600, bytesize=8,
                parity="N", stopbits=1, timeout=3, write_timeout=3,
                xonxoff=False, rtscts=False, dsrdtr=False)
            serial_obj.port = port
            serial_obj.dtr = True
            serial_obj.rts = False
            serial_obj.open()
            try:
                time.sleep(.5)
                serial_obj.reset_input_buffer()
            except Exception:
                serial_obj.close()
                raise
        self.s = serial_obj
        self.speed = 9600

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.s.close()

    def get(self, n):
        b = self.s.read(n)
        if len(b) != n:
            raise ProtocolError(f"受信タイムアウト ({len(b)}/{n} bytes)")
        return b

    def put(self, b):
        if self.s.write(b) != len(b):
            raise ProtocolError("送信が完了しませんでした")

    def command(self, code, param=b"", extra=0):
        if code not in (b"MP", b"DA", b"DL", b"MG", b"CB"):
            raise ValueError("読み出し専用コマンド以外は使用できません")
        if code == b"CB" and (len(param) != 1 or param[0] not in BAUD_CODES.values()):
            raise ValueError("未対応の通信速度です")
        data = code + param
        self.put(b"\x05" + data + b"\x06")
        actual = self.get(2)
        expected = bytes((6, (~sum(data)) & 255))
        if actual != expected:
            raise ProtocolError(f"{code.decode()} 応答異常: {actual.hex(' ')} / expected {expected.hex(' ')}")
        return self.get(extra) if extra else b""

    def count(self):
        return self.command(b"MP", extra=1)[0]

    def change_speed(self, baud):
        if baud not in BAUD_CODES:
            raise ValueError("未対応の通信速度です")
        if baud == self.speed:
            return
        # Camera acknowledges CB at the old speed; then switch host speed.
        self.command(b"CB", bytes((BAUD_CODES[baud],)))
        self.s.baudrate = baud
        self.speed = baud
        time.sleep(.15)
        # No command is pending: discard possible transition noise before MP.
        self.s.reset_input_buffer()

    def picture(self, index, progress=lambda n: None):
        if not 1 <= index <= 255:
            raise ValueError("画像番号が範囲外です")
        self.command(b"DA", bytes((index,)))
        self.command(b"DL")
        self.command(b"MG")
        self.put(b"\x12")
        result = bytearray()
        for _ in range(20000):
            header = self.get(3)
            if header[0] != 0x02:
                raise ProtocolError("画像ブロックの開始マーカーが不正です")
            size_bytes = header[1:]
            size = int.from_bytes(size_bytes, "big")
            if size > 4096 or len(result) + size > MAX_IMAGE:
                raise ProtocolError("画像ブロックが大きすぎます")
            payload = self.get(size + 2)
            block = payload[:-2]
            end, check = payload[-2:]
            if end not in (0x17, 0x03) or check != (~(sum(size_bytes) + sum(block) + end)) & 255:
                raise ProtocolError("画像ブロックのチェックサムまたは終端が不正です")
            if size == 0 and end != 0x03:
                raise ProtocolError("空の画像ブロックが不正です")
            result.extend(block)
            self.put(b"\x06")
            progress(len(result))
            if size == 0 and end == 0x03:
                return bytes(result)
            # The documented transfer terminates with a separate empty ETX frame.
        raise ProtocolError("画像ブロック数の上限に達しました")


CONFIG = Path(os.getenv("LOCALAPPDATA", str(Path.home()))) / "QV70Studio" / "settings.json"


def load_config():
    try:
        v = json.loads(CONFIG.read_text(encoding="utf-8"))
        return v if isinstance(v, dict) else {}
    except (OSError, ValueError):
        return {}


def save_config(data):
    try:
        CONFIG.parent.mkdir(parents=True, exist_ok=True)
        CONFIG.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    except OSError:
        pass


def build_exif(size, imported_at=None):
    """Embed known QV-70 specifications and a documented import-time proxy."""
    imported_at = imported_at if imported_at is not None else datetime.now().astimezone()
    stamp = imported_at.strftime("%Y:%m:%d %H:%M:%S")
    offset = imported_at.strftime("%z")
    source = "Original capture time unavailable; EXIF capture time is the local import time."
    exif = Image.Exif()
    exif[0x0100], exif[0x0101] = size  # ImageWidth, ImageLength
    exif[0x010E] = source
    exif[0x010F] = "CASIO"
    exif[0x0110] = "QV-70"
    exif[0x0131] = f"QV70 Studio {VERSION}"
    exif[0x0132] = stamp
    rational = TiffImagePlugin.IFDRational
    # ExifIFD must be nested inside IFD0. Aperture is APEX, not an f-number.
    # F2.8 is the maximum lens aperture; the actual F2.8/F8 setting is unknown.
    sub = {
        0x8822: 3,                       # ExposureProgram: aperture priority
        0x9000: b"0232",                 # ExifVersion
        0x9003: stamp,                   # DateTimeOriginal: import-time proxy
        0x9004: stamp,                   # DateTimeDigitized: PNG import
        0x9205: rational(297, 100),      # MaxApertureValue: 2*log2(2.8)
        0x9207: 2,                       # MeteringMode: center-weighted average
        0x9209: 0x20,                    # Flash: no flash function
        0x920A: rational(52, 10),        # FocalLength: 5.2 mm
        0x9286: b"ASCII\x00\x00\x00" + source.encode("ascii"),
        0xA002: size[0],                 # PixelXDimension
        0xA003: size[1],                 # PixelYDimension
        0xA403: 0,                       # WhiteBalance: auto
    }
    if len(offset) == 5:
        zone = offset[:3] + ":" + offset[3:]
        sub.update({0x9010: zone, 0x9011: zone, 0x9012: zone})
    exif[0x8769] = sub
    # No invented exposure time, actual aperture, ISO, compensation, GPS,
    # 35mm-equivalent focal length or camera serial number.
    return exif


def save_picture(folder, stem, raw, mode="independent"):
    # Encode completely before creating the final PNG; no BIN/JPEG sidecars.
    imported_at = datetime.now().astimezone()
    image = render(raw, mode)
    buffer = io.BytesIO()
    image.save(buffer, format="PNG", exif=build_exif(image.size, imported_at))
    png = Path(folder) / (stem + ".png")
    with png.open("xb") as f:
        try:
            f.write(buffer.getvalue())
            f.flush()
        except OSError:
            f.close()
            png.unlink(missing_ok=True)
            raise
    return image, png


def make_batch(root):
    root = Path(root).expanduser()
    root.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    for i in range(1000):
        p = root / ("QV70_" + stamp + (f"_{i}" if i else ""))
        try:
            p.mkdir()
            return p
        except FileExistsError:
            continue
    raise OSError("保存先フォルダーを作成できません")


def fit_preview_size(source, viewport):
    """Largest aspect-preserving display size within the viewport."""
    iw, ih = source
    w, h = viewport
    if min(iw, ih, w, h) < 1:
        return None
    if w * ih <= h * iw:
        return w, max(1, w * ih // iw)
    return max(1, h * iw // ih), h


class Studio:
    def __init__(self, root):
        self.root = root
        root.title(f"QV70 Studio  {VERSION}")
        root.geometry("1050x680")
        root.minsize(900, 550)
        self.cfg = load_config()
        self.language = self.cfg.get("language", "ja")
        if self.language not in LANGUAGES.values():
            self.language = "ja"
        self.language_var = tk.StringVar(value=next(k for k,v in LANGUAGES.items() if v == self.language))
        self.localized_vars = {}
        self.localized_widgets = []
        self.preview_mode = None
        geometry = self.cfg.get("geometry", "")
        if not isinstance(geometry, str) or not re.fullmatch(r"\d+x\d+(?:[+-]\d+[+-]\d+)?", geometry):
            geometry = "1050x680"
        root.geometry(geometry)
        self.normal_geometry = geometry
        self.events = queue.Queue()
        self.stop = threading.Event()
        self.busy = False
        self.camera_port = None
        self.n = 0
        self.pictures = {}
        self.photo = None
        self.last_folder = None
        self.port = tk.StringVar(value=self.cfg.get("port", "COM5"))
        self.destination = tk.StringVar(value=self.cfg.get("destination", str(Path.home() / "Pictures" / "QV70")))
        baud = self.cfg.get("baud", DEFAULT_BAUD)
        if self.cfg.get("settings_version", 0) < 3 and baud == 115200:
            baud = DEFAULT_BAUD  # migrate the old unsafe default once
        self.baud = tk.StringVar(value=str(baud if baud in BAUD_CODES else DEFAULT_BAUD))
        self.mode = tk.StringVar(value=self.mode_label(mode_id(self.cfg.get("mode"))))
        self.preview_caption = tk.StringVar()
        self.set_text(self.preview_caption, "プレビュー / 320×240")
        self.checked = set()
        self.all_checked = tk.BooleanVar(value=False)
        self.checked_status = tk.StringVar()
        self.set_text(self.checked_status, "0枚選択")
        self.status = tk.StringVar()
        self.set_text(self.status, "カメラをPLAYモードにして接続してください。")
        self.connection = tk.StringVar()
        self.set_text(self.connection, "未接続")
        self.details = tk.StringVar()
        self.set_text(self.details, "画像を選択するとプレビューを表示します。")
        self.setup_style()
        self.build()
        self.collect_labels(self.root)
        self.apply_language()
        self.refresh_ports()
        self.root.after(80, self.poll)
        root.protocol("WM_DELETE_WINDOW", self.close)
        root.bind("<Configure>", self.track_geometry, add="+")
        if self.cfg.get("window_state") == "zoomed":
            root.after_idle(lambda: root.state("zoomed"))

    def setup_style(self):
        s = ttk.Style(self.root)
        s.theme_use("clam")
        self.root.configure(bg="#f1f3f4")
        s.configure(".", font=("Segoe UI", 10), background="#f1f3f4", foreground="#1e292c")
        s.configure("TButton", padding=(8, 4))
        s.configure("Accent.TButton", background="#235b58", foreground="white", borderwidth=0)
        s.map("Accent.TButton", background=[("disabled", "#aebbbb"), ("active", "#32716d")])
        s.configure("Header.TLabel", font=("Segoe UI", 21, "bold"))
        s.configure("Muted.TLabel", foreground="#56666b")
        s.configure("Treeview", rowheight=25, fieldbackground="#ffffff", background="#ffffff")
        s.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))

    def build(self):
        outer = ttk.Frame(self.root, padding=8)
        outer.pack(fill="both", expand=True)
        controls = ttk.Frame(outer)
        controls.pack(fill="x", pady=(0, 5))
        ttk.Label(controls, text="COMポート").pack(side="left")
        self.ports = ttk.Combobox(controls, textvariable=self.port, width=12, state="readonly")
        self.ports.pack(side="left", padx=8)
        self.ports.bind("<<ComboboxSelected>>", self.port_changed)
        self.refresh_btn = ttk.Button(controls, text="更新", command=self.refresh_ports)
        self.refresh_btn.pack(side="left", padx=(0, 8))
        self.connect_btn = ttk.Button(controls, text="カメラを読み込む", style="Accent.TButton", command=self.connect)
        self.connect_btn.pack(side="left")
        self.open_btn = ttk.Button(controls, text="BIN / CAMを開く", command=self.open_local)
        self.open_btn.pack(side="right")
        self.language_box = ttk.Combobox(controls, textvariable=self.language_var,
                                         values=tuple(LANGUAGES), width=9, state="readonly")
        self.language_box.pack(side="right", padx=(0, 6))
        self.language_box.bind("<<ComboboxSelected>>", self.change_language)
        ttk.Label(controls, textvariable=self.connection, style="Muted.TLabel").pack(side="right", padx=(0, 8))
        body = ttk.Panedwindow(outer, orient="horizontal")
        body.pack(fill="both", expand=True)
        left = ttk.Frame(body, padding=(0, 0, 3, 0))
        right = ttk.Frame(body, padding=(3, 0, 0, 0))
        body.add(left, weight=0)
        body.add(right, weight=1)
        ttk.Label(left, text="カメラ内の画像").pack(anchor="w", pady=(0, 5))
        select_row = ttk.Frame(left)
        select_row.pack(fill="x", pady=(0, 5))
        self.check_all_btn = ttk.Checkbutton(select_row, text="すべて選択", variable=self.all_checked, command=self.toggle_all)
        self.check_all_btn.pack(side="left")
        ttk.Label(select_row, textvariable=self.checked_status, style="Muted.TLabel").pack(side="right")
        table = ttk.Frame(left)
        table.pack(fill="both", expand=True)
        self.tree = ttk.Treeview(table, columns=("check", "number", "state"), show="headings", selectmode="browse", height=10)
        self.tree.heading("check", text="選択")
        self.tree.column("check", width=56, minwidth=46, stretch=False, anchor="center")
        self.tree.heading("number", text="画像番号")
        self.tree.heading("state", text="状態")
        self.tree.column("number", width=75, minwidth=65, stretch=False)
        self.tree.column("state", width=112, minwidth=90)
        sb = ttk.Scrollbar(table, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        self.tree.bind("<<TreeviewSelect>>", self.preview_selected)
        self.tree.bind("<Control-a>", self.select_all)
        self.tree.bind("<Button-1>", self.click_check)
        self.tree.bind("<space>", self.keyboard_check)
        self.selected_btn = ttk.Button(left, text="チェックした画像を取り込む", style="Accent.TButton", command=self.import_pictures)
        self.selected_btn.pack(fill="x", pady=(4, 0))
        ttk.Label(right, textvariable=self.preview_caption).pack(anchor="w", pady=(0, 5))
        # Canvas has a constant requested size; changing the preview image cannot
        # increase the requested layout size or cause resize feedback.
        self.preview = tk.Canvas(right, bg="#172425", width=1, height=1,
                                 highlightthickness=0, borderwidth=0)
        self.preview.pack(fill="both", expand=True)
        self.preview_image_item = self.preview.create_image(0, 0, anchor="center")
        self.preview_text_item = self.preview.create_text(0, 0, text="画像なし",
                                  fill="#b5c6c3", font=("Segoe UI", 13), anchor="center")
        self.current_image = None
        self.preview_size = None
        self.preview_pending = None
        self.preview.bind("<Configure>", self.schedule_preview)
        ttk.Label(right, textvariable=self.details, style="Muted.TLabel", wraplength=530).pack(anchor="w", pady=(3, 0))
        options = ttk.Frame(outer)
        options.pack(fill="x", pady=(5, 3))
        ttk.Label(options, text="保存先").pack(side="left")
        self.path_entry = ttk.Entry(options, textvariable=self.destination)
        self.path_entry.pack(side="left", fill="x", expand=True, padx=8)
        self.browse_btn = ttk.Button(options, text="参照", command=self.browse)
        self.browse_btn.pack(side="left")
        self.folder_btn = ttk.Button(options, text="フォルダーを開く", command=self.open_folder)
        self.folder_btn.pack(side="left", padx=(6, 0))
        formats = ttk.Frame(outer)
        formats.pack(fill="x")
        ttk.Label(formats, text="保存形式：PNG（320×240）", style="Muted.TLabel").pack(side="left")
        ttk.Label(formats, text="通信速度 (bps)").pack(side="left", padx=(20, 5))
        self.speed_box = ttk.Combobox(formats, textvariable=self.baud, values=tuple(map(str, BAUD_CODES)), width=10, state="readonly")
        self.speed_box.pack(side="left")
        ttk.Label(formats, text="57600bps推奨", style="Muted.TLabel").pack(side="left", padx=8)
        mode_row = ttk.Frame(outer)
        mode_row.pack(fill="x", pady=(2, 0))
        ttk.Label(mode_row, text="画像処理").pack(side="left")
        self.mode_box = ttk.Combobox(mode_row, textvariable=self.mode, values=tuple(self.mode_label(m) for m in RENDER_MODES.values()), width=38, state="readonly")
        self.mode_box.pack(side="left", padx=8)
        ttk.Label(mode_row, text="取り込み時に適用", style="Muted.TLabel").pack(side="left")
        bottom = ttk.Frame(outer)
        bottom.pack(fill="x", pady=(4, 0))
        self.progress = ttk.Progressbar(bottom, mode="determinate", maximum=100)
        self.progress.pack(side="left", fill="x", expand=True)
        self.stop_btn = ttk.Button(bottom, text="中止", command=self.request_stop)
        self.stop_btn.pack(side="right", padx=(8, 0))
        ttk.Label(outer, textvariable=self.status, wraplength=900).pack(anchor="w", pady=(2, 0))
        self.update_controls()

    def tr(self, key, **values):
        return translate(self.language, key, **values)

    def mode_label(self, mode):
        key = next(k for k,v in RENDER_MODES.items() if v == mode)
        return self.tr(key)

    def set_text(self, variable, key, is_error=False, **values):
        self.localized_vars[str(variable)] = (variable, key, is_error, values)
        display_values = dict(values)
        if is_error:
            display_values["error"] = localize_error(self.language, values["error"])
        variable.set(self.tr(key, **display_values))

    def set_preview_caption(self, mode):
        self.preview_mode = mode
        self.preview_caption.set(self.tr("プレビュー / {label}・320×240", label=self.mode_label(mode))
                                 if mode else self.tr("プレビュー / 320×240"))

    def collect_labels(self, widget):
        # Static labels keep their canonical Japanese key independent of display language.
        for child in widget.winfo_children():
            if isinstance(child, (ttk.Label, ttk.Button, ttk.Checkbutton)):
                key = str(child.cget("text"))
                if key in ENGLISH and (not isinstance(child, ttk.Label) or not child.cget("textvariable")):
                    self.localized_widgets.append((child, key))
            self.collect_labels(child)

    def apply_language(self):
        for widget, key in self.localized_widgets:
            widget.configure(text=self.tr(key))
        for col, key in (("check", "選択"), ("number", "画像番号"), ("state", "状態")):
            self.tree.heading(col, text=self.tr(key))
        for variable, key, is_error, values in list(self.localized_vars.values()):
            self.set_text(variable, key, is_error=is_error, **values)
        self.preview.itemconfigure(self.preview_text_item, text=self.tr("画像なし"))
        self.set_preview_caption(self.preview_mode)
        self.mode_box.configure(values=tuple(self.mode_label(m) for m in RENDER_MODES.values()))

    def change_language(self, event=None):
        if self.busy:
            return
        selected_mode = mode_id(self.mode.get())
        old = self.language
        self.language = LANGUAGES.get(self.language_var.get(), "ja")
        for row in self.tree.get_children():
            state = self.tree.set(row, "state")
            for key in ("未取り込み", "転送中", "保存済み", "失敗"):
                if state == translate(old, key):
                    self.tree.set(row, "state", self.tr(key))
                    break
        self.apply_language()
        self.mode.set(self.mode_label(selected_mode))
        self.remember()

    def set_state(self, obj, enabled):
        obj.configure(state="normal" if enabled else "disabled")

    def update_controls(self):
        for obj in (self.refresh_btn, self.connect_btn, self.open_btn, self.path_entry, self.browse_btn):
            self.set_state(obj, not self.busy)
        self.ports.configure(state="disabled" if self.busy else "readonly")
        ready = not self.busy and self.camera_port == self.port.get() and self.n > 0
        self.speed_box.configure(state="disabled" if self.busy else "readonly")
        self.mode_box.configure(state="disabled" if self.busy else "readonly")
        self.language_box.configure(state="disabled" if self.busy else "readonly")
        self.set_state(self.selected_btn, ready and bool(self.checked))
        self.set_state(self.check_all_btn, ready)
        self.set_state(self.stop_btn, self.busy)

    def refresh_ports(self):
        try:
            from serial.tools import list_ports
            available = list(list_ports.comports())
            ports = [p.device for p in available]
            best = next((p.device for p in available if (p.vid, p.pid) == (0x0403, 0x6015)), None)
            self.ports["values"] = ports
            if self.port.get() not in ports and ports:
                self.port.set(best or ports[0])
            elif not self.camera_port and best and self.cfg.get("port") not in ports:
                self.port.set(best)
            if not ports:
                self.set_text(self.status, "COMポートがありません。USB接続を確認してください。")
        except ImportError:
            self.set_text(self.status, "pyserialが未導入です。起動手順に従ってください。")
        self.port_changed()

    def port_changed(self, event=None):
        if self.camera_port and self.camera_port != self.port.get():
            self.camera_port = None
            self.n = 0
            self.tree.delete(*self.tree.get_children())
            self.pictures.clear()
            self.checked.clear()
            self.sync_checks()
            self.set_text(self.connection, "未接続")
            self.set_preview(None)
            self.set_preview_caption(None)
            self.set_text(self.details, "画像を選択するとプレビューを表示します。")
        self.update_controls()

    def track_geometry(self, event=None):
        if event is not None and event.widget is not self.root:
            return
        if self.root.state() == "normal" and self.root.winfo_width() >= 900 and self.root.winfo_height() >= 550:
            self.normal_geometry = self.root.geometry()

    def remember(self):
        self.track_geometry()
        save_config({"port": self.port.get(), "destination": self.destination.get(),
                     "baud": int(self.baud.get()), "geometry": self.normal_geometry,
                     "settings_version": 3, "mode": mode_id(self.mode.get()), "language": self.language,
                     "window_state": "zoomed" if self.root.state() == "zoomed" else "normal"})

    def launch(self, task):
        if self.busy:
            return
        self.busy = True
        self.stop.clear()
        self.progress["value"] = 0
        self.update_controls()
        def work():
            try:
                task()
            except Exception as e:
                self.events.put(("error", str(e) or type(e).__name__))
            finally:
                self.events.put(("idle",))
        threading.Thread(target=work, daemon=True).start()

    def connect(self):
        port = self.port.get()
        if not port:
            return
        self.camera_port = None
        self.n = 0
        self.pictures.clear()
        self.checked.clear()
        self.tree.delete(*self.tree.get_children())
        self.sync_checks()
        self.set_preview(None)
        self.set_preview_caption(None)
        self.set_text(self.details, "画像を選択するとプレビューを表示します。")
        self.set_text(self.status, "{port}に接続中…", port=port)
        self.set_text(self.connection, "接続確認中")
        self.remember()
        def task():
            with QV(port) as camera:
                count = camera.count()
            self.events.put(("count", port, count))
        self.launch(task)

    def sync_checks(self):
        for row in self.tree.get_children():
            self.tree.set(row, "check", "☑" if int(row) in self.checked else "☐")
        self.all_checked.set(bool(self.n) and len(self.checked) == self.n)
        self.check_all_btn.state(["alternate" if 0 < len(self.checked) < self.n else "!alternate"])
        self.set_text(self.checked_status, "{selected}/{total}枚選択", selected=len(self.checked), total=self.n)
        self.update_controls()

    def toggle_all(self):
        if self.busy:
            return
        self.checked = set(range(1, self.n+1)) if len(self.checked) != self.n else set()
        self.sync_checks()

    def select_all(self, event=None):
        if not self.busy:
            self.checked = set(range(1, self.n+1))
            self.sync_checks()
        return "break"

    def toggle_row(self, row):
        if row and not self.busy and self.camera_port == self.port.get():
            i = int(row)
            if i in self.checked:
                self.checked.remove(i)
            else:
                self.checked.add(i)
            self.sync_checks()

    def click_check(self, event):
        if self.tree.identify_region(event.x, event.y) == "cell" and self.tree.identify_column(event.x) == "#1":
            row = self.tree.identify_row(event.y)
            if row:
                self.tree.selection_set(row)
                self.tree.focus(row)
                self.toggle_row(row)
            return "break"

    def keyboard_check(self, event):
        self.toggle_row(self.tree.focus())
        return "break"

    def preview_selected(self, event=None):
        rows = self.tree.selection()
        if len(rows) == 1:
            i = int(rows[0])
            if i in self.pictures:
                image, path, size, label = self.pictures[i]
                self.set_preview_caption(label)
                self.set_preview(image)
                self.set_text(self.details, "#{i:03}  •  320×240  •  {size:,} bytes (受信データ)\n{filename}", i=i, size=size, filename=path.name)
            else:
                self.set_preview(None)
                self.set_preview_caption(None)
                self.set_text(self.details, "#{i:03} — 未取り込み。選択画像を取り込んでください。", i=i)

    def set_preview(self, image):
        self.current_image = image
        self.preview_size = None
        self.redraw_preview()

    def schedule_preview(self, event=None):
        # Coalesce rapid Configure events while following window/sash resizing.
        if self.preview_pending is None:
            self.preview_pending = self.root.after(16, self.flush_preview)

    def flush_preview(self):
        self.preview_pending = None
        self.redraw_preview()

    def redraw_preview(self):
        w, h = self.preview.winfo_width(), self.preview.winfo_height()
        x, y = w // 2, h // 2
        self.preview.coords(self.preview_image_item, x, y)
        self.preview.coords(self.preview_text_item, x, y)
        if self.current_image is None:
            self.preview.itemconfigure(self.preview_image_item, image="")
            self.preview.itemconfigure(self.preview_text_item, state="normal")
            self.photo = None
            self.preview_size = None
            return
        if min(w, h) <= 1:
            return
        size = fit_preview_size(self.current_image.size, (w, h))
        if size != self.preview_size:
            # Nearest-neighbor preserves the original QV pixel character even
            # for fractional zoom; only the on-screen copy is resampled.
            image = self.current_image.resize(size, Image.Resampling.NEAREST)
            self.photo = ImageTk.PhotoImage(image, master=self.preview)
            self.preview.itemconfigure(self.preview_image_item, image=self.photo)
            self.preview_size = size
        self.preview.itemconfigure(self.preview_text_item, state="hidden")

    def browse(self):
        value = filedialog.askdirectory(title=self.tr("保存先"), initialdir=self.destination.get())
        if value:
            self.destination.set(value)
            self.remember()

    def open_folder(self):
        try:
            path = self.last_folder or Path(self.destination.get())
            if not path.is_dir():
                raise OSError("まだ保存先フォルダーがありません。")
            os.startfile(str(path))
        except Exception as e:
            messagebox.showerror(self.tr("保存先"), localize_error(self.language, str(e)))

    def import_pictures(self):
        port = self.camera_port
        indices = sorted(self.checked)
        if not indices:
            messagebox.showinfo(self.tr("画像選択"), self.tr("取り込む画像を選択してください。"))
            return
        dest, baud, expected = self.destination.get().strip(), int(self.baud.get()), self.n
        mode = mode_id(self.mode.get())
        label = mode
        if not dest:
            messagebox.showerror(self.tr("保存先"), self.tr("保存先を入力してください。"))
            return
        self.remember()
        def task():
            folder = make_batch(dest)
            self.events.put(("folder", folder))
            done = 0
            with QV(port) as camera:
                count = camera.count()
                if count != expected:
                    raise ProtocolError("カメラ内の枚数が変化しました。再読み込みしてください。")
                if baud != 9600:
                    self.events.put(("speed", baud, False))
                    camera.change_speed(baud)
                    if camera.count() != expected:
                        raise ProtocolError("高速通信への切り替えを確認できませんでした")
                self.events.put(("speed", baud, True))
                for idx in indices:
                    if self.stop.is_set():
                        break
                    self.events.put(("reading", idx, done, len(indices)))
                    started = time.monotonic()
                    raw = camera.picture(idx, lambda size: self.events.put(("bytes", idx, size, done, len(indices))))
                    elapsed = time.monotonic() - started
                    image, path = save_picture(folder, f"QV70_{idx:03}", raw, mode)
                    done += 1
                    self.events.put(("picture", idx, image, path, len(raw), elapsed, done, len(indices), label))
                if baud != 9600:
                    try:
                        camera.change_speed(9600)
                        if camera.count() != expected:
                            raise ProtocolError("画像枚数が一致しません")
                    except Exception as e:
                        self.events.put(("restore_warning", done, len(indices), folder, str(e)))
                        return
            self.events.put(("finished", done, len(indices), folder))
        self.launch(task)

    def open_local(self):
        name = filedialog.askopenfilename(title=self.tr("BIN / CAMを開く"), filetypes=[(self.tr("QV画像"), "*.bin *.cam"), (self.tr("すべてのファイル"), "*.*")])
        if not name:
            return
        dest = self.destination.get().strip()
        mode = mode_id(self.mode.get())
        label = mode
        if not dest:
            messagebox.showerror(self.tr("保存先"), self.tr("保存先を入力してください。"))
            return
        def task():
            raw = read_local(name)
            folder = make_batch(dest)
            self.events.put(("folder", folder))
            image, path = save_picture(folder, Path(name).stem, raw, mode)
            self.events.put(("local", image, path, len(raw), label))
            self.events.put(("finished", 1, 1, folder))
        self.launch(task)

    def request_stop(self):
        self.stop.set()
        self.set_text(self.status, "現在の画像の転送完了後に中止します。")

    def poll(self):
        try:
            while True:
                e = self.events.get_nowait()
                kind, *a = e
                if kind == "count":
                    self.camera_port, self.n = a
                    for i in range(1, self.n+1):
                        self.tree.insert("", "end", iid=str(i), values=("☑", f"{i:03}", self.tr("未取り込み")))
                    self.checked = set(range(1, self.n+1))
                    self.sync_checks()
                    self.set_text(self.connection, "{port} • {n}枚", port=self.camera_port, n=self.n)
                    self.set_text(self.status, "カメラから{n}枚を確認しました。", n=self.n)
                elif kind == "speed":
                    baud, confirmed = a
                    self.set_text(self.connection, "{port} • {baud}bps" if confirmed else "{baud}bpsへ切替中", port=self.camera_port, baud=baud)
                    self.set_text(self.status, "{baud}bpsで通信確認済み" if confirmed else "{baud}bpsを試行中…", baud=baud)
                elif kind == "folder":
                    self.last_folder = a[0]
                elif kind == "reading":
                    i, done, total = a
                    self.tree.set(str(i), "state", self.tr("転送中"))
                    self.set_text(self.status, "画像 #{i:03} を受信中（{current}/{total}）", i=i, current=done+1, total=total)
                elif kind == "bytes":
                    i, size, done, total = a
                    if not self.stop.is_set():
                        self.set_text(self.status, "画像 #{i:03} 受信中：{size:,} bytes（{current}/{total}）", i=i, size=size, current=done+1, total=total)
                elif kind == "picture":
                    i, image, path, size, elapsed, done, total, label = a
                    self.pictures[i] = (image, path, size, label)
                    self.set_preview_caption(label)
                    self.checked.discard(i)
                    self.sync_checks()
                    self.tree.set(str(i), "state", self.tr("保存済み"))
                    self.set_preview(image)
                    self.set_text(self.details, "#{i:03}  •  320×240  •  {size:,} bytes\n{elapsed:.1f}秒 / {rate:.1f} KiB/s  •  {filename}", i=i, size=size, elapsed=elapsed, rate=size/max(elapsed,.001)/1024, filename=path.name)
                    self.progress["value"] = done / total * 100
                elif kind == "local":
                    image, path, size, label = a
                    self.set_preview_caption(label)
                    self.set_preview(image)
                    self.set_text(self.details, "{filename}  •  320×240  •  {size:,} bytes", filename=path.name, size=size)
                elif kind == "finished":
                    done, total, folder = a
                    self.progress["value"] = done / total * 100
                    if self.camera_port:
                        self.set_text(self.connection, "{port} • {n}枚", port=self.camera_port, n=self.n)
                    self.set_text(self.status, "{done}/{total}枚を保存しました。  {folder}", done=done, total=total, folder=folder)
                elif kind == "restore_warning":
                    done, total, folder, reason = a
                    self.camera_port = None
                    self.set_text(self.connection, "再接続が必要")
                    self.progress["value"] = done / total * 100
                    self.set_text(self.status, "{done}/{total}枚を保存済み。通信速度の復帰のみ失敗。カメラを再起動してください。", done=done, total=total)
                    messagebox.showwarning(self.tr("保存完了・通信復帰の警告"),
                        self.tr("{done}/{total}枚を保存しました。\n9600bpsへの復帰を確認できませんでした。\n{reason}\nカメラを電源OFF/ONしてください。", done=done, total=total, reason=localize_error(self.language, reason)))
                elif kind == "error":
                    self.set_text(self.connection, "要再確認")
                    self.camera_port = None
                    for i in self.tree.get_children():
                        if self.tree.set(i, "state") == self.tr("転送中"):
                            self.tree.set(i, "state", self.tr("失敗"))
                    self.set_text(self.status, "{error}", error=a[0], is_error=True)
                    messagebox.showerror(self.tr("処理に失敗しました"), localize_error(self.language, a[0]) + "\n\n" + self.tr("通信エラーの場合、VMware/QV-LINKを閉じ、カメラを電源OFF/ONして再読み込みしてください。速度を下げて再試行できます。保存済みの画像は消去されません。"))
                elif kind == "idle":
                    self.busy = False
                    self.update_controls()
        except queue.Empty:
            pass
        self.root.after(80, self.poll)

    def close(self):
        if self.busy:
            self.request_stop()
            messagebox.showinfo(self.tr("転送中"), self.tr("現在の読み込みが終わってから閉じてください。"))
            return
        self.remember()
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    Studio(root)
    root.mainloop()
