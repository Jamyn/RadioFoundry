<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 The RadioFoundry Authors -->

# AnyTone AT-D578UV: proposals for the rules of the next check

For whoever writes the next plan. None of these is a rule. `anytone-rdt-d578uv-expect.py` has each behind a word of its own, `--proposal WORD`, and without the word it does what the frozen files of the third plan did: with the readings of the third set its three tables have the same values as the ones that the check ran with. A table that was made with a word names it. `anytone-rdt-d578uv-check.py` refuses such a table unless it gets `--proposals`; then the report says at the beginning which ones were on and how many values rest on each, and its last line is `PASSED, WITH PROPOSALS THAT NO PLAN HAS` or the same with `NOT PASSED`.

| | word | what it changes | can a value pass that didn't before? |
|---|---|---|---|
| 1 | `underscore` | a box of one line can't show `_` | yes |
| 2 | `missing-member` | a group whose only member is gone | yes, a value that had no source gets one |
| 3 | `edge` | a mark for a text at the edge of its box | yes, a place that stayed open can be settled. Other readings that counted before don't any more |

Number 4 is not a change of the check but a question that the next plan has to answer.

## 1. A text that its box can't show

**Which boxes and which letters.** A box of one line shows its text only down to one row below the line on which the letters stand. `_` lies lower. So a box with nothing but `_` in it is white, without a dot. Within a text `_` leaves an empty gap. `j`, `g`, `y`, `(` and `,` lose their lowest dots but are still seen. The box with several lines (Prefabricated SMS) and the cells of the tables haven't been tried with `_`: no open sample has one there.

**How that was found.** APRS Map Icon is the only field with `_` as its text in the open samples. (Inside a longer text `_` is in three more, `text-codepage-channels`, `-contacts` and `-messages`, and no picture was taken of them.) In the sets from before the third plan there are 26 pictures of it, in all builds: 13 taken right after `_` was typed, 13 after the file was opened again (`edited-10`, `random-04`, `random-07` and `random-13` of the first set, `fresh-random-12`, `tick-01-a`, `wanted-08-a`). None has a dot. The record has `_` for the box each time, and the export too. In the third set it is `third-random-05` and `third-random-17`.

**What is compared with what.** If all readings say that a box of one line is empty, and the cell of the export for the same field has nothing but `_`, the decoder's value for the window is compared with that cell. An empty text is a wrong value then. In every other case the picture is the judge, as before. If the export is empty and the box too, `_` is a wrong value.

**What such a value may be counted as.** It isn't confirmed by a picture. It belongs among the values with a source other than their picture, with a number of its own in the report. It shouldn't count as one of the two different values that a field needs to be checked by pictures.

**What would be needed besides.** The same for a text that has `_` between other letters: the letters would be compared with the picture and the gap with the export. It isn't made. A sample for it is asked for in `anytone-rdt-d578uv-samples-asked-4.md`.

## 2. A group whose only member is gone

**Where.** Receive Group Call List, if the group had one member and the contact isn't on that line any more. The export has an empty name and the ID `-1`.

**What is compared with what.** The members in the decoder's output with the export: one member that is missing. Without the word nothing tells which member it is, only that there is one.

**The other side of it.** For Zone, Scan List and Roaming Zone the cells of a list without a member and of one whose only member is gone look the same: empty. With the word the table says there that the number of members can't be told. No sample has it. It is a value without a source then, so a set with one wouldn't pass, and the plan has to say what is to be done. Samples are asked for.

## 3. A text at the edge of its box: `(edge)`

**What is missing.** The reading text of the third plan has `(cut)` for a text that goes on, and nothing for a text of which nobody can see whether it goes on. In 62 of the 95 places that stayed open the third look said just that.

**The mark.** `(edge)` beside a letter: this letter is whole, and nobody can see whether another one follows. It is right if the text ends there, and if it goes on with nothing of it to be seen. The letter itself is compared.

