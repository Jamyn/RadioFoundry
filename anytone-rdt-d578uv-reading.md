<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 The RadioFoundry Authors -->

# AnyTone AT-D578UV: how pictures of the CPS are read

This is for whoever reads pictures of windows of the AnyTone CPS, by eye or with a program, and writes down what they show. You need three things: this text, a form, and the folder with the pictures. Use nothing else, and don't ask anybody who reads the same pictures. What counts is what the picture shows, not what would make sense there.

## The form

A text file in UTF-8. Every line is one place in one picture and has four parts with a tab between them:

| part | what it is |
|---|---|
| `picture` | the name of the picture; its file is `<name>.png` in the folder `pictures` |
| `field` | which place in the picture is meant, see below |
| `text` | empty; this is where you write |
| `SHA-256 of the picture` | of the file. If the picture in your folder has another one, it isn't the one that is meant: don't read it, and tell whoever gave you the form |

The first line has these four headings. Leave the order of the lines and the other three parts as they are. Write one line of the form for one line of the form, none more and none less. A line that begins with `#` is a remark. One form belongs to one folder: pictures of different folders can have the same name.

A line whose `text` is empty counts as not read yet. So every line gets something in the end, if need be `(unreadable)`.

## How a value is written down

| the picture shows | write |
|---|---|
| a text or a number | exactly the letters, digits and signs that stand there, see "Texts" |
| a choice (a box with an arrow at its right end) | the text in the box, as any other text. The list behind the arrow isn't open and doesn't matter |
| a small square box with a tick | `[x]` |
| the same without a tick | `[ ]` |
| a text, a number or a tick that is greyed out | the same as if it were black: the text, `[x]` or `[ ]` |
| an empty box, or an empty cell of a table | `(empty)` |
| a choice that is greyed out **and** empty: the arrow at its right end is grey, and there is no text in it | `(greyed)`. Only there. A box without an arrow and a cell of a table are `(empty)` when they are empty, whatever their colour is |
| the place isn't in the picture: another window, another tab, a line of a table that isn't in view or not whole, or a box that the window doesn't have | `(not shown)` |
| something stands there, but you can't say what | `(unreadable)` |

White letters on a blue ground are only marked; write them down as black ones. A thin upright line in a box that you type into can be the caret and isn't a letter.

If a text looks exactly like one of these marks, write a backslash in front of it. `(cut)`, `(edge)` and `(new line)` are explained below.

### Texts

- Small and capital letters, signs and digits exactly as they are, also if a word looks misspelt. Don't correct, don't complete, don't guess.
- All letters are those of the Windows code page 1252: Latin letters, also with accents, digits, and signs.
- Spaces **within** a text: as many as there are; two are wider than one. Spaces at the beginning and at the end aren't written, since nobody can see them.
- Numbers as they stand there, with every zero in front and behind, the point and the unit if it is in the box.
- **A text that is too long for its box** is cut. Write the letters that are whole, and `(cut)` right behind them, without a space, if it goes on at the right; in front of them, if it goes on at the left; on both sides, if it does so on both. A letter of which only a part is seen isn't written, unless there is no doubt which one it is. So a letter of which only two of its five columns are seen is written if these are the same as in a whole letter beside it. `(cut)` is written whenever the text goes on, also if the last letter that is seen is whole and only the measures of the text and its place show that it goes on. The columns Call Object and Content of the table Hot Key can be cut on both sides. If the form has the line `# with (edge)`, the section "Texts at an edge" holds in place of this point.
- **A box with several lines** (Prefabricated SMS): write the lines one behind the other, with `(new line)` between them, without spaces around it. Don't think about whether a word was broken at the end of a line.
- `_` is a line below the other letters, five columns long. Several stand side by side without a gap: a line of ten columns is `__`. A text can begin or end with it.
- The boxes APRS Symbol Table and APRS Map Icon don't show the lowest dots of a letter. So `_` can't be seen there, and `;`, `,`, `[`, `(`, `j`, `g` and `y` look cut off below. Such a box without a single dot is `(empty)`, also if you think that it has `_`.
- These are easy to take for each other: `0` and `O`, `1`, `l`, `I` and `|`, `5` and `S`, `8` and `B`, `VV` and `W`, `rn` and `m`, `,` and `.`, `;` and `:`, `'` and `"`, `-` and `_`. Compare them with the same letter elsewhere.

