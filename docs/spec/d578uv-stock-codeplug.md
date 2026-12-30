<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 The RadioFoundry Authors -->

# AT-D578UV codeplug files (.rdt)

AnyTone's CPS for the AT-D578UV saves a codeplug as an `.rdt` file. The Codeplug Editor converts one to a RadioFoundry
codeplug and never writes one. This page has the part of the format that the reader uses.

Code: `site/static/js/codeplug/rdt_d578uv.js` (the layout as data) and `rdt.js` (the reader).
Tests: `site/tests/rdt.test.mjs`.

## 1. Where this comes from

The format was worked out from files that a script made with the CPS, and from the CPS's own CSV exports and windows. No
source code and no codeplug from a user was used. What Talk Around and Reverse do on the radio comes from the radio's
manual.

| CPS | Date of the program |
|---|---|
| 1.21 | 2024-07-04 and 2024-06-19 |
| 1.20 | 2024-01-31 |

The three programs write the same file from the same settings, and the file holds neither the version of the CPS nor
whether the model is the D578UV or the D578UVII. The reader was tested with files saved by these programs. **Neither the
files nor the conversion was tested on an AnyTone radio.** Files from other versions of the CPS and from other models
aren't covered.

## 2. Layout

An `.rdt` file is a row of parts without gaps, named n1 to n127 in their order. The length of many parts depends on
their content, so a reader goes through the file from the start. `n58+23` is byte 23 of part n58, counted from 0.
Positions and numbers are decimal unless they start with 0x. Numbers have the low byte first.

- A **text** has a limit. A shorter one is closed by a byte 0, and one as long as its limit isn't. Where the limit isn't
  known, the table gives the longest text seen, which had its byte 0.
- **Counted** texts also have their number of letters in another byte. Without a limit, a byte 0 closes them at any
  length. For the two texts of n28 and n30, where 14 letters is the longest seen but the CPS takes 16, it isn't known
  whether the longest one is closed. The reader tries both ways for each of the two texts on its own, and opens the file
  when exactly one combination fits the whole file.
- The letters are Windows-1252. **Packed** texts have letters of 7 bits, lowest bit first, one text right behind the
  other. Each is closed by a letter 0, and bits 0 fill up the last byte. The CPS's windows take 16 letters. It
  isn't known whether the CPS cuts longer texts of an imported CSV file, so the reader takes up to 255.
- A **list** starts with its number of records. The contacts and the digital contact list start with their size in bytes
  instead, which counts one more byte behind the last record. That byte is 0 unless the list is empty.
- An **optional** part is one byte, followed by the parts in brackets only when it isn't 0.
- A list keeps only the lines in use, in ascending order. Each record has its line number, stored as the number less 1
  except where the table says otherwise. A reference is a line number too, so it can name a line that isn't there.

