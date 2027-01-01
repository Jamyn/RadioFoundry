<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 The RadioFoundry Authors -->

# AnyTone AT-D578UV `.rdt`: the third set with the corrected format

For the author of the format. It says what became of every wrong value of the check of the third set, with the candidate of 2026-12-31. The cases have the numbers of `anytone-rdt-d578uv-check-differences-5.md`. The result of that check stays "not passed".

The samples `asked4-*` and the second set are in sections of their own at the end.

## In short

| build | wrong before | right now | still not right | of them |
|---|---|---|---|---|
| main | 215 | 211 | 4 | APRS Map Icon in 2 samples; Zone: A Channel in 2 zones |
| second | 207 | 205 | 2 | APRS Map Icon in 2 samples |
| control | 207 | 205 | 2 | the same |

- Of the 211 and 205, none is "unknown" now: every one has the value that the window or the export shows.
- **No value that was right before is wrong now.**
- "Unknown" is new for the box Auto repeater: Roaming Zone in six samples. There the decoder gave a value before, and nothing that the CPS gave back could confirm it.
- In the windows of lines 4001 and 4002 (Channel VFO A and B) the decoder gives values now, where it said "unknown" for everything before. It still says "unknown" for 104 values in main and 20 in each other build.

## What became of each case

| | case | main / second / control | now |
|---|---|---|---|
| 1 | Hot Key: Call Object, and column 4 of its export: nothing stands on the old line of the contact | 104 / 104 / 104 | right: empty |
| 2 | columns 5 and 7 of the export of the hot keys | 100 / 100 / 100 | right: an empty cell and `-1` |
| 3 | Hot Key: Digi Call Type, `Group Call`, in `third-edited-04`, key 18 | 1 / 1 / 1 | right: `Off` in the window, `Group Call` in the export |
| 4 | Zone: A Channel, columns 5, 6 and 7 of the export, in `third-edited-09`, zones 4 and 21 | 6 / - / - | right: empty |
| 4 | the same, the box in the window | 2 / - / - | "unknown", see below |
| 5 | APRS: APRS Map Icon, `_` | 2 / 2 / 2 | not changed: `_`, and the window shows an empty box |

### Case 4, the box A Channel

`-check-differences-5.md` expected an empty box, like the cell of the export. **That was wrong.** No picture had shown such a box then. Four samples show it now, and the box isn't empty:

| sample | zone | export, A Channel | export, members | window, A Channel |
|---|---|---|---|---|
| `asked4-a3-b-1` | 1 | empty | an empty one in front, then the others | the first member that has a name |
| `asked4-a3-b-2` | 1 | empty | the same | the same |
| `asked4-a3-d` | 3 | empty | the same | the same |
| `asked4-a9-c` | 14 | empty | the only member is missing | empty |

In the first three the missing member is the first one. In `third-edited-09` the A Channel was the third of 12 members in zone 4 and the eighth of 19 in zone 21, and nobody opened these windows. So what the two boxes show isn't known from any sample: the first member, or the one behind the missing one, for example. Here neither the decoder nor the check is right or wrong.

### Case 5, APRS Map Icon

Both samples, in all three builds, are as before: `_` was typed, `_` is in the export and can be copied out of the window, the box is white, and the decoder has `_`. `asked4-a15-a` and `-b` show the same once more, for APRS Symbol Table too. By the third plan the first picture is what counts for the window, so these values stay wrong by that plan.

## "Unknown" that is new

### Auto repeater: Roaming Zone

`third-edited-08` and `third-long-01`, `-03`, `-04`, `-06`, `-08` (in second and control only the four of these that were made there). The decoder says that the box names line 1 of Roaming Zone, which isn't there, and that no picture shows what the box has then.

- Nobody set this box in these samples, and no tab of Optional Setting was confirmed.
- In a new codeplug the box has the roaming zone of line 1. In these samples Roaming Zone was imported without a line 1.
- So in the five `third-long-*` the record and the export show that the box names a line that isn't there, in front of all others.
- In `third-edited-08` the window Auto Repeater Offset Frequency was confirmed after the import. Nobody knows whether that window writes this box too. So there nothing outside the file shows it.
- What the box shows then isn't in any picture, also not in `asked4-*`. In `asked4-a7-p` all roaming zones are gone.

### AM/FM: FM Work Channel

It isn't new, but it isn't settled either. In `third-long-02`, `-06`, `-07` and `-08` (main) the decoder says that the box names line 1 of FM, which isn't there. FM was imported without a line 1, nobody touched the box, and the tab wasn't opened. In 7 other samples of this set the CPS chose another line itself. So nothing outside the file shows which line the box names here.

### Lines 4001 and 4002

