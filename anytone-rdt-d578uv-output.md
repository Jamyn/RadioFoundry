<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 The RadioFoundry Authors -->

# What `anytone-rdt-d578uv-decode.py` writes

```
python3 anytone-rdt-d578uv-decode.py LAYOUT.json FILE.rdt OUT.json
```

The script reads LAYOUT.json and FILE.rdt and nothing else. OUT.json is one JSON object in UTF-8. Two runs with the same files write the same bytes.

## Exit codes

| code | meaning | OUT.json |
|---|---|---|
| 0 | the file was read | written |
| 1 | the file is refused; one line on the error output begins with `refused: ` and says why | not written; an older OUT.json at that place isn't touched |
| 2 | wrong number of arguments, or a file can't be opened, or LAYOUT.json isn't JSON | not written |

A check has to look at the exit code first, and should delete an older OUT.json before the call.

A file is refused when: it is shorter than its parts need or has bytes left at the end; its size isn't the one it gives; one of the fixed texts isn't there (another program, model or version); the frequency mode is none of those in the samples; the line numbers of a list don't go up; a list with a size isn't filled exactly by its records; a number of letters doesn't fit its text; a text holds a control character; a text is longer than in any sample and the file can be read in more than one way.

## The object

| key | type | content |
|---|---|---|
| `file` | object | `bytes` (number): size of the file. `signature` (list of texts): the fixed texts. `frequency_mode`: `code` (number), `name` (text: the mode as the CPS names it), `range` (text shown with it, or `null` if no sample shows it) |
| `fields` | object | every field that is there once: `"Window: Field"` -> value. Names are those of the coverage table |
| `lists` | object | every list that grows: name -> `header`, `lines`, sometimes `not_exported` |
| `tables` | object | every table with a fixed number of lines: name -> `header`, `lines` |
| `unexplained` | list | bytes that differ between samples and belong to no field: `at` (part, byte), `value` (hexadecimal) |
| `notes` | list of texts | things in this file that no sample has: a constant byte with another value, a line above the highest one in the samples, a text longer than any seen, and so on. Empty for a file that is like the samples. **A file with a note may be read wrongly at that place** |

## What a drop-down with lines of a list shows

| field | `text` is | if the file names a line that isn't there |
|---|---|---|
| Other: Priority Zone A, B; Power-on: Startup Zone A, B; Auto repeater: Roaming Zone | the name | the first line that is there, with its `line` |
| Power-on: Startup Channel A, B | `VFO`, or the name of the channel; it counts the members of the zone | the member with this number of the first zone. If the zone has fewer members than this number: `VFO`, and `missing_member` has the number that is in the file |
| APRS: Report Channel 1 to 8 | the name; only digital channels are offered | `Current Channel`. An analog channel counts as not there. The export has the number that is in the file |
| Alarm Setting: Analog Emergency Channel | the name; only analog channels, without Channel VFO A and B | the first line that is offered |
| Alarm Setting: Digital Emergency Channel | the name; only digital channels, without Channel VFO A and B | unknown: no sample shows the box then. When the chosen channel is deleted, the CPS writes the first digital one into the file itself |
| Alarm Setting: Analog Emergency ID | the NUMBER of the line, of the DTMF codes or of the 5Tone codes, as Analog ENI Type Select says; with `None` it is empty | unknown |
| AM/FM: FM Work Channel, AM Work Channel | the NUMBER of the line | unknown: no sample shows the box then. When the chosen FM line is deleted, the CPS writes the first line that is there into the file itself |
| Work Mode: MEM Zone(A) | the name | the first line that is there, with its `line`. When the chosen zone is deleted, the CPS writes this line into the file itself |
| Work Mode: MEM Zone(B) | the name | unknown: only (A) was seen in this state. When the chosen zone is deleted, the CPS writes the first line that is there into the file, as for (A) |
| Auto repeater: Auto Repeater(UHF), (VHF) | `Off`, or the offset frequency as it is exported | unknown |
| Channel: ARC4 Encryption Code, AES Digital Encryption | `Off`, or the No. or Encryption Id that stands on the line | unknown |

