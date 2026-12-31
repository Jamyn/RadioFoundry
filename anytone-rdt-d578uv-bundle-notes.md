<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 The RadioFoundry Authors -->

# AnyTone AT-D578UV: notes for whoever works from the open samples

This says what the open samples are, how to read their tables, and where the CPS keeps something else than what was entered. It says nothing about the content of a `.rdt` file and nothing about the samples that are held back.
Neither read nor run a script whose name begins with `anytone-rdt-d578uv-held-back`.

## What is in an archive

An archive `samples-open-...` holds one tar, encrypted for the maintainer's certificate. In it:

- `samples/<name>.rdt`: the file that the CPS saved.
- `exports/<name>/`: everything the CPS exports from that file after it was opened again, one CSV file for each list, code page 1252.
- `records/<name>.json`: the steps, what was entered, what the CPS said, what came back.
- `pictures/<name>-entered-<n>.png`: window number n of the sample just before OK. `pictures/<name>-<n>.png`: the window opened again, after the file was saved and opened. `...-table-<n>.png` and `...-friends.png`: tables inside windows.
- `table/open.tsv`: name, SHA-256, size, baseline, build, Windows, code page, commit, run.
- `notes/notes.txt`: one line for everything that came back otherwise than it was entered.
- `opened/` in the archives with `main_second` or `main_control` in the name: the same files, opened and saved by that other build. `exports/<build>-<name>/`: what that build exports from them.

The tables of both runners side by side are `anytone-rdt-d578uv-hashes-open-*.tsv` on the branch. **Use a file only if its sample has the result `same` there and the file has the SHA-256 of that table.** The samples come from several runs, and the archives of the first one also hold files that don't count: something of the sample before was left in them.
They are listed in `anytone-rdt-d578uv-left-out.tsv`; the reasons are in `anytone-rdt-d578uv-deviations.md`, sections 5 and 6.

| Run | Commit | What is in its archives |
|---|---|---|
| 52133985495 | 030ebb3 | most samples, also those of the other two builds and the files that they opened; and the files that don't count |
| 52225165434 | 26ce609 | samples that the CPS hadn't let through in the first run, and ten more |
| 52229731833 | 0e4ee09 | the samples that were made again because of what had been left in them; large lists of channels opened by the other builds |
| 52283302419 | 9383454 | `sweep-alarm-time-*` and `edit-*-copy-*-insert-*` |
| 52488916040 | 76bca08 | `wanted-*`, the samples that were asked for after the first round of the derivation |
| 52526685891 | a4184c0 | `wanted2-*`, the samples that were asked for after that |
| 52656162844, 52670542522, 52681189570 | 5b32ba5, 1fba5da, 09a1cf6 | `tick-*`, about the box Talk Around(Simplex): `anytone-rdt-d578uv-tick.md` |
| 52720711763, 52729545450, 52731796693 | 05b4da6, 9a63a66, 426e07b | `long-*`, see below |
| 52776891516, 52782844052 | 84ef1ca, 47efb9e | `wanted3-*`, see below |
| 52788094773, 52816964300, 52852151833 | 6314536, db0eda4, 726b2d5 | `rehearsal3-*`, see below |
| 52985523489 | 01c7bb4 | `zonebox-1` and `zonebox-2`, see below |

Without `tick-*`, `long-*`, `wanted3-*`, `rehearsal3-*` and `zonebox-*`, which have tables of their own, there are 4200 open samples of the main build; the 89 `wanted-*` and the 17 `wanted2-*` were made with that build only. The builds that were tried make the same file from the same steps: no sample made by two of them differs. All samples were made on 2026-12-27 and 2026-12-28, `wanted-*` and `wanted2-*` on 2026-12-29, `tick-*`, `long-*`, `wanted3-*`, `rehearsal3-*` and `zonebox-*` after them, on Windows Server 2025 with code page 1252.

## How to read a record

- `base`: the baseline that the sample starts from, `baseline-new.rdt` or `baseline-filled.rdt` in the same archive. `like_base`: the file is the same as the baseline.
- `steps`: `window` has the window, the tab, the line of the list and pairs of field and value. A value `[i, n]` is choice i, counted from 0, of a list with n lines. A text is what was typed. `edit` is a line of a list and the keys pressed there, `menu` a line and the item chosen from its menu, `import` the rows that the CPS imported. `{"any": u}` is a choice somewhere in a list whose length depends on other settings.
- `entered`: what was really set. **It counts, not `step`**: in the sweeps, a list that turned out shorter than planned got another choice, and the record says which. A third element is the text that the box showed at once.
- `passed_over`: fields that couldn't be used because of other settings. They keep what they had.
- `changed`: fields that a later entry in the same window changed again. **What was entered doesn't count for them**: take the value from the export or from the picture of the window that was opened again.
- `read_again`: for every window that was used, the fields that look as they did before OK (`same`), those that don't (`other`), and the texts that came back. In the records of runs 52133985495 and 52225165434 only fields that are also under `entered` count here: `other` and the texts can name fields that only an earlier sample of the same job had typed into.
- `import_differs`: list, line, column, what was imported, what was exported. It also holds what later steps of the sample changed.
- `asked`: questions of the CPS about a file that counts as changed as soon as it is open. They were answered with No.
- `saved_again_same`: whether the file, opened and saved again, has the same SHA-256.

