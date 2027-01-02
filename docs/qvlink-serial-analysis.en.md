# Static analysis of QV-LINK 2.6E serial speed settings and switching

[日本語](qvlink-serial-analysis.ja.md) | [Technical report](research-report.en.md) | [QV70 Studio](../README.en.md)

Analysis date: January 3, 2027

## 1. Scope and method

Earlier QV70 Studio hardware trials used 57,600 and 115,200 bps on Windows 11. This analysis investigates the original software's default speed and baud-switch timing to inform an incremental reliability improvement.

The subject was the 32-bit Windows executable `qvlink32.exe`, extracted from the user's archived QV-LINK 2.6E installation (Qvlink.zip). The file is 1,249,792 bytes, dated April 27, 1998 in the ZIP, with SHA-256:

```text
b026a216334fb0547154336cd2049804b117c8cf47a8c6f766e75c96ca3abca1
```

The PE executable was disassembled using GNU objdump; strings, constants and call targets were examined together with the bundled readme.txt. Addresses below are virtual addresses (VAs) for this particular build, not file offsets. Neither the proprietary binary nor the complete disassembly is redistributed. No original-program execution or physical serial trace was performed.

## 2. Default and supported speeds

The configuration reader at VA 0x45AFD1–0x45AFE3 passes section `Communication Settings` (0x4EBCC0), key `BaudRate` (0x4EBD90), and default 0xE100 to the settings-reader routine. This hexadecimal value is 57,600 in decimal. The default port is COM1 (strings near 0x4EBD9C).

The speed table (0x4EC4E8) and CB parameter table (0x4EC160) establish the following mapping, consistent with Ken-ichi Hayashi's published 1998 protocol documentation.

| Baud rate (bps) | CB parameter (hex) |
| ---: | --- |
| 9,600 | 2E |
| 19,200 | 16 |
| 38,400 | 0B |
| 57,600 | 07 |
| 115,200 | 03 |

57,600 bps is the fallback when no saved setting exists, not the maximum. The archive does not include the user's saved Windows XP communication settings, so the actual speed previously used in VMware remains unknown. It can be checked in QV-LINK under File → Preferences → Communication.

## 3. Baud-switch timing

The relevant conventional serial path contains the following operations.

| VA | Observation |
| --- | --- |
| 0x46B2E4–0x46B30A | Select a CB command table entry and call the send routine |
| 0x46B33C–0x46B347 | Pass 0x15E (350) to the delay routine |
| 0x46ADEB–0x46AE3B | Delay routine includes a GetTickCount-based path |
| 0x46B4A2–0x46B4C6 | Call the conventional port reconfiguration path (an alternative branch uses SetCommState) |
| 0x46B4D7–0x46B4E2 | Call the delay routine again with 350 ms |

The original application therefore contains delays around host-side reconfiguration after requesting a new speed. The branches depend on camera and communication mode, so identical timing in every path is not established. The separate IrDAWait setting (default 2,000 ms) concerns an infrared path and is not adopted as a recommended wired QV-70 delay.

The low-level port-close path clears the receive buffer and closes the handle. The full original end-of-transfer sequence, including whether it restores 9,600 bps, has not been conclusively established.

## 4. Relationship to hardware trials

Earlier QV70 Studio trials recorded three successes at 57,600 bps and one success and two errors at 115,200 bps. These are small-sample observations, not general success rates. In at least one instance, all three photos had already been saved when an MP response mismatch appeared (received fe 06, expected 06 62). Image transfer and post-transfer communication verification must be distinguished. Baud-transition synchronization or residual bytes are plausible contributors, but this error alone does not identify the cause.

The bundled readme.txt also acknowledges that high-speed transfers can fail depending on PC configuration, recommends reducing the speed and using Test, and describes power cycling the camera after failed communication when necessary.

## 5. Incremental change to QV70 Studio

Only the existing post-switch settling delay in `QV.change_speed()` is increased from 150 to 350 ms. This shared function handles both speed increases and restoration to 9,600 bps. No additional pre-switch wait is introduced; this is not a complete reproduction of the original implementation. The default 57,600 bps, optional 115,200 bps, commands, rendering, EXIF, UI, saved preferences and file-saving behavior are unchanged.

Mock serial tests confirm that a 350 ms delay is requested both when switching to 115,200 bps and when restoring 9,600 bps. All 19 offline unit tests passed. Hardware testing of the change is pending; reliable 115,200 bps operation is not guaranteed. The already published v0.5.0 release does not contain this change.

## References

- User-provided QV-LINK 2.6E executable and bundled readme.txt (not redistributed).
- [Ken-ichi Hayashi, QV-10 Serial Communications Protocol (1998)](https://www.asahi-net.or.jp/~xg2k-hys/qvprotocol-e.html)
- [CASIO QV-70 user's guide (English)](https://support.casio.com/pdf/001/qv70.pdf)
