<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 The RadioFoundry Authors -->

# Open samples that are still wanted, second text

The most important ones come first. Names of windows, lists and fields are those of the survey; `new` is the baseline. "Line" is the line number that the CPS shows. All of this is about edits after a choice was made, in lists whose first lines are empty.

For every sample:

- What counts is what the CPS shows after the file was saved and opened again: all exports, and every window that is named under the number, opened once without changing anything and without OK.
- For a field whose choices come from another list, the **text** that the opened window shows is wanted, not only which entry of the drop-down it is. An empty box is an answer too.
- Records that are chosen from a list have names, numbers and frequencies that all differ, so that each can be recognised in every window and export.
- If the CPS refuses something or offers less than is asked for here, that is an answer. The rest of the sample is still wanted.

**The codeplug for all numbers:** from `new`, import

- Channel: digital channels on lines 11 to 30, all with another name;
- Zone, Roaming Zone, FM and Radio ID List: records on lines 3, 5, 8 and 12 only. Each zone has 4 channels, each roaming zone 3 roaming channels, and none shares a member with another one;
- Contact/Talk Groups: group calls on lines 3, 5, 8 and 12, and one more on line 14;
- Roaming Channel: lines 21 to 32;
- Scan List and Receive Group Call List: one record on line 4.

The import replaces each list, so lines 1 and 2 of all of them are empty, and they stay empty. If the CPS puts something on line 1 by itself, delete it; if it can't be deleted, that is an answer.

## 1. The chosen record is deleted, and line 1 of its list is empty

**Question:** what does the CPS show for each of the fields below when the record that was chosen in it is deleted, and the list has no line 1?

**Do:** choose, in the windows:

- Optional Setting, Work Mode: MEM Zone(A) the zone of line 8, MEM Zone(B) the one of line 12;
- Optional Setting, Other: Priority Zone A line 8, Priority Zone B line 12;
- Optional Setting, Power-on: Default Startup Channel On, Startup Zone A line 8, Startup Zone B line 12, Startup Channel A the second channel of its zone, Startup Channel B the last one of its zone;
- Optional Setting, Auto repeater: Roaming Zone line 8;
- Optional Setting, AM/FM: AM/FM Function FM, FM VFO/MEM MEM, FM Work Channel the FM channel of line 8;
- Channel, on channel 11: Contact and Radio ID of line 8; on channel 12: of line 12.

Save, open again, then edit Zone, Roaming Zone, FM, Radio ID List and Contact/Talk Groups. The same edit is made in all five.

**Samples:** 4. One codeplug holds all of these fields.

- a: delete line 8
- b: cut line 8 and paste it on line 40
- c: delete lines 8 and 12
- d: delete line 3, then line 8 (so that line 5 is the first one)

**Look at:** the five windows of Optional Setting, and Channel on channels 11 and 12.

## 2. A zone loses channels after Startup Channel, A Channel and B Channel were chosen

**Question:** what does the CPS show for these fields when the zone has fewer channels afterwards?

**Do:** the codeplug above. Startup Zone A is the zone of line 5, Startup Zone B the one of line 8, Default Startup Channel is On. Save, open again, then delete the channels in the list of channels, but in e and f as said there.

**Samples:** 6. Startup Channel A and the A Channel of its zone are the same channel, and so are Startup Channel B and the B Channel of its zone.

| Sample | Channel chosen in zone A | Channel chosen in zone B | What is deleted |
|---|---|---|---|
| a | the last (fourth) | the third | the first channel of both zones |
| b | the last | the third | the channel that was chosen |
| c | the last | the second | the first two channels of both zones |
| d | the third | the first | the second channel of zone A, the last of zone B |
| e | the last | the third | nothing in the list of channels: the first channel is taken out of both zones in the window Zone, with OK |
| f | the last | the third | the two zones themselves; before that, the zone of line 3 gets only one channel instead of four |

**Look at:** Optional Setting, Power-on, and the window Zone on lines 3, 5 and 8.

## 3. The only member of a list is deleted

**Question:** what do the lists, and the fields that name them, show when a zone, a scan list, a receive group or a roaming zone loses its only member?

**Do:** the codeplug above, but the zone of line 5, the scan list, the receive group and the roaming zone of line 5 have only one member each. Choose the zone of line 5 as Startup Zone A with this channel as Startup Channel A, as Priority Zone A and as MEM Zone(A), the roaming zone in Auto repeater, and the scan list and the receive group on channels 20 and 21. Save, open again, then delete the member in its own list.

**Samples:** 3.

- a: the member of the zone and the scan list (one channel, the same in both)
- b: the member of the receive group and the one of the roaming zone
- c: all of them

**Look at:** the windows Zone, Scan List, Receive Group Call List and Roaming Zone of these records, the windows of Optional Setting that were used, and Channel on channels 20 and 21.

## 4. Everything above in a codeplug that is edited at random

**Question:** does the answer of numbers 1 to 3 also hold when many edits follow each other?

**Do:** the codeplug above with every field of numbers 1 and 2 set, then ten edits in a row, each in one of Channel, Zone, Scan List, Receive Group Call List, Roaming Channel, Roaming Zone, FM, AM Air, Radio ID List and Contact/Talk Groups: at least three records that are chosen in a field, or are members of a chosen zone, are deleted; one is cut and pasted on a line behind all others; one channel is copied and inserted in front of the channels that are used.

**Samples:** 4, with other records and edits in each. After the edits, all windows of Optional Setting that were used are opened, and Channel, Zone and Scan List on three lines each.
