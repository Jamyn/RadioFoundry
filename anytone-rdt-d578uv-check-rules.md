<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 The RadioFoundry Authors -->

# AnyTone AT-D578UV `.rdt`: the rules of the check

These are the rules by which `anytone-rdt-d578uv-expect.py` makes the table of expected values and `anytone-rdt-d578uv-check.py` compares it with what the decoder says. They are meant to be enough to write the same check again. "Plan" is `anytone-rdt-d578uv-plan.md`, "departure 13" is section 13 of `anytone-rdt-d578uv-deviations.md`, "notes" is `anytone-rdt-d578uv-bundle-notes.md`. The "first set" are the samples `random-01` to `random-24` and `edited-01` to `edited-12` that departure 17 opened. A name with a number at its end, such as `wanted-08-b-35`, is a picture of a window that was opened again, unless something else is said. "Before OK" is a picture that was taken before the window was confirmed; it is only named as support.

## The order of the work

1. `expect.py untouched MAIN UNTOUCHED.json`: once, from the open samples of the main build.
2. `expect.py table FOLDER OUT --untouched UNTOUCHED.json --count N`: for the samples to be checked, from their exports, records and pictures. No `.rdt` file, layout or decoder is needed or opened (departure 14). Every build has its own `FOLDER` and `OUT`. N is the number of samples without the baselines `baseline-new` and `baseline-filled`, which may lie in the same folders: 36 for the main build, 12 for each of the other two.
3. Exit code 0: `expected.jsonl` is written. Exit code 1: something has to be read. Two people fill in a copy of `OUT/to-read.tsv` each, without seeing the other's. Step 2 again with `--reading A.tsv --reading B.tsv`; where they differ (`readings-differ.tsv`), or both differ from the script (`script-and-reading-differ.tsv`), a third one reads, `--third C.tsv`. Only when nothing is left does the script write `expected.jsonl`. A first reading can bring new places: when the number of a 5Tone record is known, for example. Exit code 2: it can't be made with these files; the message says why.
4. Look at `OUT/troubles.tsv`, `picture-and-rule-differ.tsv`, `pictures-set-aside.tsv` and `readings-not-used.tsv`. They stop nothing. They are named together with the result, without values; each picture that was set aside with its sample and field (departure 18).
5. The SHA-256 of `expected.jsonl` is committed (departure 14, number 4).
6. `check.py expected.jsonl SAMPLES LAYOUT DECODE REPORT DIFFERENCES`: once for each build. Before the first file is decoded it looks whether it can finish at all, see "What passes".

All paths may be relative. Both scripts work with three processes; `--jobs N` changes that and nothing in the result.

## What passes

- The check passes if there is no wrong value in any sample, and if there is no file that the table doesn't name (plan, "Pass rule": "The check passes if every one of the held-back samples was read and there isn't a single wrong value"). Exit code 0: passed. 1: not passed. 2: the check could not be made; then no file was compared and there is no report, so it can be started again when the cause is gone.
- Exit code 2 is given before anything is decoded if: an `.rdt` file that the table names is missing or has another SHA-256 than the record; there is an `.rdt` file that the table doesn't name (the two baselines and files with other endings don't matter); the table is damaged, or was made with `--open`; the layout or the decoder isn't there; the report can't be written. The script also makes, from the table alone, the output that a decoder without a mistake would have for each sample, and compares it. If that isn't without a wrong value, the table or the script has a mistake, and nothing is decoded either.
- Two texts are equal if every letter is, spaces and small and capital letters too. A number is compared as the text that the CPS shows. No tolerance (plan: "as exact text or exact number. No tolerance, no trimming and no letter case ignored").
- A tick is `true` or `false`, never a text.
- Something that is missing in the output (list, field, column, record, member) is a wrong value, and so is something that is there and not expected (plan: "that there are **no more** records or members than expected").
- A field for which fewer than two different values were compared, in all samples together, counts as not checked (plan, last sentence of the pass rule). It doesn't change passed or not passed; the report lists it.
- The decoder is run on each file by itself, in a new empty folder, with the file under the name `file.rdt`. These are wrong values, and the sample then has no others: the decoder refuses the file; it ends with a code other than 0; it hasn't ended after 300 seconds; it wrote nothing; what it wrote isn't a JSON object of the described form, or has a key twice.

## Where the expected value comes from

"**The value that counts is the one that came back**, not the one that was typed" (plan, "How a sample is made and accepted", 5). Cells and fields have their own source each (departure 16):

1. **A cell of an export** (`export` in the output) is compared with the same cell of the CSV file, and with nothing else.
2. **A field of a window** (`fields` in the output) is compared with the picture of the window that was opened again after the file was saved and opened (plan, "Known exceptions": "The window that is read again is the judge").
3. Where a sample has no such picture of a field that an export has: what the window shows for this cell, by the tables below. Most fields show the cell in other words ("Export and window"). Those that show something else have a rule of their own, taken from the pictures of the open samples; the table there names the pictures. Where no picture shows a case, the table says from where the rule is taken over, or the field isn't compared (N14).
4. Where a sample has no such picture of a field without an export, and didn't touch the field: what this window shows in the baseline of the sample.
5. The three keys that can't be read again: the text that was typed.

**The picture counts more than the rule.** Both are compared for every picture when the table is made. The number is in `compared-with-pictures.tsv`, for each field. If they differ, the picture is the expected value (but see "Pictures that are set aside for a field"), and the picture, the field and both values are in `picture-and-rule-differ.tsv`. The number of differences is printed when the table is made. Such a difference says that a rule is wrong, and so perhaps in a sample without that picture too; it is named together with the result of the check, without the values. A box that the script can't read goes to people, also if an export has the field.

What the text about the decoder's output, the layout or the decoder says is no source for any expected value.

### The open samples and the rules

`check-test.py` makes this comparison with all open samples of the three builds that have pictures, and with the first set by the procedure for held-back samples, and fails if there is one difference or one box that nobody has read. The files that another build has opened and exported are compared with the pictures of the main build as well. Its output has the number of pictures compared, for each field with a rule of its own and for all others together. Left out of it are only the fields that change because another field of the same window was set (the value before is no expectation then; the picture is taken as it is):

| field | changes with |
|---|---|
| 5Tone Setting: BOT Time Of Tone[ms] | BOT Standard |
| 5Tone Setting: EOT Time Of Tone[ms] | EOT Standard |
| 5Tone Setting: Time Of Decode Tone[ms] | Decode Standard |
| 5Tone Setting: Information Decoding Response | Information Function Option |
| Alarm Setting: Analog Emergency ID | Analog ENI Type Select |
| DTMF Setting: PTT ID Pause Time[s] | Auto Reset Time[s] |

### Pictures that are set aside for a field

