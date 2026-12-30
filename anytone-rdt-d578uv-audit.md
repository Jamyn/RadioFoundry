<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 The RadioFoundry Authors -->

# AnyTone AT-D578UV `.rdt`: audit of the evidence and the claim

The files are named without their common beginning `anytone-rdt-d578uv-` here. "Section" means a section of `deviations.md`. `audit.py` has the auditor's own comparison and tests, `audit.txt` its output; "part" means a part of that program. Where this text says "supposed", it is an inference and wasn't seen.

## Result

**The claim holds with conditions.** For the held-back samples of the second set, the frozen decoder gives what the CPS gave back. This was reproduced byte for byte, and confirmed by a comparison of the exports, keys and pictures that takes nothing from `expect.py` or `check.py`. No value of the decoder was found that contradicts the export of the CPS.

**But "0 wrong" depends on one rule, and three sentences of the claim, or what they rest on, aren't right:**

1. The check passes only because of section 18. With the picture of the opened window as judge, as section 16 has it, two values would be wrong and the check wouldn't be passed (finding 1).
2. The reason given for "no held-back sample has an inserted record" is wrong: one sample has an insertion that took effect (finding 2).
3. The layout says "unknown" outright in four places, not in two (finding 3).
4. The two pictures that were set aside show line 1, not line 30 (finding 4).

Nothing was found that makes the layout or the decoder unfit for use. What has to change is the text of the claim, and how the box of finding 1 is settled.

## Findings, the most serious first

### 1. The check passes only because two pictures were set aside, and what they show has a pattern

- **Seen:** for Talk Around(Simplex) in `fresh-random-14` and `fresh-random-20`, file and export agree with each other, and the picture of the window that was opened again shows the box otherwise. The plan compares with "export, or window read again"; section 16 makes the picture the judge for a field of a window. If the picture counts, each of the two samples has one wrong value (part `talk`). One is enough for "not passed". By section 18 the value of the picture before OK is expected instead.
- **Seen:** these cases aren't spread at random. They only come up in one of the two states of the field; in all samples of the main build, 73 channels in that state were opened again. Where the receive and the transmit frequency are more than 47.4 MHz apart, 4 of 8 pictures differ from the export. Where they aren't, none of 65 does. All 3 that are far apart and of one certain channel type differ; of the 5 far apart of other types, 1 does (part `talk`).
- **Seen:** an earlier round of the derivation had a condition with such a distance, and it was taken out because it "hung on these two pictures only" (`derivation.md`, section 13). The second set has two more such pictures. The limit of 47.4 MHz here is the one of that round, not one found anew.
- **Supposed:** the CPS does something with this box that depends on the two frequencies, and perhaps on the type. The claim's "because the record shows that the field changed before the picture was taken" is an inference too. What the record has is that the field stands under `same`; that it changed follows only from comparing two pictures.
- **Means for the claim:** the value in the file and in the export is read rightly. What the *window* shows isn't settled for channels with frequencies that far apart. `layout.md` and `output.md` say that the box shows the value "whatever the other settings are" (the layout adds: as far as pictures show it); the held-back samples contradict this in both channels of that type that they have with frequencies so far apart.
- **In its favour:** section 18 was written before the second set was opened, according to the history, and the claim names the two samples. It doesn't say that the result would be "not passed" without that rule.
- **Would settle it:** a claim that says this; and new samples in which only the distance of the two frequencies and the channel type change, with the window opened again more than once.

### 2. A held-back sample has an insertion, and section 19 says that none has

- **Seen:** section 19: "the CPS inserts something only if a line of that list was cut or copied before in the same sample. No sample of the second set has such a case". `fresh-edited-01` has it: line 4 of Channel is cut, then Insert(Paste) is pressed on line 3. All 202 channels behind it, as far as they were imported and are exported, stand one line further down in the export (part `edits`). Section 19 also says this of the first set; `edited-05` has the same case.
- The line that was cut was empty. So no *record* was inserted, and the claim's sentence "no held-back sample has one" is true to the letter. An insertion was made all the same, and the decoder reads that file rightly.
- **Means for the claim:** nothing gets smaller. But the records of the held-back samples contradict a statement about them.
- **Would settle it:** a correction of section 19 and of the sentence in the claim that points to it.

### 3. What the layout calls "unknown" isn't told completely