The decoder gives the values that were seen in the windows of a new codeplug, and "unknown" for any other. In 103 of the 104 places of main the export has such another value:

| what the export has | line | samples in main |
|---|---|---|
| Receive and Transmit Frequency `435.00000` instead of `440.00000` | 4001 | `third-random-05`, `-12`, `-18`, `-23` |
| Send Talker Alias `On` | 4001 and 4002 | `third-random-05`, `-10`, `-15`, `-20` |
| 5Tone Encode has a line 1, and R5toneBot and R5ToneEot name it | 4001 and 4002 | `third-edited-01`, `-12`, `third-long-05`, `-07`, `third-random-01`, `-06`, `-13`, `-17`, `-20` |
| nearly every field: the last pasted line came onto line 4001 | 4001 | `third-edited-03` (29 fields), `third-edited-05` (23 fields) |

The one place that is different is Band Width in `third-edited-03`: the export has `12.5K` there, as in a new codeplug, but the channel type is `A-Analog`.

In the last two samples a channel was copied and pasted on the last line of the list. Channel VFO A keeps its name and has everything else of the copied channel.

**Correction.** An earlier version of this text said that these windows weren't opened in the third set. That was wrong: five were in main (`third-edited-04`, `-06` and `third-random-09` line 4001, `third-long-03` and `third-random-24` line 4002), and the first, second and fourth of these samples in each of the other builds. The decoder has every value of these pictures right.

Of the 58 fields, 45 have a cell in the export. Those five pictures and the eight of `asked4-a1-*` show that 44 of them behave as in every other channel, each with two different values at least. With that the values of the windows that stayed closed could be compared too:

| build | values of closed windows | the same as the decoder's | with nothing to compare them with |
|---|---|---|---|
| main | 3,550 | all | 81 |
| second | 1,344 | all | 31 |
| control | 1,344 | all | 31 |

What is left of these lines is Reverse alone. (Main has one more value with nothing to compare it with, in another list: the member of group 2 in `third-edited-05`, which is gone. It was so at the check too.) None of the 13 pictures has a tick there, so nothing shows that this box follows its cell in these two lines. The 13 fields without a cell can't be compared in a window that stayed closed.

**`-output.md` and the layout don't say the same here.** `-output.md`, "Fields that may be unknown", still says that every field of these windows is unknown, always. The layout says "in line 4001, unless it is ...", and the decoder does what the layout says.

# The open samples `asked4-*`

109 samples, main build. Their table has the first picture of every window that was opened, read like those of the third set but once only. 138 values differ from the decoder's in 38 samples: 32 are another value, 2 another number of members, 1 file is refused, and 103 are "unknown" although the CPS gave a value back and nothing shows a condition under which that is allowed. Besides, 210 values have nothing to be compared with: 208 are Reverse in the windows of lines 4001 and 4002, in the 104 samples that didn't open them, and 2 are the members of two receive groups in a9-a whose only contact is gone.

The letters after `asked4-` are left out below. "Picture" is the first picture of the window, "export" the cell of the list.

## Another value

| | field | samples (places) | picture | export | decoder |
|---|---|---|---|---|---|
| 1 | Hot Key: Digi Call Type | a2-a, b-2, d (1 each), a2-c, a2-i (2 each) | the type of the contact that is on the line **now** | the type that was chosen | the type that was chosen |
| 2 | Zone: B Channel, in a zone whose window nobody confirmed | a3-b-1 (2), c-1 (1), c-2 (2), d (1), g (2), a9-c (3), a9-d (2) | the first member | the channel on line 1, which isn't a member | as the export |
| 3 | the same, and the only member is missing | a9-c, zone 14 | an empty box | the channel on line 1 | as the export |
| 4 | Contact/Talk Groups: TG/DMR ID of an `All Call` that was imported | a11-b (4) | `16777215`, in grey | the number that was imported | as the export |
| 5 | Digital Contact List 1: TG/DMR ID of the same | a11-d, a12-b, a12-d (1 each) | `16777215` | the number that was imported | as the export. In the other 7 places of this kind (3 in a11-d, one each in a12-a, c, d, e) it is right |
| 6 | APRS Map Icon and APRS Symbol Table, `_` | a15-a, a15-b (2 each) | an empty box | `_` | `_`: what was entered. The box can't show it, see case 5 above |

**The number of members, 2 values.** Zone 14 of a9-c and scan list 12 of a9-e had one member, which isn't on its line any more. The decoder says one member, and the check says none, because the cell is empty. **Here the check is wrong.** The CPS keeps no zone and no scan list without a member (a3-g, a3-h, a9-e, a9-f), so an empty cell means a missing one. The check hasn't been changed for it: it is the same as the proposal `missing-member`, and nobody has decided on that.

