<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 The RadioFoundry Authors -->

# What `anytone-rdt-d578uv-decode.py` writes

```
python3 anytone-rdt-d578uv-decode.py LAYOUT.json FILE.rdt OUT.json
```

The script reads LAYOUT.json and FILE.rdt and nothing else. OUT.json is one JSON object in UTF-8. Two runs with the same files write the same bytes. Every value of `fields` and every line of a list or table stands in a row of its own, so a long list can be looked at with a text editor.

The time and the memory grow in step with the number of lines. Measured with the samples `long-*`, on a computer with four processors of which one is used:

| lines of digital contacts | size of the file | time | memory | OUT.json |
|---|---|---|---|---|
| 30,017 | 1.6 MB | 2 s | 45 MB | 19 MB |
| 100,000 | 5.1 MB | 5 s | 111 MB | 63 MB |
| 200,000 (short texts) | 5.5 MB | 8 s | 202 MB | 116 MB |
| 300,007 | 16.0 MB | 14 s | 310 MB | 192 MB |
| 500,000 | 23.5 MB | 23 s | 452 MB | 313 MB |
| 500,000 (short texts) | 13.7 MB | 21 s | 462 MB | 290 MB |

The lines of a long list are written one after the other, so a program that reads OUT.json should do the same, or be ready for its size: each line of a list stands in a row of its own.

## Exit codes

| code | meaning | OUT.json |
|---|---|---|
| 0 | the file was read | written |
| 1 | the file is refused; one line on the error output begins with `refused: ` and says why | not written; an older OUT.json at that place isn't touched |
| 2 | wrong number of arguments, or a file can't be opened, or LAYOUT.json isn't JSON | not written |

A check has to look at the exit code first, and should delete an older OUT.json before the call.

A file is refused when: it is shorter than its parts need or has bytes left at the end; its size isn't the one it gives; one of the fixed texts isn't there (another program, model or version); the frequency mode is none of those in the samples; the line numbers of a list don't go up, or one is below 1; a digital contact has a bit set beside the highest bits of its line number that is 0 in all samples (its line number wouldn't be known then); a list with a size isn't filled exactly by its records; a number of letters doesn't fit its text; a text holds a control character; a text is longer than in any sample and the file can be read in more than one way.

## The object

| key | type | content |
|---|---|---|
| `file` | object | `bytes` (number): size of the file. `signature` (list of texts): the fixed texts. `frequency_mode`: `code` (number), `name` (text: the mode as the CPS names it), `range` (the text that the title of the main window has for it, between the first `:` in the brackets and the `]`, exactly: the modes 4 and 5 have a line break in it, `\r\n` in JSON, where the others have a space; all modes of the samples have a range. `null` would mean that no sample shows it) |
| `fields` | object | every field that is there once: `"Window: Field"` -> value. Names are those of the coverage table |
| `lists` | object | every list that grows: name -> `header`, `lines`, sometimes `not_exported` |
| `tables` | object | every table with a fixed number of lines: name -> `header`, `lines` |
| `unexplained` | list | bytes that differ between samples and belong to no field: `at` (part, byte), `value` (hexadecimal) |
| `notes` | list of texts | things in this file that no sample has: a constant byte with another value, a line above the highest one in the samples, a text longer than any seen, and so on. Empty for a file that is like the samples. **A file with a note may be read wrongly at that place.** Of notes of one kind at most 20 are written out; a last one says how many more there are (`... more notes`) |

## What the value of a field is

The value in `fields` of a field that a window shows is **what the window shows when it has just been opened, before any key or click**. The CPS changes some boxes while the focus moves through the window, though nothing was typed. That isn't part of the value: nothing of it is in the file before OK is pressed. The cells of `export` are what the CPS exports. The two can differ; both are given, each for itself.

So a comparison with a window needs a picture that was taken before any key. If a script has pressed Tab first, the window can show something else than `fields` has. This is known for **Channel: Talk Around(Simplex)**: when the focus leaves Receive Frequency, Transmit Frequency or Correct Frequency[Hz] and the two frequencies aren't the same, the CPS takes the tick away.

Two characters can be in a box without being seen: `_` in **APRS: APRS Map Icon** and **APRS: APRS Symbol Table** (the box is too low for its line; pictures `asked4-a15-a`, `-b`), and a tab, in APRS Map Icon (`asked4-a15-e-2`) or in Your Call Sign (`asked4-a15-e-1`). `fields` has the character, as the export does; the picture of such a box is empty, or has a gap.

## What a drop-down with lines of a list shows

A box can name a line that isn't there: it was deleted, it was empty from the beginning, or a line was moved. What the CPS shows then isn't the same for all boxes, and for one box it isn't shown by the samples for every place in which the missing line can be. So each box is known only for the places that samples show for this very box; for the others it is unknown. The places are: **in front** of all lines that are there; **between** two of them; **behind** the last one; or the whole list is **empty** (or, for a box that offers only some lines, none is offered). For boxes that offer only some of the channels, a channel that is there but isn't offered is a case of its own. So is a channel that is there but is no member of the zone, for A Channel and B Channel, which offer the members only.

If the line is there, but has another record on it than when it was chosen (records were moved or inserted, or it was pasted over), `fields` and `export` have the record that is on it now: the file holds only the number of the line. Report Channel 1 to 8, Call Object, A Channel, Contact, the members and the priority channels were seen like this.

| field | `text` is | if the file names a line that isn't there |
|---|---|---|
| Other: Priority Zone A | the name | the first line that is there if the missing line is in front or between; unknown if the missing line is behind. If the list is empty: the box is empty. |
| Other: Priority Zone B | the name | the first line that is there if the missing line is in front or between; unknown if the missing line is behind. If the list is empty: the box is empty. |
| Power-on: Startup Zone A | the name | the first line that is there if the missing line is in front, between or behind. If the list is empty: the box is empty. |
| Power-on: Startup Zone B | the name | the first line that is there if the missing line is in front, between or behind. If the list is empty: the box is empty. |
| Auto repeater: Roaming Zone | the name | the first line that is there if the missing line is between or behind; unknown if the missing line is in front. If the list is empty: the box is empty. |
| Power-on: Startup Channel A | `VFO`, or the name of the channel; it counts the members of the zone | If the zone isn't there, the member with this number of the first line that is there if the missing line is between or behind; unknown if the missing line is in front. If there is no zone at all: `VFO`, whatever member the file names. If the zone has fewer members than this number: `VFO`, and `missing_member` has the number that is in the file |
| Power-on: Startup Channel B | the same | If the zone isn't there, the member with this number of the first line that is there if the missing line is between or behind; unknown if the missing line is in front. If there is no zone at all: `VFO`, whatever member the file names. With fewer members: the same |
| APRS: Report Channel 1 | the name; only digital channels are offered | `Current Channel` if the missing line is between, or if a channel that is there but isn't offered is between; unknown if the missing line is in front or behind, or if a channel that is there but isn't offered is in front or behind. If nothing is offered: unknown. An analog channel counts as not offered. The export has the number that is in the file |
| APRS: Report Channel 2 | the same | `Current Channel` if the missing line is between, or if a channel that is there but isn't offered is between or behind; unknown if the missing line is in front or behind, or if a channel that is there but isn't offered is in front. If nothing is offered: unknown. |
| APRS: Report Channel 3 | the same | `Current Channel` if the missing line is between; unknown if the missing line is in front or behind, or if a channel that is there but isn't offered is in front, between or behind. If nothing is offered: unknown. |
| APRS: Report Channel 4 | the same | `Current Channel` if the missing line is between; unknown if the missing line is in front or behind, or if a channel that is there but isn't offered is in front, between or behind. If nothing is offered: unknown. |
| APRS: Report Channel 5 | the same | `Current Channel` if the missing line is between; unknown if the missing line is in front or behind, or if a channel that is there but isn't offered is in front, between or behind. If nothing is offered: unknown. |
| APRS: Report Channel 6 | the same | `Current Channel` if the missing line is between; unknown if the missing line is in front or behind, or if a channel that is there but isn't offered is in front, between or behind. If nothing is offered: unknown. |
| APRS: Report Channel 7 | the same | `Current Channel` if the missing line is between, or if a channel that is there but isn't offered is between; unknown if the missing line is in front or behind, or if a channel that is there but isn't offered is in front or behind. If nothing is offered: unknown. |
| APRS: Report Channel 8 | the same | `Current Channel` if the missing line is between; unknown if the missing line is in front or behind, or if a channel that is there but isn't offered is in front, between or behind. If nothing is offered: unknown. |
| Alarm Setting: Analog Emergency Channel | the name; only analog channels, without Channel VFO A and B | the first line that is offered if the missing line is between, or if a channel that is there but isn't offered is in front; unknown if the missing line is in front or behind, or if a channel that is there but isn't offered is between or behind. If nothing is offered: the box is empty. |
| Alarm Setting: Digital Emergency Channel | the name; only digital channels, without Channel VFO A and B | the first line that is offered if a channel that is there but isn't offered is between; unknown if the missing line is in front, between or behind, or if a channel that is there but isn't offered is in front or behind. If nothing is offered: the box is empty. When the chosen channel is deleted, the CPS writes the first digital one into the file itself |
| Alarm Setting: Analog Emergency ID | with Analog ENI Type Select `DTMF`: the NUMBER of the line of the DTMF codes. With `None` the box is empty | the first line that is there if the missing line is between; unknown if the missing line is in front or behind. If the list is empty: the box is empty. |
| Alarm Setting: Analog Emergency ID | with `5Tone`: the NUMBER of the line of the 5Tone codes | unknown. If the list is empty: the box is empty. |
| AM/FM: FM Work Channel | the NUMBER of the line | the first line that is there if the missing line is in front; unknown if the missing line is between or behind. If the list is empty: the box is empty. Five pictures (`tick-01-b-entered-21`, `wanted-08-alias-entered-21`, `-amateur-entered-22`, `-d-entered-22`, `-e-entered-21`) show the box with the first line of the list in new codeplugs without line 1. But another tab of Optional Setting had been confirmed before in each of them, and the CPS writes the first line that is there into the file then, though nobody touched the box. So they don't show what the box has for a line that isn't there |
| AM/FM: AM Work Channel | the NUMBER of the line | unknown. If the list is empty: unknown. |
| Work Mode: MEM Zone(A) | the name | the first line that is there if the missing line is in front or between; unknown if the missing line is behind. If the list is empty: the box is empty. When the chosen zone is deleted, the CPS writes the first line that is there into the file itself |
| Work Mode: MEM Zone(B) | the name | the first line that is there if the missing line is in front; unknown if the missing line is between or behind. If the list is empty: the box is empty. The same as for (A) |
| Auto repeater: Auto Repeater(UHF) | `Off`, or the offset frequency as it is exported | unknown. If the list is empty: unknown. |
| Auto repeater: Auto Repeater(VHF) | the same | unknown. If the list is empty: unknown. |
| Channel: ARC4 Encryption Code | `Off`, or the No. that stands on the line | A line without a number (`Off`): `Off` if it is between two lines with a number and its Encryption ID is empty; else unknown. `missing_line` has the line. |
| Channel: AES Digital Encryption | `Off`, or the Encryption Id that stands on the line | A line without a number (`Off`): `Off` if it is between two lines with a number and its Encryption Key is still there; else unknown. `missing_line` has the line. |
| Channel: DTMF ID | the NUMBER of the line in DTMFEncode | unknown. If the list is empty: the box is empty. |
| Channel: 2Tone ID | the NUMBER of the line in 2ToneEncode | unknown. If the list is empty: the box is empty. |
| Channel: 5Tone ID | the NUMBER of the line in 5ToneEncode | unknown. If the list is empty: the box is empty. |
| Channel: 2TONE Decode | the NUMBER of the line in 2Tone decode | the first line that is there for 0 in the file, which is no line at all; unknown if the missing line is in front, between or behind. If the list is empty: the box is empty. |
| Channel: R5toneBot | the NUMBER of the line in 5ToneEncode, or `customize` (100 in the file) | the first line that is there if the missing line is in front, between or behind. If the list is empty: `customize`, for every number (pictures: 9 numbers, from 0 to 99). |
| Channel: R5ToneEot | the same | the first line that is there if the missing line is in front, between or behind. If the list is empty: `customize`, for every number (pictures: 9 numbers, from 0 to 99). |
| Channel: Radio ID | the name | the box is empty if the whole list is empty; unknown if the missing line is in front, between or behind |
| Channel: Scan List | `None`, or the name | `None` if the whole list is empty; unknown if the missing line is in front, between or behind |
| Channel: Receive Group List | `None`, or the name | unknown |
| Scan List: Priority Channel 1 | `Off`, `Current Channel`, or the name of a member | If the missing line is in front: `Off`. If the missing line is between: `Off`. Unknown: the missing line is behind; the whole list is empty; the channel is there but is no member. A channel that is there but is no member of the list: unknown, for the cells too |
| Scan List: Priority Channel 2 | the same | For a missing line: unknown. No member: the same |
| Zone: A Channel | the name | If the missing line is between: the first member, but only where this is also the one with the lowest number and the one with the lowest number above the missing line and the next member behind the missing one, if that is a member, else unknown; if no member is there: the box is empty. Unknown: the missing line is in front; the missing line is behind; the whole list is empty; the channel is there but is no member. The export has empty cells for a missing line |
| Zone: B Channel | the name | If the missing line is in front: the first member, but only where this is also the next member behind the missing one, if that is a member, else unknown; if no member is there: unknown. If the missing line is between: the first member; if no member is there: unknown. If the channel is there but is no member and the file names line 1: the first member; if no member is there: the box is empty. Unknown: the missing line is behind; the whole list is empty; the channel is there but is no member and the file names another line. The export has empty cells for a missing line, and the name of a channel that is there but is no member |
| GPS Roaming: Zone | the name of the zone (the export has its number, counted from 0) | the box is empty if the missing line is in front, between or behind. If the list is empty: the box is empty. |
| Hot Key: Call Object | with Call Type `Digital`: `Off`, or the name of the contact | the box is empty if the missing line is between; unknown if the missing line is in front or behind, or if the whole list is empty |
| Hot Key: Content | with Digi Call Type `Hot Text`: `Off`, or the text of the line of PrefabricatedSMS | If the missing line is between: `Off`. Unknown: the missing line is in front; the missing line is behind; the whole list is empty. The export has the number |
| Hot Key: Content | with `State Information`: `Off`, or the text of the line of HotKey_State | If the missing line is between: `Off`. Unknown: the missing line is in front; the missing line is behind; the whole list is empty. The export has the number |

