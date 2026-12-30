<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 The RadioFoundry Authors -->

# AnyTone AT-D578UV `.rdt`: what is claimed

The files are named without their common beginning `anytone-rdt-d578uv-` here. "Section" means a section of `deviations.md`.

## The result

**By the locked plan the held-back check is not passed.** In the 36 held-back samples of the main build, two values differ from what an opened window of the CPS shows. Both are the tick of one box, Channel: Talk Around(Simplex). For both, the file and the CPS's own export have the value that the decoder gives. No value of an export differs in any build, and in the 12 samples of the second and of the control build nothing differs in the exports and the opened windows.

**In windows that weren't opened, more would differ.** The held-back samples of the main build have 1,108 channels with Talk Around(Simplex) and Reverse both `On`, those of the second and of the control build 362 each. For them the check expected a tick in the window, by a rule made from the export, and counted the decoder's tick as right. The samples made later show that the CPS never shows that tick (section 21). So these values are right for the file and the export, and wrong for the window.

The reports of the check say "PASSED" and "0 wrong", and the message of the tag `anytone-rdt-d578uv-check-result` says "passed". That is so because the check used a rule that was added after the plan was locked (section 18). The rule was written because of the same difference in earlier samples, and its reason was a guess then. So the result doesn't count as passed.

**Why the two values differ** was found out afterwards, with samples made for it (section 21, `tick.md`): the script that made the samples removed the tick itself. It pressed Tab twice before it took the picture, and the CPS clears this box in the window as soon as the focus leaves a frequency field, if the two frequencies of the channel are different. The window had the tick when it was opened, as the file has it. This explains the difference. It doesn't change the result of the check, because the plan makes that picture the judge, and the reason was only found after the samples were opened.

## What the evidence shows

The plan allows a claim only if the check is passed, and has no sentence for a check that isn't. So what follows isn't the claim that the plan provides for. It is a weaker statement about what was seen: every cell of the exports of the held-back samples agrees with the decoder, and the two values that differ have a reason that isn't the decoder's. A passed check would need a third set of held-back samples, with the rule for this box locked before (section 22).

Files saved by the three CPS builds in `sources.md`, for the model D578UV, with the options that were tried, are read rightly by the frozen decoder (`decode.py` with `layout.json`), for the fields that the held-back check compared, and for the values and numbers of records that were tried in the held-back samples.

One field is taken out of this in part: **Channel: Talk Around(Simplex)** is read rightly as the file and the export have it. The window can show it otherwise: always if Reverse is `On` as well, and after the focus has left a frequency field, if the two frequencies are different (section 21).

The held-back check ran once, on the second set of held-back samples, with the files that the tag `anytone-rdt-d578uv-layout-frozen-2` has. The reports are `check-result-main.txt`, `-second.txt` and `-control.txt`:

| Build | Samples | Values compared | Wrong | Unknown | Not compared |
|---|---|---|---|---|---|
| main | 36 | 661,444 | 0 | 5,618 | 61,069 |
| second | 12 | 215,009 | 0 | 1,831 | 19,869 |
| control | 12 | 215,009 | 0 | 1,831 | 19,869 |

The 12 samples of the second and of the control build are the same files as 12 of the main build, byte for byte, so they add no new values.

The column "Wrong" is what the reports have, with the rule of section 18. Without it the main build has 2.

**What the values were compared with**, in the main build, counted before the unknown ones are taken off: 341,355 are cells of exports. 271,511 are fields of a line in the words of the window, which a rule makes from the same line of the export; where the window of the line was opened again, the rule was compared with the picture too. 1,901 are fields of a line that come from its window, and 14,596 are fields that are there once. So about four tenths of the number are the same cells once more, in other words. The rest of the 661,444 values are mostly places of lines, members of lists and numbers of records.

## What belongs to it

- **It is the second attempt.** The first set of held-back samples was opened after the first freeze, but its table of expected values couldn't be made, and the check wasn't run on it. That set became open samples, the layout, the decoder and the check were corrected with it, all were frozen again, and a second set with new seeds was made (section 17, `later.md`).
- Open samples were added twice after the first round of the derivation (sections 11 and 12).
- The decoder and the rules of the check were both corrected with the same open samples. So only the held-back samples speak for them, not the open ones.
- **Encryption Code:** a key of fewer than four digits is filled up with zeros before it is compared. The file doesn't keep whether `432` or `0432` was typed (section 10).
- A long key that is greyed out is expected as the window shows it (section 13).
- Where the window and the export differ, each is compared with its own part of the decoder's output (section 16).
- **The two values that differ** are both of Channel: Talk Around(Simplex), line 1, in `fresh-random-14` (picture `fresh-random-14-30`) and `fresh-random-20` (picture `fresh-random-20-30`). File and export have `On`, the picture of the window that was opened again has no tick. By the plan and section 16 the picture is the judge, so these two values are wrong. The check took the picture before OK instead, by section 18.
  Section 18 supposes that the field changed before the picture was taken. The record only says that the field looked as before OK, so this is an inference. The samples made later bear it out (section 21).
