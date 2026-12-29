<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 The RadioFoundry Authors -->
# AnyTone AT-D578UV CPS: survey of its windows

What the windows of the main build (CPS 1.21, installer `f460e047...`) offer, read from the windows themselves on a `windows-2025` runner: code page 1252, language en-US. All boxes of Tool > Options were ticked, since some windows and fields only
appear then. Texts are written as the CPS shows them, with its own spelling. Data that comes with the CPS isn't in here.

## Menus

| Menu item | What it does |
|---|---|
| File: New, Open, Save, Save As, Exit | New asks "All data will be reset." OK or Cancel; Open and Save use the usual file windows for `.rdt` files, then say "Load File OK" or "Save File OK" |
| Model: Model Information | model and frequency mode, see below |
| Set: Set COM | not opened: it is for the port of the radio |
| Set: Set Initialization | opened no window that could be seen |
| Program: Read From Radio, Write To Radio | not opened: they work with a radio |
| Tool: Import | after a note about a "new version CPS": one button for every list, and Import From File List |
| Tool: Export | one button for every list, and Export All (Default CSV FileName) |
| Tool: Aprs Information Manager, Firmware Upgrade | not opened: they work with a radio |
| Tool: Boot Image, Standby BK Picture1, Standby BK Picture2 | opened once to look, nothing pressed: tools that read a picture from the radio or write one to it. Not covered. Only the choice of a picture in Optional Setting is covered |
| Tool: Mode | one box, "Channel Name/TX Freq/RX Freq is not unique" |
| Tool: eXtended | five boxes: City, Repeater Number, State/Prov, Country, Remarks |
| Tool: Default Channel Information | the channel window, for the values of new channels |
| Tool: Options | seven boxes, see below |
| Tool: Font Setting | the fonts of the CPS |
| Tool: Export Data Conversion File | a Save As window for a `.dcf` file |
| Tool: Zone Hide Operation, Channel Talker Alias Operation | All Checked, All UNChecked |
| Tool: Export Data to App (Other Data), Export Data to App (Digital Contact List) | a window with one Export button each |
| View: Toolbar, Status Bar, Quick Help; Help: About D578UV | the look of the CPS, not of a codeplug |

The menus of the other two builds are the same.

## Import and export

CSV files, one for each of these lists: Channel, Radio ID List, Zone, Scan List, Analog Address Book, Contact/Talk Groups, Prefabricated SMS, FM, Receive Group Call List, 5Tone Encode, 2Tone Encode, DTMF Encode, Hot Key Quick Call, Hot Key State, Hot Key, Digital Contact
List, Auto Repeater Offset Frequencys, Roaming Channel, Roaming Zone, APRS, AM Air, GPS Roaming, AES Encryption Code, ARC4 Encryption Code. "Export All" also writes a `.LST` file with the names, which "Import From File List" reads.
Optional Setting, Alarm Setting, the settings of 5Tone, 2Tone and DTMF, Talk Alias Settings and the Encryption Code list aren't exported.

## Model and frequency mode

Model Information offers the models D578UV and D578UVII and 14 frequency modes. A change asks "Frequency data will be cleared." OK or Cancel.

Commercial Europe Mode:00000 (new); Commercial US Mode:000001; Mode:000002; Amateur Europe Mode:000003; Band4 Mode:000004; Band5 Mode:000005; Amateur US Mode:000007; Commercial Mode:000008; Amateur Australia / Canada Mode:000010; Band11 Mode:000011; Commercial Mode
000013; Amateur Thailand Mode:000016; Commercial Thailand Mode:000017; Band19 Mode:000018.

The title of the main window shows the frequency ranges of the mode. D578UVII can be chosen, but after OK, after a new start and after opening the file the window shows D578UV again.

## Options of the CPS

Tool > Options: GPS, Bluetooth, 500 Hours Record, APRS, Analog APRS RX, AM, Bluetooth handset. They show or hide windows, tabs and fields. They, the box of Tool > Mode, and the extended functions are kept by the CPS from one start to the next.

## Lists of records

| List | Most records | How it was found |
|---|---|---|
| Channel | 4000, and the lines 4001 and 4002 for Channel VFO A and B | import of 4001 |
| Contact/Talk Groups | 10000 | import of 10001 |
| Digital Contact List | more than 20001 | import of 20001 |
| Radio ID List | 250 | import of 260 |
| Zone, Scan List, Receive Group Call List | 250 zones with 160 channels, 250 scan lists | manual |
| Roaming Channel | 250 | import of 260 |
| Analog Address Book | 128 | import of 300 |
| Prefabricated SMS, FM, 5Tone Encode, AM Air | 100 each | import of 110 to 260 |
| 2Tone Encode | 24 | import of 30 |
| DTMF Encode | 16 | import of 20 |
| Hot Key State Information | 32 | import of 40 |
| GPS Roaming | 32 lines in the export, 16 in the change log | export |

Every list has the same menu under the right mouse button: Copy (Ctrl+C), Cut (Ctrl+X), Paste (Ctrl+V), Insert(Paste) (Ctrl+I), Delete (Del), Move Up (Ctrl+U), Move Down (Ctrl+D). Which items it offers, on lines that are in use:

- Channel and Contact/Talk Groups: all of them. In Contact/Talk Groups Insert(Paste) works by the menu, not by its keys.
- Zone, Scan List, Roaming Channel, AM Air, FM, Prefabricated SMS, Receive Group Call List: Copy, Cut, Paste and Delete.
- Radio ID List, Digital Contact List, Analog Address Book: Delete. Ctrl+X empties a line there too.
- Roaming Zone: the menu offered nothing on the line that was tried, but the keys for copy, cut, paste and delete work.
- Encryption Code, AES Encryption Code, ARC4 Encryption Code, Auto Repeater Offset Frequencys: nothing, and the keys do nothing either.

## Tables inside windows

- Hot Key: Analog Quick Call (4 lines: Operation Type, Call ID), State Information (32 lines of text), Hot Key (24 lines: Hot Key 1 to 6 and Fun Key with a key; Mode Call or Menu; Menu Off, SMS, New SMS, Hot Text, Received SMS, Send SMS, Contact List, Manual Dial, Call Log, Dialed Call,
  Received Call, Missed Call, Zone, Radio Set; Call Type Off, Analog, Digital; Call Object, for a digital call chosen in a window of its own; Digi Call Type; Content).
- 2Tone Setting: the encode table (24 lines: 1st and 2nd tone, name) and, on its second tab, the decode table (1st and 2nd tone; response None, Beep Tone, Beep Tone & Respond; name).
- 5Tone Setting: the encode table (100 lines: ID, standard, time of a tone, name).
- APRS: 32 receive filters (on or off, call sign, SSID).
- Optional Setting, Power-on: two lines of 14 letters each, one box for every letter.
- Friend List: contacts of the Digital Contact List, found by DMR ID, Name or Call Sign with Search, and taken over with Add; Del takes one out.
- Zone, Scan List, Receive Group Call List, Roaming Zone: the records to choose from on the left, the members on the right.

## Choices that depend on other settings

- Squelch Mode: Carrier and one more; five choices when an Optional Signal is chosen. Busy Lock/TX Permit: other choices on digital channels than on analog ones (Off, Different CDT, Channel Free).
- PTT ID Pause Time of DTMF and 5Tone: only up to Auto Reset Time. BOT and EOT standard and time of 5Tone: only kept with an encode ID.
- Digital Encryption: Off, and 1 to 32 when Encryption Type is Common.
- 5Tone, Information ID NO.: chooses which of 16 records the fields under it show.
- Analog Alarm Time: greyed out when the alarm is "Both".
- APRS, Latitude, North or South, Longitude, East or West: only with Fixed Location Beacon "On".
- Long keys in Key Function and BT: greyed out and "Off" when the short key of the same button is "Alarm" or "Monitor".
- 5Tone, Information Function Name: only when Information Function Option isn't "Squelch Off". "Remotely Kill" and "Remotely Stun" need another record with "Remotely Wake Up".
- Scan List: typing the name puts Priority Channel Select back to "Off". GPS Roaming: choosing Longtitude Degree, or leaving Latitude Minute, puts Latitude Degree back to what it was. The window has two tabs for the same place: ddd.mm.mm with degrees and minutes, and ddd.ddddd with decimal degrees, which rounds to hundredths of a minute.
- Contact/Talk Groups: at least one group call, and one All Call at most.
- Tool > Options: without Bluetooth, Bluetooth handset is taken off too.
- Some values close the CPS with a run-time error: an address book number above 2147483647 typed in its window, an empty AES number, GPS Roaming confirmed without a zone, letters in the numbers of APRS.

## Not covered

- Common Setting, Local Information: it opens the communication port as soon as it is clicked. It was clicked once, before that was known, on a runner without a port; nothing was read and nothing is said about it here.
- Set COM, Read From Radio, Write To Radio, Firmware Upgrade, APRS Information Manager, and the three picture windows.
- Device Information: model, band and version are shown and can't be changed.

## Every field

### Optional Setting, tab Work Mode

- Display mode: list of 2: Channel; Frequency. New: Channel.
- VF/MR(A): list that depends on the codeplug or on other settings: MEM, VFO. Only when Display mode is Frequency.
- MEM Zone(A): list that depends on the codeplug or on other settings: the zones. Only when Display mode is Frequency.
- VF/MR(B): list that depends on the codeplug or on other settings: MEM, VFO. Only when Display mode is Frequency.
- MEM Zone(B): list that depends on the codeplug or on other settings: the zones. Only when Display mode is Frequency.
- Main Channel Set: list of 2: A; B. New: A.
- Sub-Channel Mode: list of 2: Off; On. New: Off.
- Choose Working Mode: list of 2: Amateur mode; Professional mode. New: Amateur mode.

### Optional Setting, tab BT

