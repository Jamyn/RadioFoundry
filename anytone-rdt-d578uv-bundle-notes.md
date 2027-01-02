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
| 53048196429, 53051890417, 53055068084 | f35afa0, 6ff66d4, 8ac630f | `asked4-*`, see below |
| 53066056581, 53073517731, 53079086739, 53081372369, 53083793333, 53087144784, 53090098484 | bbdc032, 97e1ba1, 159370b, 71cc926, 4dec5ff, d0a7831, 196242a | `asked5-*`, see below |
| 53116056735 | 5560adc | `late-edited-02`, see below |
| 53203520800, 53207050177 | 88f3ba5, 78b2834 | `late-*`, 42 older files with a gap in AM Air, see below |
| 53119325767, 53121406606, 53122777981 | a430929, f5ff145, 9a64ef1 | `allcall-*`, see below |

Without `tick-*`, `long-*`, `wanted3-*`, `rehearsal3-*`, `zonebox-*`, `asked4-*`, `asked5-*`, `late-*` and `allcall-*`, which have tables of their own, there are 4200 open samples of the main build; the 89 `wanted-*` and the 17 `wanted2-*` were made with that build only. The builds that were tried make the same file from the same steps: no sample made by two of them differs. All samples were made on 2026-12-27 and 2026-12-28, `wanted-*` and `wanted2-*` on 2026-12-29, `tick-*`, `long-*`, `wanted3-*`, `rehearsal3-*` and `zonebox-*` after them, on Windows Server 2025 with code page 1252.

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

## The samples `asked4-*`

They were made on 2026-12-31 by the main build on two runners in opposite order. Table: `anytone-rdt-d578uv-hashes-asked4-main.tsv`, archives `samples-asked4-*`, script `anytone-rdt-d578uv-asked4.py`. `asked4-a2-b-1` is the first sample of row b in group A2 of the list that asks for them. All start from `new`. They were saved, opened after a new start, looked at, saved again and exported. The windows that are named come first and in the order of the list, each photographed at once (`first_pictures`), and none is confirmed with OK.

| Run | Commit | What is in its archives |
|---|---|---|
| 53048196429 | f35afa0 | groups A1, A2, A3 and A7 |
| 53051890417 | 6ff66d4 | groups A4, A5, A6 and A8 to A15 |
| 53055068084 | 8ac630f | `asked4-a8-a` and `asked4-a8-b` |

**Run 53051890417 has `asked4-a8-a` and `asked4-a8-b` too. Those don't count; take the ones of run 53055068084.** Their files have another SHA-256 than the table on the branch. They were made again because the edits hit texts that no hot key had, see below.

Added to the record: `read` is the text of boxes in those windows, `chosen` a record that was meant and the one that the box showed when it was entered, `offered` a picture of every list to choose from with the number of its choices, where 8 also stands for more than 8 (it is how many the list shows at once), `refused` what the CPS said when it didn't take a window. `item` is a choice from the menu of a list line, `back` an import of a list that was there before, without the lines that are named.

**In the A2 samples the record names the wrong text for hot keys.** In `cells`, the number of a `content` is right, but the name behind it isn't: the list has `Off` first and the script counted without it, so the key has the text in front of the one that is named, and `Off` where the first one is named. This also holds for the same name in `step`. The files, the exports and the pictures are right. It is corrected in the script, and the two samples of A8 that count were made with the correction.

"Its old line" is the line on which a record stood before the edit.

### A1: the windows of Channel VFO A and Channel VFO B

- Each of the four samples shows in both windows what was entered, before any other window was opened. `a1-a` is the same file as `new`.
- Reverse can't be had with D+A TX D: the box is grey. If it is ticked while the type is A-Analog and the type is changed then, the tick is gone. `a1-d` did that, so its B has no Reverse.
- An analog channel has no box BT Hands Free that can be used (`passed_over`).

### A2: hot keys whose contact goes to another line, or goes away

- **Insert(Paste), Move Up, Move Down: a hot key keeps the line, not the contact.** Call Object is whoever is on the old line now, and empty if nobody is, in the window and in the export. That isn't the same as `Off`.
- **Delete, cut and paste: Call Object is `Off`,** also where another contact was pasted onto the old line (`a2-f`, key 2).
- **Digi Call Type: window and export differ.** If `Group Call`, `Person Call` or `All Call` was chosen, the export keeps that one, whatever becomes of the contact. The window shows the type of the contact that is there now, and `Off` if there is none. `Off`, `Call Tip`, `Hot Text` and `State Information` stay in both, also with an empty Call Object.
- `a2-h`: without a contact, Digi Call Type offers `Off`, `Hot Text`, `Call Tip` and `State Information` only. So the keys 3, 6 and 10 have `Off` there.

### A3: zones whose A Channel or B Channel goes to another line

- **Insert(Paste): zones follow,** members, A Channel and B Channel (`a3-a`).
- **Move Up, Move Down: zones don't follow.** Each member, A Channel and B Channel is whoever is on the old line now. If nobody is, the export has an empty member between two `|` and an empty A or B Channel. The window leaves such a member out, without a gap, and shows the first member that is there as A or B Channel.
- **Delete, cut and paste: the member is gone** from every zone. A Channel is the first member that is left. B Channel is the first one that is left, too, but the next one if that is the A Channel (`a3-f`, zone 11).
- A zone without members isn't kept: made by hand with OK (`a3-g`) or imported with empty cells (`a3-h`), it is gone after the file was opened, and its line opens as a new zone.
- In the two zones that nobody confirmed, the export has the channel on line 1 as B Channel, or nothing if line 1 has none, while the window shows the first member.

### A7: Optional Setting and AM Air

