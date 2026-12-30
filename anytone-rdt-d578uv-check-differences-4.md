<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 The RadioFoundry Authors -->

# AnyTone AT-D578UV `.rdt`: where the old decoder and the CPS differ, by the third plan

For whoever writes the new layout and the new decoder. It is about these files, which don't know `tick-*`, `long-*` and `wanted3-*` yet:

| SHA-256 | file |
|---|---|
| `2f09fa9590ebb42349c2d03c22944651d64cf40741e175670470bc9e49af93f0` | `anytone-rdt-d578uv-layout.json` |
| `39e0bde8c0f856dd071ad04e9571d5bd005404cb7a25750996470fc289071c65` | `anytone-rdt-d578uv-decode.py` |
| `fe246de6df03f23f648d3171cd717ffe5129d392517df7d2fc7664efc8eb52b4` | `anytone-rdt-d578uv-output.md` |

- Pictures are `pictures/<name>.png`, exports `exports/<sample>/<list>.CSV`, records `records/<sample>.json`, in the folder of the set and build. Columns count from 0.
- "Seen" means that a picture of the same sample shows this field on this line. "Taken over" means that no picture of this line does; the text says from where it is taken.
- In `export` the decoder gives the cells of all these channels as the CPS exports them. What differs is what the window shows, in `lists`.
- No difference: `second` (1424 samples) and `control` (292).

## All differences

Values, and in brackets the samples that have them.

| No. | Field | `added-wanted3`: main | `added-tick`: main | second, control, each | `first-set`: main | second, control, each | `main` | `opened-by-second`, `opened-by-control`, each |
|---|---|---|---|---|---|---|---|---|
| 1 | Channel: Talk Around(Simplex), Reverse `On` | 87 (8) | 394 (21) | 393 (20) | 1191 (36) | 335 (12) | 1171 (10) | 1100 (2) |
| 2 | Channel: Talk Around(Simplex), picture after two Tabs | | | | 1 (1) | | 1 (1) | |
| 3 | Channel: Band Width | 440 (11) | 464 (16) | 464 (16) | 1779 (36) | 530 (12) | 1220 (11) | 1102 (3) |
| 4 | Channel: Optional Signal | 420 (14) | 472 (16) | 472 (16) | 1708 (36) | 502 (12) | 665 (10) | 550 (2) |
| 5 | Channel: Squelch Mode, the window has no signal | 126 (14) | 264 (16) | 264 (16) | 989 (36) | 278 (12) | 393 (10) | 330 (2) |
| 6 | Channel: Squelch Mode, Reverse `On` and no tone in Encode | 28 (4) | 4 (4) | 4 (4) | 1 (1) | | | |
| 7 | Channel: Color Code | 8 (6) | 28 (16) | 28 (16) | 150 (35) | 52 (12) | 7 (5) | |
| 8 | the whole file | 3 files | | | | | | |

Number 8 also concerns `added-long`: 10 files of `main`, 2 of `second` and 2 of `control`.

**All values of `wanted3-02-*` are seen**, in the first pictures of the windows. In the other sets nearly all are taken over from the cells of the export named below, as the pictures of `wanted3-02-*` and `tick-*` show them for the same cells. Seen there are number 1 in `tick-06` and `tick-07` (14 values in `main`, 13 in each of the other builds), both values of number 2, and one value each of numbers 3 and 4, on line 23 of `tick-01-d` in each build.

## 1. Talk Around(Simplex) with Reverse `On`

**When:** the export has `On` for Talk Around(Simplex) (column 31) and `On` for Reverse (column 25). Channel type and frequencies don't matter.

**The CPS shows** no tick, from the first picture on. **The decoder gives** a tick.

**Where to see it:** `wanted3-02-ad12-random-first-004`, `-009`, `-011` and `-015`; `tick-07`, lines 1 to 4, in the first look of each. `anytone-rdt-d578uv-tick.md` and `-tick-looks.tsv` have more.

**For comparison:** with `On` and Reverse `Off` the first picture has the tick, and the decoder gives it.

## 2. Talk Around(Simplex) in two pictures that were taken after two Tabs

