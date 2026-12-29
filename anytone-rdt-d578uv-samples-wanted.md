<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 The RadioFoundry Authors -->

# Open samples that are still wanted

The most important ones come first. `new` and `filled` are the two baselines. Names of windows, lists and fields are those of the survey. "Line" is the line number that the CPS shows.

For every sample:

- What counts is what the CPS shows after the file was saved and opened again: all exports, and every window that was used.
- For a field whose choices come from another list (scan lists, zones, contacts and so on), the **text** that the opened window shows is wanted, not only which entry of the drop-down it is. An empty box is an answer too.
- Records that are chosen from a list have names, numbers and frequencies that all differ, so that each can be recognised in every window and export.
- If the CPS refuses something or offers less than is asked for here, that is an answer. The rest of the sample is still wanted.

## 1. Choosing from lists in which lines are missing

**Question:** what does the CPS show for each of the fields below when lines in front of the chosen one, and between the chosen ones, are missing?

**Do:** from `filled`, import Zone, Scan List, Receive Group Call List and Roaming Zone with 9 lines each (scan lists without priority channels). Then delete lines 1, 2 and 5 of each of the four lists. Only then choose, in the windows:

- Channel: Scan List and Receive Group List, on four channels;
- Optional Setting, Other: Priority Zone A and Priority Zone B;
- Optional Setting, Power-on: Default Startup Channel On, Startup Zone A and B, Startup Channel A and B;
- Optional Setting, Work Mode: Display mode Frequency, MEM Zone(A) and MEM Zone(B);
- Optional Setting, Auto repeater: Roaming Zone.

**Samples:** 3. One codeplug holds all of these fields.

| Sample | The A fields, Roaming Zone, channels 1 and 2 | The B fields, channels 3 and 4 | Startup Channel A / B |
|---|---|---|---|
| a | the record of line 3 | the record of line 9 | first / last channel of the zone |
| b | line 4 | line 6 | second channel of the zone / VFO |
| c | line 8 | line 7 | last / second channel of the zone |

## 2. Deleting or moving lines after they were chosen

**Question:** what does the CPS show for the fields of number 1 when the list changes after the choice was made?

**Do:** the codeplug of number 1, but with all 9 lines there while the choices are made: the A fields, Roaming Zone and channels 1 and 2 on line 4, the B fields and channels 3 and 4 on line 7. Save, open again, then edit the four lists.

**Samples:** 5. In each, the same edit is made in all four lists; one codeplug holds them all.

- a: delete lines 1 and 2
- b: delete line 4
- c: delete lines 4 and 7
- d: cut line 4 and paste it on line 40
- e: copy line 4 to line 40, then delete line 4

After b and c, open the windows of Optional Setting and Channel once without changing anything and without OK, so that the pictures show what stands there.

## 3. Deleting a record that something else uses

**Question:** what does the CPS show, in the window and in the export, for a field whose chosen record was deleted, and for the same field when only a line above it was deleted?

**Do:** from `filled`, with enough lines added that at least four stay in each list. First set the fields, save and open again, then delete.

**Samples:** 14, two for each row: (a) the chosen record is deleted, (b) only the line above it. One list in each sample, since the lists use each other.

| List in which is deleted | Fields that are set to a record of it before |
|---|---|
| Channel | Scan List: Priority Channel 1 and Priority Channel 2 (Priority Channel Select with both; two scan lists, each with another one of the two on the deleted channel). Zone: A Channel and B Channel. Optional Setting: Startup Channel A. Alarm Setting: Analog Emergency Channel, Digital Emergency Channel. APRS: Report Channel 1 and 5. The deleted channels are an analog and a digital one |
| Contact/Talk Groups | Channel: Contact. Receive Group Call List: members. Hot Key: Call Object of a digital call on two keys |
| Radio ID List | Channel: Radio ID |
| Roaming Channel | Roaming Zone: members, the deleted one in the middle |
| Digital Contact List | Friend List: four contacts, the deleted one second |
| FM | Optional Setting, AM/FM: FM Work Channel |
| AM Air | Optional Setting, AM/FM: AM Work Channel |

