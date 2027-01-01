<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 The RadioFoundry Authors -->

# AnyTone AT-D578UV `.rdt`: what is left with the third candidate

For the author of the format. Only what is left is here. The format is the one in which Channel: Radio ID is an object with its line, and Radius is "unknown" with `Inch System`. All 25 open sets were decoded with it: the third set in three builds, the first and the second set in three builds, `asked4-*`, `asked5-*`, and the older ones.

Each case is one of three: a **wrong value**; **"unknown", although an open sample shows the value**; or a **limit**, an "unknown" that no open sample settles. For each limit it says whether `-output.md` names it so that a reader knows from it alone when the value is unknown.

## In short

| set | samples | values compared | wrong | which |
|---|---|---|---|---|
| third set, main | 44 | 31,584,607 | 2 | `_` in APRS Map Icon |
| third set, second and control, each | 17 | 3,946,731 | 2 | the same |
| `asked4-*` | 109 | 426,703 | 5 | `_` and a tab in APRS Map Icon, `_` in APRS Symbol Table |
| `asked5-*` | 85 | 345,995 | 0 | |
| first set, main | 36 | 670,739 | 3 | an All Call in the digital contacts (2), Talk Around(Simplex) in a late picture (1) |
| first set, second and control, each | 12 | 207,652 | 2 | the All Call |
| second set, main | 36 | 660,225 | 2 | Talk Around(Simplex) in late pictures |
| second set, second and control, each | 12 | 214,605 | 0 | |
| the older sets | | | 1 | Talk Around(Simplex) in a late picture |

- **Of the 215, 207 and 207 wrong values of the check of the third set, 211, 205 and 205 are right now.** Wrong are the two boxes APRS Map Icon, in each build. The other two in main are the boxes Zone: A Channel in `third-edited-09`, zones 4 and 21. The decoder gives the first member there. Nobody opened these two windows, so nothing in the sample says more, but 24 pictures of `asked5-5-a` to `-d` show the first member that is there in this case.
- **Nothing that was right with the last candidate is wrong with this one.** Two values that were "unknown" then are wrong now, see W2.
- **There is no "unknown" left for which a picture of an open sample shows one value.** Radius comes nearest: pictures show it, but not the same unit each time, see L1.
- **Seven kinds of limits are met in the samples.** `-output.md` names five of them rightly, and two not quite (L3 and L5).

## Wrong values

### W1. `_` and a tab in two boxes of APRS

| sample | box | export | window | decoder |
|---|---|---|---|---|
| `third-random-05`, `third-random-17`, in all three builds | APRS Map Icon | `_` | empty | `_` |
| `asked4-a15-a`, `asked4-a15-b` | APRS Map Icon, APRS Symbol Table | `_` | empty | `_` |
| `asked4-a15-e-2` | APRS Map Icon | a tab | empty | a tab |

The character is in the file and in the export. The box can't show it. `-output.md` says this under "What the value of a field is", and names both boxes and both characters. So a reader knows it. By the picture the value is a different one all the same.

### W2. An All Call in Digital Contact List

`edited-02`, line 3, first set, in all three builds. The window has Call Type `Group Call` and an empty TG/DMR ID. The decoder gives `All Call` and `16777215`, as the export does.

- This picture isn't a late one. The same file, made again, shows the same in its first picture.
- In 28 pictures of `asked5-8-*` and `-9-*` such a contact has `All Call` and `16777215`. What is different in `edited-02` isn't settled by the samples that are here. So this is open, and no value should be changed for this one sample.
- With the last candidate these two values were "unknown". They have a value now, and by this one picture it is a wrong one.
- `-output.md` doesn't name this case.

### W3. Talk Around(Simplex) in four late pictures

| sample | line | picture | decoder |
|---|---|---|---|
| `random-13` (first set, main) | 1 | no tick | tick |
| `fresh-random-14`, `fresh-random-20` (second set, main) | 1 | no tick | tick |
| `wanted-08-alias` | 3 | no tick | tick |

All four pictures were taken after two presses of Tab. The first pictures of the same four files, `tick-01-*`, have the tick. So the decoder is right about the window as it opens, and the pictures are what is wrong. `-output.md` names it: "when the focus leaves Receive Frequency ...". Nothing is to be done.

### Two numbers where the decoder is right

`asked4-a9-c`, zone 14, and `asked4-a9-e`, scan list 12: the only member isn't on its line any more, and the cell is empty. The decoder says one member, and a list made from the export alone says none. The CPS keeps no zone and no scan list without a member, so one member is right. These two aren't counted above.

## "Unknown", although an open sample shows the value

None. Everything that was listed here in `-check-differences-6.md` and in `-unknown.md` has its value now, in every place where a picture or an export shows one.

## Limits that samples get into

Numbers are samples, and places in brackets. A sample with the same name in several builds counts once. "Before" are all open sets before `asked4-*`.

| | field | before | `asked4` | `asked5` | third set | named rightly |
|---|---|---|---|---|---|---|
| L1 | GPS Roaming: Radius, with `Inch System` | 84 (993) | 2 (12) | 4 (76) | 8 (141) | yes |
| L2 | hot keys, column 6 of the export | 5,747 (104,530) | 109 (1,922) | 85 (1,596) | 44 (497) | yes |
| L3 | lines 4001 and 4002, a value that no picture of these two lines has | 1 (2) | - | - | 2 (4) | **not for three fields** |
| L4 | AES Encryption Code: Encryption Key that was never typed | 4 (4) | - | - | - | yes, see below |
| L5 | Zone: B Channel names a channel that is no member, and isn't on line 1 | 1 (1) | - | - | - | **not clear** |
| L6 | Digital Emergency Channel names a channel in front that isn't digital | 1 (1) | - | - | - | yes |
| L7 | Language; Channel, column 28; ScanList, column 5; the column of APRS without a name | all | all | all | all | yes |

