<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 The RadioFoundry Authors -->

# AnyTone AT-D578UV `.rdt`: found after the freeze

What is found after the layout is frozen is written here, never into the frozen files.

## The first attempt at the held-back check (2026-12-29)

The held-back samples were decrypted after the tag `anytone-rdt-d578uv-layout-frozen` was public. **The check wasn't run, because the table of expected values couldn't be made.** The decoder hasn't read any held-back sample.

- `anytone-rdt-d578uv-expect.py` stops with "Unread: number of the line" on every `random-*` sample: 24 of main, 6 of second, 6 of control. It makes the table for all `edited-*` samples. The cause: for the table "2Tone, Decode" it takes the first picture of a table that the sample has. In these samples the first one is a table of the window Hot Key, and the right picture comes later. No open sample has both kinds of table, so neither the test of the checker nor the rehearsal with open samples showed it. The right pictures were tried by themselves, with counts as the only output: all 36 can be read, 1,728 cells, none left over.
- In `edited-02`, in all three builds, the picture of the window opened again and the rule for the export differ in two fields: Digital Contact List 1: Call Type and TG/DMR ID. By the rules the picture counts there. In the other held-back samples whose table could be made there is no such difference. What the decoder gives for this sample isn't known.

By section 14 of `anytone-rdt-d578uv-deviations.md` nothing that is frozen changes after the tag. So the check isn't passed.

## The second attempt (2026-12-29)

The first set was opened, and a second one was made (`anytone-rdt-d578uv-deviations.md`, section 17). The layout, the decoder and the check were corrected with the first set, tried on all open samples again, and frozen under the tag `anytone-rdt-d578uv-layout-frozen-2`. After that tag was public the second set was opened, the table of expected values was made without files, layout or decoder, and its SHA-256 was published (`anytone-rdt-d578uv-expected.sha256`). Then the check ran once. It reported "passed" in all three builds. **By the locked plan it is not passed:** two values of the main build differ from the picture of a window, and the check left them out by a rule that was added after the plan was locked (`anytone-rdt-d578uv-deviations.md`, sections 18 and 20). The reports are `anytone-rdt-d578uv-check-result-main.txt`, `-second.txt` and `-control.txt`, and `anytone-rdt-d578uv-claim.md` says what follows from them and what doesn't.

- Every cell of the pictures was read by the script. None was left over for the two readers of the check rules.
- The files, exports, pictures and records of the two runners were compared by SHA-256: 60 files, 1,500 exports, 6,846 pictures, and 60 records without their times. All are the same.

## What the audit found in the frozen texts (2026-12-29)

`anytone-rdt-d578uv-audit.md` has the details. No value that the decoder gives was found to be wrong. The frozen files stay as they are. Whoever writes a reader from them should know this:

- "Number of the line, less 1" means that the file has the number of the line less 1: 0 in the file is line 1.
- Channel: Talk Around(Simplex): the texts say that the box shows what the file has "whatever the other settings are". Four opened windows, two of them in held-back samples, show no tick although file and export have `On`. The value in the file is right. The reason was found later (section 21 of `deviations.md`, `tick.md`): the window shows the tick when it is opened, but clears it when the focus leaves a frequency field and the two frequencies are different, by however little. The script had moved the focus. If Reverse is `On` too, the window never shows the tick, although file and export have `On`. Older samples have such channels, but none of them was opened in its window again.
- The header of a list isn't always the one of the export: RadioIDList has three names instead of four, HotKey_HotKey one more, RoamingZone one empty one less, and in Zone a space at the end is missing.
- For eight fields the first two samples that are named as their evidence are the same file, and for the seven of the two hot key lists no sample is named. Other samples do show all of them.
- "550 of 552 fields are sure" is about fields of windows. The columns of the exports are counted by themselves: 335 sure, 4 likely, 3 unknown.
- Digital Contact List 1: Call Type and TG/DMR ID have an exception (`All Call` behind a missing line) that isn't named in their own rows.
