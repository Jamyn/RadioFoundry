<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 The RadioFoundry Authors -->

# How the format of the .rdt files was found

The only sources are the files of the bundle and general knowledge about number formats and character sets. This text goes through the questions in the order in which they were asked. `anytone-rdt-d578uv-analyse.py` does the same steps again from nothing but the samples; the names of parts (n58 ...) are those of `anytone-rdt-d578uv-layout.md`.

It was done in six rounds. The first one had the samples of the plan. It left questions open (`anytone-rdt-d578uv-samples-wanted.md`), and 89 more open samples were made for them, `wanted-*`. What was open then is in `anytone-rdt-d578uv-samples-wanted-2.md`, and 17 last samples were made for that, `wanted2-*`. In the fourth round there were no new samples, but another check of the open ones, which found differences between the reader and the pictures. In the fifth round the fourth result was tried on a first set of samples that had been held back, `random-*` and `edited-*`; since then they are open samples. A second set is held back, and nothing of it is known here. In the sixth round there were no new samples, but a second list of differences and a rule for pictures that don't count. Sections 1 to 8 are the state after the sixth round. Section 9 says what the samples of the second round confirmed, and what they showed to be wrong or too narrow in the first result; section 10 says the same of the third round and the second result, section 11 what was wrong in the third result, section 12 what the first set showed about the fourth, and section 13 what was corrected in the fifth.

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
- What a box shows if the file names a line that doesn't exist (any more). The texts in the records of `wanted2-*` say it for the lists of zones and roaming zones: Priority Zone, Startup Zone, Roaming Zone and MEM Zone(A) show the first line that is there (line 3 or 5 in these samples, so it isn't line 1). Startup Channel shows the member with the same number in that first zone, and `VFO` if the zone has fewer members. Pictures of `wanted-02-*`, `-03-*`, `-08-*` and of the baseline `filled` say it for the others: each Report Channel shows `Current Channel`, also for a line with an analog channel; Analog Emergency Channel shows the first channel that is offered. In the exports the Scan List of a channel is `None` then, and the B Channel of a zone is empty. Section 11 has the boxes for which other pictures show it. For all other references no sample shows it, and the reader says unknown.
- When a record is deleted, the CPS changes some fields that name it in the file itself: `None` for Scan List and Receive Group List, `Off` for a priority channel or a hot key, the first line that is there for Contact, Radio ID, MEM Zone and FM Work Channel, and the first channel that is offered for the two Emergency Channels. So these name a missing line only if it was never there, or went with its last member.
- Which channels a Report Channel offers isn't in the file: in `filled` all of them, as long as nothing was imported, otherwise the digital ones, while the records of the analog channels are the same byte for byte. So the number of the choice can differ there, but not the name.

## 5. What is exported that isn't in the file?

- DTMF Encode: every line shows the text of line 1, cut to the length of its own.
- Hot keys that were never touched aren't in the file, but the CPS exports them with texts of its own.
- "Call Object TG/DMR ID" of hot key k. *First taken for* the call type of contact 1. It is the call type of the contact of channel k (all lines of all samples that have a channel k). Without a channel k the same file was exported in different ways by two runs, so the text isn't from the file: unknown. The two columns beside it have the call type and the ID of the contact of key 1, on the lines of all digital keys (`wanted-04-*`).
- FM and AM have a record 101 in every file that the CPS neither shows nor exports.

## 6. What is left?

After all this, one byte differs between samples and belongs to nothing: n122 + 2 is 0 in the 53 samples of the main build where the APRS export was imported (`column-aprs-*`, `wanted-08-*`, `wanted-19-*`, `random-*`, `edited-*`), else 1. Unknown. About 75 places are the same everywhere. They are listed in the layout. The first round had 145.00000 MHz among them, four bytes that never changed and looked like a frequency that the APRS export shows as 145; `wanted-19-d` changed them by import, and they are this column.

## 7. Builds, modes, models

- All files of the second and the control build are the same, byte for byte, as those of the main build with the same name. Files opened and saved again by them are the same too, but for one, where the byte behind each of the two empty contact lists differs. This byte is left over from what was in memory; it carries no value.
- `program-band-*`: one byte is the number in the name of the frequency mode. Another mode also changes the limits of the scan and other frequencies.
- D578UV and D578UVII give the same file. The version of the CPS isn't recognisable; `V1053` and `V111` are the same in all samples.

