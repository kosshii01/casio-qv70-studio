# CASIO QV-70 Revival: Reconstructing a working environment for an early digital camera

[日本語](research-report.ja.md) | English · [Back to QV70 Studio](../README.en.md)

This document preserves the technical report preceding the development of QV70 Studio. See the software README for the current direct import method. The addendum records the January 3, 2027 hardware verification.

**Technical report — experiment conducted on January 1, 2027**

## Abstract

This report investigates the reconstruction of a working environment for the CASIO QV-70, a compact digital camera released in 1997, using a contemporary Windows 11 computer. A Windows XP virtual machine running in VMware Workstation, a USB-to-RS-232C adapter and the original QV-LINK 2.6E transfer application enabled acquisition of eight photographs from the camera's internal memory in four formats: CAM, BMP, TIFF and JPEG. The report documents the recovery of a malfunctioning virtual machine, the resolution of a USB automatic-connection failure, and a low-battery warning followed by power loss after image transfer. Comparison of the image exports found that all eight BMP/TIFF pairs contained identical decoded RGB pixel values, whereas JPEG exports exhibited differences. The findings inform the continued operation of early digital cameras and the preservation of the images they produce.

**Keywords:** digital camera, QV-70, RS-232C, virtualisation, image preservation, digital archives

This independent case study concerns one QV-70 unit. It is not an official publication of CASIO, BUFFALO or VMware. Manufacturer specifications, observations and untested hypotheses are distinguished throughout.

## 1. Background and objectives

Digital cameras serve both as instruments of photographic expression and as tools for recording the state of objects and environments. During middle school, the author regularly used a CASIO compact camera to document exhibits at museums and aquariums; some of the resulting photographs remain in use as computer wallpapers. This experience motivated an interest in the relatively impersonal rendering of early digital images, in which the recording of physical subjects takes precedence over flattering or aesthetically enhanced depiction.

In late 2026, the black version of the compact digital camera with an inward-facing camera, *Emote* (Japanese product name: インカメラ付きコンパクトデジタルカメラ Emote; JAN: 4570198789453), distributed by YELL Co., Ltd., was purchased from a second-hand store for ¥550. Its packaging specifies an image resolution of 640 × 480 pixels, 4 MB of internal memory and a 2.4-inch display. The resulting images appeared substantially cleaner than the early digital photographs sought for this investigation. Although the camera offered both an inward-facing camera for self-portraits and an outward-facing camera for ordinary photography, the field of view appeared narrow, and no method of retrieving images stored in its internal memory was established.

By contrast, the *DIGITAL CAMERA DXSi* (hereafter DXSi; JAN: 4580161990403), distributed by Y.S.N Co., Ltd. and previously purchased for ¥330, is listed on its packaging as having a maximum resolution of 100,000 pixels and a CMOS image sensor. Its images could be transferred using Windows XP and exhibited visible streaks at low resolution. Whether the streaks originated from fluctuations in battery voltage remains untested. The product names, distributors and stated specifications for both cameras are based on the original packaging held by the author. The named distributors are not necessarily the actual manufacturers; the OEMs have not been identified.

These observations informed the selection of an early digital camera that could both produce low-resolution images and display them on a built-in LCD. Examples from early toy cameras, the QV-10 and the QV-11 were considered before choosing a QV-70 offered with its connection cables.

A secondary motivation was the reported rise in memory-product prices during 2026, associated in part with demand from AI-related data centres. A camera requiring no external memory card offered an alternative approach to image storage. The investigation does not, however, establish an economic advantage once the adapter cost and time required for environment reconstruction are considered.

The objectives were (1) to establish a working image-acquisition route on contemporary hardware, (2) to document the failures encountered and the recovery procedures, and (3) to compare the acquired files and evaluate preservation options in terms of image format, decoded pixel values and metadata.

## 2. Study object and materials