`choice` counts what is offered when the codeplug is opened. The CPS offered all channels, not only the digital ones, for a Report Channel in the baseline `filled` as long as nothing was imported; nothing in the file tells that. `text` and `line` are the same either way.

In the columns of an export: a channel whose scan list isn't there has `None`. A zone whose B Channel names a channel that isn't there has empty cells for it and its two frequencies; the box B Channel of the window shows the first member of the zone then. `fields` has what the export has.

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
| line of a list | `{"choice": n, "text": "...", "list": "...", "line": k}`: the drop-down shows lines of a list. `line` is the line number, `list` the key in `lists` or `tables`; `text` is what the drop-down shows; `choice` counts all that is offered, with the entries that are no lines (such as `Off` or `Current Channel`). For such an entry `list` and `line` are missing. If the list is empty, the box is empty: `{"choice": null, "text": ""}`. The value is what the CPS shows when the file is opened: if the file names a line that doesn't exist (any more) or that isn't offered, it is the line or word that the CPS shows instead (see below), and `missing_line` has the number that is in the file. In the same way `missing_member` has the number of a member that the zone doesn't have; `text` is `VFO` then, and `choice` is 0 |
| unknown | `{"unknown": "why"}`: the samples don't settle what is shown for this. No other value has the key `unknown` |

A cell of `export` is a string or unknown, never something else.

## Lists

A line of a list:

| key | content |
|---|---|
| `line` | the line number that the CPS shows, counted from 1. Gaps are possible |
| `in_file` | `true`: there is a record. `false`: the file has no record for it, and the CPS shows or exports the line anyway (hot keys that were never touched; line 1 of AMAir; the lines of `5Tone information`, of which the window always has 16: these have only `fields`) |
| `export` | only for lists with an export: the cells of the line in the CSV export in the order of `header`, exactly the texts between the quotes |
| `missing_lines` | only if a cell of `export` names a line that isn't there and the CPS exports a fixed text for it (for example Scan List of a channel: `None`; Contact of a channel, or B Channel of a zone with its two frequencies: empty): column, counted from 0, as a text -> the line number that is in the file |
| `fields` | what the window shows for the line: `"Window: Field"` -> value |
| `members` | only for Zone, ScanList, ReceiveGroupCallList and RoamingZone: the line numbers of the members, in their order (for channels, channels, contacts and roaming channels) |

Lines are in ascending order. A line that isn't there was never made or was deleted. `lines` is `[]` for an empty list. `not_exported` has the same form as `lines`; it holds a record that is in every file but that the CPS neither shows nor exports (line 101 of FM and AMAir). It isn't to be compared.

References in `export` are the texts that the CPS exports for them (the name of a channel, for example); the line number is in `members`, or in `fields` as `line`.

## Tables

The lines are always in the file. For `APRS`, `GPSRoaming` and `HotKey_QuickCall` all of them are given. For `AES Encryption Code` and `ARC4 Encryption Code` only lines that hold something else than the bytes of an unused line are given. A line has `line`, `export` (if there is an export, else `header` is `null`) and `fields`, as above. `APRS` has one line with 177 cells, in the order of its export.

## Columns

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

Some headers of the CPS are empty or say something else than the cells hold. They are given as they are. In HotKey_HotKey the window's "Digi Call Type" is column 8 and its "Content" column 9.

Column 0 of an export (`No.`, `Key` ...) is the line number.

## Fields, and what each is compared with