**The value that counts is always the one that came back**, never the one that was typed. The only exceptions are the three keys that can't be read again; see the known exceptions in the plan.

## The samples `wanted-*`

They were made after the first round of the derivation, because it left questions open (`anytone-rdt-d578uv-deviations.md`, section 11). `anytone-rdt-d578uv-samples-wanted.md` asks for them, and `wanted-05-c` is sample c of its number 5. They were made, compared and accepted like all others. Their steps are in `anytone-rdt-d578uv-more.py`.

Steps that only these samples have:

- `table`: lines of a table inside a window, from the top down. `cells` in the record lists line, column, what was asked for and what was taken; a choice is `[i, n]`, counted from 0. The pictures are `<name>-entered-<table>-<n>.png` before OK and `<name>-<table>-<n>.png` after the file was opened again, one for each page of a long table.
- `{"at": i}`: choice i of a list whose length depends on the codeplug, counted from 0, or from the end if i is negative. `entered` has the number and the length that were found.
- `look`: a window opened and closed without OK, for its picture only.
- `exchange`: the codeplug exported, and one list of it imported again, as it is or with one value changed.
- `far`: keys pressed in a list so many lines above its last one. The list of channels ends with 4000, Channel VFO A and Channel VFO B.
- An import replaces the whole list. Where lines are added to those of `baseline-filled.rdt`, its own lines are imported again with them.

"A fields" and "B fields" are those of the text that asks. What the CPS showed, by its numbers:

| No. | Samples | What the CPS did |
|---|---|---|
| 1 | a, b, c | A list to choose from shows only the lines that are there, and none for a missing one. Every field showed and exported the record that was chosen. Channels 1, 2 and 4 have the A choice, 3 and 7 the B choice; channel 2 is analog and has no Receive Group List |
| 2 | a to e | After a line above it was deleted, every field still showed its record (a). After the chosen record itself was deleted, or cut and pasted on line 40, or deleted after a copy went to line 40 (b to e), Scan List and Receive Group List showed and exported "None"; the zones of Optional Setting and Roaming Zone showed the first line of their list, and Startup Channel a channel of that zone. None of them followed the record to line 40 |
| 3 | seven lists, a and b each | b: every field still showed its record. a: the deleted record was gone from the members of scan lists, zones, receive groups and roaming zones and from Friend List. Priority Channel showed "Off", Report Channel "Current Channel", both Emergency Channels the first channel of their lists, Contact "Contact 1", Radio ID the first radio ID, the hot key "Off" for Call Object and Digi Call Type, both Work Channels 1, and Startup Channel A the channel that was left in the zone. **In `wanted-03-channel-a` window and export differ: APRS is exported with 17 for channel1 and channel5, the line of the deleted channel** |
| 4 | a to e | Menu has 14 choices, the first is "Off". For a contact of each kind, Digi Call Type offers five: "Off", the call of that kind, "Hot Text", "Call Tip" and "State Information". Content has choices with "Hot Text" and "State Information" only. An analog call offers "Off" and those of the four quick calls that are set. The window to choose a contact sorts by name. The export names the Call Object and Digi Call Type of each key as the window does. **But its call type and TG/DMR ID of the object don't follow the key:** the ID is the same on all digital keys of a codeplug (that of key 1 in a and d, 4660 in b, -1 in c, where key 1 isn't a call), and every line has one value more than the header has names. The name counts |
| 5 | a to d, common | **Window and export differ:** the window of the channel shows the Encryption Id or No. that stands on the chosen line, also after it was changed to 77 (d), while the export has the number of the line, 2, 5 and 9 in c. AES is exported in the column Digital Encryption. In `common`, after the change to Extend Encryption, the window still shows the numbers 1, 17 and 32, in grey, and the export has "Off" |
| 6 | a, b, c | Report Channel offers "Current Channel", the **digital** channels, "Channel VFO A" and "Channel VFO B". So no report channel can be an analog one. The exported DTMF codes are empty although the window shows M2, M5 and M16 |
| 7 | a to d | The fifth decimal is rounded away: 410.01255 came back as 410.01250, 173.99995 as 174.00000, 160.01875 as 160.01880 |
| 8 | a to e, amateur, commercial-8, alias | Everything is set with the values of one seed for each sample. `passed_over`, `changed` and `other` in the record are long here, and count. c, d and e were edited after they were opened again; the channel copied to a far line went to 4000 in c, to 3987 in d and to Channel VFO B in e |
| 9 | meter-*, feet-then-meter, meter-then-feet | A change of the unit converts the number: 1000 feet became 305 meters, 1000 meters became 3281 feet |
| 10 | a, b, c | A long key that is greyed out by "Alarm" or "Monitor" still shows a choice in grey after the file was opened again. Long Key Push(CH selector) wasn't grey then, although its short key was "Alarm" |
| 11 | a, b | Busy Lock/TX Permit has 3 choices for A-Analog and A+D TX A, 4 for D-Digital and D+A TX D. Where only 3 are offered, the fourth channel of the type has the first one again. When Channel Type changes, the choice stays at its place in the list, and the fourth one becomes the first |
| 12 | window, import | After the file was opened again the window showed 70 ms on every line, while the export has the times that were entered. A digit that is repeated becomes E in the window, not by the import |
| 13 | a, b, c | The table has 16 lines. It takes tones from 288.0 to 3106.0 Hz and sets others to the nearer end. A line whose first tone is emptied is empty afterwards |
| 14 | dtmf, 2tone, 5tone, all | Set in the window, line 3 is shown and exported (Hot Key Quick Call) like the others, with its Operation Type and Call ID |
| 15 | full, less, mixed, import | See below for the lengths. `import` has longer texts |
| 16 | one, half, less, every-second | Emergency Alarm, Msg Group, Remotely Kill and Remotely Stun grey out Decoding Response of the record; Call All offers two. The CPS refuses two records with the same Information ID if one of them is Remotely Kill, Remotely Stun or Remotely Wake Up, and also the Self ID there. With one digit there are ten IDs only, so other records share theirs in `one` |
| 17 | window, import | Set in the window, Call Alert is greyed out and exported as "None", and the DMR ID becomes 16777215. By import, "Ring" and the ID that was imported are exported |
| 18 | a, b, c | Friend List shows the friends by name, not in the order in which they were added |
| 19 | a to e | The changed columns came back changed in b, c-1, c-2 and d; the column without a name came back as 0 in e. The window APRS looked exactly the same in all six |