The subject of the study was a second-hand CASIO QV-70 purchased on Mercari for ¥2,780. The package included the camera, a CASIO-branded serial PC cable, a dedicated video cable with a yellow RCA connector and a soft case. Batteries were also received despite their stated exclusion from the listing. The seller had verified power, LCD display and shutter operation, but had not tested the cables.

After receipt, both image capture and serial image transfer were confirmed, and the buyer rating was submitted. The video cable remains untested.

The materials used in this report include the manufacturer's instruction manual, contemporary reporting on the model's release, the adapter's driver documentation, technical documentation for the virtualisation software, the actual session logs, and 32 output files derived from eight photographs. The following sections first describe the camera and then establish the acquisition environment and recovery procedure.

## 3. Historical context and specifications

The QV-10 appeared in 1995 and helped popularise consumer digital cameras that let owners inspect a picture immediately on a built-in LCD. The QV-70 was announced on August 21, 1997, and released on August 23. It inherited the QV-11’s basic specifications and was the first QV camera with an optical viewfinder, allowing the LCD to be switched off to save power. Its volume and weight were approximately 67% and 88% of the QV-11’s, respectively, according to contemporary reporting by PC Watch. It is part of the early QV lineage, but I have not established whether its circuit board is identical to that of a QV-10 or QV-11, or why CASIO made particular manufacturing decisions.

Table 1 summarises manufacturer specifications from the Japanese instruction manual (pp. 90–92) and contemporary reporting. The launch list price in Japan was ¥38,000. The total pixel count of the CCD (charge-coupled device) sensor, 250,000, should be distinguished from the 76,800 pixels in an exported image.

| Item | Specification |
|---|---|
| Sensor | 1/5-inch CCD, 250,000 total pixels |
| Computer output | 320×240, 76,800 pixels, 4:3 |
| Storage | 2 MB internal flash, up to 96 images, JPEG-based recording |
| Lens | 5.2 mm f/2.8, fixed focus, normal/macro switch |
| Aperture | Manual selection between f/2.8 and f/8 |
| Focus range | f/2.8: 0.6–3 m normal, 12–14 cm macro; f/8: 0.4 m to infinity normal, 10–18 cm macro |
| Metering/exposure | CCD-based centre-weighted TTL metering, aperture-priority AE, ±2 EV in 0.25 EV increments |
| Shutter | Electronic, 1/8–1/4000 sec, automatically controlled |
| White balance | Automatic |
| Self-timer | 10 seconds |
| LCD | 1.8-inch colour TFT, manufacturer-rated 61,380 pixels |
| Connections | DIGITAL terminal, NTSC composite video output, external power input |
| Power | Three AA alkaline or lithium primary cells, or specified AC adapter |
| Dimensions/weight | 103×66×34 mm; around 150 g without batteries |

The camera uses a fixed-focus lens; it has neither autofocus (automatic adjustment of focus to subject distance) nor optical zoom during image capture. The ZOOM button enlarges the displayed image in playback mode, while the plus/minus buttons adjust exposure during capture. The f/8 aperture provides a greater depth of field than f/2.8, meaning that a wider range of distances appears acceptably sharp. The aperture must be chosen with reference to the supported subject distances and light warnings. Because the effective sensor dimensions and field of view have not been measured, a precise 35 mm-equivalent focal length is not provided. Unlike the QV-10 and QV-11, the QV-70 has a non-rotating lens assembly.

## 4. Experimental environment and connection architecture

The QV-70 stores photographs in internal flash memory rather than on a removable card. Its computer connection uses RS-232C, a serial communication standard widely used at the time of its introduction. Contemporary computers often lack a compatible serial port, and the original transfer application was developed for older operating systems. Accordingly, the experimental setup used a USB-to-RS-232C adapter, Windows 11 as the host operating system (running on the physical computer), and Windows XP as the guest operating system (running inside a virtual machine). Table 2 lists the equipment and software.

