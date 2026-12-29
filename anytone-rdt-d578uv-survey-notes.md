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