With "the first line that is there" the value has the `line` of this one. "The first member" is the first one in the order of the members that is there, not the one with the lowest number. The number that is in the file is beside it in each case, known or not, as `missing_line`: `{"unknown": "...", "missing_line": 7}`.

**The cells of an export** are known by the same rule, each for itself:

| list, columns | what the export has for a line that isn't there |
|---|---|
| HotKey_HotKey, `export[4]` "Call Object" | empty if the missing line is between; unknown if the missing line is in front or behind, or if the whole list is empty |
| HotKey_HotKey, `export[5]` "Call Object Call Type" | empty if the missing line is in front or between; unknown if the missing line is behind, or if the whole list is empty |
| HotKey_HotKey, `export[7]` "Digi Call Type" | `-1` if the missing line is in front or between; unknown if the missing line is behind, or if the whole list is empty |
| Channel, `export[9]` "Contact", `export[10]` "Contact Call Type" | empty if the missing line is between, or if the whole list is empty; unknown if the missing line is in front or behind |
| Channel, `export[11]` "Contact TG/DMR ID" | `-1` if the missing line is between, or if the whole list is empty; unknown if the missing line is in front or behind |
| Channel, `export[12]` "Radio ID" | empty if the whole list is empty; unknown if the missing line is in front, between or behind |
| Channel, `export[22]` "Scan List" | `None` if the whole list is empty; unknown if the missing line is in front, between or behind |
| Channel, `export[23]` "Receive Group List" | unknown |
| Zone, `export[2]` "Zone Channel Member", `export[3]` "Zone Channel Member RX Frequency", `export[4]` "Zone Channel Member TX Frequency" | empty for this member if the missing line is between; unknown if the missing line is in front or behind, or if the whole list is empty |
| Zone, `export[5]` "A Channel", `export[6]` "A Channel RX Frequency", `export[7]` "A Channel TX Frequency" | empty if the missing line is between; unknown if the missing line is in front or behind, or if the whole list is empty |
| Zone, `export[8]`, `export[9]` "B Channel RX Frequency", `export[10]` "B Channel TX Frequency" | empty if the missing line is in front or between; unknown if the missing line is behind, or if the whole list is empty |
| ScanList, `export[2]` "Scan Channel Member", `export[3]` "Scan Channel Member RX Frequency", `export[4]` "Scan Channel Member TX Frequency" | empty for this member if the missing line is between; unknown if the missing line is in front or behind, or if the whole list is empty |
| ScanList, `export[7]` "Priority Channel 1", `export[8]` "Priority Channel 1 RX Frequency", `export[9]` "Priority Channel 1 TX Frequency" | empty if the missing line is in front or between; unknown if the missing line is behind, or if the whole list is empty |
| ScanList, `export[10]` "Priority Channel 2", `export[11]` "Priority Channel 2 RX Frequency", `export[12]` "Priority Channel 2 TX Frequency" | unknown |
| ReceiveGroupCallList, `export[2]` "Contact" | empty for this member if the missing line is between; unknown if the missing line is in front or behind, or if the whole list is empty |
| ReceiveGroupCallList, `export[3]` "Contact TG/DMR ID" | `-1` for this member if the missing line is between; unknown if the missing line is in front or behind, or if the whole list is empty |
| RoamingZone, `export[2]` "Roaming Channel Member" | unknown |

`missing_lines` of the line has the number then (not for members). The cells of A Channel, Priority Channel 1 and Priority Channel 2, and their two frequencies, are unknown too if the channel is there but is no member: no sample has that.

**How to tell these cases without the file.** For some boxes the export has both, the number that the box names and the lines of its list. For the others the record or a picture has what the export doesn't:

| field | the line that it names | the lines of the list |
|---|---|---|
| Channel: DTMF ID, 2Tone ID, 5Tone ID, R5toneBot, R5ToneEot | Channel, `export[16]`, `[17]`, `[18]`, `[47]`, `[48]`; the last two have the number of the line less 1, and 100 for `customize` | the lines of DTMFEncode, 2ToneEncode, 5ToneEncode |
| Channel: 2TONE Decode | Channel, `export[34]` | the tab Decode of the window 2Tone, or its table in the record: this list has no export |
| Channel: Radio ID, Contact, Scan List, Receive Group List; Zone: A Channel, B Channel; Scan List: Priority Channel 1, 2; Hot Key: Call Object; all members | the export has the name, not the number, and is empty for a missing line (Scan List: `None`). If a line of the other list was deleted, cut or left empty in the record, it is the one that was chosen, or that stood in the import | the lines of the other list |
| Alarm Setting: Analog and Digital Emergency Channel; AM/FM: FM and AM Work Channel; Auto repeater: all three; Priority, Startup and MEM Zones | not exported. The record says which one was chosen; if this line was deleted later, or its Channel Type changed, the case can be there. In a new codeplug these boxes name line 1 until a tab of Optional Setting is confirmed: with lines in the list, but none on line 1, this is a line in front of all others | the lines of Channel (with the Channel Type), FM, AMAir, AutoRepeaterOffsetFrequencys, RoamingZone, Zone |

`choice` counts what is offered when the codeplug is opened. The CPS offered all channels, not only the digital ones, for a Report Channel in the baseline `filled` as long as nothing was imported; nothing in the file tells that. `text` and `line` are the same either way.

## Boxes that depend on a second setting

These boxes don't always show the text that the export has for the line. `fields` has what the box shows, and `export` what the export has. Where no picture shows a case, `fields` has unknown; the layout names each one, with its condition.

| field | what the box shows | unknown |
|---|---|---|
| Channel: DMR MODE | the text for the code in `export[45]`; but for `0` it is `Repeater` if `export[36]` (Simplex) is `Off`, and `DMO/simplex` if it is `On` | 1 with Simplex `On`; 2 or 3 with Simplex `Off` (no export has that either) |
| Channel: Talk Around(Simplex) | ticked if `export[31]` is `On` and `export[25]` (Reverse) is `Off`. **With Reverse `On` it isn't ticked**, though file and export have `On`. Not ticked for `Off`. In the pictures nothing else matters: not the two frequencies, the type of the channel, DMR MODE or Simplex | DMR MODE `1` with Simplex `On`, `2` or `3` with Simplex `Off`. With DMR MODE `0` and Simplex `Off`: `On` with Reverse `On`, and `Off` with Reverse `On` for the types `D-Digital` and `D+A TX D`. No picture has these together |
| Channel: Band Width | the text of the export for a channel of the type `A-Analog`; for the three other types always `12.5K`, whatever the export has | |
| Channel: Optional Signal | the text of the export for the types `A-Analog` and `D-Digital`; for `A+D TX A` and `D+A TX D` always `Off` | |
| Channel: Squelch Mode | the text of the export, if what it needs is there, else `Carrier`. `CTCSS/DCS` needs a tone. `Optional Signal` needs an Optional Signal other than `Off`, and the type `A-Analog` or `D-Digital`. `CTC/DCS&Optional Signal` and `CTC/DCS\|Optional Signal` need both. The tone is CTCSS/DCS Decode if Reverse is `Off`, **and CTCSS/DCS Encode if Reverse is `On`**; the other one of the two doesn't count | |
| Channel: Color Code | the number of the export; **but `15` shows as `0` if `export[45]` (DMR MODE) is `2` or `3`** | DMR MODE `1` with Simplex `On`, `2` or `3` with Simplex `Off`: no picture has these together |
| Contact/Talk Groups: Call Alert | the text of the export; but for a `Group Call` and for an `All Call` `Online Alert` shows as `None`, and `Ring` as `Online Alert` | |
| Digital Contact List 1: Call Alert | the same | `Online Reminder` for a `Group Call` or `All Call`: `export[8]` and `export[9]` have the two |
| Contact/Talk Groups: TG/DMR ID; Digital Contact List 1: TG/DMR ID | the number of the export; **but always `16777215` for an `All Call`**, grey, also if the export has another number | |
| Hot Key: Digi Call Type | `Off`, `Hot Text`, `Call Tip` and `State Information`: the text of the export. **`Group Call`, `Person Call` and `All Call` in the export: the box shows the type of the contact that is on the line now** (`Person Call` for a `Private Call`), **and `Off` if Call Object is `Off` or if no contact is on the line** and the line is between two others. On a key whose Call Type isn't `Digital`: `Off` | the pairs of a type in the export and a type of the contact that no picture has: `Group Call` and `Person Call` with a contact that is an `All Call`, and `All Call` with one that is a `Private Call`; every type if no contact is on the line and the line is in front of all others or behind them, or if there are no contacts at all; every type but `Off` on a key whose Call Type isn't `Digital` (no export has that). Call Object has the name of the contact, ContactTalkGroups its type |
| Hot Key: Content | for the number 0: `Off`. Else with Digi Call Type `Hot Text` the text of that line of PrefabricatedSMS, with `State Information` that of HotKey_State. The type is the one of the export, column 8. The export has the number | a line that isn't there, see the table above; another number than 0 with another type. The export has the type in column 8 and the number in column 9 |
| 5Tone Setting: Information Function Name | the text in the file; but always empty if Information Function Option is `Msg Group` | a text in the file with `Squelch Off`; the record has it if one was typed |
| ARC4 Encryption Code: No. | the number; for 0 `Off` | |
| 2Tone decode: 2nd Tone Frequency[Hz] | the frequency; for 0 the cell is empty | |

The settings are always meant as the file has them (the words are those of the export), not as their own boxes show them. So each case that is unknown can be told from the export of the same line: Simplex is `export[36]`, DMR MODE `export[45]`, Color Code `export[20]`, Channel Type `export[4]`, Reverse `export[25]` of a channel.

