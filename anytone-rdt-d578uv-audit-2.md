<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 The RadioFoundry Authors -->

# AnyTone AT-D578UV `.rdt`: second audit, of what was added after the first one

The files are named without their common beginning `anytone-rdt-d578uv-` here. "Section" means a section of `deviations.md`. `audit-2.py` is the auditor's own program, `audit-2.txt` its output; "part" means a part of that program. "Supposed" marks an inference that wasn't seen. The state audited is commit 0957711; the first audit saw 21ae263.

## Result

1. **The reason for the four pictures is borne out.** The two rules of `tick.md` agree with every reading in the table of looks and with every older picture. In the four pictures themselves the focus is in Transmit Frequency, as the explanation needs it. Section 21 and `tick.md` claim hardly more than that (finding 4).
2. **The nine findings of the first audit are settled in the texts.** But the claim has a new gap: the plan allows its main sentence only if the check is passed, and the claim now says that it isn't (finding 1). And "two values differ" counts only windows that were opened (finding 2).
3. **`compare.txt` shows less than "the reader gives what the frozen decoder gives".** It shows that no difference was found in what RadioFoundry takes over, for every open file. Most fields of the decoder aren't taken over (finding 3).
4. **Nothing that was locked, frozen or published as a result has changed.**

No value was found that the frozen decoder reads otherwise than the export has it.

## Findings, the most serious first

### 1. The claim uses a sentence that the plan allows only after a passed check

- **Seen:** `plan.md`, "What may be claimed", has one sentence, "Files saved by the listed CPS builds ... are read rightly ...", and before it stands "If it passes:". Its pass rule says that after a wrong value "a new check needs new held-back samples with new seeds". `claim.md` says in its first section that the check is not passed, and in its second one makes the same sentence, narrower, without a word on this.
- **Seen:** no section of `deviations.md` says that a claim is made although the check isn't passed. Its last part, "What these departures change", says that nothing changes in what may be claimed, but for what it lists.
- **Means for the claim:** the evidence for the sentence is as good as before: all cells of the exports agree, and the two values have a reason that isn't the decoder's. But it isn't the claim that the plan provides for, and a reader can't see that.
- **Would settle it:** a departure, and a sentence in the claim, that say this openly: the plan has no sentence for a check that isn't passed; what the claim says is a weaker statement, and what it rests on. Or a third set of held-back samples, with a rule for this box that is locked before.

### 2. "Two values differ" is a number of opened windows. For 1,108 more lines the window is expected to differ

- **Seen:** by the second rule of `tick.md`, the box is never ticked if Reverse is `On` too. The 36 held-back samples of the main build have 1,108 lines of Channel with `On` in both. The decoder gives a tick for the window for all of them. The table of expected values has a tick for all of them too, by the rule from the export (part `both`). None of these windows was opened again. The second and the control build have 362 such lines each.
- **Supposed:** if these windows were opened, none would show the tick.
- **Means for the claim:** these 1,108 values are among the 271,511 "in the words of the window" and count as compared and right. Table and decoder have the same rule there, and the new samples show that it is wrong. For the file and the export nothing changes.
- **Seen, in its favour:** the claim takes the window out for Reverse, and `later.md` says that older samples have such channels and that none was opened. Neither says how many, or that they were counted as right.
- **Would settle it:** the number in the claim, beside "two values", and the word "opened": two of the windows that were *opened* differ. The same goes for "in the 12 samples of the second and of the control build nothing differs at all".

### 3. What `compare.txt` shows about the reader, and what it doesn't

Nothing is claimed about the reader on the branch. This is for whoever writes a claim later.

**It shows** (part `reader`): 7,544 files, 3,827 of them different, all opened. The bundle has just as many open files. 57 fields of RadioFoundry's editing model with 2,123,984 values, and 43 kinds of notes, none different. Of 7,184 damaged files, none with a fault. This is what `notes.md` says in its table. "No value differs" is right for the values that were compared.

**It doesn't show:**