- **Seen:** the claim says: "The layout says 'unknown' for Other: Language and for column 63 of the APRS export. For other fields it says so under a condition that it names." In `layout.md` the columns 28 of Channel and 5 of ScanList are "unknown" as well, without a condition, and `output.md` lists all four together as unknown "in every file".
- The table below that sentence has both columns with their numbers, so nobody is misled about how much is unsolved. The sentence is still wrong.
- **Seen:** section 15 and "What these departures change" promise that the claim names every field **and every condition**. The claim points to `layout.json` for the conditions, and doesn't name those of the 6 values under Squelch Mode, AM Air: Name and Call Alert, nor that of HotKey_HotKey, column 6.
- **Would settle it:** the right sentence, and the conditions of the cases that came up.

### 4. "Line 30" is the number of a picture

- **Seen:** the claim says "in `fresh-random-14` and `fresh-random-20`, line 30". The pictures are `fresh-random-14-30` and `fresh-random-20-30`. Their title and the record say line **1**. Whoever looks at line 30 finds nothing.

### 5. The number of compared values says more than the evidence has

- **Seen:** of what the table for the main build expects, 341,355 are cells of exports. 271,511 more are fields of lines that `expect.py` makes from the same line of the same export by a rule. Only 1,901 fields of lines come from a window of that line, and 14,596 are fields that are there once (part `check`; these are values expected, before the unknown ones are taken off).
- So about four tenths of the 661,444 are the same cells once more, in the words of the window. For lines whose window was opened again, `expect.py` also compares the rule with the picture, and found no difference. For all others the rule rests on open samples.
- **Seen, in its favour:** where windows were opened, the auditor's own comparison of pictures confirms the words of the decoder (see "What the auditor compared").
- **Means for the claim:** it holds, but "values compared" should say what they were compared with. The second and the control build add nothing to it: their files, exports and pictures are the same as 12 of the main build, which the claim says for the files.

### 6. The held-back samples cover a small part of what the layout describes

"For the values and numbers of records that were tried" has to be read as "tried in the held-back samples". That is much less than the open samples have:

| Seen in the second set, main build | What the layout has |
|---|---|
| 46 to 211 lines of Channel | 4,002 |
| at most 149 lines of Contact/Talk Groups | 10,000 |
| at most 57 lines of Digital Contact List | 20,000 |
| at most 12 lines of ScanList, 24 of Zone, 20 of ReceiveGroupCallList and RadioIDList | 250 |
| at most 1 friend | 6 |
| 2 frequency modes; all four samples with another mode have the same one | 14 |
| no key of Encryption Code with fewer than four digits, so the rule of section 10 was never used | |

- No list with a two-byte number of records needs its second byte. Large lists rest on open samples, for which the derivation was made.
- The claim names Frequency Mode as not checked in the second and the control build. It doesn't say that only one other mode was held back in the main build.
- A field counts as checked from two different values on. That is the plan's rule; it says little for a list of 256 choices.
- **Would settle it:** a table of these ranges next to the claim.

### 7. What the check can't see

A single wrong value was put into each field and column that the decoder gives, 890 of them. **Each one was noticed.** The other 4 are always unknown. These changes pass, though (part `check`):

| Change of the decoder's output, all 36 samples | Values changed |
|---|---|
| wrong values in the 13 fields of a channel and the 2 of a scan list that only the window has, on lines whose window wasn't opened again | 60,567 |
| `choice` is `null` everywhere | 180,881 |
| another `choice`, or another `list`, where a field names a line of a list | 27,127 each |
| `missing_line` has another number | 6,254 |
| `in_file` is left out | 18,729 |
| another header everywhere | 792 lists |
| another `signature`, an empty `unexplained`, a note that a constant byte differs | 36 samples |
| the record 101 of FM and AM Air (`not_exported`) is left out | 72 |

- The first row is in the claim (4,631 channels). The others aren't, and `output.md` promises these keys to a reader of the output. "Read rightly ... for the fields that the held-back check compared" is right to the letter, but nobody can see from the claim that these keys weren't compared.
- What the check takes from what it checks: the conditions for "unknown" come from `layout.json`. It demands that exports, records or pictures show that a condition is met, except for the four places that are always unknown. A decoder that says "unknown" everywhere for the lines' fields is noticed.
- The frozen test of the check shows that damaged tables and files are noticed. It passes on all open samples, but those shaped the rules.

### 8. Eleven samples of the second set have other seeds than first drawn

