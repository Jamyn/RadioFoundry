<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 The RadioFoundry Authors -->

# Open samples that are still wanted, fourth text

The most important ones come first. Names of windows, lists and boxes are those of the survey; `new` is the baseline. "Line" is the line number that the CPS shows. "Chosen by hand" means: picked in the drop-down of the window, then OK.

**For every sample**

- What counts is what the CPS shows after the file was saved and opened again: all exports, and a picture of each window that is named, taken before any key and any click in it. No OK in any of these windows, and nothing typed.
- The first window after the file was opened again is the one that stands first under "Look at". Each other window is opened after the one before it was closed with Cancel.
- Records of a list have names, numbers and frequencies that all differ, so that each can be recognised in every window and export.
- The line numbers and names of one sample aren't those of another one.
- If the CPS refuses something, offers less than is asked for, or changes a choice by itself, that is an answer. The rest of the sample is still wanted.
- "Random" says at the end of each number whether a codeplug with random values, whose lists are edited afterwards, can come into this situation by itself.

## 1. A chosen line is empty: every box, every place

**Question:** a box names a line of another list, and there is no record on that line any more. What does the box show, and what does the export have, if this line is in front of all lines that have a record, between two of them, behind the last one, or if the list is empty?

**How a chosen line becomes empty.** It matters how. When the chosen record is *deleted*, the CPS often changes the choice itself, to Off or to the first record; then no box names an empty line. Four ways are known or likely to leave the choice as it is:

- W1: nothing is chosen at all. In `new`, most boxes of Optional Setting, GPS Roaming and Alarm Setting have line 1 until their window is confirmed. A list without a record on line 1 is enough;
- W2: a record is copied and put in further up by the menu (Insert(Paste)), so that all records below move down by one, and the line below the chosen one had no record;
- W3: the chosen record is moved up or down by the keys or by the menu, to an empty line; or an empty line next to it is moved ("Move Down" on an empty line, with the chosen record below it);
- W4: the list is imported again without the line, or with the record on another line.

If a box has another record, or Off, after one of these ways, the CPS has changed the choice. That is an answer; note it and try the next way for this box.

**The codeplug:** from `new`, import these lists with records on seven lines each, always with at least two empty lines between them; the lowest isn't line 1. Lists: Channel (digital and analog ones, seven of each, and eight more that nothing chooses), Zone, Roaming Channel, Roaming Zone, FM, AM Air, Auto Repeater Offset Frequencys, Radio ID List, Contact/Talk Groups, Scan List, Receive Group Call List, Prefabricated SMS, and the DTMF, 2Tone and 5Tone codes. The tab Decode of the window 2Tone, State Information and the tables of the ARC4 and AES codes are filled by hand on three lines each, not on line 1.

**The boxes:**

- Optional Setting: Work Mode, MEM Zone(A) and (B); Other, Priority Zone A and B; Power-on with Default Startup Channel On, Startup Zone A and B, and the second channel of the zone in Startup Channel A and B; Auto repeater, Roaming Zone, Auto Repeater(UHF) and (VHF); AM/FM, FM Work Channel and AM Work Channel;
- APRS: Report Channel 1 to 8;
- Alarm Setting: Analog Emergency Channel, Digital Emergency Channel, Analog Emergency ID; for the last one Analog ENI Type Select is DTMF in the first sample of each pair and 5Tone in the second;
- GPS Roaming: Zone, on three lines;
- Channel, on two digital and two analog channels that nothing else chooses: Contact, Radio ID, Scan List, Receive Group List, ARC4 Encryption Code, AES Digital Encryption, DTMF ID, 2Tone ID, 5Tone ID, 2TONE Decode, R5toneBot, R5ToneEot;
- the members of one zone, one scan list, one receive group call list and one roaming zone that nothing else chooses: five members each, and the third one is the record whose line becomes empty. What counts are the columns with the members in the exports, and the list of members in the window.

**Samples:** 10, in pairs with other lines and other records.

