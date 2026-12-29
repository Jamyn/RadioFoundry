<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 The RadioFoundry Authors -->

# AnyTone AT-D578UV `.rdt`: what is claimed

The files are named without their common beginning `anytone-rdt-d578uv-` here. "Section" means a section of `deviations.md`.

## The claim

Files saved by the three CPS builds in `sources.md`, for the model D578UV, with the options that were tried, are read rightly by the frozen decoder (`decode.py` with `layout.json`), for the fields that the held-back check compared, and for the values and numbers of records that were tried.

The held-back check ran once, on the second set of held-back samples, with the files that the tag `anytone-rdt-d578uv-layout-frozen-2` has. The reports are `check-result-main.txt`, `-second.txt` and `-control.txt`:

| Build | Samples | Values compared | Wrong | Unknown | Not compared |
|---|---|---|---|---|---|
| main | 36 | 661,444 | 0 | 5,618 | 61,069 |
| second | 12 | 215,009 | 0 | 1,831 | 19,869 |
| control | 12 | 215,009 | 0 | 1,831 | 19,869 |

The 12 samples of the second and of the control build are the same files as 12 of the main build, byte for byte.

## What belongs to the claim

- **It is the second attempt.** The first set of held-back samples was opened after the first freeze, but its table of expected values couldn't be made, and the check wasn't run on it. That set became open samples, the layout, the decoder and the check were corrected with it, all were frozen again, and a second set with new seeds was made (section 17, `later.md`).
- Open samples were added twice after the first round of the derivation (sections 11 and 12).
- The decoder and the rules of the check were both corrected with the same open samples. So only the held-back samples speak for them, not the open ones.
- **Encryption Code:** a key of fewer than four digits is filled up with zeros before it is compared. The file doesn't keep whether `432` or `0432` was typed (section 10).
- A long key that is greyed out is expected as the window shows it (section 13).
- Where the window and the export differ, each is compared with its own part of the decoder's output (section 16).
- **Two pictures were set aside**, both for Channel: Talk Around(Simplex), in `fresh-random-14` and `fresh-random-20`, line 30, because the record shows that the field changed before the picture was taken (section 18).
- One number of `fresh-random-03` was drawn again, because the CPS refuses it (section 19).

## Fields without a result

**Not checked**, because the held-back samples have fewer than two different values of them. In all three builds:

5Tone information: number of records. AM/FM: AM Work Channel. APRS: number of records, place, and columns 44, 45, 56 and 63 of its export. Channel: columns 28 and 34. GPSRoaming: number of records. Hot Key: Content. HotKey_HotKey: number of records, column 9. HotKey_QuickCall: number of records, column 2. Other: Language. ScanList: column 5.

In the second and the control build also: AM/FM: AM VFO/MEM, AM/FM Function, Am SqLevel, AmOffset. Alarm Setting: Analog Alarm Time[s]. Frequency Mode, with its number and range. Power Save: Auto Shutdown.

**Unknown, not solved.** The layout says "unknown" for Other: Language and for column 63 of the APRS export. For other fields it says so under a condition that it names. All 492 conditions are in `layout.json` under `unknown_when`, and `output.md` has them in words. In the held-back samples of the main build this came up in:

| Field | Values | Samples |
|---|---|---|
| Channel, column 28 | 4,719 | 36 |
| HotKey_HotKey, column 6 | 561 | 36 |
| ScanList, column 5 | 260 | 36 |
| APRS, column 63 | 36 | 36 |
| Other: Language | 36 | 36 |
| Channel: Squelch Mode | 4 | 4 |
| AM Air: Name | 1 | 1 |
| Contact/Talk Groups: Call Alert | 1 | 1 |

**Not compared**, because nothing that the CPS gave back shows the value. The reports name each field with its reason. Most of it are 13 fields of a channel that the export doesn't have. They were compared only for the channels whose window was opened again, and not for the other 4,631 of the main build: AES Digital Encryption, ARC4 Encryption Code, Analog APRS Report Freq, BT Hands Free, Compander, Custom Scrambler, Digital Encryption, Extend Encryption Type, Multiple key, Random key, SMS Forbid, Scrambler Set, TX Interrupt. The same goes for two fields of a scan list, Digi Group Hold Times and Digi Pri Hold Times.

**Inserted records:** no held-back sample has one (section 19).

## Not claimed

- Anything about a radio. Nothing here was tested on an AnyTone radio.
- That a file written by another program is accepted by the CPS or by a radio.
- Other models, other versions of the CPS, other code pages.
- That the file tells the version of the CPS, or the model D578UV from D578UVII. It doesn't.
- That a place whose meaning is unknown doesn't matter.
- Anything about RadioFoundry's own reader from this check alone. It is written later, from the frozen layout, and compared with the frozen decoder by itself (section 9).
