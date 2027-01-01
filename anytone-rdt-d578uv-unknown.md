<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 The RadioFoundry Authors -->

# AnyTone AT-D578UV: what stays "unknown"

**Section 10 is about the fourth candidate and holds now, with the table of section 8 and what section 9 says about the All Call that shows as a group call.** Section 8 is about the third candidate. Sections 1 to 6 are about the candidate of 2026-12-31 and the open samples up to `asked4-*`. Section 7 has what the samples `asked5-*` add; that candidate's decoder wasn't run on those.

The candidate of 2026-12-31 names 677 conditions under which the value of a field is "unknown". They were gone through word for word, and looked for in all open samples. An older version of this text had the 576 conditions of the former format, put together to 48 cases. What became of those is in section 5.

## In short

| conditions | |
|---|---|
| an export, the record or a picture can show that it is met | 202 |
| only the file shows it | 464 |
| not only about the file, but what the CPS gives back doesn't tell it | 11 |

- **For 30 situations the open samples show the value now** (section 1). "No picture shows it" isn't true for them any more. Of the "unknown" that the third set got into, only two kinds are left, besides the fields that are always unknown: Roaming Zone, and the hot keys, column 6.
- **Radius in feet can be told for all 88 numbers:** twelve pictures fit metres divided by 0.3048, and neither of the two factors that the format leaves open fits all of them.
- For the others nothing in the samples before `asked5-*` shows a value (section 2). **`asked5-*` shows one for many of them: section 7.**

**How to read the numbers:** "older / third / asked4" is the number of samples in which the decoder says "unknown" for this reason and something outside the file shows that the condition is met. "Older" are all open samples before the third set. Samples with the same name in several builds count once; so there are 5,907 / 44 / 109 of them. In the rows with a star, what shows the condition is the picture itself, or only the order of the steps. They are cases 7 to 16 of `-check-differences-6.md`, and were counted there, as were a3-d and a9-c, a4-c and a7-g.

`-output.md` and the layout were compared too. They differ in one point: `-output.md`, "Fields that may be unknown", says that all 58 fields of lines 4001 and 4002 are always unknown, and the layout gives values there.

## 1. Wider than what the samples show

The letters after `asked4-` are left out. What is in the last column was read from the first picture of the window, or from the export.

### A box names a line that isn't there

| field | condition | older / third / asked4 | samples | what the CPS gives |
|---|---|---|---|---|
| FM Work Channel | the line isn't there, and the list has others | 21 / 4 / 2 | a7-a, a7-b | the first line that is there (`5`, `3`) |
| | FM is empty | 0 / 0 / 1 | a7-c | an empty box |
| Digital Emergency Channel | the line isn't there or isn't digital | 1 / 0 / 2 | a6-b | the first digital channel |
| | no channel is digital | 14 / 0 / 7 | a6-g | an empty box |
| Analog Emergency Channel | the line is there and isn't analog | 0 / 0 / 1 | a6-b | the first analog channel |
| * Analog Emergency ID, type 5Tone | 5Tone Encode is empty | 0 / 0 / 1 | a6-i | an empty box |
| * Analog Emergency ID, type DTMF | the chosen line is gone | 0 / 0 / 1 | a6-k | `1`, the first line |
| Roaming Zone (Auto repeater) | there is none | 69 / 0 / 2 | a7-o, a7-p | an empty box |
| Startup Channel A and B | there is no zone | 0 / 0 / 1 | a7-l | `VFO` |
| Hot Key: Content | the message isn't there | 0 / 0 / 2 | a8-a, a8-b | `Off` |
| | the line of State Information isn't there | 0 / 0 / 1 | a8-b | `Off` |
| * Hot Key, columns 5 and 7 | the contact is missing in front of all others | 0 / 0 / 1 | a2-i | an empty cell and `-1` |
| R5toneBot, R5ToneEot | 5Tone Encode is empty, and the number isn't 0 | 0 / 0 / 2 | a5-e, a5-f (16 places) | `customize` |
| * AES Digital Encryption, ARC4 Encryption Code | the line of the table has no number | 0 / 0 / 2 | a5-g, a5-h | `Off` |
| * Zone: A Channel, the window | the channel isn't on its line | 0 / 0 / 4, and 1 in the third set | a3-b-1, b-2, d, a9-c | the first member that is there, and an empty box if there is none. In these samples the missing one was the first member. For one further behind, as in `third-edited-09`, nothing shows it |
| Zone: B Channel, the window | the channel isn't there, except in front of all members | 0 / 0 / 11 | a3-a, b-2, c-1, c-2, e, f, h, a15-a, a15-b (16 places) | the first member that is there |
| * Zone, columns 8 to 10 | the same, between two others | 0 / 0 / 2 | a3-c-1, a3-c-2 | empty cells |
| Scan List: Priority Channel 1 | the channel isn't there | 2 / 0 / 2 | a4-b, a4-c | `Off`, and empty cells |
| GPS Roaming: Zone | there is no zone | 1,992 / 0 / 92 | a14-a, a14-b (12 places) | an empty box |

