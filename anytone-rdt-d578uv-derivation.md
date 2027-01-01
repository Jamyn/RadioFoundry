<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 The RadioFoundry Authors -->

# How the format of the .rdt files was found

The only sources are the files of the bundle and general knowledge about number formats and character sets. This text goes through the questions in the order in which they were asked. `anytone-rdt-d578uv-analyse.py` does the same steps again from nothing but the samples; the names of parts (n58 ...) are those of `anytone-rdt-d578uv-layout.md`.

It was done in fourteen rounds. The first one had the samples of the plan. It left questions open (`anytone-rdt-d578uv-samples-wanted.md`), and 89 more open samples were made for them, `wanted-*`. What was open then is in `anytone-rdt-d578uv-samples-wanted-2.md`, and 17 last samples were made for that, `wanted2-*`. In the fourth round there were no new samples, but another check of the open ones, which found differences between the reader and the pictures. In the fifth round the fourth result was tried on a first set of samples that had been held back, `random-*` and `edited-*`; since then they are open samples. In the sixth round there were no new samples, but a second list of differences and a rule for pictures that don't count. In the seventh round the samples `tick-*` came, with pictures of windows before any key. In the eighth the samples `long-*` came, with up to 500,000 digital contacts. In the ninth the samples `wanted3-*` came, with friends in far lines and with channels of every type. In the tenth the samples `rehearsal3-*` and `zonebox-*` came, and a list of cases that no picture shows. In the eleventh the second and the third set of held-back samples were opened, `fresh-*` and `third-*`, with a list of the wrong values of the third. Other sets are held back, and of their files and values nothing is known here. Sections 1 to 8 are the state after the tenth round, and the numbers of samples in them too; **where an older section says something else than a later one, the later one counts.** Section 9 says what the samples of the second round confirmed, and what they showed to be wrong or too narrow in the first result; section 10 says the same of the third round and the second result, section 11 what was wrong in the third result, section 12 what the first set showed about the fourth, section 13 what was corrected in the fifth, section 14 what was corrected in the sixth, section 15 what the long lists changed in the seventh, section 16 what was wrong or open in the eighth, section 17 what was open in the ninth or given without a picture, and section 18 what the third set showed about the tenth. In the twelfth, 109 samples were read that somebody else had asked for, `asked4-*`, and what they show against the eleventh is in section 19. In the thirteenth, 85 more were read, `asked5-*`; what they show, and what stays unknown after them, is in section 20. In the fourteenth, eleven more were read about one question, when an All Call shows as a group call: section 21.

## 1. What kind of file is it?

*Question:* are there fixed positions? *Samples:* the two baselines, and every `single-*` sample against the baseline that it was made from.

- Nearly every setting changes one byte of its own, or two or four. Nothing else changes with it, so there is no checksum.
- As soon as a text or a list gets longer, all that is behind it moves. So the file is a row of parts, and the parts have to be read one after the other.
- Four bytes near the beginning always go with the size of the file: they are the size less 14. This is the first thing that the analysis has to find: in every pair of files of another size, the first difference is there.

*How the analysis finds the parts:* all samples are read side by side from the left. At the first place where samples whose size differs from that of their baseline differ, something of variable length must begin. Every general kind is tried there: a text closed by 0, a text with its length in front or with a greatest length, a list with a number of records in one or two bytes (and records of one or more bytes, with texts, with members), a list with its size in bytes, letters packed into fewer than 8 bits, a switch byte with something optional behind it. One is taken only if behind it the samples are the same again as their baselines, and if the numbers of records fit the records of the samples. At the end every sample has to be read to its last byte.

*Tried, and wrong:*

- The first "text" that was found was the size field. It got a kind of its own (a number that covers the rest of the file).
- "Texts are closed by a 0" fails for texts that fill their box: the GPS template with 32 letters has no 0. This differs from text to text. Group names of 16 letters have the 0, channel names of 16 letters don't. So for each text the samples with the longest text decide. For some texts no sample had the full length before `wanted-15-*`.
- With 100 letters as the limit of a message without the 0 all files were still read to their exact end, and yet the messages were wrong. Since then the line numbers of the records also have to go up.
- The switch before the hot keys can't be told from a list of 0 or 1 records in most samples; the hot key samples of other keys (`cell-hotkey-*`) settle it, since the record has the number of the key.
- Names of the AM Air list are behind the list, 16 bytes for each record. The CPS gives line n the n-th name, not the name of the n-th record (`edit-am-*`).
- With samples that set many things at once (`wanted-08-*`) the analysis lost its way: too much differs at the same place. It now asks the samples that set few things first, and the others only have to agree.
- Contacts: letters of 7 bits, the lowest bits first; found because the texts of a contact take 7/8 of the bytes that they should (`text-contact-Name-*`, `text-digital-*`).

## 2. Which byte belongs to which setting?

*Question:* where is the setting, and which code is which choice? *Samples:* `single-*` (one setting changed, on both baselines), `sweep-*` (all choices of many settings at once), `needed-*` (settings that need another one), `number-*`, `cell-*`.

A place is taken if

1. in each sample where the setting is the only one that was set and the file changed, the place changed;
2. its code follows the value in all samples that set the setting, without an exception;
3. it stays as in the baseline in the samples that didn't open its window, and, less strictly, in those that did.

If more than one place remains, the setting isn't sure.

*Tried, and wrong:*

- Without rule 3, settings with two choices fit in dozens of places, because in the sweeps many of them go up and down together.
- Counting how often a place changes put all switches on single bits of bytes that hold more. Rule 1 was put in front for that.
- `OK` in a window also writes settings that weren't touched: Long Key P1 and PA have codes in a new codeplug that no choice has (10 and 16), two hold times and the two 5Tone times have 0. What the window shows for them is in the pictures of the untouched windows (`...-entered-0.png`): Off, Off, 1s, 1s, 70, 70. The first `OK` writes the usual codes. DTMF "PTT ID" has 10 in a new codeplug and is shown as not ticked.
- Two samples say something else in the record than in the export (`sweep-windows-*` Color Code; a tone typed into the wrong box). The export was believed, since the plan says so; the bytes fit it.
- The "Call Type" of contacts was first found with one bit only, because the samples of the window have two of the three choices. The export has all three, and showed the second bit. Since then the self-test looks for two values in the window with one in the export and the other way round.

## 3. What do numbers mean?

*Samples:* `number-*` for the limits, `column-*` for the exports, `pair-*` for settings that affect each other.

- Frequencies of channels are in units of 10 Hz. The transmit frequency is a sign and an offset. Tones: a kind, then the number of the tone in the list, or the DCS code with 512 added for inverted ones.
- VFO scan frequencies have 41002499 for 410.02500: the CPS puts them through a number with about 7 figures and cuts off. The window shows 7 figures. A frequency typed with 8 figures (`wanted-07-*`) is rounded to 7 before it is stored: 410.01255 comes back as 410.01250. So the CPS doesn't write a number with more, and the reader gives such a number as unknown.
- The altitude of the APRS window is in feet, also if the unit is Meter. The window shows the metres rounded: 1000 feet and Meter show 305 (`wanted-09-*`, `pair-36-*`). In the same way the radius of a GPS Roaming line is in metres, and the window shows feet with "Inch System" (pictures of `wanted-08-*`; the export always has the metres).
- "Busy Lock/TX Permit" has other texts for each channel type. All four types were seen with all choices that the CPS offers (`wanted-11-*`): three for A-Analog and A+D TX A, whose fourth code is `Off` again, four for the others.
- The 15 standards of 5Tone encode were all seen (`wanted-12-*`), with the numbers of the same list in the 5Tone window.
- Numbers of which only two values were ever seen (the APRS columns "APRS TG" and "Transmission Frequency [MHz]", which no window shows) may be longer than the bytes in which they were seen to change. If the zero bytes behind them aren't zero, the reader says unknown.

## 4. What does a reference hold: a line number, a count, or a name?

*Question:* after lines 1 and 2 of a list are deleted, does a reference hold 2 (the line) or 0 (how many lines are above)? *Samples:* `edit-*`, `records-*-gaps`.

- It is the line number, less 1 or not, for channels, contacts, radio IDs, roaming channels, the zones of the two VFOs, FM, AM and ARC4 lines. Samples with gaps show it.
- The same for scan lists and receive groups of a channel, roaming zone, offsets of the auto repeater, priority and startup zones, and the DTMF and 5Tone codes of the emergency alarm. The first round had no sample with a gap in front of a line in use there and took it over; `wanted-01-*`, `-02-*` and `-06-*` show it.
- The keys that a channel names, "AES Digital Encryption" and "ARC4 Encryption Code": the line of the key, not its number. The window shows the number that stands on that line, also if it is changed later (`wanted-05-*`), and `Off` for an ARC4 line on which no number was chosen. The export has the line.
- Startup Channel holds the number of the member in the zone, not of the channel.
- FM Work Channel, AM Work Channel and Analog Emergency ID show the number of the line, not a name (pictures). Which list the Emergency ID means depends on Analog ENI Type Select; with "None" the box is empty.
- Friend List holds the line in the digital contact list, not the ID. The window sorts by the name. An alert "Online Alert" of a contact in that list is exported as "Online Reminder".
- What a box shows if the file names a line that doesn't exist (any more). The texts in the records of `wanted2-*` say it for the lists of zones and roaming zones: Priority Zone, Startup Zone, Roaming Zone and MEM Zone(A) show the first line that is there (line 3 or 5 in these samples, so it isn't line 1). Startup Channel shows the member with the same number in that first zone, and `VFO` if the zone has fewer members. Pictures of `wanted-02-*`, `-03-*`, `-08-*` and of the baseline `filled` say it for the others: each Report Channel shows `Current Channel`, also for a line with an analog channel; Analog Emergency Channel shows the first channel that is offered (seen in one state only, section 16). In the exports the Scan List of a channel is `None` then, and the B Channel of a zone is empty. Section 11 has the boxes for which other pictures show it. For all other references no sample shows it, and the reader says unknown.
- When a record is deleted, the CPS changes some fields that name it in the file itself: `None` for Scan List and Receive Group List, `Off` for a priority channel or a hot key, the first line that is there for Contact, Radio ID, MEM Zone and FM Work Channel, and the first channel that is offered for the two Emergency Channels. So these name a missing line only if it was never there, or went with its last member.
- Which channels a Report Channel offers isn't in the file: in `filled` all of them, as long as nothing was imported, otherwise the digital ones, while the records of the analog channels are the same byte for byte. So the number of the choice can differ there, but not the name.

## 5. What is exported that isn't in the file?

- DTMF Encode: every line shows the text of line 1, cut to the length of its own.
- Hot keys that were never touched aren't in the file, but the CPS exports them with texts of its own.
- "Call Object TG/DMR ID" of hot key k. *First taken for* the call type of contact 1. It is the call type of the contact of channel k (all lines of all samples that have a channel k). Without a channel k the same file was exported in different ways by two runs, so the text isn't from the file: unknown. The two columns beside it have the call type and the ID of the contact of key 1, on the lines of all digital keys (`wanted-04-*`).
- FM and AM have a record 101 in every file that the CPS neither shows nor exports.

## 6. What is left?

After all this, one byte differs between samples and belongs to nothing: n122 + 2 is 0 in the 69 samples of the main build where the APRS export was imported (`column-aprs-*`, `wanted-08-*`, `wanted-19-*`, `random-*`, `edited-*`, and those of `tick-*` that were made from such ones), else 1. Unknown. About 75 places are the same everywhere. They are listed in the layout. The first round had 145.00000 MHz among them, four bytes that never changed and looked like a frequency that the APRS export shows as 145; `wanted-19-d` changed them by import, and they are this column.

## 7. Builds, modes, models

- All files of the second and the control build are the same, byte for byte, as those of the main build with the same name. Files opened and saved again by them are the same too, but for one, where the byte behind each of the two empty contact lists differs. This byte is left over from what was in memory; it carries no value.
- `program-band-*`: one byte is the number in the name of the frequency mode. Another mode also changes the limits of the scan and other frequencies.
- D578UV and D578UVII give the same file. The version of the CPS isn't recognisable; `V1053` and `V111` are the same in all samples.

## 8. Is a result there only because it was put in?

The analysis has tables with names, phrases and a few things from pictures and the plan; each names its source, and none has a place or a size. To test that the rest comes from the samples, `anytone-rdt-d578uv-controls.py` runs the analysis on changed samples (results in `anytone-rdt-d578uv-controls.txt`).

- **files:** three bytes were put in near the beginning of every file, the bytes of two settings changed places, and the codes of a third were raised by 7. In each record of a digital contact the four bits with the highest part of the line number were turned round by one place. The layout showed just this: the size field became the size less 17, the three settings behind the new bytes moved by 3, the two changed places, the codes began at 7, and the line numbers had their highest bits one place further (section 15). The other 546 fields came out as before.
- **records:** the names of two settings were exchanged in all records: their places were exchanged. The values of one setting were shuffled among its samples: it was not found. All 113 samples with one setting were taken away: it was not found. The same samples are the evidence for many settings of other windows, so 21 others weren't found either. No setting of a window was put at a wrong place. In the ninth round two columns of the scan lists were (end of section 16); this time they weren't.
- **fewer:** 1,258 samples were taken away (half of all but the groups that set single things). 550 of the 552 fields of windows came out at the same place and in the same way, 40 of them with fewer choices or fewer rules for the box (a field that is read through a column of the export is counted with the columns). **One isn't found, Color Code of the window Channel** (its column of the export is): the records of some samples have a number there that the export contradicts by one (in the ninth round 25 samples, 16 of them among those that were left), and these are probably too many for the analysis to connect the window with the column. One came out otherwise, a pause of the DTMF PTT ID, see below. The samples that were taken away were read with the layout found without them. Of 43.15 million values 809,938 were given as unknown instead of a value: 768,244 of them are the boxes Call Type and TG/DMR ID of digital contacts in the long lists, for whose windows fewer pictures were left, and 28,150 are Color Code. **One was otherwise**: the pause of the DTMF PTT ID. 76 is the first code that shows as `Off`, and no sample that was left has it, so it was read as `76`; the field is called likely then. The nine long files that were taken away were read without a wrong value.
  The samples `long-*`, since the ninth round `wanted3-*`, and in the tenth `rehearsal3-*` and `zonebox-*` too, are counted for themselves here, each set apart. In a first run they were counted together with the others, which put the other half of all others into the analysis; it then came to no end (see the next lines).
  The control `records` stopped in a first run of the eighth round: with fewer samples the number of a line has only one byte in one place, and the byte behind it isn't free, which a new step of the analysis (section 15) took for a mistake. The number stays as it is now, and the field is called likely. With all samples this doesn't occur, and the layout is the same.
  This half isn't the one of the earlier rounds. With the samples of the seventh round the order of all samples changed, and with the half that the earlier rule would take the analysis lost its way in the parts of the file and came to no end. With the other half it finds them. So this control tells what half of the samples can do, not that any half would do.
  A first run of this control in the fifth round showed a mistake: "Multiple key" and "Random key" of the channels came out otherwise, 32,205 values. The analysis had connected them with columns of the export that have another name, because most of their values, `Off` and `On`, happened to agree. Now a column of another name is only taken if all values agree. With all samples this changes nothing: the layout is the same, byte for byte.
  In the first round the same test had left 46 settings unfound, put one on the byte of another setting, and gave 31475 values otherwise. Since then the analysis looks for two settings on one place and marks both; in the layout from all samples no two settings share a place. The new samples do the rest.
- **first:** the first set of held-back samples, the samples `tick-*`, `long-*`, `wanted3-*`, `rehearsal3-*` and `zonebox-*` are taken away and read with the layout found without them (end of sections 12, 15, 16 and 17).
- **pictures:** what the analysis takes from pictures (sections 11 and 12) is a table of texts, each with the name of its picture. The texts were changed in sixteen ways. Two texts of "DMR MODE" exchanged: the rule came out the other way round. A wrong number or name for a line of a list (four trials): the analysis stopped, because no list has that text on that line. Another word for a code or for the empty box (three trials): the layout has the other word. The two words of "Call Alert" exchanged: another rule for each. Ticked and not ticked exchanged for "Talk Around": the analysis stopped, because the settings that are tried don't explain the texts then. The two texts of "Band Width" exchanged, and one of "Optional Signal" changed: the layout has the other texts. Another ID for `All Call`: the layout has the other one. Two numbers of "Color Code" exchanged, and two texts of "Squelch Mode": the layout has them exchanged in every rule. One text of "Squelch Mode" read as another one: the layout has this other text (in the ninth round the analysis stopped there; section 17 says why). With the right table again the layout was the same.
- A first try in the first round took away every third sample without regard to groups. The analysis then went wrong already in the parts of the file: some texts, such as the Self ID of 5Tone, were only set in two or three samples, and without them nothing shows that a text stands there. So the result depends on few samples in such places.
- With samples taken away the analysis stopped with an error in two places, where a setting that another one depends on hadn't been found. This was mended; it doesn't change the layout from all samples.

## 9. The second round: what 89 more samples showed

First the unchanged reader and layout of the first round were tried on the new files: 86 of 89 were read, 3 were refused (`wanted-15-full`, `-import`, `-mixed`, texts longer than any seen before). 134 values differed from the records and exports, or seemed to; a part of them were mistakes of the comparison, which took the number of a choice in a list that had changed since, had the friends in the wrong order, or expected an ARC4 key that `OK` had wiped because it wasn't typed again (`wanted-05-d`). Then the analysis was done again with all samples together. The new ones got no treatment of their own.

*Confirmed:*

- References hold line numbers in all lists, also in the seven where the first round had only taken it over (scan lists, receive groups, zones and roaming zone of Optional Setting, offsets, Emergency ID). This was the greatest risk of the first result.
- The places of the settings that were called sure: 481 of them were compared, and all stand where they stood. One got a second bit, the Call Type of the two contact lists, whose third choice the first result had read from the column of the export only.
- Third quick call, menu 13 of the hot keys, all standards of 5Tone encode, "All Call" of a digital contact, the codes of Busy Lock: as they had been taken over.
- Texts at full length have the closing 0 or not, as the reader had to try out before.
- Everything still holds when every field is set at once (`wanted-08-*`): all exports of these samples come out the same, and so do their windows, as far as records and pictures were compared.

*Wrong in the first result:*