| Sample | What the window shows |
|---|---|
| a, b | FM Work Channel: the first line that is there, 5 and 3 |
| c, k, o | with no FM channel, zone or roaming zone, the box is empty; Startup Channel A and B are `VFO` |
| d, e | the chosen line cut or deleted: the first line that is there |
| f, g | AM Work Channel 2 after line 1 was deleted, or cut and pasted at the end. **The window of AM Air line 1 still opens with something in it:** 108.00000 and the name that belongs to line 2; line 2 has its own frequency and the name of line 3. The export says the same. These two and e have another SHA-256 when they are saved again |
| h, i | the zone of MEM Zone(B) cut: the first zone. MEM Zone(A) keeps its own |
| l, p | the only zone, or all roaming zones deleted: empty, and `VFO` |
| m, n | the offsets that were chosen are gone from the list, or the whole list: `Off` |

### A4: scan lists whose priority channels go away

- **Deleted, or cut and pasted on a far line: Priority Channel shows `Off`** and is exported as `Off`. If the deleted channel was on line 1, the export is empty instead (`a4-b`, list 2).
- `a4-c`: after "Move Down" on the empty line in front of it, the channel is on another line, and its old line is empty. The window shows `Off`, the export is empty. The other priority channels behind the inserted line follow it.
- Priority Channel Select stays as it was. The members are as in A3.

### A5: channels that name a code or a number that the list doesn't have

| Samples | Fields | Export | Window |
|---|---|---|---|
| a, b | DTMF ID, 2Tone ID, 5Tone ID | the first line that is there, 2 in a and 1 in b, instead of the number that was imported | the same |
| a, b | R5toneBot, R5ToneEot, imported as 0 | 0 | the first line that is there |
| c, d | 2TONE Decode | the first line of the table that has something instead of a line that hasn't; 0 stays 0 | the first line also for 0 |
| c, d, e, f | DTMF ID, 2Tone ID, 5Tone ID with empty lists | 1 | empty |
| e, f | R5toneBot, R5ToneEot with an empty 5Tone Encode | the number that was imported, up to 100 | `customize` for every number, also 0 |
| g, h | AES Digital Encryption, ARC4 Encryption Code, after the number of their line was set to `Off` | the line, 3 | `Off`; the others show the number that was typed for their line |

- For g and h, Encryption Type in Optional Setting was set to `Extend Encryption` first. **The export has the line of an AES number in the column Digital Encryption;** AES Digital Encryption has "Normal Encryption" there in every channel. The CPS takes `Off` as AES Encryption Id and as ARC4 No.; the key behind it wasn't touched.

### A6: emergency channels and codes that go away

- **Insert(Paste): both channels follow** (a).
- **Everything else: the box shows the first channel of its type,** analog or digital: after "Move Down" (b), a change of the channel's type (c, d), cut and paste (e) and delete (f). In d the first analog channel is the one that was digital before.
- g, h: without a channel of its type the box is empty. The other one keeps its channel.
- i: with 5Tone chosen and no codes, Analog Emergency ID has nothing to choose and stays empty (`passed_over`). k: after line 4 of DTMF Encode is gone it shows 1.
- In b, the old line of the analog channel is empty and that of the digital one has an analog channel. What is shown when a channel of the same type comes onto the old line isn't in any sample.

### A8: hot key texts and friends that go away

- a, b: the hot keys whose text was deleted, cut and pasted on a far line, or emptied in the table State Information show `Off` as Content. Digi Call Type stays, and so do the other keys. **The export differs:** in the column Content it has the number of the line on which the text stood, also after the text is gone from it.
- c, d: the friends whose contact was deleted, or cut with Ctrl+X, are gone from the Friend List. The other five keep the number of their line.

### A9: lists whose only member goes away

| Step | Receive Group Call List (a, b) | Zone, Scan List (c to f) | Roaming Zone (g, h) |
|---|---|---|---|
| a line inserted in front of the member | the group doesn't follow: the member is whoever is on the old line now; if nobody is, it is a missing one | follows | not offered |
| "Move Down" on the empty line in front of it | not in a sample | the member is a missing one | not offered |
| deleted, or cut and pasted on a far line | the group is gone | the list is gone | the zone is gone |

- **A missing member** is an empty name in the export, for a receive group with `-1` as its number. The window doesn't show it: its list of members is empty, or has only the others.
- **None of the four lists keeps a record without members** that was imported so. So an empty name in the export of a record means a missing member, not that there is none, in all of these samples.

### A10: DMR MODE, Simplex, Color Code, Talk Around

- a to d: DMR MODE `Repeater`, chosen once in the window on an empty line, is exported as 0 with Simplex `Off`, for each type. These are the pairs that were wanted.
- Color Code comes back as it was chosen, in the export. For A-Analog it is grey.
- **Talk Around(Simplex) and Reverse can't both be ticked: the one that is ticked last takes the other one away.** In c, Reverse was ticked last, in d Talk Around. D-Digital and D+A TX D have no Reverse. So of 16 combinations 10 can be had.
- e, f: DMR MODE 1 with Simplex `On`, or 2 or 3 with `Off`, can't be had. The window offers four choices:

| Last choice in the window | DMR MODE | Simplex |
|---|---|---|
| `Repeater`, on an empty line, nothing chosen before | 0 | Off |
| `Repeater`, after another choice was confirmed with OK | 1 | Off |
| `DMO/simplex` | 0 | On |
| `DCDM/Double Slot` | 2 | On |
| `DCDM TS split` | 3 | On |

- f: the pairs 1 and `On`, 2 and `Off`, 3 and `Off` are imported without a word, and exported as 1 and `Off`, 2 and `On`, 3 and `On`.

