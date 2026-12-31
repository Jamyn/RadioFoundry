<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 The RadioFoundry Authors -->

# The third held-back set: how it was made

This goes with `anytone-rdt-d578uv-plan-3.md` and the tables `anytone-rdt-d578uv-hashes-held-back-3-main.tsv`, `-second.tsv` and `-control.tsv`. It has no values of the samples and says nothing about the content of a file.

## What there is

| Build | Samples | Which |
|---|---|---|
| main | 44 | `third-random-01` to `-24`, `third-edited-01` to `-12`, `third-long-01` to `-08` |
| second | 17 | `third-random-02`, `-05`, `-08`, `-11`, `-14`, `-17`, `-20`, `-23`; `third-edited-02`, `-04`, `-06`, `-08`, `-10`, `-12`; `third-long-01`, `-03`, `-04` |
| control | 17 | the same |

Every one was made on two runners in opposite order, with the same SHA-256 on both. Where two builds made the same sample, the files are the same. No sample failed for good, and none was replaced by another.

## Which runs count

| Run | Commit | What counts from it |
|---|---|---|
| 52861453758 | d513518 | all samples but those of the next line |
| 52928424681 | 3fb57bf | `third-random-09` and `-24` (main), `third-edited-04`, `-06` and `third-long-03` (all three builds), each from both runners; `third-edited-01` (main) and `third-edited-02` (control) from the runner with the backward order. Their other runner is that of run 52861453758 |

## Runs that don't count

| Run | When it ended, UTC | Why |
|---|---|---|
| 52828279673 | 2026-12-30 21:21 | the first seven samples. The further page of a long table wasn't in `first_pictures`, as plan 3 asks. The files were right: all seven have the same SHA-256 in the run that counts |
| 52843311498 | 2026-12-30 22:04 | stopped for the same reason, before a sample was finished |

Nobody had opened a sample of the set when they were set aside. The gap was found in the open rehearsal, not in a sample of the set.
Nothing departed from the plan: the script didn't do yet what the plan says, and was corrected.

## Samples made with a corrected script, and why the others needn't be made again

After run 52861453758 the script was corrected in two places, both in the part that opens windows again. At that point a sample's file is saved, opened, saved again and exported already.

1. **VFO A and VFO B.** The export has them as lines 4001 and 4002 of the channels, so they can be among the channels that are drawn from it and opened again. Their windows have the name in the title and not the number, and the script took them for the wrong window and stopped, on every runner. Five samples draw one of them:
   `third-random-09`, `-24`, `third-edited-04`, `-06`, `third-long-03`. Which do was worked out from the steps, and it agrees with every stop of the run. The other samples draw none, so for them this correction changes nothing.
2. **Waiting.** On a slow runner the list of channels still moved when the script clicked, or the window came late. Then the script stopped, and tried the sample again. Two samples stopped twice, and were made again on that runner only: `third-edited-01` and `third-edited-02`. Now the script waits until the list stands, and gives the window more time.
   The others were made as they should be: past line 41 the script has always gone on only if the title of the window had the right number, so waiting too briefly could stop a sample but not give a picture of another channel. In the open samples all 4,437 pictures of windows with a number in the title have the number of their line.

What the script does with a window once it is open is the same as before, and so are the steps, the seeds and the values.