### Settings together

| field | condition | older / third / asked4 | samples | what the CPS gives |
|---|---|---|---|---|
| Color Code | 0, 2, 4, 5, 7, 8, 10, 12 or 15, with DMR MODE 0, 2 or 3 and Simplex `Off` | 0 / 0 / 3 | a10-a, a10-b, a10-d (26 places) | the number of the cell. Shown with DMR MODE 0 only |
| Talk Around(Simplex) | type `D+A TX D`, with DMR MODE 0, 2 or 3 and Simplex `Off` | 0 / 0 / 4 | a1-d, a10-b, c, d (14 places) | the tick that was entered, both with and without. Shown with DMR MODE 0 only |
| Contact/Talk Groups: Call Alert | `Ring`, of a Group Call or All Call | 0 / 0 / 1 | a11-b (4 places) | `Online Alert` |
| Digital Contact List: Call Alert | `Ring` or `Online Reminder`, of the same | 4 / 3 / 1 | a11-d (4 places) | `Online Alert` for `Ring`, `None` for `Online Alert` in the export, in all 8 places that were opened |
| Digital Contact List: Call Type and TG/DMR ID | All Call, and a line in front is missing | 3 / 3 / 6 | a11-c, a11-d, a12-a, c, d, e (8 places) | `All Call` and `16777215`. `edited-02`, line 3, has `Group Call` and an empty box. The missing line isn't the reason, see section 9 |
| * Hot Key: Digi Call Type | nobody is on the line of Call Object, or it is `Off` | 0 / 0 / 6 | a2-b-1, b-2, e, f, g-1, g-2 (17 places) | `Off` in the window, the chosen type in the export |

### Numbers and records

| field | condition | older / third / asked4 | samples | what the CPS gives |
|---|---|---|---|---|
| GPS Roaming: Radius in feet | 88 numbers of metres | 1 / 1 / 2 | a14-a, a14-b (12 places) | metres divided by 0.3048, rounded: 12 of 12. With 3.28084 it is 5 of 12, with 3.2808398 it is 7 |
| AM Air, column Frequency | five decimals | 0 / 0 / 2 | a14-i, a14-k (6 cells) | four decimals, rounded; the window shows five |
| AM Air, line 1 | it was deleted or moved | 3 / 0 / 2 | a7-f, a7-g | the window: `108.00000`, `Add`, and the name that the export has on line 1 |
| * APRS, columns 44 and 56 | a much larger number than the usual one | 0 / 0 / 2 | a14-l, a14-m | the number that was imported |
| * APRS Map Icon | a control character | 0 / 0 / 1 | a15-e-2, a tab | an empty box, and the tab in the export |

**APRS: Aprs Alt Data in metres.** The format leaves 189 numbers of feet open. In a14-c to -f feet were typed and the unit was changed. The decoder is right there, since the CPS writes the metres into the file then. The four pictures fit feet times 0.3048, and a half is rounded up (`191` for 625, `572` for 1875). Whether the CPS ever shows a number of feet from the file in metres isn't shown by any sample.

### Lines 4001 and 4002 (Channel VFO A and B)

Each field is known there only with the values that a new codeplug has, for some fields only together with another value of the line: 116 conditions, two for each of the 58 fields.