| Samples | The empty line that is chosen | How |
|---|---|---|
| a1, a2 | in front of all records | W1 for all boxes that have line 1 by themselves: no window of these is confirmed at all, before saving or after. For the boxes of Channel: the record of the lowest line is chosen and then moved down by one line (W3) |
| b1, b2 | between two records | chosen by hand, all windows confirmed, saved, opened again; then W2 in b1 and W3 in b2, in each list |
| c1, c2 | behind the last record | the record of the highest line is chosen by hand, saved, opened again; then it is moved up by one line (W3) in c1; in c2 the list is imported again without it (W4) |
| d1, d2 | the list has no record at all | d1: W1, with none of these lists imported but Channel, and in Channel the boxes left as the import made them. d2: chosen by hand, saved, opened again, then each list is emptied, the chosen record first |
| e1, e2 | between two records | as b1, but by W4 in e1; in e2 the chosen record is cut and pasted on another line |

**Look at:** AM/FM first in the first sample of each pair, Work Mode first in the second; then all windows and tabs that are named above, of every line that was used.

**Random:** yes. W1 comes with every random codeplug in which one of these windows isn't among those that are confirmed. W2 and W3 come with random edits of lists, most often between two records, seldom behind the last one. An empty list comes if it isn't among those imported.

## 2. A chosen channel is there, but its type isn't offered any more

**Question:** the boxes Report Channel 1 to 8 and Digital Emergency Channel offer only digital channels, Analog Emergency Channel only analog ones. What do they show if the chosen channel got another type afterwards?

**Do:** import 12 channels, digital and analog ones in turn. Choose by hand: Report Channel 1 to 8, Digital Emergency Channel, Analog Emergency Channel. Save, open again. Then change the type of the chosen channels in the window Channel (Channel Type), and touch nothing else. Save.

**Samples:** 6, in pairs with different channels.

| Samples | The chosen channel, compared with those that are still offered |
|---|---|
| a, b | in front of all of them |
| c, d | between two of them |
| e, f | behind the last one |

Two more: g with only analog channels left, h with only digital ones left, so that nothing is offered in the one box or in the nine others.

**Look at:** APRS first in a, c, e and g, Alarm Setting first in the others; then the other one.

**Random:** yes. A window Channel in which only Channel Type is changed after the choice is enough.

## 3. The windows of Channel VFO A and Channel VFO B

**Question:** what do all boxes of these two windows show, if the values aren't those of a new codeplug?

**Do:** open the window of Channel VFO A and that of Channel VFO B, enter another value in **every** box, OK. Import nothing into Channel.

**Samples:** 8, and in each both windows, with different values in the two:

- a and b: type D-Digital; every tick set in a, every second one in b; other frequencies, power, TX Permit, Color Code (3 and 15), Slot2, a Scan List, a Receive Group List, an AES code, DMR MODE another one in each;
- c and d: type A-Analog; tones in both directions, Squelch Mode another one in each, an Optional Signal, 25K, Scrambler customize, another PTT ID;
- e: D+A TX D in VFO A and A+D TX A in VFO B; f: the other way round. In both Optional Signal, Squelch Mode and Band Width aren't those of a new codeplug as far as they can be chosen;
- g: nothing is entered in the two windows, but the codeplug has Radio IDs, contacts, DTMF, 2Tone and 5Tone codes and 2Tone decode codes on the lines 3, 6 and 9 only, and none of them on line 1;
- h: as g, but in both windows a record that is there is chosen in each of these boxes; afterwards these records are moved down by one line, to an empty one.

**Look at:** Channel VFO A first in a, c, e and g, Channel VFO B first in the others; then the other one, and then one other channel with the same values, which was made for this.

**Random:** yes, if the window of one of these two lines is among those that are edited.

## 4. Hot keys whose contact isn't on its line any more

**Question:** Digi Call Type showed Off for one key with Group Call and an empty Call Object. Is it so for each such key? What do Person Call and All Call show then, and what with Call Object Off? What do the box and the export have if the empty line isn't between two contacts?