## The samples `wanted2-*`

They were made after those (`anytone-rdt-d578uv-deviations.md`, section 12). `anytone-rdt-d578uv-samples-wanted-2.md` asks for them, and `wanted2-02-c` is sample c of its number 2. Their steps are in `anytone-rdt-d578uv-more2.py`. All of them import the same codeplug, but for the lists with one member in number 3, and AM Air and two more scan lists in number 4. Then records are chosen in the windows, the file is saved and opened again (`reopen`), and the edits follow.

What only these records have:

- `contact`: line of the channel and the place in the window Contact Selection, counted from 0. That window sorts by name, and for a channel there is no "Off" in front. The picture is `<name>-entered-contacts-<line>.png`.
- `members`: a line of the list Zone and the places of the members that were taken out in its window with `<<`, one after the other, each place counted from 1 in what was left. Pictures: `<name>-entered-members-<line>-before.png` and `-after.png`.
- `after`: a window that was opened once when the finished file was saved and opened again, without OK. The pictures are `<name>-after-<nn>.png`, in the order of these steps, and `read_again` is empty.
- `shown`: the same windows, in the same order: window, tab, line, title, picture, and in `fields` the text that each field shows which is chosen from another list. `""` is an empty box. `greyed` names fields that couldn't be used. Every such field was read in all 17 samples. The texts were found by comparing the picture of the field with pictures of the same names in a name box, made after the sample was saved and exported. The pictures of all these windows were looked at too, and agree.

The names say which record it is: zones on lines 3, 5, 8, 12 are Z MARBLE, Z GRANITE, Z BASALT, Z SLATE; roaming zones RZ COPPER, RZ NICKEL, RZ COBALT, RZ SILVER; radio IDs ID PLUM, ID QUINCE, ID CHERRY, ID MEDLAR; contacts TG VIOLIN, TG CELLO, TG OBOE, TG TUBA, and TG HARP on line 14. A channel has the number of its first line in its name. "First" is the first line that is still there.

What the CPS showed, by the numbers of the text that asks:

| No. | Samples | What the CPS did |
|---|---|---|
| 1 | a to d | A field whose record was deleted, or cut and pasted on line 40, showed the first record of its list: MEM Zone, Startup Zone, Roaming Zone, FM Work Channel, Contact and Radio ID. In a, b and c that is line 3, in d line 5. None followed its record to line 40. Fields whose record was left alone kept it, **but not Priority Zone: both went to the first zone, also Priority Zone B in a, b and d, whose zone (line 12) was still there**. Where the list of zones has a line 1, that isn't so: in `wanted-02-b`, `-d` and `-e` Priority Zone B kept its zone when the one of A was deleted or cut. Startup Channel had the channel at the same place in the zone that was shown then: the second in A; in c the fourth, SWIFT 16, in B |
| 1 | b | Zone, Roaming Zone, FM and the contact were pasted on line 40. **Radio ID List didn't take the pasted line:** the cut emptied line 8, and the record is gone. The pasted contact has another TG/DMR ID, 40 instead of 62096 |
| 2 | a, b, c, e | Startup Channel kept its place in the zone, not its channel. The fourth place of a zone with fewer channels showed "VFO" (A in all four), the third of three PUFFIN 26 (B in a, b, e), the second of two PUFFIN 26 (B in c). It made no difference whether the channel was deleted (a) or taken out of the zone (e) |
| 2 | d | Startup Channel A, the third place, showed PLOVER 22, which had been the fourth. Startup Channel B, the first place, kept CURLEW 23 |
| 2 | a to e | A Channel and B Channel kept their channel as long as it was in the zone. When it was gone, A Channel showed the first channel left, and B Channel the first one left that wasn't the A Channel: in b, zone line 8, that is DUNLIN 24, not CURLEW 23. Taken deletion by deletion, this fits every zone that was looked at in numbers 2 to 4 |
| 2 | f | Both Startup Zones showed Z MARBLE, which had one channel left, and both Startup Channels "VFO". The windows of the deleted zones opened as new ones: name "Zone 1", no members, both channels empty |
| 3 | a, c | The zone and the scan list that lost their only member were gone, from the exports and from the fields: Startup Zone A, Priority Zone A and MEM Zone(A) showed Z MARBLE, Startup Channel A STORK 13, its first channel, and Scan List "None". The windows of their lines opened as new ones, "Zone 1" and "Scan List 1" |
| 3 | b, c | The same for the receive group and the roaming zone: Receive Group List showed "None", Roaming Zone RZ COPPER, and the windows "Group List 1" and "Roam Zone 1". All channels had the deleted contact, and showed TG VIOLIN, the first one |
| 4 | a to d | Everything above held after ten edits. Priority Zone went to the first zone in a and b, where a zone was deleted: in a that was the zone of line 12, and both chosen zones, lines 5 and 8, were still there. In c and d no zone was deleted, and Priority Zone kept both. Inserting the copied channel moved every channel behind it one line down, so the channels 11, 12 and 20 are on lines 12, 13 and 21. Zones and scan lists still showed their members, on the new lines, but for the deleted ones. The CPS gave the inserted copy a name of its own, such as "FINCH 11" for a copy of FINCH 14 |