**The lines 4001 and 4002 of Channel (Channel VFO A and B)** have a window each. 13 pictures show them (`third-edited-04-first-043`, `third-edited-06-first-043`, `third-random-09-first-131`, `third-long-03-first-021`, `third-random-24-first-134`, `asked4-a1-a-first-001`, `asked4-a1-a-first-002`, `asked4-a1-b-first-001`, `asked4-a1-b-first-002`, `asked4-a1-c-first-001`, `asked4-a1-c-first-002`, `asked4-a1-d-first-001`, `asked4-a1-d-first-002`). In these pictures every field has what the rules of the other channels give, and there is no difference between the two lines, so they are taken together. A field whose pictures have at least three different texts, or all that it can have, is given for every value, by the rules of the other channels: APRS RX, APRS Report Type, Analog APRS PTT Mode, Analog APRS Report Freq, Auto Scan, BT Hands Free, Band Width, Busy Lock/TX Permit, CTCSS/DCS Decode, CTCSS/DCS Encode, Call Confirmation, Channel Type, Color Code, Compander, Correct Frequency[Hz], Custom CTCSS, DataACK Disable, Decode Tone, Digital APRS PTT Mode, Digital APRS Report Channel, Encode Tone, Exclude Channel From Roaming, Multiple key, Optional Signal, PTT ID, PTT Prohibit, Random key, Ranging, Receive Frequency, SMS Confirmation, SMS Forbid, Scrambler Set, Send Talker Alias, Slot, Squelch Mode, TDMA Adaptive, Talk Around(Simplex), Transmit Frequency, Transmit Power, Work Alone. If such a field depends on other settings of the line, this holds for the combinations that one of the pictures has. Each other field is known only for what the pictures show; for everything else it is `{"unknown": "no picture shows the window of this line (Channel VFO A or B) in this case"}`. Known are:

| field | known for |
|---|---|
| 2TONE Decode | a line, while the list is empty (the box is empty); 0, which is no line (it shows the first one of the list) |
| 2Tone ID, 5Tone ID, Radio ID | a line that is there; a line, while the list is empty (the box is empty) |
| AES Digital Encryption, ARC4 Encryption Code | `Off` (with the other settings of the line as in the pictures) |
| Channel Name | `Channel VFO A`, `Channel VFO B` |
| Custom Scrambler | `2.6k` |
| DMR MODE | `Repeater`, `DCDM/Double Slot` (with the other settings of the line as in the pictures) |
| DTMF ID | a line, while the list is empty (the box is empty); a line that is there |
| Digital Encryption, TX Interrupt | `Off` |
| Extend Encryption Type | `AES` |
| R5ToneEot, R5toneBot | a line in front (it shows the first one of the list); a line, while the list is empty (it shows `customize`); a line that is there |
| Receive Group List, Scan List | `None`; a line that is there |
| Reverse | not ticked |

The condition can be told from the export of the line, or from the record if something was entered in this window. The cells of `export` are settled by the exports of the samples and are given as for each other channel. Other lists and windows in which the two lines appear (Report Channel 1 to 8, the members and channels of a zone or a scan list) aren't touched by this.

**Other: Language is always unknown.** The drop-down has one choice, so no sample can show where it stands in the file. The same goes for three columns of the exports that never changed; see "Fields that may be unknown".

A choice is given as the file has it, also if its box is grey.

The model and the version of the CPS aren't given, because the file doesn't tell them.

## Values

| kind | how it is written |
|---|---|
| text | a string, exactly the letters, nothing trimmed; empty: `""` |
| number | a string with the digits as the CPS shows them, with decimals: `"441.00000"`, `"0.7"` |
| tick | `true` ticked, `false` not ticked |
| choice | `{"choice": n, "text": "..."}`: `text` is what the drop-down shows, `choice` its place in the drop-down, counted from 0 in the order of the survey. `choice` is `null` if the text isn't one of the choices of the survey for this field; `text` counts then |
| line of a list | `{"choice": n, "text": "...", "list": "...", "line": k}`: the drop-down shows lines of a list. `line` is the line number, `list` the key in `lists` or `tables`; `text` is what the drop-down shows; `choice` counts all that is offered, with the entries that are no lines (such as `Off` or `Current Channel`). For such an entry `list` and `line` are missing. `choice` is always the place in the whole list, also where the drop-down shows only a few rows of it at a time, as in the window GPS Roaming. If the list is empty, the box is empty: `{"choice": null, "text": ""}`. The value is what the CPS shows when the file is opened: if the file names a line that doesn't exist (any more) or that isn't offered, it is the line or word that the CPS shows instead (see below), and `missing_line` has the number that is in the file. In the same way `missing_member` has the number of a member that the zone doesn't have; `text` is `VFO` then, and `choice` is 0 |
| unknown | `{"unknown": "why"}`: the samples don't settle what is shown for this. Where a box names a line that isn't there, `missing_line` can stand beside it, with the number that is in the file. No other value has the key `unknown` |

A cell of `export` is a string or unknown, never something else.

## Lists

A line of a list:

| key | content |
|---|---|
| `line` | the line number that the CPS shows, counted from 1. Gaps are possible |
| `in_file` | `true`: there is a record. `false`: the file has no record for it, and the CPS shows or exports the line anyway (hot keys that were never touched; line 1 of AMAir; the lines of `5Tone information`, of which the window always has 16: these have only `fields`). `fields` has the words of the window on these lines too. For the hot keys pictures show them. Line 1 of AMAir has no record only if it was deleted. Two pictures show its window then (`asked4-a7-f-first-001`, `asked4-a7-g-first-001`): 108.00000, `Add`, and the name that the export has for it, without the letter 0 and the spaces behind |
| `export` | only for lists with an export: the cells of the line in the CSV export in their order, exactly the texts between the quotes. Column n is `export[n]`, whatever `header` says |
| `missing_lines` | only if a cell of `export` names a line that isn't there (for example Contact of a channel, or Call Object of a hot key): column, counted from 0, as a text -> the line number that is in the file |
| `fields` | what the window shows for the line: `"Window: Field"` -> value |
| `members` | only for Zone, ScanList, ReceiveGroupCallList and RoamingZone: the line numbers of the members, in their order (for channels, channels, contacts and roaming channels) |

Lines are in ascending order. A line that isn't there was never made or was deleted. `lines` is `[]` for an empty list. `not_exported` has the same form as `lines`; it holds a record that is in every file but that the CPS neither shows nor exports (line 101 of FM and AMAir). It isn't to be compared.

References in `export` are the texts that the CPS exports for them (the name of a channel, for example); the line number is in `members`, or in `fields` as `line`.

## Tables

The lines are always in the file. For `APRS`, `GPSRoaming` and `HotKey_QuickCall` all of them are given. For `AES Encryption Code` and `ARC4 Encryption Code` only lines that hold something else than the bytes of an unused line are given. A line has `line`, `export` and `fields`, as above. These two have no export: `header` is `null`, and `export` is missing. `APRS` has one line with 177 cells, in the order of its export.

## Columns

`header` is the first line of the CSV export: cut at the commas, with the quotes taken away and nothing else trimmed. Behind the quotes of some names of APRS stands a number; it is part of the name here. **The header doesn't always have one name for each cell.** `null` for a list without an export. In four lists the header isn't just the names of the cells:

| list | `header` | cells of a line |
|---|---|---|
| HotKey_HotKey | 9 names: `Key`, `Mode`, `Menu`, `Call Type`, `Call Object`, `Call Object Call Type`, `Call Object TG/DMR ID`, `Digi Call Type`, `Content` | 10 |
| RadioIDList | 4 names: `No.`, `Radio ID`, `Name`, `Name` | 3 |
| Zone | 12 names: `No.`, `Zone Name`, `Zone Channel Member`, `Zone Channel Member RX Frequency`, `Zone Channel Member TX Frequency`, `A Channel`, `A Channel RX Frequency`, `A Channel TX Frequency`, an empty name, `B Channel RX Frequency`, `B Channel TX Frequency`, `Zone Hide ` | 12 |
| RoamingZone | 4 names: `No.`, `Name`, `Roaming Channel Member`, an empty name | 3 |

The names of the cells, as the layout and this text call them:

| list or table | columns, counted from 0 |
|---|---|
| `5Tone information` | `null`: no export |
| `5ToneEncode` | 0 `NO.`, 1 `Encode ID`, 2 `Encode Standard`, 3 `Time Of Encode Tone[ms]`, 4 `Name` |
| `DTMFEncode` | 0 `DTMF ID`, 1 `DTMF Encode` |
| `2ToneEncode` | 0 `NO.`, 1 `1st Tone Frequency[Hz]`, 2 `2nd Tone Frequency[Hz]`, 3 `Name` |
| `HotKey_State` | 0 `No.`, 1 `State Content` |
| `HotKey_HotKey` | 0 `Key`, 1 `Mode`, 2 `Menu`, 3 `Call Type`, 4 `Call Object`, 5 `Call Object Call Type`, 6 `Call Object TG/DMR ID`, 7 `Digi Call Type`, 8 `Content`, 9 `` |
| `Channel` | 0 `No.`, 1 `Channel Name`, 2 `Receive Frequency`, 3 `Transmit Frequency`, 4 `Channel Type`, 5 `Transmit Power`, 6 `Band Width`, 7 `CTCSS/DCS Decode`, 8 `CTCSS/DCS Encode`, 9 `Contact`, 10 `Contact Call Type`, 11 `Contact TG/DMR ID`, 12 `Radio ID`, 13 `Busy Lock/TX Permit`, 14 `Squelch Mode`, 15 `Optional Signal`, 16 `DTMF ID`, 17 `2Tone ID`, 18 `5Tone ID`, 19 `PTT ID`, 20 `Color Code`, 21 `Slot`, 22 `Scan List`, 23 `Receive Group List`, 24 `PTT Prohibit`, 25 `Reverse`, 26 `TDMA`, 27 `TDMA Adaptive`, 28 `AES Digital Encryption`, 29 `Digital Encryption`, 30 `Call Confirmation`, 31 `Talk Around(Simplex)`, 32 `Work Alone`, 33 `Custom CTCSS`, 34 `2TONE Decode`, 35 `Ranging`, 36 `Simplex`, 37 `APRS RX`, 38 `Analog APRS PTT Mode`, 39 `Digital APRS PTT Mode`, 40 `APRS Report Type`, 41 `Digital APRS Report Channel`, 42 `Correct Frequency[Hz]`, 43 `SMS Confirmation`, 44 `Exclude Channel From Roaming`, 45 `DMR MODE`, 46 `DataACK Disable`, 47 `R5toneBot`, 48 `R5ToneEot`, 49 `Auto Scan`, 50 `Send Talker Alias`, 51 `ARC4`, 52 `ex_emg_kind` |
| `RadioIDList` | 0 `No.`, 1 `Radio ID`, 2 `Name` |
| `Zone` | 0 `No.`, 1 `Zone Name`, 2 `Zone Channel Member`, 3 `Zone Channel Member RX Frequency`, 4 `Zone Channel Member TX Frequency`, 5 `A Channel`, 6 `A Channel RX Frequency`, 7 `A Channel TX Frequency`, 8 ``, 9 `B Channel RX Frequency`, 10 `B Channel TX Frequency`, 11 `Zone Hide` |
| `ScanList` | 0 `No.`, 1 `Scan List Name`, 2 `Scan Channel Member`, 3 `Scan Channel Member RX Frequency`, 4 `Scan Channel Member TX Frequency`, 5 `Scan Mode`, 6 `Priority Channel Select`, 7 `Priority Channel 1`, 8 `Priority Channel 1 RX Frequency`, 9 `Priority Channel 1 TX Frequency`, 10 `Priority Channel 2`, 11 `Priority Channel 2 RX Frequency`, 12 `Priority Channel 2 TX Frequency`, 13 `Revert Channel`, 14 `Look Back Time A[s]`, 15 `Look Back Time B[s]`, 16 `Dropout Delay Time[s]`, 17 `Dwell Time[s]` |
| `AnalogAddressBook` | 0 `No.`, 1 `Number`, 2 `Name` |
| `ContactTalkGroups` | 0 `No.`, 1 `Radio ID`, 2 `Name`, 3 `Call Type`, 4 `Call Alert` |
| `DigitalContactList` | 0 `No.`, 1 `Radio ID`, 2 `Callsign`, 3 `Name`, 4 `City`, 5 `State`, 6 `Country`, 7 `Remarks`, 8 `Call Type`, 9 `Call Alert` |
| `Friend List` | `null`: no export |
| `PrefabricatedSMS` | 0 `No.`, 1 `Text` |
| `FM` | 0 `No.`, 1 `Frequency[MHz]`, 2 `Scan` |
| `ReceiveGroupCallList` | 0 `No.`, 1 `Group Name`, 2 `Contact`, 3 `Contact TG/DMR ID` |
| `Encryption Code` | `null`: no export |
| `AutoRepeaterOffsetFrequencys` | 0 `No.`, 1 `Offset Frequency` |
| `2Tone decode` | `null`: no export |
| `RoamingChannel` | 0 `No.`, 1 `Receive Frequency`, 2 `Transmit Frequency`, 3 `Color Code`, 4 `Slot`, 5 `Name` |
| `RoamingZone` | 0 `No.`, 1 `Name`, 2 `Roaming Channel Member` |
| `AMAir` | 0 `No.`, 1 `Frequency[MHz]`, 2 `Scan`, 3 `Name` |
| `GPSRoaming` | 0 `OnOff`, 1 `Zone`, 2 `Latitude Degree`, 3 `North or South`, 4 `Longtitude Degree`, 5 `East or West`, 6 `Latitude Minute`, 7 `Latitude Minute1`, 8 `Longtitude Minute`, 9 `Longtitude Minute1`, 10 `Radius(Meter)` |
| `HotKey_QuickCall` | 0 `No.`, 1 `Operation Type`, 2 `Call ID` |
| `AES Encryption Code` | `null`: no export |
| `ARC4 Encryption Code` | `null`: no export |