| Parts | Content | Records | Line number |
|---|---|---|---|
| n1-n3 | 5, 4 and 19 bytes (2.1) | | |
| n4, n5 | Text of 7, counted in n3+17; 11 bytes | | |
| n6 | 5Tone Information: n7 4 bytes, n8 text counted in n7+3, n9 text (longest 7) | 16, count in 1 byte | n7+0, not less 1 |
| n10, n13 | Optional (text counted in the byte itself, 2 bytes) | | |
| n16 | 5Tone Encode: n17 5 bytes, n18 text of 40 counted in n17+3 (which can be higher than 40), n19 text of 8 | 100, 1 byte | n17+0, 2 bytes, not less 1 |
| n20 | 2 bytes | | |
| n21 | DTMF Encode: n22 2 bytes, n23 text counted in n22+1 | 16, 1 byte | n22+0 |
| n24, n26 | Optional (text of 16, counted in the byte itself) | | |
| n28, n30 | Optional (text, longest 14, counted in the byte itself) | | |
| n32-n34 | 6 bytes, 3 letters, 12 bytes | | |
| n35 | 2Tone Encode: n36 5 bytes, n37 text of 8 | 24, 1 byte | n36+0, not less 1 |
| n38-n43 | 61 bytes, text of 14, text of 8, 9 bytes, text of 14, 75 bytes | | |
| n44, n46, n48, n50 | Optional (2 bytes) | | |
| n52 | State Information: n53 1 byte, n54 text of 32 | 32, 1 byte | n53+0 |
| n55 | Hot Key: n56 8 bytes | 24, 1 byte | n56+0 |
| n57 | Channels: n58 48 bytes, n59 name of 16, n60 32 bytes | 4002, 2 bytes | n58+0, 2 bytes |
| n61 | Radio ID List: n62 4 bytes, n63 name of 26 | 250, 1 byte | n62+0 |
| n64 | Zones: n65 1 byte, n66 number of members and 2 bytes for each, n67 4 bytes, n68 name of 16 | 250, 1 byte | n65+0 |
| n69 | n70 1 byte for each zone | | |
| n71 | Scan lists: n72 1 byte, n73 name of 16, n74 14 bytes, n75 number of members and 3 bytes for each | 250, 1 byte | n72+0 |
| n76 | Analog Address Book: n77 2 bytes, n78 as many letters as n77+1 says, without a 0, n79 name of 15 | 128, 1 byte | n77+0 |
| n80 | Contact/Talk Groups: n81 6 bytes, n82 6 packed texts | 10000, size in 3 bytes | n81+3, 2 bytes, not less 1 |
| n83 | Digital Contact List: n84 6 bytes, n85 6 packed texts | 65535 (see below), size in 4 bytes | n84+3, 2 bytes, not less 1 |
| n86 | Friend List: n87 3 bytes | 6, 2 bytes | None |
| n88 | Prefabricated SMS: n89 1 byte, n90 text (longest 100) | 100, 1 byte | n89+0 |
| n91 | FM: n92 4 bytes | 101, 1 byte | n92+0 |
| n93 | Receive Group Call List: n94 1 byte, n95 name (longest 16), n96 number of members and 2 bytes for each | 250, 1 byte | n94+0 |
| n97 | Encryption Code: n98 5 bytes | 20, 1 byte | n98+0 |
| n99 | Auto Repeater Offset Frequencies: n100 4 bytes | 9, 1 byte | n100+0 |
| n101 | 2Tone Decode: n102 6 bytes, n103 text (longest 7) | 16, 1 byte | n102+0 |
| n104-n106 | 100 bytes, text of 32, 22 bytes | | |
| n107-n114 | Text of 6, 1 byte, text of 6, 1 byte, text of 20, 2 bytes, text of 60, 2 bytes | | |
| n115 | Roaming channels: n116 12 bytes, n117 name of 16 | 250, 2 bytes | n116+0, 2 bytes |
| n118 | Roaming zones: n119 2 bytes, n120 name of 16, n121 number of members and 1 byte for each | 64, 2 bytes | n119+0, 2 bytes |
| n122 | 17354 bytes | | |
| n123 | AM Air: n124 6 bytes | 101, 1 byte | n124+0 |
| n125 | n126 16 bytes for each AM Air record | | |
| n127 | 3194 bytes | | |

"Records" is the highest line, followed by the bytes that hold the number of records or the size.

For the digital contact list, 65535 is the reader's limit, not one of the CPS:

- The longest list in a sample has 20000 lines. The CPS took an import of 20001, and its change log speaks of 500,000.
  No sample shows what the CPS writes for more than 20000 lines.
- The line number has 2 bytes, which hold up to 65535. The reader takes nothing over from it. The ID, the texts and the
  size of the list don't depend on it, and the reader still checks that the line numbers go up and that the list and
  the file end where they should.
- How a line above 65535 is written isn't known, so a file with more records than that is refused with an error of its
  own (`rdt_long_list`). In a list with gaps, line numbers can pass 65535 with fewer records. The reader can't tell
  such a file from a damaged one, so it can get `rdt_damaged` or `rdt_unknown` instead.

