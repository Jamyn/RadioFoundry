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
| Other: Priority Zone A | the name | the first line that is there if the missing line is in front, between or behind. If the list is empty: the box is empty. |
| Other: Priority Zone B | the name | the first line that is there if the missing line is in front, between or behind. If the list is empty: the box is empty. |
| Power-on: Startup Zone A | the name | the first line that is there if the missing line is in front, between or behind. If the list is empty: the box is empty. |
| Power-on: Startup Zone B | the name | the first line that is there if the missing line is in front, between or behind. If the list is empty: the box is empty. |
| Auto repeater: Roaming Zone | the name | the first line that is there if the missing line is in front, between or behind. If the list is empty: the box is empty. |
| Power-on: Startup Channel A | `VFO`, or the name of the channel; it counts the members of the zone | If the zone isn't there, the member with this number of the first line that is there if the missing line is between or behind; unknown if the missing line is in front. If there is no zone at all: `VFO`, whatever member the file names. If the zone has fewer members than this number: `VFO`, and `missing_member` has the number that is in the file |
| Power-on: Startup Channel B | the same | If the zone isn't there, the member with this number of the first line that is there if the missing line is between or behind; unknown if the missing line is in front. If there is no zone at all: `VFO`, whatever member the file names. With fewer members: the same |
| APRS: Report Channel 1 | the name; only digital channels are offered | `Current Channel` if the missing line is in front or between, or if a channel that is there but isn't offered is in front or between; unknown if the missing line is behind, or if a channel that is there but isn't offered is behind. If nothing is offered: unknown. An analog channel counts as not offered. The export has the number that is in the file |
| APRS: Report Channel 2 | the same | `Current Channel` if the missing line is in front or between, or if a channel that is there but isn't offered is in front, between or behind; unknown if the missing line is behind. If nothing is offered: unknown. |
| APRS: Report Channel 3 | the same | `Current Channel` if the missing line is in front or between, or if a channel that is there but isn't offered is in front or between; unknown if the missing line is behind, or if a channel that is there but isn't offered is behind. If nothing is offered: unknown. |
| APRS: Report Channel 4 | the same | `Current Channel` if the missing line is in front or between, or if a channel that is there but isn't offered is in front or between; unknown if the missing line is behind, or if a channel that is there but isn't offered is behind. If nothing is offered: unknown. |
| APRS: Report Channel 5 | the same | `Current Channel` if the missing line is in front or between, or if a channel that is there but isn't offered is in front or between; unknown if the missing line is behind, or if a channel that is there but isn't offered is behind. If nothing is offered: unknown. |
| APRS: Report Channel 6 | the same | `Current Channel` if the missing line is in front or between, or if a channel that is there but isn't offered is in front or between; unknown if the missing line is behind, or if a channel that is there but isn't offered is behind. If nothing is offered: unknown. |
| APRS: Report Channel 7 | the same | `Current Channel` if the missing line is in front or between, or if a channel that is there but isn't offered is in front or between; unknown if the missing line is behind, or if a channel that is there but isn't offered is behind. If nothing is offered: unknown. |
| APRS: Report Channel 8 | the same | `Current Channel` if the missing line is in front or between, or if a channel that is there but isn't offered is in front or between; unknown if the missing line is behind, or if a channel that is there but isn't offered is behind. If nothing is offered: unknown. |
| Alarm Setting: Analog Emergency Channel | the name; only analog channels, without Channel VFO A and B | the first line that is offered if the missing line is in front, between or behind, or if a channel that is there but isn't offered is in front; unknown if a channel that is there but isn't offered is between or behind. If nothing is offered: the box is empty. |
| Alarm Setting: Digital Emergency Channel | the name; only digital channels, without Channel VFO A and B | the first line that is offered if the missing line is in front, between or behind, or if a channel that is there but isn't offered is between; unknown if a channel that is there but isn't offered is in front or behind. If nothing is offered: the box is empty. When the chosen channel is deleted, the CPS writes the first digital one into the file itself |
| Alarm Setting: Analog Emergency ID | with Analog ENI Type Select `DTMF`: the NUMBER of the line of the DTMF codes. With `None` the box is empty | the first line that is there if the missing line is between; unknown if the missing line is in front or behind. If the list is empty: the box is empty. |
| Alarm Setting: Analog Emergency ID | with `5Tone`: the NUMBER of the line of the 5Tone codes | unknown. If the list is empty: the box is empty. |
| AM/FM: FM Work Channel | the NUMBER of the line | the first line that is there if the missing line is in front, between or behind. If the list is empty: the box is empty. Five pictures (`tick-01-b-entered-21`, `wanted-08-alias-entered-21`, `-amateur-entered-22`, `-d-entered-22`, `-e-entered-21`) show the box with the first line of the list in new codeplugs without line 1. But another tab of Optional Setting had been confirmed before in each of them, and the CPS writes the first line that is there into the file then, though nobody touched the box. So they don't show what the box has for a line that isn't there |
| AM/FM: AM Work Channel | the NUMBER of the line | the first line that is there if the missing line is behind; unknown if the missing line is between. Line 1 is always there, also if it has no record: the box shows `1` then. |
| Work Mode: MEM Zone(A) | the name | the first line that is there if the missing line is in front or between; unknown if the missing line is behind. If the list is empty: the box is empty. When the chosen zone is deleted, the CPS writes the first line that is there into the file itself |
| Work Mode: MEM Zone(B) | the name | the first line that is there if the missing line is in front; unknown if the missing line is between or behind. If the list is empty: the box is empty. The same as for (A) |
| Auto repeater: Auto Repeater(UHF) | `Off`, or the offset frequency as it is exported | unknown. If the list is empty: unknown. |
| Auto repeater: Auto Repeater(VHF) | the same | unknown. If the list is empty: unknown. |
| Channel: ARC4 Encryption Code | `Off`, or the No. that stands on the line | A line without a number (`Off`): `Off` if it is in front of all lines with a number and its Encryption ID is empty; `Off` if it is behind all lines with a number and its Encryption ID is empty; `Off` if it is between two lines with a number and its Encryption ID is empty; `Off` if it is in a table in which no line has a number and its Encryption ID is empty; else unknown. `missing_line` has the line. |
| Channel: AES Digital Encryption | `Off`, or the Encryption Id that stands on the line | A line without a number (`Off`): `Off` if it is in front of all lines with a number and its Encryption Key is still there; `Off` if it is behind all lines with a number and its Encryption Key is still there; `Off` if it is between two lines with a number and its Encryption Key is still there; `Off` if it is in a table in which no line has a number and its Encryption Key is still there; else unknown. `missing_line` has the line. |
| Channel: DTMF ID | the NUMBER of the line in DTMFEncode | the first line that is there if the missing line is in front; unknown if the missing line is between or behind. If the list is empty: the box is empty. |
| Channel: 2Tone ID | the NUMBER of the line in 2ToneEncode | the first line that is there if the missing line is in front; unknown if the missing line is between or behind. If the list is empty: the box is empty. |
| Channel: 5Tone ID | the NUMBER of the line in 5ToneEncode | the first line that is there if the missing line is in front; unknown if the missing line is between or behind. If the list is empty: the box is empty. |
| Channel: 2TONE Decode | the NUMBER of the line in 2Tone decode | the first line that is there for 0 in the file, which is no line at all; unknown if the missing line is in front, between or behind. If the list is empty: the box is empty. |
| Channel: R5toneBot | the NUMBER of the line in 5ToneEncode, or `customize` (100 in the file) | the first line that is there if the missing line is in front, between or behind. If the list is empty: `customize`, for every number (pictures: 10 numbers, from 0 to 99). |
| Channel: R5ToneEot | the same | the first line that is there if the missing line is in front, between or behind. If the list is empty: `customize`, for every number (pictures: 10 numbers, from 0 to 99). |
| Channel: Radio ID | the name | the first line that is there if the missing line is in front; unknown if the missing line is between or behind. If the list is empty: the box is empty. |
| Channel: Scan List | `None`, or the name | `None` if the whole list is empty; unknown if the missing line is in front, between or behind |
| Channel: Receive Group List | `None`, or the name | unknown |
| Scan List: Priority Channel 1 | `Off`, `Current Channel`, or the name of a member | If the missing line is in front: `Off`. If the missing line is between: `Off`; if no member is there: the same. Unknown: the missing line is behind; the whole list is empty; the channel is there but is no member. A channel that is there but is no member of the list: unknown, for the cells too |
| Scan List: Priority Channel 2 | the same | If the missing line is between: `Off`; if no member is there: the same. Unknown: the missing line is in front; the missing line is behind; the whole list is empty; the channel is there but is no member. |
| Zone: A Channel | the name | If the missing line is between: the first member; if no member is there: the box is empty. Unknown: the missing line is in front; the missing line is behind; the whole list is empty; the channel is there but is no member. The export has empty cells for a missing line |
| Zone: B Channel | the name | If the missing line is in front: the first member, but only where this is also the next member behind the missing one, if that is a member, else unknown; if no member is there: unknown. If the missing line is between: the first member; if no member is there: the box is empty. If the channel is there but is no member and the file names line 1: the first member; if no member is there: the box is empty. Unknown: the missing line is behind; the whole list is empty; the channel is there but is no member and the file names another line. The export has empty cells for a missing line, and the name of a channel that is there but is no member |
| GPS Roaming: Zone | the name of the zone (the export has its number, counted from 0) | the box is empty if the missing line is in front, between or behind. If the list is empty: the box is empty. |
| Hot Key: Call Object | with Call Type `Digital`: `Off`, or the name of the contact | the box is empty if the missing line is in front, between or behind; unknown if the whole list is empty |
| Hot Key: Content | with Digi Call Type `Hot Text`: `Off`, or the text of the line of PrefabricatedSMS | If the missing line is between: `Off`. Unknown: the missing line is in front; the missing line is behind; the whole list is empty. The export has the number |
| Hot Key: Content | with `State Information`: `Off`, or the text of the line of HotKey_State | If the missing line is between: `Off`. Unknown: the missing line is in front; the missing line is behind; the whole list is empty. The export has the number |