**One file is refused.** a15-e-1 has a tab inside Your Call Sign. The CPS imports it, shows a gap, copies and exports a tab. The decoder gives nothing at all for the whole file. In a15-e-2 the tab is APRS Map Icon: there only that value is "unknown".

## "Unknown", although the CPS shows a value

| | field | samples (places) | what the CPS gives | 
|---|---|---|---|
| 7 | Hot Key: Digi Call Type, and nobody is on the line of Call Object, or Call Object is `Off` | a2-b-1, b-2 (4 each), e, f, g-1 (2 each), g-2 (3) | window `Off`; export the type that was chosen |
| 8 | Hot Key, columns 5 and 7, and the contact is missing in front of all others | a2-i (11 keys) | an empty cell and `-1` |
| 9 | Zone: A Channel, the channel isn't on its line any more | a3-b-1, b-2, d, a9-c (1 each) | window: the first member that is there, and an empty box if there is none; export: empty |
| 10 | Zone, columns 8 to 10 (B Channel) in the same case | a3-c-1, c-2 (3 zones each) | empty cells |
| 11 | Scan List: Priority Channel 1 in the same case, and columns 7 to 9 | a4-c, list 1 | window `Off`; empty cells |
| 12 | AES Digital Encryption, ARC4 Encryption Code: the number on the line that they name is `Off` | a5-g, a5-h | window `Off`; the column Digital Encryption has the line, 3 |
| 13 | Analog Emergency ID with the type 5Tone and no code | a6-i | an empty box |
| | the same with DTMF, and the chosen line is gone | a6-k | `1`, the first line |
| 14 | AM Air, line 1, cut and pasted at the end | a7-g | window: `108.00000`, `Add`, and the name that belongs to line 2; the export has the line too |
| 15 | APRS, columns 44 and 56 (TG and Transmission Frequency without a box in the window) | a14-l, a14-m | `70000` and `700.5`; `16777215` and `1299.975`, as imported |
| 16 | APRS Map Icon is a tab | a15-e-2 | an empty box; the export has a tab |
| 17 | 13 fields in the windows of Channel VFO A and B | a1-b, c, d | see below |

Cases 9 to 11: the channel was moved by one line there, so its name is still in the list. An empty cell alone doesn't show then that the line which is named is missing, and "unknown" isn't accepted.

Cases 7 to 11, 13 and 14 say in `-output.md` that no picture or no sample has them. **That was true before `asked4-*`, and isn't any more.**

**Case 17.** The four samples a1 show in both windows just what was entered. The decoder gives the values of a new codeplug and "unknown" for any other. For fields with a cell the export shows that the value is another one, and "unknown" is accepted. For those that no list exports it isn't:

| field | line 4001 | line 4002 |
|---|---|---|
| BT Hands Free, Multiple key, Random key, SMS Forbid | a1-b | a1-c |
| Analog APRS Report Freq, Compander, Scrambler Set | a1-c | a1-b |
| Talk Around(Simplex), the picture has no tick | a1-c | a1-b |
| Band Width `12.5K`, Squelch Mode `Carrier`, Optional Signal `Off`, in an analog channel | a1-d | a1-d |
| Busy Lock/TX Permit `Always`, in an analog channel | - | a1-d |

The pictures of a1-b, -c and -d have every one of them.

## "Unknown" that can be told now

Where a condition of the format is met and something outside the file shows that it is, "unknown" isn't counted as wrong. `asked4-*` show the value all the same in 21 more situations, and in lines 4001 and 4002. `anytone-rdt-d578uv-unknown.md`, section 1, lists them all, with the samples and what the CPS gives. The ones with the most places:

- **GPS Roaming: Radius in feet** (a14-a, a14-b, 12 places): metres divided by 0.3048, rounded, in all 12 pictures. With 3.28084 only 5 are right, with 3.2808398 only 7. So `-output.md`, "it fits all pictures as well", isn't true any more.
- **Lines 4001 and 4002** (a1-a to -d, 260 places): what was entered.
- **Color Code** 0, 2, 4, 5, 7, 8, 10, 12, 15 with DMR MODE 0 and Simplex `Off` (a10-a, -b, -d, 26 places): as the cell. **Talk Around(Simplex)** with type `D+A TX D` (a1-d, a10-b, -c, -d, 14 places): as entered.
- **Zone: B Channel** (16 places): the first member that is there. **R5toneBot, R5ToneEot** with an empty 5Tone Encode (a5-e, -f, 16 places): `customize`.

## Windows that show something else than their cell

All places of `asked4-*`, also those that the decoder has right. For whoever decides which of these become rules. None was made one. The same list, without a word on the decoder, is in `plan-4-remarks.md`.