**Window and export differ** for the B Channel of a zone that was imported and whose window was never confirmed with OK: the window shows the first channel, the export has nothing (ten samples, for example `wanted2-02-a`, zone line 3). In every zone whose window was confirmed, the export has the B Channel that the window shows. All other fields that both have agree: Contact, Radio ID, Scan List, Receive Group List and A Channel.

Added in number 4 to what the text asks for: five lines in AM Air, because it names AM Air as a list to edit, and scan lists on lines 6 and 9, so that Scan List could be looked at on three lines.

## The samples `long-*`

They have a long Digital Contact List and were made after `tick-*`, on 2026-12-30. Their tables are `anytone-rdt-d578uv-hashes-long-main.tsv`, `-second.tsv` and `-control.tsv`, the archives `samples-long-*`, and the script `anytone-rdt-d578uv-long.py`. All start from `new`. Each was saved, opened after a new start of the CPS, saved again under another name with the same SHA-256, and exported from the opened one.

| Run | Commit | What is in its archives |
|---|---|---|
| 52720711763 | 05b4da6 | all by the main build but `long-070013-edited` |
| 52729545450 | 9a63a66 | `long-070013` by the second and the control build. `long-070013-edited` failed there, so there is no file of it |
| 52731796693 | 426e07b | `long-070013-edited` by all three builds |

| Sample | Lines | DMR IDs | Texts | Empty cells | Builds |
|---|---|---|---|---|---|
| long-030017 | 30017 | in no order | from one letter to as many as fit | none | main |
| long-040000 | 40000 | going up | the same | in all six text columns | main |
| long-050021 | 50021 | in no order | up to 4 letters, callsigns up to 8 | none | main |
| long-060001 | 60001 | going up | all as long as they can be | none | main |
| long-065003 | 65003 | in no order | from one letter to as many as fit | in all six | main |
| long-066007 | 66007 | going up | up to 4 letters | in all six | main |
| long-070013 | 70013 | in no order | from one letter to as many as fit | none | all three |
| long-070013-edited | 70009 | the same list, saved, opened and edited | | none | all three |
| long-100000 | 100000 | going up | from one letter to as many as fit | in State and Remarks | main |
| long-100003-filled | 100003 | in no order | the same | in all six | main |
| long-150029 | 150029 | in no order | the same | in all six | main |
| long-200000 | 200000 | going down | up to 4 letters | none | main |
| long-300007 | 300007 | in no order | from one letter to as many as fit | none | main |
| long-500000 | 500000 | in no order | the same | in all six | main |
| long-500001 | 500000 | going up | up to 4 letters | none | main |

- The number in the name is that of the lines in the import. A cell of a column with empty cells is empty in about one line of seven. Three of four lines are private calls, the others group calls, and one line in each list is an "All Call". Private calls have all three call alerts, group calls "None" and "Online Alert". No DMR ID comes twice in a list.
- **The most is 500,000 lines.** Of 500,001 the CPS keeps the first 500,000 and drops the last one, without a message. A try with 600,000 lines, whose file doesn't count, was cut in the same way.
- Apart from that every line and every cell came back in the export as it was imported, in every sample. `long` in the record tells it: `wanted` and `exported` are numbers of lines, `missing` and `other` lines that are only in one of the two, `columns` how many cells differ in each column, `same` whether the export is the list. `times` are seconds.
- The step `long` has only the seed and what the table above says, not the lines. The export has all of them. The exports of these samples are large: up to 500,000 lines in `DigitalContactList.CSV`.
- `long-100003-filled` also has channels, contacts, zones, scan lists, receive groups and all other lists of the import, at random. What comes back otherwise there is under `import_differs`, for the known reasons.
- The step `long-line` in `long-070013-edited` edits one line, wherever it is: `delete`, or the values that were entered in its window. Six lines were deleted, four changed (33333 in its name only), 20000 was deleted and then filled in again, and 70014 was added. **A deleted line leaves its number empty; the lines after it keep theirs.** So 1, 3, 20001, 45678 and 69990 are missing in the export.
- Where a group call was deleted and its line is filled in again, the window says "Private Call" but offers only the two alerts of a group call, until the call type is changed. So the steps choose the other call type first, and then the one that counts.
- The CPS shows the list in 25 parts of 20,000 lines each.
- Pictures: `<name>-after-line-<n>.png` is the window of line n after the file was opened again: the first and the last line, and those that were entered by hand. `<name>-after-list-<n>.png` is the list at that place. In `long-040000`, `-066007`, `-100000`, `-200000`, `-500000` and `-500001` the picture of the list in the archive of the runner `forward` was taken while it was still moving, and ends one to five lines before the last one. That of `backward` shows the last line, and so do the window and the export on both.

