<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 The RadioFoundry Authors -->

# How the format of the .rdt files was found

The only sources are the files of the bundle and general knowledge about number formats and character sets. This text goes through the questions in the order in which they were asked. `anytone-rdt-d578uv-analyse.py` does the same steps again from nothing but the samples; the names of parts (n58 ...) are those of `anytone-rdt-d578uv-layout.md`.

## 1. What kind of file is it?

*Question:* are there fixed positions? *Samples:* the two baselines, and every `single-*` sample against the baseline that it was made from.

- Nearly every setting changes one byte of its own, or two or four. Nothing else changes with it, so there is no checksum.
- As soon as a text or a list gets longer, all that is behind it moves. So the file is a row of parts, and the parts have to be read one after the other.
- Four bytes near the beginning always go with the size of the file: they are the size less 14. This is the first thing that the analysis has to find: in every pair of files of another size, the first difference is there.

*How the analysis finds the parts:* all samples are read side by side from the left. At the first place where samples whose size differs from that of their baseline differ, something of variable length must begin. Every general kind is tried there: a text closed by 0, a text with its length in front or with a greatest length, a list with a number of records in one or two bytes (and records of one or more bytes, with texts, with members), a list with its size in bytes, letters packed into fewer than 8 bits, a switch byte with something optional behind it. One is taken only if behind it the samples are the same again as their baselines, and if the numbers of records fit the records of the samples. At the end every sample has to be read to its last byte.

*Tried, and wrong:*

- The first "text" that was found was the size field. It got a kind of its own (a number that covers the rest of the file).
- "Texts are closed by a 0" fails for texts that fill their box: the GPS template with 32 letters has no 0. This differs from text to text. Group names of 16 letters have the 0, channel names of 16 letters don't. So for each text the samples with the longest text decide. For some texts no sample has the full length (see "Unknown").
- With 100 letters as the limit of a message without the 0 all files were still read to their exact end, and yet the messages were wrong. Since then the line numbers of the records also have to go up.
- The switch before the hot keys can't be told from a list of 0 or 1 records in most samples; the hot key samples of other keys (`cell-hotkey-*`) settle it, since the record has the number of the key.
- Names of the AM Air list are behind the list, 16 bytes for each record. The CPS gives line n the n-th name, not the name of the n-th record (`edit-am-*`).
- Contacts: letters of 7 bits, the lowest bits first; found because the texts of a contact take 7/8 of the bytes that they should (`text-contact-Name-*`, `text-digital-*`).
- The third of the four quick calls is never used in a sample. Its optional part is taken over from the other three and marked.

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
- VFO scan frequencies have 41002499 for 410.02500: the CPS puts them through a number with about 7 figures and cuts off. The window shows 7 figures. For a frequency with 8 figures there is no sample.
- The altitude of the APRS window is in feet, also if the unit is Meter (`pair-36-*`: 123 m gives 404). One value only, therefore likely.
- "Busy Lock/TX Permit" has other texts for each channel type. Two types were seen with two of the codes only; the others are taken over from the type whose texts are the same for the seen ones.
- The times and lists of 5Tone encode were seen with three of the 15 standards. The numbers are those of the same list in the 5Tone window, so the other 12 are taken over (likely).

## 4. What does a reference hold: a line number, a count, or a name?

*Question:* after lines 1 and 2 of a list are deleted, does a reference hold 2 (the line) or 0 (how many lines are above)? *Samples:* `edit-*`, `records-*-gaps`.

- It is the line number, less 1 or not, for channels, contacts, radio IDs, roaming channels, the zones of the two VFOs, FM, AM and ARC4 lines. Samples with gaps show it.
- For scan lists and receive groups of a channel, roaming zone, offsets of the auto repeater, priority and startup zones, and the DTMF code of the emergency alarm no sample has a gap in front of a line that is in use. There it is taken over from the others (likely).
- "AES Digital Encryption" of a channel: in all samples the line of the key, its Encryption Id and its place among the keys are the same number. Which one it is stays unknown, and the reader says so when they differ.
- A deleted contact: the channel exports an empty name and -1. For most other lists it isn't known what is shown for a line that isn't there.
- Friend List: holds the line in the digital contact list, not the ID. An alert "Online Alert" of a contact in that list is exported as "Online Reminder".

## 5. What is exported that isn't in the file?

- DTMF Encode: every line shows the text of line 1, cut to the length of its own.
- Hot keys that were never touched aren't in the file, but the CPS exports them with texts of its own.
- "Call Object TG/DMR ID" of hot key k. *First taken for* the call type of contact 1. It is the call type of the contact of channel k (all lines of all samples that have a channel k). Without a channel k the same file was exported in different ways by two runs, so the text isn't from the file: unknown.
- FM and AM have a record 101 in every file that the CPS neither shows nor exports.

## 6. What is left?