"export" means: compare the cell that is named here with the cell of the CSV export, exactly. The value in `fields` is the same in the words of the window; where the words differ, that is said. "window" means: there is no export, or the export says something else; compare the value in `fields` with what the window shows (for a choice `text`, for a tick whether it is ticked). "as typed": neither shows it; compare with what was typed. **GPS Roaming: Radius** is in `fields` as the window shows it: in feet, if "GPS/Ranging: Distance Unit" is `Inch System`. The export has it in metres always; that is the last cell of `export`. **A channel's field that the export has in other words** (numbers instead of names, or counted from 0) is in `fields` as the export has it, except where "other words" is said. How a value was typed isn't always how it comes back: an "Encryption Code: Encryption Key" is always given with 4 figures (typed `432`: `0432`), an "ARC4 Encryption Code: Encryption ID" with 10, filled with zeros in front.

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
| APRS: APRS Auto TX Interval[s] | `fields` | choice | export: `tables`, APRS, column "APRS Auto TX Interval[s]" | sure |
| APRS: APRS Map Icon | `fields` | text | export: `tables`, APRS, column "APRS Map Icon" | sure |
| APRS: APRS Symbol Table | `fields` | text | export: `tables`, APRS, column "APRS Symbol Table" | sure |
| APRS: APRS TG 1 | `fields` | text | export: `tables`, APRS, column "Aprs Tg1" | sure |
| APRS: APRS TG 2 | `fields` | text | export: `tables`, APRS, column "Aprs Tg2" | sure |
| APRS: APRS TG 3 | `fields` | text | export: `tables`, APRS, column "Aprs Tg3" | sure |
| APRS: APRS TG 4 | `fields` | text | export: `tables`, APRS, column "Aprs Tg4" | sure |
| APRS: APRS TG 5 | `fields` | text | export: `tables`, APRS, column "Aprs Tg5" | sure |
| APRS: APRS TG 6 | `fields` | text | export: `tables`, APRS, column "Aprs Tg6" | sure |
| APRS: APRS TG 7 | `fields` | text | export: `tables`, APRS, column "Aprs Tg7" | sure |
| APRS: APRS TG 8 | `fields` | text | export: `tables`, APRS, column "Aprs Tg8" | sure |
| APRS: APRS TX Tone | `fields` | choice | export: `tables`, APRS, column "APRS TX Tone" | sure |
| APRS: Ana AprsTx | `fields` | choice | window | sure |
| APRS: Aprs Alt Data | `fields` | text | window | sure |
| APRS: Aprs Alt Data unit | `fields` | choice | window | sure |
| APRS: AprsDisTime | `fields` | choice | window | sure |
| APRS: CTCSS | `fields` | choice | export: `tables`, APRS, column "CTCSS" | sure |
| APRS: Call Type 1 | `fields` | choice | export: `tables`, APRS, column "Call Type1" | sure |
| APRS: Call Type 2 | `fields` | choice | export: `tables`, APRS, column "Call Type2" | sure |
| APRS: Call Type 3 | `fields` | choice | export: `tables`, APRS, column "Call Type3" | sure |
| APRS: Call Type 4 | `fields` | choice | export: `tables`, APRS, column "Call Type4" | sure |
| APRS: Call Type 5 | `fields` | choice | export: `tables`, APRS, column "Call Type5" | sure |
| APRS: Call Type 6 | `fields` | choice | export: `tables`, APRS, column "Call Type6" | sure |
| APRS: Call Type 7 | `fields` | choice | export: `tables`, APRS, column "Call Type7" | sure |
| APRS: Call Type 8 | `fields` | choice | export: `tables`, APRS, column "Call Type8" | sure |
| APRS: DCS | `fields` | choice | export: `tables`, APRS, column "DCS" | sure |
| APRS: Digipeater Path | `fields` | text | export: `tables`, APRS, column "Enter Your Sending Text" | sure |
| APRS: East or West Hemisphere | `fields` | choice | export: `tables`, APRS, column "East or West Hemisphere" | sure |
| APRS: Enter Your Sending Text | `fields` | text | export: `tables`, APRS, column "Enter Your Sending Text" | sure |
| APRS: Fixed Location Beacon | `fields` | choice | export: `tables`, APRS, column "Fixed Location Beacon" | sure |
| APRS: ITEM | `fields` | tick | export: `tables`, APRS, column "ITEM" | sure |
| APRS: Latitude | `fields` | text | export: `tables`, APRS, column "LatiDegree" and "LatiMinInt" and "LatiMinMark" | sure |
| APRS: Longitude | `fields` | text | export: `tables`, APRS, column "LongtiDegree" and "LongtiMinInt" and "LongtiMinMark" | sure |
| APRS: MESSAGE | `fields` | tick | export: `tables`, APRS, column "MESSAGE" | sure |
| APRS: MIC-E | `fields` | tick | export: `tables`, APRS, column "MIC-E" | sure |
| APRS: Manual TX Interval[s] | `fields` | choice | export: `tables`, APRS, column "Manual TX Interval[s]" | sure |
| APRS: NMEA REPORT | `fields` | tick | export: `tables`, APRS, column "NMEA REPORT" | sure |
| APRS: North or South | `fields` | choice | export: `tables`, APRS, column "North or South" | sure |
| APRS: OBJECT | `fields` | tick | export: `tables`, APRS, column "OBJECT" | sure |
| APRS: OTHER | `fields` | tick | export: `tables`, APRS, column "OTHER" | sure |
| APRS: PASS ALL | `fields` | choice | window | sure |
| APRS: POSITION | `fields` | tick | export: `tables`, APRS, column "POSITION" | sure |
| APRS: Prewave Time[ms] | `fields` | choice | export: `tables`, APRS, column "Prewave Time[ms]" | sure |
| APRS: Repeater Activation Delay[ms] | `fields` | choice | export: `tables`, APRS, column "Repeater Activation Delay[ms]" | sure |
| APRS: Report Channel 1 | `fields` | line | window | sure |
| APRS: Report Channel 2 | `fields` | line | window | sure |
| APRS: Report Channel 3 | `fields` | line | window | sure |
| APRS: Report Channel 4 | `fields` | line | window | sure |
| APRS: Report Channel 5 | `fields` | line | window | sure |
| APRS: Report Channel 6 | `fields` | line | window | sure |
| APRS: Report Channel 7 | `fields` | line | window | sure |
| APRS: Report Channel 8 | `fields` | line | window | sure |
| APRS: Report Slot 1 | `fields` | choice | export: `tables`, APRS, column "slot1" | sure |
| APRS: Report Slot 2 | `fields` | choice | export: `tables`, APRS, column "slot2" | sure |
| APRS: Report Slot 3 | `fields` | choice | export: `tables`, APRS, column "slot3" | sure |
| APRS: Report Slot 4 | `fields` | choice | export: `tables`, APRS, column "slot4" | sure |
| APRS: Report Slot 5 | `fields` | choice | export: `tables`, APRS, column "slot5" | sure |
| APRS: Report Slot 6 | `fields` | choice | export: `tables`, APRS, column "slot6" | sure |
| APRS: Report Slot 7 | `fields` | choice | export: `tables`, APRS, column "slot7" | sure |
| APRS: Report Slot 8 | `fields` | choice | export: `tables`, APRS, column "slot8" | sure |
| APRS: STATUS REPORT | `fields` | tick | export: `tables`, APRS, column "STATUS REPORT" | sure |
| APRS: Send Sub Tone | `fields` | choice | export: `tables`, APRS, column "Send Sub Tone" | sure |
| APRS: Support For Roaming | `fields` | choice | export: `tables`, APRS, column "Support For Roaming" | sure |
| APRS: TOCALL | `fields` | text | export: `tables`, APRS, column "Enter Your Sending Text" | sure |
| APRS: TOCALL SSID | `fields` | choice | export: `tables`, APRS, column "TOCALL SSID   (default is 0)" | sure |
| APRS: Transmission Frequency1[MHz] | `fields` | text | export: `tables`, APRS, column "Transmission Frequency0" | sure |
| APRS: Transmission Frequency2[MHz] | `fields` | text | export: `tables`, APRS, column "Transmission Frequency1" | sure |
| APRS: Transmission Frequency3[MHz] | `fields` | text | export: `tables`, APRS, column "Transmission Frequency2" | sure |
| APRS: Transmission Frequency4[MHz] | `fields` | text | export: `tables`, APRS, column "Transmission Frequency3" | sure |
| APRS: Transmission Frequency5[MHz] | `fields` | text | export: `tables`, APRS, column "Transmission Frequency4" | sure |
| APRS: Transmission Frequency6[MHz] | `fields` | text | export: `tables`, APRS, column "Transmission Frequency5" | sure |
| APRS: Transmission Frequency7[MHz] | `fields` | text | export: `tables`, APRS, column "Transmission Frequency6" | sure |
| APRS: Transmission Frequency8[MHz] | `fields` | text | export: `tables`, APRS, column "Transmission Frequency7" | sure |
| APRS: Transmit Delay[ms] | `fields` | choice | export: `tables`, APRS, column "Transmit Delay[ms]" | sure |
| APRS: Transmit Power | `fields` | choice | export: `tables`, APRS, column "Transmit Power" | sure |
| APRS: WX REPORT | `fields` | tick | export: `tables`, APRS, column "WX REPORT" | sure |
| APRS: Your Call Sign | `fields` | text | export: `tables`, APRS, column "Enter Your Sending Text" | sure |
| APRS: Your SSID | `fields` | choice | export: `tables`, APRS, column "Your SSID" | sure |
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
| Hot Key: Digi Call Type | `lists`, HotKey_HotKey | text | export: `export[8]` | sure |
| Hot Key: Content | `lists`, HotKey_HotKey | text | export: `export[9]` | sure |
| Channel: 2TONE Decode | `lists`, Channel | text | export: `export[34]` | sure |
| Channel: 2Tone ID | `lists`, Channel | text | export: `export[17]` | sure |
| Channel: 5Tone ID | `lists`, Channel | text | export: `export[18]` | sure |
| Channel: AES Digital Encryption | `lists`, Channel | line | window | sure |
| Channel: APRS RX | `lists`, Channel | tick | export: `export[37]` | sure |
| Channel: APRS Report Type | `lists`, Channel | choice | export: `export[40]` | sure |
| Channel: ARC4 Encryption Code | `lists`, Channel | line | window | sure |
| Channel: Analog APRS PTT Mode | `lists`, Channel | choice | export: `export[38]` | sure |
| Channel: Analog APRS Report Freq | `lists`, Channel | choice | window | sure |
| Channel: Auto Scan | `lists`, Channel | tick | export: `export[49]` | sure |
| Channel: BT Hands Free | `lists`, Channel | tick | window | sure |
| Channel: Band Width | `lists`, Channel | choice | export: `export[6]` | sure |
| Channel: Busy Lock/TX Permit | `lists`, Channel | text | export: `export[13]` | sure |
| Channel: CTCSS/DCS Decode | `lists`, Channel | choice | window | sure |
| Channel: CTCSS/DCS Encode | `lists`, Channel | choice | export: `export[8]` (other words than in `fields`) | sure |
| Channel: Call Confirmation | `lists`, Channel | tick | export: `export[30]` | sure |
| Channel: Channel Name | `lists`, Channel | text | export: `export[1]` | sure |
| Channel: Channel Type | `lists`, Channel | choice | export: `export[4]` | sure |
| Channel: Color Code | `lists`, Channel | choice | export: `export[20]` | sure |
| Channel: Compander | `lists`, Channel | tick | window | sure |
| Channel: Correct Frequency[Hz] | `lists`, Channel | text | export: `export[42]` | sure |
| Channel: Custom CTCSS | `lists`, Channel | text | export: `export[33]` | sure |
| Channel: Custom Scrambler | `lists`, Channel | choice | window | sure |
| Channel: DMR MODE | `lists`, Channel | choice | export: `export[45]` (other words than in `fields`) | sure |
| Channel: DTMF ID | `lists`, Channel | text | export: `export[16]` | sure |
| Channel: DataACK Disable | `lists`, Channel | tick | export: `export[46]` | sure |
| Channel: Decode Tone | `lists`, Channel | text | export: `export[7]` | sure |
| Channel: Digital APRS PTT Mode | `lists`, Channel | choice | export: `export[39]` | sure |
| Channel: Digital APRS Report Channel | `lists`, Channel | choice | export: `export[41]` | sure |
| Channel: Digital Encryption | `lists`, Channel | choice | window | sure |
| Channel: Encode Tone | `lists`, Channel | text | export: `export[8]` | sure |
| Channel: Exclude Channel From Roaming | `lists`, Channel | choice | export: `export[44]` (other words than in `fields`) | sure |
| Channel: Extend Encryption Type | `lists`, Channel | choice | window | sure |
| Channel: Multiple key | `lists`, Channel | choice | window | sure |
| Channel: Optional Signal | `lists`, Channel | choice | export: `export[15]` | sure |
| Channel: PTT ID | `lists`, Channel | choice | export: `export[19]` | sure |
| Channel: PTT Prohibit | `lists`, Channel | tick | export: `export[24]` | sure |
| Channel: R5ToneEot | `lists`, Channel | text | export: `export[48]` | sure |
| Channel: R5toneBot | `lists`, Channel | text | export: `export[47]` | sure |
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
| Channel: Squelch Mode | `lists`, Channel | text | export: `export[14]` | sure |
| Channel: TDMA Adaptive | `lists`, Channel | tick | export: `export[27]` | sure |
| Channel: TX Interrupt | `lists`, Channel | choice | window | sure |
| Channel: Talk Around(Simplex) | `lists`, Channel | tick | export: `export[31]` | sure |
| Channel: Transmit Frequency | `lists`, Channel | text | export: `export[3]` | sure |
| Channel: Transmit Power | `lists`, Channel | choice | export: `export[5]` | sure |
| Channel: Work Alone | `lists`, Channel | tick | export: `export[32]` | sure |
| Radio ID List: Radio ID | `lists`, RadioIDList | text | export: `export[1]` | sure |
| Radio ID List: Radio ID Name | `lists`, RadioIDList | text | export: `export[2]` | sure |
| Zone: A Channel | `lists`, Zone | text | export: `export[5]` | sure |
| Zone: B Channel | `lists`, Zone | text | export: `export[8]` | sure |
| Zone: Zone Hide | `lists`, Zone | tick | export: `export[11]` | sure |
| Zone: Zone Name | `lists`, Zone | text | export: `export[1]` | sure |
| Scan List: Digi Group Hold Times | `lists`, ScanList | choice | window | sure |
| Scan List: Digi Pri Hold Times | `lists`, ScanList | choice | window | sure |
| Scan List: Dropout Delay Time[s] | `lists`, ScanList | choice | export: `export[16]` | sure |
| Scan List: Dwell Time[s] | `lists`, ScanList | choice | export: `export[17]` | sure |
| Scan List: Look Back Time A[s] | `lists`, ScanList | choice | export: `export[14]` | sure |
| Scan List: Look Back Time B[s] | `lists`, ScanList | choice | export: `export[15]` | sure |
| Scan List: Priority Channel 1 | `lists`, ScanList | text | export: `export[7]` | sure |
| Scan List: Priority Channel 2 | `lists`, ScanList | text | export: `export[10]` | sure |
| Scan List: Priority Channel Select | `lists`, ScanList | choice | export: `export[6]` | sure |
| Scan List: Revert Channel | `lists`, ScanList | text | export: `export[13]` | sure |
| Scan List: Scan List Name | `lists`, ScanList | text | export: `export[1]` | sure |
| Analog Address Book: Name | `lists`, AnalogAddressBook | text | export: `export[2]` | sure |
| Analog Address Book: Number | `lists`, AnalogAddressBook | text | export: `export[1]` | sure |
| Contact/Talk Groups: Call Alert | `lists`, ContactTalkGroups | text | export: `export[4]` | sure |
| Contact/Talk Groups: Call Type | `lists`, ContactTalkGroups | choice | export: `export[3]` | sure |
| Contact/Talk Groups: Name | `lists`, ContactTalkGroups | text | export: `export[2]` | sure |
| Contact/Talk Groups: TG/DMR ID | `lists`, ContactTalkGroups | text | export: `export[1]` | sure |
| Digital Contact List 1: Call Alert | `lists`, DigitalContactList | text | export: `export[9]` | sure |
| Digital Contact List 1: Call Type | `lists`, DigitalContactList | choice | export: `export[8]` | sure |
| Digital Contact List 1: City | `lists`, DigitalContactList | text | export: `export[4]` | sure |
| Digital Contact List 1: Country | `lists`, DigitalContactList | text | export: `export[6]` | sure |
| Digital Contact List 1: Name | `lists`, DigitalContactList | text | export: `export[3]` | sure |
| Digital Contact List 1: Remarks | `lists`, DigitalContactList | text | export: `export[7]` | sure |
| Digital Contact List 1: Repeater Number | `lists`, DigitalContactList | text | export: `export[2]` | sure |
| Digital Contact List 1: State/Prov | `lists`, DigitalContactList | text | export: `export[5]` | sure |
| Digital Contact List 1: TG/DMR ID | `lists`, DigitalContactList | text | export: `export[1]` | sure |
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
| GPS Roaming: East or West | `tables`, GPSRoaming | choice | export: `export[5]` | sure |
| GPS Roaming: Latitude Degree | `tables`, GPSRoaming | choice | export: `export[2]` | sure |
| GPS Roaming: Latitude Minute | `tables`, GPSRoaming | text | export: `export[6]`, `export[7]` | sure |
| GPS Roaming: Longtitude Degree | `tables`, GPSRoaming | choice | export: `export[4]` | sure |
| GPS Roaming: Longtitude Minute | `tables`, GPSRoaming | text | export: `export[8]`, `export[9]` | sure |
| GPS Roaming: North or South | `tables`, GPSRoaming | choice | export: `export[3]` | sure |
| GPS Roaming: OnOff | `tables`, GPSRoaming | choice | export: `export[0]` | sure |
| GPS Roaming: Radius | `tables`, GPSRoaming | text | export: `export[10]` | sure |
| GPS Roaming: Zone | `tables`, GPSRoaming | text | export: `export[1]` | sure |
| GPS Roaming, tab ddd.ddddd: East or West | `tables`, GPSRoaming | choice | export: `export[5]` | sure |
| GPS Roaming, tab ddd.ddddd: Latitude Degree | `tables`, GPSRoaming | text | export: `export[2]`, `export[6]`, `export[7]` | sure |
| GPS Roaming, tab ddd.ddddd: Longtitude Degree | `tables`, GPSRoaming | text | export: `export[4]`, `export[8]`, `export[9]` | sure |
| GPS Roaming, tab ddd.ddddd: North or South | `tables`, GPSRoaming | choice | export: `export[3]` | sure |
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
| Friend List | `lists`, Friend List: the TG/DMR ID of the contact in "Friend List: TG/DMR ID" |

