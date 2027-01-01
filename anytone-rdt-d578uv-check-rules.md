<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 The RadioFoundry Authors -->

# AnyTone AT-D578UV `.rdt`: the rules of the check

These are the rules by which `anytone-rdt-d578uv-expect.py` makes the table of expected values and `anytone-rdt-d578uv-check.py` compares it with what the decoder says. They are meant to be enough to write the same check again. **They are the rules for the third set.** Its plan is `anytone-rdt-d578uv-plan-3.md`, called "third plan" here; "plan" is `anytone-rdt-d578uv-plan.md`, as far as the third plan takes it over, "departure 10" is section 10 of `anytone-rdt-d578uv-deviations.md`, "notes" is `anytone-rdt-d578uv-bundle-notes.md`. Of the departures only sections 3 to 6 and 10 hold, and that a number that the address book has already is drawn again. Section 18 doesn't: **no picture is set aside, for any reason, in any set.** The open samples go through the same rules; where they were made in another way, that is said below. A name with a number at its end, such as `wanted-08-b-35`, is a picture of a window that was opened again.

## After the third set

The third set was checked once with the files frozen for it, and it isn't passed (`anytone-rdt-d578uv-deviations.md`, section 29). It is an open set now. What was changed in the check since then:

- **Which value is accepted and which isn't, is as it was frozen.** The tables of the third set, made again with the changed `expect.py`, have the same values.
- Whatever would let a value pass that didn't pass before, and that no plan has, stands behind `--proposal WORD` of `expect.py` and is off without it: `underscore`, `missing-member`, `edge`. These aren't rules. They are in `anytone-rdt-d578uv-proposals-4.md`, for the next plan. The table names the ones that were on, and for each sample the values that rest on them. `check.py` refuses such a table (exit code 2) unless it gets `--proposals`; then the report names them at its beginning with the number of values, and its last line says `WITH PROPOSALS THAT NO PLAN HAS`.
- The report says in full what its two counts mean. A sample is counted as "every value is right, was read and has a source" only if all three hold; how many fail each of the three, and how many have an error, stands beside it. A value that several pictures show counts once, while `to-read.tsv` has a line for each picture.
- A sentence about hot keys was wrong, see "Conditions that are never accepted".
- The second set is among the open samples now, see "The open samples and the rules".

## With the corrected format

Changed since the format was corrected after the third set (2027-01-01). Nothing that was refused before is accepted under the same words.

- **Lines 4001 and 4002 (Channel VFO A and B)**: the rule for other channels is a source for all 45 fields that the export has, because pictures of these two lines show it now. Reverse was the last one, by `asked5-3-c`, `-d`, `-vfo-a` and `-b`. See "Channel VFO A and B".
- **New words of the format** for "unknown": see "The words of the corrected format". The report lists every condition of the layout by kind, and names each one whose words this check doesn't know.
- **A Channel of a zone and Priority Channel 1 and 2 of a scan list with an empty cell**: "as the cell of the export" isn't used for the window any more. `asked4-a3-*` and `-a4-*` show a zone's first member, or `Off`, where the cell is empty. No plan has a rule for it, so a window that wasn't opened has no source there. In the third set that is two boxes, in `third-edited-09`.
- **DTMF Setting, M1 to M16**: "as in the baseline" holds only if DTMF Encode is as in the baseline, because its lines are these boxes. Otherwise reason 1. The export can't tell them: it has the first number on every line. This was a mistake of the script.
- **Auto repeater: Roaming Zone** that nobody set: the table says where the missing zone was. "In front of the first one" is shown if the list has no line 1, and no tab of Optional Setting and no window Auto Repeater Offset Frequency was confirmed.
- **Steps of `asked4-*`** that are read: a record chosen by its place in a list, "Move Up", "Move Down", Insert and Cut by menu or keys, an import that takes lines away, and one that the CPS refused.
- **Boxes whose chosen line is gone:** stricter with `--boxes`, see "The stricter form for boxes". Every set is checked with it from now on. In the third set that refuses 4 / 0 / 0 more, in `asked4-*` 13.
- The table has two more parts, which change no expected value: `gone_lines` and `gone_boxes`, the lines that a cell or a box can have named before the record was gone.

## With the samples `asked5-*`

85 samples, all with first pictures. The table has 55,036 values of pictures. The script read every one of them, so nothing had to be read by eye. 3,322 texts that the records have of the same boxes are the same as what was read. 56 samples were opened twice, and each box shows the same both times.

**Steps that are new.** `once-more` only starts the CPS anew and looks again. `lines` imports a list again with records on other lines, or without some of them. Afterwards a line number of this list says nothing about what was chosen there before. So the record isn't taken as proof for a cell of such a list, and no "unknown" is accepted by it.

**Rules that were wrong.** In these cases "as the cell of the export" isn't what the window shows. None of them had been told apart before. A window that wasn't opened has no source there now, instead of a wrong value. No case was made a rule, since no plan that holds has one:

| field | case | pictures | what they show |
|---|---|---|---|
| Channel: Radio ID | the cell is empty, and the list has radio IDs | 17, in `asked5-3-c` to `-g` and `-own-a` | the first radio ID of the list |
| TG/DMR ID in both lists of contacts | `All Call`, and the cell has another number than 16777215 | 28 in `asked5-8-a`, `-b`, `-9-b`, `-c`; 7 in `asked4-a11-b`, `-d`, `-a12-b`, `-d` | `16777215`. Not if the contact shows as `Group Call`, see "With the samples `late-*` and `allcall-*`" |
| Hot Key: Digi Call Type | Call Object is empty, or a contact of another type | 65 in `asked5-4-*`, `-11-1a`, `-2a`, `-2b`, `-2d`; the 22 in `asked4-a2-*` | `Off`, or the type of the contact that is there now |
| GPS Roaming: Radius | Distance Unit is `Inch System`, and no tab of Optional Setting was opened since the start of the CPS | 76 in `asked5-10-4a`, `-4b`, `-unit-a`, `-b` | metres, as the cell. Feet only after Optional Setting was opened |

**Radius.** For samples with a list of first pictures, `expect.py` follows the order of the windows. A picture taken before Optional Setting was opened is compared with the cell in metres, a later one with the rule in feet. If there are both, the value is the one in feet. If there is only the first, the value is what it shows, and `metres` in the table names the line. Any other difference between two pictures of the same box is an error, as before. The checker doesn't turn the feet that a decoder gives for such a line into metres; that comes only with plan 4.

**What the pictures of `asked5-*` settle without being a rule here,** each in every picture: `Off` for Priority Channel 1 and 2 with an empty cell (48); the first member that is there, in the order of the zone's own list, for A Channel and B Channel with an empty cell (24 and 23), also where the missing one wasn't the first and where the first isn't the lowest line; Call Alert `Ring` shown as `Online Alert` (24) and `Online Alert` as `None` (28, of them 22 by a rule that is there), for Group Call and All Call; `All Call` and `16777215` behind a missing line (28); the first line that is there for DTMF ID, 2Tone ID and 5Tone ID that name none (9 each); `Off` for a Content whose line is gone (23); `customize` for another number than 0 with an empty 5Tone Encode; and feet by 0.3048 for numbers where the usual factors differ (6). None speaks against what the draft of plan 4 says about these boxes.

**In `check-test.py`** they are a set of their own, and a part of their own, `asked5`. The check isn't run on them with the first candidate of the format, which was made before them. The test knows that one by its SHA-256 and says so. With any other one it is run, so with the third candidate too.

## With the third candidate of the format

Changed on 2027-01-01, after the third candidate was written. Its author had `asked4-*` and `asked5-*`.

- **Channel: Radio ID** is an object with `text`, `list` and `line` in the output now, as the other boxes that show a line. The table has the text and every line of the list with this name, by the export of the radio IDs. The text has to be the same, and the line has to be one of them. If several lines have the name, or none is known, the line isn't compared (reason 4).
- **New words of the format** for "unknown" are in the table "The words of the third candidate". Each was taken by itself: what in the sample shows it, and samples without that in which it is refused. A wording for which there is no such proof is refused always.
- **Radius with `Inch System`.** The candidate says "unknown" for the box, since the same file shows metres before Optional Setting was opened and feet after it. That is accepted if the unit is `Inch System` by its picture or the baseline, or, where no picture has it, by the last step of the record that confirmed it (`inch_by_record` in the table). A decoder that gives a number is compared as before: **the picture counts as it stands.** So for the 64 lines of `asked5-10-4a` and `-4b` feet are wrong. That a program may turn one into the other isn't a rule before plan 4.
- **Zone: B Channel of a zone that wasn't opened, and the cell names a channel that is none of the members: no source any more.** The rule was "as the cell". Since a zone keeps the channel on line 1 in this cell until its window is confirmed, every set has such zones. All 14 pictures of such a zone, in 7 samples of `asked4-*`, show something else: the first member, or an empty box if no member is there. Before this was seen, the text of the cell was expected in these zones, and a decoder that gives what the window shows was called wrong. No plan has a rule for it, so none was made. What the decoder says there is counted as a value without a source, and keeps a set from passing. In the older open sets, where a value without a source doesn't count, nothing else follows from it. Where a picture shows the zone, the picture counts as before.

## With the samples `late-*` and `allcall-*`

Changed on 2027-01-01, before the fourth candidate. `late-edited-02` is `edited-02` of the first set made again in all three builds, with first pictures; `allcall-a` to `-j` are ten samples of main. 11 samples, all read by the script, nothing by eye.

**What the pictures show.** An `All Call` shows as `Group Call` if Contact/Talk Groups has an `All Call` with 16777215 on a line with another number. TG/DMR ID then shows the number of the export, and nothing for 16777215. Otherwise it shows as `All Call` with 16777215. Call Alert is the same in both cases: `Online Alert` for `Ring`, `None` for the others. The export has `All Call` always. This is the description in the notes about the samples. It was compared with every picture of an All Call in all open sets: 300 pictures, 178 of them first pictures, and none speaks against it. `Group Call` is shown in `edited-02`, `late-edited-02`, `allcall-g`, `-i` and `-j`. Deleted lines, the alert, and whether the contact came by hand or by import make no difference.

**What follows for windows that were not opened.** No plan that holds has a rule for it. So:

| case | Call Type and TG/DMR ID | words in the table |
|---|---|---|
| Contact/Talk Groups has one `All Call` with 16777215, on a line with another number | no source | "All Call, and Contact/Talk Groups has one with 16777215 on a line with another number" |
| it has 16777215 on more than one line, or as another type on a line with another number; or only another line of Digital Contact List has it; or there is no export of Contact/Talk Groups | no source. No picture shows these | "All Call, and the number 16777215 is on another line in a way that no picture shows" |
| all others | as before: `All Call` by the rule, and 16777215 if the cell has it | |

Hot Key, Digi Call Type, of a closed window has no source either if the contact is such an All Call: no picture shows such a key.

**A rule that was wrong.** Before, Call Type of every All Call in Contact/Talk Groups, and of one in Digital Contact List without a missing line in front, was expected "as the cell". In two closed windows of the open samples that isn't what the CPS shows: Contact/Talk Groups line 40 in `edited-01` and in `fresh-edited-08`. A decoder that gives `All Call` there was passed, and one that gives `Group Call` would have been called wrong. In the third set there is no such contact.

**An All Call behind a missing line** still has no source if its window wasn't opened. All pictures of this kind fit the description above, so the missing line isn't the reason; but the older plans have no rule for it, and dropping the case would make the check less strict.

**`_` or a control character in APRS Map Icon and APRS Symbol Table.** These two boxes don't show their lowest dots, so `_` can't be seen in them. What such a box counts as is for plan 4. Until then:

- A window that nobody opened has no source for the box. Every picture of such a box is empty, so "as the cell" would be against all of them. In the open samples these are `tick-01-a-ok`, `-a-ok-after-1` and `-a-ok-at-once`, in three builds.
- A window that was opened has the source that the plan locked for its sample names. In the older samples that is the record of the text that was copied from the box, and it has `_`: `edited-10`, `random-04`, `-07`, `-13`, `fresh-random-12`, `wanted-08-a` and `tick-01-a`. For a short time these had no source in the table either. That was a mistake: a source that a locked plan names isn't taken away.
- In the samples with two readings (third set, `asked4-*`) the empty box counts as it stands, as it did.

**In `check-test.py`** they are four sets, and All Calls have a part of their own, `all call`: the description against the pictures of all sets, the situations one by one, and altered exports.

## With the fourth candidate of the format

Changed on 2027-01-01, after the fourth candidate was written. Its author had `late-*` and `allcall-*`. The expected values are the same as before but for APRS Map Icon in the windows named above.

- **New words of the format** for "unknown" are in the table "The words of the fourth candidate": contacts that have to do with an All Call with 16777215, the hot keys and friends that name such contacts, and Channel VFO A and B. Each was taken by itself, as with the third candidate.
- **What shows them is the two exported lists of contacts.** Which contacts have the number 16777215, on which lines and with which type, is read from there, and never from the decoder. Without an export of Contact/Talk Groups none of them is met.
- **16777215 is part of the words.** The same words with another number aren't known.

## The order of the work

