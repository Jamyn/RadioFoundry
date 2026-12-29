<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 The RadioFoundry Authors -->

# AnyTone AT-D578UV `.rdt`: departures from the plan

The plan is `anytone-rdt-d578uv-plan.md`, locked in commit f2b7965b386a. Every departure is written here with its reason, before the result that it affects is known.

## 1. Ten samples get other steps (2026-12-27)

In the full run, 52133985495, the CPS didn't let these ten through, in the same way on every runner that had tried them. No file was made of any of them, so no result was known when they were changed. They keep their names. The steps are in `corrected` in `anytone-rdt-d578uv-samples.py`.

| Sample | Reason | Now |
|---|---|---|
| `single-channel-Squelch_Mode-a`, `-b` | With an Optional Signal alone the list has two choices. It has five only if CTCSS/DCS Decode is set too. The pilots had seen five on a channel that had a decode tone already | CTCSS/DCS Decode is set to CTCSS before |
| `single-scan-Revert_Channel-b` | The list has eight choices only if both priority channels are chosen, and four if none is. Line 3 has none | both are chosen before. `single-scan-Priority_Channel_Select-b` holds that alone |
| `single-channel-ARC4_Encryption_Code-a`, `-b` | The list has three choices on the filled baseline, not four | choices 2 and 3 of three |
| `single-alarm-Analog_Emergency_Channel-a`, `-b` | three choices, not two | choices 2 and 3 of three |
| `single-alarm-Digital_Emergency_Channel-a`, `-b` | four choices, not five | choices 2 and 4 of four |
| `single-book-Name-b` | Line 3 of the baseline has a number of 14 digits. The import takes it, but OK in its window closes the CPS ("Overflow"), which is a known exception of the plan | line 2 instead of line 3 |

## 2. Ten samples are added (2026-12-27)

- `single-channel-Squelch_Mode-needed-a`, `-b`: the settings that the two Squelch Mode samples need, alone, so that the difference is again one field.
- `sweep-revert-channel-2`, `-3`, `-5`, `-6`, `-7`, `-8`: six choices of Revert Channel, one in each sample, with both priority channels chosen. In `sweep-windows` this list went in step with Priority Channel Select, so that the long list only came up with two of its eight choices.
  A sweep takes another choice when a list is shorter than planned, and doesn't fail. The other two choices are "Selected", which the baseline has, and "Priority Channel Select2" in `single-scan-Revert_Channel-a`.
- `sweep-contact-private-alert-1`, `-3`: Call Alert "None" and "Online Alert" of a private contact in Contact/Talk Groups. It has three choices there, not two, and no open sample had the third.

They come after all others in the list of samples. There are 3837 open samples now, not 3827. A test makes sure that every other open sample, and every sample that is held back, has the steps that it had in the full run.

In the sweeps the choice that counts is the one under `entered` in the record of the sample, not the one under `step`.

## 3. Longer waits (2026-12-27)

`records-Channel-count-3999` and `-4000` failed on one runner of the main build, and were made on the other. While the CPS works through so many channels, its import window gives no text, and the script looked for the button "Close" only once. It now waits up to five minutes for the window, the button and an answer of the CPS, also when it opens and saves files. This changes how long the script waits, not what it enters.

## 4. Two runners of two runs (2026-12-27)

What a run couldn't make is made in a later run, and only that. So the two runners of a sample can belong to two runs: `records-Channel-count-3999` and `-4000` are made again only for the runner that failed. A sample is still accepted only if both files have the same SHA-256. The tables name both runs then.

Four runs make up the result: 52133985495 (commit 030ebb3), 52225165434 (26ce609), 52229731833 (0e4ee09) and 52283302419 (9383454). Each signed its own tables; they are in `anytone-rdt-d578uv-signed-tables/`, unchanged. The tables `anytone-rdt-d578uv-hashes-*.tsv` put them together with `anytone-rdt-d578uv-compare.py`, without the files that don't count (section 5).
These aren't signed themselves. A test checks that each hash in them is in a signed table.

Group `pair` was made again on another day, on new runners (run 52413484728, commit 3bf0a24b). All 195 samples and the 2 baselines have the hashes of the committed table. That run's signed table is in the same folder.

## 5. The CPS is started twice before each sample (2026-12-28)

In the full run 188 samples have another SHA-256 on one runner than on the other, although no step failed. Both files have the same size, and each of them that was opened and saved again stayed the same. Two causes explain all of them; which runner has the odd file follows from the samples that were made before in the same job.

- **5Tone.** A CPS that was just started has the last file open, and File, New and Open leave something of it. If the sample before had set BOT Encode ID or EOT Encode ID in the 5Tone window, and the next one uses that window, its file isn't the one that a CPS without that past makes. The check of the baseline before each
  sample doesn't show it, because the baseline still saves the same as long as the window isn't used.
