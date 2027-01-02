# QV70 Studio — Changelog

## 0.5.0 revised distribution — 2027-01-03 (pending Windows rebuild)

- Increase the existing post-baud-change settling delay from 150 to 350 ms for both acceleration and restoration; no other application behavior changes.
- All 19 offline unit tests passed locally, including assertions for the new delay in both directions. Hardware retesting is pending. The revised distribution is intended for the existing v0.5.0 release; the original source tag remains unchanged and the revised package records its exact build source in BUILD-SOURCE.txt.
- Record the original QV-LINK 2.6E static analysis in [Japanese](../docs/qvlink-serial-analysis.ja.md) and [English](../docs/qvlink-serial-analysis.en.md).

## 0.5.0 — 2027-01-03 (public beta)

- Automatically embed known QV-70 specifications and software version in PNG EXIF, in all rendering modes and local BIN/CAM imports.
- Use per-image local import time for EXIF dates, recording the time zone and explicitly marking it as an import-time proxy rather than the original shooting time.
- Omit unverified shooting-specific settings; preserve PNG pixel values, existing UI, output names and communication behavior.
- All 19 offline unit tests passed locally and in Windows CI; the portable build and release asset were verified.
- Hardware verification (2027-01-03): three photographs successfully imported from a physical QV-70 on Windows 11; all three PNGs passed EXIF readback, including documented per-image import timestamps and time-zone offsets.

## 0.4.0 — 2027-01-02 (public beta)

- Japanese and English UI with immediate switching and saved language preference.
- Localized controls, photo states, progress, rendering labels and application error messages.
- Language-independent rendering mode identifiers, including migration from older settings.
- Preserves checked photos and previews when switching languages; prevents mode/language changes during transfers.
- Adaptive 4:3 preview from 0.3.1, PNG-only output and 57600 bps default retained.
- The user has confirmed operation of v0.4.0 on Windows 11 with a physical QV-70; earlier imports were also confirmed with v0.2.0.

## 0.3.1

- Resize-aware preview with minimal margins and nearest-neighbor scaling.

## 0.3.0

- 57600 bps default based on user hardware trials.
- Independent decoder and two approximate QV-LINK rendering modes.
- Distinguish saved images from serial baud-rate restoration errors.
