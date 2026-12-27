<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 The RadioFoundry Authors -->

# AnyTone AT-D578UV `.rdt`: the plan

The question: how does the CPS of the AnyTone AT-D578UV keep a codeplug in a `.rdt` file? This plan says which files are made to find out, how, and what counts as an answer. It is committed before any of its samples is made and isn't
edited afterwards. Departures are written into `anytone-rdt-d578uv-deviations.md`, with the reason, before the result that they affect is known.

## Sources and roles

The only sources are those in `anytone-rdt-d578uv-sources.md`: the three listed CPS builds, used through their windows and their own import and export, the listed documents, public standards, and the files made here.

| Role | Does | Doesn't |
|---|---|---|
| Planner | chooses the samples from the windows and the documents, writes the scripts, has the samples made | see the inside of a `.rdt` file, or say anything about how one may be built |
| Deriver | works out the format from the open samples, their tables and `anytone-rdt-d578uv-bundle-notes.md`, and writes it down | read or run `anytone-rdt-d578uv-held-back.py`, or get a held-back sample or its values before the format is written down and committed |
| Reader | writes a reader from the written format only | use the samples to change it without the Deriver's text being changed first |
| Verifier | tests the checker with damaged files, then runs the held-back check once and reports it | change the format, the reader or the pass rule |

## What the samples are made with

- Main build, for everything: installer `f460e047b293711f1491aa8970c0d6c9143b53a00e223f04eb59228f417f2154`, program `cce6a6f33d0f343be5649631df4bb27a98ed209ffe6bf381d8483473d140c151`, CPS 1.21.
- Second version, for the parts of group `build`: installer `c3c9bc6814ab72a646af907c4d56a026ed359716aba01210a3fd55c4a3108d70`, program `658e0407ad75522033e748028d10444e6280d78a354b2450de4b09cc326487dd`, CPS 1.20.
- Small control, for the parts of group `build`: installer `7602fe26c4733e86f4b12d1e34ab55f32dbbd58fd3b381b55ae1f5a38a82949e`, program `47737a24a496efdfe4924419ad81ab91317abcf30618801b7a4b631801b6146b`, also CPS 1.21.
- Machines: GitHub's `windows-2025` runners, Windows Server 2025, code page 1252 (console 437), language en-US, time zone UTC. No other code page can be had there; that is a limit of this work.
- Model D578UV, frequency mode "Commercial Europe Mode:00000" (UHF 400 to 480 MHz, VHF 136 to 174 MHz), except in group `program`, which goes through both models and all 14 modes.
- Tool, Options: all seven boxes ticked (GPS, Bluetooth, 500 Hours Record, APRS, Analog APRS RX, AM, Bluetooth handset), so that every window can be opened. Tool, Mode: "Channel Name/TX Freq/RX Freq is not unique" ticked. Extended functions: none. Group `program` changes them one at a time.
- Every sample has a record: what was entered, what the CPS said, what came back, the SHA-256 and size of the file, build, program, installer, Windows, code page, language, options, steps, commit and run.

## Baselines

- `new`: File, New, nothing else.
- `filled`: made in the same job from `new`. Every list has at least three records which refer to each other: 7 channels at places 1 to 5, 7 and 12, 6 contacts, 3 zones and so on, as listed in `BASES` in `anytone-rdt-d578uv-samples.py`.

Every sample starts from one of the two, freshly opened from its file. A baseline is made anew in every job and its SHA-256 has to be the same in all of them.

## The sample groups and what each one asks

| Group | Samples | Question |
|---|---|---|
| `single` | 1130 | What does one changed field change? Value a in `new`, value b in `filled` |
| `sweep` | 1237 | Every choice of every list box with a fixed list. Each sample sets one choice in many list boxes at once; the lists have different lengths and the values are shifted against each other, so that few of them go in step. A choice counts as held only by a sample whose record shows that it was entered; choices that no sample holds after the run are listed as departures. With `single` it is known which field is where |
| `column` | 103 | The same for every column of the lists that the CPS imports: the column alone, for digital and for analog channels |
| `records` | 298 | Number and position of records: none, one, two, many, the most, gaps between the numbers, the last place; members of zones, scan lists, groups and roaming zones, and their order |
| `edit` | 199 | Records deleted, cut, pasted elsewhere, inserted, moved, renamed; and what the references of other lists to them turn into |
| `text` | 183 | Every text field with one letter, full, one less than full, empty, with spaces and signs, with accented letters, Cyrillic, Greek and Chinese ones; and all letters of code page 1252 |
| `number` | 226 | Every typed number at its lowest and highest value, and shorter than usual |
| `cell` | 159 | Tables inside windows: Hot Key, quick call, 2Tone decode, 5Tone information, power-on text, Friend List |
| `pair` | 195 | Two settings that could affect each other: one, the other, both, both in the other order, and one after the other in two visits to the window |
| `program` | 97 | Options, mode, extended functions, models, frequency modes, default channel; saving without a change, OK without a change, saving again, new after filled |
| `build` | 3 parts | Does the build change the file? Part 1: `single`, `pair` and `program` made by the second version, `pair` and `program` by the control. Part 2: files of the main build, `pair`, `records`, `text` and `column`, opened and saved again by each of the other two. Part 3: six `random` and six `edited` held-back samples made by each of the other two |

Which bytes change by themselves is asked by `program-plain`, `program-reopened`, `program-only-ok` and by the second save of every sample. Which radio and CPS version a file is from is asked by the models and modes in `program` and by `build`.

`single` is the ground: one field changed, value a in `new` and value b in `filled`, for lists of records in line 1 and in line 3, so every experiment is made in two different places. A field that can only be set when another one has a certain value comes
with that one; the `single-needed` samples hold the other one alone, so that the difference is again one field.

A sample whose file is the same as its baseline is a result too: the setting isn't in the file, or the CPS took the value it had already.

## How a sample is made and accepted

1. The CPS is started anew, then File, New, and the baseline is opened. Saved again, it must have the SHA-256 of the baseline; if not, this is repeated up to three times and then the sample fails. The steps are done in the windows, or by the CPS's own import. The file is saved.
2. The CPS is started anew, then File, New, so that nothing of the sample is left in it. The sample is opened and saved again under another name, and the two are compared by SHA-256.
3. Everything is exported. Of every window that was filled in a picture is kept just before OK. What was imported is compared with the export. Every window that was used is opened again and every field that was set is compared, by picture, with how it looked when it was entered.
4. Every field is also compared with how it looked right after it was set, since a later entry can change an earlier one. Fields that changed in this way, and fields that couldn't be used and were passed over, are listed in the record.
5. Differences between what was entered and what came back are written into the sample's record. Where a choice changed and there is no export, the picture of the window that was opened again tells the value. **The value that counts is the one that came back**, not the one that was typed.
6. A window, message or field that the scripts don't know ends the sample. It is tried once more with a freshly started CPS; if that fails too, the sample is listed as failed.
7. A sample is accepted if two runners made it with the same SHA-256. The second runner takes the samples in the opposite order, so something that one sample leaves behind for the next shows up as a difference.
8. Group `pair` is made again on another day, on two new runners. The hashes have to be those of the committed table. Until then the samples count as made on one day only.
9. A file is never compared with one that the same test could have changed: baselines are only read, and every sample is a copy of its own.

## Held-back samples

They are made by `anytone-rdt-d578uv-held-back.py`, by the same steps, and go into archives of their own. Their public tables hold only names and hashes. The main build makes all of them, the other two builds six of each kind.

- `random-01` to `random-24`: random valid values in every field of every window, from fixed seeds, on codeplugs with random numbers of channels, contacts, zones, scan lists, groups and so on, in random places, with random references. Fields that others depend on get a random
  value half of the time and the value that the others need the other half, so that greyed out fields are used too. Every sixth one has another frequency mode, every fifth one had Channel Talker Alias Operation done.
- `edited-01` to `edited-12`: the same kind of codeplug, then eight random edits (records deleted, moved, cut, inserted), a record copied to a far place, saved, opened, and a channel renamed.

The Deriver and the Reader don't read that file, don't run it, and don't get these samples before the format is committed.

## Pass rule of the held-back check

First the checker is tested. It has to **fail** on every one of these, made from open samples:

- an expected table in which one single value is changed: once for each kind of value (choice, number, text, tick, reference, position, number of records);
- the expected table of another sample;
- a copy of a sample that is cut off, one that is empty, and one with something added at its end;
- 200 copies of the `filled` baseline and 200 of a `column-all` sample, each with one byte at a random place changed to a random other value. For each copy the reader has to report an error or at least one other value, or the place has to be named in the written format as one whose
  meaning is unknown or that carries no value. The share of such places is part of the result.

It has to **pass** on all open samples. Only then is the held-back check run, once, on all held-back samples:

- The reader reads the file alone, without its record. For every field in the coverage table, every list and every record it gives a value. "Unknown" is allowed only for fields that the written format named as unknown before the check; they are listed and count as not solved.
- Every value is compared with the value that came back from the CPS (export, or window read again), as exact text or exact number. No tolerance, no trimming and no letter case ignored, except where a known exception below says how the export differs.
- Compared are also the number of records, their places, and that there are **no more** records or members than expected.
- The check passes if every one of the held-back samples was read and there isn't a single wrong value. One wrong value means that it didn't pass. Then the report says which fields and samples, the format may be corrected from the open samples, and a new check needs new held-back samples with new seeds.
- The report gives numbers for each field: how many different values were compared. A field with fewer than two different values in the held-back samples counts as not checked.

## What may be claimed

If it passes: "Files saved by the listed CPS builds, for the model D578UV, with the listed options, are read rightly for the fields in the coverage table, for the values and numbers of records that were tried."

Not claimed, whatever comes out: anything about a radio, since nothing here was tested on one; that a file written by another program is accepted by the CPS or a radio; other models, other CPS versions, other code pages; fields listed as not covered; that a place whose meaning is
unknown doesn't matter.

## Known exceptions

What the pilot runs showed. For these the CPS changes, drops, hides or exports something else than what was entered. The expected value is always the one that comes back; this list says where the export can't be the judge, or where export and window differ.

### Lists that keep something

- The AM Air list isn't cleared by Open, nor by a new start of the CPS. File, New and then Open clears it. So every sample begins with a new start, New and Open, and the baseline saved again must have its own SHA-256 before a sample goes on.
- A CPS that is started has the last file open. Some files count as changed as soon as they are open, and New and Open then ask whether to save them. The answer is No, and the record says so.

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
- Names: letters of code page 1252 are kept, all others become "?".

### The export hides or says something else

- AES Encryption Code and ARC4 Encryption Code are exported empty, Encryption Code has no export, and the windows of all three open with an empty key box. So a key can't be read again. **For Encryption Key of AES and of Encryption Code and Encryption ID of ARC4 the text counts that was typed**, and these are the only three fields where that is so. A picture of the window just before OK is kept for each. ARC4: a short key is filled up with zeros.
- AM Air: names are exported with a byte that isn't text. The window is the judge.
- APRS, Analog APRS PTT Mode: 0 is exported as "Off".
- Optional Setting, Alarm Setting, Talk Alias Settings, Encryption Code, and the settings of 5Tone, 2Tone and DTMF have no export. The window that is read again is the judge.

### The windows change, refuse or grey out

- 5Tone, tones: times are rounded to tens. DTMF and 5Tone, PTT ID Pause Time: only as long as Auto Reset Time. DTMF, PTT ID Pause Time: 76 and more come back as "Off" when the file is opened again. 5Tone, BOT and EOT standard and time: only kept with an encode ID. 2Tone decode: a name is only kept with a tone.
- 5Tone, Information Function Name can only be typed if Information Function Option isn't "Squelch Off".
- 5Tone, Information ID NO. chooses which of 16 records the fields under it show. It isn't a setting itself.
- Digital Encryption has numbers only if Encryption Type is Common. Squelch Mode has 5 choices with an Optional Signal, otherwise 2. Busy Lock has 3 choices on analog channels. Analog Alarm Time is greyed out if the alarm is "Both".
- Scan List: typing the name puts Priority Channel Select back to "Off". The name is therefore typed first.
- GPS Roaming: Latitude Degree goes back to what the line had before when Longtitude Degree is chosen or the focus leaves Latitude Minute. Latitude Degree is therefore chosen last, and the focus goes to Radius from there.
- GPS Roaming, tab ddd.ddddd: it shows and changes the same place as the first tab, rounded to hundredths of a minute: 27.12345 comes back as 27.12350. More than 90 becomes 90, letters become 0. Samples call this tab `gpsdeg`.
- AM Air: a codeplug in which line 1 or 2 of AM Air was deleted or cut out has another SHA-256, and sometimes another size, when it is opened and saved again (`edit-am-delete-1`, `-2`, `-1-2`, `edit-am-cut-2`; not `edit-am-delete-3`, the last line). The table of the samples tells for each file whether saving it again changed it.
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
- Tool, Options, Mode, eXtended and Default Channel Information didn't change the file in the pilot. Channel Talker Alias Operation, All Checked, did.

### Edits that did nothing in the pilots

The file was that of the baseline after: Ctrl+I on AES Encryption Code and Zone, Del on ARC4 Encryption Code and Encryption Code, copy and paste on Encryption Code and Digital Contact List, cut and paste on Auto Repeater Offset Frequencys, Ctrl+U on line 3 of FM, Radio ID List and Roaming Channel, Ctrl+D on line 1 of Prefabricated SMS. The tables of the samples tell it for every edit.

### Values that close the CPS

Not used in samples: an address book number above 2147483647 typed in the window (the import takes it), an empty AES number, GPS Roaming confirmed without any zone, letters in APRS altitude, frequencies or radius. Each gives a Visual Basic run-time error and the CPS closes.

## Not covered

- Common Setting, Local Information: it opens the communication port. Set COM, Read From Radio, Write To Radio, Firmware Upgrade, APRS Information Manager: they work with a radio.
- Boot Image, Standby BK Picture1 and 2: tools for pictures in the radio. Opened once to look, nothing pressed.
- Device Information, and fields that are only shown.
- Code pages other than 1252, other languages of Windows, other CPS versions, other radios.
- Digital Contact List above 20001 records.

## Coverage

Every field of `anytone-rdt-d578uv-survey.md` with the samples that hold it. A name such as `sweep-common-01..33` means all of them. Held-back samples are only named.