### Texts at an edge

This section holds only if the form has the line `# with (edge)`. If it hasn't, skip it.

Enlarge the picture until you can count single dots, at least twelve times and without smoothing (at eight times the palest column of a letter is easily missed). A dot counts if it hasn't the colour of the ground, also a very pale one.

**1. Where the room for the text ends.** Only these places can cut a text:

| place | left | right |
|---|---|---|
| a box of one line, with or without an arrow | a text is never cut there, and nothing is written in front of it, however near the frame it begins | inside the frame at the right end of the white (or grey) ground there is a pale line from top to bottom; if the box has an arrow, the line is between the text and the button. The last two columns in front of this line are always empty. The room ends in front of these two |
| table Hot Key, column Call Object | the three columns behind the black line are always empty. The room begins behind them | the two columns in front of the black line are always empty. The room ends in front of them |
| table Hot Key, column Content | the same as Call Object | the room ends right at the pale line of the frame; no column in front of it stays empty |

The edge is the end of the room, not the line. "The last letter touches the edge" means that it has a dot in the last column of the room. No other place cuts a text: neither the other columns of Hot Key, nor the other tables, nor the box with several lines, nor the 14 small boxes of Power-on Display. No mark is written there, even if the text fills the place.

**2. What is written.** Count the empty columns between the last dot of the text and the edge:

| empty columns | what it means | write |
|---|---|---|
| none: the last letter touches the edge | it can be whole, or a part of a letter. Compare it dot by dot, with the colours, with the same letter in a place where it is surely whole, in this picture or another one of the folder. No part of a letter looks the same as another whole letter | if nothing is missing and nothing is added: the letter, and `(edge)` right behind it. Otherwise see the rule below the table |
| 1, 2, 3 or 4 | the last letter is whole, but another one could stand behind it with nothing of it to be seen | the letter, and `(edge)` right behind it |
| 5 or more | the text ends there | the letter and nothing behind it |

**Is a dot of the last letter missing? This alone decides whether it is written, and whether anything of another letter is seen decides the mark:**

- **A dot of it is missing** (or a column of it): it isn't whole. Don't write it, and write `(cut)` in its place, right behind the letter before it.
- **No dot of it is missing, but there is one more in the last column of the room, or one there is darker**: the letter is whole, and what was added belongs to the next one, which is cut. Write the letter, and `(cut)` right behind it. One single dot is enough, above, below or beside the letter.

`(edge)` is never written where something of another letter is seen.

In the columns Call Object and Content of Hot Key the same is done on the left, with the first dot of the text and the mark in front. Each side is looked at by itself. In all other places only the right side is.

**3. Nothing else counts.** It doesn't matter what you think the text is, whether another place shows it whole, whether it stands in the middle, or how wide it would have to be. Don't leave out a letter that is whole, and never write one of which a part is missing. A mark stands right beside a letter, without a space, also if there was a space. A side has one mark or none. A cell of Hot Key shows only the first line of a long text with spaces; write what is seen, by the same table.

Examples, with a made-up text `Kilo Bravo 77`:

| seen | write |
|---|---|
| all of it, and 9 empty columns | `Kilo Bravo 77` |
| all of it, and 2 empty columns | `Kilo Bravo 77(edge)` |
| up to the first `7`, and 1 empty column | `Kilo Bravo 7(edge)` |
| up to the first `7`, which touches the edge and looks like any other `7` | `Kilo Bravo 7(edge)` |
| up to the first `7`, which touches the edge and has one column less than another `7` | `Kilo Bravo(cut)` |
| up to the first `7`, which touches the edge and has every dot that another `7` has, and in the same last column one more dot, of the second `7` | `Kilo Bravo 7(cut)` |
| up to `Bra`, and the left half of the `v` | `Kilo Bra(cut)` |
| Call Object: from the `l` on, which touches the edge on the left and has every dot that another `l` has, and in the same first column one more dot, of the `i`; the rest with 5 empty columns | `(cut)lo Bravo 77` |
| Call Object: the right half of the `K`, and the rest with 1 empty column | `(cut)ilo Bravo 77(edge)` |
| Call Object: all of it, 3 empty columns on the left and 4 on the right | `(edge)Kilo Bravo 77(edge)` |

