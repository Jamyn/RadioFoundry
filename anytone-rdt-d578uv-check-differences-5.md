<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 The RadioFoundry Authors -->

# AnyTone AT-D578UV `.rdt`: the wrong values of the third set

For the author of the format. It says what the CPS shows and exports for every wrong value of the check of the third set (`third-set-check/<build>/differences.txt`), and who is right. The reports count 215 wrong values in `main` and 207 each in `second` and `control`.

- Pictures are `pictures/<name>.png`, exports `exports/<sample>/<list>.CSV`, records `records/<sample>.json`, in `third-set/<build>`. Columns of an export count from 0. In `HotKey_HotKey.CSV` the lines have one cell more than the head: column 4 is Call Object, 8 is Digi Call Type and 9 is Content of the window.
- The 207 of `second` and `control` are the same values in the same samples as in `main`. The hot key exports, the pictures of the hot keys and the APRS exports of these samples are the same, byte for byte, in all three builds. The other 8 of `main` are in `third-edited-09`, which the other two builds don't have.

## Summary

| Case | What | main | second, control, each | Who is right |
|---|---|---|---|---|
| 1 | Hot Key: Call Object, and column 4 of its export: the chosen contact stands on another line now, and its old line is empty | 104 | 104 | The check: empty. The decoder gives "unknown" |
| 2 | Columns 5 and 7 of the export of the hot keys, in the same samples | 100 | 100 | The check: an empty cell and `-1`. The decoder gives "unknown" |
| 3 | Hot Key: Digi Call Type, `Group Call` on a key of case 1 | 1 | 1 | The check. The window shows `Off` |
| 4 | Zone: A Channel, and columns 5, 6 and 7 of its export: the channel was moved, and its old line is empty | 8 | | The check: empty. The decoder gives "unknown" |
| 5 | APRS: APRS Map Icon, `_` | 2 | 2 | **The decoder**: `_` was typed and is exported. The window shows an empty box |

In cases 1, 2 and 4 the decoder claims nothing wrong; it says that the line of the other list doesn't exist, which is true. But the CPS shows and exports one and the same thing every time.

## 1. Hot Key: Call Object

**Samples:** `third-edited-02`, `-04`, `-06`, `-08`, `-10`; 52 keys, for each the box and the cell.

**How they came about.** The lists were imported. In the table Hot Key a contact was chosen by hand for each digital key (`<sample>-entered-keys-0` shows the names). The file was saved and opened. Then the list Contact/Talk Groups was edited, always with these steps: one line moved up, one line copied, and the copy inserted by the menu (Insert(Paste)). An inserted line moves every contact from there on down by one line. Nobody opened the table Hot Key in between. Then the file was saved, opened, exported and photographed.

| Sample | moved up | copied | inserted at line |
|---|---|---|---|
| `third-edited-02` | 34 | 4 | 34 |
| `third-edited-04` | 36 | 16 | 27 |
| `third-edited-06` | 17 | 36 | 17 |
| `third-edited-08` | 16 | 20 | 35 |
| `third-edited-10` | 13 | 8 | 13 |

**What the CPS shows.** The key doesn't go with its contact. It shows the contact that stands now on the line on which the chosen one stood:

- Nothing stands there now: the cell Call Object of the window is empty (white, without `Off`), and column 4 of the export is empty. All 52 wrong keys.
- Another contact stands there now: the window and the export have the name of that one. Four keys: `third-edited-02` key 11, `third-edited-06` keys 3 and 22, `third-edited-08` key 4. The decoder gives that name too.
- The same contact still stands there, because it is in front of the inserted line: six keys. The decoder is right.

There is no exception among the 62 keys with a chosen contact in these five samples. Call Type stays `Digital`, Mode stays `Call`, and Digi Call Type and Content stay as they were chosen, but for case 3.

**Where the empty cell isn't `Off`.** In `wanted-03-contact-a` (`main`) the chosen contact was *deleted*. There the keys 2 and 5 show `Off` in the window and in the export, and the decoder says so too. In the samples here the contact wasn't deleted, it stands one line further down.

**Other samples.** No open sample from before had a contact inserted after a hot key had been set. The rehearsal and the other edited samples of this set insert contacts but have no hot key with a contact. In `wanted-08-c`, `-d` and `-e` one contact was moved up after the keys were set, but no key had chosen it or the one above it; all keys show what was chosen. The other hot keys of the set, whose contact stands where it stood when it was chosen, are right.

All 62 keys. Lines are those of Contact/Talk Groups. "x" is a value on the list of wrong values: the third last column for case 1 (box and cell), then case 2 (both columns), then case 3.

