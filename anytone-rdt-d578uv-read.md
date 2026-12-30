<!-- SPDX-License-Identifier: MIT -->

# Reading pictures of the AnyTone AT-D578UV CPS with a program

    anytone-rdt-d578uv-read.py FORM PICTURES OUT

`FORM` is the empty form, `PICTURES` the folder with the pictures, `OUT` the filled form: the same lines in the same order, only `text` is filled, as `anytone-rdt-d578uv-reading.md` says. Beside it `OUT.notes.tsv` is written: every value that could not be read, and why. No `text` stays empty: where the program isn't certain, it writes `(unreadable)`, and someone has to look at that place. Python 3 without anything else; `anytone-rdt-d578uv-read-letters.json` has to be in the same folder. The largest form here (66286 lines) takes 11 to 17 seconds, one process and 172 MB.

| file | what it is |
|---|---|
| `anytone-rdt-d578uv-read.py` | the program |
| `anytone-rdt-d578uv-read-letters.json` | what it knows: letters, colours, windows, places |
| `anytone-rdt-d578uv-read-letters-make.py` | makes the data file: `anytone-rdt-d578uv-read-letters-make.py BUNDLE` |
| `anytone-rdt-d578uv-read-test.py` | the checks |
| `anytone-rdt-d578uv-read-test.txt` | their output |
| `anytone-rdt-d578uv-read-test-part.tsv` | the four random parts that were looked at, value by value |

## How it reads

**The picture is exact.** The windows are neither scaled nor compressed with losses. A letter has the same pixels wherever it stands, always at whole pixels, with seven steps of darkness for each of red, green and blue. So nothing has to be compared by likeness.

**A text is drawn again.** The program looks for a row of letters that gives every pixel of the box, nothing left over and nothing missing. Only if exactly one text does that, it is written. Where two letters touch, their darkness is added; where the ink of both lies on the same spot, the value has to be between that of the darker one and the sum. A letter that isn't known can't be explained by others, so the value is `(unreadable)`.

**The place has to be right.** Before a value is read, the title of the window, the tab, the frame of the box and, where there is one, the label beside it, the arrow, the heading of the table and the number of the line are compared, each exactly. What differs gives `(unreadable)`.

**Marks.** `(greyed)` needs a grey arrow and an empty box. `(not shown)` is only written if another *known* window or tab is in the picture, the line isn't in view, or there is plain ground where the box would be (this is the case with Decode Tone and Encode Tone). An unknown window is `(unreadable)`, not `(not shown)`.

**Cut texts.** Only whole letters are written, with `(cut)` at the side where a part of a letter is seen.

**The focus.** What was clicked last looks a little different, and the program takes this away before it compares:

- A frame of black dots around the caption of a tab or the label of a tick. The dots stand at every second pixel. The frame is taken away only if it is complete and stands on plain ground; around a caption its upper side is hidden. Then the caption has to be a known one, exactly as without the frame.
- The chosen line of a list with focus is blue, with orange dots in its lowest row and at both its ends. The dots are taken away only if none is missing.

**The caret** turns the colours round where it stands; this is turned back.

## On what letters and places rest

- **Letters:** 81 are known: `A-Z a-z 0-9` and `# & ' ( ) * + , - . / : < > [ \ ] | ~`. For each, the script names the picture and the spot it is cut from. What it means was found by looking at it enlarged, and by words that can't be anything else (`l` in Call, `I` in Indoors and ISO, `|` in CTC/DCS|Optional Signal).
- **Easily mixed up:** no two texts of one or two known letters have the same pixels (6642 compared). `l` is an orange and a blue column, `I` a violet one between two pale ones, `|` is like `I` but longer.
- **Colours:** black, grey and marked on white, black and grey on the grey ground, the blue numbers of 2Tone.
- **Places:** 45 windows and tabs. The box of every field was set by hand and checked by reading the label beside it with the same letters. The boxes stand at the same places in all pictures and builds here.
- **Focus:** all pictures of the six folders were searched for frames of dots. They are around buttons, captions of tabs (Optional Setting, Hot Key, GPS Roaming ddd.ddddd), labels of ticks in Channel, the chosen line of the lists in Zone, Scan List, Roaming Zone and Receive Group Call List, and a cell in Hot Key. The rule for captions also holds for GPS Roaming ddd.mm.mm and both tabs of 2Tone, but no picture shows these with the focus; there it is only checked with frames that were drawn in. The same is true of the list of friends, whose chosen line is grey in all pictures.

