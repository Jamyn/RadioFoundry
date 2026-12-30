<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 The RadioFoundry Authors -->

# AnyTone AT-D578UV `.rdt`: the plan of the third held-back set

The question is that of `anytone-rdt-d578uv-plan.md`, called "the first plan" here: how does the CPS keep a codeplug in a `.rdt` file, and is the written format right? This plan is about a third set of samples that are held back, and about the check that is made with it. It is committed before any sample of the set, or of its
rehearsal, is made, and isn't edited afterwards. A departure is written down with its reason before the result that it affects is known.

## Why there is a third set

- The first set wasn't checked. A script of the check stopped after the samples had been opened, so they were no longer held back. They count as open.
- The second set was checked, and by the first plan it isn't passed: in two pictures of windows that had been opened again, the tick of Talk Around(Simplex) was missing although the export had `On`. `anytone-rdt-d578uv-tick.md` says why: the script had pressed Tab twice before it took the pictures. The result stays "not passed".
  The second set counts as open.
- What passes or doesn't pass now is the third set alone. Nothing of the first two is counted again.

Whoever tells the result tells this too: it is the third set, what became of the first two, and which open samples were added in between.

## What is taken over from the first plan without a change

Named by the sections of the first plan:

- "Sources and roles", but for who writes what: see "Program and format" below.
- "What the samples are made with": the same three builds, machines, model, options and records. Frequency modes other than the new one are used as said below.
- "Baselines". Every sample of the set starts from `new`.
- "How a sample is made and accepted", points 1 to 7 and 9. Point 8, group `pair` on another day, was done and isn't repeated.
- "Pass rule of the held-back check": how the checker is tested first with changed tables, foreign tables and damaged files; that it has to pass on all open samples before; that the check runs once, on all samples of the set; exact text and exact number, no tolerance; number and places of records, and no more of them than expected;
  one wrong value means not passed; the numbers for each field.
- "What may be claimed", with the additions below.
- "Known exceptions", with the changes below.
- "Not covered", but for the length of the Digital Contact List.

## What holds again from the departures

The departures from the first plan don't carry over by themselves. These parts of `anytone-rdt-d578uv-deviations.md` hold for the third set:

- Section 3: the script waits as long as the CPS works. With long lists that can be more than an hour. Waiting enters nothing.
- Section 4: a sample that fails on one runner is made again on that one only, in a later run. It is accepted only if both files have the same SHA-256, and the table names both runs.
- Section 5: the CPS is started twice before each sample, with the baseline opened in between. No sample of this set uses Default Channel.
- Section 6: the lists of typed texts are emptied between samples. That was corrected long ago; every field in a record of this set was set by that sample.
- Section 10: the typed text of Encryption Key in Encryption Code is filled with zeros in front to four digits and compared exactly. The file doesn't record whether zeros were typed, and the claim says so.
- Of the second set: a number that the address book has already is drawn again by itself, since its window refuses it.

Section 9 is replaced by "Program and format". Sections 11 and 12 were about open samples that were added; "What may be claimed" names all that were.

## Program and format

What is checked is one decoder together with the written format from which it takes everything that is specific to the format. Both are finished, and their SHA-256 values are public, before the first sample of the set is opened by anyone. The first plan called this "the reader". Nothing is said here about any other program.

Whoever writes the format or the decoder doesn't read or run `anytone-rdt-d578uv-held-back-3.py`, and doesn't get a sample of the set, its record or its values before that. `anytone-rdt-d578uv-third.py` says how the samples are drawn and may be read; it has the seeds of the rehearsal, not those of the set.

## The samples

| Samples | Main build | Second and control build, each | What they are |
|---|---|---|---|
| `third-random-01` to `-24` | all 24 | 8: 02, 05, 08, 11, 14, 17, 20, 23 | a random valid value in every field of every window and in every table inside windows, on codeplugs with random numbers of records on random lines, with gaps between them |
| `third-edited-01` to `-12` | all 12 | 6: 02, 04, 06, 08, 10, 12 | the same kind of codeplug and 14 of its windows; saved, opened, and then edited: records deleted, cut and pasted, moved, copied to a far line, **copied and inserted** in Channel and in Contact/Talk Groups, and a channel changed |
| `third-long-01` to `-08` | all 8 | 3: 01, 03, 04 | a long Digital Contact List besides random lists of all other kinds; see below |

