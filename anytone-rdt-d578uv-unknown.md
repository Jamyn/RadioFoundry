<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 The RadioFoundry Authors -->

# AnyTone AT-D578UV: what stays "unknown"

The written format names 576 conditions, in 442 different wordings, under which the value of a field is "unknown". Here they are put together to 48 cases, in words of the CPS.

**How to read the tables**

- **Reach**: whether a sample that is made as the third set was (44 samples in the main build: 24 random, 12 edited, 8 with a long Digital Contact List) can get into the case, and by which steps. "Likely" means that a set of that size has had it or that its steps lead there in most sets, "now and then" that it takes a coincidence, "no" that no step of these samples leads there.
- **Seen**: number of samples of the main build in which the decoder said "unknown" for this case, in the first set (36 samples) / the second (36) / the third (44) / the rehearsal (6). Other open samples are named.
- **Shown by**: what outside the file could show the value.
- **Asked**: the number in `anytone-rdt-d578uv-samples-asked-4.md`. "-": nothing is asked for, with the reason.

What an edit does to the names in other records decides much of this. It was counted in all open samples that import lists and edit them afterwards:

- Deleting or cutting a radio ID, a scan list or a receive group that a channel names: if another record comes onto that line, the channel has that one (157 channels). If the line stays empty, the channel gets the first radio ID that is left (103 of 104), or `None` for the other two (all 184). So no channel names a line that isn't there.
- Deleting the contact of a hot key: the key gets `Off`.
- Deleting the contact of a friend: the friend is gone from the list of friends (`third-long-01`, `-03`, `-04`).
- Roaming Channel is edited in 29 of these samples, and no roaming zone has a member without a name afterwards.
- Deleting or moving the A Channel of a zone: another member takes its place, or the zone goes along with it (172 zones). Only a line that is emptied by "Move Down" of an empty line leaves the zone without an A Channel.
- A contact that an inserted record pushes to another line: channels and hot keys don't go with it. In the third set 23 channels had such a contact. 18 have an empty cell afterwards, because nothing stands on the old line. 5 have the contact that stands there now (`third-edited-09`, `-12`). In the rehearsal all 4 are empty.

## 1. Always, in every file

| | field and situation | reach | seen | shown by | asked |
|---|---|---|---|---|---|
| 1 | All 58 fields of the window Channel for lines 4001 and 4002 (Channel VFO A and B) | in every sample | 36 / 36 / 44 / 6 | the window of these two lines, opened again and photographed at once. The export has the cells, and they are compared | A1 |
| 2 | Optional Setting, Other: Language | in every sample | all | the window. But the list has one choice, `English`, and every picture shows it | - : there is no second value |
| 3 | Channel, column 28 of the export (AES Digital Encryption); ScanList, column 5 (Scan Mode); APRS, column 63, which has no name | in every sample | all | the export: `Normal Encryption` in all 75,000 lines, `Off` in all 10,600, `0` in all | - : no window has them, and no open sample has another value |

## 2. A box or cell names a line of another list, and nothing is there