### L1. Radius with `Inch System`

The samples show it both ways, so it is a limit of the file and not of the samples. **In each of the 199 pictures of the main build that show such a box, it has one of the two numbers that the decoder names in its reason:** feet in 135, metres in 64. The cell of the export, column 10, is given and right in every sample.

`-output.md` names it rightly in three places: the table of fields, "Fields that may be unknown", and the note below. In the second one the same words stand twice, "GPS/Ranging: Distance Unit is `Inch System` (GPS/Ranging: Distance Unit: `Inch System`)".

### L2. Hot keys, column 6

For key k with no channel on line k. The CPS exported the same file in different ways, so no sample can settle it. `-output.md` names the condition, and the export tells it.

### L3. Lines 4001 and 4002

| sample | line | field | what the export has | what every other channel shows with this |
|---|---|---|---|---|
| `wanted-08-e` | 4002 | DMR MODE | `1`, Simplex `Off` | `Repeater` |
| | | Custom Scrambler | no column has it | |
| `third-edited-03` | 4001 | DMR MODE | `1`, Simplex `Off` | `Repeater` |
| | | Talk Around(Simplex) | `On`, Reverse `On` | no tick |
| `third-edited-05` | 4001 | Band Width | `25K`, type `D-Digital` | `12.5K` |
| | | Talk Around(Simplex) | `On`, Reverse `On` | no tick |

In all three a channel was copied and pasted on the last line of the list. In `wanted-08-e` this was channel 2. Its own window was opened, so the value of Custom Scrambler is in that picture, but no picture shows the window of line 4002.

What isn't right in `-output.md`:

- **Custom Scrambler, Digital Encryption and TX Interrupt** have "The cells of the export are known", and "can be told from: the export". No export has these three boxes. The column `Digital Encryption` of Channel isn't the box of this name: it has the line of the chosen code. So a reader who looks at the export can't tell when they are unknown. Only the record or the file does.
- **DMR MODE** is described with names: "unless it has `DMO/simplex` and export column "Simplex" is `Off`". The column has the numbers `0` to `3`, and with `0` and Simplex `Off` the window shows `Repeater`. So a reader who sees `Repeater` in the window can't tell `0` (known) from `1` (unknown), and the text doesn't say which number has which name. With "`export[45]` is `0`" or "is `1`" it is clear. The same goes for the two other rows of DMR MODE.

### L4. Encryption Key that was never typed

`number-aes-Encryption_Id-high`, `-low`, `single-aes-Encryption_Id-a`, `-b`: the window was confirmed with an Encryption Id and no key. The box shows nothing, whether a key is there or not, and no export has it. `-output.md` names it in the notes below the table. In the table itself it says only "its number of letters doesn't fit", and "only the file". The record can tell it too: it has no step that types a key.

### L5. Zone: B Channel

`edit-channel-copy-3-insert-1`, zone 3. A channel was pasted in front, and the cell of B Channel names the channel on line 2, which is no member. The 14 pictures of zones in this state (`asked4-a3-b-1`, `-c-1`, `-c-2`, `-d`, `-g`, `-a9-c`, `-a9-d`) all have a cell with the channel on **line 1**: the box has the first member, or is empty if none is there. The decoder gives this, and none shows another line.

- "Fields that may be unknown" says "**and the file has another number than 0**". A reader can't know that this means "isn't on line 1". The table "What a drop-down with lines of a list shows" says it in words: "and the file names another line". The same words would do in both.

### L6. Digital Emergency Channel

`edit-channel-down-1`: channel 1 was moved down by one line, so line 1 is an analog channel now, in front of the first digital one. The box named line 1 before. The decoder says that the file still names it. Nobody opened the window, and no other sample is in this case. For a channel between two others and for a missing line the box has the first digital channel. `-output.md` names it, and "only the file" is right: in hundreds of samples the CPS chose another line itself, and the record doesn't show that.

### L7. Always unknown

`-output.md` names them, with the reason: each has had one value only in all samples. Nothing to add.

## Limits that no open sample gets into

They weren't looked at one by one against the file, since no sample has them. Compared with each other, the sentences of `-output.md` differ in these points:

| field | what it says | what is not clear or not right |
|---|---|---|
| Hot Key: Content with `All Call` | "has a code for it that no sample has", "only the file" | the table "Boxes that depend on a second setting" says "another number than 0", and that columns 8 and 9 of the export tell it. The second is right |
| 5Tone Setting: Information Function Name with `Squelch Off` | "only the file" | the other table says that the record has the text if one was typed. That is right |
| Report Channel 1 to 8 | "0, which is no line at all" is unknown in "Fields that may be unknown" | the table of the drop-downs doesn't have this case |
| members of Zone, ScanList and ReceiveGroupCallList, and the cells of a channel or contact that is there but is no member | "only the file" | the members are in the export, so where the box names a record that is there, the export tells it. Only the line of a missing one can't be seen |