## 8. Is a result there only because it was put in?

The analysis has tables with names, phrases and a few things from pictures and the plan; each names its source, and none has a place or a size. To test that the rest comes from the samples, `anytone-rdt-d578uv-controls.py` runs the analysis on changed samples (results in `anytone-rdt-d578uv-controls.txt`):

- **files:** three bytes were put in near the beginning of every file, the bytes of two settings changed places, and the codes of a third were raised by 7. The layout showed just this: the size field became the size less 17, the three settings behind the new bytes moved by 3, the two changed places, the codes began at 7. The other 407 settings came out as before.
- **records:** the names of two settings were exchanged in all records: their places were exchanged. The values of one setting were shuffled among its samples: it was not found. All 95 samples with one setting were taken away: it was not found. The same samples are the evidence for many settings of other tabs, so 21 others weren't found either. None was put at a wrong place.
- **fewer:** 1,219 samples were taken away (half of all but the groups that set single things). Every setting was still found, at the same place; one table of codes lost its "Off" (the pause of the 5Tone PTT ID), because no sample with it was left; it is called likely then, since a choice without a sample is never called sure. The samples that were taken away were read with the layout found without them: of 7.18 million values 9,746 were given as unknown instead of a value, and **none was otherwise**. In the fourth round it was 116,778 and 290; half of the samples of the first set are left in this control, which is the likely reason, since they set nearly everything.
  A first run of this control in the fifth round showed a mistake: "Multiple key" and "Random key" of the channels came out otherwise, 32,205 values. The analysis had connected them with columns of the export that have another name, because most of their values, `Off` and `On`, happened to agree. Now a column of another name is only taken if all values agree. With all samples this changes nothing: the layout is the same, byte for byte.
  In the first round the same test had left 46 settings unfound, put one on the byte of another setting, and gave 31475 values otherwise. Since then the analysis looks for two settings on one place and marks both; in the layout from all samples no two settings share a place. The new samples do the rest.
- **first:** the first set of held-back samples is taken away and read with the layout found without it (end of section 12).
- **pictures:** what the analysis takes from pictures (sections 11 and 12) is a table of texts, each with the name of its picture. The texts were changed in eleven ways. Two texts of "DMR MODE" exchanged: the rule came out the other way round. A wrong number or name for a line of a list (four trials): the analysis stopped, because no list has that text on that line. Another word for a code or for the empty box (three trials): the layout has the other word. The two words of "Call Alert" exchanged: another rule for each. Ticked and not ticked exchanged for "Talk Around": the analysis stopped, because the two pictures before OK then show nothing else than the later ones (section 13). Another ID for `All Call`: the layout has the other one. With the right table again the layout was the same.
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
- B Channel of a zone that was only imported and never opened: its number names a channel that isn't there. The export is empty for it and for its two frequencies; that is what the reader gives in `export`. The box in the window shows the first member of the zone instead. The third result gave the empty text for the box as well; now `fields` has what the box shows (section 11).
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

For number 1 and the lines 4001 and 4002 (Channel VFO A and B): no picture shows their windows. All their fields are taken over from the other channels, and the layout says so. For number 8: Frequency and Scan are the cells of the export in the words that the window has on the other lines; this is taken over, and the layout says so. What the window has for Name isn't known, so it is given as unknown.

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
- **2TONE Decode, R5toneBot and R5ToneEot of a channel** are also lines of a list. If the line isn't there, the box shows the first one that is. Without any line, 2TONE Decode is empty, and the other two show `customize`.
- **Squelch Mode of a channel:** the last two choices show as `Carrier` for a digital channel without an Optional Signal. The CPS doesn't let one choose this; only imported channels have it. For the other channel types no picture showed it then. *Section 12 has the wider rule.*
- **Talk Around of a channel:** one picture has no tick although file and export say `On`; DMR MODE is 0 there and the channel isn't a digital one. One picture isn't enough for a rule. For this combination the fourth result said unknown. *That was the wrong condition, and the picture is set aside now, see section 13.*
- **Call Alert of a contact:** `Online Alert` shows as `None` for a group call. Other alerts that don't fit the call type have no picture: unknown. (Section 12 has the one of an `All Call`.)
- **GPS Roaming: Zone** shows the name of the zone, not its number, and is empty if the zone isn't there.
- **B Channel of a zone** that names a channel that isn't there: the box shows the first member. The export is empty.
- **Content of a hot key** shows the text of the message or state, not its number, and `Off` for 0. **Digi Call Type** shows `Off` for a group call without a Call Object.
- **5Tone information lines without a record:** Function Option and Decoding Response were given as plain texts instead of choices. The new self-test found this one, not the pictures.