| Sample | Key | Line of the chosen contact | Line of this contact now | Call Object, in window and export | Digi Call Type, export | Digi Call Type, window | 1 | 2 | 3 |
|---|---|---|---|---|---|---|---|---|---|
| `third-edited-02` | 1 | 3964 | 3965 | empty | `State Information` | `State Information` | x | x |  |
| `third-edited-02` | 3 | 8418 | 8419 | empty | `Off` | `Off` | x | x |  |
| `third-edited-02` | 8 | 4707 | 4708 | empty | `Hot Text` | `Hot Text` | x | x |  |
| `third-edited-02` | 10 | 3964 | 3965 | empty | `Hot Text` | `Hot Text` | x | x |  |
| `third-edited-02` | 11 | 33 | 35 | another contact, the one that is on line 33 now | `State Information` | `State Information` |  | x |  |
| `third-edited-02` | 13 | 2201 | 2202 | empty | `Call Tip` | `Call Tip` | x | x |  |
| `third-edited-02` | 18 | 29 | 29 | the contact chosen | `Hot Text` | `Hot Text` |  | x |  |
| `third-edited-02` | 20 | 3964 | 3965 | empty | `Hot Text` | `Hot Text` | x | x |  |
| `third-edited-02` | 22 | 8 | 8 | the contact chosen | `State Information` | `State Information` |  | x |  |
| `third-edited-02` | 23 | 8418 | 8419 | empty | `State Information` | `State Information` | x | x |  |
| `third-edited-04` | 2 | 9797 | 9798 | empty | `Hot Text` | `Hot Text` | x |  |  |
| `third-edited-04` | 3 | 9448 | 9449 | empty | `Hot Text` | `Hot Text` | x |  |  |
| `third-edited-04` | 5 | 5102 | 5103 | empty | `State Information` | `State Information` | x |  |  |
| `third-edited-04` | 6 | 8544 | 8545 | empty | `State Information` | `State Information` | x |  |  |
| `third-edited-04` | 9 | 8544 | 8545 | empty | `Hot Text` | `Hot Text` | x |  |  |
| `third-edited-04` | 11 | 10 | 10 | the contact chosen | `Hot Text` | `Hot Text` |  |  |  |
| `third-edited-04` | 13 | 2397 | 2398 | empty | `Off` | `Off` | x |  |  |
| `third-edited-04` | 14 | 5936 | 5937 | empty | `Call Tip` | `Call Tip` | x |  |  |
| `third-edited-04` | 15 | 3419 | 3420 | empty | `State Information` | `State Information` | x |  |  |
| `third-edited-04` | 18 | 1850 | 1851 | empty | `Group Call` | `Off` | x |  | x |
| `third-edited-04` | 20 | 9797 | 9798 | empty | `State Information` | `State Information` | x |  |  |
| `third-edited-04` | 21 | 6422 | 6423 | empty | `Hot Text` | `Hot Text` | x |  |  |
| `third-edited-06` | 1 | 8838 | 8839 | empty | `State Information` | `State Information` | x | x |  |
| `third-edited-06` | 2 | 26 | 27 | empty | `Hot Text` | `Hot Text` | x | x |  |
| `third-edited-06` | 3 | 17 | 16 | another contact, the one that is on line 17 now | `State Information` | `State Information` |  | x |  |
| `third-edited-06` | 5 | 3498 | 3499 | empty | `Off` | `Off` | x | x |  |
| `third-edited-06` | 6 | 3498 | 3499 | empty | `Hot Text` | `Hot Text` | x | x |  |
| `third-edited-06` | 8 | 3498 | 3499 | empty | `Hot Text` | `Hot Text` | x | x |  |
| `third-edited-06` | 9 | 7732 | 7733 | empty | `State Information` | `State Information` | x | x |  |
| `third-edited-06` | 10 | 3079 | 3080 | empty | `State Information` | `State Information` | x | x |  |
| `third-edited-06` | 14 | 26 | 27 | empty | `Hot Text` | `Hot Text` | x | x |  |
| `third-edited-06` | 17 | 9664 | 9665 | empty | `Off` | `Off` | x | x |  |
| `third-edited-06` | 18 | 36 | 17 and 37 | empty | `Call Tip` | `Call Tip` | x | x |  |
| `third-edited-06` | 22 | 17 | 16 | another contact, the one that is on line 17 now | `Off` | `Off` |  | x |  |
| `third-edited-06` | 23 | 7732 | 7733 | empty | `Hot Text` | `Hot Text` | x | x |  |
| `third-edited-08` | 1 | 1082 | 1083 | empty | `Call Tip` | `Call Tip` | x | x |  |
| `third-edited-08` | 2 | 8435 | 8436 | empty | `Off` | `Off` | x | x |  |
| `third-edited-08` | 4 | 36 | 37 | another contact, the one that is on line 36 now | `State Information` | `State Information` |  | x |  |
| `third-edited-08` | 6 | 20 | 20 and 35 | the contact chosen | `Person Call` | `Person Call` |  | x |  |
| `third-edited-08` | 8 | 2067 | 2068 | empty | `Hot Text` | `Hot Text` | x | x |  |
| `third-edited-08` | 9 | 24 | 24 | the contact chosen | `State Information` | `State Information` |  | x |  |
| `third-edited-08` | 10 | 7295 | 7296 | empty | `Hot Text` | `Hot Text` | x | x |  |
| `third-edited-08` | 11 | 3000 | 3001 | empty | `State Information` | `State Information` | x | x |  |
| `third-edited-08` | 13 | 3000 | 3001 | empty | `Hot Text` | `Hot Text` | x | x |  |
| `third-edited-08` | 14 | 8435 | 8436 | empty | `State Information` | `State Information` | x | x |  |
| `third-edited-08` | 16 | 8435 | 8436 | empty | `Hot Text` | `Hot Text` | x | x |  |
| `third-edited-08` | 18 | 9158 | 9159 | empty | `Off` | `Off` | x | x |  |
| `third-edited-08` | 19 | 3000 | 3001 | empty | `Hot Text` | `Hot Text` | x | x |  |
| `third-edited-08` | 20 | 1 | 1 | the contact chosen | `Hot Text` | `Hot Text` |  | x |  |
| `third-edited-08` | 22 | 2579 | 2580 | empty | `Call Tip` | `Call Tip` | x | x |  |
| `third-edited-08` | 24 | 6048 | 6049 | empty | `Call Tip` | `Call Tip` | x | x |  |
| `third-edited-10` | 1 | 4955 | 4956 | empty | `State Information` | `State Information` | x | x |  |
| `third-edited-10` | 3 | 4955 | 4956 | empty | `Hot Text` | `Hot Text` | x | x |  |
| `third-edited-10` | 9 | 6334 | 6335 | empty | `Hot Text` | `Hot Text` | x | x |  |
| `third-edited-10` | 10 | 2311 | 2312 | empty | `State Information` | `State Information` | x | x |  |
| `third-edited-10` | 11 | 7897 | 7898 | empty | `Call Tip` | `Call Tip` | x | x |  |
| `third-edited-10` | 12 | 2278 | 2279 | empty | `Hot Text` | `Hot Text` | x | x |  |
| `third-edited-10` | 14 | 8359 | 8360 | empty | `Hot Text` | `Hot Text` | x | x |  |
| `third-edited-10` | 16 | 3681 | 3682 | empty | `State Information` | `State Information` | x | x |  |
| `third-edited-10` | 20 | 2311 | 2312 | empty | `Hot Text` | `Hot Text` | x | x |  |
| `third-edited-10` | 22 | 8359 | 8360 | empty | `Hot Text` | `Hot Text` | x | x |  |
| `third-edited-10` | 23 | 92 | 93 | empty | `State Information` | `State Information` | x | x |  |