| Field | Open samples | Held-back samples |
|---|---|---|
| Work Mode: Display mode | single-Work_Mode-Display_mode-a, single-Work_Mode-Display_mode-b, single-Work_Mode-MEM_Zone_A-a, single-Work_Mode-MEM_Zone_A-b, single-Work_Mode-MEM_Zone_B-a, single-Work_Mode-MEM_Zone_B-b and 11 more | random-01..24, edited-02, edited-10 |
| Work Mode: VF/MR(A) | single-Work_Mode-VF_MR_A-a, single-Work_Mode-VF_MR_A-b, sweep-needed-1-001..008 | random-01..24, edited-02, edited-10 |
| Work Mode: MEM Zone(A) | single-Work_Mode-MEM_Zone_A-a, single-Work_Mode-MEM_Zone_A-b, sweep-needed-1-001..008 | random-01..24, edited-02, edited-10 |
| Work Mode: VF/MR(B) | single-Work_Mode-VF_MR_B-a, single-Work_Mode-VF_MR_B-b, sweep-needed-1-001..008 | random-01..24, edited-02, edited-10 |
| Work Mode: MEM Zone(B) | single-Work_Mode-MEM_Zone_B-a, single-Work_Mode-MEM_Zone_B-b, sweep-needed-1-001..008 | random-01..24, edited-02, edited-10 |
| Work Mode: Main Channel Set | single-Work_Mode-Main_Channel_Set-a, single-Work_Mode-Main_Channel_Set-b, pair-22-a, pair-22-a-then-b, pair-22-ab, pair-22-ba and 1 more | random-01..24, edited-02, edited-10 |
| Work Mode: Sub-Channel Mode | single-Work_Mode-Sub_Channel_Mode-a, single-Work_Mode-Sub_Channel_Mode-b, pair-22-a-then-b, pair-22-ab, pair-22-b, pair-22-ba and 1 more | random-01..24, edited-02, edited-10 |
| Work Mode: Choose Working Mode | single-Work_Mode-Choose_Working_Mode-a, single-Work_Mode-Choose_Working_Mode-b, pair-23-a-then-b, pair-23-ab, pair-23-b, pair-23-ba and 1 more | random-01..24, edited-02, edited-10 |
| BT: BT On/Off | single-BT-BT_On_Off-a, single-BT-BT_On_Off-b, sweep-tabs-001..060 | random-01..24, edited-02, edited-10 |
| BT: BT + int mic | single-BT-BT_int_mic-a, single-BT-BT_int_mic-b, sweep-tabs-001..060 | random-01..24, edited-02, edited-10 |
| BT: BT + int spk | single-BT-BT_int_spk-a, single-BT-BT_int_spk-b, sweep-tabs-001..060 | random-01..24, edited-02, edited-10 |
| BT: BT MIC Gain | single-BT-BT_MIC_Gain-a, single-BT-BT_MIC_Gain-b, sweep-tabs-001..060 | random-01..24, edited-02, edited-10 |
| BT: BT Spk Gain | single-BT-BT_Spk_Gain-a, single-BT-BT_Spk_Gain-b, sweep-tabs-001..060 | random-01..24, edited-02, edited-10 |
| BT: BT Hold Time | single-BT-BT_Hold_Time-a, single-BT-BT_Hold_Time-b, sweep-tabs-001..060 | random-01..24, edited-02, edited-10 |
| BT: BT RX Delay | single-BT-BT_RX_Delay-a, single-BT-BT_RX_Delay-b, sweep-tabs-001..060 | random-01..24, edited-02, edited-10 |
| BT: BT Ptt Hold | single-BT-BT_Ptt_Hold-a, single-BT-BT_Ptt_Hold-b, sweep-tabs-001..060 | random-01..24, edited-02, edited-10 |
| BT: Ptt Sleep Time | single-BT-Ptt_Sleep_Time-a, single-BT-Ptt_Sleep_Time-b, sweep-tabs-001..060 | random-01..24, edited-02, edited-10 |
| BT: VoxLevel | single-BT-VoxLevel-a, single-BT-VoxLevel-b, sweep-tabs-001..060 | random-01..24, edited-02, edited-10 |
| BT: VoxDelay | single-BT-VoxDelay-a, single-BT-VoxDelay-b, sweep-tabs-001..060 | random-01..24, edited-02, edited-10 |
| BT: Bt Vol A | single-BT-Bt_Vol_A-a, single-BT-Bt_Vol_A-b, sweep-tabs-001..060 | random-01..24, edited-02, edited-10 |
| BT: Bt Vol B | single-BT-Bt_Vol_B-a, single-BT-Bt_Vol_B-b, sweep-tabs-001..060 | random-01..24, edited-02, edited-10 |
| BT: Handset Short Key P1 | single-BT-Handset_Short_Key_P1-a, single-BT-Handset_Short_Key_P1-b, sweep-keys-01..05, sweep-tabs-001..060 | random-01..24, edited-02, edited-10 |
| BT: Handset Short Key P2 | single-BT-Handset_Short_Key_P2-a, single-BT-Handset_Short_Key_P2-b, sweep-keys-01..05, sweep-tabs-001..060 | random-01..24, edited-02, edited-10 |
| BT: Handset Short Key P3 | single-BT-Handset_Short_Key_P3-a, single-BT-Handset_Short_Key_P3-b, sweep-keys-01..05, sweep-tabs-001..060 | random-01..24, edited-02, edited-10 |
| BT: Handset Long Key1 P1 | single-BT-Handset_Long_Key1_P1-a, single-BT-Handset_Long_Key1_P1-b, sweep-keys-01..03, sweep-tabs-001..060 | random-01..24, edited-02, edited-10 |
| BT: Handset Long Key1 P2 | single-BT-Handset_Long_Key1_P2-a, single-BT-Handset_Long_Key1_P2-b, sweep-keys-01..03, sweep-tabs-001..060 | random-01..24, edited-02, edited-10 |
| BT: Handset Long Key1 P3 | single-BT-Handset_Long_Key1_P3-a, single-BT-Handset_Long_Key1_P3-b, sweep-keys-01..03, sweep-tabs-001..060 | random-01..24, edited-02, edited-10 |
| BT: Handset Long Key2 P1 | single-BT-Handset_Long_Key2_P1-a, single-BT-Handset_Long_Key2_P1-b, sweep-keys-01..03, sweep-tabs-001..060 | random-01..24, edited-02, edited-10 |
| BT: Handset Long Key2 P2 | single-BT-Handset_Long_Key2_P2-a, single-BT-Handset_Long_Key2_P2-b, sweep-keys-01..03, sweep-tabs-001..060 | random-01..24, edited-02, edited-10 |
| BT: Handset Long Key2 P3 | single-BT-Handset_Long_Key2_P3-a, single-BT-Handset_Long_Key2_P3-b, sweep-keys-01..03, sweep-tabs-001..060 | random-01..24, edited-02, edited-10 |
| BT: Handset Mic Gain | single-BT-Handset_Mic_Gain-a, single-BT-Handset_Mic_Gain-b, sweep-tabs-001..060 | random-01..24, edited-02, edited-10 |
| BT: Backlight Duration | single-BT-Backlight_Duration-a, single-BT-Backlight_Duration-b, sweep-tabs-001..060 | random-01..24, edited-02, edited-10 |
| BT: UpDn Kind | single-BT-UpDn_Kind-a, single-BT-UpDn_Kind-b, sweep-tabs-001..060 | random-01..24, edited-02, edited-10 |
| BT: Rx Noise Reduction Level | single-BT-Rx_Noise_Reduction_Level-a, single-BT-Rx_Noise_Reduction_Level-b, sweep-tabs-001..060 | random-01..24, edited-02, edited-10 |
| BT: Tx Noise Reduction Level | single-BT-Tx_Noise_Reduction_Level-a, single-BT-Tx_Noise_Reduction_Level-b, sweep-tabs-001..060 | random-01..24, edited-02, edited-10 |
| BT: Bt Synchronization ShutDown Host | single-BT-Bt_Synchronization_ShutDown_Host-a, single-BT-Bt_Synchronization_ShutDown_Host-b, sweep-tabs-001..060 | random-01..24, edited-02, edited-10 |
| STE: STE Type Of CTCSS | single-STE-STE_Type_Of_CTCSS-a, single-STE-STE_Type_Of_CTCSS-b, sweep-tabs-001..060 | random-01..24 |
| STE: STE When No Signal | single-STE-STE_When_No_Signal-a, single-STE-STE_When_No_Signal-b, sweep-tabs-001..060 | random-01..24 |
| STE: Ste Time | single-STE-Ste_Time-a, single-STE-Ste_Time-b, sweep-long-001..256 | random-01..24 |
| AM/FM: AM/FM Function | single-AM_FM-AM_FM_Function-a, single-AM_FM-AM_FM_Function-b, single-AM_FM-AM_VFO_MEM-a, single-AM_FM-AM_VFO_MEM-b, single-AM_FM-AM_Work_Channel-a, single-AM_FM-AM_Work_Channel-b and 14 more | random-01..24, edited-07 |
| AM/FM: FM VFO/MEM | single-AM_FM-FM_VFO_MEM-a, single-AM_FM-FM_VFO_MEM-b, sweep-needed-1-001..008 | random-01..24, edited-07 |
| AM/FM: FM Work Channel | single-AM_FM-FM_Work_Channel-a, single-AM_FM-FM_Work_Channel-b, sweep-needed-1-001..008 | random-01..24, edited-07 |
| AM/FM: FM Monitor | single-AM_FM-FM_Monitor-a, single-AM_FM-FM_Monitor-b, sweep-needed-1-001..008 | random-01..24, edited-07 |
| AM/FM: AM VFO/MEM | single-AM_FM-AM_VFO_MEM-a, single-AM_FM-AM_VFO_MEM-b, sweep-needed-2-001..015 | random-01..24, edited-07 |
| AM/FM: AM Work Channel | single-AM_FM-AM_Work_Channel-a, single-AM_FM-AM_Work_Channel-b, sweep-needed-2-001..015 | random-01..24, edited-07 |
| AM/FM: AmOffset | single-AM_FM-AmOffset-a, single-AM_FM-AmOffset-b, sweep-needed-2-001..015 | random-01..24, edited-07 |
| AM/FM: Am SqLevel | single-AM_FM-Am_SqLevel-a, single-AM_FM-Am_SqLevel-b, sweep-needed-2-001..015 | random-01..24, edited-07 |
| Power Save: Auto Shutdown | single-Power_Save-Auto_Shutdown-a, single-Power_Save-Auto_Shutdown-b, single-Power_Save-Auto_Shutdown_Type-a, single-Power_Save-Auto_Shutdown_Type-b, needed-Power_Save-04..05, sweep-needed-1-001..008 and 1 more | random-01..24 |
| Power Save: Auto Shutdown Type | single-Power_Save-Auto_Shutdown_Type-a, single-Power_Save-Auto_Shutdown_Type-b, sweep-needed-1-001..008 | random-01..24 |
| Key Function: Key Lock | single-Key_Function-Key_Lock-a, single-Key_Function-Key_Lock-b, sweep-tabs-001..060 | random-01..24, edited-01, edited-03, edited-11..12 |
| Key Function: Short Key P1 | single-Key_Function-Short_Key_P1-a, single-Key_Function-Short_Key_P1-b, sweep-keys-01..05, sweep-tabs-001..060 | random-01..24, edited-01, edited-03, edited-11..12 |
| Key Function: Short Key P2 | single-Key_Function-Short_Key_P2-a, single-Key_Function-Short_Key_P2-b, sweep-keys-01..05, sweep-tabs-001..060 | random-01..24, edited-01, edited-03, edited-11..12 |
| Key Function: Short Key P3 | single-Key_Function-Short_Key_P3-a, single-Key_Function-Short_Key_P3-b, sweep-keys-01..05, sweep-tabs-001..060 | random-01..24, edited-01, edited-03, edited-11..12 |
| Key Function: Short Key P4 | single-Key_Function-Short_Key_P4-a, single-Key_Function-Short_Key_P4-b, sweep-keys-01..05, sweep-tabs-001..060 | random-01..24, edited-01, edited-03, edited-11..12 |
| Key Function: Short Key P5 | single-Key_Function-Short_Key_P5-a, single-Key_Function-Short_Key_P5-b, sweep-keys-01..05, sweep-tabs-001..060 | random-01..24, edited-01, edited-03, edited-11..12 |
| Key Function: Short Key P6 | single-Key_Function-Short_Key_P6-a, single-Key_Function-Short_Key_P6-b, sweep-keys-01..05, sweep-tabs-001..060 | random-01..24, edited-01, edited-03, edited-11..12 |
| Key Function: Short Key PA | single-Key_Function-Short_Key_PA-a, single-Key_Function-Short_Key_PA-b, sweep-keys-01..05, sweep-tabs-001..060 | random-01..24, edited-01, edited-03, edited-11..12 |
| Key Function: Short Key PB | single-Key_Function-Short_Key_PB-a, single-Key_Function-Short_Key_PB-b, sweep-keys-01..05, sweep-tabs-001..060 | random-01..24, edited-01, edited-03, edited-11..12 |
| Key Function: Short Key PC | single-Key_Function-Short_Key_PC-a, single-Key_Function-Short_Key_PC-b, sweep-keys-01..05, sweep-tabs-001..060 | random-01..24, edited-01, edited-03, edited-11..12 |
| Key Function: Short Key PD | single-Key_Function-Short_Key_PD-a, single-Key_Function-Short_Key_PD-b, sweep-keys-01..05, sweep-tabs-001..060 | random-01..24, edited-01, edited-03, edited-11..12 |
| Key Function: Short Key Push(CH selector) | single-Key_Function-Short_Key_Push_CH_selector-a, single-Key_Function-Short_Key_Push_CH_selector-b, sweep-keys-01..05, sweep-tabs-001..060 | random-01..24, edited-01, edited-03, edited-11..12 |
| Key Function: Knob Lock | single-Key_Function-Knob_Lock-a, single-Key_Function-Knob_Lock-b, pair-30-a, pair-30-a-then-b, pair-30-ab, pair-30-ba and 1 more | random-01..24, edited-01, edited-03, edited-11..12 |
| Key Function: Keyboard Lock | single-Key_Function-Keyboard_Lock-a, single-Key_Function-Keyboard_Lock-b, sweep-tabs-001..060 | random-01..24, edited-01, edited-03, edited-11..12 |
| Key Function: Side Key Lock | single-Key_Function-Side_Key_Lock-a, single-Key_Function-Side_Key_Lock-b, sweep-tabs-001..060 | random-01..24, edited-01, edited-03, edited-11..12 |
| Key Function: Forced Lock Key | single-Key_Function-Forced_Lock_Key-a, single-Key_Function-Forced_Lock_Key-b, pair-30-a-then-b, pair-30-ab, pair-30-b, pair-30-ba and 1 more | random-01..24, edited-01, edited-03, edited-11..12 |
| Key Function: Long Key Time[s] | single-Key_Function-Long_Key_Time_s-a, single-Key_Function-Long_Key_Time_s-b, sweep-tabs-001..060 | random-01..24, edited-01, edited-03, edited-11..12 |
| Key Function: Long Key P1 | single-Key_Function-Long_Key_P1-a, single-Key_Function-Long_Key_P1-b, sweep-keys-01..03, sweep-tabs-001..060 | random-01..24, edited-01, edited-03, edited-11..12 |
| Key Function: Long Key P2 | single-Key_Function-Long_Key_P2-a, single-Key_Function-Long_Key_P2-b, sweep-keys-01..03, sweep-tabs-001..060 | random-01..24, edited-01, edited-03, edited-11..12 |
| Key Function: Long Key P3 | single-Key_Function-Long_Key_P3-a, single-Key_Function-Long_Key_P3-b, sweep-keys-01..03, sweep-tabs-001..060 | random-01..24, edited-01, edited-03, edited-11..12 |
| Key Function: Long Key P4 | single-Key_Function-Long_Key_P4-a, single-Key_Function-Long_Key_P4-b, sweep-keys-01..03, sweep-tabs-001..060 | random-01..24, edited-01, edited-03, edited-11..12 |
| Key Function: Long Key P5 | single-Key_Function-Long_Key_P5-a, single-Key_Function-Long_Key_P5-b, sweep-keys-01..03, sweep-tabs-001..060 | random-01..24, edited-01, edited-03, edited-11..12 |
| Key Function: Long Key P6 | single-Key_Function-Long_Key_P6-a, single-Key_Function-Long_Key_P6-b, sweep-keys-01..03, sweep-tabs-001..060 | random-01..24, edited-01, edited-03, edited-11..12 |
| Key Function: Long Key PA | single-Key_Function-Long_Key_PA-a, single-Key_Function-Long_Key_PA-b, sweep-keys-01..05, sweep-tabs-001..060 | random-01..24, edited-01, edited-03, edited-11..12 |
| Key Function: Long Key PB | single-Key_Function-Long_Key_PB-a, single-Key_Function-Long_Key_PB-b, sweep-keys-01..05, sweep-tabs-001..060 | random-01..24, edited-01, edited-03, edited-11..12 |
| Key Function: Long Key PC | single-Key_Function-Long_Key_PC-a, single-Key_Function-Long_Key_PC-b, sweep-keys-01..05, sweep-tabs-001..060 | random-01..24, edited-01, edited-03, edited-11..12 |
| Key Function: Long Key PD | single-Key_Function-Long_Key_PD-a, single-Key_Function-Long_Key_PD-b, sweep-keys-01..05, sweep-tabs-001..060 | random-01..24, edited-01, edited-03, edited-11..12 |
| Key Function: Long Key Push(CH selector) | single-Key_Function-Long_Key_Push_CH_selector-a, single-Key_Function-Long_Key_Push_CH_selector-b, sweep-keys-01..02, sweep-tabs-001..060 | random-01..24, edited-01, edited-03, edited-11..12 |
| Other: Address Book Is Sent With Its Own Code | single-Other-Address_Book_Is_Sent_With_Its_Own_Code-a, single-Other-Address_Book_Is_Sent_With_Its_Own_Code-b, sweep-tabs-001..060 | random-01..24, edited-07 |
| Other: TOT | single-Other-TOT-a, single-Other-TOT-b, sweep-tabs-001..060 | random-01..24, edited-07 |
| Other: TOT rekey time[s] | single-Other-TOT_rekey_time_s-a, single-Other-TOT_rekey_time_s-b, sweep-long-001..256 | random-01..24, edited-07 |
| Other: TOT Predict | single-Other-TOT_Predict-a, single-Other-TOT_Predict-b, sweep-tabs-001..060 | random-01..24, edited-07 |
| Other: Language | single-Other-Language-a, single-Other-Language-b | random-01..24, edited-07 |
| Other: Frequency Step | single-Other-Frequency_Step-a, single-Other-Frequency_Step-b, sweep-tabs-001..060 | random-01..24, edited-07 |
| Other: SQL Level(A) | single-Other-SQL_Level_A-a, single-Other-SQL_Level_A-b, sweep-tabs-001..060 | random-01..24, edited-07 |
| Other: SQL Level(B) | single-Other-SQL_Level_B-a, single-Other-SQL_Level_B-b, sweep-tabs-001..060 | random-01..24, edited-07 |
| Other: TBST | single-Other-TBST-a, single-Other-TBST-b, sweep-tabs-001..060 | random-01..24, edited-07 |
| Other: Analog Call Hold Time[s] | single-Other-Analog_Call_Hold_Time_s-a, single-Other-Analog_Call_Hold_Time_s-b, sweep-tabs-001..060 | random-01..24, edited-07 |
| Other: Priority Zone A | single-Other-Priority_Zone_A-a, single-Other-Priority_Zone_A-b, sweep-tabs-001..060 | random-01..24, edited-07 |
| Other: Priority Zone B | single-Other-Priority_Zone_B-a, single-Other-Priority_Zone_B-b, sweep-tabs-001..060 | random-01..24, edited-07 |
| Other: Weather Alarm | single-Other-Weather_Alarm-a, single-Other-Weather_Alarm-b, sweep-tabs-001..060 | random-01..24, edited-07 |
| Other: Microphone Speaker Path | single-Other-Microphone_Speaker_Path-a, single-Other-Microphone_Speaker_Path-b, sweep-tabs-001..060 | random-01..24, edited-07 |
| Other: Fan Open | single-Other-Fan_Open-a, single-Other-Fan_Open-b, sweep-tabs-001..060 | random-01..24, edited-07 |
| Other: Speaker Mode | single-Other-Speaker_Mode-a, single-Other-Speaker_Mode-b, sweep-tabs-001..060 | random-01..24, edited-07 |
| Other: Encryption Type | single-Other-Encryption_Type-a, single-Other-Encryption_Type-b, single-channel-Digital_Encryption-a, single-channel-Digital_Encryption-b, sweep-common-01..33, sweep-tabs-001..060 | random-01..24, edited-07 |
| Other: Weather Channel | single-Other-Weather_Channel-a, single-Other-Weather_Channel-b, sweep-tabs-001..060 | random-01..24, edited-07 |
| Other: HandOpMode | single-Other-HandOpMode-a, single-Other-HandOpMode-b, sweep-tabs-001..060 | random-01..24, edited-07 |
| Digital Func: Group Call Hold Time | single-Digital_Func-Group_Call_Hold_Time-a, single-Digital_Func-Group_Call_Hold_Time-b, sweep-tabs-001..060 | random-01..24, edited-06 |
| Digital Func: Private Call Hold Time | single-Digital_Func-Private_Call_Hold_Time-a, single-Digital_Func-Private_Call_Hold_Time-b, sweep-tabs-001..060 | random-01..24, edited-06 |
| Digital Func: Manual Dial -Group TG Hold Time | single-Digital_Func-Manual_Dial_Group_TG_Hold_Time-a, single-Digital_Func-Manual_Dial_Group_TG_Hold_Time-b, sweep-tabs-001..060 | random-01..24, edited-06 |
| Digital Func: Manual Dial -Private TG Hold Time | single-Digital_Func-Manual_Dial_Private_TG_Hold_Time-a, single-Digital_Func-Manual_Dial_Private_TG_Hold_Time-b, sweep-tabs-001..060 | random-01..24, edited-06 |
| Digital Func: Voice header repetitions | single-Digital_Func-Voice_header_repetitions-a, single-Digital_Func-Voice_header_repetitions-b, sweep-tabs-001..060 | random-01..24, edited-06 |
| Digital Func: TX preamble duration | single-Digital_Func-TX_preamble_duration-a, single-Digital_Func-TX_preamble_duration-b, sweep-tabs-001..060 | random-01..24, edited-06 |
| Digital Func: Filter Own ID In MissCall | single-Digital_Func-Filter_Own_ID_In_MissCall-a, single-Digital_Func-Filter_Own_ID_In_MissCall-b, sweep-tabs-001..060 | random-01..24, edited-06 |
| Digital Func: Digital Remote Stun&Kill | single-Digital_Func-Digital_Remote_Stun_Kill-a, single-Digital_Func-Digital_Remote_Stun_Kill-b, sweep-tabs-001..060 | random-01..24, edited-06 |
| Digital Func: Digital Monitor | single-Digital_Func-Digital_Monitor-a, single-Digital_Func-Digital_Monitor-b, pair-29-a, pair-29-a-then-b, pair-29-ab, pair-29-ba and 1 more | random-01..24, edited-06 |
| Digital Func: Digital Monitor CC | single-Digital_Func-Digital_Monitor_CC-a, single-Digital_Func-Digital_Monitor_CC-b, pair-29-a-then-b, pair-29-ab, pair-29-b, pair-29-ba and 1 more | random-01..24, edited-06 |
| Digital Func: Digital Monitor ID | single-Digital_Func-Digital_Monitor_ID-a, single-Digital_Func-Digital_Monitor_ID-b, sweep-tabs-001..060 | random-01..24, edited-06 |
| Digital Func: Monitor Slot Hold | single-Digital_Func-Monitor_Slot_Hold-a, single-Digital_Func-Monitor_Slot_Hold-b, sweep-tabs-001..060 | random-01..24, edited-06 |
| Digital Func: Remote Monitor | single-Digital_Func-Remote_Monitor-a, single-Digital_Func-Remote_Monitor-b, sweep-tabs-001..060 | random-01..24, edited-06 |
| Digital Func: SMS Format | single-Digital_Func-SMS_Format-a, single-Digital_Func-SMS_Format-b, sweep-tabs-001..060 | random-01..24, edited-06 |
| Power-on: Power-on Interface | single-Power_on-Power_on_Interface-a, single-Power_on-Power_on_Interface-b, cell-power-on-text-1..5, sweep-tabs-001..060 | random-01..24, edited-05, edited-09, edited-11 |
| Power-on: Power-on Password | single-Power_on-Power_on_Password-a, single-Power_on-Power_on_Password-b, pair-24-a, pair-24-a-then-b, pair-24-ab, pair-24-ba and 1 more | random-01..24, edited-05, edited-09, edited-11 |
| Power-on: Power-on Password Char | single-Power_on-Power_on_Password_Char-a, single-Power_on-Power_on_Password_Char-b, number-Power_on-Power_on_Password_Char-short, pair-24-a-then-b, pair-24-ab, pair-24-b and 1 more | random-01..24, edited-05, edited-09, edited-11 |
| Power-on: Default Startup Channel | single-Power_on-Default_Startup_Channel-a, single-Power_on-Default_Startup_Channel-b, single-Power_on-Startup_Channel_A-a, single-Power_on-Startup_Channel_A-b, single-Power_on-Startup_Channel_B-a, single-Power_on-Startup_Channel_B-b and 7 more | random-01..24, edited-05, edited-09, edited-11 |
| Power-on: Startup Zone A | single-Power_on-Startup_Zone_A-a, single-Power_on-Startup_Zone_A-b, sweep-needed-1-001..008 | random-01..24, edited-05, edited-09, edited-11 |
| Power-on: Startup Channel A | single-Power_on-Startup_Channel_A-a, single-Power_on-Startup_Channel_A-b, sweep-needed-1-001..008 | random-01..24, edited-05, edited-09, edited-11 |
| Power-on: Startup Zone B | single-Power_on-Startup_Zone_B-a, single-Power_on-Startup_Zone_B-b, sweep-needed-1-001..008 | random-01..24, edited-05, edited-09, edited-11 |
| Power-on: Startup Channel B | single-Power_on-Startup_Channel_B-a, single-Power_on-Startup_Channel_B-b, sweep-needed-1-001..008 | random-01..24, edited-05, edited-09, edited-11 |
| Alert Tone: SMS Alert | single-Alert_Tone-SMS_Alert-a, single-Alert_Tone-SMS_Alert-b, sweep-tabs-001..060 | random-01..24, edited-05 |
| Alert Tone: Call Alert | single-Alert_Tone-Call_Alert-a, single-Alert_Tone-Call_Alert-b, sweep-tabs-001..060 | random-01..24, edited-05 |
| Alert Tone: Digi Call ResetTone | single-Alert_Tone-Digi_Call_ResetTone-a, single-Alert_Tone-Digi_Call_ResetTone-b, sweep-tabs-001..060 | random-01..24, edited-05 |
| Alert Tone: Talk Permit | single-Alert_Tone-Talk_Permit-a, single-Alert_Tone-Talk_Permit-b, sweep-tabs-001..060 | random-01..24, edited-05 |
| Alert Tone: Key Tone | single-Alert_Tone-Key_Tone-a, single-Alert_Tone-Key_Tone-b, sweep-tabs-001..060 | random-01..24, edited-05 |
| Alert Tone: Digi Idle Channel Tone | single-Alert_Tone-Digi_Idle_Channel_Tone-a, single-Alert_Tone-Digi_Idle_Channel_Tone-b, sweep-tabs-001..060 | random-01..24, edited-05 |
| Alert Tone: Startup Sound | single-Alert_Tone-Startup_Sound-a, single-Alert_Tone-Startup_Sound-b, sweep-tabs-001..060 | random-01..24, edited-05 |
| Alert Tone: Ana Idle Channel Tone | single-Alert_Tone-Ana_Idle_Channel_Tone-a, single-Alert_Tone-Ana_Idle_Channel_Tone-b, sweep-tabs-001..060 | random-01..24, edited-05 |
| Alert Tone: plug-in recording tone | single-Alert_Tone-plug_in_recording_tone-a, single-Alert_Tone-plug_in_recording_tone-b, sweep-tabs-001..060 | random-01..24, edited-05 |
| Alert Tone: Idle Channel Tone, First Tone Frequency[Hz] | single-Alert_Tone-Idle_Channel_Tone_First_Tone_Frequency_Hz-a, single-Alert_Tone-Idle_Channel_Tone_First_Tone_Frequency_Hz-b, number-Alert_Tone-Idle_Channel_Tone_First_Tone_Frequency_Hz-high, number-Alert_Tone-Idle_Channel_Tone_First_Tone_Frequency_Hz-low | random-01..24, edited-05 |
| Alert Tone: Idle Channel Tone, Second Tone Frequency[Hz] | single-Alert_Tone-Idle_Channel_Tone_Second_Tone_Frequency_Hz-a, single-Alert_Tone-Idle_Channel_Tone_Second_Tone_Frequency_Hz-b, number-Alert_Tone-Idle_Channel_Tone_Second_Tone_Frequency_Hz-high, number-Alert_Tone-Idle_Channel_Tone_Second_Tone_Frequency_Hz-low | random-01..24, edited-05 |
| Alert Tone: Idle Channel Tone, Third Tone Frequency[Hz] | single-Alert_Tone-Idle_Channel_Tone_Third_Tone_Frequency_Hz-a, single-Alert_Tone-Idle_Channel_Tone_Third_Tone_Frequency_Hz-b, number-Alert_Tone-Idle_Channel_Tone_Third_Tone_Frequency_Hz-high, number-Alert_Tone-Idle_Channel_Tone_Third_Tone_Frequency_Hz-low | random-01..24, edited-05 |
| Alert Tone: Idle Channel Tone, Fourth Tone Frequency[Hz] | single-Alert_Tone-Idle_Channel_Tone_Fourth_Tone_Frequency_Hz-a, single-Alert_Tone-Idle_Channel_Tone_Fourth_Tone_Frequency_Hz-b, number-Alert_Tone-Idle_Channel_Tone_Fourth_Tone_Frequency_Hz-high, number-Alert_Tone-Idle_Channel_Tone_Fourth_Tone_Frequency_Hz-low | random-01..24, edited-05 |
| Alert Tone: Idle Channel Tone, Fifth Tone Frequency[Hz] | single-Alert_Tone-Idle_Channel_Tone_Fifth_Tone_Frequency_Hz-a, single-Alert_Tone-Idle_Channel_Tone_Fifth_Tone_Frequency_Hz-b, number-Alert_Tone-Idle_Channel_Tone_Fifth_Tone_Frequency_Hz-high, number-Alert_Tone-Idle_Channel_Tone_Fifth_Tone_Frequency_Hz-low | random-01..24, edited-05 |
| Alert Tone: Call Reset Tone, First Tone Frequency[Hz] | single-Alert_Tone-Call_Reset_Tone_First_Tone_Frequency_Hz-a, single-Alert_Tone-Call_Reset_Tone_First_Tone_Frequency_Hz-b, number-Alert_Tone-Call_Reset_Tone_First_Tone_Frequency_Hz-high, number-Alert_Tone-Call_Reset_Tone_First_Tone_Frequency_Hz-low | random-01..24, edited-05 |
| Alert Tone: Call Reset Tone, Second Tone Frequency[Hz] | single-Alert_Tone-Call_Reset_Tone_Second_Tone_Frequency_Hz-a, single-Alert_Tone-Call_Reset_Tone_Second_Tone_Frequency_Hz-b, number-Alert_Tone-Call_Reset_Tone_Second_Tone_Frequency_Hz-high, number-Alert_Tone-Call_Reset_Tone_Second_Tone_Frequency_Hz-low | random-01..24, edited-05 |
| Alert Tone: Call Reset Tone, Third Tone Frequency[Hz] | single-Alert_Tone-Call_Reset_Tone_Third_Tone_Frequency_Hz-a, single-Alert_Tone-Call_Reset_Tone_Third_Tone_Frequency_Hz-b, number-Alert_Tone-Call_Reset_Tone_Third_Tone_Frequency_Hz-high, number-Alert_Tone-Call_Reset_Tone_Third_Tone_Frequency_Hz-low | random-01..24, edited-05 |
| Alert Tone: Call Reset Tone, Fourth Tone Frequency[Hz] | single-Alert_Tone-Call_Reset_Tone_Fourth_Tone_Frequency_Hz-a, single-Alert_Tone-Call_Reset_Tone_Fourth_Tone_Frequency_Hz-b, number-Alert_Tone-Call_Reset_Tone_Fourth_Tone_Frequency_Hz-high, number-Alert_Tone-Call_Reset_Tone_Fourth_Tone_Frequency_Hz-low | random-01..24, edited-05 |
| Alert Tone: Call Reset Tone, Fifth Tone Frequency[Hz] | single-Alert_Tone-Call_Reset_Tone_Fifth_Tone_Frequency_Hz-a, single-Alert_Tone-Call_Reset_Tone_Fifth_Tone_Frequency_Hz-b, number-Alert_Tone-Call_Reset_Tone_Fifth_Tone_Frequency_Hz-high, number-Alert_Tone-Call_Reset_Tone_Fifth_Tone_Frequency_Hz-low | random-01..24, edited-05 |
| Alert Tone: Idle Channel Tone, First Tone Period[10ms] | single-Alert_Tone-Idle_Channel_Tone_First_Tone_Period_10ms-a, single-Alert_Tone-Idle_Channel_Tone_First_Tone_Period_10ms-b, number-Alert_Tone-Idle_Channel_Tone_First_Tone_Period_10ms-high, number-Alert_Tone-Idle_Channel_Tone_First_Tone_Period_10ms-low | random-01..24, edited-05 |
| Alert Tone: Idle Channel Tone, Second Tone Period[10ms] | single-Alert_Tone-Idle_Channel_Tone_Second_Tone_Period_10ms-a, single-Alert_Tone-Idle_Channel_Tone_Second_Tone_Period_10ms-b, number-Alert_Tone-Idle_Channel_Tone_Second_Tone_Period_10ms-high, number-Alert_Tone-Idle_Channel_Tone_Second_Tone_Period_10ms-low | random-01..24, edited-05 |
| Alert Tone: Idle Channel Tone, Third Tone Period[10ms] | single-Alert_Tone-Idle_Channel_Tone_Third_Tone_Period_10ms-a, single-Alert_Tone-Idle_Channel_Tone_Third_Tone_Period_10ms-b, number-Alert_Tone-Idle_Channel_Tone_Third_Tone_Period_10ms-high, number-Alert_Tone-Idle_Channel_Tone_Third_Tone_Period_10ms-low | random-01..24, edited-05 |
| Alert Tone: Idle Channel Tone, Fourth Tone Period[10ms] | single-Alert_Tone-Idle_Channel_Tone_Fourth_Tone_Period_10ms-a, single-Alert_Tone-Idle_Channel_Tone_Fourth_Tone_Period_10ms-b, number-Alert_Tone-Idle_Channel_Tone_Fourth_Tone_Period_10ms-high, number-Alert_Tone-Idle_Channel_Tone_Fourth_Tone_Period_10ms-low | random-01..24, edited-05 |
| Alert Tone: Idle Channel Tone, Fifth Tone Period[10ms] | single-Alert_Tone-Idle_Channel_Tone_Fifth_Tone_Period_10ms-a, single-Alert_Tone-Idle_Channel_Tone_Fifth_Tone_Period_10ms-b, number-Alert_Tone-Idle_Channel_Tone_Fifth_Tone_Period_10ms-high, number-Alert_Tone-Idle_Channel_Tone_Fifth_Tone_Period_10ms-low | random-01..24, edited-05 |
| Alert Tone: Call Reset Tone, First Tone Period[10ms] | single-Alert_Tone-Call_Reset_Tone_First_Tone_Period_10ms-a, single-Alert_Tone-Call_Reset_Tone_First_Tone_Period_10ms-b, number-Alert_Tone-Call_Reset_Tone_First_Tone_Period_10ms-high, number-Alert_Tone-Call_Reset_Tone_First_Tone_Period_10ms-low | random-01..24, edited-05 |
| Alert Tone: Call Reset Tone, Second Tone Period[10ms] | single-Alert_Tone-Call_Reset_Tone_Second_Tone_Period_10ms-a, single-Alert_Tone-Call_Reset_Tone_Second_Tone_Period_10ms-b, number-Alert_Tone-Call_Reset_Tone_Second_Tone_Period_10ms-high, number-Alert_Tone-Call_Reset_Tone_Second_Tone_Period_10ms-low | random-01..24, edited-05 |
| Alert Tone: Call Reset Tone, Third Tone Period[10ms] | single-Alert_Tone-Call_Reset_Tone_Third_Tone_Period_10ms-a, single-Alert_Tone-Call_Reset_Tone_Third_Tone_Period_10ms-b, number-Alert_Tone-Call_Reset_Tone_Third_Tone_Period_10ms-high, number-Alert_Tone-Call_Reset_Tone_Third_Tone_Period_10ms-low | random-01..24, edited-05 |
| Alert Tone: Call Reset Tone, Fourth Tone Period[10ms] | single-Alert_Tone-Call_Reset_Tone_Fourth_Tone_Period_10ms-a, single-Alert_Tone-Call_Reset_Tone_Fourth_Tone_Period_10ms-b, number-Alert_Tone-Call_Reset_Tone_Fourth_Tone_Period_10ms-high, number-Alert_Tone-Call_Reset_Tone_Fourth_Tone_Period_10ms-low | random-01..24, edited-05 |
| Alert Tone: Call Reset Tone, Fifth Tone Period[10ms] | single-Alert_Tone-Call_Reset_Tone_Fifth_Tone_Period_10ms-a, single-Alert_Tone-Call_Reset_Tone_Fifth_Tone_Period_10ms-b, number-Alert_Tone-Call_Reset_Tone_Fifth_Tone_Period_10ms-high, number-Alert_Tone-Call_Reset_Tone_Fifth_Tone_Period_10ms-low | random-01..24, edited-05 |
| Alert Tone: Call Permit Tone, First Tone Frequency[Hz] | single-Alert_Tone-Call_Permit_Tone_First_Tone_Frequency_Hz-a, single-Alert_Tone-Call_Permit_Tone_First_Tone_Frequency_Hz-b, number-Alert_Tone-Call_Permit_Tone_First_Tone_Frequency_Hz-high, number-Alert_Tone-Call_Permit_Tone_First_Tone_Frequency_Hz-low | random-01..24, edited-05 |
| Alert Tone: Call Permit Tone, Second Tone Frequency[Hz] | single-Alert_Tone-Call_Permit_Tone_Second_Tone_Frequency_Hz-a, single-Alert_Tone-Call_Permit_Tone_Second_Tone_Frequency_Hz-b, number-Alert_Tone-Call_Permit_Tone_Second_Tone_Frequency_Hz-high, number-Alert_Tone-Call_Permit_Tone_Second_Tone_Frequency_Hz-low | random-01..24, edited-05 |
| Alert Tone: Call Permit Tone, Third Tone Frequency[Hz] | single-Alert_Tone-Call_Permit_Tone_Third_Tone_Frequency_Hz-a, single-Alert_Tone-Call_Permit_Tone_Third_Tone_Frequency_Hz-b, number-Alert_Tone-Call_Permit_Tone_Third_Tone_Frequency_Hz-high, number-Alert_Tone-Call_Permit_Tone_Third_Tone_Frequency_Hz-low | random-01..24, edited-05 |
| Alert Tone: Call Permit Tone, Fourth Tone Frequency[Hz] | single-Alert_Tone-Call_Permit_Tone_Fourth_Tone_Frequency_Hz-a, single-Alert_Tone-Call_Permit_Tone_Fourth_Tone_Frequency_Hz-b, number-Alert_Tone-Call_Permit_Tone_Fourth_Tone_Frequency_Hz-high, number-Alert_Tone-Call_Permit_Tone_Fourth_Tone_Frequency_Hz-low | random-01..24, edited-05 |
| Alert Tone: Call Permit Tone, Fifth Tone Frequency[Hz] | single-Alert_Tone-Call_Permit_Tone_Fifth_Tone_Frequency_Hz-a, single-Alert_Tone-Call_Permit_Tone_Fifth_Tone_Frequency_Hz-b, number-Alert_Tone-Call_Permit_Tone_Fifth_Tone_Frequency_Hz-high, number-Alert_Tone-Call_Permit_Tone_Fifth_Tone_Frequency_Hz-low | random-01..24, edited-05 |
| Alert Tone: Call Permit Tone, First Tone Period[10ms] | single-Alert_Tone-Call_Permit_Tone_First_Tone_Period_10ms-a, single-Alert_Tone-Call_Permit_Tone_First_Tone_Period_10ms-b, number-Alert_Tone-Call_Permit_Tone_First_Tone_Period_10ms-high, number-Alert_Tone-Call_Permit_Tone_First_Tone_Period_10ms-low | random-01..24, edited-05 |
| Alert Tone: Call Permit Tone, Second Tone Period[10ms] | single-Alert_Tone-Call_Permit_Tone_Second_Tone_Period_10ms-a, single-Alert_Tone-Call_Permit_Tone_Second_Tone_Period_10ms-b, number-Alert_Tone-Call_Permit_Tone_Second_Tone_Period_10ms-high, number-Alert_Tone-Call_Permit_Tone_Second_Tone_Period_10ms-low | random-01..24, edited-05 |
| Alert Tone: Call Permit Tone, Third Tone Period[10ms] | single-Alert_Tone-Call_Permit_Tone_Third_Tone_Period_10ms-a, single-Alert_Tone-Call_Permit_Tone_Third_Tone_Period_10ms-b, number-Alert_Tone-Call_Permit_Tone_Third_Tone_Period_10ms-high, number-Alert_Tone-Call_Permit_Tone_Third_Tone_Period_10ms-low | random-01..24, edited-05 |
| Alert Tone: Call Permit Tone, Fourth Tone Period[10ms] | single-Alert_Tone-Call_Permit_Tone_Fourth_Tone_Period_10ms-a, single-Alert_Tone-Call_Permit_Tone_Fourth_Tone_Period_10ms-b, number-Alert_Tone-Call_Permit_Tone_Fourth_Tone_Period_10ms-high, number-Alert_Tone-Call_Permit_Tone_Fourth_Tone_Period_10ms-low | random-01..24, edited-05 |
| Alert Tone: Call Permit Tone, Fifth Tone Period[10ms] | single-Alert_Tone-Call_Permit_Tone_Fifth_Tone_Period_10ms-a, single-Alert_Tone-Call_Permit_Tone_Fifth_Tone_Period_10ms-b, number-Alert_Tone-Call_Permit_Tone_Fifth_Tone_Period_10ms-high, number-Alert_Tone-Call_Permit_Tone_Fifth_Tone_Period_10ms-low | random-01..24, edited-05 |
| Display: Brightness | single-Display-Brightness-a, single-Display-Brightness-b, sweep-tabs-001..060 | random-01..24, edited-04, edited-06, edited-11 |
| Display: Backlight Delay of TX[s] | single-Display-Backlight_Delay_of_TX_s-a, single-Display-Backlight_Delay_of_TX_s-b, sweep-tabs-001..060 | random-01..24, edited-04, edited-06, edited-11 |
| Display: Menu Exit Time[s] | single-Display-Menu_Exit_Time_s-a, single-Display-Menu_Exit_Time_s-b, sweep-tabs-001..060 | random-01..24, edited-04, edited-06, edited-11 |
| Display: Time Display | single-Display-Time_Display-a, single-Display-Time_Display-b, sweep-tabs-001..060 | random-01..24, edited-04, edited-06, edited-11 |
| Display: Last Caller | single-Display-Last_Caller-a, single-Display-Last_Caller-b, sweep-tabs-001..060 | random-01..24, edited-04, edited-06, edited-11 |
| Display: Call Display Mode | single-Display-Call_Display_Mode-a, single-Display-Call_Display_Mode-b, sweep-tabs-001..060 | random-01..24, edited-04, edited-06, edited-11 |
| Display: Call Sign Display Color | single-Display-Call_Sign_Display_Color-a, single-Display-Call_Sign_Display_Color-b, sweep-tabs-001..060 | random-01..24, edited-04, edited-06, edited-11 |
| Display: Call End Prompt Box | single-Display-Call_End_Prompt_Box-a, single-Display-Call_End_Prompt_Box-b, sweep-tabs-001..060 | random-01..24, edited-04, edited-06, edited-11 |
| Display: Display Channel Number | single-Display-Display_Channel_Number-a, single-Display-Display_Channel_Number-b, sweep-tabs-001..060 | random-01..24, edited-04, edited-06, edited-11 |
| Display: Display Current Contact | single-Display-Display_Current_Contact-a, single-Display-Display_Current_Contact-b, sweep-tabs-001..060 | random-01..24, edited-04, edited-06, edited-11 |
| Display: Standby Char Color | single-Display-Standby_Char_Color-a, single-Display-Standby_Char_Color-b, sweep-tabs-001..060 | random-01..24, edited-04, edited-06, edited-11 |
| Display: Standby BK Picture | single-Display-Standby_BK_Picture-a, single-Display-Standby_BK_Picture-b, sweep-tabs-001..060 | random-01..24, edited-04, edited-06, edited-11 |
| Display: Show Last Call On Launch | single-Display-Show_Last_Call_On_Launch-a, single-Display-Show_Last_Call_On_Launch-b, sweep-tabs-001..060 | random-01..24, edited-04, edited-06, edited-11 |
| Display: Separate display | single-Display-Separate_display-a, single-Display-Separate_display-b, sweep-tabs-001..060 | random-01..24, edited-04, edited-06, edited-11 |
| Display: CH Switching Keeps Last Caller | single-Display-CH_Switching_Keeps_Last_Caller-a, single-Display-CH_Switching_Keeps_Last_Caller-b, sweep-tabs-001..060 | random-01..24, edited-04, edited-06, edited-11 |
| Display: A Channel Name Color | single-Display-A_Channel_Name_Color-a, single-Display-A_Channel_Name_Color-b, sweep-tabs-001..060 | random-01..24, edited-04, edited-06, edited-11 |
| Display: B Channel Name Color | single-Display-B_Channel_Name_Color-a, single-Display-B_Channel_Name_Color-b, sweep-tabs-001..060 | random-01..24, edited-04, edited-06, edited-11 |
| Display: A Zone Name Colour | single-Display-A_Zone_Name_Colour-a, single-Display-A_Zone_Name_Colour-b, sweep-tabs-001..060 | random-01..24, edited-04, edited-06, edited-11 |
| Display: B Zone Name Colour | single-Display-B_Zone_Name_Colour-a, single-Display-B_Zone_Name_Colour-b, sweep-tabs-001..060 | random-01..24, edited-04, edited-06, edited-11 |
| Display: Display channel type | single-Display-Display_channel_type-a, single-Display-Display_channel_type-b, sweep-tabs-001..060 | random-01..24, edited-04, edited-06, edited-11 |
| Display: Display time slot | single-Display-Display_time_slot-a, single-Display-Display_time_slot-b, sweep-tabs-001..060 | random-01..24, edited-04, edited-06, edited-11 |
| Display: Display color code | single-Display-Display_color_code-a, single-Display-Display_color_code-b, sweep-tabs-001..060 | random-01..24, edited-04, edited-06, edited-11 |
| Display: Date Display Format | single-Display-Date_Display_Format-a, single-Display-Date_Display_Format-b, sweep-tabs-001..060 | random-01..24, edited-04, edited-06, edited-11 |
| Display: Volume Bar | single-Display-Volume_Bar-a, single-Display-Volume_Bar-b, sweep-tabs-001..060 | random-01..24, edited-04, edited-06, edited-11 |
| GPS/Ranging: GPS | single-GPS_Ranging-GPS-a, single-GPS_Ranging-GPS-b, single-GPS_Ranging-GPS_Roaming-a, single-GPS_Ranging-GPS_Roaming-b, pair-25-a, pair-25-a-then-b and 5 more | random-01..24, edited-02, edited-07 |
| GPS/Ranging: Get GPS Positioning | single-GPS_Ranging-Get_GPS_Positioning-a, single-GPS_Ranging-Get_GPS_Positioning-b, sweep-tabs-001..060 | random-01..24, edited-02, edited-07 |
| GPS/Ranging: Time Zone | single-GPS_Ranging-Time_Zone-a, single-GPS_Ranging-Time_Zone-b, sweep-tabs-001..060 | random-01..24, edited-02, edited-07 |
| GPS/Ranging: Ranging Interval[s] | single-GPS_Ranging-Ranging_Interval_s-a, single-GPS_Ranging-Ranging_Interval_s-b, sweep-long-001..256 | random-01..24, edited-02, edited-07 |
| GPS/Ranging: Distance Unit | single-GPS_Ranging-Distance_Unit-a, single-GPS_Ranging-Distance_Unit-b, sweep-tabs-001..060 | random-01..24, edited-02, edited-07 |
| GPS/Ranging: GPS Template Information | single-GPS_Ranging-GPS_Template_Information-a, single-GPS_Ranging-GPS_Template_Information-b, pair-26-a, pair-26-a-then-b, pair-26-ab, pair-26-ba and 1 more | random-01..24, edited-02, edited-07 |
| GPS/Ranging: GPS Mode | single-GPS_Ranging-GPS_Mode-a, single-GPS_Ranging-GPS_Mode-b, pair-25-a-then-b, pair-25-ab, pair-25-b, pair-25-ba and 1 more | random-01..24, edited-02, edited-07 |
| GPS/Ranging: GPS Roaming | single-GPS_Ranging-GPS_Roaming-a, single-GPS_Ranging-GPS_Roaming-b, sweep-needed-1-001..008 | random-01..24, edited-02, edited-07 |
| GPS/Ranging: GPS Template Text | single-GPS_Ranging-GPS_Template_Text-a, single-GPS_Ranging-GPS_Template_Text-b, pair-26-a-then-b, pair-26-ab, pair-26-b, pair-26-ba and 9 more | random-01..24, edited-02, edited-07 |
| VFO Scan: VFO Scan Type | single-VFO_Scan-VFO_Scan_Type-a, single-VFO_Scan-VFO_Scan_Type-b, sweep-tabs-001..060 | random-01..24 |
| VFO Scan: VFO Scan Start Freq(UHF) | single-VFO_Scan-VFO_Scan_Start_Freq_UHF-a, single-VFO_Scan-VFO_Scan_Start_Freq_UHF-b, number-VFO_Scan-VFO_Scan_Start_Freq_UHF-high, number-VFO_Scan-VFO_Scan_Start_Freq_UHF-low | random-01..24 |
| VFO Scan: VFO Scan End Freq(UHF) | single-VFO_Scan-VFO_Scan_End_Freq_UHF-a, single-VFO_Scan-VFO_Scan_End_Freq_UHF-b, number-VFO_Scan-VFO_Scan_End_Freq_UHF-high, number-VFO_Scan-VFO_Scan_End_Freq_UHF-low | random-01..24 |
| VFO Scan: VFO Scan Start Freq(VHF) | single-VFO_Scan-VFO_Scan_Start_Freq_VHF-a, single-VFO_Scan-VFO_Scan_Start_Freq_VHF-b, number-VFO_Scan-VFO_Scan_Start_Freq_VHF-high, number-VFO_Scan-VFO_Scan_Start_Freq_VHF-low | random-01..24 |
| VFO Scan: VFO Scan End Freq(VHF) | single-VFO_Scan-VFO_Scan_End_Freq_VHF-a, single-VFO_Scan-VFO_Scan_End_Freq_VHF-b, number-VFO_Scan-VFO_Scan_End_Freq_VHF-high, number-VFO_Scan-VFO_Scan_End_Freq_VHF-low | random-01..24 |
| Auto repeater: Auto Repeater A | single-Auto_repeater-Auto_Repeater_A-a, single-Auto_repeater-Auto_Repeater_A-b, pair-27-a, pair-27-a-then-b, pair-27-ab, pair-27-ba and 1 more | random-01..24, edited-05, edited-09 |
| Auto repeater: Auto Repeater B | single-Auto_repeater-Auto_Repeater_B-a, single-Auto_repeater-Auto_Repeater_B-b, pair-27-a-then-b, pair-27-ab, pair-27-b, pair-27-ba and 1 more | random-01..24, edited-05, edited-09 |
| Auto repeater: Auto Repeater(UHF) | single-Auto_repeater-Auto_Repeater_UHF-a, single-Auto_repeater-Auto_Repeater_UHF-b, sweep-tabs-001..060 | random-01..24, edited-05, edited-09 |
| Auto repeater: Auto Repeater(VHF) | single-Auto_repeater-Auto_Repeater_VHF-a, single-Auto_repeater-Auto_Repeater_VHF-b, sweep-tabs-001..060 | random-01..24, edited-05, edited-09 |
| Auto repeater: Repeater Check | single-Auto_repeater-Repeater_Check-a, single-Auto_repeater-Repeater_Check-b, sweep-tabs-001..060 | random-01..24, edited-05, edited-09 |
| Auto repeater: Repeater check Interval Set | single-Auto_repeater-Repeater_check_Interval_Set-a, single-Auto_repeater-Repeater_check_Interval_Set-b, sweep-tabs-001..060 | random-01..24, edited-05, edited-09 |
| Auto repeater: Repeater Check Reconnections | single-Auto_repeater-Repeater_Check_Reconnections-a, single-Auto_repeater-Repeater_Check_Reconnections-b, sweep-tabs-001..060 | random-01..24, edited-05, edited-09 |
| Auto repeater: Repeater Out of Range Notify | single-Auto_repeater-Repeater_Out_of_Range_Notify-a, single-Auto_repeater-Repeater_Out_of_Range_Notify-b, sweep-tabs-001..060 | random-01..24, edited-05, edited-09 |
| Auto repeater: Out of Range Notify(Times) | single-Auto_repeater-Out_of_Range_Notify_Times-a, single-Auto_repeater-Out_of_Range_Notify_Times-b, sweep-tabs-001..060 | random-01..24, edited-05, edited-09 |
| Auto repeater: Auto Roaming | single-Auto_repeater-Auto_Roaming-a, single-Auto_repeater-Auto_Roaming-b, pair-28-a, pair-28-a-then-b, pair-28-ab, pair-28-ba and 1 more | random-01..24, edited-05, edited-09 |
| Auto repeater: Auto Roaming Start Condition | single-Auto_repeater-Auto_Roaming_Start_Condition-a, single-Auto_repeater-Auto_Roaming_Start_Condition-b, pair-28-a-then-b, pair-28-ab, pair-28-b, pair-28-ba and 1 more | random-01..24, edited-05, edited-09 |
| Auto repeater: Auto Roaming at Fixed Time[m] | single-Auto_repeater-Auto_Roaming_at_Fixed_Time_m-a, single-Auto_repeater-Auto_Roaming_at_Fixed_Time_m-b, sweep-long-001..256 | random-01..24, edited-05, edited-09 |
| Auto repeater: Roaming Effect Wait[s] | single-Auto_repeater-Roaming_Effect_Wait_s-a, single-Auto_repeater-Roaming_Effect_Wait_s-b, sweep-tabs-001..060 | random-01..24, edited-05, edited-09 |
| Auto repeater: Roaming Zone | single-Auto_repeater-Roaming_Zone-a, single-Auto_repeater-Roaming_Zone-b, sweep-tabs-001..060 | random-01..24, edited-05, edited-09 |
| Auto repeater: Min Freq Of Auto Repeater(VHF) | single-Auto_repeater-Min_Freq_Of_Auto_Repeater_VHF-a, single-Auto_repeater-Min_Freq_Of_Auto_Repeater_VHF-b, number-Auto_repeater-Min_Freq_Of_Auto_Repeater_VHF-high, number-Auto_repeater-Min_Freq_Of_Auto_Repeater_VHF-low | random-01..24, edited-05, edited-09 |
| Auto repeater: Max Freq Of Auto Repeater(VHF) | single-Auto_repeater-Max_Freq_Of_Auto_Repeater_VHF-a, single-Auto_repeater-Max_Freq_Of_Auto_Repeater_VHF-b, number-Auto_repeater-Max_Freq_Of_Auto_Repeater_VHF-high, number-Auto_repeater-Max_Freq_Of_Auto_Repeater_VHF-low | random-01..24, edited-05, edited-09 |
| Auto repeater: Min Freq Of Auto Repeater(UHF) | single-Auto_repeater-Min_Freq_Of_Auto_Repeater_UHF-a, single-Auto_repeater-Min_Freq_Of_Auto_Repeater_UHF-b, number-Auto_repeater-Min_Freq_Of_Auto_Repeater_UHF-high, number-Auto_repeater-Min_Freq_Of_Auto_Repeater_UHF-low | random-01..24, edited-05, edited-09 |
| Auto repeater: Max Freq Of Auto Repeater(UHF) | single-Auto_repeater-Max_Freq_Of_Auto_Repeater_UHF-a, single-Auto_repeater-Max_Freq_Of_Auto_Repeater_UHF-b, number-Auto_repeater-Max_Freq_Of_Auto_Repeater_UHF-high, number-Auto_repeater-Max_Freq_Of_Auto_Repeater_UHF-low | random-01..24, edited-05, edited-09 |
| Auto repeater: Repeater mode | single-Auto_repeater-Repeater_mode-a, single-Auto_repeater-Repeater_mode-b, sweep-tabs-001..060 | random-01..24, edited-05, edited-09 |
| Auto repeater: Rep Cc Limit | single-Auto_repeater-Rep_Cc_Limit-a, single-Auto_repeater-Rep_Cc_Limit-b, sweep-tabs-001..060 | random-01..24, edited-05, edited-09 |
| Auto repeater: Rep Slot PathA | single-Auto_repeater-Rep_Slot_PathA-a, single-Auto_repeater-Rep_Slot_PathA-b, sweep-tabs-001..060 | random-01..24, edited-05, edited-09 |
| Auto repeater: Rep Slot PathB | single-Auto_repeater-Rep_Slot_PathB-a, single-Auto_repeater-Rep_Slot_PathB-b, sweep-tabs-001..060 | random-01..24, edited-05, edited-09 |
| Record: Record Function | single-Record-Record_Function-a, single-Record-Record_Function-b, sweep-tabs-001..060 | random-01..24, edited-04 |
| Volume/Audio: Maximum Volume | single-Volume_Audio-Maximum_Volume-a, single-Volume_Audio-Maximum_Volume-b, sweep-tabs-001..060 | random-01..24, edited-10 |
| Volume/Audio: Digi Mic Gain | single-Volume_Audio-Digi_Mic_Gain-a, single-Volume_Audio-Digi_Mic_Gain-b, sweep-tabs-001..060 | random-01..24, edited-10 |
| Volume/Audio: Enhanced Sound Quality | single-Volume_Audio-Enhanced_Sound_Quality-a, single-Volume_Audio-Enhanced_Sound_Quality-b, sweep-tabs-001..060 | random-01..24, edited-10 |
| Volume/Audio: Ana Mic Gain | single-Volume_Audio-Ana_Mic_Gain-a, single-Volume_Audio-Ana_Mic_Gain-b, sweep-tabs-001..060 | random-01..24, edited-10 |
| Alert Tone 1: Call End Tone, First Tone Frequency[Hz] | single-Alert_Tone_1-Call_End_Tone_First_Tone_Frequency_Hz-a, single-Alert_Tone_1-Call_End_Tone_First_Tone_Frequency_Hz-b, number-Alert_Tone_1-Call_End_Tone_First_Tone_Frequency_Hz-high, number-Alert_Tone_1-Call_End_Tone_First_Tone_Frequency_Hz-low | random-01..24, edited-03, edited-09 |
| Alert Tone 1: Call End Tone, Second Tone Frequency[Hz] | single-Alert_Tone_1-Call_End_Tone_Second_Tone_Frequency_Hz-a, single-Alert_Tone_1-Call_End_Tone_Second_Tone_Frequency_Hz-b, number-Alert_Tone_1-Call_End_Tone_Second_Tone_Frequency_Hz-high, number-Alert_Tone_1-Call_End_Tone_Second_Tone_Frequency_Hz-low | random-01..24, edited-03, edited-09 |
| Alert Tone 1: Call End Tone, Third Tone Frequency[Hz] | single-Alert_Tone_1-Call_End_Tone_Third_Tone_Frequency_Hz-a, single-Alert_Tone_1-Call_End_Tone_Third_Tone_Frequency_Hz-b, number-Alert_Tone_1-Call_End_Tone_Third_Tone_Frequency_Hz-high, number-Alert_Tone_1-Call_End_Tone_Third_Tone_Frequency_Hz-low | random-01..24, edited-03, edited-09 |
| Alert Tone 1: Call End Tone, Fourth Tone Frequency[Hz] | single-Alert_Tone_1-Call_End_Tone_Fourth_Tone_Frequency_Hz-a, single-Alert_Tone_1-Call_End_Tone_Fourth_Tone_Frequency_Hz-b, number-Alert_Tone_1-Call_End_Tone_Fourth_Tone_Frequency_Hz-high, number-Alert_Tone_1-Call_End_Tone_Fourth_Tone_Frequency_Hz-low | random-01..24, edited-03, edited-09 |
| Alert Tone 1: Call End Tone, Fifth Tone Frequency[Hz] | single-Alert_Tone_1-Call_End_Tone_Fifth_Tone_Frequency_Hz-a, single-Alert_Tone_1-Call_End_Tone_Fifth_Tone_Frequency_Hz-b, number-Alert_Tone_1-Call_End_Tone_Fifth_Tone_Frequency_Hz-high, number-Alert_Tone_1-Call_End_Tone_Fifth_Tone_Frequency_Hz-low | random-01..24, edited-03, edited-09 |
| Alert Tone 1: Call End Tone, First Tone Period[10ms] | single-Alert_Tone_1-Call_End_Tone_First_Tone_Period_10ms-a, single-Alert_Tone_1-Call_End_Tone_First_Tone_Period_10ms-b, number-Alert_Tone_1-Call_End_Tone_First_Tone_Period_10ms-high, number-Alert_Tone_1-Call_End_Tone_First_Tone_Period_10ms-low | random-01..24, edited-03, edited-09 |
| Alert Tone 1: Call End Tone, Second Tone Period[10ms] | single-Alert_Tone_1-Call_End_Tone_Second_Tone_Period_10ms-a, single-Alert_Tone_1-Call_End_Tone_Second_Tone_Period_10ms-b, number-Alert_Tone_1-Call_End_Tone_Second_Tone_Period_10ms-high, number-Alert_Tone_1-Call_End_Tone_Second_Tone_Period_10ms-low | random-01..24, edited-03, edited-09 |
| Alert Tone 1: Call End Tone, Third Tone Period[10ms] | single-Alert_Tone_1-Call_End_Tone_Third_Tone_Period_10ms-a, single-Alert_Tone_1-Call_End_Tone_Third_Tone_Period_10ms-b, number-Alert_Tone_1-Call_End_Tone_Third_Tone_Period_10ms-high, number-Alert_Tone_1-Call_End_Tone_Third_Tone_Period_10ms-low | random-01..24, edited-03, edited-09 |
| Alert Tone 1: Call End Tone, Fourth Tone Period[10ms] | single-Alert_Tone_1-Call_End_Tone_Fourth_Tone_Period_10ms-a, single-Alert_Tone_1-Call_End_Tone_Fourth_Tone_Period_10ms-b, number-Alert_Tone_1-Call_End_Tone_Fourth_Tone_Period_10ms-high, number-Alert_Tone_1-Call_End_Tone_Fourth_Tone_Period_10ms-low | random-01..24, edited-03, edited-09 |
| Alert Tone 1: Call End Tone, Fifth Tone Period[10ms] | single-Alert_Tone_1-Call_End_Tone_Fifth_Tone_Period_10ms-a, single-Alert_Tone_1-Call_End_Tone_Fifth_Tone_Period_10ms-b, number-Alert_Tone_1-Call_End_Tone_Fifth_Tone_Period_10ms-high, number-Alert_Tone_1-Call_End_Tone_Fifth_Tone_Period_10ms-low | random-01..24, edited-03, edited-09 |
| Alert Tone 1: Call All Tone, First Tone Frequency[Hz] | single-Alert_Tone_1-Call_All_Tone_First_Tone_Frequency_Hz-a, single-Alert_Tone_1-Call_All_Tone_First_Tone_Frequency_Hz-b, number-Alert_Tone_1-Call_All_Tone_First_Tone_Frequency_Hz-high, number-Alert_Tone_1-Call_All_Tone_First_Tone_Frequency_Hz-low | random-01..24, edited-03, edited-09 |
| Alert Tone 1: Call All Tone, Second Tone Frequency[Hz] | single-Alert_Tone_1-Call_All_Tone_Second_Tone_Frequency_Hz-a, single-Alert_Tone_1-Call_All_Tone_Second_Tone_Frequency_Hz-b, number-Alert_Tone_1-Call_All_Tone_Second_Tone_Frequency_Hz-high, number-Alert_Tone_1-Call_All_Tone_Second_Tone_Frequency_Hz-low | random-01..24, edited-03, edited-09 |
| Alert Tone 1: Call All Tone, Third Tone Frequency[Hz] | single-Alert_Tone_1-Call_All_Tone_Third_Tone_Frequency_Hz-a, single-Alert_Tone_1-Call_All_Tone_Third_Tone_Frequency_Hz-b, number-Alert_Tone_1-Call_All_Tone_Third_Tone_Frequency_Hz-high, number-Alert_Tone_1-Call_All_Tone_Third_Tone_Frequency_Hz-low | random-01..24, edited-03, edited-09 |
| Alert Tone 1: Call All Tone, Fourth Tone Frequency[Hz] | single-Alert_Tone_1-Call_All_Tone_Fourth_Tone_Frequency_Hz-a, single-Alert_Tone_1-Call_All_Tone_Fourth_Tone_Frequency_Hz-b, number-Alert_Tone_1-Call_All_Tone_Fourth_Tone_Frequency_Hz-high, number-Alert_Tone_1-Call_All_Tone_Fourth_Tone_Frequency_Hz-low | random-01..24, edited-03, edited-09 |
| Alert Tone 1: Call All Tone, Fifth Tone Frequency[Hz] | single-Alert_Tone_1-Call_All_Tone_Fifth_Tone_Frequency_Hz-a, single-Alert_Tone_1-Call_All_Tone_Fifth_Tone_Frequency_Hz-b, number-Alert_Tone_1-Call_All_Tone_Fifth_Tone_Frequency_Hz-high, number-Alert_Tone_1-Call_All_Tone_Fifth_Tone_Frequency_Hz-low | random-01..24, edited-03, edited-09 |
| Alert Tone 1: Call All Tone, First Tone Period[10ms] | single-Alert_Tone_1-Call_All_Tone_First_Tone_Period_10ms-a, single-Alert_Tone_1-Call_All_Tone_First_Tone_Period_10ms-b, number-Alert_Tone_1-Call_All_Tone_First_Tone_Period_10ms-high, number-Alert_Tone_1-Call_All_Tone_First_Tone_Period_10ms-low | random-01..24, edited-03, edited-09 |
| Alert Tone 1: Call All Tone, Second Tone Period[10ms] | single-Alert_Tone_1-Call_All_Tone_Second_Tone_Period_10ms-a, single-Alert_Tone_1-Call_All_Tone_Second_Tone_Period_10ms-b, number-Alert_Tone_1-Call_All_Tone_Second_Tone_Period_10ms-high, number-Alert_Tone_1-Call_All_Tone_Second_Tone_Period_10ms-low | random-01..24, edited-03, edited-09 |
| Alert Tone 1: Call All Tone, Third Tone Period[10ms] | single-Alert_Tone_1-Call_All_Tone_Third_Tone_Period_10ms-a, single-Alert_Tone_1-Call_All_Tone_Third_Tone_Period_10ms-b, number-Alert_Tone_1-Call_All_Tone_Third_Tone_Period_10ms-high, number-Alert_Tone_1-Call_All_Tone_Third_Tone_Period_10ms-low | random-01..24, edited-03, edited-09 |
| Alert Tone 1: Call All Tone, Fourth Tone Period[10ms] | single-Alert_Tone_1-Call_All_Tone_Fourth_Tone_Period_10ms-a, single-Alert_Tone_1-Call_All_Tone_Fourth_Tone_Period_10ms-b, number-Alert_Tone_1-Call_All_Tone_Fourth_Tone_Period_10ms-high, number-Alert_Tone_1-Call_All_Tone_Fourth_Tone_Period_10ms-low | random-01..24, edited-03, edited-09 |
| Alert Tone 1: Call All Tone, Fifth Tone Period[10ms] | single-Alert_Tone_1-Call_All_Tone_Fifth_Tone_Period_10ms-a, single-Alert_Tone_1-Call_All_Tone_Fifth_Tone_Period_10ms-b, number-Alert_Tone_1-Call_All_Tone_Fifth_Tone_Period_10ms-high, number-Alert_Tone_1-Call_All_Tone_Fifth_Tone_Period_10ms-low | random-01..24, edited-03, edited-09 |
| Channel: Channel Name | single-channel-Channel_Name-a, single-channel-Channel_Name-b, column-2Tone_ID-A, column-2Tone_ID-D, column-5Tone_ID-A, column-5Tone_ID-D and 143 more | random-01..24, edited-01..12 |
| Channel: Receive Frequency | single-channel-Receive_Frequency-a, single-channel-Receive_Frequency-b, column-2Tone_ID-A, column-2Tone_ID-D, column-5Tone_ID-A, column-5Tone_ID-D and 139 more | random-01..24, edited-01..12 |
| Channel: Transmit Frequency | single-channel-Transmit_Frequency-a, single-channel-Transmit_Frequency-b, column-2Tone_ID-A, column-2Tone_ID-D, column-5Tone_ID-A, column-5Tone_ID-D and 143 more | random-01..24, edited-01..12 |
| Channel: Correct Frequency[Hz] | single-channel-Correct_Frequency_Hz-a, single-channel-Correct_Frequency_Hz-b, number-channel-Correct_Frequency_Hz-high, number-channel-Correct_Frequency_Hz-low | random-01..24, edited-01, edited-06..10, edited-12 |
| Channel: Channel Type | single-channel-Band_Width-a, single-channel-CTCSS_DCS_Decode-a, single-channel-CTCSS_DCS_Encode-a, single-channel-Channel_Type-a, single-channel-Channel_Type-b, single-channel-Compander-a and 27 more | random-01..24, edited-01, edited-06..10, edited-12 |
| Channel: Transmit Power | single-channel-Transmit_Power-a, single-channel-Transmit_Power-b, pair-01-a-then-b, pair-01-ab, pair-01-b, pair-01-ba and 1 more | random-01..24, edited-01, edited-06..10, edited-12 |
| Channel: Band Width | single-channel-Band_Width-a, single-channel-Band_Width-b, pair-20-a, pair-20-a-then-b, pair-20-ab, pair-20-ba and 1 more | random-01..24, edited-01, edited-06..10, edited-12 |
| Channel: Busy Lock/TX Permit | single-channel-Busy_Lock_TX_Permit-a, single-channel-Busy_Lock_TX_Permit-b, sweep-windows-001..051 | random-01..24, edited-01, edited-06..10, edited-12 |
| Channel: Scan List | single-channel-Scan_List-a, single-channel-Scan_List-b, sweep-windows-001..051 | random-01..24, edited-01, edited-06..10, edited-12 |
| Channel: APRS Report Type | single-channel-APRS_Report_Type-a, single-channel-APRS_Report_Type-b, single-channel-Analog_APRS_PTT_Mode-a, single-channel-Analog_APRS_PTT_Mode-b, single-channel-Analog_APRS_Report_Freq-a, single-channel-Analog_APRS_Report_Freq-b and 16 more | random-01..24, edited-01, edited-06..10, edited-12 |
| Channel: Analog APRS PTT Mode | single-channel-Analog_APRS_PTT_Mode-a, single-channel-Analog_APRS_PTT_Mode-b, sweep-needed-1-001..008 | random-01..24, edited-01, edited-06..10, edited-12 |
| Channel: Digital APRS PTT Mode | single-channel-Digital_APRS_PTT_Mode-a, single-channel-Digital_APRS_PTT_Mode-b, sweep-needed-2-001..015 | random-01..24, edited-01, edited-06..10, edited-12 |
| Channel: Digital APRS Report Channel | single-channel-Digital_APRS_Report_Channel-a, single-channel-Digital_APRS_Report_Channel-b, sweep-needed-2-001..015 | random-01..24, edited-01, edited-06..10, edited-12 |
| Channel: DMR MODE | single-channel-DMR_MODE-a, single-channel-DMR_MODE-b, pair-04-a, pair-04-a-then-b, pair-04-ab, pair-04-ba and 9 more | random-01..24, edited-01, edited-06..10, edited-12 |
| Channel: Analog APRS Report Freq | single-channel-Analog_APRS_Report_Freq-a, single-channel-Analog_APRS_Report_Freq-b, sweep-needed-1-001..008 | random-01..24, edited-01, edited-06..10, edited-12 |
| Channel: CTCSS/DCS Decode | single-channel-CTCSS_DCS_Decode-a, single-channel-CTCSS_DCS_Decode-b, single-channel-Decode_Tone-a, single-channel-Decode_Tone-b, pair-17-a, pair-17-a-then-b and 4 more | random-01..24, edited-01, edited-06..10, edited-12 |
| Channel: CTCSS/DCS Encode | single-channel-CTCSS_DCS_Encode-a, single-channel-CTCSS_DCS_Encode-b, single-channel-Encode_Tone-a, single-channel-Encode_Tone-b, pair-17-a-then-b, pair-17-ab and 4 more | random-01..24, edited-01, edited-06..10, edited-12 |
| Channel: Squelch Mode | single-channel-Squelch_Mode-a, single-channel-Squelch_Mode-b, pair-20-a-then-b, pair-20-ab, pair-20-b, pair-20-ba and 1 more | random-01..24, edited-01, edited-06..10, edited-12 |
| Channel: Optional Signal | single-channel-2TONE_Decode-a, single-channel-2TONE_Decode-b, single-channel-2Tone_ID-a, single-channel-2Tone_ID-b, single-channel-5Tone_ID-a, single-channel-5Tone_ID-b and 21 more | random-01..24, edited-01, edited-06..10, edited-12 |
| Channel: DTMF ID | single-channel-DTMF_ID-a, single-channel-DTMF_ID-b, sweep-needed-1-001..008 | random-01..24, edited-01, edited-06..10, edited-12 |
| Channel: 2Tone ID | single-channel-2Tone_ID-a, single-channel-2Tone_ID-b, sweep-needed-2-001..015 | random-01..24, edited-01, edited-06..10, edited-12 |
| Channel: 5Tone ID | single-channel-5Tone_ID-a, single-channel-5Tone_ID-b, sweep-needed-3-001..015 | random-01..24, edited-01, edited-06..10, edited-12 |
| Channel: PTT ID | single-channel-PTT_ID-a, single-channel-PTT_ID-b, sweep-needed-1-001..008 | random-01..24, edited-01, edited-06..10, edited-12 |
| Channel: Exclude Channel From Roaming | single-channel-Exclude_Channel_From_Roaming-a, single-channel-Exclude_Channel_From_Roaming-b, sweep-windows-001..051 | random-01..24, edited-01, edited-06..10, edited-12 |
| Channel: Radio ID | single-channel-Radio_ID-a, single-channel-Radio_ID-b, sweep-windows-001..051 | random-01..24, edited-01, edited-06..10, edited-12 |
| Channel: Color Code | single-channel-Color_Code-a, single-channel-Color_Code-b, pair-02-a-then-b, pair-02-ab, pair-02-b, pair-02-ba and 1 more | random-01..24, edited-01..12 |
| Channel: Slot | single-channel-Slot-a, single-channel-Slot-b, pair-03-a-then-b, pair-03-ab, pair-03-b, pair-03-ba and 5 more | random-01..24, edited-01, edited-06..10, edited-12 |
| Channel: Receive Group List | single-channel-Receive_Group_List-a, single-channel-Receive_Group_List-b, sweep-windows-001..051 | random-01..24, edited-01, edited-06..10, edited-12 |
| Channel: Digital Encryption | single-channel-Digital_Encryption-a, single-channel-Digital_Encryption-b, sweep-common-01..33 | random-01..24, edited-01, edited-06..10, edited-12 |
| Channel: Extend Encryption Type | single-channel-ARC4_Encryption_Code-a, single-channel-ARC4_Encryption_Code-b, single-channel-Extend_Encryption_Type-a, single-channel-Extend_Encryption_Type-b, pair-10-a, pair-10-a-then-b and 5 more | random-01..24, edited-01, edited-06..10, edited-12 |
| Channel: ARC4 Encryption Code | single-channel-ARC4_Encryption_Code-a, single-channel-ARC4_Encryption_Code-b, sweep-needed-3-001..015 | random-01..24, edited-01, edited-06..10, edited-12 |
| Channel: AES Digital Encryption | single-channel-AES_Digital_Encryption-a, single-channel-AES_Digital_Encryption-b, sweep-windows-001..051 | random-01..24, edited-01, edited-06..10, edited-12 |
| Channel: Random key | single-channel-Random_key-a, single-channel-Random_key-b, pair-10-a-then-b, pair-10-ab, pair-10-b, pair-10-ba and 5 more | random-01..24, edited-01, edited-06..10, edited-12 |
| Channel: Multiple key | single-channel-Multiple_key-a, single-channel-Multiple_key-b, pair-11-a-then-b, pair-11-ab, pair-11-b, pair-11-ba and 1 more | random-01..24, edited-01, edited-06..10, edited-12 |
| Channel: TX Interrupt | single-channel-TX_Interrupt-a, single-channel-TX_Interrupt-b, sweep-windows-001..051 | random-01..24, edited-01, edited-06..10, edited-12 |
| Channel: SMS Forbid | single-channel-SMS_Forbid-a, single-channel-SMS_Forbid-b, sweep-windows-001..051 | random-01..24, edited-01, edited-06..10, edited-12 |
| Channel: PTT Prohibit | single-channel-PTT_Prohibit-a, single-channel-PTT_Prohibit-b, pair-14-a, pair-14-a-then-b, pair-14-ab, pair-14-ba | random-01..24, edited-01, edited-06..10, edited-12 |
| Channel: APRS RX | single-channel-APRS_RX-a, single-channel-APRS_RX-b, pair-08-a-then-b, pair-08-ab, pair-08-b, pair-08-ba and 4 more | random-01..24, edited-01, edited-06..10, edited-12 |
| Channel: Talk Around(Simplex) | single-channel-Talk_Around_Simplex-a, single-channel-Talk_Around_Simplex-b, pair-12-a, pair-12-a-then-b, pair-12-ab, pair-12-ba | random-01..24, edited-01, edited-06..10, edited-12 |
| Channel: Work Alone | single-channel-Work_Alone-a, single-channel-Work_Alone-b, pair-12-a-then-b, pair-12-ab, pair-12-b, pair-12-ba | random-01..24, edited-01, edited-06..10, edited-12 |
| Channel: Auto Scan | single-channel-Auto_Scan-a, single-channel-Auto_Scan-b, pair-14-a-then-b, pair-14-ab, pair-14-b, pair-14-ba | random-01..24, edited-01, edited-06..10, edited-12 |
| Channel: DataACK Disable | single-channel-DataACK_Disable-a, single-channel-DataACK_Disable-b, pair-15-a-then-b, pair-15-ab, pair-15-b, pair-15-ba | random-01..24, edited-01, edited-06..10, edited-12 |
| Channel: Send Talker Alias | single-channel-Send_Talker_Alias-a, single-channel-Send_Talker_Alias-b, pair-15-a, pair-15-a-then-b, pair-15-ab, pair-15-ba | random-01..24, edited-01, edited-06..10, edited-12 |
| Channel: TDMA Adaptive | single-channel-TDMA_Adaptive-a, single-channel-TDMA_Adaptive-b, pair-06-a-then-b, pair-06-ab, pair-06-b, pair-06-ba | random-01..24, edited-01, edited-06..10, edited-12 |
| Channel: Call Confirmation | single-channel-Call_Confirmation-a, single-channel-Call_Confirmation-b, pair-13-a, pair-13-a-then-b, pair-13-ab, pair-13-ba | random-01..24, edited-01, edited-06..10, edited-12 |
| Channel: SMS Confirmation | single-channel-SMS_Confirmation-a, single-channel-SMS_Confirmation-b, pair-13-a-then-b, pair-13-ab, pair-13-b, pair-13-ba | random-01..24, edited-01, edited-06..10, edited-12 |
| Channel: Ranging | single-channel-Ranging-a, single-channel-Ranging-b, pair-16-a, pair-16-a-then-b, pair-16-ab, pair-16-ba | random-01..24, edited-01, edited-06..10, edited-12 |
| Channel: BT Hands Free | single-channel-BT_Hands_Free-a, single-channel-BT_Hands_Free-b, pair-16-a-then-b, pair-16-ab, pair-16-b, pair-16-ba | random-01..24, edited-01, edited-06..10, edited-12 |
| Channel: Decode Tone | single-channel-Decode_Tone-a, single-channel-Decode_Tone-b | random-01..24, edited-07, edited-10 |
| Channel: Encode Tone | single-channel-Encode_Tone-a, single-channel-Encode_Tone-b | random-01..24, edited-07, edited-10 |
| Channel: Scrambler Set | single-channel-Custom_Scrambler-a, single-channel-Custom_Scrambler-b, single-channel-Scrambler_Set-a, single-channel-Scrambler_Set-b, pair-18-a, pair-18-a-then-b and 5 more | random-01..24, edited-01, edited-06..10, edited-12 |
| Channel: Custom Scrambler | single-channel-Custom_Scrambler-a, single-channel-Custom_Scrambler-b, sweep-needed-4-001..029 | random-01..24, edited-01, edited-06..10, edited-12 |
| Channel: Compander | single-channel-Compander-a, single-channel-Compander-b, pair-18-a-then-b, pair-18-ab, pair-18-b, pair-18-ba and 4 more | random-01..24, edited-01, edited-06..10, edited-12 |
| Channel: Reverse | single-channel-Reverse-a, single-channel-Reverse-b, pair-19-a, pair-19-a-then-b, pair-19-ab, pair-19-ba | random-01..24, edited-01, edited-06..10, edited-12 |
| Channel: 2TONE Decode | single-channel-2TONE_Decode-a, single-channel-2TONE_Decode-b, sweep-needed-2-001..015 | random-01..24, edited-01, edited-06..10, edited-12 |
| Channel: Custom CTCSS | single-channel-Custom_CTCSS-a, single-channel-Custom_CTCSS-b, number-channel-Custom_CTCSS-high, number-channel-Custom_CTCSS-low, pair-21-a-then-b, pair-21-ab and 2 more | random-01..24, edited-01, edited-06..10, edited-12 |
| Channel: R5toneBot | single-channel-R5toneBot-a, single-channel-R5toneBot-b, sweep-needed-3-001..015 | random-01..24, edited-01, edited-06..10, edited-12 |
| Channel: R5ToneEot | single-channel-R5ToneEot-a, single-channel-R5ToneEot-b, sweep-needed-3-001..015 | random-01..24, edited-01, edited-06..10, edited-12 |
| Zone: Zone Name | single-zone-Zone_Name-a, single-zone-Zone_Name-b, text-zone-Zone_Name-accents, text-zone-Zone_Name-cyrillic, text-zone-Zone_Name-empty, text-zone-Zone_Name-full and 6 more | random-01..24, edited-01, edited-03, edited-06, edited-12 |
| Zone: Zone Hide | single-zone-Zone_Hide-a, single-zone-Zone_Hide-b | random-01..24, edited-01, edited-03, edited-06, edited-12 |
| Zone: A Channel | single-zone-A_Channel-a, single-zone-A_Channel-b, sweep-windows-001..051 | random-01..24, edited-01, edited-03, edited-06, edited-12 |
| Zone: B Channel | single-zone-B_Channel-a, single-zone-B_Channel-b, sweep-windows-001..051 | random-01..24, edited-01, edited-03, edited-06, edited-12 |
| Scan List: Scan List Name | single-scan-Scan_List_Name-a, single-scan-Scan_List_Name-b, text-scan-Scan_List_Name-accents, text-scan-Scan_List_Name-cyrillic, text-scan-Scan_List_Name-empty, text-scan-Scan_List_Name-full and 6 more | random-01..24, edited-01, edited-04, edited-09, edited-11 |
| Scan List: Priority Channel Select | single-scan-Priority_Channel_1-a, single-scan-Priority_Channel_1-b, single-scan-Priority_Channel_2-a, single-scan-Priority_Channel_2-b, single-scan-Priority_Channel_Select-a, single-scan-Priority_Channel_Select-b and 4 more | random-01..24, edited-01, edited-04, edited-09, edited-11 |
| Scan List: Priority Channel 1 | single-scan-Priority_Channel_1-a, single-scan-Priority_Channel_1-b, sweep-needed-1-001..008 | random-01..24, edited-01, edited-04, edited-09, edited-11 |
| Scan List: Priority Channel 2 | single-scan-Priority_Channel_2-a, single-scan-Priority_Channel_2-b, sweep-needed-2-001..015 | random-01..24, edited-01, edited-04, edited-09, edited-11 |
| Scan List: Revert Channel | single-scan-Revert_Channel-a, single-scan-Revert_Channel-b, pair-37-a, pair-37-a-then-b, pair-37-ab, pair-37-ba and 1 more | random-01..24, edited-01, edited-04, edited-09, edited-11 |
| Scan List: Look Back Time A[s] | single-scan-Look_Back_Time_A_s-a, single-scan-Look_Back_Time_A_s-b, sweep-windows-001..051 | random-01..24, edited-01, edited-04, edited-09, edited-11 |
| Scan List: Look Back Time B[s] | single-scan-Look_Back_Time_B_s-a, single-scan-Look_Back_Time_B_s-b, sweep-windows-001..051 | random-01..24, edited-01, edited-04, edited-09, edited-11 |
| Scan List: Dropout Delay Time[s] | single-scan-Dropout_Delay_Time_s-a, single-scan-Dropout_Delay_Time_s-b, sweep-windows-001..051 | random-01..24, edited-01, edited-04, edited-09, edited-11 |
| Scan List: Dwell Time[s] | single-scan-Dwell_Time_s-a, single-scan-Dwell_Time_s-b, pair-37-a-then-b, pair-37-ab, pair-37-b, pair-37-ba and 1 more | random-01..24, edited-01, edited-04, edited-09, edited-11 |
| Scan List: Digi Group Hold Times | single-scan-Digi_Group_Hold_Times-a, single-scan-Digi_Group_Hold_Times-b, sweep-windows-001..051 | random-01..24, edited-01, edited-04, edited-09, edited-11 |
| Scan List: Digi Pri Hold Times | single-scan-Digi_Pri_Hold_Times-a, single-scan-Digi_Pri_Hold_Times-b, sweep-windows-001..051 | random-01..24, edited-01, edited-04, edited-09, edited-11 |
| Roaming Channel: Receive Frequency | single-roamch-Receive_Frequency-a, single-roamch-Receive_Frequency-b, number-roamch-Receive_Frequency-high, number-roamch-Receive_Frequency-low | random-01..24, edited-01, edited-04, edited-08, edited-11 |
| Roaming Channel: Transmit Frequency | single-roamch-Transmit_Frequency-a, single-roamch-Transmit_Frequency-b, number-roamch-Transmit_Frequency-high, number-roamch-Transmit_Frequency-low | random-01..24, edited-01, edited-04, edited-08, edited-11 |
| Roaming Channel: Name | single-roamch-Name-a, single-roamch-Name-b, text-roamch-Name-accents, text-roamch-Name-cyrillic, text-roamch-Name-empty, text-roamch-Name-full and 6 more | random-01..24, edited-01, edited-04, edited-08, edited-11 |
| Roaming Channel: Color Code | single-roamch-Color_Code-a, single-roamch-Color_Code-b, sweep-windows-001..051 | random-01..24, edited-01, edited-04, edited-08, edited-11 |
| Roaming Channel: Slot | single-roamch-Slot-a, single-roamch-Slot-b, sweep-windows-001..051 | random-01..24, edited-01, edited-04, edited-08, edited-11 |
| Roaming Zone: Roaming Zone Name | single-roamzone-Roaming_Zone_Name-a, single-roamzone-Roaming_Zone_Name-b, text-roamzone-Roaming_Zone_Name-accents, text-roamzone-Roaming_Zone_Name-cyrillic, text-roamzone-Roaming_Zone_Name-empty, text-roamzone-Roaming_Zone_Name-full and 6 more | random-01..24, edited-02..04, edited-07, edited-09, edited-11..12 |
| Receive Group Call List: Receive Group Name | single-group-Receive_Group_Name-a, single-group-Receive_Group_Name-b, text-group-Receive_Group_Name-accents, text-group-Receive_Group_Name-cyrillic, text-group-Receive_Group_Name-empty, text-group-Receive_Group_Name-full and 6 more | random-01..24, edited-03..04, edited-09 |
| AM Air: Frequency[MHz] | single-am-Frequency_MHz-a, single-am-Frequency_MHz-b, number-am-Frequency_MHz-high, number-am-Frequency_MHz-low | random-01..24, edited-05, edited-07..08, edited-12 |
| AM Air: Scan | single-am-Scan-a, single-am-Scan-b, sweep-windows-001..051 | random-01..24, edited-05, edited-07..08, edited-12 |
| AM Air: Name | single-am-Name-a, single-am-Name-b, text-am-Name-accents, text-am-Name-cyrillic, text-am-Name-empty, text-am-Name-full and 6 more | random-01..24, edited-05, edited-07..08, edited-12 |
| FM: Frequency[MHz] | single-fm-Frequency_MHz-a, single-fm-Frequency_MHz-b, number-fm-Frequency_MHz-high, number-fm-Frequency_MHz-low | random-01..24, edited-03..04, edited-06..08 |
| FM: Scan | single-fm-Scan-a, single-fm-Scan-b, sweep-windows-001..051 | random-01..24, edited-03..04, edited-06..08 |
| GPS Roaming: OnOff | single-gpsroam-OnOff-a, single-gpsroam-OnOff-b, sweep-windows-001..051 | random-01..24, edited-01, edited-03, edited-05, edited-08 |
| GPS Roaming: Zone | single-gpsroam-Zone-a, single-gpsroam-Zone-b, sweep-windows-001..051 | random-01..24, edited-01, edited-03, edited-05, edited-08 |
| GPS Roaming: Radius | single-gpsroam-Radius-a, single-gpsroam-Radius-b, number-gpsroam-Radius-high, number-gpsroam-Radius-low | random-01..24, edited-01, edited-03, edited-05, edited-08 |
| GPS Roaming: Latitude Degree | single-gpsroam-Latitude_Degree-a, single-gpsroam-Latitude_Degree-b, sweep-long-001..256 | random-01..24, edited-01, edited-03, edited-05, edited-08 |
| GPS Roaming: Latitude Minute | single-gpsroam-Latitude_Minute-a, single-gpsroam-Latitude_Minute-b, number-gpsroam-Latitude_Minute-high, number-gpsroam-Latitude_Minute-low | random-01..24, edited-01, edited-03, edited-05, edited-08 |
| GPS Roaming: North or South | single-gpsroam-North_or_South-a, single-gpsroam-North_or_South-b, sweep-windows-001..051 | random-01..24, edited-01, edited-03, edited-05, edited-08 |
| GPS Roaming: Longtitude Degree | single-gpsroam-Longtitude_Degree-a, single-gpsroam-Longtitude_Degree-b, sweep-long-001..256 | random-01..24, edited-01, edited-03, edited-05, edited-08 |
| GPS Roaming: Longtitude Minute | single-gpsroam-Longtitude_Minute-a, single-gpsroam-Longtitude_Minute-b, number-gpsroam-Longtitude_Minute-high, number-gpsroam-Longtitude_Minute-low | random-01..24, edited-01, edited-03, edited-05, edited-08 |
| GPS Roaming: East or West | single-gpsroam-East_or_West-a, single-gpsroam-East_or_West-b, sweep-windows-001..051 | random-01..24, edited-01, edited-03, edited-05, edited-08 |
| GPS Roaming, tab ddd.ddddd: Latitude Degree | single-gpsdeg-Latitude_Degree-a, single-gpsdeg-Latitude_Degree-b, number-gpsdeg-Latitude_Degree-high, number-gpsdeg-Latitude_Degree-low | random-01..24, edited-01..02, edited-09..10 |
| GPS Roaming, tab ddd.ddddd: North or South | single-gpsdeg-North_or_South-a, single-gpsdeg-North_or_South-b, sweep-windows-001..051 | random-01..24, edited-01..02, edited-09..10 |
| GPS Roaming, tab ddd.ddddd: Longtitude Degree | single-gpsdeg-Longtitude_Degree-a, single-gpsdeg-Longtitude_Degree-b, number-gpsdeg-Longtitude_Degree-high, number-gpsdeg-Longtitude_Degree-low | random-01..24, edited-01..02, edited-09..10 |
| GPS Roaming, tab ddd.ddddd: East or West | single-gpsdeg-East_or_West-a, single-gpsdeg-East_or_West-b, sweep-windows-001..051 | random-01..24, edited-01..02, edited-09..10 |
| Radio ID List: Radio ID | single-radioid-Radio_ID-a, single-radioid-Radio_ID-b, number-radioid-Radio_ID-high, number-radioid-Radio_ID-low | random-01..24, edited-03, edited-09, edited-11..12 |
| Radio ID List: Radio ID Name | single-radioid-Radio_ID_Name-a, single-radioid-Radio_ID_Name-b, text-radioid-Radio_ID_Name-accents, text-radioid-Radio_ID_Name-cyrillic, text-radioid-Radio_ID_Name-empty, text-radioid-Radio_ID_Name-full and 6 more | random-01..24, edited-03, edited-09, edited-11..12 |
| Contact/Talk Groups: Name | single-contact-Name-a, single-contact-Name-b, pair-39-a-then-b, pair-39-ab, pair-39-b, pair-39-ba and 10 more | random-01..24, edited-01..02, edited-05..09, edited-12 |
| Contact/Talk Groups: Call Type | single-contact-Call_Type-a, single-contact-Call_Type-b, pair-39-a, pair-39-a-then-b, pair-39-ab, pair-39-ba and 1 more | random-01..24, edited-01..02, edited-05..09, edited-12 |
| Contact/Talk Groups: TG/DMR ID | single-contact-TG_DMR_ID-a, single-contact-TG_DMR_ID-b, number-contact-TG_DMR_ID-high, number-contact-TG_DMR_ID-low | random-01..24, edited-01..02, edited-05..09, edited-12 |
| Contact/Talk Groups: Call Alert | single-contact-Call_Alert-a, single-contact-Call_Alert-b, sweep-windows-001..051 | random-01..24, edited-01..02, edited-05..09, edited-12 |
| Prefabricated SMS: Content | single-sms-Content-a, single-sms-Content-b, text-sms-Content-accents, text-sms-Content-cyrillic, text-sms-Content-empty, text-sms-Content-full and 6 more | random-01..24, edited-02..03, edited-08..09 |
| Encryption Code: Encryption Id | single-code-Encryption_Id-a, single-code-Encryption_Id-b, number-code-Encryption_Id-short | random-01..24, edited-01, edited-10 |
| Encryption Code: Encryption Key | single-code-Encryption_Key-a, single-code-Encryption_Key-b, number-code-Encryption_Key-short | random-01..24, edited-01, edited-10 |
| AES Encryption Code: Encryption Id | single-aes-Encryption_Id-a, single-aes-Encryption_Id-b, number-aes-Encryption_Id-high, number-aes-Encryption_Id-low | random-01..24, edited-03..05, edited-07, edited-11 |
| AES Encryption Code: Encryption Key | single-aes-Encryption_Key-a, single-aes-Encryption_Key-b, number-aes-Encryption_Key-short | random-01..24, edited-03..05, edited-07, edited-11 |
| ARC4 Encryption Code: No. | single-arc4-No-a, single-arc4-No-b, number-arc4-No-high, number-arc4-No-low | random-01..24, edited-05..06, edited-08, edited-10 |
| ARC4 Encryption Code: Encryption ID | single-arc4-Encryption_ID-a, single-arc4-Encryption_ID-b, number-arc4-Encryption_ID-short | random-01..24, edited-05..06, edited-08, edited-10 |
| Digital Contact List 1: Name | single-digital-Name-a, single-digital-Name-b, text-digital-Name-accents, text-digital-Name-cyrillic, text-digital-Name-empty, text-digital-Name-full and 6 more | random-01..24, edited-02, edited-06, edited-08, edited-10 |
| Digital Contact List 1: Call Type | single-digital-Call_Type-a, single-digital-Call_Type-b, sweep-windows-001..051 | random-01..24, edited-02, edited-06, edited-08, edited-10 |
| Digital Contact List 1: TG/DMR ID | single-digital-TG_DMR_ID-a, single-digital-TG_DMR_ID-b, number-digital-TG_DMR_ID-high, number-digital-TG_DMR_ID-low | random-01..24, edited-02, edited-06, edited-08, edited-10 |
| Digital Contact List 1: Call Alert | single-digital-Call_Alert-a, single-digital-Call_Alert-b, sweep-windows-001..051 | random-01..24, edited-02, edited-06, edited-08, edited-10 |
| Digital Contact List 1: City | single-digital-City-a, single-digital-City-b, text-digital-City-accents, text-digital-City-cyrillic, text-digital-City-empty, text-digital-City-full and 5 more | random-01..24, edited-02, edited-06, edited-08, edited-10 |
| Digital Contact List 1: Repeater Number | single-digital-Repeater_Number-a, single-digital-Repeater_Number-b, number-digital-Repeater_Number-short | random-01..24, edited-02, edited-06, edited-08, edited-10 |
| Digital Contact List 1: State/Prov | single-digital-State_Prov-a, single-digital-State_Prov-b, text-digital-State_Prov-accents, text-digital-State_Prov-cyrillic, text-digital-State_Prov-empty, text-digital-State_Prov-full and 5 more | random-01..24, edited-02, edited-06, edited-08, edited-10 |
| Digital Contact List 1: Country | single-digital-Country-a, single-digital-Country-b, text-digital-Country-accents, text-digital-Country-cyrillic, text-digital-Country-empty, text-digital-Country-full and 5 more | random-01..24, edited-02, edited-06, edited-08, edited-10 |
| Digital Contact List 1: Remarks | single-digital-Remarks-a, single-digital-Remarks-b, text-digital-Remarks-accents, text-digital-Remarks-cyrillic, text-digital-Remarks-empty, text-digital-Remarks-full and 5 more | random-01..24, edited-02, edited-06, edited-08, edited-10 |
| Talk Alias Settings: Alias Display Priority | single-alias-Alias_Display_Priority-a, single-alias-Alias_Display_Priority-b, sweep-windows-001..051 | random-01..24 |
| Talk Alias Settings: Alias Data Format | single-alias-Alias_Data_Format-a, single-alias-Alias_Data_Format-b, sweep-windows-001..051 | random-01..24 |
| Analog Address Book: Number | single-book-Number-a, single-book-Number-b, number-book-Number-short | random-01..24, edited-01..02, edited-07..08, edited-11..12 |
| Analog Address Book: Name | single-book-Name-a, single-book-Name-b, text-book-Name-accents, text-book-Name-cyrillic, text-book-Name-empty, text-book-Name-full and 6 more | random-01..24, edited-01..02, edited-07..08, edited-11..12 |
| DTMF Setting: DTMF Transmitting Time | single-dtmf-DTMF_Transmitting_Time-a, single-dtmf-DTMF_Transmitting_Time-b, sweep-windows-001..051 | random-01..24, edited-02, edited-05..06, edited-08 |
| DTMF Setting: DTMF Self ID | single-dtmf-DTMF_Self_ID-a, single-dtmf-DTMF_Self_ID-b, number-dtmf-DTMF_Self_ID-short | random-01..24, edited-02, edited-05..06, edited-08 |
| DTMF Setting: DTMF Interval Character | single-dtmf-DTMF_Interval_Character-a, single-dtmf-DTMF_Interval_Character-b, sweep-windows-001..051 | random-01..24, edited-02, edited-05..06, edited-08 |
| DTMF Setting: Group Code | single-dtmf-Group_Code-a, single-dtmf-Group_Code-b, sweep-windows-001..051 | random-01..24, edited-02, edited-05..06, edited-08 |
| DTMF Setting: Decoding Response | single-dtmf-Decoding_Response-a, single-dtmf-Decoding_Response-b, sweep-windows-001..051 | random-01..24, edited-02, edited-05..06, edited-08 |
| DTMF Setting: First Digit Time[ms] | single-dtmf-First_Digit_Time_ms-a, single-dtmf-First_Digit_Time_ms-b, sweep-long-001..256 | random-01..24, edited-02, edited-05..06, edited-08 |
| DTMF Setting: Pretime[ms] | single-dtmf-Pretime_ms-a, single-dtmf-Pretime_ms-b, sweep-long-001..256 | random-01..24, edited-02, edited-05..06, edited-08 |
| DTMF Setting: Auto Reset Time[s] | single-dtmf-Auto_Reset_Time_s-a, single-dtmf-Auto_Reset_Time_s-b, single-dtmf-PTT_ID_Pause_Time_s-a, single-dtmf-PTT_ID_Pause_Time_s-b, needed-dtmf-32..33, sweep-long-001..256 and 1 more | random-01..24, edited-02, edited-05..06, edited-08 |
| DTMF Setting: Time-Lapse After Encode[ms] | single-dtmf-Time_Lapse_After_Encode_ms-a, single-dtmf-Time_Lapse_After_Encode_ms-b, sweep-long-001..256 | random-01..24, edited-02, edited-05..06, edited-08 |
| DTMF Setting: PTT ID Pause Time[s] | single-dtmf-PTT_ID_Pause_Time_s-a, single-dtmf-PTT_ID_Pause_Time_s-b, sweep-pause-001..247 | random-01..24, edited-02, edited-05..06, edited-08 |
| DTMF Setting: D Code Pause | single-dtmf-D_Code_Pause-a, single-dtmf-D_Code_Pause-b, sweep-windows-001..051 | random-01..24, edited-02, edited-05..06, edited-08 |
| DTMF Setting: M1 | single-dtmf-M1-a, single-dtmf-M1-b, number-dtmf-M1-short | random-01..24, edited-02, edited-05..06, edited-08 |
| DTMF Setting: M2 | single-dtmf-M2-a, single-dtmf-M2-b, number-dtmf-M2-short | random-01..24, edited-02, edited-05..06, edited-08 |
| DTMF Setting: M3 | single-dtmf-M3-a, single-dtmf-M3-b, number-dtmf-M3-short | random-01..24, edited-02, edited-05..06, edited-08 |
| DTMF Setting: M4 | single-dtmf-M4-a, single-dtmf-M4-b, number-dtmf-M4-short | random-01..24, edited-02, edited-05..06, edited-08 |
| DTMF Setting: M5 | single-dtmf-M5-a, single-dtmf-M5-b, number-dtmf-M5-short | random-01..24, edited-02, edited-05..06, edited-08 |
| DTMF Setting: M6 | single-dtmf-M6-a, single-dtmf-M6-b, number-dtmf-M6-short | random-01..24, edited-02, edited-05..06, edited-08 |
| DTMF Setting: M7 | single-dtmf-M7-a, single-dtmf-M7-b, number-dtmf-M7-short | random-01..24, edited-02, edited-05..06, edited-08 |
| DTMF Setting: M8 | single-dtmf-M8-a, single-dtmf-M8-b, number-dtmf-M8-short | random-01..24, edited-02, edited-05..06, edited-08 |
| DTMF Setting: M9 | single-dtmf-M9-a, single-dtmf-M9-b, number-dtmf-M9-short | random-01..24, edited-02, edited-05..06, edited-08 |
| DTMF Setting: M10 | single-dtmf-M10-a, single-dtmf-M10-b, number-dtmf-M10-short | random-01..24, edited-02, edited-05..06, edited-08 |
| DTMF Setting: M11 | single-dtmf-M11-a, single-dtmf-M11-b, number-dtmf-M11-short | random-01..24, edited-02, edited-05..06, edited-08 |
| DTMF Setting: M12 | single-dtmf-M12-a, single-dtmf-M12-b, number-dtmf-M12-short | random-01..24, edited-02, edited-05..06, edited-08 |
| DTMF Setting: M13 | single-dtmf-M13-a, single-dtmf-M13-b, number-dtmf-M13-short | random-01..24, edited-02, edited-05..06, edited-08 |
| DTMF Setting: M14 | single-dtmf-M14-a, single-dtmf-M14-b, number-dtmf-M14-short | random-01..24, edited-02, edited-05..06, edited-08 |
| DTMF Setting: M15 | single-dtmf-M15-a, single-dtmf-M15-b, number-dtmf-M15-short | random-01..24, edited-02, edited-05..06, edited-08 |
| DTMF Setting: M16 | single-dtmf-M16-a, single-dtmf-M16-b, number-dtmf-M16-short | random-01..24, edited-02, edited-05..06, edited-08 |
| DTMF Setting: Side Tone | single-dtmf-Side_Tone-a, single-dtmf-Side_Tone-b | random-01..24, edited-02, edited-05..06, edited-08 |
| DTMF Setting: PTT ID | single-dtmf-PTT_ID-a, single-dtmf-PTT_ID-b | random-01..24, edited-02, edited-05..06, edited-08 |
| DTMF Setting: PTT ID Starting(BOT) | single-dtmf-PTT_ID_Starting_BOT-a, single-dtmf-PTT_ID_Starting_BOT-b, number-dtmf-PTT_ID_Starting_BOT-short | random-01..24, edited-02, edited-05..06, edited-08 |
| DTMF Setting: PTT ID Ending(EOT) | single-dtmf-PTT_ID_Ending_EOT-a, single-dtmf-PTT_ID_Ending_EOT-b, number-dtmf-PTT_ID_Ending_EOT-short | random-01..24, edited-02, edited-05..06, edited-08 |
| DTMF Setting: Remotely Kill | single-dtmf-Remotely_Kill-a, single-dtmf-Remotely_Kill-b, number-dtmf-Remotely_Kill-short | random-01..24, edited-02, edited-05..06, edited-08 |
| DTMF Setting: Remotely Stun | single-dtmf-Remotely_Stun-a, single-dtmf-Remotely_Stun-b, number-dtmf-Remotely_Stun-short | random-01..24, edited-02, edited-05..06, edited-08 |
| 2Tone Setting: 1st Tone Duration[s] | single-2tone-1st_Tone_Duration_s-a, single-2tone-1st_Tone_Duration_s-b, sweep-long-001..256 | random-01..24, edited-05 |
| 2Tone Setting: 2nd Tone Duration[s] | single-2tone-2nd_Tone_Duration_s-a, single-2tone-2nd_Tone_Duration_s-b, sweep-long-001..256 | random-01..24, edited-05 |
| 2Tone Setting: Long Tone Duration[s] | single-2tone-Long_Tone_Duration_s-a, single-2tone-Long_Tone_Duration_s-b, sweep-long-001..256 | random-01..24, edited-05 |
| 2Tone Setting: Gap Time[ms] | single-2tone-Gap_Time_ms-a, single-2tone-Gap_Time_ms-b, sweep-windows-001..051 | random-01..24, edited-05 |
| 2Tone Setting: Auto Reset Time[s] | single-2tone-Auto_Reset_Time_s-a, single-2tone-Auto_Reset_Time_s-b, sweep-long-001..256 | random-01..24, edited-05 |
| 2Tone Setting: Side Tone | single-2tone-Side_Tone-a, single-2tone-Side_Tone-b | random-01..24, edited-05 |
| 5Tone Setting: Information ID NO. | single-5tone-Information_Function_Option-a, single-5tone-Information_ID_NO-a, single-5tone-Information_ID_NO-b, cell-5tone-information-two, cell-5tone-wake-up, cell-5tone-information-1..3 and 4 more | random-01..24, edited-05..06 |
| 5Tone Setting: Self ID | single-5tone-Self_ID-a, single-5tone-Self_ID-b, number-5tone-Self_ID-short | random-01..24, edited-05..06 |
| 5Tone Setting: Decode Standard | single-5tone-Decode_Standard-a, single-5tone-Decode_Standard-b, sweep-windows-001..051 | random-01..24, edited-05..06 |
| 5Tone Setting: Decoding Response | single-5tone-Decoding_Response-a, single-5tone-Decoding_Response-b, sweep-windows-001..051 | random-01..24, edited-05..06 |
| 5Tone Setting: Time Of Decode Tone[ms] | single-5tone-Time_Of_Decode_Tone_ms-a, single-5tone-Time_Of_Decode_Tone_ms-b, sweep-long-001..256 | random-01..24, edited-05..06 |
| 5Tone Setting: Decode Time[ms] | single-5tone-Decode_Time_ms-a, single-5tone-Decode_Time_ms-b, sweep-long-001..256 | random-01..24, edited-05..06 |
| 5Tone Setting: Pretime[ms] | single-5tone-Pretime_ms-a, single-5tone-Pretime_ms-b, sweep-long-001..256 | random-01..24, edited-05..06 |
| 5Tone Setting: Auto Reset Time[s] | single-5tone-Auto_Reset_Time_s-a, single-5tone-Auto_Reset_Time_s-b, single-5tone-PTT_ID_Pause_Time_s-a, single-5tone-PTT_ID_Pause_Time_s-b, needed-5tone-34..35, sweep-long-001..256 and 1 more | random-01..24, edited-05..06 |
| 5Tone Setting: Time-Lapse After Encode[ms] | single-5tone-Time_Lapse_After_Encode_ms-a, single-5tone-Time_Lapse_After_Encode_ms-b, sweep-long-001..256 | random-01..24, edited-05..06 |
| 5Tone Setting: PTT ID Pause Time[s] | single-5tone-PTT_ID_Pause_Time_s-a, single-5tone-PTT_ID_Pause_Time_s-b, sweep-pause-001..247 | random-01..24, edited-05..06 |
| 5Tone Setting: Information Function Option | single-5tone-Information_Function_Name-a, single-5tone-Information_Function_Name-b, single-5tone-Information_Function_Option-a, single-5tone-Information_Function_Option-b, cell-5tone-information-two, cell-5tone-wake-up and 14 more | random-01..24, edited-05..06 |
| 5Tone Setting: Information Decoding Response | single-5tone-Information_Decoding_Response-a, single-5tone-Information_Decoding_Response-b, sweep-needed-1-001..008 | random-01..24, edited-05..06 |
| 5Tone Setting: Information ID | single-5tone-Information_Decoding_Response-a, single-5tone-Information_Decoding_Response-b, single-5tone-Information_Function_Name-a, single-5tone-Information_Function_Name-b, single-5tone-Information_Function_Option-a, single-5tone-Information_Function_Option-b and 19 more | random-01..24, edited-05..06 |
| 5Tone Setting: Information Function Name | single-5tone-Information_Function_Name-a, single-5tone-Information_Function_Name-b, cell-5tone-information-two, text-5tone-Information_Function_Name-accents, text-5tone-Information_Function_Name-cyrillic, text-5tone-Information_Function_Name-empty and 9 more | random-01, random-03..08, random-10..13, random-15..21, random-23..24, edited-05..06 |
| 5Tone Setting: 5TONE Dec Units 1 | single-5tone-5TONE_Dec_Units_1-a, single-5tone-5TONE_Dec_Units_1-b | random-01..24, edited-05..06 |
| 5Tone Setting: 5TONE Dec Units 2 | single-5tone-5TONE_Dec_Units_2-a, single-5tone-5TONE_Dec_Units_2-b | random-01..24, edited-05..06 |
| 5Tone Setting: 5TONE Dec Units 3 | single-5tone-5TONE_Dec_Units_3-a, single-5tone-5TONE_Dec_Units_3-b | random-01..24, edited-05..06 |
| 5Tone Setting: 5TONE Dec Units 4 | single-5tone-5TONE_Dec_Units_4-a, single-5tone-5TONE_Dec_Units_4-b | random-01..24, edited-05..06 |
| 5Tone Setting: 5TONE Dec Units 5 | single-5tone-5TONE_Dec_Units_5-a, single-5tone-5TONE_Dec_Units_5-b | random-01..24, edited-05..06 |
| 5Tone Setting: 5TONE Dec Units 6 | single-5tone-5TONE_Dec_Units_6-a, single-5tone-5TONE_Dec_Units_6-b | random-01..24, edited-05..06 |
| 5Tone Setting: 5TONE Dec Units 7 | single-5tone-5TONE_Dec_Units_7-a, single-5tone-5TONE_Dec_Units_7-b | random-01..24, edited-05..06 |
| 5Tone Setting: Disp AnyId | single-5tone-Disp_AnyId-a, single-5tone-Disp_AnyId-b | random-01..24, edited-05..06 |
| 5Tone Setting: First Tone Length[ms] | single-5tone-First_Tone_Length_ms-a, single-5tone-First_Tone_Length_ms-b, sweep-long-001..256 | random-01..24, edited-05..06 |
| 5Tone Setting: Stop Code | single-5tone-Stop_Code-a, single-5tone-Stop_Code-b, single-5tone-Stop_Time_Length_ms-a, single-5tone-Stop_Time_Length_ms-b, pair-38-a, pair-38-a-then-b and 5 more | random-01..24, edited-05..06 |
| 5Tone Setting: Stop Time Length[ms] | single-5tone-Stop_Time_Length_ms-a, single-5tone-Stop_Time_Length_ms-b, sweep-long-001..256 | random-01..24, edited-05..06 |
| 5Tone Setting: First Tone Length After Stop[ms] | single-5tone-First_Tone_Length_After_Stop_ms-a, single-5tone-First_Tone_Length_After_Stop_ms-b, pair-38-a-then-b, pair-38-ab, pair-38-b, pair-38-ba and 1 more | random-01..24, edited-05..06 |
| 5Tone Setting: Side Tone | single-5tone-Side_Tone-a, single-5tone-Side_Tone-b | random-01..24, edited-05..06 |
| 5Tone Setting: BOT Encode ID | single-5tone-BOT_Encode_ID-a, single-5tone-BOT_Encode_ID-b, single-5tone-BOT_Standard-a, single-5tone-BOT_Standard-b, single-5tone-BOT_Time_Of_Tone_ms-a, single-5tone-BOT_Time_Of_Tone_ms-b and 4 more | random-01..24, edited-05..06 |
| 5Tone Setting: EOT Encode ID | single-5tone-EOT_Encode_ID-a, single-5tone-EOT_Encode_ID-b, single-5tone-EOT_Standard-a, single-5tone-EOT_Standard-b, single-5tone-EOT_Time_Of_Tone_ms-a, single-5tone-EOT_Time_Of_Tone_ms-b and 4 more | random-01..24, edited-05..06 |
| 5Tone Setting: BOT Standard | single-5tone-BOT_Standard-a, single-5tone-BOT_Standard-b, sweep-needed-2-001..015 | random-01..24, edited-05..06 |
| 5Tone Setting: BOT Time Of Tone[ms] | single-5tone-BOT_Time_Of_Tone_ms-a, single-5tone-BOT_Time_Of_Tone_ms-b, sweep-long-001..256 | random-01..24, edited-05..06 |
| 5Tone Setting: EOT Standard | single-5tone-EOT_Standard-a, single-5tone-EOT_Standard-b, sweep-needed-3-001..015 | random-01..24, edited-05..06 |
| 5Tone Setting: EOT Time Of Tone[ms] | single-5tone-EOT_Time_Of_Tone_ms-a, single-5tone-EOT_Time_Of_Tone_ms-b, sweep-long-001..256 | random-01..24, edited-05..06 |
| APRS: Manual TX Interval[s] | single-aprs-Manual_TX_Interval_s-a, single-aprs-Manual_TX_Interval_s-b, sweep-long-001..256 | random-01..24, edited-09..10, edited-12 |
| APRS: APRS Auto TX Interval[s] | single-aprs-APRS_Auto_TX_Interval_s-a, single-aprs-APRS_Auto_TX_Interval_s-b, sweep-long-001..256 | random-01..24, edited-09..10, edited-12 |
| APRS: Support For Roaming | single-aprs-Support_For_Roaming-a, single-aprs-Support_For_Roaming-b, sweep-windows-001..051 | random-01..24, edited-09..10, edited-12 |
| APRS: Fixed Location Beacon | single-aprs-East_or_West_Hemisphere-a, single-aprs-East_or_West_Hemisphere-b, single-aprs-Fixed_Location_Beacon-a, single-aprs-Fixed_Location_Beacon-b, single-aprs-Latitude-a, single-aprs-Latitude-b and 11 more | random-01..24, edited-09..10, edited-12 |
| APRS: Aprs Alt Data unit | single-aprs-Aprs_Alt_Data_unit-a, single-aprs-Aprs_Alt_Data_unit-b, pair-36-a, pair-36-a-then-b, pair-36-ab, pair-36-ba and 1 more | random-01..24, edited-09..10, edited-12 |
| APRS: AprsDisTime | single-aprs-AprsDisTime-a, single-aprs-AprsDisTime-b, sweep-windows-001..051 | random-01..24, edited-09..10, edited-12 |
| APRS: APRS TX Tone | single-aprs-APRS_TX_Tone-a, single-aprs-APRS_TX_Tone-b, sweep-windows-001..051 | random-01..24, edited-09..10, edited-12 |
| APRS: TOCALL | single-aprs-TOCALL-a, single-aprs-TOCALL-b, number-aprs-TOCALL-short | random-01..24, edited-09..10, edited-12 |
| APRS: TOCALL SSID | single-aprs-TOCALL_SSID-a, single-aprs-TOCALL_SSID-b, sweep-windows-001..051 | random-01..24, edited-09..10, edited-12 |
| APRS: Your Call Sign | single-aprs-Your_Call_Sign-a, single-aprs-Your_Call_Sign-b, number-aprs-Your_Call_Sign-short | random-01..24, edited-09..10, edited-12 |
| APRS: Your SSID | single-aprs-Your_SSID-a, single-aprs-Your_SSID-b, sweep-windows-001..051 | random-01..24, edited-09..10, edited-12 |
| APRS: APRS Symbol Table | single-aprs-APRS_Symbol_Table-a, single-aprs-APRS_Symbol_Table-b, number-aprs-APRS_Symbol_Table-short | random-01..24, edited-09..10, edited-12 |
| APRS: APRS Map Icon | single-aprs-APRS_Map_Icon-a, single-aprs-APRS_Map_Icon-b, number-aprs-APRS_Map_Icon-short | random-01..24, edited-09..10, edited-12 |
| APRS: Digipeater Path | single-aprs-Digipeater_Path-a, single-aprs-Digipeater_Path-b, text-aprs-Digipeater_Path-accents, text-aprs-Digipeater_Path-cyrillic, text-aprs-Digipeater_Path-empty, text-aprs-Digipeater_Path-full and 5 more | random-01..24, edited-09..10, edited-12 |
| APRS: Enter Your Sending Text | single-aprs-Enter_Your_Sending_Text-a, single-aprs-Enter_Your_Sending_Text-b, text-aprs-Enter_Your_Sending_Text-accents, text-aprs-Enter_Your_Sending_Text-cyrillic, text-aprs-Enter_Your_Sending_Text-empty, text-aprs-Enter_Your_Sending_Text-full and 5 more | random-01..24, edited-09..10, edited-12 |
| APRS: Aprs Alt Data | single-aprs-Aprs_Alt_Data-a, single-aprs-Aprs_Alt_Data-b, number-aprs-Aprs_Alt_Data-high, number-aprs-Aprs_Alt_Data-low, pair-36-a-then-b, pair-36-ab and 2 more | random-01..24, edited-09..10, edited-12 |
| APRS: Latitude | single-aprs-Latitude-a, single-aprs-Latitude-b | random-01..24, edited-09..10, edited-12 |
| APRS: North or South | single-aprs-North_or_South-a, single-aprs-North_or_South-b, pair-33-a-then-b, pair-33-ab, pair-33-b, pair-33-ba and 1 more | random-01..24, edited-09..10, edited-12 |
| APRS: Longitude | single-aprs-Longitude-a, single-aprs-Longitude-b | random-01..24, edited-09..10, edited-12 |
| APRS: East or West Hemisphere | single-aprs-East_or_West_Hemisphere-a, single-aprs-East_or_West_Hemisphere-b, sweep-needed-1-001..008 | random-01..24, edited-09..10, edited-12 |
| APRS: Report Channel 1 | single-aprs-Report_Channel_1-a, single-aprs-Report_Channel_1-b | random-01..24, edited-09..10, edited-12 |
| APRS: Report Channel 2 | single-aprs-Report_Channel_2-a, single-aprs-Report_Channel_2-b | random-01..24, edited-09..10, edited-12 |
| APRS: Report Channel 3 | single-aprs-Report_Channel_3-a, single-aprs-Report_Channel_3-b | random-01..24, edited-09..10, edited-12 |
| APRS: Report Channel 4 | single-aprs-Report_Channel_4-a, single-aprs-Report_Channel_4-b | random-01..24, edited-09..10, edited-12 |
| APRS: Report Channel 5 | single-aprs-Report_Channel_5-a, single-aprs-Report_Channel_5-b | random-01..24, edited-09..10, edited-12 |
| APRS: Report Channel 6 | single-aprs-Report_Channel_6-a, single-aprs-Report_Channel_6-b | random-01..24, edited-09..10, edited-12 |
| APRS: Report Channel 7 | single-aprs-Report_Channel_7-a, single-aprs-Report_Channel_7-b | random-01..24, edited-09..10, edited-12 |
| APRS: Report Channel 8 | single-aprs-Report_Channel_8-a, single-aprs-Report_Channel_8-b | random-01..24, edited-09..10, edited-12 |
| APRS: Report Slot 1 | single-aprs-Report_Slot_1-a, single-aprs-Report_Slot_1-b, sweep-windows-001..051 | random-01..24, edited-09..10, edited-12 |
| APRS: Report Slot 2 | single-aprs-Report_Slot_2-a, single-aprs-Report_Slot_2-b, sweep-windows-001..051 | random-01..24, edited-09..10, edited-12 |
| APRS: Report Slot 3 | single-aprs-Report_Slot_3-a, single-aprs-Report_Slot_3-b, sweep-windows-001..051 | random-01..24, edited-09..10, edited-12 |
| APRS: Report Slot 4 | single-aprs-Report_Slot_4-a, single-aprs-Report_Slot_4-b, sweep-windows-001..051 | random-01..24, edited-09..10, edited-12 |
| APRS: Report Slot 5 | single-aprs-Report_Slot_5-a, single-aprs-Report_Slot_5-b, sweep-windows-001..051 | random-01..24, edited-09..10, edited-12 |
| APRS: Report Slot 6 | single-aprs-Report_Slot_6-a, single-aprs-Report_Slot_6-b, sweep-windows-001..051 | random-01..24, edited-09..10, edited-12 |
| APRS: Report Slot 7 | single-aprs-Report_Slot_7-a, single-aprs-Report_Slot_7-b, sweep-windows-001..051 | random-01..24, edited-09..10, edited-12 |
| APRS: Report Slot 8 | single-aprs-Report_Slot_8-a, single-aprs-Report_Slot_8-b, sweep-windows-001..051 | random-01..24, edited-09..10, edited-12 |
| APRS: APRS TG 1 | single-aprs-APRS_TG_1-a, single-aprs-APRS_TG_1-b, number-aprs-APRS_TG_1-high, number-aprs-APRS_TG_1-low | random-01..24, edited-09..10, edited-12 |
| APRS: APRS TG 2 | single-aprs-APRS_TG_2-a, single-aprs-APRS_TG_2-b, number-aprs-APRS_TG_2-high, number-aprs-APRS_TG_2-low | random-01..24, edited-09..10, edited-12 |
| APRS: APRS TG 3 | single-aprs-APRS_TG_3-a, single-aprs-APRS_TG_3-b, number-aprs-APRS_TG_3-high, number-aprs-APRS_TG_3-low | random-01..24, edited-09..10, edited-12 |
| APRS: APRS TG 4 | single-aprs-APRS_TG_4-a, single-aprs-APRS_TG_4-b, number-aprs-APRS_TG_4-high, number-aprs-APRS_TG_4-low | random-01..24, edited-09..10, edited-12 |
| APRS: APRS TG 5 | single-aprs-APRS_TG_5-a, single-aprs-APRS_TG_5-b, number-aprs-APRS_TG_5-high, number-aprs-APRS_TG_5-low | random-01..24, edited-09..10, edited-12 |
| APRS: APRS TG 6 | single-aprs-APRS_TG_6-a, single-aprs-APRS_TG_6-b, number-aprs-APRS_TG_6-high, number-aprs-APRS_TG_6-low | random-01..24, edited-09..10, edited-12 |
| APRS: APRS TG 7 | single-aprs-APRS_TG_7-a, single-aprs-APRS_TG_7-b, number-aprs-APRS_TG_7-high, number-aprs-APRS_TG_7-low | random-01..24, edited-09..10, edited-12 |
| APRS: APRS TG 8 | single-aprs-APRS_TG_8-a, single-aprs-APRS_TG_8-b, number-aprs-APRS_TG_8-high, number-aprs-APRS_TG_8-low | random-01..24, edited-09..10, edited-12 |
| APRS: Call Type 1 | single-aprs-Call_Type_1-a, single-aprs-Call_Type_1-b, sweep-windows-001..051 | random-01..24, edited-09..10, edited-12 |
| APRS: Call Type 2 | single-aprs-Call_Type_2-a, single-aprs-Call_Type_2-b, sweep-windows-001..051 | random-01..24, edited-09..10, edited-12 |
| APRS: Call Type 3 | single-aprs-Call_Type_3-a, single-aprs-Call_Type_3-b, sweep-windows-001..051 | random-01..24, edited-09..10, edited-12 |
| APRS: Call Type 4 | single-aprs-Call_Type_4-a, single-aprs-Call_Type_4-b, sweep-windows-001..051 | random-01..24, edited-09..10, edited-12 |
| APRS: Call Type 5 | single-aprs-Call_Type_5-a, single-aprs-Call_Type_5-b, sweep-windows-001..051 | random-01..24, edited-09..10, edited-12 |
| APRS: Call Type 6 | single-aprs-Call_Type_6-a, single-aprs-Call_Type_6-b, sweep-windows-001..051 | random-01..24, edited-09..10, edited-12 |
| APRS: Call Type 7 | single-aprs-Call_Type_7-a, single-aprs-Call_Type_7-b, sweep-windows-001..051 | random-01..24, edited-09..10, edited-12 |
| APRS: Call Type 8 | single-aprs-Call_Type_8-a, single-aprs-Call_Type_8-b, sweep-windows-001..051 | random-01..24, edited-09..10, edited-12 |
| APRS: Repeater Activation Delay[ms] | single-aprs-Repeater_Activation_Delay_ms-a, single-aprs-Repeater_Activation_Delay_ms-b, sweep-windows-001..051 | random-01..24, edited-09..10, edited-12 |
| APRS: Transmission Frequency2[MHz] | single-aprs-Transmission_Frequency2_MHz-a, single-aprs-Transmission_Frequency2_MHz-b, number-aprs-Transmission_Frequency2_MHz-high, number-aprs-Transmission_Frequency2_MHz-low | random-01..24, edited-09..10, edited-12 |
| APRS: Transmission Frequency5[MHz] | single-aprs-Transmission_Frequency5_MHz-a, single-aprs-Transmission_Frequency5_MHz-b, number-aprs-Transmission_Frequency5_MHz-high, number-aprs-Transmission_Frequency5_MHz-low | random-01..24, edited-09..10, edited-12 |
| APRS: Transmission Frequency8[MHz] | single-aprs-Transmission_Frequency8_MHz-a, single-aprs-Transmission_Frequency8_MHz-b, number-aprs-Transmission_Frequency8_MHz-high, number-aprs-Transmission_Frequency8_MHz-low | random-01..24, edited-09..10, edited-12 |
| APRS: Transmission Frequency3[MHz] | single-aprs-Transmission_Frequency3_MHz-a, single-aprs-Transmission_Frequency3_MHz-b, number-aprs-Transmission_Frequency3_MHz-high, number-aprs-Transmission_Frequency3_MHz-low | random-01..24, edited-09..10, edited-12 |
| APRS: Transmission Frequency6[MHz] | single-aprs-Transmission_Frequency6_MHz-a, single-aprs-Transmission_Frequency6_MHz-b, number-aprs-Transmission_Frequency6_MHz-high, number-aprs-Transmission_Frequency6_MHz-low | random-01..24, edited-09..10, edited-12 |
| APRS: PASS ALL | single-aprs-PASS_ALL-a, single-aprs-PASS_ALL-b, sweep-windows-001..051 | random-01..24, edited-09..10, edited-12 |
| APRS: Transmission Frequency1[MHz] | single-aprs-Transmission_Frequency1_MHz-a, single-aprs-Transmission_Frequency1_MHz-b, number-aprs-Transmission_Frequency1_MHz-high, number-aprs-Transmission_Frequency1_MHz-low | random-01..24, edited-09..10, edited-12 |
| APRS: Transmission Frequency4[MHz] | single-aprs-Transmission_Frequency4_MHz-a, single-aprs-Transmission_Frequency4_MHz-b, number-aprs-Transmission_Frequency4_MHz-high, number-aprs-Transmission_Frequency4_MHz-low | random-01..24, edited-09..10, edited-12 |
| APRS: Transmission Frequency7[MHz] | single-aprs-Transmission_Frequency7_MHz-a, single-aprs-Transmission_Frequency7_MHz-b, number-aprs-Transmission_Frequency7_MHz-high, number-aprs-Transmission_Frequency7_MHz-low | random-01..24, edited-09..10, edited-12 |
| APRS: Transmit Delay[ms] | single-aprs-Transmit_Delay_ms-a, single-aprs-Transmit_Delay_ms-b, sweep-long-001..256 | random-01..24, edited-09..10, edited-12 |
| APRS: Send Sub Tone | single-aprs-Send_Sub_Tone-a, single-aprs-Send_Sub_Tone-b, pair-34-a, pair-34-a-then-b, pair-34-ab, pair-34-ba and 5 more | random-01..24, edited-09..10, edited-12 |
| APRS: CTCSS | single-aprs-CTCSS-a, single-aprs-CTCSS-b, pair-34-a-then-b, pair-34-ab, pair-34-b, pair-34-ba and 1 more | random-01..24, edited-09..10, edited-12 |
| APRS: DCS | single-aprs-DCS-a, single-aprs-DCS-b, pair-35-a-then-b, pair-35-ab, pair-35-b, pair-35-ba and 1 more | random-01..24, edited-09..10, edited-12 |
| APRS: Prewave Time[ms] | single-aprs-Prewave_Time_ms-a, single-aprs-Prewave_Time_ms-b, sweep-long-001..256 | random-01..24, edited-09..10, edited-12 |
| APRS: Transmit Power | single-aprs-Transmit_Power-a, single-aprs-Transmit_Power-b, sweep-windows-001..051 | random-01..24, edited-09..10, edited-12 |
| APRS: Ana AprsTx | single-aprs-Ana_AprsTx-a, single-aprs-Ana_AprsTx-b, sweep-windows-001..051 | random-01..24, edited-09..10, edited-12 |
| APRS: POSITION | single-aprs-POSITION-a, single-aprs-POSITION-b | random-01..24, edited-09..10, edited-12 |
| APRS: MIC-E | single-aprs-MIC_E-a, single-aprs-MIC_E-b | random-01..24, edited-09..10, edited-12 |
| APRS: OBJECT | single-aprs-OBJECT-a, single-aprs-OBJECT-b | random-01..24, edited-09..10, edited-12 |
| APRS: ITEM | single-aprs-ITEM-a, single-aprs-ITEM-b | random-01..24, edited-09..10, edited-12 |
| APRS: MESSAGE | single-aprs-MESSAGE-a, single-aprs-MESSAGE-b | random-01..24, edited-09..10, edited-12 |
| APRS: WX REPORT | single-aprs-WX_REPORT-a, single-aprs-WX_REPORT-b | random-01..24, edited-09..10, edited-12 |
| APRS: NMEA REPORT | single-aprs-NMEA_REPORT-a, single-aprs-NMEA_REPORT-b | random-01..24, edited-09..10, edited-12 |
| APRS: STATUS REPORT | single-aprs-STATUS_REPORT-a, single-aprs-STATUS_REPORT-b | random-01..24, edited-09..10, edited-12 |
| APRS: OTHER | single-aprs-OTHER-a, single-aprs-OTHER-b | random-01..24, edited-09..10, edited-12 |
| Auto Repeater Offset Frequencys: Offset Frequency[MHz] | single-offset-Offset_Frequency_MHz-a, single-offset-Offset_Frequency_MHz-b, number-offset-Offset_Frequency_MHz-high, number-offset-Offset_Frequency_MHz-low | random-01..24, edited-01..02, edited-05..08, edited-11..12 |
| Alarm Setting: Analog Emergency Alarm | single-alarm-Analog_Duration_of_RX_s-a, single-alarm-Analog_Duration_of_RX_s-b, single-alarm-Analog_Duration_of_TX_s-a, single-alarm-Analog_Duration_of_TX_s-b, single-alarm-Analog_ENI_Type_Select-a, single-alarm-Analog_ENI_Type_Select-b and 13 more | random-01..24, edited-04 |
| Alarm Setting: Analog ENI Type Select | single-alarm-Analog_ENI_Type_Select-a, single-alarm-Analog_ENI_Type_Select-b, single-alarm-Analog_Emergency_ID-a, single-alarm-Analog_Emergency_ID-b, needed-alarm-50, sweep-needed-1-001..008 and 1 more | random-01..24, edited-04 |
| Alarm Setting: Analog Emergency ID | single-alarm-Analog_Emergency_ID-a, single-alarm-Analog_Emergency_ID-b, sweep-needed-2-001..015 | random-01..24, edited-04 |
| Alarm Setting: Analog Alarm Time[s] | single-alarm-Analog_Alarm_Time_s-a, single-alarm-Analog_Alarm_Time_s-b, sweep-long-001..256 | random-01..24, edited-04 |
| Alarm Setting: Analog Duration of TX[s] | single-alarm-Analog_Duration_of_TX_s-a, single-alarm-Analog_Duration_of_TX_s-b, sweep-long-001..256 | random-01..24, edited-04 |
| Alarm Setting: Analog Duration of RX[s] | single-alarm-Analog_Duration_of_RX_s-a, single-alarm-Analog_Duration_of_RX_s-b, sweep-long-001..256 | random-01..24, edited-04 |
| Alarm Setting: Analog Emergency ENI Send Select | single-alarm-Analog_Emergency_Channel-a, single-alarm-Analog_Emergency_Channel-b, single-alarm-Analog_Emergency_ENI_Send_Select-a, single-alarm-Analog_Emergency_ENI_Send_Select-b, pair-31-a-then-b, pair-31-ab and 5 more | random-01..24, edited-04 |
| Alarm Setting: Analog Emergency Channel | single-alarm-Analog_Emergency_Channel-a, single-alarm-Analog_Emergency_Channel-b, sweep-needed-3-001..015 | random-01..24, edited-04 |
| Alarm Setting: Analog Emergency Cycle | single-alarm-Analog_Emergency_Cycle-a, single-alarm-Analog_Emergency_Cycle-b, sweep-long-001..256 | random-01..24, edited-04 |
| Alarm Setting: Work Alone Response Time | single-alarm-Work_Alone_Response_Time-a, single-alarm-Work_Alone_Response_Time-b, sweep-long-001..256 | random-01..24, edited-04 |
| Alarm Setting: Work Alone Warning Time | single-alarm-Work_Alone_Warning_Time-a, single-alarm-Work_Alone_Warning_Time-b, sweep-long-001..256 | random-01..24, edited-04 |
| Alarm Setting: Work Alone Response | single-alarm-Work_Alone_Response-a, single-alarm-Work_Alone_Response-b, sweep-windows-001..051 | random-01..24, edited-04 |
| Alarm Setting: Digital Emergency Alarm | single-alarm-Digital_Emergency_Alarm-a, single-alarm-Digital_Emergency_Alarm-b, pair-32-a, pair-32-a-then-b, pair-32-ab, pair-32-ba and 1 more | random-01..24, edited-04 |
| Alarm Setting: Digital Alarm Time[s] | single-alarm-Digital_Alarm_Time_s-a, single-alarm-Digital_Alarm_Time_s-b, sweep-long-001..256 | random-01..24, edited-04 |
| Alarm Setting: Digital Duration of TX[s] | single-alarm-Digital_Duration_of_TX_s-a, single-alarm-Digital_Duration_of_TX_s-b, sweep-long-001..256 | random-01..24, edited-04 |
| Alarm Setting: Digital Duration of RX[s] | single-alarm-Digital_Duration_of_RX_s-a, single-alarm-Digital_Duration_of_RX_s-b, sweep-long-001..256 | random-01..24, edited-04 |
| Alarm Setting: Digital Emergency ENI Send Select | single-alarm-Digital_Emergency_Channel-a, single-alarm-Digital_Emergency_Channel-b, single-alarm-Digital_Emergency_ENI_Send_Select-a, single-alarm-Digital_Emergency_ENI_Send_Select-b, needed-alarm-52, sweep-needed-4-001..029 and 1 more | random-01..24, edited-04 |
| Alarm Setting: Digital Emergency Channel | single-alarm-Digital_Emergency_Channel-a, single-alarm-Digital_Emergency_Channel-b, sweep-needed-4-001..029 | random-01..24, edited-04 |
| Alarm Setting: Digital Emergency Cycle | single-alarm-Digital_Emergency_Cycle-a, single-alarm-Digital_Emergency_Cycle-b, sweep-long-001..256 | random-01..24, edited-04 |
| Alarm Setting: Digital TG/DMR ID | single-alarm-Digital_TG_DMR_ID-a, single-alarm-Digital_TG_DMR_ID-b, number-alarm-Digital_TG_DMR_ID-high, number-alarm-Digital_TG_DMR_ID-low | random-01..24, edited-04 |
| Alarm Setting: Digital Call Type | single-alarm-Digital_Call_Type-a, single-alarm-Digital_Call_Type-b, pair-32-a-then-b, pair-32-ab, pair-32-b, pair-32-ba and 1 more | random-01..24, edited-04 |
| Alarm Setting: Receive Alarm | single-alarm-Receive_Alarm-a, single-alarm-Receive_Alarm-b | random-01..24, edited-04 |
| list of channels: every column of the import | column-2Tone_ID-A, column-2Tone_ID-D, column-5Tone_ID-A, column-5Tone_ID-D, column-APRS_RX-A, column-APRS_RX-D and 131 more | random-01..24, edited-01..12 |
| list of radio IDs | column-2Tone_ID-A, column-2Tone_ID-D, column-5Tone_ID-A, column-5Tone_ID-D, column-APRS_RX-A, column-APRS_RX-D and 123 more | random-01..24, edited-01..12 |
| list of contacts and talk groups | column-2Tone_ID-A, column-2Tone_ID-D, column-5Tone_ID-A, column-5Tone_ID-D, column-APRS_RX-A, column-APRS_RX-D and 129 more | random-01..24, edited-01..12 |
| members of a zone, A Channel, Zone Hide | column-2Tone_ID-A, column-2Tone_ID-D, column-5Tone_ID-A, column-5Tone_ID-D, column-APRS_RX-A, column-APRS_RX-D and 92 more | random-01..24, edited-01..12 |
| members of a scan list | column-2Tone_ID-A, column-2Tone_ID-D, column-5Tone_ID-A, column-5Tone_ID-D, column-APRS_RX-A, column-APRS_RX-D and 90 more | random-01..24, edited-01..12 |
| members of a receive group | column-2Tone_ID-A, column-2Tone_ID-D, column-5Tone_ID-A, column-5Tone_ID-D, column-APRS_RX-A, column-APRS_RX-D and 90 more | random-01..24, edited-01..12 |
| list of roaming channels | column-2Tone_ID-A, column-2Tone_ID-D, column-5Tone_ID-A, column-5Tone_ID-D, column-APRS_RX-A, column-APRS_RX-D and 103 more | random-01..24, edited-01..12 |
| members of a roaming zone | column-2Tone_ID-A, column-2Tone_ID-D, column-5Tone_ID-A, column-5Tone_ID-D, column-APRS_RX-A, column-APRS_RX-D and 88 more | random-01..24, edited-01..12 |
| FM list | column-2Tone_ID-A, column-2Tone_ID-D, column-5Tone_ID-A, column-5Tone_ID-D, column-APRS_RX-A, column-APRS_RX-D and 95 more | random-01..24, edited-01..12 |
| AM Air list | column-2Tone_ID-A, column-2Tone_ID-D, column-5Tone_ID-A, column-5Tone_ID-D, column-APRS_RX-A, column-APRS_RX-D and 95 more | random-01..24, edited-01..12 |
| analog address book | column-2Tone_ID-A, column-2Tone_ID-D, column-5Tone_ID-A, column-5Tone_ID-D, column-APRS_RX-A, column-APRS_RX-D and 96 more | random-01..24, edited-01..12 |
| prefabricated messages | column-2Tone_ID-A, column-2Tone_ID-D, column-5Tone_ID-A, column-5Tone_ID-D, column-APRS_RX-A, column-APRS_RX-D and 96 more | random-01..24, edited-01..12 |
| digital contact list | column-2Tone_ID-A, column-2Tone_ID-D, column-5Tone_ID-A, column-5Tone_ID-D, column-APRS_RX-A, column-APRS_RX-D and 100 more | random-01..24, edited-01..12 |
| GPS Roaming lines | column-2Tone_ID-A, column-2Tone_ID-D, column-5Tone_ID-A, column-5Tone_ID-D, column-APRS_RX-A, column-APRS_RX-D and 82 more | random-01..24, edited-01..12 |
| 5Tone encode table | column-2Tone_ID-A, column-2Tone_ID-D, column-5Tone_ID-A, column-5Tone_ID-D, column-APRS_RX-A, column-APRS_RX-D and 95 more | random-01..24, edited-01..12 |
| 2Tone encode table | column-2Tone_ID-A, column-2Tone_ID-D, column-5Tone_ID-A, column-5Tone_ID-D, column-APRS_RX-A, column-APRS_RX-D and 92 more | random-01..24, edited-01..12 |
| Hot Key: State Information | column-2Tone_ID-A, column-2Tone_ID-D, column-5Tone_ID-A, column-5Tone_ID-D, column-APRS_RX-A, column-APRS_RX-D and 92 more | random-01..24, edited-01..12 |
| APRS receive filters (32 lines: on, call sign, SSID) | column-aprs-filters, column-aprs-none, column-aprs-filter-3 | random-01..24, edited-01..12 |
| Hot Key: Analog Quick Call | cell-hotkey-analog-object-1, cell-hotkey-analog-object-3, cell-hotkey-analog-object-24, cell-quick-call-1-id-1-1..2, cell-quick-call-1-id-1-4, cell-quick-call-1-id-2-1..2 and 23 more | random-01..24 |
| Hot Key: keys (Mode, Menu, Call Type, Call Object, Digi Call Type, Content) | cell-hotkey-menu-1-a, cell-hotkey-menu-1-b, cell-hotkey-menu-10-a, cell-hotkey-menu-10-b, cell-hotkey-menu-11-a, cell-hotkey-menu-11-b and 77 more | random-01..24 |
| 2Tone decode table | cell-2tone-decode-answer-1..2, cell-2tone-decode-answer-9, cell-2tone-decode-first-1..2, cell-2tone-decode-first-9, cell-2tone-decode-name-1..2, cell-2tone-decode-name-9 and 4 more | random-01..24 |
| Friend List | cell-friends-1..8 | random-01..24 |