**When:** the export has `On`, Reverse is `Off`, the two frequencies differ, and the focus had left a frequency field before the picture was taken.

**The CPS shows** no tick in `random-13-30` (`first-set`, main, line 1) and in `wanted-08-alias-37` (`main`, line 3). **The decoder gives** a tick. Both are seen.

The first pictures of the same channels, made again as `tick-01-a` and `tick-01-b`, have the tick. So these two differ because of the moment when the picture was taken. The file is the same.

## 3. Band Width

**When:** Channel Type (column 4) is `A+D TX A`, `D+A TX D` or `D-Digital`, and the export has `25K` in column 6.

**The CPS shows** `12.5K`, greyed out. **The decoder gives** `25K`.

**Where to see it:**

| Channel Type | pictures |
|---|---|
| `A+D TX A` | `wanted3-02-ad25-plain-first-002` to `-005` |
| `D+A TX D` | `wanted3-02-da25-both-first-002` to `-005` |
| `D-Digital` | `wanted3-02-di25-both-first-002` to `-005` |

**For comparison:** for `A-Analog` the window shows what the export has.

## 4. Optional Signal

**When:** Channel Type is `A+D TX A` or `D+A TX D`, and the export has `DTMF`, `2Tone` or `5Tone` in column 15.

**The CPS shows** `Off`, greyed out. **The decoder gives** the text of the export.

**Where to see it:** `wanted3-02-ad12-both-first-012` to `-015`, `wanted3-02-da12-plain-first-012` to `-015`.

**For comparison:** `A-Analog` and `D-Digital` show what the export has.

## 5. Squelch Mode where the window has no signal

**When:** Channel Type is `A+D TX A` or `D+A TX D`, the export has `Optional Signal`, `CTC/DCS&Optional Signal` or `CTC/DCS|Optional Signal` in column 14, a signal other than `Off` in column 15, and a tone in CTCSS/DCS Decode (column 7). These are channels to which number 4 applies too.

**The CPS shows** `Carrier`. **The decoder gives** the text of the export.

**Where to see it:**

| export, column 14 | pictures |
|---|---|
| `Optional Signal` | `wanted3-02-ad12-plain-first-017`, `wanted3-02-da12-plain-first-017` |
| `CTC/DCS&Optional Signal` | `wanted3-02-ad12-plain-first-019`, `wanted3-02-da12-plain-first-019` |
| `CTC/DCS\|Optional Signal` | `wanted3-02-ad12-plain-first-021`, `wanted3-02-da12-plain-first-021` |

## 6. Squelch Mode with Reverse `On` and no tone in Encode

**When:** Reverse (column 25) is `On`, CTCSS/DCS Decode (column 7) has a tone, CTCSS/DCS Encode (column 8) is `Off`, and column 14 has `CTCSS/DCS`, `CTC/DCS&Optional Signal` or `CTC/DCS|Optional Signal`. Values that number 5 has already aren't counted here.

**The CPS shows** `Carrier`. **The decoder gives** the text of the export.

**Where to see it:**

| Channel Type | `CTCSS/DCS` | `CTC/DCS&Optional Signal` | `CTC/DCS\|Optional Signal` |
|---|---|---|---|
| `A-Analog` | `wanted3-02-an25-reverse-first-005`, `-015` | `wanted3-02-an25-reverse-first-019` | `wanted3-02-an25-reverse-first-021` |
| `D-Digital` | `wanted3-02-di12-reverse-first-005`, `-015` | `wanted3-02-di12-reverse-first-019` | `wanted3-02-di12-reverse-first-021` |
| `A+D TX A` | `wanted3-02-ad25-reverse-first-005`, `-015` | number 5 | number 5 |
| `D+A TX D` | `wanted3-02-da12-reverse-first-005`, `-015` | number 5 | number 5 |

Taken over: line 185 of `tick-01-d`, `-ok`, `-ok-at-once` and `-ok-after-1` in each build, and line 144 of `random-14` (`first-set`, main).

## 7. Color Code

**When:** the export has `15` in column 20, and `2` or `3` in column 45 (DMR MODE).

**The CPS shows** `0`. **The decoder gives** `15`.