## 2. Columns 5 and 7 of the export of the hot keys

No window shows them. In the head of the export they are "Call Object Call Type" and "Digi Call Type"; what they hold is the call type and the TG/DMR ID of a contact. It isn't the contact of the same line. In all exports of digital keys in all open sets and in this one (1,334 lines of digital keys, each build counted), without an exception:

| Key 1 | Columns 5 and 7 of every digital key |
|---|---|
| Digital, and its contact is there | call type and TG/DMR ID of the contact **of key 1** (453 lines, for example `third-random-01`) |
| `Menu` (725 lines, for example `third-random-03`), or Digital with `Off` (1 line, `cell-hotkey-call-type-2-1`) | empty, and `-1` |
| Digital, and its Call Object is empty (case 1) | empty, and `-1` (150 lines, only in this set, all three builds together) |
| `Call`, Analog | `wanted-04-b` only: `Group Call` and `4660` in 5 lines |

Analog keys have two empty cells there, always.

The wrong values are the third row: `third-edited-02`, `-06`, `-08` and `-10`, in which key 1 is digital and lost its contact as in case 1. All digital keys of these samples are concerned, 50 in all, also those whose own contact is still there. In `third-edited-04` key 1 is a `Menu` key, and there the decoder is right for all keys, though 11 of them lost their contact.

## 3. Hot Key: Digi Call Type