Some names are empty or say something else than the cells hold. They are given as they are. In HotKey_HotKey the window's "Digi Call Type" is column 8 and its "Content" column 9.

Column 0 of an export (`No.`, `Key` ...) is the line number. The highest line number that any sample has is in the layout for each list ("highest line in a sample"); a line above it is read in the same way, and a note says so. For the digital contacts it is 500,000, the most that the CPS keeps. Their line numbers can have gaps: a line that was deleted in the CPS leaves its number empty, in the file, in the export and here. A list that is damaged is refused as a whole; no part of it is given. If somebody takes a whole record out of the file and puts both sizes right, this can't be told from a line that was deleted.

## Fields, and what each is compared with

"export" means: compare the cell that is named here with the cell of the CSV export, exactly. The value in `fields` is the same in the words of the window; where the two aren't letter by letter the same, the table says "other words than in `fields`". A tick is `true` or `false` in `fields` and a word or number in the export (`On`, `1` ...); that isn't said at each. "window" means: compare the value in `fields` with what the window shows (for a choice `text`, for a tick whether it is ticked). "as typed": neither shows it; compare with what was typed. **GPS Roaming: Radius** is in `fields` as the window shows it: in feet, if "GPS/Ranging: Distance Unit" is `Inch System`. The export has it in metres always; that is the last cell of `export`. In feet it is another number, not the same one in other words: the metres times 3.28084, rounded. "window; the export has ..." means: compare `fields` with the window. The cell of the export says something else and is compared for itself, as all cells of all exports are. **The three keys are the exception to "what the window shows"**: the windows AES Encryption Code, ARC4 Encryption Code and Encryption Code always open with an empty box for "Encryption Key" or "Encryption ID", whether there is a key or not. `fields` has the key that is in the file, not the empty box; it is compared with what was typed. How a value was typed isn't always how it comes back: an "Encryption Code: Encryption Key" is always given with 4 figures (typed `432`: `0432`), an "ARC4 Encryption Code: Encryption ID" with 10, filled with zeros in front.