| Item | Environment used |
|---|---|
| Host | Windows 11 x64, AMD Ryzen 7 9700X, 32 GB RAM, RTX 5060 Ti 16 GB |
| Virtualisation | VMware Workstation (the screen reported hardware compatibility with Workstation 17.5 or later; exact application build was not recorded) |
| Guest | Windows XP Professional, 4 GB RAM, 1 vCPU, 40 GB IDE virtual disk |
| Camera cable | CASIO-branded PC serial cable with a 9-pin D-sub connector; exact model not confirmed. The manual lists QC-1D for IBM PC/AT compatibles |
| USB adapter | BUFFALO BSUSRC0705BS/N, 0.5 m, RS-232C, FTDI FT231X family |
| XP driver | BUFFALO BSUSRC07 Ver. 2.08.24, bsusrc07-2.08.24.exe |
| Transfer application | QV-LINK 2.6E from the 1998 LK-12S CD-ROM |
| Port | COM3 in this setup; other systems may assign a different number |
| Power | Three AA batteries; the manufacturer also recommends a specified AC adapter for extended communications |

The connection architecture is shown below. USB passthrough is a VMware function that assigns a physically connected USB device to the guest operating system. RS-232C and TTL-level USB UART interfaces have different electrical specifications and are not interchangeable. The yellow RCA connector carries composite video and is separate from the serial image-file transfer route.

```mermaid
flowchart LR
  Q["QV-70 DIGITAL terminal"] --> C["CASIO PC cable"]
  C --> U["USB–RS-232C adapter"]
  U --> W["Windows 11 / VMware USB passthrough"]
  W --> X["XP: USB Serial Port (COM3)"]
  X --> L["QV-LINK 2.6E"]
  L --> F["CAM / BMP / TIFF / JPEG"]
  F --> S["Shared folder → host"]
```

Windows XP is an unsupported OS. Keep the guest offline and use drivers and applications from sources you trust. Check downloaded files on the host before transferring them. No third-party installers, OS images, CD images or product keys are redistributed in this repository.

## 5. Image-acquisition procedure

The procedure below assumes that a Windows XP virtual machine can be started. It covers driver installation, application configuration and the verified image export workflow. Recovery from startup failures and automatic USB-connection failures is discussed in Section 6.

### 5.1 Start XP and prepare the files

Use an existing XP installation or legitimate installation media. If the VM starts normally, skip the VM recovery section below. VMware Tools shared folders make it easier to move installers and exported photographs between guest and host.