### A11: Call Alert

- a: by hand, Call Alert is `None` as soon as the Call Type changes, so nothing else can be had if it is set first. Contact/Talk Groups takes one All Call: the second and the third turned out as `Group Call` with their old number, without a word.
- c: Digital Contact List refuses a second All Call: "Number is invalid or already exists, please change the number!" The window was closed with Cancel (`refused`), and those three contacts are as they were imported.
- b, d: the import takes every combination, and several All Calls, and the export has them as they were imported. **The window shows something else for group calls and all calls:** `Online Alert` where `Ring` was imported, and `None` where `Online Alert` was.
- An All Call shows 16777215 in the window, in grey, if nothing of "`allcall-*`" below applies. The export has the number that was imported, or 16777215 if All Call was chosen by hand.

### A12: All Call behind a missing line

The All Call has its name, type and texts in the window and in the export in all five, and so have the contacts in front of it and behind it. In e it is on line 2741, line 1203 was deleted, and the whole export is in the archive `samples-*` only.

### A13: 5Tone, Information Function Name

After the option was changed from `Call All` to `Squelch Off`, Function Name is empty for each number, with and without `Remotely Kill` in between. In b the number 16 was set to `Remotely Wake Up` first, because the CPS asks for that before it takes `Remotely Kill`; Decoding Response is `Beep Tone & Respond` afterwards.

### A14: numbers

| Sample | Entered | Shown after it was opened again |
|---|---|---|
| a | Radius 12500, 12881, 13643, 14170, 29264, 29791 m, then `Inch System` | 41010, 42260, 44760, 46490, 96010, 97740; exported in metres as imported |
| b | 13262, 14024, 14551, 14932, 15313, 29645 | 43510, 46010, 47740, 48990, 50240, 97260; exported as imported |
| c to f | 625, 812, 1875, 9995 `Feet`, then `Meter` | 191, 247, 572, 3046 |
| g | 411.12343, 462.98767, 141.33332, 167.77778 | 411.12340, 462.98760, 141.33330, 167.77780 |
| h | 402.71831, 477.64219, 137.90904, 172.05056 | 402.71830, 477.64220, 137.90910, 172.05060 |
| i, k | AM Air 118.12345, 121.00001, 133.99999 | the same in the window; 118.1235, 121.0000, 134.0000 in the export |
| l, m | APRS TG 70000 and Transmission Frequency [MHz] 700.5; 16777215 and 1299.975 | exported as imported. **The window has no box for these two columns:** the eight numbers and frequencies that it shows have columns of their own, and are 0 |

VFO Scan doesn't round alike everywhere: 462.98767 became .98760, and 137.90904 became .90910.

### A15: letters that a box can't show

- `_` can be seen in names and messages. Alone in the small boxes APRS Symbol Table and APRS Map Icon it can't: the picture is empty. Marked and copied, the text is `_` there and in all other boxes (`marked`), and so is the export.
- `.`, `,`, `|` and `;` are taken as APRS Map Icon. In c, `.` was changed to `,`, in d `|` to `;`, and the last one came back.
- A tab is taken by the import, inside Your Call Sign (`e-1`) and as APRS Map Icon (`e-2`). The first shows as a gap, the second as nothing. Copied and exported, both are a tab.

## The samples `asked5-*`

They were made on 2027-01-01 by the main build on two runners in opposite order. Table: `anytone-rdt-d578uv-hashes-asked5-main.tsv`, archives `samples-asked5-*`, scripts `anytone-rdt-d578uv-asked5.py` (what they are) and `anytone-rdt-d578uv-asked5-make.py`. `asked5-5-a` is sample a of number 5 of the list that asks for them, `asked5-11-3a` the first one of rule 3 of number 11, `asked5-gap-*`, `-dtmf-*`, `-vfo-*`, `-own-*` and `-unit-*` are some that the list doesn't have. All start from `new`. They were saved, opened after a new start, looked at, saved again and exported, and the record is that of `asked4-*`.

| Run | What counts |
|---|---|
| 53066056581 | numbers 1, 4, 5 and 11 and the gaps, without `asked5-11-3a`, which failed there |
| 53073517731 | `asked5-11-3a` and numbers 2, 3, 7, 8, 9 and 10. **Its `asked5-3-i` doesn't count:** the import had emptied the DTMF codes there |
| 53079086739 | `asked5-1-f1`, `-1-f2` and `-3-i` |
| 53081372369 | `asked5-11-7a` and `-11-7b` |
| 53083793333 | `asked5-dtmf-a`, `-dtmf-b` and `-vfo-b`. `asked5-vfo-a` failed there on both runners: the script chose a value that the list Scrambler Set doesn't have |
| 53087144784 | `asked5-vfo-a`, `-own-a` and `-own-b` |
| 53090098484 | `asked5-unit-a` and `-unit-b` |

New in the record:

- `lines`: a list was exported and imported again with records on other lines, or without them: `[9, [10]]` is the record of line 9 on line 10, `[9, []]` is no line 9.
- `once-more`: the CPS was started anew and the same file opened a second time. The same windows come in the opposite order then, so the one that was opened first is opened last. It is in 56 samples: all of number 1 to 5, `11-3`, `11-4`, `11-7`, `gap-c`, `dtmf-*`, `vfo-*` and `own-*`. **In each of them every box shows the same both times.** `unit-a` and `-b` have it too, and there one box differs: see "Radius in metres or feet".
- A text `null` in `read` means that the box shows a name that the script doesn't know from the steps, most often one with a "1" behind it, as the CPS names a copy. The picture has it.

"Moved by the menu" is "Move Up" or "Move Down", which only Channel and Contact/Talk Groups have, as they have Insert(Paste). "Moved by import" is the step `lines`.