## The samples `wanted3-*`

They were made on 2026-12-30, after `long-*`, by the main build on two runners. Table: `anytone-rdt-d578uv-hashes-wanted3-main.tsv`, archives `samples-wanted3-*`, script `anytone-rdt-d578uv-wanted3.py`. All start from `new`, and were saved, opened after a new start, saved again with the same SHA-256, and exported from the opened one.
Pictures `<name>-first-<number>.png` were taken of every window that was opened again as soon as it stood, before any key or click. `first_pictures` in the record lists them with window, line and title.

| Run | Commit | What is in its archives |
|---|---|---|
| 52776891516 | 84ef1ca | `wanted3-02-*-plain` and `-random` |
| 52782844052 | 47efb9e | `wanted3-01-*`, and `wanted3-02-*-encode`, `-reverse` and `-both` |

### `wanted3-01-*`: friends in far lines of the Digital Contact List

| Sample | Lines | Friends in the lines |
|---|---|---|
| a | 200,000 | 1, 255, 256, 257, 65535, 65536, 65537, 131072, 131073, 199999, 200000 |
| b | 500,000 | 262144, 278770, 290410, 396372, 500000 |
| c | a, saved, opened and edited | without 131072, which was taken out of the Friend List, and without 257, which was deleted from the long list, as was line 300, which is no friend |

- The step `long-friend` adds friends by the lines in `lines`, or takes some out by `out`, counted from 0 in the order in which they were added. `friends` in the record has line, DMR ID, callsign and name of every friend after the step. `["long-line", {"friend": 3}, "delete"]` deletes the contact of friend 3.
- The Friend List shows line, name, DMR ID and callsign, in the order of the names. Its first picture is the one with the window `friend` in `first_pictures`.
- In the export, Call Alert "Online Alert" is called "Online Reminder" for the contacts that are friends. `long` in the record counts that as it should be.
- A friend whose contact is deleted from the long list is gone from the Friend List. Every other friend keeps the number of its line, also behind deleted lines.

### `wanted3-02-*`: channels of every type

`an` is A-Analog, `di` D-Digital, `ad` A+D TX A, `da` D+A TX D; 12 and 25 are the Band Width. Each sample has forty channels on the lines 1 to 40, one for each Optional Signal, each Squelch Mode, and CTCSS/DCS Decode `Off` or with a tone. The name of a channel says what was imported: "DA25 DTM S3 tone" is D+A TX D, 25K, DTMF, Squelch Mode 3 counted from 0, with a tone.
`plain`: everything else as the CPS has it for a new channel. `random`: everything else at random. `encode`: plain, with a tone in CTCSS/DCS Encode. `reverse`: with Reverse `On`. `both`: with both.

- **The import takes all 320 combinations, and the export has each as it was imported.** The window shows something else for many of them:
- Band Width: as in the export for A-Analog, `12.5K` greyed out for the others.
- Optional Signal: as in the export for A-Analog, and greyed out for D-Digital. `Off`, greyed out, for A+D TX A and D+A TX D.
- Squelch Mode: as in the export if the window has what it needs, otherwise `Carrier`. `CTCSS/DCS` needs a tone, `Optional Signal` a signal other than `Off` in the window, "CTC/DCS&Optional Signal" and "CTC/DCS|Optional Signal" both. The tone is that of CTCSS/DCS Decode; with Reverse `On` it is that of CTCSS/DCS Encode instead, and a tone in Decode alone doesn't count. These rules fit all 2240 first pictures of both runners.
- Color Code 15 is shown as 0 with DMR MODE 2 and 3. R5toneBot and R5ToneEot show the code on the line after the number of the export, and the first code of 5Tone Encode where that line is empty: with codes on the lines 1 to 3, an export of 3 is shown as 1. `rehearsal3-*` have lists with gaps.
- Talk Around(Simplex) is ticked only if the export has `On` there and `Off` for Reverse, in all of them.

## The samples `rehearsal3-*`

They were made on 2026-12-30, after `wanted3-*`, by the main build on two runners. Table: `anytone-rdt-d578uv-hashes-rehearsal3-main.tsv`, archives `samples-rehearsal3-*`, script `anytone-rdt-d578uv-third.py`. They are the rehearsal of `anytone-rdt-d578uv-plan-3.md`: open samples, made step by step as that plan says. All start from `new`, and were saved, opened after a new start, saved again with the same SHA-256, and exported from the opened one.

| Run | Commit | What is in its archives |
|---|---|---|
| 52788094773 | 6314536 | `rehearsal3-edited-02` and `rehearsal3-long-02` |
| 52816964300 | db0eda4 | `rehearsal3-long-01` |
| 52852151833 | 726b2d5 | `rehearsal3-random-01`, `rehearsal3-random-02` and `rehearsal3-edited-01` |