- BT On/Off: list of 2: Off; On. New: Off.
- BT + int mic: list of 2: Off; On. New: Off.
- BT + int spk: list of 2: Off; On. New: Off.
- BT MIC Gain: list of 5: 1; 2; 3; 4; 5. New: 4.
- BT Spk Gain: list of 5: 1; 2; 3; 4; 5. New: 5.
- BT Hold Time: list of 32: Off; 1s, 2s ... 30s (30 choices); Infinite. New: Off.
- BT RX Delay: list of 11: 30ms; 1.0s, 1.5s ... 5.5s (10 choices). New: 1.5s.
- BT Ptt Hold: list of 2: Off; On. New: Off.
- Ptt Sleep Time: list of 5: infinity; 1min; 2min; 3min; 4min. New: infinity.
- VoxLevel: list of 9: 1, 2 ... 9 (9 choices). New: 1.
- VoxDelay: list of 10: 0.5, 1.0 ... 5.0 (10 choices). New: 0.5.
- Bt Vol A: list of 33: 0, 1 ... 32 (33 choices). New: 0.
- Bt Vol B: list of 33: 0, 1 ... 32 (33 choices). New: 0.
- Handset Short Key P1: list of 57: Off; Voltage; Power; Talk Around; Reverse; Encrypt/Scram; Call; VFO/MR; Scan; AM/FM; Alarm; Record Switch; Record; SMS; Dial; GPS Information; Monitor; Main Channel Switch; Hot Key 1, Hot Key 2 ... Hot Key 6 (6 choices); Work Alone; Nuisance Delete; Digital Monitor; Sub CH On/Off; Priority Zone; VFO Scan; Enhanced Sound; LastCall Reply; Channel Type Switch; Ranging; Roaming; Channel Ranging; Max Volume; Slot Set; APRS Type Switch; Zone Select; A Channel Mute; B Channel Mute; Roaming Setting; APRS Setting; Zone+; Zone-; Speaker Mode; Ch.Name; Bluetooth; GPS; CDT Scan; TBST Send; APRS Send; Ana Aprs Info; GPS Roaming; NoiseReduc(R); NoiseReduc(T). New: Off.
- Handset Short Key P2: list of 57: Off; Voltage; Power; Talk Around; Reverse; Encrypt/Scram; Call; VFO/MR; Scan; AM/FM; Alarm; Record Switch; Record; SMS; Dial; GPS Information; Monitor; Main Channel Switch; Hot Key 1, Hot Key 2 ... Hot Key 6 (6 choices); Work Alone; Nuisance Delete; Digital Monitor; Sub CH On/Off; Priority Zone; VFO Scan; Enhanced Sound; LastCall Reply; Channel Type Switch; Ranging; Roaming; Channel Ranging; Max Volume; Slot Set; APRS Type Switch; Zone Select; A Channel Mute; B Channel Mute; Roaming Setting; APRS Setting; Zone+; Zone-; Speaker Mode; Ch.Name; Bluetooth; GPS; CDT Scan; TBST Send; APRS Send; Ana Aprs Info; GPS Roaming; NoiseReduc(R); NoiseReduc(T). New: Off.
- Handset Short Key P3: list of 57: Off; Voltage; Power; Talk Around; Reverse; Encrypt/Scram; Call; VFO/MR; Scan; AM/FM; Alarm; Record Switch; Record; SMS; Dial; GPS Information; Monitor; Main Channel Switch; Hot Key 1, Hot Key 2 ... Hot Key 6 (6 choices); Work Alone; Nuisance Delete; Digital Monitor; Sub CH On/Off; Priority Zone; VFO Scan; Enhanced Sound; LastCall Reply; Channel Type Switch; Ranging; Roaming; Channel Ranging; Max Volume; Slot Set; APRS Type Switch; Zone Select; A Channel Mute; B Channel Mute; Roaming Setting; APRS Setting; Zone+; Zone-; Speaker Mode; Ch.Name; Bluetooth; GPS; CDT Scan; TBST Send; APRS Send; Ana Aprs Info; GPS Roaming; NoiseReduc(R); NoiseReduc(T). New: Off.
- Handset Long Key1 P1: list of 54: Off; Voltage; Power; Talk Around; Reverse; Encrypt/Scram; Call; VFO/MR; Scan; AM/FM; Record Switch; Record; SMS; Dial; GPS Information; Main Channel Switch; Hot Key 1, Hot Key 2 ... Hot Key 6 (6 choices); Work Alone; Nuisance Delete; Digital Monitor; Sub CH On/Off; Priority Zone; VFO Scan; Enhanced Sound; LastCall Reply; Channel Type Switch; Ranging; Roaming; Channel Ranging; Max Volume; Slot Set; APRS Type Switch; Zone Select; A Channel Mute; B Channel Mute; Roaming Setting; APRS Setting; Zone+; Zone-; Speaker Mode; Ch.Name; Bluetooth; GPS; CDT Scan; APRS Send; Ana Aprs Info; GPS Roaming; NoiseReduc(R); NoiseReduc(T). New: Off.
- Handset Long Key1 P2: list of 54: Off; Voltage; Power; Talk Around; Reverse; Encrypt/Scram; Call; VFO/MR; Scan; AM/FM; Record Switch; Record; SMS; Dial; GPS Information; Main Channel Switch; Hot Key 1, Hot Key 2 ... Hot Key 6 (6 choices); Work Alone; Nuisance Delete; Digital Monitor; Sub CH On/Off; Priority Zone; VFO Scan; Enhanced Sound; LastCall Reply; Channel Type Switch; Ranging; Roaming; Channel Ranging; Max Volume; Slot Set; APRS Type Switch; Zone Select; A Channel Mute; B Channel Mute; Roaming Setting; APRS Setting; Zone+; Zone-; Speaker Mode; Ch.Name; Bluetooth; GPS; CDT Scan; APRS Send; Ana Aprs Info; GPS Roaming; NoiseReduc(R); NoiseReduc(T). New: Off.
- Handset Long Key1 P3: list of 54: Off; Voltage; Power; Talk Around; Reverse; Encrypt/Scram; Call; VFO/MR; Scan; AM/FM; Record Switch; Record; SMS; Dial; GPS Information; Main Channel Switch; Hot Key 1, Hot Key 2 ... Hot Key 6 (6 choices); Work Alone; Nuisance Delete; Digital Monitor; Sub CH On/Off; Priority Zone; VFO Scan; Enhanced Sound; LastCall Reply; Channel Type Switch; Ranging; Roaming; Channel Ranging; Max Volume; Slot Set; APRS Type Switch; Zone Select; A Channel Mute; B Channel Mute; Roaming Setting; APRS Setting; Zone+; Zone-; Speaker Mode; Ch.Name; Bluetooth; GPS; CDT Scan; APRS Send; Ana Aprs Info; GPS Roaming; NoiseReduc(R); NoiseReduc(T). New: Off.
- Handset Long Key2 P1: list of 54: Off; Voltage; Power; Talk Around; Reverse; Encrypt/Scram; Call; VFO/MR; Scan; AM/FM; Record Switch; Record; SMS; Dial; GPS Information; Main Channel Switch; Hot Key 1, Hot Key 2 ... Hot Key 6 (6 choices); Work Alone; Nuisance Delete; Digital Monitor; Sub CH On/Off; Priority Zone; VFO Scan; Enhanced Sound; LastCall Reply; Channel Type Switch; Ranging; Roaming; Channel Ranging; Max Volume; Slot Set; APRS Type Switch; Zone Select; A Channel Mute; B Channel Mute; Roaming Setting; APRS Setting; Zone+; Zone-; Speaker Mode; Ch.Name; Bluetooth; GPS; CDT Scan; APRS Send; Ana Aprs Info; GPS Roaming; NoiseReduc(R); NoiseReduc(T). New: Off.
- Handset Long Key2 P2: list of 54: Off; Voltage; Power; Talk Around; Reverse; Encrypt/Scram; Call; VFO/MR; Scan; AM/FM; Record Switch; Record; SMS; Dial; GPS Information; Main Channel Switch; Hot Key 1, Hot Key 2 ... Hot Key 6 (6 choices); Work Alone; Nuisance Delete; Digital Monitor; Sub CH On/Off; Priority Zone; VFO Scan; Enhanced Sound; LastCall Reply; Channel Type Switch; Ranging; Roaming; Channel Ranging; Max Volume; Slot Set; APRS Type Switch; Zone Select; A Channel Mute; B Channel Mute; Roaming Setting; APRS Setting; Zone+; Zone-; Speaker Mode; Ch.Name; Bluetooth; GPS; CDT Scan; APRS Send; Ana Aprs Info; GPS Roaming; NoiseReduc(R); NoiseReduc(T). New: Off.
- Handset Long Key2 P3: list of 54: Off; Voltage; Power; Talk Around; Reverse; Encrypt/Scram; Call; VFO/MR; Scan; AM/FM; Record Switch; Record; SMS; Dial; GPS Information; Main Channel Switch; Hot Key 1, Hot Key 2 ... Hot Key 6 (6 choices); Work Alone; Nuisance Delete; Digital Monitor; Sub CH On/Off; Priority Zone; VFO Scan; Enhanced Sound; LastCall Reply; Channel Type Switch; Ranging; Roaming; Channel Ranging; Max Volume; Slot Set; APRS Type Switch; Zone Select; A Channel Mute; B Channel Mute; Roaming Setting; APRS Setting; Zone+; Zone-; Speaker Mode; Ch.Name; Bluetooth; GPS; CDT Scan; APRS Send; Ana Aprs Info; GPS Roaming; NoiseReduc(R); NoiseReduc(T). New: Off.
- Handset Mic Gain: list of 5: 1; 2; 3; 4; 5. New: 1.
- Backlight Duration: list of 15: Always; 5s; 10s; 15s; 20s; 25s; 1min; 2min; 3min; 4min; 5min; 15min; 35min; 45min; 1Hour. New: Always.
- UpDn Kind: list of 2: Channel/frequency; Volume. New: Channel/frequency.
- Rx Noise Reduction Level: list of 10: Off; 1, 2 ... 9 (9 choices). New: Off.
- Tx Noise Reduction Level: list of 10: Off; 1, 2 ... 9 (9 choices). New: Off.
- Bt Synchronization ShutDown Host: list of 2: Off; On. New: Off.

### Optional Setting, tab STE

- STE Type Of CTCSS: list of 6: Off; Silent; 120 Degree; 180 Degree; 240 Degree; 55HZ. New: Off.
- STE When No Signal: list of 3: Off; 55.2Hz; 259.2Hz. New: Off.
- Ste Time: list of 100: 10MS, 20MS ... 1000MS (100 choices). New: 10MS.

### Optional Setting, tab AM/FM

- AM/FM Function: list of 4: Off; FM; AM(A); AM(B). New: AM(B).
- FM VFO/MEM: list that depends on the codeplug or on other settings: VFO, MEM. Only when AM/FM Function is FM.
- FM Work Channel: list that depends on the codeplug or on other settings: the FM channels. Only when AM/FM Function is FM.
- FM Monitor: list that depends on the codeplug or on other settings: Off, On. Only when AM/FM Function is FM.
- AM VFO/MEM: list that depends on the codeplug or on other settings: VFO, MEM. Only when AM/FM Function is AM(A).
- AM Work Channel: list that depends on the codeplug or on other settings: the AM channels. Only when AM/FM Function is AM(A).
- AmOffset: list that depends on the codeplug or on other settings: Positive, Negative. Only when AM/FM Function is AM(A).
- Am SqLevel: list that depends on the codeplug or on other settings: Off, 1 to 5. Only when AM/FM Function is AM(A).

### Optional Setting, tab Power Save

- Auto Shutdown: list of 5: Off; 10m; 30m; 60m; 120m. New: Off.
- Auto Shutdown Type: list of 2: is affected by call; is not affected by call. Only when Auto Shutdown is 30m.

### Optional Setting, tab Key Function