1. Obtain and extract [BUFFALO's BSUSRC07 driver Ver. 2.08.24](https://www.buffalo.jp/support/download/detail/?dl_contents_id=62339).
2. Copy the extracted `CDM 2.08.24 WHQL Certified` directory into the XP guest.
3. Obtain the QV-LINK 2.6 LK-12S CD. The copy used was located at [Internet Archive](https://archive.org/details/casioqvlink2.6lk12s1998); check rights and terms before use. Mount the ISO in the VM's virtual CD/DVD drive.
4. Run the CD's `SETUP.EXE` inside XP and install QV-LINK. Using XP also avoids issues with older installers that cannot run under modern 64-bit Windows.

### 5.2 Pass the USB adapter through to XP

Plug the adapter into the host. In VMware choose **VM → Removable Devices → Future Devices USB HS SERIAL CONVERTER → Connect (Disconnect from host)**. The precise displayed device name can vary. The host and guest do not simultaneously own the same passed-through USB device.

In XP's Found New Hardware Wizard, decline Windows Update and choose to install from a specified location. Point the wizard at the extracted driver folder. Two devices are installed in succession: USB Serial Converter and USB Serial Port. Complete the wizard for both. They were recognised successfully on this unit.

Open Run inside XP and execute `devmgmt.msc`. Under Ports (COM & LPT), look for USB Serial Port (COM3). If Windows assigns a different COM number, use that number in the next step.

### 5.3 Export the pictures with QV-LINK

1. Connect the camera to its PC cable and switch it to PLAY with a reliable power source.
2. Launch QV-LINK. Under File → Preferences, select the detected COM port (COM3 here) and run the communication test.
3. Open the camera album and retrieve thumbnails.
4. Open the batch **Back Up Camera Images** dialog. Select a destination in Folder/Drives; use New Album if required. Select CAM as Image Format and click OK.
5. Repeat for the desired derivatives—BMP, TIFF and JPEG. All eight images were successfully exported in each format. Use consistent base filenames where the dialog permits, distinguished by their extensions.
6. Open the exported files and verify their contents and count before deleting anything from the camera.

Do not unplug the cable, turn the camera off, or change its REC/PLAY switch during communication. Replace weak batteries before starting. A memory reset is not part of normal transfer and could destroy data.

### 5.4 Copy to Windows 11

An example local path inside XP is `C:\QV70_CAM`. If the VMware shared folder is named Downloads, open `\\vmware-host\Shared Folders\Downloads` in XP's Explorer. Copy the exported files there; they will appear in the corresponding host directory. If the old QV-LINK dialog cannot handle UNC paths, export to a local guest folder first. Desktop shortcuts to both folders are useful.

Organise the host's photographs by shooting date and keep installers separate from image data. Eject a mounted virtual ISO before moving it. Back up the complete VM directory after a full guest shutdown.

## 6. Observed failures and recovery results

During reconstruction of the environment described in Section 5, failures occurred at virtual-machine startup and at USB-device reconnection. A separate power warning and shutdown were observed on the camera after image transfer. The observations and recovery results are presented in chronological order.

### 6.1 Virtual-machine startup failure

The virtual machine was initially in a suspended state, meaning that its previous execution state had been saved for later resumption. On attempting to resume it, VMware reported that it could not open the VMCI kernel device, that DevicePowerOn failed, and that the host did not meet the VMFeature graphics requirement. VMCI is a virtual device associated with communication between host and guest. The relevant host-side services were examined first.

The relevant Windows background services were checked and started from an elevated PowerShell session on the host. Each command was executed individually, excluding the prompt and any printed output.

```powershell
sc.exe query vmci
sc.exe query VMAuthdService
sc.exe query VMUSBArbService
sc.exe start vmci
sc.exe start VMAuthdService
sc.exe start VMUSBArbService
```

VMCI was initially stopped and switched to RUNNING after starting it. VMAuthdService had stopped with exit code 1067; VMUSBArbService had also stopped. Both subsequently reached RUNNING. Pasting the PowerShell prompt and its previous output back into the shell produced a ParserError; only the commands themselves belong in the shell.

Starting the services was not enough to restore the VM. During an attempted edit of the VMX file, which stores virtual-machine configuration settings, VMware also reported that the configuration file was corrupt. This failure demonstrates the importance of retaining a backup and preserving the configuration file's encoding.

Eventually, after closing VMware and creating a backup, the following entries were changed:

```ini
vmci0.present = "FALSE"
mks.enable3d = "FALSE"
checkpoint.vmState = ""
```

The associated suspended-state file (.vmss) was renamed as a backup rather than deleted, and the guest then booted normally. Discarding a suspended state can lose work that was not saved to disk. Do not delete virtual disks (.vmdk) or snapshot files. Back up first. The individual contribution of each change was not isolated; disabling VMCI and 3D graphics may affect normal VM features, so these changes are not a blanket setup recommendation.

### 6.2 USB-device recognition failure after VM restart

The guest driver had worked, yet the communication test failed after starting XP again. Manually connecting the adapter in VMware's Removable Devices menu immediately restored communication. At that point the serial cable was demonstrably functional.

A persistent connection rule through VMware's device-selection dialog was considered, but neither the selection dialog nor a Forget Connection Rule entry was available in the observed interface.

### 6.3 Identify the USB adapter and add automatic connection

Read the VM log from the host PowerShell, replacing the path with that of your own VM:

```powershell
Select-String -Path 'C:\Virtual Machines\Windows XP Professional\vmware.log' -Pattern 'USB: Found device' | Select-Object -Last 30
```

The relevant device information was as follows (unique device identifiers removed):

```text
name:Future\ Devices\ USB\ HS\ SERIAL\ CONVERTER
vid:0403 pid:6015 speed:full family:vendor
```

A USB vendor ID (VID) identifies the vendor, while a product ID (PID) distinguishes a device type. The log identified the adapter as vendor ID 0403 and product ID 6015. With the VM fully shut down and a backup taken, the following was added to its VMX (use an available device index):

```ini
usb.autoConnect.device0 = "vid:0403 pid:6015 autoclean:0"
```

The autoclean option preserves the rule even when the device is absent. Since VID/PID identifies a type of device rather than an individual adapter, use care if more than one identical device is attached. The included [PowerShell helper](../scripts/setup-usb-autoconnect.ps1) has been made more conservative about conflicting rules and backups. It serves the same purpose as the original interactive command, but the revised helper itself has not been run on the actual Windows machine.

After fully shutting down the guest and closing Workstation, run the helper from the repository root in host PowerShell. First preview the change; add `-Apply` only after reviewing it. The helper refuses to edit a configuration with other existing automatic connection rules.

```powershell
.\scripts\setup-usb-autoconnect.ps1 -VmxPath 'C:\Virtual Machines\Windows XP Professional\Windows XP Professional.vmx'
```

```powershell
.\scripts\setup-usb-autoconnect.ps1 -VmxPath 'C:\Virtual Machines\Windows XP Professional\Windows XP Professional.vmx' -Apply
```

The [read-only diagnostic helper](../scripts/diagnose-vmware.ps1) accepts the same `-VmxPath` argument and reports the relevant services and log excerpts. These new helper scripts have not been tested on a Windows machine.

### 6.4 Automatic connection failure associated with the USB Arbitration Service

After rebooting the guest, the adapter still did not connect. Inspection of the VMX and log returned:

```text
usb.autoConnect.device0 = "vid:0403 pid:6015 autoclean:0"
vmx DICT usb.autoConnect.device0 = "vid:0403 pid:6015 autoclean:0"
vmx USB: Search for USB devices to connect (vid:0403 pid:6015).
vmx USBArbLib: OUT SET_AUTO_CONNECT: Not connected to arbitrator, autoconnect(0) ...
```

The VM had read the rule and attempted to locate the adapter, but it had not established communication with VMware's USB Arbitration Service (VMUSBArbService). Whether the service was stopped or simply not ready at that moment was not determined.

After shutting down all VMs and closing Workstation, the following command was executed as **one line in an elevated host PowerShell**:

```powershell
Set-Service -Name VMUSBArbService -StartupType Automatic -ErrorAction Stop; Restart-Service -Name VMUSBArbService -ErrorAction Stop; (Get-Service VMUSBArbService).WaitForStatus('Running','00:00:15'); Get-Service VMUSBArbService | Format-Table Name,Status,StartType
```

```text
Name             Status StartType
----             ------ ---------
VMUSBArbService  Running Automatic
```

With the adapter still plugged in, the Windows XP guest was restarted. The QV-LINK communication test succeeded without manual connection of the adapter. Persistence across a complete Windows host reboot and behaviour with multiple identical adapters have not yet been verified.

### 6.5 Battery warning and power loss following image transfer

**Observation.** Immediately after an image-transfer session, a red warning symbol appeared on the camera's LCD and the camera powered off. It operated again after being switched on. Testing the removed batteries with a meter suggested that they still had substantial charge. However, individual voltage readings, battery chemistry and usage history, the measurement load and the voltage at the moment of shutdown were not recorded. The measurement therefore does not establish the remaining battery capacity quantitatively.

**Comparison with manufacturer documentation.** The [Japanese QV-70 instruction manual](https://support.casio.jp/manualfile.php?cid=001002009) (p. 30) describes the low-battery indicator appearing at the lower centre of the LCD and the operation indicator flashing orange. Page 46 further explains that during communication through the DIGITAL terminal the camera is configured to shut down sooner than during ordinary operation, in order to prevent communication errors. Use of the optional specified AC adapter is recommended for data communication. The [English instruction manual](https://support.casio.com/pdf/001/qv70.pdf) (p. 30) describes the same earlier shutdown behaviour.

**Interpretation.** The documented behaviour is consistent with the observed shutdown after transfer and subsequent successful restart. A battery's terminal voltage can fall under load as a result of internal resistance and related effects, then partially recover after the load is removed. A satisfactory static meter reading therefore does not exclude transient voltage sag during operation. The communication-specific shutdown protection may also have contributed to an earlier power cutoff than would occur in normal use. The actual load at the end of transfer, cutoff voltage, precise warning type and condition of the camera's power circuitry were not measured; the cause cannot be established conclusively. Poor battery-terminal contact and age-related component degradation have not been ruled out.

**Operational implications.** Batteries that have triggered a warning should not be used for further transfers. With the camera powered off, all three batteries should be replaced together using fresh cells of a supported type, or the specified AC adapter should be used. The power supply should be checked before transfer, and neither batteries nor the external power connector should be removed during active processing. Successfully recorded images are retained in flash memory even when batteries are removed, but interruption during a write operation may corrupt data.

## 7. Image-format comparison and measurement results

Following successful image acquisition, the same eight photographs were exported in CAM, BMP, TIFF and JPEG, yielding 32 files. CAM is CASIO's proprietary format, whereas BMP, TIFF and JPEG are more widely supported image formats. The original encoded files were kept unchanged. The BMP, TIFF and JPEG files were decoded using Pillow, a Python image-processing library, and examined for dimensions, RGB pixel values, file size and metadata. All were 320×240 RGB images. RGB represents colour through red, green and blue components. Table 3 presents file sizes for the first photograph and the purpose of each format.

| Format | First image size | Purpose |
|---|---:|---|
| CAM | 26,456 B | CASIO proprietary transfer/archive original |
| BMP | 230,454 B | Export without additional lossy compression |
| TIFF | 230,604 B | Same (uncompressed in this output) |
| JPEG | 17,000 B | Viewing and sharing; re-encoding introduced pixel differences |

The decoded RGB pixel values were identical in all eight BMP/TIFF pairs. Differences were observed in every corresponding JPEG/BMP pair. Mean absolute error (MAE), defined as the average absolute difference between corresponding pixel values, ranged from approximately 1.85 to 4.23 per colour channel on the 8-bit 0–255 scale. These results describe differences between QV-LINK exports, rather than deviations from unprocessed CCD sensor signals.

The [CSV with all eight measurements](../data/measurements.csv) and [analysis script](../scripts/analyze-images.py) are provided. The actual photos and CAM originals have been excluded from the publication-ready package because they show private indoor settings and people. Future tests can use publicly shareable subjects.

To reproduce the comparison with a directory or ZIP containing all four formats for each matching QV70_### basename, run:

```bash
python -m pip install -r requirements.txt
python scripts/analyze-images.py /path/to/exports.zip results.csv
```

The script refuses to overwrite an existing CSV.

### 7.1 EXIF and capture time

The Exchangeable Image File Format (EXIF) standard provides a means of embedding capture information such as camera model, exposure parameters and capture date in image files. The headers and metadata (information accompanying the image) of the exports were examined to determine whether capture information could be preserved alongside the pixels.

- All eight JPEGs had zero EXIF tags; a JFIF header was present.
- TIFFs had 14 structural tags including dimensions, bit depth, strip offsets and 72 dpi, but no capture date, camera model or exposure information.
- No EXIF was found in the BMP files.
- The CAM files begin with the bytes `07 20 4D 4D`; each header contains the ASCII string `QV-10 series`. No EXIF signature was found. The proprietary fields have not been fully decoded. The string does not establish that the circuit board or sensor is identical to the QV-10.
- ZIP entry modification timestamps ran from 2027-01-01 19:30:36 to 19:33:18 (recorded local time). They follow the export order by format and refer to saving/transfer activity, not shutter release times.

The EXIF standard was established in 1995. Early QV cameras used the proprietary CAM format, so contemporary EXIF-based workflows do not necessarily apply to this model. The Japanese QV-70 manual does not list a clock or date/time-setting feature. Recovery of precise capture times from the camera files has not been demonstrated.

A preservation strategy based on these findings is to retain CAM files unchanged, keep either BMP or TIFF as an analysis derivative, and use JPEG for everyday viewing. If adding metadata later with a tool such as ExifTool, enter only known maker/model/date information. Do not record export times as if they were original capture times.

## 8. Discussion of image rendering

The photographed subjects included books, a calendar, a desk and a kitchen. The images exhibited visible chromatic noise in darker areas, coloured fringes around small lettering, clipped highlights, soft edges and relatively flat-looking skin tones. In qualitative terms, the appearance resembled still frames from older video recordings rather than the highly processed output of a modern smartphone. These characteristics represent visual observations, not quantitative measurements of optical or colour performance.

These samples were transferred digitally through the serial connection; no analog video capture was involved. The observed artifacts therefore do not require an extra analog capture stage. However, the individual contributions of the CCD, optics, exposure, internal processing and QV-LINK decoding have not been isolated. Neither battery voltage nor a hardware fault has been established as the cause.

## 9. Alternative acquisition routes and future work

Although serial communication through a virtual machine was demonstrated successfully, it is not necessarily the only available means of acquiring images. The following alternatives and comparative experiments remain subjects for further investigation.

- **Dedicated floppy drive:** the FD-10 / FD-10v described in the manual (Japanese pp. 82–83) supports a dedicated connection cable, MS-DOS-formatted 3.5-inch 2DD/2HD disks and CAM files. A normal USB floppy drive cannot simply be connected directly to the camera. This route has not been tested.
- **Composite video:** the yellow RCA cable and a compatible NTSC capture device can capture played-back photographs. The manual limits television viewing to previously recorded images; this is not evidence of native video recording or a live camera feed. Additional colour bleeding and capture artefacts are future tests.
- **Direct transfer on modern hosts:** libgphoto2's Casio protocol documentation and projects such as WebQV offer other approaches. Compatibility with the QV-70 and this particular adapter has not been verified. XP is one working method, not necessarily the only one.
- Shoot matching scenes with the QV-70, DXSi and a modern iPhone, separating the effects of optics, exposure, field of view, compression and analog conversion.
- Conduct the comparative photography experiment exclusively at [Tobu World Square](https://www.tobuws.co.jp/) in Nikko, Tochigi. Its 1:25-scale architectural models are displayed outdoors, allowing photographs to incorporate natural lighting, shadows and the real sky. Indoor venues are excluded from the present study because artificial lighting and exhibition backgrounds may provide visual cues that reveal the miniature nature of the subjects. Photograph the same models with the QV-70 and a modern camera from comparable viewpoints and under comparable lighting conditions to examine whether the loss of fine detail at low resolution makes miniatures harder to distinguish from full-scale scenes. This experiment has not yet been conducted.
- Investigate an iPhone camera processing pipeline based on controlled comparisons of public, non-private samples, including colour, resolution, clipping, fringing and noise. A simple retro filter should not be assumed to reproduce the original imaging chain perfectly.

## 10. Conclusion

The reconstruction of a working acquisition environment demonstrated that photographs from a CASIO QV-70 released in 1997 can be retrieved on contemporary hardware by means of a Windows XP virtual machine and a USB-to-RS-232C adapter. Both the virtual-machine startup failure and the USB automatic-connection failure were overcome in the tested environment. The battery warning after transfer was consistent with the manufacturer's description of earlier shutdown during communication, although the actual voltage behaviour was not measured. The export comparison supports retaining the CAM original, a BMP or TIFF derivative for analysis, and JPEG for viewing. Further work is required to investigate controlled power-supply conditions, compare composite-video capture with digital transfer, and assess additional publicly shareable samples.

## 11. References and software locations

- Original packaging of the black *Emote* compact digital camera with an inward-facing camera and the *DIGITAL CAMERA DXSi*, held by the author (primary evidence for product names, JAN codes, distributors and stated specifications).
- [YELL Co., Ltd.: Company profile](https://yell-world.jp/company/)
- [Y.S.N Co., Ltd.: Company profile](https://www.y-s-n.co.jp/profile/)

- [CASIO QV-70 Japanese manual](https://support.casio.jp/manualfile.php?cid=001002009) — battery and warning indications pp. 30 and 46, connections pp. 80–83, and specifications pp. 90–92.
- [CASIO QV-70 Owner's Manual (English)](https://support.casio.com/pdf/001/qv70.pdf)
- [PC Watch: QV-70 with optical viewfinder (August 21, 1997, Japanese)](https://pc.watch.impress.co.jp/docs/article/970821/casio.htm)
- [BUFFALO BSUSRC07 XP driver Ver. 2.08.24](https://www.buffalo.jp/support/download/detail/?dl_contents_id=62339)
- [QV-Link 2.6 LK-12S (archive location)](https://archive.org/details/casioqvlink2.6lk12s1998)
- [Broadcom Community: Automatically connecting USB devices at virtual machine power on](https://community.broadcom.com/vmware-cloud-foundation/blogs/jahnin-rajamoni/2026/12/02/automatically-connecting-usb-devices-at-virtual-machine-power-on)
- [Broadcom Community: USB Arbitration Service fails to start](https://community.broadcom.com/vmware-cloud-foundation/blogs/jahnin-rajamoni/2026/12/04/vmware-usb-arbitration-service-fails-to-start-in-vmware-workstation)
- [UK National Archives PRONOM: Casio QV CAM (fmt/1772)](https://pronom.nationalarchives.gov.uk/fmt/1772)
- [CIPA: Overview of EXIF 3.0 (English)](https://www.cipa.jp/std/documents/e/Exif3.0-Overview_E.pdf)
- [libgphoto2: Casio serial protocol](https://github.com/gphoto/libgphoto2/tree/master/camlibs/casio)
- [QV-100 Windows 11 transfer / WebQV (independent experiment, Japanese)](https://darekasan-net.hatenablog.com/entry/2025/03/12/214851)
- [Digital Camera Watch: memory-card price revisions (January 6, 2026, Japanese)](https://dc.watch.impress.co.jp/docs/news/2075941.html)

This account has been reconstructed from actual session logs, the QV-70 manual and measurements of eight images. Generalised paths and revised helper scripts are labelled as such, and untested alternatives are kept separate from the confirmed results. This is a public repository; source photographs and personally identifying information have been excluded.

## Addendum: Direct import and EXIF verification on Windows 11 (January 3, 2027)

On January 3, 2027, the user imported three photographs directly from a physical QV-70 on Windows 11 with v0.5.0. All three resulting PNG files were independently inspected and contained the expected maker/model, dimensions, optical specifications, software version, per-image import timestamps and time-zone offsets (UTC+09:00). The timestamps were seven seconds apart, and all three files explicitly identified import time as a substitute for the unknown original capture time.

Direct acquisition on a modern host, listed as unverified in the original report, has now been demonstrated using QV70 Studio. This test verifies acquisition and EXIF output, not recovery of the original exposure settings or capture time. Optical specifications in the EXIF reflect known model specifications rather than per-shot measurements. Only the validation results are published, not the original photographs. See the [technical guide](../app/README.md).
