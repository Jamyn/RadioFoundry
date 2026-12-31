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

## 11. Open samples are added after the first round of the derivation (2026-12-29)

The plan has all open samples made before the derivation begins. The first round of the derivation, made from those samples alone, left questions open. Its files aren't on the branch yet, but their hashes are, in `anytone-rdt-d578uv-first-result.sha256`, committed before any of the new samples. What is asked for is in `anytone-rdt-d578uv-samples-wanted.md`, 19 numbers with about 88 samples. This section is committed before the first of them is made, also before a pilot tries their steps.

The open questions, by their numbers in that text:

- Fields that name a record of another list: what the CPS shows when lines are missing in that list (1), when lines are deleted or moved after the choice (2), when the chosen record itself is deleted (3), and for DTMF codes, offset frequencies and report channels behind empty lines (6).
- Tables and lists of which only a few lines were ever set: hot keys (4), AES and ARC4 lines whose numbers aren't in order (5), standards of 5Tone (12), the decode table of 2Tone (13), Analog Quick Call (14), Friend List (18).
- Numbers and texts that were set to a few values only: VFO Scan frequencies with five decimals (7), the altitude in two units (9), texts at their full length and one letter less (15), and at other lengths (16).
- Settings that affect each other: long keys that a short key greys out (10), Busy Lock/TX Permit with each Channel Type (11), "All Call" in the digital contact list (17), columns of the APRS import that no window shows (19).
- Whether all of this still holds when every field is set at once (8).

What stays and what changes:

- **Held-back samples:** nothing. Their script, their files, their hashes and their number stay as they are, and none was opened for this. The planner wrote their script and so knows their values; the derivation doesn't. The new samples have seeds and values of their own. A test compares the two scripts: no codeplug, no seed, no text of four or more signs with a letter in it and no number of six or more digits occurs in both, apart from the baselines and the choices of lists. Short numbers and frequencies can be the same by chance, as their fields hold only so many values. The new samples of number 8 fill every field at random because that text asks for it. That says nothing about a held-back value.
- **Pass rule:** nothing. The new samples are open samples like the others, and are made and accepted by the same steps: two runners in opposite order, the same SHA-256, and records, exports and pictures of both. Only the main build is used, as these questions are about the format and not about the builds.
- **Claims:** what may be claimed from the held-back check stays the same. But it can't be said that the layout comes from the samples of the plan alone, or that one round was enough. The text of the claim has to say that open samples were added after a first round, and which. A question that the CPS doesn't let anyone answer stays open, and is listed as that.

What was made: 89 samples in run 52488916040, commit 76bca08, on 2026-12-29, after pilots whose files don't count. Both runners made each of them at the first attempt with the same SHA-256, and the baselines have the hashes that they had before. With them there are 4183 open samples. These requests couldn't be done as they were written, because the CPS doesn't let them:

- An analog channel as Report Channel (6): only digital channels are offered.
- Remotely Kill and Remotely Stun with 16 and 15 letters (15): the boxes take 14, so the samples have 14 and 13.
- A fourth choice of Busy Lock/TX Permit on A-Analog and A+D TX A (11): there are three.
- Call Alert of an All Call contact, set in the window (17): it is greyed out. By import it is there.
- Decoding Response of the information records (16): it can be chosen with Call All, and is greyed out with Emergency Alarm, Msg Group, Remotely Kill and Remotely Stun. And IDs of one digit can't all differ in 16 records.

## 12. Open samples are added a second time, and for the last time (2026-12-29)

The derivation went on with the samples of section 11. One kind of question is still open. `anytone-rdt-d578uv-samples-wanted-2.md` asks for 17 more samples because of it. This section is committed before the first of them is made, also before a pilot tries their steps. All of it is about edits after a choice was made, in lists whose first lines are empty:

- What a field shows when the record that was chosen in it is deleted, or cut and pasted elsewhere, and its list has no line 1 (1).
- What Startup Channel, A Channel and B Channel show when their zone has fewer channels afterwards, or is deleted (2).
- What a zone, a scan list, a receive group and a roaming zone show when they lose their only member, and what the fields show that name them (3).
- Whether the answers hold when many edits follow each other (4).

What stays and what changes:

- **Held-back samples:** nothing. Their script, their files, their hashes and their number stay as they are, and none was opened for this. The planner wrote their script and so knows their values; whoever asks for the new samples doesn't, and nothing in that text comes from one. Number 4 asks for edits at random, so they are drawn at random, from seeds of their own. That says nothing about the held-back samples. The test that compares the samples of section 11 with the held-back ones compares these too: no codeplug, no seed, no text of four or more signs with a letter in it and no number of six or more digits occurs in both, apart from the baselines and the choices of lists.
- **Pass rule:** nothing. The new samples are open samples like the others, and are made and accepted by the same steps: two runners in opposite order, the same SHA-256, and records, exports and pictures of both. Only the main build is used.
- **Claims:** what may be claimed from the held-back check stays the same. The text of the claim has to say that open samples were added twice, after the first round of the derivation and once more, and which.
- **This is the last time.** No open sample is added after these. What they don't answer is named as unknown in the layout, and isn't guessed.

What was made: all 17 samples in run 52526685891, commit a4184c0, on 2026-12-29, after two pilots whose files don't count. Both runners made each of them at the first attempt with the same SHA-256, and the baseline has the hash that it had before. With them there are 4200 open samples. What couldn't be done as it was written, or was added:

- Radio ID List cut and pasted on line 40 (1, sample b): the CPS cuts the line but doesn't paste it. In that sample the radio ID of line 8 is gone.
- The text wants numbers that all differ and stay recognisable. The CPS itself gives a pasted contact the number of its line as TG/DMR ID, and an inserted copy of a channel a name of its own.
- Number 4 also has five lines in AM Air and two more scan lists, which the codeplug of the text doesn't have.
- The first pilot chose the wrong contacts for channels 11 and 12, because the window for them has no "Off" in front as another one has. That was corrected before the second pilot. No file of a pilot counts.

## 13. A long key that is greyed out keeps its choice (2026-12-29)

Under the known exceptions the plan says that a Short Key set to "Alarm" or "Monitor" greys out the Long Key of the same button, "which then is 'Off'". The open samples show something else, on the tab Key Function and in the same way for the handset keys on the tab BT:

- `wanted-10-a`: after the file was opened again, each greyed out long key shows the choice that it had before, in grey.
- `wanted-10-c`, where no long key was ever chosen: they show the choices of a new codeplug in grey, most of them on the tab Key Function other than "Off".
- `wanted-10-b`: when the short keys were set back to "Off", the long keys had their choices as before.

Long Key Push(CH selector) isn't greyed out at all. The pass rule stays as it is: every value is compared with the one that the window shows when it is read again. So for a greyed out long key that text counts, whatever it is, and not "Off" because of that sentence. This was decided from the open samples, before the layout is frozen or anyone has looked into a held-back sample.

## 14. How the Verifier's work is divided (2026-12-29)

The plan has one Verifier, who tests the checker and then runs the held-back check once. It is done in steps, so that nobody can fit an expected value to what the decoder says:

1. The checker is written and tested on the open samples and on damaged ones, without any held-back sample. Its author gets the layout, the decoder and the text about its output, but not the derivation's own test, script and reasons. The checker, its rules and the output of its test are committed.
2. Differences that the checker finds in open samples go to the Deriver as a committed file. If the layout or the decoder is corrected, the whole test of the checker is run again. Then the layout, the decoder and the checker are frozen together, with a signed tag.
3. Only after that tag is public are the archives with the held-back samples decrypted. The table of expected values is made from their records, exports and pictures alone. Whoever makes it has neither the `.rdt` files nor the layout or the decoder. What only a picture shows and the script can't read for certain is read twice, by two who don't see each other's readings. Where they differ, a third one looks at the picture.
4. The SHA-256 of that table is committed before the check is run. The table itself isn't published in plain text: it holds a value for every field, also those that nobody touched, and so the data that the CPS puts into a new codeplug. An encrypted copy is kept, as for the samples.
5. The check is run once, with what was frozen and with that table. Its first output is committed unchanged. It names samples, fields and numbers, not the values that differ. Those are in a file of its own, whose SHA-256 is in the output.

After the tag nothing changes any more. Any difference in this one run means that the check isn't passed, also if the checker or a misread picture is the cause. The cause is then written down separately.

## 15. "Unknown" under a condition, and values that aren't compared (2026-12-29)

The plan allows "unknown" only for fields that the written format named as unknown before the check. The layout also names conditions: a field can be known in general and unknown when, for example, it names a line that isn't there and no open sample shows what the window says then. This makes the rule for such cases explicit, and what may be claimed gets smaller by it, not larger:

- "Unknown" is accepted only for a field, or a condition of a field, that the frozen layout names. That the condition is met is shown by the exports, the records or the pictures of the sample, never by the decoder alone. If they don't show it, the "unknown" counts as a wrong value.
- Each of these cases is listed with its sample and counts as not solved. The claim names the field and the condition.
- A value for which there is nothing to compare with is listed as not compared. The reasons for which this is allowed are a closed list in the rules of the check, made before the layout is frozen. A field that is never compared counts as not checked and isn't part of the claim.