**The archives of the first two runs also have `rehearsal3-random-01`, `-random-02` and `-edited-01`. Those don't count; take the ones of run 52852151833.** The three were made again because the table 2Tone, Decode has more lines in them than the window shows, and the picture of its second page wasn't in `first_pictures`, as the plan asks. The files have the same SHA-256 as before, and the other first pictures are the same; only the numbers in the names behind that page have moved up by one.

| Sample | What it is |
|---|---|
| `random-01`, `-02` | every list at random, with gaps between the lines; every field of every window; the tables inside windows; friends in the short Digital Contact List. `-01` has the fourth frequency mode |
| `edited-01`, `-02` | the same kind of lists and 14 windows, saved and opened (`reopen`), and then edited: everything after `reopen` in `steps`. Records are inserted in Channel and in Contact/Talk Groups with Insert(Paste) |
| `long-01` | 110,021 digital contacts, DMR IDs going up, short texts, eight friends |
| `long-02` | 36,007 digital contacts in no order, some cells empty, eight friends; saved and opened, then six lines taken out, five changed or filled again, line 36008 added, one friend taken out of the Friend List, and the contact of another one deleted |

- **`first_pictures` in the record lists the pictures `<name>-first-<number>.png`: each window that was opened again, as soon as it stood, before any key or click.** `window`, `tab` and `row` say what it is, `after` what brought it up: `opened`, `tab` for a tab that was clicked, `record chosen` for an information record of 5Tone, `next page` for a further page of a long table; `lines` then has the first and the last line of that page. These are the pictures that count by the plan. The others, `<name>-<n>.png` and so on, were taken later in the same window.
- The step `again` opens channels again: those with the names that it lists, which have one combination each of channel type, Band Width, Optional Signal, Squelch Mode and tone, and up to ten more with every combination of Talk Around(Simplex) and Reverse. `first_pictures` has their lines.
- All lines of AM Air were opened again. The windows have the names; in the column Name of the export there is a byte that isn't text.
- 5Tone Encode has gaps here. R5toneBot and R5ToneEot show the code on the line after the number of the export, and the first code of the list where that line is empty. That, and the other rules under `wanted3-02-*`, fit all first pictures of channels of these samples.
- A channel whose contact stood behind a contact that was inserted has no contact afterwards, in the window and in the export.
- In `long-01`, the friend nearest to the beginning is in line 185: the numbers in the first lines are so short that they are in longer ones too, and a search in the Friend List would find several contacts.

## The samples `zonebox-1` and `zonebox-2`

They were made on 2026-12-31 by the main build on two runners in opposite order: run 52985523489, commit 01c7bb4. Table: `anytone-rdt-d578uv-hashes-zonebox-main.tsv`, archives `samples-zonebox-*`, script `anytone-rdt-d578uv-zonebox.py`. The question was what Optional Setting, tab Work Mode, shows in MEM Zone(A) and MEM Zone(B) when the codeplug has zones but none on line 1, and nobody has confirmed any window.

Both start from `new`. The steps are File, New and the import of channels and zones; no window was opened before the file was saved. After a new start the file was opened, Optional Setting was opened, its tab Work Mode clicked and photographed at once, without a key, and the window closed with Cancel. Then the file was saved again, with the same SHA-256, and exported.

| Sample | Channels on lines | Zones on lines | First zone | MEM Zone(A) | MEM Zone(B) |
|---|---|---|---|---|---|
| `zonebox-1` | 1 to 10 | 4, 9, 15, 23 | KESTREL HILL | KESTREL HILL | KESTREL HILL |
| `zonebox-2` | 1 to 12 | 17, 26, 40, 58, 142 | COPPER LANE | COPPER LANE | COPPER LANE |

- **Both boxes show the first zone that is there**, whatever its line. The pictures are the same on both runners. In `first_pictures` of the record they are `zonebox-1-first-002.png` and `zonebox-2-first-002.png`, with `tab` "Work Mode"; `-first-001.png` is the window as it opens, at the tab GPS/Ranging.
- What the boxes show after OK wasn't tried here.
- The export has the channel on line 1 as the B Channel of every zone, also where that channel isn't in the zone, and not the one that was imported. See "The import changes or drops".

## Known exceptions

For these the CPS changes, drops, hides or exports something else than what was entered. The expected value is always the one that comes back; this list says where the export can't be the judge, or where export and window differ.

### Lists that keep something

- The AM Air list isn't cleared by Open, nor by a new start of the CPS. File, New and then Open clears it. So every sample begins with a new start, New and Open, and the baseline saved again must have its own SHA-256 before a sample goes on.
- A CPS that is started has the last file open. Some files count as changed as soon as they are open, and New and Open then ask whether to save them. The answer is No, and the record says so.
- 5Tone: if the codeplug that was open before had a BOT or EOT Encode ID that was set in the 5Tone window, something of it is left after a new start, New and Open, and gets into the next file as soon as the 5Tone window is confirmed there. So the CPS is started twice before a sample, with the baseline as its last file.
- Tool, Default Channel: what is set there stays, also after a new start. Codeplugs that the CPS makes itself afterwards (File, New and Model Information) aren't the usual ones. `program-default-channel-filled` changes it and comes last in its job.