After all this, one byte differs between samples and belongs to nothing: n171 + 2 is 0 in the three samples where the APRS export was changed and imported (`column-aprs-filter-3`, `column-aprs-filters`, `column-aprs-none`), else 1. Unknown. About 75 places are the same everywhere. They are listed in the layout. Four of them (n155 + 1) are 145.00000 MHz if read as a frequency, and the APRS export has a column that always says 145; as neither ever changes, this is no more than likely.

## 7. Builds, modes, models

- All files of the second and the control build are the same, byte for byte, as those of the main build with the same name. Files opened and saved again by them are the same too, but for one, where the byte behind each of the two empty contact lists differs. This byte is left over from what was in memory; it carries no value.
- `program-band-*`: one byte is the number in the name of the frequency mode. Another mode also changes the limits of the scan and other frequencies.
- D578UV and D578UVII give the same file. The version of the CPS isn't recognisable; `V1053` and `V111` are the same in all samples.

## 8. Is a result there only because it was put in?

The analysis has tables with names, phrases and a few things from pictures and the plan; each names its source, and none has a place or a size. To test that the rest comes from the samples, `anytone-rdt-d578uv-controls.py` runs the analysis on changed samples (results in `anytone-rdt-d578uv-controls.txt`):

- **files:** three bytes were put in near the beginning of every file, the bytes of two settings changed places, and the codes of a third were raised by 7. The layout showed just this: the size field became the size less 17, the three settings behind the new bytes moved by 3, the two changed places, the codes began at 7. The other 407 settings came out as before.
- **records:** the names of two settings were exchanged in all records: their places were exchanged. The values of one setting were shuffled among its samples: it was not found. All 62 samples with one setting were taken away: it was not found. The same samples are the evidence for many settings of other tabs, so 56 others weren't found either. None was put at a wrong place.
- **fewer:** 1148 samples were taken away (half of the sweeps, pairs, records and edits). This shows the weak side: 46 settings weren't found; one, "Auto Shutdown Type", was put on the byte of another setting; and one table of codes lost its "Off" (the pause of the 5Tone PTT ID), because no sample with it was left. Since then the analysis looks for two settings on one place and marks both as likely; the second error is marked too, because a choice without a sample is never called sure. In the layout from all samples no two settings share a place, and every choice of every list was seen or is marked as taken over.
  The samples that were taken away were then read with the layout found without them. One setting was wrong (the one that is marked), and one column of the APRS export in 4 files, which looked constant in the samples that were left and was called likely. Two more show the words of the export instead of those of the window (Slot, FM Scan). The rest was the same or given as unknown.
- A first try took away every third sample without regard to groups. The analysis then went wrong already in the parts of the file: some texts, such as the Self ID, were only set in two or three samples, and without them nothing shows that a text stands there. So the result depends on single samples in such places. They are read rightly in all files, but there is no second witness.


## 9. What was compared at the end

`anytone-rdt-d578uv-selftest.py` reads records and exports in its own way and compares every value of every open file of every build. See `anytone-rdt-d578uv-selftest.txt`. One value differs: a key typed as `432` is `0432` in the file.

## Unknown, or only likely

- Whether texts that were never seen at full length have a closing 0 then: names and codes of 5Tone and 2Tone encode, names of 2Tone decode, state texts of the hot keys, Remotely Kill and Stun; for messages of 100 letters and group names of 16 letters the 0 was seen. The reader tries both ways if a text is longer than any seen, takes the way with which the whole file fits, and refuses the file if both do.
- Third quick call, all but three 5Tone standards of the encode list, "All Call" in the digital contact list, hot key menu 13 ("Radio Set"), four codes of Busy Lock: no sample; taken over.
- 2Tone decode: only lines of `cell-2tone-decode-*`, with one or two values for each field.
- What the CPS shows for references to lines that don't exist, where the layout says so.
- Language: one choice only.

## Where the check on other samples may fail

In the order of how likely it seems:

1. **References in codeplugs with gaps** for the lists in section 4 that are only likely: scan list, receive group, roaming zone, offsets, priority and startup zones, emergency ID. If the CPS counts there instead of using the line, all of them are wrong at once.
2. **References to lines that were deleted afterwards** (`edited-*`). The reader says unknown for most of them; the check may count this as wrong.
3. **VFO scan frequencies with 8 figures**: given as unknown.
4. **AES Digital Encryption** of channels, if the keys don't have their own line number as Encryption Id: unknown.
5. **Greyed out fields**, which random samples use in combinations that no open sample has. Known for the open ones: the file keeps the old code, and the window shows it. The plan says that a long key comes back as "Off" if its short key is Alarm or Monitor; the pictures of `sweep-tabs-021` and `-041` show the old choice in grey, and the reader follows the file.
6. **Many hot keys at the same time.** Every open sample has at most one hot key record. Columns that depend on line 1 are unknown for the other lines then; the six fields of the coverage table don't depend on it.
7. **Texts at full length** in the places named above, and the taken over codes.
8. **Altitude in Meter**: one sample.