| | conditions | older / third / asked4 |
|---|---|---|
| Radio ID, Scan List, Receive Group List, the four boxes for a code, R5toneBot, R5ToneEot: the cell names a line | 18 | 5,897 / 11 / 108 |
| another value, and the export has a column for it | 72 | 54 / 9 / 3 |
| another value, in the 13 fields that no export has | 26 | only the file shows it |

- a1-a to -d show both windows, with everything that was entered, as in any other channel. Five windows of the third set show the same.
- For 44 of the 45 fields with a column these pictures have two different values at least. Reverse was never ticked. `asked5-*` has it ticked, see section 7.
- The first row is met in nearly every open sample, because the format knows each of these boxes only for one state of the list.
- Band Width, Squelch Mode, Optional Signal, Color Code and Talk Around(Simplex) are unknown also with the value of a new codeplug, if another cell of the line differs. Then the reason isn't in the cell of the field itself. The export has that other cell too, but the condition names it by its place in the file.

## 2. Nothing shows a value yet

### Met in open samples

| field | condition | older / third / asked4 | what could show it |
|---|---|---|---|
| Roaming Zone (Auto repeater) | the line is missing in front of all others | 3 / 5 / 2 | the first look at Optional Setting, Auto repeater, in any sample whose roaming zones have no line 1. Every such sample gets there without anybody touching the box |
| Hot keys, column 6, key k | there is no channel on line k | 5,741 / 44 / 108 | nothing: the CPS exported the same file in different ways |
| AES Encryption Code: Encryption Key | no key was typed, or it doesn't fit | 4 / 0 / 0 | nothing: the box of the key is always empty, and no list exports it |
| Language; Channel, column 28; ScanList, column 5; APRS, the column without a name | always | all | nothing: the first has one choice, and the others the same value in every export |

### Met in no open sample

Something outside the file would show each of these, if a sample got there.

| field | condition |
|---|---|
| AM Work Channel | AM Air is empty |
| Report Channel 1 to 8 | none chosen; the channel is missing in front or behind; it isn't digital (in front or behind, and between for 3 to 6 and 8); no channel is digital |
| Analog Emergency ID, type 5Tone; 5Tone ID, 2Tone ID, DTMF ID | the number isn't in the list, and the list has others. In a5-a the lists have no line 1, and 11 of the 14 channels got `2`, the first number that is there |
| 2TONE Decode | another number than 0, and nothing on that line |
| Hot Key: Call Object, and column 4 | the contact is missing in front of all others or behind them, or the list is empty. For columns 5 and 7 see a2-i above |
| Channel, columns 9 to 11 | the contact is missing in front or behind |
| Channel: Radio ID, Scan List, Receive Group List, window and cell | the line isn't there, and the list has others |
| Zone, columns 5 to 7 (A Channel) | the channel is missing in front or behind, or there is no channel |
| Zone: B Channel | a zone without members. The CPS keeps none (a3-g) |
| Scan List: Priority Channel 2, window and cells | the channel isn't there |
| Scan list, columns 7 to 9 (Priority Channel 1) | the channel is missing behind all others, or there is no channel. Between two others: empty, a4-c |
| Friend List: TG/DMR ID | the contact isn't there. The CPS takes the friend out of the list with it |
| Roaming Zone, the members | a roaming channel isn't there. The CPS takes it out of the zones |
| DMR MODE | `Repeater` with Simplex `On`; one of the other two with Simplex `Off` |
| Color Code | DMR MODE 1 with Simplex `On`; 1, 3, 6, 9, 11, 13 or 14 with DMR MODE 2 or 3 and Simplex `Off` |
| Talk Around(Simplex) | DMR MODE 1 with Simplex `On`; 2 or 3 with `Off`; ticked with Reverse; not ticked, with Reverse and type `D-Digital` or `D+A TX D` |
| 5Tone: Information Function Name | a name is there, and the option is `Squelch Off`. In a13-a and a13-b a name was typed before, and the box is empty |

### Boxes for which the CPS chose another line itself

Here the record and the export say that the chosen line is gone. But when it went, or when another tab was confirmed, the CPS chose another line itself. The file names that one then, and the condition isn't met, though everything outside the file looks as if it were. The decoder gives a value there, and where a picture or an export shows the box, it is right.