With "the first line that is there" the value has the `line` of this one. "The first member" is the first one in the order of the members that is there, not the one with the lowest number. The number that is in the file is beside it in each case, known or not, as `missing_line`: `{"unknown": "...", "missing_line": 7}`.

**The cells of an export** are known by the same rule, each for itself:

| list, columns | what the export has for a line that isn't there |
|---|---|
| HotKey_HotKey, `export[4]` "Call Object" | empty if the missing line is in front, between or behind; unknown if the whole list is empty |
| HotKey_HotKey, `export[5]` "Call Object Call Type" | empty if the missing line is in front or between; unknown if the missing line is behind, or if the whole list is empty |
| HotKey_HotKey, `export[7]` "Digi Call Type" | `-1` if the missing line is in front or between; unknown if the missing line is behind, or if the whole list is empty |
| Channel, `export[9]` "Contact", `export[10]` "Contact Call Type" | empty if the missing line is in front, between or behind, or if the whole list is empty |
| Channel, `export[11]` "Contact TG/DMR ID" | `-1` if the missing line is in front, between or behind, or if the whole list is empty |
| Channel, `export[12]` "Radio ID" | empty if the missing line is in front, or if the whole list is empty; unknown if the missing line is between or behind |
| Channel, `export[22]` "Scan List" | `None` if the whole list is empty; unknown if the missing line is in front, between or behind |
| Channel, `export[23]` "Receive Group List" | unknown |
| Zone, `export[2]` "Zone Channel Member", `export[3]` "Zone Channel Member RX Frequency", `export[4]` "Zone Channel Member TX Frequency" | empty for this member if the missing line is in front or between; unknown if the missing line is behind, or if the whole list is empty |
| Zone, `export[5]` "A Channel", `export[6]` "A Channel RX Frequency", `export[7]` "A Channel TX Frequency" | empty if the missing line is between; unknown if the missing line is in front or behind, or if the whole list is empty |
| Zone, `export[8]`, `export[9]` "B Channel RX Frequency", `export[10]` "B Channel TX Frequency" | empty if the missing line is in front or between; unknown if the missing line is behind, or if the whole list is empty |
| ScanList, `export[2]` "Scan Channel Member", `export[3]` "Scan Channel Member RX Frequency", `export[4]` "Scan Channel Member TX Frequency" | empty for this member if the missing line is in front or between; unknown if the missing line is behind, or if the whole list is empty |
| ScanList, `export[7]` "Priority Channel 1", `export[8]` "Priority Channel 1 RX Frequency", `export[9]` "Priority Channel 1 TX Frequency" | empty if the missing line is in front or between; unknown if the missing line is behind, or if the whole list is empty |
| ScanList, `export[10]` "Priority Channel 2", `export[11]` "Priority Channel 2 RX Frequency", `export[12]` "Priority Channel 2 TX Frequency" | empty if the missing line is between; unknown if the missing line is in front or behind, or if the whole list is empty |
| ReceiveGroupCallList, `export[2]` "Contact" | empty for this member if the missing line is in front, between or behind; unknown if the whole list is empty |
| ReceiveGroupCallList, `export[3]` "Contact TG/DMR ID" | `-1` for this member if the missing line is in front, between or behind; unknown if the whole list is empty |
| RoamingZone, `export[2]` "Roaming Channel Member" | unknown |

`missing_lines` of the line has the number then (not for members). The cells of A Channel, Priority Channel 1 and Priority Channel 2, and their two frequencies, are unknown too if the channel is there but is no member: no sample has that.

**How to tell these cases without the file.** For some boxes the export has both, the number that the box names and the lines of its list. For the others the record or a picture has what the export doesn't:

| field | the line that it names | the lines of the list |
|---|---|---|
| Channel: DTMF ID, 2Tone ID, 5Tone ID, R5toneBot, R5ToneEot | Channel, `export[16]`, `[17]`, `[18]`, `[47]`, `[48]`; the last two have the number of the line less 1, and 100 for `customize` | the lines of DTMFEncode, 2ToneEncode, 5ToneEncode |
| Channel: 2TONE Decode | Channel, `export[34]` | the tab Decode of the window 2Tone, or its table in the record: this list has no export |
| Channel: Radio ID, Contact, Scan List, Receive Group List; Zone: A Channel, B Channel; Scan List: Priority Channel 1, 2; Hot Key: Call Object; all members | the export has the name, not the number, and is empty for a missing line (Scan List: `None`). For Radio ID and Priority Channel 2 the box has a text all the same, see above. If a line of the other list was deleted, cut or left empty in the record, it is the one that was chosen, or that stood in the import | the lines of the other list |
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
| Contact/Talk Groups: Call Alert | the text of the export; but for a `Group Call` and for an `All Call` in the export `Online Alert` shows as `None`, and `Ring` as `Online Alert` | an All Call in some of the cases below |
| Digital Contact List 1: Call Alert | the same | `Online Reminder` for a `Group Call` or `All Call`: `export[8]` and `export[9]` have the two; and an All Call in some of the cases below |
| Contact/Talk Groups: Call Type; Digital Contact List 1: Call Type | `Private Call` and `Group Call`: the text of the export. **`All Call` in the export shows as `All Call` or as `Group Call`: it depends on another contact**, see below | see below |
| Contact/Talk Groups: TG/DMR ID; Digital Contact List 1: TG/DMR ID | the number of the export for a `Private Call` and a `Group Call`. **For an `All Call` in the export: `16777215`, or the number of the export, or nothing**, see below | see below |
| Hot Key: Digi Call Type | `Off`, `Hot Text`, `Call Tip` and `State Information`: the text of the export. **`Group Call`, `Person Call` and `All Call` in the export: the box shows the type of the contact that is on the line now** (`Person Call` for a `Private Call`), **and `Off` if Call Object is `Off` or if no contact is on the line (any more)**, in the places that pictures show; the last column has the others. On a key whose Call Type isn't `Digital`: `Off` | it has `All Call` and Hot Key: Call Object names a line that is there with `Private Call` in "Call Type" or a line that is there with `All Call` in "Call Type", while another contact of this list has the number 16777215 or a line that is missing in front of the first one or a line that is missing behind the last one or a line, while the whole list is empty, in list ContactTalkGroups, or Hot Key: Call Type isn't 2 (Digital), so that the place holds something else; it has `Group Call` and Hot Key: Call Object names a line that is there with `All Call` in "Call Type" or a line that is there with `All Call` in "Call Type", while another contact of this list has the number 16777215 or a line, while the whole list is empty, in list ContactTalkGroups, or Hot Key: Call Type isn't 2 (Digital), so that the place holds something else; it has `Hot Text` or `Call Tip` and Hot Key: Call Object names a line that is there with `All Call` in "Call Type", while another contact of this list has the number 16777215 or a line that is missing in front of the first one or a line that is missing behind the last one or a line, while the whole list is empty, in list ContactTalkGroups, or Hot Key: Call Type isn't 2 (Digital), so that the place holds something else; it has `Off` and Hot Key: Call Object names a line that is there with `All Call` in "Call Type", while another contact of this list has the number 16777215 or a line that is missing in front of the first one or a line that is missing behind the last one or a line, while the whole list is empty, in list ContactTalkGroups, with 2 (Digital) in Call Type; it has `Person Call` and Hot Key: Call Object names a line that is there with `All Call` in "Call Type" or a line that is there with `All Call` in "Call Type", while another contact of this list has the number 16777215 or a line that is missing behind the last one or a line, while the whole list is empty, in list ContactTalkGroups, or Hot Key: Call Type isn't 2 (Digital), so that the place holds something else; it has `State Information` and Hot Key: Call Object names a line that is there with `All Call` in "Call Type", while another contact of this list has the number 16777215 or a line that is missing behind the last one or a line, while the whole list is empty, in list ContactTalkGroups, or Hot Key: Call Type isn't 2 (Digital), so that the place holds something else. (On a key whose Call Type isn't `Digital` no export has another type than `Off`.) Call Object has the name of the contact, ContactTalkGroups its type |
| Hot Key: Content | for the number 0: `Off`. Else with Digi Call Type `Hot Text` the text of that line of PrefabricatedSMS, with `State Information` that of HotKey_State, and with `Off`, `Group Call`, `Person Call` and `Call Tip`, which have no texts, `Off` whatever the number is. The type is the one of the export, column 8. The export has the number | a line that isn't there, see the table above; another number than 0 with `All Call`. The export has the type in column 8 and the number in column 9 |
| 5Tone Setting: Information Function Name | the text in the file; but always empty if Information Function Option is `Msg Group` | a text in the file with `Squelch Off`; the record has it if one was typed |
| ARC4 Encryption Code: No. | the number; for 0 `Off` | |
| 2Tone decode: 2nd Tone Frequency[Hz] | the frequency; for 0 the cell is empty | |

### An All Call in the two lists of contacts

The exports always have `All Call` and the number of the file. What the window of such a contact shows depends on the list **Contact/Talk Groups**, for a contact of this list and for one of Digital Contact List: on the lines there that have the number 16777215 in the export. "Another line" is a line with another number than that of the contact, whichever of the two lists the contact is in.

| lines with 16777215 in Contact/Talk Groups | Call Type | TG/DMR ID | Call Alert |
|---|---|---|---|
| none; and for a contact of Digital Contact List, no other contact of that list has it either | `All Call` | `16777215` | as above |
| one, an All Call, on the line with the same number | `All Call` | `16777215` | as above |
| **one, an All Call, on another line** | **`Group Call`** | **the number of the export; an empty box if that is 16777215** | in Digital Contact List as above; in Contact/Talk Groups `None` for `None`, and unknown for `Ring` and `Online Alert` |
| none, but another contact of Digital Contact List has 16777215; for a contact of that list | unknown | unknown | unknown |
| two or more, all of them All Calls | unknown | unknown | unknown |
| one or more that are a Private Call or a Group Call | unknown | unknown | unknown |

A contact that is a Private Call or a Group Call itself shows its own type and number in each of these cases, unless this number is 16777215: then both are unknown, because no sample has such a contact. All of this can be told from the two exports.

The settings are always meant as the file has them (the words are those of the export), not as their own boxes show them. So each case of a channel that is unknown can be told from the export of the same line: Simplex is `export[36]`, DMR MODE `export[45]`, Color Code `export[20]`, Channel Type `export[4]`, Reverse `export[25]` of a channel.

**The lines 4001 and 4002 of Channel (Channel VFO A and B)** have a window each. 57 pictures show them (`third-edited-04-first-043`, `third-edited-06-first-043`, `third-random-09-first-131`, `third-long-03-first-021`, `third-random-24-first-134`, `asked4-a1-a-first-001`, `asked4-a1-a-first-002`, `asked4-a1-b-first-001`, `asked4-a1-b-first-002`, `asked4-a1-c-first-001`, `asked4-a1-c-first-002`, `asked4-a1-d-first-001`, `asked4-a1-d-first-002`, `asked5-3-a-first-001`, `asked5-3-a-first-002`, `asked5-3-a-first-007`, `asked5-3-a-first-008`, `asked5-3-b-first-001`, `asked5-3-b-first-002`, `asked5-3-b-first-007`, `asked5-3-b-first-008`, `asked5-3-c-first-001`, `asked5-3-c-first-002`, `asked5-3-c-first-007`, `asked5-3-c-first-008`, `asked5-3-d-first-001`, `asked5-3-d-first-002`, `asked5-3-d-first-007`, `asked5-3-d-first-008`, `asked5-3-e-first-001`, `asked5-3-e-first-002`, `asked5-3-e-first-007`, `asked5-3-e-first-008`, `asked5-3-f-first-001`, `asked5-3-f-first-002`, `asked5-3-f-first-007`, `asked5-3-f-first-008`, `asked5-3-g-first-001`, `asked5-3-g-first-002`, `asked5-3-g-first-007`, `asked5-3-g-first-008`, `asked5-3-h-first-001`, `asked5-3-h-first-002`, `asked5-3-h-first-007`, `asked5-3-h-first-008`, `asked5-3-i-first-001`, `asked5-3-i-first-002`, `asked5-3-i-first-007`, `asked5-3-i-first-008`, `asked5-vfo-a-first-001`, `asked5-vfo-a-first-002`, `asked5-vfo-a-first-003`, `asked5-vfo-a-first-004`, `asked5-vfo-b-first-001`, `asked5-vfo-b-first-002`, `asked5-vfo-b-first-003`, `asked5-vfo-b-first-004`). In these pictures every field has what the rules of the other channels give, and there is no difference between the two lines, so they are taken together. A field whose pictures have at least three different texts, or all that it can have, is given for every value, by the rules of the other channels: AES Digital Encryption, APRS RX, APRS Report Type, ARC4 Encryption Code, Analog APRS PTT Mode, Analog APRS Report Freq, Auto Scan, BT Hands Free, Band Width, Busy Lock/TX Permit, CTCSS/DCS Decode, CTCSS/DCS Encode, Call Confirmation, Channel Type, Color Code, Compander, Correct Frequency[Hz], Custom CTCSS, DMR MODE, DataACK Disable, Decode Tone, Digital APRS PTT Mode, Digital APRS Report Channel, Encode Tone, Exclude Channel From Roaming, Extend Encryption Type, Multiple key, Optional Signal, PTT ID, PTT Prohibit, Random key, Ranging, Receive Frequency, Reverse, SMS Confirmation, SMS Forbid, Scrambler Set, Send Talker Alias, Slot, Squelch Mode, TDMA Adaptive, Talk Around(Simplex), Transmit Frequency, Transmit Power, Work Alone. If such a field depends on other settings of the line, this holds for the combinations that one of the pictures has. Each other field is known only for what the pictures show; for everything else it is `{"unknown": "no picture shows the window of this line (Channel VFO A or B) in this case"}`. Known are:

| field | known for |
|---|---|
| 2TONE Decode | a line, while the list is empty (the box is empty); 0, which is no line (it shows the first one of the list); a line that is there |
| 2Tone ID, 5Tone ID, Radio ID | a line that is there; a line, while the list is empty (the box is empty) |
| Channel Name | `Channel VFO A`, `Channel VFO B` |
| Custom Scrambler | `2.6k`, `1.7k` |
| DTMF ID | a line, while the list is empty (the box is empty); a line that is there |
| Digital Encryption | `Off` |
| R5ToneEot, R5toneBot | a line in front (it shows the first one of the list); a line, while the list is empty (it shows `customize`); a line that is there |
| Receive Group List, Scan List | `None`; a line that is there |
| TX Interrupt | `Off`, `Low priority` |

The condition can be told from the export of the line. Three boxes are in no export: Custom Scrambler, Digital Encryption and TX Interrupt (the export column `Digital Encryption` has the line of AES Digital Encryption). For them only the window shows the value, or the record if the box was set in this window. The cells of `export` are settled by the exports of the samples and are given as for each other channel. Other lists and windows in which the two lines appear (Report Channel 1 to 8, the members and channels of a zone or a scan list) aren't touched by this.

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

"export" means: compare the cell that is named here with the cell of the CSV export, exactly. The value in `fields` is the same in the words of the window; where the two aren't letter by letter the same, the table says "other words than in `fields`". A tick is `true` or `false` in `fields` and a word or number in the export (`On`, `1` ...); that isn't said at each. "window" means: compare the value in `fields` with what the window shows (for a choice `text`, for a tick whether it is ticked). "as typed": neither shows it; compare with what was typed. **GPS Roaming: Radius** is unknown in `fields` if "GPS/Ranging: Distance Unit" is `Inch System` (see "Fields that may be unknown"); with the other unit it is the number of the export, in metres. The last cell of `export` has the metres always. "window; the export has ..." means: compare `fields` with the window. The cell of the export says something else and is compared for itself, as all cells of all exports are. **The three keys are the exception to "what the window shows"**: the windows AES Encryption Code, ARC4 Encryption Code and Encryption Code always open with an empty box for "Encryption Key" or "Encryption ID", whether there is a key or not. `fields` has the key that is in the file, not the empty box; it is compared with what was typed. How a value was typed isn't always how it comes back: an "Encryption Code: Encryption Key" is always given with 4 figures (typed `432`: `0432`), an "ARC4 Encryption Code: Encryption ID" with 10, filled with zeros in front.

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
| Channel: Radio ID | `lists`, Channel | line | window; the export has its own words in `export[12]` | sure |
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
| Scan List: Priority Channel 2 | `lists`, ScanList | text | window; the export has its own words in `export[10]` | sure |
| Scan List: Priority Channel Select | `lists`, ScanList | choice | export: `export[6]` | sure |
| Scan List: Revert Channel | `lists`, ScanList | text | export: `export[13]` | sure |
| Scan List: Scan List Name | `lists`, ScanList | text | export: `export[1]` | sure |
| Analog Address Book: Name | `lists`, AnalogAddressBook | text | export: `export[2]` | sure |
| Analog Address Book: Number | `lists`, AnalogAddressBook | text | export: `export[1]` | sure |
| Contact/Talk Groups: Call Alert | `lists`, ContactTalkGroups | text | window; the export has its own words in `export[4]`; depends on a second setting, see the table above | sure |
| Contact/Talk Groups: Call Type | `lists`, ContactTalkGroups | choice | window; the export has its own words in `export[3]`; depends on a second setting, see the table above | likely |
| Contact/Talk Groups: Name | `lists`, ContactTalkGroups | text | export: `export[2]` | sure |
| Contact/Talk Groups: TG/DMR ID | `lists`, ContactTalkGroups | text | window; the export has its own words in `export[1]`; depends on a second setting, see the table above | sure |
| Digital Contact List 1: Call Alert | `lists`, DigitalContactList | text | window; the export has its own words in `export[9]`; depends on a second setting, see the table above | sure |
| Digital Contact List 1: Call Type | `lists`, DigitalContactList | choice | window; the export has its own words in `export[8]`; depends on a second setting, see the table above | sure |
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
| GPS Roaming: Radius | `tables`, GPSRoaming | text | export: `export[10]` (in metres; `fields` is unknown if Distance Unit is `Inch System`, unless it is 0) | sure |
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
| Friend List | `lists`, Friend List: the TG/DMR ID of the contact in "Friend List: TG/DMR ID". The file names the line of the contact, up to line 500,000. It is unknown if this contact is a Group Call or an All Call: in all samples the friends are Private Calls |

## Fields that may be unknown

In a file that is not damaged `{"unknown": ...}` stands only where this table says so. It has every condition that the layout names (`unknown_when` in anytone-rdt-d578uv-layout.json, "Where a value can be unknown" in anytone-rdt-d578uv-layout.md), and no other; the layout has the places in the file with them. `Window: Field` is a value in `fields`, `List, column "..."` a cell of `export`.

How the conditions are meant:

- "names a line": the box or cell shows a line of another list, and the file has the number of that line. "Missing": the list has no such line (any more). It is "in front of the first one", "between two others" or "behind the last one" of the lines that are left. The box doesn't show that the line is missing: it has another text, or none. For some boxes the export has the number of the line, and the third column says so; it can be looked up in the list then. Without that it can only be told from the file, or if it is known that the line was deleted, moved or imported on another number after it had been chosen. The value has `missing_line` then, and a line with such a cell has `missing_lines`.
- "is there but isn't offered": the line exists, but the drop-down has only channels of another type. The list of channels has the type; the box itself shows something else.
- "is there but is no member": the channel exists, but isn't in this zone or scan list. The members are in the export. For B Channel the export has the name of this channel too; for the other three no sample has the case.
- "has", "is" and "has a tick" are about what the file has for a box, before the other setting changes what is shown. Where the window shows another text than the file has, the export has the text of the file, unless the table of the fields says that the field is in no export.
- "no sample has that" and "no picture shows it": the CPS may show or export something sensible then; it is only not known what.
- "a code that no sample has", "a control character", "more than 7 figures", "something else than 0 behind the number": only the file tells. The file can be damaged then; but it can also be a choice or a letter that the CPS takes and that no sample has.

| fields | unknown | can be told from |
|---|---|---|
| 5Tone Setting: Information Function Name | if 5Tone Setting: Information Function Option has a code that no sample has | only the file |
| 5Tone Setting: Information Function Name | if 5Tone Setting: Information Function Option is `Squelch Off` and the text in the file isn't empty | the file, or the record if a text was typed |
| AES Encryption Code: Encryption Key | if there is a control character in the text, or its number of letters doesn't fit; in the samples that have this it is 0, because the window was confirmed without a key | only the file; the record of a sample, if no step of it typed a key |
| AM/FM: AM Work Channel | if it names a line that is missing between two others, in list AMAir: no picture shows the box then | only the file |
| APRS, column ""; Channel, column "AES Digital Encryption"; Other: Language; ScanList, column "Scan Mode" | always: no place in the file was found for it | always so |
| APRS, column "APRS Map Icon"; APRS: APRS Map Icon | if there is a control character other than a tab in the text | only the file |
| APRS, column "APRS Symbol Table", "Call Sign1", "Call Sign10", "Call Sign11", "Call Sign12", "Call Sign13", "Call Sign14", "Call Sign15", "Call Sign16", "Call Sign17", "Call Sign18", "Call Sign19", "Call Sign2", "Call Sign20", "Call Sign21", "Call Sign22", "Call Sign23", "Call Sign24", "Call Sign25", "Call Sign26", "Call Sign27", "Call Sign28", "Call Sign29", "Call Sign3", "Call Sign30", "Call Sign31", "Call Sign32", "Call Sign4", "Call Sign5", "Call Sign6", "Call Sign7", "Call Sign8", "Call Sign9"; APRS: APRS Symbol Table; ARC4 Encryption Code: Encryption ID | if there is a control character in the text | only the file |
| APRS: Aprs Alt Data | if APRS: Aprs Alt Data unit has a code that no sample has | only the file |
| APRS: Aprs Alt Data | if APRS: Aprs Alt Data unit is `Meter` (APRS: Aprs Alt Data unit) and the number in the file gives different whole numbers times 0.304799990 and times 0.304803706, both rounded, or exactly a half: 189 of the numbers up to 9999. With exactly a half: 625, 1875, 3125, 4375, 5625, 6875, 8125, 9375; the smallest of the others is 812. The samples leave open how a half is rounded and with how many decimals the CPS has the factor | the unit from the window; the number of feet only from the file |
| APRS: Report Channel 1, Report Channel 2, Report Channel 3, Report Channel 4, Report Channel 5, Report Channel 6, Report Channel 7, Report Channel 8 | if it names a line of list Channel and none is offered: no picture shows the box then | the export has the number of the line, and the export of the list shows whether it is there |
| APRS: Report Channel 1, Report Channel 3, Report Channel 4, Report Channel 5, Report Channel 6, Report Channel 7, Report Channel 8 | if it names a line that doesn't exist behind the last one or a line that exists but isn't offered behind the last one, in list Channel: no picture shows the box then | the export has the number of the line, and the export of the list shows whether it is there |
| APRS: Report Channel 2 | if it names a line that doesn't exist behind the last one, in list Channel: no picture shows the box then | the export has the number of the line, and the export of the list shows whether it is there |
| Alarm Setting: Analog Emergency Channel | if it names a line that exists but isn't offered behind the last one or a line that exists but isn't offered between two others, in list Channel: no picture shows the box then | only the file |
| Alarm Setting: Analog Emergency ID | if Alarm Setting: Analog ENI Type Select has a code that no sample has | only the file |
| Alarm Setting: Analog Emergency ID | if it names a line of list 5ToneEncode that doesn't exist (and the list has others) | only the file |
| Alarm Setting: Analog Emergency ID | if it names a line that is missing in front of the first one or a line that is missing behind the last one, in list DTMFEncode: no picture shows the box then | only the file |
| Alarm Setting: Digital Emergency Channel | if it names a line that exists but isn't offered in front of the first one or a line that exists but isn't offered behind the last one, in list Channel: no picture shows the box then | only the file |
| Auto repeater: Auto Repeater(UHF), Auto Repeater(VHF) | if it names a line of list AutoRepeaterOffsetFrequencys and the list is empty: no picture shows the box then | only the file |
| Auto repeater: Auto Repeater(UHF), Auto Repeater(VHF) | if it names a line of list AutoRepeaterOffsetFrequencys that doesn't exist (and the list has others) | only the file |
| Channel, column "Busy Lock/TX Permit"; Channel: Busy Lock/TX Permit | if Channel: Channel Type has a code that no sample has | only the file |
| Channel, column "CTCSS/DCS Decode", "CTCSS/DCS Encode"; Channel: Decode Tone, Encode Tone | if the number in the file is too large for 3 figures | only the file |
| Channel, column "CTCSS/DCS Decode"; Channel: Decode Tone | if Channel: CTCSS/DCS Decode has a code that no sample has | only the file |
| Channel, column "CTCSS/DCS Encode"; Channel: Encode Tone | if Channel: CTCSS/DCS Encode has a code that no sample has | only the file |
| Channel, column "Radio ID" | if it names a line that is missing behind the last one or a line that is missing between two others, in list RadioIDList: no sample has that | only the file |
| Channel, column "Receive Group List"; Channel: Receive Group List | if it names a line that doesn't exist in list ReceiveGroupCallList | only the file |
| Channel, column "Scan List"; Channel: Scan List | if it names a line that is missing in front of the first one or a line that is missing behind the last one or a line that is missing between two others, in list ScanList: no sample has that | only the file |
| Channel: 2TONE Decode | if it names a line that is missing in front of the first one or a line that is missing behind the last one or a line that is missing between two others, in list 2Tone decode: no picture shows the box then | the export has the number of the line, and the window 2Tone, tab Decode, shows whether it is there |
| Channel: 2TONE Decode | in the lines 4001 and 4002, unless it names a line, while the whole list is empty (it shows an empty box) or 0, which is no line at all or a line that is there, in list 2Tone decode: no picture of these two lines shows another case. The cells of the export are known | the export has the number of the line, and the window 2Tone, tab Decode, shows whether it is there |
| Channel: 2Tone ID | if it names a line that is missing behind the last one or a line that is missing between two others, in list 2ToneEncode: no picture shows the box then | the export has the number of the line, and the export of the list shows whether it is there |
| Channel: 2Tone ID | in the lines 4001 and 4002, unless it names a line that is there or a line, while the whole list is empty (it shows an empty box), in list 2ToneEncode: no picture of these two lines shows another case. The cells of the export are known | the export has the number of the line, and the export of the list shows whether it is there |
| Channel: 5Tone ID | if it names a line that is missing behind the last one or a line that is missing between two others, in list 5ToneEncode: no picture shows the box then | the export has the number of the line, and the export of the list shows whether it is there |
| Channel: 5Tone ID | in the lines 4001 and 4002, unless it names a line that is there or a line, while the whole list is empty (it shows an empty box), in list 5ToneEncode: no picture of these two lines shows another case. The cells of the export are known | the export has the number of the line, and the export of the list shows whether it is there |
| Channel: AES Digital Encryption | if it names a line of table AES Encryption Code that has no number, unless this line is in front of all lines with a number and its "Encryption Key" is still there or this line is behind all lines with a number and its "Encryption Key" is still there or this line is between two lines with a number and its "Encryption Key" is still there or this line is in a table in which no line has a number and its "Encryption Key" is still there | the export has the line, the window of the codes its number; whether its key is there, only the file |
| Channel: ARC4 Encryption Code | if it names a line of table ARC4 Encryption Code that has no number, unless this line is in front of all lines with a number and its "Encryption ID" is empty or this line is behind all lines with a number and its "Encryption ID" is empty or this line is between two lines with a number and its "Encryption ID" is empty or this line is in a table in which no line has a number and its "Encryption ID" is empty | the export has the line, the window of the codes its number; whether its key is there, only the file |
| Channel: Band Width | in the lines 4001 and 4002, unless it has `12.5K`; or it has `25K` and Channel: Channel Type is `A-Analog`: no picture of these two lines shows another case. The cells of the export are known | the export |
| Channel: Channel Name | in the lines 4001 and 4002, unless it is `Channel VFO A` or `Channel VFO B`: no picture of these two lines shows another value. The cells of the export are known | the export |
| Channel: Color Code | if it has `0` or `1` or `2` or `3` or `4` or `5` or `6` or `7` or `8` or `9` or `10` or `11` or `12` or `13` or `14` or `15` and export column "DMR MODE" is 1 and export column "Simplex" is `On`: no picture has these settings together | the window and the export |
| Channel: Color Code | if it has `0` or `1` or `2` or `3` or `4` or `5` or `6` or `7` or `8` or `9` or `10` or `11` or `12` or `13` or `14` or `15` and export column "DMR MODE" is one of 2, 3 and export column "Simplex" is `Off`: no picture has these settings together | the window and the export |
| Channel: Color Code | in the lines 4001 and 4002, unless it has `0` or `1` or `2` or `3` or `4` or `5` or `6` or `7` or `8` or `9` or `10` or `11` or `12` or `13` or `14`; or it has `15` and export column "DMR MODE" is one of 0, 1: no picture of these two lines shows another case. The cells of the export are known | the export |
| Channel: Custom Scrambler | in the lines 4001 and 4002, unless it is `2.6k` or `1.7k`: no picture of these two lines shows another value. No export has this box | only the window shows the value, or the record if the box was set |
| Channel: DMR MODE | if `export[45]` is `1` and export column "Simplex" is `On`: no picture shows it | the window and the export |
| Channel: DMR MODE | if `export[45]` is `2` or `3` and export column "Simplex" is `Off`: no picture shows it | the window and the export |
| Channel: DMR MODE | in the lines 4001 and 4002, unless `export[45]` is `0` and export column "Simplex" is `Off`; or `export[45]` is `0` or `2` or `3` and export column "Simplex" is `On`: no picture of these two lines shows another case. The cells of the export are known | the export |
| Channel: DTMF ID | if it names a line that is missing behind the last one or a line that is missing between two others, in list DTMFEncode: no picture shows the box then | the export has the number of the line, and the window DTMF shows whether it is there |
| Channel: DTMF ID | in the lines 4001 and 4002, unless it names a line, while the whole list is empty (it shows an empty box) or a line that is there, in list DTMFEncode: no picture of these two lines shows another case. The cells of the export are known | the export has the number of the line, and the window DTMF shows whether it is there |
| Channel: Digital Encryption | in the lines 4001 and 4002, unless it is `Off`: no picture of these two lines shows another value. No export has this box | only the window shows the value, or the record if the box was set |
| Channel: Optional Signal | in the lines 4001 and 4002, unless it has `Off`; or it has `DTMF` or `2Tone` or `5Tone` and Channel: Channel Type is `A-Analog` or `D-Digital`: no picture of these two lines shows another case. The cells of the export are known | the export |
| Channel: R5ToneEot, R5toneBot | in the lines 4001 and 4002, unless it names a line that is missing in front of the first one or a line, while the whole list is empty (it shows `customize`) or a line that is there, in list 5ToneEncode: no picture of these two lines shows another case. The cells of the export are known | the export has the number of the line, and the export of the list shows whether it is there |
| Channel: Radio ID | if it names a line that is missing behind the last one or a line that is missing between two others, in list RadioIDList: no picture shows the box then | only the file |
| Channel: Radio ID | in the lines 4001 and 4002, unless it names a line that is there or a line, while the whole list is empty (it shows an empty box), in list RadioIDList: no picture of these two lines shows another case. The cells of the export are known | the export; whether the line is missing only from the file |
| Channel: Receive Group List | in the lines 4001 and 4002, unless it names `None` or a line that is there, in list ReceiveGroupCallList: no picture of these two lines shows another case. The cells of the export are known | the export; whether the line is missing only from the file |
| Channel: Scan List | in the lines 4001 and 4002, unless it names `None` or a line that is there, in list ScanList: no picture of these two lines shows another case. The cells of the export are known | the export; whether the line is missing only from the file |
| Channel: Squelch Mode | in the lines 4001 and 4002, unless it has `Carrier`; or it has `CTCSS/DCS` and Channel: CTCSS/DCS Encode is not `Off` and Channel: Reverse is `ticked`; or it has `CTCSS/DCS` and Channel: CTCSS/DCS Decode is not `Off` and Channel: Reverse is `not ticked`; or it has `Optional Signal` and export column "Optional Signal" is not `Off` and Channel: Channel Type is `A-Analog` or `D-Digital`; or it has `CTC/DCS&Optional Signal` or `CTC/DCS\|Optional Signal` and Channel: CTCSS/DCS Encode is not `Off` and Channel: Reverse is `ticked` and export column "Optional Signal" is not `Off` and Channel: Channel Type is `A-Analog` or `D-Digital`; or it has `CTC/DCS&Optional Signal` or `CTC/DCS\|Optional Signal` and Channel: CTCSS/DCS Decode is not `Off` and Channel: Reverse is `not ticked` and export column "Optional Signal" is not `Off` and Channel: Channel Type is `A-Analog` or `D-Digital`: no picture of these two lines shows another case. The cells of the export are known | the export |
| Channel: TX Interrupt | in the lines 4001 and 4002, unless it is `Off` or `Low priority`: no picture of these two lines shows another value. No export has this box | only the window shows the value, or the record if the box was set |
| Channel: Talk Around(Simplex) | if it has a tick and Channel: Reverse is `ticked` and export column "DMR MODE" is one of 0, 2, 3 and export column "Simplex" is `Off`: no picture has these settings together | the window and the export |
| Channel: Talk Around(Simplex) | if it has a tick or no tick and export column "DMR MODE" is 1 and export column "Simplex" is `On`: no picture has these settings together | the window and the export |
| Channel: Talk Around(Simplex) | if it has a tick or no tick and export column "DMR MODE" is one of 2, 3 and export column "Simplex" is `Off`: no picture has these settings together | the window and the export |
| Channel: Talk Around(Simplex) | if it has no tick and Channel: Reverse is `ticked` and Channel: Channel Type is `D-Digital` or `D+A TX D` and export column "DMR MODE" is one of 0, 2, 3 and export column "Simplex" is `Off`: no picture has these settings together | the window and the export |
| Channel: Talk Around(Simplex) | in the lines 4001 and 4002, unless it has a tick and Channel: Reverse is `not ticked`; or it has no tick: no picture of these two lines shows another case. The cells of the export are known | the export |
| Contact/Talk Groups: Call Alert | if it has `None` and it is an All Call and (two or more All Calls of ContactTalkGroups have the number 16777215 or a contact of ContactTalkGroups with the number 16777215 is no All Call): no picture shows it | the export of ContactTalkGroups |
| Contact/Talk Groups: Call Alert | if it has `Ring` or `Online Alert` and it is an All Call and (the All Call with 16777215 in ContactTalkGroups is on a line with another number or two or more All Calls of ContactTalkGroups have the number 16777215 or a contact of ContactTalkGroups with the number 16777215 is no All Call): no picture shows it | the export of ContactTalkGroups |
| Contact/Talk Groups: Call Type | if it has `All Call` and (two or more All Calls of ContactTalkGroups have the number 16777215 or a contact of ContactTalkGroups with the number 16777215 is no All Call): no picture shows it | the export of ContactTalkGroups |
| Contact/Talk Groups: Call Type; Digital Contact List 1: Call Type | if it has `Private Call` or `Group Call` and export column "Radio ID" is 16777215: no picture shows it | the exports of both lists of contacts |
| Contact/Talk Groups: TG/DMR ID | if it has any number and (it is no All Call or two or more All Calls of ContactTalkGroups have the number 16777215 or a contact of ContactTalkGroups with the number 16777215 is no All Call) and export column "Radio ID" is 16777215: no picture shows it | the export of ContactTalkGroups |
| Contact/Talk Groups: TG/DMR ID | if it has any number and it is an All Call and (two or more All Calls of ContactTalkGroups have the number 16777215 or a contact of ContactTalkGroups with the number 16777215 is no All Call): no picture shows it | the export of ContactTalkGroups |
| Digital Contact List 1: Call Alert | if it has `None` or `Ring` or `Online Alert` and it is an All Call and (no contact of ContactTalkGroups has the number 16777215, but another one of DigitalContactList or two or more All Calls of ContactTalkGroups have the number 16777215 or a contact of ContactTalkGroups with the number 16777215 is no All Call): no picture shows it | the exports of both lists of contacts |
| Digital Contact List 1: Call Alert | if it has `Online Reminder` and Digital Contact List 1: Call Type is `Group Call` or `All Call`: no picture shows it | the window and the export |
| Digital Contact List 1: Call Type | if it has `All Call` and (no contact of ContactTalkGroups has the number 16777215, but another one of DigitalContactList or two or more All Calls of ContactTalkGroups have the number 16777215 or a contact of ContactTalkGroups with the number 16777215 is no All Call): no picture shows it | the exports of both lists of contacts |
| Digital Contact List 1: TG/DMR ID | if it has any number and (it is no All Call or no contact of ContactTalkGroups has the number 16777215, but another one of DigitalContactList or two or more All Calls of ContactTalkGroups have the number 16777215 or a contact of ContactTalkGroups with the number 16777215 is no All Call) and export column "Radio ID" is 16777215: no picture shows it | the exports of both lists of contacts |
| Digital Contact List 1: TG/DMR ID | if it has any number and it is an All Call and (no contact of ContactTalkGroups has the number 16777215, but another one of DigitalContactList or two or more All Calls of ContactTalkGroups have the number 16777215 or a contact of ContactTalkGroups with the number 16777215 is no All Call): no picture shows it | the exports of both lists of contacts |
| Friend List: TG/DMR ID | if it names a line that doesn't exist in list DigitalContactList | only the file |
| Friend List: TG/DMR ID | if the line of list DigitalContactList that it names has something else in column "Call Type" than `Private Call`: no sample has that | only the file |
| GPS Roaming: Radius | if GPS/Ranging: Distance Unit is `Inch System` and the number in the file isn't 0: the window shows the number as it is, like the export, until the window Optional Setting has been opened since the CPS was started, and the number times 10000/3048, rounded, from then on. The file doesn't say which | the window: Distance Unit |
| Hot Key: Call Object; HotKey_HotKey, column "Call Object Call Type", "Call Object", "Digi Call Type" | if the export column "Call Type" has a code that no sample has | only the file |
| Hot Key: Call Object; HotKey_HotKey, column "Call Object"; ReceiveGroupCallList, column "Contact TG/DMR ID", "Contact" | if it names a line that is named while the whole list is empty, in list ContactTalkGroups: no sample has that | only the file |
| Hot Key: Content | if Hot Key: Digi Call Type has a code that no sample has | only the file |
| Hot Key: Content | if Hot Key: Digi Call Type is `All Call` and it names a text (the number isn't 0) | the export: columns 8 and 9 |
| Hot Key: Content | if it names a line that is missing in front of the first one or a line that is missing behind the last one or a line that is named while the whole list is empty, in list HotKey_State: no picture shows the box then | the export has the number of the line, and the export of the list shows whether it is there |
| Hot Key: Content | if it names a line that is missing in front of the first one or a line that is missing behind the last one or a line that is named while the whole list is empty, in list PrefabricatedSMS: no picture shows the box then | the export has the number of the line, and the export of the list shows whether it is there |
| Hot Key: Digi Call Type | if it has `All Call` and Hot Key: Call Object names a line that is there with `Private Call` in "Call Type" or a line that is there with `All Call` in "Call Type", while another contact of this list has the number 16777215 or a line that is missing in front of the first one or a line that is missing behind the last one or a line, while the whole list is empty, in list ContactTalkGroups, or Hot Key: Call Type isn't 2 (Digital), so that the place holds something else: no picture shows it | the export: the type of the key, its contact, and the list of contacts; if the contact is missing, its line only from the file |
| Hot Key: Digi Call Type | if it has `Group Call` and Hot Key: Call Object names a line that is there with `All Call` in "Call Type" or a line that is there with `All Call` in "Call Type", while another contact of this list has the number 16777215 or a line, while the whole list is empty, in list ContactTalkGroups, or Hot Key: Call Type isn't 2 (Digital), so that the place holds something else: no picture shows it | the export: the type of the key, its contact, and the list of contacts; if the contact is missing, its line only from the file |
| Hot Key: Digi Call Type | if it has `Hot Text` or `Call Tip` and Hot Key: Call Object names a line that is there with `All Call` in "Call Type", while another contact of this list has the number 16777215 or a line that is missing in front of the first one or a line that is missing behind the last one or a line, while the whole list is empty, in list ContactTalkGroups, or Hot Key: Call Type isn't 2 (Digital), so that the place holds something else: no picture shows it | the export: the type of the key, its contact, and the list of contacts; if the contact is missing, its line only from the file |
| Hot Key: Digi Call Type | if it has `Off` and Hot Key: Call Object names a line that is there with `All Call` in "Call Type", while another contact of this list has the number 16777215 or a line that is missing in front of the first one or a line that is missing behind the last one or a line, while the whole list is empty, in list ContactTalkGroups, with 2 (Digital) in Call Type: no picture shows it | the export: the type of the key, its contact, and the list of contacts; if the contact is missing, its line only from the file |
| Hot Key: Digi Call Type | if it has `Person Call` and Hot Key: Call Object names a line that is there with `All Call` in "Call Type" or a line that is there with `All Call` in "Call Type", while another contact of this list has the number 16777215 or a line that is missing behind the last one or a line, while the whole list is empty, in list ContactTalkGroups, or Hot Key: Call Type isn't 2 (Digital), so that the place holds something else: no picture shows it | the export: the type of the key, its contact, and the list of contacts; if the contact is missing, its line only from the file |
| Hot Key: Digi Call Type | if it has `State Information` and Hot Key: Call Object names a line that is there with `All Call` in "Call Type", while another contact of this list has the number 16777215 or a line that is missing behind the last one or a line, while the whole list is empty, in list ContactTalkGroups, or Hot Key: Call Type isn't 2 (Digital), so that the place holds something else: no picture shows it | the export: the type of the key, its contact, and the list of contacts; if the contact is missing, its line only from the file |
| HotKey_HotKey, column "Call Object Call Type", "Digi Call Type" | if it names a line that is missing behind the last one or a line that is named while the whole list is empty, in list ContactTalkGroups: no sample has that | only the file |
| HotKey_HotKey, column "Call Object TG/DMR ID" | in line k, if there is no line k in list Channel: the CPS exports something there that isn't in the file (the same file was exported in different ways) | the export: Channel has no line with the number of the key |
| Power-on: Startup Channel A, Startup Channel B | if the box with the zone names a line that is missing in front of the first one, and this box a member: no picture shows it | only the file |
| RoamingZone, column "Roaming Channel Member" | if it names a line that doesn't exist in list RoamingChannel | only the file |
| Scan List: Priority Channel 1 | if it names a line that is missing behind the last one or a line that is named while the whole list is empty or a line that is there but is no member, in list Channel: no picture shows the box then | a channel that is there but is no member: the export, which has the members too; a missing line: only the file |
| Scan List: Priority Channel 2; Zone: A Channel | if it names a line that is missing in front of the first one or a line that is missing behind the last one or a line that is named while the whole list is empty or a line that is there but is no member, in list Channel: no picture shows the box then | a channel that is there but is no member: the export, which has the members too; a missing line: only the file |
| ScanList, column "Priority Channel 1 RX Frequency", "Priority Channel 1 TX Frequency", "Priority Channel 1", "Priority Channel 2 RX Frequency", "Priority Channel 2 TX Frequency", "Priority Channel 2"; Zone, column "A Channel RX Frequency", "A Channel TX Frequency", "A Channel" | if it names a line of list Channel that is there but is none of the members: no sample has that | the export: the cell has something that isn't among the members |
| ScanList, column "Priority Channel 1 RX Frequency", "Priority Channel 1 TX Frequency", "Priority Channel 1", "Scan Channel Member RX Frequency", "Scan Channel Member TX Frequency", "Scan Channel Member"; Zone, column "", "B Channel RX Frequency", "B Channel TX Frequency", "Zone Channel Member RX Frequency", "Zone Channel Member TX Frequency", "Zone Channel Member" | if it names a line that is missing behind the last one or a line that is named while the whole list is empty, in list Channel: no sample has that | only the file |
| ScanList, column "Priority Channel 2 RX Frequency", "Priority Channel 2 TX Frequency", "Priority Channel 2"; Zone, column "A Channel RX Frequency", "A Channel TX Frequency", "A Channel" | if it names a line that is missing in front of the first one or a line that is missing behind the last one or a line that is named while the whole list is empty, in list Channel: no sample has that | only the file |
| VFO Scan: VFO Scan End Freq(UHF), VFO Scan End Freq(VHF), VFO Scan Start Freq(UHF), VFO Scan Start Freq(VHF) | if the number in the file has more than 7 figures and is more than 1 off from the rounded one | only the file |
| Work Mode: MEM Zone(A) | if it names a line that is missing behind the last one, in list Zone: no picture shows the box then | only the file |
| Work Mode: MEM Zone(B) | if it names a line that is missing behind the last one or a line that is missing between two others, in list Zone: no picture shows the box then | only the file |
| Zone: B Channel | if it names a line that is missing behind the last one or a line that is named while the whole list is empty, in list Channel: no picture shows the box then | only the file |
| Zone: B Channel | if it names a line that is missing in front of the first one, in list Channel, and no member is there | only the file |
| Zone: B Channel | if it names a line that is missing in front of the first one, in list Channel, unless the first member that is there is also the next one behind the line that is named, if this is a member: the pictures leave open which of them is shown | only the file |
| Zone: B Channel | if it names a line that is there but is no member, in list Channel, and this is another line than 1: no picture shows the box then | the export: the channel in the cell isn't among the members |
| 2Tone Setting: 1st Tone Duration[s], 2nd Tone Duration[s], Auto Reset Time[s], Gap Time[ms], Long Tone Duration[s], Side Tone; 2Tone decode: Response; 5Tone Setting: Auto Reset Time[s], BOT Standard, BOT Time Of Tone[ms], Decode Standard, Decode Time[ms], Decoding Response, Disp AnyId, EOT Standard, EOT Time Of Tone[ms], First Tone Length After Stop[ms], First Tone Length[ms], Information Decoding Response, Information Function Option, PTT ID Pause Time[s], Pretime[ms], Side Tone, Stop Code, Time Of Decode Tone[ms], Time-Lapse After Encode[ms]; 5ToneEncode, column "Encode Standard"; AM Air: Scan; AM/FM: AM VFO/MEM, AM/FM Function, Am SqLevel, AmOffset, FM Monitor, FM VFO/MEM; AMAir, column "Scan"; APRS: APRS TX Tone, Ana AprsTx, Aprs Alt Data unit, AprsDisTime, CTCSS, Call Type 1, Call Type 2, Call Type 3, Call Type 4, Call Type 5, Call Type 6, Call Type 7, Call Type 8, DCS, East or West Hemisphere, Fixed Location Beacon, ITEM, MESSAGE, MIC-E, NMEA REPORT, North or South, OBJECT, OTHER, PASS ALL, POSITION, Repeater Activation Delay[ms], Report Slot 1, Report Slot 2, Report Slot 3, Report Slot 4, Report Slot 5, Report Slot 6, Report Slot 7, Report Slot 8, STATUS REPORT, Send Sub Tone, Support For Roaming, TOCALL SSID, Transmit Power, WX REPORT, Your SSID; Alarm Setting: Analog Alarm Time[s], Analog Duration of RX[s], Analog Duration of TX[s], Analog ENI Type Select, Analog Emergency Alarm, Analog Emergency ENI Send Select, Digital Alarm Time[s], Digital Call Type, Digital Duration of RX[s], Digital Duration of TX[s], Digital Emergency Alarm, Digital Emergency ENI Send Select, Receive Alarm, Work Alone Response; Alert Tone: Ana Idle Channel Tone, Call Alert, Digi Call ResetTone, Digi Idle Channel Tone, Key Tone, SMS Alert, Startup Sound, Talk Permit, plug-in recording tone; Auto repeater: Auto Repeater A, Auto Repeater B, Auto Roaming, Auto Roaming Start Condition, Out of Range Notify(Times), Rep Cc Limit, Rep Slot PathA, Rep Slot PathB, Repeater Check, Repeater Check Reconnections, Repeater Out of Range Notify, Repeater check Interval Set, Repeater mode, Roaming Effect Wait[s]; BT: BT + int mic, BT + int spk, BT Hold Time, BT MIC Gain, BT On/Off, BT Ptt Hold, BT RX Delay, BT Spk Gain, Backlight Duration, Bt Synchronization ShutDown Host, Bt Vol A, Bt Vol B, Handset Long Key1 P1, Handset Long Key1 P2, Handset Long Key1 P3, Handset Long Key2 P1, Handset Long Key2 P2, Handset Long Key2 P3, Handset Mic Gain, Handset Short Key P1, Handset Short Key P2, Handset Short Key P3, Ptt Sleep Time, Rx Noise Reduction Level, Tx Noise Reduction Level, UpDn Kind, VoxDelay, VoxLevel; Channel, column "APRS RX", "APRS Report Type", "Analog APRS PTT Mode", "Auto Scan", "Band Width", "Busy Lock/TX Permit", "CTCSS/DCS Decode", "CTCSS/DCS Encode", "Call Confirmation", "Channel Type", "DataACK Disable", "Digital APRS PTT Mode", "Exclude Channel From Roaming", "Optional Signal", "PTT ID", "PTT Prohibit", "Ranging", "Reverse", "SMS Confirmation", "Send Talker Alias", "Simplex", "Slot", "Squelch Mode", "TDMA Adaptive", "TDMA", "Talk Around(Simplex)", "Transmit Frequency", "Transmit Power", "Work Alone", "ex_emg_kind"; Channel: APRS RX, APRS Report Type, Analog APRS PTT Mode, Analog APRS Report Freq, Auto Scan, BT Hands Free, Band Width, Busy Lock/TX Permit, CTCSS/DCS Decode, CTCSS/DCS Encode, Call Confirmation, Channel Type, Color Code, Compander, Custom Scrambler, DMR MODE, DataACK Disable, Decode Tone, Digital APRS PTT Mode, Digital APRS Report Channel, Digital Encryption, Encode Tone, Exclude Channel From Roaming, Extend Encryption Type, Multiple key, Optional Signal, PTT ID, PTT Prohibit, Random key, Ranging, Reverse, SMS Confirmation, SMS Forbid, Scrambler Set, Send Talker Alias, Slot, Squelch Mode, TDMA Adaptive, TX Interrupt, Talk Around(Simplex), Transmit Frequency, Transmit Power, Work Alone; Contact/Talk Groups: Call Alert, Call Type; ContactTalkGroups, column "Call Alert", "Call Type"; DTMF Setting: Auto Reset Time[s], D Code Pause, DTMF Interval Character, DTMF Transmitting Time, Decoding Response, First Digit Time[ms], Group Code, PTT ID, PTT ID Pause Time[s], Pretime[ms], Side Tone, Time-Lapse After Encode[ms]; Digital Contact List 1: Call Alert, Call Type; Digital Func: Digital Monitor, Digital Monitor CC, Digital Monitor ID, Digital Remote Stun&Kill, Filter Own ID In MissCall, Group Call Hold Time, Manual Dial -Group TG Hold Time, Manual Dial -Private TG Hold Time, Monitor Slot Hold, Private Call Hold Time, Remote Monitor, SMS Format, TX preamble duration, Voice header repetitions; DigitalContactList, column "Call Alert", "Call Type"; Display: A Channel Name Color, A Zone Name Colour, B Channel Name Color, B Zone Name Colour, Backlight Delay of TX[s], Brightness, CH Switching Keeps Last Caller, Call Display Mode, Call End Prompt Box, Call Sign Display Color, Date Display Format, Display Channel Number, Display Current Contact, Last Caller, Menu Exit Time[s], Separate display, Show Last Call On Launch, Standby BK Picture, Standby Char Color, Time Display, Volume Bar; FM, column "Scan"; FM: Scan; GPS Roaming, tab ddd.ddddd: East or West, North or South; GPS Roaming: East or West, Latitude Degree, Longtitude Degree, North or South, OnOff; GPS/Ranging: Distance Unit, GPS, GPS Mode, GPS Roaming, GPS Template Information, Get GPS Positioning, Ranging Interval[s], Time Zone; Hot Key: Call Object, Call Type, Digi Call Type, Menu, Mode; HotKey_HotKey, column "Call Object", "Call Type", "Content", "Menu", "Mode"; HotKey_QuickCall, column "Operation Type"; Key Function: Key Lock, Long Key P1, Long Key P2, Long Key P3, Long Key P4, Long Key P5, Long Key P6, Long Key PA, Long Key PB, Long Key PC, Long Key PD, Long Key Push(CH selector), Long Key Time[s], Short Key P1, Short Key P2, Short Key P3, Short Key P4, Short Key P5, Short Key P6, Short Key PA, Short Key PB, Short Key PC, Short Key PD, Short Key Push(CH selector); Other: Address Book Is Sent With Its Own Code, Analog Call Hold Time[s], Encryption Type, Fan Open, Frequency Step, HandOpMode, Microphone Speaker Path, SQL Level(A), SQL Level(B), Speaker Mode, TBST, TOT, TOT Predict, Weather Alarm, Weather Channel; Power Save: Auto Shutdown, Auto Shutdown Type; Power-on: Default Startup Channel, Power-on Interface, Power-on Password; Record: Record Function; Roaming Channel: Color Code, Slot; RoamingChannel, column "Slot"; STE: STE Type Of CTCSS, STE When No Signal, Ste Time; Scan List: Digi Group Hold Times, Digi Pri Hold Times, Dropout Delay Time[s], Dwell Time[s], Look Back Time A[s], Look Back Time B[s], Priority Channel Select, Revert Channel; ScanList, column "Priority Channel Select", "Revert Channel"; Talk Alias Settings: Alias Data Format, Alias Display Priority; VFO Scan: VFO Scan Type; Volume/Audio: Ana Mic Gain, Digi Mic Gain, Enhanced Sound Quality, Maximum Volume; Work Mode: Choose Working Mode, Display mode, Main Channel Set, Sub-Channel Mode, VF/MR(A), VF/MR(B); Zone, column "Zone Hide"; Zone: Zone Hide | if the file has a code for it that no sample has | only the file |

More about some of them:

- **GPS Roaming: Radius with the unit `Inch System`.** The box shows metres, the number of the export, until Optional Setting has been opened for the first time since the CPS was started, whichever tab is looked at, and feet from then on. Both were seen with the same file (`asked5-unit-a`, `asked5-unit-b`). So the file alone doesn't say what the box shows. The reason in `unknown` has both numbers, first the one in metres. 0 is 0 in both and is given. With the other unit the box always has the number of the export. The export is in metres in any case, and its cell is never unknown because of this.
- Language, Channel `AES Digital Encryption`, ScanList `Scan Mode` and the column of APRS without a name are unknown in every file. Each has the same value in all samples (layout, "always_seen"), so its place in the file isn't known, and no other value is known either.
- HotKey_HotKey, column 6 (`Call Object TG/DMR ID`), for a key k without a channel in line k: the CPS exports something there that isn't in the file.
- VFO Scan: the window rounds the four frequencies to 7 figures, so the CPS doesn't write a number with more of them itself.
- "it has `x`" is the text that the file has for this field. If the field has a cell in the export with the same words, it is the text of this cell, and not always that of the box: what the box shows is the value that is unknown. DMR MODE has other words in its box than in the export, so its conditions are given with the numbers of `export[45]`.
- Channel, the lines 4001 and 4002: only the boxes of the window are unknown, never the cells of `export`.
- 5Tone Setting: Information Function Name with "Squelch Off": in all samples the text is empty then.
- AES Encryption Code: Encryption Key, if its number of letters is 0: the window was confirmed without a key.
- APRS: Aprs Alt Data with the unit `Meter`: 189 of the numbers up to 9999, among them 625, 1875, 3125, 4375, 5625, 6875, 8125, 9375, which are exactly half a metre more than a whole number. The window shows the feet times 0.3048, rounded, or divided by 3.28084 or 3.2808; the samples fit all of these, and don't show how a half is rounded. Where they give different metres, the value is unknown. A number that was typed in metres is never one of these; they can be there if feet were typed and the unit was changed afterwards.

Fields that are called "likely" above are given like others; what isn't settled is in anytone-rdt-d578uv-layout.md.