## What it can't read

These end as `(unreadable)` with a note:

- **Letters that are in none of the pictures:** `! " $ % ; = ? @ ^ _ { }`, the grave accent, and all letters with accents and other signs of code page 1252.
- **A text that ends exactly at the edge of its box** (less than 7 pixels free): it can't be seen whether it goes on. Two spaces are as wide as 6 pixels. For times in `[ms]` and `[s]`, which have no spaces, 4 pixels are enough. If the text stands in the middle and has the same room on both sides, it is whole.
- **`''`, `...` and `---`:** each can also be one sign (`"`, an ellipsis, a dash).
- **Low boxes** (18 pixels, in APRS, DTMF, 5Tone and GPS Roaming) don't show the lowest part of tails. An underline there could be invisible. So two spaces in such a box, or a text that isn't in the middle where it should be, are not read.
- Windows, tabs, builds or boxes that look different from those known, also a frame of dots that isn't complete.

In the pictures here only the second of these happens: 160 of 167,582 values, all of them texts that go exactly to the edge.

| field | values |
|---|---|
| Channel: Squelch Mode | 77 |
| Hot Key: Call Object | 53 |
| GPS Roaming: Zone, both tabs | 20 |
| Zone: A Channel, B Channel | 4 |
| Scan List: Priority Channel 1, 2 | 3 |
| APRS: Enter Your Sending Text | 3 |

**What it can't notice** (a wrong value is possible here, and whether a picture here has such a case can't be seen):

- an underline at the very end of a text in a low box where texts begin at the left (APRS: Enter Your Sending Text, DTMF Self ID, frequencies and minutes);
- three or more spaces exactly at the place where a text is cut;
- signs that look the same in this font, as a comma and a low quotation mark, or a hyphen and a soft hyphen. The usual one is written.

## How it was checked

`anytone-rdt-d578uv-read-test.py`; the output of all but the last is in `anytone-rdt-d578uv-read-test.txt`.

| check | outcome |
|---|---|
| `unknown`: one letter is made unknown, everything with it is read again | 52,451 readings, none read, none wrong |
| `drawn`: 6000 drawn texts, most of them from letters that are easily mixed up; 1500 with a sign that isn't seen | none wrong, none unread without need; the 1500 all unread |
| `disturbed`: wrong pixels, moved, covered; broken, missing and unknown files | 25,620 readings, the same as before or not read, never another value; no crash |
| `focus`: frames of dots drawn around captions, ticks and chosen lines | whole: 818 captions, 409 ticks and 300 lines read the same; 3272 damaged frames and 300 lines with a dot less all unread; 8 lines and 3 captions that had the focus in the picture read right |
| `form`: lines, order and other columns of the filled form, no `text` empty, a note for every `(unreadable)` | right in all six |
| `part`: a random part, looked at enlarged | see below |

In the output of the checks, "empty" means not read.

**The random parts.** Each is drawn from all 45 windows and tabs, all kinds of value and all colours. The values were written down from the enlarged pictures first and compared with the program afterwards. Where the two differed, the place was looked at again, larger.

| part | seed | folders | values | the same at first look | different | mistakes of the program |
|---|---|---|---|---|---|---|
| 1 | 101 | five, without `rehearsal-main` | 430 | 420 | 10 | 0 |
| 2 | 202 | five, without `rehearsal-main` | 430 | 427 | 3 | 0 |
| 3 | 303 | all six | 430 | 424 | 6 | 0 |
| 4 | 404 | `rehearsal-main` | 260 | 258 | 2 | 0 |

In all 21 the program was right: `l` taken for `I` or the other way round, a last letter that was cut and looked whole, `g` with its tail cut off taken for `q`, and a whole letter behind the rest of a cut one. Parts 1 and 2 belong to the program before the focus was added, parts 3 and 4 to the program as it is now.

Before the parts, `drawn` had found five mistakes: texts cut behind two or three spaces were taken for whole. This is why 7 pixels are needed now.
