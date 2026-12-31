<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 The RadioFoundry Authors -->

# AnyTone AT-D578UV: samples that are asked for, fourth list

For whoever makes samples with the CPS. Everything is said in words of the CPS and of the steps in the records. All names, numbers and texts are made up, and different in every sample unless something else is said.

**For every sample**

1. Start with the codeplug `new`, unless it says otherwise. Import the lists that are named, with 10 to 40 lines on random line numbers and with gaps, or enter them by hand.
2. Do the steps in the order in which they are written. Save. Open the file.
3. If more steps follow after "opened again": do them, save once more and open once more.
4. Open the windows that are named, in the order in which they are named, and photograph each one at once: before any key, click or comparison. No other window before the first one that is named, and none is confirmed with OK.
5. Export all lists. The record has every step, what a box offered where something was chosen, and `first_pictures`.

"Chosen by hand" means: in the window, from the list of the box. "Imported" means: the cell had it in the CSV. If the CPS doesn't take a step or changes a value, that is a result: write it down and go on.

**Which are needed first:** A1, A2, A3 and A7, then A4, A6, A10, A11 and A12.

## A1. The windows of Channel VFO A and Channel VFO B

Four samples. Each opens the windows of lines 4001 and 4002 after the file was opened, first A and then B, before any other window.

| sample | what is set in the two windows |
|---|---|
| a | nothing: `new` as it is, saved and opened |
| b | A: every field another value than in `new`, type `D-Digital`, with contact, radio ID, scan list and receive group from imported lists. B: type `A-Analog`, with CTCSS/DCS Decode and Encode, Optional Signal, Squelch Mode, DTMF ID, 2Tone ID and 5Tone ID |
| c | the two types exchanged, and again other values everywhere |
| d | A: `A+D TX A`, B: `D+A TX D`; both with Talk Around(Simplex) ticked, Reverse ticked in B only, Receive Frequency and Transmit Frequency different |

In b, c and d also a few ordinary channels with the same settings as A and B, opened after the two.

## A2. Hot keys whose contact goes to another line, or goes away

Contact/Talk Groups with 30 contacts and gaps, Prefabricated SMS and State Information with a few lines. In the table Hot Key contacts are chosen by hand for at least eight keys, all with Mode `Call` and Call Type `Digital`, and with **every** Digi Call Type: `Off`, `Group Call`, `Person Call`, `All Call`, `Call Tip`, `Hot Text`, `State Information`. The contacts are private calls, group calls and one all call. Save, open again, and then the step in the table. Afterwards the table Hot Key is the first window, then the export.

| sample | key 1 | step in Contact/Talk Groups |
|---|---|---|
| a | `Digital`, contact in front of the inserted line | copy a line, Insert(Paste) in the middle |
| b | `Digital`, contact behind the inserted line, and the line that it leaves is empty then | the same |
| c | `Digital`, contact behind the inserted line, and another contact comes to its old line | the same |
| d | `Menu` | the same, twice, on two lines |
| e | `Digital` | "Move Up" and "Move Down" on contacts that keys have chosen, and on empty lines beside them |
| f | `Digital` | contacts that keys have chosen are cut and pasted on far lines; one of the old lines gets another contact, the others stay empty |
| g | `Digital` | contacts that keys have chosen are deleted, that of key 1 too, with `Person Call`, `All Call` and `Group Call` among these keys |
| h | `Digital`, with `Off` as Call Object | none; four more keys have `Off` as Call Object and `Group Call`, `Person Call`, `All Call`, `Call Tip` |
| i | `Call`, Call Type `Analog` | as b |

In b at least two keys with `Group Call`, two with `Person Call` and two with `All Call` have to lose their contact in this way. Samples b and g are made twice, with other contacts, lines and types.

## A3. Zones whose A Channel or B Channel goes to another line

Channel with 40 lines and gaps, six zones with 5 to 20 members. In four of the zones A Channel and B Channel are chosen by hand: A Channel the first member, a middle one, the last one; B Channel another one than A. In two zones the members are in such an order that the first one isn't the one with the lowest line. Save, open again, then the step. Afterwards the windows of all six zones, opened one after another, are the first ones.

| sample | step in Channel |
|---|---|
| a | copy a line and insert it in front of the A Channel of two zones |
| b | the same; then "Move Down" on the empty line in front of an A Channel, so that this channel goes up by one |
| c | the same as b for the B Channel of three zones: once with the lowest line of all members, once with the highest, once in between |
| d | "Move Up" and "Move Down" on channels that are A or B Channel, without an inserted line |
| e | cut the A Channel of one zone and the B Channel of another one, and paste both on far lines |
| f | delete the A Channel of one zone, the B Channel of another one, and both of a third |

And two samples g and h with a zone without members (g: made by hand; h: imported with empty cells, if the CPS takes it), opened first. Samples b and c are made twice, with other lines.

## A4. Scan lists whose priority channels go away

Channel with 40 lines, five scan lists. In each one Priority Channel Select is `Priority Channel Select1 + Priority Channel Select2`, and both priority channels are chosen by hand. Save, open again, then the step. Afterwards the windows of the scan lists are the first ones.

