<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 The RadioFoundry Authors -->

# AnyTone AT-D578UV: notes for whoever works from the open samples

This says what the open samples are, how to read their tables, and where the CPS keeps something else than what was entered. It says nothing about the content of a `.rdt` file and nothing about the samples that are held back.
Neither read nor run `anytone-rdt-d578uv-held-back.py`.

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

There are 4094 open samples of the main build. The builds that were tried make the same file from the same steps: no sample made by two of them differs. All samples were made on two days, 2026-12-27 and 2026-12-28, on Windows Server 2025 with code page 1252.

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

## Known exceptions

For these the CPS changes, drops, hides or exports something else than what was entered. The expected value is always the one that comes back; this list says where the export can't be the judge, or where export and window differ.

### Lists that keep something

- The AM Air list isn't cleared by Open, nor by a new start of the CPS. File, New and then Open clears it. So every sample begins with a new start, New and Open, and the baseline saved again must have its own SHA-256 before a sample goes on.
- A CPS that is started has the last file open. Some files count as changed as soon as they are open, and New and Open then ask whether to save them. The answer is No, and the record says so.
- 5Tone: if the codeplug that was open before had a BOT or EOT Encode ID that was set in the 5Tone window, something of it is left after a new start, New and Open, and gets into the next file as soon as the 5Tone window is confirmed there. So the CPS is started twice before a sample, with the baseline as its last file.
- Tool, Default Channel: what is set there stays, also after a new start. Codeplugs that the CPS makes itself afterwards (File, New and Model Information) aren't the usual ones. `program-default-channel-filled` changes it and comes last in its job.

### The import changes or drops

- DTMF Encode: all 16 codes become copies of the first one. The codes are therefore typed in their window.
- Zone: the B Channel becomes the A Channel. The B Channel is therefore chosen in the window.
- Receive groups: private contacts among the members are dropped.
- Hot Key Quick Call isn't taken. It is chosen in the window.
- AM Air: the numbers of the lines aren't kept; line 33 becomes line 1.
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
- Digital Encryption has numbers only if Encryption Type is Common. Squelch Mode has 5 choices with an Optional Signal and a CTCSS/DCS Decode, otherwise 2. Busy Lock has 3 choices on analog channels. Analog Alarm Time is greyed out if the alarm is "Both"; its choices are in `sweep-alarm-time`.
- Lists whose length depends on other settings: Revert Channel has 8 choices with both priority channels, 6 with one and 4 with none. On the filled baseline ARC4 Encryption Code and Analog Emergency Channel have 3 choices and Digital Emergency Channel 4. Call Alert has 3 choices for a private contact.
- Scan List: typing the name puts Priority Channel Select back to "Off". The name is therefore typed first.
- GPS Roaming: Latitude Degree goes back to what the line had before when Longtitude Degree is chosen or the focus leaves Latitude Minute. Latitude Degree is therefore chosen last, and the focus goes to Radius from there.
- GPS Roaming, tab ddd.ddddd: it shows and changes the same place as the first tab, rounded to hundredths of a minute: 27.12345 comes back as 27.12350. More than 90 becomes 90, letters become 0. Samples call this tab `gpsdeg`.
- Seven open samples have another SHA-256 when they are opened and saved again: `edit-am-copy`, `edit-am-cut-2`, `edit-am-cut-paste`, `edit-am-delete-1`, `-2`, `-1-2` and `text-contact-Name-empty`. In the first six, line 1 or 2 of AM Air was emptied, or a line was pasted behind an empty one. `saved_again` in the table tells it for each file.
- 5Tone, encode IDs: a digit that is repeated becomes E, the repeat tone: 17883018 comes back as 178E3018. Information Function Option "Msg Group" puts the function name into the Information ID too.
- Optional Setting: a Short Key set to "Alarm" or "Monitor" greys out the Long Key of the same button, which then is "Off". The choices of long keys that the sweeps lose in this way are in `sweep-keys`.
- 5Tone: some settings take the window back to information record 1.
- Contact/Talk Groups: there has to be at least one group call.
- Digital Contact List and Contact/Talk Groups: a second "All Call" isn't taken.
- APRS: Latitude, North or South, Longitude and East or West can only be changed with Fixed Location Beacon "On". Latitude and Longitude are rounded: 29.03438 comes back as 29.03433. Digipeater Path turns small letters into capitals.
- 5Tone, Information Function Option "Remotely Kill" and "Remotely Stun" are only taken if another record has "Remotely Wake Up". Samples with them set record 16 (or 15) to it, and sample `cell-5tone-wake-up` holds that record alone.
- GPS Template Text and 5Tone Information Function Name lose spaces at their end. An empty Roaming Zone Name doesn't stay empty.
- GPS Roaming, Zone, and Contact/Talk Groups, Call Alert can come back with another choice than the one taken when other settings of the same line change. The record of the sample lists them under `other`.
- Channel: Talk Around(Simplex), TX Interrupt and Squelch Mode can be changed by settings that are made after them in the same window. The record lists them under `changed`. What was entered doesn't count for those; the window that is read again does.
- In another frequency mode the CPS says "Frequency is out of range." for channels outside its bands.
- Tool, Options: without Bluetooth the CPS takes off "Bluetooth handset" too.
- Encryption Id of AES can't repeat. Those of ARC4 can.
- Model D578UVII isn't kept; the window shows D578UV again and the file is the same.
- Tool, Options, Mode, eXtended and Default Channel Information didn't change the file by themselves. OK in a window where nothing was changed can change it: see `program-only-ok-*`, and `result` and SHA-256 of the baselines in the table. Channel Talker Alias Operation, All Checked, did.

### Edits that do nothing

The menu of a list, and its keys, don't do the same everywhere. Samples of edits that do nothing have the file of their baseline, and that is their result:

- Insert(Paste), Move Up and Move Down are only offered in Channel and Contact/Talk Groups. `edit-*-insert-2` presses the keys of Insert(Paste) without a copied line; the samples that copy a line and insert it are `edit-channel-copy-1-insert-2`, `edit-channel-copy-3-insert-1` and the same two for `contact`.
- In Encryption Code, AES Encryption Code, ARC4 Encryption Code and Auto Repeater Offset Frequencys no edit does anything.
- In Radio ID List, Digital Contact List and Analog Address Book a line can't be copied; it can be deleted and cut.

### Values that close the CPS

Not used in samples: an address book number above 2147483647 typed in the window (the import takes it), an empty AES number, GPS Roaming confirmed without any zone, letters in APRS altitude, frequencies or radius. Each gives a Visual Basic run-time error and the CPS closes.
