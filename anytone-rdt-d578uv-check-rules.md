<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 The RadioFoundry Authors -->

# AnyTone AT-D578UV `.rdt`: the rules of the check

These are the rules by which `anytone-rdt-d578uv-expect.py` makes the table of expected values and `anytone-rdt-d578uv-check.py` compares it with what the decoder says. They are meant to be enough to write the same check again. "Plan" is `anytone-rdt-d578uv-plan.md`, "departure 13" is section 13 of `anytone-rdt-d578uv-deviations.md`, "notes" is `anytone-rdt-d578uv-bundle-notes.md`.

## The order of the work

1. `expect.py untouched MAIN UNTOUCHED.json`: once, from the open samples of the main build.
2. `expect.py table FOLDER OUT --untouched UNTOUCHED.json --count N`: for the samples to be checked, from their exports, records and pictures. No `.rdt` file, layout or decoder is needed or opened (departure 14).
3. If it says that something wasn't read, two people read the pictures in `OUT/unread.tsv`, without seeing each other's table. Step 2 again with `--reading A.tsv --reading B.tsv`; where they differ, a third one reads, `--third C.tsv`. Only when nothing is left does the script write `expected.jsonl`.
4. The SHA-256 of `expected.jsonl` is committed (departure 14, number 4).
5. `check.py expected.jsonl SAMPLES LAYOUT DECODE REPORT DIFFERENCES`: once.

## What passes

- The check passes if there is no wrong value in any sample, and if there is no file that the table doesn't name (plan, "Pass rule": "The check passes if every one of the held-back samples was read and there isn't a single wrong value"). Exit code 0: passed. 1: not passed. 2: the check could not be made.
- Two texts are equal if every letter is, spaces and small and capital letters too. A number is compared as the text that the CPS shows. No tolerance (plan: "as exact text or exact number. No tolerance, no trimming and no letter case ignored").
- A tick is `true` or `false`, never a text.
- Something that is missing in the output (list, field, column, record, member) is a wrong value, and so is something that is there and not expected (plan: "that there are **no more** records or members than expected").
- A field for which fewer than two different values were compared, in all samples together, counts as not checked (plan, last sentence of the pass rule). It doesn't change passed or not passed; the report lists it.
- The decoder is run on each file by itself, in a new empty folder, with the file under the name `file.rdt`. These are wrong values, and the sample then has no others: the file is missing; its SHA-256 isn't the one of the record; the decoder refuses it; it ends with a code other than 0; it hasn't ended after 300 seconds; it wrote nothing; what it wrote isn't a JSON object of the described form, or has a key twice.

## Where the expected value comes from

"**The value that counts is the one that came back**, not the one that was typed" (plan, "How a sample is made and accepted", 5). In this order:

1. Fields with an export: the export. The cell of the CSV file is compared with the cell of the output (`export`), and what the window shows for it, by the tables below, with the output's `fields`. Where a picture of the window shows it too, both are compared when the table is made; where they differ, the export counts and the place is listed in `window-and-export-differ.tsv`. The exceptions are named below.
2. Fields without an export: the picture of the window that was opened again after the file was saved and opened (plan, "Known exceptions": "The window that is read again is the judge").
3. The three keys that can't be read again: the text that was typed.
4. Fields that the sample didn't touch and whose window wasn't opened again: what this window shows in the baseline of the sample.

### Fields named in a record under `other`, `changed` or `passed_over`

They have no rule of their own, because what was entered is never used as the expected value:

- `other` (looks different than before OK) and `changed` (a later entry changed it): the export, or the picture of the window opened again, as for every field (notes: "take the value from the export or from the picture of the window that was opened again").
- `passed_over` (couldn't be used): the same. The window shows what the field kept, often in grey. A grey text counts like a black one (departure 13).
- In the records of two runs these lists can name fields that the sample didn't set (departure 6). That changes nothing here, for the same reason.
- `texts` of a record is not the judge of any field. **Where the picture of the window opened again shows another text than `texts`, the picture counts**, in every field. The reason: `texts` was read by clicking into the box and copying what was selected; if a box doesn't take the focus, that is the text of another box. In the pictures of `wanted-16-one`, `wanted-16-every-second` and `needed-5tone-37`, for example, the box Information Function Name is empty, and the text in the record is that of Information ID. This doesn't depend on what the decoder gives.
- `texts` is used for one thing only, for what no picture shows: spaces at the ends of a text whose letters agree (see "Spaces"), and a box that looks empty while `texts` has nothing but spaces (they count) or the sign `_`, which the edge of a box can hide (people read it).

### Choices given as numbers

A record gives a choice as `[i, n]`, number i of a list with n entries. This number is never turned into an expected value: the list can have offered other entries than in another sample, and it can have changed since. What the window or the export shows at the end is the value. The number is used only to find which of the 16 information records of the 5Tone window was opened.

### Fields that the sample didn't touch

`expect.py untouched` reads every window of the open samples of the main build. For a field that a sample didn't name under `entered`, `changed` or `passed_over`, in a window whose file is otherwise like its baseline, the picture shows the value of the baseline. All samples of a baseline have to agree. Where they don't, the value of the samples whose file is the baseline's counts, then the one that the survey gives for a new codeplug, then one that nine of ten show. For a sample to be checked, this value is expected for a field without an export if its window wasn't opened again, with these limits:

- The field shows a line of another list (table "Fields that show a line of a list"), and the export of that list isn't the baseline's: not compared (N2). The same for Startup Channel if the zones or the channels have changed, and for Analog Emergency ID if the 5Tone codes have.
- The frequency mode, the options of the CPS or its extended functions were changed: not compared (N7).
- No picture shows it untouched and only the survey names a value (AM/FM Function, Auto Shutdown, Record Function): not compared (N12). The survey isn't an export, a record or a picture.
- A field of a channel, scan list or AM Air line that only the window has: the baseline's value counts only if the line in the export is the same as in the baseline, in all its cells. Otherwise not compared (N1).
- Change of the frequency mode on the filled baseline: the CPS clears the codeplug. The exports show it for their lists. Encryption Code, AES, ARC4 and 2Tone decode have no export: not compared (N7).

### The keys

"For Encryption Key of AES and of Encryption Code and Encryption ID of ARC4 the text counts that was typed" (plan, "The export hides or says something else"). It is the last text under `entered` for that line. Encryption Key of Encryption Code is filled with zeros in front to 4 digits (departure 10), Encryption ID of ARC4 to 10 (plan: "a short key is filled up with zeros"). If the window of the line was confirmed later without typing a key, nothing shows what became of it: not compared (N10). The decoder may then say "unknown" for AES, see below.

## Comparing records, places and members

- Records of a list with an export: the line numbers of the output have to be those of column 0 of the export, all of them, no others, in ascending order, none twice. Compared are the number of records and each place. `GPSRoaming` and `APRS` have no line number in the export; there the lines count from 1.
- Every line of the output has as many cells as the export.
- Members of Zone, ScanList, ReceiveGroupCallList and RoamingZone: the export gives names, for the first three with frequencies or IDs. The output gives line numbers. The number of members has to be equal, and each member, in its order, has to be a line that has this name and these frequencies or this ID. If several lines have them, any of these is right; the place is listed (N3). A member with an empty name in the export names a record that isn't there any more: the output has to give a line that isn't in the list; which one can't be compared (N11). A name can have the sign `|` in it, which also stands between two names. If the cell can be cut in more than one way, the number of members comes from the frequencies or IDs, and the members aren't compared (N3).
- `5Tone information` always has 16 lines. `2Tone decode`: every line in which the picture shows something.
- `Encryption Code`, `AES Encryption Code`, `ARC4 Encryption Code`: the lines whose windows were confirmed, or that the filled baseline has.
- Friend List: the picture shows the friends by name and not in their order (notes, number 18). Compared are the number of friends and their IDs, each as often as it is there. The place isn't compared (N9).
- `not_exported` in the output (line 101 of FM and AM Air) isn't compared; the CPS neither shows nor exports it. `notes` of the decoder are counted in the report.

## Choices in the output

`text` is compared. If the output also gives `choice` and the text is in the list of the survey, the number has to be its place in that list. `line` is compared if the field shows a line of a list. Then every line with that name is right (N3 if there are several); for `Off`, `None`, `Current Channel`, `VFO` and an empty box there must be no line. Another field must not have a `line`.

## Frequency mode

Its number is compared with the one in the name that the survey gives for the choice of the record's last step `band`, and its name with that name. The range is compared with the title of the main window. One name isn't compared, because the survey breaks the line in the middle of it: that of number 13 (N11).

## "Unknown"

Departure 15: only for a field, or a condition of a field, that `unknown_when` of the layout names, and only if the exports, the records or the pictures show that the condition is met. It is listed and counts as not solved. If nothing shows it, it is a wrong value. A condition that isn't in this table is never accepted.

| condition in the layout | what has to show it |
|---|---|
| "always: no place in the file was found for it" | nothing: it is named for every file |
| "if it names a line ... that doesn't exist" (also "or isn't offered") | the field showed a record when it was set (picture before OK), or in the baseline, and the export of that list has no record of that name now. For Digital Emergency Channel also: the line on which that channel stood isn't there or is an A-Analog channel now. For Analog Emergency ID: no line with that number in the export of the 5Tone codes. For a cell of an export: the name that was imported or chosen isn't in the other list any more, and the cell doesn't have it any more. For a friend: his ID isn't in the exported contacts. For ARC4 Encryption Code and AES Digital Encryption: no line of the table has the number that the window shows |
| "if there is no zone" | the export has no zone |
| "in line k, if there is no line k in list Channel" (Hot Key, column 6) | the exported channels have no line k |
| "... or its number of letters doesn't fit" (AES, Encryption Key) | the record: the window was confirmed and no key typed (N10) |
| "... has the code 0 and the text n9 isn't empty" (5Tone, Information Function Name) | a function name was typed into this record, and the picture shows the option Squelch Off |

## Reasons for "not compared"

This list is closed (departure 15). Each case is counted in the report, and named if there are at most 60 samples. For N3, N11 and N9 something is compared all the same: what is missing is the line, the place or the spelling.

| reason | text |
|---|---|
| N1 | no export has the field, and the window of this line was not opened again |
| N2 | no export has the field, its tab or window was not opened again, and the sample changed the list that it shows a line of |
| N3 | several records of the list have the name that is shown, so the line is only compared with all of them |
| N4 | AM Air behind a missing line: the export is not the judge of the name, and the window was not opened again |
| N5 | the record of the 5Tone window was used but not shown again |
| N6 | friends were chosen or their contacts changed, but no picture shows the whole list of friends afterwards |
| N7 | the Frequency Mode or an option of the CPS was changed and the window was not opened again |
| N8 | open samples only: the picture is one that the script does not read for certain and nobody has read |
| N9 | the place of a friend in the list: the window sorts by name |
| N10 | the window with the key box was confirmed again and no key typed: nothing shows what became of the key |
| N11 | the text is compared, but nothing the CPS gave back tells the line, or the exact spelling of this name |
| N12 | untouched, and no picture or export of an open sample shows it untouched; only the survey names it |
| N13 | the export has a text here that no rule turns into the words of the window, and the window was not opened again |

N8 can't occur in a held-back sample: there the table isn't finished as long as something is unread.

## Fields that have a rule of their own

| field | rule | why |
|---|---|---|
| Channel: DMR MODE | the export has 0 for two texts. Column 45 = 0 with column 36 (Simplex) `On`: `DMO/simplex`; 0 with `Off`: `Repeater`; 1: `Repeater`; 2: `DCDM/Double Slot`; 3: `DCDM TS split` | all pictures of channel windows of the open samples show this (641 windows). None of them is of Channel VFO A or B, lines 4001 and 4002: for these it is taken over from the other channels, as for every field of the window. Plan: "Talk around ("Simplex") is exported as "On" with DMR MODE 0" |
| Channel: AES Digital Encryption, ARC4 Encryption Code | the picture. The window shows the number on the chosen line, the export the number of the line. The line has to be one with that number. `Off` can also be a line of ARC4 whose number is `Off` | notes, number 5: "**Window and export differ**" |
| Channel, column 28; ScanList, column 5; APRS, column 63 | the export; the layout may say "unknown" | layout, "always" |
| Zone: B Channel | the export, also where it is empty and the window shows the first member | notes, after the table of `wanted2-*`; output text, "`fields` has what the export has" |
| Hot Key: Call Object | the name. Columns 5 and 6 are compared as cells of the export | notes, number 4: "The name counts" |
| AM Air: Name | the picture. If the window wasn't opened: the export up to the first byte 0, if no line in front is missing and no line of the list was edited; otherwise not compared (N4) | plan: "names are exported with a byte that isn't text. The window is the judge"; notes: "names behind a missing line: they come back shifted or empty" |
| AMAir, column 3 | the export, but not behind a missing line and not after an edit (N4) | the same sentences |
| GPS Roaming: Radius | the export has metres. With Distance Unit `Inch System` the window shows feet: metres times 3.28084, rounded half up. If the unit isn't known: not compared | notes, number 9: "1000 meters became 3281 feet" |
| 5Tone Setting: Information ID NO. | not compared; it tells which of the 16 records the fields below it show | plan: "It isn't a setting itself" |
| 5Tone Setting: Information Function Name | the picture, also where the box is empty with the option Msg Group and `texts` has something | see `texts` above |
| 5Tone information | the picture for each record that was shown; `untouched` for a record that no step used; a record that was used and not shown again isn't compared (N5) | plan, "The window that is read again is the judge" |
| 2Tone decode | a line is what the picture shows, also an empty cell for a missing second tone. If two pictures show the same line, both have to be equal | the same |
| Power-on: Power-on Display | 14 boxes with one letter each. An empty box in front of a filled one is a space, empty ones behind the last letter are nothing | |
| Prefabricated SMS: Content | the export; the box in the window has several lines and isn't read | |
| Long keys in grey | the text that the window shows | departure 13 |

## Export and window

Column numbers count from 0. The first column of a list is the line number.

**Channel**, fields `Channel: ...`

| field | column | how the window says it |
|---|---|---|
| Channel Name | 1 | the same text |
| Receive Frequency | 2 | the same text |
| Transmit Frequency | 3 | the same text |
| Channel Type | 4 | the same text |
| Transmit Power | 5 | the same text |
| Band Width | 6 | the same text |
| Decode Tone | 7 | the same text |
| Encode Tone | 8 | the same text |
| Radio ID | 12 | the same text |
| Busy Lock/TX Permit | 13 | the same text |
| Squelch Mode | 14 | the same text |
| Optional Signal | 15 | the same text |
| DTMF ID | 16 | the same text |
| 2Tone ID | 17 | the same text |
| 5Tone ID | 18 | the same text |
| PTT ID | 19 | the same text |
| Color Code | 20 | the same text |
| Scan List | 22 | the same text |
| Receive Group List | 23 | the same text |
| Custom CTCSS | 33 | the same text |
| 2TONE Decode | 34 | the same text |
| Analog APRS PTT Mode | 38 | the same text |
| Digital APRS PTT Mode | 39 | the same text |
| APRS Report Type | 40 | the same text |
| Digital APRS Report Channel | 41 | the same text |
| Correct Frequency[Hz] | 42 | the same text |
| R5toneBot | 47 | the same text |
| R5ToneEot | 48 | the same text |
| PTT Prohibit | 24 | `On` or `1`: ticked; `Off` or `0`: not ticked |
| Reverse | 25 | `On` or `1`: ticked; `Off` or `0`: not ticked |
| TDMA Adaptive | 27 | `On` or `1`: ticked; `Off` or `0`: not ticked |
| Call Confirmation | 30 | `On` or `1`: ticked; `Off` or `0`: not ticked |
| Talk Around(Simplex) | 31 | `On` or `1`: ticked; `Off` or `0`: not ticked |
| Work Alone | 32 | `On` or `1`: ticked; `Off` or `0`: not ticked |
| Ranging | 35 | `On` or `1`: ticked; `Off` or `0`: not ticked |
| APRS RX | 37 | `On` or `1`: ticked; `Off` or `0`: not ticked |
| SMS Confirmation | 43 | `On` or `1`: ticked; `Off` or `0`: not ticked |
| DataACK Disable | 46 | `On` or `1`: ticked; `Off` or `0`: not ticked |
| Auto Scan | 49 | `On` or `1`: ticked; `Off` or `0`: not ticked |
| Send Talker Alias | 50 | `On` or `1`: ticked; `Off` or `0`: not ticked |
| CTCSS/DCS Decode | 7 | `Off`; `DCS` if the cell begins with D; otherwise `CTCSS` |
| CTCSS/DCS Encode | 8 | `Off`; `DCS` if the cell begins with D; otherwise `CTCSS` |
| Slot | 21 | `Slot` in front of the number |
| Exclude Channel From Roaming | 44 | the choice with this number in the list of "Exclude Channel From Roaming", counted from 0 |
| DMR MODE | 45, 36 | see "Fields that have a rule of their own" |

**RadioIDList**, fields `Radio ID List: ...`

| field | column | how the window says it |
|---|---|---|
| Radio ID | 1 | the same text |
| Radio ID Name | 2 | the same text |

**Zone**, fields `Zone: ...`

| field | column | how the window says it |
|---|---|---|
| Zone Name | 1 | the same text |
| A Channel | 5 | the same text |
| B Channel | 8 | the same text |
| Zone Hide | 11 | `On` or `1`: ticked; `Off` or `0`: not ticked |

**ScanList**, fields `Scan List: ...`

| field | column | how the window says it |
|---|---|---|
| Scan List Name | 1 | the same text |
| Priority Channel Select | 6 | the same text |
| Priority Channel 1 | 7 | the same text |
| Priority Channel 2 | 10 | the same text |
| Revert Channel | 13 | the same text |
| Look Back Time A[s] | 14 | the same text |
| Look Back Time B[s] | 15 | the same text |
| Dropout Delay Time[s] | 16 | the same text |
| Dwell Time[s] | 17 | the same text |

**AnalogAddressBook**, fields `Analog Address Book: ...`

| field | column | how the window says it |
|---|---|---|
| Number | 1 | the same text |
| Name | 2 | the same text |

**ContactTalkGroups**, fields `Contact/Talk Groups: ...`

| field | column | how the window says it |
|---|---|---|
| TG/DMR ID | 1 | the same text |
| Name | 2 | the same text |
| Call Type | 3 | the same text |
| Call Alert | 4 | the same text |

**DigitalContactList**, fields `Digital Contact List 1: ...`

| field | column | how the window says it |
|---|---|---|
| TG/DMR ID | 1 | the same text |
| Repeater Number | 2 | the same text |
| Name | 3 | the same text |
| City | 4 | the same text |
| State/Prov | 5 | the same text |
| Country | 6 | the same text |
| Remarks | 7 | the same text |
| Call Type | 8 | the same text |
| Call Alert | 9 | the same text |

**PrefabricatedSMS**, fields `Prefabricated SMS: ...`

| field | column | how the window says it |
|---|---|---|
| Content | 1 | the same text |

**FM**, fields `FM: ...`

| field | column | how the window says it |
|---|---|---|
| Frequency[MHz] | 1 | the number with two decimals |
| Scan | 2 | the same text |

**ReceiveGroupCallList**, fields `Receive Group Call List: ...`

| field | column | how the window says it |
|---|---|---|
| Receive Group Name | 1 | the same text |

**AutoRepeaterOffsetFrequencys**, fields `Auto Repeater Offset Frequencys: ...`

| field | column | how the window says it |
|---|---|---|
| Offset Frequency[MHz] | 1 | in MHz with five decimals (`600.00 KHz` is `0.60000`) |

**RoamingChannel**, fields `Roaming Channel: ...`

| field | column | how the window says it |
|---|---|---|
| Receive Frequency | 1 | the same text |
| Transmit Frequency | 2 | the same text |
| Color Code | 3 | the same text |
| Slot | 4 | the same text |
| Name | 5 | the same text |

**RoamingZone**, fields `Roaming Zone: ...`

| field | column | how the window says it |
|---|---|---|
| Roaming Zone Name | 1 | the same text |

**AMAir**, fields `AM Air: ...`

| field | column | how the window says it |
|---|---|---|
| Frequency[MHz] | 1 | the number with five decimals |
| Scan | 2 | the choice with this number in the list of "Scan", counted from 0 |

**HotKey_State**, fields `Hot Key: ...`

| field | column | how the window says it |
|---|---|---|
| State Information | 1 | the same text |

**HotKey_HotKey**, fields `Hot Key: ...`

| field | column | how the window says it |
|---|---|---|
| Mode | 1 | the same text |
| Menu | 2 | the same text |
| Call Type | 3 | the same text |
| Call Object | 4 | the same text |
| Digi Call Type | 8 | the same text |
| Content | 9 | the same text |

**GPSRoaming**, fields `GPS Roaming: ...`

| field | column | how the window says it |
|---|---|---|
| OnOff | 0 | the choice with this number in the list of "OnOff", counted from 0 |
| Zone | 1 | the same text |
| Latitude Degree | 2 | the same text |
| North or South | 3 | the choice with this number in the list of "North or South", counted from 0 |
| Longtitude Degree | 4 | the same text |
| East or West | 5 | the choice with this number in the list of "East or West", counted from 0 |
| Latitude Minute | 6, 7 | minutes and hundredths, `12.00` and `34.00` are `12.34` |
| Longtitude Minute | 8, 9 | as Latitude Minute |

**GPSRoaming**, second tab, fields `GPS Roaming, tab ddd.ddddd: ...`

| field | column | how the window says it |
|---|---|---|
| Latitude Degree | 2, 6, 7 | degrees with five decimals, half up |
| Longtitude Degree | 4, 8, 9 | degrees with five decimals, half up |
| North or South | 3 | the choice with this number in the list of "North or South", counted from 0 |
| East or West | 5 | the choice with this number in the list of "East or West", counted from 0 |

**APRS**, one line, fields `APRS: ...`

| field | column | how the window says it |
|---|---|---|
| APRS Auto TX Interval[s] | 1 | the choice with this number in the list of "APRS Auto TX Interval[s]", counted from 0 |
| Support For Roaming | 2 | the choice with this number in the list of "Support For Roaming", counted from 0 |
| Fixed Location Beacon | 3 | the choice with this number in the list of "Fixed Location Beacon", counted from 0 |
| North or South | 7 | the choice with this number in the list of "North or South", counted from 0 |
| East or West Hemisphere | 11 | the choice with this number in the list of "East or West Hemisphere", counted from 0 |
| Repeater Activation Delay[ms] | 46 | the choice with this number in the list of "Repeater Activation Delay[ms]", counted from 0 |
| APRS TX Tone | 47 | the choice with this number in the list of "APRS TX Tone", counted from 0 |
| TOCALL SSID | 49 | the choice with this number in the list of "TOCALL SSID", counted from 0 |
| Your SSID | 51 | the choice with this number in the list of "Your SSID", counted from 0 |
| Send Sub Tone | 58 | the choice with this number in the list of "Send Sub Tone", counted from 0 |
| CTCSS | 59 | the choice with this number in the list of "CTCSS", counted from 0 |
| DCS | 60 | the choice with this number in the list of "DCS", counted from 0 |
| Transmit Power | 62 | the choice with this number in the list of "Transmit Power", counted from 0 |
| Manual TX Interval[s] | 0 | the same text |
| TOCALL | 48 | the same text |
| Your Call Sign | 50 | the same text |
| APRS Symbol Table | 52 | the same text |
| APRS Map Icon | 53 | the same text |
| Digipeater Path | 54 | the same text |
| Enter Your Sending Text | 55 | the same text |
| Transmit Delay[ms] | 57 | the same text |
| Prewave Time[ms] | 61 | the same text |
| Report Slot 1 | 13 | the choice with this number in the list of "Report Slot 1", counted from 0 |
| Report Slot 2 | 17 | the choice with this number in the list of "Report Slot 2", counted from 0 |
| Report Slot 3 | 21 | the choice with this number in the list of "Report Slot 3", counted from 0 |
| Report Slot 4 | 25 | the choice with this number in the list of "Report Slot 4", counted from 0 |
| Report Slot 5 | 29 | the choice with this number in the list of "Report Slot 5", counted from 0 |
| Report Slot 6 | 33 | the choice with this number in the list of "Report Slot 6", counted from 0 |
| Report Slot 7 | 37 | the choice with this number in the list of "Report Slot 7", counted from 0 |
| Report Slot 8 | 41 | the choice with this number in the list of "Report Slot 8", counted from 0 |
| APRS TG 1 | 14 | the same text |
| APRS TG 2 | 18 | the same text |
| APRS TG 3 | 22 | the same text |
| APRS TG 4 | 26 | the same text |
| APRS TG 5 | 30 | the same text |
| APRS TG 6 | 34 | the same text |
| APRS TG 7 | 38 | the same text |
| APRS TG 8 | 42 | the same text |
| Call Type 1 | 15 | the choice with this number in the list of "Call Type 1", counted from 0 |
| Call Type 2 | 19 | the choice with this number in the list of "Call Type 2", counted from 0 |
| Call Type 3 | 23 | the choice with this number in the list of "Call Type 3", counted from 0 |
| Call Type 4 | 27 | the choice with this number in the list of "Call Type 4", counted from 0 |
| Call Type 5 | 31 | the choice with this number in the list of "Call Type 5", counted from 0 |
| Call Type 6 | 35 | the choice with this number in the list of "Call Type 6", counted from 0 |
| Call Type 7 | 39 | the choice with this number in the list of "Call Type 7", counted from 0 |
| Call Type 8 | 43 | the choice with this number in the list of "Call Type 8", counted from 0 |
| Transmission Frequency1[MHz] | 169 | the number with five decimals |
| Transmission Frequency2[MHz] | 170 | the number with five decimals |
| Transmission Frequency3[MHz] | 171 | the number with five decimals |
| Transmission Frequency4[MHz] | 172 | the number with five decimals |
| Transmission Frequency5[MHz] | 173 | the number with five decimals |
| Transmission Frequency6[MHz] | 174 | the number with five decimals |
| Transmission Frequency7[MHz] | 175 | the number with five decimals |
| Transmission Frequency8[MHz] | 176 | the number with five decimals |
| POSITION | 160 | `On` or `1`: ticked; `Off` or `0`: not ticked |
| MIC-E | 161 | `On` or `1`: ticked; `Off` or `0`: not ticked |
| OBJECT | 162 | `On` or `1`: ticked; `Off` or `0`: not ticked |
| ITEM | 163 | `On` or `1`: ticked; `Off` or `0`: not ticked |
| MESSAGE | 164 | `On` or `1`: ticked; `Off` or `0`: not ticked |
| WX REPORT | 165 | `On` or `1`: ticked; `Off` or `0`: not ticked |
| NMEA REPORT | 166 | `On` or `1`: ticked; `Off` or `0`: not ticked |
| STATUS REPORT | 167 | `On` or `1`: ticked; `Off` or `0`: not ticked |
| OTHER | 168 | `On` or `1`: ticked; `Off` or `0`: not ticked |
| Latitude | 4, 5, 6 | degrees, minutes, hundredths of a minute as degrees with five decimals, half up |
| Longitude | 8, 9, 10 | degrees, minutes, hundredths of a minute as degrees with five decimals, half up |

If a cell has a text that none of these rules covers, the picture counts; if there is none, the field isn't compared (N13). The cell itself is compared in every case.

Fields of these lists that only the window has:

- Channel: AES Digital Encryption, ARC4 Encryption Code, Analog APRS Report Freq, BT Hands Free, Compander, Custom Scrambler, Digital Encryption, Extend Encryption Type, Multiple key, Random key, SMS Forbid, Scrambler Set, TX Interrupt.
- ScanList: Digi Group Hold Times, Digi Pri Hold Times.
- AMAir: Name.

## Fields that show a line of a list

| field | list | text |
|---|---|---|
| Work Mode: MEM Zone(A) | Zone | column 1 of the export |
| Work Mode: MEM Zone(B) | Zone | column 1 of the export |
| Other: Priority Zone A | Zone | column 1 of the export |
| Other: Priority Zone B | Zone | column 1 of the export |
| Power-on: Startup Zone A | Zone | column 1 of the export |
| Power-on: Startup Zone B | Zone | column 1 of the export |
| Power-on: Startup Channel A | Channel | column 1 of the export |
| Power-on: Startup Channel B | Channel | column 1 of the export |
| Auto repeater: Roaming Zone | RoamingZone | column 1 of the export |
| Auto repeater: Auto Repeater(UHF) | AutoRepeaterOffsetFrequencys | column 1 of the export |
| Auto repeater: Auto Repeater(VHF) | AutoRepeaterOffsetFrequencys | column 1 of the export |
| AM/FM: FM Work Channel | FM | the line number |
| AM/FM: AM Work Channel | AMAir | the line number |
| Alarm Setting: Analog Emergency Channel | Channel | column 1 of the export |
| Alarm Setting: Digital Emergency Channel | Channel | column 1 of the export |
| APRS: Report Channel 1 to 8 | Channel | column 1 of the export |

## Reading a value from a picture

### By the script

The CPS draws its texts with one font, and always in the same way. `anytone-rdt-d578uv-expect-letters.json` has the picture of each letter, column by column, taken from open samples whose text the export or the record gives, and for each window the places of its fields. The script draws a text with these letters and compares it with the field, dot by dot, in all three colours. It takes the text only if every dot is equal and no other text gives the same dots. It never takes the nearest one. If a dot is different, a letter isn't in the file, or two texts would look the same, the field goes to `unread.tsv`.

- Black letters on white, grey letters on white (greyed out) and white letters on blue (chosen) are read in the same way.
- A box that is too narrow for its text shows only its beginning. Then the text has to be one that this box can show, by the exports or the list of its choices, and only one of them may begin so.
- A tick is read only if its box looks exactly like a ticked or an empty one.

### By people

You get `unread.tsv`: the name of a picture and of a field. The picture is `pictures/<name>.png`; the name of the field is `Window: Field`.

1. Open the picture as it is, then enlarge it without smoothing, four times or more. The title of the window is the part of the name in front of the colon; `Optional Setting` has tabs, there it is the tab.
2. Find the label with the name of the field. The value is in the box to the right of it. In tables the name says `line k`: the row whose first column shows k. In the list of friends k counts from the top.
3. Write one line into your table: picture, field, text, with a tab between them. Copy the first two from `unread.tsv`.
4. Write exactly what stands there, with small and capital letters, also if it looks misspelt (one list has `Transpond+Backgound`). Don't correct, don't guess, don't look at other files, don't ask the other reader.
5. An empty box is `(empty)`. A tick is `[x]`, a box without one `[ ]`. Grey text counts like black. White text on blue is only marked.
6. Look twice at: `0` (narrow) and `O` (round), `1`, `l`, `I` and `|`, `5` and `S`, `8` and `B`, `VV` and `W`, `rn` and `m`, `,` and `.`, `;` and `:`, `'` and `"`. Compare with the same letter elsewhere in the picture.
7. If you can't tell, leave the line out. The script then says that it is missing.

### Spaces

Nobody can see a space at the end of a text. Texts in the middle of a box stand a little further to one side then; the script measures that for the fields without an export that can hold any text (AM Air: Name, GPS Template Text, 5Tone Information Function Name). For a text that people read, the spaces at its ends are taken from the text that the record says the box had, if both are otherwise equal. If the record has none, the text counts as read.