Sixteen of them have another SHA-256 when they are opened and saved again: `asked5-dtmf-a`, and fifteen with records in AM Air: `asked5-1-a1`, `-a2`, `-a3`, `-b1`, `-b2`, `-c1`, `-c2-1`, `-d1`, `-d2-1`, `-e1-1`, `-e2`, `asked5-10-1a`, `-10-1b`, `-11-3a` and `-11-3b`. `saved_again` in the table tells it for each file.

### Number 1: a chosen line is empty

Sample a: in front of all records and never chosen by hand; b, e: between two; c: behind the last; d: no record at all; in d1 line 1 of seven lists of `new` was deleted and nothing chosen. b1 by an insertion, b2 and c1 moved by one line, c2 and e1 imported again without the record, e2 cut and pasted on a far line, d2 emptied. In c2, d2 and e1 the sample `-1` has the list Channel edited and nothing else, `-2` all others.

**The place of the line makes no difference.** What was done to the list does:

| Box | The record moved by import | By the menu, or a line inserted | Gone, or cut and pasted | The list is empty |
|---|---|---|---|---|
| MEM Zone(A), (B) | **the same zone** | | the first zone | empty |
| Priority Zone, Startup Zone | **the first zone** | | the first zone | empty |
| Startup Channel | the channel at the chosen place of the zone that the box shows now | | the same | `VFO` |
| Roaming Zone (Optional Setting) | the first one | | the first one | empty |
| FM Work Channel | the first line | | the first line | empty |
| AM Work Channel | | | 1 | 1 |
| Auto Repeater(UHF), (VHF) | the same offset, below 1 MHz written as "700.00 KHz" | | `Off` | `Off` |
| Report Channel | | `Current Channel`; the export keeps the number of the old line | the same | the same |
| Emergency channels | | moved: the first channel of their type; inserted: the same channel | the first channel of their type | empty |
| Analog Emergency ID, 5Tone | the first line | | the first line | empty |
| Channel: Contact | | nothing, and empty cells with -1 in the export | the first contact | can't be empty: the last group call can't be deleted |
| Channel: Radio ID | the same | | the first one | empty |
| Channel: Scan List, Receive Group List | the same | | `None` | `None` |
| Channel: 2Tone ID, 5Tone ID, 2TONE Decode | the first line, in the export too | | the same | empty; 1 and 0 in the export |
| Channel: R5toneBot, R5ToneEot | the first line; the export keeps a number | | the same | `customize` |
| Channel: AES Digital Encryption, ARC4 Encryption Code | | | `Off`; the export keeps the line | the same |
| Members of a zone or a scan list | | moved: a missing member; inserted: they follow | no member any more | the zone or list is gone |
| Members of a receive group | | a missing member | no member any more | - |
| Members of a roaming zone | follow | | no member any more | - |

- Nothing chosen (a1, a2): every box shows the first record that is there, Startup Channel `VFO`, the offsets `Off`, Report Channel `Current Channel`, Analog Emergency ID nothing. `a3` has the settings that a box needs made in `new` before the lists came, and shows the same.
- **GPS Roaming, Zone: the number in the export is that of the line, one less, if the line was imported, and the window shows the zone on that line.** A zone that is chosen in the window is exported as its place among the zones that there are. The window then shows the zone on the line with that number, or nothing. So in a list with gaps the box shows another zone than the one that was chosen, or none, in every sample; also where no zone was touched (c2-1, e1-1). An emptied line shows nothing.
- AM Air, line 1: it is always there, also after the list was emptied (d2-2) or line 1 deleted (d1).
- **DTMF codes are exported empty if M1 is empty, as in these samples (see "DTMF codes" below), so the step `lines` with DTMFEncode empties that list.** In all samples of number 1 but c2-1, e1-1 and d2-1 the box DTMF ID is therefore that of an empty list: nothing in the window, 1 in the export. `1-f1` and `1-f2` move the codes in the window DTMF instead: **DTMF ID and Analog Emergency ID show the first line that has a code if the chosen line is empty,** wherever the chosen one stood, and the export has that line for DTMF ID too, also for channels in which nothing was chosen. A line with another code on it keeps its number.
- Without any channel (d2-1) no zone and no scan list is left.

### Number 2: a chosen channel changes its type

- Report Channel is `Current Channel` for every channel whose type was changed; the export keeps the number of its line. Those whose type stayed keep their channel.
- **Each emergency channel shows the first channel of its type,** wherever the chosen one stood. If no digital channel is left (g), Digital Emergency Channel is empty and the analog one keeps its channel; if no analog one is left (h), the other way round.
- Digital and analog channels can't both stand in front of all others, so a and b, and e and f, have one each.

### Number 3: the windows of VFO A and VFO B

Each sample has two channels with the same values beside them. Both windows show after saving and opening what the window had when OK was pressed, in every box, and so do the two channels.

- Three boxes were changed in the window before OK, by settings made after them, as in other samples. Color Code 15 became 14 with `DCDM/Double Slot` (a). TX Interrupt became `Off` in the four windows in which TDMA Adaptive, SMS Confirmation, BT Hands Free, APRS RX, Work Alone and DataACK Disable were ticked (a, and VFO B in b), and stayed `Low priority` in the one without them. Talk Around(Simplex) lost its tick in VFO A of b, but not in channel 31 with the same settings and other frequencies. Which setting does it wasn't tried.
- D+A TX D and A+D TX A: Band Width, Optional Signal with its codes and PTT ID are greyed, for D+A TX D Scrambler too. Squelch Mode offers two choices.
- The cell Radio ID of an analog channel is empty in the export if none was chosen. VFO A and VFO B have the first Radio ID there.
- g: with codes on the lines 3, 6 and 9 only, the boxes DTMF ID, 2Tone ID and 5Tone ID show 3 in VFO A and B, in the window and in the export, without having been chosen. The channels beside them have 1 in the export.
- h: the records were moved one line down by import. Contact is empty, Radio ID keeps its record, 2Tone ID and 5Tone ID are 4, the first line that there is.
- i: as h, with DTMF in VFO A and 2Tone in VFO B. DTMF ID, 2Tone ID, 5Tone ID, 2TONE Decode, R5toneBot and R5ToneEot show 4 in both windows, the first line that there is.

