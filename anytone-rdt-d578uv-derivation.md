<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 The RadioFoundry Authors -->

# How the format of the .rdt files was found

The only sources are the files of the bundle and general knowledge about number formats and character sets. This text goes through the questions in the order in which they were asked. `anytone-rdt-d578uv-analyse.py` does the same steps again from nothing but the samples; the names of parts (n58 ...) are those of `anytone-rdt-d578uv-layout.md`.

It was done in three rounds. The first one had the samples of the plan. It left questions open (`anytone-rdt-d578uv-samples-wanted.md`), and 89 more open samples were made for them, `wanted-*`. What was open then is in `anytone-rdt-d578uv-samples-wanted-2.md`, and 17 last samples were made for that, `wanted2-*`. Sections 1 to 8 are the state after the third round. Section 9 says what the samples of the second round confirmed, and what they showed to be wrong or too narrow in the first result; section 10 says the same of the third round and the second result.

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
- The keys that a channel names, "AES Digital Encryption" and "ARC4 Encryption Code": the line of the key, not its number. The window shows the number that stands on that line, also if it is changed later (`wanted-05-*`). The export has the line.
- Startup Channel holds the number of the member in the zone, not of the channel.
- FM Work Channel, AM Work Channel and Analog Emergency ID show the number of the line, not a name (pictures). Which list the Emergency ID means depends on Analog ENI Type Select; with "None" the box is empty.
- Friend List holds the line in the digital contact list, not the ID. The window sorts by the name. An alert "Online Alert" of a contact in that list is exported as "Online Reminder".
- What a box shows if the file names a line that doesn't exist (any more). The texts in the records of `wanted2-*` say it for the lists of zones and roaming zones: Priority Zone, Startup Zone, Roaming Zone and MEM Zone(A) show the first line that is there (line 3 or 5 in these samples, so it isn't line 1). Startup Channel shows the member with the same number in that first zone, and `VFO` if the zone has fewer members. Pictures of `wanted-02-*`, `-03-*`, `-08-*` and of the baseline `filled` say it for the others: each Report Channel shows `Current Channel`, also for a line with an analog channel; Analog Emergency Channel shows the first channel that is offered. In the exports the Scan List of a channel is `None` then, and the B Channel of a zone is empty. For all other references no sample shows it, and the reader says unknown.
- When a record is deleted, the CPS changes some fields that name it in the file itself: `None` for Scan List and Receive Group List, `Off` for a priority channel or a hot key, the first line that is there for Contact, Radio ID, MEM Zone and FM Work Channel, and the first channel that is offered for the two Emergency Channels. So these name a missing line only if it was never there, or went with its last member.
- Which channels a Report Channel offers isn't in the file: in `filled` all of them, as long as nothing was imported, otherwise the digital ones, while the records of the analog channels are the same byte for byte. So the number of the choice can differ there, but not the name.

## 5. What is exported that isn't in the file?

- DTMF Encode: every line shows the text of line 1, cut to the length of its own.
- Hot keys that were never touched aren't in the file, but the CPS exports them with texts of its own.
- "Call Object TG/DMR ID" of hot key k. *First taken for* the call type of contact 1. It is the call type of the contact of channel k (all lines of all samples that have a channel k). Without a channel k the same file was exported in different ways by two runs, so the text isn't from the file: unknown. The two columns beside it have the call type and the ID of the contact of key 1, on the lines of all digital keys (`wanted-04-*`).
- FM and AM have a record 101 in every file that the CPS neither shows nor exports.

## 6. What is left?

After all this, one byte differs between samples and belongs to nothing: n122 + 2 is 0 in the 17 samples where the APRS export was imported (`column-aprs-*`, `wanted-08-*`, `wanted-19-*`), else 1. Unknown. About 75 places are the same everywhere. They are listed in the layout. The first round had 145.00000 MHz among them, four bytes that never changed and looked like a frequency that the APRS export shows as 145; `wanted-19-d` changed them by import, and they are this column.

## 7. Builds, modes, models

- All files of the second and the control build are the same, byte for byte, as those of the main build with the same name. Files opened and saved again by them are the same too, but for one, where the byte behind each of the two empty contact lists differs. This byte is left over from what was in memory; it carries no value.
- `program-band-*`: one byte is the number in the name of the frequency mode. Another mode also changes the limits of the scan and other frequencies.
- D578UV and D578UVII give the same file. The version of the CPS isn't recognisable; `V1053` and `V111` are the same in all samples.

## 8. Is a result there only because it was put in?

The analysis has tables with names, phrases and a few things from pictures and the plan; each names its source, and none has a place or a size. To test that the rest comes from the samples, `anytone-rdt-d578uv-controls.py` runs the analysis on changed samples (results in `anytone-rdt-d578uv-controls.txt`):