### 2.1 Signature

| Position | Content |
|---|---|
| Bytes 0-4 of the file | `V1053` |
| n2 | The size of the file less 14, 4 bytes |
| n3+0 | `D578UV` |
| n3+8 | Frequency mode (below) |
| n3+10 | `V111` |
| Last 5 bytes of the file | `V1053` |

The letters were the same in all files. What they mean isn't known, and the file has no checksum.

The CPS shows these ranges in MHz for the frequency modes. The reader uses only the transmit ranges, with both ends
included. They are what the CPS shows. What the radio does with them wasn't tested.

| Mode | Transmits | Receives, where it differs |
|---|---|---|
| 0, 1 | 136-174, 400-480 | |
| 2 | 144-146, 430-440 | |
| 3 | 144-146, 430-440 | 136-174, 400-480 |
| 4 | 144-146, 434-438 | |
| 5 | 144-146, 434-447 | |
| 7 | 144-148, 420-450 | 136-174, 400-480 |
| 8 | 136-174, 400-470 | |
| 10 | 144-148, 430-450 | 136-174, 400-480 |
| 11 | 136-174, 400-520 | |
| 13 | 136-174, 403-470 | 136-174, 400-480 |
| 16 | 144-147, 430-440 | |
| 17 | 136-174 | 136-174, 430-440 |
| 18 | 144-148, 222-225, 420-450 | 136-174, 220-225, 400-480 |

### 2.2 Channel

Lines 4001 and 4002 are the two VFOs. Frequencies are in units of 10 Hz.

| Position | Field |
|---|---|
| n58+2 | Receive Frequency, 4 bytes |
| n58+6, n58+7 | Transmit Frequency: 0 the same, 1 higher, 2 lower, then the difference in 4 bytes |
| n58+11 | Channel Type: 0 A-Analog, 1 D-Digital, 2 A+D TX A, 3 D+A TX D |
| n58+12 | Transmit Power: 0 Low, 1 Mid, 2 High, 3 Turbo |
| n58+13 | Band Width: 0 12.5 kHz, 1 25 kHz |
| n58+14, 15, 17 | Reverse, PTT Prohibit, Talk Around(Simplex): 1 On |
| n58+18, 19, 20 | CTCSS/DCS Decode: 0 Off, 1 CTCSS, 2 DCS; the CTCSS tone; the DCS code in 2 bytes |
| n58+22, 23, 24 | CTCSS/DCS Encode, the same |
| n58+28 | Contact, a line less 1, 2 bytes |
| n58+30 | Radio ID, a line less 1 |
| n58+31, 36 | PTT ID and Optional Signal: 0 Off |
| n58+32 | Busy Lock/TX Permit: 0 Off or Always. In a channel that transmits analog, 3 is Off too |
| n58+33 | Squelch Mode: 0 Carrier, 1 CTCSS/DCS, 2 Optional Signal, 3 both, 4 either. With a tone in CTCSS/DCS Decode and Optional Signal off, the CPS shows 2 to 4 as Carrier |
| n58+34 | Scan List, 255 for none |
| n58+35 | Receive Group List, a line, 0 for none |
| n58+40, 41 | Color Code; Slot: 0 for 1, 1 for 2 |
| n58+45 | AES Digital Encryption, 0 Off |
| n60+2, 17 | Simplex: 1 On. DMR MODE: 0 DMO/simplex, 1 Repeater, 2 DCDM/Double Slot, 3 DCDM TS split. The CPS shows DMO/simplex as Repeater when Simplex is off |
| n60+5 | APRS Report Type: 0 Off, 1 Analog, 2 Digital |
| n60+6, 29 | Digital APRS Report Channel and Analog APRS Report Freq, 1-8 less 1 |
| n60+11, 18, 30 | Scrambler Set, Digital Encryption, ARC4 Encryption Code: 0 Off |
| n60+26 | Send Talker Alias: 1 On |