### Number 4: hot keys whose contact isn't on its line any more

- **Call Object is empty for each of the nine keys, in the window and in the export,** whether the empty line is between others (a, b), in front of all contacts (c) or behind them (d). Digi Call Type in the window is `Off`, in the export the type that was chosen: `Group Call`, `Person Call`, `All Call`.
- With `Off`, `Hot Text`, `Call Tip` and `State Information` Digi Call Type stays, and so does the text.
- Keys 10 to 12: after Call Object was set to `Off`, Digi Call Type was `Off` by itself, in the window and in the export. That isn't the same as an empty Call Object.
- f: another contact pasted onto the old line of the keys 1, 4 and 7 is their Call Object, and the window has the type of that one.
- Keys 23 and 24: the text was moved by import. Content is `Off` in the window, the export keeps the old number.
- The columns behind Call Object are those of key 1 in every line: its type and number, or -1 if key 1 has no contact.

### Numbers 5 and 6: zones and scan lists whose chosen channel is on an empty line

Both are in the same four samples. First opening: Zone before Scan List; second opening: Scan List first.

- Zone: **A Channel and B Channel both show the first member that is there,** whether they were the same channel or two, and whether the members are in order or not. They are empty if no member is there (b, zone 26). The export is empty for both.
- Scan List: Priority Channel 1 and 2 show `Off`, and the export is empty for both. Priority Channel Select stays.
- The members: as in `asked4-a3-*`, left out in the window, empty between two `|` in the export.

### Number 7: Simplex, DMR MODE and the rest together

- a, b: 200 channels each. Simplex in the file doesn't count, the import sets it by DMR MODE: 0 gives `On`, 1 `Off`, 2 and 3 `On`. TDMA is `On` for 2 only. Busy Lock `Always` comes out as `Off` for A+D TX A.
- The window: 0 with `On` is `DMO/simplex`, 1 `Repeater`, 2 `DCDM/Double Slot`, 3 `DCDM TS split`. Color Code 15 with 2 or 3 is shown as 0, the export keeps 15. Talk Around(Simplex) is ticked if the export has `On` there and `Off` for Reverse.
- c: `Repeater` chosen in the window of a channel that came by import is 1 with `Off`.

### Number 8: Call Alert

- a, b: the export has what was imported, but `None` for `Online Reminder`. **The window shows something else for a Group Call and an All Call: `Online Alert` for `Ring`, and `None` for `Online Alert`.** For a Private Call it agrees with the export.
- c: chosen in the window first and the call type changed after it: `Ring` is exported as `Online Alert` and shown as `None`, `Online Alert` is exported as `None`.
- The number of an All Call is 16777215, greyed, in all 126 contacts that were opened. Contact/Talk Groups took one All Call by hand; the one in Digital Contact List came out as a Group Call.

### Number 9: All Call behind a missing line

- **Every All Call is shown as an All Call with 16777215,** with a missing line in front of it, behind it or none, as in `asked4-a12`. The older picture that the list speaks of didn't come again.
- A contact that is cut in Digital Contact List can't be pasted there (a, b). Line 20 opens as a new `Contact 1`, Private Call, without a number. In c and d the contact came there by import.

### Number 10: single lines and boxes

- 1, AM Air: with line 1 deleted, its window shows 108.00000. In `10-1a` the names of lines 1, 4 and 9 are empty; in `10-1b` the window shows names of other lines (line 1 that of 2, 2 that of 4, 4 that of 6), 5 and 6 have none. The deleted line 3 is empty.
- 2, 5Tone: after Squelch Off, Function Name is empty in the window. Where Function Option was `Msg Group`, Information ID shows the name that was entered.
- 3, Hot Key Content: when Digi Call Type is changed to one without texts, the window shows `Off` and the export keeps the number. Changed to State Information or Hot Text, it shows the text on that line of the other list, or `Off`.
- 4, GPS: with Distance Unit `Inch System` the window shows the radius as it was imported and as it is exported, in metres, for all 64 values (1 to 2144 and 26993 to 30000). Under A14 the window has feet. There a tab of Optional Setting had been opened after the start, here none, see "Radius in metres or feet". Minutes are exported rounded to .00.

### Number 11: samples that are to break a rule

None of the rules broke.