- Key Lock: list of 2: Manual; Auto. New: Manual.
- Short Key P1: list of 58: Off; Voltage; Power; Talk Around; Reverse; Encrypt/Scram; Call; VFO/MR; Scan; AM/FM; Alarm; Record Switch; Record; SMS; Dial; GPS Information; Monitor; Main Channel Switch; Hot Key 1, Hot Key 2 ... Hot Key 6 (6 choices); Work Alone; Nuisance Delete; Digital Monitor; Sub CH On/Off; Priority Zone; VFO Scan; Enhanced Sound; LastCall Reply; Channel Type Switch; Ranging; Roaming; Channel Ranging; Max Volume; Slot Set; APRS Type Switch; Zone Select; A Channel Mute; B Channel Mute; Roaming Setting; APRS Setting; Zone+; Zone-; Repeater; Speaker Mode; Ch.Name; Bluetooth; GPS; CDT Scan; TBST Send; APRS Send; Ana Aprs Info; GPS Roaming; NoiseReduc(R); NoiseReduc(T). New: Off.
- Short Key P2: list of 58: Off; Voltage; Power; Talk Around; Reverse; Encrypt/Scram; Call; VFO/MR; Scan; AM/FM; Alarm; Record Switch; Record; SMS; Dial; GPS Information; Monitor; Main Channel Switch; Hot Key 1, Hot Key 2 ... Hot Key 6 (6 choices); Work Alone; Nuisance Delete; Digital Monitor; Sub CH On/Off; Priority Zone; VFO Scan; Enhanced Sound; LastCall Reply; Channel Type Switch; Ranging; Roaming; Channel Ranging; Max Volume; Slot Set; APRS Type Switch; Zone Select; A Channel Mute; B Channel Mute; Roaming Setting; APRS Setting; Zone+; Zone-; Repeater; Speaker Mode; Ch.Name; Bluetooth; GPS; CDT Scan; TBST Send; APRS Send; Ana Aprs Info; GPS Roaming; NoiseReduc(R); NoiseReduc(T). New: Voltage.
- Short Key P3: list of 58: Off; Voltage; Power; Talk Around; Reverse; Encrypt/Scram; Call; VFO/MR; Scan; AM/FM; Alarm; Record Switch; Record; SMS; Dial; GPS Information; Monitor; Main Channel Switch; Hot Key 1, Hot Key 2 ... Hot Key 6 (6 choices); Work Alone; Nuisance Delete; Digital Monitor; Sub CH On/Off; Priority Zone; VFO Scan; Enhanced Sound; LastCall Reply; Channel Type Switch; Ranging; Roaming; Channel Ranging; Max Volume; Slot Set; APRS Type Switch; Zone Select; A Channel Mute; B Channel Mute; Roaming Setting; APRS Setting; Zone+; Zone-; Repeater; Speaker Mode; Ch.Name; Bluetooth; GPS; CDT Scan; TBST Send; APRS Send; Ana Aprs Info; GPS Roaming; NoiseReduc(R); NoiseReduc(T). New: Power.
- Short Key P4: list of 58: Off; Voltage; Power; Talk Around; Reverse; Encrypt/Scram; Call; VFO/MR; Scan; AM/FM; Alarm; Record Switch; Record; SMS; Dial; GPS Information; Monitor; Main Channel Switch; Hot Key 1, Hot Key 2 ... Hot Key 6 (6 choices); Work Alone; Nuisance Delete; Digital Monitor; Sub CH On/Off; Priority Zone; VFO Scan; Enhanced Sound; LastCall Reply; Channel Type Switch; Ranging; Roaming; Channel Ranging; Max Volume; Slot Set; APRS Type Switch; Zone Select; A Channel Mute; B Channel Mute; Roaming Setting; APRS Setting; Zone+; Zone-; Repeater; Speaker Mode; Ch.Name; Bluetooth; GPS; CDT Scan; TBST Send; APRS Send; Ana Aprs Info; GPS Roaming; NoiseReduc(R); NoiseReduc(T). New: Talk Around.
- Short Key P5: list of 58: Off; Voltage; Power; Talk Around; Reverse; Encrypt/Scram; Call; VFO/MR; Scan; AM/FM; Alarm; Record Switch; Record; SMS; Dial; GPS Information; Monitor; Main Channel Switch; Hot Key 1, Hot Key 2 ... Hot Key 6 (6 choices); Work Alone; Nuisance Delete; Digital Monitor; Sub CH On/Off; Priority Zone; VFO Scan; Enhanced Sound; LastCall Reply; Channel Type Switch; Ranging; Roaming; Channel Ranging; Max Volume; Slot Set; APRS Type Switch; Zone Select; A Channel Mute; B Channel Mute; Roaming Setting; APRS Setting; Zone+; Zone-; Repeater; Speaker Mode; Ch.Name; Bluetooth; GPS; CDT Scan; TBST Send; APRS Send; Ana Aprs Info; GPS Roaming; NoiseReduc(R); NoiseReduc(T). New: Reverse.
- Short Key P6: list of 58: Off; Voltage; Power; Talk Around; Reverse; Encrypt/Scram; Call; VFO/MR; Scan; AM/FM; Alarm; Record Switch; Record; SMS; Dial; GPS Information; Monitor; Main Channel Switch; Hot Key 1, Hot Key 2 ... Hot Key 6 (6 choices); Work Alone; Nuisance Delete; Digital Monitor; Sub CH On/Off; Priority Zone; VFO Scan; Enhanced Sound; LastCall Reply; Channel Type Switch; Ranging; Roaming; Channel Ranging; Max Volume; Slot Set; APRS Type Switch; Zone Select; A Channel Mute; B Channel Mute; Roaming Setting; APRS Setting; Zone+; Zone-; Repeater; Speaker Mode; Ch.Name; Bluetooth; GPS; CDT Scan; TBST Send; APRS Send; Ana Aprs Info; GPS Roaming; NoiseReduc(R); NoiseReduc(T). New: Encrypt/Scram.
- Short Key PA: list of 60: Off; Voltage; Power; Talk Around; Reverse; Encrypt/Scram; Call; VFO/MR; Scan; AM/FM; Alarm; Record Switch; Record; SMS; Dial; GPS Information; Monitor; Main Channel Switch; Hot Key 1, Hot Key 2 ... Hot Key 6 (6 choices); Work Alone; Nuisance Delete; Digital Monitor; Sub CH On/Off; Priority Zone; VFO Scan; Enhanced Sound; LastCall Reply; Channel Type Switch; Ranging; Roaming; Channel Ranging; Max Volume; Slot Set; APRS Type Switch; Zone Select; A Channel Mute; B Channel Mute; Roaming Setting; APRS Setting; Zone+; Zone-; exit; menu; Repeater; Speaker Mode; Ch.Name; Bluetooth; GPS; CDT Scan; TBST Send; APRS Send; Ana Aprs Info; GPS Roaming; NoiseReduc(R); NoiseReduc(T). New: Call.
- Short Key PB: list of 60: Off; Voltage; Power; Talk Around; Reverse; Encrypt/Scram; Call; VFO/MR; Scan; AM/FM; Alarm; Record Switch; Record; SMS; Dial; GPS Information; Monitor; Main Channel Switch; Hot Key 1, Hot Key 2 ... Hot Key 6 (6 choices); Work Alone; Nuisance Delete; Digital Monitor; Sub CH On/Off; Priority Zone; VFO Scan; Enhanced Sound; LastCall Reply; Channel Type Switch; Ranging; Roaming; Channel Ranging; Max Volume; Slot Set; APRS Type Switch; Zone Select; A Channel Mute; B Channel Mute; Roaming Setting; APRS Setting; Zone+; Zone-; exit; menu; Repeater; Speaker Mode; Ch.Name; Bluetooth; GPS; CDT Scan; TBST Send; APRS Send; Ana Aprs Info; GPS Roaming; NoiseReduc(R); NoiseReduc(T). New: VFO/MR.
- Short Key PC: list of 60: Off; Voltage; Power; Talk Around; Reverse; Encrypt/Scram; Call; VFO/MR; Scan; AM/FM; Alarm; Record Switch; Record; SMS; Dial; GPS Information; Monitor; Main Channel Switch; Hot Key 1, Hot Key 2 ... Hot Key 6 (6 choices); Work Alone; Nuisance Delete; Digital Monitor; Sub CH On/Off; Priority Zone; VFO Scan; Enhanced Sound; LastCall Reply; Channel Type Switch; Ranging; Roaming; Channel Ranging; Max Volume; Slot Set; APRS Type Switch; Zone Select; A Channel Mute; B Channel Mute; Roaming Setting; APRS Setting; Zone+; Zone-; exit; menu; Repeater; Speaker Mode; Ch.Name; Bluetooth; GPS; CDT Scan; TBST Send; APRS Send; Ana Aprs Info; GPS Roaming; NoiseReduc(R); NoiseReduc(T). New: Scan.
- Short Key PD: list of 60: Off; Voltage; Power; Talk Around; Reverse; Encrypt/Scram; Call; VFO/MR; Scan; AM/FM; Alarm; Record Switch; Record; SMS; Dial; GPS Information; Monitor; Main Channel Switch; Hot Key 1, Hot Key 2 ... Hot Key 6 (6 choices); Work Alone; Nuisance Delete; Digital Monitor; Sub CH On/Off; Priority Zone; VFO Scan; Enhanced Sound; LastCall Reply; Channel Type Switch; Ranging; Roaming; Channel Ranging; Max Volume; Slot Set; APRS Type Switch; Zone Select; A Channel Mute; B Channel Mute; Roaming Setting; APRS Setting; Zone+; Zone-; exit; menu; Repeater; Speaker Mode; Ch.Name; Bluetooth; GPS; CDT Scan; TBST Send; APRS Send; Ana Aprs Info; GPS Roaming; NoiseReduc(R); NoiseReduc(T). New: AM/FM.
- Short Key Push(CH selector): list of 57: Off; Voltage; Power; Talk Around; Reverse; Encrypt/Scram; Call; VFO/MR; Scan; AM/FM; Alarm; Record Switch; Record; SMS; Dial; GPS Information; Monitor; Main Channel Switch; Hot Key 1, Hot Key 2 ... Hot Key 6 (6 choices); Work Alone; Nuisance Delete; Digital Monitor; Sub CH On/Off; Priority Zone; VFO Scan; Enhanced Sound; LastCall Reply; Channel Type Switch; Ranging; Roaming; Channel Ranging; Max Volume; Slot Set; APRS Type Switch; Zone Select; A Channel Mute; B Channel Mute; Roaming Setting; APRS Setting; Zone+; Zone-; Repeater; Speaker Mode; Ch.Name; Bluetooth; GPS; CDT Scan; APRS Send; Ana Aprs Info; GPS Roaming; NoiseReduc(R); NoiseReduc(T). New: Off.
- Knob Lock: list of 2: Off; On. New: Off.
- Keyboard Lock: list of 2: Off; On. New: Off.
- Side Key Lock: list of 2: Off; On. New: Off.
- Forced Lock Key: list of 2: Off; On. New: Off.
- Long Key Time[s]: list of 5: 1; 2; 3; 4; 5. New: 1.
- Long Key P1: list of 55: Off; Voltage; Power; Talk Around; Reverse; Encrypt/Scram; Call; VFO/MR; Scan; AM/FM; Record Switch; Record; SMS; Dial; GPS Information; Main Channel Switch; Hot Key 1, Hot Key 2 ... Hot Key 6 (6 choices); Work Alone; Nuisance Delete; Digital Monitor; Sub CH On/Off; Priority Zone; VFO Scan; Enhanced Sound; LastCall Reply; Channel Type Switch; Ranging; Roaming; Channel Ranging; Max Volume; Slot Set; APRS Type Switch; Zone Select; A Channel Mute; B Channel Mute; Roaming Setting; APRS Setting; Zone+; Zone-; Repeater; Speaker Mode; Ch.Name; Bluetooth; GPS; CDT Scan; APRS Send; Ana Aprs Info; GPS Roaming; NoiseReduc(R); NoiseReduc(T). New: Off.
- Long Key P2: list of 55: Off; Voltage; Power; Talk Around; Reverse; Encrypt/Scram; Call; VFO/MR; Scan; AM/FM; Record Switch; Record; SMS; Dial; GPS Information; Main Channel Switch; Hot Key 1, Hot Key 2 ... Hot Key 6 (6 choices); Work Alone; Nuisance Delete; Digital Monitor; Sub CH On/Off; Priority Zone; VFO Scan; Enhanced Sound; LastCall Reply; Channel Type Switch; Ranging; Roaming; Channel Ranging; Max Volume; Slot Set; APRS Type Switch; Zone Select; A Channel Mute; B Channel Mute; Roaming Setting; APRS Setting; Zone+; Zone-; Repeater; Speaker Mode; Ch.Name; Bluetooth; GPS; CDT Scan; APRS Send; Ana Aprs Info; GPS Roaming; NoiseReduc(R); NoiseReduc(T). New: Record Switch.
- Long Key P3: list of 55: Off; Voltage; Power; Talk Around; Reverse; Encrypt/Scram; Call; VFO/MR; Scan; AM/FM; Record Switch; Record; SMS; Dial; GPS Information; Main Channel Switch; Hot Key 1, Hot Key 2 ... Hot Key 6 (6 choices); Work Alone; Nuisance Delete; Digital Monitor; Sub CH On/Off; Priority Zone; VFO Scan; Enhanced Sound; LastCall Reply; Channel Type Switch; Ranging; Roaming; Channel Ranging; Max Volume; Slot Set; APRS Type Switch; Zone Select; A Channel Mute; B Channel Mute; Roaming Setting; APRS Setting; Zone+; Zone-; Repeater; Speaker Mode; Ch.Name; Bluetooth; GPS; CDT Scan; APRS Send; Ana Aprs Info; GPS Roaming; NoiseReduc(R); NoiseReduc(T). New: Record.
- Long Key P4: list of 55: Off; Voltage; Power; Talk Around; Reverse; Encrypt/Scram; Call; VFO/MR; Scan; AM/FM; Record Switch; Record; SMS; Dial; GPS Information; Main Channel Switch; Hot Key 1, Hot Key 2 ... Hot Key 6 (6 choices); Work Alone; Nuisance Delete; Digital Monitor; Sub CH On/Off; Priority Zone; VFO Scan; Enhanced Sound; LastCall Reply; Channel Type Switch; Ranging; Roaming; Channel Ranging; Max Volume; Slot Set; APRS Type Switch; Zone Select; A Channel Mute; B Channel Mute; Roaming Setting; APRS Setting; Zone+; Zone-; Repeater; Speaker Mode; Ch.Name; Bluetooth; GPS; CDT Scan; APRS Send; Ana Aprs Info; GPS Roaming; NoiseReduc(R); NoiseReduc(T). New: SMS.
- Long Key P5: list of 55: Off; Voltage; Power; Talk Around; Reverse; Encrypt/Scram; Call; VFO/MR; Scan; AM/FM; Record Switch; Record; SMS; Dial; GPS Information; Main Channel Switch; Hot Key 1, Hot Key 2 ... Hot Key 6 (6 choices); Work Alone; Nuisance Delete; Digital Monitor; Sub CH On/Off; Priority Zone; VFO Scan; Enhanced Sound; LastCall Reply; Channel Type Switch; Ranging; Roaming; Channel Ranging; Max Volume; Slot Set; APRS Type Switch; Zone Select; A Channel Mute; B Channel Mute; Roaming Setting; APRS Setting; Zone+; Zone-; Repeater; Speaker Mode; Ch.Name; Bluetooth; GPS; CDT Scan; APRS Send; Ana Aprs Info; GPS Roaming; NoiseReduc(R); NoiseReduc(T). New: Dial.
- Long Key P6: list of 55: Off; Voltage; Power; Talk Around; Reverse; Encrypt/Scram; Call; VFO/MR; Scan; AM/FM; Record Switch; Record; SMS; Dial; GPS Information; Main Channel Switch; Hot Key 1, Hot Key 2 ... Hot Key 6 (6 choices); Work Alone; Nuisance Delete; Digital Monitor; Sub CH On/Off; Priority Zone; VFO Scan; Enhanced Sound; LastCall Reply; Channel Type Switch; Ranging; Roaming; Channel Ranging; Max Volume; Slot Set; APRS Type Switch; Zone Select; A Channel Mute; B Channel Mute; Roaming Setting; APRS Setting; Zone+; Zone-; Repeater; Speaker Mode; Ch.Name; Bluetooth; GPS; CDT Scan; APRS Send; Ana Aprs Info; GPS Roaming; NoiseReduc(R); NoiseReduc(T). New: GPS Information.
- Long Key PA: list of 55: Off; Voltage; Power; Talk Around; Reverse; Encrypt/Scram; Call; VFO/MR; Scan; AM/FM; Record Switch; Record; SMS; Dial; GPS Information; Main Channel Switch; Hot Key 1, Hot Key 2 ... Hot Key 6 (6 choices); Work Alone; Nuisance Delete; Digital Monitor; Sub CH On/Off; Priority Zone; VFO Scan; Enhanced Sound; LastCall Reply; Channel Type Switch; Ranging; Roaming; Channel Ranging; Max Volume; Slot Set; APRS Type Switch; Zone Select; A Channel Mute; B Channel Mute; Roaming Setting; APRS Setting; Zone+; Zone-; Repeater; Speaker Mode; Ch.Name; Bluetooth; GPS; CDT Scan; APRS Send; Ana Aprs Info; GPS Roaming; NoiseReduc(R); NoiseReduc(T). New: Off.
- Long Key PB: list of 55: Off; Voltage; Power; Talk Around; Reverse; Encrypt/Scram; Call; VFO/MR; Scan; AM/FM; Record Switch; Record; SMS; Dial; GPS Information; Main Channel Switch; Hot Key 1, Hot Key 2 ... Hot Key 6 (6 choices); Work Alone; Nuisance Delete; Digital Monitor; Sub CH On/Off; Priority Zone; VFO Scan; Enhanced Sound; LastCall Reply; Channel Type Switch; Ranging; Roaming; Channel Ranging; Max Volume; Slot Set; APRS Type Switch; Zone Select; A Channel Mute; B Channel Mute; Roaming Setting; APRS Setting; Zone+; Zone-; Repeater; Speaker Mode; Ch.Name; Bluetooth; GPS; CDT Scan; APRS Send; Ana Aprs Info; GPS Roaming; NoiseReduc(R); NoiseReduc(T). New: Main Channel Switch.
- Long Key PC: list of 55: Off; Voltage; Power; Talk Around; Reverse; Encrypt/Scram; Call; VFO/MR; Scan; AM/FM; Record Switch; Record; SMS; Dial; GPS Information; Main Channel Switch; Hot Key 1, Hot Key 2 ... Hot Key 6 (6 choices); Work Alone; Nuisance Delete; Digital Monitor; Sub CH On/Off; Priority Zone; VFO Scan; Enhanced Sound; LastCall Reply; Channel Type Switch; Ranging; Roaming; Channel Ranging; Max Volume; Slot Set; APRS Type Switch; Zone Select; A Channel Mute; B Channel Mute; Roaming Setting; APRS Setting; Zone+; Zone-; Repeater; Speaker Mode; Ch.Name; Bluetooth; GPS; CDT Scan; APRS Send; Ana Aprs Info; GPS Roaming; NoiseReduc(R); NoiseReduc(T). New: Hot Key 1.
- Long Key PD: list of 55: Off; Voltage; Power; Talk Around; Reverse; Encrypt/Scram; Call; VFO/MR; Scan; AM/FM; Record Switch; Record; SMS; Dial; GPS Information; Main Channel Switch; Hot Key 1, Hot Key 2 ... Hot Key 6 (6 choices); Work Alone; Nuisance Delete; Digital Monitor; Sub CH On/Off; Priority Zone; VFO Scan; Enhanced Sound; LastCall Reply; Channel Type Switch; Ranging; Roaming; Channel Ranging; Max Volume; Slot Set; APRS Type Switch; Zone Select; A Channel Mute; B Channel Mute; Roaming Setting; APRS Setting; Zone+; Zone-; Repeater; Speaker Mode; Ch.Name; Bluetooth; GPS; CDT Scan; APRS Send; Ana Aprs Info; GPS Roaming; NoiseReduc(R); NoiseReduc(T). New: Hot Key 2.
- Long Key Push(CH selector): list of 55: Off; Voltage; Power; Talk Around; Reverse; Encrypt/Scram; Call; VFO/MR; Scan; AM/FM; Record Switch; Record; SMS; Dial; GPS Information; Main Channel Switch; Hot Key 1, Hot Key 2 ... Hot Key 6 (6 choices); Work Alone; Nuisance Delete; Digital Monitor; Sub CH On/Off; Priority Zone; VFO Scan; Enhanced Sound; LastCall Reply; Channel Type Switch; Ranging; Roaming; Channel Ranging; Max Volume; Slot Set; APRS Type Switch; Zone Select; A Channel Mute; B Channel Mute; Roaming Setting; APRS Setting; Zone+; Zone-; Repeater; Speaker Mode; Ch.Name; Bluetooth; GPS; CDT Scan; APRS Send; Ana Aprs Info; GPS Roaming; NoiseReduc(R); NoiseReduc(T). New: Off.