## 16. What is expected where a window and the export differ (2026-12-29)

After the layout and the decoder were corrected (section 14, number 2), the whole test of the checker was run again. The first differences were gone, but the check and the decoder now differed in other fields. In these the CPS itself shows one text in the window and writes another one into the export.

The plan compares every value with what came back, "export, or window read again". It doesn't say which one counts for the field of a window when the two differ. The first rules of the check chose the export for both and listed the places where a picture shows something else. The decoder gives both: the cell of the export, and the field as the window shows it. So from now on both are compared, each with its own source:

- A cell of an export is compared with the export, as before.
- A field of a window is compared with the picture of the window that was opened again. Where a sample has no such picture, the rule that the pictures of the open samples show is used. If no picture shows a case, it is named as taken over, or it isn't compared, with a reason from the closed list.
- The author of the check looks at each of these fields in the pictures and corrects the rules where the pictures say so, not where only the decoder says so. If the decoder is wrong, the rule stays, and the difference goes to the Deriver.
- This happens before the layout, the decoder and the check are frozen, and before any held-back sample is decrypted. The output of the test with the old rules is committed before they are changed.

No comparison is dropped by this. But this was decided after the difference was known, and both the decoder and the rules of the check were corrected with the open samples, each after a difference to the other. That they agree on the open samples is therefore not independent evidence. The held-back samples are.

## 17. A second set of held-back samples (2026-12-29)

After the freeze the held-back samples were decrypted, but the table of expected values couldn't be made for the `random-*` samples, and the check wasn't run (`anytone-rdt-d578uv-later.md`). That counts as not passed. The plan says what follows: the format may be corrected from the open samples, "and a new check needs new held-back samples with new seeds". This is done as follows:

- The first set, `random-01` to `random-24` and `edited-01` to `edited-12` of all builds, is open from now on. The Deriver and the author of the check get it like every other open sample, with its records, exports and pictures. It is no longer evidence for the check.
- A second set is made by the same program with new seeds and in the same numbers: 24 and 12 of the main build, 6 and 6 of each of the other two. Its names begin with `fresh-`. The Planner makes it on the branch that never held the format. The rule that nobody opens it before the freeze stays the same, and whoever works on the format or the check doesn't get the script that makes it, or its seeds.
- The layout, the decoder and the check may be corrected with the open samples, by the same roles and rules as before (sections 14 to 16). Then they are frozen again, under a new tag, `anytone-rdt-d578uv-layout-frozen-2`. The first tag stays as it is. The second set is decrypted only after the new tag is public, and the check is run once on all of it.
- The first set goes through the whole procedure first, as a rehearsal: the table of expected values, the readings, the check.

The pass rule stays the same. The claim is about the second frozen layout and the second set, and it says that a first set was opened before without a result.

## 18. A picture that doesn't show the window as it was opened (2026-12-29)

By the plan and section 16, the picture of the window that was opened again is the judge of a field. The script that made the samples does this with each window: it opens it, chooses the tab or the record, and compares every field that the sample set with how it looked before OK. It has two looks from then, taken one Tab apart, because a box that has the focus looks different; the second one is saved as the picture before OK. If a field looks like neither, the script presses Tab and compares the fields that are left once more. If there are still some, it presses Tab again. Then it takes the picture. Only after that does it click into boxes to copy their texts. So no box is clicked for its text before the picture, but the focus can have moved.

In two samples a field that nobody touched differs between the comparison and the picture: the tick of Talk Around(Simplex) in `wanted-08-alias`, line 3, and in `random-13`, line 1. The record says that it looked the same as before OK, when the tick was there, and the picture that was taken a moment later doesn't have it. The comparison of the script does tell these two apart. Why the tick goes isn't known; other windows kept it after the same steps. A picture is set aside for a field if all of this is true, and only then:

- The record of the window names the field under `same`. The field has no entry in `texts`, and the step that set it doesn't name it under `changed`.
- The picture before OK, the last one of a step that set this field for this window, tab, line and record, shows another value than the picture of the window that was opened again.

Then the value of the picture before OK is expected: it is what the opened window showed when its fields were compared.

None of this depends on what the decoder says. In every other case the picture counts, as before, also where it contradicts a rule or the export. That holds for line 3 of Digital Contact List 1 in `edited-02` too: the record names Call Type under `other`, so nothing shows that the opened window ever looked different from its picture. Each picture that is set aside is listed with its sample and field, and these cases are named with the result of the check.

This was decided after the differences in the first set were known, and before anybody opened a sample of the second set. In these cases the last picture is no longer the judge, so a mistake that shows only there wouldn't be found.