All seeds are new. No codeplug, no text of four or more signs with a letter in it and no number of six or more digits of a sample of the set comes up in an open sample or in one of the first two sets, but for fixed texts, for callsigns and DCS codes, of which there are too few, and for what stands in the lines of long contact lists. Those have so many
numbers that some of them are the same by chance; there, no whole line comes up twice. A test looks for this. If it finds something, the sample takes the next seed. The same goes for a set of samples in which a field has fewer than two values though the CPS lets it have more. These are the only two reasons to pass over a seed, both are decided from the
drawn values alone, before any file is made, and the script shows which samples it was.

What is made differently from the second set, and why:

| What | Reason |
|---|---|
| The lists have gaps between their records, also in the lists that had none in the second set, but for AM Air, whose lines the import closes up; there only the edits make gaps | records on random lines are the harder case. Behind a gap in AM Air the CPS loses names, so a gap in every sample would leave few names to compare |
| AM/FM Function is AM(A) or AM(B) in most samples, with AM VFO/MEM, AM Work Channel, AmOffset and Am SqLevel set while they can be used | they were greyed out in nearly every sample of the second set |
| Analog Alarm Time[s] is set together with Analog Emergency Alarm "Alarm" in at least half of the random samples, and Auto Shutdown to any of its times | the same. The time is greyed out with "Both" and with "Transpond+Background" |
| Auto Reset Time, Stop Code, the encode IDs, Information ID and Information Function Option of 5Tone and DTMF are random too, and three information records are set in each sample | they only ever had the one value that other fields need |
| Eight more keys of Hot Key make a digital call with "Hot Text" or "State Information" and a Content | too few values of Content |
| Twelve random samples have another frequency mode, the fourth, eighth or fourteenth of the list, four each; four of the eight that the other builds make | the mode changed too rarely, and never in some builds |
| "Off" isn't chosen by hand as Call Object of an analog key of Hot Key; the key has it by itself | after such a choice the CPS doesn't take a contact for the digital keys that follow, and Content can't be reached there |
| All lines of AM Air that the export has are opened again | the window is the judge of their names |
| Ten channels of each sample get one combination each of channel type, Band Width, Optional Signal, Squelch Mode and CTCSS/DCS Decode with or without a tone, and are opened again. The 24 random and the eight long samples together have all 320 combinations that the import can be given; the edited ones have ten each of the same | the window shows something else than the export for some of them, see below. Half of these channels have no tone in CTCSS/DCS Encode, since that is the one that counts with Reverse `On`. `wanted3-02-*` have all of them |
| Up to ten more channels of each sample are opened again: four with Talk Around(Simplex) and Reverse both `On`, three with only the first, two with only the second, one with neither, anywhere in the list, drawn from the export | only three channels were opened again before, always on lines 1 to 3 |
| Records are inserted by the menu of the list, in every edited sample. Channels whose contact stands behind the inserted one have no contact afterwards, in the window and in the export; that is what the CPS does, and the expected value | missing in the second set |
| The other two builds make eight random samples, not six | with six, fields with two choices are too often the same in all of them |

## Long lists

The open samples `long-*` have between 30,017 and 500,000 lines. Every line came back from the export as it was imported. 500,000 is the most that the CPS takes: of 500,001 lines it drops the last one and says nothing.

Eight samples of the set have a long list, with numbers of lines that no open sample has: two between 20,000 and 50,000, two between 50,000 and 100,000, two between 100,000 and 300,000, one between 300,000 and 490,000, and one that ends less than ten lines below the most. The numbers are in the script. What differs between them: DMR IDs in no
order, going up or going down; texts of all lengths, short, or full; cells that are empty in some of them; all call types and call alerts that the import takes, with one "All Call".

At least three of them are edited after they were saved and opened: six lines taken out, five changed, one added at the end, near the ends, on both sides of a boundary between two parts of the tree, and anywhere.

**Friends.** Each of the eight has eight friends in the Friend List: one near the beginning of the long list, one near its end and the others in equal parts between. Where the list is edited, one of them is taken out of the Friend List again and the contact of another one is deleted from the long list; the six lines taken out before are no friends. The Friend List is
opened again, and its first picture tells number, name, DMR ID and callsign of every friend. The random samples have friends too, in their short lists.

The lists are made on the runner from their seeds. The record has the seed, not the lines, and the export has all of them. **Every line and every cell is compared with the export**, not a selection. The windows of the first line, the last one and those entered by hand are opened again, and their pictures compared too. So are up to ten channels, and AM Air.

## Pictures of windows that are opened again

This is new, and it is what went wrong in the second set.

- Every window that the script opens again after the sample was saved and opened is photographed **at once**: before any key, any click and any comparison of the script. "At once" means as soon as the window is drawn: when two pictures in a row, a fifth of a second apart, are the same. The mouse pointer is only moved out of the way, onto the title of the
  window. **This picture is the one that counts for that window.**