### The import changes or drops

- DTMF Encode: all 16 codes become copies of the first one. The codes are therefore typed in their window.
- Zone: the B Channel isn't taken. As long as the window of the zone isn't confirmed, the export has the channel on line 1 as its B Channel, also where that channel isn't in the zone; without a channel on line 1 it has nothing. That is so in every such zone of `zonebox-*`, `rehearsal3-random-*` and `tick-01-*`, and, without a channel on line 1, of `wanted2-01-*` to `wanted2-04-*`. An earlier version of these notes said that the B Channel becomes the A Channel; that was wrong. The B Channel is therefore chosen in the window.
- Receive groups: private contacts among the members are dropped.
- Hot Key Quick Call isn't taken. It is chosen in the window.
- AM Air: the numbers of the lines aren't kept; line 33 becomes line 1.
- AM Air, names behind a missing line: they come back shifted or empty. In `wanted-03-am-b` line 4 was deleted; line 5 was exported with the name of line 6, line 6 with that of line 7, and line 7 without a name. All samples of number 8 have lines behind a gap too. Their names came back otherwise in the window (`other` in the record), and in the exports that were looked at (b, c, d, e, amateur, alias) as another line's name, as nothing or as 16 bytes that aren't text. Frequency and Scan came back right.
- Channel, Radio ID empty: becomes the first radio ID.
- Channel, Busy Lock with a name that belongs to another channel type: "Always" becomes "Off", "ChannelFree" becomes "Different CDT", "Same Color Code" becomes "Off".
- Channel, TDMA Adaptive changes with DMR MODE. Talk around ("Simplex") is exported as "On" with DMR MODE 0.
- Channel, DTMF ID 2 becomes 1 if there are no codes. A second tone of 0 becomes 288.0.
- Channel VFO B imported alone, without VFO A: comes back as VFO A with default values.
- Scan List with priority channels, Auto Repeater Offset Frequencys and AES Encryption Code made by hand: refused, "ImportFromFileErrorr". The CPS doesn't even take back its own export of a scan list with priority channels. Times are 0.0 after an import. They are set in the windows.
- Digital Contact List, City: letters outside ASCII become "?".
- Names: letters of code page 1252 are kept, all others become "?". Typed in a window, some letters that code page 1252 has, such as the euro sign and "ž", came back as "?" too (seen in Scan List Name). The record has the text that came back.

### The export hides or says something else

- AES Encryption Code and ARC4 Encryption Code are exported empty, Encryption Code has no export, and the windows of all three open with an empty key box. So a key can't be read again. **For Encryption Key of AES and of Encryption Code and Encryption ID of ARC4 the text counts that was typed**, and these are the only three fields where that is so. A picture of the window just before OK is kept for each. ARC4: a short key is filled up with zeros.
- AM Air: names are exported with a byte that isn't text. The window is the judge.
- APRS, Analog APRS PTT Mode: 0 is exported as "Off".
- Optional Setting, Alarm Setting, Talk Alias Settings, Encryption Code, and the settings of 5Tone, 2Tone and DTMF have no export. The window that is read again is the judge.

### The windows change, refuse or grey out

