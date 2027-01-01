<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 The RadioFoundry Authors -->

# AnyTone AT-D578UV: what no picture of a window shows

An export of the CPS and the window of the same record can say different things. This is a list of the fields and conditions for which an export has a value, and for which the open samples don't tell what the window has: neither a picture of such a window, nor at least two pictures of the same case from which a rule can be read. It was made from the exports, records and pictures of all open samples (`main`, `second`, `control`, `first-set`, `opened-by-*`, `tick-*`, `long-*`, `wanted3-*`, `zonebox-*`) and from the notes on them.

Columns of an export count from 0; the first one has the number of the line. "Not in any export" means: none of the open samples has it. Whether the CPS takes it from an import isn't known then, unless it is said.

What would settle a case is always the same: two samples or more with it, whose windows are opened again and photographed at once.

## Cases that open exports have

### 1. Digital Contact List 1: Call Type and TG/DMR ID of an "All Call" behind a missing line

**When:** the export has `All Call` in column 8, and at least one line with a smaller number was deleted or never filled.

**What there is:** one sample, `edited-02` of `first-set`, line 3, whose line 2 was deleted; the same in the main, the second and the control build. Its window shows `Group Call` and an empty TG/DMR ID (`edited-02-0`), other than the export. That is one case seen three times. It doesn't tell whether every such contact is shown so, whether it matters how many lines are missing or where, or whether something else in that sample is the cause.

**Where else, without a picture of that line:** `long-070013-edited`, line 38054, in all three builds; `wanted3-01-c`, line 138526.

With no line missing in front, the windows show the call type and the ID of the export.

### 2. Digital Contact List 1: Call Alert of an "All Call" with `Ring`

**When:** the export has `All Call` in column 8 and `Ring` in column 9.

**What there is:** `long-030017`, line 26589; `long-065003`, line 21404; `long-066007`, line 63963; `wanted-17-import`, line 2. No window of these lines was opened again.

For `All Call` with `Online Alert`, and for `Group Call` with `Online Alert`, pictures show `None` in the window. So it is likely here too, but nothing shows it.

### 3. GPS Roaming: Radius in feet, for 88 numbers

**When:** Distance Unit in the tab GPS/Ranging is `Inch System`. The export has metres (column 10), the window whole feet.

**What there is:** 103 pictures in feet. They agree with a foot of 0.3048 m, which is 3.2808398 feet to a metre, and also with the usual figure of 3.28084, both rounded half up. The two figures give different numbers for 88 of the numbers of metres up to 30000: the smallest is 12500, the largest 29791. No picture shows one of them.

**Where, without a picture of that line:** `random-15` of `first-set`, line 8, in all three builds.

### 4. GPS Roaming: Radius, if the unit isn't seen

**When:** something could have changed Distance Unit, and the tab GPS/Ranging wasn't opened again. The export has metres in any case and doesn't have the unit; the window has metres or feet.

**What there is:** 69 samples of each build in which something was changed that isn't in a window of the codeplug: 34 `program-band-*` (the frequency mode) and 35 with the options, the extended functions, the model or a new codeplug (`program-option-*`, `program-options-none-*`, `program-extended-all-*`, `program-mode-unique-*`, `program-default-channel-*`, `program-new-*`, `program-talker_alias-*`, `program-zone_hide-*`); and the files that `tick-01-a` to `tick-01-d` saved after OK (`tick-01-a-ok`, `-ok-at-once`, `-ok-after-1` and the same for b, c and d).

### 5. Channel: 2TONE Decode, if the table 2Tone, Decode isn't seen

**When:** the table on the tab Decode of the window 2Tone could have changed and wasn't opened again. The export of the channels has a number in column 34. The window shows this number if the table has something on that line, the first line that has something for a 0, and nothing if the table is empty. The table itself has no export.

**What there is:** `program-band-01-filled`, `-04-filled`, `-08-filled` and `-14-filled`, in each build; the files that `tick-01-a` to `-d` saved after OK.

### 6. AM Air: Name, behind a missing line or after an edit of the list

**When:** a line with a smaller number is missing, or lines of this list were deleted, moved or inserted. The export has a name in column 3, but it can be that of another line, or none: `wanted-03-am-b` shows it, and its window is the only place that has the right name.

**What there is:** the lines of `edit-am-copy`, `edit-am-cut-2`, `edit-am-cut-paste`, `edit-am-delete-*` and others whose windows weren't opened again.

### 7. Channel VFO A and B

**When:** always. Lines 4001 and 4002 of the export of channels have a value in every column. The CPS opens a window for each of them, like that of any channel. Its title ends with `VFO A` for line 4001 and with `VFO B` for line 4002, where other channels have their number.

When this list was made no open sample had a picture of such a window. Now 13 do: `asked4-a1-a` to `-d`, two each, and five of the third set. They show that 44 of the 45 fields with a column behave as in every other channel, each with two different values at least. For **Reverse** they don't: none has a tick. So what is left without a picture is Reverse with `On` in these two lines, and the 13 fields without a column in a window that stays closed. An earlier version of this list said that no window had been found for these lines. That was wrong.

**What there is:** the export of every sample has both lines.

## Cases that no open export has

| field | condition | what is known beside it |
|---|---|---|
| Channel: DMR MODE | column 45 has 1 and Simplex (column 36) is `On` | 1 with `Off` is shown as `Repeater` |
| Channel: DMR MODE | column 45 has 2 or 3 and Simplex is `Off` | 2 and 3 with `On` are shown as `DCDM/Double Slot` and `DCDM TS split` |
| Channel: DTMF ID, 2Tone ID, 5Tone ID | the number in column 16, 17 or 18 is one that DTMF Encode, 2Tone Encode or 5Tone Encode doesn't have, though the list has others | if the list has the line, its number is shown; if the list is empty, nothing |
| Channel: 2TONE Decode | column 34 has a number other than 0 of a line on which the table has nothing, though it has something on others | for 0 the first line that has something is shown |
| Channel: R5toneBot, R5ToneEot | column 47 or 48 has a number other than 0, and the list 5Tone Encode is empty | for 0 pictures show the box; with codes in the list, the one on the line after the number is shown |
| Zone: B Channel | the cell is empty, the zone has members, and the first of them hasn't the lowest number | where the first member has the lowest number, it is shown |
| Hot Key: Content | column 9 has the number of a message, or of a line of State Information, that isn't there | 0 is shown as `Off`, a line that is there with its text |
| Hot Key: Digi Call Type | `Person Call` or `All Call` in column 8 and `Off` as Call Object | `Group Call` with `Off` is shown as `Off`, in two pictures |
| Contact/Talk Groups: Call Alert | `Group Call` with `Ring`; `All Call` with `Ring` or `Online Alert` | `Group Call` with `Online Alert` is shown as `None` |
| Digital Contact List 1: Call Alert | `Group Call` or `All Call` with `Online Reminder`, `Group Call` with `Ring` | `Online Alert` with both is shown as `None` |
| any choice that the export gives as a number | a number that no open sample has | |
| Roaming Zone: the members | names with the sign `\|` in them, which also stands between two names in column 2, so that the cell can be read in more than one way | |