Departure 18 says in which order the script that made the samples worked. It opens the window, chooses the tab or the record, and compares every field that the sample set with how it looked before OK. The second of its two looks from then, one Tab apart, is the picture before OK, `<sample>-entered-<n>`. If a field looks like neither, it presses Tab and compares again, and Tab again if there are still some. Then it takes the picture. Only after that does it click into boxes to copy their texts. So no click comes before the picture, and no rule here rests on one.

A picture is set aside for a field if all of this is true, and only then:

1. The record of the window names the field under `same`.
2. The field has no entry in `texts` of this window.
3. The step that set it doesn't name it under `changed`.
4. The picture before OK shows another value than the picture of the window opened again. It is the picture of the last step that set this field for this window, tab, line and record.

Then the value of the picture before OK is expected: it is what the opened window showed when its fields were compared. Why such a field changes isn't known.

How the parts are found:

- The step is the last one in the record with this window, tab and line, and for the 5Tone window with the same one of the 16 records, that names the field under `entered`. A later step in the same window that didn't set the field doesn't count.
- The numbers of the pictures before OK run through the steps of the record that confirm a window or look at it. If there are more or fewer pictures than such steps, none of them is used in this sample, and that is in `troubles.tsv`. If the one picture isn't there, the picture of the window opened again counts.
- A field that can't be read in the picture before OK goes to people, like any other.

Each case is in `pictures-set-aside.tsv`, with the sample, both pictures, the field and both values. The number is printed when the table is made. The samples and fields are named with the result of the check.

| picture | field | the picture | before OK | the export, for comparison |
|---|---|---|---|---|
| `wanted-08-alias-37` | Channel: Talk Around(Simplex) | not ticked | `wanted-08-alias-entered-43`: ticked | `On` |
| `random-13-30` | the same | not ticked | `random-13-entered-30`: ticked | `On` |

There is no other one in the open samples and in the first set of any build. The export isn't a part of the sign.

**In every other case the picture counts**, also if it contradicts the export or a rule. This holds for line 3 of Digital Contact List 1 in `edited-02`, in all three builds: the export has `All Call` and an ID; `edited-02-0` shows `Group Call`, an empty TG/DMR ID and the Call Alert `None`, and that is expected. The record names Call Type under `other`, so nothing shows that the opened window ever looked different.

### Tables

The tables of the windows Hot Key and 2Tone and the list of friends have pictures of their own. A sample can have many of them, and the numbers in their names run through all windows. So **the content says which table a picture shows**: the size of the picture and the lines between its columns. The number in the name, the order and the record are not used for that; if the record says something else, that is a trouble on the list. The number of a line is read in its first column. If one number can't be read, the lines above and below it say it, for they follow each other. If two pictures show the same line, both have to show the same; otherwise people look at both, and if they do differ the value isn't compared (N16).

### When something can't be read, or is missing

A place that can't be read never stops the rest. It goes to people, by itself: one box, one tick, one cell. If the file of a picture is damaged, or shows another window or table than the record says, all of its places go to people, who can answer `(not shown)`. If the record names a picture that isn't there, the window counts as not opened again. If an export is missing or damaged (no text at all, a broken end, lines without a number or with the same one), its list isn't compared, and neither is what a box shows of it (N15). A field that a step set, and that no picture shows afterwards, isn't compared if no export has it (N19). Each missing, damaged or strange file is in `troubles.tsv`; the values that aren't compared are in the report of the check.

### Fields named in a record under `other`, `changed` or `passed_over`

They have no rule of their own, because what was entered is never used as the expected value:

- `other` (looks different than before OK) and `changed` (a later entry changed it): the picture of the window opened again, and the export for the cell, as for every field (notes: "take the value from the export or from the picture of the window that was opened again").
- `passed_over` (couldn't be used): the same. The window shows what the field kept, often in grey. A grey text counts like a black one (departure 13).
- In the records of two runs these lists can name fields that the sample didn't set (departure 6). That changes nothing here, for the same reason.
- `texts` of a record is not the judge of any field. **Where the picture of the window opened again shows another text than `texts`, the picture counts**, in every field. The reason: `texts` was read by clicking into the box and copying what was selected; if a box doesn't take the focus, that is the text of another box. In the pictures of `wanted-16-one`, `wanted-16-every-second` and `needed-5tone-37`, for example, the box Information Function Name is empty, and the text in the record is that of Information ID. This doesn't depend on what the decoder gives.
- `texts` is used for one thing only, for what no picture shows: spaces at the ends of a text whose letters agree (see "Spaces"), whether a line of a box with several lines ends at a space, and a box that looks empty while `texts` has nothing but spaces (they count) or the sign `_`, which the edge of a box can hide (it counts if the export has the same text; otherwise people read it).

### Choices given as numbers

A record gives a choice as `[i, n]`, number i of a list with n entries. This number is never turned into an expected value: the list can have offered other entries than in another sample, and it can have changed since. What the window or the export shows at the end is the value. The number is used only to find which of the 16 information records of the 5Tone window was opened.

### Fields that the sample didn't touch

`expect.py untouched` reads every window of the open samples of the main build. For a field that a sample didn't name under `entered`, `changed` or `passed_over`, in a window whose file is otherwise like its baseline, the picture shows the value of the baseline. All samples of a baseline have to agree. Where they don't, the value of the samples whose file is the baseline's counts, then the one that the survey gives for a new codeplug, then one that nine of ten show. For a sample to be checked, this value is expected for a field without an export if its window wasn't opened again, with these limits:

- The field shows a line of another list (table "Fields that show a line of a list"), and the export of that list isn't the baseline's: not compared (N2). The same for Startup Channel if the zones or the channels have changed, and for Analog Emergency ID if the 5Tone codes have.
- The frequency mode, the options of the CPS or its extended functions were changed: not compared (N7).
- No picture shows it untouched and only the survey names a value (AM/FM Function, Auto Shutdown, Record Function): not compared (N12). The survey isn't an export, a record or a picture.
- A field of a channel, scan list or AM Air line that only the window has: the baseline's value counts only if the line in the export is the same as in the baseline, in all its cells. Otherwise not compared (N1).
- Change of the frequency mode on the filled baseline: the CPS clears the codeplug. The exports show it for their lists. Encryption Code, AES, ARC4 and 2Tone decode have no export: not compared (N7).

### The keys

"For Encryption Key of AES and of Encryption Code and Encryption ID of ARC4 the text counts that was typed" (plan, "The export hides or says something else"). It is the last text under `entered` for that line. Encryption Key of Encryption Code is filled with zeros in front to 4 digits (departure 10), Encryption ID of ARC4 to 10 (plan: "a short key is filled up with zeros"). If the window of the line was confirmed later without typing a key, nothing shows what became of it: not compared (N10). The decoder may then say "unknown" for AES, see below.

## Comparing records, places and members

- Records of a list with an export: the line numbers of the output have to be those of column 0 of the export, all of them, no others, in ascending order, none twice. Compared are the number of records and each place. `GPSRoaming` and `APRS` have no line number in the export; there the lines count from 1.
- Every line of the output has as many cells as the export.
- Members of Zone, ScanList, ReceiveGroupCallList and RoamingZone: the export gives names, for the first three with frequencies or IDs. The output gives line numbers. The number of members has to be equal, and each member, in its order, has to be a line that has this name and these frequencies or this ID. If several lines have them, any of these is right; the place is listed (N3). A member with an empty name in the export names a record that isn't there any more: the output has to give a line that isn't in the list; which one can't be compared (N11). A name can have the sign `|` in it, which also stands between two names. If the cell can be cut in more than one way, the number of members comes from the frequencies or IDs, and the members aren't compared (N3).
- `5Tone information` always has 16 lines. `2Tone decode`: every line in which the picture shows something.
- `Encryption Code`, `AES Encryption Code`, `ARC4 Encryption Code`: the lines whose windows were confirmed, or that the filled baseline has.
- Friend List: the picture shows the friends by name and not in their order (notes, number 18). Compared are the number of friends and their IDs, each as often as it is there. The place isn't compared (N9).
- `not_exported` in the output (line 101 of FM and AM Air) isn't compared; the CPS neither shows nor exports it. `notes` of the decoder are counted in the report.

## Choices in the output

`text` is compared. If the output also gives `choice` and the text is in the list of the survey, the number has to be its place in that list. `line` is compared if the field shows a line of a list. Then every line with that name is right (N3 if there are several); for `Off`, `None`, `Current Channel`, `VFO` and an empty box there must be no line. Another field must not have a `line`.

## Frequency mode

Its number is compared with the one in the name that the survey gives for the choice of the record's last step `band`, and its name with that name. The range is compared with the title of the main window. One name isn't compared, because the survey breaks the line in the middle of it: that of number 13 (N11).

## "Unknown"

Departure 15: only for a field, or a condition of a field, that `unknown_when` of the layout names, and only if the exports, the records or the pictures show that the condition is met. It is listed and counts as not solved. If nothing shows it, it is a wrong value. A condition that isn't in this table is never accepted.

| condition in the layout | what has to show it |
|---|---|
| "if it has `All Call` and a line in front of it is missing ..." (Digital Contact List 1: Call Type), "if it has any number and ... Call Type ... is 32 (All Call) and a line in front of it is missing ..." (TG/DMR ID) | the export of the contacts: this line has `All Call` in column 8, and at least one number smaller than that of this line isn't in column 0. In the first set `edited-02`, line 3, where line 2 is missing. There the picture shows the values; the "unknown" is accepted, since the condition is met, and counts as not solved |
| "... is 1 (GPS/Ranging: Distance Unit: `Inch System`) and the number ... gives different whole numbers times 3.2808398 and times 3.28084, both rounded ..." (GPS Roaming: Radius) | the expected Distance Unit is `Inch System`, by the picture of its tab, or by the baseline if nothing touched it; and the metres in column 10 of the export give two different numbers with these two factors, rounded half up. It is `random-15`, line 8, and no picture shows it |
| "... is 1 (APRS: Aprs Alt Data unit) and the number ... gives different whole numbers times 0.304799990 and times 0.304803706, both rounded, or exactly a half ..." (APRS: Aprs Alt Data) | the expected unit is `Meter`; and the record has the number in feet: it was typed while the unit was `Feet`, and the unit changed afterwards, with no number typed since. This number gives two different numbers of metres with these two factors, or times 0.3048 exactly a half. A number that was typed in metres never meets it, because nothing shows which feet the CPS has made of it. Only `pair-36-ba` and `wanted-09-feet-then-meter` typed feet and then changed the unit, and neither number meets it |
| "if the number ... times 1/100000 needs more than 4 decimals ..." (AMAir, column 1) | a picture of the line opened again: the window AM Air shows the frequency with five decimals, and the fifth isn't 0. No sample has it. Without such a picture it isn't accepted |
| "always: no place in the file was found for it" | nothing: it is named for every file |
| "if it names a line ... that doesn't exist" (also "or isn't offered", "(and the list has others)") | the field showed a record when it was set (picture before OK), or in the baseline, and the export of that list has no record of that name now. For Digital Emergency Channel also: the line on which that channel stood isn't there or is an A-Analog channel now. For Analog Emergency ID: no line with that number in the export of the 5Tone codes. For a cell of an export: the name that was imported or chosen isn't in the other list any more, and the cell doesn't have it any more. For a friend: his ID isn't in the exported contacts. For ARC4 Encryption Code and AES Digital Encryption: no line of the table has the number that the window shows |
| the same for Channel: DTMF ID, 2Tone ID and 5Tone ID | the exported list has lines, but not the one with the number in the cell |
| the same for Hot Key: Content | the cell has a number other than 0, and the exported list of the messages or of the state information has no such line |
| "if it names a line that doesn't exist in list Channel and the line has no members" (Zone: B Channel) | the exported name of the channel isn't in the exported channels any more, and the cell with the members of this zone is empty |
| "if it has `A` and X is B ...: no picture shows it" | the cells of the exported line: the field has A, and every other part of the condition is there too. If one part can't be found in the cells, the condition isn't met. This is for Channel: Squelch Mode and DMR MODE, for Call Alert in both lists of contacts, and for Hot Key: Digi Call Type. Whether it is true that no picture shows it isn't asked here. See "By the code or the text that the condition names" below |
| "in line 1, if the file has no record of it" (AM Air: Name) | the record: line 1 of the list was deleted and not written again afterwards, and the export lists a line 1 all the same (`edit-am-delete-1`, `edit-am-delete-1-2`) |
| "if there is no zone" | the export has no zone |
| "in line k, if there is no line k in list Channel" (Hot Key, column 6) | the exported channels have no line k |
| "... or its number of letters doesn't fit" (AES, Encryption Key) | the record: the window was confirmed and no key typed (N10) |
| "... has the code 0 and the text n9 isn't empty" (5Tone, Information Function Name) | a function name was typed into this record, and the picture shows the option Squelch Off |

**By the code or the text that the condition names.** A condition is met if the export, the record or a picture shows the code or the text that it names; never by the decoder alone. If none of them shows it, the "unknown" is a wrong value. An example is DMR MODE: a condition may name "`DMO/simplex`" for the code 0, and the export has the code in column 45. With Simplex `Off` the window has another word for the same code, `Repeater`; that doesn't change it. A value that is accepted stays listed with its sample and counts as not solved, not as right.

The check as it was frozen the first time refused this, for a condition of Talk Around(Simplex) that the layout had then: in its first run over the first set it called 3 such values in main and 1 in each of the other two builds wrong (`random-02` line 2, `random-03` line 3, `random-22` line 2; `random-03` line 3). The reason was a mistake in the check. It compared the word that the window shows for the line with the name that the condition has behind the code. It was changed because of what the export shows and what section 15 says, and was asked and confirmed before the second freeze. All other conditions in this table were looked at in the same way: in each of them the export has the very text that the condition names (Channel Type, Squelch Mode, Optional Signal, CTCSS/DCS Decode, Simplex, Call Type, Call Alert, Call Object, Digi Call Type), so nothing else changed.

Conditions about something that only the file has are never accepted, because no export, record or picture can show them: "if the code ... isn't one of those given", "has none of the codes", "if there is a control character", "is too large for 3 figures", "has more than 7 figures", "if one of the bytes behind it isn't 0". If the decoder says "unknown" for one of them, it is a wrong value. This holds too where the export has a text that no sample had before: "if the code isn't one of those given" names no code, and the export has the text and not the code. Otherwise every value that the layout doesn't know would be excused by not knowing it.

## Reasons for "not compared"

This list is closed (departure 15). Each case is counted in the report, and named if there are at most 60 samples. For N3, N11 and N9 something is compared all the same: what is missing is the line, the place or the spelling.

| reason | text |
|---|---|
| N1 | no export has the field, and the window of this line was not opened again |
| N2 | no export has the field, its tab or window was not opened again, and the sample changed the list that it shows a line of |
| N3 | several records of the list have the name that is shown, so the line is only compared with all of them |
| N4 | AM Air behind a missing line: the export is not the judge of the name, and the window was not opened again |
| N5 | the record of the 5Tone window was used but not shown again |
| N6 | friends were chosen or their contacts changed, but no picture shows the whole list of friends afterwards |
| N7 | the Frequency Mode or an option of the CPS was changed and the window was not opened again |
| N8 | open samples only: the picture is one that the script does not read for certain and nobody has read |
| N9 | the place of a friend in the list: the window sorts by name |
| N10 | the window with the key box was confirmed again and no key typed: nothing shows what became of the key |
| N11 | the text is compared, but nothing the CPS gave back tells the line, or the exact spelling of this name |
| N12 | untouched, and no picture or export of an open sample shows it untouched; only the survey names it |
| N13 | the export has a text here that no rule turns into the words of the window, and the window was not opened again |
| N14 | the export has a cell for which no picture of an open sample shows what the window makes of it, and the window was not opened again |
| N15 | the CPS exported no such list, or its file cannot be read |
| N16 | two pictures of the same place show different things, also to those who read them |
| N17 | the table was changed, and the record has no picture of it afterwards |
| N18 | metres shown as feet: 0.3048 m to a foot and the figure 3.28084 give different numbers, and no picture shows this one |
| N19 | the sample set the field, or one that changes it, and no picture shows the window afterwards |
| N20 | a digital contact with All Call behind a missing line: the one picture of such a line contradicts the export, and this line was not opened again |

N8 can't occur in a held-back sample: there the table isn't finished as long as something is unread. N15 to N17, N19 and N20 don't occur in any sample so far.

## Fields that have a rule of their own

"Pictures" is the number of pictures of windows opened again that show the case, in the open samples of the three builds that have them; behind a `+` those of the first set, all three builds together. In all of them the window shows what the rule says.

### Channel

| field | the cell of the export | the window shows | pictures | no picture shows; taken over from |
|---|---|---|---|---|
| DTMF ID, 2Tone ID, 5Tone ID (columns 16, 17, 18) | the number of a line that the list DTMFEncode, 2ToneEncode or 5ToneEncode has | this number | 820 + 124 for DTMF ID, 820 + 142 for each of the others, as `single-channel-2Tone_ID-a-0` | |
| | any number, and the list is empty | an empty box | 199 for each, + 18 for DTMF ID, as `single-channel-APRS_RX-a-0`, `needed-channel-08-0` | |
| | a number that the list doesn't have, though it has others | the first line of the list | none | the same case of R5toneBot and 2TONE Decode; before OK also in `wanted-08-c-entered-38` |
| R5toneBot, R5ToneEot (columns 47, 48) | n, and 5ToneEncode has the line n + 1: this column counts from 0 | n + 1 | 799 and 801, + 142 for each, as `single-channel-2TONE_Decode-a-0` | |
| | 100 | `customize` | 7 and 6, as `single-channel-R5toneBot-b-0`, `single-channel-R5ToneEot-b-0`, `wanted-08-b-36` | |
| | any, and 5ToneEncode is empty | `customize` | 199, as `single-channel-APRS_RX-a-0` | |
| | a line that isn't there, in front of the first one | the first line of the list | 14 and 13, as `wanted-08-alias-35`, `wanted-08-amateur-36`, `wanted-08-e-35` | |
| | a line that isn't there, behind the first one | the first line of the list | none | a line in front of the first one, the row above |
| 2TONE Decode (column 34) | the number of a line that the table 2Tone decode has | this number | 14, as `single-channel-2TONE_Decode-a-0` and `-b-0` | |
| | 0, or a line that isn't there, and the table has others | its first line | 806 + 108 with 0, as `wanted-08-b-35`, `wanted-08-e-35` | any other number: from 0 |
| | any, and the table is empty | an empty box | 199 + 34, as `needed-channel-08-0`, `edited-01-9` | |
| Decode Tone, Encode Tone (columns 7, 8) | `Off` | no box. The text is `Off` | 774 and 779, as `single-channel-2Tone_ID-b-0` | |
| Squelch Mode (column 14) | a mode with `Optional Signal` in its name; column 15 (Optional Signal) is `Off` | `Carrier` | 2 + 6. D-Digital: `wanted-08-c-35`, `random-06-30` with `CTC/DCS\|Optional Signal`, `wanted-08-commercial-8-35`, `random-20-30` with `CTC/DCS&Optional Signal`. A-Analog: `edited-07-12` with `CTC/DCS&Optional Signal`. A+D TX A: `edited-04-12` with `Optional Signal` | D+A TX D: from the other three. The survey fits: the last three modes are offered only with an Optional Signal |
| | not `Carrier`, column 15 isn't `Off` or the mode is `CTCSS/DCS`; column 7 (CTCSS/DCS Decode) is `Off` | not compared, N14 | none | |
| | any other | the cell | 1,017 + 136, as `wanted-08-a-35`, `wanted-08-amateur-35`, `wanted-08-b-35`, `wanted-08-b-37`, `single-channel-Squelch_Mode-a-0` | a mode with a channel type that no picture has it with: from the same mode in another channel type. `CTCSS/DCS` with Optional Signal `Off` is shown with all four types, D-Digital in `random-11-32` |
| DMR MODE (columns 45, 36) | 0 with column 36 (Simplex) `Off`; or 1 with `Off` | `Repeater` | 115 + 19 and 113 + 20, as `single-channel-APRS_RX-a-0` and `-b-0` | |
| | 0 with `On` | `DMO/simplex` | 729 + 29, as `single-channel-2Tone_ID-a-0` | |
| | 2 with `On` | `DCDM/Double Slot` | 28 + 36, as `single-channel-DMR_MODE-a-0` | |
| | 3 with `On` | `DCDM TS split` | 34 + 38, as `single-channel-DMR_MODE-b-0` | |
| | 1 with `On`, 2 or 3 with `Off` | not compared, N14 | none; no open sample has it | |
| Talk Around(Simplex) (column 31) | `Off` | not ticked | 1,000 + 93 | |
| | `On` | ticked, with every channel type and every DMR MODE | D-Digital: 16 + 5, as `pair-12-a-0`, `single-channel-Talk_Around_Simplex-a-0`, `random-09-30`. A-Analog: `wanted-08-d-36`, `wanted-08-amateur-36`, + 19, as `edited-10-9` and `random-01-31` (0 with Simplex `On`), `random-02-31` (0 with `Off`), `random-23-30` (1), `edited-06-1` (2), `random-04-31` (3). A+D TX A: + 13, as `edited-04-12` and `random-09-32` (0 with `On`), `random-03-32` (0 with `Off`), `edited-05-12` (2), `random-14-32` (3). D+A TX D: + 11, as `random-16-30` (0 with `On`), `random-04-30` (1), `random-08-30` (2), `random-15-32` (3) | A+D TX A with 1; D+A TX D with 0 and Simplex `Off`; D-Digital with 2: from all the others. Two pictures show it not ticked, `wanted-08-alias-37` and `random-13-30`: they are set aside for this field, see "Pictures that are set aside for a field" |
| Band Width (column 6) | as the cell | as the cell | 1,019 + 142 | `25K` is only shown with A-Analog (194 + 48 pictures). With the other three types: from A-Analog |

No picture shows Channel VFO A or B, lines 4001 and 4002. For all fields of the window they are taken over from the other channels.

| field | rule | why |
|---|---|---|
| AES Digital Encryption, ARC4 Encryption Code | the picture; without one, the baseline's or N1. The window shows the number on the chosen line, the export the number of the line. The line has to be one with that number. `Off` can also be a line of ARC4 whose number is `Off` | notes, number 5: "**Window and export differ**" |

### Contacts, zones, GPS Roaming

| field | the cell of the export | the window shows | pictures | no picture shows; taken over from |
|---|---|---|---|---|
| Contact/Talk Groups: Call Alert (column 4) | any, Call Type `Private Call` | the cell | 29 + 55, as `wanted-08-alias-67`, `wanted-08-alias-68` | |
| | `None` | `None` | 55 + 30 with `Group Call`, 8 + 27 with `All Call`, as `single-contact-Name-a-0`, `wanted-08-a-66` | |
| | `Online Alert`, `Group Call` | `None` | 25 + 15, as `single-contact-Call_Alert-a-0`, `wanted-08-b-68` | |
| | another choice with `Group Call`; not `None` with `All Call` | not compared, N14 | none | |
| Digital Contact List 1: Call Alert (column 9) | the first three of these cases | the same | 108 + 39; 47 + 40 and 1 + 15; 7 + 17, as `wanted-17-window-1`, `wanted-08-amateur-72` | |
| | `Online Alert`, `All Call` | `None` | + 9, as `random-05-69`, `random-07-70`, `random-16-70`, `random-17-71`, `random-23-70`; `edited-02-0` shows `None` too, but with another Call Type, see the next but one row | |
| | another choice with `Group Call`; `Ring` or `Online Reminder` with `All Call` | not compared, N14 | none | |
| Digital Contact List 1: Call Type, TG/DMR ID (columns 8, 1) | `All Call`, and the export has no line with one of the smaller numbers | with a picture what it shows; without one not compared, N20 | + 3, `edited-02-0` in each build: `Group Call` and an empty box, though the export has `All Call` and an ID | One sample is no rule: it isn't clear whether the CPS shows every such contact so, or whether something else in this sample is the cause. With no line missing in front, 1 + 24 pictures show `All Call` and the ID |
| Zone: B Channel (columns 8, 2, 3) | a name | the name | 119 + 118, as `single-zone-B_Channel-a-0` | |
| | empty, and the zone has members | the first member | 12, as `wanted2-02-a-after-01`, `wanted2-03-b-after-00`, `wanted2-04-b-after-10` | |
| GPS Roaming: Zone (column 1) | n, and the zone n + 1 is there: this column counts from 0 | the name of zone n + 1 | 415, as `single-gpsdeg-East_or_West-a-0` | |
| | n, and there is no zone n + 1 | an empty box | 37, as `wanted-08-a-60`, `wanted-08-alias-59`, `wanted-08-alias-60` | |
| GPS Roaming: Radius (column 10) | metres | with Distance Unit `Inch System` feet: metres divided by 0.3048, rounded half up; otherwise the cell. If the unit isn't known: not compared (N2). If metres times 3.28084 gives another number: not compared (N18) | notes, number 9: "1000 meters became 3281 feet"; 79 pictures in feet, open samples and first set. They say: rounded, not cut off, and between 3.2808394 (`random-17-56`) and 3.2808418 (`random-10-56`) feet to a metre. The foot of the standards (1 foot is 0.3048 m) and the usual figure 3.28084 both fit, shorter figures don't | the two give different numbers for 46 of the numbers up to 30000, such as 12500; no picture shows one of them. The condition for "unknown" in the layout has 3.2808398 instead of the foot of the standards, and so 88 numbers; it is looked at with its own two factors, see "Unknown" |

### Hot Key

The keys are shown in one table; every cell in a picture of it is compared, for all lines.

| field | the cell of the export | the window shows | pictures | no picture shows; taken over from |
|---|---|---|---|---|
| Digi Call Type (column 8) | `Group Call`, `Person Call` or `All Call`, and column 4 (Call Object) is `Off` | `Off` | `wanted-03-contact-a-keys-0`, lines 2 and 5: `Group Call` | `Person Call` and `All Call`: from `Group Call` |
| | `Call Tip`, `Hot Text`, `State Information` | the cell, whatever the Call Object is | 56 + 96, of them without a Call Object `wanted-08-c-keys-0`, line 11, and `wanted-08-b-keys-0` | |
| | any other | the cell | 28 + 17 with a call, as `wanted-04-a-keys-0`; `Off` in more than 2,200 cells | |
| Content (column 9) | 0 | `Off` | more than 2,300 cells, as `wanted-04-a-keys-0` | |
| | n, Digi Call Type `Hot Text` | the text of line n of Prefabricated SMS | 9, as `wanted-04-d-keys-0`, `cell-hotkey-content-2-40-1-table` | |
| | n, Digi Call Type `State Information` | the text of line n of the state information | 9, as `wanted-04-d-keys-0`, `cell-hotkey-content-4-40-1-table` | |
| | n, and there is no such line | not compared, N14 | none | |
| Call Object (columns 4 to 6) | a name | the name | the same pictures; notes, number 4: "The name counts" | |

### Fields and cells of other windows and lists

| field | rule | why |
|---|---|---|
| Channel, column 28; ScanList, column 5; APRS, column 63 | the export; the layout may say "unknown" | layout, "always" |
| AM Air: Name | the picture. If the window wasn't opened: the export up to the first byte 0, if no line in front is missing and no line of the list was edited; otherwise not compared (N4) | plan: "names are exported with a byte that isn't text. The window is the judge"; notes: "names behind a missing line: they come back shifted or empty" |
| AMAir, column 3 | the export, but not behind a missing line and not after an edit (N4) | the same sentences |
| 5Tone Setting: Information ID NO. | not compared; it tells which of the 16 records the fields below it show | plan: "It isn't a setting itself" |
| 5Tone Setting: Information Function Name | the picture, also where the box is empty with the option Msg Group and `texts` has something | see `texts` above |
| 5Tone information | the picture for each record that was shown; `untouched` for a record that no step used; a record that was used and not shown again isn't compared (N5) | plan, "The window that is read again is the judge" |
| 2Tone decode | a line is what the picture shows, also an empty cell for a missing second tone. If two pictures show the same line, both have to be equal | the same |
| Power-on: Power-on Display | 14 boxes with one letter each. An empty box in front of a filled one is a space, empty ones behind the last letter are nothing | |
| Long keys in grey | the text that the window shows | departure 13 |


## Export and window

Column numbers count from 0. The first column of a list is the line number.

**Channel**, fields `Channel: ...`

| field | column | how the window says it |
|---|---|---|
| Channel Name | 1 | the same text |
| Receive Frequency | 2 | the same text |
| Transmit Frequency | 3 | the same text |
| Channel Type | 4 | the same text |
| Transmit Power | 5 | the same text |
| Band Width | 6 | the same text |
| Decode Tone | 7 | the same text |
| Encode Tone | 8 | the same text |
| Radio ID | 12 | the same text |
| Busy Lock/TX Permit | 13 | the same text |
| Squelch Mode | 14 | see "Fields that have a rule of their own" |
| Optional Signal | 15 | the same text |
| DTMF ID | 16 | see "Fields that have a rule of their own" |
| 2Tone ID | 17 | see "Fields that have a rule of their own" |
| 5Tone ID | 18 | see "Fields that have a rule of their own" |
| PTT ID | 19 | the same text |
| Color Code | 20 | the same text |
| Scan List | 22 | the same text |
| Receive Group List | 23 | the same text |
| Custom CTCSS | 33 | the same text |
| 2TONE Decode | 34 | see "Fields that have a rule of their own" |
| Analog APRS PTT Mode | 38 | the same text |
| Digital APRS PTT Mode | 39 | the same text |
| APRS Report Type | 40 | the same text |
| Digital APRS Report Channel | 41 | the same text |
| Correct Frequency[Hz] | 42 | the same text |
| R5toneBot | 47 | see "Fields that have a rule of their own" |
| R5ToneEot | 48 | see "Fields that have a rule of their own" |
| PTT Prohibit | 24 | `On` or `1`: ticked; `Off` or `0`: not ticked |
| Reverse | 25 | `On` or `1`: ticked; `Off` or `0`: not ticked |
| TDMA Adaptive | 27 | `On` or `1`: ticked; `Off` or `0`: not ticked |
| Call Confirmation | 30 | `On` or `1`: ticked; `Off` or `0`: not ticked |
| Talk Around(Simplex) | 31 | see "Fields that have a rule of their own" |
| Work Alone | 32 | `On` or `1`: ticked; `Off` or `0`: not ticked |
| Ranging | 35 | `On` or `1`: ticked; `Off` or `0`: not ticked |
| APRS RX | 37 | `On` or `1`: ticked; `Off` or `0`: not ticked |
| SMS Confirmation | 43 | `On` or `1`: ticked; `Off` or `0`: not ticked |
| DataACK Disable | 46 | `On` or `1`: ticked; `Off` or `0`: not ticked |
| Auto Scan | 49 | `On` or `1`: ticked; `Off` or `0`: not ticked |
| Send Talker Alias | 50 | `On` or `1`: ticked; `Off` or `0`: not ticked |
| CTCSS/DCS Decode | 7 | `Off`; `DCS` if the cell begins with D; otherwise `CTCSS` |
| CTCSS/DCS Encode | 8 | `Off`; `DCS` if the cell begins with D; otherwise `CTCSS` |
| Slot | 21 | `Slot` in front of the number |
| Exclude Channel From Roaming | 44 | the choice with this number in the list of "Exclude Channel From Roaming", counted from 0 |
| DMR MODE | 45, 36 | see "Fields that have a rule of their own" |

**RadioIDList**, fields `Radio ID List: ...`

| field | column | how the window says it |
|---|---|---|
| Radio ID | 1 | the same text |
| Radio ID Name | 2 | the same text |

**Zone**, fields `Zone: ...`

| field | column | how the window says it |
|---|---|---|
| Zone Name | 1 | the same text |
| A Channel | 5 | the same text |
| B Channel | 8 | see "Fields that have a rule of their own" |
| Zone Hide | 11 | `On` or `1`: ticked; `Off` or `0`: not ticked |

**ScanList**, fields `Scan List: ...`

| field | column | how the window says it |
|---|---|---|
| Scan List Name | 1 | the same text |
| Priority Channel Select | 6 | the same text |
| Priority Channel 1 | 7 | the same text |
| Priority Channel 2 | 10 | the same text |
| Revert Channel | 13 | the same text |
| Look Back Time A[s] | 14 | the same text |
| Look Back Time B[s] | 15 | the same text |
| Dropout Delay Time[s] | 16 | the same text |
| Dwell Time[s] | 17 | the same text |

**AnalogAddressBook**, fields `Analog Address Book: ...`

| field | column | how the window says it |
|---|---|---|
| Number | 1 | the same text |
| Name | 2 | the same text |

**ContactTalkGroups**, fields `Contact/Talk Groups: ...`

| field | column | how the window says it |
|---|---|---|
| TG/DMR ID | 1 | the same text |
| Name | 2 | the same text |
| Call Type | 3 | the same text |
| Call Alert | 4 | see "Fields that have a rule of their own" |

**DigitalContactList**, fields `Digital Contact List 1: ...`

| field | column | how the window says it |
|---|---|---|
| TG/DMR ID | 1 | the same text |
| Repeater Number | 2 | the same text |
| Name | 3 | the same text |
| City | 4 | the same text |
| State/Prov | 5 | the same text |
| Country | 6 | the same text |
| Remarks | 7 | the same text |
| Call Type | 8 | the same text |
| Call Alert | 9 | see "Fields that have a rule of their own" |

**PrefabricatedSMS**, fields `Prefabricated SMS: ...`

| field | column | how the window says it |
|---|---|---|
| Content | 1 | the same text |

**FM**, fields `FM: ...`

| field | column | how the window says it |
|---|---|---|
| Frequency[MHz] | 1 | the number with two decimals |
| Scan | 2 | the same text |

**ReceiveGroupCallList**, fields `Receive Group Call List: ...`

| field | column | how the window says it |
|---|---|---|
| Receive Group Name | 1 | the same text |

**AutoRepeaterOffsetFrequencys**, fields `Auto Repeater Offset Frequencys: ...`

| field | column | how the window says it |
|---|---|---|
| Offset Frequency[MHz] | 1 | in MHz with five decimals (`600.00 KHz` is `0.60000`) |

**RoamingChannel**, fields `Roaming Channel: ...`

| field | column | how the window says it |
|---|---|---|
| Receive Frequency | 1 | the same text |
| Transmit Frequency | 2 | the same text |
| Color Code | 3 | the same text |
| Slot | 4 | the same text |
| Name | 5 | the same text |

**RoamingZone**, fields `Roaming Zone: ...`

| field | column | how the window says it |
|---|---|---|
| Roaming Zone Name | 1 | the same text |

**AMAir**, fields `AM Air: ...`

| field | column | how the window says it |
|---|---|---|
| Frequency[MHz] | 1 | the number with five decimals |
| Scan | 2 | the choice with this number in the list of "Scan", counted from 0 |

**HotKey_State**, fields `Hot Key: ...`

| field | column | how the window says it |
|---|---|---|
| State Information | 1 | the same text |

**HotKey_HotKey**, fields `Hot Key: ...`

| field | column | how the window says it |
|---|---|---|
| Mode | 1 | the same text |
| Menu | 2 | the same text |
| Call Type | 3 | the same text |
| Call Object | 4 | the same text |
| Digi Call Type | 8 | see "Fields that have a rule of their own" |
| Content | 9 | see "Fields that have a rule of their own" |

**GPSRoaming**, fields `GPS Roaming: ...`

| field | column | how the window says it |
|---|---|---|
| OnOff | 0 | the choice with this number in the list of "OnOff", counted from 0 |
| Zone | 1 | see "Fields that have a rule of their own" |
| Latitude Degree | 2 | the same text |
| North or South | 3 | the choice with this number in the list of "North or South", counted from 0 |
| Longtitude Degree | 4 | the same text |
| East or West | 5 | the choice with this number in the list of "East or West", counted from 0 |
| Latitude Minute | 6, 7 | minutes and hundredths, `12.00` and `34.00` are `12.34` |
| Longtitude Minute | 8, 9 | as Latitude Minute |

**GPSRoaming**, second tab, fields `GPS Roaming, tab ddd.ddddd: ...`

| field | column | how the window says it |
|---|---|---|
| Latitude Degree | 2, 6, 7 | degrees with five decimals, half up |
| Longtitude Degree | 4, 8, 9 | degrees with five decimals, half up |
| North or South | 3 | the choice with this number in the list of "North or South", counted from 0 |
| East or West | 5 | the choice with this number in the list of "East or West", counted from 0 |

**APRS**, one line, fields `APRS: ...`

| field | column | how the window says it |
|---|---|---|
| APRS Auto TX Interval[s] | 1 | the choice with this number in the list of "APRS Auto TX Interval[s]", counted from 0 |
| Support For Roaming | 2 | the choice with this number in the list of "Support For Roaming", counted from 0 |
| Fixed Location Beacon | 3 | the choice with this number in the list of "Fixed Location Beacon", counted from 0 |
| North or South | 7 | the choice with this number in the list of "North or South", counted from 0 |
| East or West Hemisphere | 11 | the choice with this number in the list of "East or West Hemisphere", counted from 0 |
| Repeater Activation Delay[ms] | 46 | the choice with this number in the list of "Repeater Activation Delay[ms]", counted from 0 |
| APRS TX Tone | 47 | the choice with this number in the list of "APRS TX Tone", counted from 0 |
| TOCALL SSID | 49 | the choice with this number in the list of "TOCALL SSID", counted from 0 |
| Your SSID | 51 | the choice with this number in the list of "Your SSID", counted from 0 |
| Send Sub Tone | 58 | the choice with this number in the list of "Send Sub Tone", counted from 0 |
| CTCSS | 59 | the choice with this number in the list of "CTCSS", counted from 0 |
| DCS | 60 | the choice with this number in the list of "DCS", counted from 0 |
| Transmit Power | 62 | the choice with this number in the list of "Transmit Power", counted from 0 |
| Manual TX Interval[s] | 0 | the same text |
| TOCALL | 48 | the same text |
| Your Call Sign | 50 | the same text |
| APRS Symbol Table | 52 | the same text |
| APRS Map Icon | 53 | the same text |
| Digipeater Path | 54 | the same text |
| Enter Your Sending Text | 55 | the same text |
| Transmit Delay[ms] | 57 | the same text |
| Prewave Time[ms] | 61 | the same text |
| Report Slot 1 | 13 | the choice with this number in the list of "Report Slot 1", counted from 0 |
| Report Slot 2 | 17 | the choice with this number in the list of "Report Slot 2", counted from 0 |
| Report Slot 3 | 21 | the choice with this number in the list of "Report Slot 3", counted from 0 |
| Report Slot 4 | 25 | the choice with this number in the list of "Report Slot 4", counted from 0 |
| Report Slot 5 | 29 | the choice with this number in the list of "Report Slot 5", counted from 0 |
| Report Slot 6 | 33 | the choice with this number in the list of "Report Slot 6", counted from 0 |
| Report Slot 7 | 37 | the choice with this number in the list of "Report Slot 7", counted from 0 |
| Report Slot 8 | 41 | the choice with this number in the list of "Report Slot 8", counted from 0 |
| APRS TG 1 | 14 | the same text |
| APRS TG 2 | 18 | the same text |
| APRS TG 3 | 22 | the same text |
| APRS TG 4 | 26 | the same text |
| APRS TG 5 | 30 | the same text |
| APRS TG 6 | 34 | the same text |
| APRS TG 7 | 38 | the same text |
| APRS TG 8 | 42 | the same text |
| Call Type 1 | 15 | the choice with this number in the list of "Call Type 1", counted from 0 |
| Call Type 2 | 19 | the choice with this number in the list of "Call Type 2", counted from 0 |
| Call Type 3 | 23 | the choice with this number in the list of "Call Type 3", counted from 0 |
| Call Type 4 | 27 | the choice with this number in the list of "Call Type 4", counted from 0 |
| Call Type 5 | 31 | the choice with this number in the list of "Call Type 5", counted from 0 |
| Call Type 6 | 35 | the choice with this number in the list of "Call Type 6", counted from 0 |
| Call Type 7 | 39 | the choice with this number in the list of "Call Type 7", counted from 0 |
| Call Type 8 | 43 | the choice with this number in the list of "Call Type 8", counted from 0 |
| Transmission Frequency1[MHz] | 169 | the number with five decimals |
| Transmission Frequency2[MHz] | 170 | the number with five decimals |
| Transmission Frequency3[MHz] | 171 | the number with five decimals |
| Transmission Frequency4[MHz] | 172 | the number with five decimals |
| Transmission Frequency5[MHz] | 173 | the number with five decimals |
| Transmission Frequency6[MHz] | 174 | the number with five decimals |
| Transmission Frequency7[MHz] | 175 | the number with five decimals |
| Transmission Frequency8[MHz] | 176 | the number with five decimals |
| POSITION | 160 | `On` or `1`: ticked; `Off` or `0`: not ticked |
| MIC-E | 161 | `On` or `1`: ticked; `Off` or `0`: not ticked |
| OBJECT | 162 | `On` or `1`: ticked; `Off` or `0`: not ticked |
| ITEM | 163 | `On` or `1`: ticked; `Off` or `0`: not ticked |
| MESSAGE | 164 | `On` or `1`: ticked; `Off` or `0`: not ticked |
| WX REPORT | 165 | `On` or `1`: ticked; `Off` or `0`: not ticked |
| NMEA REPORT | 166 | `On` or `1`: ticked; `Off` or `0`: not ticked |
| STATUS REPORT | 167 | `On` or `1`: ticked; `Off` or `0`: not ticked |
| OTHER | 168 | `On` or `1`: ticked; `Off` or `0`: not ticked |
| Latitude | 4, 5, 6 | degrees, minutes, hundredths of a minute as degrees with five decimals, half up |
| Longitude | 8, 9, 10 | degrees, minutes, hundredths of a minute as degrees with five decimals, half up |

A picture of the line counts more than these tables. If a cell has a text that none of these rules covers, and there is no picture, the field isn't compared (N13). The cell itself is compared in every case.

Fields of these lists that only the window has:

- Channel: AES Digital Encryption, ARC4 Encryption Code, Analog APRS Report Freq, BT Hands Free, Compander, Custom Scrambler, Digital Encryption, Extend Encryption Type, Multiple key, Random key, SMS Forbid, Scrambler Set, TX Interrupt.
- ScanList: Digi Group Hold Times, Digi Pri Hold Times.
- AMAir: Name.

## Fields that show a line of a list

| field | list | text |
|---|---|---|
| Work Mode: MEM Zone(A) | Zone | column 1 of the export |
| Work Mode: MEM Zone(B) | Zone | column 1 of the export |
| Other: Priority Zone A | Zone | column 1 of the export |
| Other: Priority Zone B | Zone | column 1 of the export |
| Power-on: Startup Zone A | Zone | column 1 of the export |
| Power-on: Startup Zone B | Zone | column 1 of the export |
| Power-on: Startup Channel A | Channel | column 1 of the export |
| Power-on: Startup Channel B | Channel | column 1 of the export |
| Auto repeater: Roaming Zone | RoamingZone | column 1 of the export |
| Auto repeater: Auto Repeater(UHF) | AutoRepeaterOffsetFrequencys | column 1 of the export |
| Auto repeater: Auto Repeater(VHF) | AutoRepeaterOffsetFrequencys | column 1 of the export |
| AM/FM: FM Work Channel | FM | the line number |
| AM/FM: AM Work Channel | AMAir | the line number |
| Alarm Setting: Analog Emergency Channel | Channel | column 1 of the export |
| Alarm Setting: Digital Emergency Channel | Channel | column 1 of the export |
| APRS: Report Channel 1 to 8 | Channel | column 1 of the export |

## Reading a value from a picture

### By the script

The CPS draws its texts with one font, and always in the same way. `anytone-rdt-d578uv-expect-letters.json` has the picture of each letter, column by column, taken from open samples whose text the export or the record gives, and for each window the places of its fields. The script draws a text with these letters and compares it with the field, dot by dot, in all three colours. It takes the text only if every dot is equal and no other text gives the same dots. It never takes the nearest one. If a dot is different, a letter isn't in the file, or two texts would look the same, the field goes to `unread.tsv`.

- Black letters on white, grey letters on white (greyed out) and white letters on blue (chosen) are read in the same way.
- A box that is too narrow for its text shows only its beginning. Then the text has to be one that this box can show, by the exports or the list of its choices, and only one of them may begin so. If several do, and the export has one of them in the cell behind this box, it is that one.
- A tick is read only if its box looks exactly like a ticked or an empty one.
- A box with several lines (Prefabricated SMS: Content) is read line by line, 16 dots each. Where a line ends, the text of the record says whether there is a space. It has to have the same letters otherwise.
- Next to CTCSS/DCS Decode and Encode, the box for the tone is there only if the choice beside it isn't `Off`. Where there is no frame of a box, the text of the field is `Off`; the box beside it has to say so too.
- The tables of the Hot Key window are read cell by cell, also in the grey that some cells have. A cell stands in the middle of its column. A text that is wider than its cell is broken into two lines or cut; then the script looks for the one text that would be drawn like this, among the names and messages of the exports.

### By people

You get `to-read.tsv`: the name of a picture, the name of a field, an empty column for the text, and the SHA-256 of the picture. The picture is `pictures/<name>.png`; the name of the field is `Window: Field`. Each build has its own form and its own folder of pictures: the builds have pictures with the same names, and the SHA-256 says which one was read. A reading with the SHA-256 of another picture isn't used, and is listed.

1. Open the picture as it is, then enlarge it without smoothing, four times or more. The title of the window is the part of the name in front of the colon; `Optional Setting` has tabs, there it is the tab.
2. Find the label with the name of the field. The value is in the box to the right of it. In tables the name says `line k`: the row whose first column shows k. In the list of friends k counts from the top. In the tables of the Hot Key window the first column shows k; the name of the column stands above it. In a box with several lines, write the lines one behind the other, with a space between them if the next word would not have fitted into the line.
3. Write the text into the third column. Leave the other columns as they are. A tab stands between the columns.
4. Write exactly what stands there, with small and capital letters, also if it looks misspelt (one list has `Transpond+Backgound`). Don't correct, don't guess, don't look at other files, don't ask the other reader. If the place is too narrow for the text, write what can be seen of it.
5. An empty box is `(empty)`. A tick is `[x]`, a box without one `[ ]`. Grey text counts like black. White text on blue is only marked. If the picture doesn't have this place at all, because it shows another window or fewer lines, write `(not shown)`.
6. Look twice at: `0` (narrow) and `O` (round), `1`, `l`, `I` and `|`, `5` and `S`, `8` and `B`, `VV` and `W`, `rn` and `m`, `,` and `.`, `;` and `:`, `'` and `"`. Compare with the same letter elsewhere in the picture.
7. If you can't tell, leave the third column empty. The script then says that it is missing.

### Spaces

Nobody can see a space at the end of a text. Texts in the middle of a box stand a little further to one side then; the script measures that for the fields without an export that can hold any text (AM Air: Name, GPS Template Text, 5Tone Information Function Name). For a text that people read, the spaces at its ends are taken from the text that the record says the box had, if both are otherwise equal. If the record has none, the text counts as read.