Easily taken for another letter when a part is missing: `n` and a part of `m`, `l` and a part of `I` or `d`, `v` and a part of `w`, `c` and a part of `o`. The colours at the edge tell them apart.

If a text has no letter that is whole, write `(unreadable)`.

## Which picture

The pictures have the name `<sample>-first-<number>`: they were taken as soon as a window, a tab or a page of a table was seen for the first time. Older ones have other names. The name says nothing about what is in the picture; the field does. If the picture shows another window or tab than the field says, write `(not shown)`.

## Which place

A field is written `Window: Label`. Find the window, then the label in it; the value is in the box to the right of the label, or, for a box to tick, in the square to the left of it. In the following table the window has the title that is given; behind it there may be `---` and the number of a line, which isn't asked for. Where only `Window` differs from the title, nothing more is said.

| first part of the field | title of the window |
|---|---|
| `Channel` | Channel Information Edit |
| `Zone` | Zone Edit |
| `Scan List` | Scan Edit |
| `Roaming Channel` | Roaming Channel Edit |
| `Roaming Zone` | Roaming Zone Edit |
| `Receive Group Call List` | Receive Group Call List Edit |
| `Contact/Talk Groups` | Contact/Talk Groups Edit |
| `Digital Contact List 1` | Digital Contact Edit |
| `Radio ID List` | Radio ID Edit |
| `Prefabricated SMS` | Prefabricated SMS Edit |
| `Analog Address Book` | Analog Address Book Edit |
| `FM` | FM Channel Edit |
| `AM Air` | AM Channel Edit |
| `Auto Repeater Offset Frequencys` | Auto Repeater Offset Frequency; the box is below its label |
| `Encryption Code` | Encryption Code, with a box to type in beside Encryption Id |
| `AES Encryption Code` | Encryption Code too, but with an arrow in the box beside Encryption Id |
| `ARC4 Encryption Code` | ARC4 Encryption Code |
| `Talk Alias Settings` | Talk Alias Settings |
| `GPS Roaming` | ZONE_BARS, with the tab `ddd.mm.mm` in front |
| `GPS Roaming, tab ddd.ddddd` | ZONE_BARS, with the tab `ddd.ddddd` in front |
| `DTMF Setting` | DTMF |
| `2Tone Setting` | 2Tone, with the tab Encode in front |
| `2Tone decode` | 2Tone, with the tab Decode in front |
| `5Tone Setting` | 5Tone |
| `APRS` | APRS |
| `Alarm Setting` | Emergency Information |
| `Hot Key` | Hot Key Set |
| `Friend List` | Friend List Edit, or only the list on its right side |
| `Work Mode`, `BT`, `STE`, `AM/FM`, `Power Save`, `Key Function`, `Other`, `Digital Func`, `Power-on`, `Alert Tone`, `Alert Tone 1`, `Display`, `GPS/Ranging`, `VFO Scan`, `Auto repeater`, `Record`, `Volume/Audio` | Optional Setting, with the tab of this name in front |

A colon with a space behind it stands between the two parts. A label can have a comma or a slash in it.

### Labels that aren't in the window like that

**Channel**

| field | place |
|---|---|
| `Busy Lock/TX Permit` | the box beside the label Busy Lock or TX Permit, below Band Width; the window writes one or the other |
| `Decode Tone` | the box to the right of the box CTCSS/DCS Decode, which has no label. If there is no box, `(not shown)` |
| `Encode Tone` | the same to the right of CTCSS/DCS Encode |
| `CTCSS/DCS Decode`, `CTCSS/DCS Encode` | only the box right beside the label |

**DTMF Setting**

| field | place |
|---|---|
| `PTT ID Starting(BOT)`, `PTT ID Ending(EOT)`, `Remotely Kill`, `Remotely Stun` | the box **below** the label |
| `PTT ID` | the box to tick |

**BT**: `Handset` in front of a label means the group Bluetooth handset on the right side: `Handset Short Key P1` to `P3`, `Handset Long Key1 P1` to `P3`, `Handset Long Key2 P1` to `P3`, `Handset Mic Gain`.