- 1a, 1b: only the keys 7 and 12 are used. Moved by the menu: Call Object empty. **Moved by import: both keys keep their contact,** with its new line. So hot keys follow an import, not the menu.
- 2a, 2b, 2d: the columns behind Call Object follow key 1, whatever the other keys have; with key 1 on Analog they are empty and -1. Key 1 on Menu is `asked4-a2-d`.
- 3b: the record in front was moved or pasted onto the chosen line. Every box that names a line shows that record: zones, Roaming Zone, channels, emergency channels, hot keys, texts, A Channel, B Channel and priority channels. Radio ID and Receive Group List were moved by import and stay with their record. 3a: a record from a far line was moved onto the chosen line by import, and the old line is empty. MEM Zone, Startup Zone, Roaming Zone, A Channel, B Channel, priority channels, Report Channel, Digital Emergency Channel, scan list, receive group, contact, hot keys and texts show the record that stands there now. **Priority Zone(A) and (B) show the first zone,** in 3b the one on the chosen line; why isn't known. Analog Emergency Channel is the first analog one, as the record was a digital channel. Radio ID is the first one, the offsets are `Off`. FM and AM Work Channel, 2Tone ID, 5Tone ID and 2TONE Decode keep their line.
- 4a, 4b: forty zones and forty roaming zones, the chosen one moved by import: MEM Zone keeps its zone, Priority Zone, Startup Zone and Roaming Zone show the first one of all, not the neighbour. The list Roaming Zone takes 64 lines.
- 6a, 6b: the import takes every combination and the export has it. The first pictures of all 64 channels show Band Width, Optional Signal and Squelch Mode as the rules under `wanted3-02-*` say.

- 7a, 7b: zones are imported, none on line 1. Startup Zone A and B show the first zone that there is, both Startup Channels `VFO`, and MEM Zone and Priority Zone the first zone too. It makes no difference whether no window was confirmed (a, where the four Startup boxes are grey) or Power-on was, with Default Startup Channel `On` (b).

### The three gaps

- `gap-a`, contacts without gaps and a line inserted in front: **a channel has the contact that is on the old line now,** the inserted copy itself if that is the one. The two contacts that stood alone are on other lines, and their channels have none: an empty button, empty cells and -1. Receive groups: the same for their members.
- `gap-b`, "Move Up" and "Move Down" beside an empty line: the contact is gone from the channel, as above; a receive group has an empty member with -1.
- `gap-c`, two channels of one type change places: **Priority Channel, the emergency channels and Report Channel show the channel that is on the old line now.**

### DTMF codes: what the export says, and what the window shows

`asked5-dtmf-a` imports 16 codes, each another one, and `asked5-dtmf-b` has 16 typed into the window. Both were opened twice after a new start.

- **The window shows M1 to M16 each with its own code, in both samples and both times.**
- **The export has the code of M1 on every line, cut to the length of the code that belongs there.** In b M1 is `115683000B1` and M2 `49940C2`; line 2 of the export is `1156830`. In a M1 is the shortest code, so it is there whole on each line.
- It is the same in every sample of `asked4-*` and `asked5-*` that has codes. If M1 is empty, all lines are. So this export is no source for a code but M1, and an import of it doesn't give the codes back.
- `asked5-dtmf-a` has another SHA-256 when it is opened and saved again, `-b` has the same.

### VFO A and VFO B with Reverse

`asked5-vfo-a` has A-Analog in VFO A and A+D TX A in VFO B, `asked5-vfo-b` the other way round. Talk Around(Simplex) isn't ticked. The other boxes have values of their own in each of the four windows, and some that `asked5-3-*` don't have: APRS Report Type `Analog` with its two boxes, ARC4 with Random key, the scrambler, SMS Forbid.

- **Reverse is ticked in both windows, in both samples and both times**, and the export has `On`.
- Every box shows what was entered. With A+D TX A, Band Width and Random key were grey and weren't entered; Band Width is 12.5K there.
- ARC4 Encryption Code shows the number that the code has, 21 and 13, and the export the line, as in other channels.

### Radius in metres or feet

Distance Unit is `Inch System` in `asked5-unit-a` and `-b`, and six lines of GPS Roaming are imported. Each sample has three of the numbers that `asked4-a14-*` has, which are in feet there, and three of those of `asked5-10-4*`, which are in metres there.

| Windows, in this order | Radius, a | Radius, b |
|---|---|---|
| GPS Roaming, first window after the start | 12500, 107, 14170, 1950, 29264, 27769 | 883, 13262, 29903, 15313, 2047, 29645 |
| GPS Roaming, after Optional Setting: GPS/Ranging in a, Work Mode in b | 41010, 351, 46490, 6398, 96010, 91106 | 2897, 43510, 98107, 50240, 6716, 97260 |
| b: once more after GPS/Ranging | | the same |
| new start, Optional Setting first, on the same tabs | as in the second line | as in the second line |

**With `Inch System`, GPS Roaming shows metres as long as Optional Setting hasn't been opened since the start of the CPS, and feet from then on, whatever tab was open.** The number has nothing to do with it. Feet are metres divided by 0.3048, rounded. The export has metres always. It is the only box known so far that depends on a window opened before it.

### Channels entered by hand without a record on line 1

The lists Radio ID, 2Tone, 5Tone, the DTMF codes and 2Tone decode have nothing on line 1, and nobody chooses anything in these boxes. Seven channels of all four types are typed into the window Channel: in `asked5-own-a` after the lists were there, in `asked5-own-b` before.

| | Window, both | Export, a | Export, b |
|---|---|---|---|
| Radio ID | the first one, grey for A-Analog | empty | the first one |
| DTMF ID, 2Tone ID, 5Tone ID | the first line that is there, also where the box is grey | 1, 1, 1 | the first line |
| 2TONE Decode | the first line that is there | 0 | 0 |
| R5toneBot, R5ToneEot | the first line that is there | 0 | 0 |

- So the window doesn't tell the two apart, and the export does. Channel 1, Channel 2, VFO A and VFO B, which `new` has already, are as in b in both samples.
- The seven channels of a say the same as the two in `asked5-3-g`.

## A pilot: does looking change the file?

`anytone-rdt-d578uv-saves.py`, run 53104506352, main build on two runners. Its files don't count and weren't kept. Four codeplugs were saved, opened after a new start and saved several times, with windows and an export in between; only the SHA-256 was compared. Both runners gave the same hashes throughout.