**So for these boxes the record and the export together don't show that the condition is met.** Only what the box itself shows could, and only if it is empty: a box that shows a line doesn't tell whether it names this one or one that is gone.

| box or cell | samples in which the CPS chose another line (older / third / asked4) |
|---|---|
| Alarm Setting: Digital Emergency Channel | 604 / 20 / 33 |
| Alarm Setting: Analog Emergency Channel | 9 / 2 / 4 |
| AM/FM: FM Work Channel | 29 / 7 / 1 |
| AM/FM: AM Work Channel | 1 / 0 / 1 |
| Work Mode: MEM Zone(A) | 1 / 0 / 0 |
| Work Mode: MEM Zone(B) | 3 / 0 / 2 |
| Other: Priority Zone A and B, each | 1 / 0 / 0 |
| Auto repeater: Auto Repeater(UHF) and (VHF), each | 0 / 0 / 2 |
| Power-on: Startup Channel A and B, each: there is no zone, and the box has `VFO` | 1,992 / 0 / 91, in most of them because nobody ever chose anything else |
| Channel: Receive Group List, window and column 23 | 144 / 26 / 0 |
| Roaming Zone, column 2, the members | 75 / 31 / 0 |
| Scan List: Priority Channel 2, window and columns 10 to 12 | 5 / 0 / 0 |
| Zone, columns 8 to 10 (B Channel) | 0 / 0 / 1 |

The condition itself was met too, for FM Work Channel, the two emergency channels and Startup Channel (section 1), and for columns 8 to 10 of Zone. For the others no open sample has it.

## 3. What only the file shows

464 conditions. No export, record or picture can show that they are met. Where a sample gets there all the same, it is named.

| kind | conditions | |
|---|---|---|
| a code that isn't one of those given | 391 | every choice that the boxes offer is in the format. So only a value that no window offers would get there |
| a control character in a text or a number | 37 | a15-e-2 has one in APRS Map Icon. With one in Your Call Sign, a15-e-1, the whole file is refused |
| one of the 13 fields without a column, in lines 4001 and 4002 | 26 | met in a1-b, -c, -d and `wanted-08-e` |
| a number that needs more figures, or has more behind it | 10 | VFO Scan, CTCSS, and APRS, columns 44 and 56, which a14-l and a14-m get into (section 1). a14-g and a14-h have eight figures in all four boxes of VFO Scan, and they are right |

## 4. What the CPS gives back, and it still doesn't tell

11 conditions.

| field | condition | why it can't be told |
|---|---|---|
| Startup Channel A and B | the zone is missing in front of all others, and the box names a member | no export and no record has the number that the file keeps then |
| Zone, columns 2 to 4; ScanList, columns 2 to 4 | a member is missing in front of or behind all channels, or there is no channel | the cell has an empty place among its members, and not which line that was |
| ReceiveGroupCallList, columns 2 and 3 | the same with a contact | the same |
| APRS: Aprs Alt Data | 189 numbers of feet, shown in metres | the record has the feet that were typed, but the file may have metres, see section 1 |

## 5. The 48 cases of the older version

| | cases |
|---|---|
| the value is shown now | 1 (but for Reverse), 4, 6 (if the first member is the missing one), 8, 9, 15 to 21, 24 (if there is no roaming zone), 26, 27, 31, 32 (type `D+A TX D`), 33 to 37, 39, 42, 44, 45, 47 (a tab) |
| a sample got near, and the CPS chose another line or emptied the box itself | 10, 13, 22, 23, 25, 38, 40 |
| the CPS keeps no such record | 7, 28, 29 |
| right with eight figures now | 41 |
| nothing new | 2, 3, 5, 11, 12, 14, 30, 43, 46, 48 |

## 6. What this means for a set made by the same steps

- **To be expected in every set:** lines 4001 and 4002 in every sample; the hot keys, column 6, in every sample with gaps in Channel; Roaming Zone, FM Work Channel, Digital Contact List (Call Alert, Call Type, TG/DMR ID) and Radius in a few.
- All of these but Roaming Zone and column 6 have pictures now.
- **Worth one more sample:** Roaming Zone without a line 1, looked at first; Reverse ticked in Channel VFO A and B; and a zone with its A Channel gone that wasn't the first member. The first and the last came up in the third set. The second was the only field with a column that the pictures of these two windows didn't settle. All three are in `asked5-*` now, see section 7.

