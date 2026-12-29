<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 The RadioFoundry Authors -->

# AnyTone AT-D578UV `.rdt`: found after the freeze

What is found after the layout is frozen is written here, never into the frozen files.

## The first attempt at the held-back check (2026-12-29)

The held-back samples were decrypted after the tag `anytone-rdt-d578uv-layout-frozen` was public. **The check wasn't run, because the table of expected values couldn't be made.** The decoder hasn't read any held-back sample.

- `anytone-rdt-d578uv-expect.py` stops with "Unread: number of the line" on every `random-*` sample: 24 of main, 6 of second, 6 of control. It makes the table for all `edited-*` samples. The cause: for the table "2Tone, Decode" it takes the first picture of a table that the sample has. In these samples the first one is a table of the window Hot Key, and the right picture comes later. No open sample has both kinds of table, so neither the test of the checker nor the rehearsal with open samples showed it. The right pictures were tried by themselves, with counts as the only output: all 36 can be read, 1,728 cells, none left over.
- In `edited-02`, in all three builds, the picture of the window opened again and the rule for the export differ in two fields: Digital Contact List 1: Call Type and TG/DMR ID. By the rules the picture counts there. In the other held-back samples whose table could be made there is no such difference. What the decoder gives for this sample isn't known.

By section 14 of `anytone-rdt-d578uv-deviations.md` nothing that is frozen changes after the tag. So the check isn't passed.