- **That the reader reads every field.** `compare.txt` lists 797 places of the decoder's output. 103 are taken over, wholly or in part, and 177 are cells of the APRS export, treated as the fields of its window. 95 lead only to another note. 422 lead only to the note `cps_settings`, which every file gets. For those 422, nothing in the output shows that a wrong reading would be noticed.
- **That the conversion is right.** The decoder has no fields of the editing model, so the comparing script has to convert its output first (supposed: the script isn't in the bundle). Then the same author's rules are on both sides, for example for Talk Around with Reverse, for ranges and for what is cut. A mistake in such a rule doesn't show.
- **All channels.** Eight files have more than 1,024 channels; RadioFoundry keeps no more. 6,365 lines behind that limit aren't compared.
- **Anything about held-back samples.** None of the 36 is among the files. Of the 17 different files in `tick/`, 3 are.
- **What a damaged file would have given.** 3,010 of the 7,184 were refused without asking the decoder. 392 were refused although the decoder reads them, 156 of these by the limit of 255 letters. "Refuses them, or gives what the decoder gives" is true to the letter.
- **Which version was compared.** Neither `compare.txt` nor `tests.txt` has a SHA-256 of the reader. Supposed: it was the last one, since three of the last corrections (A, B and C) show in its results.

**In `notes.md` without an output in the bundle:** the 193 changes made on purpose that the tests notice, and the numbers of channels under `around_unclear` and `talkaround` (`compare.txt` counts files there). The tests are as told: 355 passed, 2 skipped, none failed.

**The reviews:** `notes.md` answers four. `reviews/` has six reports from three rounds, which fit the first, the second and the fourth. There is no report for the one that `notes.md` calls the third, whose points were the limit of 255 letters and the end of the 47.4 MHz rule. The later reports mention both. The corrections after the fourth weren't reviewed.

**Would settle it, before a claim:** the comparing scripts and the SHA-256 of the reader beside the output; a run over the 36 held-back samples and those in `tick/`, most of which the author didn't have; a review of the last corrections; and a sentence like "for the fields that RadioFoundry takes over", not "gives what the decoder gives".

### 4. Small things

- **`deviations.md`, "What these departures change"** still says that a picture is set aside "where the record shows that the field changed before the picture was taken". Section 20 says that this isn't recorded. The paragraph was edited after the audit, but this sentence was left.
- **"OK saves what the window shows then"** (section 21, `tick.md`) rests on five channels and 15 files after OK. All 15 bear it out. The text says it for every channel.
- **"Always if Reverse is `On` as well"** in the claim rests on 14 channels: all four types, two distances. No exception was seen.
- **What the values were compared with:** the four numbers in the claim add up to 629,363. The report has 661,444, and 5,618 unknown ones. The rest is mostly places of lines, members and numbers of records. The first audit left this out too.
- Section 5's "188 samples", which the first audit couldn't find again, stands as it was. Nothing depends on it.

## 1. Section 21 and `tick.md`

| Checked | Result |
|---|---|
| The two rules against the table of looks, with the settings taken from the exports and not from the table (part `looks`) | 11,750 readings, the number that `tick.md` gives. **None otherwise.** Both runners alike in all 1,304 pairs |
| Can the table tell other rules apart? | yes: each of nine other rules fails. "Only more than 47.4 MHz apart" is wrong for 1,596 readings, "on entering a frequency field" for 1,842, leaving out Reverse for 542, "not on leaving Correct Frequency[Hz]" for 12 |
| Windows in which the steps set fields | 102 looks that can't test the rules. `tick.md` doesn't count them either |
| The table against the signed ones, the hashes of three builds (part `signed`) | every look is in a signed table; every sample is signed as the same on two runners; the builds made the same files; `tick-01-a` to `-d` are the older files. The 208 looks that `tick.md` says were left out are in the signed table of their run and are the same as those made again |
| Pictures of `tick-01-c` and `tick-07` against the table (part `boxes`) | 440 pictures: tick and focus as in the table |
| **Older pictures of the main build, 73 channels** (part `older`) | all as the two rules say, with the numbers of section 21: 51 with the same frequency twice, 14 whose window opens on a tone, 4 with the focus still in Channel Name, and **the 4 that differ, all with the focus in Transmit Frequency**. None has Reverse `On` |
| Older pictures of the second and control build, 46 channels | all as the two rules say |
| The other state of the box, 1,158 older pictures of all builds | all as the export |
| Frozen decoder against the exports of the new samples (part `exports`) | 25 samples: 130,717 cells the same, none otherwise. Of these, Channel has 1,657 lines and 86,164 cells, as section 21 says. Unknown: only the four columns that the claim names |
| After OK | the files, cells and saved copies are as the table "What OK does" says |

`tick.md` says that nobody had looked at the four pictures themselves. They were looked at here, by eye and by the program. In each, the text of Transmit Frequency is marked, so the focus had left Receive Frequency. The pictures before OK have the box as the export has it. The records have the box as before OK, compared while the window was open, so it changed after that. Together with the same files made again, this leaves no gap for these four.

**What the text rightly leaves open:** why the CPS does it, what a radio does, the other fields of the window, and two settings together.

## 2. The claim

### The nine findings

| | Finding | State |
|---|---|---|
| 1 | The check passes only by section 18 | settled: "not passed" stands first, a new tag says it too, and section 21 has the reason. New: findings 1 and 2 above |
| 2 | An insertion in a held-back sample | settled (section 20, claim) |
| 3 | "Unknown" in four places, conditions not named | settled; the four conditions in the claim are those of `layout.json` |
| 4 | Line 30 was a picture | settled |
| 5 | What the values were compared with | settled, but for the rest in finding 4 above |
| 6 | Small ranges | settled: "in the held-back samples", and a table with the right numbers |
| 7 | What the check doesn't see | settled |
| 8 | Eleven later seeds | settled, all eleven named |
| 9 | The layout's text | settled as far as a frozen text allows: in `later.md`, and the VFO lines in the claim |

### Sentences that changed

| Sentence | Verdict |
|---|---|
| By the locked plan the check is not passed | holds |
| Two values differ from what a window shows; file and export have the decoder's value | holds for windows that were opened (finding 2) |
| No value of an export differs in any build | holds |
| In the second and the control build nothing differs at all | holds for windows that were opened (finding 2) |
| The reports and the old tag say "passed", because of a rule added after the plan was locked | holds |
| Why the two values differ | holds. That the window had the tick when it was opened follows from the record and from the same files made again; there is no picture of that moment |
| Files ... are read rightly ..., for the values tried in the held-back samples | the evidence bears it out; the plan doesn't provide for it (finding 1) |
| Talk Around(Simplex) is taken out in part | holds, with the small thing under finding 4 |
| The 12 samples add no new values; without section 18 the main build has 2 wrong | holds |
| What the values were compared with | the numbers hold, but aren't all (finding 4) |
| The two values that differ, line 1; the later seeds | holds |
| Unknown in every file: four places; the conditions of the others | holds |
| Lines 4001 and 4002; not looked at by the check; the headers | holds |
| No inserted record, but an insertion | holds |
| The table of what the held-back samples cover | holds |

**Contradictions in the whole:** the one of finding 1. The column "Wrong" with 0 stands beside "two values", but the text below the table explains it.

## 3. Frozen files and history

- The old commit is in the history of the new one. 33 files were added, 18 changed, none removed or renamed (part `history`).
- **Not changed:** plan, sources, layout, decoder, output description, all files of the check, its table of SHA-256, the three reports, the script of the held-back samples, the survey, and all 39 older tables of hashes. The eleven old tags are the same objects.
- **Changed, as is to be expected:** `claim.md`. In `deviations.md`, `later.md`, `known-material.md` and `attestations.txt`, text was added and five lines were replaced by longer or corrected ones; sections 1 to 19 are as they were. `later.md` now says "not passed" where it said "passed", as section 20 explains. The rest are the scripts that make samples, their tests, the workflow and the containers.
- The first audit is published as it was written, byte for byte.
- All files of the first bundle's samples still have the SHA-256 of the tables. All 40 signed tables have that of the attestation text. All 13 tags and the 13 new commits of the coordinator have a good signature; the 6 new ones of the planner have none, like the older ones, and touch no frozen file.

## What was run

| Step | Exit code | Result |
|---|---|---|
| `SHA256SUMS` of what was received, 240,385 lines | 0 | all right |
| `audit-2.py`, parts `looks signed boxes older` | 0 | 0 differences |
| `audit-2.py`, parts `both exports` | 0 | 0 differences |
| `audit-2.py`, parts `reader history` | 0 | 0 differences |
| `audit.py`, part `record`, on the new branch | 0 | 0 differences |

SHA-256: `audit-2.py` `e0e8c7760c55f777689ea3cc37e80172588aa98fc692725424d61e05bd920467`, `audit-2.txt` `9cd6001015d28ff038cca10dc957840a720636f5c41397dad681461e0cc0421d`. The table of expected values for part `both` is the one with the published SHA-256.

**How it was chosen.** Looks, older pictures, exports: all of them. By eye: the four pictures and those of the same windows before OK, and of the new pictures of looks the 12 whose names have the smallest SHA-256; this rule was written down before looking. All 12 are as the table has them.

The field with the focus is told by the marked text in the picture. Which height belongs to which field was taken from the pictures of `tick-01-c` and `tick-07` together with the table, and was seen by eye for the three upper fields.

## What couldn't be checked, and what rests on someone's word

- The pictures of the other samples aren't in the bundle. 440 of the 11,750 readings could be compared with a picture; for the others, the table is the word of the script that read them, signed by the run.
- What the reader does. There is no program here that runs it, and the bundle has neither the copy of RadioFoundry nor the comparing scripts. `compare.txt`, `tests.txt` and `notes.md` are their author's word.
- That the reader's author had no held-back samples, and that nothing was passed on. The container tests on the branch say so, as texts of the coordinator. `known-material.md` now tells of about eight lines on Talk Around and Reverse that the coordinator saw after the reader had been written, and says that they weren't passed on.
- The attestations and the public tags, without a network. The times of commits.