What an edit does to the names in other records decides much of this. It was counted in the open samples before `asked4-*` that import lists and edit them afterwards:

- Deleting or cutting a radio ID, a scan list or a receive group that a channel names: if another record comes onto that line, the channel has that one (157 channels). If the line stays empty, the channel gets the first radio ID that is left (103 of 104), or `None` for the other two (all 184).
- Deleting the contact of a hot key: the key gets `Off`. Deleting the contact of a friend: the friend is gone from the list (`third-long-01`, `-03`, `-04`).
- Deleting or moving the A Channel of a zone: another member takes its place, or the zone goes along with it (172 zones). Only a line that is emptied by "Move Down" of an empty line leaves the zone without an A Channel.
- A contact that an inserted record pushes to another line: channels and hot keys don't go with it. In the third set 23 channels had such a contact. 18 have an empty cell afterwards, because nothing stands on the old line. 5 have the contact that stands there now (`third-edited-09`, `-12`).

## 7. What the samples `asked5-*` add

Read from the first pictures and the exports alone. The decoder of the candidate wasn't run on these samples, so there are no numbers of "unknown" here. "Settled" means that two samples at least show the value and none shows another one. By the draft of plan 4 such a condition can't stay on the list. The word in front of the samples, `asked5-`, is left out.

| field | condition | samples | what the CPS gives |
|---|---|---|---|
| Roaming Zone (Auto repeater) | the line is missing in front of all others, and nobody touched the box | 1-a1, 1-a2, 1-a3, 11-7a, 11-7b | the first one that is there |
| | the line is missing behind or between, or was moved by import | 1-b1, -b2, -c1, -c2-2, -e1-2, -e2, 11-4a, -4b | the same |
| FM Work Channel | the line is missing in front, between or behind | 1-a1 to 1-e2 | the first line that is there |
| AM Work Channel | AM Air is empty, or the line is gone | 1-d1, 1-d2-2 and the others of number 1 | `1` |
| Report Channel 1 to 8 | none was chosen; the channel is missing in front, between or behind; it isn't digital | 1-a1 to 1-e2; 2-a to 2-h | `Current Channel`. The export keeps the number of the line |
| Digital and Analog Emergency Channel | the chosen one has another type now | 2-a to 2-h | the first channel of its type; an empty box if there is none (1-d2-1, 2-g) |
| Analog Emergency ID | the line is gone, and others are there | DTMF: 1-f1, 1-f2. 5Tone: 1-b2 and others of number 1 | the first line that is there |
| DTMF ID, 2Tone ID, 5Tone ID | the number isn't in the list, and the list has others | 3-g, own-a (9 pictures each) | the first line that is there; the cell has `1` |
| R5toneBot, R5ToneEot | an empty 5Tone Encode, and another number than 0 | 1-d2-2, with `asked4-a5-e` and `-f` | `customize` |
| Hot Key: Call Object, and column 4 | the contact is missing in front, between or behind | 4-a to 4-d, 11-1a | an empty box and an empty cell. Digi Call Type: `Off` in the window, the chosen type in the cell |
| Hot Key: Content | nothing is on the line | 4-a to 4-f, 10-3a, 10-3b | `Off` |
| Channel, columns 9 to 11 (Contact) | the contact is missing, its line is empty | 1-b2, gap-a, gap-b | empty cells and `-1`, and an empty button |
| | the contact was deleted or cut | 1-c2-2, 1-e1-2, 1-e2 | the first contact |
| Channel: Radio ID | the line isn't there | 1-c2-2, 1-e2 and others | the first one |
| | nobody chose one, in a channel that was entered after the list | 3-c to 3-g, own-a (17 pictures) | the window: the first one. The cell: empty |
| Channel: Scan List, Receive Group List | the line isn't there | 1-c2-2, 1-e1-2, 1-e2 | `None` |
| Zone: A Channel and B Channel, the window | the channel isn't there, in front of, between or behind the members | 5-a to 5-d (24 and 23 pictures) | the first member that is there, in the order of the zone's own list; empty if there is none. Empty cells |
| Scan List: Priority Channel 1 and 2 | the channel isn't there | 5-a to 5-d (24 pictures each) | `Off`, and empty cells |
| Call Alert, both lists | `Ring`, of a Group Call or All Call | 8-a, 8-b (24 pictures) | `Online Alert` |
| Call Type and TG/DMR ID of the Digital Contact List | All Call, and a line in front is missing | 8-a, 8-b, 9-a to 9-d (28 pictures) | `All Call` and `16777215`. In `late-edited-02` and some of `allcall-*` it is `Group Call`, for another reason: section 9 |
| GPS Roaming: Radius in feet | 88 numbers of metres | unit-a, unit-b (6 places), with `asked4-a14-a`, `-b` | metres divided by 0.3048, rounded: all 18. **But metres, as long as no tab of Optional Setting was opened since the start** (10-4a, 10-4b, unit-a, unit-b) |
| 5Tone: Information Function Name | the option is `Squelch Off` | 10-2a, 10-2b | an empty box |
| Talk Around(Simplex) | ticked in the export together with Reverse | 7-a, 7-b | no tick |
| DTMF Setting: M1 to M16 | the export has the code of M1 on every line | dtmf-a, dtmf-b | the window has each its own code. The export shows only that of M1 |
| Lines 4001 and 4002: all 45 fields with a column | another value than in a new codeplug | 3-a to 3-i, vfo-a, vfo-b (22 pictures) | as in any other channel, Reverse too. With the 13 pictures from before, each field has two values at least |