- Where something isn't in view in a window that was just opened, only what brings it into view is done, and the next picture is taken at once after it and counts for what it shows new: the click on the name of a tab, the choice of the information record in 5Tone, the keys that move on inside a long table. In a long table the click into its first cell comes before its pages, so its first page counts by the picture before that click.
- Whatever the script does later in that window, such as Tab to move the focus, or copying texts, gives a picture of its own. It never replaces the first one.
- The record has a list of these pictures, `first_pictures`: the file, the title of the window, what it is, and what brought it up. Pictures are named `<sample>-first-<number>.png`.
- A picture that counts isn't set aside afterwards, for any reason. If it doesn't agree with the file, that is a wrong value.

## The box Talk Around(Simplex) in the window Channel

`anytone-rdt-d578uv-tick.md` has what was seen, in 11,750 readings without an exception. For the first picture of a window, before any key or click:

| Talk Around(Simplex) in the file | Reverse in the file | The box in the first picture |
|---|---|---|
| `On` | `Off` | ticked |
| `On` | `On` | not ticked |
| `Off` | `Off` | not ticked |
| `Off` | `On` | not ticked |

This holds for every channel type, for equal and for different frequencies, for channels from an import, set by hand or copied, and in all three builds.

The decoder gives both values from the file. Each is compared with its column in the export. From the two of them this table says how the box has to look, and that is compared with the first picture. **The picture is the judge.** A box that looks otherwise is a wrong value and the check isn't passed. No rule sets such a picture aside: not the frequencies, not the
focus, not the type of the channel. The box Reverse in the same picture is compared with the file as it is, also when it is greyed out.

The rule comes from open samples. If it is wrong, this check shows it.

## Other fields of the window Channel that show something else than the export

The import takes combinations that the window can't be given, and the window then shows something else than the export. Seen in all 2240 first pictures of channels in the open samples `wanted3-02-*`, and in 281 of the tries of this set, without an exception:

| Field | What the first picture shows |
|---|---|
| Band Width | as in the export for A-Analog; `12.5K`, greyed out, for the three other types |
| Optional Signal | as in the export for A-Analog and, greyed out, for D-Digital; `Off`, greyed out, for A+D TX A and D+A TX D |
| Squelch Mode | as in the export if the window has what it needs, otherwise `Carrier`. `CTCSS/DCS` needs a tone, `Optional Signal` a signal, the two with both names need both. The signal is the one that the window shows. The tone is that of CTCSS/DCS Decode, but with Reverse `On` that of CTCSS/DCS Encode, and then the one of Decode doesn't count. Greyed out for D-Digital |
| Color Code | as in the export, but `0` for 15 with DMR MODE 2 or 3 |
| R5toneBot, R5ToneEot | the code on the line after the number of the export: `3` for 2. If that line of 5Tone Encode is empty, the first line that has a code |

The decoder gives the values that the file has, and they are compared with the export. What the window shows follows from them by the rules of the written format, which has to have them before the check, and is compared with the first picture. **The picture is the judge here too**: where a window of the set shows something else than the rule says, that is a wrong value. No picture is set aside.
The same holds for any other field of which the written format says that the window shows it otherwise than the export.

## The table of expected values

- It is made from the exports, the first pictures and the records, **without the files, the format and the decoder**. Its SHA-256 is public before the check runs. The check runs once.
- Each value is compared with its own source: a cell of an export with the export, a field of a window with the first picture of that window. Where the two show different texts for the same thing, both are compared, each as it is.
- Name in AM Air: the export has a byte in it that isn't text, and behind a gap the name of another line. As in the first plan the window is the judge, and every line has its first picture. The cell of the export isn't compared for this column.
- Only if there is no picture of the window that was opened again, a rule may say what the window shows, and only if pictures of open samples show that rule. Such values are listed as told by a rule, with the rule.
- A field that is greyed out but shows a text is compared with the text that the window shows, whatever it is. So a long key that is greyed out by its short key isn't expected to be "Off". This replaces the line of the known exceptions that says it "then is Off".
- Encryption Key of AES and of Encryption Code, and Encryption ID of ARC4 can't be read again. For these three, and only for them, the typed text counts, by the first plan and section 10 of the departures.
- Pictures are read twice, independently, and compared. Where the readings differ the picture is looked at a third time, still without the file and the decoder.

### Values with nothing to compare them with

A value that the decoder gives and that no export and no picture shows is listed as **not compared**, with one of these reasons. The list is closed:

1. The record's window wasn't opened again, and the export has no column for the field.
2. The field isn't in the window with the settings of this sample, and the export has no column for it.
3. The field is greyed out and shows nothing, and the export has no column for it.
4. The CPS has no window and no export for it.