### Optional Setting, tab Other

- Address Book Is Sent With Its Own Code: list of 2: Off; On. New: Off.
- TOT: list of 9: Off; 30s, 60s ... 240s (8 choices). New: Off.
- TOT rekey time[s]: list of 256: Off; 1, 2 ... 255 (255 choices). New: Off.
- TOT Predict: list of 2: Off; On. New: Off.
- Language: list of 1: English. New: English.
- Frequency Step: list of 10: 2.5K; 5K; 6.25K; 8.33K; 10K; 12.5K; 20K; 25K; 30K; 50K. New: 5K.
- SQL Level(A): list of 6: Off; 1; 2; 3; 4; 5. New: Off.
- SQL Level(B): list of 6: Off; 1; 2; 3; 4; 5. New: Off.
- TBST: list of 4: 1000Hz; 1450Hz; 1750Hz; 2100Hz. New: 1000Hz.
- Analog Call Hold Time[s]: list of 31: 0, 1 ... 30 (31 choices). New: 0.
- Priority Zone A: list that depends on the codeplug or on other settings: the zones.
- Priority Zone B: list that depends on the codeplug or on other settings: the zones.
- Weather Alarm: list of 2: Off; On. New: Off.
- Microphone Speaker Path: list of 2: Master; Slave. New: Master.
- Fan Open: list of 3: Ptt; temperature; BOTH. New: Ptt.
- Speaker Mode: list of 3: Microphone; Radio; Both. New: Microphone.
- Encryption Type: list of 2: Common; Extend Encryption. New: Extend Encryption.
- Weather Channel: list of 10: 1, 2 ... 10 (10 choices). New: 1.
- HandOpMode: list of 2: Serial port detection; Level detection. New: Serial port detection.

### Optional Setting, tab Digital Func

- Group Call Hold Time: list of 32: 1s, 2s ... 30s (30 choices); 30min; Infinite. New: 1s.
- Private Call Hold Time: list of 32: 1s, 2s ... 30s (30 choices); 30min; Infinite. New: 1s.
- Manual Dial -Group TG Hold Time: list of 32: 1s, 2s ... 30s (30 choices); 30min; Infinite. New: 1s.
- Manual Dial -Private TG Hold Time: list of 32: 1s, 2s ... 30s (30 choices); 30min; Infinite. New: 1s.
- Voice header repetitions: list of 7: 2, 3 ... 8 (7 choices). New: 2.
- TX preamble duration: list of 41: 0ms, 60ms ... 2400ms (41 choices). New: 0ms.
- Filter Own ID In MissCall: list of 2: Off; On. New: Off.
- Digital Remote Stun&Kill: list of 2: Off; On. New: Off.
- Digital Monitor: list of 3: Off; Single Slot; Double Slot. New: Off.
- Digital Monitor CC: list of 2: Any; Same. New: Any.
- Digital Monitor ID: list of 2: Any; Same. New: Any.
- Monitor Slot Hold: list of 2: Off; On. New: Off.
- Remote Monitor: list of 2: Off; On. New: Off.
- SMS Format: list of 3: M-SMS; H-SMS; DMR Standard. New: M-SMS.

### Optional Setting, tab Power-on

