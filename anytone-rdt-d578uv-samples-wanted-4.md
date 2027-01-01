<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 The RadioFoundry Authors -->

# Open samples that are still wanted, fourth text

This is the state after the samples `allcall-*`. What they, `asked4-*` and `asked5-*` answer isn't here any more. **Nothing in this list is needed to read a codeplug:** every case here is one that the reader names as unknown. Each is here because a codeplug with random values and edited lists can come into it. "Random" says how often.

What isn't asked for, because nothing suggests that a codeplug can have it: a box that names a zone, a Radio ID, a scan list, a receive group list or a code of DTMF, 2Tone or 5Tone whose line is empty, in the places that no sample has. In `asked5-1-*` and `asked5-3-*` the CPS chose another line by itself in each of these cases.

**For every sample**

- What counts is what the CPS shows after the file was saved and opened again: all exports, and a picture of each window that is named, taken before any key and any click in it.
- Two samples for each number, with other lines, names and values, unless it says something else.
- If the CPS refuses something, or changes a choice by itself, that is an answer.

## 1. Hot keys: the contact on the line has another type now

**Question:** what does Digi Call Type show for Group Call and Person Call with a contact that is an All Call now, and for All Call with a contact that is a Private Call now?

**Do:** import contacts of all three types. In the table Hot Key set nine keys to Mode Call and Call Type Digital, three each with Group Call, Person Call and All Call, each with a contact of this type. Save, open again. Then change the Call Type of the nine contacts in their windows, or, if the CPS refuses that, move other contacts onto their lines with Move Up and Move Down: an All Call for the first six, a Private Call for the last three. Save.

**Look at:** Hot Key first, then Contact/Talk Groups.

**Random:** yes, whenever contacts are inserted or moved.

## 2. Hot keys: the text isn't there, in front of all others or behind them

**Question:** Content shows Off if the chosen text is gone and there are texts on both sides of its line. Is it so at the ends too, and with no text left?

**Do:** import Prefabricated SMS on the lines 3, 5, 8 and 11, and fill State Information on the lines 2, 6 and 9. Four keys with Hot Text and State Information: one of each with the first text of all, one of each with the last one. Save, open again. Then import Prefabricated SMS again without the lines 3 and 11, and empty the lines 2 and 9 of State Information. In a third sample empty both lists.

**Look at:** Hot Key first, tab Hot Key, then the other two tabs.

**Random:** yes, if texts are deleted after they were chosen.

## 3. Report Channel: a channel behind all those that are offered

**Question:** the boxes show Current Channel for a channel that isn't digital any more. But for one picture of Report Channel 2, there was always something behind it that the box offers.

**Do:** set Channel Type to A-Analog in the windows of Channel VFO A and B. Import twelve channels, all digital but two. Choose the last eight digital ones in Report Channel 1 to 8. Save, open again, change all eight to A-Analog in their windows. Save. In a third sample change all channels that are left to A-Analog too.

**Look at:** APRS first, then the two windows of the VFO.

**Random:** yes, if both VFO windows are edited.

## 4. Zone: B Channel with an empty line in front of all channels

**Question:** it shows the first member that is there. In all samples this was also the next member behind the missing one in the list of members. Which of the two is it?

**Do:** import channels, none on line 1, and two zones. The members of each aren't in the order of their lines, and the channel with the lowest line of all is neither the first nor the last of them: for example 30, 4, 12, 21, where 4 is the first channel of all. Choose this one as B Channel in the window Zone and another one as A Channel. Save, open again, then move this channel away from its line with Move Down. Save.

**Look at:** Zone first.

**Random:** seldom.

## 5. Zone and Scan List: a chosen channel that is no member

**Question:** what do A Channel, B Channel, Priority Channel 1 and Priority Channel 2 show if they name a channel that is there, but not among the members?

**Do:** import zones and scan lists whose row names such a channel in these columns. If the CPS refuses it or takes another one, that is the answer.