| | field and situation | reach | seen | shown by | asked |
|---|---|---|---|---|---|
| 4 | Hot Key: Call Object, with columns 4, 5 and 7 of the export: no contact stands on the line that the key names | likely: a contact is chosen for a key, and then a record is inserted in Contact/Talk Groups in front of it. Five of the twelve edited samples | 0 / 0 / 5 / 0 (there it is a wrong value, not an accepted "unknown") | table Hot Key opened again, and the export. Both show an empty cell each time (`check-differences-5.md`, cases 1 and 2) | A2 |
| 5 | HotKey_HotKey, column 6 (Call Object TG/DMR ID) of key k, if Channel has no line k | in every sample with gaps in Channel | 36 / 36 / 44 / 6 | nothing: the CPS exported the same file in different ways there | - |
| 6 | Zone: A Channel, with columns 5, 6 and 7: no channel stands on that line | now and then: an inserted line in Channel, and "Move Down" on the empty line in front of the A Channel. One of the twelve edited samples | 0 / 0 / 1 / 0 (a wrong value) | the export: empty. The window of the zone: no picture yet | A3 |
| 7 | Zone: B Channel, a zone without members | no: every zone gets members | 0 / 0 / 0 / 0 | the window of the zone | A3 |
| 8 | Zone: B Channel, no channel on that line, and it isn't in front of all members, or the first member hasn't the lowest number | now and then: B Channel is chosen by hand in a zone, then the channel is moved as in 6. The import takes no B Channel | 0 / 0 / 0 / 0 | the window of the zone | A3 |
| 9 | Scan List: Priority Channel 1, the window (its cells are empty then, and known) | now and then: chosen by hand in up to seven scan lists of the twelve edited samples, then the channel deleted | 0 / 0 / 0 / 0; `edit-channel-delete-1` and `-1-2` | the window of the scan list | A4 |
| 10 | Scan List: Priority Channel 2, window and cells | as 9 | 0 / 0 / 0 / 0 | the window and the export | A4 |
| 11 | Channel: Receive Group List, window and cell | no: a deleted or cut group leaves `None` | 0 / 0 / 0 / 0 | the window and the export | - : no step is known that leads there |
| 12 | Channel: Radio ID and Scan List, window and cell, while the list has others | no, for the same reason | 0 / 0 / 0 / 0 | the window and the export | - : as 11 |
| 13 | Channel: DTMF ID, 2Tone ID, 5Tone ID: the number isn't in the list, and the list has others | no: the import names only codes that it brings, and nothing deletes one | 0 / 0 / 0 / 0 | the window; the export has the number | A5 |
| 14 | Channel: 2TONE Decode: another number than 0, and nothing on that line of the table Decode | no: the number is 0 in all channels of the three sets | 0 / 0 / 0 / 0 | the window; the export has the number, the first picture of the table its lines | A5 |
| 15 | Channel: R5toneBot, R5ToneEot: 5Tone Encode is empty, and the number isn't 0 | no: every sample has 5Tone codes | 0 / 0 / 0 / 0 | the window; the export has the number | A5 |
| 16 | Channel: AES Digital Encryption, ARC4 Encryption Code: the line of the table has no number | no: no step takes a number away again | 0 / 0 / 0 / 0 | the window; the export has the line | A5 |
| 17 | Alarm Setting: Digital Emergency Channel: the channel isn't there, or is analog now | now and then: chosen by hand in one or two of the twelve edited samples, then Channel is edited. Deleting the channel makes the CPS choose another one, moving it doesn't | 0 / 0 / 0 / 0; `edit-channel-down-1` | the window; no export | A6 |
| 18 | The same, and there is no digital channel at all | no: every sample has some | 0 / 0 / 0 / 0; 14 of `wanted3-02-*` | the window | A6 |
| 19 | Alarm Setting: Analog Emergency Channel: the channel isn't there, or is digital now | as 17 | 0 / 0 / 0 / 0 | the window; no export | A6 |
| 20 | Alarm Setting: Analog Emergency ID: the code isn't there, or 5Tone Encode is empty | no: no code is deleted, and every sample has 5Tone codes | 0 / 0 / 0 / 0 | the window; no export | A6 |
| 21 | AM/FM: FM Work Channel: this line of FM isn't there, or the list is empty | likely: the list is imported with gaps, nothing is on line 1, and nobody touches the box. Four samples of the third set | 0 / 0 / 4 / 1; `records-FM-*` (7) | the tab AM/FM, if it is the first tab that is looked at after the file was opened, and no other was confirmed before | A7 |
| 22 | AM/FM: AM Work Channel, the same with AM Air | now and then: the import closes the gaps, so only an edit empties line 1. Four of the twelve edited samples edit AM Air | 0 / 0 / 0 / 0 | as 21 | A7 |
| 23 | Auto repeater: Auto Repeater(UHF) and (VHF): the frequency isn't there, or the list is empty | no: the list can't be edited, and the frequency is chosen after the import | 0 / 0 / 0 / 0 | the window; no export | A7 |
| 24 | Auto repeater: Roaming Zone, if there is none | no: every sample has some | 0 / 0 / 0 / 0; 23 `records-RoamingChannel-*` | the window; no export | A7 |
| 25 | Work Mode: MEM Zone(B): the zone isn't there, and others stand in front of it | hardly: chosen by hand in one or two of the twelve edited samples, then the zone cut. Deleting it makes the CPS choose the first one, and cutting may do the same | 0 / 0 / 0 / 0 | the window; no export | A7 |
| 26 | Power-on: Startup Channel A and B, if there is no zone | no: every sample has zones | 0 / 0 / 0 / 0 | the window | A7 |
| 27 | Hot Key: Content: the message or the line of State Information isn't there | now and then: chosen in the table, then Prefabricated SMS edited (six of the twelve). State Information isn't edited | 0 / 0 / 0 / 0 | the table; the export has the number | A8 |
| 28 | Friend List: TG/DMR ID of a friend whose contact isn't there | no: with the contact the friend goes out of the list too | 0 / 0 / 0 / 0 | the list of friends | A8 |
| 29 | Roaming Zone, column with the members: a roaming channel isn't there | no: a roaming channel that is deleted or cut leaves the zones too | 0 / 0 / 0 / 0 | the export and the window | A9 |