**Do:** import 14 contacts, private calls, group calls and all calls in turn, with at least two empty lines behind each. In the table Hot Key set all 24 keys to Mode Call and Call Type Digital:

- keys 1 to 9: Digi Call Type Group Call, Person Call and All Call, each with three different contacts;
- keys 10 to 12: the same three types with Call Object Off;
- keys 13 to 18: the same three types with a contact that stays where it is, twice;
- keys 19 to 22: Off, Hot Text, Call Tip and State Information, with one of the contacts of the keys 1 to 9;
- keys 23 and 24: Hot Text and State Information with a text whose record is moved to another line afterwards.

Save, open again, then make the lines of the nine contacts empty, and save.

| Samples | The nine contacts |
|---|---|
| a, b | between others. a: one contact is copied and inserted by the menu above all nine. b: each of the nine is moved down by one line |
| c, d | c: the lowest nine of all; each is moved down by one line, the lowest one last. d: the highest nine; each is moved up by one line, the highest one last. What counts most is the first contact of all in c and the last one in d |
| e | as a, but the contact of key 1 stays where it is |
| f | as a, but afterwards another contact is pasted on the old line of key 1, 4 and 7 |

**Look at:** the table Hot Key first; then State Information. The columns of the export behind Call Object count too.

**Random:** yes; the third set had such keys, all between others.

## 5. Zones whose A Channel or B Channel is on an empty line

**Question:** the export has empty cells for A Channel and its frequencies then. What does the window Zone show? This rests on two zones of one sample, and nobody saw the window.

**Do:** import 20 channels with two empty lines behind each, and 6 zones with 5 members each. In each zone choose A Channel and B Channel by hand: in the zones 1 to 3 the same channel for both, in the zones 4 to 6 two different ones. In the zones 2 and 5 the members aren't in ascending order, and the first member isn't the lowest one. Save, open again. Then the line of each chosen channel is made empty in the way that is known to do it: "Move Down" on the empty line in front of the chosen channel, after one channel was inserted further up. If that doesn't give an empty A Channel in the export, import the list of channels again without these lines.

**Samples:** 4. a and b: the chosen channels are between others, with other lines in each. c: the chosen one is the first channel of all in the zones 1 and 4. d: it is the last one of all in the zones 1 and 4.

**Look at:** Zone first, all 6 lines; in a and c from zone 1 on, in b and d from zone 6 on.

**Random:** yes, but seldom: twice in 92 zones of the third set.

## 6. Priority channels of a scan list

As number 5, with 6 scan lists, Priority Channel Select 1+2, and Priority Channel 1 and 2 instead of A Channel and B Channel. The same 4 samples; both fit into one codeplug with number 5.

**Look at:** Scan List, all 6 lines, before any other window; in a second opening of the same file, Zone before Scan List.

**Random:** yes, but seldom.

## 7. Settings of a channel that no sample has together

**Question:** what do the boxes DMR MODE, Color Code and Talk Around(Simplex) show with settings that didn't come together yet?

**Do:** import 200 channels in each sample, with every combination of: Channel Type (4), DMR MODE (0 to 3), Simplex (Off, On), Reverse (Off, On), Talk Around(Simplex) (Off, On); Color Code goes round from 0 to 15, so that each number comes with each DMR MODE and Simplex. Receive and transmit frequency are the same in every second channel.

**Samples:** 2 with other frequencies and another order of the lines. If the import changes a value, one more with the same channels, but Channel Type, DMR MODE and Reverse entered in the window for 16 of them.

**Look at:** Channel first; pictures of at least 64 lines, among them each combination of Channel Type, DMR MODE, Simplex and Reverse, and the Color Codes 0, 2, 4, 5, 7, 8, 10, 12 and 15 with DMR MODE 0 and Simplex Off.

**Random:** yes; random imports have some of them in every sample.

## 8. Contacts: Call Alert with Group Call and All Call

**Question:** what does Call Alert show if the alert that the list has can't be chosen for the type of the call?

