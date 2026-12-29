<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 The RadioFoundry Authors -->

# AnyTone AT-D578UV `.rdt`: where the decoder and the CPS differ in the open samples

For whoever wrote the layout and the decoder (`anytone-rdt-d578uv-deviations.md`, section 14, number 2). It is about these two files:

| SHA-256 | file |
|---|---|
| `7f90983c7062d238c499763c0f5a2916c45e503f74e874fa2af099947eca3cd1` | `anytone-rdt-d578uv-layout.json` |
| `f0fc5c562008ca49ebf4090395845ad28f312002e592950fa8704c31982b89b8` | `anytone-rdt-d578uv-decode.py` |

- Pictures are `pictures/<name>.png`, exports `exports/<sample>/<list>.CSV`, records `records/<sample>.json`, in the folder of the build. Without another word it is `main`. Columns count from 0.
- `opened-by-second` and `opened-by-control` have no pictures of their own. The pictures and records named for them are those of `main`, of the same sample before the other build opened and saved it.
- "Seen" means that a picture of the same sample shows this field on this line. "Taken over" means that no picture does; the text says from where it is taken.

## All differences

Values, and in brackets the samples that have them. Each set has 4200, 1424, 292, 781 and 781 samples.

| No. | Field | main | second | control | opened-by-second | opened-by-control |
|---|---|---|---|---|---|---|
| 1 | Channel: DMR MODE | 10625 (4200) | 3887 (1424) | 714 (292) | 2203 (781) | 2203 (781) |
| 2 | ARC4 Encryption Code: No. | 2882 (2882) | 901 (901) | 225 (225) | 295 (295) | 295 (295) |
| 3 | 5Tone Setting: Information Function Name | 16 (6) | 1 (1) | 0 | 0 | 0 |
| 4 | Alarm Setting: Analog Emergency Alarm | 15 (15) | 0 | 0 | 0 | 0 |
| 4 | Alarm Setting: Digital Emergency Alarm | 13 (13) | 0 | 0 | 0 | 0 |
| 5 | 2Tone decode: 2nd Tone Frequency[Hz] | 13 (13) | 0 | 0 | 0 | 0 |
| 6 | Channel: Custom Scrambler | 5 (5) | 0 | 0 | 0 | 0 |
| 6 | Channel: Scrambler Set | 4 (4) | 0 | 0 | 0 | 0 |
| 7 | Frequency Mode: range | 4 (4) | 4 (4) | 4 (4) | 0 | 0 |
| 8 | AM Air: Frequency[MHz], Scan, Name | 6 (2) | 0 | 0 | 0 | 0 |
| | together | 13583 | 4793 | 943 | 2498 | 2498 |

## 1. Channel: DMR MODE

**When:** the line has 0 in column 45 (`DMR MODE`) and `Off` in column 36 (`Simplex`) of `Channel.CSV`.

**The CPS shows** `Repeater` in the window of the channel. **The decoder gives** `{"choice": 0, "text": "DMO/simplex"}`.

**Where to see it:** line 1 in `needed-channel-08-0`, `needed-channel-13-0`, `needed-channel-22-0`, `single-channel-Custom_Scrambler-a-0`, `text-channel-Channel_Name-full-0`; in `second` `needed-channel-08-0`; in `second` and `control` `program-only-ok-channel-new-0`. The exports of the same samples have 0 and `Off` on that line.

**For comparison:** with 0 and `On` the window shows `DMO/simplex`, for example line 2 in `sweep-needed-4-018-0`; there the decoder gives the same. So the CPS has two texts for the 0 in column 45.

| | main | second | control | opened-by-second | opened-by-control |
|---|---|---|---|---|---|
| ordinary channels, values (samples) | 2232 (1117) | 1039 (520) | 130 (65) | 647 (324) | 647 (324) |
| of these seen | 65 | 49 | 1 | 8 | 8 |
| lines 4001 and 4002, Channel VFO A and B, values (samples) | 8393 (4200) | 2848 (1424) | 584 (292) | 1556 (781) | 1556 (781) |
| of these seen | 0 | 0 | 0 | 0 | 0 |

**Taken over:**

- Ordinary channels that aren't seen: from the channels that are, with the same 0 and `Off` in their export. In `main` the window shows `Repeater` for all 65 of them, and `DMO/simplex` for all 460 seen channels with 0 and `On`.
- **Channel VFO A and B: from the ordinary channels too. No picture of any open sample shows the window of line 4001 or 4002.** That is most of the values.

## 2. ARC4 Encryption Code: No.

**When:** line 1 has an Encryption ID, and no number was ever chosen for it.

**The CPS shows** `Off` in the box No. **The decoder gives** `"0"`.