| field | export | window | samples |
|---|---|---|---|
| Hot Key: Digi Call Type | `Group Call`, `Person Call`, `All Call` | the type of the contact on the line now; `Off` if nobody is there | a2-a, b-1, b-2, c, d, e, f, g-1, g-2, i: 34 places |
| Hot Key: Content | the number of the line on which the text stood | `Off`, if it was deleted, moved away or emptied | a8-a, a8-b |
| Zone: A Channel | empty | the first member that is there | a3-b-1, b-2, d |
| Zone: B Channel | empty, or the channel on line 1, in zones that nobody confirmed | the first member that is there | 40 places: every sample of a3, a9-c, a9-d, a15-a, a15-b |
| Scan List: Priority Channel 1 | empty | `Off` | a4-b (the deleted channel was on line 1), a4-c |
| Contact/Talk Groups and Digital Contact List: Call Alert, for a group call and an all call | `Ring` / `Online Alert` | `Online Alert` / `None` | a11-b (6), a11-d (8) |
| the same: TG/DMR ID of an All Call | the number that was imported | `16777215` | a11-b (4), a11-d (4), a12-a to -e |
| AM Air: Frequency | `118.1235`, `121.0000`, `134.0000` | `118.12345`, `121.00001`, `133.99999` | a14-i, a14-k |
| APRS Map Icon, APRS Symbol Table | `_`; a tab | empty | a15-a, a15-b; e-2 |
| DTMF ID, 2Tone ID, 5Tone ID, with an empty list | `1` | empty | a5-c to -f, and every sample without such a list |
| 2TONE Decode | `0` | the first line that has something; empty if none has | a5-c, a5-d |
| R5toneBot, R5ToneEot | one less than the line; `0` if nothing was chosen | the line; the first one that is there for `0`; `customize` for every number if 5Tone Encode is empty | a1-b to -d, a5-a to -f |
| AES Digital Encryption, ARC4 Encryption Code | the line | the number that stands on that line, also `Off` | a5-g, a5-h |

# The open sets from before the third one

With the format of the third check every value of these sets was right, but for the box Talk Around(Simplex) in four old pictures that were taken after two presses of Tab. With the corrected format these four are as they were, and **one thing is new: "unknown" in lines 4001 and 4002, where the value itself is that of a new codeplug and another cell of the line isn't.**

| sample (also as opened by the second and the control build) | line | what was entered there | "unknown", and the value that the line has |
|---|---|---|---|
| `column-vfo-a-1`, `-a-2` | 4001 | Simplex `On`, with other frequencies | Talk Around(Simplex), no tick; in `-a-1` also Color Code `1` |
| `column-vfo-b-1`, `-b-2` | 4002 | the same | the same, in `-b-1` also Color Code `1` |
| `column-vfo-a-3`, `-b-3` | 4001, 4002 | type `A-Analog`, Simplex `On` | the same two, and Band Width `12.5K`, Squelch Mode `Carrier`, Optional Signal `Off` |
| `wanted-08-e` (main only) | 4002 | nearly every cell, type `A-Analog` | Talk Around(Simplex), no tick; Band Width `12.5K`; and Analog APRS Report Freq, Custom Scrambler, Random key, SMS Forbid, which no export has |

That is 22 places in main, and 16 in the samples that the second build opened and saved again, and 16 in those of the control build. The 13 pictures of these two lines show that Color Code, Band Width, Squelch Mode, Optional Signal and Talk Around(Simplex) follow the cells of their line as in every other channel. `asked4-a1-d` has both lines as an analog channel.

**First set, `edited-04`, in all three builds:** Auto repeater: Roaming Zone is "unknown" here too, as in `third-edited-08`. Roaming Zone was imported without a line 1, and the window Auto Repeater Offset Frequency was confirmed after that. Nobody knows whether that window writes this box too, so nothing outside the file shows which line it names.

# The second set

| build | samples | values compared | wrong | "unknown" in lines 4001 and 4002 |
|---|---|---|---|---|
| main | 36 | 660,621 | 2 | 152 |
| second | 12 | 214,730 | 0 | 50 |
| control | 12 | 214,730 | 0 | 50 |

- The two wrong values are the same as with the old format: Talk Around(Simplex), line 1, in `fresh-random-14` and `fresh-random-20`. The picture has no tick, the decoder has one, and both pictures were taken after two presses of Tab. The first pictures of the same files, `tick-01-c` and `tick-01-d`, have the tick.
- **Nothing that was right is wrong now.**
- "Unknown" in lines 4001 and 4002 was every field of these windows before. Now it is R5toneBot and R5ToneEot in every sample, since 5Tone Encode has a code on the line that they name, and Send Talker Alias in four samples of main and one of each other build. The export shows the other value each time.
- Reverse in these two lines has nothing to be compared with, as in the third set.