## 19. One number drawn again, and what the second set doesn't cover (2026-12-29)

`fresh-random-03` couldn't be made in the first run of the second set. It failed in all three builds, on both runners, twice in each job, at the same step: the window of the Analog Address Book refuses a number that another line has already, and the random number was one of those. The plan asks for random valid values, and this one isn't valid. The script now draws such a number again, by itself, from a generator of its own. The sample keeps its name, its seed, its steps and all other values, and no other sample of either set has such a number. This was done by the Planner, who doesn't know the format, before anybody opened a sample of the second set. It was then made in all three builds on two runners, with the same SHA-256.

The plan promises some edits for the held-back samples that the script can't be relied on to make. This was so in the first set too:

- **Inserted records:** the CPS inserts something only if a line of that list was cut or copied before in the same sample. No sample of the second set has such a case, so the held-back check says nothing about inserted records. Open samples have them.
- Moved records are there in Channel and Contact/Talk Groups. In the other lists the CPS has no such function, and the keys do nothing.
- Some edits meet an empty line and do nothing. At least three of the eight in each sample have an effect.
- Lists other than Channel begin at line 1 without gaps, and get gaps only from the edits.

Call signs, DCS tones, frequencies, short numbers and choices of lists come from small pools, so some of these values are also in older samples. No codeplug, no seed and no longer text or number is.

## 20. Corrections after the audit (2026-12-29)

`anytone-rdt-d578uv-audit.md` found mistakes in the sections above and in the claim. The sections stay as they were written. This is what is right:

- **Section 19 on inserted records is wrong in its reason.** `fresh-edited-01` has a line of Channel that was cut, and then an insertion in the same list. The line that was cut was empty, so no record was inserted, but the insertion took effect and moved the lines behind it. The first set has the same case in `edited-05`.
- **Eleven samples of the second set take a later seed**, which sections 17 and 19 don't say: `fresh-random-02`, `-04`, `-05`, `-08`, `-09`, `-10`, `-20`, `-21`, `-22` and `fresh-edited-01`, `-11`. With the seed before, one long number or text also came up in the first set or in an open sample. That was the only reason, it was decided before any sample of the second set was made, and `anytone-rdt-d578uv-held-back.py` lists them (`AGAIN`).
- **Section 18 rests on an inference.** The record says that a field looked as before OK. That it changed between then and the picture isn't recorded. In the second set the case came up twice again, and the four cases of the main build together have something in common: the two frequencies of the channel are far apart. Perhaps the CPS shows this box differently for such channels. The rule was written before the second set was opened, but because of differences of the same kind, and it makes the check less strict in just that place. So it isn't used for the result any more: **by the locked plan the check is not passed**, with two values that differ. The reports and the tag of the check stay as they were published. Nothing is claimed about what the window shows in this case. What the file and the export have isn't in doubt.
- **The reader's author gets the frozen decoder too**, and the text about its output. Section 9 only names the layout and the open samples. Layout and decoder were frozen together, and the comparison that section 9 asks for needs both.

## 21. Why the tick of Talk Around(Simplex) was missing (2026-12-29)

After the check and the audit, more samples were made to find out why four pictures have no tick although the file and the export have `On`. They are open samples, `tick-01` to `tick-07`, with 2,608 looks at the window Channel. `anytone-rdt-d578uv-tick.md` tells what was made and what was seen. Every file and every look is the same on two runners. In short:

- When the window is opened, the box shows what the file has, unless Reverse is `On`.
- If the two frequencies are different, the CPS clears the box as soon as the focus leaves Receive Frequency, Transmit Frequency or Correct Frequency[Hz]. How far apart they are doesn't matter, so the 47.4 MHz of the audit and of section 20 was a coincidence.
- If Reverse is `On` too, the box isn't ticked from the start, although file and export have `On`.
- OK saves what the window shows then.

The four pictures are the second case. The script compares the fields of a window that was opened again, and it presses Tab, twice at most, as long as a field doesn't look as before. In these four windows that moved the focus from Channel Name over Receive Frequency to Transmit Frequency, and only then was the picture taken. So section 18 supposed the right thing: the box changed between the comparison and the picture.

The older pictures were checked against this too, all 73 of the main build that show a channel with `On`. None of them has Reverse `On`. In 51 the two frequencies are the same. In 14 the window opens with the focus on a tone, so the Tabs don't leave a frequency field. In 4 (`pair-12-a`, `-ab`, `-ba` and `-a-then-b`) every field looked as before at once, so the script pressed no Tab. These 69 have the tick. The other 4 are the ones without it.

The frozen decoder reads the lists of channels of these samples of the main build as the export has them: 1,657 lines, 86,164 cells, no difference. The one column of a channel that the layout calls unknown isn't counted.