- **Seen:** `held-back.py` has a table `AGAIN`: `fresh-random-02`, `-04`, `-05`, `-08`, `-09`, `-10`, `-20`, `-21`, `-22`, `fresh-edited-01` and `-11` were drawn a second or third time, because a long text or number also stood in an earlier sample. Sections 17 and 19 don't mention it; section 19 only says of one *number* that it was drawn again.
- It was in the script before the samples were made, and its aim is a stricter separation. No sign was found that seeds were chosen by a result.
- **Would settle it:** one sentence in the departures.

### 9. The layout, read by someone who has to write a reader

A reader was written from the tables of `layout.md` alone, without `layout.json` and `decode.py` (part `text`). It reads **all 36 held-back files of the main build to their last byte and gives 301,111 cells of 19 lists like the CPS, none otherwise.** It leaves out 14,184 cells: 4,979 of them are unknown, the others have rules in words that it wasn't taught. That is the best evidence for the text. What it stumbled over, and what following the fields to their samples showed:

- "Number of the line: n58 + 0, 2 bytes, **less 1**" doesn't say which way. It means that the file has the line number less 1. The first try read all lines one off.
- `RadioIDList` has four names in the header of the CPS; the decoder gives three. HotKey_HotKey gets one more, RoamingZone loses an empty one, and in Zone a space at the end is taken off. `output.md` says that headers "are given as they are".
- "**sure:** shown by samples that differ from each other in just this". For 8 fields the first two samples that the layout names are the same file, so they show nothing about it: AM/FM: AM VFO/MEM, AmOffset, FM Monitor and FM VFO/MEM; GPS/Ranging: GPS Roaming; Work Mode: VF/MR(A) and (B); Channel: Radio ID. For the 7 fields of HotKey_State and HotKey_HotKey it names "all exports of the list" and no sample. The other samples of these fields, and the held-back ones, do show them. The word is deserved, the reason given for it isn't.
- "Of the 552 fields 550 are sure" counts fields of windows. Four columns of exports are "likely" or "unknown" and aren't in that number.
- Digital Contact List 1: Call Type and TG/DMR ID are "sure" in their rows, without the known exception (`All Call` behind a missing line), which stands elsewhere.
- Lines 4001 and 4002 of Channel (Channel VFO A and B) have fields that no picture shows. The layout says so itself. The claim doesn't.
- Talk Around: see finding 1.

Nothing else was found that is said without a sample; where no sample shows a case, the text says so.

## The claim, sentence by sentence

| Sentence | Verdict | Evidence |
|---|---|---|
| Files saved by the three builds, for the model D578UV, with the options that were tried, are read rightly by the frozen decoder, for the fields that the check compared, and for the values and numbers of records that were tried | **holds with conditions**: "tried" has to mean the held-back samples (finding 6); Talk Around as a field of the window isn't settled (1); the keys of finding 7 aren't included | parts `exports`, `keys`, `eye`, `boxes`; the check run again |
| The held-back check ran once | can't be checked | someone's word. The history has one result |
| ... with the files of the tag `layout-frozen-2` | holds | the SHA-256 in the reports are those of the files of the tag |
| The table with samples, compared, wrong, unknown, not compared | holds; "0 wrong" by section 18 (1) | the three reports came out byte for byte the same |
| The 12 samples of the second and the control build are the same files as 12 of the main build | holds | part `record` |
| It is the second attempt, and what follows there | holds | history, `later.md`. That the first set wasn't checked before it was opened is someone's word |
| Open samples were added twice | holds | 89 and 17 samples in the tables |
| Decoder and rules were corrected with the same open samples; only the held-back samples speak for them | holds, with finding 5: for lines without a picture, the held-back samples speak for the cell, not for the rule | `check-differences*.md` |
| Encryption Code is filled up to four digits | holds; no held-back key needed it | part `keys` |
| A long key that is greyed out is expected as the window shows it | holds | parts `eye`, `boxes` |
| Where window and export differ, each is compared with its own part | holds where a window was opened; else a rule stands for the window (5) | part `check` |
| Two pictures were set aside, line 30, because the record shows that the field changed | **doesn't hold as written**: line 1 (4), and the reason is an inference (1) | the pictures, the records |
| One number of `fresh-random-03` was drawn again | holds; incomplete, see finding 8 | `held-back.py` |
| Not checked: the lists for all three builds and for the second and control build | holds, field by field | the reports |
| The layout says "unknown" for Other: Language and for column 63 of APRS; for other fields under a condition | **doesn't hold** (3) | `layout.md`, `output.md` |
| All 492 conditions are in `layout.json`, and in words in `output.md` | the number holds; the words were read, not compared one by one | counted |
| The table of unknown values | holds | the report, and part `exports` for the columns |
| Not compared: 13 fields for the other 4,631 channels, 2 fields of a scan list | holds; 60,567 of the 61,069 | the report |
| No held-back sample has an inserted record | holds to the letter; its reason doesn't (2) | part `edits` |
| Not claimed: ... | holds, and is what the plan demands | `plan.md` |