## 3. Settings that no picture shows together

| | field and situation | reach | seen | shown by | asked |
|---|---|---|---|---|---|
| 30 | Channel: DMR MODE, Color Code and Talk Around(Simplex), with DMR MODE 1 and Simplex `On`, or 2 or 3 and Simplex `Off` | no: the import turns each of these 5,400 lines into another combination | 0 / 0 / 0 / 0 | the window; the export has both cells | A10, by hand |
| 31 | Channel: Color Code 0, 2, 4, 5, 7, 8, 10, 12, 13 or 15, with DMR MODE 0 and Simplex `Off` | hardly: the import doesn't bring this pair either. It comes up if a channel is **entered by hand** on an empty line and `Repeater` is chosen as DMR MODE there: 20 of the 21 channels of the first two sets that have it. In the third set `Repeater` was chosen ten times, always in imported channels, and gave DMR MODE 1 | 0 / 1 / 0 / 0 (`fresh-edited-04`, line 3) | the window; the export has all three | A10 |
| 32 | Channel: Talk Around(Simplex), with DMR MODE 0 and Simplex `Off`: type `D+A TX D`; type `D-Digital` with Reverse; ticked with Reverse | as 31 | 0 / 0 / 0 / 0 | the window; the export has all of them | A10 |
| 33 | Contact/Talk Groups: Call Alert `Online Alert` of an `All Call` | likely: `All Call` is chosen by hand in a contact that had `Online Alert`. Two samples of the third set | 0 / 1 / 2 / 0 (`fresh-random-03` line 2, `third-random-22` line 24, `third-random-24` line 20) | the window; the export has both | A11 |
| 34 | The same with `Ring`, `Group Call` or `All Call` | no: the import brings `Ring` with `Private Call` only, and all 7,486 exported lines with `Ring` in the open samples are `Private Call` | 0 / 0 / 0 / 0 | the window; the export has both | A11 |
| 35 | Digital Contact List 1: Call Alert `Ring` or `Online Reminder` of a `Group Call` or `All Call` | likely, in the long lists. Three samples of the third set | 0 / 0 / 3 / 0; 3 of `added-long`, 1 `wanted-17-import` | the window; the export has both | A11 |
| 36 | Digital Contact List 1: Call Type and TG/DMR ID of an `All Call` behind a missing line | likely: long lists have gaps after an edit. Three samples of the third set | 1 / 0 / 3 / 1 (`edited-02` line 3; `third-long-01`, `-03`) and `long-070013-edited`, `wanted3-01-c` | the window; the export has both and the missing line | A12 |
| 37 | Hot Key: Digi Call Type `Person Call` or `All Call` with Call Object `Off` | now and then: a contact and this type are chosen, then the contact is deleted | 0 / 0 / 0 / 0 | the table; the export has both | A2 |
| 38 | 5Tone: Information Function Name, if a name was typed and Information Function Option is `Squelch Off` now | now and then: the option is chosen after the name | 0 / 0 / 0 / 0 | the window for this number; the record has the name | A13 |