| sample | step in Channel |
|---|---|
| a | delete Priority Channel 1 of two lists and Priority Channel 2 of two others |
| b | the same with other lines, among them line 1 and the last one |
| c | insert a copied line, then "Move Down" on the empty line in front of a priority channel |
| d | cut two priority channels and paste them on far lines |

## A5. Channels that name a code or a number that the list doesn't have

| sample | lists | what the channels have |
|---|---|---|
| a | DTMF Encode, 2Tone Encode and 5Tone Encode imported with the lines 2, 3 and 7 only | imported channels with DTMF ID, 2Tone ID and 5Tone ID on 1, 5 and 9, on one line that is there, and with an Optional Signal that uses each |
| b | the same with lines 1, 4, 6, 10 | 2, 5, 8, 12 |
| c | the table Decode of 2Tone with lines 2, 5 and 9 by hand | imported channels with 2TONE Decode on 0, 1, 3, 5, 7, 10 |
| d | the same with lines 1, 3, 4 and 16 | 0, 2, 4, 6, 12 |
| e | 5Tone Encode empty | imported channels with R5toneBot and R5ToneEot on 0, 1, 5, 99, 100 |
| f | 5Tone Encode empty | the same with other numbers |
| g | AES Encryption Code and ARC4 Encryption Code with numbers on lines 1, 3 and 8, by hand | channels with each of them chosen by hand; saved, opened again, and then the number of line 3 emptied or set to `Off` in the window, if the CPS lets one |
| h | the same with other lines | the same |

First the table 2Tone, Decode (in c and d), then the windows of all these channels.

## A6. Emergency channels and codes that go away

Channel with digital and analog lines mixed. In Alarm Setting the Send Select boxes are on `Assigned Channel`, and Digital Emergency Channel and Analog Emergency Channel are chosen by hand. Save, open again, then the step. Afterwards Alarm Setting is the first window.

| sample | step |
|---|---|
| a | copy a line of Channel and insert it in front of both chosen channels |
| b | "Move Down" on the two chosen channels |
| c | the chosen digital channel becomes `A-Analog`, the chosen analog one `D-Digital`, in their windows |
| d | the same as c, with chosen channels in front of all others of their type |
| e | cut both and paste them on far lines |
| f | delete both |
| g | no digital channel in the whole list: all become `A-Analog` |
| h | no analog channel: all become `D-Digital` |

And two samples for Analog Emergency ID: i, 5Tone chosen as Analog ENI Type Select, and 5Tone Encode empty; k, DTMF chosen with the code of line 4, and then DTMF Encode imported once more without line 4.

## A7. Optional Setting and AM Air: lines that aren't there

In these samples the named tab is the first one that is clicked after the window Optional Setting was opened, and nothing in this window was confirmed before, unless it says so.

| sample | lists and steps | opened first |
|---|---|---|
| a | FM imported with lines 5, 9, 14; AM/FM Function was never touched | AM/FM |
| b | the same with lines 3, 40, 77, and AM/FM Function set to `FM` by hand before the import, nothing else | AM/FM |
| c | FM empty, AM/FM Function `FM` | AM/FM |
| d | FM Work Channel chosen by hand, a middle line; opened again; that line cut and pasted at the end | AM/FM |
| e | AM Air imported; AM/FM Function `AM(A)`, AM Work Channel chosen by hand, a middle line; opened again; that line deleted | AM/FM |
| f | AM Air imported; opened again; line 1 deleted; AM Work Channel never touched | the window of AM Air line 1, then line 2, then AM/FM |
| g | as f with other lines, and line 1 cut and pasted at the end | the same |
| h | Zone with lines 2, 5, 9, 12; Display mode `Frequency`, MEM Zone(A) and (B) chosen by hand, line 9 for B; opened again; zone 9 cut | Work Mode |
| i | the same, with the last zone chosen for B and cut | Work Mode |
| k | no zone at all, Default Startup Channel `On` | Power-on |
| l | Zone with one line; Default Startup Channel `On`, zone and channel chosen for A and B; opened again; the zone deleted | Power-on |
| m | Auto Repeater Offset Frequencys imported; UHF and VHF chosen by hand; then the list imported once more without these lines | Auto repeater |
| n | the same, with an empty list the second time | Auto repeater |
| o | no roaming zone | Auto repeater |
| p | Roaming Zone with three lines, one chosen by hand; opened again; all three deleted | Auto repeater |

## A8. Hot key texts and friends that go away

| sample | lists and steps | opened first |
|---|---|---|
| a | hot keys with `Hot Text` and `State Information`, four of each, chosen by hand; opened again; two of these messages deleted, one cut and pasted at the end | the table Hot Key |
| b | the same with other lines; besides, two lines of State Information emptied | the table Hot Key |
| c | Digital Contact List with 20 lines, eight friends; opened again; the contacts of two friends deleted, one "Ctrl+X" | the list of friends |
| d | the same with a list of 200 lines, and friends at the beginning, the middle and the end | the list of friends |