| field | where | kind | compared with | how sure |
|---|---|---|---|---|
| 2Tone Setting: 1st Tone Duration[s] | `fields` | choice | window | sure |
| 2Tone Setting: 2nd Tone Duration[s] | `fields` | choice | window | sure |
| 2Tone Setting: Auto Reset Time[s] | `fields` | choice | window | sure |
| 2Tone Setting: Gap Time[ms] | `fields` | choice | window | sure |
| 2Tone Setting: Long Tone Duration[s] | `fields` | choice | window | sure |
| 2Tone Setting: Side Tone | `fields` | tick | window | sure |
| 5Tone Setting: 5TONE Dec Units 1 | `fields` | tick | window | sure |
| 5Tone Setting: 5TONE Dec Units 2 | `fields` | tick | window | sure |
| 5Tone Setting: 5TONE Dec Units 3 | `fields` | tick | window | sure |
| 5Tone Setting: 5TONE Dec Units 4 | `fields` | tick | window | sure |
| 5Tone Setting: 5TONE Dec Units 5 | `fields` | tick | window | sure |
| 5Tone Setting: 5TONE Dec Units 6 | `fields` | tick | window | sure |
| 5Tone Setting: 5TONE Dec Units 7 | `fields` | tick | window | sure |
| 5Tone Setting: Auto Reset Time[s] | `fields` | choice | window | sure |
| 5Tone Setting: BOT Encode ID | `fields` | text | window | sure |
| 5Tone Setting: BOT Standard | `fields` | choice | window | sure |
| 5Tone Setting: BOT Time Of Tone[ms] | `fields` | choice | window | sure |
| 5Tone Setting: Decode Standard | `fields` | choice | window | sure |
| 5Tone Setting: Decode Time[ms] | `fields` | choice | window | sure |
| 5Tone Setting: Decoding Response | `fields` | choice | window | sure |
| 5Tone Setting: Disp AnyId | `fields` | tick | window | sure |
| 5Tone Setting: EOT Encode ID | `fields` | text | window | sure |
| 5Tone Setting: EOT Standard | `fields` | choice | window | sure |
| 5Tone Setting: EOT Time Of Tone[ms] | `fields` | choice | window | sure |
| 5Tone Setting: First Tone Length After Stop[ms] | `fields` | choice | window | sure |
| 5Tone Setting: First Tone Length[ms] | `fields` | choice | window | sure |
| 5Tone Setting: PTT ID Pause Time[s] | `fields` | choice | window | sure |
| 5Tone Setting: Pretime[ms] | `fields` | choice | window | sure |
| 5Tone Setting: Self ID | `fields` | text | window | sure |
| 5Tone Setting: Side Tone | `fields` | tick | window | sure |
| 5Tone Setting: Stop Code | `fields` | choice | window | sure |
| 5Tone Setting: Stop Time Length[ms] | `fields` | choice | window | sure |
| 5Tone Setting: Time Of Decode Tone[ms] | `fields` | choice | window | sure |
| 5Tone Setting: Time-Lapse After Encode[ms] | `fields` | choice | window | sure |
| AM/FM: AM VFO/MEM | `fields` | choice | window | sure |
| AM/FM: AM Work Channel | `fields` | line | window | sure |
| AM/FM: AM/FM Function | `fields` | choice | window | sure |
| AM/FM: Am SqLevel | `fields` | choice | window | sure |
| AM/FM: AmOffset | `fields` | choice | window | sure |
| AM/FM: FM Monitor | `fields` | choice | window | sure |
| AM/FM: FM VFO/MEM | `fields` | choice | window | sure |
| AM/FM: FM Work Channel | `fields` | line | window | sure |
| APRS: APRS Auto TX Interval[s] | `fields` | choice | export: `tables`, APRS, `export[1]` "APRS Auto TX Interval[s]" (other words than in `fields`) | sure |
| APRS: APRS Map Icon | `fields` | text | export: `tables`, APRS, `export[53]` "APRS Map Icon" | sure |
| APRS: APRS Symbol Table | `fields` | text | export: `tables`, APRS, `export[52]` "APRS Symbol Table" | sure |
| APRS: APRS TG 1 | `fields` | text | export: `tables`, APRS, `export[14]` "Aprs Tg1" | sure |
| APRS: APRS TG 2 | `fields` | text | export: `tables`, APRS, `export[18]` "Aprs Tg2" | sure |
| APRS: APRS TG 3 | `fields` | text | export: `tables`, APRS, `export[22]` "Aprs Tg3" | sure |
| APRS: APRS TG 4 | `fields` | text | export: `tables`, APRS, `export[26]` "Aprs Tg4" | sure |
| APRS: APRS TG 5 | `fields` | text | export: `tables`, APRS, `export[30]` "Aprs Tg5" | sure |
| APRS: APRS TG 6 | `fields` | text | export: `tables`, APRS, `export[34]` "Aprs Tg6" | sure |
| APRS: APRS TG 7 | `fields` | text | export: `tables`, APRS, `export[38]` "Aprs Tg7" | sure |
| APRS: APRS TG 8 | `fields` | text | export: `tables`, APRS, `export[42]` "Aprs Tg8" | sure |
| APRS: APRS TX Tone | `fields` | choice | export: `tables`, APRS, `export[47]` "APRS TX Tone" (other words than in `fields`) | sure |
| APRS: Ana AprsTx | `fields` | choice | window | sure |
| APRS: Aprs Alt Data | `fields` | text | window | sure |
| APRS: Aprs Alt Data unit | `fields` | choice | window | sure |
| APRS: AprsDisTime | `fields` | choice | window | sure |
| APRS: CTCSS | `fields` | choice | export: `tables`, APRS, `export[59]` "CTCSS" (other words than in `fields`) | sure |
| APRS: Call Type 1 | `fields` | choice | export: `tables`, APRS, `export[15]` "Call Type1" (other words than in `fields`) | sure |
| APRS: Call Type 2 | `fields` | choice | export: `tables`, APRS, `export[19]` "Call Type2" (other words than in `fields`) | sure |
| APRS: Call Type 3 | `fields` | choice | export: `tables`, APRS, `export[23]` "Call Type3" (other words than in `fields`) | sure |
| APRS: Call Type 4 | `fields` | choice | export: `tables`, APRS, `export[27]` "Call Type4" (other words than in `fields`) | sure |
| APRS: Call Type 5 | `fields` | choice | export: `tables`, APRS, `export[31]` "Call Type5" (other words than in `fields`) | sure |
| APRS: Call Type 6 | `fields` | choice | export: `tables`, APRS, `export[35]` "Call Type6" (other words than in `fields`) | sure |
| APRS: Call Type 7 | `fields` | choice | export: `tables`, APRS, `export[39]` "Call Type7" (other words than in `fields`) | sure |
| APRS: Call Type 8 | `fields` | choice | export: `tables`, APRS, `export[43]` "Call Type8" (other words than in `fields`) | sure |
| APRS: DCS | `fields` | choice | export: `tables`, APRS, `export[60]` "DCS" (other words than in `fields`) | sure |
| APRS: Digipeater Path | `fields` | text | export: `tables`, APRS, `export[54]` "Digipeater Path" | sure |
| APRS: East or West Hemisphere | `fields` | choice | export: `tables`, APRS, `export[11]` "East or West Hemisphere" (other words than in `fields`) | sure |
| APRS: Enter Your Sending Text | `fields` | text | export: `tables`, APRS, `export[55]` "Enter Your Sending Text" | sure |
| APRS: Fixed Location Beacon | `fields` | choice | export: `tables`, APRS, `export[3]` "Fixed Location Beacon" (other words than in `fields`) | sure |
| APRS: ITEM | `fields` | tick | export: `tables`, APRS, `export[163]` "ITEM" | sure |
| APRS: Latitude | `fields` | text | export: `tables`, APRS, `export[4]` "LatiDegree", `export[5]` "LatiMinInt", `export[6]` "LatiMinMark" (other words than in `fields`) | sure |
| APRS: Longitude | `fields` | text | export: `tables`, APRS, `export[8]` "LongtiDegree", `export[9]` "LongtiMinInt", `export[10]` "LongtiMinMark" (other words than in `fields`) | sure |
| APRS: MESSAGE | `fields` | tick | export: `tables`, APRS, `export[164]` "MESSAGE" | sure |
| APRS: MIC-E | `fields` | tick | export: `tables`, APRS, `export[161]` "MIC-E" | sure |
| APRS: Manual TX Interval[s] | `fields` | choice | export: `tables`, APRS, `export[0]` "Manual TX Interval[s]" | sure |
| APRS: NMEA REPORT | `fields` | tick | export: `tables`, APRS, `export[166]` "NMEA REPORT" | sure |
| APRS: North or South | `fields` | choice | export: `tables`, APRS, `export[7]` "North or South" (other words than in `fields`) | sure |
| APRS: OBJECT | `fields` | tick | export: `tables`, APRS, `export[162]` "OBJECT" | sure |
| APRS: OTHER | `fields` | tick | export: `tables`, APRS, `export[168]` "OTHER" | sure |
| APRS: PASS ALL | `fields` | choice | window | sure |
| APRS: POSITION | `fields` | tick | export: `tables`, APRS, `export[160]` "POSITION" | sure |
| APRS: Prewave Time[ms] | `fields` | choice | export: `tables`, APRS, `export[61]` "Prewave Time[ms]" | sure |
| APRS: Repeater Activation Delay[ms] | `fields` | choice | export: `tables`, APRS, `export[46]` "Repeater Activation Delay[ms]" (other words than in `fields`) | sure |
| APRS: Report Channel 1 | `fields` | line | window | sure |
| APRS: Report Channel 2 | `fields` | line | window | sure |
| APRS: Report Channel 3 | `fields` | line | window | sure |
| APRS: Report Channel 4 | `fields` | line | window | sure |
| APRS: Report Channel 5 | `fields` | line | window | sure |
| APRS: Report Channel 6 | `fields` | line | window | sure |
| APRS: Report Channel 7 | `fields` | line | window | sure |
| APRS: Report Channel 8 | `fields` | line | window | sure |
| APRS: Report Slot 1 | `fields` | choice | export: `tables`, APRS, `export[13]` "slot1" (other words than in `fields`) | sure |
| APRS: Report Slot 2 | `fields` | choice | export: `tables`, APRS, `export[17]` "slot2" (other words than in `fields`) | sure |
| APRS: Report Slot 3 | `fields` | choice | export: `tables`, APRS, `export[21]` "slot3" (other words than in `fields`) | sure |
| APRS: Report Slot 4 | `fields` | choice | export: `tables`, APRS, `export[25]` "slot4" (other words than in `fields`) | sure |
| APRS: Report Slot 5 | `fields` | choice | export: `tables`, APRS, `export[29]` "slot5" (other words than in `fields`) | sure |
| APRS: Report Slot 6 | `fields` | choice | export: `tables`, APRS, `export[33]` "slot6" (other words than in `fields`) | sure |
| APRS: Report Slot 7 | `fields` | choice | export: `tables`, APRS, `export[37]` "slot7" (other words than in `fields`) | sure |
| APRS: Report Slot 8 | `fields` | choice | export: `tables`, APRS, `export[41]` "slot8" (other words than in `fields`) | sure |
| APRS: STATUS REPORT | `fields` | tick | export: `tables`, APRS, `export[167]` "STATUS REPORT" | sure |
| APRS: Send Sub Tone | `fields` | choice | export: `tables`, APRS, `export[58]` "Send Sub Tone" (other words than in `fields`) | sure |
| APRS: Support For Roaming | `fields` | choice | export: `tables`, APRS, `export[2]` "Support For Roaming" (other words than in `fields`) | sure |
| APRS: TOCALL | `fields` | text | export: `tables`, APRS, `export[48]` "TOCALL" | sure |
| APRS: TOCALL SSID | `fields` | choice | export: `tables`, APRS, `export[49]` "TOCALL SSID   (default is 0)" (other words than in `fields`) | sure |
| APRS: Transmission Frequency1[MHz] | `fields` | text | export: `tables`, APRS, `export[169]` "Transmission Frequency0" (other words than in `fields`) | sure |
| APRS: Transmission Frequency2[MHz] | `fields` | text | export: `tables`, APRS, `export[170]` "Transmission Frequency1" (other words than in `fields`) | sure |
| APRS: Transmission Frequency3[MHz] | `fields` | text | export: `tables`, APRS, `export[171]` "Transmission Frequency2" (other words than in `fields`) | sure |
| APRS: Transmission Frequency4[MHz] | `fields` | text | export: `tables`, APRS, `export[172]` "Transmission Frequency3" (other words than in `fields`) | sure |
| APRS: Transmission Frequency5[MHz] | `fields` | text | export: `tables`, APRS, `export[173]` "Transmission Frequency4" (other words than in `fields`) | sure |
| APRS: Transmission Frequency6[MHz] | `fields` | text | export: `tables`, APRS, `export[174]` "Transmission Frequency5" (other words than in `fields`) | sure |
| APRS: Transmission Frequency7[MHz] | `fields` | text | export: `tables`, APRS, `export[175]` "Transmission Frequency6" (other words than in `fields`) | sure |
| APRS: Transmission Frequency8[MHz] | `fields` | text | export: `tables`, APRS, `export[176]` "Transmission Frequency7" (other words than in `fields`) | sure |
| APRS: Transmit Delay[ms] | `fields` | choice | export: `tables`, APRS, `export[57]` "Transmit Delay[ms]" | sure |
| APRS: Transmit Power | `fields` | choice | export: `tables`, APRS, `export[62]` "Transmit Power" (other words than in `fields`) | sure |
| APRS: WX REPORT | `fields` | tick | export: `tables`, APRS, `export[165]` "WX REPORT" | sure |
| APRS: Your Call Sign | `fields` | text | export: `tables`, APRS, `export[50]` "Your Call Sign" | sure |
| APRS: Your SSID | `fields` | choice | export: `tables`, APRS, `export[51]` "Your SSID" (other words than in `fields`) | sure |
| Alarm Setting: Analog Alarm Time[s] | `fields` | choice | window | sure |
| Alarm Setting: Analog Duration of RX[s] | `fields` | choice | window | sure |
| Alarm Setting: Analog Duration of TX[s] | `fields` | choice | window | sure |
| Alarm Setting: Analog ENI Type Select | `fields` | choice | window | sure |
| Alarm Setting: Analog Emergency Alarm | `fields` | choice | window | sure |
| Alarm Setting: Analog Emergency Channel | `fields` | line | window | sure |
| Alarm Setting: Analog Emergency Cycle | `fields` | choice | window | sure |
| Alarm Setting: Analog Emergency ENI Send Select | `fields` | choice | window | sure |
| Alarm Setting: Analog Emergency ID | `fields` | line | window | sure |
| Alarm Setting: Digital Alarm Time[s] | `fields` | choice | window | sure |
| Alarm Setting: Digital Call Type | `fields` | choice | window | sure |
| Alarm Setting: Digital Duration of RX[s] | `fields` | choice | window | sure |
| Alarm Setting: Digital Duration of TX[s] | `fields` | choice | window | sure |
| Alarm Setting: Digital Emergency Alarm | `fields` | choice | window | sure |
| Alarm Setting: Digital Emergency Channel | `fields` | line | window | sure |
| Alarm Setting: Digital Emergency Cycle | `fields` | choice | window | sure |
| Alarm Setting: Digital Emergency ENI Send Select | `fields` | choice | window | sure |
| Alarm Setting: Digital TG/DMR ID | `fields` | text | window | sure |
| Alarm Setting: Receive Alarm | `fields` | tick | window | sure |
| Alarm Setting: Work Alone Response | `fields` | choice | window | sure |
| Alarm Setting: Work Alone Response Time | `fields` | choice | window | sure |
| Alarm Setting: Work Alone Warning Time | `fields` | choice | window | sure |
| Alert Tone: Ana Idle Channel Tone | `fields` | choice | window | sure |
| Alert Tone: Call Alert | `fields` | choice | window | sure |
| Alert Tone: Call Permit Tone, Fifth Tone Frequency[Hz] | `fields` | text | window | sure |
| Alert Tone: Call Permit Tone, Fifth Tone Period[10ms] | `fields` | text | window | sure |
| Alert Tone: Call Permit Tone, First Tone Frequency[Hz] | `fields` | text | window | sure |
| Alert Tone: Call Permit Tone, First Tone Period[10ms] | `fields` | text | window | sure |
| Alert Tone: Call Permit Tone, Fourth Tone Frequency[Hz] | `fields` | text | window | sure |
| Alert Tone: Call Permit Tone, Fourth Tone Period[10ms] | `fields` | text | window | sure |
| Alert Tone: Call Permit Tone, Second Tone Frequency[Hz] | `fields` | text | window | sure |
| Alert Tone: Call Permit Tone, Second Tone Period[10ms] | `fields` | text | window | sure |
| Alert Tone: Call Permit Tone, Third Tone Frequency[Hz] | `fields` | text | window | sure |
| Alert Tone: Call Permit Tone, Third Tone Period[10ms] | `fields` | text | window | sure |
| Alert Tone: Call Reset Tone, Fifth Tone Frequency[Hz] | `fields` | text | window | sure |
| Alert Tone: Call Reset Tone, Fifth Tone Period[10ms] | `fields` | text | window | sure |
| Alert Tone: Call Reset Tone, First Tone Frequency[Hz] | `fields` | text | window | sure |
| Alert Tone: Call Reset Tone, First Tone Period[10ms] | `fields` | text | window | sure |
| Alert Tone: Call Reset Tone, Fourth Tone Frequency[Hz] | `fields` | text | window | sure |
| Alert Tone: Call Reset Tone, Fourth Tone Period[10ms] | `fields` | text | window | sure |
| Alert Tone: Call Reset Tone, Second Tone Frequency[Hz] | `fields` | text | window | sure |
| Alert Tone: Call Reset Tone, Second Tone Period[10ms] | `fields` | text | window | sure |
| Alert Tone: Call Reset Tone, Third Tone Frequency[Hz] | `fields` | text | window | sure |
| Alert Tone: Call Reset Tone, Third Tone Period[10ms] | `fields` | text | window | sure |
| Alert Tone: Digi Call ResetTone | `fields` | choice | window | sure |
| Alert Tone: Digi Idle Channel Tone | `fields` | choice | window | sure |
| Alert Tone: Idle Channel Tone, Fifth Tone Frequency[Hz] | `fields` | text | window | sure |
| Alert Tone: Idle Channel Tone, Fifth Tone Period[10ms] | `fields` | text | window | sure |
| Alert Tone: Idle Channel Tone, First Tone Frequency[Hz] | `fields` | text | window | sure |
| Alert Tone: Idle Channel Tone, First Tone Period[10ms] | `fields` | text | window | sure |
| Alert Tone: Idle Channel Tone, Fourth Tone Frequency[Hz] | `fields` | text | window | sure |
| Alert Tone: Idle Channel Tone, Fourth Tone Period[10ms] | `fields` | text | window | sure |
| Alert Tone: Idle Channel Tone, Second Tone Frequency[Hz] | `fields` | text | window | sure |
| Alert Tone: Idle Channel Tone, Second Tone Period[10ms] | `fields` | text | window | sure |
| Alert Tone: Idle Channel Tone, Third Tone Frequency[Hz] | `fields` | text | window | sure |
| Alert Tone: Idle Channel Tone, Third Tone Period[10ms] | `fields` | text | window | sure |
| Alert Tone: Key Tone | `fields` | choice | window | sure |
| Alert Tone: SMS Alert | `fields` | choice | window | sure |
| Alert Tone: Startup Sound | `fields` | choice | window | sure |
| Alert Tone: Talk Permit | `fields` | choice | window | sure |
| Alert Tone: plug-in recording tone | `fields` | choice | window | sure |
| Alert Tone 1: Call All Tone, Fifth Tone Frequency[Hz] | `fields` | text | window | sure |
| Alert Tone 1: Call All Tone, Fifth Tone Period[10ms] | `fields` | text | window | sure |
| Alert Tone 1: Call All Tone, First Tone Frequency[Hz] | `fields` | text | window | sure |
| Alert Tone 1: Call All Tone, First Tone Period[10ms] | `fields` | text | window | sure |
| Alert Tone 1: Call All Tone, Fourth Tone Frequency[Hz] | `fields` | text | window | sure |
| Alert Tone 1: Call All Tone, Fourth Tone Period[10ms] | `fields` | text | window | sure |
| Alert Tone 1: Call All Tone, Second Tone Frequency[Hz] | `fields` | text | window | sure |
| Alert Tone 1: Call All Tone, Second Tone Period[10ms] | `fields` | text | window | sure |
| Alert Tone 1: Call All Tone, Third Tone Frequency[Hz] | `fields` | text | window | sure |
| Alert Tone 1: Call All Tone, Third Tone Period[10ms] | `fields` | text | window | sure |
| Alert Tone 1: Call End Tone, Fifth Tone Frequency[Hz] | `fields` | text | window | sure |
| Alert Tone 1: Call End Tone, Fifth Tone Period[10ms] | `fields` | text | window | sure |
| Alert Tone 1: Call End Tone, First Tone Frequency[Hz] | `fields` | text | window | sure |
| Alert Tone 1: Call End Tone, First Tone Period[10ms] | `fields` | text | window | sure |
| Alert Tone 1: Call End Tone, Fourth Tone Frequency[Hz] | `fields` | text | window | sure |
| Alert Tone 1: Call End Tone, Fourth Tone Period[10ms] | `fields` | text | window | sure |
| Alert Tone 1: Call End Tone, Second Tone Frequency[Hz] | `fields` | text | window | sure |
| Alert Tone 1: Call End Tone, Second Tone Period[10ms] | `fields` | text | window | sure |
| Alert Tone 1: Call End Tone, Third Tone Frequency[Hz] | `fields` | text | window | sure |
| Alert Tone 1: Call End Tone, Third Tone Period[10ms] | `fields` | text | window | sure |
| Auto repeater: Auto Repeater A | `fields` | choice | window | sure |
| Auto repeater: Auto Repeater B | `fields` | choice | window | sure |
| Auto repeater: Auto Repeater(UHF) | `fields` | line | window | sure |
| Auto repeater: Auto Repeater(VHF) | `fields` | line | window | sure |
| Auto repeater: Auto Roaming | `fields` | choice | window | sure |
| Auto repeater: Auto Roaming Start Condition | `fields` | choice | window | sure |
| Auto repeater: Auto Roaming at Fixed Time[m] | `fields` | choice | window | sure |
| Auto repeater: Max Freq Of Auto Repeater(UHF) | `fields` | text | window | sure |
| Auto repeater: Max Freq Of Auto Repeater(VHF) | `fields` | text | window | sure |
| Auto repeater: Min Freq Of Auto Repeater(UHF) | `fields` | text | window | sure |
| Auto repeater: Min Freq Of Auto Repeater(VHF) | `fields` | text | window | sure |
| Auto repeater: Out of Range Notify(Times) | `fields` | choice | window | sure |
| Auto repeater: Rep Cc Limit | `fields` | choice | window | sure |
| Auto repeater: Rep Slot PathA | `fields` | choice | window | sure |
| Auto repeater: Rep Slot PathB | `fields` | choice | window | sure |
| Auto repeater: Repeater Check | `fields` | choice | window | sure |
| Auto repeater: Repeater Check Reconnections | `fields` | choice | window | sure |
| Auto repeater: Repeater Out of Range Notify | `fields` | choice | window | sure |
| Auto repeater: Repeater check Interval Set | `fields` | choice | window | sure |
| Auto repeater: Repeater mode | `fields` | choice | window | sure |
| Auto repeater: Roaming Effect Wait[s] | `fields` | choice | window | sure |
| Auto repeater: Roaming Zone | `fields` | line | window | sure |
| BT: BT + int mic | `fields` | choice | window | sure |
| BT: BT + int spk | `fields` | choice | window | sure |
| BT: BT Hold Time | `fields` | choice | window | sure |
| BT: BT MIC Gain | `fields` | choice | window | sure |
| BT: BT On/Off | `fields` | choice | window | sure |
| BT: BT Ptt Hold | `fields` | choice | window | sure |
| BT: BT RX Delay | `fields` | choice | window | sure |
| BT: BT Spk Gain | `fields` | choice | window | sure |
| BT: Backlight Duration | `fields` | choice | window | sure |
| BT: Bt Synchronization ShutDown Host | `fields` | choice | window | sure |
| BT: Bt Vol A | `fields` | choice | window | sure |
| BT: Bt Vol B | `fields` | choice | window | sure |
| BT: Handset Long Key1 P1 | `fields` | choice | window | sure |
| BT: Handset Long Key1 P2 | `fields` | choice | window | sure |
| BT: Handset Long Key1 P3 | `fields` | choice | window | sure |
| BT: Handset Long Key2 P1 | `fields` | choice | window | sure |
| BT: Handset Long Key2 P2 | `fields` | choice | window | sure |
| BT: Handset Long Key2 P3 | `fields` | choice | window | sure |
| BT: Handset Mic Gain | `fields` | choice | window | sure |
| BT: Handset Short Key P1 | `fields` | choice | window | sure |
| BT: Handset Short Key P2 | `fields` | choice | window | sure |
| BT: Handset Short Key P3 | `fields` | choice | window | sure |
| BT: Ptt Sleep Time | `fields` | choice | window | sure |
| BT: Rx Noise Reduction Level | `fields` | choice | window | sure |
| BT: Tx Noise Reduction Level | `fields` | choice | window | sure |
| BT: UpDn Kind | `fields` | choice | window | sure |
| BT: VoxDelay | `fields` | choice | window | sure |
| BT: VoxLevel | `fields` | choice | window | sure |
| DTMF Setting: Auto Reset Time[s] | `fields` | choice | window | sure |
| DTMF Setting: D Code Pause | `fields` | choice | window | sure |
| DTMF Setting: DTMF Interval Character | `fields` | choice | window | sure |
| DTMF Setting: DTMF Self ID | `fields` | text | window | sure |
| DTMF Setting: DTMF Transmitting Time | `fields` | choice | window | sure |
| DTMF Setting: Decoding Response | `fields` | choice | window | sure |
| DTMF Setting: First Digit Time[ms] | `fields` | choice | window | sure |
| DTMF Setting: Group Code | `fields` | choice | window | sure |
| DTMF Setting: M1 | `fields` | text | window | sure |
| DTMF Setting: M10 | `fields` | text | window | sure |
| DTMF Setting: M11 | `fields` | text | window | sure |
| DTMF Setting: M12 | `fields` | text | window | sure |
| DTMF Setting: M13 | `fields` | text | window | sure |
| DTMF Setting: M14 | `fields` | text | window | sure |
| DTMF Setting: M15 | `fields` | text | window | sure |
| DTMF Setting: M16 | `fields` | text | window | sure |
| DTMF Setting: M2 | `fields` | text | window | sure |
| DTMF Setting: M3 | `fields` | text | window | sure |
| DTMF Setting: M4 | `fields` | text | window | sure |
| DTMF Setting: M5 | `fields` | text | window | sure |
| DTMF Setting: M6 | `fields` | text | window | sure |
| DTMF Setting: M7 | `fields` | text | window | sure |
| DTMF Setting: M8 | `fields` | text | window | sure |
| DTMF Setting: M9 | `fields` | text | window | sure |
| DTMF Setting: PTT ID | `fields` | tick | window | sure |
| DTMF Setting: PTT ID Ending(EOT) | `fields` | text | window | sure |
| DTMF Setting: PTT ID Pause Time[s] | `fields` | choice | window | likely |
| DTMF Setting: PTT ID Starting(BOT) | `fields` | text | window | sure |
| DTMF Setting: Pretime[ms] | `fields` | choice | window | sure |
| DTMF Setting: Remotely Kill | `fields` | text | window | sure |
| DTMF Setting: Remotely Stun | `fields` | text | window | sure |
| DTMF Setting: Side Tone | `fields` | tick | window | sure |
| DTMF Setting: Time-Lapse After Encode[ms] | `fields` | choice | window | sure |
| Digital Func: Digital Monitor | `fields` | choice | window | sure |
| Digital Func: Digital Monitor CC | `fields` | choice | window | sure |
| Digital Func: Digital Monitor ID | `fields` | choice | window | sure |
| Digital Func: Digital Remote Stun&Kill | `fields` | choice | window | sure |
| Digital Func: Filter Own ID In MissCall | `fields` | choice | window | sure |
| Digital Func: Group Call Hold Time | `fields` | choice | window | sure |
| Digital Func: Manual Dial -Group TG Hold Time | `fields` | choice | window | sure |
| Digital Func: Manual Dial -Private TG Hold Time | `fields` | choice | window | sure |
| Digital Func: Monitor Slot Hold | `fields` | choice | window | sure |
| Digital Func: Private Call Hold Time | `fields` | choice | window | sure |
| Digital Func: Remote Monitor | `fields` | choice | window | sure |
| Digital Func: SMS Format | `fields` | choice | window | sure |
| Digital Func: TX preamble duration | `fields` | choice | window | sure |
| Digital Func: Voice header repetitions | `fields` | choice | window | sure |
| Display: A Channel Name Color | `fields` | choice | window | sure |
| Display: A Zone Name Colour | `fields` | choice | window | sure |
| Display: B Channel Name Color | `fields` | choice | window | sure |
| Display: B Zone Name Colour | `fields` | choice | window | sure |
| Display: Backlight Delay of TX[s] | `fields` | choice | window | sure |
| Display: Brightness | `fields` | choice | window | sure |
| Display: CH Switching Keeps Last Caller | `fields` | choice | window | sure |
| Display: Call Display Mode | `fields` | choice | window | sure |
| Display: Call End Prompt Box | `fields` | choice | window | sure |
| Display: Call Sign Display Color | `fields` | choice | window | sure |
| Display: Date Display Format | `fields` | choice | window | sure |
| Display: Display Channel Number | `fields` | choice | window | sure |
| Display: Display Current Contact | `fields` | choice | window | sure |
| Display: Display channel type | `fields` | choice | window | sure |
| Display: Display color code | `fields` | choice | window | sure |
| Display: Display time slot | `fields` | choice | window | sure |
| Display: Last Caller | `fields` | choice | window | sure |
| Display: Menu Exit Time[s] | `fields` | choice | window | sure |
| Display: Separate display | `fields` | choice | window | sure |
| Display: Show Last Call On Launch | `fields` | choice | window | sure |
| Display: Standby BK Picture | `fields` | choice | window | sure |
| Display: Standby Char Color | `fields` | choice | window | sure |
| Display: Time Display | `fields` | choice | window | sure |
| Display: Volume Bar | `fields` | choice | window | sure |
| GPS/Ranging: Distance Unit | `fields` | choice | window | sure |
| GPS/Ranging: GPS | `fields` | choice | window | sure |
| GPS/Ranging: GPS Mode | `fields` | choice | window | sure |
| GPS/Ranging: GPS Roaming | `fields` | choice | window | sure |
| GPS/Ranging: GPS Template Information | `fields` | choice | window | sure |
| GPS/Ranging: GPS Template Text | `fields` | text | window | sure |
| GPS/Ranging: Get GPS Positioning | `fields` | choice | window | sure |
| GPS/Ranging: Ranging Interval[s] | `fields` | choice | window | sure |
| GPS/Ranging: Time Zone | `fields` | choice | window | sure |
| Key Function: Forced Lock Key | `fields` | choice | window | sure |
| Key Function: Key Lock | `fields` | choice | window | sure |
| Key Function: Keyboard Lock | `fields` | choice | window | sure |
| Key Function: Knob Lock | `fields` | choice | window | sure |
| Key Function: Long Key P1 | `fields` | choice | window | sure |
| Key Function: Long Key P2 | `fields` | choice | window | sure |
| Key Function: Long Key P3 | `fields` | choice | window | sure |
| Key Function: Long Key P4 | `fields` | choice | window | sure |
| Key Function: Long Key P5 | `fields` | choice | window | sure |
| Key Function: Long Key P6 | `fields` | choice | window | sure |
| Key Function: Long Key PA | `fields` | choice | window | sure |
| Key Function: Long Key PB | `fields` | choice | window | sure |
| Key Function: Long Key PC | `fields` | choice | window | sure |
| Key Function: Long Key PD | `fields` | choice | window | sure |
| Key Function: Long Key Push(CH selector) | `fields` | choice | window | sure |
| Key Function: Long Key Time[s] | `fields` | choice | window | sure |
| Key Function: Short Key P1 | `fields` | choice | window | sure |
| Key Function: Short Key P2 | `fields` | choice | window | sure |
| Key Function: Short Key P3 | `fields` | choice | window | sure |
| Key Function: Short Key P4 | `fields` | choice | window | sure |
| Key Function: Short Key P5 | `fields` | choice | window | sure |
| Key Function: Short Key P6 | `fields` | choice | window | sure |
| Key Function: Short Key PA | `fields` | choice | window | sure |
| Key Function: Short Key PB | `fields` | choice | window | sure |
| Key Function: Short Key PC | `fields` | choice | window | sure |
| Key Function: Short Key PD | `fields` | choice | window | sure |
| Key Function: Short Key Push(CH selector) | `fields` | choice | window | sure |
| Key Function: Side Key Lock | `fields` | choice | window | sure |
| Other: Address Book Is Sent With Its Own Code | `fields` | choice | window | sure |
| Other: Analog Call Hold Time[s] | `fields` | choice | window | sure |
| Other: Encryption Type | `fields` | choice | window | sure |
| Other: Fan Open | `fields` | choice | window | sure |
| Other: Frequency Step | `fields` | choice | window | sure |
| Other: HandOpMode | `fields` | choice | window | sure |
| Other: Language | `fields` | unknown | window | unknown |
| Other: Microphone Speaker Path | `fields` | choice | window | sure |
| Other: Priority Zone A | `fields` | line | window | sure |
| Other: Priority Zone B | `fields` | line | window | sure |
| Other: SQL Level(A) | `fields` | choice | window | sure |
| Other: SQL Level(B) | `fields` | choice | window | sure |
| Other: Speaker Mode | `fields` | choice | window | sure |
| Other: TBST | `fields` | choice | window | sure |
| Other: TOT | `fields` | choice | window | sure |
| Other: TOT Predict | `fields` | choice | window | sure |
| Other: TOT rekey time[s] | `fields` | choice | window | sure |
| Other: Weather Alarm | `fields` | choice | window | sure |
| Other: Weather Channel | `fields` | choice | window | sure |
| Power Save: Auto Shutdown | `fields` | choice | window | sure |
| Power Save: Auto Shutdown Type | `fields` | choice | window | sure |
| Power-on: Default Startup Channel | `fields` | choice | window | sure |
| Power-on: Power-on Display, line 1 | `fields` | text | window | sure |
| Power-on: Power-on Display, line 2 | `fields` | text | window | sure |
| Power-on: Power-on Interface | `fields` | choice | window | sure |
| Power-on: Power-on Password | `fields` | choice | window | sure |
| Power-on: Power-on Password Char | `fields` | text | window | sure |
| Power-on: Startup Channel A | `fields` | line | window | sure |
| Power-on: Startup Channel B | `fields` | line | window | sure |
| Power-on: Startup Zone A | `fields` | line | window | sure |
| Power-on: Startup Zone B | `fields` | line | window | sure |
| Record: Record Function | `fields` | choice | window | sure |
| STE: STE Type Of CTCSS | `fields` | choice | window | sure |
| STE: STE When No Signal | `fields` | choice | window | sure |
| STE: Ste Time | `fields` | choice | window | sure |
| Talk Alias Settings: Alias Data Format | `fields` | choice | window | sure |
| Talk Alias Settings: Alias Display Priority | `fields` | choice | window | sure |
| VFO Scan: VFO Scan End Freq(UHF) | `fields` | text | window | sure |
| VFO Scan: VFO Scan End Freq(VHF) | `fields` | text | window | sure |
| VFO Scan: VFO Scan Start Freq(UHF) | `fields` | text | window | sure |
| VFO Scan: VFO Scan Start Freq(VHF) | `fields` | text | window | sure |
| VFO Scan: VFO Scan Type | `fields` | choice | window | sure |
| Volume/Audio: Ana Mic Gain | `fields` | choice | window | sure |
| Volume/Audio: Digi Mic Gain | `fields` | choice | window | sure |
| Volume/Audio: Enhanced Sound Quality | `fields` | choice | window | sure |
| Volume/Audio: Maximum Volume | `fields` | choice | window | sure |
| Work Mode: Choose Working Mode | `fields` | choice | window | sure |
| Work Mode: Display mode | `fields` | choice | window | sure |
| Work Mode: MEM Zone(A) | `fields` | line | window | sure |
| Work Mode: MEM Zone(B) | `fields` | line | window | sure |
| Work Mode: Main Channel Set | `fields` | choice | window | sure |
| Work Mode: Sub-Channel Mode | `fields` | choice | window | sure |
| Work Mode: VF/MR(A) | `fields` | choice | window | sure |
| Work Mode: VF/MR(B) | `fields` | choice | window | sure |
| 5Tone Setting: Information Decoding Response | `lists`, 5Tone information | choice | window | sure |
| 5Tone Setting: Information Function Name | `lists`, 5Tone information | text | window | sure |
| 5Tone Setting: Information Function Option | `lists`, 5Tone information | choice | window | sure |
| 5Tone Setting: Information ID | `lists`, 5Tone information | text | window | sure |
| Hot Key: State Information | `lists`, HotKey_State | text | export: `export[1]` | sure |
| Hot Key: Mode | `lists`, HotKey_HotKey | text | export: `export[1]` | sure |
| Hot Key: Menu | `lists`, HotKey_HotKey | text | export: `export[2]` | sure |
| Hot Key: Call Type | `lists`, HotKey_HotKey | text | export: `export[3]` | sure |
| Hot Key: Call Object | `lists`, HotKey_HotKey | text | export: `export[4]` | sure |
| Hot Key: Digi Call Type | `lists`, HotKey_HotKey | text | window; the export has its own words in `export[8]`; depends on a second setting, see the table above | likely |
| Hot Key: Content | `lists`, HotKey_HotKey | text | window; the export has its own words in `export[9]` | sure |
| Channel: 2TONE Decode | `lists`, Channel | line | window; the export has its own words in `export[34]` | sure |
| Channel: 2Tone ID | `lists`, Channel | line | window; the export has its own words in `export[17]` | sure |
| Channel: 5Tone ID | `lists`, Channel | line | window; the export has its own words in `export[18]` | sure |
| Channel: AES Digital Encryption | `lists`, Channel | line | window | sure |
| Channel: APRS RX | `lists`, Channel | tick | export: `export[37]` | sure |
| Channel: APRS Report Type | `lists`, Channel | choice | export: `export[40]` | sure |
| Channel: ARC4 Encryption Code | `lists`, Channel | line | window | sure |
| Channel: Analog APRS PTT Mode | `lists`, Channel | choice | export: `export[38]` | sure |
| Channel: Analog APRS Report Freq | `lists`, Channel | choice | window | sure |
| Channel: Auto Scan | `lists`, Channel | tick | export: `export[49]` | sure |
| Channel: BT Hands Free | `lists`, Channel | tick | window | sure |
| Channel: Band Width | `lists`, Channel | choice | window; the export has its own words in `export[6]`; depends on a second setting, see the table above | sure |
| Channel: Busy Lock/TX Permit | `lists`, Channel | text | export: `export[13]` | sure |
| Channel: CTCSS/DCS Decode | `lists`, Channel | choice | window | sure |
| Channel: CTCSS/DCS Encode | `lists`, Channel | choice | window | sure |
| Channel: Call Confirmation | `lists`, Channel | tick | export: `export[30]` | sure |
| Channel: Channel Name | `lists`, Channel | text | export: `export[1]` | sure |
| Channel: Channel Type | `lists`, Channel | choice | export: `export[4]` | sure |
| Channel: Color Code | `lists`, Channel | choice | window; the export has its own words in `export[20]`; depends on a second setting, see the table above | sure |
| Channel: Compander | `lists`, Channel | tick | window | sure |
| Channel: Correct Frequency[Hz] | `lists`, Channel | text | export: `export[42]` | sure |
| Channel: Custom CTCSS | `lists`, Channel | text | export: `export[33]` | sure |
| Channel: Custom Scrambler | `lists`, Channel | choice | window | sure |
| Channel: DMR MODE | `lists`, Channel | choice | window; the export has its own words in `export[45]`; depends on a second setting, see the table above | sure |
| Channel: DTMF ID | `lists`, Channel | line | window; the export has its own words in `export[16]` | sure |
| Channel: DataACK Disable | `lists`, Channel | tick | export: `export[46]` | sure |
| Channel: Decode Tone | `lists`, Channel | text | export: `export[7]` | sure |
| Channel: Digital APRS PTT Mode | `lists`, Channel | choice | export: `export[39]` | sure |
| Channel: Digital APRS Report Channel | `lists`, Channel | choice | export: `export[41]` | sure |
| Channel: Digital Encryption | `lists`, Channel | choice | window | sure |
| Channel: Encode Tone | `lists`, Channel | text | export: `export[8]` | sure |
| Channel: Exclude Channel From Roaming | `lists`, Channel | choice | export: `export[44]` (other words than in `fields`) | sure |
| Channel: Extend Encryption Type | `lists`, Channel | choice | window | sure |
| Channel: Multiple key | `lists`, Channel | choice | window | sure |
| Channel: Optional Signal | `lists`, Channel | choice | window; the export has its own words in `export[15]`; depends on a second setting, see the table above | sure |
| Channel: PTT ID | `lists`, Channel | choice | export: `export[19]` | sure |
| Channel: PTT Prohibit | `lists`, Channel | tick | export: `export[24]` | sure |
| Channel: R5ToneEot | `lists`, Channel | line | window; the export has its own words in `export[48]` | sure |
| Channel: R5toneBot | `lists`, Channel | line | window; the export has its own words in `export[47]` | sure |
| Channel: Radio ID | `lists`, Channel | text | export: `export[12]` | sure |
| Channel: Random key | `lists`, Channel | choice | window | sure |
| Channel: Ranging | `lists`, Channel | tick | export: `export[35]` | sure |
| Channel: Receive Frequency | `lists`, Channel | text | export: `export[2]` | sure |
| Channel: Receive Group List | `lists`, Channel | text | export: `export[23]` | sure |
| Channel: Reverse | `lists`, Channel | tick | export: `export[25]` | sure |
| Channel: SMS Confirmation | `lists`, Channel | tick | export: `export[43]` | sure |
| Channel: SMS Forbid | `lists`, Channel | choice | window | sure |
| Channel: Scan List | `lists`, Channel | text | export: `export[22]` | sure |
| Channel: Scrambler Set | `lists`, Channel | choice | window | sure |
| Channel: Send Talker Alias | `lists`, Channel | tick | export: `export[50]` | sure |
| Channel: Slot | `lists`, Channel | choice | export: `export[21]` (other words than in `fields`) | sure |
| Channel: Squelch Mode | `lists`, Channel | text | window; the export has its own words in `export[14]`; depends on a second setting, see the table above | sure |
| Channel: TDMA Adaptive | `lists`, Channel | tick | export: `export[27]` | sure |
| Channel: TX Interrupt | `lists`, Channel | choice | window | sure |
| Channel: Talk Around(Simplex) | `lists`, Channel | tick | window; the export has its own words in `export[31]`; depends on a second setting, see the table above | sure |
| Channel: Transmit Frequency | `lists`, Channel | text | export: `export[3]` | sure |
| Channel: Transmit Power | `lists`, Channel | choice | export: `export[5]` | sure |
| Channel: Work Alone | `lists`, Channel | tick | export: `export[32]` | sure |
| Radio ID List: Radio ID | `lists`, RadioIDList | text | export: `export[1]` | sure |
| Radio ID List: Radio ID Name | `lists`, RadioIDList | text | export: `export[2]` | sure |
| Zone: A Channel | `lists`, Zone | text | window; the export has its own words in `export[5]` | sure |
| Zone: B Channel | `lists`, Zone | text | window; the export has its own words in `export[8]` | sure |
| Zone: Zone Hide | `lists`, Zone | tick | export: `export[11]` | sure |
| Zone: Zone Name | `lists`, Zone | text | export: `export[1]` | sure |
| Scan List: Digi Group Hold Times | `lists`, ScanList | choice | window | sure |
| Scan List: Digi Pri Hold Times | `lists`, ScanList | choice | window | sure |
| Scan List: Dropout Delay Time[s] | `lists`, ScanList | choice | export: `export[16]` | sure |
| Scan List: Dwell Time[s] | `lists`, ScanList | choice | export: `export[17]` | sure |
| Scan List: Look Back Time A[s] | `lists`, ScanList | choice | export: `export[14]` | sure |
| Scan List: Look Back Time B[s] | `lists`, ScanList | choice | export: `export[15]` | sure |
| Scan List: Priority Channel 1 | `lists`, ScanList | text | window; the export has its own words in `export[7]` | sure |
| Scan List: Priority Channel 2 | `lists`, ScanList | text | export: `export[10]` | sure |
| Scan List: Priority Channel Select | `lists`, ScanList | choice | export: `export[6]` | sure |
| Scan List: Revert Channel | `lists`, ScanList | text | export: `export[13]` | sure |
| Scan List: Scan List Name | `lists`, ScanList | text | export: `export[1]` | sure |
| Analog Address Book: Name | `lists`, AnalogAddressBook | text | export: `export[2]` | sure |
| Analog Address Book: Number | `lists`, AnalogAddressBook | text | export: `export[1]` | sure |
| Contact/Talk Groups: Call Alert | `lists`, ContactTalkGroups | text | window; the export has its own words in `export[4]`; depends on a second setting, see the table above | sure |
| Contact/Talk Groups: Call Type | `lists`, ContactTalkGroups | choice | export: `export[3]` | sure |
| Contact/Talk Groups: Name | `lists`, ContactTalkGroups | text | export: `export[2]` | sure |
| Contact/Talk Groups: TG/DMR ID | `lists`, ContactTalkGroups | text | window; the export has its own words in `export[1]`; depends on a second setting, see the table above | sure |
| Digital Contact List 1: Call Alert | `lists`, DigitalContactList | text | window; the export has its own words in `export[9]`; depends on a second setting, see the table above | sure |
| Digital Contact List 1: Call Type | `lists`, DigitalContactList | choice | export: `export[8]`; depends on a second setting, see the table above | sure |
| Digital Contact List 1: City | `lists`, DigitalContactList | text | export: `export[4]` | sure |
| Digital Contact List 1: Country | `lists`, DigitalContactList | text | export: `export[6]` | sure |
| Digital Contact List 1: Name | `lists`, DigitalContactList | text | export: `export[3]` | sure |
| Digital Contact List 1: Remarks | `lists`, DigitalContactList | text | export: `export[7]` | sure |
| Digital Contact List 1: Repeater Number | `lists`, DigitalContactList | text | export: `export[2]` | sure |
| Digital Contact List 1: State/Prov | `lists`, DigitalContactList | text | export: `export[5]` | sure |
| Digital Contact List 1: TG/DMR ID | `lists`, DigitalContactList | text | window; the export has its own words in `export[1]`; depends on a second setting, see the table above | sure |
| Friend List: TG/DMR ID | `lists`, Friend List | text | window | sure |
| Prefabricated SMS: Content | `lists`, PrefabricatedSMS | text | export: `export[1]` | sure |
| FM: Frequency[MHz] | `lists`, FM | text | export: `export[1]` (other words than in `fields`) | sure |
| FM: Scan | `lists`, FM | choice | export: `export[2]` | sure |
| Receive Group Call List: Receive Group Name | `lists`, ReceiveGroupCallList | text | export: `export[1]` | sure |
| Encryption Code: Encryption Id | `lists`, Encryption Code | text | window | sure |
| Encryption Code: Encryption Key | `lists`, Encryption Code | text | as typed | sure |
| Auto Repeater Offset Frequencys: Offset Frequency[MHz] | `lists`, AutoRepeaterOffsetFrequencys | text | export: `export[1]` (other words than in `fields`) | sure |
| 2Tone decode: Response | `lists`, 2Tone decode | choice | window | sure |
| 2Tone decode: 2nd Tone Frequency[Hz] | `lists`, 2Tone decode | text | window | sure |
| 2Tone decode: Name | `lists`, 2Tone decode | text | window | sure |
| 2Tone decode: 1st Tone Frequency[Hz] | `lists`, 2Tone decode | text | window | sure |
| Roaming Channel: Color Code | `lists`, RoamingChannel | choice | export: `export[3]` | sure |
| Roaming Channel: Name | `lists`, RoamingChannel | text | export: `export[5]` | sure |
| Roaming Channel: Receive Frequency | `lists`, RoamingChannel | text | export: `export[1]` | sure |
| Roaming Channel: Slot | `lists`, RoamingChannel | choice | export: `export[4]` | sure |
| Roaming Channel: Transmit Frequency | `lists`, RoamingChannel | text | export: `export[2]` | sure |
| Roaming Zone: Roaming Zone Name | `lists`, RoamingZone | text | export: `export[1]` | sure |
| AM Air: Frequency[MHz] | `lists`, AMAir | text | export: `export[1]` (other words than in `fields`) | sure |
| AM Air: Name | `lists`, AMAir | text | window | sure |
| AM Air: Scan | `lists`, AMAir | choice | export: `export[2]` (other words than in `fields`) | sure |
| GPS Roaming: East or West | `tables`, GPSRoaming | choice | export: `export[5]` (other words than in `fields`) | sure |
| GPS Roaming: Latitude Degree | `tables`, GPSRoaming | choice | export: `export[2]` | sure |
| GPS Roaming: Latitude Minute | `tables`, GPSRoaming | text | export: `export[6]`, `export[7]` (other words than in `fields`) | sure |
| GPS Roaming: Longtitude Degree | `tables`, GPSRoaming | choice | export: `export[4]` | sure |
| GPS Roaming: Longtitude Minute | `tables`, GPSRoaming | text | export: `export[8]`, `export[9]` (other words than in `fields`) | sure |
| GPS Roaming: North or South | `tables`, GPSRoaming | choice | export: `export[3]` (other words than in `fields`) | sure |
| GPS Roaming: OnOff | `tables`, GPSRoaming | choice | export: `export[0]` (other words than in `fields`) | sure |
| GPS Roaming: Radius | `tables`, GPSRoaming | text | export: `export[10]` (in metres; `fields` has feet if Distance Unit is `Inch System`) | sure |
| GPS Roaming: Zone | `tables`, GPSRoaming | line | window; the export has its own words in `export[1]` | sure |
| GPS Roaming, tab ddd.ddddd: East or West | `tables`, GPSRoaming | choice | export: `export[5]` (other words than in `fields`) | sure |
| GPS Roaming, tab ddd.ddddd: Latitude Degree | `tables`, GPSRoaming | text | export: `export[2]`, `export[6]`, `export[7]` (other words than in `fields`) | sure |
| GPS Roaming, tab ddd.ddddd: Longtitude Degree | `tables`, GPSRoaming | text | export: `export[4]`, `export[8]`, `export[9]` (other words than in `fields`) | sure |
| GPS Roaming, tab ddd.ddddd: North or South | `tables`, GPSRoaming | choice | export: `export[3]` (other words than in `fields`) | sure |
| AES Encryption Code: Encryption Id | `tables`, AES Encryption Code | text | window | sure |
| AES Encryption Code: Encryption Key | `tables`, AES Encryption Code | text | as typed | sure |
| ARC4 Encryption Code: Encryption ID | `tables`, ARC4 Encryption Code | text | as typed | sure |
| ARC4 Encryption Code: No. | `tables`, ARC4 Encryption Code | text | window | sure |