CTCSS tones are numbered from 0: 62.5 Hz, then the 50 tones from 67.0 to 254.1 Hz. A DCS code is stored as the number
that its three octal digits make, plus 512 when it is inverted.

A channel keeps the settings of a type it had before. The CPS greys the fields that its type doesn't use:

| Type | Greyed |
|---|---|
| A-Analog | The digital fields, but not SMS Forbid and SMS Confirmation |
| D-Digital | The analog fields, with Band Width, Reverse, the scrambler, CTCSS/DCS and Squelch Mode |
| A+D TX A | Band Width, Optional Signal, PTT ID and the tone codes |
| D+A TX D | The same, Reverse and the scrambler |

An A+D TX A channel can hold 25 kHz in the grey Band Width. The radio's manual names the setting for analog channels and
12.5 kHz for digital ones, and says nothing about channels of both kinds. The reader keeps the value of the file,
because the CPS's own export gives it too. Which bandwidth the radio uses for such a channel isn't known.

The other bytes are options that RadioFoundry's channels don't have. The layout lists each with its value in a channel
without that option (`channel.lost`).

### 2.3 Other records

| Record | Position | Field |
|---|---|---|
| Radio ID | n62+1 | DMR ID, 3 bytes |
| Contact | n81+0 | DMR ID, 3 bytes |
| Contact | n81+5 | Bits 4-5: 0 Private Call, 1 Group Call, 2 All Call. Bits 6-7: Call Alert, 0 none |
| Contact | n82 | Name. The second text is empty or `Unknown`, and the other four are empty |
| Digital contact | n84 | As in n81 |
| Digital contact | n85 | Name, city, callsign, state, country, remarks |
| Zone, Receive Group Call List | n66, n96 | Members: lines less 1 |
| Zone | n70 | Zone Hide: 0 Off, 1 On |
| DTMF Encode | n23 | The digits of M1 to M16: 0-9 and A-F, where E is `*` and F is `#` |
| FM | n92+1, n92+2 | Scan: 0 Del, 1 Add. Frequency in units of 10 kHz, 2 bytes |
| AM Air | n124+1, n124+2 | Scan, the same. Frequency in units of 10 Hz, 3 bytes |
| AM Air | n126 | Names, closed by a byte 0 and filled up with 0. Entry n is the name of line n, not of record n |

Line 101 of FM and AM Air isn't a station: the CPS shows it nowhere.

### 2.4 Settings

| Position | Field |
|---|---|
| n38+4 | TOT in steps of 30 s, 0-8. 0 is Off |
| n38+37, 38 | Group and Private Call Hold Time: 1-30 s, 31 is 30 minutes, 32 is Infinite |
| n39, n42 | Power-on Display, lines 1 and 2 |
| n106+10, 11 | APRS transmit intervals, 0 for none |
| n106+13 | Fixed Location Beacon: 1 On |
| n106+14, 18 | Latitude, longitude: degrees, minutes, hundredths of a minute, then 1 for south or west |
| n109, n110 | Your Call Sign, Your SSID |
| n111, n113 | Digipeater Path (entries between commas), the text to send |
| n112+0, 1 | APRS symbol table and symbol |
| n122+33 | The talkgroups of the 8 digital APRS report channels: 3 bytes each, 4 bytes apart |
| n122+382 | Transmission Frequency 1-8, 4 bytes each, in units of 10 Hz. 0 is none |
| n122+469 | Encryption Type: 0 Common, 1 Extend Encryption. With 1, the CPS greys the Digital Encryption of the channels |
| n122+524 | AES keys: 255 lines of 66 bytes. An unused line is 0x30, then zeros |
| n127+384 | ARC4 keys: 255 lines of 11 bytes. An unused line is 0, 0x30, then zeros |

## 3. Conversion

### 3.1 Records and settings