**Do:** import into Contact/Talk Groups every combination of Call Type (Private Call, Group Call, All Call) and Call Alert (None, Ring, Online Alert), each three times, and into Digital Contact List every combination of its Call Type and its Call Alert, with Online Reminder too, each three times.

**Samples:** 2, with other numbers and names and another order. In the second one two contacts of each combination are made in the window as Private Call with this alert first; then only the type is changed, with OK.

**Look at:** Contact/Talk Groups first in one, Digital Contact List first in the other; all these lines.

**Random:** yes for imports.

## 9. An All Call in the digital contacts behind a missing line

**Question:** one picture shows such a contact as Group Call with an empty number, though the export has All Call and 16777215. Is it always so, and which missing line is it that counts?

**Do:** import 12 digital contacts, four of them All Calls, on the lines 2, 5, 8 and 11.

**Samples:** 4. a: line 1 is deleted by hand; b: line 7 is deleted; c: line 12 is deleted; d: nothing is deleted, but line 6 isn't in the import. In each one All Call is cut and pasted on line 20.

**Look at:** Digital Contact List first; the four All Calls and one contact in front of and one behind each.

**Random:** yes.

## 10. Single lines and boxes

| Question | Do | Look at | Random |
|---|---|---|---|
| AM Air, line 1, if it was deleted | two samples: import AM Air on the lines 1, 4 and 9, or 1 to 6; delete line 1; in the second sample delete line 3 too | AM Air first, line 1, then the others | yes |
| 5Tone, Information Function Name with Function Option Squelch Off | two samples: on six of the 16 numbers first another option with a name, OK; then only Function Option is changed to Squelch Off, OK. On two others Squelch Off at once | 5Tone first, these numbers | yes, if a number is set twice |
| Hot Key, Content, for a type that has no texts | two samples: on six keys first Hot Text or State Information with a text; then only Digi Call Type is changed to each of the other types | Hot Key first | yes |
| GPS Roaming, Radius in feet, with other numbers | two samples: Distance Unit Inch System, 32 lines each, with Radius 1, 2, 3 and so on in steps of 97 up to the highest that the CPS takes | GPS Roaming first, then its export | yes |

## 11. What would show that a rule is wrong

Some rules rest on few samples. These samples are made to break them, if they are wrong. They are wanted even if number 1 to 6 are made.

1. **An empty cell for each hot key whose contact isn't on its line** (156 keys, all in random codeplugs, all with an inserted contact): two samples in which only the keys 7 and 12 are used and all others are as in a new codeplug; both contacts were made in the window and not imported. In one sample the contacts are moved down, in the other one the list is imported again with both records on other lines.
2. **The columns behind Call Object** in the export of the hot keys follow key 1: one sample with the contact of key 1 on another line now and those of all others in place, one the other way round, one with key 1 on Menu, one with key 1 on Analog and QuickCall 3. The export is what counts.
3. **A line that has another record on it now:** two samples as in number 1 b, in which the chosen lines aren't left empty, but another record is pasted over them, or the record above moves onto them. All windows of number 1, and Hot Key, Zone and Scan List.
4. **Startup Zone A and B with an empty line in front of all zones** rest on one picture that was taken before the file was saved: one sample with only an import of 5 zones, none on line 1, and no window confirmed; look at Power-on first. One more with 4 other zones, in which Power-on is confirmed with Default Startup Channel On and nothing else touched, before saving; look at Power-on first.
5. **Startup Zone, Priority Zone and Roaming Zone** with an empty line: two samples as in number 1 b, but with 40 zones and roaming zones, where the records in front of and behind the empty line aren't the first one of all.
6. **Call Alert None for an All Call with Online Alert** rests on three contacts: number 8.
7. **Boxes that depend on another box of the same line** (Band Width, Optional Signal and Squelch Mode of a channel): number 7, with 32 lines more in which Optional Signal, CTCSS/DCS Decode, CTCSS/DCS Encode and Squelch Mode take every value with each Channel Type and with Reverse Off and On.

**Random:** all of them yes; 2 seldom with key 1 alone.