Nothing new: hot keys, column 6; the key of the AES Encryption Code; the fields with one value only; DMR MODE 1 with Simplex `On`, and 2 or 3 with `Off`, which the import doesn't take; and what only the file shows (section 3).

**One case has no explanation:** in 11-3a Priority Zone(A) and (B) show the first zone, and in 11-3b the one on the chosen line, after the same kind of step. Whoever names a condition for it has to say how the two samples differ.

## 8. The third candidate

It names 583 conditions. All were gone through word for word again.

| conditions | |
|---|---|
| an export, the record or a picture can show that it is met | 128 |
| only the file shows it | 441 |
| what the CPS gives back doesn't tell it | 14 |

**What sections 1 and 7 list as shown has a value now.** In all 25 open sets, the third one too, no "unknown" is left where the pictures of such a case show one value. These are the limits that samples get into. The numbers are samples, and places in brackets; samples with the same name in several builds count once.

| field | condition | before `asked4` | `asked4` | `asked5` | third set |
|---|---|---|---|---|---|
| GPS Roaming: Radius | Distance Unit is `Inch System`, and the number isn't 0 | 84 (993) | 2 (12) | 4 (76) | 8 (141) |
| hot keys, column 6, key k | there is no channel on line k | 5,747 (104,530) | 109 (1,922) | 85 (1,596) | 44 (497) |
| Channel VFO A and B: DMR MODE | `1` in the export, with Simplex `Off` | 1 (1) | - | - | 1 (1) |
| the same: Talk Around(Simplex) | `On`, with Reverse `On` | - | - | - | 2 (2) |
| the same: Band Width | `25K`, and the type isn't `A-Analog` | - | - | - | 1 (1) |
| * the same: Custom Scrambler | something else than `2.6k` and `1.7k` | 1 (1) | - | - | - |
| AES Encryption Code: Encryption Key | no key was typed | 4 (4) | - | - | - |
| Zone: B Channel | the channel is there but is no member, and isn't on line 1 | 1 (1) | - | - | - |
| * Digital Emergency Channel | the line has a channel that isn't digital, in front of all that are | 1 (1) | - | - | - |
| Language; Channel, column 28; ScanList, column 5; APRS, the column without a name | always | all | all | all | all |

With a star: nothing outside the file shows in that sample that the condition is met. For Custom Scrambler no export has the field. For the emergency channel (`edit-channel-down-1`) the channel that was chosen is still in the list, on another line, and the CPS often chooses another one itself. So these two "unknown" count as wrong values.

