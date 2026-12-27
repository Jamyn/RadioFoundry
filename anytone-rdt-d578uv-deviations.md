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

## What this changes

Nothing in the pass rule, in the samples that are held back, or in what may be claimed.