| .rdt | RadioFoundry |
|---|---|
| Channels, contacts, Receive Group Call Lists | The same, with their line numbers. A table with a line above RadioFoundry's highest number is numbered in order instead (note `renumbered`) |
| More records than RadioFoundry holds | The channels with the lowest lines are kept. Lists that channels use go before others. Contacts are kept in this order: those that channels call, the first 32 members of each list that a channel uses, the first 32 members of the other lists, the others by line (notes `too_many_*`, `zone_cut`). A list with more than 32 members is cut (note `list_cut`), and one that lost any of its first 32 because the contacts didn't fit has the note `list_contacts`. A channel whose list doesn't fit is counted under `channel_list` |
| Zones | Zones, in the same order. A hidden zone is shown (note `zone_hidden`) |
| A record without a name | Its kind and line number as its name (note `no_name`) |
| A name longer than RadioFoundry's | Cut (note `shortened`) |
| A+D TX A, D+A TX D | FM, DMR: the kind it transmits (note `mixed_type`) |
| A channel without a valid frequency | Left out (note `bad_frequency`) |
| A channel in a band that RadioFoundry only receives | RX only, as for every codeplug in the editor (note `listen_only`) |
| A TX frequency outside the transmit range of the frequency mode | The channel is RX only (note `tx_range`). What counts is the frequency after section 3.2 |
| Low, Mid, High, Turbo | Low, Mid, High, Max |
| PTT Prohibit | RX only |
| CTCSS/DCS Decode with Squelch Mode Carrier or Optional Signal | No RX tone, because the squelch doesn't use it (note `squelch_tone`). Without an Optional Signal, the modes 3 and 4 are Carrier too, as the CPS shows them for a channel with a tone |
| Squelch Mode of a digital channel | Not read. In D+A TX D it is for analog reception, which the channel loses (note `mixed_type`) |
| DMO/simplex with Simplex on | Force DMO. Repeater with Simplex on is in no known file, and the two contradict each other, so the file is refused |
| Send Talker Alias | The radio name as text, on both timeslots |
| All Call | An all call with the ID 16777215, whatever its ID |
| A contact without an ID | Left out (note `contact_id`) |
| A reference to a line that isn't there | None (note `missing_refs`). A DMR channel without a contact is counted under `channel_contact`, one whose radio ID is missing or 0 under `channel_radio_id` |
| The first line of the Radio ID List with an ID | The radio's DMR ID and name |
| The other radio IDs | The own DMR ID of the channels that use them. Their names are left out (note `radio_ids`) |
| TOT | The time-out of every channel. Off becomes the radio's TX timeout (note `tot_off`) |
| Hold times | Hang times. One longer than 127 s becomes 127 s, the longest the codeplug holds (note `hang_cut`) |
| Power-on Display | Boot text |
| DTMF Encode | DTMF contacts named M1 to M16 |
| Digital Contact List | Private calls go into the DMR ID database, each ID once, as callsign, name, city and state in up to 32 letters. What is lost is counted (note `id_list`) |
| FM and AM Air stations | RX only channels behind the others, in zones of their own named FM and AM Air (note `stations`). Scan Del becomes All Skip and Zone Skip. A station outside the bands RadioFoundry receives is left out (note `station_band`). The zones of the file go first: stations without a zone are counted under `stations_no_zone` |
| APRS | A configuration for each Transmission Frequency, all with the same SSID, position, path, symbol and text. The intervals are left out (note `aprs_period`). So is the callsign, because RadioFoundry uses the radio name (note `aprs_call` when the two differ or the callsign is empty, also when both are) |
| A Transmission Frequency outside the transmit range of the frequency mode, or in a band that RadioFoundry only receives | Left out (note `aprs_range`). A channel that uses it has no APRS configuration |
| Letters other than ASCII, 0xA0-0xFE and `…` | `?` (note `name_chars`) |

Fields that only an analog or only a digital channel uses aren't read from a channel of the other kind.

### 3.2 Talk Around and Reverse

