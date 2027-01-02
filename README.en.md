# QV70 Studio

[日本語](README.md) | English

QV70 Studio is an unofficial desktop application that reads photographs from the camera's internal memory over a serial connection and saves them as PNG files. No Windows XP virtual machine, VMware or original QV-LINK application is required.

## Download

**[QV70 Studio v0.5.0 release and downloads](https://github.com/kosshii01/casio-qv70-studio/releases/tag/v0.5.0)**

The portable Windows x64 build (v0.5.0, public beta) is distributed under the release Assets. Extract the ZIP and launch `QV70Studio.exe`. No Python installation is required. The executable is unsigned.

The original v0.5.0 distribution (150 ms delay) was hardware-verified. A revised 350 ms build is scheduled for redistribution under the same release and has not yet been retested on hardware. The original source tag is retained; the revised package identifies its exact source in `BUILD-SOURCE.txt`.

[All releases](https://github.com/kosshii01/casio-qv70-studio/releases) · [Latest release](https://github.com/kosshii01/casio-qv70-studio/releases/latest) · [Changelog](app/CHANGELOG.md)

The [previous portable release v0.4.0](https://github.com/kosshii01/casio-qv70-studio/releases/tag/v0.4.0) remains available.

## Features

- Checkbox-based selection and batch import.
- 320 × 240 PNG output with automatic EXIF metadata. The computer’s local import time is used as a documented substitute for the unknown original capture time.
- Three rendering modes: independent decoding (default), approximate uncorrected QV-LINK, and approximate normal model correction.
- Adaptive 4:3 preview that fits the available panel.
- Immediate switching between Japanese and English.
- Remembered COM port, output location, transfer speed, language, rendering mode and window geometry.
- Conversion of supported BIN/CAM files. No camera image deletion or write commands, and no photo uploads.

## Requirements

| Item | Requirement |
| --- | --- |
| Camera | CASIO QV-70 |
| Cable | Original CASIO PC serial cable |
| Adapter | USB–RS-232 adapter (earlier hardware trials used BUFFALO BSUSRC0705BS/N) |
| Computer | Windows 11 x64 with the adapter driver installed |

## Getting started

1. Connect the USB adapter and confirm that Windows recognizes its COM port. Release the device from VMware or competing serial applications.
2. Connect the camera using its serial cable, then turn it on in PLAY mode.
3. Launch QV70 Studio, select the COM port and read the camera.
4. Choose the output folder and check the pictures to import. The default transfer rate is 57,600 bps.
5. Imported photos appear in the preview and are saved as PNGs in a timestamped import folder.

Thumbnail prefetch is not implemented. If communication fails, power-cycle the camera and retry at a lower speed.

See the [application guide](app/README.md#english) for detailed setup, the alternative Python distribution and protocol/rendering validation.

## Validation and limitations

- Windows GUI and camera imports were confirmed with v0.2.0.
- Earlier hardware trials had three successful transfers at 57,600 bps, compared with one success and two errors at 115,200 bps (small sample).
- The v0.4.0 [Windows CI build](https://github.com/kosshii01/casio-qv70-studio/actions/runs/53158630708) and all 17 offline tests succeeded. The user has also confirmed operation on Windows 11 with a physical QV-70.
- The v0.5.0 [Windows CI build](https://github.com/kosshii01/casio-qv70-studio/actions/runs/53322807525) and all 19 unit tests passed. On January 3, 2027, the user imported three photographs directly from a physical QV-70 on Windows 11 with v0.5.0. All three resulting PNG files were independently inspected and contained the expected maker/model, dimensions, optical specifications, software version, per-image import timestamps and time-zone offsets (UTC+09:00). The timestamps were seven seconds apart, and all three files explicitly identified import time as a substitute for the unknown original capture time. Hardware verification covers this import and EXIF output, not every feature or camera model.
- QV-LINK rendering is an approximation, not guaranteed bit-exact. Other QV models have not been verified.

## Research and development background

This software grew out of a case study on maintaining access to photographs from the 1997 QV-70. The original research on QV-LINK transfer, virtual-machine troubleshooting, image-format comparisons and battery warnings remains available as separate documentation.

- [Static analysis of QV-LINK serial speed and switching (English)](docs/qvlink-serial-analysis.en.md)
- [Technical report (English)](docs/research-report.en.md)
- [研究報告（日本語）](docs/research-report.ja.md)
- [Measurement data](data/measurements.csv) and [research scripts](scripts/)
- [Application source](app/qv70_studio.py) and [technical guide, references and attribution](app/README.md#english)

This project is unofficial and is not provided or supported by CASIO.