## 4. Numbers

| | field and situation | reach | seen | shown by | asked |
|---|---|---|---|---|---|
| 39 | GPS Roaming: Radius in feet, for 88 numbers of metres from 12500 on | now and then: 88 of 30000 numbers. One sample in each of two sets | 1 / 0 / 1 / 0 (`random-15` line 8, `third-random-11` line 26) | the window, with Distance Unit `Inch System`; the export has the metres | A14 |
| 40 | APRS: Aprs Alt Data in metres, for 189 numbers of feet | no: no sample of the sets types feet and changes the unit afterwards. Only `pair-36-ba` and `wanted-09-feet-then-meter` do, with other numbers | 0 / 0 / 0 / 0 | the window; the record has the feet | A14 |
| 41 | VFO Scan: the four frequencies, if they need more than seven figures and don't fit the steps the CPS takes | now and then. 58 frequencies of the first set and 52 of the second have eight figures and are read; none of the third has | 0 / 0 / 0 / 0 | the tab; no export | A14 |
| 42 | AM Air: Frequency with five decimals; the export has four | no: at most three decimals are typed | 0 / 0 / 0 / 0 | the window shows five | A14 |
| 43 | Channel: Decode Tone, Encode Tone, a tone of more than three figures | no: the import and the window take only the tones of their list | 0 / 0 / 0 / 0 | the window and the export | - : the CPS has no such tone in its list |
| 44 | APRS, column 44 (APRS TG) and column 56 (Transmission Frequency), a much larger number than those seen | no: each has the same value in all samples of the sets, `1` and `145`. Another one was only seen after an import, `12345` and `144.8` (`wanted-19-b`, `-d`) | 0 / 0 / 0 / 0 | the export after an import | A14 |

## 5. Records and texts of another kind

| | field and situation | reach | seen | shown by | asked |
|---|---|---|---|---|---|
| 45 | AM Air, line 1 after it was deleted: Frequency, Scan, Name. The export still has a line 1 with `108.0000` | now and then: AM Air is edited in four of the twelve, on any line | 0 / 1 / 0 / 0 (`fresh-edited-10`); `edit-am-delete-1`, `-1-2` | the window of line 1 | A7 |
| 46 | AES Encryption Code: Encryption Key, if the window was confirmed without a key | hardly: the samples of the sets type a key | 0 / 0 / 0 / 0; 4 of `main` (`number-aes-*`, `single-aes-*`) | nothing: the box of the key is always empty | - : no window and no export shows a key |
| 47 | A text with a control character: Call Sign1 to 32 and the like in APRS (33 places), APRS Symbol Table, APRS Map Icon, a number of ARC4 and the key of AES | no: no window takes one | 0 / 0 / 0 / 0 | the window and the export, if an import takes one | A15 |
| 48 | A choice, a tick or a cell with another code than those that are listed (379 fields) | no: the 270 fields with a list in the survey were compared one by one, and the format has every choice. The others are ticks, and cells of the exports; all exports of the open samples are read without this case | 0 / 0 / 0 / 0 | the window and the export, if there were such a value | - : the CPS offers no other one |

## What this means for a set of that size

- Reached in the third set as an accepted "unknown": 1, 2, 3, 5 in every sample; 21, 33, 35, 36 and 39 in one to four samples each. As wrong values: 4 and 6.
- To be expected again in a set made by the same steps: 1 to 6, 21, 33, 35, 36, 39, and perhaps one or two of 8, 9, 10, 17, 19, 22, 27, 37, 38, 41, 45.
- No sample can settle 2, 3, 5 and 46. For 11, 12, 43 and 48 no step is known that leads there.
- For everything else samples can show what the CPS does. Whether a rule follows from them is only known when they are there.