**When it holds.** That can be measured. Letters have no more than one empty column between them, and with one space no more than four. So with 1 to 4 empty columns between the last dot and the edge one more letter could be hidden, and with 5 it couldn't, unless there are two spaces. If the letter touches the edge, it can be a part of another one. But no part of a letter looks the same as another whole letter: the nearest are `l` and a part of `I` or `d`, and they differ in at least one dot by half the ink. So the reader compares the letter with the same one elsewhere.

**What is stricter.** With the word on, `(cut)` counts only if something of a further letter is seen, or a letter is seen in part. Before, a whole letter could be left out if it ended up to four dots before the edge. Every whole letter is compared now, and a reader who leaves one out is wrong.

**What is left open to the reader's eye.** If all that is seen of another letter is so pale that it has no more than a third of the ink, both `(cut)` and `(edge)` count. The same if the dots of two letters meet in the last column. The letters that are written are compared in any case.

**Where.** In boxes of one line on the right side; in the columns Call Object and Content of Hot Key on both. No other cell can cut a text: with the longest text that the CPS takes in them, all of the widest letter, it has room. Names have up to 16 letters, State Content up to 32.

**What it was tried on.** 6,040 texts near an edge in boxes and cells of the main build, from five open sets: at least one way to write each of them down, and no wrong letter, letter too many or letter too few that counted. The drawing of the letters gave the columns of the picture in every cell of the third set too. The test has it (`check-test.py`, part `edge`).

**What the author of the second reader's program has to be told.** The program would have to write the mark too. In words of `anytone-rdt-d578uv-reading.md`:

> If the form has the line `# with (edge)`, the section "Texts at an edge" holds in place of the point about texts that are too long. Count the empty columns between the last dot of the text and the end of the room; the section says where the room ends in a box, in Call Object and in Content. None, and the last letter is dot for dot a whole one: the letter and `(edge)`. None, and it isn't: leave it out and write `(cut)` in its place. 1 to 4: the letter and `(edge)`. 5 or more: nothing. In Call Object and Content the left side is done in the same way. Never infer from the width of the text, from its place in the middle or from another picture whether it goes on. If the form hasn't that line, the program writes `(cut)` as before and never `(edge)`.

**What the third look showed.** It was never rehearsed with places of this kind. A trial is ready, 67 places from open samples. Whether the text leaves a careful reader only one way to write a place down can be told only when somebody has done it.

## 4. Four old pictures in which the tick of Talk Around(Simplex) is missing

**Which.** All in the main build, in the window Channel. The export has Talk Around(Simplex) `On` and Reverse `Off`, the two frequencies are different, and the picture shows no tick:

| set | sample | line | picture |
|---|---|---|---|
| first | `random-13` | 1 | `random-13-30` |
| open samples | `wanted-08-alias` | 3 | `wanted-08-alias-37` |
| second | `fresh-random-14` | 1 | `fresh-random-14-30` |
| second | `fresh-random-20` | 1 | `fresh-random-20-30` |

**What is the matter with them.** None is a first picture. Each was taken after two presses of Tab. `anytone-rdt-d578uv-tick.md` shows that the tick goes away when the focus leaves a frequency field, although nothing is changed.

**What the first pictures of the same situation show.** The tick, without an exception:

- The four samples were made again from their own steps and are the same files (`tick-01-a` to `tick-01-d`). In each the same line was looked at 48 times, in three builds and on two runners. The box was ticked in all 192 first looks. In the 144 looks that went on, it was still ticked after one Tab and not ticked after the second.
- In all looks of the `tick` samples with `On`, Reverse `Off` and different frequencies the box was ticked at first: 1,880 looks.
- In the first pictures of the third set (main) it was ticked 248 times, in those of the rehearsal 34 times.

**What the plan has to say.** The third plan sets no picture aside and wants all open samples to pass. With these four that can't be met by a format that has its rule for the first picture. Section 25 of the departures named two of them and allowed no other wrong value; with the second set the condition isn't met. Either the four are named as known wrong values, or the old sets are compared only where a first picture exists, or something else. The check does nothing of this by itself: the four pictures count, and the four values are listed as wrong.