**Where to see it:** `baseline-filled-6`, `single-arc4-Encryption_ID-a-0`, `number-arc4-Encryption_ID-short-0`; in `second` `single-arc4-Encryption_ID-a-0`. In the records of these samples the step for line 1 has only Encryption ID under `entered`.

**Seen** in 2 samples of `main`, 1 of `second`, and in the filled baseline, which is one sample of `opened-by-second` and one of `opened-by-control`.

**Taken over** in all others (2880, 900, 225, 294 and 294 samples), from `baseline-filled-6`. They start from the filled baseline, and their steps choose no number on line 1. ARC4 is exported without a line, so no export shows it.

## 3. 5Tone Setting: Information Function Name

**When:** Information Function Option of the record is `Msg Group`, and the box Information ID isn't empty.

**The CPS shows** an empty box Function Name. **The decoder gives** a text: the same one that the box Information ID shows in that picture.

**Where to see it:** all 17 values are seen. The first number is that of the information record.

| sample | information record: picture |
|---|---|
| `single-5tone-Information_Function_Option-b`, in `main` and `second` | 1: `single-5tone-Information_Function_Option-b-0` |
| `sweep-needed-1-007` | 1: `sweep-needed-1-007-8` |
| `wanted-16-every-second` | 11: `wanted-16-every-second-12` |
| `wanted-16-half` | 5: `wanted-16-half-6`, 11: `wanted-16-half-12`, 14: `wanted-16-half-15` |
| `wanted-16-less` | 2: `wanted-16-less-3`, 5: `wanted-16-less-6`, 8: `wanted-16-less-9`, 11: `wanted-16-less-12`, 14: `wanted-16-less-15` |
| `wanted-16-one` | 2: `wanted-16-one-3`, 5: `wanted-16-one-6`, 8: `wanted-16-one-9`, 11: `wanted-16-one-12`, 14: `wanted-16-one-15` |

**For comparison:** in the first two samples no function name was typed at all, only an Information ID. In `wanted-16-every-second`, record 5 (`wanted-16-every-second-6`), the option is `Msg Group` and both boxes are empty; there the decoder gives an empty text too.

**The records say something else:** in the `wanted-16-*` samples `texts` has a text for Information Function Name in these places. It is the text of the box Information ID, not of this one, which is empty in the pictures. The plan names the window that is read again as the judge.

## 4. Alarm Setting: Analog Emergency Alarm, Digital Emergency Alarm

**When:** the second choice of the list is set, choice 1 counted from 0. It is the same in both lists.

**The CPS shows** `Transpond+Backgound`, without the second r. **The decoder gives** `{"choice": 1, "text": "Transpond+Background"}`. The survey writes it as the decoder does.

**Where to see it:** all 28 values are seen.

- Analog: `sweep-windows-003-16`, and in the same way the picture number 16 of `sweep-windows-007`, `-011`, `-015`, `-019`, `-023`, `-027`, `-031`, `-035`, `-039`, `-043`, `-047`, `-051`; also `wanted-08-alias-83` and `wanted-08-b-82`.
- Digital: `sweep-windows-002-16`, and in the same way the picture number 16 of `sweep-windows-006`, `-010`, `-014`, `-018`, `-022`, `-026`, `-030`, `-034`, `-038`, `-042`, `-046`, `-050`.

## 5. 2Tone decode: 2nd Tone Frequency[Hz]

**When:** a line of the table has a first tone and no second one.

**The CPS shows** an empty cell. **The decoder gives** `"0.0"`.

**Where to see it:** all 13 values are seen.

- `wanted-13-b-2tone-decode-0`, line 5. Line 2 of the same picture has a second tone.
- `cell-2tone-decode-answer-1-table-0`, `-answer-2-table-0`, `-answer-9-table-0`, and the same three of `cell-2tone-decode-first-`, `cell-2tone-decode-name-` and `cell-2tone-decode-response-`. The number after the word is the line of the table.

## 6. Channel: Scrambler Set, Custom Scrambler

**When:** the choice is a whole number of kHz.

**The CPS shows** it without decimals. **The decoder gives** it with one. Choices that aren't whole numbers are the same in both.

**Where to see it:** all 9 values are seen.

| field | the CPS shows | the decoder gives | line, pictures |
|---|---|---|---|
| Custom Scrambler | `2k` | `{"choice": 7, "text": "2.0k"}` | line 2: `sweep-needed-4-008-0`; line 3: `wanted-08-a-37`, `wanted-08-d-37` |
| Custom Scrambler | `3k` | `{"choice": 17, "text": "3.0k"}` | line 2: `sweep-needed-4-018-0` |
| Custom Scrambler | `4k` | `{"choice": 27, "text": "4.0k"}` | line 2: `sweep-needed-4-028-0` |
| Scrambler Set | `3k` | `{"choice": 4, "text": "3.0k"}` | line 2: `sweep-windows-002-1`, `sweep-windows-015-1`, `sweep-windows-028-1`, `sweep-windows-041-1` |