- **files:** three bytes were put in near the beginning of every file, the bytes of two settings changed places, and the codes of a third were raised by 7. The layout showed just this: the size field became the size less 17, the three settings behind the new bytes moved by 3, the two changed places, the codes began at 7. The other 407 settings came out as before.
- **records:** the names of two settings were exchanged in all records: their places were exchanged. The values of one setting were shuffled among its samples: it was not found. All 70 samples with one setting were taken away: it was not found. The same samples are the evidence for many settings of other tabs, so 55 others weren't found either. The DTMF Self ID was read as three bytes in the middle of one part of 21 bytes, as in the first round, and not as a text of its own (see "Unknown"); all settings in this part were at the right place. None was put at a wrong place.
- **fewer:** 1201 samples were taken away (half of all but the groups that set single things). Five settings weren't found, and one table of codes lost its "Off" (the pause of the 5Tone PTT ID), because no sample with it was left; it is called likely then, since a choice without a sample is never called sure. The samples that were taken away were read with the layout found without them: of 6.8 million values none was different. 88949 were given as unknown instead of a value. Six times a scan list came without the note about a missing line of its first priority channel (`missing_lines`): without those samples the number of that line looks like one more code for an empty cell. The cells themselves are the same.
  In the first round the same test had left 46 settings unfound, put one on the byte of another setting, and gave 31475 values otherwise. Since then the analysis looks for two settings on one place and marks both; in the layout from all samples no two settings share a place. The new samples do the rest.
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

- **FM VFO/MEM and AM VFO/MEM had their two words exchanged.** The survey names the words of this list in the other order, and the records only have the number of the choice, so no comparison could notice it. A picture showed it. Then the pictures of all 16 fields whose words come from such a sentence of the survey were looked at; the other 14 were right. The self-test now has a table of values read from 50 pictures.
- **FM Work Channel, AM Work Channel and Analog Emergency ID** were given with the name or frequency of the line; the box shows its number. And Emergency ID was always looked up in the DTMF codes; with 5Tone it means the 5Tone list.
- **5Tone Information Function Name** of "Msg Group" was given empty; the window shows the Information ID there. An information record without an ID was given as missing instead of empty.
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
- B Channel of a zone that was only imported and never opened: its number names a channel that isn't there. The export is empty for it and for its two frequencies; that is what the reader gives. The box in the window shows the first member of the zone instead. The notes of the bundle have this under "Window and export differ". The export counts.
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

- What FM Work Channel, AM Work Channel, MEM Zone(B), Digital Emergency Channel, Analog Emergency ID, the two offsets of the auto repeater, the Receive Group List and the keys of a channel, the A Channel of a zone, the second priority channel of a scan list and the object of a hot key show when they name a line that isn't there.
- What the hot key column "Call Object TG/DMR ID" holds on line k without a channel k (section 5).
- What the byte in section 6 does.
- Where Language and the three constant columns stand.

## 11. What was compared at the end

`anytone-rdt-d578uv-selftest.py` reads records and exports in its own way and compares every value of every open file of every build; see `anytone-rdt-d578uv-selftest.txt`. No value differs. The one field for which section 10 of `anytone-rdt-d578uv-deviations.md` has its own rule, the key of "Encryption Code", is compared by this rule. Report Channel 1 to 8 are compared by name, not by the number of the choice, in the 16 samples of each build where the CPS offered all channels (section 4); the report counts them.

The records of `wanted2-*` have the texts that the boxes showed after the file was opened again. All 397 are compared: 383 with the value of the reader, and 14 are from windows of a line that doesn't exist any more, where the reader must not have that line.

What only a picture shows is compared for the 52 pictures that are in the table of the self-test. Other entries that came back otherwise and that only a picture shows are left out and counted there. 14 whole windows of `wanted-08-*` were compared by eye as well; these aren't part of the test.

## Unknown, or only likely

- Everything under "still open" in section 10. The layout names each of these fields with its condition ("Where a value can be unknown"), and the reader gives `unknown`.
- PTT ID Pause Time of the DTMF window: codes of 76 and more are shown as `Off` by the CPS after opening; the reader does the same.
- The columns called likely in the layout: two APRS columns with two values each, and two of the hot keys ("Call Object Call Type" and "Digi Call Type"), of which few values were seen.
- DTMF Self ID: every sample has exactly three letters, because the CPS fills a shorter one up itself (`1` becomes `100`). So nothing shows whether a shorter text would be closed by a 0 or filled up in the file. The layout says so. It is the only text of this kind.
- All constant bytes in the layout.

## Where the check on other samples may fail

In the order of how likely it seems:

1. **Language and the three constant columns.** They are unknown in every file, so they count as not solved.
2. **A field that names a line that isn't there, in one of the open cases of section 10.** The reader says unknown. The `edited-*` samples can get there by a list that loses its last member, or by a channel that is moved or put in while an Emergency Channel names its old line.
3. **Greyed out fields** in combinations that no open sample has. The reader gives what the file keeps, and the pictures agree with it in all cases that were seen.
4. **What a window shows and no text of a record holds**: these values were read from pictures of a part of the samples only. The words of all drop-downs with a fixed list come from the survey.
5. **Names of AM Air behind gaps**: right in all open samples, but the CPS changes them again when the file is saved once more.
6. **Numbers and texts at limits that no open sample reached.** The reader reads a text that is longer than any seen only if one way fits the whole file, and says so in `notes`.
7. **Call Object TG/DMR ID of hot keys**: unknown wherever there is no channel with the number of the key.