- Power-on Interface: list of 3: Default Interface; Custom Char; Custom Picture. New: Default Interface.
- Power-on Password: list of 2: Off; On. New: Off.
- Power-on Password Char: text, checked by the CPS, up to 8 characters.
- Default Startup Channel: list of 2: Off; On. New: Off.
- Startup Zone A: list that depends on the codeplug or on other settings: the zones. Only when Default Startup Channel is On.
- Startup Channel A: list that depends on the codeplug or on other settings: VFO and the channels of the zone. Only when Default Startup Channel is On.
- Startup Zone B: list that depends on the codeplug or on other settings: the zones. Only when Default Startup Channel is On.
- Startup Channel B: list that depends on the codeplug or on other settings: VFO and the channels of the zone. Only when Default Startup Channel is On.

### Optional Setting, tab Alert Tone

- SMS Alert: list of 2: None; Ring. New: None.
- Call Alert: list of 2: None; Ring. New: None.
- Digi Call ResetTone: list of 2: Off; On. New: Off.
- Talk Permit: list of 4: Off; Digital; Analog; Digital&Analog. New: Off.
- Key Tone: list of 11: Off; 1, 2 ... 8 (8 choices); With The Receive Tone A; With The Receive Tone B. New: Off.
- Digi Idle Channel Tone: list of 4: Off; Type 1; Type 2; Type 3. New: Off.
- Startup Sound: list of 2: Off; On. New: Off.
- Ana Idle Channel Tone: list of 2: Off; On. New: Off.
- plug-in recording tone: list of 2: Off; On. New: Off.
- Idle Channel Tone, First Tone Frequency[Hz]: text, checked by the CPS, from 0 to 3000.
- Idle Channel Tone, Second Tone Frequency[Hz]: text, checked by the CPS, from 0 to 3000.
- Idle Channel Tone, Third Tone Frequency[Hz]: text, checked by the CPS, from 0 to 3000.
- Idle Channel Tone, Fourth Tone Frequency[Hz]: text, checked by the CPS, from 0 to 3000.
- Idle Channel Tone, Fifth Tone Frequency[Hz]: text, checked by the CPS, from 0 to 3000.
- Call Reset Tone, First Tone Frequency[Hz]: text, checked by the CPS, from 0 to 3000.
- Call Reset Tone, Second Tone Frequency[Hz]: text, checked by the CPS, from 0 to 3000.
- Call Reset Tone, Third Tone Frequency[Hz]: text, checked by the CPS, from 0 to 3000.
- Call Reset Tone, Fourth Tone Frequency[Hz]: text, checked by the CPS, from 0 to 3000.
- Call Reset Tone, Fifth Tone Frequency[Hz]: text, checked by the CPS, from 0 to 3000.
- Idle Channel Tone, First Tone Period[10ms]: text, checked by the CPS, from 0 to 200.
- Idle Channel Tone, Second Tone Period[10ms]: text, checked by the CPS, from 0 to 200.
- Idle Channel Tone, Third Tone Period[10ms]: text, checked by the CPS, from 0 to 200.
- Idle Channel Tone, Fourth Tone Period[10ms]: text, checked by the CPS, from 0 to 200.
- Idle Channel Tone, Fifth Tone Period[10ms]: text, checked by the CPS, from 0 to 200.
- Call Reset Tone, First Tone Period[10ms]: text, checked by the CPS, from 0 to 200.
- Call Reset Tone, Second Tone Period[10ms]: text, checked by the CPS, from 0 to 200.
- Call Reset Tone, Third Tone Period[10ms]: text, checked by the CPS, from 0 to 200.
- Call Reset Tone, Fourth Tone Period[10ms]: text, checked by the CPS, from 0 to 200.
- Call Reset Tone, Fifth Tone Period[10ms]: text, checked by the CPS, from 0 to 200.
- Call Permit Tone, First Tone Frequency[Hz]: text, checked by the CPS, from 0 to 3000.
- Call Permit Tone, Second Tone Frequency[Hz]: text, checked by the CPS, from 0 to 3000.
- Call Permit Tone, Third Tone Frequency[Hz]: text, checked by the CPS, from 0 to 3000.
- Call Permit Tone, Fourth Tone Frequency[Hz]: text, checked by the CPS, from 0 to 3000.
- Call Permit Tone, Fifth Tone Frequency[Hz]: text, checked by the CPS, from 0 to 3000.
- Call Permit Tone, First Tone Period[10ms]: text, checked by the CPS, from 0 to 200.
- Call Permit Tone, Second Tone Period[10ms]: text, checked by the CPS, from 0 to 200.
- Call Permit Tone, Third Tone Period[10ms]: text, checked by the CPS, from 0 to 200.
- Call Permit Tone, Fourth Tone Period[10ms]: text, checked by the CPS, from 0 to 200.
- Call Permit Tone, Fifth Tone Period[10ms]: text, checked by the CPS, from 0 to 200.

### Optional Setting, tab Display

- Brightness: list of 5: 1; 2; 3; 4; 5. New: 1.
- Backlight Delay of TX[s]: list of 31: Off; 1, 2 ... 30 (30 choices). New: Off.
- Menu Exit Time[s]: list of 12: 5, 10 ... 60 (12 choices). New: 30.
- Time Display: list of 2: Off; On. New: Off.
- Last Caller: list of 4: Off; Display ID; Display Callsign; Show Both. New: Off.
- Call Display Mode: list of 2: Name Based; Call Sign Based. New: Name Based.
- Call Sign Display Color: list of 7: ORANGE; Red; Yellow; Green; Turquoise; Blue; White. New: ORANGE.
- Call End Prompt Box: list of 2: Off; On. New: Off.
- Display Channel Number: list of 2: Actual Channel Number; Sequence Number In Zone. New: Actual Channel Number.
- Display Current Contact: list of 2: Off; On. New: Off.
- Standby Char Color: list of 8: White; Black; Orange; Red; Yellow; Green; Turquoise; Blue. New: White.
- Standby BK Picture: list of 3: Default; Custom1; Custom2. New: Default.
- Show Last Call On Launch: list of 2: Off; On. New: Off.
- Separate display: list of 2: Off; On. New: Off.
- CH Switching Keeps Last Caller: list of 2: Off; On. New: Off.
- A Channel Name Color: list of 7: ORANGE; Red; Yellow; Green; Turquoise; Blue; White. New: ORANGE.
- B Channel Name Color: list of 7: ORANGE; Red; Yellow; Green; Turquoise; Blue; White. New: ORANGE.
- A Zone Name Colour: list of 7: ORANGE; Red; Yellow; Green; Turquoise; Blue; White. New: ORANGE.
- B Zone Name Colour: list of 7: ORANGE; Red; Yellow; Green; Turquoise; Blue; White. New: ORANGE.
- Display channel type: list of 2: Off; On. New: Off.
- Display time slot: list of 2: Off; On. New: Off.
- Display color code: list of 2: Off; On. New: Off.
- Date Display Format: list of 2: yyyy/m/d; d/m/yyyy. New: yyyy/m/d.
- Volume Bar: list of 2: Off; On. New: Off.

### Optional Setting, tab GPS/Ranging

- GPS: list of 2: Off; On. New: Off.
- Get GPS Positioning: list of 2: Off; On. New: Off.
- Time Zone: list of 32: UTC-12:00; UTC-11:00; UTC-10:00; UTC-09:00; UTC-08:00; UTC-07:00; UTC-06:00; UTC-05:00; UTC-04:00; UTC-03:30; UTC-03:00; UTC-02:00; UTC-01:00; UTC; UTC+01:00; UTC+02:00; UTC+03:00; UTC+03:30; UTC+04:00; UTC+04:30; UTC+05:00; UTC+05:30; UTC+05:45; UTC+06:00; UTC+07:00; UTC+08:00; UTC+08:30; UTC+09:00; UTC+10:00; UTC+11:00; UTC+12:00; UTC+13:00. New: UTC-12:00.
- Ranging Interval[s]: list of 251: 5, 6 ... 255 (251 choices). New: 5.
- Distance Unit: list of 2: Metric; Inch System. New: Metric.
- GPS Template Information: list of 2: Off; On. New: Off.
- GPS Mode: list of 3: GPS; BDS; GPS+BDS. New: GPS.
- GPS Roaming: list that depends on the codeplug or on other settings: Off, On. Only when GPS is On.
- GPS Template Text: text, any letters, up to 32 characters.

### Optional Setting, tab VFO Scan

- VFO Scan Type: list of 3: TO; CO; SE. New: TO.
- VFO Scan Start Freq(UHF): text, checked by the CPS, from 400.00000 to 435.00000.
- VFO Scan End Freq(UHF): text, checked by the CPS, from 440.00000 to 480.00000.
- VFO Scan Start Freq(VHF): text, checked by the CPS, from 136.00000 to 150.00000.
- VFO Scan End Freq(VHF): text, checked by the CPS, from 152.00000 to 174.00000.

### Optional Setting, tab Auto repeater

- Auto Repeater A: list of 3: Off; Positive; Negative. New: Off.
- Auto Repeater B: list of 3: Off; Positive; Negative. New: Off.
- Auto Repeater(UHF): list that depends on the codeplug or on other settings: Off and the offset frequencies.
- Auto Repeater(VHF): list that depends on the codeplug or on other settings: Off and the offset frequencies.
- Repeater Check: list of 2: Off; On. New: Off.
- Repeater check Interval Set: list of 10: 5, 10 ... 50 (10 choices). New: 5.
- Repeater Check Reconnections: list of 3: 1; 2; 3. New: 1.
- Repeater Out of Range Notify: list of 3: Off; Bell; Voice. New: Off.
- Out of Range Notify(Times): list of 10: 1, 2 ... 10 (10 choices). New: 1.
- Auto Roaming: list of 2: Off; On. New: Off.
- Auto Roaming Start Condition: list of 2: Fixed time; Repeater Check. New: Fixed time.
- Auto Roaming at Fixed Time[m]: list of 256: 1, 2 ... 256 (256 choices). New: 1.
- Roaming Effect Wait[s]: list of 31: Off; 1, 2 ... 30 (30 choices). New: Off.
- Roaming Zone: list that depends on the codeplug or on other settings: the roaming zones.
- Min Freq Of Auto Repeater(VHF): text, checked by the CPS, from 136.00000 to 150.00000.
- Max Freq Of Auto Repeater(VHF): text, checked by the CPS, from 152.00000 to 174.00000.
- Min Freq Of Auto Repeater(UHF): text, checked by the CPS, from 400.00000 to 435.00000.
- Max Freq Of Auto Repeater(UHF): text, checked by the CPS, from 440.00000 to 480.00000.
- Repeater mode: list of 2: Off; On. New: Off.
- Rep Cc Limit: list of 3: Off; Match Channel A Color Code; Match Channel B Color Code. New: Off.
- Rep Slot PathA: list of 3: Off; Channel A Fixed Time Slot 1; Channel A Fixed Time Slot 2. New: Off.
- Rep Slot PathB: list of 3: Off; Channel B Fixed Time Slot 1; Channel B Fixed Time Slot 2. New: Off.

### Optional Setting, tab Record

- Record Function: list of 2: Off; On. New: Off.

### Optional Setting, tab Volume/Audio

- Maximum Volume: list of 9: Indoors; 1, 2 ... 8 (8 choices). New: Indoors.
- Digi Mic Gain: list of 5: 1; 2; 3; 4; 5. New: 1.
- Enhanced Sound Quality: list of 2: Off; On. New: Off.
- Ana Mic Gain: list of 5: 1; 2; 3; 4; 5. New: 1.

### Optional Setting, tab Alert Tone 1