- **FM VFO/MEM and AM VFO/MEM had their two words exchanged.** The survey names the words of this list in the other order, and the records only have the number of the choice, so no comparison could notice it. A picture showed it. Then the pictures of all 16 fields whose words come from such a sentence of the survey were looked at; the other 14 were right. (The words that the survey gives as a list weren't looked at then; section 11.) The self-test now has a table of values read from 50 pictures.
- **FM Work Channel, AM Work Channel and Analog Emergency ID** were given with the name or frequency of the line; the box shows its number. And Emergency ID was always looked up in the DTMF codes; with 5Tone it means the 5Tone list.
- **5Tone Information Function Name** of "Msg Group" was given empty, and the second and third result gave the Information ID there, as the texts in the records say. *That was wrong: the box is empty, see section 11.* An information record without an ID was given as missing instead of empty.
- **AM Air: Name** was right in the export, but the window ends a name at its first 0.
- **Three columns of the APRS export** (APRS TG, Call Type, Transmission Frequency [MHz]) were called constant. They aren't: `wanted-19-*` changed them by import.
- **Report Channel** counted all channels for the number of the choice; the CPS offers the digital ones only.
- **Hot key columns "Call Object Call Type" and "Digi Call Type"** were given on the line of key 1 only. The CPS exports the contact of key 1 on the lines of all digital keys (`wanted-04-*`).

*Too narrow:*

- Fields whose line was deleted, which were given as unknown or as another line (section 4).
- AES Digital Encryption of a channel, unknown where line and number differ (section 4).
- Texts at full length: `wanted-15-*` have every text as long as its window takes it, or by import one letter longer. Names in the encode tables, the hot key state texts and Remotely Kill and Stun were read rightly only with these samples. An Encode ID that is imported with more than 40 digits is cut to 40, while the byte for its length keeps the longer number.
- GPS Roaming radius in feet, if the CPS is set to inches.

*Found on the way, with no new sample needed:* changes of one byte that the reader didn't notice. A number of a zone that isn't there is shown as the first zone, like any other number of a missing zone; the reader now gives the number that is in the file as well (`missing_line`). Names of AM Air whose line isn't there carry no value; the layout names them now.

*Open after this round:* what the boxes for zones, FM and Startup Channel show if there is no line 1, or if a zone has too few members, and what becomes of a list that loses its only member. The samples of the third round were made for these three.

## 10. The third round: what the last 17 samples showed

Again the unchanged reader and layout, now those of the second round, were tried on the new files first. All 17 were read. No value was wrong, in the exports and in the 397 texts of boxes that the records have (`shown`). But some were unknown. Then the analysis was done again with all samples together; the new ones got no treatment of their own. The parts of the file came out the same, and so did the place of every field.

*Confirmed:*

- **"First line of the list" is the first line that is there**, not line 1. The second result had taken that over from the Emergency Channel for Priority Zone, Startup Zone and Roaming Zone. The analysis doesn't have this in a table any more: it finds it from the texts of the boxes.
- After a deletion the CPS writes the first line that is there into the file for MEM Zone, FM Work Channel, Contact and Radio ID. The reader needs no rule for that.
- Priority Zone went to the first zone even where its own zone was still there. The file says so, and the reader follows the file.
- Startup Channel is a place in the zone. It keeps its number when a channel in front of it is deleted.
- A zone, scan list, receive group or roaming zone that loses its only member is gone from the file. Nothing is left of it but the numbers that still name it.
- All of it also holds after ten edits in a row (`wanted2-04-*`).

*Too narrow in the second result, unknown there and known now:*

- Startup Channel in a zone with fewer members than its number: `VFO`. The reader also gives the number that is in the file (`missing_member`).
- MEM Zone(A) that names a missing zone: the first one that is there.
- Scan List of a channel that names a missing scan list: `None`.
- B Channel of a zone that was only imported and never opened: its number names the channel on line 1. In the samples `wanted2-01-*` to `wanted2-04-*` there is no channel on this line. The export is empty for it and for its two frequencies; that is what the reader gives in `export`. The box in the window shows the first member of the zone instead. The third result gave the empty text for the box as well; now `fields` has what the box shows (section 11).
- For the cells that show a fixed text for a missing line, the reader now gives the number that is in the file (`missing_lines`). Without it, a changed byte could go unnoticed there.

*Said too surely in the second result, unknown now, because no sample settles it:*

- **Language.** The drop-down has one choice, `English`, and the second result gave it for every file. Its place in the file isn't known.
- **Three columns of the exports that never change**, for the same reason: "AES Digital Encryption" of the channels (`Normal Encryption` in all samples), "Scan Mode" of the scan lists (`Off`), and the column of APRS without a name (`0`).
- **Digital Emergency Channel** that names a line that isn't offered. The first line was taken over from Analog Emergency Channel; no window was opened in this state.
- **5Tone Information Function Name** with "Squelch Off", if there is a text in the file. The CPS doesn't let one be typed then, and in all samples it is empty.

*Wrong on the way:*

- With the new samples the places of six fields for zones weren't found at first. The analysis counts how many lines a list offered when a choice was made, by undoing the later edits. It didn't know that a zone can go because a channel was deleted. Such entries are now left out if the record has the text that the box showed in the end.
- For the same reason a choice counts only if the line that it leads to is the one that the box showed at the end.

*Still open, and no more samples are made:*

- What FM Work Channel, AM Work Channel, MEM Zone(B), Digital Emergency Channel, Analog Emergency ID, the two offsets of the auto repeater, the Receive Group List and the keys of a channel, the A Channel of a zone, the second priority channel of a scan list and the object and the content of a hot key show when they name a line that isn't there; and the numbers in "DTMF ID", "2Tone ID" and "5Tone ID" of a channel, if the list has other lines.
- What the hot key column "Call Object TG/DMR ID" holds on line k without a channel k (section 5).
- What the byte in section 6 does.
- Where Language and the three constant columns stand.

## 11. The fourth round: what the boxes show and the export doesn't say

There were no new samples. Another check of the open samples had found eight differences between the third result and what the CPS shows (`anytone-rdt-d578uv-check-differences.md`). Each was looked at in the samples and pictures named there. **In all eight the third result was wrong.** Nothing in that list had to be rejected. The places in the file didn't change, only what is given for a code.

*How it was corrected:* the analysis got a step of its own, after the places are known ("step 3b"). It has a table of texts that were read from pictures, each with the name of its picture (`SHOWN`). From these texts and the bytes of the same samples it finds the rule: which list a number is a line of, what an empty list shows, which second setting decides, which word stands for a code. The table says nothing about places, codes or rules. Only the names of the second settings that are tried are given (`DEPENDS`, `CONTENT_BY`). If a rule doesn't give the text of every picture, the analysis stops. A combination that no picture shows is unknown, or is named as taken over.

### The eight differences

| | field | what the pictures show | why the third result was wrong | why its self-test didn't notice | what notices it now |
|---|---|---|---|---|---|
| 1 | Channel: DMR MODE | code 0 is `Repeater` with Simplex `Off`, `DMO/simplex` with `On` | the export has 0 for both, and the words were given to the numbers of the export | it compared the number with the export and the word with the survey, never the word with the picture | the drawings of the boxes: one text of the reader stood for two drawings |
| 2 | ARC4 Encryption Code: No. | `Off` if no number was chosen | the 0 was given as a number | a line that was entered without a number has nothing for this field in its record, so nothing was compared | the same |
| 3 | 5Tone Setting: Information Function Name | empty with `Msg Group` | the `texts` of the records have the Information ID there. The third result believed them; the pictures show that this text is in the box beside it | it compared with the same `texts` | the drawings: a box without any letter must have an empty text |
| 4 | Alarm Setting: both Emergency Alarms | `Transpond+Backgound` | the word was taken from the survey, which writes it with the r | it took the word from the survey too | the width of the drawn text; and the table of words in the self-test has the spelling of the picture |
| 5 | 2Tone decode: 2nd Tone Frequency[Hz] | an empty cell for 0 | 0.0 follows from the unit | it compared only cells in which something was typed | cells of tables that are drawn empty |
| 6 | Channel: Scrambler Set, Custom Scrambler | `2k`, `3k`, `4k` | the survey gives only the ends of the row (`... 2.5k`), and the words between were made with one decimal | it left out the words that the survey doesn't write | the width of the drawn text |
| 7 | range of the frequency mode | modes 4 and 5 have a line break (CR LF) in it | the pattern that reads the title ended at the line break | an empty range counted as "no sample shows it" | the title of every record is compared with the range, character by character |
| 8 | AM Air: line 1 after it was deleted | the export has `108.0000` and `1` | the cells of the export were given in `fields` | a line without a record was compared with the export only | the form of every value on such lines is compared with the form on the lines that have a record |

For number 1 and the lines 4001 and 4002 (Channel VFO A and B): no picture shows their windows. All their fields were taken over from the other channels, and the layout said so. *They are unknown since the tenth round (section 17), and known in part since the eleventh and the twelfth (sections 18 to 20).* For number 8: Frequency and Scan are the cells of the export in the words that the window has on the other lines; this is taken over, and the layout says so. What the window has for Name isn't known, so it is given as unknown.

What the check says about `anytone-rdt-d578uv-output.md` was right too, in its points 1 to 5. The columns of the APRS export for TOCALL, Your Call Sign and Digipeater Path were wrong only in the text: a field and a column belong together if they use the same bytes, and in the comparison every two texts whose end isn't given seemed to have one place in common. The self-test now checks every column that the layout names, and whether it has the same words as the window. Point 6, long keys in grey, says itself that nothing is open.

### What else was looked at

All pictures of windows that were opened again, in all three builds, were compared box by box with the reader's values: about 10,700 pictures, 263,000 boxes, 53,000 cells of tables, 37,000 ticks. A small reader of PNG files is in the self-test for this. It doesn't recognise letters. It compares drawings: the same field with the same drawing must have the same text, another drawing another text; a box without letters must have an empty text; a tick must be a tick; and the width of the drawn text must be the sum of the widths of its letters, which are found from all the texts together. So a wrong word is noticed even if it is wrong everywhere in the same way.

By kind of mistake:

- **Words and numbers from the survey or an export.** All 12,409 choices of all drop-downs were found in a picture with the word that the reader gives, but for 175 pauses of the DTMF PTT ID above 75, which the CPS always shows as `Off`. Only the words of differences 4 and 6 were wrong.
- **Boxes that are empty or grey.** Grey boxes keep their value; no picture says otherwise. Empty boxes with a value in the third result: the list below.
- **Lines without a record in the file:** hot keys that were never touched, the information lines of 5Tone, line 1 of AM Air, the lines of the encryption tables.
- **Values that depend on a second field:** every pair of a field and a text of the reader that has two drawings.

Found in this way, wrong or too surely said in the third result, and corrected in the same step:

- **DTMF ID, 2Tone ID and 5Tone ID of a channel** show the number of a line in the encode lists. If the list is empty, the box is empty; the third result gave `1`. If the list has other lines but not this one: unknown.
- **2TONE Decode, R5toneBot and R5ToneEot of a channel** are also lines of a list. If the line isn't there, the box shows the first one that is (not in every case, section 16). Without any line, 2TONE Decode is empty, and the other two show `customize`.
- **Squelch Mode of a channel:** the last two choices show as `Carrier` for a digital channel without an Optional Signal. The CPS doesn't let one choose this; only imported channels have it. For the other channel types no picture showed it then. *Sections 12 and 16 have the wider rule.*
- **Talk Around of a channel:** one picture has no tick although file and export say `On`; DMR MODE is 0 there and the channel isn't a digital one. One picture isn't enough for a rule. For this combination the fourth result said unknown. *That was the wrong condition; the focus had left a frequency box before the picture was taken, see section 14.*
- **Call Alert of a contact:** `Online Alert` shows as `None` for a group call. Other alerts that don't fit the call type have no picture: unknown. (Section 12 has the one of an `All Call`.)
- **GPS Roaming: Zone** shows the name of the zone, not its number, and is empty if the zone isn't there.
- **B Channel of a zone** that names a channel that isn't there: the box shows the first member (seen in one state only, section 16). The export is empty.
- **Content of a hot key** shows the text of the message or state, not its number, and `Off` for 0. **Digi Call Type** shows `Off` for a group call without a Call Object.
- **5Tone information lines without a record:** Function Option and Decoding Response were given as plain texts instead of choices. The new self-test found this one, not the pictures.

### Taken over, because no picture shows it

- All fields of the lines 4001 and 4002 of the channels, from the other channels. *Unknown since the tenth round (section 17); known in part since the eleventh and the twelfth (sections 18 to 20).*
- Frequency and Scan of line 1 of AM Air without a record, from the other lines. *Unknown since the tenth round, too.*
- "Squelch Mode" with some channel types and "Talk Around" with some combinations of Reverse, Channel Type, DMR MODE and Simplex, from the pictures with the other ones (section 14). The layout lists them at the field ("No picture shows ...").

### Not a mistake, though a picture looks different

- The two boxes of a line of "Encryption Code" are empty when the window is opened again. The rule for the keys counts here: the text that was typed.
- DTMF "PTT ID Pause Time" of 76 and more shows `Off`. The reader gives this.
- The APRS map icon `_` lies under the lower edge of its box and can't be seen (`wanted-08-a-82`, `random-04-78`). It was looked at, and the self-test names it.
- Long texts in cells of tables are cut or wrapped, and so is the fourth text of "Priority Channel Select". They are compared as far as they can be seen; the rest comes from the survey and the export.
- Some empty boxes have a thin line in them. It is the text cursor.
- 153 pictures show the window of a line that was deleted later: the CPS opens a new, empty line there. The file has no record of it, and the reader gives no line.
- "Language" shows `English` in every picture. Its place in the file still isn't known, so it stays unknown.

### The self-test on the old result

The new self-test was run on the layout and the reader of the third result. It says "not passed" and has all eight differences and all those that were found beyond them. Nothing of the list of the other check is in it.

Where the text in a record and its picture differ, the picture counts now, since the plan names the window that is read again as the judge. This is so in 17 places: 14 of difference 3, two of difference 4, and one alert of a contact (`wanted-18-c-0`, `Online Alert` in the record and `Online Reminder` in the box, like the export). They are in a table in the self-test, and its report lists them.

## 12. The fifth round: the first set of held-back samples

After the fourth result the samples that had been held back were opened, and a second set was made and held back instead (`anytone-rdt-d578uv-deviations.md`, section 17). The first set is open since then: `random-01` to `random-24`, with random values in every window, and `edited-01` to `edited-12`, which were edited afterwards, all from the main build; and 12 of them each from the second and the control build. In the bundle they are under `first-set`.

These samples tested the fourth result once, before anything was changed. Now they are used in the analysis and in the self-test like all others, so **they are no evidence any more for the result as it is now**. What still says something is the control `first` (at the end of this section).

### The fourth result on samples that it hadn't seen

The unchanged reader, layout and self-test of the fourth result were run on the first set alone.

| | main | second | control |
|---|---|---|---|
| files, all read | 36 | 12 | 12 |
| exported lists compared | 864 | 288 | 288 |
| entries in windows compared | 17,884 | 4,859 | 4,859 |
| pictures of windows and tables | 2,285 | 609 | 609 |

In the pictures: 29,225 boxes, 56,308 cells of tables, 1,092 letters of the power-on display, 3,021 ticks. The reader had no note about an unexpected byte in any file. The title of the main window had the range that the reader gives, 60 times.

**No cell of an export was wrong.** 25 were unknown, besides those of the columns that are unknown in every file and of "Call Object TG/DMR ID" (section 5). In the windows two things were wrong and four unknown. The self-test reported more; the rest of its list was its own mistakes. All of it, one by one:

| what the self-test said | how often | what it was |
|---|---|---|
| Channel: Talk Around(Simplex): the reader has a tick, the box doesn't | 1 picture (`random-13-30`) | taken as **wrong** then, see below; the focus had moved before the picture was taken (section 14) |
| Digital Contact List 1: Call Type and TG/DMR ID: `All Call` and `16777215`; the box has `Group Call` and nothing | 3 pictures, one sample in three builds (`edited-02-0`), listed as empty text, as one drawing with two texts, and as a drawing that is too narrow | **wrong**, see below |
| Channel: Squelch Mode unknown, the box shows something | 7 pictures | unknown, now settled |
| Channel: Talk Around(Simplex) unknown | 19 pictures | unknown, now settled (section 14) |
| Digital Contact List 1: Call Alert unknown | 12 pictures | unknown; settled by the fifth result, and unknown again since the seventh round (section 14) |
| Other: Language unknown | 37 pictures | still unknown |
| export of APRS, column "APRS Symbol Table" unknown | 25 cells | unknown, now settled |
| GPS Roaming: Zone: number of the choice | 86 entries | not a mistake of the reader: the record has the number of a visible row |
| 5Tone Setting: Information Function Name: the record has a text, the reader none | 9 entries: `random-03`, `-07`, `-23` in three builds | not a mistake: the box is empty with `Msg Group`; the text in the record is that of the box beside it (section 11). The self-test knew this for the older samples only |
| Channel: Talk Around(Simplex) on line 3: the record has a value, the reader no line | 3 entries: `edited-12` in three builds | not a mistake: the line was moved away by an edit, and the export doesn't have it either |
| APRS: APRS Map Icon: the reader has `_`, the box shows nothing | 8 pictures | not a mistake: the sign lies under the lower edge of the box (section 11) |
| four remarks of the self-test on the layout (words of two fields, form of values on lines without a record) | | came only from the small number of samples; with all samples they are gone |

191 pictures show the window of a line that isn't there any more.

### What decides it

Each case was looked at in all pictures of the old and the new samples together. The numbers are those of the main build.

- **Squelch Mode.** The fourth result had `Carrier` instead of the last two choices only for digital channels, since the only two pictures were of digital ones. Six pictures show it now, with `A-Analog` (`edited-07-12`), `D-Digital` (`random-20-30`, `random-06-30`, `wanted-08-commercial-8-35`, `wanted-08-c-35`) and `A+D TX A` (`edited-04-12`); in the last one `Optional Signal` is the text that is replaced. So the type of the channel doesn't matter: all three choices with an Optional Signal in their name show as `Carrier` if Optional Signal is `Off`. `CTCSS/DCS` shows as it is, for a digital channel too (`random-11-32`). Not every choice was seen with every type; the layout lists what is taken over from the other types. *That is too wide for the mixed types, see section 14.* With CTCSS/DCS Decode `Off` and another choice than `Carrier` there is still no picture: unknown.
- **Talk Around.** The fourth result had one picture without its tick (`wanted-08-alias-37`) and gave unknown for the combination of DMR MODE and Channel Type of this channel. That was the wrong condition: the new samples have ticks with every DMR MODE and every Channel Type, also with this combination. There is one more picture without its tick, `random-13-30`, and it has another combination. What these two have in common in the file is a large distance between Receive and Transmit Frequency: 67.4125 MHz and 249.08125 MHz. But the ticks of `random-10-30` (269.9875 MHz) and `random-06-32` (282.8875 MHz) are there. All 36 other pictures with `On` have their tick; the largest distance among them is 47.375 MHz (`edited-10-9`). So the reader gives the tick up to this distance, and unknown beyond it.
  There is a sign that the two pictures aren't about the file at all. In both samples the record says that the box looked as it did before `OK`, when it was ticked. These are the only two places among all ticks of channels where record and picture don't agree. But the picture is what counts, and nothing in the file tells such a case from the others. Up to 47.375 MHz none has happened in 36 pictures; that is all that can be said. `random-13` line 1 and `wanted-08-alias` line 3 are named as **exceptions that no rule explains**. *This was the state of the fifth result. The limit is gone; section 14 has the reason.*
- **Call Alert of a digital contact.** `Online Alert` with `All Call` shows `None`, as with `Group Call` (`random-07-70`, `random-16-70`, `random-17-71`, `random-23-70`, `edited-02-0`). `Ring` and `Online Reminder` with these two types have no picture, and in the window Contact/Talk Groups `Online Alert` with `All Call` has none either: unknown, as before. It isn't taken over from the digital contacts, since there a picture shows that the box replaces a text. *The `All Call` with `Online Alert` is unknown again since the seventh round, see section 14.*
- **An `All Call` behind a missing line.** `edited-02-0` shows line 3 of the digital contacts. Line 2 was deleted before. File and export have `All Call` and `16777215`; the box has `Group Call` and an empty ID, in all three builds. The 15 other pictures of an `All Call` in this list have no missing line in front, and show what the file has. Contacts of the other two types behind a missing line are right in all pictures (for example `wanted-08-c-73`, `wanted-08-d-74`), and so is an `All Call` behind one in Contact/Talk Groups (`wanted-08-c-66`). One sample is no rule: the reader gives unknown for the two boxes of an `All Call` with a missing line in front, and the layout names the sample. The export isn't touched by this. *The missing line isn't the reason: another contact is (section 21).*
- **APRS Symbol Table.** The analysis had read the column of the export as a table with the nine codes that were seen. With 17 codes, all of which are the letter itself, it is a letter, as the field in the window was already.
- **GPS Roaming: Zone.** The drop-down has all zones and one empty choice. It shows eight rows, and if there are more zones, the record has the number of the row and says that there are eight choices. So this number isn't used for the comparison and for the analysis. The line itself is compared with the export and the text with the picture. The self-test only looks whether the row can be one of that line.
- **PTT ID Pause Time** of the DTMF window: four records count 9, 60, 81 and 170 choices instead of 247; the list was read while it was being filled. The numbers of the choices fit the reader. The analysis doesn't use them.
- **Priority Channel 1** of a scan list: code 1 (`Current Channel` in the window) gives an empty cell for the two frequencies of the export. The fourth result gave the same, but called it a missing line.

In the analysis these facts are in the table of texts read from pictures (`SHOWN`) and in the names of the settings that are tried (`DEPENDS`). It finds the conditions itself, from the pictures and the bytes. It has a new kind of condition: a missing line in front. (A second one, a distance that is larger than a limit, was needed for Talk Around only and is gone since the sixth round.)

### The older gaps

The boxes and lines that were unknown or taken over before were looked for in the pictures of the first set. Besides those above there is no new picture for any of them: none of the lines 4001 and 4002 of the channels, none of a field that names a missing line in one of the open cases of section 10, none of line 1 of AM Air without a record. They stay as they were.

### The self-test

It reads the first set too, and its report has separate lines for it. A letter that is changed for one of the same width went unnoticed too often now, because many texts occur only once. So the self-test measures a second thing: how much ink a drawing has. It is the sum of the ink of its letters, just as its width is the sum of their widths. All 8,983 texts that can be measured fit; some letters reach into the next one, and less ink is allowed for those. Of 4,000 texts with one letter changed the self-test notices 3,765; the fourth one noticed 3,444.

### Would it have been found without these samples?

*This is the state of the eighth round; section 16 has that of the ninth.* The control `first` takes the first set and the samples `tick-*` and `long-*` away with their pictures, finds the layout again, and reads these 76 samples of the main build with it. This is the state before any of them was seen, with the analysis as it is now (after the eighth round). None of the 552 fields of windows is lost or at another place, eleven of them come out with fewer codes or fewer rules for the box; two columns of the scan lists lack the code of `Current Channel`. Ten files are refused: the long lists with a line above 65,535 (section 15). Of the 6,509,338 values of the other 66 files 5,011 are unknown instead of a value: Squelch Mode 1,609, Talk Around 1,585, Optional Signal 1,042, Band Width 712, Radius in feet 54, and seven or fewer of three fields of digital contacts. **None is another value**, but for the note about a missing line (`missing_lines`) in 36 places of first priority channels with `Current Channel`; the cells are the same. So the places and codes don't depend on these samples, but for the lines above 65,535. The rules for boxes do.

This isn't a blind test: the analysis was changed after these samples had been seen.

## 13. The sixth round: a second list of differences, and two pictures that don't count

*What this section says about pictures that are set aside and about Talk Around is the state of the sixth result. Section 14 has what is right.*

The author of the other check compared the first set with the fourth result, without knowing the fifth (`anytone-rdt-d578uv-check-differences-2.md`). At the same time section 18 of the deviations was written: under one condition the picture of a window that was opened again doesn't count for a field. There were no new samples. Each point of the list was looked at in the samples, records and pictures.

### Which pictures are set aside

The condition doesn't depend on the reader, so it was looked up for every field of every window that was opened again, in all builds and in the first set, before anything else was changed: the record names the field under `same`, there is no entry in `texts`, the last step that set it doesn't name it under `changed`. For 52,152 boxes this is so. Each was compared with the picture before OK of that step. A text that is marked in one of the two pictures loses the edge of its last letter; only the columns that both show are compared.

**Two boxes show another value, and no other does:** Talk Around(Simplex) in `random-13`, line 1 (`random-13-30`, before OK `random-13-entered-30`), and in `wanted-08-alias`, line 3 (`wanted-08-alias-37`, before OK `wanted-08-alias-entered-43`). Before OK the box is ticked, in the later picture it isn't. These are the two that section 18 names. (The list names `wanted-08-alias-entered-44`. That is one step later in the same window and shows the tick too, but the step that set the field is number 43.)

In `wanted-08-amateur-35` the tick of Talk Around isn't that of the picture before OK either. But the record names the field under `other`, so the picture counts: no tick, as in file and export.

The analysis has the two pictures before OK in a table (`BEFORE_OK`), and looks up in the records whether the condition holds. If it doesn't hold for one of them, it stops. The self-test has no such table: it finds the cases by the condition and the drawings, and lists them.

### What changed

- **Talk Around has no condition any more.** The fifth result said unknown for `On` with more than 47.375 MHz between the two frequencies. This hung on these two pictures only. Section 12 had already said that they may not be about the file. Without them every picture with `On` has its tick, also those with 269.9875 MHz (`random-10-30`) and 282.8875 MHz (`random-06-32`). In all files together 1,153 values were unknown for this reason; they are ticks now. The distance is gone from the analysis, the layout and the reader.
  Not every combination of Channel Type, DMR MODE and Simplex has a picture, for example `D+A TX D` with Simplex `Off`. The layout lists them; they are taken over from the others.
- **GPS Roaming: Radius in feet.** The layout had metres times 10000/3048, because a foot is 0.3048 m. All 79 pictures in feet were read, digit by digit. The patterns of the digits came from the pictures in metres, whose text the export has. They allow every factor between 3.2808394 (`random-17-56`: 8220 m, 26969 feet) and 3.2808418 (`random-10-56`: 689 m, 2260 feet), as the list says. So the standard is right, but not how many decimals the CPS has: 3.28084 fits as well, and so do 3.2808399 and 3.2808398. The analysis tries the factor with all its decimals and cut off or rounded to 0 to 12 decimals, and keeps the smallest and the largest that fit. Where these two give different feet, the reader says unknown now: for 88 of the numbers up to 30000, the smallest is 12500. The list names 46 of them, those that differ between the full factor and 3.28084. In the open samples it is one line, `random-15` line 8 (15548 m, 51010 or 51011 feet), in all three builds. No picture shows it. The fifth result had guessed 51010. The cell of the export is in metres and isn't touched.
- **Altitude in metres, and one column of AM Air:** see "Every number that is calculated and rounded" below. The list doesn't name them.
- **Texts.** The output description called a code that no sample has "a sign of a damaged file, or of a setting that can't be made in the CPS". The letters of the APRS Symbol Table show that this is wrong. It called the radius in feet the same value in other words; it is another number. The layout wrote `DMO/simplex` for the code 0 of DMR MODE in the conditions of Talk Around, though the window shows `Repeater` for it with Simplex `Off` (`random-03-32`). It has the number of the export now, and names Simplex too.

### What the fifth result had already

- The letters of the APRS Symbol Table in column 52 of the export (number 1 of the list), and one description for the box and the column.
- Talk Around with DMR MODE 0 for all channel types, up to the limit (number 2).
- Squelch Mode with Optional Signal `Off` (numbers 3 to 5).
- Call Alert `None` for an `All Call` with `Online Alert` (number 6). For Contact/Talk Groups no picture shows it; it stays unknown.

### Where the list isn't followed

- **`edited-02-0`.** The list says that this picture is no evidence, and that the reader should give what the export has for Call Type and TG/DMR ID. Section 18, which is newer, says that it counts. The record agrees with that: it names Call Type under `other`; TG/DMR ID isn't under `same`, and no step of the sample set it. So nothing shows that the opened window ever looked as before OK. Export and picture don't agree here, one sample is no rule, and the two boxes of an `All Call` behind a missing line stay unknown (section 12). *It counts, and it was right (section 21).*

No other condition for "unknown" hung on a picture that was set aside: the only field with such a picture was Talk Around.

### Every number that is calculated and rounded

The radius raised the question for the other numbers that the CPS calculates. All encodings of the layout were gone through for this. "What the samples don't settle is unknown" holds here too.

- **Altitude of the APRS window with the unit Meter.** The window shows the feet of the file in metres. The 37 values in the samples (36 different ones) allow factors between 0.304787 and 0.304815. A foot is exactly 0.3048 m, but 625 feet are exactly 190.5 m, and no sample shows how the CPS rounds a half. This concerns 625, 1875, 3125, 4375, 5625, 6875, 8125 and 9375 among the numbers up to 9999. And the CPS may divide by the number of feet in a metre instead. The samples allow 3.28084 for this, and also 3.2808 (but neither 3.281 nor 0.305). Where these ways give different metres, the reader says unknown: for 189 of the numbers up to 9999, the eight included. The fifth result had rounded a half up and taken 0.3048. None of the 189 is in an open sample with this unit. A number typed in metres never leads to one of them (tried for all from 0 to 9999); they can be there if feet were typed and the unit was changed afterwards.
- **Radius in feet:** see above.
- **AM Air, column Frequency[MHz] of the export.** The file has five decimals, the export four. In all samples the fifth is 0, so nothing shows whether the CPS would round or cut it off. The reader had rounded. Now such a frequency is unknown in the export. The window shows all five decimals, so there nothing is rounded.
- **VFO Scan, four frequencies.** The window shows seven figures. The samples have codes that end in 9, 0 and 1 (40, 93 and 37 texts), and they are rounded to the nearest. The other last figures were unknown already.
- **Degrees with five decimals** (APRS, GPS Roaming): settled. They come from hundredths of a minute, so what is cut off is 0, a third or two thirds, never a half. All three occur among the 269 different texts in the records. Rounding to the nearest fits all but ten, and those ten (two boxes in each of five samples, for example `wanted-08-c-81`) are the text of the box Aprs Alt Data, copied in place of the right one; the pictures of these boxes agree with the reader. Cutting off and rounding up fail for many more, and so does calculating with single precision.
- Transmit frequencies and offset frequencies are calculated without a rest.

The self-test has a new part 9 for this. It calculates each of these ways itself, looks which ones fit all samples, and puts every altitude from 1 to 9999 and every radius from 1 to 30000 into a file. The reader has to say unknown just where the ways that fit differ, and does.

## 14. The seventh round: what a window shows when it has just been opened

The sixth result was tried on a second set of held-back samples. No value of an export differed. In two pictures the tick of Talk Around(Simplex) was missing where the reader had it. After that more open samples were made, `tick-01` to `tick-07`, with a picture of the window Channel before any key or click, one half a second later, and one after each of up to three Tabs. `anytone-rdt-d578uv-tick-looks.tsv` says what each look shows.

**The value of a field of a window is what the window shows when it has just been opened, before any key or click.** This is the rule now for every field. The rule of section 13 (a picture is set aside if the record says that the box looked as before OK) is gone, and with it the table `BEFORE_OK`.

### Talk Around(Simplex)

The pictures were read first, without the text that came with them, and then compared with the table of the looks. The self-test does both again: it compares the drawings of all boxes in the first looks with the values of the reader, and the reader with the table, for 2,422 first looks and 2,324 half a second later. (The table has a line for each of the two runs that made a sample.) No tick is otherwise. Then the condition was looked for in the bytes of the files.

- With `Off` the box is never ticked.
- With `On` and Reverse `Off` it is ticked in every first look: with each of the four types of channel, with the two frequencies the same or up to 344 MHz apart, and with each other setting that the samples have.
- **With `On` and Reverse `On` it is not ticked, from the first look on.** 14 lines show it, with all four types. File and export have `On`. No older sample had such a channel in an opened window, so none could show it.
- When the focus leaves Receive Frequency, Transmit Frequency or Correct Frequency[Hz] and the two frequencies differ, the tick goes, though nothing was typed. With the same frequency twice it stays. That is what `random-13-30` and `wanted-08-alias-37` show: in both the blue ground of the focus is in Transmit Frequency. It isn't what the window has when it is opened, so it is not a rule for the value.

So `fields` has a tick if the file has it and Reverse is `Off`, and `export` has what the file has. The analysis finds this from the texts of the pictures: Reverse is the setting that decides (`DEPENDS` names the settings to try), and the self-test compares each first look with the reader. The pictures that were taken after the focus had left a frequency box, 14 in all builds, are found by the focus that is drawn in them, and listed.

All that sections 11 to 13 say about the cause of the missing tick (DMR MODE, the distance, pictures set aside) was wrong or is out of date.

### Which older pictures were taken before a key?

The script that compared the windows pressed Tab up to twice, as long as a field didn't look as before OK. So an older picture can be of a window in which the focus has moved. The analysis tells apart:

- **before any key:** the first looks, tables, and pictures that were looked at one by one because the focus is still in the first box (`NOT_MOVED`);
- **never as before OK:** the record names the box under `other`: it looked otherwise at each comparison, and the first comparison is before any Tab;
- **perhaps after a Tab:** all others. If the record says that the box looked as before OK at some comparison, and the picture has another text, the picture isn't used: the box has changed in between.

That a box shows another text than its own is only taken as a rule if at least two lines show it and if one of these pictures, or one of another text that is replaced in the same way, is of the first two kinds. One line alone counts only if it was seen before any key, and then only for just the settings that it has. The self-test lists each such box with the kinds of its pictures (part 8).

### Is there another box like this one?

For every window each pair of a setting and a field was looked at in all pictures: is there a choice of the setting with which the field shows only one value, or none, or is always empty, although the files have others there? Then the same with two settings together, for the ticks, choices, numbers, texts and lines of lists. Most of what came up was chance (a color code or a coordinate that few samples have) and has a picture against it. What is left:

*Section 16 has the whole rules of the next two.*

- **Band Width and Optional Signal of a channel. New.** `tick-01-d`, line 23, is a channel `A+D TX A` that was imported with `25K` and `2Tone`. The window shows `12.5K` and `Off`, both in grey, in the first look, with all three builds. File and export have `25K` and `2Tone`. The older results gave the words of the export here. No other line of this type with such values was opened. So the reader has this for just these two cases. They rest on one line, which has other values too, so it isn't settled that the type alone decides; the two fields are called likely for it, no longer sure. `25K` with the types `D-Digital` and `D+A TX D`, `DTMF` and `5Tone` with the two mixed types, and `2Tone` with `D+A TX D` were never seen in an opened window: **unknown**, where the older results had taken over the export. The CPS doesn't let one choose these; only a channel that was imported or whose type was changed can have them.
- **Squelch Mode** hangs on the same. Its three choices with an Optional Signal in their name show as `Carrier` if Optional Signal is `Off`. For a type whose box Optional Signal doesn't show what the file has, or isn't known to, a picture of another type says nothing. So these choices are unknown now for the mixed types with an Optional Signal, and `CTCSS/DCS` with an Optional Signal is unknown for `D+A TX D`. That "the type of the channel doesn't matter" (section 12) was said too widely. New from the looks is one line with CTCSS/DCS Decode `Off` (`tick-07`, line 18): `CTCSS/DCS` shows as `Carrier` for `A-Analog` without an Optional Signal. Only this line shows it, so this field is called likely too. The other cases with Decode `Off` stay unknown.
- **Call Alert of a digital contact**, `Online Alert` with `All Call`. All 12 pictures show `None`, but each of them may have been taken after a Tab, and no record names the box under `other` there. The fifth and the sixth result gave `None`; it is unknown now. For a `Group Call` the records do say that the box never looked as before OK, so `None` stays.
- **An `All Call` behind a missing line** (section 12): the picture was taken after a Tab too. It stays unknown. *Settled in section 21.*
- DMR MODE and Digi Call Type of a hot key have pictures of the first kind, or tables, and stay as they were.

A pair of settings that no sample has in an opened window can't be found in this way. That is the weak point of this list.

### What the audit found in the texts

- `header` has the first line of the export now, as it is. Four lists have other headers than the names of their cells: RadioIDList (4 names for 3 cells), HotKey_HotKey (9 for 10), RoamingZone (4 for 3), Zone (a space at the end of the last name, and one empty name). The self-test compares every header with the export of every sample.
- "Number of the line, less 1" says now what it means: 0 in the file is line 1.
- For eight fields the two samples named first as their evidence were the same file, and the seven fields of the hot key lists named none. The analysis now names samples whose files differ, and says how many there are.
- The layout says that the count of sure fields is about the fields of windows (547 of 552 then; 546 after the eighth round, 550 since the ninth, section 16), and counts the columns of the exports for themselves (335 of 342).
- Call Type and TG/DMR ID of a digital contact have their exception in their own rows.

### Long lists

*This was the state before the samples `long-*`; section 15 has what they show.*

The longest lists in the samples had 20,000 digital contacts, 10,000 contacts and talk groups, and 4,002 channels. What a much longer list would do was tried with made-up files. They are no evidence of anything, and nothing was put into the layout for them.

- **Reader.** It went through each line several times and held the whole result in memory. With 200,000 made-up digital contacts it now takes 0.6 of the time and a third of the memory (about 9 seconds and 210 MB where this was tried), and the result is the same. Lines of lists are written one after the other. Where a text is longer than any sample had, the reader has to try ways; it no longer reads long lists anew for each. 2,400 files that were damaged on purpose are refused, or read, just as before.
- **Analysis.** Some steps compared each line with each other one, or kept a copy of every line. They don't any more. With made-up files of 30,000 to 200,000 contacts it comes to an end, with about 3.6 KB of memory for each contact.
- **Line numbers.** The records of the contacts have two bytes for the number of their line, as far as the samples go. A list can be longer than two bytes can count. The analysis looks for a number of whole bytes first, as before. If none fits all samples, it tries whether the high bits stand in some bits of another byte of the record. In the made-up files, which were written in such a way, it found them. In the samples that there are, two bytes fit, and the layout is the same byte for byte as without this step. *How the CPS writes such a line wasn't known then.* A line number above the highest one in a sample is read as it stands, and a note says so.
- **Notes** of one kind are written out 20 times at most, then counted.

## 15. The eighth round: long lists of digital contacts

The samples `long-*` have 30,017 to 500,000 digital contacts. The longest list before had 20,000. The seventh result read those with up to 65,003 lines without a mistake, and refused all others, because the numbers of the lines seemed not to go up. None was read wrongly. So something changes between line 65,003 and line 66,007.

### What the file does with a line above 65,535

A digital contact is six bytes and six packed texts: three bytes with the ID, two with the number of the line, and one with the call type (bits 30) and the call alert (bits c0). In the shorter lists the other four bits of the last byte are 0.

- In `long-066007` the two bytes of the 65,535th record hold 65,535, those of the next one 0, then 1, 2 and so on. In the same record the last byte has the bit 01 for the first time, and all records behind it have it.
- In `long-150029` the two bytes begin again at line 131,072, and the three bits 07 of the last byte become 2. In `long-500000` they get to 7.
- So **the line is the number in the two bytes, and 65,536 times the number in the bits 07 of the last byte.** Each of the 10 samples with lines above 65,535 has both line 65,535 and line 65,536, so the place of the change is exact: **65,535 is the last line without, 65,536 the first with one of these bits.** The layout lists the samples.
- With this every line of every export comes out at its number. That is a strong test: in the 15 files of the main build 2,301,110 records have numbers that go up by just one, but for the deleted lines.

The step of the analysis that finds this was already there from the seventh round, made with made-up files: it looks for whole bytes first, and only if they don't fit it tries the bits of the other bytes of the record that are the same for all short lists. With the real samples it found the rule without being changed. What had to be changed:

- the call type and the call alert were taken from the whole byte, and so there were 47 codes for them. The bits that belong to the number of the line are left out now;
- the layout says where the change is and which samples show it;
- the largest list needs all four bytes of its size (23,508,915 bytes in `long-500000`). Before, only three of them had been seen in use.

### Which other rules would fit?

- **The bit 08.** It is 0 in every sample. It could be the next bit of the number, for lines from 524,288 on, or something else. The CPS doesn't keep more than 500,000 lines, so it can't show it. The reader refuses a file in which it is set, since it wouldn't know the line.
- **Counting the records** instead of reading the numbers would fit all samples but one. `long-070013-edited` has five lines that were deleted (1, 3, 20,001, 45,678 and 69,990): the numbers behind them stay as they were, in the file and in the export, and the line that was added has the number 70,014. So the number counts, not the place.
- **"The two bytes begin again"** without the bits: this gives the same for a list without gaps, but not for one in which 65,536 lines in a row are missing. The bits are there and fit in every record, so they are what is read.
- **500,001 lines** in the import: file and export have the first 500,000. The file has no sign that something was dropped.

### Friends

The Friend List names the lines of digital contacts, in a record of three bytes. The highest friend in all samples is in line 59, so only the lowest byte was ever seen in use. The older results read two of the bytes. Now all three are read as one number, since the highest line needs three. *This was taken over then, not shown*: the field was called likely, and the reader had a note for each file with a friend above line 59. **The samples `wanted3-01-*` show it (section 16).**

All other numbers of more than one byte were looked at in the same way. Their highest byte was never in use only for the line numbers of three lists that have fewer than 256 lines, and for one frequency of the VFO scan (a VHF frequency doesn't need its highest byte).

### Pictures

34 windows of long lists (main build) were pictured after the file was opened again, before any key: the focus is still in the first box. The self-test compares all their boxes. Six are group calls with `Online Alert`, and the box shows `None` in all of them, also in lines above 65,535 (100,000 of `long-100000` and 70,014 of `long-070013-edited`). So this rule, which rested on what the records say (section 14), has six pictures of the first kind now, and the layout names them as its evidence. None of these windows is of an `All Call`; what was unknown there stays unknown. The pictures of the whole list aren't part of the self-test; they show columns of the export. Three were looked at by eye, those of `long-070013-edited` at the lines 2, 20,000 and 70,014: the deleted lines 1, 3 and 69,990 stand there with their number and nothing else.

### Damaged long files

The self-test damages the smallest file with more than 65,535 lines and the largest one: cut off at many places, also between two records and with one or both sizes put right; with another size of the list (each bit of it, one byte more or less, one record more or less); with another number of a line (each bit, in six lines, among them 65,535 and 65,536); with records doubled, taken away, or exchanged; and with 150 other bytes changed. **No damaged list came out shorter or otherwise without a sign.** Each copy was refused, or was read with another value or another number in just the line that was changed. The one exception can't be avoided: if a whole record is taken out and both sizes are put right, the file is the same as if the line had been deleted.

This found a mistake: a contact with the line number 0 was read as line 0. Such a file is refused now, for every list.

### Time and memory

The reader reads each line once and writes the lines one after the other. For 500,000 lines it takes 23 seconds and 452 MB for `long-500000`, and 21 seconds and 462 MB for `long-500001`, whose texts are short; for 100,000 lines 5 seconds and 111 MB. OUT.json then has 313 and 290 MB. The table is in `anytone-rdt-d578uv-output.md`.

The analysis with all samples takes about 7 minutes and 6.2 GB. The controls keep the long lists in a smaller form and need less than 5 GB.

### Would it have been found without these samples?

No. The control `first` takes them away, too. The layout found then has two bytes for the number and nothing else; the long files with up to 65,003 lines are read with it without a mistake, and the ten with more lines are refused. None is read wrongly. The control `files` turns the four bits round by one place in every record: the layout then has the number in the bits 0e, and the bit 01 as the one that is never set.

## 16. The ninth round: friends in far lines, channels of every type

31 samples came, `wanted3-*`, made with the main build. Three have friends in far lines of a long list (`wanted3-01-a`, `-b`, `-c`). 28 have forty channels each: every type of channel with every Band Width, Optional Signal and Squelch Mode, with a tone or none in CTCSS/DCS Decode and Encode, with Reverse, and with the other settings at random (`wanted3-02-*`). Every window has a picture that was taken as soon as it stood. The boxes of the channel windows were read from these pictures by their drawings, without the text that came with the samples. The rules that this text names were compared with the result afterwards; they agree.

The eighth result read all 31 files, and no cell of an export was otherwise. Against the 1,120 pictures of channel windows, 26 boxes of Squelch Mode and 8 of Color Code were wrong. Band Width was unknown 320 times, Optional Signal 350 and Squelch Mode 588 times.

### Friends

**The three bytes of a friend are the line of the contact, less 1, as one number, lowest byte first.** Section 15 had only taken that over. 25 friends show it now, in the lines 1, 255, 256, 257, 65,535, 65,536, 65,537, 131,072, 131,073, 199,999 and 200,000 (a), 262,144, 278,770, 290,410, 396,372 and 500,000 (b), and in those of a that were left (c). All three bytes are in use. The number is whole: it has nothing of the way in which the contacts write theirs, two bytes and three bits.

- `wanted3-01-c` was opened again and edited. The friend in line 131,072 was taken out, and line 257, which was a friend, and line 300 were deleted from the contacts. The friend of line 257 is gone. All others still have the number of their line, though two lines in front of them are missing. So the number is the line, not the place among the records: counted by place, every friend from line 65,535 on would be another contact.
- The self-test compares the friends with the records, and with the pictures of the Friend List: line, name, ID and callsign of each friend, and that nothing stands below the last one. The older samples are compared in the same way now, 75 pictures in all. In each picture the first cell of the marked line is drawn in colours; it isn't compared.
- Highest line in a sample: 500,000. The CPS keeps no more lines. So the field is sure, and the note for friends in high lines is gone.

### Four boxes of a channel

File and export have what was imported, for all of them. The boxes show this:

| Box | What it shows | Shown by |
|---|---|---|
| Band Width | `12.5K` for each type but `A-Analog` | 440 lines with `25K`: `-ad25-*`, `-da25-*`, `-di25-*`. Before: one line, `tick-01-d`, line 23 |
| Optional Signal | `Off` for `A+D TX A` and `D+A TX D`; for `D-Digital` what the export has | 420 lines with another signal: all `-ad*` and `-da*`; for `D-Digital` all `-di*` |
| Squelch Mode | what the export has if the window has what it needs, else `Carrier` | all 28 |
| Color Code | `0` for `15`, if DMR MODE is 2 or 3 | 8 lines: `-ad12-random` (7, 11), `-ad25-random` (6), `-an12-random` (6), `-an25-random` (7), `-da12-random` (22), `-di25-random` (24, 30) |

**Squelch Mode.** `CTCSS/DCS` needs a tone, `Optional Signal` a signal that the box Optional Signal of the window shows, the two others need both. The tone is that of CTCSS/DCS Decode, **but with Reverse `On` that of CTCSS/DCS Encode**. That Reverse counts is new; the older results were wrong there. 28 lines have Reverse, a tone in Decode only, and a text that needs one: all show `Carrier` (`-ad25-reverse`, `-an25-reverse`, `-da12-reverse`, `-di12-reverse`). 57 lines have Reverse and a tone in Encode only, and show their own text (`-both` and `-random`). Each of the 640 combinations of type, Optional Signal, Squelch Mode, Reverse, a tone in Decode and a tone in Encode has a picture before any key.

Two other rules were tried: "only Decode counts" is wrong in 47 pictures of 468 in which it could be, "with Reverse both have to be there" in 31.

**Color Code.** This one was not known at all: the box was taken to show the export. All 16 codes were seen with all four DMR MODE. Only 15 with 2 and 3 is otherwise. The eight pictures and the 28 others of the main build that have 15 in the file are told apart by DMR MODE. The type of the channel does not do it: each of the four has pictures with `0` and pictures with `15`. Three other settings (CTCSS/DCS Encode, Custom CTCSS, Correct Frequency) would separate these few lines by chance; as causes they are rejected, because the numbers below go with DMR MODE too. Something else goes together with it. In 23 windows of the older samples, a Color Code from 9 on was entered and came back one lower, in the export and in the picture, and all 23 channels have DMR MODE 2 or 3. The numbers from 0 to 8 came back as entered, and with DMR MODE 0 and 1 all did. So with these two modes the box takes the numbers in another way. The file has what the export has, in each case.

**Talk Around(Simplex)** stays as section 14 has it. 1,120 more pictures agree, with Reverse and without, for all types.

### What the older samples say to it

The pictures of all older windows of channels were compared again with the four rules, 2,359 with all builds. All agree, whatever the time at which they were taken. The lines that section 14 rested on, `tick-01-d` (23) and `tick-07` (18), are two cases of the rules. No older line with 15 and DMR MODE 2 or 3 was ever opened, and none with Reverse and a tone in only one of the two boxes and a Squelch Mode that needs a tone. That is why the older rounds couldn't find these two.

### The other fields

- Every box, tick and text in the windows of the 28 samples was compared, not only these. New in the self-test is the button with the name of the contact, which older rounds had left out. Its letters are in colours, so it is compared as a whole: in 3,478 pictures of all samples each name has one drawing, and each drawing one name, for the black and the grey ones each. One more is empty, and so is the cell of the export.
- R5toneBot and R5ToneEot agree with the rule that was there: the line after the number of the export; the first line that is there, if that one isn't. See below.
- A text that is marked, white on blue, ends where the blue ends: the last letter `f` reaches out of it, and that part isn't drawn. The self-test compares how much ink a text has, and learned this letter from both kinds together. The new samples, whose names often end in `Off`, brought this up. It learns them apart now.

### A line that isn't there: which cases have a picture?

*This is the state of the ninth round. For R5toneBot and R5ToneEot section 17 has the case that was missing here, and it has the cases of an empty list.*

The lists of 5Tone Encode in the new samples have no gap. Nine older ones with opened windows of channels have some: `wanted-08-a`, `-alias`, `-amateur`, `-b`, `-c`, `-commercial-8`, `-d`, `-e`, and `tick-01-b`. So the rule for R5toneBot and R5ToneEot was tried on them, case by case, in the pictures of the main build:

| The line that is named | Boxes | They show |
|---|---|---|
| is there, and lines in front of it are missing | 40 | its own number. "The n-th code of the list" is wrong in all 40 |
| is missing in front of the first code | 33 | the first code |
| is missing behind the last code | 160, all in the new samples | the first code |
| is missing between two codes | none | |

For the last case "the first code" and "the next code that is there" both fit all pictures. So the analysis looks now, for every box that shows the first line for a missing one, in which of these places the missing line of its pictures is. Where one is between two others, only "the first line" is left, and the rule counts everywhere. Where none is, the rule counts only for the places that a picture has, and **the box is unknown for the others**:

| Box | Pictures of a missing line | Unknown |
|---|---|---|
| Priority Zone A and B, Startup Zone A and B, Roaming Zone, MEM Zone(A) | between two others: `wanted-02-b` to `-e`, `wanted2-02-f`, `wanted2-03-a`, `-c`, `wanted2-04-b`; also in front or behind | nothing |
| Channel: R5toneBot, R5ToneEot | in front, behind | between two others |
| Channel: 2TONE Decode | only the number 0, which is no line at all, also with lists that begin with line 2 or 4 | each line that isn't there |
| Alarm Setting: Analog Emergency Channel | one state: `program-only-ok-alarm-filled-entered-0`, in which nothing was entered. The file names line 1, a digital channel; the first analog one is line 2, and the box shows it | behind the last analog channel, between two, and a channel that doesn't exist |
| Zone: B Channel | 12 pictures: line 1 is missing, and the zone has higher ones only. The first member has the lowest number in all of them | a line that isn't in front of all members, or a zone whose first member hasn't the lowest number |

The older results gave the first line in all these cases. For 2TONE Decode and Analog Emergency Channel that was taken over from the boxes for zones, though no text said it. The number that is in the file stands beside the unknown value, and the cells of the export are given as before.

### Settings that no picture has together

- **DMR MODE 1 with Simplex `On`, and 2 or 3 with Simplex `Off`.** No file has them: none of 166,692 lines of channels in 7,643 files. The box DMR MODE was unknown there before. Color Code and Talk Around(Simplex) were taken over from the other pairs; now they are unknown, too.
- **DMR MODE 0 with Simplex `Off`** has pictures with the Color Codes 1, 3, 6, 9, 11 and 14. The other ten numbers are unknown there. 15 is the one that shows as another number with other modes; for the rest nothing points to another number, but no picture shows them. Talk Around(Simplex) has 16 combinations with Reverse and the type of the channel for this pair; eight of them have no picture and are unknown, too: all four of `D+A TX D`, both with Reverse of `D-Digital`, and `On` with Reverse for the two other types. No open sample has any of these.

Taken over then, and marked in the layout: the windows of Channel VFO A and B, and two boxes of the line of AM Air that has no record. No picture shows either, and both are unknown since the tenth round (section 17).

### Time and memory

The analysis with all samples takes 9 to 18 minutes on the same computer and 6.1 GB. With the new samples it needed 8.2 GB at first. The smaller form in which the controls kept the long lists is a part of the analysis itself now; the layout is the same with it and without it. The self-test needs 5.6 GB and the controls 6.2 GB, all their processes together.

### Would it have been found without these samples?

No. The control `first` takes all samples away that were added after the plan's, `wanted3-*` too, and reads these 107 with the layout found without them. Squelch Mode, Optional Signal and Band Width come out with fewer rules, and are unknown 5,719, 3,443 and 2,683 times instead of the value. None of these is wrong: the analysis knows that Reverse has to be looked at, because its table of settings to try names it now. Color Code is wrong 186 times: without these samples nothing says that the box shows something else than the export. The three files with friends in far lines are refused, as all others with lines above 65,535.

The control `records` showed how much the result needs all samples in another place: without the 111 samples with one setting, the frequencies of Priority Channel 2, two columns of the scan lists, are read one byte too early. With all samples they are where the number of that channel is.

## 17. The tenth round: what no picture shows

Two things came: six samples `rehearsal3-*`, whose windows were photographed as soon as they stood, and `anytone-rdt-d578uv-no-picture.md`, a list of cases in which the export has a value and no picture shows what the window has. At the end came two more samples, `zonebox-1` and `zonebox-2`, for one question about MEM Zone(B).

### The ninth result on samples that it hadn't seen

It read all six files, without a note. In the 144 lists of their exports no cell was another one. Of 1,559 entries in windows two were: "5Tone Setting: Information Function Name" with the option `Msg Group`, in `rehearsal3-random-01`, line 2, and `rehearsal3-random-02`, line 1. The records have the text of the box Information ID there; the pictures `rehearsal3-random-01-first-097` and `rehearsal3-random-02-first-106` show an empty box, and the reader has that. It is the same as in seven older samples (section 13). In 649 pictures no box and no tick was another one.

58 boxes that the reader called unknown have a picture now. **R5toneBot and R5ToneEot with a code that is missing between two others**: `rehearsal3-edited-01` has the codes 3, 5, 9 and more, `rehearsal3-long-01` 2, 5, 8 and more, `rehearsal3-random-01` and `-02` 2, 4 and more. The boxes name code 4 in the first, 3 or 4 in the second and 3 in the last two, and all 58 show the first code, 28 times in R5ToneEot (for example `rehearsal3-random-02-first-130`) and 30 times in R5toneBot (`-first-115`). 54 of these pictures are from before any key, four were taken later in the same windows. "The next code that is there" is wrong in each of them. So the first code is shown wherever the missing one is, and this condition isn't unknown any more. The older samples with such lists agree in all three builds.

The other rules of section 16 were tried on the 131 windows of channels that were photographed at once. They fit each of them: Band Width, Optional Signal, Squelch Mode, Color Code, Talk Around(Simplex), DMR MODE. What these pictures show stands in the analysis as a table of its own.

### The list, case by case

"Settled" means: pictures show it, and the samples are named. All pictures of the main build are counted, and those of the other builds agree. The layout can name fewer pictures at a rule: there only those stand that the analysis took it from.

| Case | What is given now | Why |
|---|---|---|
| 1. Digital contact, Call Type and TG/DMR ID of an `All Call` behind a missing line | unknown, as before | one picture, `edited-02-0`, is the only one. `rehearsal3-long-02` has one more such line, 10861, without a picture. Behind a missing line `Group Call` and `Private Call` are settled: 33 pictures, for example of `wanted-08-d`, `tick-01-b`, `rehearsal3-random-01` |
| 2. Digital contact, `All Call` with `Ring` | unknown, as before | no picture |
| `All Call` with `Online Alert` (named under 2) | **`None`; was unknown** | see below |
| 3. Radius in feet, for numbers for which the possible factors disagree | unknown, as before | 65 pictures in feet, with `rehearsal3-random-01-58` and `-59` (6201 and 11558 feet) among them. None shows one of these numbers. The list has 46, the reader 88: see below |
| 4. Radius, if the unit isn't seen | settled | the unit is in the file, so it is always known there. Pictures show both: feet in 25 samples (`random-02`, `wanted-08-a`, `rehearsal3-random-01` ...), metres in 349 (`random-01`, `edited-01` ...) |
| 5. 2TONE Decode, if the table 2Tone, Decode isn't seen | settled for 0 and for a line that is there; the rest as before | the table is in the file. For 0 the first line that has something is shown: lists that begin with line 1 (411 samples), 2 (`wanted-08-b`, `-commercial-8`, `-d`, `rehearsal3-random-02`), 3 (`rehearsal3-edited-01`) and 4 (`wanted-08-e`). An empty table: an empty box (335 samples). A line that is there: twelve samples, `single-channel-2TONE_Decode-a` and others |
| 6. AM Air, Name behind a missing line | settled | 18 pictures in `edited-12`, `tick-01-b`, `wanted-08-a`, `-alias`, `-amateur`, `-b`, `-c`, `-commercial-8`, `-d`, `-e`. The name is in the record of the line |
| 7. Channel VFO A and B | **unknown, every field of the window; were taken over from the other channels** | no picture, see below |
| DMR MODE 1 with Simplex `On`, 2 or 3 with `Off` | unknown, as before, with Color Code and Talk Around(Simplex) | no file has them, `rehearsal3-*` neither |
| DTMF ID, 2Tone ID, 5Tone ID with a line that the list doesn't have | unknown, as before | |
| 2TONE Decode with a number other than 0 that the table doesn't have | unknown, as before | |
| Hot Key: Content with a line that isn't there | unknown, as before | |
| Hot Key: Digi Call Type, `Person Call` or `All Call` with Call Object `Off` | unknown, as before | |
| Contacts, Call Alert: `Group Call` with `Ring`, `All Call` with `Ring` or `Online Alert` | unknown, as before | `Group Call` with `Online Alert`: 34 pictures, `None` |
| Digital contacts, Call Alert: `Group Call` or `All Call` with `Online Reminder`, `Group Call` with `Ring` | unknown, as before | |
| A choice given as a number that no sample has | unknown, as before | each text that the reader gives for a choice was looked for in the pictures. All are there but 19 tones of CTCSS, which the window writes as the export does |
| Roaming Zone, names with `\|` in them | the cell of the export is as it is; `members` has the numbers of the lines, so the reader can always tell the members apart | |

**`All Call` with `Online Alert`.** Five pictures show `None` (`random-05-69`, `random-07-70`, `random-16-70`, `random-17-71`, `random-23-70`), and `edited-02-0` too. All were taken after a Tab, so they weren't used alone. Now 21 windows of digital contacts have two pictures, one from before any key and one from after the Tab (15 of `rehearsal3-*`, six of `wanted3-01-*`). In none of them another box than the one with the focus is drawn otherwise. So the Tab changes nothing in this window, and the six pictures count. For a `Group Call` pictures from before any key show the same. For the window Contact/Talk Groups there is no picture of an `All Call` with an alert at all; it stays unknown there.

**88 or 46 numbers.** With 0.3048 m for a foot and with 3.28084 feet for a metre 46 of the numbers up to 30000 give different feet. The analysis asks more: which numbers does any factor change that fits all pictures and that is the exact one, written with fewer decimals? 3.2808398 is such a factor. It gives another number for 42 more. Nothing in the samples speaks against it, so these are unknown too. If the CPS has one of the two factors of the list, the number would be the same for these 42; the samples don't tell.

### Cases that aren't on the list

Each box that names a line of a list was gone through again: in which states of the list is there a picture? A box was given as empty with an empty list before, whether or not a picture showed that. And an export that writes one text for each missing line was taken as the text of the window. In this table pictures of all three builds are counted.

| Box | State | Pictures | Now |
|---|---|---|---|
| Alarm Setting: Digital Emergency Channel | no digital channel at all | none (14 files) | unknown; was empty |
| Auto repeater: Roaming Zone | no roaming zone | none (23 files) | unknown; was empty |
| Auto repeater: Auto Repeater(UHF), (VHF); AM/FM: FM and AM Work Channel | the list is empty, a line is named | none (no file) | unknown; was empty |
| Channel: R5toneBot, R5ToneEot | 5Tone Encode is empty, the number isn't 0 | none (no file). With 0: `customize`, 695 windows of each | unknown; was `customize` |
| Channel: Radio ID | the line isn't there, but others are | none (no file either). With an empty list: empty, 173 windows | window and export unknown; were empty |
| Channel: Scan List | the same | none (no file either). With an empty list: `None`, in `wanted2-03-a` and `-c` | window and export unknown; were `None` |
| Scan List: Priority Channel 1 | the channel isn't there | none. Two exports have empty cells | window unknown; the export is given as before |
| AM Air, line 1 without a record | the line was deleted. A new codeplug has a record there, and its window is in pictures | none. `edit-am-delete-1` and `-1-2` have the export | Frequency[MHz] and Scan of the window unknown, like the Name; the cells of the export are given as before |

These states are settled, and stay: an empty box for Analog Emergency Channel without an analog channel (45 pictures), DTMF ID, 2Tone ID, 5Tone ID and 2TONE Decode with empty lists (`needed-channel-08-0` and others), and all boxes of zones but none of roaming zones; `Current Channel` for Report Channels, wherever the missing line is; an empty contact of a channel (39 pictures). GPS Roaming: Zone is empty for each line that is missing, in front (`wanted-08-b`), between (`wanted-08-a`) or behind (`random-11`). With an empty list each line is missing, and there is nothing else to show; so it is given as empty there too, though no picture has just this.

### MEM Zone(B): `zonebox-1` and `zonebox-2`

What does the box show if the codeplug has zones, but none on line 1? Until then no window that was opened again had this case, neither for MEM Zone(A) nor for (B). The two samples were made for this: a new codeplug, channels and zones imported, no window confirmed, saved, opened again, and the tab Work Mode photographed as soon as it had been clicked.

| Sample | Lines of the zones | The file names, for (A) and (B) | Picture | MEM Zone(A) | MEM Zone(B) |
|---|---|---|---|---|---|
| `zonebox-1` | 4, 9, 15, 23 | line 1 | `zonebox-1-first-002` | KESTREL HILL, line 4 | KESTREL HILL, line 4 |
| `zonebox-2` | 17, 26, 40, 58, 142 | line 1 | `zonebox-2-first-002` | COPPER LANE, line 17 | COPPER LANE, line 17 |

So the box shows the first zone if the file names a line in front of all zones. For a line between two zones or behind the last one there is still no picture of (B), and "the first" and "the next one" both fit: unknown. (A) has pictures of a line between two others and shows the first zone there too.

### Pictures just before OK

The analysis compared the boxes with a missing line only with windows that were opened again, because only for these the file is known byte by byte. One box, Analog Emergency Channel, had an entry of its own for a picture just before OK (`<name>-entered-<n>`). For the other boxes such pictures weren't looked at, and that is why the one for MEM Zone(B) was missed.

Such a picture counts if the file at that time can be told: nothing was entered in the box, its window hadn't been confirmed before, and no step before writes the box. Then the file still has the number of the baseline. Which steps write a box is told by the saved files: the analysis takes the samples in which its window was never confirmed, and looks where the number isn't that of the baseline any more. It now does this for every box of a window that is there once, if no window that was opened again shows it with a missing line.

| Box | Pictures just before OK | Result |
|---|---|---|
| Work Mode: MEM Zone(B) | `rehearsal3-edited-02-entered-1`: a new codeplug, the zones are 3, 6, 11 and 27, and the box shows the zone of line 3 | not needed: `zonebox-*` show the case in windows that were opened again. The picture agrees with them |
| the same | `wanted2-03-a-entered-2`, `-b-`, `-c-`: the first zone, line 3 | they don't count: the tab Power-on had been confirmed before, and OK in Optional Setting can write the box (see below) |
| AM/FM: FM Work Channel | `tick-01-b-entered-21`, `wanted-08-alias-entered-21`, `-amateur-entered-22`, `-d-entered-22`, `-e-entered-21`: the first line of the list | they don't count, for the same reason. Without a confirmed tab the file keeps line 1 (`records-FM-place-2` and others). Unknown, as before |
| Alarm Setting: Digital Emergency Channel | `random-06-entered-79`, `-07-`, `-08-`, `-23-`, `rehearsal3-edited-01-entered-12` | they don't count: channels had been imported, and an import makes the file name the first digital channel (184 samples in which the window was never confirmed). `random-07-entered-79` shows line 13, which was the first one when the channels were imported, though line 1 is digital in the end. Unknown, as before |
| Alarm Setting: Analog Emergency ID; AM Work Channel; Auto Repeater(UHF), (VHF); Roaming Zone with an empty list | none | unknown, as before |
| Channel: DTMF ID, 2Tone ID, 5Tone ID | windows of channels that were imported with a number whose line is empty | they don't count: the import itself writes the first line of the list. So it is in all channels that were looked at, also in those that weren't opened. Unknown, as before |

**OK in Optional Setting can write boxes that nobody touched.** In nine samples FM Work Channel went from line 1, which wasn't there, to the first line, though nothing was chosen in the tab AM/FM: `wanted2-02-a` to `-f` and `wanted2-03-a` to `-c`. In seven samples MEM Zone(B) went to the first zone in the same way: `wanted2-02-a` to `-f` and `rehearsal3-edited-01`. Other windows had been confirmed in them too, and lists were edited. Besides the imports, the only step that all of them have in common is OK in a tab of Optional Setting, and an import alone leaves line 1 in the file (`records-FM-place-2`, `zonebox-1`). So a picture that was taken after such a step says nothing about a line that isn't there.

### Channel VFO A and B

The lines 4001 and 4002 of the channels have a window each. The analysis looks through the pictures of all samples for one of them, and there is none. The ninth result gave the values by the rules of the other channels. That is likely, but nothing shows it: these rules hang on settings of the same line, and the line of a VFO could have rules of its own. So all 58 fields of the window are unknown for these two lines, in every file. The condition is the number of the line and nothing else.

What the exports settle stays. Six samples `column-vfo-*` change cells of these two lines by an import, and every file has both lines in its export: each cell comes back from the same bytes as in the other lines. Ten fields of the window are in no column, "Analog APRS Report Freq", "BT Hands Free", "Compander", "Custom Scrambler", "Digital Encryption", "Multiple key", "Random key", "SMS Forbid", "Scrambler Set" and "TX Interrupt". For them the samples don't even show that the bytes of these two records mean the same.

The reader before and after this step was compared on 4,291 files. In each file the 58 fields of the two lines are otherwise, and nothing else.

### What else rests on "the CPS doesn't show it"

A sentence of that kind had been the reason to take the windows of the VFO over. So all places with such a sentence were looked at again:

| Place | What it rests on | What the reader gives |
|---|---|---|
| Record 101 of FM and of AMAir: it is in every file, and "the CPS neither shows nor exports it" | no export has a line 101, no window of one was opened, and an import fills 100 lines. It has the same bytes in all samples. That the CPS has no window for it is **not** shown | it stands apart, under `not_exported`, with values by the rules of the other lines. Nothing shows these values, neither the cells nor the fields; `anytone-rdt-d578uv-output.md` says that they aren't to be compared |
| APRS, columns "APRS TG" and "Transmission Frequency [MHz]", "which no window shows" | `wanted-19-*`: these columns were changed by an import, and all six pictures of the window APRS are the same | only the cells of the export, which the exports settle; nothing about a window |
| Hot keys and lines of `5Tone information` without a record | pictures of their windows | what the pictures have |
| The three keys (AES, ARC4, Encryption Code): their windows open with an empty box | the notes on the samples, and pictures | the key as it was typed, by the rule of the plan |

### The self-test and the controls

The self-test asks in part 10 what the opened windows had: which lines were missing, and which lists were empty. Then it writes each number into copies of samples and looks whether the reader says unknown just where no window had it: with lists that have gaps, with empty lists, and without a digital channel. For the lines 4001 and 4002 it looks for a picture itself, goes through nine samples, and writes each code of 26 settings into both lines: the cell of the export has to follow, and every field of the window has to stay unknown. Without the entry in the layout the test fails. The control `pictures` adds a made-up picture of one of these windows: the line has to go from the entry of the layout then.

For MEM Zone(A) and (B) part 10 looks at the drawings in the pictures of `zonebox-*`, and writes each of the 256 numbers into both boxes in copies of four samples: (A) has to show the first zone for each missing line, (B) only for one in front of all zones. With the layout before this correction the test fails. The control `pictures` takes the pictures of `zonebox-*` away: the picture just before OK takes their place then, and without that one too no case of (B) is known.

**One control had stopped instead of writing a wrong text.** In it, `CTCSS/DCS` in Squelch Mode is read as `Optional Signal` in all pictures. The analysis takes a text that the box shows instead of others as one that is shown with every type of channel; that is right for `Carrier`. With the changed table `Optional Signal` was such a text as well. But the box replaces this one itself, by `Carrier`, where there is no optional signal. So the pictures seemed to contradict each other, and the run stopped. The condition was too wide: a text is only shown always if the box never replaces it. This is what the analysis asks now. The layout from the right table is the same with both conditions, and the control ends as its script expects: `CTCSS/DCS` has the other text in the layout.

### Time and memory

In the final runs the analysis with all samples took 12 minutes and 6.4 GB, the self-test 33 minutes and 4.2 GB, and the five controls 66 minutes and 6.3 GB, all their processes together, one run after the other. Parts of the controls' memory that lay idle were moved to the swap space for that.

### Would it have been found without these samples?

No. The control `first` takes all samples away that were added after the plan's, `rehearsal3-*` and `zonebox-*` too, and reads these 115 with the layout found without them.

- **Unknown instead of the value:** Squelch Mode 6,743 times, Talk Around(Simplex) 4,344, Optional Signal 3,747, Band Width 2,931, R5ToneEot 161 and R5toneBot 154 times. MEM Zone(B) is unknown in both `zonebox-*`. None of these is wrong.
- **Wrong:** Color Code, 207 times. Without these samples nothing says that the box shows something else than the export.
- **Otherwise, but not wrong:** in 36 cells of scan lists the reader says in addition that a line is missing. The cells are the same.
- **Refused:** the 14 files with lines of digital contacts above 65,535.

## 18. The eleventh round: the second and the third set, and lines without a record

The frozen result of the tenth round was checked on the third set of held-back samples. 215 values of the main build were wrong, and 207 each of the other two (`anytone-rdt-d578uv-check-differences-5.md`). Both sets are open samples now: `fresh-random-*` and `fresh-edited-*` are the second one, `third-random-*`, `third-edited-*` and `third-long-*` the third.

### The cause of each case

Looked at in the files themselves, and compared with exports, records and pictures.

**1. Hot Key: Call Object, box and column 4 of the export: 104 values, 52 keys in each build.** The record of a key holds the number of the contact's line, not the contact. In these samples a contact was put in above; all contacts below moved down by one line, and the number in the key stayed. Now no contact stands on that line. The decoder said that the line is missing, and unknown, because no sample had shown this. All 52 boxes and cells are empty. In each of them the missing line is between two contacts that are there.

That is something else than a chosen contact that was *deleted* (`wanted-03-contact-a`): there the CPS writes 0 into the key itself, and shows `Off`. The two are told apart in the file.

**2. Columns 5 and 7 of the same export, 100 values.** This isn't the same case as 1, though it has the same origin. The two columns are those of the contact of **key 1**, on each digital key. Where key 1 names a line without a contact, they have an empty cell and `-1`, on all digital keys, also on those whose own contact is there. In `third-edited-04` key 1 is a `Menu` key: the columns were right there, though 11 keys lost their contact.

**3. Hot Key: Digi Call Type, one value.** `Group Call` on a key whose contact isn't there shows as `Off`. The rule was known for the number 0 only (Call Object `Off`). The condition was too narrow; the reason is the same line that is missing as in case 1. The export has `Group Call`, as the file. It rests on one key in each build (`third-edited-04`, key 18), beside the two keys of `wanted-03-contact-a` with Call Object `Off`. With a contact missing between two others the pictures also have `Off` (6 keys), `Hot Text` (23), `Call Tip` (7) and `State Information` (15), and each shows itself; none has `Person Call` or `All Call`.

**4. Zone: A Channel, 8 values, two zones of `third-edited-09`.** The zones 4 and 21 name line 14 of the channels. That channel was moved up by one line. The three cells of the export are empty. They are given now, 6 values. **The box in the window stays unknown, 2 values**: there is no picture of the window of either zone, and the difference list says "empty" from the export only. It would be a guess: the box B Channel beside it shows the first member where the export has an empty cell (section 11).

**5. APRS Map Icon with `_`, 2 values.** The decoder is right. `_` was typed, the file has it, the export has it, and it can be copied out of the window that was opened again. The box is so low that the line of `_` isn't drawn in it; other letters lose their lowest rows there too. 26 older pictures with this sign have no dot in the box either.

### Which other boxes and cells have the same mistake?

The mistake behind the cases 1 to 4 is one of the layout, not of a single box: "a line that isn't there" was one condition. But there are five cases: the missing line is in front of all that are there, between two of them, or behind the last one; the list is empty; or the number is 0 and no line at all. For the boxes that offer only some of the channels there is one more, a line that is there but isn't offered. What a box shows was known for some of these cases and was given for others too, or was called unknown for all of them although some are shown.

Now the layout has for each box and each cell the cases that were seen for just this box or cell, each with its samples, and the decoder gives a value for these only. Nothing is taken over from one box to the next, nor from one case to another. The table has all of them. *Both tables are those after the fourteenth round, with the samples `asked4-*`, `asked5-*` and `allcall-*` (sections 19 to 21).* Where a table says "no sample shows it", that is a limit: the box or cell is unknown then. The list of all limits, and what each can be told from, is in section 20; those of the contacts are in section 21. "Empty" means an empty box or cell; the number is how many pictures, or files, show it, if there are more than are named.

| box (bold) or cell | the line is in front of all others | between two others | behind the last | the list is empty | the line has another record on it now |
|---|---|---|---|---|---|
| **AM/FM: AM Work Channel** | can't be: line 1 is always there, also without a record | no sample shows it | the first line that is there: `asked5-1-c2-2-first-004`, `asked5-1-e1-2-first-002` | can't be; with no record in the list the box shows `1`: `asked5-1-d1-first-002` | the box has the number of the line, whatever record is on it |
| **AM/FM: FM Work Channel** | the first line that is there: `asked4-a7-a-first-002`, `asked4-a7-b-first-002` (5) | the first line that is there: `asked5-1-b1-first-002`, `asked5-1-b2-first-004` (3) | the first line that is there: `asked5-1-c1-first-002`, `asked5-1-c2-2-first-004` | empty: `asked4-a7-c-first-002`, `asked5-1-d1-first-002` (3) | the box has the number of the line, whatever record is on it |
| **APRS: Report Channel 1** | `Current Channel`: `asked5-1-d2-1-first-011`; there, but not offered: `Current Channel`: `asked5-2-a-first-001`, `asked5-2-g-first-001` | `Current Channel`: `asked5-1-b1-first-011`, `asked5-1-c2-1-first-011` (10); there, but not offered: `Current Channel`: `asked5-2-b-first-002`, `asked5-2-d-first-002` (6) | no sample shows it | no sample shows it | its text: `asked5-11-3b`, `asked5-gap-c` (3), new text of the record: `asked5-11-3a` |
| **APRS: Report Channel 2** | `Current Channel`: `asked5-1-d2-1-first-011`; there, but not offered: `Current Channel`: `asked5-2-a-first-001`, `asked5-2-g-first-001` | `Current Channel`: `asked5-1-b1-first-011`, `asked5-1-c1-first-011` (7); there, but not offered: `Current Channel`: `asked5-2-b-first-002`, `asked5-2-d-first-002` (6) | there, but not offered: `Current Channel`: `wanted-08-e-82` | no sample shows it | its text: `asked5-11-3b`, `asked5-gap-c` (3), new text of the record: `asked5-11-3a` |
| **APRS: Report Channel 3** | `Current Channel`: `asked5-1-d2-1-first-011`; there, but not offered: `Current Channel`: `asked5-2-a-first-001`, `asked5-2-g-first-001` | `Current Channel`: `asked5-1-b1-first-011`, `asked5-1-c1-first-011` (8); there, but not offered: `Current Channel`: `asked5-2-b-first-002`, `asked5-2-c-first-001` (5) | no sample shows it | no sample shows it | its text: `asked5-11-3b`, `wanted-08-c`, new text of the record: `asked5-11-3a` |
| **APRS: Report Channel 4** | `Current Channel`: `asked5-1-d2-1-first-011`; there, but not offered: `Current Channel`: `asked5-2-a-first-001`, `asked5-2-g-first-001` | `Current Channel`: `asked5-1-b1-first-011`, `asked5-1-c1-first-011` (8); there, but not offered: `Current Channel`: `asked5-2-b-first-002`, `asked5-2-c-first-001` (5) | no sample shows it | no sample shows it | its text: `asked5-11-3b`, `wanted-08-d` (3), new text of the record: `asked5-11-3a` |
| **APRS: Report Channel 5** | `Current Channel`: `asked5-1-d2-1-first-011`; there, but not offered: `Current Channel`: `asked5-2-a-first-001`, `asked5-2-g-first-001` | `Current Channel`: `asked5-1-b1-first-011`, `asked5-1-c2-1-first-011` (11); there, but not offered: `Current Channel`: `asked5-2-b-first-002`, `asked5-2-c-first-001` (5) | no sample shows it | no sample shows it | its text: `asked5-11-3b`, new text of the record: `asked5-11-3a` |
| **APRS: Report Channel 6** | `Current Channel`: `asked5-1-d2-1-first-011`; there, but not offered: `Current Channel`: `asked5-2-a-first-001`, `asked5-2-g-first-001` | `Current Channel`: `asked5-1-b1-first-011`, `asked5-1-c1-first-011` (8); there, but not offered: `Current Channel`: `asked5-2-b-first-002`, `asked5-2-c-first-001` (5) | no sample shows it | no sample shows it | its text: `asked5-11-3b`, `edited-12` (3), new text of the record: `asked5-11-3a` |
| **APRS: Report Channel 7** | `Current Channel`: `asked5-1-d2-1-first-011`; there, but not offered: `Current Channel`: `asked5-2-a-first-001`, `asked5-2-g-first-001` | `Current Channel`: `asked5-1-b1-first-011`, `edited-12-8`; there, but not offered: `Current Channel`: `asked5-2-b-first-002`, `asked5-2-d-first-002` (6) | no sample shows it | no sample shows it | its text: `asked5-11-3b`, `wanted-08-d` (3) |
| **APRS: Report Channel 8** | `Current Channel`: `asked5-1-d2-1-first-011`; there, but not offered: `Current Channel`: `asked5-2-a-first-001`, `asked5-2-g-first-001` | `Current Channel`: `asked5-1-b1-first-011`, `edited-12-8` (4); there, but not offered: `Current Channel`: `asked5-2-b-first-002`, `asked5-2-c-first-001` (5) | no sample shows it | no sample shows it | its text: `asked5-11-3b`, `wanted-08-d` |
| **Alarm Setting: Analog Emergency Channel** | the first line that is offered: `asked5-1-a1-first-012`, `asked5-1-a2-first-012` (3); there, but not offered: the first line that is offered: `asked5-1-d1-first-012`, `asked5-1-e1-1-first-012` (3) | the first line that is offered: `asked4-a6-b-first-001`, `asked5-1-b2-first-012` | the first line that is offered: `asked5-1-c1-first-012` | empty: `asked4-a6-h-first-001`, `single-alarm-Analog_Alarm_Time_s-a-0` (28) | its text: `asked4-a6-a`, `asked5-11-3b` (3), new text of the record: `rehearsal3-edited-01` (6) |
| **Alarm Setting: Analog Emergency ID**, lines of DTMFEncode | no sample shows it | the first line that is there: `asked4-a6-k-first-001` | no sample shows it | empty: `asked5-1-a3-first-012`, `asked5-1-e1-2-first-012` (10) | the box has the number of the line, whatever record is on it |
| **Alarm Setting: Analog Emergency ID**, lines of 5ToneEncode | no sample shows it | no sample shows it | no sample shows it | empty: `asked4-a6-i-first-001`, `asked5-1-d2-2-first-012` | the box has the number of the line, whatever record is on it |
| **Alarm Setting: Digital Emergency Channel** | the first line that is offered: `asked5-1-a1-first-012`, `asked5-1-a2-first-012` (3) | the first line that is offered: `asked5-1-b2-first-012`; there, but not offered: the first line that is offered: `asked4-a6-b-first-001` | the first line that is offered: `asked5-1-c1-first-012` | empty: `asked4-a6-g-first-001`, `asked5-1-d2-1-first-012` (5) | its text: `asked4-a6-b`, `asked5-11-3b` (3), new text of the record: `asked5-11-3a` (4) |
| **Auto repeater: Auto Repeater(UHF)** | no sample shows it | no sample shows it | no sample shows it | no sample shows it | its text: `asked5-11-3b` |
| **Auto repeater: Auto Repeater(VHF)** | no sample shows it | no sample shows it | no sample shows it | no sample shows it | its text: `asked5-11-3b` |
| **Auto repeater: Roaming Zone** | the first line that is there: `asked5-1-a1-first-010`, `asked5-1-a2-first-010` (3) | the first line that is there: `asked5-1-b1-first-010`, `asked5-11-4b-first-006` (17) | the first line that is there: `asked5-1-c1-first-010`, `asked5-1-c2-2-first-010` (4) | empty: `asked4-a7-o-first-002`, `asked4-a7-p-first-002` (4) | its text: `asked5-11-3b`, new text of the record: `asked5-11-3a` (4) |
| **Other: Priority Zone A** | the first line that is there: `asked5-1-a1-first-006`, `asked5-11-3a-first-006` (13) | the first line that is there: `asked5-1-b1-first-006`, `asked5-11-4a-first-004` (11) | the first line that is there: `asked5-1-c1-first-006`, `asked5-1-c2-2-first-006` | empty: `asked5-1-d1-first-006`, `single-Other-HandOpMode-a-0` (25) | only the record itself with a new text: `asked5-11-3b` |
| **Other: Priority Zone B** | the first line that is there: `asked5-1-a1-first-006`, `asked5-11-3a-first-006` (13) | the first line that is there: `asked5-1-b1-first-006`, `asked5-1-e1-2-first-006` (6) | the first line that is there: `asked5-1-c1-first-006`, `asked5-1-c2-2-first-006` | empty: `asked5-1-d1-first-006`, `single-Other-HandOpMode-a-0` (25) | only the record itself with a new text: `asked5-11-3b` |
| **Power-on: Startup Channel A**, when the zone isn't there | no sample shows it | the first line that is there: `asked5-1-b1-first-008`, `asked5-11-4b-first-008` (17) | the first line that is there: `asked5-1-c1-first-008`, `asked5-1-c2-2-first-008` (3) | `VFO`: `asked4-a7-l-first-002`, `asked5-1-d2-1-first-008` (3) | no sample shows it |
| **Power-on: Startup Channel A**, when the zone has fewer members | `VFO`: `wanted2-02-a`, `wanted2-02-b` (4) | the same | the same | - | - |
| **Power-on: Startup Channel B**, when the zone isn't there | no sample shows it | the first line that is there: `asked5-1-b1-first-008`, `asked5-1-e2-first-008` (9) | the first line that is there: `asked5-1-c1-first-008`, `asked5-1-c2-2-first-008` (4) | `VFO`: `asked4-a7-l-first-002`, `asked5-1-d2-1-first-008` (3) | no sample shows it |
| **Power-on: Startup Channel B**, when the zone has fewer members | `VFO`: `wanted2-02-f` | the same | the same | - | - |
| **Power-on: Startup Zone A** | the first line that is there: `asked5-1-a1-first-008`, `asked5-1-a2-first-008` (4) | the first line that is there: `asked5-1-b1-first-008`, `asked5-11-4b-first-008` (17) | the first line that is there: `asked5-1-c1-first-008`, `asked5-1-c2-2-first-008` (3) | empty: `asked4-a7-k-first-002`, `cell-power-on-text-1-0` (19) | only the record itself with a new text: `asked5-11-3a` (4) |
| **Power-on: Startup Zone B** | the first line that is there: `asked5-1-a1-first-008`, `asked5-1-a2-first-008` (4) | the first line that is there: `asked5-1-b1-first-008`, `asked5-1-e2-first-008` (9) | the first line that is there: `asked5-1-c1-first-008`, `asked5-1-c2-2-first-008` (4) | empty: `asked4-a7-k-first-002`, `cell-power-on-text-1-0` (19) | only the record itself with a new text: `asked5-11-3a` (2) |
| **Work Mode: MEM Zone(A)** | the first line that is there: `asked5-1-a1-first-004`, `asked5-1-a3-first-004` (8) | the first line that is there: `wanted2-03-a-after-06`, `wanted2-03-c-after-06` | no sample shows it | empty: `asked5-1-d1-first-004`, `asked5-1-d2-2-first-002` (8) | only the record itself with a new text: `asked5-11-3a` (5) |
| **Work Mode: MEM Zone(B)** | the first line that is there: `asked5-1-a1-first-004`, `asked5-1-a3-first-004` (8) | no sample shows it | no sample shows it | empty: `asked5-1-d1-first-004`, `asked5-1-d2-2-first-002` (8) | only the record itself with a new text: `asked5-11-3a` (2) |
| **Hot Key: Call Object**, the window | empty: `asked5-11-2b-first-001:22`, `asked5-11-2d-first-001:13` (4) | empty: `asked4-a2-a-first-001:23`, `asked5-11-1a-first-001:12` (150) | empty: `asked5-4-d-first-001:7` | no sample shows it | as the export |
| **Hot Key: Content**, lines of PrefabricatedSMS | no sample shows it | `Off`: `asked4-a8-a-first-001:13`, `asked5-4-a-first-001:23` (50) | no sample shows it | no sample shows it | its text: `asked5-11-3a`, `asked5-11-3b`, new text of the record: `third-edited-06` |
| **Hot Key: Content**, lines of HotKey_State | no sample shows it | `Off`: `asked4-a8-b-first-001:14`, `asked5-4-b-first-001:24` (40) | no sample shows it | no sample shows it | its text: `asked5-11-3a`, `asked5-11-3b`, new text of the record: `third-edited-06` |
| **Channel: 2TONE Decode** | 0 in the box, no line: the first line that is there: `asked4-a5-c-first-004`, `pair-20-b-0` (1414); no sample shows it | no sample shows it | no sample shows it | empty: `asked4-a1-a-first-001`, `number-channel-Transmit_Frequency-low-0` (2409) | the box has the number of the line, whatever record is on it |
| **Channel: 2Tone ID** | the first line that is there: `asked5-3-g-first-003`, `asked5-own-a-first-001` (9) | no sample shows it | no sample shows it | empty: `asked4-a1-a-first-001`, `single-channel-BT_Hands_Free-a-0` (689) | the box has the number of the line, whatever record is on it |
| **Channel: 5Tone ID** | the first line that is there: `asked5-3-g-first-003`, `asked5-own-a-first-001` (9) | no sample shows it | no sample shows it | empty: `asked4-a1-a-first-001`, `single-channel-BT_Hands_Free-a-0` (689) | the box has the number of the line, whatever record is on it |
| **Channel: AES Digital Encryption** | the line has no number (`Off`), Encryption Key is still filled: `Off`: `asked5-1-a3-first-016` | the line has no number (`Off`), Encryption Key is still filled: `Off`: `asked4-a5-g-first-002`, `asked5-1-b1-first-016` (6) | the line has no number (`Off`), Encryption Key is still filled: `Off`: `asked5-1-c1-first-016`, `asked5-1-c2-2-first-016` | the line has no number (`Off`), Encryption Key is still filled: `Off`: `asked5-1-d2-2-first-016` | no sample shows it |
| **Channel: ARC4 Encryption Code** | the line has no number (`Off`), Encryption ID is empty: `Off`: `asked5-1-a3-first-017` | the line has no number (`Off`), Encryption ID is empty: `Off`: `asked4-a5-g-first-005`, `asked4-a5-h-first-005` (5) | the line has no number (`Off`), Encryption ID is empty: `Off`: `asked5-1-c1-first-017`, `asked5-1-c2-2-first-017` | the line has no number (`Off`), Encryption ID is empty: `Off`: `asked5-1-d2-2-first-017` | no sample shows it |
| **Channel: DTMF ID** | the first line that is there: `asked5-3-g-first-003`, `asked5-own-a-first-001` (9) | no sample shows it | no sample shows it | empty: `asked4-a1-a-first-001`, `fresh-edited-12-12` (1315) | the box has the number of the line, whatever record is on it |
| **Channel: R5ToneEot** | the first line that is there: `asked4-a5-a-first-001`, `rehearsal3-long-02-first-002` (759) | the first line that is there: `asked5-1-b1-first-020`, `third-edited-02-first-024` (184) | the first line that is there: `asked5-1-c1-first-020`, `wanted3-02-ad25-random-first-003` (81) | `customize` (for each number; 10 of them have a picture, 0 and 99 among them): `asked4-a1-a-first-001`, `single-channel-BT_Hands_Free-a-0` (688) | the box has the number of the line, whatever record is on it |
| **Channel: R5toneBot** | the first line that is there: `asked4-a5-a-first-001`, `rehearsal3-long-02-first-002` (749) | the first line that is there: `asked5-1-b1-first-020`, `third-edited-02-first-027` (182) | the first line that is there: `asked5-1-c1-first-020`, `wanted3-02-ad25-random-first-003` (83) | `customize` (for each number; 10 of them have a picture, 0 and 99 among them): `asked4-a1-a-first-001`, `single-channel-BT_Hands_Free-a-0` (688) | the box has the number of the line, whatever record is on it |
| **Channel: Radio ID** | the first line that is there: `asked5-3-c-first-003`, `asked5-3-e-first-003` (17) | no sample shows it | no sample shows it | empty: `asked4-a1-a-first-001`, `number-channel-Custom_CTCSS-low-0` (532) | its text: `asked5-11-3a`, `asked5-11-3b`, new text of the record: `edited-11` (10) |
| **Channel: Receive Group List**, the window | no sample shows it | no sample shows it | no sample shows it | no sample shows it | as the export |
| **Channel: Scan List**, the window | no sample shows it | no sample shows it | no sample shows it | `None`: `wanted2-03-a-after-08`, `wanted2-03-c-after-08` (4) | as the export |
| **Zone: A Channel**, the window | no sample shows it | the first member: `asked4-a3-b-1-first-001`, `asked4-a3-d-first-001` (49); no member is there: empty: `asked4-a9-c-first-004`, `asked5-5-b-first-001` (3) | no sample shows it | no sample shows it | its text: `asked4-a3-a`, `asked4-a3-b-1` (12), new text of the record: `asked5-11-3a` (41) |
| **Zone: B Channel**, the window | the first member, if this is also the next member behind it: `asked4-a15-a-first-007`, `asked5-1-a3-first-021` (54) | the first member: `asked4-a3-c-1-first-001`, `asked5-5-a-first-001` (52); no member is there: empty: `asked5-5-b-first-001` (2). **There, but no member** (only the number of line 1 was seen): the first member: `asked4-a3-b-1-first-005`, `asked4-a3-c-2-first-005` (13); no member is there: empty: `asked4-a9-c-first-004` | no sample shows it | no sample shows it | its text: `asked4-a3-a`, `asked4-a3-b-1` (12), new text of the record: `asked5-11-3a` (41) |
| **Scan List: Priority Channel 1**, the window | `Off`: `asked4-a4-b-first-001` | `Off`: `asked4-a4-c-first-001`, `asked5-5-a-first-007` (47); no member is there: `Off`: `asked5-5-b-first-007` (2) | no sample shows it | no sample shows it | no sample shows it |
| **Scan List: Priority Channel 2**, the window | no sample shows it | `Off`: `asked5-5-a-first-007`, `asked5-5-b-first-008` (46); no member is there: `Off`: `asked5-5-b-first-007` (2) | no sample shows it | no sample shows it | no sample shows it |
| HotKey_HotKey, `export[4]` "Call Object" | empty: `asked5-11-2b`, `asked5-11-2d` (3) | empty: `asked4-a2-a`, `asked5-11-1a` (22) | empty: `asked5-4-d` | no sample shows it | its text: `asked4-a2-a`, `asked4-a2-b-1` (12), new text of the record: `third-edited-02` |
| HotKey_HotKey, `export[5]` "Call Object Call Type" | empty: `asked4-a2-i`, `asked5-11-2d` | empty: `asked4-a2-b-1`, `asked5-4-a` (11) | no sample shows it | no sample shows it | its text: `asked4-a2-a`, `asked4-a2-b-1` (12), new text of the record: `third-edited-02` |
| HotKey_HotKey, `export[7]` "Digi Call Type" | `-1`: `asked4-a2-i`, `asked5-11-2d` | `-1`: `asked4-a2-b-1`, `asked5-4-a` (11) | no sample shows it | no sample shows it | its text: `asked4-a2-a`, `asked4-a2-b-1` (12), new text of the record: `third-edited-02` |
| Channel, `export[9]` "Contact" | empty: `asked5-1-a1`, `asked5-1-a3` (8) | empty: `asked5-1-b1`, `rehearsal3-edited-02` (20) | empty: `asked5-1-c1` | empty: `text-contact-Name-empty` | its text: `asked5-11-3a`, `asked5-11-3b` (28), new text of the record: `edited-01` (20) |
| Channel, `export[10]` "Contact Call Type" | empty: `asked5-1-a1`, `asked5-1-a3` (8) | empty: `asked5-1-b1`, `rehearsal3-edited-02` (20) | empty: `asked5-1-c1` | empty: `text-contact-Name-empty` | its text: `asked5-11-3a`, `asked5-11-3b` (28), new text of the record: `edited-01` (20) |
| Channel, `export[11]` "Contact TG/DMR ID" | `-1`: `asked5-1-a1`, `asked5-1-a3` (8) | `-1`: `asked5-1-b1`, `rehearsal3-edited-02` (20) | `-1`: `asked5-1-c1` | `-1`: `text-contact-Name-empty` | its text: `asked5-11-3a`, `asked5-11-3b` (28), new text of the record: `edited-01` (20) |
| Channel, `export[12]` "Radio ID" | empty: `asked5-3-c`, `asked5-3-e` (6) | no sample shows it | no sample shows it | empty: `allcall-a`, `number-dtmf-M9-short` (1331) | its text: `asked5-11-3a`, `asked5-11-3b`, new text of the record: `edited-03` (20) |
| Channel, `export[22]` "Scan List" | no sample shows it | no sample shows it | no sample shows it | `None`: `wanted2-03-a`, `wanted2-03-c` | only the record itself with a new text: `asked5-11-3a` (18) |
| Channel, `export[23]` "Receive Group List" | no sample shows it | no sample shows it | no sample shows it | no sample shows it | its text: `asked5-11-3b`, new text of the record: `asked5-11-3a` (12) |
| Zone, `export[2]` "Zone Channel Member" (each member) | empty: `asked5-1-a1`, `asked5-1-a3` | empty: `asked4-a3-b-1`, `asked5-1-a2` (19) | no sample shows it | no sample shows it | its text: `asked4-a3-a`, `asked4-a3-b-1` (34), new text of the record: `asked5-11-3a` (34) |
| Zone, `export[3]` "Zone Channel Member RX Frequency" (each member) | empty: `asked5-1-a1`, `asked5-1-a3` | empty: `asked4-a3-b-1`, `asked5-1-a2` (19) | no sample shows it | no sample shows it | its text: `asked4-a3-a`, `asked4-a3-b-1` (35), new text of the record: `third-edited-04` (7) |
| Zone, `export[4]` "Zone Channel Member TX Frequency" (each member) | empty: `asked5-1-a1`, `asked5-1-a3` | empty: `asked4-a3-b-1`, `asked5-1-a2` (19) | no sample shows it | no sample shows it | its text: `asked4-a3-a`, `asked4-a3-b-1` (35), new text of the record: `third-edited-04` (7) |
| Zone, `export[5]` "A Channel" | no sample shows it | empty: `asked4-a3-b-1`, `asked4-a9-c` (9) | no sample shows it | no sample shows it | its text: `asked4-a3-a`, `asked4-a3-b-1` (26), new text of the record: `asked5-11-3a` (6) |
| Zone, `export[6]` "A Channel RX Frequency" | no sample shows it | empty: `asked4-a3-b-1`, `asked4-a9-c` (9) | no sample shows it | no sample shows it | its text: `asked4-a3-a`, `asked4-a3-b-1` (27), new text of the record: `wanted-08-c` (3) |
| Zone, `export[7]` "A Channel TX Frequency" | no sample shows it | empty: `asked4-a3-b-1`, `asked4-a9-c` (9) | no sample shows it | no sample shows it | its text: `asked4-a3-a`, `asked4-a3-b-1` (27), new text of the record: `wanted-08-c` (3) |
| Zone, `export[8]` | empty: `asked4-a15-a`, `asked5-1-c1` (43) | empty: `asked4-a3-c-1`, `asked5-5-a` (6) | no sample shows it | no sample shows it | its text: `asked4-a3-a`, `asked4-a3-b-1` (12), new text of the record: `asked5-11-3a` (41) |
| Zone, `export[9]` "B Channel RX Frequency" | empty: `asked4-a15-a`, `asked5-1-c1` (43) | empty: `asked4-a3-c-1`, `asked5-5-a` (6) | no sample shows it | no sample shows it | its text: `asked4-a3-a`, `asked4-a3-b-1` (13), new text of the record: `rehearsal3-edited-01` (4) |
| Zone, `export[10]` "B Channel TX Frequency" | empty: `asked4-a15-a`, `asked5-1-c1` (43) | empty: `asked4-a3-c-1`, `asked5-5-a` (6) | no sample shows it | no sample shows it | its text: `asked4-a3-a`, `asked4-a3-b-1` (13), new text of the record: `rehearsal3-edited-01` (4) |
| ScanList, `export[2]` "Scan Channel Member" (each member) | empty: `asked5-1-a2` | empty: `asked4-a4-c`, `asked5-1-c1` (16) | no sample shows it | no sample shows it | its text: `asked4-a4-c`, `asked5-11-3b` (28), new text of the record: `asked5-11-3a` (20) |
| ScanList, `export[3]` "Scan Channel Member RX Frequency" (each member) | empty: `asked5-1-a2` | empty: `asked4-a4-c`, `asked5-1-c1` (16) | no sample shows it | no sample shows it | its text: `asked4-a4-c`, `asked5-11-3a` (29), new text of the record: `rehearsal3-edited-01` (6) |
| ScanList, `export[4]` "Scan Channel Member TX Frequency" (each member) | empty: `asked5-1-a2` | empty: `asked4-a4-c`, `asked5-1-c1` (16) | no sample shows it | no sample shows it | its text: `asked4-a4-c`, `asked5-11-3a` (29), new text of the record: `rehearsal3-edited-01` (6) |
| ScanList, `export[7]` "Priority Channel 1" | empty: `asked4-a4-b`, `edit-channel-delete-1` (3) | empty: `asked4-a4-c`, `asked5-5-a` (5) | no sample shows it | no sample shows it | its text: `asked4-a4-c`, `asked5-11-3b` (5), new text of the record: `asked5-11-3a` |
| ScanList, `export[8]` "Priority Channel 1 RX Frequency" | empty: `asked4-a4-b`, `edit-channel-delete-1` (3) | empty: `asked4-a4-c`, `asked5-5-a` (5) | no sample shows it | no sample shows it | its text: `asked4-a4-c`, `asked5-11-3a` (6) |
| ScanList, `export[9]` "Priority Channel 1 TX Frequency" | empty: `asked4-a4-b`, `edit-channel-delete-1` (3) | empty: `asked4-a4-c`, `asked5-5-a` (5) | no sample shows it | no sample shows it | its text: `asked4-a4-c`, `asked5-11-3a` (6) |
| ScanList, `export[10]` "Priority Channel 2" | no sample shows it | empty: `asked5-5-a`, `asked5-5-b` (4) | no sample shows it | no sample shows it | its text: `asked4-a4-c`, `asked5-11-3b` (5), new text of the record: `asked5-11-3a` |
| ScanList, `export[11]` "Priority Channel 2 RX Frequency" | no sample shows it | empty: `asked5-5-a`, `asked5-5-b` (4) | no sample shows it | no sample shows it | its text: `asked4-a4-c`, `asked5-11-3a` (6) |
| ScanList, `export[12]` "Priority Channel 2 TX Frequency" | no sample shows it | empty: `asked5-5-a`, `asked5-5-b` (4) | no sample shows it | no sample shows it | its text: `asked4-a4-c`, `asked5-11-3a` (6) |
| ReceiveGroupCallList, `export[2]` "Contact" (each member) | empty: `asked5-1-a1`, `asked5-1-a2` (3) | empty: `asked4-a9-a`, `third-edited-01` (19) | empty: `asked5-1-c1` | no sample shows it | its text: `asked4-a9-a`, `asked5-11-3a` (28), new text of the record: `edited-08` (6) |
| ReceiveGroupCallList, `export[3]` "Contact TG/DMR ID" (each member) | `-1`: `asked5-1-a1`, `asked5-1-a2` (3) | `-1`: `asked4-a9-a`, `third-edited-01` (19) | `-1`: `asked5-1-c1` | no sample shows it | its text: `asked4-a9-a`, `asked5-11-3a` (28), new text of the record: `edited-08` (6) |
| RoamingZone, `export[2]` "Roaming Channel Member" (each member) | no sample shows it | no sample shows it | no sample shows it | no sample shows it | its text: `asked5-11-3b`, new text of the record: `asked5-11-3a` (16) |

Three things that the table shows:

- **Known in the frozen layout, and unknown in the eleventh round, because no picture of this very box had the case:** Auto repeater: Roaming Zone with a line in front of all zones (22 open files), and GPS Roaming: Zone in a codeplug without any zone (1,842 files; none of the 493 pictured windows of GPS Roaming has such a codeplug); without an open file that has the case: Priority Zone A and B and MEM Zone(A) with a line behind the last zone, Startup Channel A and B with a zone in front, and Report Channel 1 to 8 in each case for which the table has no sample. The frozen layout had taken these over from another case. Nothing says that the values were wrong; nothing shows that they were right. Since then `asked4-*` and `asked5-*` have shown the first two, both boxes Priority Zone, and Report Channel for most of its cases; the table has them. MEM Zone(A) behind the last zone and Startup Channel A and B with a zone in front are still unknown.
- **The box and the cell differ.** Where the export has an empty cell or a number, the box can have the first line that is there. So a cell doesn't tell what the box shows.
- **A picture just before OK counts where no window that was opened again has the case.** Startup Zone A and B with a line that is missing in front of all zones: only `third-edited-02-entered-1` shows it. The zones were imported without line 1, then the tab Power-on was opened for the first time and only Default Startup Channel was set, to the `Off` that it had. Both boxes show the first zone, line 2, and the same drawing as in the window that was opened again, for which the file names line 2. Before it only the window for the offset frequencies had been confirmed. That window doesn't write these boxes: in `third-edited-08` it was confirmed, no tab of Optional Setting was, the zones are 6, 11, 15 and more, and the file still names line 1 for both.
- **Another record on the line:** each box and cell for which a sample shows it has the text of the record that is on the line now. No sample speaks against it.

**Boxes that look otherwise because of another box, or another line.** "Own" is what the export or the file has for the box.

| box | own | condition | the window shows | pictures |
|---|---|---|---|---|
| Hot Key: Digi Call Type | `Off` | Hot Key: Call Object names no line or a line that is there, with `All Call` in Call Type or a line that is there, with `Group Call` in Call Type or a line that is there, with `Private Call` in Call Type or a missing line between two or something else (Hot Key: Call Type isn't `Digital`) | own | `asked4-a2-a-first-001:10`, `asked5-4-a-first-001:10` (215) |
| Hot Key: Digi Call Type | `Group Call` | Hot Key: Call Object names no line or a missing line in front of all or a missing line between two or a missing line behind all | **`Off`** | `asked4-a2-b-1-first-001:4`, `asked4-a2-i-first-001:3` (117) |
| Hot Key: Digi Call Type | `Group Call` | Hot Key: Call Object names a line that is there, with `Group Call` in Call Type | own | `asked4-a2-a-first-001:1`, `asked5-10-3a-first-001:2` (119) |
| Hot Key: Digi Call Type | `Group Call` | Hot Key: Call Object names a line that is there, with `Private Call` in Call Type | **`Person Call`** | `asked4-a2-b-2-first-001:10`, `asked4-a2-c-first-001:1` (24) |
| Hot Key: Digi Call Type | `Person Call` | Hot Key: Call Object names no line or a missing line in front of all or a missing line between two | **`Off`** | `asked4-a2-b-1-first-001:10`, `asked4-a2-g-2-first-001:1` (140) |
| Hot Key: Digi Call Type | `Person Call`, `All Call` | Hot Key: Call Object names a line that is there, with `Group Call` in Call Type | **`Group Call`** | `asked4-a2-a-first-001:7`, `asked4-a2-c-first-001:12` (8) |
| Hot Key: Digi Call Type | `Person Call` | Hot Key: Call Object names a line that is there, with `Private Call` in Call Type | own | `asked4-a2-b-1-first-001:15`, `asked5-10-3a-first-001:14` (108) |
| Hot Key: Digi Call Type | `All Call` | Hot Key: Call Object names no line or a missing line between two | **`Off`** | `asked4-a2-b-1-first-001:1`, `asked4-a2-g-1-first-001:13` (124) |
| Hot Key: Digi Call Type | `All Call` | Hot Key: Call Object names a line that is there, with `All Call` in Call Type | own | `asked4-a2-a-first-001:8`, `asked5-4-b-first-001:15` (79) |
| Hot Key: Digi Call Type | `Hot Text`, `Call Tip` | Hot Key: Call Object names no line or a line that is there, with `All Call` in Call Type or a line that is there, with `Group Call` in Call Type or a line that is there, with `Private Call` in Call Type or a missing line between two | own | `asked4-a2-a-first-001:11`, `asked5-10-3b-first-001:22` (282) |
| Hot Key: Digi Call Type | `State Information` | Hot Key: Call Object names no line or a line that is there, with `All Call` in Call Type or a line that is there, with `Group Call` in Call Type or a line that is there, with `Private Call` in Call Type or a missing line in front of all or a missing line between two | own | `asked4-a2-a-first-001:22`, `asked4-a8-b-first-001:14` (148) |
| Hot Key: Digi Call Type | `Off` | Hot Key: Call Object names a line that is there, with `All Call` in Call Type while another contact has the number 16777215 or a missing line in front of all or a missing line behind all or a line of an empty list | unknown | no sample shows it |
| Hot Key: Digi Call Type | `Group Call` | Hot Key: Call Object names a line that is there, with `All Call` in Call Type or a line that is there, with `All Call` in Call Type while another contact has the number 16777215 or a line of an empty list or something else (Hot Key: Call Type isn't `Digital`) | unknown | no sample shows it |
| Hot Key: Digi Call Type | `Person Call` | Hot Key: Call Object names a line that is there, with `All Call` in Call Type or a line that is there, with `All Call` in Call Type while another contact has the number 16777215 or a missing line behind all or a line of an empty list or something else (Hot Key: Call Type isn't `Digital`) | unknown | no sample shows it |
| Hot Key: Digi Call Type | `All Call` | Hot Key: Call Object names a line that is there, with `Private Call` in Call Type or a line that is there, with `All Call` in Call Type while another contact has the number 16777215 or a missing line in front of all or a missing line behind all or a line of an empty list or something else (Hot Key: Call Type isn't `Digital`) | unknown | no sample shows it |
| Hot Key: Digi Call Type | `Hot Text`, `Call Tip` | Hot Key: Call Object names a line that is there, with `All Call` in Call Type while another contact has the number 16777215 or a missing line in front of all or a missing line behind all or a line of an empty list or something else (Hot Key: Call Type isn't `Digital`) | unknown | no sample shows it |
| Hot Key: Digi Call Type | `State Information` | Hot Key: Call Object names a line that is there, with `All Call` in Call Type while another contact has the number 16777215 or a missing line behind all or a line of an empty list or something else (Hot Key: Call Type isn't `Digital`) | unknown | no sample shows it |
| Channel: Band Width | `12.5K` | always | own | `asked4-a1-a-first-001`, `asked5-1-c2-2-first-016` (1277) |
| Channel: Band Width | `25K` | Channel: Channel Type is `D-Digital` or `A+D TX A` or `D+A TX D` | **`12.5K`** | `asked5-11-6a-first-006`, `rehearsal3-random-01-first-112` (510) |
| Channel: Band Width | `25K` | Channel: Channel Type is `A-Analog` | own | `asked4-a1-b-first-002`, `asked5-vfo-b-first-001` (175) |
| Channel: Color Code | `0`, `1`, `2`, `3`, `4`, `5`, `6`, `7`, `8`, `9`, `10`, `11`, `12`, `13`, `14` | always | own | `rehearsal3-edited-01-first-009`, `wanted3-02-ad25-random-first-002` (1225) |
| Channel: Color Code | `15` | export column "DMR MODE" is `0` or `1` | own | `rehearsal3-edited-02-first-041`, `rehearsal3-random-01-first-122` (14) |
| Channel: Color Code | `15` | export column "DMR MODE" is `2` or `3` | **`0`** | `rehearsal3-edited-01-first-029`, `wanted3-02-ad12-random-first-008` (12) |
| Channel: Color Code | `0`, `1`, `2`, `3`, `4`, `5`, `6`, `7`, `8`, `9`, `10`, `11`, `12`, `13`, `14`, `15` | export column "DMR MODE" is `2` or `3` and export column "Simplex" is `Off` | unknown | no sample shows it |
| Channel: Color Code | `0`, `1`, `2`, `3`, `4`, `5`, `6`, `7`, `8`, `9`, `10`, `11`, `12`, `13`, `14`, `15` | export column "DMR MODE" is `1` and export column "Simplex" is `On` | unknown | no sample shows it |
| Channel: DMR MODE | `DMO/simplex` | export column "Simplex" is `Off` | **`Repeater`** | `asked4-a1-a-first-001`, `asked5-3-a-first-001` (160) |
| Channel: DMR MODE | `DMO/simplex`, `DCDM/Double Slot`, `DCDM TS split` | export column "Simplex" is `On` | own | `asked4-a1-b-first-004`, `asked5-1-c1-first-016` (614) |
| Channel: DMR MODE | `Repeater` | export column "Simplex" is `Off` | own | `asked4-a1-b-first-003`, `asked5-7-c-first-002` (79) |
| Channel: DMR MODE | `Repeater` | export column "Simplex" is `On` | unknown | no sample shows it |
| Channel: DMR MODE | `DCDM/Double Slot`, `DCDM TS split` | export column "Simplex" is `Off` | unknown | no sample shows it |
| Channel: Optional Signal | `Off` | always | own | `asked4-a1-a-first-001`, `asked5-11-6a-first-002` (761) |
| Channel: Optional Signal | `DTMF`, `2Tone`, `5Tone` | Channel: Channel Type is `A-Analog` or `D-Digital` | own | `asked4-a1-b-first-002`, `asked5-11-3a-first-018` (725) |
| Channel: Optional Signal | `DTMF`, `2Tone`, `5Tone` | Channel: Channel Type is `A+D TX A` or `D+A TX D` | **`Off`** | `asked5-11-6a-first-001`, `rehearsal3-random-02-first-116` (488) |
| Channel: Squelch Mode | `Carrier` | always | own | `asked4-a1-a-first-001`, `asked5-1-f1-first-001` (876) |
| Channel: Squelch Mode | `CTCSS/DCS`, `CTC/DCS&Optional Signal`, `CTC/DCS\|Optional Signal` | Channel: CTCSS/DCS Decode is `Off` and Channel: Reverse is `not ticked` | **`Carrier`** | `asked5-11-6a-first-003`, `wanted3-02-ad12-random-first-008` (209) |
| Channel: Squelch Mode | `CTCSS/DCS`, `CTC/DCS&Optional Signal`, `CTC/DCS\|Optional Signal` | Channel: CTCSS/DCS Encode is `Off` and Channel: Reverse is `ticked` | **`Carrier`** | `asked5-11-6a-first-010`, `rehearsal3-long-01-first-014` (116) |
| Channel: Squelch Mode | `CTCSS/DCS` | Channel: CTCSS/DCS Encode is not `Off` and Channel: Reverse is `ticked` | own | `asked5-11-6a-first-009`, `rehearsal3-long-02-first-003` (89) |
| Channel: Squelch Mode | `CTCSS/DCS` | Channel: CTCSS/DCS Decode is not `Off` and Channel: Reverse is `not ticked` | own | `asked5-11-6a-first-015`, `rehearsal3-long-02-first-007` (86) |
| Channel: Squelch Mode | `Optional Signal`, `CTC/DCS&Optional Signal`, `CTC/DCS\|Optional Signal` | export column "Optional Signal" is `Off` | **`Carrier`** | `asked5-11-6a-first-002`, `wanted3-02-ad12-both-first-006` (201) |
| Channel: Squelch Mode | `Optional Signal` | export column "Optional Signal" is not `Off` and Channel: Channel Type is `A-Analog` or `D-Digital` | own | `asked5-11-6a-first-011`, `single-channel-Squelch_Mode-a-0` (105) |
| Channel: Squelch Mode | `Optional Signal`, `CTC/DCS&Optional Signal`, `CTC/DCS\|Optional Signal` | Channel: Channel Type is `A+D TX A` or `D+A TX D` | **`Carrier`** | `asked5-11-6a-first-001`, `wanted3-02-ad12-both-first-006` (495) |
| Channel: Squelch Mode | `CTC/DCS&Optional Signal`, `CTC/DCS\|Optional Signal` | Channel: CTCSS/DCS Encode is not `Off` and Channel: Reverse is `ticked` and export column "Optional Signal" is not `Off` and Channel: Channel Type is `A-Analog` or `D-Digital` | own | `asked5-11-6b-first-008`, `random-19-31` (74) |
| Channel: Squelch Mode | `CTC/DCS&Optional Signal`, `CTC/DCS\|Optional Signal` | Channel: CTCSS/DCS Decode is not `Off` and Channel: Reverse is `not ticked` and export column "Optional Signal" is not `Off` and Channel: Channel Type is `A-Analog` or `D-Digital` | own | `asked4-a1-b-first-002`, `rehearsal3-random-01-first-114` (73) |
| Channel: Talk Around(Simplex) | a tick | Channel: Reverse is `not ticked` | own | `asked4-a1-b-first-001`, `random-06-32` (891) |
| Channel: Talk Around(Simplex) | a tick | Channel: Reverse is `ticked` | **no tick** | `asked5-7-a-first-001`, `rehearsal3-long-02-first-004` (198) |
| Channel: Talk Around(Simplex) | no tick | always | own | `asked4-a1-a-first-001`, `asked5-3-e-first-001` (1648) |
| Channel: Talk Around(Simplex) | a tick, no tick | export column "DMR MODE" is `2` or `3` and export column "Simplex" is `Off` | unknown | no sample shows it |
| Channel: Talk Around(Simplex) | a tick, no tick | export column "DMR MODE" is `1` and export column "Simplex" is `On` | unknown | no sample shows it |
| Channel: Talk Around(Simplex) | a tick | Channel: Reverse is `ticked` and export column "DMR MODE" is `0` or `2` or `3` and export column "Simplex" is `Off` | unknown | no sample shows it |
| Channel: Talk Around(Simplex) | no tick | Channel: Reverse is `ticked` and Channel: Channel Type is `D-Digital` or `D+A TX D` and export column "DMR MODE" is `0` or `2` or `3` and export column "Simplex" is `Off` | unknown | no sample shows it |
| Contact/Talk Groups: Call Alert | `None` | (it is no All Call, or no contact of Contact/Talk Groups has 16777215, or the All Call with 16777215 in Contact/Talk Groups is this one, or the All Call with 16777215 in Contact/Talk Groups is on a line with another number) | own | `allcall-e-first-004`, `asked4-a15-a-first-012` (62) |
| Contact/Talk Groups: Call Alert | `Ring` | Contact/Talk Groups: Call Type is `Group Call` or `All Call` and (it is no All Call, or no contact of Contact/Talk Groups has 16777215, or the All Call with 16777215 in Contact/Talk Groups is this one) | **`Online Alert`** | `asked4-a11-b-first-002`, `asked5-8-a-first-001` (16) |
| Contact/Talk Groups: Call Alert | `Ring`, `Online Alert` | Contact/Talk Groups: Call Type is `Private Call` | own | `asked5-8-a-first-003`, `sweep-contact-private-alert-3-0` (18) |
| Contact/Talk Groups: Call Alert | `Online Alert` | Contact/Talk Groups: Call Type is `Group Call` or `All Call` and (it is no All Call, or no contact of Contact/Talk Groups has 16777215, or the All Call with 16777215 in Contact/Talk Groups is this one) | **`None`** | `allcall-b-first-004`, `asked5-8-c-first-002` (25) |
| Contact/Talk Groups: Call Alert | `None` | it is an All Call, and (several All Calls of Contact/Talk Groups have 16777215, or a contact of Contact/Talk Groups with 16777215 is no All Call) | unknown | no sample shows it |
| Contact/Talk Groups: Call Alert | `Ring`, `Online Alert` | it is an All Call, and (the All Call with 16777215 in Contact/Talk Groups is on a line with another number, or several All Calls of Contact/Talk Groups have 16777215, or a contact of Contact/Talk Groups with 16777215 is no All Call) | unknown | no sample shows it |
| Contact/Talk Groups: Call Type | `Private Call`, `Group Call` | export column "Radio ID" is not `16777215` | own | `asked4-a11-a-first-003`, `asked5-8-a-first-003` (10) |
| Contact/Talk Groups: Call Type | `All Call` | (no contact of Contact/Talk Groups has 16777215, or the All Call with 16777215 in Contact/Talk Groups is this one) | own | `allcall-b-first-004`, `allcall-i-first-004` (21) |
| Contact/Talk Groups: Call Type | `All Call` | the All Call with 16777215 in Contact/Talk Groups is on a line with another number and export column "Radio ID" is not `16777215` | **`Group Call`** | `allcall-j-first-008` (2) |
| Contact/Talk Groups: Call Type | `Private Call`, `Group Call` | export column "Radio ID" is `16777215` | unknown | no sample shows it |
| Contact/Talk Groups: Call Type | `All Call` | (several All Calls of Contact/Talk Groups have 16777215, or a contact of Contact/Talk Groups with 16777215 is no All Call) | unknown | no sample shows it |
| Contact/Talk Groups: TG/DMR ID | any number | (it is no All Call, or the All Call with 16777215 in Contact/Talk Groups is on a line with another number) and export column "Radio ID" is not `16777215` | own | `allcall-j-first-008`, `asked5-8-b-first-037` (74) |
| Contact/Talk Groups: TG/DMR ID | any number | it is an All Call, and (no contact of Contact/Talk Groups has 16777215, or the All Call with 16777215 in Contact/Talk Groups is this one) | **`16777215`** | `allcall-b-first-004`, `asked4-a11-a-first-001` (45) |
| Contact/Talk Groups: TG/DMR ID | any number | it is an All Call, and (several All Calls of Contact/Talk Groups have 16777215, or a contact of Contact/Talk Groups with 16777215 is no All Call) | unknown | no sample shows it |
| Contact/Talk Groups: TG/DMR ID | any number | (it is no All Call, or several All Calls of Contact/Talk Groups have 16777215, or a contact of Contact/Talk Groups with 16777215 is no All Call) and export column "Radio ID" is `16777215` | unknown | no sample shows it |
| Digital Contact List 1: Call Alert | `None` | (it is no All Call, or no contact of Contact/Talk Groups has 16777215, and no other one of Digital Contact List, or the All Call with 16777215 in Contact/Talk Groups is on the line with the same number, or the All Call with 16777215 in Contact/Talk Groups is on a line with another number) | own | `allcall-b-first-001`, `asked4-a12-c-first-001` (133) |
| Digital Contact List 1: Call Alert | `Ring` | Digital Contact List 1: Call Type is `Group Call` or `All Call` and (it is no All Call, or no contact of Contact/Talk Groups has 16777215, and no other one of Digital Contact List, or the All Call with 16777215 in Contact/Talk Groups is on the line with the same number, or the All Call with 16777215 in Contact/Talk Groups is on a line with another number) | **`Online Alert`** | `allcall-e-first-001`, `allcall-j-first-001` (22) |
| Digital Contact List 1: Call Alert | `Ring`, `Online Alert`, `Online Reminder` | Digital Contact List 1: Call Type is `Private Call` | own | `asked5-8-a-first-034`, `single-digital-Call_Alert-a-0` (19) |
| Digital Contact List 1: Call Alert | `Online Alert` | Digital Contact List 1: Call Type is `Group Call` or `All Call` and (it is no All Call, or no contact of Contact/Talk Groups has 16777215, and no other one of Digital Contact List, or the All Call with 16777215 in Contact/Talk Groups is on the line with the same number, or the All Call with 16777215 in Contact/Talk Groups is on a line with another number) | **`None`** | `allcall-a-first-001`, `asked5-8-c-first-009` (49) |
| Digital Contact List 1: Call Alert | `None`, `Ring`, `Online Alert` | it is an All Call, and (no contact of Contact/Talk Groups has 16777215, but another one of Digital Contact List, or several All Calls of Contact/Talk Groups have 16777215, or a contact of Contact/Talk Groups with 16777215 is no All Call) | unknown | no sample shows it |
| Digital Contact List 1: Call Alert | `Online Reminder` | Digital Contact List 1: Call Type is `Group Call` or `All Call` | unknown | no sample shows it |
| Digital Contact List 1: Call Type | `Private Call`, `Group Call` | export column "Radio ID" is not `16777215` | own | `asked4-a11-c-first-001`, `asked4-a12-e-first-002` (113) |
| Digital Contact List 1: Call Type | `All Call` | (no contact of Contact/Talk Groups has 16777215, and no other one of Digital Contact List, or the All Call with 16777215 in Contact/Talk Groups is on the line with the same number) | own | `allcall-a-first-001`, `asked4-a11-c-first-002` (74) |
| Digital Contact List 1: Call Type | `All Call` | the All Call with 16777215 in Contact/Talk Groups is on a line with another number | **`Group Call`** | `allcall-g-first-001`, `allcall-i-first-001` (19) |
| Digital Contact List 1: Call Type | `Private Call`, `Group Call` | export column "Radio ID" is `16777215` | unknown | no sample shows it |
| Digital Contact List 1: Call Type | `All Call` | (no contact of Contact/Talk Groups has 16777215, but another one of Digital Contact List, or several All Calls of Contact/Talk Groups have 16777215, or a contact of Contact/Talk Groups with 16777215 is no All Call) | unknown | no sample shows it |
| Digital Contact List 1: TG/DMR ID | any number | it is an All Call, and (no contact of Contact/Talk Groups has 16777215, and no other one of Digital Contact List, or the All Call with 16777215 in Contact/Talk Groups is on the line with the same number) | **`16777215`** | `allcall-a-first-001`, `asked4-a11-c-first-002` (74) |
| Digital Contact List 1: TG/DMR ID | any number | (it is no All Call, or the All Call with 16777215 in Contact/Talk Groups is on a line with another number) and export column "Radio ID" is not `16777215` | own | `allcall-i-first-001`, `asked4-a12-d-first-002` (123) |
| Digital Contact List 1: TG/DMR ID | any number | it is an All Call, and the All Call with 16777215 in Contact/Talk Groups is on a line with another number and export column "Radio ID" is `16777215` | **an empty box** | `allcall-g-first-001`, `allcall-i-first-003` (9) |
| Digital Contact List 1: TG/DMR ID | any number | it is an All Call, and (no contact of Contact/Talk Groups has 16777215, but another one of Digital Contact List, or several All Calls of Contact/Talk Groups have 16777215, or a contact of Contact/Talk Groups with 16777215 is no All Call) | unknown | no sample shows it |
| Digital Contact List 1: TG/DMR ID | any number | (it is no All Call, or no contact of Contact/Talk Groups has 16777215, but another one of Digital Contact List, or several All Calls of Contact/Talk Groups have 16777215, or a contact of Contact/Talk Groups with 16777215 is no All Call) and export column "Radio ID" is `16777215` | unknown | no sample shows it |

### Channel VFO A and B

Five pictures of the two sets show these windows: `third-edited-04-first-043`, `third-edited-06-first-043` and `third-random-09-first-131` for A, `third-long-03-first-021` and `third-random-24-first-134` for B. All fields of both windows were unknown. Now the layout has, for each field, the texts of these pictures with the choices of the settings on which the text depends. A field of the window is given only if the file has one of these; for each other number it stays unknown. A box that shows a line of another list is given in the cases that these pictures have: for example a number whose line is missing in front of all others, where R5toneBot shows the first line that is there, which is line 6, 3 or 5 in these samples. Nothing in the five pictures differs from what the rules of the other channels give, but five pictures of windows that nearly all have the values of a new codeplug don't show that these rules hold for every value.

### The second set

It was read with the frozen decoder and with the new one. No cell of an export differs. Three things in the windows looked otherwise, and in all three the reader has what the window shows:

- **5Tone Setting: Information Function Name with the option `Msg Group`**, 39 entries in the three builds, both sets together. The record has the text of the box Information ID; the picture of each shows an empty box. It is the same as in section 17.
- **Alarm Setting: Analog Emergency Channel in `fresh-edited-04`.** The record says that choice number 50 of 75 was taken. The type of a channel in front of it was chosen after that, so another number of analog channels is in front of it now. The line in the file is right.
- **DTMF Setting: M13 in `third-random-06`.** `904*852` was typed and is in the file. When the texts were read again, the focus had gone through the boxes, and the window had put the Self ID in: `904*776`. The rule of section 14 says that such a reading doesn't count.

### What the analysis had to learn

With the 80 new samples of the main build it lost the place of 21 fields that it had found before, and found nothing wrong in their places: each time a check of the analysis was too strict for records that say something else than the file for a reason.

- **Color Code of a channel.** 52 of 240 records say another number than the export. 51 of them are on lines on which DMR MODE is 2 or 3; all have a number of 9 or more, and each came out as one less. So the choice was one row off in this mode; the pictures and the export agree with the file. The analysis asks now whether another setting explains the differences, and says which one.
- **B Channel of a zone.** Its column of the export has no name. In two samples a member was taken away after the choice, so the number of the choice is another one. A column without a name is compared like a column with the same name now.
- **Scan List of a channel.** The number of the choice was compared with the texts of all samples together, though each has other scan lists. It is now looked up in the lists of the same sample.
- **PTT ID Pause Time.** Of 35 records that count the choices wrongly two happened to count the same number.
- **Analog Emergency Channel and M1 to M16:** the two samples above.

One thing was wrong in the first trial of the new layout, and was found by comparing it with the old one: a hot key with the Call Type `Analog` has the number of a QuickCall in the place where a digital one has the line of its contact. Digi Call Type was looked up as if this number named a contact, so that 129 keys became unknown. Whether a contact is missing is asked now only if the Call Type is `Digital`. For the other keys the pictures have `Off` only; each other choice is unknown there.

### Old against new

The frozen decoder with its layout and the new one were run on all 6,245 open files that weren't only opened and saved again by another build, and every value was compared, 6.6 million lines. Everything that changed:

| Field | Change | Values, files | Why |
|---|---|---|---|
| Hot Key: Call Object, and column 4 | unknown → empty | 156 and 156, in 15 files | case 1 |
| HotKey_HotKey, columns 5 and 7 | unknown → empty and `-1` | 150 each, in 12 files | case 2 |
| Hot Key: Digi Call Type | `Group Call` → `Off` | 3, in 3 files | case 3 |
| Zone, columns 5, 6 and 7 | unknown → empty | 2 each, in one file | case 4 |
| Contact/Talk Groups: Call Alert | unknown → `None` | 5, in 5 files | `All Call` with `Online Alert` has pictures now: `third-random-22-first-082`, `third-random-24-first-082`, `fresh-random-03-64` |
| Channel: Color Code | unknown → `13` | 3, in 3 files | `fresh-edited-04`: a picture has this number with DMR MODE `0` and Simplex `Off` |
| Channel: 58 fields of the lines 4001 and 4002 | unknown → known, where the value is one of the pictures; else only the words of the reason | up to 12,490 for a field | the five pictures |
| Auto repeater: Roaming Zone; GPS Roaming: Zone | known → unknown | 22; one for each line in 1,842 files | no picture of this box in this case, see above |
| `missing_lines` beside the cells | added | hot keys, and two zones | the number of the line that is missing, now also where the cell is empty for that reason |

Nothing else changed. A first trial of the new layout had two mistakes that this comparison showed, and they are corrected: it took the number of a QuickCall on analog keys for the line of a contact, and it said of scan lists with `Current Channel` that a line is missing.

**The wrong values of the third check, one by one:**

| Build | wrong values | right now | not right now |
|---|---|---|---|
| main | 215 | 213: cases 1 (104), 2 (100), 3 (1), 5 (2, right before), 4 (6 cells) | 2: the box A Channel of the zones 4 and 21 of `third-edited-09`, unknown |
| second | 207 | 207: cases 1 (104), 2 (100), 3 (1), 5 (2, right before) | none |
| control | 207 | 207, the same | none |

**Both sets with the self-test:** 143 files of the three builds, each cell of every export and each entry in a window that can be compared: no value differs.

## 19. The twelfth round: 109 samples that the rules weren't made from

`asked4-*` were asked for by somebody else, before the list of this work was there, and answer a part of it. They were read with the result of the eleventh round as it was, before anything was changed: 108 files, 198,417 cells of exports, and 478 pictures of windows that had just been opened.

### What the unchanged result had

- **One file was refused:** `asked4-a15-e-1`. The text Your Call Sign has a tab in it. The CPS takes it, keeps it and exports it.
- **No cell of an export was wrong.**
- **35 boxes were wrong**, for three causes:

| | Box | Number | The layout had said | The window shows |
|---|---|---|---|---|
| 1 | Zone: B Channel | 14, in 7 samples | the channel that the file names, because it is there | the first member that is there, because the channel is no member of this zone; an empty box if no member is there |
| 2 | Hot Key: Digi Call Type | 14, 7 keys in 5 samples | `Group Call`, `Person Call` or `All Call` as in the file | the type that the contact has which is on the line now |
| 3 | TG/DMR ID of an All Call, in Contact/Talk Groups and Digital Contact List | 7, in 4 samples | the number that was imported | `16777215`, grey |

- Four notes about bytes that were 0 before (APRS TG and Transmission Frequency).
- `unknown` where the samples show something now: see below.

### Did the rules of section 18 hold?

| Rule | Reached by | Result |
|---|---|---|
| Hot Key: Call Object and its cell, no contact between two others: empty | 40 boxes, 20 keys in 7 samples | held |
| Hot key export, columns 5 and 7 follow the contact of key 1 | all samples of A2 | held; the case "no contact in front of all others" is new |
| Hot Key: Digi Call Type is as in the file if its contact is there | 7 keys whose contact has another type | **failed**, cause 2 |
| The same box: `Off`, `Hot Text`, `Call Tip` and `State Information` stay | all of them | held |
| Zone: A Channel, cells of the export, no channel between two others: empty | `a3-b-1`, `a3-b-2`, `a3-d`, `a9-c` | held |
| Zone: B Channel, the channel isn't there: the first member, if that is the lowest one | 8 in front of all, 2 between two | held |
| Zone: B Channel, the channel is there: this channel | 14 that are no member | **failed**, cause 1 |
| Alarm Setting: Analog Emergency Channel with nothing to choose: empty | `a6-h` | held |
| Channel: 2TONE Decode, no list: empty; number 0: the first line | 155 and 2 | held |
| Channel: 2Tone ID, 5Tone ID, DTMF ID, Radio ID, no list: empty | 119, 119, 121 and 136 | held |
| Channel: R5toneBot and R5ToneEot, a line in front of all: the first line; no list and number 0: `customize` | 12 and 110 for each | held |
| Power-on: Startup Zone A and B without a zone: empty; Startup Channel A and B: `VFO` | 2 each; 1 each | held |
| Work Mode: MEM Zone(B), a zone in front of all: the first zone | `a7-h`, `a7-i` | held |
| Contact/Talk Groups: Call Alert `None` for `Online Alert` with Group Call and All Call | all of A11 | held |
| Empty members of zones, scan lists and receive groups, between two others | A3, A4, A9 | held |
| Channel VFO A and B: only the values of five pictures | A1 | held where it gave a value; most values were unknown |

Both rules that failed are of one kind. The rule said "the line is there" and had pictures for it, but in all of them something else was true too: the channel was a member of the zone, and the contact still had the type that the key had got. Cause 3 is another one: the layout had the number for all three types of a call, and no picture of an All Call with another number had been looked at.

### The three causes, and the same mistake elsewhere

**B Channel.** In a zone that nobody confirmed the file names line 1. The box offers the members of the zone only. If the channel on line 1 isn't one of them, the box shows the first member. This is known for the number of line 1 only: no sample has another channel there that is no member, so for the others it is unknown. For A Channel the case has no picture at all, and is unknown.

The rule was made from `asked4-*` alone. Three older pictures agree with it, and could have shown it from the beginning: `single-zone-Zone_Name-b-entered-0`, `single-zone-Zone_Hide-b-entered-0` and `single-zone-A_Channel-b-entered-0`, taken just before OK, have zone 3 of the baseline `filled`. Its members are `DIGI TWELVE` and `DIGI SEVEN`, the export has `DIGI ONE` as its B Channel, and the box shows `DIGI TWELVE`. So the box was wrong in every file with this zone, and no check had noticed it, because after OK the file names the first member itself.

The other boxes that offer only a part of a list were looked at for the same thing. Report Channel 1 to 8 and the two emergency channels offer channels of one type only, and the layout had this case before, as "there, but not offered". Startup Channel A and B count the members of the zone, so they can't name another channel. **Priority Channel 1 and 2 offer `Off`, `Current Channel` and the members of the scan list**, so they have the same gap: the layout gave the name of the channel if it was there, member or not. All 6,000 priority channels of the open samples that are there are members, and so are all 11,318 of A Channel. Nothing shows what the CPS has for another one. So the boxes and the cells of the export, with the two frequencies beside them, are unknown in this case now. For B Channel the exports have it, 4,709 times, all with line 1: the cells have the name of this channel.

**Digi Call Type.** The condition has the type of the contact in it now. Each pair of a type in the key and a type of the contact is known only if a picture has it.

| In the key | The contact is a Private Call | a Group Call | an All Call | There is none, between two others |
|---|---|---|---|---|
| `Group Call` | **`Person Call`** | `Group Call` | unknown | **`Off`** |
| `Person Call` | `Person Call` | **`Group Call`** | unknown | **`Off`** |
| `All Call` | unknown | **`Group Call`** | `All Call` | **`Off`** |
| `Hot Text`, `Call Tip` | the same | the same | the same | the same |
| `State Information`, `Off` | the same | the same | the same | the same |

`Hot Text` with an All Call is in the pictures of `third-random-24`, key 24 (`-first-108`, `-110`, `-111`), and `Call Tip` with one in those of `third-random-17`, key 14 (`-first-107`, `-109`, `-110`); `wanted-04-d-keys-0` has both, keys 13 and 14. The tables of this work lacked these keys at first, and the two pairs were called unknown, until the self-test found pictures that show them. The export has the type of the key in all cases.

Other boxes that depend on a record of another list: Call Object and Content have the text of that record, and the samples with another record on the line show this text. No other box does.

**An All Call.** TG/DMR ID shows `16777215` for an All Call, whatever number the list has; the export has the number of the list. It is the same in Contact/Talk Groups and in the Digital Contact List, each with its own pictures. 19 older pictures of contacts agree. The other boxes of these windows that could depend on the type are Call Alert, see below, and Call Type. *That is so unless another contact has this number: section 21.*

### What was unknown and is shown now

| Box or cell | What it shows | Samples |
|---|---|---|
| Zone: A Channel, no channel between two others | the first member that is there. In the three samples this is also the member with the lowest number, the lowest one above the missing line, and the next one behind it. Where these aren't the same member, it is unknown. *It is the first member: section 20* | `a3-b-1`, `a3-b-2`, `a3-d` |
| The same, without any member that is there | empty | `a9-c` |
| Zone: B Channel, in front of all others; between two others | the first member; in front of all, only where it is also the next member behind it | `a15-a`, `a3-f`; `a3-c-1`, `a3-c-2` |
| Scan List: Priority Channel 1, in front of all others, or between two | `Off`; the export is empty | `a4-b`; `a4-c` |
| AM/FM: FM Work Channel, in front of all others | the first line that is there | `a7-a`, `a7-b` |
| The same, and Auto repeater: Roaming Zone, GPS Roaming: Zone, Digital Emergency Channel, with nothing to choose | empty | `a7-c`; `a7-o`, `a7-p`; all with no zone; `a6-g` |
| Analog and Digital Emergency Channel, between two others | the first channel that is offered | `a6-b` |
| Analog Emergency ID, DTMF codes, between two others; 5Tone codes, none there | the first line; empty | `a6-k`; `a6-i` |
| Startup Channel A and B with a member chosen and no zone | `VFO` | `a7-l` |
| Hot Key: Content, the text isn't there, between two others | `Off`; the export has the number of the line | `a8-a`, `a8-b` |
| Hot key export, columns 5 and 7, if key 1 has no contact in front of all others | empty and `-1` | `a2-i` |
| Channel: AES Digital Encryption and ARC4 Encryption Code, whose line has the number `Off` | `Off` | `a5-g`, `a5-h` |
| Channel: R5toneBot and R5ToneEot, no list, every number | `customize`: nine numbers from 0 to 99 | `a5-e`, `a5-f` and older ones |
| Channel: Color Code and Talk Around(Simplex) with DMR MODE 0 | as in the file | `a10-a` to `a10-d` |
| Call Alert, `Ring` in the list, for Group Call and All Call | `Online Alert` | A11 |
| Digital Contact List, an All Call behind a missing line | `All Call` and `16777215`; *the missing line doesn't matter, another contact can: section 21* | `a11-c`, `a12-c` |
| AM Air, line 1, after it was deleted | 108.00000, `Add`, and the name that the export has | `a7-f`, `a7-g` |
| GPS Roaming: Radius in feet | every whole number that the box takes is settled: no factor that the pictures allow gives another one. *When the box has feet at all is another question: section 20* | A14 |
| APRS TG and Transmission Frequency | three and four bytes | `a14-l`, `a14-m` |
| The windows of Channel VFO A and B | 40 of 58 boxes follow the rules of the other channels for every value; the other 18 are known for the values and cases that a picture has | A1 |

**An older picture speaks against one of them.** `edited-02-0` has an All Call behind a missing line as `Group Call` with an empty number. It was taken after a key had been pressed in the window. Eight new pictures, taken at once, have `All Call` and the number. So the older one isn't used for this any more. *This was wrong. The older picture is right, and the missing line isn't what matters: section 21.*

**For Channel VFO A and B** the rule is: a box whose pictures have at least three different texts, or all that it can have, each as the other channels have it, follows their rule. Else only the texts are known that were seen. This is a rule of this work, not one of the CPS. Two boxes are enough to see what it does: Color Code has pictures of five of its 16 numbers, and is given for each number but 15, which depends on DMR MODE; Reverse has pictures without the tick only, and is unknown with it.

### What the analysis had to learn

- **What was chosen isn't always what is shown.** In some of these samples the list was edited after the choice, or another box of the window changed this one. The record has both. The place of a field is sought with the text that is shown in the end; a choice that says something else isn't used.
- **`Repeater`** is another number in the file when it is chosen for a new channel than after another mode was confirmed. Both show `Repeater`. The choice doesn't tell the number, so it isn't used for it.
- **A wrong mark:** the first version of these changes counted for the older samples too, and took the facts for some fields from them. It counts for the new ones only now; the older ones are read as before.

### The controls of the eleventh round

The self-test ended without an error. The controls ended with one. None of its causes is in the layout:

- **pictures** stopped because a name was used twice in the script. It would have hidden something: with that corrected, a wrong text in a picture of Channel VFO A with an empty list wasn't noticed. The analysis now compares all pictures of a case with each other, and stops.
- **fewer** and **first** stopped in the analysis, at a check of the empty cells of hot keys. With fewer samples no export has such a cell, and the check took that for another text. It looks only where there is one now.
- **records** stopped because one field of the channels had no place without the samples that were taken away, and the part with the windows of Channel VFO A and B took this for a mistake. The field is left out there now.

The controls weren't run again as a whole for this. Three of the five were tried on the samples without long lists, to see whether they come to an end: `first` (without the added sets) and `records` (names exchanged, values shuffled, samples taken away) find what they have to find; `fewer` reads the 1,338 samples that were left out with a layout made without them, 8.5 million values: 22 are another value and 10,272 unknown. Of the 22, 17 are an `All Call` with another number, and one is the file with the tab: these cases were only in the samples that were left out. Three are names of AM Air, and one is PTT ID Pause Time of the DTMF window, for which that control finds another limit.

### What the self-test had to learn

Some of its expectations were older than the new samples. Each was changed because of what the files show:

- **Radius in feet:** it knew the earlier pictures only. With the twelve of `asked4-a14-a` and `-b` just one way to calculate is left: metres divided by 0.3048. So every number has to be given now.
- **AM frequency in the export:** it wanted "unknown" to come up among its numbers. The new samples have last figures other than 0, so it now wants none unknown, as long as the samples have such figures.
- **Priority Channel 1, the cell:** it wanted the name of a channel that is no member. None of the 10,646 cells has one, so this has to be unknown, as in the box. A new test in part 10 (`no_member`) counts the cells of all exports and says where the reader has to say unknown.
- **TG/DMR ID of an All Call:** it wanted the number of the export in the window. Now it wants 16777215 there, and only for an All Call.
- **A Channel and Priority Channel 1, the channel isn't there any more:** it wanted the text of the cell in the window. The cell is empty, and the window has the first member, or `Off`; the pictures decide.
- **AM Air, Name of a line without a record:** it wanted words that a line with a record has too. This one is any text, and it has to be the one of the export.
- **`edited-02-0`** (the same picture in all three builds) is set aside by name in the self-test too, for the two boxes Call Type and TG/DMR ID.
- **What a picture shows, and the reader calls unknown,** was only counted. Now it is a mistake, but for Language, which has no place in the file.

### Old against new

The layout and the decoder of the eleventh round and those of this one were run on all 6,354 open files that weren't only opened and saved again by another build, 6.6 million lines, and every value was compared. Everything that changed:

| Field | Change | Values, files | Why |
|---|---|---|---|
| AM Air: Frequency[MHz] | unknown → known | 7, 7 | line 1 after it was deleted |
| AM Air: Name | unknown → known | 7, 7 | line 1 after it was deleted |
| AM Air: Scan | unknown → known | 7, 7 | line 1 after it was deleted |
| AM/FM: FM Work Channel | unknown → known | 15, 15 | in front of all others; no list |
| AMAir, export[1] | unknown → known | 6, 2 | more than four decimals: rounded |
| APRS, export[44] | unknown → known | 2, 2 | longer numbers, and a tab |
| APRS, export[53] | unknown → known | 1, 1 | longer numbers, and a tab |
| APRS, export[56] | unknown → known | 2, 2 | longer numbers, and a tab |
| APRS: APRS Map Icon | unknown → known | 1, 1 | longer numbers, and a tab |
| Alarm Setting: Analog Emergency Channel | unknown → known | 1, 1 | the first one that is offered; nothing offered: empty |
| Alarm Setting: Analog Emergency ID | unknown → known | 2, 2 | the first one that is offered; nothing offered: empty |
| Alarm Setting: Digital Emergency Channel | unknown → known | 22, 22 | the first one that is offered; nothing offered: empty |
| Auto repeater: Roaming Zone | unknown → known | 25, 25 | no list: empty |
| Channel: AES Digital Encryption | unknown → known | 2, 2 | a line without a number: `Off` |
| Channel: ARC4 Encryption Code | unknown → known | 2, 2 | a line without a number: `Off` |
| Channel: Color Code | unknown → known | 26, 3 | DMR MODE 0 with Simplex Off |
| Channel: R5ToneEot | unknown → known | 8, 2 | no list: `customize` |
| Channel: R5toneBot | unknown → known | 8, 2 | no list: `customize` |
| Channel: Talk Around(Simplex) | unknown → known | 13, 3 | DMR MODE 0 with Simplex Off |
| Contact/Talk Groups: Call Alert | unknown → known | 4, 1 | `Ring` for a Group Call or All Call |
| Digital Contact List 1: Call Alert | unknown → known | 13, 10 | `Ring` for a Group Call or All Call |
| Digital Contact List 1: Call Type | unknown → known | 25, 23 | an `All Call` behind a missing line |
| Digital Contact List 1: TG/DMR ID | unknown → known | 25, 23 | cause 3, and behind a missing line |
| GPS Roaming: Radius | unknown → known | 18, 8 | the factor |
| GPS Roaming: Zone | unknown → known | 61,888, 1934 | no zone: empty |
| Hot Key: Content | unknown → known | 8, 2 | the text is gone: `Off` |
| Hot Key: Digi Call Type | unknown → known | 17, 6 | cause 2; no contact: `Off` |
| HotKey_HotKey, export[5] | unknown → known | 11, 1 | key 1 without a contact in front of all others |
| HotKey_HotKey, export[7] | unknown → known | 11, 1 | key 1 without a contact in front of all others |
| Power-on: Startup Channel A | unknown → known | 1, 1 | no zone: `VFO` |
| Power-on: Startup Channel B | unknown → known | 1, 1 | no zone: `VFO` |
| Scan List: Priority Channel 1 | unknown → known | 4, 4 | `Off`, and the cells empty |
| ScanList, export[7] | unknown → known | 1, 1 | the cells empty |
| ScanList, export[8] | unknown → known | 1, 1 | the cells empty |
| ScanList, export[9] | unknown → known | 1, 1 | the cells empty |
| Zone, export[10] | unknown → known | 6, 2 | the same lines, missing between two others |
| Zone, export[8] | unknown → known | 6, 2 | the same lines, missing between two others |
| Zone, export[9] | unknown → known | 6, 2 | the same lines, missing between two others |
| Zone: A Channel | unknown → known | 4, 4 | `a3-b-*`, `a3-d`, `a9-c` |
| Zone: B Channel | unknown → known | 19, 11 | cause 1; for line 1 in front of all channels, or between two: `a15-*`, `a3-*` |
| Zone: B Channel | known → unknown | 1, 1 | a channel that is no member, on line 2 |
| AES Encryption Code: Encryption Id | another value | 2, 2 | the number `Off` |
| Contact/Talk Groups: TG/DMR ID | another value | 20, 17 | cause 3 |
| Digital Contact List 1: TG/DMR ID | another value | 28, 28 | cause 3, and behind a missing line |
| Hot Key: Digi Call Type | another value | 7, 5 | cause 2; no contact: `Off` |
| Zone: B Channel | another value | 6,640, 4368 | cause 1; for line 1 in front of all channels, or between two: `a15-*`, `a3-*` |
| the file | refused → read | 1, 1 | a tab in Your Call Sign |
| Channel: 48 fields of the lines 4001 and 4002 | unknown → known, and a few the other way | 36,949, 6,292 | the pictures of A1 |

Besides, the words behind `unknown` changed, and the notes of two files. The large numbers of Zone: B Channel and GPS Roaming: Zone come from samples that have the lists of the baselines: the first is cause 1, in the third zone of `filled` above all. Every line of this table was looked at; none changes a value that a picture or an export shows otherwise.

## 20. The thirteenth round: 85 more samples, and what stays unknown

`asked5-*` answer the list `samples-wanted-4.md` and a few more questions. They were read with the result of the twelfth round as it was, before anything was changed: 85 files, 163,655 cells of exports, and 1,577 pictures of windows with 34,748 boxes.

### What the unchanged result had

- All files were read, and **no cell of an export was wrong**.
- **One box was wrong, 76 times, for one cause:** GPS Roaming: Radius, with Distance Unit `Inch System`. The reader gave feet. The window had metres.
- 26 rules of sections 18 and 19 were reached, and 25 held. The one that failed is the one about Radius.
- `unknown` where the samples show something now: see below.

Some entries of a step differ from the reader too: 58. In each of them the CPS changed the value after it had been entered, by a later step or by itself. Where such a box has a picture, the picture is as the reader says. Two kinds have none: 16 names of AM Air after that list had been imported again, where the export has the text of the reader, and 10 codes of DTMF after an export without codes had been imported.

### Radius

The rule said: with `Inch System` the window has feet, which are the metres of the file divided by 0.3048 and rounded. The number is right. The condition was too wide. In the 76 pictures with metres no tab of Optional Setting had been opened since the CPS was started. In the 30 with feet one had been, in any tab. In `asked5-unit-a` and `-b` the same file has both, in one run of the CPS, and the six numbers of each fit the two ways exactly. The pictures of `asked4-a14-*`, from which the rule was made, had Optional Setting opened first, all of them, and nobody had asked what was opened before.

So the box depends on something that isn't in the file, nor in the export. What was opened before can be told from the order of the pictures of a sample, and from nothing else. **Radius is unknown with `Inch System` now, for each number but 0, and the reader names both numbers** and the window on which it depends. The export has metres always, and that is known. With `Metric` the window has the number of the file.

**The same mistake elsewhere:** every box that is shown in another unit, or that is calculated. Altitude of APRS is another one. Its unit is chosen in its own window. In metres it has pictures of 13 samples with Optional Setting opened before and of 4 without, `asked4-a14-c` to `-f`, and all are as the reader has them. For all other boxes the samples were opened twice, the second time in the opposite order of windows. In 56 samples every box had the same text both times. So no other box that these samples reach depends on the window that was opened first.

### What was unknown and is shown now

"First" is the first line that is there.

| Box or cell | What it shows | Samples |
|---|---|---|
| AM/FM: AM Work Channel, behind all others | the first line | `1-c2-2`, `1-e1-2` |
| AM Air, line 1 | it is always there for the box too, without a record: the box shows 1 | `1-d1`, `1-d2-2` |
| AM/FM: FM Work Channel, between, behind | the first line | `1-b1`, `1-b2`; `1-c1`, `1-c2-2` |
| APRS: Report Channel 1 to 8, in front; there, but not offered, in front or between | `Current Channel` | `1-d2-1`; `2-a` to `2-g` |
| Analog and Digital Emergency Channel, in front, behind, and Digital between | the first channel that is offered | `1-a1`, `1-a2`; `1-c1`; `1-b2` |
| Roaming Zone in front; Priority Zone A and B behind | the first line | `1-a1`, `1-a2`; `1-c1`, `1-c2-2` |
| Channel: Radio ID, in front | the first one; **the cell of the export is empty** | `3-c` to `3-g`, `own-a` |
| Channel: DTMF ID, 2Tone ID, 5Tone ID, in front | the first line; the export has the number of the file | `3-g`, `own-a` |
| Zone: A Channel, between | the first member that is there. That it is also the lowest one, or the next one, isn't needed any more: in these zones they are different members | `5-a` to `5-d` |
| Zone: B Channel, between, without any member | empty | `5-b` |
| Scan List: Priority Channel 2, between | `Off`; the cells are empty | `5-a` to `5-d` |
| Hot Key: Call Object, in front, behind | empty, in the window and in the export | `4-c`, `11-2b`, `11-2d`; `4-d` |
| Hot Key: Digi Call Type, no contact in front or behind | `Off` for `Group Call`, and for `Person Call` in front; the others stay where a picture has them | `4-c`, `4-d`, `11-2b`, `11-2d` |
| Hot Key: Content, for a type without texts | `Off`, whatever number is left in the file; the export has this number | `10-3a`, `10-3b` |
| Empty members of zones, scan lists and receive groups, in front; of receive groups behind | empty, and `-1` for the number of a contact | `1-a1` to `1-a3`; `1-c1` |
| Channel: AES Digital Encryption and ARC4 Encryption Code, a line whose number was set to `Off`, in front of all that have one, behind them, or with none left | `Off`, as between two others | `1-a3`; `1-c1`, `1-c2-2`; `1-d2-2` |
| The windows of Channel VFO A and B | more values and cases of Reverse, Squelch Mode, DMR MODE, AES and ARC4 and others | `3-*`, `vfo-a`, `vfo-b`, `own-a`, `own-b` |

Three of these went against what the layout would have said if it had only taken the nearest rule:

- **Radio ID and Priority Channel 2.** The layout had the text of the cell for the box. With a line that is there the two are the same. Without it, the cell is empty and the box isn't. The analysis now looks at both, and stops if a picture shows another text for a missing line than the layout would give.
- **Hot Key: Content.** The number in the file is that of a text of the type that was chosen before. Nothing in the file says that it doesn't count, but the type does: `Group Call`, `Person Call`, `Call Tip` and `Off` have no texts. `All Call` has none either, but all pictures of such a key have the number 0. So another number there is unknown.
- **AM Work Channel.** An import numbers the lines of AM Air from 1 on, so a chosen line is behind all others then, and never between two.

### What the CPS does with the choice

Most ways to empty a line make the CPS choose another one by itself, and the file then names a line that is there. So these samples were asked for cases that don't come about: a chosen Zone, Radio ID, Scan List, Receive Group List, 2Tone ID or 5Tone ID between two others or behind all of them can't be reached by deleting, moving, or importing the list again, as far as these samples go. In the files they name the first line, `None`, or the new line of their record. The box is unknown for a number that no file had, and that is a limit without weight for files that the CPS wrote in these ways.

### The limits

For each of these, all open samples were searched for a picture or an export that has the case after all: part 8 of the self-test compares every picture of a window that was opened again and stops if one shows something that the reader calls unknown, and part 1 does so for the cells. Only Other: Language is left there, which has no place in the file.

1. **Radius with `Inch System`:** not in the file; see above. Only the order of the pictures tells it.
2. **Lines that are missing**, in the cases that the tables of section 18 mark with "no sample shows it". The line can be told from the export of the other list; the number of the chosen line from the export of this box, if it has one. For the boxes of Optional Setting, Alarm Setting and for AM and FM Work Channel the number is only in the file.
3. **Hot Key: Digi Call Type** for a pair of types that no picture has: `Group Call` and `Person Call` with a contact that is an All Call now, and `All Call` with one that is a Private Call now. The export has the type of the key, and the list of contacts that of the contact.
4. **Hot Key: Content**, a text in front of all others or behind them, or with no text in the list. The export has the number of the line.
5. **Priority Channel 1 and 2, and A and B Channel, for a channel that is there but is no member**, but for B Channel on line 1. The cell of B Channel has the name of the channel then, member or not, so the export tells it (`edit-channel-copy-3-insert-1`, zone 3, which has no picture). For the other three no export has such a cell.
6. **B Channel in front of all others,** where the first member that is there isn't also the next one. The export has an empty cell, so the number of the line is only in the file.
7. **AES Digital Encryption on a line without a number that has no key either, and ARC4 Encryption Code on one whose Encryption ID isn't empty.** In all pictures the line once had a number and was set to `Off`; the key of AES stayed in the file then, and the one of ARC4 didn't. The numbers of the lines are in no export, and the boxes of the keys are empty in their windows always, so only the steps of a sample tell it, or the file.
8. **Channel VFO A and B:** the values and cases of their windows that no picture of these two lines has. All of them can be told from the export. The cells of the export are known.
9. **What is in no export and has no place in the file,** and what rests on a list that the CPS doesn't write the same way twice: the columns named in "Unknown, or only likely".
10. **Codes that no sample has,** and texts with control characters. They don't come from a window or an import of the CPS, as far as the samples go.

The layout has each condition with its field, and `output.md` has all of them in one table, with a column that says what the condition can be told from.

**How often they come up:** all 4,561 open samples of the main build without the long lists were read. Apart from limit 1 and the columns that are always unknown, 12 values in them are unknown:

- six in the windows of Channel VFO A and B: DMR MODE and Talk Around(Simplex) two each, Band Width and Custom Scrambler (`third-edited-03`, `third-edited-05`, `wanted-08-e`);
- Digital Emergency Channel once, where the first channel isn't digital any more (`edit-channel-down-1`);
- B Channel once, limit 5;
- AES Encryption Code: Encryption Key four times, where a code was confirmed without a key.

The list `anytone-rdt-d578uv-check-differences-6.md` was gone through once more with this result, as a list of samples to look at. Every box that it calls unknown although the CPS shows a value has this value now, or is one of these.

**Named, but never unknown:** for the lines 4001 and 4002 the layout named five boxes as unknown, "unless" the line has one of the cases that pictures show: Busy Lock/TX Permit, Decode Tone, Encode Tone, AES Digital Encryption and ARC4 Encryption Code. Every case there is was in that list. They aren't named for these two lines any more. No value changed by it.

### What the analysis had to learn

- Steps that move lines by an import, and a second start of the CPS with the same file, are new in the records.
- **What was entered counts only as long as nothing later changed it.** Eight kinds of entries are left out because of that: the choice of a line that a later step moved or emptied, codes of DTMF and lines of AM Air after their list was imported again, a choice of AES or ARC4 after the numbers had been changed, and Information ID of 5Tone with the function `Msg Group`, into which the CPS puts the name of the function.
- A number of a line of Analog Emergency ID was counted for DTMF codes where 5Tone codes were chosen. It counts for the chosen kind only now.

### Two values have another form

- **Channel: Radio ID** was a text in `fields`, because it always was the text of the cell. Now it is an object with `choice`, `text`, `list` and `line`, as the other boxes that show a line of a list. Its text is the same as before in every open file.
- **AM/FM: AM Work Channel:** `choice`, the place in the drop-down, is one higher if line 1 of AM Air has no record. The box offers line 1 all the same: in `asked5-1-b1` and eleven more, seven lines were filled, none of them line 1, and the drop-down has eight (`asked5-1-b1-entered-offered-030.png`: 1, 4, 8, 14, 18, 23, 26, 30). The text and the line are the same.

### The long runs of the twelfth round

The self-test and the controls of the unchanged files were run on another computer, without `asked5-*`. The self-test passed. In the controls everything happened that has to. What the two analyses with fewer samples read otherwise are cases that only the samples have which were left out: an All Call with another number, Color Code `15` with DMR MODE 2 or 3, a tab in a text, three names of AM Air, the lines of digital contacts above 65,535, and PTT ID Pause Time of the DTMF window.

Two things in the controls had to be changed for the new samples:

- The control for MEM Zone(B) wanted just the two pictures of `zonebox-*` for a zone in front of all others. There are more now. It takes away the pictures of `zonebox-*`, of `asked5-*`, and of both, and says each time what has to be left.
- A box that one layout gives as a text and the other one as a line of a list, with the same text, is counted apart. Else Radio ID would hide everything else.

All five controls were tried on the bundle without its long lists. They come to an end there, and everything happens that has to. The output isn't kept, because the whole run counts. The control `first` reads two things otherwise that are new: Radius with `Inch System` is a number there, because only `asked5-*` show that it can be the other one, and Radio ID is a text.

### What the self-test had to learn

- The same entries as above are left out, each for a reason that the record or the notes of the bundle give.
- Seven entries that a later setting of the same window changed stand in a table of their own, each with the text that the picture shows (`SHOWN_LATER_5`).
- **Radius:** it compares the window with metres or with feet, depending on whether Optional Setting was opened before in the same series of pictures, and checks that the reader names both numbers.
- **Part 10** has the new cases, each with the pictures that show it, and two new tests: Priority Channel 2 with every number, and Content for every type of a hot key.
- AM Air has a line 1 in every file.

### Old against new

The layout and the decoder of the twelfth round and those of this one were run on all 6,439 open files that weren't only opened and saved again by another build, 6.6 million lines, and every value was compared. Everything that changed:

| Field | Change | Values, files | Why |
|---|---|---|---|
| AM/FM: AM Work Channel | unknown → known | 3, 3 | line 1 is always offered; behind all others: the first line |
| AM/FM: FM Work Channel | unknown → known | 5, 5 | the first line that is there, or `Current Channel` |
| APRS: Report Channel 1 | unknown → known | 3, 3 | the first line that is there, or `Current Channel` |
| APRS: Report Channel 2 | unknown → known | 3, 3 | the first line that is there, or `Current Channel` |
| APRS: Report Channel 3 | unknown → known | 8, 8 | the first line that is there, or `Current Channel` |
| APRS: Report Channel 4 | unknown → known | 8, 8 | the first line that is there, or `Current Channel` |
| APRS: Report Channel 5 | unknown → known | 8, 8 | the first line that is there, or `Current Channel` |
| APRS: Report Channel 6 | unknown → known | 8, 8 | the first line that is there, or `Current Channel` |
| APRS: Report Channel 7 | unknown → known | 3, 3 | the first line that is there, or `Current Channel` |
| APRS: Report Channel 8 | unknown → known | 8, 8 | the first line that is there, or `Current Channel` |
| Alarm Setting: Analog Emergency Channel | unknown → known | 4, 4 | the first line that is there, or `Current Channel` |
| Alarm Setting: Digital Emergency Channel | unknown → known | 7, 7 | the first line that is there, or `Current Channel` |
| Auto repeater: Roaming Zone | unknown → known | 27, 27 | the first line that is there, or `Current Channel` |
| Channel, export[10] | unknown → known | 81, 9 | no contact in front or behind: empty, and `-1` |
| Channel, export[11] | unknown → known | 81, 9 | no contact in front or behind: empty, and `-1` |
| Channel, export[12] | unknown → known | 17, 6 | no Radio ID in front of all others: an empty cell |
| Channel, export[9] | unknown → known | 81, 9 | no contact in front or behind: empty, and `-1` |
| Channel: 2Tone ID | unknown → known | 9, 2 | the first line that is there |
| Channel: 5Tone ID | unknown → known | 9, 2 | the first line that is there |
| Channel: AES Digital Encryption | unknown → known | 4, 4 | a line without a number: `Off` |
| Channel: ARC4 Encryption Code | unknown → known | 4, 4 | a line without a number: `Off` |
| Channel: DTMF ID | unknown → known | 9, 2 | the first line that is there |
| Channel: Radio ID | unknown → known | 17, 6 | the value is `{"choice", "text", "list", "line"}` now, as for the other boxes that show a line, because box and cell can differ |
| Hot Key: Call Object | unknown → known | 5, 4 | no contact in front or behind: empty |
| Hot Key: Content | unknown → known | 10, 2 | a type without texts: `Off` |
| Hot Key: Digi Call Type | unknown → known | 5, 4 | no contact: `Off` |
| HotKey_HotKey, export[4] | unknown → known | 5, 4 | the same |
| HotKey_HotKey, export[6] | unknown → known | 30, 9 | no contact in front, between or behind: empty |
| Other: Priority Zone A | unknown → known | 2, 2 | the first line that is there, or `Current Channel` |
| Other: Priority Zone B | unknown → known | 2, 2 | the first line that is there, or `Current Channel` |
| ReceiveGroupCallList, export[2] | unknown → known | 4, 4 | empty for a missing line |
| ReceiveGroupCallList, export[3] | unknown → known | 4, 4 | empty for a missing line |
| Scan List: Priority Channel 2 | unknown → known | 24, 4 | `Off` |
| ScanList, export[10] | unknown → known | 24, 4 | the same lines |
| ScanList, export[11] | unknown → known | 24, 4 | the same lines |
| ScanList, export[12] | unknown → known | 24, 4 | the same lines |
| ScanList, export[2] | unknown → known | 1, 1 | the same lines |
| ScanList, export[3] | unknown → known | 1, 1 | the same lines |
| ScanList, export[4] | unknown → known | 1, 1 | the same lines |
| Zone, export[2] | unknown → known | 2, 2 | empty for a missing line |
| Zone, export[3] | unknown → known | 2, 2 | empty for a missing line |
| Zone, export[4] | unknown → known | 2, 2 | empty for a missing line |
| Zone: A Channel | unknown → known | 11, 5 | the first member |
| Zone: B Channel | unknown → known | 1, 1 | no member is there: empty |
| a note less | unknown → known | 14, 14 | line 30 and others of Auto Repeater Offset Frequencys: the samples had none above 9 |
| GPS Roaming: Radius | known → unknown | 2,036, 145 | with `Inch System`, see above |
| Channel: Radio ID | the same text, another form | 98,990, 6438 | the value is `{"choice", "text", "list", "line"}` now, as for the other boxes that show a line, because box and cell can differ |
| AM/FM: AM Work Channel | the same text, `choice` one higher | 9, 9 | line 1 is always offered; behind all others: the first line |
| Channel: 13 fields of the lines 4001 and 4002 | unknown → known | 96, 27 | the pictures of `3-*`, `vfo-*` and `own-*` |
| Channel: Radio ID of the lines 4001 and 4002 | the same text, another form | 12,878, 6,439 | the pictures of `3-*`, `vfo-*` and `own-*` |

## 21. The fourteenth round: an All Call that shows as a group call

New were `allcall-a` to `-j`, ten samples about contacts, and `late-edited-02`, which is `edited-02` made again in all three builds with its pictures taken before any key. They were read with the result of the thirteenth round as it was, before anything was changed: 13,720 cells of exports of `allcall-*` and 8,938 of each `late-edited-02`, 116 pictures before any key with 992 boxes, ticks and buttons.

### What the unchanged result had

- All files were read, and **no cell of an export was wrong**.
- **Two boxes were wrong, Call Type and TG/DMR ID, in both lists of contacts, for one cause:** ten contacts that are All Calls. The reader gave `All Call` and `16777215`. The window had `Group Call`, and as the number that of the contact's own record, or nothing. They are line 3 of `allcall-g`, lines 3 and 8 of `-i`, lines 3, 4, 6, 8 and 10 of `-j`, and line 3 of `late-edited-02` in Digital Contact List; and line 8 of `allcall-j` in Contact/Talk Groups.
- All other boxes of these windows were right, Call Alert too.

### The cause

All open pictures of an All Call were looked at, of all builds and in both lists: 352, and 178 of them before any key. The same file and the same export are there in both cases, and no other box of the contact's own window goes with it: not the alert, not the line, not a missing line in front, not the number. What goes with it in all 352 is **another contact, in Contact/Talk Groups:**

| Contact/Talk Groups has the number 16777215 | an All Call in Digital Contact List | an All Call in Contact/Talk Groups |
|---|---|---|
| on no line | `All Call`, `16777215` (79 pictures) | `All Call`, `16777215` (26) |
| on the line with the same number, in an All Call | `All Call`, `16777215` (31) | `All Call`, `16777215`; it is this contact (186) |
| on a line with another number, in an All Call | **`Group Call`**; the number of the record, and nothing if that is 16777215 (28) | **`Group Call`**; the number of the record (2, both of `allcall-j`, line 8) |

It doesn't matter whether the other line is lower or higher. The list that counts is Contact/Talk Groups for the digital contacts too: an All Call with 16777215 in Digital Contact List changes nothing for Contact/Talk Groups (`allcall-h`). The exports have `All Call` and the number of the record in every case.

**The old picture was right.** `edited-02-0` has shown this all the time (section 12). First it was explained by the missing line in front of the contact. Then eight pictures with a missing line had `All Call`, and the picture was set aside, in the analysis and in the self-test, as one that had been taken after the focus had moved. `late-edited-02` shows the same before any key. The other contact had been in the file all the time. One picture that doesn't fit should have been the reason to look at the other lists, and not to doubt the picture. It counts again, and no table of pictures that are set aside for this is left.

**How a file comes there.** By an import, and also by copying: an All Call that is copied and pasted on another line of Contact/Talk Groups gets the number of its line. `edited-01` and `fresh-edited-08` have line 40 in this way, beside line 1 with 16777215. Neither has a picture; the rule gives `Group Call` and 40.

### What nobody has shown

No open file has any of these, so nothing was ever read wrong because of them. The reader says unknown, and the exports of the two lists tell each of them.

| Case | Unknown |
|---|---|
| two or more All Calls with 16777215 in Contact/Talk Groups | Call Type, TG/DMR ID and Call Alert of every All Call, in both lists |
| a private call or a group call with 16777215 in Contact/Talk Groups, alone or beside an All Call | the same |
| 16777215 on no line of Contact/Talk Groups, but in another contact of Digital Contact List | the same, for an All Call of Digital Contact List |
| a private call or a group call whose own number is 16777215 | its Call Type and TG/DMR ID |
| an All Call of Contact/Talk Groups that shows as `Group Call`, with `Ring` or `Online Alert` | Call Alert; line 8 of `allcall-j` has `None`. In Digital Contact List all three alerts have pictures |

In Contact/Talk Groups the rule rests on **one line**, in two pictures. It is the same rule as in the other list, where nine lines show it before any key, and nothing speaks against it. So it is given, and Call Type is called likely there.

### The same mistake elsewhere: does a window depend on another list than the one that it names?

The mistake wasn't in the rule about the type. It was the question: in all rounds a box was compared with its own record, with other boxes of the same window, and with the line that it names. Nobody had asked about lines that it doesn't name. So this was done once for every box that has a picture, with all lists of every sample:

- For each of the 23 lists: is it empty, does it have lines, and does it have the line with the same number as the record that the window shows?
- For each pair of a text of the record and a column of a list: does another line have the same text? 700 such pairs came up in the open samples, 371 of them with a picture.

Where one of these goes with a box that differs from the record, it is one of this table:

| Box | The other list, or the other line | Since |
|---|---|---|
| **Call Type and TG/DMR ID of both lists of contacts** | **All Calls with 16777215 in Contact/Talk Groups** | **now** |
| **Hot Key: Digi Call Type** | the type of the contact that the key names was known. That this type can itself show as another one is new. Where the keys of open samples name an All Call, no contact has 16777215, or it is the one that has it. With one that shows as `Group Call` there is no picture, and no open file has it: **unknown, new** | now |
| **Friend List: TG/DMR ID** | the number of the contact. The friends of all open samples are private calls. What the list shows for a group call, or for an All Call, has no picture: **unknown, new** | now |
| Digital Contact List 1: Call Alert | Friend List: `Online Reminder` for a friend | section 10 |
| Zone: A Channel and B Channel, Scan List: Priority Channel 1 and 2 | the members of the record that are there | sections 18 and 20 |
| Startup Channel A and B | the members of the chosen zone | section 18 |
| Report Channel 1 to 8, the two Emergency Channels | the types of all channels: which are offered, and what stands in front | section 18 |
| Hot Key: Content | the list that Digi Call Type chooses | section 20 |
| Channel: AES Digital Encryption and ARC4 Encryption Code | whether the chosen line has a number | sections 18 and 20 |
| AM/FM: AM Work Channel | line 1, which is always there | section 20 |

All other pairs are equal by chance or always: frequencies and tones that two lists have, names that were made in the same way, and lists that are never empty. What can't be ruled out is a box whose other list never changed in a way that matters in an open sample. A case of this kind that the samples don't have: the same number in a private call of both lists of contacts.

### What the analysis had to learn

- A condition can be about **another record** than the one that the window shows, in the same list or in another one. The analysis counts in which of seven states a contact is: no All Call; nobody has the number; the line with the same number has it; another line has it; only the digital list has it; several have it; one that is no All Call has it. Each state needs pictures of its own. The first four have some.
- States that exclude each other aren't named as unknown.
- The contact of a hot key has one state more: an All Call, while another contact of Contact/Talk Groups has the number 16777215.
- For the friends it looks which types the contacts of all known friends have.
- If no picture of a run shows another number for an All Call than its own, as with fewer samples, the condition is left out, because nothing says then that another contact matters. If the pictures of the two lists show different numbers, nothing that depends on it is settled.

### What the self-test had to learn

- The two boxes of `edited-02-0` are compared with the reader again, in each build.
- **Entries of Call Type.** The export used to be the judge of this box. Now it is the window, so the self-test has to say itself what becomes of an entry. Where the export has another type than the one that was entered, or not this line, the entry is set aside, as before: the CPS takes one All Call by hand. These are the same 72 entries as in the thirteenth round. Where both have `All Call`, and the export of Contact/Talk Groups has an All Call with 16777215 on another line, the window has to show `Group Call`. That is taken from the exports and the pictures, and not from the layout.
- **Part 10** has a new test: 84 copies of a file with both lists, hot keys and friends. Types, alerts and numbers are changed, and the number 16777215 is on no line, one or two lines of Contact/Talk Groups, with an All Call, a group call or a private call, and on none, one or two of Digital Contact List. The test finds out from the pictures itself which cases were seen, and looks whether the reader gives just these. It found one mistake of this round before it was finished: Call Alert was given in the cases for which the type was unknown.

### The long runs of the thirteenth round

The self-test and the controls of the unchanged files were run on another computer, on the whole bundle without the samples of this round. The self-test passed, and in the controls everything happened that has to. What the analysis without the added samples reads otherwise is known from the twelfth and the thirteenth round: numbers of All Calls, Radius, Color Code `15`, and the lines of digital contacts above 65,535, which it refuses.

Two things in the controls are new:

- `Group Call` and `All Call` exchanged in the pictures of Digital Contact List: the rule has to turn round, and does.
- Another number in the pictures of TG/DMR ID of one list only: until now the layout followed it. The number counts for both lists now, so the two don't agree, and the field isn't settled. The script says so.

### The list of the check

`anytone-rdt-d578uv-check-differences-7.md` was gone through as a list of samples to look at.

- **Wrong values.** The All Call of `edited-02` is the case above. Talk Around(Simplex) in four pictures that were taken after a Tab, and characters that a box can't show, `_` and a tab, are as they were: the reader has what the file has, and `output.md` names both (sections 14 and 19).
- **Zone: A Channel in `third-edited-09`, zones 4 and 21:** no picture of them. The first member that is there has the pictures `asked5-5-a` to `-d` for this case.
- **A condition that never comes about.** For Report Channel 1 to 8 the layout named the number 0 as unknown, "no line at all". But 0 is `Current Channel` there, and the reader has always given it. It isn't named any more. No value changed by it.
- **Words that were wrong.** For Custom Scrambler, Digital Encryption and TX Interrupt of the lines 4001 and 4002 the layout said that the cells of the export are known. No export has these three boxes. It says so now.
- **Words that weren't clear.** For B Channel the layout gave the number of the file, and now the line. `output.md` gives the numbers of `export[45]` for DMR MODE, because the box shows `Repeater` for two of them, and says for each condition what it can be told from: for a channel that is no member the export, for a key that was never typed the record, for the content of a hot key the columns 8 and 9.

### Old against new

The layout and the decoder of the thirteenth round and those of this one were run on all 6,452 open files that weren't only opened and saved again by another build, 6.6 million lines, and every value was compared. Everything that changed:

| Field | Change | Values, files | |
|---|---|---|---|
| Contact/Talk Groups: Call Type | another value | 5, 5 | `All Call` → `Group Call` |
| Contact/Talk Groups: TG/DMR ID | another value | 5, 5 | 16777215 → the number of the record: 40 in `edited-01` and `fresh-edited-08`, line 40, which have no picture |
| Digital Contact List 1: Call Type | another value | 14, 9 | `All Call` → `Group Call` |
| Digital Contact List 1: TG/DMR ID | another value | 14, 9 | 16777215 → the number of the record, or empty |

No value of an export changed, and none that was known is unknown now.

## 22. What was compared at the end

*This is the state of the tenth round. Since then the self-test compares the second and the third set and `asked4-*` in the same way. The whole test and the controls are run when the layout is final (sections 18 to 21).*

`anytone-rdt-d578uv-selftest.py` reads records, exports and pictures in its own way and compares every value of every open file of every build; see `anytone-rdt-d578uv-selftest.txt`. No value differs. 14 pictures in which the focus had left a frequency box aren't compared for Talk Around(Simplex) (section 14); the report lists them. The one field for which section 10 of `anytone-rdt-d578uv-deviations.md` has its own rule, the key of "Encryption Code", is compared by this rule. Of "GPS Roaming: Zone" the number of the choice is compared only where the record doesn't count the visible rows (section 12). Report Channel 1 to 8 are compared by name, not by the number of the choice, in the 16 samples of each build where the CPS offered all channels (section 4); the report counts them.

The records of `wanted2-*` have the texts that the boxes showed after the file was opened again. All 397 are compared: 383 with the value of the reader, and 14 are from windows of a line that doesn't exist any more, where the reader must not have that line.

The first set and the samples `tick-*`, `long-*`, `wanted3-*`, `rehearsal3-*` and `zonebox-*` are compared like the others; the report has its own lines for them. The long lists are compared part by part, every line and every cell. The first looks of the window Channel are compared box by box, like all pictures.

Files that the second and the control build opened and saved have no pictures of their own. They are compared with the records and exports, and byte for byte with the files of the main build.

What no part compares with a picture: the lists of members and the text of a message, which are compared with the exports; and the fields of lines that no picture shows, which are compared with the exports only.

## Unknown, or only likely

- Everything under "still open" in section 10, and the cases of sections 11, 12 and 14 that no picture shows or that the pictures don't settle. The layout names each of these fields with its condition ("Where a value can be unknown"), and the reader gives `unknown`.
- Some numbers that are calculated and rounded: altitude in metres (section 13). Line 1 of AM Air is settled (section 19), and so is an `All Call` behind a missing line: that line doesn't matter (section 21). So is the number of a radius in feet, but not when the window shows feet (section 20).
- **An All Call, while the number 16777215 stands in several contacts of Contact/Talk Groups, in one that is no All Call, or only in Digital Contact List in another line:** Call Type, TG/DMR ID and Call Alert (section 21). Call Alert also, if it is `Ring` or `Online Alert`, for an All Call of Contact/Talk Groups that shows as `Group Call`.
- A private call or a group call whose own number is 16777215: Call Type and TG/DMR ID (section 21).
- A hot key whose contact is an All Call, while another contact has 16777215: Digi Call Type (section 21).
- A friend whose contact is a group call or an All Call: its TG/DMR ID (section 21).
- **GPS Roaming: Radius with `Inch System`**, metres or feet: it depends on a window that was opened before, and not on the file (section 20).
- A channel in A Channel, Priority Channel 1 or Priority Channel 2 that is there but is no member, and one in B Channel, if it isn't the one on line 1 (section 19).
- PTT ID Pause Time of the DTMF window: codes of 76 and more are shown as `Off` by the CPS after opening; the reader does the same.
- DMR MODE 1 with Simplex `On`, and 2 or 3 with Simplex `Off`: no file has them. DMR MODE, Color Code and Talk Around(Simplex) are unknown there (sections 11 and 16).
- Boxes and cells that name a line that isn't there, in each case for which the table of section 18 says "no sample shows it".
- Channel VFO A and B: each box of the windows of the lines 4001 and 4002 that has a value or a case for which no picture of these two lines counts (sections 19 and 20). The cells of the export are known; Custom Scrambler, Digital Encryption and TX Interrupt are in no export.
- The columns called likely in the layout: two APRS columns with two values each, and two of the hot keys ("Call Object Call Type" and "Digi Call Type"), of which few values were seen.
- DTMF Self ID: every sample has exactly three letters, because the CPS fills a shorter one up itself (`1` becomes `100`). So nothing shows whether a shorter text would be closed by a 0 or filled up in the file. The layout says so. It is the only text of this kind.
- All constant bytes in the layout.

## Where the check on other samples may fail

In the order of how likely it seems:

1. **Language and the three constant columns.** They are unknown in every file, so they count as not solved. So were they in the first set.
2. **A field that names a line that isn't there, in one of the open cases of section 10.** The reader says unknown. The `edited-*` samples can get there by a list that loses its last member, or by a channel that is moved or put in while an Emergency Channel names its old line.
3. **A box that depends on a second setting**, in a combination that no picture of an open sample has. Thirteen such boxes are known (sections 11, 12, 14 and 16; `rehearsal3-*` had no new one); the layout names what is unknown and what is taken over. That there is another one can't be ruled out: a picture only shows the combinations that its sample has. The first set had two that no older sample showed, the samples `tick-*` had three, the samples `wanted3-*` two. The most exposed are channels that were imported with values that the window itself doesn't let one set. The box can also depend on a line that it doesn't name: that was found in the fourteenth round only (section 21).
4. **A line that isn't there**, in a case that no sample has for just this box (section 18). The box is unknown then. The number in the file and the lines that are there are given beside it.
5. **An All Call, and 16777215 in another contact** of Contact/Talk Groups, in one of the cases that no sample has (section 21). The reader says unknown then. The nearest of them: Digital Contact List has an imported All Call and another one made by hand, and Contact/Talk Groups has none of this number. For an All Call of Contact/Talk Groups itself the rule rests on one line of one sample.
6. **Channel VFO A and B.** 57 pictures show their windows. 19 of the 58 boxes are known for some values or cases only (sections 19 and 20). Each other value of these counts as not solved. The cells of the export are known.
7. **Names of AM Air behind gaps**: right in all open samples, but the CPS changes them again when the file is saved once more.
8. **Radius with `Inch System`.** The reader says unknown. Somebody who knows which window was opened first can take the right one of the two numbers in the reason (section 20). **Altitude in metres**: the reader is only as good as the standard factor with more or fewer decimals.
9. **Numbers and texts at limits that no open sample reached.** The reader reads a text that is longer than any seen only if one way fits the whole file, and says so in `notes`.
10. **Call Object TG/DMR ID of hot keys**: unknown wherever there is no channel with the number of the key.
11. **A hot key whose contact is an `All Call` now**, or was one, in the pairs that no picture has (section 19). The same holds if another contact has 16777215 beside it (section 21).