## 4. Many hot keys in one codeplug

**Question:** what does the CPS show and export for each hot key when several of them are set, and when the first one is set or not?

**Do:** from `filled`, with contacts added by import so that there is a Private Call, a Group Call and an All Call contact among the first ten lines, and a contact on line 300. Set the lines of the table Hot Key in the window Hot Key.

**Samples:** 5, all with different values.

- a: all 24 keys, alternating between Mode Menu (each choice of Menu at least once), an analog call and a digital call. The first key is a digital call to a group contact.
- b: the same with everything shifted by one key; the first key is an analog call.
- c: only keys 2, 5, 6 and 24, all digital calls to different contacts, one of them the contact of line 300. The first key isn't touched.
- d: ten keys with digital calls: for a private contact, for a group contact and for the All Call contact **every** choice that Digi Call Type offers, each on a key of its own, and where Content has choices, not the first one.
- e: Menu "Radio Set" on keys 1, 2 and 24.

In a and b there should be channels on lines 1 to 24, with contacts of all three call types.

State Information can be filled in the same codeplugs; it doesn't get in the way.

## 5. AES and ARC4 lines that are chosen in a channel

**Question:** what does Channel show and offer for AES Digital Encryption and ARC4 Encryption Code when the numbers aren't 1, 2, 3 in the order of the lines?

**Do:** from `new`, with six channels. Set the lines in the windows AES Encryption Code and ARC4 Encryption Code, then choose in the window of each channel. Optional Setting, Other: Encryption Type Extend Encryption. Extend Encryption Type is AES on three channels and ARC4 on the other three.

**Samples:** 4. AES and ARC4 can be in the same codeplug.

| Sample | AES lines -> Encryption Id | ARC4 lines -> No. |
|---|---|---|
| a | 1 -> 20, 2 -> 10, 3 -> 30 | the same |
| b | 1 -> 3, 2 -> 1, 3 -> 2 | the same |
| c | only 2 -> 200, 5 -> 7, 9 -> 5 | the same |
| d | as a; after the choice was made and saved, the Encryption Id of line 1 is changed to 77 | the No. of line 1 to 77 |

On the three channels of each kind each of the three lines is chosen once.

One more sample, from `filled`: Encryption Type Common, Digital Encryption 1, 17 and 32 on three channels, save; then Encryption Type Extend Encryption, save. What do the channel windows show for Digital Encryption, and what is exported?

## 6. DTMF codes, offset frequencies and report channels with gaps

**Question:** what do the fields below show when lines in front of the chosen one are empty?

**Do:** each of the three groups is independent of the others; one codeplug can hold all of them.

- DTMF Setting: from `new`, type only M2, M5 and M16, with different codes. Alarm Setting: Analog Emergency Alarm Both, Analog ENI Type Select DTMF, Analog Emergency ID.
- Auto Repeater Offset Frequencys: set only lines 2, 3 and, if the list has them, 5 and 9, to 0.6, 5, 1.6 and 7.6 MHz. Optional Setting, Auto repeater: Auto Repeater(UHF) and Auto Repeater(VHF).
- Channel: channels on lines 2, 3, 7, 12, 300, 1000 and 4000, with both channel types among them. APRS: Report Channel 1 to 8. Alarm Setting: Analog Emergency Channel and Digital Emergency Channel.

**Samples:** 3, with other choices in each. Over the three samples each DTMF code and each offset is chosen at least once, and every one of the eight report channels is set to three different entries; Current Channel, Channel VFO A and Channel VFO B are among them.

## 7. VFO Scan frequencies that aren't round

**Question:** what does Optional Setting, VFO Scan show for frequencies that use all five decimals?