By the manual, Talk Around transmits on the RX frequency with the RX tone, and Reverse swaps the frequencies and the
tones. The conversion writes the result into the channel (notes `talkaround`, `reverse`). When both frequencies and
both tones are equal, the settings change nothing and nothing is counted.

Reverse is a setting of the channels that transmit analog. The manual lists it for them only, and the CPS greys it for
the others. A tick left in a channel that transmits digital isn't applied on its own (note `channel_options`).

What the CPS does with the two settings is known from its window and its export:

| In the file | The CPS |
|---|---|
| Talk Around On, Reverse Off | Shows the tick when the window is opened, for every channel type and however far apart the frequencies are. The export has On |
| The same, with two different frequencies | Clears the tick once the focus leaves Receive Frequency, Transmit Frequency or Correct Frequency[Hz]. OK then saves Off. The tick can be set again, and OK then saves On |
| Both On | Exports On for both, for every channel type. The window shows only the tick of Reverse, also where Reverse is grey, and OK then saves Talk Around as Off |

So a file with Talk Around on and Reverse off is clear, and the distance between the frequencies doesn't matter.

With both on, it isn't known on which frequency the radio transmits:

- In a channel that transmits analog, the manual describes each setting but not both together. Depending on which
  one the radio applies first, it would transmit on the RX or on the TX frequency.
- In a channel that transmits digital, the manual would leave only Talk Around. But in the CPS's window the grey Reverse
  still takes the tick of Talk Around away, so the radio could transmit on the TX frequency instead.

A channel of any type with both on keeps the frequencies and tones as stored and becomes RX only (note
`around_unclear`). Nothing in this section was tested on a radio.

### 3.3 What is left out

| .rdt | Note |
|---|---|
| Scan lists, and the scan list of a channel | `scan_lists` |
| Roaming channels and zones | `roaming` |
| Analog Address Book | `address_book` |
| Digital APRS reports | `dmr_positioning` |
| Encryption keys | `encryption` |
| Encryption of a channel that transmits digital, scrambler of one that transmits analog. The channel then transmits in the clear | `encrypted` |
| Busy Lock/TX Permit | `busy_lock` |
| Optional Signal and PTT ID of an A-Analog channel, and a Squelch Mode that goes by an Optional Signal | `signaling` |
| Call Alert of a contact | `call_alert` |
| Other options of a channel, whatever its type | `channel_options` |
| Everything else in the file, such as the VFOs, the keys' functions, tones and passwords, and what is left of encryption and signaling in channels that don't use it | `cps_settings`, for every file |

The keys and the power-on password aren't copied into the codeplug, and neither the notes nor an error report has a
value from the file.

## 4. Which files are opened

A file is told by the letters `V1053` at its start, never by its name. The reader refuses the whole file in these
cases:

| Error | When |
|---|---|
| `rdt_other` | The letters at the start are not those of section 2.1, or a file named `.rdt` is in no format the editor knows. One with the size of a `.g77` file or of a codeplug image is looked at as such first, and can get the message for those files |
| `rdt_damaged` | The size or the letters at the end are wrong, a part runs past the end, a number of letters or a size doesn't fit, a text has a byte below 0x20 (0x7F becomes `?` in a name, and so does any such byte in the name of an AM Air station, which has a fixed size), or line numbers don't go up |
| `rdt_unknown` | The file has something that no file made for the layout had: another value in a byte that was always the same, another frequency mode, a line above the highest, more records than lines, a longer text than any seen (but see section 2 for n28, n30 and the packed texts), or a code that section 2 doesn't have in a field that is converted or that decides on a note (Encryption Type, and Call Type of a digital contact) |
| `rdt_long_list` | The digital contact list has more than 65535 records (section 2). The message says to shorten it in the CPS |

The error report names the part, or the record and the field, never the value. A change in a field that isn't converted
can't be noticed, because the format has no checksum.

The bytes that were always the same are in the layout (`same`, `values` and `masks`). All were 0 except n3+14, which was
1, and n5+6, which was 13.