- One number of `fresh-random-03` was drawn again, because the CPS refuses it (section 19), and eleven samples take a later seed than the first one (section 20).

## Fields without a result

**Not checked**, because the held-back samples have fewer than two different values of them. In all three builds:

5Tone information: number of records. AM/FM: AM Work Channel. APRS: number of records, place, and columns 44, 45, 56 and 63 of its export. Channel: columns 28 and 34. GPSRoaming: number of records. Hot Key: Content. HotKey_HotKey: number of records, column 9. HotKey_QuickCall: number of records, column 2. Other: Language. ScanList: column 5.

In the second and the control build also: AM/FM: AM VFO/MEM, AM/FM Function, Am SqLevel, AmOffset. Alarm Setting: Analog Alarm Time[s]. Frequency Mode, with its number and range. Power Save: Auto Shutdown.

**Unknown, not solved.** The layout says "unknown" in every file for four places: Other: Language, and the columns 63 of the APRS export, 28 of Channel and 5 of ScanList. For other fields it says so under a condition that it names. All 492 conditions are in `layout.json` under `unknown_when`, and `output.md` has them in words. In the held-back samples of the main build this came up in:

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

The conditions of those that aren't always unknown, as the layout has them, are these. HotKey_HotKey, column 6 (Call Object TG/DMR ID): a line whose number no channel has; the CPS exports something there that isn't in the file, and the same file was exported in different ways. Squelch Mode: everything but `Carrier` with CTCSS/DCS Decode `Off`. AM Air: Name: line 1, if the file has no record of it. Call Alert: `Ring` for a `Group Call` or `All Call`, `Online Alert` for an `All Call`.

**Not compared**, because nothing that the CPS gave back shows the value. The reports name each field with its reason. Most of it are 13 fields of a channel that the export doesn't have. They were compared only for the channels whose window was opened again, and not for the other 4,631 of the main build: AES Digital Encryption, ARC4 Encryption Code, Analog APRS Report Freq, BT Hands Free, Compander, Custom Scrambler, Digital Encryption, Extend Encryption Type, Multiple key, Random key, SMS Forbid, Scrambler Set, TX Interrupt. The same goes for two fields of a scan list, Digi Group Hold Times and Digi Pri Hold Times.

Lines 4001 and 4002 of Channel (Channel VFO A and B) have fields that no picture of any sample shows. They are read like those of the other lines, which isn't shown by a sample.

**Not looked at by the check**, though `output.md` describes them: `choice`, `list`, `missing_line` and `in_file` of a field that names a line of a list, `header`, `signature`, `unexplained`, the texts of `notes`, and the line 101 of FM and AM Air (`not_exported`). Nothing is claimed about these. The audit compared the headers: RadioIDList has four names in the CPS's export and three in the decoder's output, and HotKey_HotKey, RoamingZone and Zone differ in small things too.

**Inserted records:** no held-back sample has one. In one of them, `fresh-edited-01`, an empty line of Channel was cut and inserted again, and the lines behind it moved (section 20).

## How much the held-back samples cover

| | Held-back samples, main build | The layout describes, from open samples |
|---|---|---|
| Channel | 46 to 211 lines | up to 4,002 |
| Contact/Talk Groups | at most 149 lines | up to 10,000 |
| Digital Contact List | at most 57 lines | up to 20,000 |
| ScanList | at most 12 lines | up to 250 |
| Zone | at most 24 lines | up to 250 |
| ReceiveGroupCallList, RadioIDList | at most 20 lines | up to 250 |
| Friends | at most 1 | up to 6 |
| Frequency Mode | 2 modes | 14 |

What goes beyond the middle column rests on the open samples, for which the layout was made. No held-back sample has a key of Encryption Code with fewer than four digits, so the rule for it wasn't needed there.

## Not claimed

- Anything about a radio. Nothing here was tested on an AnyTone radio.
- That a file written by another program is accepted by the CPS or by a radio.
- Other models, other versions of the CPS, other code pages.
- That the file tells the version of the CPS, or the model D578UV from D578UVII. It doesn't.
- That a place whose meaning is unknown doesn't matter.
- Anything about RadioFoundry's own reader from this check alone. It is written later, from the frozen layout, and compared with the frozen decoder by itself (section 9).