**Do:** from `new`, tab VFO Scan, all four frequencies in one sample.

**Samples:** 4, all different.

| Sample | Start Freq(UHF) | End Freq(UHF) | Start Freq(VHF) | End Freq(VHF) |
|---|---|---|---|---|
| a | 410.01255 | 459.99995 | 136.00625 | 152.00005 |
| b | 425.12345 | 471.38751 | 145.98765 | 173.99995 |
| c | 400.00001 | 440.00006 | 149.99999 | 160.01875 |
| d | 434.99999 | 479.99994 | 140.00004 | 169.98754 |

## 8. Everything at once

**Question:** does each field still show what it shows when it is set alone, if every field of every window is set, and also those that are greyed out by another one?

**Do:** random valid values in every field of every window and every table inside a window. Lists with random numbers of records on random lines with gaps, and random choices among them. Fields that need another setting are set first with the setting they need; then, in half of the cases, that other setting is changed so that they become grey.

**Samples:** 8, with values that are made for these samples only, all different: 5 in Commercial Europe Mode, 1 in Amateur Europe Mode:000003, 1 in Commercial Mode:000008, 1 with Tool, Channel Talker Alias Operation, All Checked at the end. Three of the eight are opened again afterwards and get eight edits: records deleted, cut and pasted, inserted, moved, and one copied to a far line.

The frequency mode is chosen first, since that clears the frequencies. These samples can't be put together with other numbers.

## 9. Altitude of APRS in feet and in meters

**Question:** what does Aprs Alt Data show for each unit after the file was opened again?

**Do:** from `new`, window APRS, Aprs Alt Data unit and Aprs Alt Data.

**Samples:** 9.

- Meter with 1, 2, 5, 100, 1000, 3047 and 9999, each in a sample of its own
- Feet with 1000, saved, then the unit alone is changed to Meter
- Meter with 1000, saved, then the unit alone is changed to Feet

If the CPS changes the number as soon as the unit is chosen, both numbers are wanted.

## 10. Long keys whose short key is "Alarm" or "Monitor"

**Question:** what does the grey Long Key show, and what does it show when it can be used again?

**Do:** Optional Setting, tabs Key Function and BT. All buttons can be in one codeplug, each with another choice for its long key. First the long keys are chosen and saved. Then the short keys are set.

**Samples:** 3.

- a: from `filled`: long keys chosen; in a second visit half of the short keys to Alarm, the others to Monitor
- b: as a, then in a third visit all short keys to Off
- c: from `new`: long keys never touched, all short keys to Alarm

For the greyed boxes, the text that they show is wanted, not only that they are grey.

## 11. Busy Lock/TX Permit with each Channel Type

**Question:** what do the window and the export show for each choice of Busy Lock/TX Permit with each Channel Type, and after the type is changed?

**Do:** from `new`, in the window Channel (not by import, which turns some of the names into others).

**Samples:** 2. All channels of a sample are in one codeplug.

- a: one channel for each Channel Type and each choice that the drop-down offers for it (A-Analog, D-Digital, A+D TX A, D+A TX D)
- b: the channels of a, then Channel Type changed: A-Analog and D-Digital change places, and so do A+D TX A and D+A TX D. Busy Lock/TX Permit isn't touched

## 12. All standards in the table of 5Tone Encode

**Question:** what does the export show for each Encode Standard?

**Do:** from `new`, 15 lines in the encode table of 5Tone Setting, each with another one of the 15 standards, another time of the tone, and another ID and name.

**Samples:** 2: one filled in the window, one by import, with the standards in another order. This fits into one codeplug with number 13 and number 15.

## 13. The decode table of 2Tone

**Question:** what does the decode table show for each line and each choice?

**Do:** from `new`, 2Tone Setting, second tab: 1st tone, 2nd tone, response and name.

**Samples:** 3, all values different.