**What this changes:** nothing in the layout, the decoder or the result. The files are frozen, and by the locked plan the check stays not passed: these samples were made after the result was known, and they aren't held-back samples. What changes is that the difference has a reason, and that it isn't a mistake of the decoder.

## 22. Corrections after the second audit (2026-12-30)

`anytone-rdt-d578uv-audit-2.md` bears out section 21, and found no value that the decoder reads otherwise than the export has it. It also found this, and `claim.md` is corrected with it:

- **The claim used a sentence that the plan allows only after a passed check.** The plan has no sentence for a check that isn't passed. The claim says so now, and calls what it says a weaker statement about what was seen. This is a departure: the plan doesn't provide for any statement in this case. For a passed check the plan asks for new held-back samples with new seeds. The rule for the box Talk Around(Simplex) would have to be locked before they are made.
- **"Two values differ" counts only windows that were opened.** 1,108 channels of the held-back samples of the main build, and 362 of each other build, have Talk Around(Simplex) and Reverse both `On`. The table of expected values and the decoder both have a tick for their windows, and by section 21 the CPS shows none. None of these windows was opened, so the check counted them as right.
- The audit's files are published as they were written, but for one place: line 88 of `audit-2.txt` listed the names of six local files, which are left out. The SHA-256 in `audit-2.md` is that of the original.
- "OK saves what the window shows then" in section 21 was seen for five channels, in 15 files. "Always" for Reverse was seen for 14 channels, of all four types.
- "Where the record shows that the field changed" in the part below is said too strongly, as section 20 says. That the field changed is known now from the samples of section 21, not from the record.

## 23. A third set with a plan of its own (2026-12-30)

The second set isn't passed, so a passed check needs new held-back samples. This time they get a plan of their own, `anytone-rdt-d578uv-plan-3.md`, locked before any of them is made. For the third set that plan holds, and of the sections above only what it names. The sections stay as they are for the first two sets.

- **More open samples.** `tick-*` (section 21), `long-*` with up to 500,000 digital contacts, and `wanted3-*` were made after the second check. `rehearsal3-*` follow when the plan is locked. Sections 11 and 12 said that no more would be added. That was about the check of the first two sets, and the claim about the third one names these samples.
- **Why `wanted3-*`.** The Deriver asked for friends in far lines of a long Digital Contact List, since no sample had one beyond line 59. Channels of the types D-Digital, A+D TX A and D+A TX D with 25K, each Optional Signal and each Squelch Mode had no opened window in any sample. Both were made as open samples, and both were put into the third plan before it was locked. Neither came from a held-back sample of the third set, since there was none yet.
- **The Deriver works on with them.** It gets `tick-*`, `long-*` and `wanted3-*`, one after the other, and `rehearsal3-*` if they show something new. It corrects the format, and the result is frozen again, as `anytone-rdt-d578uv-layout-frozen-3`, together with the check. `tick-01-c` and `tick-01-d` are the same files as two samples of the second set. That set is open since its check ran. Nothing of the third set goes to the Deriver or to the author of the check.
- **The author of the check begins before the new format is ready**, from the plan, the exports, the records and the pictures. The rules and the table of expected values may not rest on the format anyway. The new format is only needed to test the check.

## 24. How three places of the third plan are read (2026-12-30)

These aren't departures. The author of the check asked what three places of `anytone-rdt-d578uv-plan-3.md` mean. The answers were given after the plan was locked and before any sample of the third set was made, and each takes the stricter meaning.

- **"Pictures are read twice, independently, and compared."** It has no limit, so it holds for every value that the table of expected values takes from a picture, not only for those that the script of the check can't read (section 9 had that limit, and doesn't hold for the third set). The script of the check is the first reading. The second is made by a program that somebody else writes, who gets pictures and forms, but not the script, its letters, its readings, an export or a record. Where the two differ, or one can't read a value, a third look decides. Without it the table isn't finished.
- **"The list is closed"**, the four reasons for values with nothing to compare them with. If the export has a column for a field, the window wasn't opened again and no picture of an open sample shows a rule, none of the four fits. No reason is added for that. The check isn't passed then, unless the decoder says "unknown" under a condition that the written format names before the check and that the export, the record or a picture shows. `rehearsal3-*` have to meet this too. For the other open samples "pass" is what the first plan says: every sample is read and no value is wrong. Such values are listed there with their number.
- **Channel VFO A and B** have an export and no window. They are compared by the rule that pictures show for the other channels, a difference is a wrong value, and they are listed by themselves as told by a rule. They don't count as confirmed by a picture, and not towards the two different values of a field.