### Taken over, because no picture shows it

- All fields of the lines 4001 and 4002 of the channels, from the other channels.
- Frequency and Scan of line 1 of AM Air without a record, from the other lines.
- "Squelch Mode" with some channel types and "Talk Around" with some combinations of Channel Type, DMR MODE and Simplex, from the pictures with the other ones (sections 12 and 13). The layout lists them at the field ("No picture shows ...").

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
| Channel: Talk Around(Simplex): the reader has a tick, the box doesn't | 1 picture (`random-13-30`) | taken as **wrong** then, see below; the picture is set aside now (section 13) |
| Digital Contact List 1: Call Type and TG/DMR ID: `All Call` and `16777215`; the box has `Group Call` and nothing | 3 pictures, one sample in three builds (`edited-02-0`), listed as empty text, as one drawing with two texts, and as a drawing that is too narrow | **wrong**, see below |
| Channel: Squelch Mode unknown, the box shows something | 7 pictures | unknown, now settled |
| Channel: Talk Around(Simplex) unknown | 19 pictures | unknown, now settled (the rest in section 13) |
| Digital Contact List 1: Call Alert unknown | 12 pictures | unknown, now settled |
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

- **Squelch Mode.** The fourth result had `Carrier` instead of the last two choices only for digital channels, since the only two pictures were of digital ones. Six pictures show it now, with `A-Analog` (`edited-07-12`), `D-Digital` (`random-20-30`, `random-06-30`, `wanted-08-commercial-8-35`, `wanted-08-c-35`) and `A+D TX A` (`edited-04-12`); in the last one `Optional Signal` is the text that is replaced. So the type of the channel doesn't matter: all three choices with an Optional Signal in their name show as `Carrier` if Optional Signal is `Off`. `CTCSS/DCS` shows as it is, for a digital channel too (`random-11-32`). Not every choice was seen with every type; the layout lists what is taken over from the other types. With CTCSS/DCS Decode `Off` and another choice than `Carrier` there is still no picture: unknown.
- **Talk Around.** The fourth result had one picture without its tick (`wanted-08-alias-37`) and gave unknown for the combination of DMR MODE and Channel Type of this channel. That was the wrong condition: the new samples have ticks with every DMR MODE and every Channel Type, also with this combination. There is one more picture without its tick, `random-13-30`, and it has another combination. What these two have in common in the file is a large distance between Receive and Transmit Frequency: 67.4125 MHz and 249.08125 MHz. But the ticks of `random-10-30` (269.9875 MHz) and `random-06-32` (282.8875 MHz) are there. All 36 other pictures with `On` have their tick; the largest distance among them is 47.375 MHz (`edited-10-9`). So the reader gives the tick up to this distance, and unknown beyond it.
  There is a sign that the two pictures aren't about the file at all. In both samples the record says that the box looked as it did before `OK`, when it was ticked. These are the only two places among all ticks of channels where record and picture don't agree. But the picture is what counts, and nothing in the file tells such a case from the others. Up to 47.375 MHz none has happened in 36 pictures; that is all that can be said. `random-13` line 1 and `wanted-08-alias` line 3 are named as **exceptions that no rule explains**. *This was the state of the fifth result. The two pictures are set aside now, and the limit is gone, see section 13.*