- **Default Channel.** The CPS keeps what is set in this window, also when it is started anew. `program-default-channel-filled` changes it, and the codeplugs that the CPS made by itself later in the same job (File, New and Model Information) had other files.

Now the CPS is started twice before a sample, with the baseline opened in between, so that the last file it had open is the baseline. Samples that change Default Channel come last in their job. The steps of the samples stay the same.

A pilot, run of commit 05397a6, made pairs of such samples one after the other. With one start the odd files came back, with the same SHA-256 as in the full run. With two starts all seven pairs of 5Tone samples had the SHA-256 of the clean ones. `sweep-long-060`, on which both runners of the full run had agreed, got another SHA-256:
the same after `sweep-long-020` with two starts as after a sample that has nothing to do with 5Tone. What is set in Default Channel is still there after two starts, so the order takes care of that.

What follows:

- Where one runner's file was made after such a sample, only that one is left out and made again. The other one stays.
- Where both runners made a sample after one that set these fields, both files can be the same and still hold what was left behind. The rule of the plan, two runners with the same SHA-256, doesn't notice that. These are left out and made again on both runners, also if their hashes are the same.
- Made again in run 52229731833, all of the latter have another SHA-256 than before (176 open samples, 10 that are held back, and one of those in each of the other two builds), the same on both runners.
- The files that are left out stay in the archives of run 52133985495 but don't count. They are listed by job and name in `anytone-rdt-d578uv-left-out.tsv`, and those that are held back in a list of their own.

## 6. Records name fields that the sample didn't set (2026-12-28)

The script didn't empty its list of typed texts between two samples. So in the records of run 52133985495, and of run 52225165434, `read_again` also holds texts of fields that only an earlier sample of the job had typed into. The texts are what the window showed, but `other` can name such a field as if it had come back otherwise.
In these records only the fields under `entered` count in `same` and `other`. The files aren't touched by this, since the windows are read after the file was saved. It is corrected for later runs; no sample is made again because of it.

## 7. 253 samples are added for Analog Alarm Time (2026-12-28)

`sweep-alarm-time-001` to `-254`, without 086: Analog Alarm Time alone, one choice in each sample, on the filled baseline. The sweeps set this list together with Analog Emergency Alarm "Both", which greys it out, so all 256 of them passed it over and only the two choices of the `single` samples, 86 and 255, were held.
The field isn't greyed out in the baselines. The added samples come after all others; there were 4090 open samples with them. With them, no choice of a fixed list is left without an open sample. Fields that a sample passed over, or that a later entry in the same window changed, aren't counted there.

## 8. Four samples of an inserted line are added (2026-12-28)

`edit-channel-copy-1-insert-2`, `edit-channel-copy-3-insert-1` and the same two for `contact`: a line is copied and inserted before another one, by the menu of the list. The samples `edit-*-insert-2` press the keys of Insert(Paste) without copying a line first, so nothing could be inserted.
A pilot, run of commit 8e8a242, looked at that menu in every list: only Channel and Contact/Talk Groups offer Insert(Paste), Move Up and Move Down, and in the second one inserting works by the menu but not by its keys. In all other lists these items are grey, so the samples that press their keys there have the file of their baseline, and none is missing.
There are 4094 open samples with these four.

## 9. Who writes what, and which program the check runs (2026-12-28)

The plan has a Deriver who writes the format down and a Reader who writes a reader from that text only, and the pass rule speaks of "the reader". The work is divided differently, and this is written before anyone has looked into a sample:

- The Deriver also writes a decoder. It takes what is specific to the format from the layout that the Deriver's script writes. Layout and decoder are frozen together, before the check. In the pass rule "the reader" is this decoder.
- The reader for RadioFoundry is written later by someone else, from the frozen layout and the open samples. The held-back check says nothing about it. It is compared with the frozen decoder by itself, and nothing is claimed for it from the check alone.

## 10. Encryption Code: a key is compared with four digits (2026-12-29)

The plan says that for Encryption Key of Encryption Code the text counts that was typed. In the open sample `number-code-Encryption_Key-short` it is `432`. The derivation found that the file holds `432` and `0432` as the same bytes, and the window that is opened again shows an empty box. So nothing in the file says whether a zero in front was typed.

For this field alone, the typed text is filled with zeros in front to four digits and then compared exactly. This was decided after the open samples were looked at, and before the layout is frozen or anyone has looked into a held-back sample. The claim says: keys of Encryption Code are given with four digits; the file doesn't record whether zeros in front were typed.

## What these departures change

The pass rule is less strict for one field, and the claim says so (section 10). Otherwise nothing changes in how strict the pass rule is, in the samples that are held back, or in what may be claimed. The claim is about the frozen layout and its decoder (section 9).