**Look at:** Zone first, then Scan List.

**Random:** only if an import can do it.

## 6. Scan List: Priority Channel 2 with an empty line in front of all channels

**Do:** import channels, the first one on line 1 and the next one on line 4, and a scan list with both and three more. Choose the channel of line 1 as Priority Channel 2, Priority Channel Select 1+2. Save, open again, delete channel 1. Save.

**Look at:** Scan List first.

**Random:** yes; for Priority Channel 1 three samples have it.

## 7. The windows of Channel VFO A and B

**Question:** some boxes of these two windows were seen with few values only. Do they follow the other channels?

**Do:** in both windows, with other values in each: Digital Encryption with two of its numbers (Encryption Type Common), AES Digital Encryption with a line that has a number, Custom Scrambler with three other values, TX Interrupt High priority, DMR MODE Repeater, Reverse ticked by an import together with Talk Around(Simplex), Color Code 15 with DCDM/Double Slot and with DCDM TS split, Optional Signal and 25K with D+A TX D and A+D TX A as far as they can be chosen.

**Samples:** four. **Look at:** the two windows first, then a channel with the same values.

**Random:** yes, if these two lines are edited.

## 8. Several contacts with the number 16777215

**Question:** an All Call shows as `Group Call` if another All Call in Contact/Talk Groups has the number 16777215. What if two of them have it, or one that is no All Call, or only contacts of Digital Contact List?

**Do:** for every sample import eight contacts into Contact/Talk Groups and eight into Digital Contact List, of all three types and with all three alerts. Two or three of each list are All Calls with other numbers than 16777215. Then, in two samples each, with other lines:

- **a, b:** Contact/Talk Groups without that number. Choose All Call by hand for one contact of Digital Contact List, in a on a line behind the other All Calls, in b on one in front of them.
- **c, d:** the import of Contact/Talk Groups has two All Calls with 16777215, in d three.
- **e, f:** it has a Private Call with 16777215 in e, and a Group Call with it in f, and no All Call with it.
- **g, h:** the same as e and f, and an All Call with 16777215 on a line behind it.

If the import refuses or changes one of these, that is the answer.

**Look at:** the windows of all All Calls and of all contacts with 16777215; Contact/Talk Groups first in one sample of each pair, Digital Contact List first in the other one.

**Random:** a and b yes, whenever a list has an imported All Call and another contact is made one by hand. The others only if the import itself has the number in these lines: by hand each list takes one All Call.

## 9. Contact/Talk Groups: an All Call beside another one

**Question:** only one contact of this list was seen that shows as `Group Call` although it is an All Call, and its Call Alert was `None`. Is it the same on other lines and with other alerts? And what does a hot key show that names such a contact?

**Do:** import eight contacts into Contact/Talk Groups: six All Calls with numbers of their own, two with each alert, on lines in front of and behind a seventh contact. Choose All Call by hand in the window of the seventh. In the table Hot Key set keys to Mode Call and Call Type Digital, each with one of the six contacts, with Group Call, Person Call, All Call and Hot Text. Save. In the second sample make one of the six by Copy and Paste of an All Call instead of an import.

**Look at:** Hot Key first, then Contact/Talk Groups.

**Random:** yes, whenever Contact/Talk Groups has an imported All Call and another contact of it is made one by hand, or an All Call is copied.

## 10. Friend List: a friend that is no Private Call

**Question:** what does TG/DMR ID of Friend List show for a Group Call and for an All Call?

**Do:** import six contacts into Digital Contact List, two of each type, and add all of them to Friend List. If the CPS doesn't offer some of them, or doesn't keep them, that is the answer. In the second sample add six Private Calls first, and then change four of them to Group Call and All Call in their windows. Save.

**Look at:** Friend List first, then Digital Contact List.

**Random:** yes, if the type of a contact is changed after it became a friend.