- **Call Alert of a digital contact.** `Online Alert` with `All Call` shows `None`, as with `Group Call` (`random-07-70`, `random-16-70`, `random-17-71`, `random-23-70`, `edited-02-0`). `Ring` and `Online Reminder` with these two types have no picture, and in the window Contact/Talk Groups `Online Alert` with `All Call` has none either: unknown, as before. It isn't taken over from the digital contacts, since there a picture shows that the box replaces a text.
- **An `All Call` behind a missing line.** `edited-02-0` shows line 3 of the digital contacts. Line 2 was deleted before. File and export have `All Call` and `16777215`; the box has `Group Call` and an empty ID, in all three builds. The 15 other pictures of an `All Call` in this list have no missing line in front, and show what the file has. Contacts of the other two types behind a missing line are right in all pictures (for example `wanted-08-c-73`, `wanted-08-d-74`), and so is an `All Call` behind one in Contact/Talk Groups (`wanted-08-c-66`). One sample is no rule: the reader gives unknown for the two boxes of an `All Call` with a missing line in front, and the layout names the sample. The export isn't touched by this.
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

The control `first` takes the first set away with its pictures, finds the layout again, and reads the first set with it. This is the state before these samples were seen, with the analysis as it is now (after the sixth round). All 413 settings are found at the same place; one has fewer known codes, the altitude has another limit for its factor, and two columns of the scan lists lack the code of `Current Channel`. Of the 793,252 values of the 36 samples of the main build, 300 are unknown instead of a value: Squelch Mode 258, Radius in feet 34 (the older pictures leave the factor more open), Call Alert 6, and the two boxes of `edited-02`. **None is another value**, but for the note about a missing line (`missing_lines`) at 20 first priority channels with `Current Channel`; the cells are the same. So the places and codes don't depend on the first set. The rules for boxes do.

This isn't a blind test: the analysis was changed after the first set had been seen.

## 13. The sixth round: a second list of differences, and two pictures that don't count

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

- **`edited-02-0`.** The list says that this picture is no evidence, and that the reader should give what the export has for Call Type and TG/DMR ID. Section 18, which is newer, says that it counts. The record agrees with that: it names Call Type under `other`; TG/DMR ID isn't under `same`, and no step of the sample set it. So nothing shows that the opened window ever looked as before OK. Export and picture don't agree here, one sample is no rule, and the two boxes of an `All Call` behind a missing line stay unknown (section 12).

No other condition for "unknown" hangs on a picture that is set aside: the only field with such a picture is Talk Around.

### Every number that is calculated and rounded

The radius raised the question for the other numbers that the CPS calculates. All encodings of the layout were gone through for this. "What the samples don't settle is unknown" holds here too.

- **Altitude of the APRS window with the unit Meter.** The window shows the feet of the file in metres. The 37 values in the samples (36 different ones) allow factors between 0.304787 and 0.304815. A foot is exactly 0.3048 m, but 625 feet are exactly 190.5 m, and no sample shows how the CPS rounds a half. This concerns 625, 1875, 3125, 4375, 5625, 6875, 8125 and 9375 among the numbers up to 9999. And the CPS may divide by the number of feet in a metre instead. The samples allow 3.28084 for this, and also 3.2808 (but neither 3.281 nor 0.305). Where these ways give different metres, the reader says unknown: for 189 of the numbers up to 9999, the eight included. The fifth result had rounded a half up and taken 0.3048. None of the 189 is in an open sample with this unit. A number typed in metres never leads to one of them (tried for all from 0 to 9999); they can be there if feet were typed and the unit was changed afterwards.
- **Radius in feet:** see above.
- **AM Air, column Frequency[MHz] of the export.** The file has five decimals, the export four. In all samples the fifth is 0, so nothing shows whether the CPS would round or cut it off. The reader had rounded. Now such a frequency is unknown in the export. The window shows all five decimals, so there nothing is rounded.
- **VFO Scan, four frequencies.** The window shows seven figures. The samples have codes that end in 9, 0 and 1 (40, 93 and 37 texts), and they are rounded to the nearest. The other last figures were unknown already.
- **Degrees with five decimals** (APRS, GPS Roaming): settled. They come from hundredths of a minute, so what is cut off is 0, a third or two thirds, never a half. All three occur among the 269 different texts in the records. Rounding to the nearest fits all but ten, and those ten (two boxes in each of five samples, for example `wanted-08-c-81`) are the text of the box Aprs Alt Data, copied in place of the right one; the pictures of these boxes agree with the reader. Cutting off and rounding up fail for many more, and so does calculating with single precision.
- Transmit frequencies and offset frequencies are calculated without a rest.

