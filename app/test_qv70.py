"""Offline tests; no camera or personal photos required."""
import io
from datetime import datetime, timedelta, timezone
import struct
import tempfile
import unittest
from unittest.mock import Mock, patch
from pathlib import Path
from PIL import Image
from qv70_studio import QV, ProtocolError, reconstruct, save_picture, make_batch, read_local, QV_TONE, render, DEFAULT_BAUD, fit_preview_size, Studio, translate, mode_id, localize_error, RENDER_MODES, ENGLISH, build_exif, VERSION


class SerialFake:
    def __init__(self, response):
        self.input = io.BytesIO(response)
        self.written = bytearray()
        self.closed = False
        self.baudrate = 9600
        self.write_speeds = []
        self.input_resets = 0
    def read(self, n):
        return self.input.read(n)
    def write(self, b):
        self.written.extend(b)
        self.write_speeds.append(self.baudrate)
        return len(b)
    def close(self):
        self.closed = True
    def reset_input_buffer(self):
        self.input_resets += 1  # scripted future replies are not pending bytes


def packet(data, end=0x17):
    info = len(data).to_bytes(2, 'big') + data + bytes([end])
    return b'\x02' + info + bytes([(~sum(info)) & 255])


class TestQV(unittest.TestCase):
    def test_read(self):
        original = bytes(range(256)) * 2 + b'last'
        response = b'\x06\x62\x03\x06\x79\x06\x6f\x06\x6b'
        response += b''.join(packet(original[i:i+128]) for i in range(0, len(original), 128))
        response += packet(b'', 3)
        fake = SerialFake(response)
        with QV(serial_obj=fake) as camera:
            self.assertEqual(camera.count(), 3)
            self.assertEqual(camera.picture(1), original)
        self.assertEqual(fake.written, bytes.fromhex('054d5006054441010605444c06054d470612') + b'\x06'*6)
        self.assertTrue(fake.closed)
    def test_bad_checksum(self):
        fake = SerialFake(bytes.fromhex('0679066f066b') + packet(b'abc')[:-1] + b'\x00')
        with QV(serial_obj=fake) as camera:
            with self.assertRaises(ProtocolError):
                camera.picture(1)
        self.assertEqual(fake.written[-1], 0x12)
    def test_timeout(self):
        with QV(serial_obj=SerialFake(b'\x06')) as camera:
            with self.assertRaises(ProtocolError):
                camera.count()
    def test_read_only(self):
        fake = SerialFake(b'')
        with QV(serial_obj=fake) as camera:
            with self.assertRaises(ValueError):
                camera.command(b'DF')
        self.assertEqual(fake.written, b'')
    def test_invalid_raw(self):
        with self.assertRaises(ValueError):
            reconstruct(b'')
        with self.assertRaises(ValueError):
            reconstruct(b'\x00'*137)
    def test_batch_no_overwrite(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertNotEqual(make_batch(d), make_batch(d))
    def test_no_output_on_invalid_image(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError):
                save_picture(d, "bad", b'bad')
            self.assertEqual(list(Path(d).iterdir()), [])

    def test_exif_fields_and_import_time(self):
        stamp = datetime(2027, 1, 3, 1, 2, 3, tzinfo=timezone(timedelta(hours=9)))
        exif = build_exif((320, 240), stamp)
        buf = io.BytesIO()
        Image.new("RGB", (320, 240)).save(buf, format="PNG", exif=exif)
        buf.seek(0)
        with Image.open(buf) as im:
            tags = im.getexif()
            sub = tags.get_ifd(0x8769)
            self.assertEqual((tags[0x010F], tags[0x0110]), ("CASIO", "QV-70"))
            self.assertEqual(tags[0x0131], f"QV70 Studio {VERSION}")
            self.assertEqual(tags[0x0132], "2027:01:03 01:02:03")
            self.assertEqual((tags[0x0100], tags[0x0101]), (320, 240))
            self.assertEqual((sub[0xA002], sub[0xA003]), (320, 240))
            self.assertEqual(sub[0x9003], tags[0x0132])
            self.assertEqual(sub[0x9004], tags[0x0132])
            self.assertEqual([sub[k] for k in (0x9010, 0x9011, 0x9012)], ["+09:00"] * 3)
            self.assertAlmostEqual(float(sub[0x920A]), 5.2)
            self.assertAlmostEqual(2 ** (float(sub[0x9205]) / 2), 2.8, places=2)
            self.assertEqual([sub[k] for k in (0x8822, 0x9207, 0x9209, 0xA403)], [3, 2, 32, 0])
            self.assertIn(b"import time", sub[0x9286])
            self.assertIn("import time", tags[0x010E])
            for k in (0x829A, 0x829D, 0x8827, 0x9204, 0xA405):
                self.assertNotIn(k, sub)
            self.assertNotIn(0x8825, tags)

    def test_png_metadata_preserves_pixels(self):
        fixture = Image.frombytes("RGB", (320, 240), bytes(range(256)) * 900)
        baseline = io.BytesIO()
        fixture.save(baseline, format="PNG")
        def idat(blob):
            pos, output = 8, bytearray()
            while pos + 12 <= len(blob):
                length = int.from_bytes(blob[pos:pos+4], "big")
                if blob[pos+4:pos+8] == b"IDAT":
                    output.extend(blob[pos+8:pos+8+length])
                pos += 12 + length
            return bytes(output)
        with tempfile.TemporaryDirectory() as d, patch("qv70_studio.render", return_value=fixture):
            image, path = save_picture(d, "test", b"fixture")
            self.assertEqual(image.tobytes(), fixture.tobytes())
            self.assertEqual(idat(path.read_bytes()), idat(baseline.getvalue()))
            with Image.open(path) as im:
                self.assertEqual(im.tobytes(), fixture.tobytes())
                self.assertEqual(im.getexif()[0x0110], "QV-70")
            with self.assertRaises(FileExistsError):
                save_picture(d, "test", b"fixture")

    def test_baud_round_trip(self):
        fake = SerialFake(bytes.fromhex('0662060677066206064c066206'))
        with QV(serial_obj=fake) as camera, patch("qv70_studio.time.sleep") as sleep:
            self.assertEqual(camera.count(), 6)
            camera.change_speed(115200)
            self.assertEqual(camera.count(), 6)
            camera.change_speed(9600)
            self.assertEqual(camera.count(), 6)
        self.assertEqual(fake.written, bytes.fromhex('054d50060543420306054d50060543422e06054d5006'))
        self.assertEqual(fake.write_speeds, [9600,9600,115200,115200,9600])
        self.assertEqual(fake.input_resets, 2)
        self.assertEqual([call.args for call in sleep.call_args_list], [(0.35,), (0.35,)])
    def test_invalid_baud(self):
        fake = SerialFake(b'')
        with QV(serial_obj=fake) as camera:
            with self.assertRaises(ValueError):
                camera.change_speed(12345)
        self.assertEqual(fake.written, b'')
    def test_baud_rejected(self):
        fake = SerialFake(b'\x15\x00')
        with QV(serial_obj=fake) as camera:
            with self.assertRaises(ProtocolError):
                camera.change_speed(115200)
        self.assertEqual(fake.baudrate, 9600)

    def test_tone(self):
        self.assertEqual(len(QV_TONE), 256)
        self.assertEqual((QV_TONE[0], QV_TONE[64], QV_TONE[128], QV_TONE[255]), (0,59,168,255))
        self.assertTrue(all(a <= b for a,b in zip(QV_TONE, QV_TONE[1:])))
        self.assertEqual(DEFAULT_BAUD, 57600)
        image = Image.new("RGB",(1,1),(64,128,255)).point(QV_TONE*3)
        self.assertEqual(image.getpixel((0,0)), (59,168,255))

    def test_preview_fit(self):
        cases = [
            ((320,240),(480,360),(480,360)),
            ((320,240),(600,400),(533,400)),
            ((320,240),(450,500),(450,337)),
            ((320,240),(1920,1080),(1440,1080)),
            ((320,240),(50,40),(50,37)),
            ((320,240),(0,10),None),
        ]
        for source, viewport, expected in cases:
            with self.subTest(viewport=viewport):
                self.assertEqual(fit_preview_size(source,viewport),expected)

    def test_preview_redraw_does_not_modify_source(self):
        studio = Studio.__new__(Studio)
        studio.preview = Mock()
        studio.preview.winfo_width.return_value = 600
        studio.preview.winfo_height.return_value = 400
        studio.preview_image_item, studio.preview_text_item = 1, 2
        studio.preview_size = None
        studio.current_image = Image.new("RGB",(320,240),(10,20,30))
        before = studio.current_image.tobytes()
        with patch("qv70_studio.ImageTk.PhotoImage", side_effect=lambda image, **kw: image) as photo:
            studio.redraw_preview()
            self.assertEqual(studio.photo.size,(533,400))
            studio.redraw_preview()
            self.assertEqual(photo.call_count,1)
            studio.preview.winfo_width.return_value = 400
            studio.redraw_preview()
            self.assertEqual(studio.photo.size,(400,300))
        self.assertEqual(studio.current_image.size,(320,240))
        self.assertEqual(studio.current_image.tobytes(),before)

class TestLocalization(unittest.TestCase):
    def test_catalog_placeholders(self):
        from string import Formatter
        for ja, en in ENGLISH.items():
            fields = lambda text: sorted((f, spec, conv) for _, f, spec, conv in Formatter().parse(text) if f is not None)
            self.assertEqual(fields(ja), fields(en), ja)

    def test_mode_migration(self):
        for ja, ident in RENDER_MODES.items():
            for value in (ja, ENGLISH[ja], ident):
                self.assertEqual(mode_id(value), ident)
        self.assertEqual(mode_id(None), "independent")
        self.assertEqual(mode_id(["invalid"]), "independent")

    def test_switch_retains_live_state(self):
        studio = Studio.__new__(Studio)
        studio.language = "ja"
        studio.language_var = Mock()
        studio.language_var.get.return_value = "English"
        studio.busy = False
        studio.localized_vars = {}
        studio.localized_widgets = []
        studio.preview_mode = "qv-on"
        studio.preview_caption = Mock()
        studio.mode = Mock()
        studio.mode.get.return_value = "QV-LINK 標準補正（近似）"
        studio.mode_box = Mock()
        studio.tree = Mock()
        studio.tree.get_children.return_value = ["1"]
        studio.tree.set.return_value = "保存済み"
        studio.preview = Mock()
        studio.preview_text_item = 2
        studio.remember = Mock()
        status = Mock()
        studio.set_text(status, "{done}/{total}枚を保存しました。  {folder}", done=3, total=3, folder="C:/Photos")
        studio.change_language()
        self.assertEqual(studio.language, "en")
        studio.tree.set.assert_called_with("1", "state", "Saved")
        studio.mode.set.assert_called_with("QV-LINK normal correction (approx.)")
        studio.preview_caption.set.assert_called_with("Preview / QV-LINK normal correction (approx.) · 320×240")
        status.set.assert_called_with("Saved 3/3 photos.  C:/Photos")
        studio.remember.assert_called_once()
        studio.language_var.get.return_value = "日本語"
        studio.mode.get.return_value = "QV-LINK normal correction (approx.)"
        studio.tree.set.return_value = "Saved"
        studio.change_language()
        studio.tree.set.assert_called_with("1", "state", "保存済み")
        studio.mode.set.assert_called_with("QV-LINK 標準補正（近似）")
        status.set.assert_called_with("3/3枚を保存しました。  C:/Photos")

    def test_error_localization(self):
        self.assertEqual(localize_error("en", "受信タイムアウト (1/2 bytes)"), "Receive timeout (1/2 bytes)")
        self.assertEqual(localize_error("en", "MP 応答異常: fe 06 / expected 06 62"), "MP Unexpected response: fe 06 / expected 06 62")
        self.assertEqual(localize_error("en", "未知のOSエラー"), "未知のOSエラー")
        self.assertEqual(translate("en", "画像なし"), "No image")

if __name__ == '__main__':
    unittest.main()
