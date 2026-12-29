<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 The RadioFoundry Authors -->

# AnyTone AT-D578UV `.rdt`: where the decoder and the CPS differ in the first set of held-back samples

For whoever wrote the layout and the decoder (`anytone-rdt-d578uv-deviations.md`, sections 14 and 17). It is about these two files, the ones that were frozen:

| SHA-256 | file |
|---|---|
| `9b53f0f705114f2e4973047d6b06973b646b929a93574c91ce25a08566e45b2f` | `anytone-rdt-d578uv-layout.json` |
| `a7204843ccd139c19b48a123eba58567e31ac55c65133d30b383e0d22e3115af` | `anytone-rdt-d578uv-decode.py` |

- The samples are those of `first-set`: 36 of `main`, 12 of `second` and 12 of `control`. Pictures are `pictures/<name>.png`, exports `exports/<sample>/<list>.CSV`, in the folder of the build. Without another word it is `first-set/main`. Columns count from 0.
- "Seen" means that a picture of the same sample shows this field on this line. "Taken over" means that no picture does; the text says from where it is taken.
- In the open samples of all builds (4200, 1424, 292, 781 and 781) there is no difference between these two files and the CPS.

## All differences

Values, and in brackets the samples that have them.

| No. | Field | main | second | control |
|---|---|---|---|---|
| 1 | APRS, column 52, `APRS Symbol Table` | 15 (15) | 5 (5) | 5 (5) |

## 1. APRS, column 52, `APRS Symbol Table`

**When:** the letter is one of `0`, `4`, `6`, `7`, `9`, `C`, `D`, `E`.

**The CPS exports** this letter in column 52 of `APRS.CSV`, and shows the same letter in the box APRS Symbol Table of the window APRS. **The decoder gives** in `export[52]` `{"unknown": "code 54"}` for `6`, and in the same way for the others, each with the number of the letter in ASCII. In `fields` it gives the letter for `APRS: APRS Symbol Table`, as the window shows it.

**Where to see it:** all values are in the export, and all of them are seen. None is taken over.

| letter | samples: pictures |
|---|---|
| `0` | `random-15-78` |
| `4` | `random-01-78`, `random-22-78`, `random-23-78` |
| `6` | `edited-10-4`, `random-10-78` |
| `7` | `random-17-78`, `random-20-78` |
| `9` | `edited-12-8`, `random-11-78` |
| `C` | `random-02-78` |
| `D` | `random-24-78` |
| `E` | `random-05-78`, `random-09-78`, `random-13-78` |

In `second` and in `control`: `edited-10-4`, `edited-12-8`, `random-11-78`, `random-15-78`, `random-23-78`.