- Call End Tone, First Tone Frequency[Hz]: text, checked by the CPS, from 0 to 3000.
- Call End Tone, Second Tone Frequency[Hz]: text, checked by the CPS, from 0 to 3000.
- Call End Tone, Third Tone Frequency[Hz]: text, checked by the CPS, from 0 to 3000.
- Call End Tone, Fourth Tone Frequency[Hz]: text, checked by the CPS, from 0 to 3000.
- Call End Tone, Fifth Tone Frequency[Hz]: text, checked by the CPS, from 0 to 3000.
- Call End Tone, First Tone Period[10ms]: text, checked by the CPS, from 0 to 200.
- Call End Tone, Second Tone Period[10ms]: text, checked by the CPS, from 0 to 200.
- Call End Tone, Third Tone Period[10ms]: text, checked by the CPS, from 0 to 200.
- Call End Tone, Fourth Tone Period[10ms]: text, checked by the CPS, from 0 to 200.
- Call End Tone, Fifth Tone Period[10ms]: text, checked by the CPS, from 0 to 200.
- Call All Tone, First Tone Frequency[Hz]: text, checked by the CPS, from 0 to 3000.
- Call All Tone, Second Tone Frequency[Hz]: text, checked by the CPS, from 0 to 3000.
- Call All Tone, Third Tone Frequency[Hz]: text, checked by the CPS, from 0 to 3000.
- Call All Tone, Fourth Tone Frequency[Hz]: text, checked by the CPS, from 0 to 3000.
- Call All Tone, Fifth Tone Frequency[Hz]: text, checked by the CPS, from 0 to 3000.
- Call All Tone, First Tone Period[10ms]: text, checked by the CPS, from 0 to 200.
- Call All Tone, Second Tone Period[10ms]: text, checked by the CPS, from 0 to 200.
- Call All Tone, Third Tone Period[10ms]: text, checked by the CPS, from 0 to 200.
- Call All Tone, Fourth Tone Period[10ms]: text, checked by the CPS, from 0 to 200.
- Call All Tone, Fifth Tone Period[10ms]: text, checked by the CPS, from 0 to 200.

### Channel (window "Channel Information Edit", one for every line of the list)

- Channel Name: text, any letters, up to 16 characters.
- Receive Frequency: text, checked by the CPS, from 400.00000 to 480.00000.
- Transmit Frequency: text, checked by the CPS, from 400.00000 to 480.00000.
- Correct Frequency[Hz]: text, checked by the CPS, from 10 to 1270.
- Channel Type: list of 4: A-Analog; D-Digital; A+D TX A; D+A TX D. New: D-Digital.
- Transmit Power: list of 4: Low; Mid; High; Turbo. New: High.
- Band Width: list of 2: 12.5K; 25K. New: 12.5K.
- Busy Lock/TX Permit: list of 4: Always; ChannelFree; Different Color Code; Same Color Code. New: Always.
- Scan List: list that depends on the codeplug or on other settings: None and the scan lists.
- APRS Report Type: list of 3: Off; Analog; Digital. New: Off.
- Analog APRS PTT Mode: list that depends on the codeplug or on other settings: Off, Start Of Transmission, End Of Transmission. Only when APRS Report Type is Analog.
- Digital APRS PTT Mode: list that depends on the codeplug or on other settings: Off, On. Only when APRS Report Type is Digital.
- Digital APRS Report Channel: list that depends on the codeplug or on other settings: 1 to 8. Only when APRS Report Type is Digital.
- DMR MODE: list of 4: DMO/simplex; Repeater; DCDM/Double Slot; DCDM TS split. New: Repeater.
- Analog APRS Report Freq: list that depends on the codeplug or on other settings: 1 to 8. Only when APRS Report Type is Analog.
- CTCSS/DCS Decode: list of 3: Off; CTCSS; DCS. New: Off.
- CTCSS/DCS Encode: list of 3: Off; CTCSS; DCS. New: Off.
- Squelch Mode: list of 5: Carrier; CTCSS/DCS; Optional Signal; CTC/DCS&Optional Signal; CTC/DCS|Optional Signal. New: Carrier. Only when Optional Signal is DTMF.
- Optional Signal: list of 4: Off; DTMF; 2Tone; 5Tone. New: Off.
- DTMF ID: list that depends on the codeplug or on other settings: the DTMF codes. Only when Optional Signal is DTMF.
- 2Tone ID: list that depends on the codeplug or on other settings: the 2Tone codes. Only when Optional Signal is 2Tone.
- 5Tone ID: list that depends on the codeplug or on other settings: the 5Tone codes. Only when Optional Signal is 5Tone.
- PTT ID: list of 4: Off; Start; End; Start&End. New: Off. Only when Optional Signal is DTMF.
- Exclude Channel From Roaming: list of 2: Off; On. New: Off.
- Radio ID: list that depends on the codeplug or on other settings: the radio IDs.
- Color Code: list of 16: 0, 1 ... 15 (16 choices). New: 1.
- Slot: list of 2: Slot1; Slot2. New: Slot1.
- Receive Group List: list that depends on the codeplug or on other settings: None and the receive groups.
- Digital Encryption: list that depends on the codeplug or on other settings: Off, 1, 2 and so on; only when Encryption Type in Optional Setting, Other is Common.
- Extend Encryption Type: list of 2: AES; ARC4. New: AES.
- ARC4 Encryption Code: list that depends on the codeplug or on other settings: Off and the ARC4 codes. Only when Extend Encryption Type is ARC4.
- AES Digital Encryption: list that depends on the codeplug or on other settings: Off and the AES codes.
- Random key: list of 2: Off; On. New: Off.
- Multiple key: list of 2: Off; On. New: Off.
- TX Interrupt: list of 3: Off; Low priority; High priority. New: Off.
- SMS Forbid: list of 2: Off; On. New: Off.
- PTT Prohibit: tick box; not ticked in a new codeplug.
- APRS RX: tick box; not ticked in a new codeplug.
- Talk Around(Simplex): tick box; not ticked in a new codeplug.
- Work Alone: tick box; not ticked in a new codeplug.
- Auto Scan: tick box; not ticked in a new codeplug.
- DataACK Disable: tick box; not ticked in a new codeplug.
- Send Talker Alias: tick box; not ticked in a new codeplug.
- TDMA Adaptive: tick box; not ticked in a new codeplug.
- Call Confirmation: tick box; not ticked in a new codeplug.
- SMS Confirmation: tick box; not ticked in a new codeplug.
- Ranging: tick box; not ticked in a new codeplug.
- BT Hands Free: tick box; not ticked in a new codeplug.
- Decode Tone: list that depends on the codeplug or on other settings. Only when CTCSS/DCS Decode is DCS.
- Encode Tone: list that depends on the codeplug or on other settings. Only when CTCSS/DCS Encode is DCS.
- Scrambler Set: list of 13: Off; 3.3k, 3.2k ... 2.5k (9 choices); 4.095k; 3.458k; customize. New: Off.
- Custom Scrambler: list of 29: 1.3k, 1.4k ... 4.1k (29 choices). Only when Scrambler Set is customize.
- Compander: tick box; not ticked in a new codeplug.
- Reverse: tick box; not ticked in a new codeplug.
- 2TONE Decode: list that depends on the codeplug or on other settings (3 choices in the filled baseline). Only when Optional Signal is 2Tone.
- Custom CTCSS: text, checked by the CPS, from 62.0 to 260.0.
- R5toneBot: list that depends on the codeplug or on other settings: the 5Tone codes and customize. Only when Optional Signal is 5Tone.
- R5ToneEot: list that depends on the codeplug or on other settings: the 5Tone codes and customize. Only when Optional Signal is 5Tone.

### Zone (window "Zone Edit", one for every line of the list)

- Zone Name: text, any letters, up to 16 characters.
- Zone Hide: tick box; not ticked in a new codeplug.
- A Channel: list that depends on the codeplug or on other settings: the members.
- B Channel: list that depends on the codeplug or on other settings: the members.
- table with 23 lines in view: available: No., available: Name
- table with 23 lines in view: member: No., member: Name

### Scan List (window "Scan Edit", one for every line of the list)

- Scan List Name: text, any letters, up to 16 characters.
- Priority Channel Select: list of 4: Off; Priority Channel Select1; Priority Channel Select2; Priority Channel Select1 + Priority Channel Select2. New: Off.
- Priority Channel 1: list that depends on the codeplug or on other settings: Off, Current Channel and the members. Only when Priority Channel Select is Priority Channel Select1.
- Priority Channel 2: list that depends on the codeplug or on other settings: Off, Current Channel and the members. Only when Priority Channel Select is Priority Channel Select2.
- Revert Channel: list of 8: Selected; Selected + TalkBack; Priority Channel Select1; Priority Channel Select2; Last Called; Last Used; Priority Channel Select1 + TalkBack; Priority Channel Select2 + TalkBack. New: Selected.
- Look Back Time A[s]: list of 46: 0.5, 0.6 ... 5.0 (46 choices). New: 2.0.
- Look Back Time B[s]: list of 46: 0.5, 0.6 ... 5.0 (46 choices). New: 3.0.
- Dropout Delay Time[s]: list of 50: 0.1, 0.2 ... 5.0 (50 choices). New: 3.1.
- Dwell Time[s]: list of 50: 0.1, 0.2 ... 5.0 (50 choices). New: 3.1.
- Digi Group Hold Times: list of 32: 1s, 2s ... 30s (30 choices); 30min; Infinite. New: 1s.
- Digi Pri Hold Times: list of 32: 1s, 2s ... 30s (30 choices); 30min; Infinite. New: 1s.
- table with 20 lines in view: available: No., available: Name
- table with 20 lines in view: member: No., member: Name

### Roaming Channel (window "Roaming Channel Edit", one for every line of the list)

- fast select: shown only, or used to search
- Receive Frequency: text, checked by the CPS, from 400.00000 to 480.00000.
- Transmit Frequency: text, checked by the CPS, from 400.00000 to 480.00000.
- Name: text, any letters, up to 16 characters.
- Color Code: list of 17: 0, 1 ... 15 (16 choices); No Use. New: 0.
- Slot: list of 3: Slot1; Slot2; No Use. New: Slot1.

### Roaming Zone (window "Roaming Zone Edit", one for every line of the list)

- Roaming Zone Name: text, any letters, up to 16 characters.
- table with 23 lines in view: available: No., available: Name
- table with 23 lines in view: member: No., member: Name

### Receive Group Call List (window "Receive Group Call List Edit", one for every line of the list)

- Receive Group Name: text, any letters, up to 16 characters.
- table with 15 lines in view: available: Name, available: TG/DMR ID
- table with 15 lines in view: member: Name, member: TG/DMR ID

### AM Air (window "AM Channel Edit", one for every line of the list)

- Frequency[MHz]: text, checked by the CPS, from 108.00000 to 145.00000.
- Scan: list of 2: Del; Add. New: Add.
- Name: text, any letters, up to 16 characters.

### FM (window "FM Channel Edit", one for every line of the list)

- Frequency[MHz]: text, checked by the CPS, from 88.00 to 108.00.
- Scan: list of 2: Del; Add. New: Add.

### Device Information (window "Device Information")

- Model: shown only, or used to search
- Band: shown only, or used to search
- Version: shown only, or used to search

### GPS Roaming (window "ZONE_BARS", one for every line of the list)

- OnOff: list of 2: Off; On. New: On.
- Zone: list that depends on the codeplug or on other settings: the zones and Off.
- Radius: text, checked by the CPS, from 1 to 30000.
- Latitude Degree: list of 91: 0, 1 ... 90 (91 choices). New: 0.
- Latitude Minute: text, checked by the CPS, from 0 to 5999.
- North or South: list of 2: N; S. New: N.
- Longtitude Degree: list of 181: 0, 1 ... 180 (181 choices). New: 0.
- Longtitude Minute: text, checked by the CPS, from 0 to 5999.
- East or West: list of 2: E; W. New: E.

### GPS Roaming, tab ddd.ddddd (window "ZONE_BARS", one for every line of the list)