**Alert Tone** and **Alert Tone 1**: `Group, Row Column`. The groups are Call Permit Tone, Idle Channel Tone, Call Reset Tone, Call End Tone and Call All Tone; the rows First Tone to Fifth Tone; the columns `Frequency[Hz]` and `Period[10ms]`. `Call Alert` is a box of its own on the left side of Alert Tone.

**Digital Func**: `Digital Remote Stun&Kill` is the label with `&&`.

**GPS/Ranging**: `GPS Template Text` is the wide box without a label below GPS Template Information.

**Power-on**: `Power-on Display, line 1` and `line 2` are the two rows of 14 small boxes beside Power-on Display. Write the letters one behind the other. An empty box in front of a filled one is a space; empty boxes behind the last filled one aren't written. If all 14 are empty, `(empty)`.

**5Tone Setting**

| field | place |
|---|---|
| `Information ID NO.` | the box Infomation ID NO. at the top (the window writes it without the r) |
| `Information Function Option`, `Information Decoding Response`, `Information ID`, `Information Function Name` | in the group Infomation Code Function: Function Option, Decoding Response, Infomation ID, Function Name |
| `Decoding Response` | the one in the group Decode |
| `First Tone Length[ms]`, `Stop Time Length[ms]`, `First Tone Length After Stop[ms]` | the labels with "Lenght" |
| `5TONE Dec Units 1` to `7` | the seven boxes to tick beside 5TONE Dec Units, from left to right |
| `BOT Encode ID`, `BOT Standard`, `BOT Time Of Tone[ms]` | in the group PTT ID Starting(BOT): the box Encode ID; below it the left box and the box right beside that, which have no labels |
| `EOT Encode ID`, `EOT Standard`, `EOT Time Of Tone[ms]` | the same in the group PTT ID Ending(EOT) |

**APRS**

| field | place |
|---|---|
| `Aprs Alt Data unit`, `Aprs Alt Data` | beside the label Aprs Alt Data: the first box, with an arrow, has the unit; the second one the number |
| `Report Channel k`, `Report Slot k`, `APRS TG k`, `Call Type k` | in the group Digital: the column of this name, in the row with k under No. |
| `Transmission Frequencyk[MHz]` | the box beside the label with this number |
| `TOCALL SSID` | the box beside TOCALL SSID (default is 0) |
| `POSITION` to `OTHER` | the boxes to tick at the right edge |

**Alarm Setting**: `Analog`, `Digital` or `Work Alone` in front of a label means the group: `Analog ...` in Analog Alarm, `Digital ...` in Digital Alarm, `Work Alone ...` in Work Alone. `Receive Alarm` is the box to tick in Digital Alarm.

**ARC4 Encryption Code**: `No.` is the box beside No., not the number in the title.

### Tables

`line k, ` in front of the field means a line of a table.

| field | place |
|---|---|
| `line k, 2Tone decode: ...` | the line with the number k in the column NO. The columns: `1st Tone Frequency[Hz]`, `2nd Tone Frequency[Hz]`, `Response` (Decoding Response), `Name` |
| `line k, Hot Key: State Information` | tab State Information: the line with the number k in the column No., column State Content |
| `line k, Hot Key: ...`, every other column | tab Hot Key: the k-th line below the headings. Its first column has names and no numbers: 1 to 6 are Hot Key 1 to 6, 7 to 16 Fun Key+0 to Fun Key+9, 17 Fun Key+*, 18 Fun Key+#, 19 to 24 P1 to P6. The columns: `Mode`, `Menu`, `Call Type`, `Call Object`, `Digi Call Type`, `Content` |
| `line k, Friend List: ...` | the list Friend Members on the right side: the k-th line from the top, whatever number stands in it. The columns from left to right, which have no headings: `No.`, `Name`, `TG/DMR ID`, `Call Sign`. All 22 lines that have room in the list are asked for; the lines below the last friend are `(empty)` |

A line of which only the upper part is seen at the lower edge of a table doesn't count as in view.

## Before you hand it in

- No line of the form is missing, none is there twice, and the first two parts and the last are as they were.
- No `text` is empty.
- There is no tab and no line break in a text.
- What you weren't sure of is `(unreadable)`, not the more likely one of two.