## 25. Two old open samples that can't pass (2026-12-30)

This is a departure from `anytone-rdt-d578uv-plan-3.md`. The first plan says that the check has to pass on all open samples before it runs on the held-back ones, and the third plan takes that over. The third plan also sets no picture aside. For two open samples both can't be met:

| Sample | Channel | Picture | Export | Picture shows |
|---|---|---|---|---|
| `random-13`, first set, main build | line 1 | `random-13-30` | Talk Around(Simplex) `On`, Reverse `Off` | no tick |
| `wanted-08-alias`, open samples, main build | line 3 | `wanted-08-alias-37` | the same | no tick |

Both pictures were taken after two presses of Tab, which take the tick away (section 21). The first pictures of the same channels, made again as `tick-01-a` and `tick-01-b`, have the tick.

What holds now: the two pictures count, and the two values are listed as wrong. The check may run on the third set only if these two are the only wrong values in all open samples. If there is any other one, or one of these two is different from what is said here, it may not run. The rehearsal has to pass without any exception.

Nothing changes for the third set. All its pictures that count are first pictures, none is set aside, and one wrong value means not passed. The claim names this departure. It was decided when the first samples of the third set had been made, and before anybody had opened one.

## 26. Channel VFO A and B have a window (2026-12-30)

This corrects the last point of section 24. It isn't a departure from `anytone-rdt-d578uv-plan-3.md`.

Section 24 says that Channel VFO A and B, lines 4001 and 4002 of the list of channels, have no window, and that they are compared by the rule that pictures show for the other channels. The first half is wrong. The CPS opens a window for each of them, and its title has the name `VFO A` or `VFO B` where other channels have their number. This was found while the third set was being made: the script that makes the samples expected the number, and stopped at these windows after the file had been saved. The author of the script learned it from the notes of the stopped jobs. No file and no value of a sample was looked at for it.

No picture of an open sample shows such a window. The plan allows a rule in place of a picture "only if pictures of open samples show that rule", and none does. So what holds now:

- What the windows of lines 4001 and 4002 show is unknown, and the written format names it with this condition before the check. The export shows whether the condition is met.
- The cells of the export for these two lines are compared as before.
- Nothing of it counts as read rightly, and the claim names it.
- The channels that the third set opens again are drawn as before, these two lines included. Their pictures stay in the set and are read like all others.

The author of the script then made two pictures of the title bars alone, in a job of its own that makes no sample (`view-titles`, run 52928424681): `Channel Information Edit---VFO A` and `Channel Information Edit---VFO B`. They show nothing of what is in the windows.

No more open samples are made for this. It was written down before anybody had opened a sample of the third set, and before layout, decoder and check were frozen for it.

## 27. Two more open samples after the third set was made (2026-12-31)

This is a departure from `anytone-rdt-d578uv-plan-3.md`. The plan names the open samples, and says that the work stops and the question is asked if the rehearsal shows that it can't be done as it is written. The rehearsal has shown that for one box: Optional Setting, tab Work Mode, MEM Zone(B), in a codeplug that has zones but none on line 1.

- One open picture shows the box in such a codeplug, `rehearsal3-edited-02-entered-1`: the first zone that is there. But the window Auto Repeater Offset Frequency had been confirmed before it, when the zones were already in the codeplug. In every open file that shows what this window writes there is a zone on line 1, so none tells whether it writes this box too.
- With "unknown" the rehearsal can't pass (`rehearsal3-long-01`), because no export, no record and no picture shows the condition. With the value from the one picture the format would rest on something that isn't shown, and the check couldn't find the mistake.

So two open samples are made, `zonebox-1` and `zonebox-2`, by the main build on two runners in opposite order: zones are imported, none of them on line 1, no window is confirmed, the file is saved and opened again, and the first picture is that of the tab Work Mode. The format says what these pictures show.

Nothing else changes: not the third set, its samples or their steps, not the pass rule, and not the rule that the rehearsal has to pass without any exception. The claim names the two samples. This was decided and written down when the third set had been made, before the two samples were made, before layout, decoder and check were frozen, and before anybody had opened a sample of the set.

## 28. A reading rule that was added after the third set was opened (2026-12-31)

This is a departure from `anytone-rdt-d578uv-plan-3.md` and from the reading text that is frozen with the tag `anytone-rdt-d578uv-layout-frozen-3`. It is written down before the rule is written, before any table of expected values of the third set is public, and before any decoder has run on a sample of the set.