- 5Tone, tones: times are rounded to tens. DTMF and 5Tone, PTT ID Pause Time: only as long as Auto Reset Time. DTMF, PTT ID Pause Time: 76 and more come back as "Off" when the file is opened again. 5Tone, BOT and EOT standard and time: only kept with an encode ID. 2Tone decode: a name is only kept with a tone.
- 5Tone, Information Function Name can only be typed if Information Function Option isn't "Squelch Off".
- 5Tone, Information ID NO. chooses which of 16 records the fields under it show. It isn't a setting itself.
- Digital Encryption has numbers only if Encryption Type is Common. Squelch Mode has 5 choices with an Optional Signal and a CTCSS/DCS Decode, otherwise 2. Busy Lock has 3 choices on analog channels. Analog Alarm Time is greyed out if the alarm is "Both" or "Transpond+Background", and can be used with "Alarm"; its choices are in `sweep-alarm-time`.
- Hot Key: once "Off" was chosen by hand as Call Object of an analog key, the contacts that are chosen for digital keys after it aren't taken: Call Object stays "Off", until a quick call is chosen for an analog key. In `tick-01-b`, `wanted-08-b` and `wanted-08-alias` this is why keys have "Off" although the step names a contact.
- Contact/Talk Groups: when a contact was copied and inserted, the channels whose contact stood further down had none any more: the button in the window is empty, and the export has empty cells and -1. When a contact was moved up, the channels of the two lines had each other's contact.
- Lists whose length depends on other settings: Revert Channel has 8 choices with both priority channels, 6 with one and 4 with none. On the filled baseline ARC4 Encryption Code and Analog Emergency Channel have 3 choices and Digital Emergency Channel 4. Call Alert has 3 choices for a private contact.
- Scan List: typing the name puts Priority Channel Select back to "Off". The name is therefore typed first.
- GPS Roaming: Latitude Degree goes back to what the line had before when Longtitude Degree is chosen or the focus leaves Latitude Minute. Latitude Degree is therefore chosen last, and the focus goes to Radius from there.
- GPS Roaming, tab ddd.ddddd: it shows and changes the same place as the first tab, rounded to hundredths of a minute: 27.12345 comes back as 27.12350. More than 90 becomes 90, letters become 0. Samples call this tab `gpsdeg`.
- Eighteen open samples have another SHA-256 when they are opened and saved again: `wanted-03-am-a` and `-b`, all eight `wanted-08-*` and `wanted2-04-b`, which have a gap in the lines of AM Air, and `edit-am-copy`, `edit-am-cut-2`, `edit-am-cut-paste`, `edit-am-delete-1`, `-2`, `-1-2` and `text-contact-Name-empty`. In the six `edit-am-*`, line 1 or 2 of AM Air was emptied, or a line was pasted behind an empty one. `saved_again` in the table tells it for each file.
- 5Tone, encode IDs: a digit that is repeated becomes E, the repeat tone: 17883018 comes back as 178E3018. Information Function Option "Msg Group" puts the function name into the Information ID too.
- Optional Setting: a Short Key set to "Alarm" or "Monitor" greys out the Long Key of the same button, which then is "Off". The choices of long keys that the sweeps lose in this way are in `sweep-keys`.
- 5Tone: some settings take the window back to information record 1.
- Contact/Talk Groups: there has to be at least one group call. A contact that was cut and pasted has the number of its new line as TG/DMR ID: 40 in `wanted2-01-b`, 33 in `wanted2-04-c`.
- Digital Contact List and Contact/Talk Groups: a second "All Call" isn't taken.
- APRS: Latitude, North or South, Longitude and East or West can only be changed with Fixed Location Beacon "On". Latitude and Longitude are rounded: 29.03438 comes back as 29.03433. Digipeater Path turns small letters into capitals.
- 5Tone, Information Function Option "Remotely Kill" and "Remotely Stun" are only taken if another record has "Remotely Wake Up". Samples with them set record 16 (or 15) to it, and sample `cell-5tone-wake-up` holds that record alone.
- GPS Template Text and 5Tone Information Function Name lose spaces at their end. An empty Roaming Zone Name doesn't stay empty.
- GPS Roaming, Zone, and Contact/Talk Groups, Call Alert can come back with another choice than the one taken when other settings of the same line change. The record of the sample lists them under `other`.
- Channel: Band Width, Optional Signal, Squelch Mode, Color Code, R5toneBot and R5ToneEot can look otherwise in the window than in the export. The rules are in the section on `wanted3-*`.
- Channel: Talk Around(Simplex), TX Interrupt and Squelch Mode can be changed by settings that are made after them in the same window. The record lists them under `changed`. What was entered doesn't count for those; the window that is read again does.
- In another frequency mode the CPS says "Frequency is out of range." for channels outside its bands.
- Tool, Options: without Bluetooth the CPS takes off "Bluetooth handset" too.
- Encryption Id of AES can't repeat. Those of ARC4 can.
- Model D578UVII isn't kept; the window shows D578UV again and the file is the same.
- Tool, Options, Mode, eXtended and Default Channel Information didn't change the file by themselves. OK in a window where nothing was changed can change it: see `program-only-ok-*`, and `result` and SHA-256 of the baselines in the table. Channel Talker Alias Operation, All Checked, did.

- Lengths of texts, as the windows take them: DTMF, Remotely Kill and Remotely Stun 14 (not 16); 5Tone encode table, Encode ID 40 and Name 7; 2Tone encode and decode tables, Name 7; State Information 32; Information ID and Information Function Name 7. By import, names in the encode tables of 5Tone and 2Tone can have 8.
- Friend List finds private contacts only; for others the CPS says "No available contacts found!". In the export of Digital Contact List, Call Alert "Online Alert" is called "Online Reminder" for the contacts that are in Friend List, and "Online Alert" for all others.
- AES Encryption Code: a new number is refused ("Encryption Id Can not repeat") while the way to it in the list passes one that is in use. What counts is the number under `entered`.
- Optional Setting, AM/FM: a Work Channel can only be chosen with VFO/MEM at "MEM", which is the first choice.
- Hot Key, Menu: the list has 14 choices, with "Off" first. The records of `cell-hotkey-menu-*` count 13, so `[i, 13]` there is choice i of 14, and none of them has the last one, "Radio Set". `wanted-04-a`, `-b` and `-e` have it.

### Edits that do nothing

The menu of a list, and its keys, don't do the same everywhere. Samples of edits that do nothing have the file of their baseline, and that is their result:

- Insert(Paste), Move Up and Move Down are only offered in Channel and Contact/Talk Groups. `edit-*-insert-2` presses the keys of Insert(Paste) without a copied line; the samples that copy a line and insert it are `edit-channel-copy-1-insert-2`, `edit-channel-copy-3-insert-1` and the same two for `contact`.
- In Encryption Code, AES Encryption Code, ARC4 Encryption Code and Auto Repeater Offset Frequencys no edit does anything.
- In Radio ID List, Digital Contact List and Analog Address Book a line can't be copied; it can be deleted and cut. A cut line can't be pasted in Radio ID List (`wanted2-01-b`).

### Values that close the CPS

Not used in samples: an address book number above 2147483647 typed in the window (the import takes it), an empty AES number, GPS Roaming confirmed without any zone, letters in APRS altitude, frequencies or radius. Each gives a Visual Basic run-time error and the CPS closes.