1. `expect.py untouched MAIN UNTOUCHED.json`: once, from the open samples of the main build.
2. `expect.py table FOLDER OUT --untouched UNTOUCHED.json --build NAME --count N`: for the samples to be checked, from their exports, records and pictures. No `.rdt` file, layout or decoder is needed or opened (third plan, "The table of expected values"). Every build has its own `FOLDER` and `OUT`, its own table, run and report. N is the number of samples without the baselines `baseline-new` and `baseline-filled`, which may lie in the same folders: 44 for the main build, 17 for each of the other two. A sample that the CPS couldn't make is in no folder and isn't counted; it is listed by name before the check.
3. The script writes the table in any case and says with its exit code what is missing. 0: nothing. 3: samples have errors, or couldn't be done; with this table the check can't pass. 4: values of pictures have no second reading. 1: readings differ, or a place can't be read, and a third look has to decide. 2: no table can be made with these files or arguments. If more than one is true, the first of these counts.
4. The first run is made without readings. It ends with 4, and `OUT/read-by-the-script-only.tsv` is the form for the second reader: every value that the table takes from a picture, without what the script has read. The second reader gets this form, the folder of the pictures and `anytone-rdt-d578uv-reading.md`, and nothing else: not this script, its letters, its lists, an export, a record or a file. Then step 2 again with `--reading SECOND.tsv`.
5. Exit code 1: `OUT/to-read.tsv` is the form for the third look, with the places where the two differ or where one of them couldn't read, again without the readings. It is filled in by somebody who hasn't seen either reading, by the same text. Then step 2 again with `--reading SECOND.tsv --third THIRD.tsv`. A reading can bring new places: when the number of a 5Tone record is known, for example.
   Exit code 3: `OUT/errors.tsv` and `OUT/samples-not-done.tsv` say which sample and what. An error of the files that were handed over (a picture not copied) can be put right before the table is made public. What the CPS or the script that made the samples did stays an error.
6. Look at `OUT/troubles.tsv`, `picture-and-rule-differ.tsv`, `told-by-a-rule.tsv` and `readings-not-used.tsv`. They stop nothing. They are named together with the result, without values.
7. `check.py --look expected.jsonl SAMPLES LAYOUT DECODE REPORT DIFFERENCES`: everything that can be looked at before a decoder runs.
8. The SHA-256 of `expected.jsonl` is made public (third plan). After that nothing in it changes.
9. The same command without `--look`, once for each build.