**For comparison:** with `/`, `2`, `3`, `5`, `8`, `A`, `B`, `F` and `\` the decoder gives the letter of the export, for example in `random-06`, `random-07` and `random-18`. These nine are the letters that the samples opened before have.

## Where the decoder says "unknown" and pictures of the first set show the value

These are values for which the layout names a condition with "no picture shows that". The first set has pictures that do. The numbers are all values of the first set to which the condition applies; "seen" are those with a picture of their own.

| No. | Field and condition | the window shows | main: values (samples), seen | second and control, each |
|---|---|---|---|---|
| 2 | Channel: Talk Around(Simplex): `On` in column 31, `0` in column 45 (DMR MODE), Channel Type `A-Analog`, `A+D TX A` or `D+A TX D` | a tick | 452 (36), 11 | 119 (12), 4 |
| 3 | Channel: Squelch Mode: `Optional Signal` in column 14, column 15 (Optional Signal) `Off` | `Carrier` | 258 (35), 1 | 63 (12), 1 |
| 4 | Channel: Squelch Mode: `CTC/DCS&Optional Signal` or `CTC/DCS\|Optional Signal`, column 15 `Off`, another Channel Type than `D-Digital` | `Carrier` | 355 (36), 1 | 103 (12), 0 |
| 5 | Channel: Squelch Mode: `CTCSS/DCS`, column 15 `Off`, `D-Digital` | `CTCSS/DCS` | 68 (29), 1 | 20 (9), 1 |
| 6 | Digital Contact List 1: Call Alert: `Online Alert` in column 9, `All Call` in column 8 | `None` | 6 (6), 6 | 3 (3), 3 |

### 2. Channel: Talk Around(Simplex)

| Channel Type | column 36 (Simplex) | line: pictures |
|---|---|---|
| `A+D TX A` | `On` | 1: `edited-04-12`, `random-15-30`; 3: `random-09-32` |
| `A+D TX A` | `Off` | 3: `random-03-32` |
| `A-Analog` | `On` | 1: `random-18-30`; 2: `edited-10-9`, `random-01-31`; 3: `random-06-32` |
| `A-Analog` | `Off` | 2: `random-02-31`, `random-22-31` |
| `D+A TX D` | `On` | 1: `random-16-30` |

In `second` and `control`: `edited-04-12`, `edited-10-9`, `random-03-32`, `random-15-30`. All of them show the tick. No picture shows `D+A TX D` with Simplex `Off`; for it the tick is taken over from the other types.

**Two pictures show no tick although the export has `On`:** `wanted-08-alias-37` in the open samples of `main`, line 3, and `random-13-30`, line 1, which is `D-Digital` with DMR MODE 1. Both show the window after something was done in it: the box Transmit Frequency was used last, and Transmit and Receive Frequency differ. The pictures of the same two windows before OK, `wanted-08-alias-entered-44` and `random-13-entered-30`, have the tick, and both records name the field under `same`. In `random-11-32` and `random-16-32` the same box was used last, the two frequencies are equal, and the tick is there. So these two pictures don't show what the window has when it is opened.

### 3 to 5. Channel: Squelch Mode

| No. | Channel Type | column 14 | line: picture |
|---|---|---|---|
| 3 | `A+D TX A` | `Optional Signal` | 1: `edited-04-12`, in all three builds |
| 4 | `A-Analog` | `CTC/DCS&Optional Signal` | 1: `edited-07-12` |
| 5 | `D-Digital` | `CTCSS/DCS` | 3: `random-11-32`, in all three builds |

Each case has one picture (the same one in several builds). Three more fit numbers 3 and 4: with `D-Digital` and Optional Signal `Off` the window shows `Carrier` in `random-06-30` and `random-20-30`, and in the open sample `wanted-08-c-35`. The other channel types of numbers 3 and 4 are taken over from these.

### 6. Digital Contact List 1: Call Alert

Line 1: `random-05-69`; line 2: `random-07-70`, `random-16-70`, `random-23-70`; line 3: `random-17-71`. In `second` and `control` `random-07-70` and `random-23-70`.

`edited-02-0`, line 3, in all three builds, has `All Call` in the export too, and shows `None`, but it is no evidence: it shows the window after something was done in it. The picture has `Group Call` and an empty box TG/DMR ID with the caret in it. The export has `All Call` and an ID, and the pictures of all other contacts with `All Call` show the ID in grey, in a box that can't be used. The picture before OK of the same line has `All Call` as well. For Call Type and TG/DMR ID the decoder gives what the export has.

No picture shows a contact of the list Contact/Talk Groups with `All Call` and `Online Alert`.

## Where the texts don't agree with the samples

1. **Output, "Fields that may be unknown": "A code that no sample has. This is a sign of a damaged file, or of a setting that can't be made in the CPS."** The letters of number 1 were made in the CPS, by typing them into the box.
2. **Layout, APRS Symbol Table.** The table of the settings says "one letter" for this place, the table of the columns of `APRS.CSV` names nine letters for the same place.
3. **Output, "Boxes that depend on a second setting"**, and the layout at the same fields: the column "unknown" has the cases of numbers 2 to 6, which are seen now. For Talk Around it says "one picture shows it not ticked"; see number 2 for what that picture shows.
4. **Layout, condition of Talk Around(Simplex):** it writes "Channel: DMR MODE ... is 0 (DMO/simplex)". With 0 and Simplex `Off` the window of the channel shows `Repeater` for DMR MODE, for example `random-03-32`. The output text says it by the number in `export[45]`.
5. **GPS Roaming: Radius with `Inch System`.** The layout says that the window shows metres times 10000/3048, rounded. All 79 pictures in feet, open samples and first set, agree with that, and just as well with metres times 3.28084; they only say that the factor is between 3.2808394 (`random-17-56`) and 3.2808418 (`random-10-56`). For 46 of the numbers up to 30000 the two give different feet. One of them is in the first set, `random-15`, line 8, in all three builds. No picture shows this line. What the CPS shows there isn't known.
6. **Output, table of the fields, GPS Roaming: Radius** is named as compared with the export "in other words"; with `Inch System` it is another number, as the text above that table says.