- Latitude Degree: text, checked by the CPS, from 0.00000 to 90.00000.
- North or South: list of 2: N; S. New: N.
- Longtitude Degree: text, checked by the CPS, from 0.00000 to 180.00000.
- East or West: list of 2: E; W. New: E.

### Radio ID List (window "Radio ID Edit", one for every line of the list)

- Radio ID: text, checked by the CPS, from 1 to 16776415.
- Radio ID Name: text, any letters, up to 26 characters.

### Contact/Talk Groups (window "Contact/Talk Groups Edit", one for every line of the list)

- Name: text, any letters, up to 16 characters.
- Call Type: list of 3: Private Call; Group Call; All Call. New: Group Call.
- TG/DMR ID: text, checked by the CPS, from 1 to 16776415.
- Call Alert: list that depends on the codeplug or on other settings: None and Online Alert for a group; None, Ring and Online Alert for a person.

### Prefabricated SMS (window "Prefabricated SMS Edit", one for every line of the list)

- Content: text, any letters, up to 100 characters.

### Encryption Code (window "Encryption Code", one for every line of the list)

- Encryption Id: text, checked by the CPS, up to 4 characters.
- Encryption Key: text, checked by the CPS, up to 4 characters.

### AES Encryption Code (window "Encryption Code", one for every line of the list)

- Encryption Id: text, checked by the CPS, from 1 to 255.
- Encryption Key: text, checked by the CPS, up to 64 characters.

### ARC4 Encryption Code (window "ARC4 Encryption Code", one for every line of the list)

- No.: text, checked by the CPS, from 1 to 255.
- Encryption ID: text, checked by the CPS, up to 10 characters.

### Digital Contact List 1 (window "Digital Contact Edit", one for every line of the list)

- Name: text, any letters, up to 16 characters.
- Call Type: list of 3: Private Call; Group Call; All Call. New: Private Call.
- TG/DMR ID: text, checked by the CPS, from 1 to 16776415.
- Call Alert: list of 3: None; Ring; Online Alert. New: None.
- City: text, any letters, up to 15 characters.
- Repeater Number: text, checked by the CPS, up to 8 characters.
- State/Prov: text, any letters, up to 16 characters.
- Country: text, any letters, up to 16 characters.
- Remarks: text, any letters, up to 16 characters.

### Friend List (window "Friend List Edit")

- DMR ID (search): shown only, or used to search
- Name (search): shown only, or used to search
- Call Sign (search): shown only, or used to search
- found contacts: shown only, or used to search
- table with 22 lines in view: No., Name, column 3, column 4

### Talk Alias Settings (window "Talk Alias Settings")

- Alias Display Priority: list of 3: Off; Contact Alias; Air Alias. New: Off.
- Alias Data Format: list of 3: ISO 8; ISO 7; Unicode. New: ISO 8.

### Analog Address Book (window "Analog Address Book Edit", one for every line of the list)

- Number: text, checked by the CPS, up to 9 characters.
- Name: text, any letters, up to 15 characters.

### DTMF Setting (window "DTMF")

- DTMF Transmitting Time: list of 5: 50Millisecond; 100Millisecond; 200Millisecond; 300Millisecond; 500Millisecond. New: 100Millisecond.
- DTMF Self ID: text, checked by the CPS, up to 3 characters.
- DTMF Interval Character: list of 6: A; B; C; D; *; #. New: *.
- Group Code: list of 7: Off; A; B; C; D; *; #. New: A.
- Decoding Response: list of 3: None; Beep Tone; Beep Tone & Respond. New: None.
- First Digit Time[ms]: list of 251: 0, 10 ... 2500 (251 choices). New: 200.
- Pretime[ms]: list of 250: 10, 20 ... 2500 (250 choices). New: 200.
- Auto Reset Time[s]: list of 251: 0, 1 ... 250 (251 choices). New: 10.
- Time-Lapse After Encode[ms]: list of 250: 10, 20 ... 2500 (250 choices). New: 200.
- PTT ID Pause Time[s]: list of 247: Off; 5, 6 ... 250 (246 choices). New: 250. Only when Auto Reset Time[s] is 250.
- D Code Pause: list of 17: Off; 1Second, 2Second ... 16Second (16 choices). New: 10Second.
- M1: text, checked by the CPS, up to 14 characters.
- M2: text, checked by the CPS, up to 14 characters.
- M3: text, checked by the CPS, up to 14 characters.
- M4: text, checked by the CPS, up to 14 characters.
- M5: text, checked by the CPS, up to 14 characters.
- M6: text, checked by the CPS, up to 14 characters.
- M7: text, checked by the CPS, up to 14 characters.
- M8: text, checked by the CPS, up to 14 characters.
- M9: text, checked by the CPS, up to 14 characters.
- M10: text, checked by the CPS, up to 14 characters.
- M11: text, checked by the CPS, up to 14 characters.
- M12: text, checked by the CPS, up to 14 characters.
- M13: text, checked by the CPS, up to 14 characters.
- M14: text, checked by the CPS, up to 14 characters.
- M15: text, checked by the CPS, up to 14 characters.
- M16: text, checked by the CPS, up to 14 characters.
- Side Tone: tick box; not ticked in a new codeplug.
- PTT ID: tick box; not ticked in a new codeplug.
- PTT ID Starting(BOT): text, checked by the CPS, up to 16 characters.
- PTT ID Ending(EOT): text, checked by the CPS, up to 16 characters.
- Remotely Kill: text, checked by the CPS, up to 16 characters.
- Remotely Stun: text, checked by the CPS, up to 16 characters.

### 2Tone Setting (window "2Tone")

- 1st Tone Duration[s]: list of 96: 0.5, 0.6 ... 10.0 (96 choices). New: 0.5.
- 2nd Tone Duration[s]: list of 96: 0.5, 0.6 ... 10.0 (96 choices). New: 0.5.
- Long Tone Duration[s]: list of 96: 0.5, 0.6 ... 10.0 (96 choices). New: 1.0.
- Gap Time[ms]: list of 21: 0, 100 ... 2000 (21 choices). New: 0.
- Auto Reset Time[s]: list of 251: 0, 1 ... 250 (251 choices). New: 10.
- Side Tone: tick box; not ticked in a new codeplug.
- table with 12 lines in view: 1st Tone Frequency[Hz], 2nd Tone Frequency[Hz], Name

### 5Tone Setting (window "5Tone")

- Information ID NO.: list of 16: 1, 2 ... 16 (16 choices). New: 1.
- Self ID: text, checked by the CPS, up to 7 characters.
- Decode Standard: list of 15: ZVEI1; ZVEI2; ZVEI3; PZVEI; DZVEI; PDZVEI; CCIR1; CCIR2; PCCIR; EEA; EURO SIGNAL; NATEL; MODAT; CCITT; EIA. New: ZVEI1.
- Decoding Response: list of 3: None; Beep Tone; Beep Tone & Respond. New: None.
- Time Of Decode Tone[ms]: list of 71: 30, 31 ... 100 (71 choices). New: 70.
- Decode Time[ms]: list of 201: 0, 10 ... 2000 (201 choices). New: 20.
- Pretime[ms]: list of 255: 10, 20 ... 2550 (255 choices). New: 200.
- Auto Reset Time[s]: list of 251: 0, 1 ... 250 (251 choices). New: 10.
- Time-Lapse After Encode[ms]: list of 255: 10, 20 ... 2550 (255 choices). New: 200.
- PTT ID Pause Time[s]: list of 72: Off; 5, 6 ... 75 (71 choices). New: 10. Only when Auto Reset Time[s] is 250.
- Information Function Option: list of 7: Squelch Off; Call All; Emergency Alarm; Remotely Kill; Remotely Stun; Remotely Wake Up; Msg Group. New: Squelch Off. Only when Information ID is 23456.
- Information Decoding Response: list that depends on the codeplug or on other settings: None, Beep Tone, Beep Tone & Respond. Only when Information ID is 23456.
- Information ID: text, checked by the CPS, up to 7 characters.
- Information Function Name: text, any letters, up to 7 characters. Only when Information ID is 23456 and Information Function Option is Call All.
- 5TONE Dec Units 1: tick box; not ticked in a new codeplug.
- 5TONE Dec Units 2: tick box; not ticked in a new codeplug.
- 5TONE Dec Units 3: tick box; not ticked in a new codeplug.
- 5TONE Dec Units 4: tick box; not ticked in a new codeplug.
- 5TONE Dec Units 5: tick box; not ticked in a new codeplug.
- 5TONE Dec Units 6: tick box; not ticked in a new codeplug.
- 5TONE Dec Units 7: tick box; not ticked in a new codeplug.
- Disp AnyId: tick box; not ticked in a new codeplug.
- First Tone Length[ms]: list of 255: 10, 20 ... 2550 (255 choices). New: 200.
- Stop Code: list of 5: Off; B; C; D; F. New: Off.
- Stop Time Length[ms]: list of 256: 0, 10 ... 2550 (256 choices). Only when Stop Code is B.
- First Tone Length After Stop[ms]: list of 251: 0, 10 ... 2500 (251 choices). New: 0.
- Side Tone: tick box; not ticked in a new codeplug.
- standard (shown only): shown only, or used to search
- BOT Encode ID: text, checked by the CPS, up to 12 characters.
- EOT Encode ID: text, checked by the CPS, up to 12 characters.
- BOT Standard: list of 15: ZVEI1; ZVEI2; ZVEI3; PZVEI; DZVEI; PDZVEI; CCIR1; CCIR2; PCCIR; EEA; EURO SIGNAL; NATEL; MODAT; CCITT; EIA. New: ZVEI1. Only when BOT Encode ID is 34567.
- BOT Time Of Tone[ms]: list of 71: 30, 31 ... 100 (71 choices). New: 70. Only when BOT Encode ID is 34567.
- EOT Standard: list of 15: ZVEI1; ZVEI2; ZVEI3; PZVEI; DZVEI; PDZVEI; CCIR1; CCIR2; PCCIR; EEA; EURO SIGNAL; NATEL; MODAT; CCITT; EIA. New: ZVEI1. Only when EOT Encode ID is 45678.
- EOT Time Of Tone[ms]: list of 71: 30, 31 ... 100 (71 choices). New: 70. Only when EOT Encode ID is 45678.
- table with 7 lines in view: Encode ID, Encode Standard, Time Of Encode Tone[ms], Name

### APRS (window "APRS")