**Where to see it:** all eight pictures that there are.

| column 45 | pictures |
|---|---|
| `2` | `wanted3-02-ad12-random-first-012`, `wanted3-02-ad25-random-first-007`, `wanted3-02-da12-random-first-023` |
| `3` | `wanted3-02-ad12-random-first-008`, `wanted3-02-an12-random-first-007`, `wanted3-02-an25-random-first-008`, `wanted3-02-di25-random-first-025`, `-031` |

## 8. Files that the decoder refuses

**When:** the Digital Contact List has 66,007 lines or more. That is every such open sample; the longest list that is read has 65,003 lines (`long-065003`).

**The CPS** opened all these files again and exported every line, in `DigitalContactList.CSV`. **The decoder ends** with "refused: the numbers of the records of DigitalContactList don't go up", and gives nothing for the whole file.

| set and build | samples |
|---|---|
| `added-long`, main | `long-066007`, `long-070013`, `long-070013-edited`, `long-100000`, `long-100003-filled`, `long-150029`, `long-200000`, `long-300007`, `long-500000`, `long-500001` |
| `added-long`, second and control | `long-070013`, `long-070013-edited` |
| `added-wanted3`, main | `wanted3-01-a`, `wanted3-01-b`, `wanted3-01-c` |

`long-500001` has 500,000 lines in the export. Because of the refusal nothing is known yet about how the decoder reads friends in far lines (`wanted3-01-*`).

## Where the decoder says "unknown" and pictures show the value

**Channel: Squelch Mode**, 448 values in the 28 samples `wanted3-02-*`, all seen. The layout names the condition: every text but `Carrier` in column 14, with `Off` in column 7. The pictures show:

| export, column 14 | what else | the window shows | values | for example |
|---|---|---|---|---|
| `CTCSS/DCS` | Reverse `On`, a tone in column 8 | `CTCSS/DCS` | 31 | `wanted3-02-ad12-both-first-004` |
| `CTCSS/DCS` | otherwise | `Carrier` | 81 | `wanted3-02-ad12-plain-first-004` |
| `Optional Signal` | the window shows a signal | `Optional Signal` | 42 | `wanted3-02-an12-plain-first-016` |
| `Optional Signal` | the window shows `Off` | `Carrier` | 70 | `wanted3-02-ad12-plain-first-006` |
| `CTC/DCS&Optional Signal` | the window shows a signal, Reverse `On`, a tone in column 8 | `CTC/DCS&Optional Signal` | 12 | `wanted3-02-an12-both-first-018` |
| `CTC/DCS&Optional Signal` | otherwise | `Carrier` | 100 | `wanted3-02-an12-plain-first-018` |
| `CTC/DCS\|Optional Signal` | the window shows a signal, Reverse `On`, a tone in column 8 | `CTC/DCS\|Optional Signal` | 14 | `wanted3-02-an12-both-first-020` |
| `CTC/DCS\|Optional Signal` | otherwise | `Carrier` | 98 | `wanted3-02-an12-plain-first-020` |

The same condition applies to a few values in other sets, none of them seen: 4 in 4 samples of `added-tick` in each build, 2 in 2 of `first-set` (main), 14 in 4 of `main` and of each `opened-by-*`.

**Digital Contact List 1: Call Type and TG/DMR ID**, line 3 of `edited-02` (`first-set`, each build): as the third list has it.

## Where the texts don't agree with the samples or the plan

1. **Output, on Talk Around(Simplex):** "it is ticked for `On` and not ticked for `Off`, whatever the other settings are". Number 1 shows otherwise, and so does the table of the third plan. It also says that `wanted-08-alias-37` and `random-13-30` are set aside by section 18 of the departures. The third plan sets no picture aside.
2. **Output, on Squelch Mode:** `Carrier` only "if CTCSS/DCS Decode is set and Optional Signal is `Off`". Numbers 5 and 6 show `Carrier` with a signal in the export too.
3. **Output, table of the fields, Channel: Band Width, Optional Signal and Color Code:** each is to be compared with its column of the export, "sure". Numbers 3, 4 and 7 show other values in the window, and the third plan has a table of them.