## A9. A list whose only member goes away

Each of these lists has three records with one member, one with two, and one without a member if the CPS allows it. Save, open again, then the step; afterwards the windows of all these records are the first ones, and the export.

| sample | list | step |
|---|---|---|
| a | Receive Group Call List | a contact inserted in front of the single member of two groups |
| b | Receive Group Call List | the single member of one group deleted, that of another cut and pasted far away |
| c | Zone | the channel that is the single member: inserted line in front, and "Move Down" on the empty line in front of it |
| d | Zone | the single member deleted, another one cut and pasted |
| e | Scan List | as c |
| f | Scan List | as d |
| g | Roaming Zone | the roaming channel that is the single member deleted |
| h | Roaming Zone | both members of a zone with two deleted, and the single member of another cut and pasted |

## A10. Channels: DMR MODE, Simplex, Color Code, Talk Around

All by hand, in the window of the channel. If the window doesn't offer a combination, note what it offers. Then save, open again, and open the channels, each photographed at once. Receive and Transmit Frequency are different in half of the channels and the same in the others.

The channels of a to d are **entered by hand on empty lines**, not imported, and `Repeater` is chosen as DMR MODE in the window. In earlier samples the export of such channels had 0 in the column DMR MODE and `Off` in the column Simplex; that is the pair that is wanted. If it has something else, note it and try the other choices.

- Samples a and b: Color Code 0, 2, 4, 5, 7, 8, 10, 12, 13, 15 in one channel each; a with type `D-Digital`, b with `A+D TX A` and `D+A TX D`.
- Samples c and d: for each of the four types all four combinations of Talk Around(Simplex) and Reverse: 16 channels; d with other frequencies and Color Codes.
- Samples e and f: channels entered by hand on empty lines, with each choice of DMR MODE, and afterwards, in the same window opened again, each other choice: 12 channels. The aim is an export with DMR MODE 1 and Simplex `On`, or 2 or 3 and `Off`. The same in f with imported channels that have these pairs in the CSV.

## A11. Call Alert

| sample | list | contacts |
|---|---|---|
| a | Contact/Talk Groups | by hand: Call Alert set first, then Call Type: `Online Alert` and `All Call`, `Ring` and `Group Call`, `Ring` and `All Call`, two contacts each |
| b | Contact/Talk Groups | the same combinations imported |
| c | Digital Contact List | by hand: `Ring` and `Online Reminder` with `Group Call` and `All Call`, two contacts each |
| d | Digital Contact List | the same combinations imported |

Afterwards the windows of all these contacts.

## A12. All Call behind a missing line

| sample | Digital Contact List |
|---|---|
| a | 12 lines without a gap, line 6 an `All Call`; opened again; line 3 deleted |
| b | the same, line 3 deleted and entered again |
| c | imported with a gap in front of an `All Call`, nothing deleted |
| d | two `All Call`, one in front of the deleted line, one behind it |
| e | 3000 lines, an `All Call` far behind a single deleted line |

The window of the `All Call` is the first one of all after the file was opened. After it the contact in front of it and the one behind it.

## A13. 5Tone, Information Function Name

Two samples. In the group Infomation Code Function, for the numbers 2, 5 and 9: Information Function Option `Call All`, a name typed, OK; the window opened again, the option set to `Squelch Off`, OK. In the second sample other numbers, and with `Remotely Kill` in between. Afterwards 5Tone Setting with each of these numbers.

## A14. Numbers

| sample | what |
|---|---|
| a | GPS Roaming imported with Radius 12500, 12881, 13643, 14170, 29264, 29791 metres; Distance Unit `Inch System` chosen by hand. First the tab GPS/Ranging, then all these lines |
| b | the same with 13262, 14024, 14551, 14932, 15313, 29645 |
| c | Aprs Alt Data: unit `Feet`, 625 typed; OK; the window opened again and the unit set to `Meter`, OK |
| d, e, f | the same with 812, 1875 and 9995 |
| g | VFO Scan: the four frequencies typed with five decimals of which the last isn't 0 or 5: 411.12343, 462.98767, 141.33332, 167.77778 |
| h | the same with four others |
| i | AM Air: frequencies typed with five decimals: 118.12345, 121.00001, 133.99999. Then their windows, and the export |
| k | the same, imported |
| l | APRS imported with APRS TG 70000 and Transmission Frequency 700.5 |
| m | the same with 16777215 and 1299.975 |

## A15. Letters that a box can't show, and unusual ones

- Samples a and b: `_` alone as APRS Map Icon and as APRS Symbol Table; `_` inside, in front of and behind other letters in Channel Name, Zone Name, Name of a contact, Radio ID Name, a message of Prefabricated SMS and a line of State Information. Different texts in a and b. The windows opened again and photographed at once, and in the same window a picture after the box was clicked and the text marked.
- Samples c and d: as APRS Map Icon `.` and `,` in c, `|` and `;` in d (one after the other: set, OK, opened again).
- Sample e: an import of APRS with a tab character in a Call Sign, and one with a tab character as APRS Map Icon. Whether the CPS takes it is the question.