The self-test has a new part 9 for this. It calculates each of these ways itself, looks which ones fit all samples, and puts every altitude from 1 to 9999 and every radius from 1 to 30000 into a file. The reader has to say unknown just where the ways that fit differ, and does.

## 14. What was compared at the end

`anytone-rdt-d578uv-selftest.py` reads records, exports and pictures in its own way and compares every value of every open file of every build; see `anytone-rdt-d578uv-selftest.txt`. No value differs. For two boxes the picture before OK is what is compared (section 13); the report lists them. The one field for which section 10 of `anytone-rdt-d578uv-deviations.md` has its own rule, the key of "Encryption Code", is compared by this rule. Of "GPS Roaming: Zone" the number of the choice is compared only where the record doesn't count the visible rows (section 12). Report Channel 1 to 8 are compared by name, not by the number of the choice, in the 16 samples of each build where the CPS offered all channels (section 4); the report counts them.

The records of `wanted2-*` have the texts that the boxes showed after the file was opened again. All 397 are compared: 383 with the value of the reader, and 14 are from windows of a line that doesn't exist any more, where the reader must not have that line.

The first set is compared like the others; the report has its own lines for it.

Files that the second and the control build opened and saved have no pictures of their own. They are compared with the records and exports, and byte for byte with the files of the main build.

What no part compares with a picture: the lists of members and the text of a message, which are compared with the exports; and the fields of lines that no picture shows, which are compared with the exports only.

## Unknown, or only likely

- Everything under "still open" in section 10, and the cases of sections 11 and 12 that no picture shows or that the pictures don't settle. The layout names each of these fields with its condition ("Where a value can be unknown"), and the reader gives `unknown`.
- A digital contact with `All Call` behind a missing line (section 12), and some numbers that are calculated and rounded: radius in feet, altitude in metres, AM frequency in the export (section 13).
- PTT ID Pause Time of the DTMF window: codes of 76 and more are shown as `Off` by the CPS after opening; the reader does the same.
- The columns called likely in the layout: two APRS columns with two values each, and two of the hot keys ("Call Object Call Type" and "Digi Call Type"), of which few values were seen.
- DTMF Self ID: every sample has exactly three letters, because the CPS fills a shorter one up itself (`1` becomes `100`). So nothing shows whether a shorter text would be closed by a 0 or filled up in the file. The layout says so. It is the only text of this kind.
- All constant bytes in the layout.

## Where the check on other samples may fail

In the order of how likely it seems:

1. **Language and the three constant columns.** They are unknown in every file, so they count as not solved. So were they in the first set.
2. **A field that names a line that isn't there, in one of the open cases of section 10.** The reader says unknown. The `edited-*` samples can get there by a list that loses its last member, or by a channel that is moved or put in while an Emergency Channel names its old line.
3. **A box that depends on a second setting**, in a combination that no picture of an open sample has. Nine such boxes are known (sections 11 and 12; Talk Around isn't one of them any more); the layout names what is unknown and what is taken over. That there is another one can't be ruled out: a picture only shows the combinations that its sample has. The first set had two that no older sample showed. The most exposed are channels that were imported with values that the window itself doesn't let one set.
4. **Talk Around without its tick.** Two of 40 pictures show the box otherwise than the file, and nothing in the file explains it (section 13). They are set aside, because the record says that the window looked otherwise before. If the tick is gone already when the window is compared, the record names the field under `other`; then the picture counts, and the reader's tick is wrong. No open sample has that.
5. **An edited list of digital contacts.** What a window shows behind a missing line is known from few pictures (section 12).
6. **Channel VFO A and B.** No picture shows their windows. Their values are taken over from the other channels.
7. **Names of AM Air behind gaps**: right in all open samples, but the CPS changes them again when the file is saved once more.
8. **Radius in feet, altitude in metres.** The reader is only as good as the standard factor with more or fewer decimals; the largest radius in a picture is 28448 feet. The altitude in metres rests on the standard in the same way.
9. **Numbers and texts at limits that no open sample reached.** The reader reads a text that is longer than any seen only if one way fits the whole file, and says so in `notes`.
10. **Call Object TG/DMR ID of hot keys**: unknown wherever there is no channel with the number of the key.