`third-edited-04`, key 18 (in the window: `Fun Key+#`). Chosen by hand: a contact, and Digi Call Type `Group Call`. It lost its contact as in case 1.

- Window (`third-edited-04-keys-0`): Call Object empty, Digi Call Type `Off`.
- Export: Call Object empty, column 8 `Group Call`.
- Decoder: `Group Call` for the window; its cell of the export is right.

**The check is right**: the window shows `Off`. The same is known with `Off` in Call Object: `wanted-03-contact-a`, keys 2 and 5, window `Off`, export `Group Call`. Here Call Object isn't `Off` but empty, and the window does the same. It is the only key of the set with an empty Call Object and `Group Call`. With an empty Call Object the other types show as they were chosen: `Hot Text` (23 keys), `State Information` (15), `Call Tip` (7), `Off` (6). No key has `Person Call` or `All Call` with an empty Call Object, so nobody can say what the window shows then.

## 4. Zone: A Channel

**Sample:** `third-edited-09`, zones 4 and 21.

**How it came about.** The zones and channels were imported. In both zones A Channel was the channel of line 13. Nobody opened a window of a zone. The file was saved and opened, and then, in this order, the list Channel was edited: line 24 deleted; line 34 copied and inserted at line 6, so that the channel of line 13 came to line 14 and line 13 was empty; "Move Down" on the empty line 13, which brought the channel back to line 13 and left line 14 empty; line 2 copied; line 21 copied and inserted at line 17; a line pasted on line 29. After that line 14 has no channel, and the channel stands on line 13 again.

**What the CPS shows.** The zones went along with the inserted line, but not with the move of the empty line: they lost the channel, though it is still in the list.

- Export, zones 4 and 21: columns 5, 6 and 7 (name and both frequencies of A Channel) are empty. The member that was this channel is an empty name in column 2: place 3 of 12 in zone 4, place 8 of 19 in zone 21.
- No picture shows the window of a zone in this sample.
- Decoder: "unknown" for the three cells and the box.

**What is right in the same sample.** Zones 11, 12, 13 and 25 and the scan lists 3 and 19 have the same channel as a member only. Its name is empty there in the same way (places 18, 11, 1 and 5; 11 and 6), and the decoder has all of them right. They differ from zones 4 and 21 only in that their A Channel is another channel. B Channel is right in all ten zones; it is the first channel of the list, because the import doesn't take it.

**Other samples.** The export has an empty A Channel nowhere else: in no open sample from before, and in no other sample of this set. In the twelve edited samples 92 zones have an A Channel that is named, and all are right; for 91 of them the channel stands on another line than in the import. In `third-edited-01` and `-10` an empty line was moved down in the same way. The channel below it was a member of zone 20 and scan lists 7, 16 and 20 in the first and of scan list 30 in the second, but no A Channel; the export has an empty name for it there, and the decoder is right. In `-07` and `-11` too an empty line was moved down, but a line inserted further up afterwards brought the channel back to its old line; there the zone and the scan list still have its name. A B Channel that is empty in the export is known from `wanted2-01` to `-04`.

## 5. APRS: APRS Map Icon

**Samples:** `third-random-05` and `third-random-17`, in all three builds.

- Typed by hand: `_`. The box had `_` after typing, by the record.
- Export, `APRS.CSV`, column 53: `_`.
- Window opened again (`third-random-05-first-098`, `third-random-17-first-098`): the box is white, without a single dot. The text that the script copied out of this window later is `_` (record, `read_again`).
- Decoder: `_`.

**The decoder is right**: `_` is what was typed, what the CPS exports and what can be copied out of the window opened again. This box doesn't show the lowest rows of a letter, and the line of `_` is there. (Corrected on 2027-01-01: this text said it of every box of one line. Only the two small boxes of APRS hide `_`, this one and APRS Symbol Table.) `j` and `(` lose their lowest rows in the same box. The open sets from before have 26 pictures of this window with `_` as the icon, in all three builds, 13 taken right after typing and 13 after the file was opened again (`edited-10`, `random-04`, `-07` and `-13` of the first set, `fresh-random-12`, `tick-01-a`, `wanted-08-a`), and none has a dot there. So the picture doesn't show that the field is empty; it shows nothing about it.

## What can't be told from what the CPS gave back

- What the window of a zone shows for A Channel in case 4. The window wasn't opened.
- Digi Call Type in the window with an empty Call Object and `Person Call` or `All Call`.
- Columns 5 and 7 if key 1 names a line on which *another* contact stands now. In this set key 1 always lost its contact altogether, or never had one.
- What becomes of a hot key whose contact is moved, or cut and pasted somewhere else, if a second contact doesn't come to its line.