Rows of the coverage table that aren't a field of this name:

| row | where it is |
|---|---|
| 5Tone Setting: Information ID NO. | it only chooses which line of the list `5Tone information` is shown and isn't stored. The lines have it as `line`; all fields "5Tone Setting: Information ..." are in that list |
| list of channels: every column of the import | `lists`, Channel, `export` |
| list of radio IDs | `lists`, RadioIDList |
| list of contacts and talk groups | `lists`, ContactTalkGroups |
| members of a zone, A Channel, Zone Hide | `lists`, Zone: `members`, and `export` 2, 5, 8, 11 |
| members of a scan list | `lists`, ScanList: `members`, `export` 2 |
| members of a receive group | `lists`, ReceiveGroupCallList: `members`, `export` 2 and 3 |
| list of roaming channels | `lists`, RoamingChannel |
| members of a roaming zone | `lists`, RoamingZone: `members`, `export` 2 |
| FM list | `lists`, FM |
| AM Air list | `lists`, AMAir. The window is the judge of the names: `fields`, "AM Air: Name" (the export has a letter 0 and spaces behind the name) |
| analog address book | `lists`, AnalogAddressBook |
| prefabricated messages | `lists`, PrefabricatedSMS |
| digital contact list | `lists`, DigitalContactList |
| GPS Roaming lines | `tables`, GPSRoaming |
| 5Tone encode table | `lists`, 5ToneEncode |
| 2Tone encode table | `lists`, 2ToneEncode |
| APRS receive filters (32 lines: on, call sign, SSID) | `tables`, APRS: columns `Receive Filter1`, `Call Sign1`, `SSID1` ... `SSID32` |
| Hot Key: Analog Quick Call | `tables`, HotKey_QuickCall |
| Hot Key: keys (Mode, Menu, Call Type, Call Object, Digi Call Type, Content) | `lists`, HotKey_HotKey |
| 2Tone decode table | `lists`, 2Tone decode |
| Friend List | `lists`, Friend List: the TG/DMR ID of the contact in "Friend List: TG/DMR ID". The file names the line of the contact, up to line 500,000 |