## Fields that may be unknown

These are the only places where `{"unknown": ...}` is expected in a file that is not damaged:

The layout has the whole list, field by field, with each condition: `unknown_when` in anytone-rdt-d578uv-layout.json, and "Where a value can be unknown" in anytone-rdt-d578uv-layout.md. In short:

- Other: Language; Channel, column `AES Digital Encryption`; ScanList, column `Scan Mode`; APRS, the column without a name: in every file. Each has the same value in all samples (layout, "always_seen"), so its place in the file isn't known, and no other value is known either.
- HotKey_HotKey, column 6 (`Call Object TG/DMR ID`) for a key k without a channel in line k: the CPS exports something there that isn't in the file.
- VFO Scan: the four frequencies, if they have more than 7 figures (the window rounds to 7, so the CPS doesn't write such a number itself).
- APRS, columns `APRS TG` and `Transmission Frequency [MHz]`, which no window shows: only two values of each were seen; if they are larger than fits the bytes that were seen in use, they are unknown.
- A line that doesn't exist, where the table above says so, or that a cell of an export names and for which no sample shows what the CPS exports. No window was opened, and nothing exported, in such a state.
- 5Tone Setting: Information Function Name with "Squelch Off", if there is a text in the file. In all samples it is empty.
- AES Encryption Code: Encryption Key, if its number of letters is 0: the window was confirmed without a key.
- Startup Channel A and B, if there is no zone at all.
- A code that no sample has. This is a sign of a damaged file, or of a setting that can't be made in the CPS.

Fields that are called "likely" above are given like others; what isn't settled is in anytone-rdt-d578uv-layout.md.