**What happened.** After the freeze the set was opened and its pictures were read twice, 177,644 values of all three builds together. 312 places went to the third look. After it 95 are still open, so the table can't be finished, and by the third plan the check isn't passed then. In 62 of the 95 the third look says that the letters are clear, but that nothing shows whether the text ends at the edge of its place or goes on. `anytone-rdt-d578uv-reading.md` doesn't say what to write then. In the other 33, also texts at the edge of their place, the third reading doesn't count as the same as the first one.

**Why it wasn't seen before.** The sentences about a text that is cut were changed (`c6f3d2b3`) after the third look had been rehearsed. The change was seen before the freeze and taken for harmless, and the third look wasn't rehearsed again. That was a mistake in running the check, not in the format or the decoder.

**What is done.**

1. The author of the check writes a supplement to the reading text, `anytone-rdt-d578uv-reading-supplement.md`, from open samples alone. They are told which questions are open, in general words: what to write if the letters are clear and nothing shows whether the text goes on; whether `(cut)` is written beside a last letter that is cut itself; how much of a letter has to be seen; whether another place of the same picture may be used. They aren't told anything else about the third set: no picture, no value, no place, no number.
2. `expect.py`, `check.py` and everything else that is frozen stay as they are. If the supplement can't do without a change there, this departure is given up, and the check is run with the places left open; it can't pass then.
3. The supplement is tried on open samples by somebody who reads by it and doesn't know the values. A wrong letter and a letter that is missing have to be found as before.
4. Then all 312 places are looked at again by new readers who have seen none of the earlier readings, not only the 95 that are open. This reading takes the place of the first third look, also where that one had settled a place. The first one is kept.
5. That reading is final. If a place is open after it, the check is run with it left open, and isn't passed.

**What it changes in the claim.** By the locked plan the check isn't passed, whatever comes out now. If it passes, the claim says so in these words: not passed by the locked plan; passed with a reading rule that was added after the set was opened and before any decoder ran on it.

**What came of it (written before any decoder ran on the set).** The supplement can't be made without a change of the frozen `expect.py`. The author of the check found four pictures of open samples in which all letters are whole and nothing shows whether the text goes on: in three it does, in one it ends, and another text with the same dots exists for each. The frozen comparison has no way to write "that can't be seen". Every reading that would count in both cases leaves out the last letter, and then no longer finds a wrong one. So point 2 holds: this departure is given up. No supplement was written, nobody read by one, and nothing that is frozen was changed.

The check is run once with the places left open. `check-rules.md` has this case: "If a place in a picture can't be read by anybody, the check can go on with `--unfinished`; it can't pass then". Here the script read the places, but no other reading confirms it. The table is the one with the script's reading, the second reading and the first third look. Its three SHA-256 are in `anytone-rdt-d578uv-expected.sha256` before the check runs; 57, 19 and 19 values are open in it. The frozen `held_back.sh` doesn't pass this word on, so `held_back_unfinished.sh` does. It is the same script but for a line of comment and `--unfinished` in the call of `check.py`:

    held_back_unfinished.sh look FILES TABLE OUT
    held_back_unfinished.sh check FILES TABLE OUT

It was tried with the open rehearsal and its table before the third look (17 places open): 0 values wrong, and `NOT PASSED`, as it has to be.

The result of the third set is "not passed", whatever the report says about the values. The claim says that, and beside it how many values were compared, how many were wrong and how many were open.

## 29. The third set is checked, not passed, and open from here on (2026-12-31)

The check of the third set ran once, with `anytone-rdt-d578uv-layout-frozen-3` (`6af66c77`). The hashes of its tables were public before, in `22be54dd`. Its first output is in `2771e092`, unchanged: `anytone-rdt-d578uv-check-result-3-main.txt`, `-second.txt`, `-control.txt` and `-log.txt`. **It isn't passed in any of the three builds**, and that stays so, whatever a later set gives.

| Build | Samples | "Without a wrong value or an error" in the report | Values compared | Wrong | In samples | Of them another value | Of them "unknown" that isn't accepted | No source |
|---|---|---|---|---|---|---|---|---|
| main | 44 | 22 | 31,580,746 | 215 | 8 | 3 | 212 | 1 |
| second | 17 | 7 | 3,945,077 | 207 | 7 | 3 | 204 | 0 |
| control | 17 | 7 | 3,945,077 | 207 | 7 | 3 | 204 | 0 |

- Another value: APRS, APRS Map Icon, in two samples, and Hot Key, Digi Call Type, in one. The same three in each build.
- "Unknown", but nothing in the export, the record or a picture shows that the condition is met: Hot Key, Call Object, with columns 4, 5 and 7 of the export of the hot keys (204 in each build), and Zone, A Channel, with columns 5, 6 and 7 of the export of the zones (8, in main only).
- In the tables 57, 19 and 19 places in pictures were left open (section 28). The reports count 21, 7 and 7 values that nobody has read. These are two different counts, and neither is a number of wrong values. The report's number of samples without a wrong value or an error is smaller than the samples minus those with wrong values.
- The set wouldn't have passed with a finished table either.