| Codeplug | Opened and saved again | Export, windows, further saves in the same session |
|---|---|---|
| AM Air, six channels imported, lines 1 and 3 deleted | another file, every time the same one | no change |
| AM Air, three channels imported on the lines 2, 5 and 9 | the same file; the import closes such gaps | no change |
| all 16 DTMF codes imported | the same file | **another file after the window DTMF, also with Cancel**; no change after that one |
| DTMF codes 2, 5 and 9 imported | the same file | the same |

- The other windows were four tabs of Optional Setting, Alarm Setting, APRS, Talk Alias Settings, 2Tone, 5Tone, Hot Key, GPS Roaming, a channel and VFO A. None of them changed a file.
- DTMF: OK gives the same file as Cancel, and that one stays the same when it is opened, looked at and saved. Window and export show the same codes before and after. Codes that were typed don't have this: `asked5-dtmf-b` stays the same file.
- AM Air with a gap: the file that was saved again changes once more when it is opened in its turn, and one more name is gone then: line 4 showed the name of line 6 after the first opening and none after the second. So what a sample shows is only seen by opening the sample itself.
- In the export the name of a line that has none can look otherwise from one export to the next.

## `late-edited-02`: an old picture that wasn't too late

`edited-02` of the first set was made again from its own steps by all three builds, each on two runners: run 53116056735, commit 5560adc. Tables: `anytone-rdt-d578uv-hashes-late-main.tsv`, `-second.tsv`, `-control.tsv`, archives `samples-late-*`, script `anytone-rdt-d578uv-late.py`. **In each build the file is the same as `edited-02`.**

The question was line 3 of Digital Contact List. The older picture has `Group Call` and no number, the export `All Call` and 16777215, and the script had pressed keys before that picture. Now the window was opened first of all, and photographed before any key (`late-edited-02-first-001.png`), and once more in its turn (`-first-002.png`).

| | Call Type | TG/DMR ID | Call Alert |
|---|---|---|---|
| when it was entered, before OK | `All Call` | 16777215, grey | `Online Alert`, grey |
| the window, both first pictures, three builds, two runners | `Group Call` | empty | `None`, grey |
| the export | `All Call` | 16777215 | `Online Alert` |

- **So the keys aren't the reason.** The window shows this from the start, and the older picture is right. Window and export differ.
- All other texts of the contact are the same in the window and in the export.
- The contact came by import on line 3 as a private call and was made an All Call in its window. Then line 2 was deleted.
- At first it was the only one of its kind: 75 other All Calls with first pictures all show `All Call` and 16777215. **Since then the reason is known, and it is neither the alert nor the deleted line:** the All Call in Contact/Talk Groups of the same sample, made by hand with `None`, is on line 2, and this one is on line 3. See "`allcall-*`" below.
- AM Air, whose line 5 was deleted, was looked at too: lines 1 to 4 have their names in the window, line 6 has none. In the export the name of line 6 is 16 bytes that aren't text.

## `late-*`: names in AM Air behind a gap

In 42 older files of 34 samples a line in front of the last one is missing in the list AM Air, and nobody had looked at all the names behind it. They were made again from their own steps, by the same build, each on two runners: 34 files of the main build, 4 of each other one. Runs 53203520800 (8 files) and 53207050177 (34 files). `late-<name>` is made from `<name>`; `edit-am-cut-2` is the same file as `edit-am-delete-2`, so `late-edit-am-delete-2` stands for both.

- **Each of the 42 files has the SHA-256 of the older one,** on both runners.
- After the windows that the older sample had opened, each line of AM Air that the export has was opened, and line 1 too. Each has a picture at once, before any key: `first_pictures` in the record, with `am` as the window.
- **`late-wanted2-04-b` is missing in this.** Its file is right, but the lines of AM Air weren't opened, on neither runner: the script passed over them in a sample with the step `after`. That is corrected, and the sample is made once more for its pictures.

What the other 41 files show, on the lines behind the first missing one:

| Name in the export | Name in the window | Main | Second | Control |
|---|---|---|---|---|
| has letters | the same text. The signs that aren't text at its end aren't seen | 186 | 57 | 57 |
| has no letter: one sign that isn't text, or sixteen | empty | 86 | 6 | 6 |

- No line shows anything else, and the pictures of the two runners are the same in each box.
- The frequency is the one of the line, in the window and in the export.
- The name needn't be the one that was entered on this line. `late-asked5-1-a1` has the same name on lines 3 and 7, and none on the others, in the window and in the export.
- In front of the missing line it is the same rule. 22 names have no letter there, and their boxes are empty too: 13 on line 1, and nine on the last one or two lines of files whose export misses no line (`late-edit-am-delete-1`, `late-asked4-a7-f`, `-g`, `late-fresh-edited-10`).
- Four pictures are of lines that the export doesn't have: line 3 of `late-edited-08` in each build, and line 17 of `late-wanted-08-d`. The window opens, with no frequency and no name.

## `allcall-*`: when an All Call shows as a group call

Ten samples of the main build, each on two runners, all with the same hash: runs 53119325767 (a to f), 53121406606 (g to i), 53122777981 (j). Table `anytone-rdt-d578uv-hashes-allcall-main.tsv`, archives `samples-allcall-*`, scripts `anytone-rdt-d578uv-allcall.py` and `-allcall-make.py`. The question came from `late-edited-02`: why does line 3 of its Digital Contact List show `Group Call` and no number, while the export has `All Call` and 16777215?

**What the samples say: it depends on one thing, whether Contact/Talk Groups has an All Call with the number 16777215, and on which line.**