"The picture can't be read" isn't among them: then the check can't be finished, and it isn't passed. The report gives the number of values for each field and each reason. The list is part of the table of expected values, so it stands before the check runs.

### Unknown

"Unknown" is accepted only for a field, or a condition of a field, that the written format names before the check. A condition has to be shown by the export, the record or a picture of that sample, not by the decoder alone. It counts as not solved, isn't among the values that were read rightly, and the claim names it.

## Pass rule

As in the first plan, and not less strict in any point:

- Every sample of the set is read, with every value of the table of expected values, every record and every place, and there is **not one wrong value**.
- A crash, a missing answer or an "unknown" that the format didn't name before counts as a wrong value.
- No sample, field, picture or value is taken out after the table of expected values was made public.

Stricter than in the first plan:

- A field counts as checked only if at least two different values of it were compared, **for each build by itself** in what is claimed for that build. The first plan asks this for the set as a whole.
- Before the check, the checker also has to fail on three more tables, made from the rehearsal: one in which one box of Talk Around(Simplex) is turned over in a channel with Reverse `On`, one in which it is turned over in a channel with Reverse `Off`, and one in which one digit of one number in the last thousand lines of a long list is changed.
- The whole way, from the archives to the report, is gone once with the rehearsal before anyone opens a sample of the set. That is what stopped the first check.

If it isn't passed, the report says which fields and samples. This set is then open like the others.

## Rehearsal

Six open samples made the same way with seeds of their own, by the main build on two runners, after this plan is locked and before the set: `rehearsal3-random-01`, `-02`, `rehearsal3-edited-01`, `-02`, `rehearsal3-long-01`, `-02`, in archives `samples-rehearsal3-*`. They are open samples and nothing is claimed from them. If they show that this plan can't be done as it is
written, the work stops and the question is asked; the plan isn't changed without an answer.

## Coverage

Every field of the coverage table of the first plan is in the set, with at least two different values that are entered, in the main build and in what each of the other two builds makes. A test counts them in the steps. What the CPS then greys out or changes is only known afterwards, so the count that decides is that of the check.

What can't be had, and why:

| What | Reason |
|---|---|
| Two different numbers of records of the information records of 5Tone, APRS, GPS Roaming, Hot Key (24 keys) and Quick Call | They are tables with a fixed number of lines: 16, 1, 32, 24 and 4. The CPS has no way to add or remove a line, and always exports all of them. The number is compared, and has to be that one; what differs is which lines are in use |
| Language | the list has one choice |
| Call Type and TG/DMR ID of the object of a hot key, in the export | They don't follow the key, as the notes on `wanted-04` say. They are compared with the export as they are |
| The columns of the export of channels and APRS that no window shows | The import takes them, but it isn't known what they do. They keep the values of the import and are compared with the export |
| Default Channel, model D578UVII, options, extended functions | As in the first two sets: they don't change the file, or stay in the CPS and get into later samples. Open samples have them |
| Two values of Analog Alarm Time[s] and of the durations in the same sample | one greys out the other. They differ between samples |
| Inserted records in other lists than Channel and Contact/Talk Groups | those lists don't offer it |

"Not covered" of the first plan holds otherwise.

## Making the set

- After the rehearsal, and after a trial of the script with the rehearsal's samples, `anytone-rdt-d578uv-held-back-3.py` is committed and the set is made: every sample on two runners in opposite order, with the same SHA-256, by the steps of the first plan.
- Archives `samples-held-back-3-*`, for whoever makes the table of expected values and runs the check. Public are only the tables `anytone-rdt-d578uv-hashes-held-back-3-main.tsv`, `-second.tsv` and `-control.tsv`, with names, hashes and the result of the two runners.
- A sample that fails twice on a runner is made again there. It isn't replaced by another one. If the CPS can't make it at all, it is listed as failed, by name and without its values, before the check, and stays out of the claim.

## What may be claimed

If it passes: what the first plan says under "What may be claimed", for the fields that count as checked, and in these words besides: Digital Contact Lists up to the longest one in the set; keys of Encryption Code with four digits; the third set, after the first was opened without a check and the second wasn't passed; open samples were added
after the first round of the derivation (`wanted-*`, `wanted2-*`, `tick-*`, `long-*`, `wanted3-*`, `rehearsal3-*`).

For the second and the control build only the fields count that were checked with their own files.

Not claimed, besides what the first plan lists: that the second set was passed after all; anything about lists longer than those in the set; fields and conditions named as unknown; values listed as not compared; why the CPS shows a box otherwise than the file; what happens when someone presses OK in such a window.