- a: every line of the table filled; tones from the lowest to the highest that the window takes, one of them with a decimal; all three responses
- b: lines 2, 5 and the last one only; line 5 without a 2nd tone, the last one without a name. A name is only kept with a tone, so each line has a 1st tone
- c: the codeplug of a, then lines 1 and 3 emptied in a second visit

## 14. The third line of Analog Quick Call

**Question:** what do the window Hot Key and its export show for line 3 of Analog Quick Call?

**Do:** from `filled`, chosen in the window, since the import doesn't take it.

**Samples:** 4: line 3 alone with DTMF, with 2Tone and with 5Tone, each with another Call ID that isn't the first; and all four lines set, each with another Operation Type or Call ID. Number 4 can be in the same codeplugs.

## 15. Texts that fill their box, and one letter less

**Question:** what does the CPS show for these texts at their full length?

**Do:** type as many letters as the box takes, and in a second sample one less. Every text is different.

- DTMF Setting: Remotely Kill and Remotely Stun, 16 and 15 letters
- 5Tone Setting, encode table: Encode ID and Name
- 2Tone Setting, encode table: Name; decode table: Name
- Hot Key, State Information: lines 1, 2 and 32
- 5Tone Setting: Information Function Name and Information ID, on two records

**Samples:** 3: all of them full; all of them one letter less; and full and short ones mixed from line to line. If a list takes longer texts by import than in the window, a fourth sample with these.

In every sample the line behind a full text is filled too.

## 16. Texts that were only set a few times

**Question:** what does the CPS show for these texts at other lengths, all together?

**Do:** from `new`, all in one codeplug:

- 5Tone Setting: Self ID, BOT Encode ID, EOT Encode ID, and all 16 records of Information ID NO. with ID, option, response and name (record 16 with "Remotely Wake Up")
- DTMF Setting: DTMF Self ID, PTT ID Starting(BOT), PTT ID Ending(EOT)
- APRS: TOCALL, Your Call Sign, APRS Symbol Table, APRS Map Icon
- Optional Setting, Power-on: both lines of Power-on Display, Power-on Password Char

**Samples:** 4, all values different: one letter each; about half of the length; one letter less than full; and every second of the texts empty, the others full. Avoid a digit directly repeated in the IDs of 5Tone, but have it in one of them.

## 17. "All Call" in Digital Contact List 1

**Question:** what does the CPS show and export for a digital contact with Call Type All Call?

**Do:** from `new`. No other All Call contact in Digital Contact List 1 and none in Contact/Talk Groups. Three contacts, the second one All Call, with each choice of Call Alert that is offered.

**Samples:** 2: one set in the window, one by import.

## 18. Friend List with more contacts

**Question:** which contacts does Friend List show, in which order, and what does Digital Contact List 1 export for Call Alert of those contacts and of the others?

**Do:** ten digital contacts on lines with gaps between them, all three choices of Call Alert among them; six of them added to Friend List, not in the order of the lines.

**Samples:** 3: as described; then the second and the last friend taken out with Del; then the first sample with Call Alert of two friends changed. All values differ from those in number 3.

## 19. Columns of the APRS import that no field shows

**Question:** what does the CPS export after an import in which one of these columns has another value?

**Do:** from `filled`, export APRS and import the same file with a single change.

**Samples:** 6.

- a: nothing changed
- b: APRS TG 12345
- c: Call Type 1, and once 2 (two samples)
- d: Transmission Frequency [MHz] 144.8
- e: the column without a name between Transmit Power and Receive Filter1: 1

And if one of b to e comes back changed: which field of the window APRS looks different from sample a?

## What can share a codeplug

- 4, 14 and State Information of 15
- 12, 13 and the encode tables of 15
- 16 and 7
- 5 and 9: only the one sample from `filled` of number 5 stands alone
- 1, 2, 3 and 8 should stay alone. In 2 and 3 the edits are the question, and any other change would get in their way