- Manual TX Interval[s]: list of 256: 0, 1 ... 255 (256 choices). New: 0.
- APRS Auto TX Interval[s]: list of 256: Off; 60, 75 ... 3870 (255 choices). New: Off.
- Support For Roaming: list of 2: Off; On. New: Off.
- Fixed Location Beacon: list of 2: Off; On. New: Off.
- Aprs Alt Data unit: list of 2: Feet; Meter. New: Feet.
- AprsDisTime: list of 14: 3S, 4S ... 15S (13 choices); Infinity. New: 3S.
- APRS TX Tone: list of 2: Off; On. New: Off.
- TOCALL: text, checked by the CPS, up to 6 characters.
- TOCALL SSID: list of 16: 0, -1 ... -15 (16 choices). New: 0.
- Your Call Sign: text, checked by the CPS, up to 6 characters.
- Your SSID: list of 16: 0, -1 ... -15 (16 choices). New: 0.
- APRS Symbol Table: text, checked by the CPS, up to 1 characters.
- APRS Map Icon: text, checked by the CPS, up to 1 characters.
- Digipeater Path: text, any letters, up to 20 characters.
- Enter Your Sending Text: text, any letters, up to 60 characters.
- Aprs Alt Data: text, checked by the CPS, from 0 to 9999.
- Latitude: text, checked by the CPS. Only when Fixed Location Beacon is On.
- North or South: list of 2: N; S. New: S. Only when Fixed Location Beacon is On.
- Longitude: text, checked by the CPS. Only when Fixed Location Beacon is On.
- East or West Hemisphere: list of 2: E; W. New: W. Only when Fixed Location Beacon is On.
- Report Channel 1: list that depends on the codeplug or on other settings: Current Channel, the channels, Channel VFO A and B.
- Report Channel 2: list that depends on the codeplug or on other settings: Current Channel, the channels, Channel VFO A and B.
- Report Channel 3: list that depends on the codeplug or on other settings: Current Channel, the channels, Channel VFO A and B.
- Report Channel 4: list that depends on the codeplug or on other settings: Current Channel, the channels, Channel VFO A and B.
- Report Channel 5: list that depends on the codeplug or on other settings: Current Channel, the channels, Channel VFO A and B.
- Report Channel 6: list that depends on the codeplug or on other settings: Current Channel, the channels, Channel VFO A and B.
- Report Channel 7: list that depends on the codeplug or on other settings: Current Channel, the channels, Channel VFO A and B.
- Report Channel 8: list that depends on the codeplug or on other settings: Current Channel, the channels, Channel VFO A and B.
- Report Slot 1: list of 3: Channel Slot; Slot1; Slot2. New: Channel Slot.
- Report Slot 2: list of 3: Channel Slot; Slot1; Slot2. New: Channel Slot.
- Report Slot 3: list of 3: Channel Slot; Slot1; Slot2. New: Channel Slot.
- Report Slot 4: list of 3: Channel Slot; Slot1; Slot2. New: Channel Slot.
- Report Slot 5: list of 3: Channel Slot; Slot1; Slot2. New: Channel Slot.
- Report Slot 6: list of 3: Channel Slot; Slot1; Slot2. New: Channel Slot.
- Report Slot 7: list of 3: Channel Slot; Slot1; Slot2. New: Channel Slot.
- Report Slot 8: list of 3: Channel Slot; Slot1; Slot2. New: Channel Slot.
- APRS TG 1: text, checked by the CPS, from 1 to 16776415.
- APRS TG 2: text, checked by the CPS, from 1 to 16776415.
- APRS TG 3: text, checked by the CPS, from 1 to 16776415.
- APRS TG 4: text, checked by the CPS, from 1 to 16776415.
- APRS TG 5: text, checked by the CPS, from 1 to 16776415.
- APRS TG 6: text, checked by the CPS, from 1 to 16776415.
- APRS TG 7: text, checked by the CPS, from 1 to 16776415.
- APRS TG 8: text, checked by the CPS, from 1 to 16776415.
- Call Type 1: list of 3: Private Call; Group Call; All Call. New: Private Call.
- Call Type 2: list of 3: Private Call; Group Call; All Call. New: Private Call.
- Call Type 3: list of 3: Private Call; Group Call; All Call. New: Private Call.
- Call Type 4: list of 3: Private Call; Group Call; All Call. New: Private Call.
- Call Type 5: list of 3: Private Call; Group Call; All Call. New: Private Call.
- Call Type 6: list of 3: Private Call; Group Call; All Call. New: Private Call.
- Call Type 7: list of 3: Private Call; Group Call; All Call. New: Private Call.
- Call Type 8: list of 3: Private Call; Group Call; All Call. New: Private Call.
- Repeater Activation Delay[ms]: list of 11: Off; 100, 200 ... 1000 (10 choices). New: Off.
- Transmission Frequency2[MHz]: text, checked by the CPS, from 136.00000 to 174.00000.
- Transmission Frequency5[MHz]: text, checked by the CPS, from 136.00000 to 174.00000.
- Transmission Frequency8[MHz]: text, checked by the CPS, from 136.00000 to 174.00000.
- Transmission Frequency3[MHz]: text, checked by the CPS, from 136.00000 to 174.00000.
- Transmission Frequency6[MHz]: text, checked by the CPS, from 136.00000 to 174.00000.
- PASS ALL: list of 2: Off; On. New: Off.
- Transmission Frequency1[MHz]: text, checked by the CPS, from 136.00000 to 174.00000.
- Transmission Frequency4[MHz]: text, checked by the CPS, from 136.00000 to 174.00000.
- Transmission Frequency7[MHz]: text, checked by the CPS, from 136.00000 to 174.00000.
- Transmit Delay[ms]: list of 256: 0, 20 ... 5100 (256 choices). New: 0.
- Send Sub Tone: list of 3: Off; CTC; DCS. New: Off.
- CTCSS: list of 51: 62.5; 67.0; 69.3; 71.9; 74.4; 77.0; 79.7; 82.5; 85.4; 88.5; 91.5; 94.8; 97.4; 100.0; 103.5; 107.2; 110.9; 114.8; 118.8; 123.0; 127.3; 131.8; 136.5; 141.3; 146.2; 151.4; 156.7; 159.8; 162.2; 165.5; 167.9; 171.3; 173.8; 177.3; 179.9; 183.5; 186.2; 189.9; 192.8; 196.6; 199.5; 203.5; 206.5; 210.7; 218.1; 225.7; 229.1; 233.6; 241.8; 250.3; 254.1. New: 62.5.
- DCS: list of 512: D000, D001 ... D007 (8 choices); D010, D011 ... D017 (8 choices); D020, D021 ... D027 (8 choices); D030, D031 ... D037 (8 choices); D040, D041 ... D047 (8 choices); D050, D051 ... D057 (8 choices); D060, D061 ... D067 (8 choices); D070, D071 ... D077 (8 choices); D100, D101 ... D107 (8 choices); D110, D111 ... D117 (8 choices); D120, D121 ... D127 (8 choices); D130, D131 ... D137 (8 choices); D140, D141 ... D147 (8 choices); D150, D151 ... D157 (8 choices); D160, D161 ... D167 (8 choices); D170, D171 ... D177 (8 choices); D200, D201 ... D207 (8 choices); D210, D211 ... D217 (8 choices); D220, D221 ... D227 (8 choices); D230, D231 ... D237 (8 choices); D240, D241 ... D247 (8 choices); D250, D251 ... D257 (8 choices); D260, D261 ... D267 (8 choices); D270, D271 ... D277 (8 choices); D300, D301 ... D307 (8 choices); D310, D311 ... D317 (8 choices); D320, D321 ... D327 (8 choices); D330, D331 ... D337 (8 choices); D340, D341 ... D347 (8 choices); D350, D351 ... D357 (8 choices); D360, D361 ... D367 (8 choices); D370, D371 ... D377 (8 choices); D400, D401 ... D407 (8 choices); D410, D411 ... D417 (8 choices); D420, D421 ... D427 (8 choices); D430, D431 ... D437 (8 choices); D440, D441 ... D447 (8 choices); D450, D451 ... D457 (8 choices); D460, D461 ... D467 (8 choices); D470, D471 ... D477 (8 choices); D500, D501 ... D507 (8 choices); D510, D511 ... D517 (8 choices); D520, D521 ... D527 (8 choices); D530, D531 ... D537 (8 choices); D540, D541 ... D547 (8 choices); D550, D551 ... D557 (8 choices); D560, D561 ... D567 (8 choices); D570, D571 ... D577 (8 choices); D600, D601 ... D607 (8 choices); D610, D611 ... D617 (8 choices); D620, D621 ... D627 (8 choices); D630, D631 ... D637 (8 choices); D640, D641 ... D647 (8 choices); D650, D651 ... D657 (8 choices); D660, D661 ... D667 (8 choices); D670, D671 ... D677 (8 choices); D700, D701 ... D707 (8 choices); D710, D711 ... D717 (8 choices); D720, D721 ... D727 (8 choices); D730, D731 ... D737 (8 choices); D740, D741 ... D747 (8 choices); D750, D751 ... D757 (8 choices); D760, D761 ... D767 (8 choices); D770, D771 ... D777 (8 choices). New: D021.
- Prewave Time[ms]: list of 256: 0, 10 ... 2550 (256 choices). New: 0.
- Transmit Power: list of 4: Low; Mid; High; Turbo. New: Low.
- Ana AprsTx: list of 2: Narrow; Wide. New: Narrow.
- POSITION: tick box; not ticked in a new codeplug.
- MIC-E: tick box; not ticked in a new codeplug.
- OBJECT: tick box; not ticked in a new codeplug.
- ITEM: tick box; not ticked in a new codeplug.
- MESSAGE: tick box; not ticked in a new codeplug.
- WX REPORT: tick box; not ticked in a new codeplug.
- NMEA REPORT: tick box; not ticked in a new codeplug.
- STATUS REPORT: tick box; not ticked in a new codeplug.
- OTHER: tick box; not ticked in a new codeplug.
- table with 7 lines in view: Receive Filter, Call Sign, SSID

### Auto Repeater Offset Frequencys (window "Auto Repeater Offset Frequency", one for every line of the list)

- Offset Frequency[MHz]: text, checked by the CPS, from 0.00000 to 60.00000.

### Alarm Setting (window "Emergency Information")

- Analog Emergency Alarm: list of 4: Alarm; Transpond+Background; Transpond+Alarm; Both. New: Alarm.
- Analog ENI Type Select: list of 3: None; DTMF; 5Tone. Only when Analog Emergency Alarm is Both.
- Analog Emergency ID: list that depends on the codeplug or on other settings (3 choices in the filled baseline). Only when Analog Emergency Alarm is Both and Analog ENI Type Select is DTMF.
- Analog Alarm Time[s]: list of 255: 1, 2 ... 255 (255 choices).
- Analog Duration of TX[s]: list of 255: 1, 2 ... 255 (255 choices). Only when Analog Emergency Alarm is Both.
- Analog Duration of RX[s]: list of 255: 1, 2 ... 255 (255 choices). Only when Analog Emergency Alarm is Both.
- Analog Emergency ENI Send Select: list of 2: Assigned Channel; Selected Channel. New: Assigned Channel.
- Analog Emergency Channel: list that depends on the codeplug or on other settings: the analog channels. Only when Analog Emergency ENI Send Select is Assigned Channel.
- Analog Emergency Cycle: list of 256: Continuous; 1, 2 ... 255 (255 choices). New: Continuous.
- Work Alone Response Time: list of 256: 1m, 2m ... 256m (256 choices). New: 1m.
- Work Alone Warning Time: list of 256: 1s, 2s ... 256s (256 choices). New: 1s.
- Work Alone Response: list of 2: Key; Voice Transmit. New: Key.
- Digital Emergency Alarm: list of 4: Alarm; Transpond+Background; Transpond+NoLocalAlarm; Transpond+LocalAlarm. New: Alarm.
- Digital Alarm Time[s]: list of 255: 1, 2 ... 255 (255 choices). New: 20.
- Digital Duration of TX[s]: list of 255: 1, 2 ... 255 (255 choices). New: 31.
- Digital Duration of RX[s]: list of 255: 1, 2 ... 255 (255 choices). New: 31.
- Digital Emergency ENI Send Select: list of 2: Assigned Channel; Selected Channel. New: Assigned Channel.
- Digital Emergency Channel: list that depends on the codeplug or on other settings: the digital channels. Only when Digital Emergency ENI Send Select is Assigned Channel.
- Digital Emergency Cycle: list of 256: Continuous; 1, 2 ... 255 (255 choices). New: Continuous.
- Digital TG/DMR ID: text, checked by the CPS, from 1 to 16776415.
- Digital Call Type: list of 3: Private Call; Group Call; All Call. New: Private Call.
- Receive Alarm: tick box; not ticked in a new codeplug.