The boxes for which the record isn't enough (section 2, "Boxes for which the CPS chose another line itself") are the same as before. In no sample does the third candidate say "unknown" for one of them where only the record and the export speak for it.

## 9. An All Call that shows as `Group Call`

Seen in `late-edited-02` (three builds) and `allcall-g`, `-i`, `-j`; the first one to show it was `edited-02`. The third candidate gives the type and the number of the export there, and the window shows something else. These are wrong values, not "unknown": 2 in each `late-*` set, 18 in `allcall-*`, and 2 for `edited-02` in each build of the first set.

| what Contact/Talk Groups has | the window of an `All Call`, in both lists | pictures |
|---|---|---|
| an `All Call` with 16777215 on a line with another number | `Group Call`; the number of the export, and nothing for 16777215 | 10 contacts with first pictures, and `edited-02` |
| that one on the line with the same number | `All Call` and `16777215` | yes |
| none with 16777215 | `All Call` and `16777215` | yes |
| 16777215 on more than one line | not known | none |
| 16777215 with `Group Call` or `Private Call`, on a line with another number | not known | none |
| none, but another line of Digital Contact List has 16777215 | not known for the digital contact with another number | none |

The same as in the notes about the samples, and compared with all 300 pictures of an All Call in the open sets: none is against it. So the value can be told in the first three situations, from the two lists alone. An "unknown" that is wider than the last three rows would be wider than what the samples show. No sample of the open sets, and none of the third set, is in one of the last three situations with its window closed.

Nothing shows what a hot key has in Digi Call Type if its contact is such an All Call. Whether the key goes by the type that the file has or by the one that the window shows isn't known.

**APRS Map Icon and APRS Symbol Table with `_` or a control character** aren't unknown to the format. The boxes are empty in every picture, whatever the cell has. What they count as is for plan 4. Until then the check has no source for them in a window that nobody opened (three samples, in three builds). In a window that was opened the source is the one that the plan locked for the sample names: the record of the copied text in the older samples, and the two readings in the newer ones, where the empty box counts as it stands.

## 10. The fourth candidate

It names 595 conditions. All were gone through word for word again.

| conditions | third | fourth |
|---|---|---|
| an export, the record or a picture can show that it is met | 128 | 140 |
| only the file shows it | 441 | 441 |
| what the CPS gives back doesn't tell it | 14 | 14 |

**The All Calls of section 9 have their values now.** What the last three rows of its first table leave open is named as unknown, for Call Type, TG/DMR ID and Call Alert. So is the rest that it says isn't known: the hot key whose contact is such an All Call. None is wider than what the samples leave open.

**No open sample gets into one of the new conditions**, the third set included. So the table of section 8 holds for this candidate, with the samples that came after it:

| field | `late-*` | `allcall-*` |
|---|---|---|
| GPS Roaming: Radius with `Inch System` | 1 (16) | - |
| hot keys, column 6, key k without a channel on line k | 1 (17) | 10 (220) |
| always unknown: Language; Channel, column 28; ScanList, column 5; APRS, the column without a name | all | all |

| new condition | what shows it | met in |
|---|---|---|
| an All Call, and two or more All Calls of Contact/Talk Groups have 16777215, or a contact there that is no All Call has it | the exports of both lists | none |
| an All Call of Digital Contact List, and only another contact of this list has 16777215 | the same | none |
| an All Call of Contact/Talk Groups with `Ring` or `Online Alert`, and the All Call with 16777215 is on another line: only Call Alert | the same | none |
| a Private Call or a Group Call with 16777215: Call Type and TG/DMR ID | the line itself | none |
| a hot key whose contact is an All Call, while another contact has 16777215 | the exports of the hot keys and of Contact/Talk Groups | none |
| a friend with another type than `Private Call` | the window Friend List and the export of Digital Contact List | none |
| Channel VFO A and B: Custom Scrambler, Digital Encryption, TX Interrupt | nothing: no export has them | `wanted-08-e`, line 4002, Custom Scrambler: a wrong value, as in section 8 |

The last row had these words in another form before, with "The cells of the export are known". That wasn't so for these three, and isn't said any more.