**From this commit on the third set is an open set**, like the first two, and proves nothing any more. The author of the check gets it first and says for each difference what the window and the export show, and whether the decoder or the check is right. Then the Deriver gets that text and the set, looks for the causes and corrects the format. The author of the samples and of the plans doesn't get the set, the differences or the format. Until this commit none of them had been told anything about the result.

More open samples may follow where the third set shows that something can't be decided with those there are. They get a name of their own, and every later claim names them. A corrected format is a new one: it is frozen again and needs held-back samples that don't exist yet, with a plan of their own that is locked before they are made. The frozen files of `anytone-rdt-d578uv-layout-frozen-3` stay under their tag.

## 30. Correction to section 25: the second set was missing (2026-12-31)

Section 25 allowed the check to run on the third set only if exactly two values were wrong **in all open samples**. The plan of the third set says that the second set counts as open. But it had never been given to the author of the check, or to the Deriver, and the test that came before the freeze didn't have it. So "the condition is met" in `anytone-rdt-d578uv-check-test.txt` was true only for the open samples that the test had.

With the second set there are two more wrong values of the same kind, both in the main build: Channel, Talk Around(Simplex), line 1.

| Sample | Picture | Export | Picture shows |
|---|---|---|---|
| `fresh-random-14` | `fresh-random-14-30` | Talk Around(Simplex) `On`, Reverse `Off` | no tick |
| `fresh-random-20` | `fresh-random-20-30` | the same | no tick |

These are the two values for which the second set isn't passed by the first plan (section 20). Their pictures were taken after two presses of Tab, as those of section 25 (section 21).

**So the condition of section 25 wasn't met, and by it the check shouldn't have run on the third set.** This was found after the check had run. It doesn't change the result: the third set isn't passed. Nothing is excused by this section, and the two values aren't added to those of section 25. The second set belongs to the open samples of the check and of the Deriver from now on. What holds for these four old pictures in a later check has to be said in its plan, before it is locked.

## 31. Long runs on a machine of GitHub (2026-12-31)

The plans don't say where the long runs of the self-test, the controls and the test of the check are made. So far they were made in the container on one computer. From here on they may also be made on a machine of GitHub, by the workflow `anytone-rdt-d578uv-long-runs.yml` on the branch `evidence/anytone-rdt-d578uv-long-runs`. The reason is memory and time on that computer. Nothing of a plan is changed by it.

- The scripts, the layout and the decoder are those on that branch. They run in an image of Python 3.14.4 that is named by its digest, without a network, and can't write to the scripts or the samples.
- The samples come from a draft release, encrypted with a key that is made for these runs only. Before a run every file is compared with `SHA256SUMS` of the bundle. What comes out is encrypted for the certificate on this branch; the log has only the exit code, the time, the memory and the SHA-256 of the output.
- Whoever wrote the scripts gets the whole output and judges it. Those who start the run change nothing.

Tested with the frozen format, its scripts and the bundle that the committed reports were made from (245,347 files): run 53049234474 gave `anytone-rdt-d578uv-selftest.txt`, and run 53053292643 gave `anytone-rdt-d578uv-controls.txt`, both byte for byte as they are on this branch.

## What these departures change

The pass rule is less strict for one field, and the claim says so (section 10). For a long key that is greyed out, the rule decides against a sentence of the known exceptions (section 13). A picture is set aside for a field where the record shows that the field changed before the picture was taken (section 18). Before the check of the third set, two values in old open samples may be wrong, and only these two (section 25). What the windows of Channel VFO A and B show is named as unknown (section 26). Two open samples were added after the third set had been made (section 27). The check of the third set is run with places in pictures that are still open, so it isn't passed, whatever comes out (section 28). It has run, isn't passed, and the third set is open since then (section 29). The condition of section 25 wasn't met when it ran, since the second set was missing among the open samples (section 30). Otherwise nothing changes in how strict the pass rule is, in the samples that are held back, or in what may be claimed. The claim also says that open samples were added twice after the first round of the derivation (sections 11 and 12). The claim is about the frozen layout and its decoder (section 9). It names every field, and every condition of a field, for which the layout says "unknown" (section 15). It says that the check was made with a second set of held-back samples, after the first one had been opened without a result (section 17). It names the pictures that were set aside (section 18). It says that no held-back sample has an inserted record (sections 19 and 20), and that by the locked plan the check is not passed (section 20). It is no longer the claim that the plan provides for a passed check (section 22).
