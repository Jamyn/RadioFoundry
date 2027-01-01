<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 The RadioFoundry Authors -->

# Open samples that are still wanted, fourth text

This is the state after the samples `asked5-*`. What they and `asked4-*` answer isn't here any more. **Nothing in this list is needed to read a codeplug:** every case here is one that the reader names as unknown. Each is here because a codeplug with random values and edited lists can come into it. "Random" says how often.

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