Compared with the plan: the claim is narrower than what the plan allows ("the fields in the coverage table"), as section 15 wants. The plan also calls the share of damaged places without an effect "part of the result". It is in `check-test.txt` (1.0 % and 9.0 % of 200 copies each) and not in the claim.

## The departures

| Section | Says what was done? | In the claim? |
|---|---|---|
| 1, 2, 3, 6, 7, 8 | yes, as far as files and records show; the numbers of samples are right | not needed |
| 5 | yes, but one number couldn't be found again: it says that 188 samples differed between the two runners of the first run; the signed tables of that run have 208 such rows, with 186 different names. All of them were made again or left out, and every row that counts now is the same on two runners, but for those under section 4 | not needed |
| 4 | yes: every row of the tables is in signed tables. For 14 rows of the first set, 8 of main and 3 of each other build, the signed tables show the SHA-256 of one runner only. That set is open now, so nothing follows for the claim | not needed |
| 9, 10, 13, 14, 15, 16, 17 | yes | yes; section 15 not fully (3) |
| 11, 12 | yes | yes |
| 18 | yes, openly | names the samples, not what follows (1), and the wrong line (4) |
| 19 | one sentence is wrong (2), and the eleven other seeds are missing (8) | yes |

Section 18 was committed in the same second as the corrected layout, the corrected `expect.py` and the tools for the second set. The history shows that it is about three hours older than the result of the second set, but not whether it came before the corrections. It says itself that it was decided after the differences in the first set were known.

## What was run

Every step used the scripts of the branch in a new folder. "Same" means byte for byte the same as on the branch.

| Step | Exit code | Result | SHA-256 |
|---|---|---|---|
| `SHA256SUMS` of what was received, 238,991 lines | 0 | all right | |
| `analyse.py`, all open samples | 0 | `layout.json` same | `2f09fa9590ebb42349c2d03c22944651d64cf40741e175670470bc9e49af93f0` |
| | | `layout.md` same | `b2f4d8b3a69769fb184589d58ac5307d1d7561afee834af98a1a3ab1b1be050d` |
| `expect.py table`, main | 0 | as published | `b900dc59713c2bc27b673fd4afeaf35b386106c9d010364a44dced665b48ab65` |
| `expect.py table`, second and control | 0, 0 | as published | `4e1ce55f730b52652f19df7be287b062c7abe8412540866ac7827583db4641a1` |
| `check.py`, main, second, control | 0, 0, 0 | three reports, same | main `3aa01091d21d133da6044af1cf9429f2783ed051848e8eb16c9d5a53ae543b16`, second and control `00cb034882459e1fdf23050bb87422a590ffb4074df2126036d3f25244fb48c4` |
| `check-test.py` | 0 | output same, no test failed | `9381cd4a37d94d575a55f3db878969350c2cfcc76cc2bcaa010a6581e9f72173` |
| `selftest.py` | 0 | output same, "passed" | `7bf67079c162b3a139d16582b05798a09a1cddc48aca5c2d7ce62f047d4da85f` |
| `controls.py` | 0 | output same | `333b7418b4b65d980044e24f9e12a73ddc26d099dc4d5cb76dd58f975774ed00` |
| `audit.py`, all parts, in three calls | 1, 1, 0 | 3, 2 and 0 differences: the header of RadioIDList in each build (finding 9), the insertion in both sets that were held back (finding 2) | `audit.py` `6ede7f1b01cf421295373059790a570b22e52833bce0c5285dc1d319aae1d8e3`, `audit.txt` `4be97a6c3f7fb4c658c0f670f12de93e0e2df08e5a38812f3903a4b03f6824e8` |

## What the auditor compared, and how it was chosen