All paths may be relative. Both scripts work with three processes, not more; `--jobs N` takes fewer and changes nothing in the result. For the open samples from before the third plan there are `--older` (the record has no list `first_pictures`, and the script's reading is enough) and `--open` (values may be unread); the check refuses a table that was made with them unless it gets the same word. The third set **and its rehearsal** are made without both. What `--older` lets through besides is only a value with nothing to compare it with (no picture, no rule, none of the four reasons). An "unknown" whose condition nothing shows is a wrong value with it too.

## What passes

- The check passes if every sample of the table was read, no value is wrong, no sample has an error, every value is compared, "unknown" as the third plan allows it, or not compared for one of its four reasons, and there is no file that the table doesn't name. Exit code 0: passed. 1: not passed. 2: the check could not be made; then nothing was decoded and there is no report, so it can be started again when the cause is gone.
- Exit code 2 is given before anything is decoded if: an `.rdt` file that the table names is missing or has another SHA-256 than the record; there is an `.rdt` file that the table doesn't name (the two baselines and files with other endings don't matter); the table is damaged or not whole; a value has no second reading, or a third look still has to decide; the layout or the decoder isn't there; the report can't be written.
- **What is wrong with one sample or one value stops nothing else, and is never passed.** An error in the table (a picture that is missing, a sample that the first script couldn't do), a value with no source, a decoder that crashes, or a process of the check that dies: that sample is not passed, all others are compared, and the last line is `NOT PASSED`. If a place in a picture can't be read by anybody, the check can go on with `--unfinished`; it can't pass then ("The picture can't be read isn't among them: then the check can't be finished, and it isn't passed").
- **The rehearsal has to meet all of this, as the third set.** For all other open samples "it has to pass on all open samples before" (first plan, which the third takes over in this point) means what the first plan says: every sample is read, and no value is wrong. Values with nothing to compare them with don't stop it there; the report lists them with their number for each field and sample. So does the test. This is for tables that were made with `--older` only.
- **When the check may run on the third set** (section 25 of the departures; the third plan by itself can't be met here, since it sets no picture aside and wants every open sample to pass). In all open samples together exactly two values are wrong, and no other: Talk Around(Simplex) in line 1 of `random-13` (`first-set`, main, picture `random-13-30`) and in line 3 of `wanted-08-alias` (`main`, picture `wanted-08-alias-37`). Any other wrong value stops it, and so does one of these two that isn't listed. The rehearsal has to pass without any exception, and so has the third set. Nothing is excused in `check.py` or `expect.py`: both pictures count, both values are listed as wrong, and the reports of these two sets end with `NOT PASSED`. `check-test.py` tells at its end whether the condition is met with the decoder that it was given, by sample, line, field and picture. That is a statement about the decoder, so it doesn't change the exit code of the test. When the third set was checked, the second set wasn't among the samples of this test (section 30 of the departures). With it and the format of the third check the condition is **not met**: two more values of the same kind are wrong, line 1 of `fresh-random-14` and of `fresh-random-20` (`second-set`, main, pictures `fresh-random-14-30` and `fresh-random-20-30`). Section 25 isn't extended by them.
- For each sample the script first makes, from the table alone, the output that a decoder without a mistake would have, and compares it. If something is wrong there, the table or the script has a mistake, and that is an error of the sample.
- Two texts are equal if every letter is, spaces and small and capital letters too. A number is compared as the text that the CPS shows. No tolerance (plan: "as exact text or exact number. No tolerance, no trimming and no letter case ignored").
- A tick is `true` or `false`, never a text.
- Something that is missing in the output (list, field, column, record, member) is a wrong value, and so is something that is there and not expected (plan: "that there are **no more** records or members than expected").
- **A field counts as checked in a build only if at least two different values of it were compared in that build and none was wrong** (third plan, "Pass rule"). The report of each build lists the fields that count and those that don't, with the reason: one value only, nothing compared and for which of the four reasons, unknown, or a table with a fixed number of lines (third plan, "What can't be had"). It doesn't change passed or not passed. Which fields may end like this because the samples have only one value of them is said below, "Fields that may have one value only".
- The decoder is run on each file by itself, in a new empty folder, with the file under the name `file.rdt`. These are wrong values, and the sample then has no others: the decoder refuses the file; it ends with a code other than 0; it hasn't ended after 600 seconds and one more for every 10,000 bytes of the file; it wrote nothing; what it wrote isn't a JSON object of the described form, or has a key twice.

## Where the expected value comes from

"**The value that counts is the one that came back**, not the one that was typed" (plan, "How a sample is made and accepted", 5). Cells and fields have their own source each ("Each value is compared with its own source", third plan, "The table of expected values"):

1. **A cell of an export** (`export` in the output) is compared with the same cell of the CSV file, and with nothing else. One column is taken out by the third plan itself: Name in AM Air, column 3 ("The cell of the export isn't compared for this column"). It is counted by itself in the report, with the sign `P`.
2. **A field of a window** (`fields` in the output) is compared with the first picture of that window, see "Which picture counts".
3. Where a sample has no such picture of a field that an export has: what a rule says, but only for a case that pictures of open samples show, see "Fields that a rule tells". Each such value is counted in the report, with the field and the rule.
4. Where a sample has no such picture of a field without an export: what this window shows in the baseline of the sample, if nothing in the record could have changed it, listed as told by the rule "nobody set it: as in the baseline"; otherwise it isn't compared, reason 1.
5. The three keys that can't be read again: the text that was typed.

**The picture is the judge.** Rule and picture are compared for every picture when the table is made; the numbers are in `compared-with-pictures.tsv`, for each field and case. If they differ, the picture is the expected value, and the picture, the field and both values are in `picture-and-rule-differ.tsv`. If the decoder, or the format, has the rule and not what the picture shows, that is a wrong value.

If there is no picture, no case that pictures show, and none of the four reasons, nothing says what to expect. Such a value is listed as "no picture, no rule that a picture shows, and no reason of the plan", with its case, and the check isn't passed, unless the decoder says "unknown" under a condition that the format names and the export shows. This isn't a reason of its own: "The list is closed" (third plan, "Values with nothing to compare them with"). None of the four is stretched for it and none is added. Which cases there are is said below, in `anytone-rdt-d578uv-no-picture.md`, and for the rehearsal in `anytone-rdt-d578uv-no-picture-rehearsal3.md`.

What the text about the decoder's output, the layout or the decoder says is no source for any expected value.

### The open samples and the rules

`check-test.py` makes this comparison with all open samples of the three builds, with those that were added later (`tick-*`, `long-*`, `wanted3-*`, `zonebox-*`), with the first set by the procedure for held-back samples and with the rehearsal by that of the third set. (The second set has a part of its own in the test, and its pictures aren't in the numbers of this text or in `anytone-rdt-d578uv-expect-rules.json`. There two pictures differ from the same rule in the same way, `fresh-random-14-30` and `fresh-random-20-30`. That part of the test reports it as failed, as it should. `tick-01-c` and `tick-01-d` are these two samples made again.) In about 420,000 comparisons two pictures differ from a rule, both in Talk Around(Simplex): `wanted-08-alias-37` and `random-13-30`. They are no first pictures: they were taken after two presses of Tab, and `anytone-rdt-d578uv-tick.md` shows that this takes the tick away. The pictures count all the same: the box is expected without a tick, and the decoder is wrong there if it gives one. The same samples made again, `tick-01-a` and `tick-01-b`, have first pictures, and there the box is ticked. Left out of the comparison are only the fields that change because another field of the same window was set (the value before is no expectation then; the picture is taken as it is):

| field | changes with |
|---|---|
| 5Tone Setting: BOT Time Of Tone[ms] | BOT Standard |
| 5Tone Setting: EOT Time Of Tone[ms] | EOT Standard |
| 5Tone Setting: Time Of Decode Tone[ms] | Decode Standard |
| 5Tone Setting: Information Decoding Response | Information Function Option |
| Alarm Setting: Analog Emergency ID | Analog ENI Type Select |
| DTMF Setting: PTT ID Pause Time[s] | Auto Reset Time[s] |

### Which picture counts

The first one (third plan, "Pictures of windows that are opened again"). The record has the list `first_pictures`: file, title, window, tab, line, 5Tone record, and what brought the picture up. The pictures are `<sample>-first-<number>.png`.

- An entry with `opened` begins a window. What follows until the next `opened` belongs to the same opened window and counts for what it shows new: another tab, another 5Tone record, the next page of a table (`next page`: each further page of a long table is an entry of its own, right behind the page before, with the next number). If it shows a field again and otherwise, the earlier picture counts, and that is in `troubles.tsv`.
- If the same window and line were opened twice, both are first pictures. If they show different things, no value can agree with both: an error of the sample.
- **The list and the folder have to be the same.** Each of these is an error of the sample, which is in `errors.tsv` and in the report, and the sample can't pass; its other values are compared all the same: no list, or an empty one; an entry without picture, title, window, line or `after`; a picture in the list and not in the folder; a picture in the folder and not in the list; one named twice; a name of another form; a gap in the numbers, or another order; a title with the number of another line; a file that can't be read; a window that the record says was opened again and that has no first picture; a line of AM Air in the export without a first picture; a window that no open sample has.
- **Channel VFO A and B.** The title of a channel's window ends with the number of the line, for line 4001 with `VFO A` and for line 4002 with `VFO B` (departures, section 26). An entry with `row` 4001 or 4002 has to have the title with that name, and no other line may have it. The end of the title is also read from the picture of every channel: a number or one of the two names. Another name than that of the line, a number for one of these two lines, a name for another channel, or an end that isn't clear for one of these two lines: each is an error of the sample, and nothing is taken from this picture. No open sample has such a title, so the letters are cut from other titles. Two pictures of the title bars alone (departures, section 26) were read with them, both rightly. Titles are drawn at fractions of a dot, and the same letter isn't the same dot by dot. So each letter is put where it fits best, and what is left of its ink decides. Between drawings from different places at most 0.31 of the ink is left for F, O, A and B, and 0.48 for V; the limits are 0.4 and 0.55. Another of these letters in place of V leaves at least 0.83. A or B in place of the other leaves at least 0.84, and one of the two has to leave more than 0.7. Of the whole name at most 0.35 may be left. The fields of the window are read, and are in the form for the second reader, as for any other channel. The title isn't in the form (`anytone-rdt-d578uv-reading.md` doesn't ask for it).
- Pictures that aren't in the list (after Tab, before OK, of lists) are not looked at.

Open samples that were made before have no such list. For them the pictures of `read_again` and `shown` count, and for `tick-*` the first picture of each look at a channel. The records of `wanted3-*` and `zonebox-*` have the list.

The rehearsal, `rehearsal3-*`, is made with all points of the third plan. `check-test.py` goes through it as through the set. It also builds two samples of this kind from older ones, renames their pictures and writes the list, and tries every one of these errors with them. With copies of the samples of the rehearsal that fill in the table 2Tone, Decode it tries `next page`: with the second page in the list, without it, and with a page that is wrong. The three samples in which such a table is filled in were made again, and have the second page in the list. With copies of `rehearsal3-random-02` it tries the windows of Channel VFO A and B: pictures of two other channels, with the name in the title.

**Optional Setting as it was opened.** This window is photographed when it has just been opened, before a tab is clicked. The list has an entry for this picture with `opened` and without a tab, and the picture counts for what it shows ("This picture is the one that counts for that window", "A picture that counts isn't set aside afterwards, for any reason", third plan). Which of the 17 tabs is in front is taken from the picture alone: the line under the lowest row of tabs is open in one place, and the names of all 16 others are read, each at its own place in one of the three rows. If the line is open nowhere or twice, or a name can't be read, the picture isn't clear, and that is an error of the sample. All fields of that tab are in the table and in the forms, under the name of the tab. If the same tab is clicked in the same opened window, the picture before the click counts. If the window was opened several times, each such picture is a first picture, and they have to agree.

The same is done where the record names the tab: if another one is in front, that is an error. In the pictures of all open samples the two agree.

### Tables

The tables of the windows Hot Key and 2Tone and the list of friends have pictures of their own. A sample can have many of them, and the numbers in their names run through all windows. So **the content says which table a picture shows**: the size of the picture and the lines between its columns. The number in the name, the order and the record are not used for that; if the record says something else, that is a trouble on the list. The number of a line is read in its first column. If one number can't be read, the lines above and below it say it, for they follow each other. If two pages of an opened table show the same line, the first page counts; the first page of a table is the one before the click into its first cell.

### When something can't be read, or is missing

A place that can't be read never stops the rest. It is listed by itself, for a third look: one box, one tick, one cell. If the file of a picture is damaged, or shows another window or table than the record says, all of its places are listed; the answer can be `(not shown)`. If an export is missing or damaged (no text at all, a broken end, lines without a number or with the same one), its list can't be compared; that is an error of the sample. So is a step in the record that these rules don't know, and a record without the title of the main window.

### Fields named in a record under `other`, `changed` or `passed_over`

They have no rule of their own, because what was entered is never used as the expected value:

- `other` (looks different than before OK) and `changed` (a later entry changed it): the picture of the window opened again, and the export for the cell, as for every field (notes: "take the value from the export or from the picture of the window that was opened again").
- `passed_over` (couldn't be used): the same. The window shows what the field kept, often in grey. A grey text counts like a black one (third plan, "The table of expected values").
- `texts` of a record is not the judge of any field. **Where the picture of the window opened again shows another text than `texts`, the picture counts**, in every field. The reason: `texts` was read by clicking into the box and copying what was selected; if a box doesn't take the focus, that is the text of another box. In the pictures of `wanted-16-one`, `wanted-16-every-second` and `needed-5tone-37`, for example, the box Information Function Name is empty, and the text in the record is that of Information ID. This doesn't depend on what the decoder gives.
- `texts` is used for one thing only, for what no picture shows: spaces at the ends of a text whose letters agree (see "Spaces"), whether a line of a box with several lines ends at a space, and a box that looks empty while `texts` has nothing but spaces (they count) or the sign `_`, which the edge of a box can hide (it counts if the export has the same text; otherwise people read it).

### Choices given as numbers

A record gives a choice as `[i, n]`, number i of a list with n entries. This number is never turned into an expected value: the list can have offered other entries than in another sample, and it can have changed since. What the window or the export shows at the end is the value. The number is used only to find which of the 16 information records of the 5Tone window was opened.

### Fields that the sample didn't touch

`expect.py untouched` reads every window of the open samples of the main build. For a field that a sample didn't name under `entered`, `changed` or `passed_over`, in a window whose file is otherwise like its baseline, the picture shows the value of the baseline. All samples of a baseline have to agree. Where they don't, the value of the samples whose file is the baseline's counts, then the one that the survey gives for a new codeplug, then one that nine of ten show. For a sample to be checked, this value is expected for a field without an export if its window wasn't opened again, with these limits:

- The field shows a line of another list (table "Fields that show a line of a list"), and the export of that list isn't the baseline's. The same for Startup Channel if the zones or the channels have changed, and for Analog Emergency ID if the 5Tone codes have.
- The frequency mode, the options of the CPS or its extended functions were changed.
- No picture shows it untouched and only the survey names a value (AM/FM Function, Auto Shutdown, Record Function). The survey isn't an export, a record or a picture.
- A field of a channel or scan list that only the window has: the baseline's value counts only if the line in the export is the same as in the baseline, in all its cells.
- Change of the frequency mode on the filled baseline: the CPS clears the codeplug. Encryption Code, AES, ARC4 and 2Tone decode have no export that would show it.

In these cases the window wasn't opened again and the export has no column for the field: not compared, reason 1.

### The keys

"For Encryption Key of AES and of Encryption Code and Encryption ID of ARC4 the text counts that was typed" (plan, "The export hides or says something else"). It is the last text under `entered` for that line. Encryption Key of Encryption Code is filled with zeros in front to 4 digits (departure 10), Encryption ID of ARC4 to 10 (plan: "a short key is filled up with zeros"). If the window of the line was confirmed later without typing a key, no window and no export of the CPS shows what became of it: not compared, reason 4. The decoder may then say "unknown" for AES, see below.

## Comparing records, places and members

- Records of a list with an export: the line numbers of the output have to be those of column 0 of the export, all of them, no others, in ascending order, none twice. Compared are the number of records and each place. `GPSRoaming` and `APRS` have no line number in the export; there the lines count from 1.
- Every line of the output has as many cells as the export.
- Members of Zone, ScanList, ReceiveGroupCallList and RoamingZone: the export gives names, for the first three with frequencies or IDs. The output gives line numbers. The number of members has to be equal, and each member, in its order, has to be a line that has this name and these frequencies or this ID. If several lines have them, any of these is right; which of them it is, is listed as `members, number of the line` (reason 4). A member with an empty name in the export names a record that isn't there any more: the output has to give a line that isn't in the list; which one, the CPS doesn't show (reason 4). A name can have the sign `|` in it, which also stands between two names. If the cell can be cut in more than one way, the number of members comes from the frequencies or IDs, and the members have no source; no open sample has such a cell.
- `5Tone information` always has 16 lines. `2Tone decode`: every line in which the picture shows something.
- **The table 2Tone, Decode has 16 lines, and a picture shows 12.** A line that no picture that counts shows isn't taken as empty. If the record says that no step set it, it is as in the baseline of the sample, by the rule "nobody set it: as in the baseline"; every seen line of this kind is compared with that rule. If a step set it, or if the record doesn't say which lines were set, nothing says what is there: the place of the line and its four values are listed as having no source, and so is the number of lines in this table. Whatever the decoder gives for such a line is neither right nor wrong. The numbers of the lines that were set come from the record, what was typed there doesn't count. The same goes for 2TONE Decode of a channel whose window wasn't opened, if it depends on such a line.
- `Encryption Code`, `AES Encryption Code`, `ARC4 Encryption Code`: the lines whose windows were confirmed, or that the filled baseline has.
- Friend List: its first picture has number, name, DMR ID and callsign of every friend. Compared are the number of friends, their DMR IDs, each as often as it is there, and number, name and callsign if the output gives them. When the table is made, name, ID and callsign are also compared with the line of the export that has this number; a difference is in `troubles.tsv`. The window sorts the friends by name and shows their order in the file nowhere (notes, number 18): the place isn't compared, reason 4.
- `not_exported` in the output (line 101 of FM and AM Air) isn't compared; the CPS neither shows nor exports it. `notes` of the decoder are counted in the report.

## Choices in the output

`text` is compared. If the output also gives `choice` and the text is in the list of the survey, the number has to be its place in that list. `line` is compared if the field shows a line of a list. Then every line with that name is right; if there are several, or the list isn't exported, `<field>, number of the line` is listed (reason 4); for `Off`, `None`, `Current Channel`, `VFO` and an empty box there must be no line. Another field must not have a `line`.

## Frequency mode

Its number is compared with the one in the name that the survey gives for the choice of the record's last step `band`, and its name with that name. The range is compared with the title of the main window. How the CPS writes one name isn't known, because the survey breaks the line in the middle of it: that of number 13. The third set doesn't use it.

## "Unknown"

Third plan, "Unknown": only for a field, or a condition of a field, that `unknown_when` of the layout names, and only if the exports, the records or the pictures show that the condition is met. It is listed and counts as not solved. If nothing shows it, it is a wrong value.

The check knows the words of each condition, letter by letter; only the place in the file (`n58 + 14`) may be any. A condition with other words, or one that the layout has for another field, is never accepted. The layout of the third check had 576 entries: 138 that something outside the file can show, in the first two tables, and 438 that nothing can, in the last one.

The layout that was corrected after the third set had 677: 202 that can be shown, 464 that can't, and 11 that aren't only about the file but that this check has no way to prove; "unknown" is refused under these too. Where it has the words of the first two tables, they hold as they are. Its new words are in the table "The words of the corrected format". The report gives these numbers for the layout that it was given, and names the 11 and every condition in other words than these. So a new layout can be gone through by its report. The third candidate has 583: 128, 441 and 14. The fourth has 595: 140, 441 and 14.

Every row rests on the same two sentences of the third plan: "'Unknown' is accepted only for a field, or a condition of a field, that the written format names before the check. A condition has to be shown by the export, the record or a picture of that sample, not by the decoder alone." Section 15 of the departures says the same: "If they don't show it, the 'unknown' counts as a wrong value." Where a row needs another sentence too, it is in the row.

**A box or a cell that names a line which isn't there**

| condition in the layout | fields | what has to show it |
|---|---|---|
| "if it names a line that doesn't exist in list X" | Channel: Receive Group List; Zone: A Channel; Scan List: Priority Channel 2; Hot Key: Call Object; the columns of the export for these and for Roaming Channel Member | the cell doesn't have the name any more that was imported or chosen, and the exported list X has no line with it |
| the same | Friend List: TG/DMR ID | the friend was in the list by the record or the baseline, and his ID isn't in the exported contacts |
| the same | Hot Key: Content | the cell has a number other than 0, and the exported list of the messages or of the state information has no such line |
| "if it names a line that doesn't exist in list X, while the list has others: no sample has that" | Channel: Radio ID and Scan List, and their columns | as in the first row; and the exported list X isn't empty |
| "if it names a line of list X that doesn't exist (and the list has others)" | Channel: DTMF ID, 2Tone ID, 5Tone ID | the exported list has lines, but none with the number in the cell |
| the same | AM/FM: AM and FM Work Channel; Auto repeater: Auto Repeater(UHF) and (VHF); Alarm Setting: Analog Emergency ID | the box had a line of X when it was set (the record), or in the baseline; the export of X has other lines, but not this one. For Analog Emergency ID the list is that of Analog ENI Type Select, as a picture or the record shows it |
| "if it names a line of list X and the list is empty: no picture shows the box then" | the same, also Auto repeater: Roaming Zone; Analog Emergency ID only for the 5Tone codes | the export of X has no line. For the two Auto Repeater fields also: a line was chosen, and not `Off` |
| "if it names a line that is missing behind the last one or a line that is missing between two others, in list Zone: no picture shows the box then" | Work Mode: MEM Zone(B) | the box had a zone when it was set (the record), or in the baseline; the export has other zones, but not this one, and at least one of them stands on a line in front of it. If the missing zone stands in front of all others, the format gives a value, because pictures show the first zone then (`zonebox-1-first-002`, `zonebox-2-first-002`), and "unknown" is a wrong value. It is wrong too if nobody chose a zone: the export and the record don't show which line the box names in a new codeplug |
| "if it names a line of list 5ToneEncode and the list is empty, but for the number 0 ..." | Channel: R5toneBot, R5ToneEot | the cell has a number other than 0 and 100, and the export has no 5Tone codes. For the number 0 pictures show the box, so there is a rule |
| "if it names a line that is missing in front of the first one or ... behind the last one or ... between two others, in list 2Tone decode ..." | Channel: 2TONE Decode | the cell has a number other than 0; which lines the table has is known from its pictures, the record or the baseline, there is at least one, and this one isn't there. The table has no export, so it isn't accepted if a line was set that no picture that counts shows |
| "if it names a line of table X that has no number" | Channel: AES Digital Encryption, ARC4 Encryption Code | the picture of the window has a number, and the table no line with it |
| "if it names a line of list Channel that doesn't exist or isn't offered (and the list has others)" | Alarm Setting: Digital Emergency Channel | the box had a channel by the record or the baseline. The line on which it stood isn't in the export now, or is an A-Analog channel, and other channels are offered |
| "if it names a line of list Channel and none is offered ..." | the same | the export has no channel that isn't A-Analog |
| "if it names a line that doesn't exist in front of the first one or ... behind the last one or a line that exists but isn't offered behind the last one or ... between two others, in list Channel ..." | Alarm Setting: Analog Emergency Channel | as for the digital one, with D-Digital in place of A-Analog. A line that exists but isn't offered has to stand behind the first one that is: the condition has it only there |
| "in the window, if it names a line that doesn't exist in list Channel ... The cell of the export is known" | Scan List: Priority Channel 1 | the cell is empty, and every exported channel has a name. (`Off` and `Current Channel` are words of their own.) The cell is compared |
| "if it names a line that doesn't exist in list Channel and the line has no members" | Zone: B Channel | the cell is empty, every exported channel has a name, and the cell with the members of this zone is empty |
| "if it names a line that doesn't exist in list Channel, unless this is in front of all members that are there and the first of these has the lowest number ..." | the same | the cell is empty, and every exported channel has a name. That it isn't the case behind "unless" is shown by one of three things: the first member hasn't the lowest number; or the record chose the channel, and its line stands behind the lowest member; or no line is missing in front of the lowest member. Otherwise it isn't shown, and "unknown" is a wrong value |
| "if there is no zone" | Power-on: Startup Channel A and B | the export has no zone |

**Settings, numbers and lines**

| condition in the layout | fields | what has to show it |
|---|---|---|
| "in line 4001 or 4002, always: no picture shows the window of this line (Channel VFO A or B). The cells of the export are known" | the 58 fields of the window Channel | the number of the line in the export, column 0. Departures, section 26: "What the windows of lines 4001 and 4002 show is unknown, and the written format names it with this condition before the check. The export shows whether the condition is met." It is accepted whether there is a picture of the window or not. The cells of the export are compared, and there "unknown" isn't accepted for this reason |
| "if it has A and export column "DMR MODE" ... is ... and export column "Simplex" ... is ...: no picture has these settings together", for Talk Around(Simplex) also with Reverse and Channel Type | Channel: Color Code, Talk Around(Simplex) | the cells of the line: the value of the field itself, `DMR MODE` (45), `Simplex` (36), `Reverse` (25) and `Channel Type` (4), every part. Pairs of 45 and 36 that pictures have in every combination that the layout gives a value for: 0 with `On`, 1 with `Off`, 2 with `On`, 3 with `On`. The pair 0 with `Off` is in pictures for some Color Codes and some settings of the others, and the layout leaves these out. No export of an open sample has 1 with `On`, or 2 or 3 with `Off`. The third plan has rules for both boxes without such an exception, so the condition is wider than it had to be. A value that the decoder gives is compared by the plan's rule; an "unknown" is accepted, since the format names it, and isn't solved |
| "if it has A and X ... is B: no picture shows it" | Channel: DMR MODE; Call Alert in both lists of contacts; Hot Key: Digi Call Type | the cells of the line, every part. If one can't be read in the cells, the condition isn't met |
| "if it has `All Call` and a line in front of it is missing ...", "if it has any number and ... Call Type ... is 32 (All Call) and a line in front of it is missing ...": "only one record shows it ... and the picture was taken after the focus had moved" | Digital Contact List 1: Call Type, TG/DMR ID | the export of the contacts: this line has `All Call` in column 8, and at least one smaller number isn't in column 0. `edited-02` of the first set, line 3, and `rehearsal3-long-02`, line 10861 |
| "... `Inch System`) and the number ... gives different whole numbers times 3.2808398 and times 3.28084, both rounded: 88 of the numbers up to 30000 ..." | GPS Roaming: Radius | the expected Distance Unit is `Inch System`, by the picture of its tab, or by the baseline if nothing touched it; and the metres in column 10 of the export are one of the 88. It is `random-15`, line 8 |
| "if the number ... times 1/100000 needs more than 4 decimals: no sample has that" | AMAir, column 1 | a picture of the line opened again: the window shows the frequency with five decimals, and the fifth isn't 0. Without such a picture it isn't accepted |
| "in line 1, if the file has no record of it: no picture shows the window of this line; the export has `108.0000`", "... the export has `1`", "...: no sample shows it" | AM Air: Frequency[MHz], Scan, Name | the record: line 1 of the list was deleted and not written again, and the export lists a line 1 all the same, with `108.0000` and `1` (`edit-am-delete-1`, `edit-am-delete-1-2`). In a codeplug whose line 1 nobody deleted it isn't accepted: there pictures show the window (`wanted3-02-*`) |
| "in line k, if there is no line k in list Channel: the CPS exports something there that isn't in the file ..." | Hot Key, column 6 | the exported channels have no line k |
| "... or its number of letters doesn't fit" | AES, Encryption Key | the record: the window was confirmed and no key typed |
| "... (5Tone Setting: Information Function Option) has the code 0 and the text ... isn't empty" | 5Tone, Information Function Name | a function name was typed into this record, and the picture shows the option Squelch Off and a name in the box. Until 2027-01-01 the picture of the option was enough. `asked4-a13-a` and `-b` show that the box can be empty then, so that wasn't proof |
| "always: no place in the file was found for it" | Other: Language; Channel, column 28; ScanList, column 5; APRS, column 63 | nothing: it is named for every file |

**The words of the corrected format**

Each is taken by itself. The list X is the one that the condition names, and it has to be the one that belongs to the field.

| condition in the layout | fields | what has to show it |
|---|---|---|
| "if it names a line that is missing in front of the first one or ... behind the last one or ... between two others or a line that is named while the whole list is empty, in list X: ...", with any of the four places | Channel: Contact (columns 9 to 11), Radio ID, Scan List; Hot Key: Call Object, columns 4, 5 and 7; Zone: A Channel and the columns of A Channel and B Channel; Scan List: Priority Channel 1 and its columns | the record of the sample, or the exports before, name the line that was chosen or imported; the cell is empty now; no line with that name is in the exported list, and nothing stands on that line. Where the line stood is counted from the lines that are there, and **every** place that it can have had has to be one that the condition names. Without the record, only an empty cell while the whole list X is empty shows it |
| the same | APRS: Report Channel 1 to 8; Priority Zone A and B; MEM Zone(A); Auto repeater: Roaming Zone | the record or the baseline has what the box showed last. For Report Channel a channel can be there and not be offered, because it is analog; then "the first one" has to mean the same place among all channels and among those that are offered |
| the same | GPS Roaming: Zone | the cell of the export is the number of the line, less one |
| "if `Group Call`, `Person Call` or `All Call` was chosen and Call Object names a line that is missing ..., or the key isn't `Digital`" | Hot Key: Digi Call Type | columns 8 and 3 of the export, and for the missing line the same as in the first row |
| "in line 4001, unless it is A: no picture of this line shows another value", the same for 4002 | 45 fields of the window Channel | the cell of the export shows that the value isn't A. Without a cell, for the 13 fields that no export has, nothing shows it, and it isn't accepted |
| "in line 4001, unless it names a line that is there, or 0 ...", and other words of this kind | the fields of these lines that name a code, a tone, a radio ID, a scan list or a receive group | the cell and the lines of the list that it names: it names something else than the words except. An empty cell shows something only if that list is empty |

**The words of the third candidate**

| condition in the layout | fields | what has to show it |
|---|---|---|
| "if it names a line that is missing in front of the first one or ..., in list X", with any of the four places | now also Channel: DTMF ID, 2Tone ID, 5Tone ID; Hot Key: Content; AM Work Channel; Analog Emergency ID with the type `DTMF`; Zone: B Channel; Scan List: Priority Channel 2 | DTMF ID, 2Tone ID, 5Tone ID and Content: the number in the cell, looked up in the export of the list. Analog Emergency ID: the record or the baseline, and the type by its picture, the record or the baseline. For the others as in the table before |
| "... a line that exists but isn't offered ..., in list Channel" | Analog and Digital Emergency Channel | the record or the baseline names the channel, and its type in the export is one that the box doesn't offer. "In front", "between" and "behind" have to be the same among all channels and among those that are offered. Lines 4001 and 4002 aren't in this list |
| "... or a line that is there but is no member, in list Channel" | Zone: A Channel; Scan List: Priority Channel 1 and 2 | the cell and the two frequencies beside it name a channel that the export of Channel has, and no member of this line has the same three |
| "if it names a line of list Channel that is there but is none of the members ..." | the cells of the same | the same. With `--boxes` the cell counts as showing what is named |
| "if it names a line that is there but is no member, in list Channel, and the file has another number than 0 ..." | Zone: B Channel | the same, and no channel with this name and these frequencies is on line 1, for which the file has 0 |
| "if it names a line that is missing in front of the first one, in list Channel, and no member is there" | Zone: B Channel | the record names the channel that was chosen; its line is in front of all that are there; and the cell with the members is empty |
| "if it has `Person Call` and Hot Key: Call Object ... names a line that is there with `All Call` in "Call Type" or a line that is missing ..." and the others of this kind | Hot Key: Digi Call Type | the cell has this type. For a contact that is there: every contact with the name in the cell has a type that the words name. For a missing one as in the table before |
| "if Hot Key: Digi Call Type has the code 3 and the code in ... isn't one of those given" | Hot Key: Content | the export has `All Call` in column 8 and another number than 0 in column 9 |
| "if ... `Inch System`) and the number ... isn't 0: the window shows the number as it is, like the export, until ..." | GPS Roaming: Radius | the unit as said above, and the cell isn't 0 |
| "in line 4001, unless it has A; or it has B and X is C ...: no picture of these two lines shows another case", "unless it is A or B: ...", "unless it names a line that is there or a line, while the whole list is empty ...", the same for 4002 | 19 fields of the window Channel | the cells of the line show a case that is none of those after "unless": for each of them the value, or one of the settings beside it, is another one. For Digital Encryption, Custom Scrambler and TX Interrupt no export has the value, so nothing shows it |

**The words of the fourth candidate**

"Another contact with 16777215" stands here for these four, which the words put together in different ways: the All Call with 16777215 in Contact/Talk Groups is on a line with another number; two or more All Calls of Contact/Talk Groups have it; a contact of Contact/Talk Groups with it is no All Call; no contact of Contact/Talk Groups has it, but another one of Digital Contact List.

| condition in the layout | fields | what has to show it |
|---|---|---|
| "if it has A or B and it is an All Call and (*another contact with 16777215*): no picture shows it" | Call Alert in both lists of contacts | the exported line has `All Call`, and A or B in Call Alert; and one of the cases that the words name is there in the exports of the two lists |
| "if it has `All Call` and (...)", "if it has any number and it is an All Call and (...)" | Call Type and TG/DMR ID in both lists | the exported line has `All Call`, and one of the cases that the words name is there |
| "if it has `Private Call` or `Group Call` and export column "Radio ID" ... is 16777215: no picture shows it" | Call Type in both lists | both cells of the line |
| "if it has any number and (it is no All Call or ...) and export column "Radio ID" ... is 16777215" | TG/DMR ID in both lists | the cell has 16777215, and the line has another type than `All Call` or one of the cases is there |
| "... names a line that is there with `All Call` in "Call Type", while another contact of this list has the number 16777215 ..." | Hot Key: Digi Call Type | as in the table before. Besides, a contact on another line than the one that the key names has 16777215, whatever its type |
| "if the line of list DigitalContactList that it names has something else in column "Call Type" than `Private Call`: no sample has that" | Friend List: TG/DMR ID | the picture of the list has the friend with its number, and the export of Digital Contact List has another type on that line |
| "... and this is another line than 1 ..." | Zone: B Channel | as "the file has another number than 0" in the table before: it says the same in other words |
| "in line 4001, unless ...: No export has this box", the same for 4002 | Channel: Custom Scrambler, Digital Encryption, TX Interrupt | nothing: no export and no record of a sample has the value, as the words say themselves. It is never accepted |

`check-test.py` tries each condition of the layout that it is given: accepted with what shows it, refused as soon as a part of that is missing, and refused in other words. A wording that only an older layout has is named there and not tried.

**14 conditions of the third candidate, and the same 14 of the fourth, aren't only about the file, and this check has no way to prove them.** 11 are the ones of the next paragraph. The others: B Channel "... missing in front of the first one, ... unless the first member that is there is also the next one behind the line that is named", since nothing tells whether the missing channel was a member; and AES Digital Encryption and ARC4 Encryption Code "unless ... its "Encryption Key" is still there" and "... its "Encryption ID" is empty", since no export has that line of the table.

The 11 without a way: Aprs Alt Data of APRS in metres, for 189 numbers of feet. The record has the feet that were typed before the unit was changed. Until 2027-01-01 that was taken as proof, but no open sample supports it, and `asked4-a14-c` to `-f` show that the value can be told there. Then the columns with the members of Zone, Scan List and Receive Group Call List, where one of many names can be gone; and Startup Channel A and B "if the box with the zone names a line that is missing in front of the first one, and this box a member".

**Conditions that are never accepted**

| condition in the layout | why nothing outside the file can show it |
|---|---|
| "if the code ... isn't one of those given", "... has none of the codes ..." | it is about a code in the file, and names none. The export or the window has a text there and not the code. This holds too where the export has a text that no sample had before. Otherwise every value that the layout doesn't know would be excused by not knowing it |
| "if there is a control character ..." | no export and no picture of an open sample has one, so it isn't known what the CPS shows then |
| "is too large for 3 figures", "has more than 7 figures and is more than 1 off from the rounded one", "if one of the 1 bytes behind it ... isn't 0" | it is about the bytes in the file |

What a chosen contact of a hot key becomes when the contact is deleted is known: the CPS writes `Off` (`wanted-03-contact-a`). When a contact is inserted in front of it instead, the chosen one moves to another line and the key keeps the number of the line. If that line is empty then, the cell of the key is empty in the export and in the window, although the contact is still in the list (`third-edited-02` and four others, `anytone-rdt-d578uv-check-differences-5.md`, case 1). An earlier version of this text said that only an imported list can bring a hot key to a line that isn't there; that was wrong. **Nothing more is accepted because of this:** the first table asks that the exported list has no line with the name that was imported or chosen, and here it has one. So "unknown" is a wrong value there.

**By the code or the text that the condition names.** A condition is met if the export, the record or a picture shows the code or the text that it names; never by the decoder alone. If none of them shows it, the "unknown" is a wrong value. An example is DMR MODE: a condition may name "`DMO/simplex`" for the code 0, and the export has the code in column 45. With Simplex `Off` the window has another word for the same code, `Repeater`; that doesn't change it. A value that is accepted stays listed with its sample and counts as not solved, not as right.

The check as it was frozen the first time refused this, for a condition of Talk Around(Simplex) that the layout had then: in its first run over the first set it called 3 such values in main and 1 in each of the other two builds wrong (`random-02` line 2, `random-03` line 3, `random-22` line 2; `random-03` line 3). The reason was a mistake in the check. It compared the word that the window shows for the line with the name that the condition has behind the code. It was changed because of what the export shows and what the plan says, and was asked and confirmed before the second freeze. All other conditions in this table were looked at in the same way: in each of them the export has the very text that the condition names (Channel Type, Squelch Mode, Optional Signal, CTCSS/DCS Decode, Simplex, Call Type, Call Alert, Call Object, Digi Call Type), so nothing else changed.

### The stricter form for boxes: `--boxes`

Since 2027-01-01 every set is checked with it. Without the word the check is that of the third plan as it was frozen, in this point.

The conditions "if it names a line that doesn't exist" and the like were taken as shown if the record names the line that was chosen, and the export shows that it is gone. Measured over all open samples, the CPS often chooses another line itself then. So for the boxes and cells for which that happened in one sample at least, the record and the export together don't show the condition. `-unknown.md`, section 2, lists them with their numbers: 12 boxes without a column, Receive Group List and Priority Channel 2 in their windows, and eight columns.

| | "unknown" with `--boxes` |
|---|---|
| a picture of this sample shows the box empty | accepted |
| a picture shows a line that is there, or a choice such as `Off` or `VFO` | refused: the box may name just that |
| no picture of the box counts | refused, also if a rule tells what it would show |
| it has a column, and the cell with the name is empty; in Roaming Zone, column 2, one of the names | accepted. For the frequencies beside a name the name decides: they are empty for `Off` too |
| it has a column, and the cell has something else | refused |
| the reason is one of the conditions of lines 4001 and 4002 | not concerned: the cell shows what is named |
| everything else that was refused before | refused, and a wrong value as before |

It holds for a box as a whole, so also where the list is empty or nothing in it is offered. What is refused by this form alone isn't counted among the wrong values. The report lists it in a part of its own, with a number of its own, and the result is "not passed". In the list of differences it has words of its own too.

## Reasons for "not compared"

There are four, and no other (third plan, "Values with nothing to compare them with"). The report has the number for each field and each reason.

| reason | text |
|---|---|
| 1 | the record's window wasn't opened again, and the export has no column for the field |
| 2 | the field isn't in the window with the settings of this sample, and the export has no column for it |
| 3 | the field is greyed out and shows nothing, and the export has no column for it |
| 4 | the CPS has no window and no export for it |

What earlier versions of these rules left out for reasons of their own:

| earlier | what it was | now |
|---|---|---|
| N1, N2 (a field without a column), N4 (Name of an AM Air line), N5 (a 5Tone record that was used and not shown again), N7, N12, N17, N19 | the window wasn't opened again, and something in the record could have changed the field | reason 1. All of them are fields that no export has a column for: `check-test.py` looks at every value of every table that has a reason, and fails if its field has a column. For Name in AM Air the plan takes the column out; in the third set every line has its picture, so none is left |
| N2 (Radius of GPS Roaming, and the unit isn't known) | the export has a column | no reason fits: no source. Only in 69 samples `program-*` of each build, in which the frequency mode, the options, the extended functions or the model was changed, and in the files `tick-01-*-ok*`; nobody opened the window GPS/Ranging again there |
| N3, N11 (which of several lines with the same name; which missing line) and N9 (the order of the friends) | the name, the member and the friend are compared; the number of the line behind them is shown nowhere | reason 4, for `<field>, number of the line` and `Friend List: place` only. Evidence: these windows and exports have the name, and for members frequencies or IDs, but no line number: `Channel.CSV`, columns 12, 22 and 23, `Zone.CSV`, columns 2 to 4; the list of friends has no column for the order |
| N6 (a cell of an export with the name of a line of AM Air behind a gap) | | taken out by the plan, sign `P`, for all lines |
| N8 (nobody has read it) | | the check can't be finished |
| N10 (a key that was confirmed with an empty box) | the CPS shows a key nowhere | reason 4. Evidence: the boxes of the three keys are empty in every window opened again (plan, "The export hides or says something else") |
| N13 (a text that no open sample has), N14 (a combination that no picture shows), N18 (metres whose two factors differ), N20 (All Call behind a gap) | the export has a column | no reason fits: compared with the picture if there is one, otherwise no source |
| N15, N16 (no export; two pictures that differ) | | an error of the sample |

Reason 2 and reason 3 come from a picture: a field that two readings mark as `(not shown)`, or a greyed out drop-down that shows nothing. An empty box to type in looks the same whether it is greyed out or not, so it is compared as empty, which is stricter. A greyed out field that shows a text is compared with that text.

### What "no window" and "no export" rest on

That Channel VFO A and B have no window was wrong. Nobody had seen that there is none; it had only not been found. So here is every place of these rules that says such a thing, and what is known. "Seen" means that pictures or exports show it; "not found" means that nobody met a window for it, which is less.

| what is said | where it is used | what it rests on |
|---|---|---|
| A key that was confirmed with an empty box is shown nowhere (AES, Encryption Code, ARC4) | reason 4, the value `key` | Seen: these windows can be opened, and the box of the key is empty in every picture of them. `AESEncryptionCode.CSV` and `ARC4EncryptionCode.CSV` have a column for the key, and no line in any sample. Encryption Code has no export (list of the menu Export). Not found: another window that shows a key |
| Which of several lines with the same name a field means; which line that is missing now a member meant | reason 4, `<field>, number of the line` | Seen: the windows and the exports have the name, for members also frequencies or an ID, and no number of a line. Not looked at: a drop-down while its list is open, where one might see at which place the choice stands; no picture that counts is taken like that. The name, frequencies and ID are compared all the same |
| The order of the friends in the file | reason 4, `Friend List: place` | Seen: the window sorts by name (notes, number 18). Not found: another window or an export with the order. The friends themselves are compared |
| 5Tone, 2Tone and DTMF settings, Talk Alias, Alarm Setting, Optional Setting and Encryption Code have no export | reason 1, if the window wasn't opened again | Seen: the menu Export in the survey and `all.LST` have no such list. The windows can all be opened, and are in pictures |
| Fields of Channel, ScanList and other lists that "only the window has" | reason 1 | Seen: the first lines of the exports have no such column. `check-test.py` looks at every value with a reason and fails if its field has a column |
| Channel, column 28; ScanList, column 5; APRS, columns 44, 45, 56 and 63: no window shows them | they aren't left out: the cells are compared with the export | Seen: none of the pictures of these windows has a field for them, and the survey read the windows with all boxes of Tool > Options ticked. If a window did show one of them, the check would lose nothing |
| Radius if the unit isn't seen, `All Call` behind a gap, a number in the table 2Tone, Decode that isn't in view, and the other cases without a rule below | no source | They have a window. In these samples it wasn't opened again, or the page wasn't photographed. None of them is called "no window" |
| 5Tone information, APRS, GPS Roaming, Hot Key and Quick Call always have the same number of lines | the number is compared | Seen in every export; third plan, "What can't be had" |
| Device Information shows model, band and version, which can't be changed | no field is expected for it; a first picture of a window that these rules don't know is an error of the sample | The survey opened it. No open sample has a picture of it that counts |
| Tool, Default Channel Information, is the channel window with the values for new channels | no value is taken from it. The samples `program-default-channel-*` used it, and it didn't change the file (first plan) | The survey opened it |
| Set, Set Initialization "opened no window that could be seen" (survey) | not used: no step of a sample goes there | Not found only: the same kind of sentence as that for Channel VFO. No value of the check rests on it |

It was also looked for in the exports: 4001 and 4002 of the channels are the only lines that every export has, that nobody has entered, and that no picture shows. The others that are always there, line 1 of the channels and of AM Air and the lines of the tables with a fixed number of lines, are in pictures.

## Fields that have a rule of their own

The third plan has a table for the window Channel ("Other fields of the window Channel that show something else than the export") and one for Talk Around(Simplex). They are rules like any other: used where no picture is, listed as told by a rule, and only for a case that pictures of open samples show. Every rule is divided into cases, and `anytone-rdt-d578uv-expect-rules.json` has for each case the number of pictures that show it, of all open samples of the three builds. It is made with `expect.py table ... --learn` for each set and `expect.py rules`. **A case is used if at least two pictures show it and none contradicts it.** One picture is no rule. `check-test.py` counts them again and fails if a number is another one.

| field | the window shows |
|---|---|
| Channel: Talk Around(Simplex) (columns 31, 25) | ticked if Talk Around(Simplex) is `On` and Reverse is `Off`; not ticked in the three other cases. Channel type, frequencies and tones don't matter (third plan). In the output the cells of both columns are compared with the export by themselves |
| Channel: Band Width (columns 6, 4) | the cell for A-Analog; `12.5K` for the three other types |
| Channel: Optional Signal (columns 15, 4) | the cell for A-Analog and D-Digital; `Off` for A+D TX A and D+A TX D |
| Channel: Squelch Mode (column 14) | the cell if the window has what it needs, otherwise `Carrier`. `CTCSS/DCS` needs a tone, `Optional Signal` a signal, the two with both names need both. The signal is what the window shows as Optional Signal. The tone is column 7 (CTCSS/DCS Decode), with Reverse `On` column 8 (Encode); it is there if the cell isn't `Off` |
| Channel: Radio ID (column 12) | the cell; no rule for an empty one if the list has radio IDs |
| Channel: Color Code (columns 20, 45) | the cell; `0` for 15 with DMR MODE 2 or 3 |
| Channel: DMR MODE (columns 45, 36) | 0: `DMO/simplex` with Simplex `On`, `Repeater` with `Off`; 1: `Repeater`; 2: `DCDM/Double Slot`; 3: `DCDM TS split` |
| Channel: DTMF ID, 2Tone ID, 5Tone ID (columns 16, 17, 18), 2TONE Decode (column 34) | the number of the cell if the list has this line; an empty box if the list is empty; 2TONE Decode also the first line for 0. No rule for another line that isn't there, see below |
| Channel: R5toneBot, R5ToneEot (columns 47, 48) | the code on the line after the number of the cell; the first line that has a code if that one is empty; `customize` for 100, and if 5Tone Encode is empty |
| Channel: Decode Tone, Encode Tone (columns 7, 8) | with `Off` there is no box; the text is `Off` |
| Channel: AES Digital Encryption, ARC4 Encryption Code | no column has them. The window shows the number on the chosen line, the export the number of the line (notes, number 5). The line has to be one with that number. `Off` can also be a line of ARC4 whose number is `Off` |
| Contact/Talk Groups: Call Alert (column 4), Digital Contact List 1: Call Alert (column 9) | the cell for `Private Call` and for `None`; otherwise `None` |
| Digital Contact List 1: Call Type, TG/DMR ID (columns 8, 1) | the cell; no rule for `All Call` if the export lacks a line with a smaller number, see below, or if 16777215 is on another line, see "With the samples `late-*` and `allcall-*`". TG/DMR ID: no rule for `All Call` with another number than 16777215 |
| Contact/Talk Groups: Call Type, TG/DMR ID (columns 3, 1) | the cell; no rule for `All Call` if 16777215 is on another line, see "With the samples `late-*` and `allcall-*`". TG/DMR ID: no rule for `All Call` with another number than 16777215 |
| Zone: B Channel (columns 8, 2, 3) | the cell if it names a member; if it is empty and the zone has members, the first member. No rule for a channel that is no member, see below |
| GPS Roaming: Zone (column 1) | the name of zone n + 1, since this column counts from 0; an empty box if there is no such zone |
| GPS Roaming: Radius (column 10) | the cell in metres; with Distance Unit `Inch System` feet: divided by 0.3048 and rounded half up. The pictures in feet lie between 3.2808394 (`random-17-56`) and 3.2808418 (`random-10-56`) feet to a metre, so the foot of the standards and the usual figure 3.28084 both fit. Where the two figures 3.28084 and 3.2808398, or the foot of 0.3048 m, give different numbers there is no rule; these are 88 numbers of metres up to 30000. Before any tab of Optional Setting was opened the window shows metres, see "With the samples `asked5-*`" |
| Hot Key: Digi Call Type (columns 8, 4) | the cell; `Off` for a call whose Call Object is `Off`. No rule if Call Object is empty or a contact of another type |
| Hot Key: Content (column 9) | `Off` for 0; the text of line n of Prefabricated SMS with `Hot Text`, of the state information with `State Information`. No rule for a line that isn't there |
| AM Air: Name (column 3) | the picture. In open samples whose line wasn't opened again: the export up to its first byte 0, if no line in front is missing and no line of the list was edited; otherwise reason 1 |
| 5Tone Setting: Information ID NO. | isn't compared; it tells which of the 16 records the fields below it show (plan: "It isn't a setting itself") |
| 5Tone information | the picture for each record that was shown; the baseline for one that no step used; reason 1 for one that was used and not shown again |
| 2Tone decode | a line is what the picture shows, also an empty cell for a missing second tone |
| Power-on: Power-on Display | 14 boxes with one letter each. An empty box in front of a filled one is a space, empty ones behind the last letter are nothing |
| Channel, column 28; ScanList, column 5; APRS, column 63 | the export; the layout may say "unknown" ("always") |

**Records that were copied and inserted.** What the export and the window have is expected, also for channels whose contact is gone afterwards: columns 9 to 11 are empty then. The window shows the contact on a button beside the label Contact, for which the decoder has no field; the script reads it from each picture of a channel and compares it with column 9. A greyed out button is only looked at for whether it has a text.

**Channel VFO A and B**, lines 4001 and 4002, have a window like every channel (departures, section 26, which corrects section 24). "A rule may say what the window shows, and only if pictures of open samples show that rule" (third plan). When the third set was checked no open sample showed one. Now 35 pictures do: two each of `asked5-3-a` to `-i`, `-vfo-a` and `-vfo-b`, two each of `asked4-a1-a` to `-d`, and five of the third set (`third-edited-04-first-043`, `third-edited-06-first-043`, `third-long-03-first-021`, `third-random-09-first-131`, `third-random-24-first-134`). Pictures of other channels aren't taken as proof for these two lines.

- **A field of these lines gets its value by the rule for other channels if their own pictures show it: with two different values of this field at least, and no picture against it.** Fields aren't put together to reach two values. That is so for all 45 fields that the export has a column for. Reverse was the last one: 8 of the 35 pictures have a tick, in lines 4001 and 4002 of `asked5-3-c`, `-3-d`, `-vfo-a` and `-vfo-b`, 27 have none, and each agrees with its export.
- `expect.py` writes `vfo-windows.tsv` with each table: field, line, picture, and whether it shows what the rule says. `expect.py vfo RULES.json OUT ...` counts them into the part "lines 4001 and 4002" of `anytone-rdt-d578uv-expect-rules.json`, with the names of the pictures, how many different values they show, and the pictures against the rule. `check-test.py` counts again and fails if anything is different, or if one picture is against a rule that is used.
- If a first picture shows the window, what it shows is expected, as for any other channel, whatever the rule says.
- Values that the rule tells are listed by themselves in the report ("as in any other channel"). None of these windows, with a picture or without, helps a field to its two different values.
- For the 13 fields that no export has a column for it is reason 1.
- "Unknown" is accepted under the conditions of the tables above, and counts as not solved.

The cases, and the pictures that show them. The other fields show the cell in other words; their case is "as the cell of the export", and each has at least two pictures too, unless it is named here as one without.

| field | case | pictures | one of them |
|---|---|---|---|
| AM Air: Name | the name of the export, up to its first byte 0: no line in front is missing, and no line was edited | 364 | `random-03-48` |
| Channel: 2TONE Decode | 0: the first line | 1,235 | `pair-01-a-0` |
| Channel: 2TONE Decode | a line that is there | 14 | `single-channel-2TONE_Decode-a-0` |
| Channel: 2TONE Decode | the list is empty: nothing | 1,927 | `program-only-ok-channel-new-0` |
| Channel: 2Tone ID | a line that is there | 2,501 | `pair-01-a-0` |
| Channel: 2Tone ID | the list is empty: nothing | 711 | `program-only-ok-channel-new-0` |
| Channel: 5Tone ID | a line that is there | 2,501 | `pair-01-a-0` |
| Channel: 5Tone ID | the list is empty: nothing | 711 | `program-only-ok-channel-new-0` |
| Channel: Band Width | A+D TX A, 12.5K | 341 | `pair-02-a-0` |
| Channel: Band Width | A+D TX A, 25K | 140 | `rehearsal3-edited-01-first-030` |
| Channel: Band Width | A-Analog | 949 | `pair-01-a-0` |
| Channel: Band Width | D+A TX D, 12.5K | 307 | `pair-03-a-0` |
| Channel: Band Width | D+A TX D, 25K | 174 | `rehearsal3-edited-01-first-026` |
| Channel: Band Width | D-Digital, 12.5K | 1,127 | `pair-01-b-0` |
| Channel: Band Width | D-Digital, 25K | 174 | `rehearsal3-edited-01-first-025` |
| Channel: Color Code | 15 with DMR MODE 2 | 4 | `rehearsal3-random-01-first-130` |
| Channel: Color Code | 15 with DMR MODE 3 | 8 | `rehearsal3-edited-01-first-030` |
| Channel: DMR MODE | 0 with Simplex Off | 153 | `program-only-ok-channel-new-0` |
| Channel: DMR MODE | 0 with Simplex On | 1,876 | `pair-01-a-0` |
| Channel: DMR MODE | 1 with Simplex Off | 752 | `edited-02-12` |
| Channel: DMR MODE | 2 with Simplex On | 194 | `pair-04-a-0` |
| Channel: DMR MODE | 3 with Simplex On | 237 | `pair-06-a-0` |
| Channel: DTMF ID | a line that is there | 2,398 | `pair-01-a-0` |
| Channel: DTMF ID | the list is empty: nothing | 814 | `program-only-ok-channel-new-0` |
| Channel: Optional Signal | A+D TX A, 2Tone | 80 | `rehearsal3-edited-02-first-030` |
| Channel: Optional Signal | A+D TX A, 5Tone | 75 | `rehearsal3-edited-01-first-031` |
| Channel: Optional Signal | A+D TX A, DTMF | 76 | `rehearsal3-edited-01-first-030` |
| Channel: Optional Signal | A+D TX A, Off | 250 | `pair-02-a-0` |
| Channel: Optional Signal | A-Analog | 949 | `pair-01-a-0` |
| Channel: Optional Signal | D+A TX D, 2Tone | 74 | `rehearsal3-edited-02-first-028` |
| Channel: Optional Signal | D+A TX D, 5Tone | 78 | `rehearsal3-edited-02-first-024` |
| Channel: Optional Signal | D+A TX D, DTMF | 83 | `rehearsal3-edited-01-first-026` |
| Channel: Optional Signal | D+A TX D, Off | 246 | `pair-03-a-0` |
| Channel: Optional Signal | D-Digital | 1,301 | `pair-01-b-0` |
| Channel: R5ToneEot | 100 | 6 | `single-channel-R5ToneEot-b-0` |
| Channel: R5ToneEot | a line that is there | 2,303 | `pair-01-a-0` |
| Channel: R5ToneEot | an empty line: the first line that has a code | 192 | `wanted-08-alias-35` |
| Channel: R5ToneEot | the list is empty: customize | 711 | `program-only-ok-channel-new-0` |
| Channel: R5toneBot | 100 | 7 | `single-channel-R5toneBot-b-0` |
| Channel: R5toneBot | a line that is there | 2,300 | `pair-01-a-0` |
| Channel: R5toneBot | an empty line: the first line that has a code | 194 | `wanted-08-alias-35` |
| Channel: R5toneBot | the list is empty: customize | 711 | `program-only-ok-channel-new-0` |
| Channel: Squelch Mode | A+D TX A, CTC/DCS&Optional Signal, with a tone in Decode (Reverse Off), without a signal | 18 | `rehearsal3-edited-02-first-023` |
| Channel: Squelch Mode | A+D TX A, CTC/DCS&Optional Signal, with a tone in Encode (Reverse On), without a signal | 15 | `rehearsal3-long-01-first-007` |
| Channel: Squelch Mode | A+D TX A, CTC/DCS&Optional Signal, without a tone in Decode (Reverse Off), without a signal | 17 | `wanted3-02-ad12-encode-first-008` |
| Channel: Squelch Mode | A+D TX A, CTC/DCS&Optional Signal, without a tone in Encode (Reverse On), without a signal | 8 | `wanted3-02-ad25-reverse-first-008` |
| Channel: Squelch Mode | A+D TX A, CTC/DCS\|Optional Signal, with a tone in Decode (Reverse Off), without a signal | 18 | `rehearsal3-edited-01-first-038` |
| Channel: Squelch Mode | A+D TX A, CTC/DCS\|Optional Signal, with a tone in Encode (Reverse On), without a signal | 21 | `rehearsal3-edited-02-first-030` |
| Channel: Squelch Mode | A+D TX A, CTC/DCS\|Optional Signal, without a tone in Decode (Reverse Off), without a signal | 16 | `wanted3-02-ad12-encode-first-010` |
| Channel: Squelch Mode | A+D TX A, CTC/DCS\|Optional Signal, without a tone in Encode (Reverse On), without a signal | 10 | `rehearsal3-long-02-first-011` |
| Channel: Squelch Mode | A+D TX A, CTCSS/DCS, with a tone in Decode (Reverse Off), without a signal | 33 | `random-03-30` |
| Channel: Squelch Mode | A+D TX A, CTCSS/DCS, with a tone in Encode (Reverse On), without a signal | 23 | `random-01-32` |
| Channel: Squelch Mode | A+D TX A, CTCSS/DCS, without a tone in Decode (Reverse Off), without a signal | 17 | `rehearsal3-edited-02-first-037` |
| Channel: Squelch Mode | A+D TX A, CTCSS/DCS, without a tone in Encode (Reverse On), without a signal | 10 | `rehearsal3-edited-01-first-031` |
| Channel: Squelch Mode | A+D TX A, Carrier, with a tone in Decode (Reverse Off), without a signal | 33 | `edited-03-12` |
| Channel: Squelch Mode | A+D TX A, Carrier, with a tone in Encode (Reverse On), without a signal | 20 | `random-02-30` |
| Channel: Squelch Mode | A+D TX A, Carrier, without a tone in Decode (Reverse Off), without a signal | 136 | `pair-02-a-0` |
| Channel: Squelch Mode | A+D TX A, Carrier, without a tone in Encode (Reverse On), without a signal | 19 | `random-08-32` |
| Channel: Squelch Mode | A+D TX A, Optional Signal, with a tone in Decode (Reverse Off), without a signal | 19 | `edited-04-12` |
| Channel: Squelch Mode | A+D TX A, Optional Signal, with a tone in Encode (Reverse On), without a signal | 22 | `rehearsal3-edited-02-first-033` |
| Channel: Squelch Mode | A+D TX A, Optional Signal, without a tone in Decode (Reverse Off), without a signal | 17 | `rehearsal3-edited-02-first-034` |
| Channel: Squelch Mode | A+D TX A, Optional Signal, without a tone in Encode (Reverse On), without a signal | 9 | `rehearsal3-random-02-first-119` |
| Channel: Squelch Mode | A-Analog, CTC/DCS&Optional Signal, with a tone in Decode (Reverse Off), with a signal | 16 | `random-05-31` |
| Channel: Squelch Mode | A-Analog, CTC/DCS&Optional Signal, with a tone in Decode (Reverse Off), without a signal | 4 | `wanted3-02-an12-encode-first-009` |
| Channel: Squelch Mode | A-Analog, CTC/DCS&Optional Signal, with a tone in Encode (Reverse On), with a signal | 24 | `random-19-31` |
| Channel: Squelch Mode | A-Analog, CTC/DCS&Optional Signal, with a tone in Encode (Reverse On), without a signal | 5 | `edited-07-12` |
| Channel: Squelch Mode | A-Analog, CTC/DCS&Optional Signal, without a tone in Decode (Reverse Off), with a signal | 11 | `rehearsal3-long-01-first-021` |
| Channel: Squelch Mode | A-Analog, CTC/DCS&Optional Signal, without a tone in Decode (Reverse Off), without a signal | 4 | `wanted3-02-an12-encode-first-008` |
| Channel: Squelch Mode | A-Analog, CTC/DCS&Optional Signal, without a tone in Encode (Reverse On), with a signal | 6 | `wanted3-02-an25-reverse-first-018` |
| Channel: Squelch Mode | A-Analog, CTC/DCS&Optional Signal, without a tone in Encode (Reverse On), without a signal | 2 | `wanted3-02-an25-reverse-first-008` |
| Channel: Squelch Mode | A-Analog, CTC/DCS\|Optional Signal, with a tone in Decode (Reverse Off), with a signal | 32 | `edited-06-1` |
| Channel: Squelch Mode | A-Analog, CTC/DCS\|Optional Signal, with a tone in Decode (Reverse Off), without a signal | 4 | `wanted3-02-an12-encode-first-011` |
| Channel: Squelch Mode | A-Analog, CTC/DCS\|Optional Signal, with a tone in Encode (Reverse On), with a signal | 19 | `random-11-31` |
| Channel: Squelch Mode | A-Analog, CTC/DCS\|Optional Signal, with a tone in Encode (Reverse On), without a signal | 5 | `rehearsal3-long-02-first-018` |
| Channel: Squelch Mode | A-Analog, CTC/DCS\|Optional Signal, without a tone in Decode (Reverse Off), with a signal | 14 | `rehearsal3-edited-02-first-042` |
| Channel: Squelch Mode | A-Analog, CTC/DCS\|Optional Signal, without a tone in Decode (Reverse Off), without a signal | 4 | `wanted3-02-an12-encode-first-010` |
| Channel: Squelch Mode | A-Analog, CTC/DCS\|Optional Signal, without a tone in Encode (Reverse On), with a signal | 7 | `rehearsal3-random-01-first-124` |
| Channel: Squelch Mode | A-Analog, CTC/DCS\|Optional Signal, without a tone in Encode (Reverse On), without a signal | 2 | `wanted3-02-an25-reverse-first-010` |
| Channel: Squelch Mode | A-Analog, CTCSS/DCS, with a tone in Decode (Reverse Off), with a signal | 113 | `pair-21-a-0` |
| Channel: Squelch Mode | A-Analog, CTCSS/DCS, with a tone in Decode (Reverse Off), without a signal | 114 | `pair-17-a-0` |
| Channel: Squelch Mode | A-Analog, CTCSS/DCS, with a tone in Encode (Reverse On), with a signal | 22 | `edited-08-1` |
| Channel: Squelch Mode | A-Analog, CTCSS/DCS, with a tone in Encode (Reverse On), without a signal | 26 | `pair-19-a-0` |
| Channel: Squelch Mode | A-Analog, CTCSS/DCS, without a tone in Decode (Reverse Off), with a signal | 12 | `wanted3-02-an12-encode-first-014` |
| Channel: Squelch Mode | A-Analog, CTCSS/DCS, without a tone in Decode (Reverse Off), without a signal | 8 | `tick-07-look-018-0` |
| Channel: Squelch Mode | A-Analog, CTCSS/DCS, without a tone in Encode (Reverse On), with a signal | 7 | `rehearsal3-edited-01-first-036` |
| Channel: Squelch Mode | A-Analog, CTCSS/DCS, without a tone in Encode (Reverse On), without a signal | 2 | `wanted3-02-an25-reverse-first-004` |
| Channel: Squelch Mode | A-Analog, Carrier, with a tone in Decode (Reverse Off), with a signal | 35 | `random-03-31` |
| Channel: Squelch Mode | A-Analog, Carrier, with a tone in Decode (Reverse Off), without a signal | 38 | `pair-20-a-then-b-0` |
| Channel: Squelch Mode | A-Analog, Carrier, with a tone in Encode (Reverse On), with a signal | 20 | `random-06-31` |
| Channel: Squelch Mode | A-Analog, Carrier, with a tone in Encode (Reverse On), without a signal | 6 | `wanted-08-b-36` |
| Channel: Squelch Mode | A-Analog, Carrier, without a tone in Decode (Reverse Off), with a signal | 78 | `random-06-32` |
| Channel: Squelch Mode | A-Analog, Carrier, without a tone in Decode (Reverse Off), without a signal | 172 | `pair-01-a-0` |
| Channel: Squelch Mode | A-Analog, Carrier, without a tone in Encode (Reverse On), with a signal | 11 | `random-05-30` |
| Channel: Squelch Mode | A-Analog, Carrier, without a tone in Encode (Reverse On), without a signal | 31 | `single-channel-Reverse-a-0` |
| Channel: Squelch Mode | A-Analog, Optional Signal, with a tone in Decode (Reverse Off), with a signal | 25 | `random-01-31` |
| Channel: Squelch Mode | A-Analog, Optional Signal, with a tone in Decode (Reverse Off), without a signal | 6 | `rehearsal3-edited-02-first-029` |
| Channel: Squelch Mode | A-Analog, Optional Signal, with a tone in Encode (Reverse On), with a signal | 32 | `random-07-31` |
| Channel: Squelch Mode | A-Analog, Optional Signal, with a tone in Encode (Reverse On), without a signal | 5 | `rehearsal3-edited-01-first-024` |
| Channel: Squelch Mode | A-Analog, Optional Signal, without a tone in Decode (Reverse Off), with a signal | 13 | `wanted3-02-an12-encode-first-016` |
| Channel: Squelch Mode | A-Analog, Optional Signal, without a tone in Decode (Reverse Off), without a signal | 4 | `wanted3-02-an12-encode-first-006` |
| Channel: Squelch Mode | A-Analog, Optional Signal, without a tone in Encode (Reverse On), with a signal | 8 | `wanted-08-c-36` |
| Channel: Squelch Mode | A-Analog, Optional Signal, without a tone in Encode (Reverse On), without a signal | 2 | `wanted3-02-an25-reverse-first-006` |
| Channel: Squelch Mode | D+A TX D, CTC/DCS&Optional Signal, with a tone in Decode (Reverse Off), without a signal | 17 | `rehearsal3-edited-02-first-028` |
| Channel: Squelch Mode | D+A TX D, CTC/DCS&Optional Signal, with a tone in Encode (Reverse On), without a signal | 18 | `rehearsal3-edited-02-first-038` |
| Channel: Squelch Mode | D+A TX D, CTC/DCS&Optional Signal, without a tone in Decode (Reverse Off), without a signal | 17 | `rehearsal3-long-01-first-008` |
| Channel: Squelch Mode | D+A TX D, CTC/DCS&Optional Signal, without a tone in Encode (Reverse On), without a signal | 10 | `rehearsal3-long-01-first-014` |
| Channel: Squelch Mode | D+A TX D, CTC/DCS\|Optional Signal, with a tone in Decode (Reverse Off), without a signal | 18 | `rehearsal3-long-02-first-012` |
| Channel: Squelch Mode | D+A TX D, CTC/DCS\|Optional Signal, with a tone in Encode (Reverse On), without a signal | 21 | `rehearsal3-long-01-first-003` |
| Channel: Squelch Mode | D+A TX D, CTC/DCS\|Optional Signal, without a tone in Decode (Reverse Off), without a signal | 16 | `rehearsal3-long-02-first-005` |
| Channel: Squelch Mode | D+A TX D, CTC/DCS\|Optional Signal, without a tone in Encode (Reverse On), without a signal | 8 | `wanted3-02-da12-reverse-first-010` |
| Channel: Squelch Mode | D+A TX D, CTCSS/DCS, with a tone in Decode (Reverse Off), without a signal | 23 | `random-15-32` |
| Channel: Squelch Mode | D+A TX D, CTCSS/DCS, with a tone in Encode (Reverse On), without a signal | 26 | `edited-08-12` |
| Channel: Squelch Mode | D+A TX D, CTCSS/DCS, without a tone in Decode (Reverse Off), without a signal | 16 | `wanted3-02-da12-plain-first-004` |
| Channel: Squelch Mode | D+A TX D, CTCSS/DCS, without a tone in Encode (Reverse On), without a signal | 10 | `rehearsal3-random-01-first-125` |
| Channel: Squelch Mode | D+A TX D, Carrier, with a tone in Decode (Reverse Off), without a signal | 36 | `edited-06-12` |
| Channel: Squelch Mode | D+A TX D, Carrier, with a tone in Encode (Reverse On), without a signal | 19 | `edited-10-12` |
| Channel: Squelch Mode | D+A TX D, Carrier, without a tone in Decode (Reverse Off), without a signal | 147 | `pair-03-a-0` |
| Channel: Squelch Mode | D+A TX D, Carrier, without a tone in Encode (Reverse On), without a signal | 17 | `tick-07-look-010-0` |
| Channel: Squelch Mode | D+A TX D, Optional Signal, with a tone in Decode (Reverse Off), without a signal | 16 | `rehearsal3-long-02-first-017` |
| Channel: Squelch Mode | D+A TX D, Optional Signal, with a tone in Encode (Reverse On), without a signal | 21 | `rehearsal3-edited-01-first-026` |
| Channel: Squelch Mode | D+A TX D, Optional Signal, without a tone in Decode (Reverse Off), without a signal | 17 | `rehearsal3-long-02-first-009` |
| Channel: Squelch Mode | D+A TX D, Optional Signal, without a tone in Encode (Reverse On), without a signal | 8 | `wanted3-02-da12-reverse-first-006` |
| Channel: Squelch Mode | D-Digital, CTC/DCS&Optional Signal, with a tone in Decode (Reverse Off), with a signal | 28 | `random-13-30` |
| Channel: Squelch Mode | D-Digital, CTC/DCS&Optional Signal, with a tone in Decode (Reverse Off), without a signal | 4 | `wanted3-02-di12-plain-first-009` |
| Channel: Squelch Mode | D-Digital, CTC/DCS&Optional Signal, with a tone in Encode (Reverse On), with a signal | 11 | `edited-11-12` |
| Channel: Squelch Mode | D-Digital, CTC/DCS&Optional Signal, with a tone in Encode (Reverse On), without a signal | 6 | `random-20-30` |
| Channel: Squelch Mode | D-Digital, CTC/DCS&Optional Signal, without a tone in Decode (Reverse Off), with a signal | 16 | `rehearsal3-edited-02-first-036` |
| Channel: Squelch Mode | D-Digital, CTC/DCS&Optional Signal, without a tone in Decode (Reverse Off), without a signal | 4 | `wanted3-02-di12-plain-first-008` |
| Channel: Squelch Mode | D-Digital, CTC/DCS&Optional Signal, without a tone in Encode (Reverse On), with a signal | 8 | `rehearsal3-edited-01-first-033` |
| Channel: Squelch Mode | D-Digital, CTC/DCS&Optional Signal, without a tone in Encode (Reverse On), without a signal | 2 | `wanted3-02-di12-reverse-first-008` |
| Channel: Squelch Mode | D-Digital, CTC/DCS\|Optional Signal, with a tone in Decode (Reverse Off), with a signal | 18 | `random-24-30` |
| Channel: Squelch Mode | D-Digital, CTC/DCS\|Optional Signal, with a tone in Decode (Reverse Off), without a signal | 7 | `random-06-30` |
| Channel: Squelch Mode | D-Digital, CTC/DCS\|Optional Signal, with a tone in Encode (Reverse On), with a signal | 16 | `random-04-32` |
| Channel: Squelch Mode | D-Digital, CTC/DCS\|Optional Signal, with a tone in Encode (Reverse On), without a signal | 6 | `rehearsal3-edited-01-first-022` |
| Channel: Squelch Mode | D-Digital, CTC/DCS\|Optional Signal, without a tone in Decode (Reverse Off), with a signal | 9 | `wanted3-02-di12-plain-first-020` |
| Channel: Squelch Mode | D-Digital, CTC/DCS\|Optional Signal, without a tone in Decode (Reverse Off), without a signal | 4 | `wanted3-02-di12-plain-first-010` |
| Channel: Squelch Mode | D-Digital, CTC/DCS\|Optional Signal, without a tone in Encode (Reverse On), with a signal | 6 | `wanted3-02-di12-reverse-first-020` |
| Channel: Squelch Mode | D-Digital, CTC/DCS\|Optional Signal, without a tone in Encode (Reverse On), without a signal | 2 | `wanted3-02-di12-reverse-first-010` |
| Channel: Squelch Mode | D-Digital, CTCSS/DCS, with a tone in Decode (Reverse Off), with a signal | 17 | `edited-02-12` |
| Channel: Squelch Mode | D-Digital, CTCSS/DCS, with a tone in Decode (Reverse Off), without a signal | 8 | `random-11-32` |
| Channel: Squelch Mode | D-Digital, CTCSS/DCS, with a tone in Encode (Reverse On), with a signal | 16 | `rehearsal3-edited-02-first-027` |
| Channel: Squelch Mode | D-Digital, CTCSS/DCS, with a tone in Encode (Reverse On), without a signal | 5 | `rehearsal3-long-01-first-004` |
| Channel: Squelch Mode | D-Digital, CTCSS/DCS, without a tone in Decode (Reverse Off), with a signal | 13 | `rehearsal3-long-01-first-019` |
| Channel: Squelch Mode | D-Digital, CTCSS/DCS, without a tone in Decode (Reverse Off), without a signal | 4 | `wanted3-02-di12-plain-first-004` |
| Channel: Squelch Mode | D-Digital, CTCSS/DCS, without a tone in Encode (Reverse On), with a signal | 7 | `rehearsal3-long-02-first-002` |
| Channel: Squelch Mode | D-Digital, CTCSS/DCS, without a tone in Encode (Reverse On), without a signal | 2 | `wanted3-02-di12-reverse-first-004` |
| Channel: Squelch Mode | D-Digital, Carrier, with a tone in Decode (Reverse Off), with a signal | 15 | `rehearsal3-edited-01-first-025` |
| Channel: Squelch Mode | D-Digital, Carrier, with a tone in Decode (Reverse Off), without a signal | 19 | `tick-01-d-look-007-0` |
| Channel: Squelch Mode | D-Digital, Carrier, with a tone in Encode (Reverse On), with a signal | 16 | `rehearsal3-edited-01-first-009` |
| Channel: Squelch Mode | D-Digital, Carrier, with a tone in Encode (Reverse On), without a signal | 8 | `random-19-30` |
| Channel: Squelch Mode | D-Digital, Carrier, without a tone in Decode (Reverse Off), with a signal | 11 | `wanted3-02-di12-plain-first-012` |
| Channel: Squelch Mode | D-Digital, Carrier, without a tone in Decode (Reverse Off), without a signal | 923 | `pair-01-b-0` |
| Channel: Squelch Mode | D-Digital, Carrier, without a tone in Encode (Reverse On), with a signal | 6 | `wanted3-02-di12-reverse-first-012` |
| Channel: Squelch Mode | D-Digital, Carrier, without a tone in Encode (Reverse On), without a signal | 11 | `tick-07-look-004-0` |
| Channel: Squelch Mode | D-Digital, Optional Signal, with a tone in Decode (Reverse Off), with a signal | 26 | `wanted-08-amateur-35` |
| Channel: Squelch Mode | D-Digital, Optional Signal, with a tone in Decode (Reverse Off), without a signal | 4 | `wanted3-02-di12-plain-first-007` |
| Channel: Squelch Mode | D-Digital, Optional Signal, with a tone in Encode (Reverse On), with a signal | 10 | `rehearsal3-long-02-first-021` |
| Channel: Squelch Mode | D-Digital, Optional Signal, with a tone in Encode (Reverse On), without a signal | 4 | `wanted3-02-di12-random-first-006` |
| Channel: Squelch Mode | D-Digital, Optional Signal, without a tone in Decode (Reverse Off), with a signal | 15 | `wanted3-02-di12-plain-first-016` |
| Channel: Squelch Mode | D-Digital, Optional Signal, without a tone in Decode (Reverse Off), without a signal | 4 | `wanted3-02-di12-plain-first-006` |
| Channel: Squelch Mode | D-Digital, Optional Signal, without a tone in Encode (Reverse On), with a signal | 8 | `rehearsal3-edited-01-first-039` |
| Channel: Squelch Mode | D-Digital, Optional Signal, without a tone in Encode (Reverse On), without a signal | 2 | `wanted3-02-di12-reverse-first-006` |
| Channel: Talk Around(Simplex) | Talk Around(Simplex) Off, Reverse Off | 1,868 | `pair-01-a-0` |
| Channel: Talk Around(Simplex) | Talk Around(Simplex) Off, Reverse On | 544 | `pair-19-a-0` |
| Channel: Talk Around(Simplex) | Talk Around(Simplex) On, Reverse Off | 633 | `pair-12-a-0` |
| Channel: Talk Around(Simplex) | Talk Around(Simplex) On, Reverse On | 165 | `rehearsal3-edited-01-first-023` |
| Contact/Talk Groups: Call Alert | Group Call, Online Alert | 44 | `edited-08-3` |
| Digital Contact List 1: Call Alert | All Call, Online Alert | 12 | `edited-02-0` |
| Digital Contact List 1: Call Alert | Group Call, Online Alert | 40 | `random-11-71` |
| GPS Roaming: Radius | feet | 105 | `random-07-54` |
| GPS Roaming: Radius | metres | 412 | `edited-08-8` |
| GPS Roaming: Zone | a zone that is not there: nothing | 47 | `random-11-56` |
| GPS Roaming: Zone | a zone that is there | 470 | `edited-08-8` |
| Hot Key: Content | 0 | 3,549 | `random-03-table-0` |
| Hot Key: Content | Hot Text | 14 | `cell-hotkey-content-2-40-1-table-0` |
| Hot Key: Content | State Information | 13 | `cell-hotkey-content-4-40-1-table-0` |
| Hot Key: Digi Call Type | Group Call without a Call Object | 2 | `wanted-03-contact-a-keys-0` |
| Zone: B Channel | an empty cell: the first member | 12 | `wanted2-02-a-after-01` |

Fields as the cell of the export without two pictures: none.

### Cases without a rule

The table is as it was before `asked4-*`. These samples have pictures for four of its cases now: `All Call` behind a missing line (`a11-c`, `a11-d`, `a12-a`, `-c` to `-e`: `All Call` and `16777215`), Radius (`a14-a`, `-b`: metres divided by 0.3048 in all 12 pictures), R5toneBot and R5ToneEot with an empty 5Tone Encode (`a5-e`, `-f`: `customize`), and B Channel (the samples of `a3`: the first member that is there). None was made a rule, since no plan says so yet. They are in `plan-4-remarks.md` and `-unknown.md`.

| case | why |
|---|---|
| `All Call` in Digital Contact List 1, and the export lacks a line with a smaller number: Call Type and TG/DMR ID | Three pictures show it, one sample in each build (`edited-02-0`): `Group Call` and an empty box, though the export has `All Call` and an ID. **Since `late-*` and `allcall-*` the cause is known, and it isn't the missing line,** see "With the samples `late-*` and `allcall-*`". The case stays without a rule, since the plan has none. The lists of the third set have gaps, so this will occur there. It does in the rehearsal, in `rehearsal3-long-02`, line 10861, whose window wasn't opened again. If the format names this condition as unknown before the check, and the export of the sample shows it, the "unknown" is accepted under exactly this condition and counts as not solved. If the decoder gives a value, that value has no source, and the check isn't passed. The cells of the export are compared in any case |
| Radius in feet, and the two factors give different numbers | 88 of the numbers up to 30000, the smallest is 12500; no picture shows one of them |
| DMR MODE 1 with Simplex `On`, 2 or 3 with `Off` | no open sample has it |
| R5toneBot, R5ToneEot with a number other than 0, and the list 5Tone, Encode is empty | no picture shows the box then; for 0 pictures do |
| B Channel of a zone with members, whose cell is empty, if the first member hasn't the lowest number | pictures show the first member only where it has the lowest number of all |
| a Content of Hot Key with a line that isn't there | no picture shows it |
| Call Alert `Ring` or `Online Reminder` for a contact that isn't `Private Call`; in Contact/Talk Groups also `All Call` with `Online Alert` | pictures show only `Online Alert`, as `None`. `All Call` with `Ring` is in open samples: `long-030017`, `long-065003`, `long-066007`, `wanted-17-import`, all without a picture of that line |
| DTMF ID, 2Tone ID, 5Tone ID, 2TONE Decode with a line that isn't there, though the list has others | no open sample has it |
| 2Tone, Decode: a line that was set and that no picture that counts shows | A picture has room for 12 of the 16 lines. The second page is a first picture of its own (`next page`). `rehearsal3-edited-01`, `-random-01` and `-random-02` were made again with it, and now every line of the table has a source in all six samples of the rehearsal. A line that is set and that still no page shows whole stays without a source |
| B Channel of a zone, and the cell names a channel that is none of the members | 14 pictures in `asked4-a3-b-1`, `-c-1`, `-c-2`, `-d`, `-g`, `-a9-c` and `-d` show the first member, or nothing if no member is there. No plan has a rule |
| A Channel of a zone, Priority Channel 1 and 2 of a scan list, and the cell is empty | pictures of `asked4-*` show another channel, or `Off`. No plan has a rule |
| Hot Key, `Person Call` or `All Call` without a Call Object | no open sample has it |
| a text in a cell that none of these rules covers | |

## Fields that may have one value only

"A field counts as checked only if at least two different values of it were compared, for each build by itself" (third plan, "Pass rule"). For these it can happen that all samples of a build have the same value. Then every value of the field is compared, and a wrong one is a wrong value, but the field isn't among those that the claim calls checked. The report names them with the reason "only one value". What is said here comes from open samples: the first set, which has as many samples of each build as a held-back set, or about so, and the rehearsal.

| field | why | seen in |
|---|---|---|
| number of records of 5Tone information, APRS, GPS Roaming, Hot Key and Quick Call; the place of the one record of APRS | tables with a fixed number of lines (third plan, "What can't be had") | every sample |
| Other: Language | the list has one choice (third plan, "What can't be had"). If the format says "unknown" for it, that is the reason in the report | every sample |
| APRS, columns 44, 45 and 56 (`APRS TG`, `Call Type`, `Transmission Frequency [MHz]`) | no window shows them, and they keep the value of a new codeplug. Another value comes only by an import, as in `wanted-19-b`, `-c-1`, `-c-2` and `-d` (third plan, "What can't be had") | all samples of the first set in all builds, and the rehearsal |
| Channel, column 28; ScanList, column 5; APRS, column 63 | the same, and no open sample at all has a second value. If the format says "unknown" for them, that is the reason in the report | every sample |
| Channel, column 34 (2TONE Decode) | The CPS offers the field only if Optional Signal is `2Tone`. The steps of the first set ask for it in 80 channels of the main build and 23 of each other build, those of the rehearsal in 9, and each time the record has it under `passed_over`. The cell is 0 in every sample. Other values are only in `single-channel-2TONE_Decode-a`, `-b` and `sweep-needed-2-*`. For 0 the window shows the first line of the table 2Tone, Decode, so the field of the window can have two values although the column has one | all samples of the first set in all builds, and the rehearsal |
| Channel: AES Digital Encryption, and column 29 (Digital Encryption) | the CPS offers AES Digital Encryption only with the right kind of encryption, and the records have it mostly under `passed_over`: 77 of 80 times in the main build of the first set, always in its second and control build (23 times each) and in the rehearsal (9 times) | the second and the control build of the first set, and the rehearsal. In the main build of the first set both had two values |
| Frequency Mode | only `random-06`, `-12`, `-18` and `-24` change the mode, and these are samples of the main build | the second and the control build of the first set |
| AM/FM: AM VFO/MEM; Auto repeater: Auto Roaming Start Condition | chance: a list of two choices, and 12 samples. AM VFO/MEM was passed over in 4 of 6 cases, Auto Roaming Start Condition got the same choice all 6 times | the second and the control build of the first set |
| Hot Key: Content, and its columns HotKey_HotKey 9 and HotKey_QuickCall 2 | the first set has no step in these tables. The rehearsal has such steps, and several values | all builds of the first set |

The rehearsal has 56 fields with one value, most of them by chance: six samples are few for ticks and short lists. The first set has 13 in the main build and 20 in each other build, all of them in the table above. In the samples with fewer files, those of the second and the control build, more fields can end like this by chance. No list made before the samples can be complete there; the report of each build is what counts.

These don't count either, for another reason: AM Air, column 3 (sign `P`); `Friend List: place` and `<field>, number of the line` (reason 4); and every field that the format names as unknown in all files.

## Long lists

Every line and every cell of a list is compared, up to 500,000 lines (third plan, "Long lists"); no selection is made. A line that was deleted leaves its number empty: the numbers of the output have to be those of the export. The table stores a list as the export has it, and the windows' fields of a line as "column n"; only lines that a rule of its own or a picture changes are stored by themselves. The check reads the output of the decoder line by line and holds a long list in a file, so its memory doesn't grow with the output. Samples with long lists are done one at a time. The report names at most 1000 places for each kind of difference; all are counted, and all are in the file of the values that differ. Of the different values of a field, up to 1000 are counted.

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
| Band Width | 6 | see "Fields that have a rule of their own" |
| Decode Tone | 7 | the same text |
| Encode Tone | 8 | the same text |
| Radio ID | 12 | the same text |
| Busy Lock/TX Permit | 13 | the same text |
| Squelch Mode | 14 | see "Fields that have a rule of their own" |
| Optional Signal | 15 | see "Fields that have a rule of their own" |
| DTMF ID | 16 | see "Fields that have a rule of their own" |
| 2Tone ID | 17 | see "Fields that have a rule of their own" |
| 5Tone ID | 18 | see "Fields that have a rule of their own" |
| PTT ID | 19 | the same text |
| Color Code | 20 | see "Fields that have a rule of their own" |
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
| Call Type | 3 | the same text; for `All Call` see "Fields that have a rule of their own" |
| Call Alert | 4 | see "Fields that have a rule of their own" |

**DigitalContactList**, fields `Digital Contact List 1: ...`

| field | column | how the window says it |
|---|---|---|
| TG/DMR ID | 1 | see "Fields that have a rule of their own" |
| Repeater Number | 2 | the same text |
| Name | 3 | the same text |
| City | 4 | the same text |
| State/Prov | 5 | the same text |
| Country | 6 | the same text |
| Remarks | 7 | the same text |
| Call Type | 8 | see "Fields that have a rule of their own" |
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
| APRS Symbol Table | 52 | the same text; no source if it has `_` or a control character |
| APRS Map Icon | 53 | the same text; no source if it has `_` or a control character |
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

A picture of the line counts more than these tables. The cell itself is compared in every case.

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

### Twice, independently

"Pictures are read twice, independently, and compared. Where the readings differ the picture is looked at a third time, still without the file and the decoder" (third plan, "The table of expected values"). The sentence has no limit, so it holds for **every value that the table takes from a picture**, in the third set and in the rehearsal; section 9 of the departures, which had a limit, isn't among those that hold.

1. The script is the first reading.
2. The second one is made by somebody else, or by a program that somebody else writes, from the pictures, the form and `anytone-rdt-d578uv-reading.md` alone.
3. Where both say the same, the value counts. Where they differ, or where one of them can't read it, a third look decides: it has to say the same as one of the two. If it says something else, the value is still open. If neither the script nor the second reader can read a value, one third look is only one reading; then two others are needed, as two tables with `--reading`.

A line that is empty in the second table isn't read yet (exit code 4). "Can't be read" is written down as such (exit code 1). As long as one value is open the table isn't finished: the check refuses it, and with `--unfinished` it goes on, but can't pass. "The picture can't be read isn't among them: then the check can't be finished, and it isn't passed".

The command lines:

```
expect.py table FOLDER OUT --untouched UNTOUCHED.json --build main --count 44
expect.py table FOLDER OUT --untouched UNTOUCHED.json --build main --count 44 --reading SECOND.tsv
expect.py table FOLDER OUT --untouched UNTOUCHED.json --build main --count 44 --reading SECOND.tsv --third THIRD.tsv
```

How a value is written down is in `anytone-rdt-d578uv-reading.md`, the same for the second reader and for the third look. When two readings are compared, these are the same:

- Texts that differ only in spaces at their ends, since nobody can see them.
- A text and the part of it that has room in its place, if the reading says so with `(cut)`: the part has to be there letter by letter, at the end that is seen, and has to fill the place but for one letter. So `(cut)` is right also if the last letter that is seen is whole, and a letter of which only a part is seen may be in the reading or not. A cell of the tab Hot Key shows only the first line of a text that is broken at a space; that line is the whole text there.
- In a box with several lines, the letters of each line have to be equal; whether there is a space where a line ends, nobody sees.
- `(not shown)` for the box of a tone, if the window has no box there because the choice beside it is `Off`.

`(edge)` isn't among them. It is one of the proposals and counts only in a table that was made with `--proposal edge`; without it a reading with this mark is a difference.

Everything else is a difference, also `(empty)` and `(greyed)`.

A reading has the SHA-256 of its picture. If that is another one than that of the picture in the folder, the line isn't used and is listed; the builds have pictures with the same names. Every build has its own form, its own pictures and its own readings.

**The older open samples** were read once, by the script; what it couldn't read was read by eye, twice for the first set. That is enough for them, as before, and the report says so.

### Spaces

Nobody can see a space at the end of a text. Texts in the middle of a box stand a little further to one side then; the script measures that for the fields without an export that can hold any text (AM Air: Name, GPS Template Text, 5Tone Information Function Name). For a text that others read, the spaces at its ends are taken from the text that the record says the box had, if both are otherwise equal. If the record has none, the text counts as read.