- If there is one, every All Call **on a line with another number** shows as `Group Call`, in Digital Contact List and in Contact/Talk Groups. TG/DMR ID shows the number that the export has, and nothing if that is 16777215.
- The All Call on the line with the same number, in either list, shows as `All Call` with 16777215 in grey.
- If Contact/Talk Groups has none with that number, every All Call shows as `All Call` with 16777215.
- **The export has `All Call` in every case,** with the number that was imported, or 16777215 if it was made by hand. Name and texts are the same in the window and in the export.
- Call Alert is grey and shows what it shows for every All Call: `Online Alert` for `Ring`, `None` for the others.

An All Call that was made by hand always has 16777215. One that was imported has the number of the import. So two All Calls by hand on different lines of the two lists are enough.

| | Digital Contact List | Contact/Talk Groups | Shows `Group Call` |
|---|---|---|---|
| a | line 3 by hand, from an import with `Ring`; then line 2 deleted | none | none |
| b | as a, without an alert | line 3 by hand, from an import with `Ring`; then line 2 deleted | none |
| c | as a, nothing deleted | none | none |
| d | as a, line 2 deleted before line 3 is made an All Call | none | none |
| e | line 3 by import with `Ring` and a number of its own; then line 2 deleted | line 3 by hand, from a group call with `Online Alert`; then line 2 deleted | none |
| f | line 34 entered by hand with `Ring`, made an All Call in a second visit; then line 33 deleted | none | none |
| g | line 3 by hand | line 5 by hand | **digital 3**, no number |
| h | line 3 by hand | lines 5 and 8 by import, numbers of their own | none |
| i | lines 3 and 5 by import, numbers of their own; line 8 by import, 16777215 | line 5 by hand | **digital 3**, its number; **digital 8**, no number |
| j | lines 3, 4, 5, 6, 8 by import, numbers of their own; line 10 by import, 16777215 | line 5 by import, 16777215; line 8 by import, a number of its own | **digital 3, 4, 6, 8**, their numbers; **digital 10**, no number; **contact 8**, its number |

- a has the steps of `late-edited-02` in that list and doesn't show it. Alert, by hand or by import, and the deleted line, before or after, make no difference: a to f.
- b and e have the All Calls of both lists on line 3. In `late-edited-02` they are on line 3 and line 2.
- Why the later ones were made: a to f left the question open. Two older samples, `tick-01-d` and `asked5-8-c`, pointed at the other list, see below. g to i were made for that. They left open whether it is the hand or the number, and whether Contact/Talk Groups can show it too; that is why there is j.
- The pictures were taken before any key, and that window was the first one opened; after another start it was the last one. Both times it showed the same.
- **Contact/Talk Groups can do it only by an import:** the window takes one All Call, and that one has 16777215.
- **All first pictures of All Calls in these and the older open samples agree with this: 101 contacts, 311 pictures, without an exception.** Ten of them show `Group Call`: nine here and the one in `late-edited-02`.

**When it is entered, something else happens.** If Contact/Talk Groups has such an All Call already, and `All Call` is then chosen in the window of a digital contact on another line, the box goes to `Group Call` at once. After OK the contact **is** a group call with a number of its own, in the export too: `tick-01-d`, digital 3 and contact 1; `asked5-8-c`, digital 19 and contact 8. On the line with the same number it stayed an All Call; no open sample of a later group has that, only samples of the first set. So the order counts: first digital, then contact gives an All Call that shows as a group call; first contact, then digital gives a group call.

Also in j: an All Call with `Online Reminder` has `None` in the export, as in `asked5-8-b`.

Not known: what shows if Contact/Talk Groups has 16777215 on more than one line; if a group call or a private call has that number; if only Digital Contact List has it, beside All Calls with other numbers.

## Known exceptions

For these the CPS changes, drops, hides or exports something else than what was entered. The expected value is always the one that comes back; this list says where the export can't be the judge, or where export and window differ.

### Lists that keep something

- The AM Air list isn't cleared by Open, nor by a new start of the CPS. File, New and then Open clears it. So every sample begins with a new start, New and Open, and the baseline saved again must have its own SHA-256 before a sample goes on.
- A CPS that is started has the last file open. Some files count as changed as soon as they are open, and New and Open then ask whether to save them. The answer is No, and the record says so.
- 5Tone: if the codeplug that was open before had a BOT or EOT Encode ID that was set in the 5Tone window, something of it is left after a new start, New and Open, and gets into the next file as soon as the 5Tone window is confirmed there. So the CPS is started twice before a sample, with the baseline as its last file.
- Tool, Default Channel: what is set there stays, also after a new start. Codeplugs that the CPS makes itself afterwards (File, New and Model Information) aren't the usual ones. `program-default-channel-filled` changes it and comes last in its job.

### The import changes or drops

- DTMF Encode: all 16 codes become copies of the first one in the export, each cut to its own length, see "DTMF codes" under `asked5-*`. The window keeps them, also imported ones. The codes are therefore typed in their window.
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
- Scan List with priority channels and AES Encryption Code made by hand: refused, "ImportFromFileErrorr". The CPS doesn't even take back its own export of a scan list with priority channels. Times are 0.0 after an import. They are set in the windows. An earlier version of these notes said the same of Auto Repeater Offset Frequencys. That was wrong: the CPS takes this list if each number has " MHz" behind it (`asked4-a7-m` and `-n`), and refuses it without.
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
- Digital Contact List and Contact/Talk Groups: a second "All Call" isn't taken in the window. The import takes several (`asked4-a11-*`).
- Both lists of contacts: an All Call shows as `Group Call` if Contact/Talk Groups has an All Call with 16777215 on a line with another number. The export keeps `All Call` (`allcall-*`). And if that one is there first, `All Call` can't be chosen for a digital contact on another line: it becomes a group call, in the export too.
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