The rule was written, and all values read by eye were written down, before any value that the decoder gives for the second set was looked at. The check had been run again by then; its reports have no values (SHA-256 of the rule `27210b505f903b68f770fe44390453ee29d5f80913f1cebb2315db8c63f4cc1c`, of the choice `1930bf44bdb1aa368f83096edfb3462f753c5104a461fd6e10fb401d069bb555`, of the readings `3a50b231381c2712a387fa9c0306c638e16fe97dbab64b3d2ca4a16f6bc3282c`; the readings hold values and aren't published).

- **Exports, nothing chosen:** all 24 lists of all 60 samples. Main build: 335,779 cells and 11,846 members the same, none otherwise, 5,576 cells unknown. The numbers of lines and their places too. Second and control: 108,876 cells and 4,632 members each. Two lists for keys are always exported empty.
- **Keys, nothing chosen:** every key typed in the main build, 238, and 61 in each of the other builds: the same.
- **Pictures by eye:** 63 pictures, at least one of each of the 46 kinds of windows, tabs and tables; for each kind the first in the order of a hash of its name, more for windows with many fields. 980 values are the same. 5 differ from the reading only in letters that look alike in that font. 1 name is cut off at the edge of its box and is the same up to there. 14 lines of the APRS filter were compared for the call sign and on or off. 1 value is unknown (Language). 1 picture shows the window of a line that isn't in the file, and the decoder has none.
- **All pictures by a program, nothing chosen:** 2,386 pictures of windows opened again, 21,189 pairs of a drawing and a text. A field agrees if it has a box of its own in which the same drawing always goes with the same text and another drawing with another text. 562 of 564 fields do, and all columns of the three kinds of tables inside windows. The two others: Talk Around (finding 1), and APRS Map Icon, where one sign is drawn below the visible part of its box. One text exchanged for another was noticed for 521 of 559 fields, so this method alone would overlook some mistakes, such as two fields exchanged that always differ. The readings by eye are there for that.

## The clean room: what rests on someone's word

What the evidence proves: the files are those of the tables; the tables of each run have the SHA-256 that the attestation text gives; all 11 tags and the 59 commits of the coordinator have a good signature by the key that was given; the 66 commits of the planner have none; plan and sources didn't change after their tag, nor the layout, decoder and check after theirs; no commit of the planner's branch ever held the layout or the decoder.

These points rest on the word of whoever carried the files and holds the key:

1. **Who had what.** The tests of the containers are texts that were put on the branch by the coordinator. They say what the container was like when the test ran, not that the role worked in it. For the bundles only one SHA-256 each is there, and none for the planner's four; the lists behind it aren't on the branch.
2. **There is no recorded test for the container of the check itself** (`checker-run`), nor for the coordinator, who isn't in one.
3. **Nobody opened the held-back samples early.** The key was in one hand all the time. The program that opens them asks for the public tag, but only if it is used. The second set existed before section 18 was written and before the second freeze.
4. **The check ran once,** and was not tried before on the second set.
5. **The first set wasn't read by the decoder** before it was opened.
6. **Nothing was passed on** between the roles beside the bundles: hints in tasks, questions and answers aren't on the branch.
7. **The planner didn't learn about the format** from `deviations.md`. The copy on its branch, when the second set was made, had the sections 1 to 12. Section 10 says a little about the format: that a key gives the same bytes with and without a zero in front.
8. **The derivation and the check are independent.** They worked from different texts, but their differences went back and forth as committed files, and both were corrected on the same samples.
9. **No role used what it knew before** about this or a related format. No container test can show that.
10. **The times of the commits.** A signature proves who, not when. The tables published before the check could be shown to be earlier only by the public server.
11. **The attestations.** The text on the branch is a copy of what a program said. It couldn't be asked again here.
12. **The files come from the CPS builds named.** The programs weren't there. What speaks for it: two runners made the same files, and exports, pictures and files agree in all places that were looked at.

## What couldn't be checked

- Anything that needs the CPS, a network or the encrypted archives: that the archives hold what the bundle holds, the attestations, the public tags.
- Whether the difference of finding 1 comes from the frequencies. Eight cases aren't enough, and the pictures only show the state after the script's steps.
- The 2,076 pictures before OK of the main build were only used where a finding needed them.
- The 492 conditions one by one, and `derivation.md` sentence by sentence.
- The values that only a window shows, on the 4,631 channels whose window nobody opened. Nobody can, from these files.