## Fields that may be unknown

These are the only places where `{"unknown": ...}` is expected in a file that is not damaged:

The layout has the whole list, field by field, with each condition: `unknown_when` in anytone-rdt-d578uv-layout.json, and "Where a value can be unknown" in anytone-rdt-d578uv-layout.md. In short:

- Other: Language; Channel, column `AES Digital Encryption`; ScanList, column `Scan Mode`; APRS, the column without a name: in every file. Each has the same value in all samples (layout, "always_seen"), so its place in the file isn't known, and no other value is known either.
- HotKey_HotKey, column 6 (`Call Object TG/DMR ID`) for a key k without a channel in line k: the CPS exports something there that isn't in the file.
- VFO Scan: the four frequencies, if they have more than 7 figures (the window rounds to 7, so the CPS doesn't write such a number itself).
- A line that doesn't exist, where the table above says so, or that a cell of an export names and for which no sample shows what the CPS exports. No window was opened, and nothing exported, in such a state.
- The cases of the table "Boxes that depend on a second setting", in its last column.
- Channel, the lines 4001 and 4002: the fields of the window in the cases that no picture of these two lines shows (see above). The cells of `export` aren't touched.
- 5Tone Setting: Information Function Name with "Squelch Off", if there is a text in the file. In all samples it is empty.
- AES Encryption Code: Encryption Key, if its number of letters is 0: the window was confirmed without a key.
- APRS: Aprs Alt Data with the unit `Meter`, for some numbers of feet in the file: 189 of the numbers up to 9999, among them 625, 1875, 3125, 4375, 5625, 6875, 8125, 9375, which are exactly half a metre more than a whole number. The window shows the feet times 0.3048, rounded, or divided by 3.28084 or 3.2808; the samples fit all of these, and don't show how a half is rounded. Where they give different metres, the value is unknown. A number that was typed in metres is never one of these; they can be there if feet were typed and the unit was changed afterwards.
- A code that no sample has. The layout names this at each field ("if the code in ... isn't one of those given"). The file can be damaged then; but it can also be a choice or a letter that the CPS takes and that no sample has.

Fields that are called "likely" above are given like others; what isn't settled is in anytone-rdt-d578uv-layout.md.