## 7. Range of the frequency mode

**When:** the frequency mode is number 4 or 5.

**The CPS shows** the range in the title of its main window. There is a line break in it (CR LF), where other modes have a space. **The decoder gives** `null` for `range` in `file`, `frequency_mode`. It gives the number and the name of the mode.

**Where to see it:** in `title` of the records, which are the same in `main`, `second` and `control`. There are no pictures of the title. All 12 values are read there.

| mode | records | the CPS shows |
|---|---|---|
| 4 | `program-band-05-model-1`, `program-band-05-model-2` | `UHF{434 - 438 MHz}`, line break, `VHF{144 - 146 MHz}` |
| 5 | `program-band-06-model-1`, `program-band-06-model-2` | `UHF{434 - 447 MHz}`, line break, `VHF{144 - 146 MHz}` |

## 8. AM Air: line 1 after it was deleted

**When:** line 1 was deleted. The CPS still exports a line 1 then; in the output it has `in_file` `false`. Samples `edit-am-delete-1` and `edit-am-delete-1-2`.

**The CPS exports** `108.0000` and `1` for Frequency and Scan (`AMAir.CSV`, line 1, columns 1 and 2). In the words of the window that is `108.00000` and `Add`.

**The decoder gives** in `fields` of this line:

| field | the decoder gives | in the words of the window |
|---|---|---|
| AM Air: Frequency[MHz] | `"108.0000"` | `108.00000` |
| AM Air: Scan | `"1"` | `Add` |
| AM Air: Name | the field is missing | not known |

On the other lines of the same two files the decoder gives the words of the window, and has the field Name.

**Taken over:** the words of the window for Frequency and Scan, from other AM Air lines. **No picture shows line 1 after it was deleted.** The other lines are in `single-am-Frequency_MHz-a-0` and `-b-0` (five decimals in the window, four in the export) and `single-am-Scan-a-0` and `-b-0` (export `0`: `Del`), and `single-am-Frequency_MHz-a-0` also shows `Add` with the export `1`. What the window shows for Name on this line isn't known; the difference is only that the field is missing.

## Where the text about the output doesn't agree with the samples or the plan

The text is `anytone-rdt-d578uv-output.md`.

1. **Channel: DMR MODE.** The table of fields says: compared with `export[45]`, in other words. The samples show two texts for the 0 of that column, and column 36 tells which (number 1 above).
2. **APRS: TOCALL, Your Call Sign, Digipeater Path.** The table names the column "Enter Your Sending Text" for all three. In `APRS.CSV` each has a column of its own: `TOCALL` is column 48, `Your Call Sign` 50, `Digipeater Path` 54. "Enter Your Sending Text" is column 55 and belongs to the field of that name. The samples `single-aprs-*` for the three fields show it. The decoder itself gives the values of the right columns.
3. **Range of the frequency mode.** The text says `null` "if no sample shows it". For the modes 4 and 5 samples show it (number 7 above).
4. **AM Air: Frequency[MHz] and Scan.** The table says that `fields` has other words than the export. On line 1 after it was deleted, `fields` has the words of the export (number 8 above). The text also says that `fields` is "what the window shows for the line".
5. **"Where the words differ, that is said."** For these fields the words of `fields` and of the export differ, and the table doesn't say so. The words that the decoder gives are those of the window.
   - APRS, a word or a number with a sign or unit of its own, where the export has the place in the list: APRS Auto TX Interval[s], APRS TX Tone, CTCSS, DCS, Call Type 1 to 8, East or West Hemisphere, Fixed Location Beacon, North or South, Repeater Activation Delay[ms], Report Slot 1 to 8, Send Sub Tone, Support For Roaming, TOCALL SSID, Transmit Power, Your SSID. In `single-aprs-TOCALL_SSID-a`, for example, the window has `-6` and the export `6`.
   - APRS, Transmission Frequency1[MHz] to 8: five decimals in `fields`, not in the export.
   - APRS, Latitude and Longitude, and GPS Roaming, tab ddd.ddddd, Latitude Degree and Longtitude Degree: one number in `fields`, three columns in the export, which the table does name.
   - GPS Roaming, Latitude Minute and Longtitude Minute: one number in `fields`, two columns in the export, which the table does name.
   - GPS Roaming, both tabs: North or South, East or West; first tab also OnOff. The export has `0` or `1`.
6. **Long keys in grey.** The text says that a choice is given as the file has it, also if its box is grey. The plan says under "Known exceptions" that a long key which is greyed out "then is 'Off'". The samples agree with the text, and section 13 of the departures has decided it that way. Nothing is open here.
