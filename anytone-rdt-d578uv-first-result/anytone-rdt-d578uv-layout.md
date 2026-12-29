<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 The RadioFoundry Authors -->

# How the CPS of the AnyTone AT-D578UV writes a .rdt file

Written by `anytone-rdt-d578uv-analyse.py` from the open samples, together with `anytone-rdt-d578uv-layout.json`, which holds the same. AnyTone AT-D578UV CPS, .rdt.

## How to read this

The file is a row of parts without gaps. Many parts have a length that depends on the content, so there are no fixed positions in the file: a reader goes through it part by part from the left. The parts have the names n1, n2 ... that the analysis gave them (some are missing; that means nothing). `n58 + 23` is byte 23 of part n58, counted from 0.

- Numbers are unsigned, with the low byte first, if nothing else is said. Bits are given as a hexadecimal mask of the byte.
- Texts are in code page 1252 (`cp1252`), but the packed texts have letters of 7 bits.
- "Line" is the line number that the CPS shows, counted from 1.
- "Code 3 ... 9 = `a`, `b` ... `c`" means even steps.
- **sure**: shown by samples that differ from each other in just this. **likely**: the samples show it, but one thing is taken over from another field or not settled; the text says what. **unknown**: not settled.
- "Judged by": what shows the right value of a field. `export`: the CSV export. `window`: what the window shows, since there is no export of it. `as typed`: neither shows it.

Of the 552 fields 523 are sure, 27 are likely, 2 are unknown.

## Model, frequency mode, version of the CPS

- The file begins with the letters `V1053`, and ends with them. Behind the size stand the letters `D578UV`, then `V111`. They are the same in all samples of every build, for both models that the CPS offers. So the file **doesn't tell** the version of the CPS or whether the model was D578UV or D578UVII; what the letters mean is unknown.
- The size of the file less 14 stands in n2 + 0, 4 bytes.
- The frequency mode is in n3 + 8 (14 modes in the samples, for example `program-band-01-channels`, `program-band-01-filled`, `program-band-01-model-1`):

| code | mode | range shown |
|---|---|---|
| 0 | Commercial Europe Mode:00000 | UHF{400 - 480 MHz} VHF{136 - 174 MHz} |
| 1 | Commercial US Mode:000001 | UHF{400 - 480 MHz} VHF{136 - 174 MHz} |
| 2 | Mode:000002 | UHF{430 - 440 MHz} VHF{144 - 146 MHz} |
| 3 | Amateur Europe Mode:000003 | UHF{Rx(400 - 480 MHz) Tx(430 - 440 MHz)} VHF{Rx(136 - 174 MHz) Tx(144 - 146 MHz)} |
| 4 | Band4 Mode:000004 | not known |
| 5 | Band5 Mode:000005 | not known |
| 7 | Amateur US Mode:000007 | UHF{Rx(400 - 480 MHz) Tx(420 - 450 MHz)} VHF{Rx(136 - 174 MHz) VHF Tx(144 - 148 MHz)} |
| 8 | Commercial Mode:000008 | UHF{400 - 470 MHz} VHF{136 - 174 MHz} |
| 10 | Amateur Australia / Canada Mode:000010 | UHF{Rx(400 - 480 MHz) Tx(430 - 450 MHz)} VHF{Rx(136 - 174 MHz) Tx(144 - 148 MHz)} |
| 11 | Band11 Mode:000011 | UHF{400 - 520 MHz} VHF{136 - 174 MHz} |
| 13 | Commercial Mode:000013 | UHF{Rx(400 - 480 MHz) Tx(403 - 470 MHz)} VHF{136 - 174 MHz} |
| 16 | Amateur Thailand Mode:000016 | UHF{430 - 440 MHz} VHF{144 - 147 MHz} |
| 17 | Commercial Thailand Mode:000017 | UHF{Rx(430 - 440 MHz) Tx(Off)} VHF{136 - 174 MHz} |
| 18 | Band19 Mode:000018 | UHF{Rx(400 - 480 MHz) Tx(420 - 450 MHz)}  MHF{Rx(220 - 225 MHz) Tx(222 - 225 MHz)} VHF{Rx(136 - 174 MHz) Tx(144 - 148MHz)} |

**Builds.** The files of the other builds of the CPS were compared byte by byte with those of the main build that have the same name (`opened-by-...`: the build opened a file of the main build and saved it again; it is compared with the file as it was before):

| folder of the bundle | files that are the same | files that differ |
|---|---|---|
| control | 294 | none |
| opened-by-control | 780 | `text-contact-Name-empty` (2 bytes) |
| opened-by-second | 780 | `text-contact-Name-empty` (2 bytes) |
| second | 1426 | none |

Where one differs, it is only in the byte behind a list without records, which carries no value (see n131 and n134). So the build doesn't change the file. 1556 files with the same content were exported by two builds: the exports are the same, but for column 7 ("Call Object TG/DMR ID") of HotKey_HotKey.

## The parts of the file in their order

| part | kind | content |
|---|---|---|
| n1 | fixed | 5 bytes |
| n2 | fixed | 4 bytes |
| n3 | fixed | 19 bytes |
| n9 | text | a text of at most 7 letters; a shorter one is closed by a byte 0, one of 7 letters is not. 5Tone Setting: Self ID. n3 + 17 holds its number of letters |
| n10 | fixed | 11 bytes |
| n20 | list | list 5Tone information: one byte with the number of records, then the records |
|     n21 | fixed | 4 bytes |
|     n22 | text | a text, closed by a byte 0. n21 + 3 holds its number of letters |
|     n23 | text | a text, closed by a byte 0 |
| n24 | switch | one byte: 0 = nothing follows, else the parts inside follow |
|     n25 | text | a text, closed by a byte 0. 5Tone Setting: BOT Encode ID. n24 + 0 holds its number of letters |
|     n26 | fixed | 2 bytes |
| n27 | switch | one byte: 0 = nothing follows, else the parts inside follow |
|     n28 | text | a text, closed by a byte 0. 5Tone Setting: EOT Encode ID. n27 + 0 holds its number of letters |
|     n29 | fixed | 2 bytes |
| n33 | list | list 5ToneEncode: one byte with the number of records, then the records |
|     n30 | fixed | 5 bytes |
|     n31 | text | a text, closed by a byte 0; the longest in the samples has 5 letters, so it isn't known whether a longer one may stand without its 0 |
|     n32 | text | a text, closed by a byte 0; the longest in the samples has 6 letters, so it isn't known whether a longer one may stand without its 0 |
| n34 | fixed | 2 bytes |
| n37 | list | list DTMFEncode: one byte with the number of records, then the records |
|     n35 | fixed | 2 bytes |
|     n36 | text | a text, closed by a byte 0. n35 + 1 holds its number of letters |
| n38 | switch | one byte: 0 = nothing follows, else the parts inside follow |
|     n39 | text | a text of at most 16 letters; a shorter one is closed by a byte 0, one of 16 letters is not. DTMF Setting: PTT ID Starting(BOT). n38 + 0 holds its number of letters |
| n40 | switch | one byte: 0 = nothing follows, else the parts inside follow |
|     n41 | text | a text of at most 16 letters; a shorter one is closed by a byte 0, one of 16 letters is not. DTMF Setting: PTT ID Ending(EOT). n40 + 0 holds its number of letters |
| n42 | switch | one byte: 0 = nothing follows, else the parts inside follow |
|     n43 | text | a text, closed by a byte 0; the longest in the samples has 14 letters, so it isn't known whether a longer one may stand without its 0. DTMF Setting: Remotely Kill. n42 + 0 holds its number of letters |
| n44 | switch | one byte: 0 = nothing follows, else the parts inside follow |
|     n45 | text | a text, closed by a byte 0; the longest in the samples has 14 letters, so it isn't known whether a longer one may stand without its 0. DTMF Setting: Remotely Stun. n44 + 0 holds its number of letters |
| n46 | fixed | 21 bytes |
| n57 | list | list 2ToneEncode: one byte with the number of records, then the records |
|     n55 | fixed | 5 bytes |
|     n56 | text | a text, closed by a byte 0; the longest in the samples has 5 letters, so it isn't known whether a longer one may stand without its 0 |
| n58 | fixed | 61 bytes |
| n71 | text | a text of at most 14 letters; a shorter one is closed by a byte 0, one of 14 letters is not. Power-on: Power-on Display, line 1 |
| n72 | text | a text of at most 8 letters; a shorter one is closed by a byte 0, one of 8 letters is not. Power-on: Power-on Password Char |
| n73 | fixed | 9 bytes |
| n74 | text | a text of at most 14 letters; a shorter one is closed by a byte 0, one of 14 letters is not. Power-on: Power-on Display, line 2 |
| n75 | fixed | 75 bytes |
| n94 | switch | one byte: 0 = nothing follows, else the parts inside follow |
|     n95 | fixed | 2 bytes |
| n96 | switch | one byte: 0 = nothing follows, else the parts inside follow |
|     n97 | fixed | 2 bytes |
| n98 | switch | one byte: 0 = nothing follows, else the parts inside follow (no sample has it set; taken over from the ones beside it) |
|     n98x | fixed | 2 bytes |
| n99 | switch | one byte: 0 = nothing follows, else the parts inside follow |
|     n100 | fixed | 2 bytes |
| n103 | list | list HotKey_State: one byte with the number of records, then the records |
|     n101 | fixed | 1 byte |
|     n102 | text | a text, closed by a byte 0; the longest in the samples has 11 letters, so it isn't known whether a longer one may stand without its 0 |
| n104 | list | list HotKey_HotKey: one byte with the number of records, then the records |
|     n105 | fixed | 8 bytes |
| n109 | list | list Channel: 2 bytes with the number of records, then the records |
|     n106 | fixed | 48 bytes |
|     n107 | text | a text of at most 16 letters; a shorter one is closed by a byte 0, one of 16 letters is not |
|     n108 | fixed | 32 bytes |
| n112 | list | list RadioIDList: one byte with the number of records, then the records |
|     n110 | fixed | 4 bytes |
|     n111 | text | a text of at most 26 letters; a shorter one is closed by a byte 0, one of 26 letters is not |
| n117 | list | list Zone: one byte with the number of records, then the records |
|     n113 | fixed | 1 byte |
|     n114 | members | one byte with the number of members, then 2 bytes for each |
|     n115 | fixed | 4 bytes |
|     n116 | text | a text of at most 16 letters; a shorter one is closed by a byte 0, one of 16 letters is not |
| n119 | one for each record | for each record of list Zone, in the same order |
|     n118 | fixed | 1 byte |
| n124 | list | list ScanList: one byte with the number of records, then the records |
|     n120 | fixed | 1 byte |
|     n121 | text | a text of at most 16 letters; a shorter one is closed by a byte 0, one of 16 letters is not |
|     n122 | fixed | 14 bytes |
|     n123 | members | one byte with the number of members, then 3 bytes for each |
| n128 | list | list AnalogAddressBook: one byte with the number of records, then the records |
|     n125 | fixed | 2 bytes |
|     n126 | text | a text without a closing 0; its number of letters is in n125 + 1 |
|     n127 | text | a text of at most 15 letters; a shorter one is closed by a byte 0, one of 15 letters is not |
| n131 | list with its size | list ContactTalkGroups: 3 bytes with the size in bytes of all that follows of this list, then the records, then one more byte, which counts in the size and carries no value (with records 00; without records it was left over from before: 01) |
|     n129 | fixed | 6 bytes |
|     n130 | packed texts | 6 texts of letters of 7 bits, one directly behind the other, each closed by a letter 0; the lowest bits of a byte come first; the last byte is filled up with bits 0 |
| n134 | list with its size | list DigitalContactList: 4 bytes with the size in bytes of all that follows of this list, then the records, then one more byte, which counts in the size and carries no value (with records 00; without records it was left over from before: 01, 05, 62, 65, df) |
|     n132 | fixed | 6 bytes |
|     n133 | packed texts | 6 texts of letters of 7 bits, one directly behind the other, each closed by a letter 0; the lowest bits of a byte come first; the last byte is filled up with bits 0 |
| n135 | list | list Friend List: 2 bytes with the number of records, then the records |
|     n136 | fixed | 3 bytes |
| n139 | list | list PrefabricatedSMS: one byte with the number of records, then the records |
|     n137 | fixed | 1 byte |
|     n138 | text | a text, closed by a byte 0; the longest in the samples has 100 letters, so it isn't known whether a longer one may stand without its 0 |
| n141 | list | list FM: one byte with the number of records, then the records |
|     n140 | fixed | 4 bytes |
| n145 | list | list ReceiveGroupCallList: one byte with the number of records, then the records |
|     n142 | fixed | 1 byte |
|     n143 | text | a text, closed by a byte 0; the longest in the samples has 16 letters, so it isn't known whether a longer one may stand without its 0 |
|     n144 | members | one byte with the number of members, then 2 bytes for each |
| n147 | list | list Encryption Code: one byte with the number of records, then the records |
|     n146 | fixed | 5 bytes |
| n149 | list | list AutoRepeaterOffsetFrequencys: one byte with the number of records, then the records |
|     n148 | fixed | 4 bytes |
| n150 | list | list 2Tone decode: one byte with the number of records, then the records |
|     n151 | fixed | 6 bytes |
|     n152 | text | a text, closed by a byte 0; the longest in the samples has 5 letters, so it isn't known whether a longer one may stand without its 0 |
| n153 | fixed | 100 bytes |
| n154 | text | a text of at most 32 letters; a shorter one is closed by a byte 0, one of 32 letters is not. GPS/Ranging: GPS Template Text |
| n155 | fixed | 22 bytes |
| n156 | text | a text of at most 6 letters; a shorter one is closed by a byte 0, one of 6 letters is not. APRS: TOCALL |
| n157 | fixed | 1 byte |
| n158 | text | a text of at most 6 letters; a shorter one is closed by a byte 0, one of 6 letters is not. APRS: Your Call Sign |
| n159 | fixed | 1 byte |
| n160 | text | a text of at most 20 letters; a shorter one is closed by a byte 0, one of 20 letters is not. APRS: Digipeater Path |
| n161 | fixed | 2 bytes |
| n162 | text | a text of at most 60 letters; a shorter one is closed by a byte 0, one of 60 letters is not. APRS: Enter Your Sending Text |
| n163 | fixed | 2 bytes |
| n166 | list | list RoamingChannel: 2 bytes with the number of records, then the records |
|     n164 | fixed | 12 bytes |
|     n165 | text | a text of at most 16 letters; a shorter one is closed by a byte 0, one of 16 letters is not |
| n170 | list | list RoamingZone: 2 bytes with the number of records, then the records |
|     n167 | fixed | 2 bytes |
|     n168 | text | a text of at most 16 letters; a shorter one is closed by a byte 0, one of 16 letters is not |
|     n169 | members | one byte with the number of members, then 1 byte for each |
| n171 | fixed | 17354 bytes |
| n175 | list | list AMAir: one byte with the number of records, then the records |
|     n174 | fixed | 6 bytes |
| n177 | one for each record | for each record of list AMAir, in the same order |
|     n176 | fixed | 16 bytes |
| n178 | fixed | 3194 bytes |

Parts that are set in belong to the part above: they stand in each record of the list, or behind the switch.

## Every byte of the fixed parts

Export columns are only named where no field of a window is.

### n1 (5 bytes)

| byte | bits | what |
|---|---|---|
| 0 ... 4 |  | always the letters `V1053` |

### n2 (4 bytes)

| byte | bits | what |
|---|---|---|
| 0 ... 3 |  | size of the file, less 14 |

### n3 (19 bytes)

| byte | bits | what |
|---|---|---|
| 0 ... 5 |  | always the letters `D578UV` |
| 6 ... 7 |  | constant 0000 in all samples, meaning unknown |
| 8 |  | frequency mode |
| 9 |  | constant 00 in all samples, meaning unknown |
| 10 ... 13 |  | always the letters `V111` |
| 14 |  | constant 01 in all samples, meaning unknown |
| 15 |  | 5Tone Setting: Decoding Response |
| 16 |  | 5Tone Setting: Decode Standard |
| 17 |  | number of letters of the text n9 |
| 18 |  | 5Tone Setting: Time Of Decode Tone[ms] |

### n10 (11 bytes)

| byte | bits | what |
|---|---|---|
| 0 |  | 5Tone Setting: Pretime[ms] |
| 1 |  | 5Tone Setting: Time-Lapse After Encode[ms] |
| 2 |  | 5Tone Setting: PTT ID Pause Time[s] |
| 3 |  | 5Tone Setting: Auto Reset Time[s] |
| 4 |  | 5Tone Setting: First Tone Length[ms] |
| 5 |  | 5Tone Setting: Side Tone |
| 6 |  | constant 0d in all samples, meaning unknown |
| 7 |  | 5Tone Setting: Stop Code |
| 8 |  | 5Tone Setting: Stop Time Length[ms] |
| 9 |  | 5Tone Setting: Decode Time[ms] |
| 10 |  | 5Tone Setting: First Tone Length After Stop[ms] |

### n21 (in each record of 5Tone information, 4 bytes)

| byte | bits | what |
|---|---|---|
| 0 |  | number of the line |
| 1 |  | 5Tone Setting: Information Function Option |
| 2 |  | 5Tone Setting: Information Decoding Response |
| 3 |  | number of letters of the text n22 |

### n26 (2 bytes)

| byte | bits | what |
|---|---|---|
| 0 |  | 5Tone Setting: BOT Standard |
| 1 |  | 5Tone Setting: BOT Time Of Tone[ms] |

### n29 (2 bytes)

| byte | bits | what |
|---|---|---|
| 0 |  | 5Tone Setting: EOT Standard |
| 1 |  | 5Tone Setting: EOT Time Of Tone[ms] |

### n30 (in each record of 5ToneEncode, 5 bytes)

| byte | bits | what |
|---|---|---|
| 0 ... 1 |  | number of the line |
| 2 |  | export column "Encode Standard" |
| 3 |  | constant 05 in all samples, meaning unknown |
| 4 |  | export column "Time Of Encode Tone[ms]" |

### n34 (2 bytes)

| byte | bits | what |
|---|---|---|
| 0 | 01 | 5Tone Setting: 5TONE Dec Units 1 |
| 0 | 02 | 5Tone Setting: 5TONE Dec Units 2 |
| 0 | 04 | 5Tone Setting: 5TONE Dec Units 3 |
| 0 | 08 | 5Tone Setting: 5TONE Dec Units 4 |
| 0 | 10 | 5Tone Setting: 5TONE Dec Units 5 |
| 0 | 20 | 5Tone Setting: 5TONE Dec Units 6 |
| 0 | 40 | 5Tone Setting: 5TONE Dec Units 7 |
| 0 | 80 | constant 00 in all samples, meaning unknown |
| 1 |  | 5Tone Setting: Disp AnyId |

### n35 (in each record of DTMFEncode, 2 bytes)

| byte | bits | what |
|---|---|---|
| 0 |  | number of the line, less 1 |
| 1 |  | number of letters of the text n36 |

### n46 (21 bytes)

| byte | bits | what |
|---|---|---|
| 0 |  | DTMF Setting: DTMF Interval Character |
| 1 |  | DTMF Setting: Group Code |
| 2 |  | DTMF Setting: Decoding Response |
| 3 |  | DTMF Setting: Pretime[ms] |
| 4 |  | DTMF Setting: First Digit Time[ms] |
| 5 |  | DTMF Setting: Auto Reset Time[s] |
| 6 ... 8 |  | DTMF Setting: DTMF Self ID |
| 9 |  | DTMF Setting: Side Tone |
| 10 |  | DTMF Setting: Time-Lapse After Encode[ms] |
| 11 |  | DTMF Setting: PTT ID Pause Time[s] |
| 12 |  | DTMF Setting: DTMF Transmitting Time |
| 13 |  | DTMF Setting: PTT ID |
| 14 |  | DTMF Setting: D Code Pause |
| 15 |  | 2Tone Setting: 1st Tone Duration[s] |
| 16 |  | 2Tone Setting: 2nd Tone Duration[s] |
| 17 |  | 2Tone Setting: Long Tone Duration[s] |
| 18 |  | 2Tone Setting: Gap Time[ms] |
| 19 |  | 2Tone Setting: Auto Reset Time[s] |
| 20 |  | 2Tone Setting: Side Tone |

### n55 (in each record of 2ToneEncode, 5 bytes)

| byte | bits | what |
|---|---|---|
| 0 |  | number of the line |
| 1 ... 2 |  | export column "1st Tone Frequency[Hz]" |
| 3 ... 4 |  | export column "2nd Tone Frequency[Hz]" |

### n58 (61 bytes)

| byte | bits | what |
|---|---|---|
| 0 |  | Alert Tone: Key Tone |
| 1 |  | Work Mode: Display mode |
| 2 |  | Key Function: Key Lock |
| 3 |  | Power Save: Auto Shutdown |
| 4 |  | Other: TOT |
| 5 |  | constant 00 in all samples, meaning unknown |
| 6 |  | Power-on: Power-on Interface |
| 7 |  | Power-on: Power-on Password |
| 8 |  | Other: Frequency Step |
| 9 |  | Other: SQL Level(A) |
| 10 |  | Other: SQL Level(B) |
| 11 |  | VFO Scan: VFO Scan Type |
| 12 |  | Volume/Audio: Digi Mic Gain |
| 13 |  | Key Function: Short Key P1 |
| 14 |  | Key Function: Short Key P2 |
| 15 |  | Key Function: Short Key P3 |
| 16 |  | Key Function: Short Key P4 |
| 17 |  | Key Function: Short Key P5 |
| 18 |  | Key Function: Short Key P6 |
| 19 |  | Key Function: Short Key PA |
| 20 |  | Key Function: Short Key PB |
| 21 |  | Key Function: Short Key PC |
| 22 |  | Key Function: Short Key PD |
| 23 |  | Key Function: Long Key P1 |
| 24 |  | Key Function: Long Key P2 |
| 25 |  | Key Function: Long Key P3 |
| 26 |  | Key Function: Long Key P4 |
| 27 |  | Key Function: Long Key P5 |
| 28 |  | Key Function: Long Key P6 |
| 29 |  | Key Function: Long Key PA |
| 30 |  | Key Function: Long Key PB |
| 31 |  | Key Function: Long Key PC |
| 32 |  | Key Function: Long Key PD |
| 33 |  | Work Mode: VF/MR(A) |
| 34 |  | Work Mode: VF/MR(B) |
| 35 |  | STE: STE Type Of CTCSS |
| 36 |  | STE: STE When No Signal |
| 37 |  | Digital Func: Group Call Hold Time |
| 38 |  | Digital Func: Private Call Hold Time |
| 39 |  | constant 00 in all samples, meaning unknown |
| 40 |  | Digital Func: TX preamble duration |
| 41 |  | AM/FM: FM Work Channel |
| 42 |  | AM/FM: FM VFO/MEM |
| 43 |  | Work Mode: MEM Zone(A) |
| 44 |  | Work Mode: MEM Zone(B) |
| 45 |  | AM/FM: AM/FM Function |
| 46 |  | Record: Record Function |
| 47 |  | constant 00 in all samples, meaning unknown |
| 48 |  | Display: Brightness |
| 49 |  | constant 00 in all samples, meaning unknown |
| 50 |  | GPS/Ranging: GPS |
| 51 |  | Alert Tone: SMS Alert |
| 52 |  | constant 00 in all samples, meaning unknown |
| 53 |  | AM/FM: FM Monitor |
| 54 |  | Work Mode: Main Channel Set |
| 55 |  | Work Mode: Sub-Channel Mode |
| 56 |  | Other: TBST |
| 57 |  | Alert Tone: Call Alert |
| 58 |  | GPS/Ranging: Time Zone |
| 59 |  | Alert Tone: Talk Permit |
| 60 |  | Alert Tone: Digi Call ResetTone |

### n73 (9 bytes)

| byte | bits | what |
|---|---|---|
| 0 |  | Alert Tone: Digi Idle Channel Tone |
| 1 |  | Display: Menu Exit Time[s] |
| 2 |  | Digital Func: Filter Own ID In MissCall |
| 3 |  | Alert Tone: Startup Sound |
| 4 |  | Display: Call End Prompt Box |
| 5 |  | Volume/Audio: Maximum Volume |
| 6 |  | Digital Func: Digital Remote Stun&Kill |
| 7 |  | Digital Func: Remote Monitor |
| 8 |  | GPS/Ranging: Get GPS Positioning |

### n75 (75 bytes)

| byte | bits | what |
|---|---|---|
| 0 |  | Key Function: Long Key Time[s] |
| 1 |  | Display: Volume Bar |
| 2 |  | Auto repeater: Auto Repeater A |
| 3 |  | Digital Func: Digital Monitor |
| 4 |  | Other: Analog Call Hold Time[s] |
| 5 |  | Display: Time Display |
| 6 ... 9 |  | VFO Scan: VFO Scan Start Freq(UHF) |
| 10 ... 13 |  | VFO Scan: VFO Scan End Freq(UHF) |
| 14 ... 17 |  | VFO Scan: VFO Scan Start Freq(VHF) |
| 18 ... 21 |  | VFO Scan: VFO Scan End Freq(VHF) |
| 22 |  | Auto repeater: Auto Repeater(UHF) |
| 23 |  | Auto repeater: Auto Repeater(VHF) |
| 24 |  | constant 00 in all samples, meaning unknown |
| 25 |  | Other: Priority Zone A |
| 26 |  | Other: Priority Zone B |
| 27 |  | Volume/Audio: Enhanced Sound Quality |
| 28 |  | Digital Func: Digital Monitor CC |
| 29 |  | Digital Func: Digital Monitor ID |
| 30 |  | Digital Func: Monitor Slot Hold |
| 31 |  | Display: Last Caller |
| 32 |  | GPS/Ranging: GPS Template Information |
| 33 |  | constant 00 in all samples, meaning unknown |
| 34 |  | Display: Call Display Mode |
| 35 |  | BT: BT On/Off |
| 36 |  | BT: BT + int mic |
| 37 |  | BT: BT + int spk |
| 38 |  | Alert Tone: plug-in recording tone |
| 39 |  | GPS/Ranging: Ranging Interval[s] |
| 40 |  | BT: BT MIC Gain |
| 41 |  | BT: BT Spk Gain |
| 42 |  | Display: Display Channel Number |
| 43 |  | Display: Display Current Contact |
| 44 |  | Auto repeater: Auto Roaming at Fixed Time[m] |
| 45 | 01 | Key Function: Forced Lock Key |
| 45 | 08 | Key Function: Knob Lock |
| 45 | 10 | Key Function: Keyboard Lock |
| 45 | 20 | Key Function: Side Key Lock |
| 45 | c6 | constant 00 in all samples, meaning unknown |
| 46 |  | Auto repeater: Roaming Effect Wait[s] |
| 47 |  | Display: Show Last Call On Launch |
| 48 |  | Alarm Setting: Analog Emergency Alarm |
| 49 |  | Alarm Setting: Analog ENI Type Select |
| 50 |  | Alarm Setting: Analog Emergency ID |
| 51 |  | Alarm Setting: Analog Alarm Time[s] |
| 52 |  | Alarm Setting: Analog Duration of TX[s] |
| 53 |  | Alarm Setting: Analog Duration of RX[s] |
| 54 ... 55 |  | Alarm Setting: Analog Emergency Channel |
| 56 |  | Alarm Setting: Analog Emergency ENI Send Select |
| 57 |  | Alarm Setting: Analog Emergency Cycle |
| 58 |  | Alarm Setting: Digital Emergency Alarm |
| 59 ... 60 |  | Alarm Setting: Digital Emergency Channel |
| 61 |  | Alarm Setting: Digital Alarm Time[s] |
| 62 |  | Alarm Setting: Digital Duration of TX[s] |
| 63 |  | Alarm Setting: Digital Duration of RX[s] |
| 64 |  | Alarm Setting: Digital Emergency ENI Send Select |
| 65 |  | Alarm Setting: Digital Emergency Cycle |
| 66 |  | Alarm Setting: Work Alone Response Time |
| 67 |  | Alarm Setting: Work Alone Warning Time |
| 68 |  | Alarm Setting: Work Alone Response |
| 69 |  | Alarm Setting: Receive Alarm |
| 70 |  | Alarm Setting: Digital Call Type |
| 71 ... 73 |  | Alarm Setting: Digital TG/DMR ID |
| 74 |  | constant 00 in all samples, meaning unknown |

### n95 (2 bytes)

| byte | bits | what |
|---|---|---|
| 0 |  | table HotKey_QuickCall, line 1: Call ID |
| 1 |  | constant 00 in all samples, meaning unknown |

### n97 (2 bytes)

| byte | bits | what |
|---|---|---|
| 0 |  | table HotKey_QuickCall, line 2: Call ID |
| 1 |  | constant 00 in all samples, meaning unknown |

### n98x (2 bytes)

| byte | bits | what |
|---|---|---|
| 0 |  | table HotKey_QuickCall, line 3: Call ID |
| 1 |  | constant 00 in all samples, meaning unknown |

### n100 (2 bytes)

| byte | bits | what |
|---|---|---|
| 0 |  | table HotKey_QuickCall, line 4: Call ID |
| 1 |  | constant 00 in all samples, meaning unknown |

### n101 (in each record of HotKey_State, 1 byte)

| byte | bits | what |
|---|---|---|
| 0 |  | number of the line, less 1 |

### n105 (in each record of HotKey_HotKey, 8 bytes)

| byte | bits | what |
|---|---|---|
| 0 |  | number of the line, less 1 |
| 1 |  | export column "Mode" |
| 2 |  | export column "Menu" |
| 3 | 02 | export column "Digi Call Type" |
| 3 |  | export column "Call Type"; export column "Call Object"; export column "Call Object Call Type"; export column "Digi Call Type" |
| 4 ... 5 |  | export column "Call Object"; export column "Call Object Call Type"; export column "Digi Call Type" |
| 4 |  | export column "Call Object" |
| 6 |  | export column "Content" |
| 7 |  | export column "" |

### n106 (in each record of Channel, 48 bytes)

| byte | bits | what |
|---|---|---|
| 0 ... 1 |  | number of the line, less 1 |
| 2 ... 5 |  | Channel: Receive Frequency |
| 6 |  | export column "Transmit Frequency" |
| 7 ... 10 |  | export column "Transmit Frequency" |
| 11 |  | Channel: Channel Type |
| 12 |  | Channel: Transmit Power |
| 13 |  | Channel: Band Width |
| 14 |  | Channel: Reverse |
| 15 |  | Channel: PTT Prohibit |
| 16 |  | Channel: Call Confirmation |
| 17 |  | Channel: Talk Around(Simplex) |
| 18 |  | Channel: CTCSS/DCS Decode |
| 19 |  | export column "CTCSS/DCS Decode" |
| 20 ... 21 |  | export column "CTCSS/DCS Decode" |
| 22 |  | Channel: CTCSS/DCS Encode |
| 23 |  | export column "CTCSS/DCS Encode" |
| 24 ... 25 |  | export column "CTCSS/DCS Encode" |
| 26 ... 27 |  | Channel: Custom CTCSS |
| 28 ... 29 |  | export column "Contact"; export column "Contact Call Type"; export column "Contact TG/DMR ID" |
| 30 |  | export column "Radio ID" |
| 31 |  | Channel: PTT ID |
| 32 |  | Channel: Busy Lock/TX Permit |
| 33 |  | Channel: Squelch Mode |
| 34 |  | export column "Scan List" |
| 35 |  | export column "Receive Group List" |
| 36 |  | Channel: Optional Signal |
| 37 |  | export column "2Tone ID" |
| 38 |  | export column "5Tone ID" |
| 39 |  | export column "DTMF ID" |
| 40 |  | Channel: Color Code |
| 41 |  | Channel: Slot |
| 42 |  | export column "TDMA" |
| 43 |  | Channel: TDMA Adaptive |
| 44 |  | Channel: APRS RX |
| 45 |  | Channel: AES Digital Encryption |
| 46 |  | Channel: Work Alone |
| 47 |  | constant 00 in all samples, meaning unknown |

### n108 (in each record of Channel, 32 bytes)

| byte | bits | what |
|---|---|---|
| 0 |  | export column "2TONE Decode" |
| 1 |  | Channel: Ranging |
| 2 |  | export column "Simplex" |
| 3 |  | Channel: Analog APRS PTT Mode |
| 4 |  | Channel: Digital APRS PTT Mode |
| 5 |  | Channel: APRS Report Type |
| 6 |  | Channel: Digital APRS Report Channel |
| 7 |  | Channel: Correct Frequency[Hz] |
| 8 ... 9 |  | constant 0000 in all samples, meaning unknown |
| 10 |  | Channel: SMS Confirmation |
| 11 |  | Channel: Scrambler Set |
| 12 |  | Channel: Custom Scrambler |
| 13 |  | Channel: Compander |
| 14 |  | Channel: BT Hands Free |
| 15 |  | Channel: TX Interrupt |
| 16 |  | Channel: Exclude Channel From Roaming |
| 17 |  | Channel: DMR MODE |
| 18 |  | Channel: Digital Encryption |
| 19 |  | Channel: Multiple key |
| 20 |  | Channel: Random key |
| 21 |  | Channel: SMS Forbid |
| 22 |  | Channel: DataACK Disable |
| 23 |  | export column "R5toneBot" |
| 24 |  | export column "R5ToneEot" |
| 25 |  | Channel: Auto Scan |
| 26 |  | Channel: Send Talker Alias |
| 27 ... 28 |  | constant 0000 in all samples, meaning unknown |
| 29 |  | Channel: Analog APRS Report Freq |
| 30 |  | Channel: ARC4 Encryption Code |
| 31 |  | Channel: Extend Encryption Type |

### n110 (in each record of RadioIDList, 4 bytes)

| byte | bits | what |
|---|---|---|
| 0 |  | number of the line, less 1 |
| 1 ... 3 |  | Radio ID List: Radio ID |

### n113 (in each record of Zone, 1 byte)

| byte | bits | what |
|---|---|---|
| 0 |  | number of the line, less 1 |

### n115 (in each record of Zone, 4 bytes)

| byte | bits | what |
|---|---|---|
| 0 ... 1 |  | export column "A Channel"; export column "A Channel RX Frequency"; export column "A Channel TX Frequency" |
| 2 ... 3 |  | export column ""; export column "B Channel RX Frequency"; export column "B Channel TX Frequency" |

### n118 (in each record of Zone, behind it, 1 byte)

| byte | bits | what |
|---|---|---|
| 0 |  | Zone: Zone Hide |

### n120 (in each record of ScanList, 1 byte)

| byte | bits | what |
|---|---|---|
| 0 |  | number of the line, less 1 |

### n122 (in each record of ScanList, 14 bytes)

| byte | bits | what |
|---|---|---|
| 0 |  | constant 00 in all samples, meaning unknown |
| 1 |  | Scan List: Priority Channel Select |
| 2 ... 3 |  | export column "Priority Channel 1"; export column "Priority Channel 1 RX Frequency"; export column "Priority Channel 1 TX Frequency" |
| 4 ... 5 |  | export column "Priority Channel 2"; export column "Priority Channel 2 RX Frequency"; export column "Priority Channel 2 TX Frequency" |
| 6 |  | export column "Revert Channel" |
| 7 |  | Scan List: Look Back Time A[s] |
| 8 |  | Scan List: Look Back Time B[s] |
| 9 |  | Scan List: Dropout Delay Time[s] |
| 10 |  | Scan List: Dwell Time[s] |
| 11 |  | Scan List: Digi Group Hold Times |
| 12 |  | Scan List: Digi Pri Hold Times |
| 13 |  | constant 00 in all samples, meaning unknown |

### n125 (in each record of AnalogAddressBook, 2 bytes)

| byte | bits | what |
|---|---|---|
| 0 |  | number of the line, less 1 |
| 1 |  | number of letters of the text n126 |

### n129 (in each record of ContactTalkGroups, 6 bytes)

| byte | bits | what |
|---|---|---|
| 0 ... 2 |  | Contact/Talk Groups: TG/DMR ID |
| 3 ... 4 |  | number of the line |
| 5 | 0f | constant 00 in all samples, meaning unknown |
| 5 | 10 | Contact/Talk Groups: Call Type |
| 5 | 30 | export column "Call Type" |
| 5 | c0 | export column "Call Alert" |

### n132 (in each record of DigitalContactList, 6 bytes)

| byte | bits | what |
|---|---|---|
| 0 ... 2 |  | Digital Contact List 1: TG/DMR ID |
| 3 ... 4 |  | number of the line |
| 5 | 0f | constant 00 in all samples, meaning unknown |
| 5 | 10 | Digital Contact List 1: Call Type |
| 5 | 30 | export column "Call Type" |
| 5 | c0 | export column "Call Alert" |

### n136 (in each record of Friend List, 3 bytes)

| byte | bits | what |
|---|---|---|
| 0 ... 1 |  | Friend List: TG/DMR ID |
| 2 |  | constant 00 in all samples, meaning unknown |

### n137 (in each record of PrefabricatedSMS, 1 byte)

| byte | bits | what |
|---|---|---|
| 0 |  | number of the line, less 1 |

### n140 (in each record of FM, 4 bytes)

| byte | bits | what |
|---|---|---|
| 0 |  | number of the line, less 1 |
| 1 |  | FM: Scan |
| 2 ... 3 |  | FM: Frequency[MHz] |

### n142 (in each record of ReceiveGroupCallList, 1 byte)

| byte | bits | what |
|---|---|---|
| 0 |  | number of the line, less 1 |

### n146 (in each record of Encryption Code, 5 bytes)

| byte | bits | what |
|---|---|---|
| 0 |  | number of the line, less 1 |
| 1 ... 2 |  | Encryption Code: Encryption Id |
| 3 ... 4 |  | Encryption Code: Encryption Key |

### n148 (in each record of AutoRepeaterOffsetFrequencys, 4 bytes)

| byte | bits | what |
|---|---|---|
| 0 |  | number of the line, less 1 |
| 1 ... 3 |  | Auto Repeater Offset Frequencys: Offset Frequency[MHz] |

### n151 (in each record of 2Tone decode, 6 bytes)

| byte | bits | what |
|---|---|---|
| 0 |  | number of the line, less 1 |
| 1 ... 2 |  | 2Tone decode: 1st Tone Frequency[Hz] |
| 3 ... 4 |  | 2Tone decode: 2nd Tone Frequency[Hz] |
| 5 |  | 2Tone decode: Response |

### n153 (100 bytes)

| byte | bits | what |
|---|---|---|
| 0 ... 1 |  | Alert Tone: Call Permit Tone, First Tone Frequency[Hz] |
| 2 |  | Alert Tone: Call Permit Tone, First Tone Period[10ms] |
| 3 |  | constant 00 in all samples, meaning unknown |
| 4 ... 5 |  | Alert Tone: Call Permit Tone, Second Tone Frequency[Hz] |
| 6 |  | Alert Tone: Call Permit Tone, Second Tone Period[10ms] |
| 7 |  | constant 00 in all samples, meaning unknown |
| 8 ... 9 |  | Alert Tone: Call Permit Tone, Third Tone Frequency[Hz] |
| 10 |  | Alert Tone: Call Permit Tone, Third Tone Period[10ms] |
| 11 |  | constant 00 in all samples, meaning unknown |
| 12 ... 13 |  | Alert Tone: Call Permit Tone, Fourth Tone Frequency[Hz] |
| 14 |  | Alert Tone: Call Permit Tone, Fourth Tone Period[10ms] |
| 15 |  | constant 00 in all samples, meaning unknown |
| 16 ... 17 |  | Alert Tone: Call Permit Tone, Fifth Tone Frequency[Hz] |
| 18 |  | Alert Tone: Call Permit Tone, Fifth Tone Period[10ms] |
| 19 |  | constant 00 in all samples, meaning unknown |
| 20 ... 21 |  | Alert Tone: Idle Channel Tone, First Tone Frequency[Hz] |
| 22 |  | Alert Tone: Idle Channel Tone, First Tone Period[10ms] |
| 23 |  | constant 00 in all samples, meaning unknown |
| 24 ... 25 |  | Alert Tone: Idle Channel Tone, Second Tone Frequency[Hz] |
| 26 |  | Alert Tone: Idle Channel Tone, Second Tone Period[10ms] |
| 27 |  | constant 00 in all samples, meaning unknown |
| 28 ... 29 |  | Alert Tone: Idle Channel Tone, Third Tone Frequency[Hz] |
| 30 |  | Alert Tone: Idle Channel Tone, Third Tone Period[10ms] |
| 31 |  | constant 00 in all samples, meaning unknown |
| 32 ... 33 |  | Alert Tone: Idle Channel Tone, Fourth Tone Frequency[Hz] |
| 34 |  | Alert Tone: Idle Channel Tone, Fourth Tone Period[10ms] |
| 35 |  | constant 00 in all samples, meaning unknown |
| 36 ... 37 |  | Alert Tone: Idle Channel Tone, Fifth Tone Frequency[Hz] |
| 38 |  | Alert Tone: Idle Channel Tone, Fifth Tone Period[10ms] |
| 39 |  | constant 00 in all samples, meaning unknown |
| 40 ... 41 |  | Alert Tone: Call Reset Tone, First Tone Frequency[Hz] |
| 42 |  | Alert Tone: Call Reset Tone, First Tone Period[10ms] |
| 43 |  | constant 00 in all samples, meaning unknown |
| 44 ... 45 |  | Alert Tone: Call Reset Tone, Second Tone Frequency[Hz] |
| 46 |  | Alert Tone: Call Reset Tone, Second Tone Period[10ms] |
| 47 |  | constant 00 in all samples, meaning unknown |
| 48 ... 49 |  | Alert Tone: Call Reset Tone, Third Tone Frequency[Hz] |
| 50 |  | Alert Tone: Call Reset Tone, Third Tone Period[10ms] |
| 51 |  | constant 00 in all samples, meaning unknown |
| 52 ... 53 |  | Alert Tone: Call Reset Tone, Fourth Tone Frequency[Hz] |
| 54 |  | Alert Tone: Call Reset Tone, Fourth Tone Period[10ms] |
| 55 |  | constant 00 in all samples, meaning unknown |
| 56 ... 57 |  | Alert Tone: Call Reset Tone, Fifth Tone Frequency[Hz] |
| 58 |  | Alert Tone: Call Reset Tone, Fifth Tone Period[10ms] |
| 59 |  | constant 00 in all samples, meaning unknown |
| 60 ... 61 |  | Alert Tone 1: Call End Tone, First Tone Frequency[Hz] |
| 62 |  | Alert Tone 1: Call End Tone, First Tone Period[10ms] |
| 63 |  | constant 00 in all samples, meaning unknown |
| 64 ... 65 |  | Alert Tone 1: Call End Tone, Second Tone Frequency[Hz] |
| 66 |  | Alert Tone 1: Call End Tone, Second Tone Period[10ms] |
| 67 |  | constant 00 in all samples, meaning unknown |
| 68 ... 69 |  | Alert Tone 1: Call End Tone, Third Tone Frequency[Hz] |
| 70 |  | Alert Tone 1: Call End Tone, Third Tone Period[10ms] |
| 71 |  | constant 00 in all samples, meaning unknown |
| 72 ... 73 |  | Alert Tone 1: Call End Tone, Fourth Tone Frequency[Hz] |
| 74 |  | Alert Tone 1: Call End Tone, Fourth Tone Period[10ms] |
| 75 |  | constant 00 in all samples, meaning unknown |
| 76 ... 77 |  | Alert Tone 1: Call End Tone, Fifth Tone Frequency[Hz] |
| 78 |  | Alert Tone 1: Call End Tone, Fifth Tone Period[10ms] |
| 79 |  | constant 00 in all samples, meaning unknown |
| 80 ... 81 |  | Alert Tone 1: Call All Tone, First Tone Frequency[Hz] |
| 82 |  | Alert Tone 1: Call All Tone, First Tone Period[10ms] |
| 83 |  | constant 00 in all samples, meaning unknown |
| 84 ... 85 |  | Alert Tone 1: Call All Tone, Second Tone Frequency[Hz] |
| 86 |  | Alert Tone 1: Call All Tone, Second Tone Period[10ms] |
| 87 |  | constant 00 in all samples, meaning unknown |
| 88 ... 89 |  | Alert Tone 1: Call All Tone, Third Tone Frequency[Hz] |
| 90 |  | Alert Tone 1: Call All Tone, Third Tone Period[10ms] |
| 91 |  | constant 00 in all samples, meaning unknown |
| 92 ... 93 |  | Alert Tone 1: Call All Tone, Fourth Tone Frequency[Hz] |
| 94 |  | Alert Tone 1: Call All Tone, Fourth Tone Period[10ms] |
| 95 |  | constant 00 in all samples, meaning unknown |
| 96 ... 97 |  | Alert Tone 1: Call All Tone, Fifth Tone Frequency[Hz] |
| 98 |  | Alert Tone 1: Call All Tone, Fifth Tone Period[10ms] |
| 99 |  | constant 00 in all samples, meaning unknown |

### n155 (22 bytes)

| byte | bits | what |
|---|---|---|
| 0 ... 4 |  | constant 00a040dd00 in all samples, meaning unknown |
| 5 |  | APRS: Transmit Delay[ms] |
| 6 |  | APRS: Send Sub Tone |
| 7 |  | APRS: CTCSS |
| 8 ... 9 |  | APRS: DCS |
| 10 |  | APRS: Manual TX Interval[s] |
| 11 |  | APRS: APRS Auto TX Interval[s] |
| 12 |  | APRS: APRS TX Tone |
| 13 |  | APRS: Fixed Location Beacon |
| 14 ... 16 |  | APRS: Latitude |
| 14 |  | export column "LatiDegree" of APRS |
| 15 |  | export column "LatiMinInt" of APRS |
| 16 |  | export column "LatiMinMark" of APRS |
| 17 |  | APRS: North or South |
| 18 ... 20 |  | APRS: Longitude |
| 18 |  | export column "LongtiDegree" of APRS |
| 19 |  | export column "LongtiMinInt" of APRS |
| 20 |  | export column "LongtiMinMark" of APRS |
| 21 |  | APRS: East or West Hemisphere |

### n157 (1 byte)

| byte | bits | what |
|---|---|---|
| 0 |  | APRS: TOCALL SSID |

### n159 (1 byte)

| byte | bits | what |
|---|---|---|
| 0 |  | APRS: Your SSID |

### n161 (2 bytes)

| byte | bits | what |
|---|---|---|
| 0 |  | APRS: APRS Symbol Table |
| 1 |  | APRS: APRS Map Icon |

### n163 (2 bytes)

| byte | bits | what |
|---|---|---|
| 0 |  | APRS: Transmit Power |
| 1 |  | APRS: Prewave Time[ms] |

### n164 (in each record of RoamingChannel, 12 bytes)

| byte | bits | what |
|---|---|---|
| 0 ... 1 |  | number of the line, less 1 |
| 2 ... 5 |  | Roaming Channel: Receive Frequency |
| 6 ... 9 |  | Roaming Channel: Transmit Frequency |
| 10 |  | Roaming Channel: Color Code |
| 11 |  | Roaming Channel: Slot |

### n167 (in each record of RoamingZone, 2 bytes)

| byte | bits | what |
|---|---|---|
| 0 ... 1 |  | number of the line, less 1 |

### n171 (17354 bytes)

| byte | bits | what |
|---|---|---|
| 0 ... 1 |  | constant 0000 in all samples, meaning unknown |
| 2 |  | UNKNOWN: differs between samples (1 in 4093, 0 in 3) |
| 3 ... 6 |  | constant 00010000 in all samples, meaning unknown |
| 7 ... 8 |  | APRS: Report Channel 1 |
| 9 ... 10 |  | APRS: Report Channel 2 |
| 11 ... 12 |  | APRS: Report Channel 3 |
| 13 ... 14 |  | APRS: Report Channel 4 |
| 15 ... 16 |  | APRS: Report Channel 5 |
| 17 ... 18 |  | APRS: Report Channel 6 |
| 19 ... 20 |  | APRS: Report Channel 7 |
| 21 ... 22 |  | APRS: Report Channel 8 |
| 23 |  | APRS: Support For Roaming |
| 24 |  | APRS: Report Slot 1 |
| 25 |  | APRS: Report Slot 2 |
| 26 |  | APRS: Report Slot 3 |
| 27 |  | APRS: Report Slot 4 |
| 28 |  | APRS: Report Slot 5 |
| 29 |  | APRS: Report Slot 6 |
| 30 |  | APRS: Report Slot 7 |
| 31 |  | APRS: Report Slot 8 |
| 32 |  | APRS: Repeater Activation Delay[ms] |
| 33 ... 35 |  | APRS: APRS TG 1 |
| 36 |  | constant 00 in all samples, meaning unknown |
| 37 ... 39 |  | APRS: APRS TG 2 |
| 40 |  | constant 00 in all samples, meaning unknown |
| 41 ... 43 |  | APRS: APRS TG 3 |
| 44 |  | constant 00 in all samples, meaning unknown |
| 45 ... 47 |  | APRS: APRS TG 4 |
| 48 |  | constant 00 in all samples, meaning unknown |
| 49 ... 51 |  | APRS: APRS TG 5 |
| 52 |  | constant 00 in all samples, meaning unknown |
| 53 ... 55 |  | APRS: APRS TG 6 |
| 56 |  | constant 00 in all samples, meaning unknown |
| 57 ... 59 |  | APRS: APRS TG 7 |
| 60 |  | constant 00 in all samples, meaning unknown |
| 61 ... 63 |  | APRS: APRS TG 8 |
| 64 |  | constant 00 in all samples, meaning unknown |
| 65 |  | APRS: Call Type 1 |
| 66 |  | APRS: Call Type 2 |
| 67 |  | APRS: Call Type 3 |
| 68 |  | APRS: Call Type 4 |
| 69 |  | APRS: Call Type 5 |
| 70 |  | APRS: Call Type 6 |
| 71 |  | APRS: Call Type 7 |
| 72 |  | APRS: Call Type 8 |
| 73 |  | constant 00 in all samples, meaning unknown |
| 74 |  | export column "Receive Filter1" of APRS |
| 75 ... 80 |  | export column "Call Sign1" of APRS |
| 81 |  | export column "Receive Filter2" of APRS |
| 82 ... 87 |  | export column "Call Sign2" of APRS |
| 88 |  | export column "Receive Filter3" of APRS |
| 89 ... 94 |  | export column "Call Sign3" of APRS |
| 95 |  | export column "Receive Filter4" of APRS |
| 96 ... 101 |  | export column "Call Sign4" of APRS |
| 102 |  | export column "Receive Filter5" of APRS |
| 103 ... 108 |  | export column "Call Sign5" of APRS |
| 109 |  | export column "Receive Filter6" of APRS |
| 110 ... 115 |  | export column "Call Sign6" of APRS |
| 116 |  | export column "Receive Filter7" of APRS |
| 117 ... 122 |  | export column "Call Sign7" of APRS |
| 123 |  | export column "Receive Filter8" of APRS |
| 124 ... 129 |  | export column "Call Sign8" of APRS |
| 130 |  | export column "Receive Filter9" of APRS |
| 131 ... 136 |  | export column "Call Sign9" of APRS |
| 137 |  | export column "Receive Filter10" of APRS |
| 138 ... 143 |  | export column "Call Sign10" of APRS |
| 144 |  | export column "Receive Filter11" of APRS |
| 145 ... 150 |  | export column "Call Sign11" of APRS |
| 151 |  | export column "Receive Filter12" of APRS |
| 152 ... 157 |  | export column "Call Sign12" of APRS |
| 158 |  | export column "Receive Filter13" of APRS |
| 159 ... 164 |  | export column "Call Sign13" of APRS |
| 165 |  | export column "Receive Filter14" of APRS |
| 166 ... 171 |  | export column "Call Sign14" of APRS |
| 172 |  | export column "Receive Filter15" of APRS |
| 173 ... 178 |  | export column "Call Sign15" of APRS |
| 179 |  | export column "Receive Filter16" of APRS |
| 180 ... 185 |  | export column "Call Sign16" of APRS |
| 186 |  | export column "Receive Filter17" of APRS |
| 187 ... 192 |  | export column "Call Sign17" of APRS |
| 193 |  | export column "Receive Filter18" of APRS |
| 194 ... 199 |  | export column "Call Sign18" of APRS |
| 200 |  | export column "Receive Filter19" of APRS |
| 201 ... 206 |  | export column "Call Sign19" of APRS |
| 207 |  | export column "Receive Filter20" of APRS |
| 208 ... 213 |  | export column "Call Sign20" of APRS |
| 214 |  | export column "Receive Filter21" of APRS |
| 215 ... 220 |  | export column "Call Sign21" of APRS |
| 221 |  | export column "Receive Filter22" of APRS |
| 222 ... 227 |  | export column "Call Sign22" of APRS |
| 228 |  | export column "Receive Filter23" of APRS |
| 229 ... 234 |  | export column "Call Sign23" of APRS |
| 235 |  | export column "Receive Filter24" of APRS |
| 236 ... 241 |  | export column "Call Sign24" of APRS |
| 242 |  | export column "Receive Filter25" of APRS |
| 243 ... 248 |  | export column "Call Sign25" of APRS |
| 249 |  | export column "Receive Filter26" of APRS |
| 250 ... 255 |  | export column "Call Sign26" of APRS |
| 256 |  | export column "Receive Filter27" of APRS |
| 257 ... 262 |  | export column "Call Sign27" of APRS |
| 263 |  | export column "Receive Filter28" of APRS |
| 264 ... 269 |  | export column "Call Sign28" of APRS |
| 270 |  | export column "Receive Filter29" of APRS |
| 271 ... 276 |  | export column "Call Sign29" of APRS |
| 277 |  | export column "Receive Filter30" of APRS |
| 278 ... 283 |  | export column "Call Sign30" of APRS |
| 284 |  | export column "Receive Filter31" of APRS |
| 285 ... 290 |  | export column "Call Sign31" of APRS |
| 291 |  | export column "Receive Filter32" of APRS |
| 292 ... 297 |  | export column "Call Sign32" of APRS |
| 298 |  | export column "SSID1" of APRS |
| 299 |  | export column "SSID2" of APRS |
| 300 |  | export column "SSID3" of APRS |
| 301 |  | export column "SSID4" of APRS |
| 302 |  | export column "SSID5" of APRS |
| 303 |  | export column "SSID6" of APRS |
| 304 |  | export column "SSID7" of APRS |
| 305 |  | export column "SSID8" of APRS |
| 306 |  | export column "SSID9" of APRS |
| 307 |  | export column "SSID10" of APRS |
| 308 |  | export column "SSID11" of APRS |
| 309 |  | export column "SSID12" of APRS |
| 310 |  | export column "SSID13" of APRS |
| 311 |  | export column "SSID14" of APRS |
| 312 |  | export column "SSID15" of APRS |
| 313 |  | export column "SSID16" of APRS |
| 314 |  | export column "SSID17" of APRS |
| 315 |  | export column "SSID18" of APRS |
| 316 |  | export column "SSID19" of APRS |
| 317 |  | export column "SSID20" of APRS |
| 318 |  | export column "SSID21" of APRS |
| 319 |  | export column "SSID22" of APRS |
| 320 |  | export column "SSID23" of APRS |
| 321 |  | export column "SSID24" of APRS |
| 322 |  | export column "SSID25" of APRS |
| 323 |  | export column "SSID26" of APRS |
| 324 |  | export column "SSID27" of APRS |
| 325 |  | export column "SSID28" of APRS |
| 326 |  | export column "SSID29" of APRS |
| 327 |  | export column "SSID30" of APRS |
| 328 |  | export column "SSID31" of APRS |
| 329 |  | export column "SSID32" of APRS |
| 330 ... 365 |  | constant 000000000000000000000000000000000000000000000000000000000000000000000000 in all samples, meaning unknown |
| 366 |  | APRS: AprsDisTime |
| 367 ... 368 |  | APRS: Aprs Alt Data |
| 369 ... 370 |  | constant 0000 in all samples, meaning unknown |
| 371 |  | APRS: POSITION |
| 372 |  | APRS: MIC-E |
| 373 |  | APRS: OBJECT |
| 374 |  | APRS: ITEM |
| 375 |  | APRS: MESSAGE |
| 376 |  | APRS: WX REPORT |
| 377 |  | APRS: NMEA REPORT |
| 378 |  | APRS: STATUS REPORT |
| 379 |  | APRS: OTHER |
| 380 |  | APRS: Ana AprsTx |
| 381 |  | APRS: Aprs Alt Data; APRS: Aprs Alt Data unit |
| 382 ... 385 |  | APRS: Transmission Frequency1[MHz] |
| 386 ... 389 |  | APRS: Transmission Frequency2[MHz] |
| 390 ... 393 |  | APRS: Transmission Frequency3[MHz] |
| 394 ... 397 |  | APRS: Transmission Frequency4[MHz] |
| 398 ... 401 |  | APRS: Transmission Frequency5[MHz] |
| 402 ... 405 |  | APRS: Transmission Frequency6[MHz] |
| 406 ... 409 |  | APRS: Transmission Frequency7[MHz] |
| 410 ... 413 |  | APRS: Transmission Frequency8[MHz] |
| 414 |  | APRS: PASS ALL |
| 415 |  | Auto repeater: Auto Repeater B |
| 416 ... 418 |  | Auto repeater: Min Freq Of Auto Repeater(VHF) |
| 419 |  | constant 00 in all samples, meaning unknown |
| 420 ... 423 |  | Auto repeater: Max Freq Of Auto Repeater(VHF) |
| 424 ... 427 |  | Auto repeater: Min Freq Of Auto Repeater(UHF) |
| 428 ... 431 |  | Auto repeater: Max Freq Of Auto Repeater(UHF) |
| 432 |  | Other: Address Book Is Sent With Its Own Code |
| 433 |  | Power-on: Default Startup Channel |
| 434 |  | Power-on: Startup Channel A; Power-on: Startup Zone A |
| 435 |  | Power-on: Startup Channel B; Power-on: Startup Zone B |
| 436 |  | Power-on: Startup Channel A |
| 437 |  | Power-on: Startup Channel B |
| 438 |  | Auto repeater: Repeater Check |
| 439 |  | Auto repeater: Repeater check Interval Set |
| 440 |  | Auto repeater: Repeater Check Reconnections |
| 441 |  | Auto repeater: Auto Roaming Start Condition |
| 442 |  | constant 00 in all samples, meaning unknown |
| 443 |  | Display: Separate display |
| 444 |  | Display: CH Switching Keeps Last Caller |
| 445 |  | Display: A Channel Name Color |
| 446 |  | Auto repeater: Repeater Out of Range Notify |
| 447 |  | Display: Backlight Delay of TX[s] |
| 448 |  | Auto repeater: Auto Roaming |
| 449 |  | Auto repeater: Roaming Zone |
| 450 |  | Auto repeater: Out of Range Notify(Times) |
| 451 |  | Other: TOT rekey time[s] |
| 452 ... 453 |  | constant 0000 in all samples, meaning unknown |
| 454 |  | BT: BT Hold Time |
| 455 |  | Other: Microphone Speaker Path |
| 456 |  | Display: Call Sign Display Color |
| 457 |  | GPS/Ranging: Distance Unit |
| 458 |  | BT: BT Ptt Hold |
| 459 |  | BT: Ptt Sleep Time |
| 460 |  | Other: Fan Open |
| 461 |  | Other: Weather Channel |
| 462 |  | GPS/Ranging: GPS Mode |
| 463 |  | Digital Func: Manual Dial -Group TG Hold Time |
| 464 |  | Digital Func: Manual Dial -Private TG Hold Time |
| 465 |  | Key Function: Short Key Push(CH selector) |
| 466 |  | Key Function: Long Key Push(CH selector) |
| 467 |  | Display: B Channel Name Color |
| 468 |  | Display: Standby Char Color |
| 469 |  | Other: Encryption Type |
| 470 |  | Work Mode: Choose Working Mode |
| 471 |  | Display: Standby BK Picture |
| 472 |  | Other: TOT Predict |
| 473 |  | BT: BT RX Delay |
| 474 |  | STE: Ste Time |
| 475 |  | Other: HandOpMode |
| 476 |  | Display: A Zone Name Colour |
| 477 |  | Display: B Zone Name Colour |
| 478 |  | Power Save: Auto Shutdown Type |
| 479 |  | Digital Func: SMS Format |
| 480 |  | AM/FM: AM VFO/MEM |
| 481 |  | AM/FM: AM Work Channel |
| 482 |  | AM/FM: AmOffset |
| 483 |  | AM/FM: Am SqLevel |
| 484 | 01 | Display: Display channel type |
| 484 | 02 | Display: Display time slot |
| 484 | 04 | Display: Display color code |
| 484 | f8 | constant 00 in all samples, meaning unknown |
| 485 |  | Alert Tone: Ana Idle Channel Tone |
| 486 |  | Display: Date Display Format |
| 487 |  | Volume/Audio: Ana Mic Gain |
| 488 |  | BT: Handset Short Key P1 |
| 489 |  | BT: Handset Short Key P2 |
| 490 |  | BT: Handset Short Key P3 |
| 491 |  | BT: Handset Long Key1 P1 |
| 492 |  | BT: Handset Long Key1 P2 |
| 493 |  | BT: Handset Long Key1 P3 |
| 494 |  | BT: Handset Mic Gain |
| 495 |  | constant 00 in all samples, meaning unknown |
| 496 |  | BT: Backlight Duration |
| 497 |  | BT: UpDn Kind |
| 498 |  | GPS/Ranging: GPS Roaming |
| 499 |  | Auto repeater: Rep Cc Limit |
| 500 |  | constant 00 in all samples, meaning unknown |
| 501 |  | Auto repeater: Rep Slot PathA |
| 502 |  | Auto repeater: Rep Slot PathB |
| 503 |  | BT: Rx Noise Reduction Level |
| 504 |  | BT: Bt Synchronization ShutDown Host |
| 505 |  | BT: Handset Long Key2 P1 |
| 506 |  | BT: Handset Long Key2 P2 |
| 507 |  | BT: Handset Long Key2 P3 |
| 508 |  | BT: Tx Noise Reduction Level |
| 509 |  | BT: VoxDelay |
| 510 |  | BT: VoxLevel |
| 511 |  | BT: Bt Vol A |
| 512 |  | BT: Bt Vol B |
| 513 |  | Digital Func: Voice header repetitions |
| 514 ... 515 |  | constant 0000 in all samples, meaning unknown |
| 516 |  | Talk Alias Settings: Alias Display Priority |
| 517 |  | Talk Alias Settings: Alias Data Format |
| 518 |  | constant 00 in all samples, meaning unknown |
| 519 |  | Other: Weather Alarm |
| 520 |  | Auto repeater: Repeater mode |
| 521 |  | constant 00 in all samples, meaning unknown |
| 522 |  | Other: Speaker Mode |
| 523 |  | constant 00 in all samples, meaning unknown |
| 524 ... 587 |  | table AES Encryption Code, line 1: Encryption Key (next line: + 66) |
| 588 |  | table AES Encryption Code, line 1: Encryption Id (next line: + 66) |
| 589 |  | table AES Encryption Code, line 1: Encryption Key (next line: + 66) |

### n174 (in each record of AMAir, 6 bytes)

| byte | bits | what |
|---|---|---|
| 0 |  | number of the line, less 1 |
| 1 |  | AM Air: Scan |
| 2 ... 4 |  | AM Air: Frequency[MHz] |
| 5 |  | constant 00 in all samples, meaning unknown |

### n176 (in each record of AMAir, behind it, 16 bytes)

| byte | bits | what |
|---|---|---|
| 0 ... 15 |  | AM Air: Name |

### n178 (3194 bytes)

| byte | bits | what |
|---|---|---|
| 0 |  | table GPSRoaming, line 1: OnOff (next line: + 12) |
| 1 |  | table GPSRoaming, line 1: Zone (next line: + 12) |
| 2 ... 4 |  | table GPSRoaming, line 1: Latitude Degree (next line: + 12) |
| 2 |  | table GPSRoaming, line 1: Latitude Degree (next line: + 12) |
| 3 ... 4 |  | table GPSRoaming, line 1: Latitude Minute (next line: + 12) |
| 3 |  | table GPSRoaming, line 1: Latitude Minute (next line: + 12) |
| 4 |  | table GPSRoaming, line 1: Latitude Minute1 (next line: + 12) |
| 5 |  | table GPSRoaming, line 1: North or South (next line: + 12) |
| 6 ... 8 |  | table GPSRoaming, line 1: Longtitude Degree (next line: + 12) |
| 6 |  | table GPSRoaming, line 1: Longtitude Degree (next line: + 12) |
| 7 ... 8 |  | table GPSRoaming, line 1: Longtitude Minute (next line: + 12) |
| 7 |  | table GPSRoaming, line 1: Longtitude Minute (next line: + 12) |
| 8 |  | table GPSRoaming, line 1: Longtitude Minute1 (next line: + 12) |
| 9 |  | table GPSRoaming, line 1: East or West (next line: + 12) |
| 10 ... 11 |  | table GPSRoaming, line 1: Radius (next line: + 12); table GPSRoaming, line 1: Radius(Meter) (next line: + 12) |
| 384 |  | table ARC4 Encryption Code, line 1: No. (next line: + 11) |
| 385 ... 394 |  | table ARC4 Encryption Code, line 1: Encryption ID (next line: + 11) |
| 3189 ... 3193 |  | always the letters `V1053` |

## Fields of the windows that are there once

### 2Tone Setting

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| 1st Tone Duration[s] | n46 + 15: 5 ... 100 = `0.5`, `0.6` ... `10.0` | sure | window | 96 | `single-2tone-1st_Tone_Duration_s-a`, `single-2tone-1st_Tone_Duration_s-b`, ... 258 in all |
| 2nd Tone Duration[s] | n46 + 16: 5 ... 100 = `0.5`, `0.6` ... `10.0` | sure | window | 96 | `single-2tone-2nd_Tone_Duration_s-a`, `single-2tone-2nd_Tone_Duration_s-b`, ... 258 in all |
| Auto Reset Time[s] | n46 + 19: 0 ... 250 = `0`, `1` ... `250` | sure | window | 251 | `single-2tone-Auto_Reset_Time_s-a`, `single-2tone-Auto_Reset_Time_s-b`, ... 258 in all |
| Gap Time[ms] | n46 + 18: 0 ... 20 = `0`, `100` ... `2000` | sure | window | 21 | `single-2tone-Gap_Time_ms-a`, `single-2tone-Gap_Time_ms-b`, ... 53 in all |
| Long Tone Duration[s] | n46 + 17: 5 ... 100 = `0.5`, `0.6` ... `10.0` | sure | window | 96 | `single-2tone-Long_Tone_Duration_s-a`, `single-2tone-Long_Tone_Duration_s-b`, ... 258 in all |
| Side Tone | n46 + 20: 1 = ticked, 0 = not ticked | sure | window | 1 | `single-2tone-Side_Tone-a`, `single-2tone-Side_Tone-b` |

### 5Tone Setting

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| 5TONE Dec Units 1 | n34 + 0, bits 01: 1 = ticked, 0 = not ticked | sure | window | 1 | `single-5tone-5TONE_Dec_Units_1-a`, `single-5tone-5TONE_Dec_Units_1-b` |
| 5TONE Dec Units 2 | n34 + 0, bits 02: 2 = ticked, 0 = not ticked | sure | window | 1 | `single-5tone-5TONE_Dec_Units_2-a`, `single-5tone-5TONE_Dec_Units_2-b` |
| 5TONE Dec Units 3 | n34 + 0, bits 04: 4 = ticked, 0 = not ticked | sure | window | 1 | `single-5tone-5TONE_Dec_Units_3-a`, `single-5tone-5TONE_Dec_Units_3-b` |
| 5TONE Dec Units 4 | n34 + 0, bits 08: 8 = ticked, 0 = not ticked | sure | window | 1 | `single-5tone-5TONE_Dec_Units_4-a`, `single-5tone-5TONE_Dec_Units_4-b` |
| 5TONE Dec Units 5 | n34 + 0, bits 10: 16 = ticked, 0 = not ticked | sure | window | 1 | `single-5tone-5TONE_Dec_Units_5-a`, `single-5tone-5TONE_Dec_Units_5-b` |
| 5TONE Dec Units 6 | n34 + 0, bits 20: 32 = ticked, 0 = not ticked | sure | window | 1 | `single-5tone-5TONE_Dec_Units_6-a`, `single-5tone-5TONE_Dec_Units_6-b` |
| 5TONE Dec Units 7 | n34 + 0, bits 40: 64 = ticked, 0 = not ticked | sure | window | 1 | `single-5tone-5TONE_Dec_Units_7-a`, `single-5tone-5TONE_Dec_Units_7-b` |
| Auto Reset Time[s] | n10 + 3: 0 ... 250 = `0`, `1` ... `250` | sure | window | 251 | `single-5tone-Auto_Reset_Time_s-a`, `single-5tone-Auto_Reset_Time_s-b`, `single-5tone-PTT_ID_Pause_Time_s-a`, ... 509 in all |
| BOT Encode ID | the text n25 | sure | window | 3 | `single-5tone-BOT_Encode_ID-a`, `single-5tone-BOT_Encode_ID-b`, `single-5tone-BOT_Standard-a`, ... 280 in all |
| BOT Standard | n26 + 0: 0 = `ZVEI1`, 1 = `ZVEI2`, 2 = `ZVEI3`, 3 = `PZVEI`, 4 = `DZVEI`, 5 = `PDZVEI`, 6 = `CCIR1`, 7 = `CCIR2`, 8 = `PCCIR`, 9 = `EEA`, 10 = `EURO SIGNAL`, 11 = `NATEL`, 12 = `MODAT`, 13 = `CCITT`, 14 = `EIA` | sure | window | 15 | `single-5tone-BOT_Standard-a`, `single-5tone-BOT_Standard-b`, ... 17 in all |
| BOT Time Of Tone[ms] | n26 + 1: 30 ... 100 = `30`, `31` ... `100`; 0 = never touched, shown as `70` | sure | window | 71 | `single-5tone-BOT_Time_Of_Tone_ms-a`, `single-5tone-BOT_Time_Of_Tone_ms-b`, ... 258 in all |
| Decode Standard | n3 + 16: 0 = `ZVEI1`, 1 = `ZVEI2`, 2 = `ZVEI3`, 3 = `PZVEI`, 4 = `DZVEI`, 5 = `PDZVEI`, 6 = `CCIR1`, 7 = `CCIR2`, 8 = `PCCIR`, 9 = `EEA`, 10 = `EURO SIGNAL`, 11 = `NATEL`, 12 = `MODAT`, 13 = `CCITT`, 14 = `EIA` | sure | window | 15 | `single-5tone-Decode_Standard-a`, `single-5tone-Decode_Standard-b`, ... 53 in all |
| Decode Time[ms] | n10 + 9: 0 ... 200 = `0`, `10` ... `2000` | sure | window | 201 | `single-5tone-Decode_Time_ms-a`, `single-5tone-Decode_Time_ms-b`, ... 258 in all |
| Decoding Response | n3 + 15: 0 = `None`, 1 = `Beep Tone`, 2 = `Beep Tone & Respond` | sure | window | 3 | `single-5tone-Decoding_Response-a`, `single-5tone-Decoding_Response-b`, ... 53 in all |
| Disp AnyId | n34 + 1: 1 = ticked, 0 = not ticked | sure | window | 1 | `single-5tone-Disp_AnyId-a`, `single-5tone-Disp_AnyId-b` |
| EOT Encode ID | the text n28 | sure | window | 3 | `single-5tone-EOT_Encode_ID-a`, `single-5tone-EOT_Encode_ID-b`, `single-5tone-EOT_Standard-a`, ... 280 in all |
| EOT Standard | n29 + 0: 0 = `ZVEI1`, 1 = `ZVEI2`, 2 = `ZVEI3`, 3 = `PZVEI`, 4 = `DZVEI`, 5 = `PDZVEI`, 6 = `CCIR1`, 7 = `CCIR2`, 8 = `PCCIR`, 9 = `EEA`, 10 = `EURO SIGNAL`, 11 = `NATEL`, 12 = `MODAT`, 13 = `CCITT`, 14 = `EIA` | sure | window | 15 | `single-5tone-EOT_Standard-a`, `single-5tone-EOT_Standard-b`, ... 17 in all |
| EOT Time Of Tone[ms] | n29 + 1: 30 ... 100 = `30`, `31` ... `100`; 0 = never touched, shown as `70` | sure | window | 71 | `single-5tone-EOT_Time_Of_Tone_ms-a`, `single-5tone-EOT_Time_Of_Tone_ms-b`, ... 258 in all |
| First Tone Length After Stop[ms] | n10 + 10: 0 ... 250 = `0`, `10` ... `2500` | sure | window | 251 | `single-5tone-First_Tone_Length_After_Stop_ms-a`, `single-5tone-First_Tone_Length_After_Stop_ms-b`, ... 262 in all |
| First Tone Length[ms] | n10 + 4: 1 ... 255 = `10`, `20` ... `2550` | sure | window | 255 | `single-5tone-First_Tone_Length_ms-a`, `single-5tone-First_Tone_Length_ms-b`, ... 258 in all |
| PTT ID Pause Time[s] | n10 + 2: 0 = `Off`, 5 ... 75 = `5`, `6` ... `75` | sure | window | 72 | `single-5tone-PTT_ID_Pause_Time_s-a`, `single-5tone-PTT_ID_Pause_Time_s-b`, ... 249 in all |
| Pretime[ms] | n10 + 0: 1 ... 255 = `10`, `20` ... `2550` | sure | window | 255 | `single-5tone-Pretime_ms-a`, `single-5tone-Pretime_ms-b`, ... 258 in all |
| Self ID | the text n9 | sure | window | 3 | `single-5tone-Self_ID-a`, `single-5tone-Self_ID-b` |
| Side Tone | n10 + 5: 1 = ticked, 0 = not ticked | sure | window | 1 | `single-5tone-Side_Tone-a`, `single-5tone-Side_Tone-b` |
| Stop Code | n10 + 7: 0 = `Off`, 11 = `B`, 12 = `C`, 13 = `D`, 15 = `F` | sure | window | 5 | `single-5tone-Stop_Code-a`, `single-5tone-Stop_Code-b`, `single-5tone-Stop_Time_Length_ms-a`, ... 317 in all |
| Stop Time Length[ms] | n10 + 8: 0 ... 255 = `0`, `10` ... `2550` | sure | window | 256 | `single-5tone-Stop_Time_Length_ms-a`, `single-5tone-Stop_Time_Length_ms-b`, ... 258 in all |
| Time Of Decode Tone[ms] | n3 + 18: 30 ... 100 = `30`, `31` ... `100` | sure | window | 71 | `single-5tone-Time_Of_Decode_Tone_ms-a`, `single-5tone-Time_Of_Decode_Tone_ms-b`, ... 258 in all |
| Time-Lapse After Encode[ms] | n10 + 1: 1 ... 255 = `10`, `20` ... `2550` | sure | window | 255 | `single-5tone-Time_Lapse_After_Encode_ms-a`, `single-5tone-Time_Lapse_After_Encode_ms-b`, ... 258 in all |

### AM/FM

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| AM VFO/MEM | n171 + 480: 0 = `VFO`, 1 = `MEM` | sure | window | 2 | `single-AM_FM-AM_VFO_MEM-a`, `single-AM_FM-AM_VFO_MEM-b`, ... 17 in all |
| AM Work Channel | n171 + 481: a line number of list AMAir, less 1; an empty list: an empty box | sure | window | 3 | `single-AM_FM-AM_Work_Channel-a`, `single-AM_FM-AM_Work_Channel-b`, ... 10 in all |
| AM/FM Function | n58 + 45: 0 = `Off`, 1 = `FM`, 2 = `AM(A)`, 3 = `AM(B)` | sure | window | 4 | `single-AM_FM-AM_FM_Function-a`, `single-AM_FM-AM_FM_Function-b`, `single-AM_FM-AM_VFO_MEM-a`, ... 101 in all |
| Am SqLevel | n171 + 483: 0 = `Off`, 1 ... 5 = `1`, `2` ... `5` | sure | window | 6 | `single-AM_FM-Am_SqLevel-a`, `single-AM_FM-Am_SqLevel-b`, ... 17 in all |
| AmOffset | n171 + 482: 0 = `Positive`, 1 = `Negative` | sure | window | 2 | `single-AM_FM-AmOffset-a`, `single-AM_FM-AmOffset-b`, ... 17 in all |
| FM Monitor | n58 + 53: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-AM_FM-FM_Monitor-a`, `single-AM_FM-FM_Monitor-b`, ... 10 in all |
| FM VFO/MEM | n58 + 42: 0 = `VFO`, 1 = `MEM` | sure | window | 2 | `single-AM_FM-FM_VFO_MEM-a`, `single-AM_FM-FM_VFO_MEM-b`, ... 10 in all |
| FM Work Channel | n58 + 41: a line number of list FM, less 1; an empty list: an empty box | sure | window | 3 | `single-AM_FM-FM_Work_Channel-a`, `single-AM_FM-FM_Work_Channel-b`, ... 6 in all |

### APRS

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| APRS Auto TX Interval[s] | n155 + 11: 0 = `Off`, 1 ... 255 = `60`, `75` ... `3870` | sure | export, column "APRS Auto TX Interval[s]" | 256 | `single-aprs-APRS_Auto_TX_Interval_s-a`, `single-aprs-APRS_Auto_TX_Interval_s-b`, ... 258 in all |
| APRS Map Icon | n161 + 1: one letter | sure | export, column "APRS Map Icon" | 2 | `single-aprs-APRS_Map_Icon-a`, `single-aprs-APRS_Map_Icon-b` |
| APRS Symbol Table | n161 + 0: one letter | sure | export, column "APRS Symbol Table" | 2 | `single-aprs-APRS_Symbol_Table-a`, `single-aprs-APRS_Symbol_Table-b` |
| APRS TG 1 | n171 + 33, 3 bytes: number | sure | export, column "Aprs Tg1" | 4 | `single-aprs-APRS_TG_1-a`, `single-aprs-APRS_TG_1-b`, ... 4 in all |
| APRS TG 2 | n171 + 37, 3 bytes: number | sure | export, column "Aprs Tg2" | 4 | `single-aprs-APRS_TG_2-a`, `single-aprs-APRS_TG_2-b`, ... 4 in all |
| APRS TG 3 | n171 + 41, 3 bytes: number | sure | export, column "Aprs Tg3" | 4 | `single-aprs-APRS_TG_3-a`, `single-aprs-APRS_TG_3-b`, ... 4 in all |
| APRS TG 4 | n171 + 45, 3 bytes: number | sure | export, column "Aprs Tg4" | 4 | `single-aprs-APRS_TG_4-a`, `single-aprs-APRS_TG_4-b`, ... 4 in all |
| APRS TG 5 | n171 + 49, 3 bytes: number | sure | export, column "Aprs Tg5" | 4 | `single-aprs-APRS_TG_5-a`, `single-aprs-APRS_TG_5-b`, ... 4 in all |
| APRS TG 6 | n171 + 53, 3 bytes: number | sure | export, column "Aprs Tg6" | 4 | `single-aprs-APRS_TG_6-a`, `single-aprs-APRS_TG_6-b`, ... 4 in all |
| APRS TG 7 | n171 + 57, 3 bytes: number | sure | export, column "Aprs Tg7" | 4 | `single-aprs-APRS_TG_7-a`, `single-aprs-APRS_TG_7-b`, ... 4 in all |
| APRS TG 8 | n171 + 61, 3 bytes: number | sure | export, column "Aprs Tg8" | 4 | `single-aprs-APRS_TG_8-a`, `single-aprs-APRS_TG_8-b`, ... 4 in all |
| APRS TX Tone | n155 + 12: 0 = `Off`, 1 = `On` | sure | export, column "APRS TX Tone" | 2 | `single-aprs-APRS_TX_Tone-a`, `single-aprs-APRS_TX_Tone-b`, ... 53 in all |
| Ana AprsTx | n171 + 380: 0 = `Narrow`, 1 = `Wide` | sure | window | 2 | `single-aprs-Ana_AprsTx-a`, `single-aprs-Ana_AprsTx-b`, ... 53 in all |
| Aprs Alt Data | depends on n171 + 381 (APRS: Aprs Alt Data unit): 0: n171 + 367, 2 bytes: number; 1: n171 + 367, 2 bytes: number x 381/1250, rounded (a foot is 0.3048 m) | likely | window | 4 | `single-aprs-Aprs_Alt_Data-a`, `single-aprs-Aprs_Alt_Data-b`, ... 7 in all |
| Aprs Alt Data unit | n171 + 381: 0 = `Feet`, 1 = `Meter` | sure | window | 2 | `single-aprs-Aprs_Alt_Data_unit-a`, `single-aprs-Aprs_Alt_Data_unit-b`, ... 57 in all |
| AprsDisTime | n171 + 366: 0 ... 12 = `3S`, `4S` ... `15S`, 13 = `Infinity` | sure | window | 14 | `single-aprs-AprsDisTime-a`, `single-aprs-AprsDisTime-b`, ... 53 in all |
| CTCSS | n155 + 7: see row of choices 1 | sure | export, column "CTCSS" | 51 | `single-aprs-CTCSS-a`, `single-aprs-CTCSS-b`, ... 57 in all |
| Call Type 1 | n171 + 65: 0 = `Private Call`, 1 = `Group Call`, 2 = `All Call` | sure | export, column "Call Type1" | 3 | `single-aprs-Call_Type_1-a`, `single-aprs-Call_Type_1-b`, ... 53 in all |
| Call Type 2 | n171 + 66: 0 = `Private Call`, 1 = `Group Call`, 2 = `All Call` | sure | export, column "Call Type2" | 3 | `single-aprs-Call_Type_2-a`, `single-aprs-Call_Type_2-b`, ... 53 in all |
| Call Type 3 | n171 + 67: 0 = `Private Call`, 1 = `Group Call`, 2 = `All Call` | sure | export, column "Call Type3" | 3 | `single-aprs-Call_Type_3-a`, `single-aprs-Call_Type_3-b`, ... 53 in all |
| Call Type 4 | n171 + 68: 0 = `Private Call`, 1 = `Group Call`, 2 = `All Call` | sure | export, column "Call Type4" | 3 | `single-aprs-Call_Type_4-a`, `single-aprs-Call_Type_4-b`, ... 53 in all |
| Call Type 5 | n171 + 69: 0 = `Private Call`, 1 = `Group Call`, 2 = `All Call` | sure | export, column "Call Type5" | 3 | `single-aprs-Call_Type_5-a`, `single-aprs-Call_Type_5-b`, ... 53 in all |
| Call Type 6 | n171 + 70: 0 = `Private Call`, 1 = `Group Call`, 2 = `All Call` | sure | export, column "Call Type6" | 3 | `single-aprs-Call_Type_6-a`, `single-aprs-Call_Type_6-b`, ... 53 in all |
| Call Type 7 | n171 + 71: 0 = `Private Call`, 1 = `Group Call`, 2 = `All Call` | sure | export, column "Call Type7" | 3 | `single-aprs-Call_Type_7-a`, `single-aprs-Call_Type_7-b`, ... 53 in all |
| Call Type 8 | n171 + 72: 0 = `Private Call`, 1 = `Group Call`, 2 = `All Call` | sure | export, column "Call Type8" | 3 | `single-aprs-Call_Type_8-a`, `single-aprs-Call_Type_8-b`, ... 53 in all |
| DCS | n155 + 8, 2 bytes: see row of choices 2 | sure | export, column "DCS" | 512 | `single-aprs-DCS-a`, `single-aprs-DCS-b`, ... 518 in all |
| Digipeater Path | the text n160 | sure | export, column "Enter Your Sending Text" | 11 | `single-aprs-Digipeater_Path-a`, `single-aprs-Digipeater_Path-b`, ... 11 in all |
| East or West Hemisphere | n155 + 21: 0 = `E`, 1 = `W` | sure | export, column "East or West Hemisphere" | 2 | `single-aprs-East_or_West_Hemisphere-a`, `single-aprs-East_or_West_Hemisphere-b`, ... 10 in all |
| Enter Your Sending Text | the text n162 | sure | export, column "Enter Your Sending Text" | 11 | `single-aprs-Enter_Your_Sending_Text-a`, `single-aprs-Enter_Your_Sending_Text-b`, ... 11 in all |
| Fixed Location Beacon | n155 + 13: 0 = `Off`, 1 = `On` | sure | export, column "Fixed Location Beacon" | 2 | `single-aprs-East_or_West_Hemisphere-a`, `single-aprs-East_or_West_Hemisphere-b`, `single-aprs-Fixed_Location_Beacon-a`, ... 75 in all |
| ITEM | n171 + 374: 1 = ticked, 0 = not ticked | sure | export, column "ITEM" | 1 | `single-aprs-ITEM-a`, `single-aprs-ITEM-b` |
| Latitude | n155 + 14: whole degrees d, n155 + 15: whole minutes m, n155 + 16: hundredths of a minute h; shown is d + (m + h/100)/60 with 5 decimals | sure | export, column "LatiMinMark" | 2 | `single-aprs-Latitude-a`, `single-aprs-Latitude-b` |
| Longitude | n155 + 18: whole degrees d, n155 + 19: whole minutes m, n155 + 20: hundredths of a minute h; shown is d + (m + h/100)/60 with 5 decimals | sure | export, column "LongtiMinMark" | 2 | `single-aprs-Longitude-a`, `single-aprs-Longitude-b` |
| MESSAGE | n171 + 375: 1 = ticked, 0 = not ticked | sure | export, column "MESSAGE" | 1 | `single-aprs-MESSAGE-a`, `single-aprs-MESSAGE-b` |
| MIC-E | n171 + 372: 1 = ticked, 0 = not ticked | sure | export, column "MIC-E" | 1 | `single-aprs-MIC_E-a`, `single-aprs-MIC_E-b` |
| Manual TX Interval[s] | n155 + 10: 0 ... 255 = `0`, `1` ... `255` | sure | export, column "Manual TX Interval[s]" | 256 | `single-aprs-Manual_TX_Interval_s-a`, `single-aprs-Manual_TX_Interval_s-b`, ... 258 in all |
| NMEA REPORT | n171 + 377: 1 = ticked, 0 = not ticked | sure | export, column "NMEA REPORT" | 1 | `single-aprs-NMEA_REPORT-a`, `single-aprs-NMEA_REPORT-b` |
| North or South | n155 + 17: 0 = `N`, 1 = `S` | sure | export, column "North or South" | 2 | `single-aprs-North_or_South-a`, `single-aprs-North_or_South-b`, ... 12 in all |
| OBJECT | n171 + 373: 1 = ticked, 0 = not ticked | sure | export, column "OBJECT" | 1 | `single-aprs-OBJECT-a`, `single-aprs-OBJECT-b` |
| OTHER | n171 + 379: 1 = ticked, 0 = not ticked | sure | export, column "OTHER" | 1 | `single-aprs-OTHER-a`, `single-aprs-OTHER-b` |
| PASS ALL | n171 + 414: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-aprs-PASS_ALL-a`, `single-aprs-PASS_ALL-b`, ... 53 in all |
| POSITION | n171 + 371: 1 = ticked, 0 = not ticked | sure | export, column "POSITION" | 1 | `single-aprs-POSITION-a`, `single-aprs-POSITION-b` |
| Prewave Time[ms] | n163 + 1: 0 ... 255 = `0`, `10` ... `2550` | sure | export, column "Prewave Time[ms]" | 256 | `single-aprs-Prewave_Time_ms-a`, `single-aprs-Prewave_Time_ms-b`, ... 258 in all |
| Repeater Activation Delay[ms] | n171 + 32: 0 = `Off`, 1 ... 10 = `100`, `200` ... `1000` | sure | export, column "Repeater Activation Delay[ms]" | 11 | `single-aprs-Repeater_Activation_Delay_ms-a`, `single-aprs-Repeater_Activation_Delay_ms-b`, ... 53 in all |
| Report Channel 1 | n171 + 7, 2 bytes: 0 = `Current Channel`; else a line number of list Channel; an empty list: an empty box | likely | window | 2 | `single-aprs-Report_Channel_1-a`, `single-aprs-Report_Channel_1-b` |
| Report Channel 2 | n171 + 9, 2 bytes: 0 = `Current Channel`; else a line number of list Channel; an empty list: an empty box | likely | window | 2 | `single-aprs-Report_Channel_2-a`, `single-aprs-Report_Channel_2-b` |
| Report Channel 3 | n171 + 11, 2 bytes: 0 = `Current Channel`; else a line number of list Channel; an empty list: an empty box | likely | window | 2 | `single-aprs-Report_Channel_3-a`, `single-aprs-Report_Channel_3-b` |
| Report Channel 4 | n171 + 13, 2 bytes: 0 = `Current Channel`; else a line number of list Channel; an empty list: an empty box | likely | window | 2 | `single-aprs-Report_Channel_4-a`, `single-aprs-Report_Channel_4-b` |
| Report Channel 5 | n171 + 15, 2 bytes: 0 = `Current Channel`; else a line number of list Channel; an empty list: an empty box | likely | window | 2 | `single-aprs-Report_Channel_5-a`, `single-aprs-Report_Channel_5-b` |
| Report Channel 6 | n171 + 17, 2 bytes: 0 = `Current Channel`; else a line number of list Channel; an empty list: an empty box | likely | window | 2 | `single-aprs-Report_Channel_6-a`, `single-aprs-Report_Channel_6-b` |
| Report Channel 7 | n171 + 19, 2 bytes: 0 = `Current Channel`; else a line number of list Channel; an empty list: an empty box | likely | window | 2 | `single-aprs-Report_Channel_7-a`, `single-aprs-Report_Channel_7-b` |
| Report Channel 8 | n171 + 21, 2 bytes: 0 = `Current Channel`; else a line number of list Channel; an empty list: an empty box | likely | window | 2 | `single-aprs-Report_Channel_8-a`, `single-aprs-Report_Channel_8-b` |
| Report Slot 1 | n171 + 24: 0 = `Channel Slot`, 1 = `Slot1`, 2 = `Slot2` | sure | export, column "slot1" | 3 | `single-aprs-Report_Slot_1-a`, `single-aprs-Report_Slot_1-b`, ... 53 in all |
| Report Slot 2 | n171 + 25: 0 = `Channel Slot`, 1 = `Slot1`, 2 = `Slot2` | sure | export, column "slot2" | 3 | `single-aprs-Report_Slot_2-a`, `single-aprs-Report_Slot_2-b`, ... 53 in all |
| Report Slot 3 | n171 + 26: 0 = `Channel Slot`, 1 = `Slot1`, 2 = `Slot2` | sure | export, column "slot3" | 3 | `single-aprs-Report_Slot_3-a`, `single-aprs-Report_Slot_3-b`, ... 53 in all |
| Report Slot 4 | n171 + 27: 0 = `Channel Slot`, 1 = `Slot1`, 2 = `Slot2` | sure | export, column "slot4" | 3 | `single-aprs-Report_Slot_4-a`, `single-aprs-Report_Slot_4-b`, ... 53 in all |
| Report Slot 5 | n171 + 28: 0 = `Channel Slot`, 1 = `Slot1`, 2 = `Slot2` | sure | export, column "slot5" | 3 | `single-aprs-Report_Slot_5-a`, `single-aprs-Report_Slot_5-b`, ... 53 in all |
| Report Slot 6 | n171 + 29: 0 = `Channel Slot`, 1 = `Slot1`, 2 = `Slot2` | sure | export, column "slot6" | 3 | `single-aprs-Report_Slot_6-a`, `single-aprs-Report_Slot_6-b`, ... 53 in all |
| Report Slot 7 | n171 + 30: 0 = `Channel Slot`, 1 = `Slot1`, 2 = `Slot2` | sure | export, column "slot7" | 3 | `single-aprs-Report_Slot_7-a`, `single-aprs-Report_Slot_7-b`, ... 53 in all |
| Report Slot 8 | n171 + 31: 0 = `Channel Slot`, 1 = `Slot1`, 2 = `Slot2` | sure | export, column "slot8" | 3 | `single-aprs-Report_Slot_8-a`, `single-aprs-Report_Slot_8-b`, ... 53 in all |
| STATUS REPORT | n171 + 378: 1 = ticked, 0 = not ticked | sure | export, column "STATUS REPORT" | 1 | `single-aprs-STATUS_REPORT-a`, `single-aprs-STATUS_REPORT-b` |
| Send Sub Tone | n155 + 6: 0 = `Off`, 1 = `CTC`, 2 = `DCS` | sure | export, column "Send Sub Tone" | 3 | `single-aprs-Send_Sub_Tone-a`, `single-aprs-Send_Sub_Tone-b`, ... 61 in all |
| Support For Roaming | n171 + 23: 0 = `Off`, 1 = `On` | sure | export, column "Support For Roaming" | 2 | `single-aprs-Support_For_Roaming-a`, `single-aprs-Support_For_Roaming-b`, ... 53 in all |
| TOCALL | the text n156 | sure | export, column "Enter Your Sending Text" | 3 | `single-aprs-TOCALL-a`, `single-aprs-TOCALL-b` |
| TOCALL SSID | n157 + 0: 0 ... 15 = `0`, `-1` ... `-15` | sure | export, column "TOCALL SSID   (default is 0)" | 16 | `single-aprs-TOCALL_SSID-a`, `single-aprs-TOCALL_SSID-b`, ... 53 in all |
| Transmission Frequency1[MHz] | n171 + 382, 4 bytes: number x 1/100000, written with 5 decimals | sure | export, column "Transmission Frequency0" | 4 | `single-aprs-Transmission_Frequency1_MHz-a`, `single-aprs-Transmission_Frequency1_MHz-b`, ... 4 in all |
| Transmission Frequency2[MHz] | n171 + 386, 4 bytes: number x 1/100000, written with 5 decimals | sure | export, column "Transmission Frequency1" | 4 | `single-aprs-Transmission_Frequency2_MHz-a`, `single-aprs-Transmission_Frequency2_MHz-b`, ... 4 in all |
| Transmission Frequency3[MHz] | n171 + 390, 4 bytes: number x 1/100000, written with 5 decimals | sure | export, column "Transmission Frequency2" | 4 | `single-aprs-Transmission_Frequency3_MHz-a`, `single-aprs-Transmission_Frequency3_MHz-b`, ... 4 in all |
| Transmission Frequency4[MHz] | n171 + 394, 4 bytes: number x 1/100000, written with 5 decimals | sure | export, column "Transmission Frequency3" | 4 | `single-aprs-Transmission_Frequency4_MHz-a`, `single-aprs-Transmission_Frequency4_MHz-b`, ... 4 in all |
| Transmission Frequency5[MHz] | n171 + 398, 4 bytes: number x 1/100000, written with 5 decimals | sure | export, column "Transmission Frequency4" | 4 | `single-aprs-Transmission_Frequency5_MHz-a`, `single-aprs-Transmission_Frequency5_MHz-b`, ... 4 in all |
| Transmission Frequency6[MHz] | n171 + 402, 4 bytes: number x 1/100000, written with 5 decimals | sure | export, column "Transmission Frequency5" | 4 | `single-aprs-Transmission_Frequency6_MHz-a`, `single-aprs-Transmission_Frequency6_MHz-b`, ... 4 in all |
| Transmission Frequency7[MHz] | n171 + 406, 4 bytes: number x 1/100000, written with 5 decimals | sure | export, column "Transmission Frequency6" | 4 | `single-aprs-Transmission_Frequency7_MHz-a`, `single-aprs-Transmission_Frequency7_MHz-b`, ... 4 in all |
| Transmission Frequency8[MHz] | n171 + 410, 4 bytes: number x 1/100000, written with 5 decimals | sure | export, column "Transmission Frequency7" | 4 | `single-aprs-Transmission_Frequency8_MHz-a`, `single-aprs-Transmission_Frequency8_MHz-b`, ... 4 in all |
| Transmit Delay[ms] | n155 + 5: 0 ... 255 = `0`, `20` ... `5100` | sure | export, column "Transmit Delay[ms]" | 256 | `single-aprs-Transmit_Delay_ms-a`, `single-aprs-Transmit_Delay_ms-b`, ... 258 in all |
| Transmit Power | n163 + 0: 0 = `Low`, 1 = `Mid`, 2 = `High`, 3 = `Turbo` | sure | export, column "Transmit Power" | 4 | `single-aprs-Transmit_Power-a`, `single-aprs-Transmit_Power-b`, ... 53 in all |
| WX REPORT | n171 + 376: 1 = ticked, 0 = not ticked | sure | export, column "WX REPORT" | 1 | `single-aprs-WX_REPORT-a`, `single-aprs-WX_REPORT-b` |
| Your Call Sign | the text n158 | sure | export, column "Enter Your Sending Text" | 3 | `single-aprs-Your_Call_Sign-a`, `single-aprs-Your_Call_Sign-b` |
| Your SSID | n159 + 0: 0 ... 15 = `0`, `-1` ... `-15` | sure | export, column "Your SSID" | 16 | `single-aprs-Your_SSID-a`, `single-aprs-Your_SSID-b`, ... 53 in all |

### Alarm Setting

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| Analog Alarm Time[s] | n75 + 51: 1 ... 255 = `1`, `2` ... `255` | sure | window | 255 | `single-alarm-Analog_Alarm_Time_s-a`, `single-alarm-Analog_Alarm_Time_s-b`, ... 255 in all |
| Analog Duration of RX[s] | n75 + 53: 1 ... 255 = `1`, `2` ... `255` | sure | window | 255 | `single-alarm-Analog_Duration_of_RX_s-a`, `single-alarm-Analog_Duration_of_RX_s-b`, ... 258 in all |
| Analog Duration of TX[s] | n75 + 52: 1 ... 255 = `1`, `2` ... `255` | sure | window | 255 | `single-alarm-Analog_Duration_of_TX_s-a`, `single-alarm-Analog_Duration_of_TX_s-b`, ... 258 in all |
| Analog ENI Type Select | n75 + 49: 0 = `None`, 1 = `DTMF`, 2 = `5Tone` | sure | window | 3 | `single-alarm-Analog_ENI_Type_Select-a`, `single-alarm-Analog_ENI_Type_Select-b`, `single-alarm-Analog_Emergency_ID-a`, ... 28 in all |
| Analog Emergency Alarm | n75 + 48: 0 = `Alarm`, 1 = `Transpond+Background`, 2 = `Transpond+Alarm`, 3 = `Both` | sure | window | 4 | `single-alarm-Analog_Duration_of_RX_s-a`, `single-alarm-Analog_Duration_of_RX_s-b`, `single-alarm-Analog_Duration_of_TX_s-a`, ... 347 in all |
| Analog Emergency Channel | n75 + 54, 2 bytes: a line number of list Channel, less 1; offered are only lines with a Channel Type that starts with `A`; an empty list: an empty box | sure | window | 3 | `single-alarm-Analog_Emergency_Channel-a`, `single-alarm-Analog_Emergency_Channel-b`, ... 17 in all |
| Analog Emergency Cycle | n75 + 57: 0 = `Continuous`, 1 ... 255 = `1`, `2` ... `255` | sure | window | 256 | `single-alarm-Analog_Emergency_Cycle-a`, `single-alarm-Analog_Emergency_Cycle-b`, ... 258 in all |
| Analog Emergency ENI Send Select | n75 + 56: 0 = `Assigned Channel`, 1 = `Selected Channel` | sure | window | 2 | `single-alarm-Analog_Emergency_Channel-a`, `single-alarm-Analog_Emergency_Channel-b`, `single-alarm-Analog_Emergency_ENI_Send_Select-a`, ... 75 in all |
| Analog Emergency ID | n75 + 50: a line number of list DTMFEncode, less 1; an empty list: an empty box | likely | window | 3 | `single-alarm-Analog_Emergency_ID-a`, `single-alarm-Analog_Emergency_ID-b`, ... 17 in all |
| Digital Alarm Time[s] | n75 + 61: 1 ... 255 = `1`, `2` ... `255` | sure | window | 255 | `single-alarm-Digital_Alarm_Time_s-a`, `single-alarm-Digital_Alarm_Time_s-b`, ... 258 in all |
| Digital Call Type | n75 + 70: 0 = `Private Call`, 1 = `Group Call`, 2 = `All Call` | sure | window | 3 | `single-alarm-Digital_Call_Type-a`, `single-alarm-Digital_Call_Type-b`, ... 57 in all |
| Digital Duration of RX[s] | n75 + 63: 1 ... 255 = `1`, `2` ... `255` | sure | window | 255 | `single-alarm-Digital_Duration_of_RX_s-a`, `single-alarm-Digital_Duration_of_RX_s-b`, ... 258 in all |
| Digital Duration of TX[s] | n75 + 62: 1 ... 255 = `1`, `2` ... `255` | sure | window | 255 | `single-alarm-Digital_Duration_of_TX_s-a`, `single-alarm-Digital_Duration_of_TX_s-b`, ... 258 in all |
| Digital Emergency Alarm | n75 + 58: 0 = `Alarm`, 1 = `Transpond+Background`, 2 = `Transpond+NoLocalAlarm`, 3 = `Transpond+LocalAlarm` | sure | window | 4 | `single-alarm-Digital_Emergency_Alarm-a`, `single-alarm-Digital_Emergency_Alarm-b`, ... 57 in all |
| Digital Emergency Channel | n75 + 59, 2 bytes: a line number of list Channel, less 1; offered are only lines with a Channel Type that starts with `D`; an empty list: an empty box | sure | window | 4 | `single-alarm-Digital_Emergency_Channel-a`, `single-alarm-Digital_Emergency_Channel-b`, ... 31 in all |
| Digital Emergency Cycle | n75 + 65: 0 = `Continuous`, 1 ... 255 = `1`, `2` ... `255` | sure | window | 256 | `single-alarm-Digital_Emergency_Cycle-a`, `single-alarm-Digital_Emergency_Cycle-b`, ... 258 in all |
| Digital Emergency ENI Send Select | n75 + 64: 0 = `Assigned Channel`, 1 = `Selected Channel` | sure | window | 2 | `single-alarm-Digital_Emergency_Channel-a`, `single-alarm-Digital_Emergency_Channel-b`, `single-alarm-Digital_Emergency_ENI_Send_Select-a`, ... 85 in all |
| Digital TG/DMR ID | n75 + 71, 3 bytes: number | sure | window | 3 | `single-alarm-Digital_TG_DMR_ID-a`, `single-alarm-Digital_TG_DMR_ID-b`, ... 4 in all |
| Receive Alarm | n75 + 69: 1 = ticked, 0 = not ticked | sure | window | 1 | `single-alarm-Receive_Alarm-a`, `single-alarm-Receive_Alarm-b` |
| Work Alone Response | n75 + 68: 0 = `Key`, 1 = `Voice Transmit` | sure | window | 2 | `single-alarm-Work_Alone_Response-a`, `single-alarm-Work_Alone_Response-b`, ... 53 in all |
| Work Alone Response Time | n75 + 66: 0 ... 255 = `1m`, `2m` ... `256m` | sure | window | 256 | `single-alarm-Work_Alone_Response_Time-a`, `single-alarm-Work_Alone_Response_Time-b`, ... 258 in all |
| Work Alone Warning Time | n75 + 67: 0 ... 255 = `1s`, `2s` ... `256s` | sure | window | 256 | `single-alarm-Work_Alone_Warning_Time-a`, `single-alarm-Work_Alone_Warning_Time-b`, ... 258 in all |

### Alert Tone

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| Ana Idle Channel Tone | n171 + 485: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-Alert_Tone-Ana_Idle_Channel_Tone-a`, `single-Alert_Tone-Ana_Idle_Channel_Tone-b`, ... 62 in all |
| Call Alert | n58 + 57: 0 = `None`, 1 = `Ring` | sure | window | 2 | `single-Alert_Tone-Call_Alert-a`, `single-Alert_Tone-Call_Alert-b`, ... 62 in all |
| Call Permit Tone, Fifth Tone Frequency[Hz] | n153 + 16, 2 bytes: number | sure | window | 4 | `single-Alert_Tone-Call_Permit_Tone_Fifth_Tone_Frequency_Hz-a`, `single-Alert_Tone-Call_Permit_Tone_Fifth_Tone_Frequency_Hz-b`, ... 4 in all |
| Call Permit Tone, Fifth Tone Period[10ms] | n153 + 18: number | sure | window | 4 | `single-Alert_Tone-Call_Permit_Tone_Fifth_Tone_Period_10ms-a`, `single-Alert_Tone-Call_Permit_Tone_Fifth_Tone_Period_10ms-b`, ... 4 in all |
| Call Permit Tone, First Tone Frequency[Hz] | n153 + 0, 2 bytes: number | sure | window | 4 | `single-Alert_Tone-Call_Permit_Tone_First_Tone_Frequency_Hz-a`, `single-Alert_Tone-Call_Permit_Tone_First_Tone_Frequency_Hz-b`, ... 4 in all |
| Call Permit Tone, First Tone Period[10ms] | n153 + 2: number | sure | window | 4 | `single-Alert_Tone-Call_Permit_Tone_First_Tone_Period_10ms-a`, `single-Alert_Tone-Call_Permit_Tone_First_Tone_Period_10ms-b`, ... 4 in all |
| Call Permit Tone, Fourth Tone Frequency[Hz] | n153 + 12, 2 bytes: number | sure | window | 4 | `single-Alert_Tone-Call_Permit_Tone_Fourth_Tone_Frequency_Hz-a`, `single-Alert_Tone-Call_Permit_Tone_Fourth_Tone_Frequency_Hz-b`, ... 4 in all |
| Call Permit Tone, Fourth Tone Period[10ms] | n153 + 14: number | sure | window | 4 | `single-Alert_Tone-Call_Permit_Tone_Fourth_Tone_Period_10ms-a`, `single-Alert_Tone-Call_Permit_Tone_Fourth_Tone_Period_10ms-b`, ... 4 in all |
| Call Permit Tone, Second Tone Frequency[Hz] | n153 + 4, 2 bytes: number | sure | window | 4 | `single-Alert_Tone-Call_Permit_Tone_Second_Tone_Frequency_Hz-a`, `single-Alert_Tone-Call_Permit_Tone_Second_Tone_Frequency_Hz-b`, ... 4 in all |
| Call Permit Tone, Second Tone Period[10ms] | n153 + 6: number | sure | window | 4 | `single-Alert_Tone-Call_Permit_Tone_Second_Tone_Period_10ms-a`, `single-Alert_Tone-Call_Permit_Tone_Second_Tone_Period_10ms-b`, ... 4 in all |
| Call Permit Tone, Third Tone Frequency[Hz] | n153 + 8, 2 bytes: number | sure | window | 4 | `single-Alert_Tone-Call_Permit_Tone_Third_Tone_Frequency_Hz-a`, `single-Alert_Tone-Call_Permit_Tone_Third_Tone_Frequency_Hz-b`, ... 4 in all |
| Call Permit Tone, Third Tone Period[10ms] | n153 + 10: number | sure | window | 4 | `single-Alert_Tone-Call_Permit_Tone_Third_Tone_Period_10ms-a`, `single-Alert_Tone-Call_Permit_Tone_Third_Tone_Period_10ms-b`, ... 4 in all |
| Call Reset Tone, Fifth Tone Frequency[Hz] | n153 + 56, 2 bytes: number | sure | window | 4 | `single-Alert_Tone-Call_Reset_Tone_Fifth_Tone_Frequency_Hz-a`, `single-Alert_Tone-Call_Reset_Tone_Fifth_Tone_Frequency_Hz-b`, ... 4 in all |
| Call Reset Tone, Fifth Tone Period[10ms] | n153 + 58: number | sure | window | 4 | `single-Alert_Tone-Call_Reset_Tone_Fifth_Tone_Period_10ms-a`, `single-Alert_Tone-Call_Reset_Tone_Fifth_Tone_Period_10ms-b`, ... 4 in all |
| Call Reset Tone, First Tone Frequency[Hz] | n153 + 40, 2 bytes: number | sure | window | 4 | `single-Alert_Tone-Call_Reset_Tone_First_Tone_Frequency_Hz-a`, `single-Alert_Tone-Call_Reset_Tone_First_Tone_Frequency_Hz-b`, ... 4 in all |
| Call Reset Tone, First Tone Period[10ms] | n153 + 42: number | sure | window | 4 | `single-Alert_Tone-Call_Reset_Tone_First_Tone_Period_10ms-a`, `single-Alert_Tone-Call_Reset_Tone_First_Tone_Period_10ms-b`, ... 4 in all |
| Call Reset Tone, Fourth Tone Frequency[Hz] | n153 + 52, 2 bytes: number | sure | window | 4 | `single-Alert_Tone-Call_Reset_Tone_Fourth_Tone_Frequency_Hz-a`, `single-Alert_Tone-Call_Reset_Tone_Fourth_Tone_Frequency_Hz-b`, ... 4 in all |
| Call Reset Tone, Fourth Tone Period[10ms] | n153 + 54: number | sure | window | 4 | `single-Alert_Tone-Call_Reset_Tone_Fourth_Tone_Period_10ms-a`, `single-Alert_Tone-Call_Reset_Tone_Fourth_Tone_Period_10ms-b`, ... 4 in all |
| Call Reset Tone, Second Tone Frequency[Hz] | n153 + 44, 2 bytes: number | sure | window | 4 | `single-Alert_Tone-Call_Reset_Tone_Second_Tone_Frequency_Hz-a`, `single-Alert_Tone-Call_Reset_Tone_Second_Tone_Frequency_Hz-b`, ... 4 in all |
| Call Reset Tone, Second Tone Period[10ms] | n153 + 46: number | sure | window | 4 | `single-Alert_Tone-Call_Reset_Tone_Second_Tone_Period_10ms-a`, `single-Alert_Tone-Call_Reset_Tone_Second_Tone_Period_10ms-b`, ... 4 in all |
| Call Reset Tone, Third Tone Frequency[Hz] | n153 + 48, 2 bytes: number | sure | window | 4 | `single-Alert_Tone-Call_Reset_Tone_Third_Tone_Frequency_Hz-a`, `single-Alert_Tone-Call_Reset_Tone_Third_Tone_Frequency_Hz-b`, ... 4 in all |
| Call Reset Tone, Third Tone Period[10ms] | n153 + 50: number | sure | window | 4 | `single-Alert_Tone-Call_Reset_Tone_Third_Tone_Period_10ms-a`, `single-Alert_Tone-Call_Reset_Tone_Third_Tone_Period_10ms-b`, ... 4 in all |
| Digi Call ResetTone | n58 + 60: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-Alert_Tone-Digi_Call_ResetTone-a`, `single-Alert_Tone-Digi_Call_ResetTone-b`, ... 62 in all |
| Digi Idle Channel Tone | n73 + 0: 0 = `Off`, 1 = `Type 1`, 2 = `Type 2`, 3 = `Type 3` | sure | window | 4 | `single-Alert_Tone-Digi_Idle_Channel_Tone-a`, `single-Alert_Tone-Digi_Idle_Channel_Tone-b`, ... 62 in all |
| Idle Channel Tone, Fifth Tone Frequency[Hz] | n153 + 36, 2 bytes: number | sure | window | 4 | `single-Alert_Tone-Idle_Channel_Tone_Fifth_Tone_Frequency_Hz-a`, `single-Alert_Tone-Idle_Channel_Tone_Fifth_Tone_Frequency_Hz-b`, ... 4 in all |
| Idle Channel Tone, Fifth Tone Period[10ms] | n153 + 38: number | sure | window | 4 | `single-Alert_Tone-Idle_Channel_Tone_Fifth_Tone_Period_10ms-a`, `single-Alert_Tone-Idle_Channel_Tone_Fifth_Tone_Period_10ms-b`, ... 4 in all |
| Idle Channel Tone, First Tone Frequency[Hz] | n153 + 20, 2 bytes: number | sure | window | 4 | `single-Alert_Tone-Idle_Channel_Tone_First_Tone_Frequency_Hz-a`, `single-Alert_Tone-Idle_Channel_Tone_First_Tone_Frequency_Hz-b`, ... 4 in all |
| Idle Channel Tone, First Tone Period[10ms] | n153 + 22: number | sure | window | 4 | `single-Alert_Tone-Idle_Channel_Tone_First_Tone_Period_10ms-a`, `single-Alert_Tone-Idle_Channel_Tone_First_Tone_Period_10ms-b`, ... 4 in all |
| Idle Channel Tone, Fourth Tone Frequency[Hz] | n153 + 32, 2 bytes: number | sure | window | 4 | `single-Alert_Tone-Idle_Channel_Tone_Fourth_Tone_Frequency_Hz-a`, `single-Alert_Tone-Idle_Channel_Tone_Fourth_Tone_Frequency_Hz-b`, ... 4 in all |
| Idle Channel Tone, Fourth Tone Period[10ms] | n153 + 34: number | sure | window | 4 | `single-Alert_Tone-Idle_Channel_Tone_Fourth_Tone_Period_10ms-a`, `single-Alert_Tone-Idle_Channel_Tone_Fourth_Tone_Period_10ms-b`, ... 4 in all |
| Idle Channel Tone, Second Tone Frequency[Hz] | n153 + 24, 2 bytes: number | sure | window | 4 | `single-Alert_Tone-Idle_Channel_Tone_Second_Tone_Frequency_Hz-a`, `single-Alert_Tone-Idle_Channel_Tone_Second_Tone_Frequency_Hz-b`, ... 4 in all |
| Idle Channel Tone, Second Tone Period[10ms] | n153 + 26: number | sure | window | 4 | `single-Alert_Tone-Idle_Channel_Tone_Second_Tone_Period_10ms-a`, `single-Alert_Tone-Idle_Channel_Tone_Second_Tone_Period_10ms-b`, ... 4 in all |
| Idle Channel Tone, Third Tone Frequency[Hz] | n153 + 28, 2 bytes: number | sure | window | 4 | `single-Alert_Tone-Idle_Channel_Tone_Third_Tone_Frequency_Hz-a`, `single-Alert_Tone-Idle_Channel_Tone_Third_Tone_Frequency_Hz-b`, ... 4 in all |
| Idle Channel Tone, Third Tone Period[10ms] | n153 + 30: number | sure | window | 4 | `single-Alert_Tone-Idle_Channel_Tone_Third_Tone_Period_10ms-a`, `single-Alert_Tone-Idle_Channel_Tone_Third_Tone_Period_10ms-b`, ... 4 in all |
| Key Tone | n58 + 0: 0 = `Off`, 1 ... 8 = `1`, `2` ... `8`, 9 = `With The Receive Tone A`, 10 = `With The Receive Tone B` | sure | window | 11 | `single-Alert_Tone-Key_Tone-a`, `single-Alert_Tone-Key_Tone-b`, ... 62 in all |
| SMS Alert | n58 + 51: 0 = `None`, 1 = `Ring` | sure | window | 2 | `single-Alert_Tone-SMS_Alert-a`, `single-Alert_Tone-SMS_Alert-b`, ... 62 in all |
| Startup Sound | n73 + 3: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-Alert_Tone-Startup_Sound-a`, `single-Alert_Tone-Startup_Sound-b`, ... 62 in all |
| Talk Permit | n58 + 59: 0 = `Off`, 1 = `Digital`, 2 = `Analog`, 3 = `Digital&Analog` | sure | window | 4 | `single-Alert_Tone-Talk_Permit-a`, `single-Alert_Tone-Talk_Permit-b`, ... 62 in all |
| plug-in recording tone | n75 + 38: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-Alert_Tone-plug_in_recording_tone-a`, `single-Alert_Tone-plug_in_recording_tone-b`, ... 62 in all |

### Alert Tone 1

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| Call All Tone, Fifth Tone Frequency[Hz] | n153 + 96, 2 bytes: number | sure | window | 4 | `single-Alert_Tone_1-Call_All_Tone_Fifth_Tone_Frequency_Hz-a`, `single-Alert_Tone_1-Call_All_Tone_Fifth_Tone_Frequency_Hz-b`, ... 4 in all |
| Call All Tone, Fifth Tone Period[10ms] | n153 + 98: number | sure | window | 4 | `single-Alert_Tone_1-Call_All_Tone_Fifth_Tone_Period_10ms-a`, `single-Alert_Tone_1-Call_All_Tone_Fifth_Tone_Period_10ms-b`, ... 4 in all |
| Call All Tone, First Tone Frequency[Hz] | n153 + 80, 2 bytes: number | sure | window | 4 | `single-Alert_Tone_1-Call_All_Tone_First_Tone_Frequency_Hz-a`, `single-Alert_Tone_1-Call_All_Tone_First_Tone_Frequency_Hz-b`, ... 4 in all |
| Call All Tone, First Tone Period[10ms] | n153 + 82: number | sure | window | 4 | `single-Alert_Tone_1-Call_All_Tone_First_Tone_Period_10ms-a`, `single-Alert_Tone_1-Call_All_Tone_First_Tone_Period_10ms-b`, ... 4 in all |
| Call All Tone, Fourth Tone Frequency[Hz] | n153 + 92, 2 bytes: number | sure | window | 4 | `single-Alert_Tone_1-Call_All_Tone_Fourth_Tone_Frequency_Hz-a`, `single-Alert_Tone_1-Call_All_Tone_Fourth_Tone_Frequency_Hz-b`, ... 4 in all |
| Call All Tone, Fourth Tone Period[10ms] | n153 + 94: number | sure | window | 4 | `single-Alert_Tone_1-Call_All_Tone_Fourth_Tone_Period_10ms-a`, `single-Alert_Tone_1-Call_All_Tone_Fourth_Tone_Period_10ms-b`, ... 4 in all |
| Call All Tone, Second Tone Frequency[Hz] | n153 + 84, 2 bytes: number | sure | window | 4 | `single-Alert_Tone_1-Call_All_Tone_Second_Tone_Frequency_Hz-a`, `single-Alert_Tone_1-Call_All_Tone_Second_Tone_Frequency_Hz-b`, ... 4 in all |
| Call All Tone, Second Tone Period[10ms] | n153 + 86: number | sure | window | 4 | `single-Alert_Tone_1-Call_All_Tone_Second_Tone_Period_10ms-a`, `single-Alert_Tone_1-Call_All_Tone_Second_Tone_Period_10ms-b`, ... 4 in all |
| Call All Tone, Third Tone Frequency[Hz] | n153 + 88, 2 bytes: number | sure | window | 4 | `single-Alert_Tone_1-Call_All_Tone_Third_Tone_Frequency_Hz-a`, `single-Alert_Tone_1-Call_All_Tone_Third_Tone_Frequency_Hz-b`, ... 4 in all |
| Call All Tone, Third Tone Period[10ms] | n153 + 90: number | sure | window | 4 | `single-Alert_Tone_1-Call_All_Tone_Third_Tone_Period_10ms-a`, `single-Alert_Tone_1-Call_All_Tone_Third_Tone_Period_10ms-b`, ... 4 in all |
| Call End Tone, Fifth Tone Frequency[Hz] | n153 + 76, 2 bytes: number | sure | window | 4 | `single-Alert_Tone_1-Call_End_Tone_Fifth_Tone_Frequency_Hz-a`, `single-Alert_Tone_1-Call_End_Tone_Fifth_Tone_Frequency_Hz-b`, ... 4 in all |
| Call End Tone, Fifth Tone Period[10ms] | n153 + 78: number | sure | window | 4 | `single-Alert_Tone_1-Call_End_Tone_Fifth_Tone_Period_10ms-a`, `single-Alert_Tone_1-Call_End_Tone_Fifth_Tone_Period_10ms-b`, ... 4 in all |
| Call End Tone, First Tone Frequency[Hz] | n153 + 60, 2 bytes: number | sure | window | 4 | `single-Alert_Tone_1-Call_End_Tone_First_Tone_Frequency_Hz-a`, `single-Alert_Tone_1-Call_End_Tone_First_Tone_Frequency_Hz-b`, ... 4 in all |
| Call End Tone, First Tone Period[10ms] | n153 + 62: number | sure | window | 4 | `single-Alert_Tone_1-Call_End_Tone_First_Tone_Period_10ms-a`, `single-Alert_Tone_1-Call_End_Tone_First_Tone_Period_10ms-b`, ... 4 in all |
| Call End Tone, Fourth Tone Frequency[Hz] | n153 + 72, 2 bytes: number | sure | window | 4 | `single-Alert_Tone_1-Call_End_Tone_Fourth_Tone_Frequency_Hz-a`, `single-Alert_Tone_1-Call_End_Tone_Fourth_Tone_Frequency_Hz-b`, ... 4 in all |
| Call End Tone, Fourth Tone Period[10ms] | n153 + 74: number | sure | window | 4 | `single-Alert_Tone_1-Call_End_Tone_Fourth_Tone_Period_10ms-a`, `single-Alert_Tone_1-Call_End_Tone_Fourth_Tone_Period_10ms-b`, ... 4 in all |
| Call End Tone, Second Tone Frequency[Hz] | n153 + 64, 2 bytes: number | sure | window | 4 | `single-Alert_Tone_1-Call_End_Tone_Second_Tone_Frequency_Hz-a`, `single-Alert_Tone_1-Call_End_Tone_Second_Tone_Frequency_Hz-b`, ... 4 in all |
| Call End Tone, Second Tone Period[10ms] | n153 + 66: number | sure | window | 4 | `single-Alert_Tone_1-Call_End_Tone_Second_Tone_Period_10ms-a`, `single-Alert_Tone_1-Call_End_Tone_Second_Tone_Period_10ms-b`, ... 4 in all |
| Call End Tone, Third Tone Frequency[Hz] | n153 + 68, 2 bytes: number | sure | window | 4 | `single-Alert_Tone_1-Call_End_Tone_Third_Tone_Frequency_Hz-a`, `single-Alert_Tone_1-Call_End_Tone_Third_Tone_Frequency_Hz-b`, ... 4 in all |
| Call End Tone, Third Tone Period[10ms] | n153 + 70: number | sure | window | 4 | `single-Alert_Tone_1-Call_End_Tone_Third_Tone_Period_10ms-a`, `single-Alert_Tone_1-Call_End_Tone_Third_Tone_Period_10ms-b`, ... 4 in all |

### Auto repeater

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| Auto Repeater A | n75 + 2: 0 = `Off`, 1 = `Positive`, 2 = `Negative` | sure | window | 3 | `single-Auto_repeater-Auto_Repeater_A-a`, `single-Auto_repeater-Auto_Repeater_A-b`, ... 66 in all |
| Auto Repeater B | n171 + 415: 0 = `Off`, 1 = `Positive`, 2 = `Negative` | sure | window | 3 | `single-Auto_repeater-Auto_Repeater_B-a`, `single-Auto_repeater-Auto_Repeater_B-b`, ... 66 in all |
| Auto Repeater(UHF) | n75 + 22: a line number of list AutoRepeaterOffsetFrequencys; 0 = `Off`; an empty list: an empty box | likely | window | 4 | `single-Auto_repeater-Auto_Repeater_UHF-a`, `single-Auto_repeater-Auto_Repeater_UHF-b`, ... 62 in all |
| Auto Repeater(VHF) | n75 + 23: a line number of list AutoRepeaterOffsetFrequencys; 0 = `Off`; an empty list: an empty box | likely | window | 4 | `single-Auto_repeater-Auto_Repeater_VHF-a`, `single-Auto_repeater-Auto_Repeater_VHF-b`, ... 62 in all |
| Auto Roaming | n171 + 448: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-Auto_repeater-Auto_Roaming-a`, `single-Auto_repeater-Auto_Roaming-b`, ... 66 in all |
| Auto Roaming Start Condition | n171 + 441: 0 = `Fixed time`, 1 = `Repeater Check` | sure | window | 2 | `single-Auto_repeater-Auto_Roaming_Start_Condition-a`, `single-Auto_repeater-Auto_Roaming_Start_Condition-b`, ... 66 in all |
| Auto Roaming at Fixed Time[m] | n75 + 44: 0 ... 255 = `1`, `2` ... `256` | sure | window | 256 | `single-Auto_repeater-Auto_Roaming_at_Fixed_Time_m-a`, `single-Auto_repeater-Auto_Roaming_at_Fixed_Time_m-b`, ... 258 in all |
| Max Freq Of Auto Repeater(UHF) | n171 + 428, 4 bytes: number x 1/100000, written with 5 decimals | sure | window | 4 | `single-Auto_repeater-Max_Freq_Of_Auto_Repeater_UHF-a`, `single-Auto_repeater-Max_Freq_Of_Auto_Repeater_UHF-b`, ... 4 in all |
| Max Freq Of Auto Repeater(VHF) | n171 + 420, 4 bytes: number x 1/100000, written with 5 decimals | sure | window | 4 | `single-Auto_repeater-Max_Freq_Of_Auto_Repeater_VHF-a`, `single-Auto_repeater-Max_Freq_Of_Auto_Repeater_VHF-b`, ... 4 in all |
| Min Freq Of Auto Repeater(UHF) | n171 + 424, 4 bytes: number x 1/100000, written with 5 decimals | sure | window | 4 | `single-Auto_repeater-Min_Freq_Of_Auto_Repeater_UHF-a`, `single-Auto_repeater-Min_Freq_Of_Auto_Repeater_UHF-b`, ... 4 in all |
| Min Freq Of Auto Repeater(VHF) | n171 + 416, 3 bytes: number x 1/100000, written with 5 decimals | sure | window | 4 | `single-Auto_repeater-Min_Freq_Of_Auto_Repeater_VHF-a`, `single-Auto_repeater-Min_Freq_Of_Auto_Repeater_VHF-b`, ... 4 in all |
| Out of Range Notify(Times) | n171 + 450: 0 ... 9 = `1`, `2` ... `10` | sure | window | 10 | `single-Auto_repeater-Out_of_Range_Notify_Times-a`, `single-Auto_repeater-Out_of_Range_Notify_Times-b`, ... 62 in all |
| Rep Cc Limit | n171 + 499: 0 = `Off`, 1 = `Match Channel A Color Code`, 2 = `Match Channel B Color Code` | sure | window | 3 | `single-Auto_repeater-Rep_Cc_Limit-a`, `single-Auto_repeater-Rep_Cc_Limit-b`, ... 62 in all |
| Rep Slot PathA | n171 + 501: 0 = `Off`, 1 = `Channel A Fixed Time Slot 1`, 2 = `Channel A Fixed Time Slot 2` | sure | window | 3 | `single-Auto_repeater-Rep_Slot_PathA-a`, `single-Auto_repeater-Rep_Slot_PathA-b`, ... 62 in all |
| Rep Slot PathB | n171 + 502: 0 = `Off`, 1 = `Channel B Fixed Time Slot 1`, 2 = `Channel B Fixed Time Slot 2` | sure | window | 3 | `single-Auto_repeater-Rep_Slot_PathB-a`, `single-Auto_repeater-Rep_Slot_PathB-b`, ... 62 in all |
| Repeater Check | n171 + 438: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-Auto_repeater-Repeater_Check-a`, `single-Auto_repeater-Repeater_Check-b`, ... 62 in all |
| Repeater Check Reconnections | n171 + 440: 0 = `1`, 1 = `2`, 2 = `3` | sure | window | 3 | `single-Auto_repeater-Repeater_Check_Reconnections-a`, `single-Auto_repeater-Repeater_Check_Reconnections-b`, ... 62 in all |
| Repeater Out of Range Notify | n171 + 446: 0 = `Off`, 1 = `Bell`, 2 = `Voice` | sure | window | 3 | `single-Auto_repeater-Repeater_Out_of_Range_Notify-a`, `single-Auto_repeater-Repeater_Out_of_Range_Notify-b`, ... 62 in all |
| Repeater check Interval Set | n171 + 439: 0 ... 9 = `5`, `10` ... `50` | sure | window | 10 | `single-Auto_repeater-Repeater_check_Interval_Set-a`, `single-Auto_repeater-Repeater_check_Interval_Set-b`, ... 62 in all |
| Repeater mode | n171 + 520: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-Auto_repeater-Repeater_mode-a`, `single-Auto_repeater-Repeater_mode-b`, ... 62 in all |
| Roaming Effect Wait[s] | n75 + 46: 0 = `Off`, 1 ... 30 = `1`, `2` ... `30` | sure | window | 31 | `single-Auto_repeater-Roaming_Effect_Wait_s-a`, `single-Auto_repeater-Roaming_Effect_Wait_s-b`, ... 62 in all |
| Roaming Zone | n171 + 449: a line number of list RoamingZone, less 1; an empty list: an empty box | likely | window | 3 | `single-Auto_repeater-Roaming_Zone-a`, `single-Auto_repeater-Roaming_Zone-b`, ... 62 in all |

### BT

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| BT + int mic | n75 + 36: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-BT-BT_int_mic-a`, `single-BT-BT_int_mic-b`, ... 62 in all |
| BT + int spk | n75 + 37: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-BT-BT_int_spk-a`, `single-BT-BT_int_spk-b`, ... 62 in all |
| BT Hold Time | n171 + 454: 0 = `Off`, 1 ... 30 = `1s`, `2s` ... `30s`, 31 = `Infinite` | sure | window | 32 | `single-BT-BT_Hold_Time-a`, `single-BT-BT_Hold_Time-b`, ... 62 in all |
| BT MIC Gain | n75 + 40: 0 ... 4 = `1`, `2` ... `5` | sure | window | 5 | `single-BT-BT_MIC_Gain-a`, `single-BT-BT_MIC_Gain-b`, ... 62 in all |
| BT On/Off | n75 + 35: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-BT-BT_On_Off-a`, `single-BT-BT_On_Off-b`, ... 62 in all |
| BT Ptt Hold | n171 + 458: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-BT-BT_Ptt_Hold-a`, `single-BT-BT_Ptt_Hold-b`, ... 62 in all |
| BT RX Delay | n171 + 473: 0 = `30ms`, 1 ... 10 = `1.0s`, `1.5s` ... `5.5s` | sure | window | 11 | `single-BT-BT_RX_Delay-a`, `single-BT-BT_RX_Delay-b`, ... 62 in all |
| BT Spk Gain | n75 + 41: 0 ... 4 = `1`, `2` ... `5` | sure | window | 5 | `single-BT-BT_Spk_Gain-a`, `single-BT-BT_Spk_Gain-b`, ... 62 in all |
| Backlight Duration | n171 + 496: 0 = `Always`, 1 ... 5 = `5s`, `10s` ... `25s`, 6 ... 10 = `1min`, `2min` ... `5min`, 11 = `15min`, 12 = `35min`, 13 = `45min`, 14 = `1Hour` | sure | window | 15 | `single-BT-Backlight_Duration-a`, `single-BT-Backlight_Duration-b`, ... 62 in all |
| Bt Synchronization ShutDown Host | n171 + 504: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-BT-Bt_Synchronization_ShutDown_Host-a`, `single-BT-Bt_Synchronization_ShutDown_Host-b`, ... 62 in all |
| Bt Vol A | n171 + 511: 0 ... 32 = `0`, `1` ... `32` | sure | window | 33 | `single-BT-Bt_Vol_A-a`, `single-BT-Bt_Vol_A-b`, ... 62 in all |
| Bt Vol B | n171 + 512: 0 ... 32 = `0`, `1` ... `32` | sure | window | 33 | `single-BT-Bt_Vol_B-a`, `single-BT-Bt_Vol_B-b`, ... 62 in all |
| Handset Long Key1 P1 | n171 + 491: see row of choices 3 | sure | window | 54 | `single-BT-Handset_Long_Key1_P1-a`, `single-BT-Handset_Long_Key1_P1-b`, ... 62 in all |
| Handset Long Key1 P2 | n171 + 492: see row of choices 3 | sure | window | 54 | `single-BT-Handset_Long_Key1_P2-a`, `single-BT-Handset_Long_Key1_P2-b`, ... 62 in all |
| Handset Long Key1 P3 | n171 + 493: see row of choices 3 | sure | window | 54 | `single-BT-Handset_Long_Key1_P3-a`, `single-BT-Handset_Long_Key1_P3-b`, ... 62 in all |
| Handset Long Key2 P1 | n171 + 505: see row of choices 3 | sure | window | 54 | `single-BT-Handset_Long_Key2_P1-a`, `single-BT-Handset_Long_Key2_P1-b`, ... 62 in all |
| Handset Long Key2 P2 | n171 + 506: see row of choices 3 | sure | window | 54 | `single-BT-Handset_Long_Key2_P2-a`, `single-BT-Handset_Long_Key2_P2-b`, ... 62 in all |
| Handset Long Key2 P3 | n171 + 507: see row of choices 3 | sure | window | 54 | `single-BT-Handset_Long_Key2_P3-a`, `single-BT-Handset_Long_Key2_P3-b`, ... 62 in all |
| Handset Mic Gain | n171 + 494: 0 ... 4 = `1`, `2` ... `5` | sure | window | 5 | `single-BT-Handset_Mic_Gain-a`, `single-BT-Handset_Mic_Gain-b`, ... 62 in all |
| Handset Short Key P1 | n171 + 488: see row of choices 4 | sure | window | 57 | `single-BT-Handset_Short_Key_P1-a`, `single-BT-Handset_Short_Key_P1-b`, ... 67 in all |
| Handset Short Key P2 | n171 + 489: see row of choices 4 | sure | window | 57 | `single-BT-Handset_Short_Key_P2-a`, `single-BT-Handset_Short_Key_P2-b`, ... 67 in all |
| Handset Short Key P3 | n171 + 490: see row of choices 4 | sure | window | 57 | `single-BT-Handset_Short_Key_P3-a`, `single-BT-Handset_Short_Key_P3-b`, ... 67 in all |
| Ptt Sleep Time | n171 + 459: 0 = `infinity`, 1 ... 4 = `1min`, `2min` ... `4min` | sure | window | 5 | `single-BT-Ptt_Sleep_Time-a`, `single-BT-Ptt_Sleep_Time-b`, ... 62 in all |
| Rx Noise Reduction Level | n171 + 503: 0 = `Off`, 1 ... 9 = `1`, `2` ... `9` | sure | window | 10 | `single-BT-Rx_Noise_Reduction_Level-a`, `single-BT-Rx_Noise_Reduction_Level-b`, ... 62 in all |
| Tx Noise Reduction Level | n171 + 508: 0 = `Off`, 1 ... 9 = `1`, `2` ... `9` | sure | window | 10 | `single-BT-Tx_Noise_Reduction_Level-a`, `single-BT-Tx_Noise_Reduction_Level-b`, ... 62 in all |
| UpDn Kind | n171 + 497: 0 = `Channel/frequency`, 1 = `Volume` | sure | window | 2 | `single-BT-UpDn_Kind-a`, `single-BT-UpDn_Kind-b`, ... 62 in all |
| VoxDelay | n171 + 509: 0 ... 9 = `0.5`, `1.0` ... `5.0` | sure | window | 10 | `single-BT-VoxDelay-a`, `single-BT-VoxDelay-b`, ... 62 in all |
| VoxLevel | n171 + 510: 0 ... 8 = `1`, `2` ... `9` | sure | window | 9 | `single-BT-VoxLevel-a`, `single-BT-VoxLevel-b`, ... 62 in all |

### DTMF Setting

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| Auto Reset Time[s] | n46 + 5: 0 ... 250 = `0`, `1` ... `250` | sure | window | 251 | `single-dtmf-Auto_Reset_Time_s-a`, `single-dtmf-Auto_Reset_Time_s-b`, `single-dtmf-PTT_ID_Pause_Time_s-a`, ... 509 in all |
| D Code Pause | n46 + 14: 0 = `Off`, 1 ... 16 = `1Second`, `2Second` ... `16Second` | sure | window | 17 | `single-dtmf-D_Code_Pause-a`, `single-dtmf-D_Code_Pause-b`, ... 53 in all |
| DTMF Interval Character | n46 + 0: 10 = `A`, 11 = `B`, 12 = `C`, 13 = `D`, 14 = `*`, 15 = `#` | sure | window | 6 | `single-dtmf-DTMF_Interval_Character-a`, `single-dtmf-DTMF_Interval_Character-b`, ... 53 in all |
| DTMF Self ID | n46 + 6, 3 bytes: letters, filled up behind with byte 00 | sure | window | 3 | `single-dtmf-DTMF_Self_ID-a`, `single-dtmf-DTMF_Self_ID-b` |
| DTMF Transmitting Time | n46 + 12: 0 = `50Millisecond`, 1 = `100Millisecond`, 2 = `200Millisecond`, 3 = `300Millisecond`, 4 = `500Millisecond` | sure | window | 5 | `single-dtmf-DTMF_Transmitting_Time-a`, `single-dtmf-DTMF_Transmitting_Time-b`, ... 53 in all |
| Decoding Response | n46 + 2: 0 = `None`, 1 = `Beep Tone`, 2 = `Beep Tone & Respond` | sure | window | 3 | `single-dtmf-Decoding_Response-a`, `single-dtmf-Decoding_Response-b`, ... 53 in all |
| First Digit Time[ms] | n46 + 4: 0 ... 250 = `0`, `10` ... `2500` | sure | window | 251 | `single-dtmf-First_Digit_Time_ms-a`, `single-dtmf-First_Digit_Time_ms-b`, ... 258 in all |
| Group Code | n46 + 1: 10 = `A`, 11 = `B`, 12 = `C`, 13 = `D`, 14 = `*`, 15 = `#`, 255 = `Off` | sure | window | 7 | `single-dtmf-Group_Code-a`, `single-dtmf-Group_Code-b`, ... 53 in all |
| M1 | the text n36 of line 1 of list DTMFEncode, letter `F` stands for `#`, letter `E` stands for `*`; no such line: empty | sure | window | 3 | `single-dtmf-M1-a`, `single-dtmf-M1-b` |
| M10 | the text n36 of line 10 of list DTMFEncode, letter `F` stands for `#`, letter `E` stands for `*`; no such line: empty | sure | window | 3 | `single-dtmf-M10-a`, `single-dtmf-M10-b` |
| M11 | the text n36 of line 11 of list DTMFEncode, letter `F` stands for `#`, letter `E` stands for `*`; no such line: empty | sure | window | 3 | `single-dtmf-M11-a`, `single-dtmf-M11-b` |
| M12 | the text n36 of line 12 of list DTMFEncode, letter `F` stands for `#`, letter `E` stands for `*`; no such line: empty | sure | window | 3 | `single-dtmf-M12-a`, `single-dtmf-M12-b` |
| M13 | the text n36 of line 13 of list DTMFEncode, letter `F` stands for `#`, letter `E` stands for `*`; no such line: empty | sure | window | 3 | `single-dtmf-M13-a`, `single-dtmf-M13-b` |
| M14 | the text n36 of line 14 of list DTMFEncode, letter `F` stands for `#`, letter `E` stands for `*`; no such line: empty | sure | window | 3 | `single-dtmf-M14-a`, `single-dtmf-M14-b` |
| M15 | the text n36 of line 15 of list DTMFEncode, letter `F` stands for `#`, letter `E` stands for `*`; no such line: empty | sure | window | 3 | `single-dtmf-M15-a`, `single-dtmf-M15-b` |
| M16 | the text n36 of line 16 of list DTMFEncode, letter `F` stands for `#`, letter `E` stands for `*`; no such line: empty | sure | window | 3 | `single-dtmf-M16-a`, `single-dtmf-M16-b` |
| M2 | the text n36 of line 2 of list DTMFEncode, letter `F` stands for `#`, letter `E` stands for `*`; no such line: empty | sure | window | 3 | `single-dtmf-M2-a`, `single-dtmf-M2-b` |
| M3 | the text n36 of line 3 of list DTMFEncode, letter `F` stands for `#`, letter `E` stands for `*`; no such line: empty | sure | window | 3 | `single-dtmf-M3-a`, `single-dtmf-M3-b` |
| M4 | the text n36 of line 4 of list DTMFEncode, letter `F` stands for `#`, letter `E` stands for `*`; no such line: empty | sure | window | 3 | `single-dtmf-M4-a`, `single-dtmf-M4-b` |
| M5 | the text n36 of line 5 of list DTMFEncode, letter `F` stands for `#`, letter `E` stands for `*`; no such line: empty | sure | window | 3 | `single-dtmf-M5-a`, `single-dtmf-M5-b` |
| M6 | the text n36 of line 6 of list DTMFEncode, letter `F` stands for `#`, letter `E` stands for `*`; no such line: empty | sure | window | 3 | `single-dtmf-M6-a`, `single-dtmf-M6-b` |
| M7 | the text n36 of line 7 of list DTMFEncode, letter `F` stands for `#`, letter `E` stands for `*`; no such line: empty | sure | window | 3 | `single-dtmf-M7-a`, `single-dtmf-M7-b` |
| M8 | the text n36 of line 8 of list DTMFEncode, letter `F` stands for `#`, letter `E` stands for `*`; no such line: empty | sure | window | 3 | `single-dtmf-M8-a`, `single-dtmf-M8-b` |
| M9 | the text n36 of line 9 of list DTMFEncode, letter `F` stands for `#`, letter `E` stands for `*`; no such line: empty | sure | window | 3 | `single-dtmf-M9-a`, `single-dtmf-M9-b` |
| PTT ID | n46 + 13: 1 = ticked, 0 = not ticked; 10 = never touched, shown not ticked | sure | window | 1 | `single-dtmf-PTT_ID-a`, `single-dtmf-PTT_ID-b` |
| PTT ID Ending(EOT) | the text n41, letter `F` stands for `#`, letter `E` stands for `*` | sure | window | 3 | `single-dtmf-PTT_ID_Ending_EOT-a`, `single-dtmf-PTT_ID_Ending_EOT-b` |
| PTT ID Pause Time[s] | n46 + 11: 0 = `Off`, 5 ... 75 = `5`, `6` ... `75`; 76 and more = `Off` | likely | window | 72 | `sweep-pause-001`, `sweep-pause-002`, `sweep-pause-003`, ... 72 in all |
| PTT ID Starting(BOT) | the text n39, letter `F` stands for `#`, letter `E` stands for `*` | sure | window | 3 | `single-dtmf-PTT_ID_Starting_BOT-a`, `single-dtmf-PTT_ID_Starting_BOT-b` |
| Pretime[ms] | n46 + 3: 1 ... 250 = `10`, `20` ... `2500` | sure | window | 250 | `single-dtmf-Pretime_ms-a`, `single-dtmf-Pretime_ms-b`, ... 258 in all |
| Remotely Kill | the text n43, letter `F` stands for `#`, letter `E` stands for `*` | sure | window | 3 | `single-dtmf-Remotely_Kill-a`, `single-dtmf-Remotely_Kill-b` |
| Remotely Stun | the text n45, letter `F` stands for `#`, letter `E` stands for `*` | sure | window | 3 | `single-dtmf-Remotely_Stun-a`, `single-dtmf-Remotely_Stun-b` |
| Side Tone | n46 + 9: 1 = ticked, 0 = not ticked | sure | window | 1 | `single-dtmf-Side_Tone-a`, `single-dtmf-Side_Tone-b` |
| Time-Lapse After Encode[ms] | n46 + 10: 1 ... 250 = `10`, `20` ... `2500` | sure | window | 250 | `single-dtmf-Time_Lapse_After_Encode_ms-a`, `single-dtmf-Time_Lapse_After_Encode_ms-b`, ... 258 in all |

### Digital Func

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| Digital Monitor | n75 + 3: 0 = `Off`, 1 = `Single Slot`, 2 = `Double Slot` | sure | window | 3 | `single-Digital_Func-Digital_Monitor-a`, `single-Digital_Func-Digital_Monitor-b`, ... 66 in all |
| Digital Monitor CC | n75 + 28: 0 = `Any`, 1 = `Same` | sure | window | 2 | `single-Digital_Func-Digital_Monitor_CC-a`, `single-Digital_Func-Digital_Monitor_CC-b`, ... 66 in all |
| Digital Monitor ID | n75 + 29: 0 = `Any`, 1 = `Same` | sure | window | 2 | `single-Digital_Func-Digital_Monitor_ID-a`, `single-Digital_Func-Digital_Monitor_ID-b`, ... 62 in all |
| Digital Remote Stun&Kill | n73 + 6: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-Digital_Func-Digital_Remote_Stun_Kill-a`, `single-Digital_Func-Digital_Remote_Stun_Kill-b`, ... 62 in all |
| Filter Own ID In MissCall | n73 + 2: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-Digital_Func-Filter_Own_ID_In_MissCall-a`, `single-Digital_Func-Filter_Own_ID_In_MissCall-b`, ... 62 in all |
| Group Call Hold Time | n58 + 37: 1 ... 30 = `1s`, `2s` ... `30s`, 31 = `30min`, 32 = `Infinite` | sure | window | 32 | `single-Digital_Func-Group_Call_Hold_Time-a`, `single-Digital_Func-Group_Call_Hold_Time-b`, ... 62 in all |
| Manual Dial -Group TG Hold Time | n171 + 463: 1 ... 30 = `1s`, `2s` ... `30s`, 31 = `30min`, 32 = `Infinite`; 0 = never touched, shown as `1s` | sure | window | 32 | `single-Digital_Func-Manual_Dial_Group_TG_Hold_Time-a`, `single-Digital_Func-Manual_Dial_Group_TG_Hold_Time-b`, ... 62 in all |
| Manual Dial -Private TG Hold Time | n171 + 464: 1 ... 30 = `1s`, `2s` ... `30s`, 31 = `30min`, 32 = `Infinite`; 0 = never touched, shown as `1s` | sure | window | 32 | `single-Digital_Func-Manual_Dial_Private_TG_Hold_Time-a`, `single-Digital_Func-Manual_Dial_Private_TG_Hold_Time-b`, ... 62 in all |
| Monitor Slot Hold | n75 + 30: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-Digital_Func-Monitor_Slot_Hold-a`, `single-Digital_Func-Monitor_Slot_Hold-b`, ... 62 in all |
| Private Call Hold Time | n58 + 38: 1 ... 30 = `1s`, `2s` ... `30s`, 31 = `30min`, 32 = `Infinite` | sure | window | 32 | `single-Digital_Func-Private_Call_Hold_Time-a`, `single-Digital_Func-Private_Call_Hold_Time-b`, ... 62 in all |
| Remote Monitor | n73 + 7: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-Digital_Func-Remote_Monitor-a`, `single-Digital_Func-Remote_Monitor-b`, ... 62 in all |
| SMS Format | n171 + 479: 0 = `M-SMS`, 1 = `H-SMS`, 2 = `DMR Standard` | sure | window | 3 | `single-Digital_Func-SMS_Format-a`, `single-Digital_Func-SMS_Format-b`, ... 62 in all |
| TX preamble duration | n58 + 40: 0 ... 40 = `0ms`, `60ms` ... `2400ms` | sure | window | 41 | `single-Digital_Func-TX_preamble_duration-a`, `single-Digital_Func-TX_preamble_duration-b`, ... 62 in all |
| Voice header repetitions | n171 + 513: 0 ... 6 = `2`, `3` ... `8` | sure | window | 7 | `single-Digital_Func-Voice_header_repetitions-a`, `single-Digital_Func-Voice_header_repetitions-b`, ... 62 in all |

### Display

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| A Channel Name Color | n171 + 445: 0 = `ORANGE`, 1 = `Red`, 2 = `Yellow`, 3 = `Green`, 4 = `Turquoise`, 5 = `Blue`, 6 = `White` | sure | window | 7 | `single-Display-A_Channel_Name_Color-a`, `single-Display-A_Channel_Name_Color-b`, ... 62 in all |
| A Zone Name Colour | n171 + 476: 0 = `ORANGE`, 1 = `Red`, 2 = `Yellow`, 3 = `Green`, 4 = `Turquoise`, 5 = `Blue`, 6 = `White` | sure | window | 7 | `single-Display-A_Zone_Name_Colour-a`, `single-Display-A_Zone_Name_Colour-b`, ... 62 in all |
| B Channel Name Color | n171 + 467: 0 = `ORANGE`, 1 = `Red`, 2 = `Yellow`, 3 = `Green`, 4 = `Turquoise`, 5 = `Blue`, 6 = `White` | sure | window | 7 | `single-Display-B_Channel_Name_Color-a`, `single-Display-B_Channel_Name_Color-b`, ... 62 in all |
| B Zone Name Colour | n171 + 477: 0 = `ORANGE`, 1 = `Red`, 2 = `Yellow`, 3 = `Green`, 4 = `Turquoise`, 5 = `Blue`, 6 = `White` | sure | window | 7 | `single-Display-B_Zone_Name_Colour-a`, `single-Display-B_Zone_Name_Colour-b`, ... 62 in all |
| Backlight Delay of TX[s] | n171 + 447: 0 = `Off`, 1 ... 30 = `1`, `2` ... `30` | sure | window | 31 | `single-Display-Backlight_Delay_of_TX_s-a`, `single-Display-Backlight_Delay_of_TX_s-b`, ... 62 in all |
| Brightness | n58 + 48: 0 ... 4 = `1`, `2` ... `5` | sure | window | 5 | `single-Display-Brightness-a`, `single-Display-Brightness-b`, ... 62 in all |
| CH Switching Keeps Last Caller | n171 + 444: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-Display-CH_Switching_Keeps_Last_Caller-a`, `single-Display-CH_Switching_Keeps_Last_Caller-b`, ... 62 in all |
| Call Display Mode | n75 + 34: 0 = `Name Based`, 1 = `Call Sign Based` | sure | window | 2 | `single-Display-Call_Display_Mode-a`, `single-Display-Call_Display_Mode-b`, ... 62 in all |
| Call End Prompt Box | n73 + 4: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-Display-Call_End_Prompt_Box-a`, `single-Display-Call_End_Prompt_Box-b`, ... 62 in all |
| Call Sign Display Color | n171 + 456: 0 = `ORANGE`, 1 = `Red`, 2 = `Yellow`, 3 = `Green`, 4 = `Turquoise`, 5 = `Blue`, 6 = `White` | sure | window | 7 | `single-Display-Call_Sign_Display_Color-a`, `single-Display-Call_Sign_Display_Color-b`, ... 62 in all |
| Date Display Format | n171 + 486: 0 = `yyyy/m/d`, 1 = `d/m/yyyy` | sure | window | 2 | `single-Display-Date_Display_Format-a`, `single-Display-Date_Display_Format-b`, ... 62 in all |
| Display Channel Number | n75 + 42: 0 = `Actual Channel Number`, 1 = `Sequence Number In Zone` | sure | window | 2 | `single-Display-Display_Channel_Number-a`, `single-Display-Display_Channel_Number-b`, ... 62 in all |
| Display Current Contact | n75 + 43: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-Display-Display_Current_Contact-a`, `single-Display-Display_Current_Contact-b`, ... 62 in all |
| Display channel type | n171 + 484, bits 01: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-Display-Display_channel_type-a`, `single-Display-Display_channel_type-b`, ... 62 in all |
| Display color code | n171 + 484, bits 04: 0 = `Off`, 4 = `On` | sure | window | 2 | `single-Display-Display_color_code-a`, `single-Display-Display_color_code-b`, ... 62 in all |
| Display time slot | n171 + 484, bits 02: 0 = `Off`, 2 = `On` | sure | window | 2 | `single-Display-Display_time_slot-a`, `single-Display-Display_time_slot-b`, ... 62 in all |
| Last Caller | n75 + 31: 0 = `Off`, 1 = `Display ID`, 2 = `Display Callsign`, 3 = `Show Both` | sure | window | 4 | `single-Display-Last_Caller-a`, `single-Display-Last_Caller-b`, ... 62 in all |
| Menu Exit Time[s] | n73 + 1: 0 ... 11 = `5`, `10` ... `60` | sure | window | 12 | `single-Display-Menu_Exit_Time_s-a`, `single-Display-Menu_Exit_Time_s-b`, ... 62 in all |
| Separate display | n171 + 443: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-Display-Separate_display-a`, `single-Display-Separate_display-b`, ... 62 in all |
| Show Last Call On Launch | n75 + 47: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-Display-Show_Last_Call_On_Launch-a`, `single-Display-Show_Last_Call_On_Launch-b`, ... 62 in all |
| Standby BK Picture | n171 + 471: 0 = `Default`, 1 = `Custom1`, 2 = `Custom2` | sure | window | 3 | `single-Display-Standby_BK_Picture-a`, `single-Display-Standby_BK_Picture-b`, ... 62 in all |
| Standby Char Color | n171 + 468: 0 = `White`, 1 = `Black`, 2 = `Orange`, 3 = `Red`, 4 = `Yellow`, 5 = `Green`, 6 = `Turquoise`, 7 = `Blue` | sure | window | 8 | `single-Display-Standby_Char_Color-a`, `single-Display-Standby_Char_Color-b`, ... 62 in all |
| Time Display | n75 + 5: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-Display-Time_Display-a`, `single-Display-Time_Display-b`, ... 62 in all |
| Volume Bar | n75 + 1: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-Display-Volume_Bar-a`, `single-Display-Volume_Bar-b`, ... 62 in all |

### GPS/Ranging

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| Distance Unit | n171 + 457: 0 = `Metric`, 1 = `Inch System` | sure | window | 2 | `single-GPS_Ranging-Distance_Unit-a`, `single-GPS_Ranging-Distance_Unit-b`, ... 62 in all |
| GPS | n58 + 50: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-GPS_Ranging-GPS-a`, `single-GPS_Ranging-GPS-b`, `single-GPS_Ranging-GPS_Roaming-a`, ... 77 in all |
| GPS Mode | n171 + 462: 0 = `GPS`, 1 = `BDS`, 2 = `GPS+BDS` | sure | window | 3 | `single-GPS_Ranging-GPS_Mode-a`, `single-GPS_Ranging-GPS_Mode-b`, ... 66 in all |
| GPS Roaming | n171 + 498: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-GPS_Ranging-GPS_Roaming-a`, `single-GPS_Ranging-GPS_Roaming-b`, ... 10 in all |
| GPS Template Information | n75 + 32: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-GPS_Ranging-GPS_Template_Information-a`, `single-GPS_Ranging-GPS_Template_Information-b`, ... 66 in all |
| GPS Template Text | the text n154 | sure | window | 12 | `single-GPS_Ranging-GPS_Template_Text-a`, `single-GPS_Ranging-GPS_Template_Text-b`, ... 15 in all |
| Get GPS Positioning | n73 + 8: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-GPS_Ranging-Get_GPS_Positioning-a`, `single-GPS_Ranging-Get_GPS_Positioning-b`, ... 62 in all |
| Ranging Interval[s] | n75 + 39: 5 ... 255 = `5`, `6` ... `255` | sure | window | 251 | `single-GPS_Ranging-Ranging_Interval_s-a`, `single-GPS_Ranging-Ranging_Interval_s-b`, ... 258 in all |
| Time Zone | n58 + 58: see row of choices 5 | sure | window | 32 | `single-GPS_Ranging-Time_Zone-a`, `single-GPS_Ranging-Time_Zone-b`, ... 62 in all |

### Key Function

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| Forced Lock Key | n75 + 45, bits 01: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-Key_Function-Forced_Lock_Key-a`, `single-Key_Function-Forced_Lock_Key-b`, ... 66 in all |
| Key Lock | n58 + 2: 0 = `Manual`, 1 = `Auto` | sure | window | 2 | `single-Key_Function-Key_Lock-a`, `single-Key_Function-Key_Lock-b`, ... 62 in all |
| Keyboard Lock | n75 + 45, bits 10: 0 = `Off`, 16 = `On` | sure | window | 2 | `single-Key_Function-Keyboard_Lock-a`, `single-Key_Function-Keyboard_Lock-b`, ... 62 in all |
| Knob Lock | n75 + 45, bits 08: 0 = `Off`, 8 = `On` | sure | window | 2 | `single-Key_Function-Knob_Lock-a`, `single-Key_Function-Knob_Lock-b`, ... 66 in all |
| Long Key P1 | n58 + 23: see row of choices 6 | sure | window | 55 | `single-Key_Function-Long_Key_P1-a`, `single-Key_Function-Long_Key_P1-b`, ... 62 in all |
| Long Key P2 | n58 + 24: see row of choices 7 | sure | window | 55 | `single-Key_Function-Long_Key_P2-a`, `single-Key_Function-Long_Key_P2-b`, ... 62 in all |
| Long Key P3 | n58 + 25: see row of choices 7 | sure | window | 55 | `single-Key_Function-Long_Key_P3-a`, `single-Key_Function-Long_Key_P3-b`, ... 62 in all |
| Long Key P4 | n58 + 26: see row of choices 7 | sure | window | 55 | `single-Key_Function-Long_Key_P4-a`, `single-Key_Function-Long_Key_P4-b`, ... 62 in all |
| Long Key P5 | n58 + 27: see row of choices 7 | sure | window | 55 | `single-Key_Function-Long_Key_P5-a`, `single-Key_Function-Long_Key_P5-b`, ... 62 in all |
| Long Key P6 | n58 + 28: see row of choices 7 | sure | window | 55 | `single-Key_Function-Long_Key_P6-a`, `single-Key_Function-Long_Key_P6-b`, ... 62 in all |
| Long Key PA | n58 + 29: see row of choices 8 | sure | window | 55 | `single-Key_Function-Long_Key_PA-a`, `single-Key_Function-Long_Key_PA-b`, ... 63 in all |
| Long Key PB | n58 + 30: see row of choices 7 | sure | window | 55 | `single-Key_Function-Long_Key_PB-a`, `single-Key_Function-Long_Key_PB-b`, ... 63 in all |
| Long Key PC | n58 + 31: see row of choices 7 | sure | window | 55 | `single-Key_Function-Long_Key_PC-a`, `single-Key_Function-Long_Key_PC-b`, ... 63 in all |
| Long Key PD | n58 + 32: see row of choices 7 | sure | window | 55 | `single-Key_Function-Long_Key_PD-a`, `single-Key_Function-Long_Key_PD-b`, ... 63 in all |
| Long Key Push(CH selector) | n171 + 466: see row of choices 7 | sure | window | 55 | `single-Key_Function-Long_Key_Push_CH_selector-a`, `single-Key_Function-Long_Key_Push_CH_selector-b`, ... 62 in all |
| Long Key Time[s] | n75 + 0: 0 ... 4 = `1`, `2` ... `5` | sure | window | 5 | `single-Key_Function-Long_Key_Time_s-a`, `single-Key_Function-Long_Key_Time_s-b`, ... 62 in all |
| Short Key P1 | n58 + 13: see row of choices 9 | sure | window | 58 | `single-Key_Function-Short_Key_P1-a`, `single-Key_Function-Short_Key_P1-b`, ... 67 in all |
| Short Key P2 | n58 + 14: see row of choices 9 | sure | window | 58 | `single-Key_Function-Short_Key_P2-a`, `single-Key_Function-Short_Key_P2-b`, ... 67 in all |
| Short Key P3 | n58 + 15: see row of choices 9 | sure | window | 58 | `single-Key_Function-Short_Key_P3-a`, `single-Key_Function-Short_Key_P3-b`, ... 67 in all |
| Short Key P4 | n58 + 16: see row of choices 9 | sure | window | 58 | `single-Key_Function-Short_Key_P4-a`, `single-Key_Function-Short_Key_P4-b`, ... 67 in all |
| Short Key P5 | n58 + 17: see row of choices 9 | sure | window | 58 | `single-Key_Function-Short_Key_P5-a`, `single-Key_Function-Short_Key_P5-b`, ... 67 in all |
| Short Key P6 | n58 + 18: see row of choices 9 | sure | window | 58 | `single-Key_Function-Short_Key_P6-a`, `single-Key_Function-Short_Key_P6-b`, ... 67 in all |
| Short Key PA | n58 + 19: see row of choices 10 | sure | window | 60 | `single-Key_Function-Short_Key_PA-a`, `single-Key_Function-Short_Key_PA-b`, ... 67 in all |
| Short Key PB | n58 + 20: see row of choices 10 | sure | window | 60 | `single-Key_Function-Short_Key_PB-a`, `single-Key_Function-Short_Key_PB-b`, ... 67 in all |
| Short Key PC | n58 + 21: see row of choices 10 | sure | window | 60 | `single-Key_Function-Short_Key_PC-a`, `single-Key_Function-Short_Key_PC-b`, ... 67 in all |
| Short Key PD | n58 + 22: see row of choices 10 | sure | window | 60 | `single-Key_Function-Short_Key_PD-a`, `single-Key_Function-Short_Key_PD-b`, ... 67 in all |
| Short Key Push(CH selector) | n171 + 465: see row of choices 11 | sure | window | 57 | `single-Key_Function-Short_Key_Push_CH_selector-a`, `single-Key_Function-Short_Key_Push_CH_selector-b`, ... 67 in all |
| Side Key Lock | n75 + 45, bits 20: 0 = `Off`, 32 = `On` | sure | window | 2 | `single-Key_Function-Side_Key_Lock-a`, `single-Key_Function-Side_Key_Lock-b`, ... 62 in all |

### Other

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| Address Book Is Sent With Its Own Code | n171 + 432: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-Other-Address_Book_Is_Sent_With_Its_Own_Code-a`, `single-Other-Address_Book_Is_Sent_With_Its_Own_Code-b`, ... 62 in all |
| Analog Call Hold Time[s] | n75 + 4: 0 ... 30 = `0`, `1` ... `30` | sure | window | 31 | `single-Other-Analog_Call_Hold_Time_s-a`, `single-Other-Analog_Call_Hold_Time_s-b`, ... 62 in all |
| Encryption Type | n171 + 469: 0 = `Common`, 1 = `Extend Encryption` | sure | window | 2 | `single-Other-Encryption_Type-a`, `single-Other-Encryption_Type-b`, `single-channel-Digital_Encryption-a`, ... 97 in all |
| Fan Open | n171 + 460: 0 = `Ptt`, 1 = `temperature`, 2 = `BOTH` | sure | window | 3 | `single-Other-Fan_Open-a`, `single-Other-Fan_Open-b`, ... 62 in all |
| Frequency Step | n58 + 8: 0 = `2.5K`, 1 = `5K`, 2 = `6.25K`, 3 = `8.33K`, 4 = `10K`, 5 = `12.5K`, 6 = `20K`, 7 = `25K`, 8 = `30K`, 9 = `50K` | sure | window | 10 | `single-Other-Frequency_Step-a`, `single-Other-Frequency_Step-b`, ... 62 in all |
| HandOpMode | n171 + 475: 0 = `Serial port detection`, 1 = `Level detection` | sure | window | 2 | `single-Other-HandOpMode-a`, `single-Other-HandOpMode-b`, ... 62 in all |
| Language | not found in the samples | unknown | window | 1 | `single-Other-Language-a`, `single-Other-Language-b` |
| Microphone Speaker Path | n171 + 455: 0 = `Master`, 1 = `Slave` | sure | window | 2 | `single-Other-Microphone_Speaker_Path-a`, `single-Other-Microphone_Speaker_Path-b`, ... 62 in all |
| Priority Zone A | n75 + 25: a line number of list Zone, less 1; an empty list: an empty box | likely | window | 3 | `single-Other-Priority_Zone_A-a`, `single-Other-Priority_Zone_A-b`, ... 62 in all |
| Priority Zone B | n75 + 26: a line number of list Zone, less 1; an empty list: an empty box | likely | window | 3 | `single-Other-Priority_Zone_B-a`, `single-Other-Priority_Zone_B-b`, ... 62 in all |
| SQL Level(A) | n58 + 9: 0 = `Off`, 1 ... 5 = `1`, `2` ... `5` | sure | window | 6 | `single-Other-SQL_Level_A-a`, `single-Other-SQL_Level_A-b`, ... 62 in all |
| SQL Level(B) | n58 + 10: 0 = `Off`, 1 ... 5 = `1`, `2` ... `5` | sure | window | 6 | `single-Other-SQL_Level_B-a`, `single-Other-SQL_Level_B-b`, ... 62 in all |
| Speaker Mode | n171 + 522: 0 = `Microphone`, 1 = `Radio`, 2 = `Both` | sure | window | 3 | `single-Other-Speaker_Mode-a`, `single-Other-Speaker_Mode-b`, ... 62 in all |
| TBST | n58 + 56: 0 = `1000Hz`, 1 = `1450Hz`, 2 = `1750Hz`, 3 = `2100Hz` | sure | window | 4 | `single-Other-TBST-a`, `single-Other-TBST-b`, ... 62 in all |
| TOT | n58 + 4: 0 = `Off`, 1 ... 8 = `30s`, `60s` ... `240s` | sure | window | 9 | `single-Other-TOT-a`, `single-Other-TOT-b`, ... 62 in all |
| TOT Predict | n171 + 472: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-Other-TOT_Predict-a`, `single-Other-TOT_Predict-b`, ... 62 in all |
| TOT rekey time[s] | n171 + 451: 0 = `Off`, 1 ... 255 = `1`, `2` ... `255` | sure | window | 256 | `single-Other-TOT_rekey_time_s-a`, `single-Other-TOT_rekey_time_s-b`, ... 258 in all |
| Weather Alarm | n171 + 519: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-Other-Weather_Alarm-a`, `single-Other-Weather_Alarm-b`, ... 62 in all |
| Weather Channel | n171 + 461: 0 ... 9 = `1`, `2` ... `10` | sure | window | 10 | `single-Other-Weather_Channel-a`, `single-Other-Weather_Channel-b`, ... 62 in all |

### Power Save

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| Auto Shutdown | n58 + 3: 0 = `Off`, 1 = `10m`, 2 = `30m`, 3 = `60m`, 4 = `120m` | sure | window | 5 | `single-Power_Save-Auto_Shutdown-a`, `single-Power_Save-Auto_Shutdown-b`, `single-Power_Save-Auto_Shutdown_Type-a`, ... 74 in all |
| Auto Shutdown Type | n171 + 478: 0 = `is affected by call`, 1 = `is not affected by call` | sure | window | 2 | `single-Power_Save-Auto_Shutdown_Type-a`, `single-Power_Save-Auto_Shutdown_Type-b`, ... 10 in all |

### Power-on

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| Default Startup Channel | n171 + 433: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-Power_on-Default_Startup_Channel-a`, `single-Power_on-Default_Startup_Channel-b`, `single-Power_on-Startup_Channel_A-a`, ... 79 in all |
| Power-on Display, line 1 | the text n71 | sure | window | 4 | `single-Power_on-Startup_Channel_A-a`, ... 5 in all |
| Power-on Display, line 2 | the text n74 | sure | window | 4 | `single-Power_on-Startup_Channel_A-a`, ... 5 in all |
| Power-on Interface | n58 + 6: 0 = `Default Interface`, 1 = `Custom Char`, 2 = `Custom Picture` | sure | window | 3 | `single-Power_on-Power_on_Interface-a`, `single-Power_on-Power_on_Interface-b`, ... 67 in all |
| Power-on Password | n58 + 7: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-Power_on-Power_on_Password-a`, `single-Power_on-Power_on_Password-b`, ... 66 in all |
| Power-on Password Char | the text n72 | sure | window | 3 | `single-Power_on-Power_on_Password_Char-a`, `single-Power_on-Power_on_Password_Char-b`, ... 7 in all |
| Startup Channel A | n171 + 436: 0 = `VFO`, else the n-th member of the zone in n171 + 434 | likely | window | 7 | `single-Power_on-Startup_Channel_A-a`, `single-Power_on-Startup_Channel_A-b`, ... 10 in all |
| Startup Channel B | n171 + 437: 0 = `VFO`, else the n-th member of the zone in n171 + 435 | likely | window | 7 | `single-Power_on-Startup_Channel_B-a`, `single-Power_on-Startup_Channel_B-b`, ... 10 in all |
| Startup Zone A | n171 + 434: a line number of list Zone, less 1; an empty list: an empty box | likely | window | 3 | `single-Power_on-Startup_Zone_A-a`, `single-Power_on-Startup_Zone_A-b`, ... 10 in all |
| Startup Zone B | n171 + 435: a line number of list Zone, less 1; an empty list: an empty box | likely | window | 3 | `single-Power_on-Startup_Zone_B-a`, `single-Power_on-Startup_Zone_B-b`, ... 10 in all |

### Record

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| Record Function | n58 + 46: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-Record-Record_Function-a`, `single-Record-Record_Function-b`, ... 62 in all |

### STE

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| STE Type Of CTCSS | n58 + 35: 0 = `Off`, 1 = `Silent`, 2 = `120 Degree`, 3 = `180 Degree`, 4 = `240 Degree`, 5 = `55HZ` | sure | window | 6 | `single-STE-STE_Type_Of_CTCSS-a`, `single-STE-STE_Type_Of_CTCSS-b`, ... 62 in all |
| STE When No Signal | n58 + 36: 0 = `Off`, 1 = `55.2Hz`, 2 = `259.2Hz` | sure | window | 3 | `single-STE-STE_When_No_Signal-a`, `single-STE-STE_When_No_Signal-b`, ... 62 in all |
| Ste Time | n171 + 474: 0 ... 99 = `10MS`, `20MS` ... `1000MS` | sure | window | 100 | `single-STE-Ste_Time-a`, `single-STE-Ste_Time-b`, ... 258 in all |

### Talk Alias Settings

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| Alias Data Format | n171 + 517: 0 = `ISO 8`, 1 = `ISO 7`, 2 = `Unicode` | sure | window | 3 | `single-alias-Alias_Data_Format-a`, `single-alias-Alias_Data_Format-b`, ... 53 in all |
| Alias Display Priority | n171 + 516: 0 = `Off`, 1 = `Contact Alias`, 2 = `Air Alias` | sure | window | 3 | `single-alias-Alias_Display_Priority-a`, `single-alias-Alias_Display_Priority-b`, ... 53 in all |

### VFO Scan

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| VFO Scan End Freq(UHF) | n75 + 10, 4 bytes: number x 1/100000, written with 5 decimals, rounded to 7 figures, then filled with zeros (all codes in the samples are within 1 of such a number; what is shown for others is unknown) | sure | window | 4 | `single-VFO_Scan-VFO_Scan_End_Freq_UHF-a`, `single-VFO_Scan-VFO_Scan_End_Freq_UHF-b`, ... 4 in all |
| VFO Scan End Freq(VHF) | n75 + 18, 4 bytes: number x 1/100000, written with 5 decimals, rounded to 7 figures, then filled with zeros (all codes in the samples are within 1 of such a number; what is shown for others is unknown) | sure | window | 4 | `single-VFO_Scan-VFO_Scan_End_Freq_VHF-a`, `single-VFO_Scan-VFO_Scan_End_Freq_VHF-b`, ... 4 in all |
| VFO Scan Start Freq(UHF) | n75 + 6, 4 bytes: number x 1/100000, written with 5 decimals, rounded to 7 figures, then filled with zeros (all codes in the samples are within 1 of such a number; what is shown for others is unknown) | sure | window | 4 | `single-VFO_Scan-VFO_Scan_Start_Freq_UHF-a`, `single-VFO_Scan-VFO_Scan_Start_Freq_UHF-b`, ... 4 in all |
| VFO Scan Start Freq(VHF) | n75 + 14, 4 bytes: number x 1/100000, written with 5 decimals, rounded to 7 figures, then filled with zeros (all codes in the samples are within 1 of such a number; what is shown for others is unknown) | sure | window | 4 | `single-VFO_Scan-VFO_Scan_Start_Freq_VHF-a`, `single-VFO_Scan-VFO_Scan_Start_Freq_VHF-b`, ... 4 in all |
| VFO Scan Type | n58 + 11: 0 = `TO`, 1 = `CO`, 2 = `SE` | sure | window | 3 | `single-VFO_Scan-VFO_Scan_Type-a`, `single-VFO_Scan-VFO_Scan_Type-b`, ... 62 in all |

### Volume/Audio

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| Ana Mic Gain | n171 + 487: 0 ... 4 = `1`, `2` ... `5` | sure | window | 5 | `single-Volume_Audio-Ana_Mic_Gain-a`, `single-Volume_Audio-Ana_Mic_Gain-b`, ... 62 in all |
| Digi Mic Gain | n58 + 12: 0 ... 4 = `1`, `2` ... `5` | sure | window | 5 | `single-Volume_Audio-Digi_Mic_Gain-a`, `single-Volume_Audio-Digi_Mic_Gain-b`, ... 62 in all |
| Enhanced Sound Quality | n75 + 27: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-Volume_Audio-Enhanced_Sound_Quality-a`, `single-Volume_Audio-Enhanced_Sound_Quality-b`, ... 62 in all |
| Maximum Volume | n73 + 5: 0 = `Indoors`, 1 ... 8 = `1`, `2` ... `8` | sure | window | 9 | `single-Volume_Audio-Maximum_Volume-a`, `single-Volume_Audio-Maximum_Volume-b`, ... 62 in all |

### Work Mode

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| Choose Working Mode | n171 + 470: 0 = `Amateur mode`, 1 = `Professional mode` | sure | window | 2 | `single-Work_Mode-Choose_Working_Mode-a`, `single-Work_Mode-Choose_Working_Mode-b`, ... 66 in all |
| Display mode | n58 + 1: 0 = `Channel`, 1 = `Frequency` | sure | window | 2 | `single-Work_Mode-Display_mode-a`, `single-Work_Mode-Display_mode-b`, `single-Work_Mode-MEM_Zone_A-a`, ... 83 in all |
| MEM Zone(A) | n58 + 43: a line number of list Zone, less 1; an empty list: an empty box | sure | window | 3 | `single-Work_Mode-MEM_Zone_A-a`, `single-Work_Mode-MEM_Zone_A-b`, ... 10 in all |
| MEM Zone(B) | n58 + 44: a line number of list Zone, less 1; an empty list: an empty box | sure | window | 3 | `single-Work_Mode-MEM_Zone_B-a`, `single-Work_Mode-MEM_Zone_B-b`, ... 10 in all |
| Main Channel Set | n58 + 54: 0 = `A`, 1 = `B` | sure | window | 2 | `single-Work_Mode-Main_Channel_Set-a`, `single-Work_Mode-Main_Channel_Set-b`, ... 66 in all |
| Sub-Channel Mode | n58 + 55: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-Work_Mode-Sub_Channel_Mode-a`, `single-Work_Mode-Sub_Channel_Mode-b`, ... 66 in all |
| VF/MR(A) | n58 + 33: 0 = `MEM`, 1 = `VFO` | sure | window | 2 | `single-Work_Mode-VF_MR_A-a`, `single-Work_Mode-VF_MR_A-b`, ... 10 in all |
| VF/MR(B) | n58 + 34: 0 = `MEM`, 1 = `VFO` | sure | window | 2 | `single-Work_Mode-VF_MR_B-a`, `single-Work_Mode-VF_MR_B-b`, ... 10 in all |

"5Tone Setting: Information ID NO." isn't in the file: it only chooses which line of the list 5Tone information the window shows (source: notes of the bundle).

## Lists

The number of records stands in front of the records (one byte or two, or the size in bytes; see the parts). Only lines that exist are in the file. Each record begins with the number of its line, so lines may have gaps; the records are in ascending order of that number in all samples of all lists that have one. No number is there twice. A line that was deleted or emptied is simply not there: no mark of it is left. In an empty list only the number 0 is there.

### 5Tone information

Part n20, records of n21 + n22 + n23. At most 2 records in a sample; highest line in a sample: 16. Number of the line: n21 + 0.

Fields of the window:

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| Information Decoding Response | n21 + 2: 0 = `None`, 1 = `Beep Tone`, 2 = `Beep Tone & Respond` | sure | window | 4 | `single-5tone-Information_Decoding_Response-a`, `single-5tone-Information_Decoding_Response-b`, ... 5 in all |
| Information Function Name | the text n23 | sure | window | 16 | `single-5tone-Information_Function_Name-a`, `single-5tone-Information_Function_Name-b`, ... 17 in all |
| Information Function Option | n21 + 1: 0 = `Squelch Off`, 1 = `Call All`, 2 = `Emergency Alarm`, 3 = `Remotely Kill`, 4 = `Remotely Stun`, 5 = `Remotely Wake Up`, 6 = `Msg Group` | sure | window | 7 | `single-5tone-Information_Function_Name-a`, `single-5tone-Information_Function_Name-b`, `single-5tone-Information_Function_Option-a`, ... 30 in all |
| Information ID | the text n22 | sure | window | 9 | `single-5tone-Information_Decoding_Response-a`, `single-5tone-Information_Decoding_Response-b`, `single-5tone-Information_Function_Name-a`, ... 37 in all |

### 5ToneEncode

Part n33, records of n30 + n31 + n32. At most 100 records in a sample; highest line in a sample: 100. Number of the line: n30 + 0, 2 bytes.

Export:

| column | name | where and how | how sure | values seen |
|---|---|---|---|---|
| 1 | NO. | the line number of the record | sure | 100 |
| 2 | Encode ID | the text n31 | sure | 103 |
| 3 | Encode Standard | n30 + 2: 0 = `ZVEI1`, 1 = `ZVEI2`, 2 = `ZVEI3`, 3 = `PZVEI`, 4 = `DZVEI`, 5 = `PDZVEI`, 6 = `CCIR1`, 7 = `CCIR2`, 8 = `PCCIR`, 9 = `EEA`, 10 = `EURO SIGNAL`, 11 = `NATEL`, 12 = `MODAT`, 13 = `CCITT`, 14 = `EIA` (codes 1, 2, 3, 4, 5, 7, 8, 10, 11, 12, 13, 14: no sample; taken over from the codes of 5Tone Setting: BOT Standard, 5Tone Setting: Decode Standard, 5Tone Setting: EOT Standard) | sure | 3 |
| 4 | Time Of Encode Tone[ms] | n30 + 4: number | sure | 3 |
| 5 | Name | the text n32 | sure | 103 |

### DTMFEncode

Part n37, records of n35 + n36. At most 4 records in a sample; highest line in a sample: 16. Number of the line: n35 + 0, less 1.

Export:

| column | name | where and how | how sure | values seen |
|---|---|---|---|---|
| 1 | DTMF ID | the line number of the record | sure | 16 |
| 2 | DTMF Encode | the same for all lines: from line 1, the text n36, cut to the number of letters in n35 + 1 of the line's own record | sure | 6 |

### 2ToneEncode

Part n57, records of n55 + n56. At most 24 records in a sample; highest line in a sample: 24. Number of the line: n55 + 0.

Export:

| column | name | where and how | how sure | values seen |
|---|---|---|---|---|
| 1 | NO. | the line number of the record | sure | 24 |
| 2 | 1st Tone Frequency[Hz] | n55 + 1, 2 bytes: number x 1/10, written with 1 decimals | sure | 27 |
| 3 | 2nd Tone Frequency[Hz] | n55 + 3, 2 bytes: number x 1/10, written with 1 decimals | sure | 3 |
| 4 | Name | the text n56 | sure | 27 |

### HotKey_State

Part n103, records of n101 + n102. At most 32 records in a sample; highest line in a sample: 32. Number of the line: n101 + 0, less 1.

Export:

| column | name | where and how | how sure | values seen |
|---|---|---|---|---|
| 1 | No. | the line number of the record | sure | 32 |
| 2 | State Content | the text n102 | sure | 37 |

Fields of the window:

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| State Information | the text n102 | sure | export, column "State Content" | 37 | all exports of the list |

### HotKey_HotKey

Part n104, records of n105. At most 1 record in a sample; highest line in a sample: 24. Number of the line: n105 + 0, less 1. The CPS exports these lines even if they aren't in the file, with texts of its own: line 1: `1`, `Menu`, `SMS`, `Analog`, `Off`, (empty), (as for a line that is there, see below), (empty), `Off`, `0`; line 2: `2`, `Menu`, `New SMS`, `Analog`, `Off`, (empty), (as for a line that is there, see below), (empty), `Off`, `0`; line 3: `3`, `Menu`, `Hot Text`, `Analog`, `Off`, (empty), (as for a line that is there, see below), (empty), `Off`, `0`; line 4: `4`, `Menu`, `Received SMS`, `Analog`, `Off`, (empty), (as for a line that is there, see below), (empty), `Off`, `0`; line 5: `5`, `Menu`, `Send SMS`, `Analog`, `Off`, (empty), (as for a line that is there, see below), (empty), `Off`, `0`; line 6: `6`, `Menu`, `Contact List`, `Analog`, `Off`, (empty), (as for a line that is there, see below), (empty), `Off`, `0`; line 7: `7`, `Menu`, `Manual Dial`, `Analog`, `Off`, (empty), (as for a line that is there, see below), (empty), `Off`, `0`; line 8: `8`, `Menu`, `Call Log`, `Analog`, `Off`, (empty), (as for a line that is there, see below), (empty), `Off`, `0`; line 9: `9`, `Menu`, `Dialed Call`, `Analog`, `Off`, (empty), (as for a line that is there, see below), (empty), `Off`, `0`; line 10: `10`, `Menu`, `Received Call`, `Analog`, `Off`, (empty), (as for a line that is there, see below), (empty), `Off`, `0`; line 11: `11`, `Menu`, `Missed Call`, `Analog`, `Off`, (empty), (as for a line that is there, see below), (empty), `Off`, `0`; line 12: `12`, `Menu`, `Zone`, `Analog`, `Off`, (empty), (as for a line that is there, see below), (empty), `Off`, `0`; line 13: `13`, `Menu`, `Radio Set`, `Analog`, `Off`, (empty), (as for a line that is there, see below), (empty), `Off`, `0`; line 14: `14`, `Menu`, `SMS`, `Analog`, `Off`, (empty), (as for a line that is there, see below), (empty), `Off`, `0`; line 15: `15`, `Menu`, `New SMS`, `Analog`, `Off`, (empty), (as for a line that is there, see below), (empty), `Off`, `0`; line 16: `16`, `Menu`, `Hot Text`, `Analog`, `Off`, (empty), (as for a line that is there, see below), (empty), `Off`, `0`; line 17: `17`, `Menu`, `Received SMS`, `Analog`, `Off`, (empty), (as for a line that is there, see below), (empty), `Off`, `0`; line 18: `18`, `Menu`, `Send SMS`, `Analog`, `Off`, (empty), (as for a line that is there, see below), (empty), `Off`, `0`; line 19: `19`, `Menu`, `Contact List`, `Analog`, `Off`, (empty), (as for a line that is there, see below), (empty), `Off`, `0`; line 20: `20`, `Menu`, `Manual Dial`, `Analog`, `Off`, (empty), (as for a line that is there, see below), (empty), `Off`, `0`; line 21: `21`, `Menu`, `Call Log`, `Analog`, `Off`, (empty), (as for a line that is there, see below), (empty), `Off`, `0`; line 22: `22`, `Menu`, `Dialed Call`, `Analog`, `Off`, (empty), (as for a line that is there, see below), (empty), `Off`, `0`; line 23: `23`, `Menu`, `Received Call`, `Analog`, `Off`, (empty), (as for a line that is there, see below), (empty), `Off`, `0`; line 24: `24`, `Menu`, `Missed Call`, `Analog`, `Off`, (empty), (as for a line that is there, see below), (empty), `Off`, `0`.

Export:

| column | name | where and how | how sure | values seen |
|---|---|---|---|---|
| 1 | Key | the line number of the record | sure | 4 |
| 2 | Mode | n105 + 1: 0 = `Call`, 1 = `Menu` | sure | 2 |
| 3 | Menu | n105 + 2: 0 = `Off`, 1 = `SMS`, 2 = `New SMS`, 3 = `Hot Text`, 4 = `Received SMS`, 5 = `Send SMS`, 6 = `Contact List`, 7 = `Manual Dial`, 8 = `Call Log`, 9 = `Dialed Call`, 10 = `Received Call`, 11 = `Missed Call`, 12 = `Zone`, 13 = `Radio Set` (codes 13: no sample; taken over from the usual text of line 13, since the codes of the lines before it count the lines) | sure | 13 |
| 4 | Call Type | n105 + 3: 0 = `Off`, 1 = `Analog`, 2 = `Digital` | sure | 3 |
| 5 | Call Object | depends on n105 + 3: 0: always `Off`; 1: n105 + 4: number, written `QuickCall N`; 0 = `Off`; 2: n105 + 4, 2 bytes: a line number of list ContactTalkGroups; shown is column "Name"; 0 = `Off` | likely | 8 |
| 6 | Call Object Call Type | line 1: depends on n105 + 3: 0: always an empty text; 1: always an empty text; 2: n105 + 4, 2 bytes: a line number of list ContactTalkGroups; shown is column "Call Type"; 0 = an empty text. Other lines: always an empty text, but only sure if line 1 has nothing in this column | likely | 4 |
| 7 | Call Object TG/DMR ID | not in the record: line k shows column "Contact Call Type" of line k of list Channel; if there is no such line it isn't in the file and is unknown | sure | 1 |
| 8 | Digi Call Type | line 1: depends on n105 + 3: 0: always an empty text; 1: always an empty text; 2: n105 + 4, 2 bytes: a line number of list ContactTalkGroups; shown is column "Radio ID"; 0 = `-1`. Other lines: n105 + 3, bits 02: 0 = (empty), 2 = `-1`, but only sure if line 1 has nothing in this column | likely | 8 |
| 9 | Content | n105 + 6: 0 = `Off`, 1 = `Group Call`, 4 = `Hot Text`, 5 = `Call Tip`, 6 = `State Information` | sure | 5 |
| 10 | (no name) | n105 + 7: number | sure | 3 |

Fields of the window:

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| Mode | n105 + 1: 0 = `Call`, 1 = `Menu` | sure | export, column "Mode" | 2 | all exports of the list |
| Menu | n105 + 2: 0 = `Off`, 1 = `SMS`, 2 = `New SMS`, 3 = `Hot Text`, 4 = `Received SMS`, 5 = `Send SMS`, 6 = `Contact List`, 7 = `Manual Dial`, 8 = `Call Log`, 9 = `Dialed Call`, 10 = `Received Call`, 11 = `Missed Call`, 12 = `Zone`, 13 = `Radio Set` (codes 13: no sample; taken over from the usual text of line 13, since the codes of the lines before it count the lines) | sure | export, column "Menu" | 13 | all exports of the list |
| Call Type | n105 + 3: 0 = `Off`, 1 = `Analog`, 2 = `Digital` | sure | export, column "Call Type" | 3 | all exports of the list |
| Call Object | depends on n105 + 3: 0: always `Off`; 1: n105 + 4: number, written `QuickCall N`; 0 = `Off`; 2: n105 + 4, 2 bytes: a line number of list ContactTalkGroups; shown is column "Name"; 0 = `Off` | likely | export, column "Call Object" | 8 | all exports of the list |
| Digi Call Type | n105 + 6: 0 = `Off`, 1 = `Group Call`, 4 = `Hot Text`, 5 = `Call Tip`, 6 = `State Information` | sure | export, column "Content" | 5 | all exports of the list |
| Content | n105 + 7: number | sure | export, column "" | 3 | all exports of the list |

### Channel

Part n109, records of n106 + n107 + n108. At most 4002 records in a sample; highest line in a sample: 4002. Number of the line: n106 + 0, 2 bytes, less 1.

Export:

| column | name | where and how | how sure | values seen |
|---|---|---|---|---|
| 1 | No. | the line number of the record | sure | 4002 |
| 2 | Channel Name | the text n107 | sure | 4454 |
| 3 | Receive Frequency | n106 + 2, 4 bytes: number x 1/100000, written with 5 decimals | sure | 4824 |
| 4 | Transmit Frequency | A (n106 + 2, 4 bytes: number x 1/100000, written with 5 decimals) plus or minus B (n106 + 7, 4 bytes: number x 1/100000, written with 5 decimals); sign: n106 + 6: 0 = `0`, 1 = `+`, 2 = `-`; 0 = just A. Written with 5 decimals | sure | 4827 |
| 5 | Channel Type | n106 + 11: 0 = `A-Analog`, 1 = `D-Digital`, 2 = `A+D TX A`, 3 = `D+A TX D` | sure | 4 |
| 6 | Transmit Power | n106 + 12: 0 = `Low`, 1 = `Mid`, 2 = `High`, 3 = `Turbo` | sure | 4 |
| 7 | Band Width | n106 + 13: 0 = `12.5K`, 1 = `25K` | sure | 2 |
| 8 | CTCSS/DCS Decode | depends on n106 + 18: see row of choices 12 | sure | 1076 |
| 9 | CTCSS/DCS Encode | depends on n106 + 22: see row of choices 13 | sure | 1076 |
| 10 | Contact | n106 + 28, 2 bytes: a line number of list ContactTalkGroups, less 1; shown is column "Name"; no such line: an empty text | sure | 22 |
| 11 | Contact Call Type | n106 + 28, 2 bytes: a line number of list ContactTalkGroups, less 1; shown is column "Call Type"; no such line: an empty text | sure | 4 |
| 12 | Contact TG/DMR ID | n106 + 28, 2 bytes: a line number of list ContactTalkGroups, less 1; shown is column "Radio ID"; no such line: `-1` | sure | 12 |
| 13 | Radio ID | n106 + 30: a line number of list RadioIDList, less 1; shown is column "Name"; no such line: an empty text | sure | 18 |
| 14 | Busy Lock/TX Permit | depends on n106 + 11: see row of choices 14 | sure | 7 |
| 15 | Squelch Mode | n106 + 33: 0 = `Carrier`, 1 = `CTCSS/DCS`, 2 = `Optional Signal`, 3 = `CTC/DCS&Optional Signal`, 4 = `CTC/DCS\|Optional Signal` | sure | 5 |
| 16 | Optional Signal | n106 + 36: 0 = `Off`, 1 = `DTMF`, 2 = `2Tone`, 3 = `5Tone` | sure | 4 |
| 17 | DTMF ID | n106 + 39: number + 1 | sure | 16 |
| 18 | 2Tone ID | n106 + 37: number + 1 | sure | 7 |
| 19 | 5Tone ID | n106 + 38: number + 1 | sure | 8 |
| 20 | PTT ID | n106 + 31: 0 = `Off`, 1 = `Start`, 2 = `End`, 3 = `Start&End` | sure | 4 |
| 21 | Color Code | n106 + 40: number | sure | 16 |
| 22 | Slot | n106 + 41: 0 = `1`, 1 = `2` | sure | 2 |
| 23 | Scan List | n106 + 34: a line number of list ScanList, less 1; shown is column "Scan List Name"; 255 = `None` | likely | 13 |
| 24 | Receive Group List | n106 + 35: a line number of list ReceiveGroupCallList; shown is column "Group Name"; 0 = `None` | likely | 14 |
| 25 | PTT Prohibit | n106 + 15: 0 = `Off`, 1 = `On` | sure | 2 |
| 26 | Reverse | n106 + 14: 0 = `Off`, 1 = `On` | sure | 2 |
| 27 | TDMA | n106 + 42: 0 = `Off`, 1 = `On`, 2 = `Off` | sure | 2 |
| 28 | TDMA Adaptive | n106 + 43: 0 = `Off`, 1 = `On` | sure | 2 |
| 29 | AES Digital Encryption | always `Normal Encryption` | likely | 1 |
| 30 | Digital Encryption | n106 + 45: number; 0 = `Off` | sure | 4 |
| 31 | Call Confirmation | n106 + 16: 0 = `Off`, 1 = `On` | sure | 2 |
| 32 | Talk Around(Simplex) | n106 + 17: 0 = `Off`, 1 = `On` | sure | 2 |
| 33 | Work Alone | n106 + 46: 0 = `Off`, 1 = `On` | sure | 2 |
| 34 | Custom CTCSS | n106 + 26, 2 bytes: number x 1/10, written with 1 decimals | sure | 287 |
| 35 | 2TONE Decode | n108 + 0: number | sure | 3 |
| 36 | Ranging | n108 + 1: 0 = `Off`, 1 = `On` | sure | 2 |
| 37 | Simplex | n108 + 2: 0 = `Off`, 1 = `On` | sure | 2 |
| 38 | APRS RX | n106 + 44: 0 = `Off`, 1 = `On` | sure | 2 |
| 39 | Analog APRS PTT Mode | n108 + 3: 0 = `Off`, 1 = `Start Of Transmission`, 2 = `End Of Transmission` | sure | 3 |
| 40 | Digital APRS PTT Mode | n108 + 4: 0 = `Off`, 1 = `On` | sure | 2 |
| 41 | APRS Report Type | n108 + 5: 0 = `Off`, 1 = `Analog`, 2 = `Digital` | sure | 3 |
| 42 | Digital APRS Report Channel | n108 + 6: number + 1 | sure | 8 |
| 43 | Correct Frequency[Hz] | n108 + 7: number x 10 | sure | 128 |
| 44 | SMS Confirmation | n108 + 10: 0 = `Off`, 1 = `On` | sure | 2 |
| 45 | Exclude Channel From Roaming | n108 + 16: 0 = `0`, 1 = `1` | sure | 2 |
| 46 | DMR MODE | n108 + 17: number | sure | 4 |
| 47 | DataACK Disable | n108 + 22: 0 = `0`, 1 = `1` | sure | 2 |
| 48 | R5toneBot | n108 + 23: number | sure | 5 |
| 49 | R5ToneEot | n108 + 24: number | sure | 5 |
| 50 | Auto Scan | n108 + 25: 0 = `0`, 1 = `1` | sure | 2 |
| 51 | Send Talker Alias | n108 + 26: 0 = `0`, 1 = `1` | sure | 2 |
| 52 | ARC4 | n108 + 30: number | sure | 3 |
| 53 | ex_emg_kind | n108 + 31: 0 = `0`, 1 = `1` | sure | 2 |

Fields of the window:

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| 2TONE Decode | n108 + 0: number | sure | export, column "2TONE Decode" | 3 | `single-channel-2TONE_Decode-a`, `single-channel-2TONE_Decode-b`, ... 17 in all |
| 2Tone ID | n106 + 37: number + 1 | sure | export, column "2Tone ID" | 3 | `single-channel-2Tone_ID-a`, `single-channel-2Tone_ID-b`, ... 17 in all |
| 5Tone ID | n106 + 38: number + 1 | sure | export, column "5Tone ID" | 3 | `single-channel-5Tone_ID-a`, `single-channel-5Tone_ID-b`, ... 17 in all |
| AES Digital Encryption | n106 + 45: 0 = `Off`; else a line of table AES Encryption Code; shown is its "Encryption Id". Whether the code is the line, the "Encryption Id" of the line, or its place among the lines that have one, isn't known: in all samples they are the same | unknown, but where all readings agree | window | 4 | `single-channel-AES_Digital_Encryption-a`, `single-channel-AES_Digital_Encryption-b`, ... 53 in all |
| APRS RX | n106 + 44: 1 = ticked, 0 = not ticked | sure | export, column "APRS RX" | 2 | `single-channel-APRS_RX-a`, `single-channel-APRS_RX-b`, ... 12 in all |
| APRS Report Type | n108 + 5: 0 = `Off`, 1 = `Analog`, 2 = `Digital` | sure | export, column "APRS Report Type" | 3 | `single-channel-APRS_Report_Type-a`, `single-channel-APRS_Report_Type-b`, `single-channel-Analog_APRS_PTT_Mode-a`, ... 96 in all |
| ARC4 Encryption Code | n108 + 30: 0 = `Off`; else the line of table ARC4 Encryption Code; shown is its "No."; lines with number 0 aren't offered | sure | window | 3 | `single-channel-ARC4_Encryption_Code-a`, `single-channel-ARC4_Encryption_Code-b`, ... 17 in all |
| Analog APRS PTT Mode | n108 + 3: 0 = `Off`, 1 = `Start Of Transmission`, 2 = `End Of Transmission` | sure | export, column "Analog APRS PTT Mode" | 3 | `single-channel-Analog_APRS_PTT_Mode-a`, `single-channel-Analog_APRS_PTT_Mode-b`, ... 10 in all |
| Analog APRS Report Freq | n108 + 29: 0 ... 7 = `1`, `2` ... `8` | sure | window | 8 | `single-channel-Analog_APRS_Report_Freq-a`, `single-channel-Analog_APRS_Report_Freq-b`, ... 10 in all |
| Auto Scan | n108 + 25: 1 = ticked, 0 = not ticked | sure | export, column "Auto Scan" | 2 | `single-channel-Auto_Scan-a`, `single-channel-Auto_Scan-b`, ... 8 in all |
| BT Hands Free | n108 + 14: 1 = ticked, 0 = not ticked | sure | window | 2 | `single-channel-BT_Hands_Free-a`, `single-channel-BT_Hands_Free-b`, ... 8 in all |
| Band Width | n106 + 13: 0 = `12.5K`, 1 = `25K` | sure | export, column "Band Width" | 2 | `single-channel-Band_Width-a`, `single-channel-Band_Width-b`, ... 57 in all |
| Busy Lock/TX Permit | n106 + 32: 0 = `Always`, 1 = `ChannelFree`, 2 = `Different Color Code`, 3 = `Same Color Code` | sure | export, column "Busy Lock/TX Permit" | 4 | `single-channel-Busy_Lock_TX_Permit-a`, `single-channel-Busy_Lock_TX_Permit-b`, ... 53 in all |
| CTCSS/DCS Decode | n106 + 18: 0 = `Off`, 1 = `CTCSS`, 2 = `DCS` | sure | export, column "CTCSS/DCS Decode" (other words than the window) | 3 | `single-channel-CTCSS_DCS_Decode-b`, ... 57 in all |
| CTCSS/DCS Encode | n106 + 22: 0 = `Off`, 1 = `CTCSS`, 2 = `DCS` | sure | export, column "CTCSS/DCS Encode" (other words than the window) | 3 | `single-channel-CTCSS_DCS_Encode-a`, ... 56 in all |
| Call Confirmation | n106 + 16: 1 = ticked, 0 = not ticked | sure | export, column "Call Confirmation" | 2 | `single-channel-Call_Confirmation-a`, `single-channel-Call_Confirmation-b`, ... 8 in all |
| Channel Name | the text n107 | sure | export, column "Channel Name" | 11 | `single-channel-Channel_Name-a`, `single-channel-Channel_Name-b`, ... 11 in all |
| Channel Type | n106 + 11: 0 = `A-Analog`, 1 = `D-Digital`, 2 = `A+D TX A`, 3 = `D+A TX D` | sure | export, column "Channel Type" | 4 | `single-channel-Band_Width-a`, `single-channel-CTCSS_DCS_Decode-a`, `single-channel-CTCSS_DCS_Encode-a`, ... 37 in all |
| Color Code | n106 + 40: 0 ... 15 = `0`, `1` ... `15` | sure | export, column "Color Code" | 14 | `single-channel-Color_Code-a`, `single-channel-Color_Code-b`, ... 47 in all |
| Compander | n108 + 13: 1 = ticked, 0 = not ticked | sure | window | 2 | `single-channel-Compander-a`, `single-channel-Compander-b`, ... 12 in all |
| Correct Frequency[Hz] | n108 + 7: number x 10 | sure | export, column "Correct Frequency[Hz]" | 3 | `single-channel-Correct_Frequency_Hz-a`, `single-channel-Correct_Frequency_Hz-b`, ... 4 in all |
| Custom CTCSS | n106 + 26, 2 bytes: number x 1/10, written with 1 decimals | sure | export, column "Custom CTCSS" | 3 | `single-channel-Custom_CTCSS-a`, `single-channel-Custom_CTCSS-b`, ... 6 in all |
| Custom Scrambler | n108 + 12: 0 ... 28 = `1.3k`, `1.4k` ... `4.1k` | sure | window | 29 | `single-channel-Custom_Scrambler-a`, `single-channel-Custom_Scrambler-b`, ... 31 in all |
| DMR MODE | n108 + 17: 0 = `DMO/simplex`, 1 = `Repeater`, 2 = `DCDM/Double Slot`, 3 = `DCDM TS split` | sure | export, column "DMR MODE" (other words than the window) | 4 | `single-channel-DMR_MODE-a`, `single-channel-DMR_MODE-b`, ... 65 in all |
| DTMF ID | n106 + 39: number + 1 | sure | export, column "DTMF ID" | 3 | `single-channel-DTMF_ID-a`, `single-channel-DTMF_ID-b`, ... 10 in all |
| DataACK Disable | n108 + 22: 1 = ticked, 0 = not ticked | sure | export, column "DataACK Disable" | 2 | `single-channel-DataACK_Disable-a`, `single-channel-DataACK_Disable-b`, ... 8 in all |
| Decode Tone | depends on n106 + 18: see row of choices 12 | sure | export, column "CTCSS/DCS Decode" | 2 | `single-channel-Decode_Tone-a`, `single-channel-Decode_Tone-b` |
| Digital APRS PTT Mode | n108 + 4: 0 = `Off`, 1 = `On` | sure | export, column "Digital APRS PTT Mode" | 2 | `single-channel-Digital_APRS_PTT_Mode-a`, `single-channel-Digital_APRS_PTT_Mode-b`, ... 17 in all |
| Digital APRS Report Channel | n108 + 6: 0 ... 7 = `1`, `2` ... `8` | sure | export, column "Digital APRS Report Channel" | 8 | `single-channel-Digital_APRS_Report_Channel-a`, `single-channel-Digital_APRS_Report_Channel-b`, ... 17 in all |
| Digital Encryption | n108 + 18: 0 = `Off`, 1 ... 32 = `1`, `2` ... `32` | sure | window | 33 | `single-channel-Digital_Encryption-a`, `single-channel-Digital_Encryption-b`, ... 35 in all |
| Encode Tone | depends on n106 + 22: see row of choices 13 | sure | export, column "CTCSS/DCS Encode" | 2 | `single-channel-Encode_Tone-a`, `single-channel-Encode_Tone-b` |
| Exclude Channel From Roaming | n108 + 16: 0 = `Off`, 1 = `On` | sure | export, column "Exclude Channel From Roaming" (other words than the window) | 2 | `single-channel-Exclude_Channel_From_Roaming-a`, `single-channel-Exclude_Channel_From_Roaming-b`, ... 53 in all |
| Extend Encryption Type | n108 + 31: 0 = `AES`, 1 = `ARC4` | sure | window | 2 | `single-channel-ARC4_Encryption_Code-a`, `single-channel-ARC4_Encryption_Code-b`, `single-channel-Extend_Encryption_Type-a`, ... 27 in all |
| Multiple key | n108 + 19: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-channel-Multiple_key-a`, `single-channel-Multiple_key-b`, ... 57 in all |
| Optional Signal | n106 + 36: 0 = `Off`, 1 = `DTMF`, 2 = `2Tone`, 3 = `5Tone` | sure | export, column "Optional Signal" | 4 | `single-channel-2TONE_Decode-a`, `single-channel-2TONE_Decode-b`, `single-channel-2Tone_ID-a`, ... 120 in all |
| PTT ID | n106 + 31: 0 = `Off`, 1 = `Start`, 2 = `End`, 3 = `Start&End` | sure | export, column "PTT ID" | 4 | `single-channel-PTT_ID-a`, `single-channel-PTT_ID-b`, ... 10 in all |
| PTT Prohibit | n106 + 15: 1 = ticked, 0 = not ticked | sure | export, column "PTT Prohibit" | 2 | `single-channel-PTT_Prohibit-a`, `single-channel-PTT_Prohibit-b`, ... 8 in all |
| R5ToneEot | n108 + 24: number | sure | export, column "R5ToneEot" | 4 | `single-channel-R5ToneEot-a`, `single-channel-R5ToneEot-b`, ... 17 in all |
| R5toneBot | n108 + 23: number | sure | export, column "R5toneBot" | 4 | `single-channel-R5toneBot-a`, `single-channel-R5toneBot-b`, ... 17 in all |
| Radio ID | n106 + 30: a line number of list RadioIDList, less 1; shown is column "Name"; no such line: an empty text | sure | export, column "Radio ID" | 3 | `single-channel-Radio_ID-a`, `single-channel-Radio_ID-b`, ... 53 in all |
| Random key | n108 + 20: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-channel-Random_key-a`, `single-channel-Random_key-b`, ... 58 in all |
| Ranging | n108 + 1: 1 = ticked, 0 = not ticked | sure | export, column "Ranging" | 2 | `single-channel-Ranging-a`, `single-channel-Ranging-b`, ... 8 in all |
| Receive Frequency | n106 + 2, 4 bytes: number x 1/100000, written with 5 decimals | sure | export, column "Receive Frequency" | 5 | `single-channel-Receive_Frequency-a`, `single-channel-Receive_Frequency-b`, ... 8 in all |
| Receive Group List | n106 + 35: a line number of list ReceiveGroupCallList; shown is column "Group Name"; 0 = `None` | likely | export, column "Receive Group List" | 4 | `single-channel-Receive_Group_List-a`, `single-channel-Receive_Group_List-b`, ... 53 in all |
| Reverse | n106 + 14: 1 = ticked, 0 = not ticked | sure | export, column "Reverse" | 2 | `single-channel-Reverse-a`, `single-channel-Reverse-b`, ... 8 in all |
| SMS Confirmation | n108 + 10: 1 = ticked, 0 = not ticked | sure | export, column "SMS Confirmation" | 2 | `single-channel-SMS_Confirmation-a`, `single-channel-SMS_Confirmation-b`, ... 8 in all |
| SMS Forbid | n108 + 21: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-channel-SMS_Forbid-a`, `single-channel-SMS_Forbid-b`, ... 53 in all |
| Scan List | n106 + 34: a line number of list ScanList, less 1; shown is column "Scan List Name"; 255 = `None` | likely | export, column "Scan List" | 4 | `single-channel-Scan_List-a`, `single-channel-Scan_List-b`, ... 53 in all |
| Scrambler Set | n108 + 11: 0 = `Off`, 1 ... 9 = `3.3k`, `3.2k` ... `2.5k`, 10 = `4.095k`, 11 = `3.458k`, 12 = `customize` | sure | window | 13 | `single-channel-Custom_Scrambler-a`, `single-channel-Custom_Scrambler-b`, `single-channel-Scrambler_Set-a`, ... 90 in all |
| Send Talker Alias | n108 + 26: 1 = ticked, 0 = not ticked | sure | export, column "Send Talker Alias" | 2 | `single-channel-Send_Talker_Alias-a`, `single-channel-Send_Talker_Alias-b`, ... 8 in all |
| Slot | n106 + 41: 0 = `Slot1`, 1 = `Slot2` | sure | export, column "Slot" (other words than the window) | 2 | `single-channel-Slot-a`, `single-channel-Slot-b`, ... 61 in all |
| Squelch Mode | n106 + 33: 0 = `Carrier`, 1 = `CTCSS/DCS`, 2 = `Optional Signal`, 3 = `CTC/DCS&Optional Signal`, 4 = `CTC/DCS\|Optional Signal` | sure | export, column "Squelch Mode" | 5 | `single-channel-Squelch_Mode-a`, `single-channel-Squelch_Mode-b`, ... 14 in all |
| TDMA Adaptive | n106 + 43: 1 = ticked, 0 = not ticked | sure | export, column "TDMA Adaptive" | 2 | `single-channel-TDMA_Adaptive-a`, `single-channel-TDMA_Adaptive-b`, ... 8 in all |
| TX Interrupt | n108 + 15: 0 = `Off`, 1 = `Low priority`, 2 = `High priority` | sure | window | 3 | `single-channel-TX_Interrupt-a`, `single-channel-TX_Interrupt-b`, ... 53 in all |
| Talk Around(Simplex) | n106 + 17: 1 = ticked, 0 = not ticked | sure | export, column "Talk Around(Simplex)" | 2 | `single-channel-Talk_Around_Simplex-a`, `single-channel-Talk_Around_Simplex-b`, ... 8 in all |
| Transmit Frequency | A (n106 + 2, 4 bytes: number x 1/100000, written with 5 decimals) plus or minus B (n106 + 7, 4 bytes: number x 1/100000, written with 5 decimals); sign: n106 + 6: 0 = `0`, 1 = `+`, 2 = `-`; 0 = just A. Written with 5 decimals | sure | export, column "Transmit Frequency" | 5 | `single-channel-Transmit_Frequency-a`, `single-channel-Transmit_Frequency-b`, ... 12 in all |
| Transmit Power | n106 + 12: 0 = `Low`, 1 = `Mid`, 2 = `High`, 3 = `Turbo` | sure | export, column "Transmit Power" | 4 | `single-channel-Transmit_Power-a`, `single-channel-Transmit_Power-b`, ... 57 in all |
| Work Alone | n106 + 46: 1 = ticked, 0 = not ticked | sure | export, column "Work Alone" | 2 | `single-channel-Work_Alone-a`, `single-channel-Work_Alone-b`, ... 8 in all |

### RadioIDList

Part n112, records of n110 + n111. At most 250 records in a sample; highest line in a sample: 250. Number of the line: n110 + 0, less 1.

Export:

| column | name | where and how | how sure | values seen |
|---|---|---|---|---|
| 1 | No. | the line number of the record | sure | 250 |
| 2 | Radio ID | n110 + 1, 3 bytes: number | sure | 256 |
| 3 | Name | the text n111 | sure | 265 |

Fields of the window:

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| Radio ID | n110 + 1, 3 bytes: number | sure | export, column "Radio ID" | 3 | `single-radioid-Radio_ID-a`, `single-radioid-Radio_ID-b`, ... 4 in all |
| Radio ID Name | the text n111 | sure | export, column "Name" | 11 | `single-radioid-Radio_ID_Name-a`, `single-radioid-Radio_ID_Name-b`, ... 11 in all |

### Zone

Part n117, records of n113 + n114 + n115 + n116. At most 250 records in a sample; highest line in a sample: 250. Number of the line: n113 + 0, less 1. 1 byte for each record stands in a row of its own, part n119.

Export:

| column | name | where and how | how sure | values seen |
|---|---|---|---|---|
| 1 | No. | the line number of the record | sure | 250 |
| 2 | Zone Name | the text n116 | sure | 265 |
| 3 | Zone Channel Member | members in n114, 2 bytes each: a line number of list Channel, less 1; shown is column "Channel Name" of each in their order, with `\|` between | sure | 274 |
| 4 | Zone Channel Member RX Frequency | members in n114, 2 bytes each: a line number of list Channel, less 1; shown is column "Receive Frequency" of each in their order, with `\|` between | sure | 275 |
| 5 | Zone Channel Member TX Frequency | members in n114, 2 bytes each: a line number of list Channel, less 1; shown is column "Transmit Frequency" of each in their order, with `\|` between | sure | 277 |
| 6 | A Channel | n115 + 0, 2 bytes: a line number of list Channel, less 1; shown is column "Channel Name" | sure | 257 |
| 7 | A Channel RX Frequency | n115 + 0, 2 bytes: a line number of list Channel, less 1; shown is column "Receive Frequency" | sure | 257 |
| 8 | A Channel TX Frequency | n115 + 0, 2 bytes: a line number of list Channel, less 1; shown is column "Transmit Frequency" | sure | 258 |
| 9 | (no name) | n115 + 2, 2 bytes: a line number of list Channel, less 1; shown is column "Channel Name" | sure | 7 |
| 10 | B Channel RX Frequency | n115 + 2, 2 bytes: a line number of list Channel, less 1; shown is column "Receive Frequency" | sure | 7 |
| 11 | B Channel TX Frequency | n115 + 2, 2 bytes: a line number of list Channel, less 1; shown is column "Transmit Frequency" | sure | 8 |
| 12 | Zone Hide | n118 + 0: 0 = `0`, 1 = `1` | sure | 2 |

Fields of the window:

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| A Channel | n115 + 0, 2 bytes: a line number of list Channel, less 1; shown is column "Channel Name" | sure | export, column "A Channel" | 4 | `single-zone-A_Channel-a`, `single-zone-A_Channel-b`, ... 53 in all |
| B Channel | n115 + 2, 2 bytes: a line number of list Channel, less 1; shown is column "Channel Name" | sure | export, column "" | 4 | `single-zone-B_Channel-a`, `single-zone-B_Channel-b`, ... 53 in all |
| Zone Hide | n118 + 0: 1 = ticked, 0 = not ticked | sure | export, column "Zone Hide" | 2 | `single-zone-Zone_Hide-a`, `single-zone-Zone_Hide-b` |
| Zone Name | the text n116 | sure | export, column "Zone Name" | 11 | `single-zone-Zone_Name-a`, `single-zone-Zone_Name-b`, ... 11 in all |

### ScanList

Part n124, records of n120 + n121 + n122 + n123. At most 250 records in a sample; highest line in a sample: 250. Number of the line: n120 + 0, less 1.

Export:

| column | name | where and how | how sure | values seen |
|---|---|---|---|---|
| 1 | No. | the line number of the record | sure | 250 |
| 2 | Scan List Name | the text n121 | sure | 265 |
| 3 | Scan Channel Member | members in n123, 3 bytes each, the number in the last 2: a line number of list Channel, less 1; shown is column "Channel Name" of each in their order, with `\|` between | sure | 268 |
| 4 | Scan Channel Member RX Frequency | members in n123, 3 bytes each, the number in the last 2: a line number of list Channel, less 1; shown is column "Receive Frequency" of each in their order, with `\|` between | sure | 269 |
| 5 | Scan Channel Member TX Frequency | members in n123, 3 bytes each, the number in the last 2: a line number of list Channel, less 1; shown is column "Transmit Frequency" of each in their order, with `\|` between | sure | 271 |
| 6 | Scan Mode | always `Off` | sure | 1 |
| 7 | Priority Channel Select | n122 + 1: 0 = `Off`, 1 = `Priority Channel Select1`, 2 = `Priority Channel Select2`, 3 = `Priority Channel Select1 + Priority Channel Select2` | sure | 4 |
| 8 | Priority Channel 1 | n122 + 2, 2 bytes: a line number of list Channel, plus 1; shown is column "Channel Name"; 0 = `Off`; 1 = `Current Channel`; no such line: an empty text | sure | 6 |
| 9 | Priority Channel 1 RX Frequency | n122 + 2, 2 bytes: a line number of list Channel, plus 1; shown is column "Receive Frequency"; 0 = an empty text; no such line: an empty text | sure | 5 |
| 10 | Priority Channel 1 TX Frequency | n122 + 2, 2 bytes: a line number of list Channel, plus 1; shown is column "Transmit Frequency"; 0 = an empty text; no such line: an empty text | sure | 6 |
| 11 | Priority Channel 2 | n122 + 4, 2 bytes: a line number of list Channel, plus 1; shown is column "Channel Name"; 0 = `Off`; 1 = `Current Channel` | sure | 6 |
| 12 | Priority Channel 2 RX Frequency | n122 + 4, 2 bytes: a line number of list Channel, plus 1; shown is column "Receive Frequency"; 0 = an empty text; 1 = an empty text | sure | 4 |
| 13 | Priority Channel 2 TX Frequency | n122 + 4, 2 bytes: a line number of list Channel, plus 1; shown is column "Transmit Frequency"; 0 = an empty text; 1 = an empty text | sure | 4 |
| 14 | Revert Channel | n122 + 6: 0 = `Selected`, 1 = `Selected + TalkBack`, 2 = `Priority Channel Select1`, 3 = `Priority Channel Select2`, 4 = `Last Called`, 5 = `Last Used`, 6 = `Priority Channel Select1 + TalkBack`, 7 = `Priority Channel Select2 + TalkBack` | sure | 8 |
| 15 | Look Back Time A[s] | n122 + 7: number x 1/10, written with 1 decimals | sure | 46 |
| 16 | Look Back Time B[s] | n122 + 8: number x 1/10, written with 1 decimals | sure | 46 |
| 17 | Dropout Delay Time[s] | n122 + 9: number x 1/10, written with 1 decimals | sure | 50 |
| 18 | Dwell Time[s] | n122 + 10: number x 1/10, written with 1 decimals | sure | 50 |

Fields of the window:

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| Digi Group Hold Times | n122 + 11: 0 ... 29 = `1s`, `2s` ... `30s`, 30 = `30min`, 31 = `Infinite` | sure | window | 32 | `single-scan-Digi_Group_Hold_Times-a`, `single-scan-Digi_Group_Hold_Times-b`, ... 53 in all |
| Digi Pri Hold Times | n122 + 12: 0 ... 29 = `1s`, `2s` ... `30s`, 30 = `30min`, 31 = `Infinite` | sure | window | 32 | `single-scan-Digi_Pri_Hold_Times-a`, `single-scan-Digi_Pri_Hold_Times-b`, ... 53 in all |
| Dropout Delay Time[s] | n122 + 9: 1 ... 50 = `0.1`, `0.2` ... `5.0` | sure | export, column "Dropout Delay Time[s]" | 50 | `single-scan-Dropout_Delay_Time_s-a`, `single-scan-Dropout_Delay_Time_s-b`, ... 53 in all |
| Dwell Time[s] | n122 + 10: 1 ... 50 = `0.1`, `0.2` ... `5.0` | sure | export, column "Dwell Time[s]" | 50 | `single-scan-Dwell_Time_s-a`, `single-scan-Dwell_Time_s-b`, ... 57 in all |
| Look Back Time A[s] | n122 + 7: 5 ... 50 = `0.5`, `0.6` ... `5.0` | sure | export, column "Look Back Time A[s]" | 46 | `single-scan-Look_Back_Time_A_s-a`, `single-scan-Look_Back_Time_A_s-b`, ... 53 in all |
| Look Back Time B[s] | n122 + 8: 5 ... 50 = `0.5`, `0.6` ... `5.0` | sure | export, column "Look Back Time B[s]" | 46 | `single-scan-Look_Back_Time_B_s-a`, `single-scan-Look_Back_Time_B_s-b`, ... 53 in all |
| Priority Channel 1 | n122 + 2, 2 bytes: a line number of list Channel, plus 1; shown is column "Channel Name"; 0 = `Off`; 1 = `Current Channel`; no such line: an empty text | sure | export, column "Priority Channel 1" | 6 | `single-scan-Priority_Channel_1-a`, `single-scan-Priority_Channel_1-b`, ... 10 in all |
| Priority Channel 2 | n122 + 4, 2 bytes: a line number of list Channel, plus 1; shown is column "Channel Name"; 0 = `Off`; 1 = `Current Channel` | sure | export, column "Priority Channel 2" | 6 | `single-scan-Priority_Channel_2-a`, `single-scan-Priority_Channel_2-b`, ... 17 in all |
| Priority Channel Select | n122 + 1: 0 = `Off`, 1 = `Priority Channel Select1`, 2 = `Priority Channel Select2`, 3 = `Priority Channel Select1 + Priority Channel Select2` | sure | export, column "Priority Channel Select" | 4 | `single-scan-Priority_Channel_1-a`, `single-scan-Priority_Channel_1-b`, `single-scan-Priority_Channel_2-a`, ... 85 in all |
| Revert Channel | n122 + 6: 0 = `Selected`, 1 = `Selected + TalkBack`, 2 = `Priority Channel Select1`, 3 = `Priority Channel Select2`, 4 = `Last Called`, 5 = `Last Used`, 6 = `Priority Channel Select1 + TalkBack`, 7 = `Priority Channel Select2 + TalkBack` | sure | export, column "Revert Channel" | 12 | `single-scan-Revert_Channel-a`, `single-scan-Revert_Channel-b`, ... 63 in all |
| Scan List Name | the text n121 | sure | export, column "Scan List Name" | 11 | `single-scan-Scan_List_Name-a`, `single-scan-Scan_List_Name-b`, ... 11 in all |

### AnalogAddressBook

Part n128, records of n125 + n126 + n127. At most 128 records in a sample; highest line in a sample: 128. Number of the line: n125 + 0, less 1.

Export:

| column | name | where and how | how sure | values seen |
|---|---|---|---|---|
| 1 | No. | the line number of the record | sure | 128 |
| 2 | Number | the text n126 | sure | 137 |
| 3 | Name | the text n127 | sure | 143 |

Fields of the window:

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| Name | the text n127 | sure | export, column "Name" | 12 | `single-book-Name-a`, `single-book-Name-b`, ... 12 in all |
| Number | the text n126 | sure | export, column "Number" | 3 | `single-book-Number-a`, `single-book-Number-b` |

### ContactTalkGroups

Part n131, records of n129 + n130. At most 10000 records in a sample; highest line in a sample: 10000. Number of the line: n129 + 3, 2 bytes.

Export:

| column | name | where and how | how sure | values seen |
|---|---|---|---|---|
| 1 | No. | the line number of the record | sure | 10000 |
| 2 | Radio ID | n129 + 0, 3 bytes: number | sure | 10006 |
| 3 | Name | text 1 of the packed texts n130 | sure | 10027 |
| 4 | Call Type | n129 + 5, bits 30: 0 = `Private Call`, 16 = `Group Call`, 32 = `All Call` | sure | 3 |
| 5 | Call Alert | n129 + 5, bits c0: 0 = `None`, 64 = `Ring`, 128 = `Online Alert` | sure | 3 |

Fields of the window:

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| Call Alert | n129 + 5, bits c0: 0 = `None`, 64 = `Ring`, 128 = `Online Alert` | sure | export, column "Call Alert" | 4 | `sweep-contact-private-alert-1`, `sweep-contact-private-alert-3`, `sweep-windows-002`, ... 36 in all |
| Call Type | n129 + 5, bits 10: 0 = `Private Call`, 16 = `Group Call`, 32 = `All Call` | sure | export, column "Call Type" | 2 | `single-contact-Call_Type-a`, ... 35 in all |
| Name | text 1 of the packed texts n130 | sure | export, column "Name" | 12 | `single-contact-Name-a`, `single-contact-Name-b`, ... 15 in all |
| TG/DMR ID | n129 + 0, 3 bytes: number | sure | export, column "Radio ID" | 3 | `single-contact-TG_DMR_ID-a`, `single-contact-TG_DMR_ID-b`, ... 4 in all |

### DigitalContactList

Part n134, records of n132 + n133. At most 20000 records in a sample; highest line in a sample: 20000. Number of the line: n132 + 3, 2 bytes.

Export:

| column | name | where and how | how sure | values seen |
|---|---|---|---|---|
| 1 | No. | the line number of the record | sure | 20000 |
| 2 | Radio ID | n132 + 0, 3 bytes: number | sure | 20006 |
| 3 | Callsign | text 3 of the packed texts n133 | sure | 16 |
| 4 | Name | text 1 of the packed texts n133 | sure | 20014 |
| 5 | City | text 2 of the packed texts n133 | sure | 14 |
| 6 | State | text 4 of the packed texts n133 | sure | 13 |
| 7 | Country | text 5 of the packed texts n133 | sure | 13 |
| 8 | Remarks | text 6 of the packed texts n133 | sure | 13 |
| 9 | Call Type | n132 + 5, bits 30: 0 = `Private Call`, 16 = `Group Call`, 32 = `All Call` (codes 32: no sample; taken over from the same column of ContactTalkGroups) | sure | 2 |
| 10 | Call Alert | n132 + 5, bits c0: 0 = `None`, 64 = `Ring`, 128 = `Online Alert`; `Online Alert` turns into `Online Reminder` if the line is in Friend List | sure | 4 |

Fields of the window:

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| Call Alert | n132 + 5, bits c0: 0 = `None`, 64 = `Ring`, 128 = `Online Alert`; `Online Alert` turns into `Online Reminder` if the line is in Friend List | sure | export, column "Call Alert" | 3 | `single-digital-Call_Alert-a`, `single-digital-Call_Alert-b`, ... 53 in all |
| Call Type | n132 + 5, bits 10: 0 = `Private Call`, 16 = `Group Call`, 32 = `All Call` | sure | export, column "Call Type" | 2 | `single-digital-Call_Type-a`, ... 35 in all |
| City | text 2 of the packed texts n133 | sure | export, column "City" | 11 | `single-digital-City-a`, `single-digital-City-b`, ... 11 in all |
| Country | text 5 of the packed texts n133 | sure | export, column "Country" | 11 | `single-digital-Country-a`, `single-digital-Country-b`, ... 11 in all |
| Name | text 1 of the packed texts n133 | sure | export, column "Name" | 11 | `single-digital-Name-a`, `single-digital-Name-b`, ... 11 in all |
| Remarks | text 6 of the packed texts n133 | sure | export, column "Remarks" | 11 | `single-digital-Remarks-a`, `single-digital-Remarks-b`, ... 11 in all |
| Repeater Number | text 3 of the packed texts n133 | sure | export, column "Callsign" | 3 | `single-digital-Repeater_Number-a`, `single-digital-Repeater_Number-b` |
| State/Prov | text 4 of the packed texts n133 | sure | export, column "State" | 11 | `single-digital-State_Prov-a`, `single-digital-State_Prov-b`, ... 11 in all |
| TG/DMR ID | n132 + 0, 3 bytes: number | sure | export, column "Radio ID" | 3 | `single-digital-TG_DMR_ID-a`, `single-digital-TG_DMR_ID-b`, ... 4 in all |

### Friend List

Part n135, records of n136. At most 3 records in a sample; highest line in a sample: 3. The records have no number: the n-th record is line n.

Fields of the window:

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| TG/DMR ID | n136 + 0, 2 bytes: a line number of list DigitalContactList, less 1; shown is column "Radio ID" | sure | window | 7 | `cell-friends-1`, `cell-friends-2`, `cell-friends-3`, ... 8 in all |

### PrefabricatedSMS

Part n139, records of n137 + n138. At most 100 records in a sample; highest line in a sample: 100. Number of the line: n137 + 0, less 1.

Export:

| column | name | where and how | how sure | values seen |
|---|---|---|---|---|
| 1 | No. | the line number of the record | sure | 100 |
| 2 | Text | the text n138 | sure | 130 |

Fields of the window:

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| Content | the text n138 | sure | export, column "Text" | 11 | `single-sms-Content-a`, `single-sms-Content-b`, ... 11 in all |

### FM

Part n141, records of n140. At most 101 records in a sample; highest line in a sample: 101. Number of the line: n140 + 0, less 1. Record 101 is in every file, though the CPS neither shows nor exports it (unknown what it is for).

Export:

| column | name | where and how | how sure | values seen |
|---|---|---|---|---|
| 1 | No. | the line number of the record | sure | 100 |
| 2 | Frequency[MHz] | n140 + 2, 2 bytes: number x 1/100, written with 3 decimals | sure | 104 |
| 3 | Scan | n140 + 1: 0 = `Del`, 1 = `Add` | sure | 2 |

Fields of the window:

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| Frequency[MHz] | n140 + 2, 2 bytes: number x 1/100, written with 2 decimals | sure | export, column "Frequency[MHz]" (other words than the window) | 4 | `single-fm-Frequency_MHz-a`, `single-fm-Frequency_MHz-b`, ... 4 in all |
| Scan | n140 + 1: 0 = `Del`, 1 = `Add` | sure | export, column "Scan" | 2 | `single-fm-Scan-a`, `single-fm-Scan-b`, ... 53 in all |

### ReceiveGroupCallList

Part n145, records of n142 + n143 + n144. At most 250 records in a sample; highest line in a sample: 250. Number of the line: n142 + 0, less 1.

Export:

| column | name | where and how | how sure | values seen |
|---|---|---|---|---|
| 1 | No. | the line number of the record | sure | 250 |
| 2 | Group Name | the text n143 | sure | 266 |
| 3 | Contact | members in n144, 2 bytes each: a line number of list ContactTalkGroups, less 1; shown is column "Name" of each in their order, with `\|` between | sure | 123 |
| 4 | Contact TG/DMR ID | members in n144, 2 bytes each: a line number of list ContactTalkGroups, less 1; shown is column "Radio ID" of each in their order, with `\|` between | sure | 121 |

Fields of the window:

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| Receive Group Name | the text n143 | sure | export, column "Group Name" | 11 | `single-group-Receive_Group_Name-a`, `single-group-Receive_Group_Name-b`, ... 11 in all |

### Encryption Code

Part n147, records of n146. At most 3 records in a sample; highest line in a sample: 3. Number of the line: n146 + 0, less 1.

Fields of the window:

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| Encryption Id | n146 + 1, 2 bytes: 4 hexadecimal figures | sure | window | 3 | `single-code-Encryption_Id-a`, `single-code-Encryption_Id-b` |
| Encryption Key | n146 + 3, 2 bytes: 4 hexadecimal figures | sure | as typed | 3 | `single-code-Encryption_Key-a`, `single-code-Encryption_Key-b` |

### AutoRepeaterOffsetFrequencys

Part n149, records of n148. At most 3 records in a sample; highest line in a sample: 3. Number of the line: n148 + 0, less 1.

Export:

| column | name | where and how | how sure | values seen |
|---|---|---|---|---|
| 1 | No. | the line number of the record | sure | 3 |
| 2 | Offset Frequency | n148 + 1, 3 bytes: number x 10 Hz, written in KHz with 2 decimals below 1000000, else in MHz with 5 decimals | sure | 6 |

Fields of the window:

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| Offset Frequency[MHz] | n148 + 1, 3 bytes: number x 1/100000, written with 5 decimals | sure | export, column "Offset Frequency" (other words than the window) | 3 | `single-offset-Offset_Frequency_MHz-a`, `single-offset-Offset_Frequency_MHz-b` |

### 2Tone decode

Part n150, records of n151 + n152. At most 3 records in a sample; highest line in a sample: 9. Number of the line: n151 + 0, less 1.

Fields of the window:

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| 2nd Tone Frequency[Hz] | n151 + 3, 2 bytes: number x 1/10, written with 1 decimals | likely | window | 1 | `cell-2tone-decode-second-1`, `cell-2tone-decode-second-2`, `cell-2tone-decode-second-9` |
| Name | the text n152 | likely | window | 1 | `cell-2tone-decode-name-1`, `cell-2tone-decode-name-2`, `cell-2tone-decode-name-9` |
| Response | n151 + 5: 0 = `None`, 1 = `Beep Tone`, 2 = `Beep Tone & Respond` | likely | window | 2 | `cell-2tone-decode-answer-1`, `cell-2tone-decode-answer-2`, `cell-2tone-decode-answer-9`, ... 6 in all |
| 1st Tone Frequency[Hz] | n151 + 1, 2 bytes: number x 1/10, written with 1 decimals | likely | window | 1 | `cell-2tone-decode-answer-1`, `cell-2tone-decode-answer-2`, `cell-2tone-decode-answer-9`, ... 15 in all |

### RoamingChannel

Part n166, records of n164 + n165. At most 250 records in a sample; highest line in a sample: 250. Number of the line: n164 + 0, 2 bytes, less 1.

Export:

| column | name | where and how | how sure | values seen |
|---|---|---|---|---|
| 1 | No. | the line number of the record | sure | 250 |
| 2 | Receive Frequency | n164 + 2, 4 bytes: number x 1/100000, written with 5 decimals | sure | 262 |
| 3 | Transmit Frequency | n164 + 6, 4 bytes: number x 1/100000, written with 5 decimals | sure | 262 |
| 4 | Color Code | n164 + 10: number; 16 = `No Use` | sure | 17 |
| 5 | Slot | n164 + 11: 0 = `Slot1`, 1 = `Slot2`, 2 = `No Use` | sure | 3 |
| 6 | Name | the text n165 | sure | 267 |

Fields of the window:

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| Color Code | n164 + 10: 0 ... 15 = `0`, `1` ... `15`, 16 = `No Use` | sure | export, column "Color Code" | 17 | `single-roamch-Color_Code-a`, `single-roamch-Color_Code-b`, ... 53 in all |
| Name | the text n165 | sure | export, column "Name" | 12 | `single-roamch-Name-a`, `single-roamch-Name-b`, ... 12 in all |
| Receive Frequency | n164 + 2, 4 bytes: number x 1/100000, written with 5 decimals | sure | export, column "Receive Frequency" | 4 | `single-roamch-Receive_Frequency-a`, `single-roamch-Receive_Frequency-b`, ... 4 in all |
| Slot | n164 + 11: 0 = `Slot1`, 1 = `Slot2`, 2 = `No Use` | sure | export, column "Slot" | 3 | `single-roamch-Slot-a`, `single-roamch-Slot-b`, ... 53 in all |
| Transmit Frequency | n164 + 6, 4 bytes: number x 1/100000, written with 5 decimals | sure | export, column "Transmit Frequency" | 4 | `single-roamch-Transmit_Frequency-a`, `single-roamch-Transmit_Frequency-b`, ... 4 in all |

### RoamingZone

Part n170, records of n167 + n168 + n169. At most 64 records in a sample; highest line in a sample: 64. Number of the line: n167 + 0, 2 bytes, less 1.

Export:

| column | name | where and how | how sure | values seen |
|---|---|---|---|---|
| 1 | No. | the line number of the record | sure | 64 |
| 2 | Name | the text n168 | sure | 80 |
| 3 | Roaming Channel Member | members in n169, 1 byte each: a line number of list RoamingChannel, less 1; shown is column "Name" of each in their order, with `\|` between | sure | 88 |

Fields of the window:

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| Roaming Zone Name | the text n168 | sure | export, column "Name" | 11 | `single-roamzone-Roaming_Zone_Name-a`, `single-roamzone-Roaming_Zone_Name-b`, ... 11 in all |

### AMAir

Part n175, records of n174. At most 101 records in a sample; highest line in a sample: 101. Number of the line: n174 + 0, less 1. 16 bytes for each record stand in a row of its own, part n177. Record 101 is in every file, though the CPS neither shows nor exports it (unknown what it is for). The CPS exports these lines even if they aren't in the file, with texts of its own: line 1: `1`, `108.0000`, `1`, (as for a line that is there, see below).

Export:

| column | name | where and how | how sure | values seen |
|---|---|---|---|---|
| 1 | No. | the line number of the record | sure | 100 |
| 2 | Frequency[MHz] | n174 + 2, 3 bytes: number x 1/100000, written with 4 decimals | sure | 106 |
| 3 | Scan | n174 + 1: 0 = `0`, 1 = `1` | sure | 2 |
| 4 | Name | the 16 bytes that stand behind the list for the record: letters up to the first 0; the export adds that 0 and fills up with spaces to 16 bytes. The n-th exported line gets the bytes of line n, not of the n-th record | sure | 116 |

Fields of the window:

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| Frequency[MHz] | n174 + 2, 3 bytes: number x 1/100000, written with 5 decimals | sure | export, column "Frequency[MHz]" (other words than the window) | 4 | `single-am-Frequency_MHz-a`, `single-am-Frequency_MHz-b`, ... 4 in all |
| Name | n176 + 0, 16 bytes: letters, filled up behind with byte 00 | sure | window | 12 | `single-am-Name-a`, `single-am-Name-b`, ... 12 in all |
| Scan | n174 + 1: 0 = `Del`, 1 = `Add` | sure | export, column "Scan" (other words than the window) | 2 | `single-am-Scan-a`, `single-am-Scan-b`, ... 53 in all |

## Tables of a fixed number of lines

### APRS

1 line, all always in the file.

| column | name | line 1 | step | how sure | values seen |
|---|---|---|---|---|---|
| 1 | Manual TX Interval[s] | n155 + 10: number |  | sure | 256 |
| 2 | APRS Auto TX Interval[s] | n155 + 11: number |  | sure | 256 |
| 3 | Support For Roaming | n171 + 23: number |  | sure | 2 |
| 4 | Fixed Location Beacon | n155 + 13: number |  | sure | 2 |
| 5 | LatiDegree | n155 + 14: number |  | sure | 3 |
| 6 | LatiMinInt | n155 + 15: number |  | sure | 3 |
| 7 | LatiMinMark | n155 + 16: number |  | sure | 3 |
| 8 | North or South | n155 + 17: number |  | sure | 2 |
| 9 | LongtiDegree | n155 + 18: number |  | sure | 3 |
| 10 | LongtiMinInt | n155 + 19: number |  | sure | 3 |
| 11 | LongtiMinMark | n155 + 20: number |  | sure | 2 |
| 12 | East or West Hemisphere | n155 + 21: number |  | sure | 2 |
| 13 | channel1 | n171 + 7, 2 bytes: number |  | sure | 3 |
| 14 | slot1 | n171 + 24: number |  | sure | 3 |
| 15 | Aprs Tg1 | n171 + 33, 3 bytes: number |  | sure | 19 |
| 16 | Call Type1 | n171 + 65: number |  | sure | 3 |
| 17 | channel2 | n171 + 9, 2 bytes: number |  | sure | 3 |
| 18 | slot2 | n171 + 25: number |  | sure | 3 |
| 19 | Aprs Tg2 | n171 + 37, 3 bytes: number |  | sure | 19 |
| 20 | Call Type2 | n171 + 66: number |  | sure | 3 |
| 21 | channel3 | n171 + 11, 2 bytes: number |  | sure | 3 |
| 22 | slot3 | n171 + 26: number |  | sure | 3 |
| 23 | Aprs Tg3 | n171 + 41, 3 bytes: number |  | sure | 19 |
| 24 | Call Type3 | n171 + 67: number |  | sure | 3 |
| 25 | channel4 | n171 + 13, 2 bytes: number |  | sure | 3 |
| 26 | slot4 | n171 + 27: number |  | sure | 3 |
| 27 | Aprs Tg4 | n171 + 45, 3 bytes: number |  | sure | 19 |
| 28 | Call Type4 | n171 + 68: number |  | sure | 3 |
| 29 | channel5 | n171 + 15, 2 bytes: number |  | sure | 3 |
| 30 | slot5 | n171 + 28: number |  | sure | 3 |
| 31 | Aprs Tg5 | n171 + 49, 3 bytes: number |  | sure | 19 |
| 32 | Call Type5 | n171 + 69: number |  | sure | 3 |
| 33 | channel6 | n171 + 17, 2 bytes: number |  | sure | 3 |
| 34 | slot6 | n171 + 29: number |  | sure | 3 |
| 35 | Aprs Tg6 | n171 + 53, 3 bytes: number |  | sure | 19 |
| 36 | Call Type6 | n171 + 70: number |  | sure | 3 |
| 37 | channel7 | n171 + 19, 2 bytes: number |  | sure | 3 |
| 38 | slot7 | n171 + 30: number |  | sure | 3 |
| 39 | Aprs Tg7 | n171 + 57, 3 bytes: number |  | sure | 19 |
| 40 | Call Type7 | n171 + 71: number |  | sure | 3 |
| 41 | channel8 | n171 + 21, 2 bytes: number |  | sure | 3 |
| 42 | slot8 | n171 + 31: number |  | sure | 3 |
| 43 | Aprs Tg8 | n171 + 61, 3 bytes: number |  | sure | 19 |
| 44 | Call Type8 | n171 + 72: number |  | sure | 3 |
| 45 | APRS TG | always `1` |  | likely | 1 |
| 46 | Call Type | always `0` |  | likely | 1 |
| 47 | Repeater Activation Delay[ms] | n171 + 32: number |  | sure | 11 |
| 48 | APRS TX Tone | n155 + 12: number |  | sure | 2 |
| 49 | TOCALL | the text n156 |  | sure | 5 |
| 50 | TOCALL SSID   (default is 0) | n157 + 0: number |  | sure | 16 |
| 51 | Your Call Sign | the text n158 |  | sure | 5 |
| 52 | Your SSID | n159 + 0: number |  | sure | 16 |
| 53 | APRS Symbol Table | n161 + 0: one letter |  | sure | 3 |
| 54 | APRS Map Icon | n161 + 1: one letter |  | sure | 3 |
| 55 | Digipeater Path | the text n160 |  | sure | 12 |
| 56 | Enter Your Sending Text | the text n162 |  | sure | 13 |
| 57 | Transmission Frequency [MHz] | always `145` |  | likely | 1 |
| 58 | Transmit Delay[ms] | n155 + 5: number x 20 |  | sure | 256 |
| 59 | Send Sub Tone | n155 + 6: number |  | sure | 3 |
| 60 | CTCSS | n155 + 7: number |  | sure | 51 |
| 61 | DCS | n155 + 8, 2 bytes: number |  | sure | 512 |
| 62 | Prewave Time[ms] | n163 + 1: number x 10 |  | sure | 256 |
| 63 | Transmit Power | n163 + 0: number |  | sure | 4 |
| 64 | (no name) | always `0` |  | likely | 1 |
| 65 | Receive Filter1 | n171 + 74: number |  | sure | 2 |
| 66 | Call Sign1 | n171 + 75, 6 bytes: letters, filled up behind with byte 00 |  | sure | 34 |
| 67 | SSID1 | n171 + 298: number |  | sure | 17 |
| 68 | Receive Filter2 | n171 + 81: number |  | sure | 2 |
| 69 | Call Sign2 | n171 + 82, 6 bytes: letters, filled up behind with byte 00 |  | sure | 34 |
| 70 | SSID2 | n171 + 299: number |  | sure | 17 |
| 71 | Receive Filter3 | n171 + 88: number |  | sure | 2 |
| 72 | Call Sign3 | n171 + 89, 6 bytes: letters, filled up behind with byte 00 |  | sure | 34 |
| 73 | SSID3 | n171 + 300: number |  | sure | 17 |
| 74 | Receive Filter4 | n171 + 95: number |  | sure | 2 |
| 75 | Call Sign4 | n171 + 96, 6 bytes: letters, filled up behind with byte 00 |  | sure | 34 |
| 76 | SSID4 | n171 + 301: number |  | sure | 17 |
| 77 | Receive Filter5 | n171 + 102: number |  | sure | 2 |
| 78 | Call Sign5 | n171 + 103, 6 bytes: letters, filled up behind with byte 00 |  | sure | 34 |
| 79 | SSID5 | n171 + 302: number |  | sure | 17 |
| 80 | Receive Filter6 | n171 + 109: number |  | sure | 2 |
| 81 | Call Sign6 | n171 + 110, 6 bytes: letters, filled up behind with byte 00 |  | sure | 34 |
| 82 | SSID6 | n171 + 303: number |  | sure | 17 |
| 83 | Receive Filter7 | n171 + 116: number |  | sure | 2 |
| 84 | Call Sign7 | n171 + 117, 6 bytes: letters, filled up behind with byte 00 |  | sure | 34 |
| 85 | SSID7 | n171 + 304: number |  | sure | 17 |
| 86 | Receive Filter8 | n171 + 123: number |  | sure | 2 |
| 87 | Call Sign8 | n171 + 124, 6 bytes: letters, filled up behind with byte 00 |  | sure | 34 |
| 88 | SSID8 | n171 + 305: number |  | sure | 17 |
| 89 | Receive Filter9 | n171 + 130: number |  | sure | 2 |
| 90 | Call Sign9 | n171 + 131, 6 bytes: letters, filled up behind with byte 00 |  | sure | 34 |
| 91 | SSID9 | n171 + 306: number |  | sure | 17 |
| 92 | Receive Filter10 | n171 + 137: number |  | sure | 2 |
| 93 | Call Sign10 | n171 + 138, 6 bytes: letters, filled up behind with byte 00 |  | sure | 34 |
| 94 | SSID10 | n171 + 307: number |  | sure | 17 |
| 95 | Receive Filter11 | n171 + 144: number |  | sure | 2 |
| 96 | Call Sign11 | n171 + 145, 6 bytes: letters, filled up behind with byte 00 |  | sure | 34 |
| 97 | SSID11 | n171 + 308: number |  | sure | 17 |
| 98 | Receive Filter12 | n171 + 151: number |  | sure | 2 |
| 99 | Call Sign12 | n171 + 152, 6 bytes: letters, filled up behind with byte 00 |  | sure | 34 |
| 100 | SSID12 | n171 + 309: number |  | sure | 17 |
| 101 | Receive Filter13 | n171 + 158: number |  | sure | 2 |
| 102 | Call Sign13 | n171 + 159, 6 bytes: letters, filled up behind with byte 00 |  | sure | 34 |
| 103 | SSID13 | n171 + 310: number |  | sure | 17 |
| 104 | Receive Filter14 | n171 + 165: number |  | sure | 2 |
| 105 | Call Sign14 | n171 + 166, 6 bytes: letters, filled up behind with byte 00 |  | sure | 34 |
| 106 | SSID14 | n171 + 311: number |  | sure | 17 |
| 107 | Receive Filter15 | n171 + 172: number |  | sure | 2 |
| 108 | Call Sign15 | n171 + 173, 6 bytes: letters, filled up behind with byte 00 |  | sure | 34 |
| 109 | SSID15 | n171 + 312: number |  | sure | 17 |
| 110 | Receive Filter16 | n171 + 179: number |  | sure | 2 |
| 111 | Call Sign16 | n171 + 180, 6 bytes: letters, filled up behind with byte 00 |  | sure | 34 |
| 112 | SSID16 | n171 + 313: number |  | sure | 17 |
| 113 | Receive Filter17 | n171 + 186: number |  | sure | 2 |
| 114 | Call Sign17 | n171 + 187, 6 bytes: letters, filled up behind with byte 00 |  | sure | 34 |
| 115 | SSID17 | n171 + 314: number |  | sure | 17 |
| 116 | Receive Filter18 | n171 + 193: number |  | sure | 2 |
| 117 | Call Sign18 | n171 + 194, 6 bytes: letters, filled up behind with byte 00 |  | sure | 34 |
| 118 | SSID18 | n171 + 315: number |  | sure | 17 |
| 119 | Receive Filter19 | n171 + 200: number |  | sure | 2 |
| 120 | Call Sign19 | n171 + 201, 6 bytes: letters, filled up behind with byte 00 |  | sure | 34 |
| 121 | SSID19 | n171 + 316: number |  | sure | 17 |
| 122 | Receive Filter20 | n171 + 207: number |  | sure | 2 |
| 123 | Call Sign20 | n171 + 208, 6 bytes: letters, filled up behind with byte 00 |  | sure | 34 |
| 124 | SSID20 | n171 + 317: number |  | sure | 17 |
| 125 | Receive Filter21 | n171 + 214: number |  | sure | 2 |
| 126 | Call Sign21 | n171 + 215, 6 bytes: letters, filled up behind with byte 00 |  | sure | 34 |
| 127 | SSID21 | n171 + 318: number |  | sure | 17 |
| 128 | Receive Filter22 | n171 + 221: number |  | sure | 2 |
| 129 | Call Sign22 | n171 + 222, 6 bytes: letters, filled up behind with byte 00 |  | sure | 34 |
| 130 | SSID22 | n171 + 319: number |  | sure | 17 |
| 131 | Receive Filter23 | n171 + 228: number |  | sure | 2 |
| 132 | Call Sign23 | n171 + 229, 6 bytes: letters, filled up behind with byte 00 |  | sure | 34 |
| 133 | SSID23 | n171 + 320: number |  | sure | 17 |
| 134 | Receive Filter24 | n171 + 235: number |  | sure | 2 |
| 135 | Call Sign24 | n171 + 236, 6 bytes: letters, filled up behind with byte 00 |  | sure | 34 |
| 136 | SSID24 | n171 + 321: number |  | sure | 17 |
| 137 | Receive Filter25 | n171 + 242: number |  | sure | 2 |
| 138 | Call Sign25 | n171 + 243, 6 bytes: letters, filled up behind with byte 00 |  | sure | 34 |
| 139 | SSID25 | n171 + 322: number |  | sure | 17 |
| 140 | Receive Filter26 | n171 + 249: number |  | sure | 2 |
| 141 | Call Sign26 | n171 + 250, 6 bytes: letters, filled up behind with byte 00 |  | sure | 34 |
| 142 | SSID26 | n171 + 323: number |  | sure | 17 |
| 143 | Receive Filter27 | n171 + 256: number |  | sure | 2 |
| 144 | Call Sign27 | n171 + 257, 6 bytes: letters, filled up behind with byte 00 |  | sure | 34 |
| 145 | SSID27 | n171 + 324: number |  | sure | 17 |
| 146 | Receive Filter28 | n171 + 263: number |  | sure | 2 |
| 147 | Call Sign28 | n171 + 264, 6 bytes: letters, filled up behind with byte 00 |  | sure | 34 |
| 148 | SSID28 | n171 + 325: number |  | sure | 17 |
| 149 | Receive Filter29 | n171 + 270: number |  | sure | 2 |
| 150 | Call Sign29 | n171 + 271, 6 bytes: letters, filled up behind with byte 00 |  | sure | 34 |
| 151 | SSID29 | n171 + 326: number |  | sure | 17 |
| 152 | Receive Filter30 | n171 + 277: number |  | sure | 2 |
| 153 | Call Sign30 | n171 + 278, 6 bytes: letters, filled up behind with byte 00 |  | sure | 34 |
| 154 | SSID30 | n171 + 327: number |  | sure | 17 |
| 155 | Receive Filter31 | n171 + 284: number |  | sure | 2 |
| 156 | Call Sign31 | n171 + 285, 6 bytes: letters, filled up behind with byte 00 |  | sure | 34 |
| 157 | SSID31 | n171 + 328: number |  | sure | 17 |
| 158 | Receive Filter32 | n171 + 291: number |  | sure | 2 |
| 159 | Call Sign32 | n171 + 292, 6 bytes: letters, filled up behind with byte 00 |  | sure | 34 |
| 160 | SSID32 | n171 + 329: number |  | sure | 17 |
| 161 | POSITION | n171 + 371: number |  | sure | 2 |
| 162 | MIC-E | n171 + 372: number |  | sure | 2 |
| 163 | OBJECT | n171 + 373: number |  | sure | 2 |
| 164 | ITEM | n171 + 374: number |  | sure | 2 |
| 165 | MESSAGE | n171 + 375: number |  | sure | 2 |
| 166 | WX REPORT | n171 + 376: number |  | sure | 2 |
| 167 | NMEA REPORT | n171 + 377: number |  | sure | 2 |
| 168 | STATUS REPORT | n171 + 378: number |  | sure | 2 |
| 169 | OTHER | n171 + 379: number |  | sure | 2 |
| 170 | Transmission Frequency0 | n171 + 382, 4 bytes: number x 1/100000 |  | sure | 19 |
| 171 | Transmission Frequency1 | n171 + 386, 4 bytes: number x 1/100000 |  | sure | 19 |
| 172 | Transmission Frequency2 | n171 + 390, 4 bytes: number x 1/100000 |  | sure | 19 |
| 173 | Transmission Frequency3 | n171 + 394, 4 bytes: number x 1/100000 |  | sure | 19 |
| 174 | Transmission Frequency4 | n171 + 398, 4 bytes: number x 1/100000 |  | sure | 19 |
| 175 | Transmission Frequency5 | n171 + 402, 4 bytes: number x 1/100000 |  | sure | 19 |
| 176 | Transmission Frequency6 | n171 + 406, 4 bytes: number x 1/100000 |  | sure | 19 |
| 177 | Transmission Frequency7 | n171 + 410, 4 bytes: number x 1/100000 |  | sure | 19 |

### GPSRoaming

32 lines, all always in the file. The place given is that of line 1; line n is (n - 1) x step further.

| column | name | line 1 | step | how sure | values seen |
|---|---|---|---|---|---|
| 1 | OnOff | n178 + 0: number | 12 | sure | 2 |
| 2 | Zone | n178 + 1: number | 12 | sure | 4 |
| 3 | Latitude Degree | n178 + 2: number | 12 | sure | 91 |
| 4 | North or South | n178 + 5: number | 12 | sure | 2 |
| 5 | Longtitude Degree | n178 + 6: number | 12 | sure | 181 |
| 6 | East or West | n178 + 9: number | 12 | sure | 2 |
| 7 | Latitude Minute | n178 + 3: number, written with 2 decimals, written `NN` | 12 | sure | 61 |
| 8 | Latitude Minute1 | n178 + 4: number, written with 2 decimals, written `NN` | 12 | sure | 7 |
| 9 | Longtitude Minute | n178 + 7: number, written with 2 decimals, written `NN` | 12 | sure | 61 |
| 10 | Longtitude Minute1 | n178 + 8: number, written with 2 decimals, written `NN` | 12 | sure | 8 |
| 11 | Radius(Meter) | n178 + 10, 2 bytes: number | 12 | sure | 199 |

| field | where and how | step | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|---|
| East or West | n178 + 9: 0 = `E`, 1 = `W` | 12 | sure | export | 2 | `single-gpsroam-East_or_West-a`, `single-gpsroam-East_or_West-b`, ... 53 in all |
| Latitude Degree | n178 + 2: 0 ... 90 = `0`, `1` ... `90` | 12 | sure | export | 91 | `single-gpsroam-Latitude_Degree-a`, `single-gpsroam-Latitude_Degree-b`, ... 258 in all |
| Latitude Minute | n178 + 3, 2 bytes: each a number of 2 figures, with `.` between | 12 | sure | export | 3 | `single-gpsroam-Latitude_Minute-a`, `single-gpsroam-Latitude_Minute-b`, ... 4 in all |
| Longtitude Degree | n178 + 6: 0 ... 180 = `0`, `1` ... `180` | 12 | sure | export | 181 | `single-gpsroam-Longtitude_Degree-a`, `single-gpsroam-Longtitude_Degree-b`, ... 258 in all |
| Longtitude Minute | n178 + 7, 2 bytes: each a number of 2 figures, with `.` between | 12 | sure | export | 4 | `single-gpsroam-Longtitude_Minute-a`, `single-gpsroam-Longtitude_Minute-b`, ... 4 in all |
| North or South | n178 + 5: 0 = `N`, 1 = `S` | 12 | sure | export | 2 | `single-gpsroam-North_or_South-a`, `single-gpsroam-North_or_South-b`, ... 53 in all |
| OnOff | n178 + 0: 0 = `Off`, 1 = `On` | 12 | sure | export | 2 | `single-gpsroam-OnOff-a`, `single-gpsroam-OnOff-b`, ... 53 in all |
| Radius | n178 + 10, 2 bytes: number | 12 | sure | export | 3 | `single-gpsroam-Radius-a`, `single-gpsroam-Radius-b` |
| Zone | n178 + 1: number | 12 | sure | export | 3 | `single-gpsroam-Zone-a`, ... 39 in all |
| East or West | n178 + 9: 0 = `E`, 1 = `W` | 12 | sure | export | 2 | `single-gpsdeg-East_or_West-a`, `single-gpsdeg-East_or_West-b`, ... 53 in all |
| Latitude Degree | n178 + 2: whole degrees d, n178 + 3: whole minutes m, n178 + 4: hundredths of a minute h; shown is d + (m + h/100)/60 with 5 decimals | 12 | sure | export | 4 | `single-gpsdeg-Latitude_Degree-a`, `single-gpsdeg-Latitude_Degree-b`, ... 4 in all |
| Longtitude Degree | n178 + 6: whole degrees d, n178 + 7: whole minutes m, n178 + 8: hundredths of a minute h; shown is d + (m + h/100)/60 with 5 decimals | 12 | sure | export | 4 | `single-gpsdeg-Longtitude_Degree-a`, `single-gpsdeg-Longtitude_Degree-b`, ... 4 in all |
| North or South | n178 + 5: 0 = `N`, 1 = `S` | 12 | sure | export | 2 | `single-gpsdeg-North_or_South-a`, `single-gpsdeg-North_or_South-b`, ... 53 in all |

### HotKey_QuickCall

4 lines, all always in the file. The place given is that of line 1; line n is (n - 1) x step further.

| column | name | line | where and how | how sure | values seen |
|---|---|---|---|---|---|
| 1 | No. | all | the line number of the record | sure | 4 |
| 2 | Operation Type | 1 | n94 + 0: 0 = `Off`, 1 = `DTMF`, 2 = `2Tone`, 3 = `5Tone` | sure | 4 |
| 2 | Operation Type | 2 | n96 + 0: 0 = `Off`, 1 = `DTMF`, 2 = `2Tone`, 3 = `5Tone` | sure | 4 |
| 2 | Operation Type | 3 | n98 + 0: 0 = `Off`, 1 = `DTMF`, 2 = `2Tone`, 3 = `5Tone` | likely: no sample uses this line | 4 |
| 2 | Operation Type | 4 | n99 + 0: 0 = `Off`, 1 = `DTMF`, 2 = `2Tone`, 3 = `5Tone` | sure | 4 |
| 3 | Call ID | 1 | n95 + 0: number; 0 = `Off` | sure | 4 |
| 3 | Call ID | 2 | n97 + 0: number; 0 = `Off` | sure | 4 |
| 3 | Call ID | 3 | n98x + 0: number; 0 = `Off` | likely: no sample uses this line | 4 |
| 3 | Call ID | 4 | n100 + 0: number; 0 = `Off` | sure | 4 |

### AES Encryption Code

255 lines, all always in the file. Each has 66 bytes; the place given is that of line 1, line n is (n - 1) x 66 further. A line that isn't used holds the bytes `300000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000`.

| field | where and how | step | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|---|
| Encryption Id | n171 + 588: number | 66 | sure | window | 2 | `single-aes-Encryption_Id-a`, `single-aes-Encryption_Id-b` |
| Encryption Key | n171 + 524, 64 bytes: the text stands at the end, filled up in front with byte 30; n171 + 589 is the number of its letters | 66 | sure | as typed | 3 | `single-aes-Encryption_Key-a`, `single-aes-Encryption_Key-b` |

### ARC4 Encryption Code

255 lines, all always in the file. Each has 11 bytes; the place given is that of line 1, line n is (n - 1) x 11 further. A line that isn't used holds the bytes `0030000000000000000000`.

| field | where and how | step | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|---|
| Encryption ID | n178 + 385, 10 bytes: letters; a shorter text was filled up in front with byte 30 and is shown with them | 11 | sure | as typed | 3 | `single-arc4-Encryption_ID-a`, `single-arc4-Encryption_ID-b` |
| No. | n178 + 384: number | 11 | sure | window | 3 | `single-arc4-No-a`, `single-arc4-No-b`, ... 4 in all |

## Long rows of choices

**row of choices 1:** 0 = `62.5`, 1 = `67.0`, 2 = `69.3`, 3 = `71.9`, 4 = `74.4`, 5 = `77.0`, 6 = `79.7`, 7 = `82.5`, 8 = `85.4`, 9 = `88.5`, 10 = `91.5`, 11 = `94.8`, 12 = `97.4`, 13 = `100.0`, 14 = `103.5`, 15 = `107.2`, 16 = `110.9`, 17 = `114.8`, 18 = `118.8`, 19 = `123.0`, 20 = `127.3`, 21 = `131.8`, 22 = `136.5`, 23 = `141.3`, 24 = `146.2`, 25 = `151.4`, 26 = `156.7`, 27 = `159.8`, 28 = `162.2`, 29 = `165.5`, 30 = `167.9`, 31 = `171.3`, 32 = `173.8`, 33 = `177.3`, 34 = `179.9`, 35 = `183.5`, 36 = `186.2`, 37 = `189.9`, 38 = `192.8`, 39 = `196.6`, 40 = `199.5`, 41 = `203.5`, 42 = `206.5`, 43 = `210.7`, 44 = `218.1`, 45 = `225.7`, 46 = `229.1`, 47 = `233.6`, 48 = `241.8`, 49 = `250.3`, 50 = `254.1`

**row of choices 2:** 0 ... 7 = `D000`, `D001` ... `D007`, 8 ... 15 = `D010`, `D011` ... `D017`, 16 ... 23 = `D020`, `D021` ... `D027`, 24 ... 31 = `D030`, `D031` ... `D037`, 32 ... 39 = `D040`, `D041` ... `D047`, 40 ... 47 = `D050`, `D051` ... `D057`, 48 ... 55 = `D060`, `D061` ... `D067`, 56 ... 63 = `D070`, `D071` ... `D077`, 64 ... 71 = `D100`, `D101` ... `D107`, 72 ... 79 = `D110`, `D111` ... `D117`, 80 ... 87 = `D120`, `D121` ... `D127`, 88 ... 95 = `D130`, `D131` ... `D137`, 96 ... 103 = `D140`, `D141` ... `D147`, 104 ... 111 = `D150`, `D151` ... `D157`, 112 ... 119 = `D160`, `D161` ... `D167`, 120 ... 127 = `D170`, `D171` ... `D177`, 128 ... 135 = `D200`, `D201` ... `D207`, 136 ... 143 = `D210`, `D211` ... `D217`, 144 ... 151 = `D220`, `D221` ... `D227`, 152 ... 159 = `D230`, `D231` ... `D237`, 160 ... 167 = `D240`, `D241` ... `D247`, 168 ... 175 = `D250`, `D251` ... `D257`, 176 ... 183 = `D260`, `D261` ... `D267`, 184 ... 191 = `D270`, `D271` ... `D277`, 192 ... 199 = `D300`, `D301` ... `D307`, 200 ... 207 = `D310`, `D311` ... `D317`, 208 ... 215 = `D320`, `D321` ... `D327`, 216 ... 223 = `D330`, `D331` ... `D337`, 224 ... 231 = `D340`, `D341` ... `D347`, 232 ... 239 = `D350`, `D351` ... `D357`, 240 ... 247 = `D360`, `D361` ... `D367`, 248 ... 255 = `D370`, `D371` ... `D377`, 256 ... 263 = `D400`, `D401` ... `D407`, 264 ... 271 = `D410`, `D411` ... `D417`, 272 ... 279 = `D420`, `D421` ... `D427`, 280 ... 287 = `D430`, `D431` ... `D437`, 288 ... 295 = `D440`, `D441` ... `D447`, 296 ... 303 = `D450`, `D451` ... `D457`, 304 ... 311 = `D460`, `D461` ... `D467`, 312 ... 319 = `D470`, `D471` ... `D477`, 320 ... 327 = `D500`, `D501` ... `D507`, 328 ... 335 = `D510`, `D511` ... `D517`, 336 ... 343 = `D520`, `D521` ... `D527`, 344 ... 351 = `D530`, `D531` ... `D537`, 352 ... 359 = `D540`, `D541` ... `D547`, 360 ... 367 = `D550`, `D551` ... `D557`, 368 ... 375 = `D560`, `D561` ... `D567`, 376 ... 383 = `D570`, `D571` ... `D577`, 384 ... 391 = `D600`, `D601` ... `D607`, 392 ... 399 = `D610`, `D611` ... `D617`, 400 ... 407 = `D620`, `D621` ... `D627`, 408 ... 415 = `D630`, `D631` ... `D637`, 416 ... 423 = `D640`, `D641` ... `D647`, 424 ... 431 = `D650`, `D651` ... `D657`, 432 ... 439 = `D660`, `D661` ... `D667`, 440 ... 447 = `D670`, `D671` ... `D677`, 448 ... 455 = `D700`, `D701` ... `D707`, 456 ... 463 = `D710`, `D711` ... `D717`, 464 ... 471 = `D720`, `D721` ... `D727`, 472 ... 479 = `D730`, `D731` ... `D737`, 480 ... 487 = `D740`, `D741` ... `D747`, 488 ... 495 = `D750`, `D751` ... `D757`, 496 ... 503 = `D760`, `D761` ... `D767`, 504 ... 511 = `D770`, `D771` ... `D777`

**row of choices 3:** 0 = `Off`, 1 = `Voltage`, 2 = `Power`, 3 = `Talk Around`, 4 = `Reverse`, 5 = `Encrypt/Scram`, 6 = `Call`, 7 = `VFO/MR`, 8 = `Scan`, 9 = `AM/FM`, 11 = `Record Switch`, 12 = `Record`, 13 = `SMS`, 14 = `Dial`, 15 = `GPS Information`, 17 = `Main Channel Switch`, 18 ... 23 = `Hot Key 1`, `Hot Key 2` ... `Hot Key 6`, 24 = `Work Alone`, 25 = `Nuisance Delete`, 26 = `Digital Monitor`, 27 = `Sub CH On/Off`, 28 = `Priority Zone`, 29 = `VFO Scan`, 30 = `Enhanced Sound`, 31 = `LastCall Reply`, 32 = `Channel Type Switch`, 33 = `Ranging`, 34 = `Roaming`, 35 = `Channel Ranging`, 36 = `Max Volume`, 37 = `Slot Set`, 38 = `APRS Type Switch`, 39 = `Zone Select`, 40 = `A Channel Mute`, 41 = `B Channel Mute`, 42 = `Roaming Setting`, 43 = `APRS Setting`, 44 = `Zone+`, 45 = `Zone-`, 49 = `Speaker Mode`, 50 = `Ch.Name`, 51 = `Bluetooth`, 52 = `GPS`, 53 = `CDT Scan`, 55 = `APRS Send`, 56 = `Ana Aprs Info`, 57 = `GPS Roaming`, 58 = `NoiseReduc(R)`, 59 = `NoiseReduc(T)`

**row of choices 4:** 0 = `Off`, 1 = `Voltage`, 2 = `Power`, 3 = `Talk Around`, 4 = `Reverse`, 5 = `Encrypt/Scram`, 6 = `Call`, 7 = `VFO/MR`, 8 = `Scan`, 9 = `AM/FM`, 10 = `Alarm`, 11 = `Record Switch`, 12 = `Record`, 13 = `SMS`, 14 = `Dial`, 15 = `GPS Information`, 16 = `Monitor`, 17 = `Main Channel Switch`, 18 ... 23 = `Hot Key 1`, `Hot Key 2` ... `Hot Key 6`, 24 = `Work Alone`, 25 = `Nuisance Delete`, 26 = `Digital Monitor`, 27 = `Sub CH On/Off`, 28 = `Priority Zone`, 29 = `VFO Scan`, 30 = `Enhanced Sound`, 31 = `LastCall Reply`, 32 = `Channel Type Switch`, 33 = `Ranging`, 34 = `Roaming`, 35 = `Channel Ranging`, 36 = `Max Volume`, 37 = `Slot Set`, 38 = `APRS Type Switch`, 39 = `Zone Select`, 40 = `A Channel Mute`, 41 = `B Channel Mute`, 42 = `Roaming Setting`, 43 = `APRS Setting`, 44 = `Zone+`, 45 = `Zone-`, 49 = `Speaker Mode`, 50 = `Ch.Name`, 51 = `Bluetooth`, 52 = `GPS`, 53 = `CDT Scan`, 54 = `TBST Send`, 55 = `APRS Send`, 56 = `Ana Aprs Info`, 57 = `GPS Roaming`, 58 = `NoiseReduc(R)`, 59 = `NoiseReduc(T)`

**row of choices 5:** 0 = `UTC-12:00`, 1 = `UTC-11:00`, 2 = `UTC-10:00`, 3 ... 8 = `UTC-09:00`, `UTC-08:00` ... `UTC-04:00`, 9 = `UTC-03:30`, 10 = `UTC-03:00`, 11 = `UTC-02:00`, 12 = `UTC-01:00`, 13 = `UTC`, 14 = `UTC+01:00`, 15 = `UTC+02:00`, 16 = `UTC+03:00`, 17 = `UTC+03:30`, 18 = `UTC+04:00`, 19 = `UTC+04:30`, 20 = `UTC+05:00`, 21 = `UTC+05:30`, 22 = `UTC+05:45`, 23 = `UTC+06:00`, 24 = `UTC+07:00`, 25 = `UTC+08:00`, 26 = `UTC+08:30`, 27 ... 31 = `UTC+09:00`, `UTC+10:00` ... `UTC+13:00`

**row of choices 6:** 0 = `Off`, 1 = `Voltage`, 2 = `Power`, 3 = `Talk Around`, 4 = `Reverse`, 5 = `Encrypt/Scram`, 6 = `Call`, 7 = `VFO/MR`, 8 = `Scan`, 9 = `AM/FM`, 11 = `Record Switch`, 12 = `Record`, 13 = `SMS`, 14 = `Dial`, 15 = `GPS Information`, 17 = `Main Channel Switch`, 18 ... 23 = `Hot Key 1`, `Hot Key 2` ... `Hot Key 6`, 24 = `Work Alone`, 25 = `Nuisance Delete`, 26 = `Digital Monitor`, 27 = `Sub CH On/Off`, 28 = `Priority Zone`, 29 = `VFO Scan`, 30 = `Enhanced Sound`, 31 = `LastCall Reply`, 32 = `Channel Type Switch`, 33 = `Ranging`, 34 = `Roaming`, 35 = `Channel Ranging`, 36 = `Max Volume`, 37 = `Slot Set`, 38 = `APRS Type Switch`, 39 = `Zone Select`, 40 = `A Channel Mute`, 41 = `B Channel Mute`, 42 = `Roaming Setting`, 43 = `APRS Setting`, 44 = `Zone+`, 45 = `Zone-`, 48 = `Repeater`, 49 = `Speaker Mode`, 50 = `Ch.Name`, 51 = `Bluetooth`, 52 = `GPS`, 53 = `CDT Scan`, 55 = `APRS Send`, 56 = `Ana Aprs Info`, 57 = `GPS Roaming`, 58 = `NoiseReduc(R)`, 59 = `NoiseReduc(T)`; 10 = never touched, shown as `Off`

**row of choices 7:** 0 = `Off`, 1 = `Voltage`, 2 = `Power`, 3 = `Talk Around`, 4 = `Reverse`, 5 = `Encrypt/Scram`, 6 = `Call`, 7 = `VFO/MR`, 8 = `Scan`, 9 = `AM/FM`, 11 = `Record Switch`, 12 = `Record`, 13 = `SMS`, 14 = `Dial`, 15 = `GPS Information`, 17 = `Main Channel Switch`, 18 ... 23 = `Hot Key 1`, `Hot Key 2` ... `Hot Key 6`, 24 = `Work Alone`, 25 = `Nuisance Delete`, 26 = `Digital Monitor`, 27 = `Sub CH On/Off`, 28 = `Priority Zone`, 29 = `VFO Scan`, 30 = `Enhanced Sound`, 31 = `LastCall Reply`, 32 = `Channel Type Switch`, 33 = `Ranging`, 34 = `Roaming`, 35 = `Channel Ranging`, 36 = `Max Volume`, 37 = `Slot Set`, 38 = `APRS Type Switch`, 39 = `Zone Select`, 40 = `A Channel Mute`, 41 = `B Channel Mute`, 42 = `Roaming Setting`, 43 = `APRS Setting`, 44 = `Zone+`, 45 = `Zone-`, 48 = `Repeater`, 49 = `Speaker Mode`, 50 = `Ch.Name`, 51 = `Bluetooth`, 52 = `GPS`, 53 = `CDT Scan`, 55 = `APRS Send`, 56 = `Ana Aprs Info`, 57 = `GPS Roaming`, 58 = `NoiseReduc(R)`, 59 = `NoiseReduc(T)`

**row of choices 8:** 0 = `Off`, 1 = `Voltage`, 2 = `Power`, 3 = `Talk Around`, 4 = `Reverse`, 5 = `Encrypt/Scram`, 6 = `Call`, 7 = `VFO/MR`, 8 = `Scan`, 9 = `AM/FM`, 11 = `Record Switch`, 12 = `Record`, 13 = `SMS`, 14 = `Dial`, 15 = `GPS Information`, 17 = `Main Channel Switch`, 18 ... 23 = `Hot Key 1`, `Hot Key 2` ... `Hot Key 6`, 24 = `Work Alone`, 25 = `Nuisance Delete`, 26 = `Digital Monitor`, 27 = `Sub CH On/Off`, 28 = `Priority Zone`, 29 = `VFO Scan`, 30 = `Enhanced Sound`, 31 = `LastCall Reply`, 32 = `Channel Type Switch`, 33 = `Ranging`, 34 = `Roaming`, 35 = `Channel Ranging`, 36 = `Max Volume`, 37 = `Slot Set`, 38 = `APRS Type Switch`, 39 = `Zone Select`, 40 = `A Channel Mute`, 41 = `B Channel Mute`, 42 = `Roaming Setting`, 43 = `APRS Setting`, 44 = `Zone+`, 45 = `Zone-`, 48 = `Repeater`, 49 = `Speaker Mode`, 50 = `Ch.Name`, 51 = `Bluetooth`, 52 = `GPS`, 53 = `CDT Scan`, 55 = `APRS Send`, 56 = `Ana Aprs Info`, 57 = `GPS Roaming`, 58 = `NoiseReduc(R)`, 59 = `NoiseReduc(T)`; 16 = never touched, shown as `Off`

**row of choices 9:** 0 = `Off`, 1 = `Voltage`, 2 = `Power`, 3 = `Talk Around`, 4 = `Reverse`, 5 = `Encrypt/Scram`, 6 = `Call`, 7 = `VFO/MR`, 8 = `Scan`, 9 = `AM/FM`, 10 = `Alarm`, 11 = `Record Switch`, 12 = `Record`, 13 = `SMS`, 14 = `Dial`, 15 = `GPS Information`, 16 = `Monitor`, 17 = `Main Channel Switch`, 18 ... 23 = `Hot Key 1`, `Hot Key 2` ... `Hot Key 6`, 24 = `Work Alone`, 25 = `Nuisance Delete`, 26 = `Digital Monitor`, 27 = `Sub CH On/Off`, 28 = `Priority Zone`, 29 = `VFO Scan`, 30 = `Enhanced Sound`, 31 = `LastCall Reply`, 32 = `Channel Type Switch`, 33 = `Ranging`, 34 = `Roaming`, 35 = `Channel Ranging`, 36 = `Max Volume`, 37 = `Slot Set`, 38 = `APRS Type Switch`, 39 = `Zone Select`, 40 = `A Channel Mute`, 41 = `B Channel Mute`, 42 = `Roaming Setting`, 43 = `APRS Setting`, 44 = `Zone+`, 45 = `Zone-`, 48 = `Repeater`, 49 = `Speaker Mode`, 50 = `Ch.Name`, 51 = `Bluetooth`, 52 = `GPS`, 53 = `CDT Scan`, 54 = `TBST Send`, 55 = `APRS Send`, 56 = `Ana Aprs Info`, 57 = `GPS Roaming`, 58 = `NoiseReduc(R)`, 59 = `NoiseReduc(T)`

**row of choices 10:** 0 = `Off`, 1 = `Voltage`, 2 = `Power`, 3 = `Talk Around`, 4 = `Reverse`, 5 = `Encrypt/Scram`, 6 = `Call`, 7 = `VFO/MR`, 8 = `Scan`, 9 = `AM/FM`, 10 = `Alarm`, 11 = `Record Switch`, 12 = `Record`, 13 = `SMS`, 14 = `Dial`, 15 = `GPS Information`, 16 = `Monitor`, 17 = `Main Channel Switch`, 18 ... 23 = `Hot Key 1`, `Hot Key 2` ... `Hot Key 6`, 24 = `Work Alone`, 25 = `Nuisance Delete`, 26 = `Digital Monitor`, 27 = `Sub CH On/Off`, 28 = `Priority Zone`, 29 = `VFO Scan`, 30 = `Enhanced Sound`, 31 = `LastCall Reply`, 32 = `Channel Type Switch`, 33 = `Ranging`, 34 = `Roaming`, 35 = `Channel Ranging`, 36 = `Max Volume`, 37 = `Slot Set`, 38 = `APRS Type Switch`, 39 = `Zone Select`, 40 = `A Channel Mute`, 41 = `B Channel Mute`, 42 = `Roaming Setting`, 43 = `APRS Setting`, 44 = `Zone+`, 45 = `Zone-`, 46 = `exit`, 47 = `menu`, 48 = `Repeater`, 49 = `Speaker Mode`, 50 = `Ch.Name`, 51 = `Bluetooth`, 52 = `GPS`, 53 = `CDT Scan`, 54 = `TBST Send`, 55 = `APRS Send`, 56 = `Ana Aprs Info`, 57 = `GPS Roaming`, 58 = `NoiseReduc(R)`, 59 = `NoiseReduc(T)`

**row of choices 11:** 0 = `Off`, 1 = `Voltage`, 2 = `Power`, 3 = `Talk Around`, 4 = `Reverse`, 5 = `Encrypt/Scram`, 6 = `Call`, 7 = `VFO/MR`, 8 = `Scan`, 9 = `AM/FM`, 10 = `Alarm`, 11 = `Record Switch`, 12 = `Record`, 13 = `SMS`, 14 = `Dial`, 15 = `GPS Information`, 16 = `Monitor`, 17 = `Main Channel Switch`, 18 ... 23 = `Hot Key 1`, `Hot Key 2` ... `Hot Key 6`, 24 = `Work Alone`, 25 = `Nuisance Delete`, 26 = `Digital Monitor`, 27 = `Sub CH On/Off`, 28 = `Priority Zone`, 29 = `VFO Scan`, 30 = `Enhanced Sound`, 31 = `LastCall Reply`, 32 = `Channel Type Switch`, 33 = `Ranging`, 34 = `Roaming`, 35 = `Channel Ranging`, 36 = `Max Volume`, 37 = `Slot Set`, 38 = `APRS Type Switch`, 39 = `Zone Select`, 40 = `A Channel Mute`, 41 = `B Channel Mute`, 42 = `Roaming Setting`, 43 = `APRS Setting`, 44 = `Zone+`, 45 = `Zone-`, 48 = `Repeater`, 49 = `Speaker Mode`, 50 = `Ch.Name`, 51 = `Bluetooth`, 52 = `GPS`, 53 = `CDT Scan`, 55 = `APRS Send`, 56 = `Ana Aprs Info`, 57 = `GPS Roaming`, 58 = `NoiseReduc(R)`, 59 = `NoiseReduc(T)`

**row of choices 12:** 0: always `Off`; 1: n106 + 19: 0 = `62.5`, 1 = `67.0`, 2 = `69.3`, 3 = `71.9`, 4 = `74.4`, 5 = `77.0`, 6 = `79.7`, 7 = `82.5`, 8 = `85.4`, 9 = `88.5`, 10 = `91.5`, 11 = `94.8`, 12 = `97.4`, 13 = `100.0`, 14 = `103.5`, 15 = `107.2`, 16 = `110.9`, 17 = `114.8`, 18 = `118.8`, 19 = `123.0`, 20 = `127.3`, 21 = `131.8`, 22 = `136.5`, 23 = `141.3`, 24 = `146.2`, 25 = `151.4`, 26 = `156.7`, 27 = `159.8`, 28 = `162.2`, 29 = `165.5`, 30 = `167.9`, 31 = `171.3`, 32 = `173.8`, 33 = `177.3`, 34 = `179.9`, 35 = `183.5`, 36 = `186.2`, 37 = `189.9`, 38 = `192.8`, 39 = `196.6`, 40 = `199.5`, 41 = `203.5`, 42 = `206.5`, 43 = `210.7`, 44 = `218.1`, 45 = `225.7`, 46 = `229.1`, 47 = `233.6`, 48 = `241.8`, 49 = `250.3`, 50 = `254.1`; 2: n106 + 20, 2 bytes: 3 octal figures, written `DnnnI` for the number less 512 or `DnnnN`

**row of choices 13:** 0: always `Off`; 1: n106 + 23: 0 = `62.5`, 1 = `67.0`, 2 = `69.3`, 3 = `71.9`, 4 = `74.4`, 5 = `77.0`, 6 = `79.7`, 7 = `82.5`, 8 = `85.4`, 9 = `88.5`, 10 = `91.5`, 11 = `94.8`, 12 = `97.4`, 13 = `100.0`, 14 = `103.5`, 15 = `107.2`, 16 = `110.9`, 17 = `114.8`, 18 = `118.8`, 19 = `123.0`, 20 = `127.3`, 21 = `131.8`, 22 = `136.5`, 23 = `141.3`, 24 = `146.2`, 25 = `151.4`, 26 = `156.7`, 27 = `159.8`, 28 = `162.2`, 29 = `165.5`, 30 = `167.9`, 31 = `171.3`, 32 = `173.8`, 33 = `177.3`, 34 = `179.9`, 35 = `183.5`, 36 = `186.2`, 37 = `189.9`, 38 = `192.8`, 39 = `196.6`, 40 = `199.5`, 41 = `203.5`, 42 = `206.5`, 43 = `210.7`, 44 = `218.1`, 45 = `225.7`, 46 = `229.1`, 47 = `233.6`, 48 = `241.8`, 49 = `250.3`, 50 = `254.1`; 2: n106 + 24, 2 bytes: 3 octal figures, written `DnnnI` for the number less 512 or `DnnnN`

**row of choices 14:** 0: n106 + 32: 0 = `Off`, 1 = `Different CDT`, 2 = `Channel Free`, 3 = `Off`; 1: n106 + 32: 0 = `Always`, 1 = `ChannelFree`, 2 = `Different Color Code`, 3 = `Same Color Code`; 2: n106 + 32: 0 = `Off`, 1 = `Different CDT`, 2 = `Channel Free`, 3 = `Off` (codes 2, 3: no sample; taken over from the other case with the same texts for all codes that were seen here); 3: n106 + 32: 0 = `Always`, 1 = `ChannelFree`, 2 = `Different Color Code`, 3 = `Same Color Code` (codes 1, 3: no sample; taken over from the other case with the same texts for all codes that were seen here)

## Bytes that carry no value, or none sometimes

| where | list | why |
|---|---|---|
| n171 + 367, 2 bytes |  | used only if n171 + 381 is 0 or n171 + 381 is 1 |
| n105 + 4 | HotKey_HotKey | used only if n105 + 3 is 1 or n105 + 3 is 2 |
| n105 + 5 | HotKey_HotKey | used only if n105 + 3 is 2 |
| n106 + 7, 4 bytes | Channel | used only if n106 + 6 is 1 or 2 |
| n106 + 19 | Channel | used only if n106 + 18 is 1 |
| n106 + 20, 2 bytes | Channel | used only if n106 + 18 is 2 |
| n106 + 23 | Channel | used only if n106 + 22 is 1 |
| n106 + 24, 2 bytes | Channel | used only if n106 + 22 is 2 |
| n75 + 10, 4 bytes |  | the window shows only 7 figures: the last digits aren't shown |
| n75 + 18, 4 bytes |  | the window shows only 7 figures: the last digits aren't shown |
| n75 + 6, 4 bytes |  | the window shows only 7 figures: the last digits aren't shown |
| n75 + 14, 4 bytes |  | the window shows only 7 figures: the last digits aren't shown |
| the last byte of n131 | ContactTalkGroups | carries no value; with records always 00 |
| the last byte of n134 | DigitalContactList | carries no value; with records always 00 |
| text 2 of n130 | ContactTalkGroups | not shown anywhere; in the samples empty or `Unknown` |
| text 3 of n130 | ContactTalkGroups | not shown anywhere; in the samples empty |
| text 4 of n130 | ContactTalkGroups | not shown anywhere; in the samples empty |
| text 5 of n130 | ContactTalkGroups | not shown anywhere; in the samples empty |
| text 6 of n130 | ContactTalkGroups | not shown anywhere; in the samples empty |
| byte 0 of each 3 of a member in n123 | ScanList | always 0; meaning unknown |

## Bytes that differ between samples and belong to no field

| where | list | values (in how many samples) | samples |
|---|---|---|---|
| n171 + 2 |  | 1 (4093), 0 (3) | `column-aprs-filter-3`, `column-aprs-filters`, `column-aprs-none` |

All other bytes that differ between samples belong to a field, to a number of records or letters, or to the places in the table above.

## Bytes that are the same in all samples

What they are for, and whether another value is possible, is unknown.

| where | list | value |
|---|---|---|
| n34 + 0, bits 80 |  | 00 |
| n75 + 45, bits c6 |  | 00 |
| n171 + 484, bits f8 |  | 00 |
| n3 + 6, 2 bytes |  | 0000 |
| n3 + 9 |  | 00 |
| n3 + 14 |  | 01 |
| n10 + 6 |  | 0d |
| n58 + 5 |  | 00 |
| n58 + 39 |  | 00 |
| n58 + 47 |  | 00 |
| n58 + 49 |  | 00 |
| n58 + 52 |  | 00 |
| n75 + 24 |  | 00 |
| n75 + 33 |  | 00 |
| n75 + 74 |  | 00 |
| n95 + 1 |  | 00 |
| n97 + 1 |  | 00 |
| n98x + 1 |  | 00 |
| n100 + 1 |  | 00 |
| n153 + 3 |  | 00 |
| n153 + 7 |  | 00 |
| n153 + 11 |  | 00 |
| n153 + 15 |  | 00 |
| n153 + 19 |  | 00 |
| n153 + 23 |  | 00 |
| n153 + 27 |  | 00 |
| n153 + 31 |  | 00 |
| n153 + 35 |  | 00 |
| n153 + 39 |  | 00 |
| n153 + 43 |  | 00 |
| n153 + 47 |  | 00 |
| n153 + 51 |  | 00 |
| n153 + 55 |  | 00 |
| n153 + 59 |  | 00 |
| n153 + 63 |  | 00 |
| n153 + 67 |  | 00 |
| n153 + 71 |  | 00 |
| n153 + 75 |  | 00 |
| n153 + 79 |  | 00 |
| n153 + 83 |  | 00 |
| n153 + 87 |  | 00 |
| n153 + 91 |  | 00 |
| n153 + 95 |  | 00 |
| n153 + 99 |  | 00 |
| n155 + 0, 5 bytes |  | 00a040dd00 |
| n171 + 0, 2 bytes |  | 0000 |
| n171 + 3, 4 bytes |  | 00010000 |
| n171 + 36 |  | 00 |
| n171 + 40 |  | 00 |
| n171 + 44 |  | 00 |
| n171 + 48 |  | 00 |
| n171 + 52 |  | 00 |
| n171 + 56 |  | 00 |
| n171 + 60 |  | 00 |
| n171 + 64 |  | 00 |
| n171 + 73 |  | 00 |
| n171 + 330, 36 bytes |  | 000000000000000000000000000000000000000000000000000000000000000000000000 |
| n171 + 369, 2 bytes |  | 0000 |
| n171 + 419 |  | 00 |
| n171 + 442 |  | 00 |
| n171 + 452, 2 bytes |  | 0000 |
| n171 + 495 |  | 00 |
| n171 + 500 |  | 00 |
| n171 + 514, 2 bytes |  | 0000 |
| n171 + 518 |  | 00 |
| n171 + 521 |  | 00 |
| n171 + 523 |  | 00 |
| n30 + 3 | 5ToneEncode | 05 |
| n106 + 47 | Channel | 00 |
| n108 + 8, 2 bytes | Channel | 0000 |
| n108 + 27, 2 bytes | Channel | 0000 |
| n122 + 0 | ScanList | 00 |
| n122 + 13 | ScanList | 00 |
| n129 + 5, bits 0f | ContactTalkGroups | 00 |
| n132 + 5, bits 0f | DigitalContactList | 00 |
| n136 + 2 | Friend List | 00 |
| n174 + 5 | AMAir | 00 |

## Where a value can be unknown

A reader has to give these as unknown, not guess them:

- Other: Language: always, no place was found
- AM/FM: AM Work Channel: if line of list AMAir doesn't exist (but the list has others)
- AM/FM: FM Work Channel: if line of list FM doesn't exist (but the list has others)
- APRS: Report Channel 1: if line of list Channel doesn't exist (but the list has others)
- APRS: Report Channel 2: if line of list Channel doesn't exist (but the list has others)
- APRS: Report Channel 3: if line of list Channel doesn't exist (but the list has others)
- APRS: Report Channel 4: if line of list Channel doesn't exist (but the list has others)
- APRS: Report Channel 5: if line of list Channel doesn't exist (but the list has others)
- APRS: Report Channel 6: if line of list Channel doesn't exist (but the list has others)
- APRS: Report Channel 7: if line of list Channel doesn't exist (but the list has others)
- APRS: Report Channel 8: if line of list Channel doesn't exist (but the list has others)
- Alarm Setting: Analog Emergency Channel: if line of list Channel doesn't exist (but the list has others)
- Alarm Setting: Analog Emergency ID: if line of list DTMFEncode doesn't exist (but the list has others)
- Alarm Setting: Digital Emergency Channel: if line of list Channel doesn't exist (but the list has others)
- Auto repeater: Auto Repeater(UHF): if line of list AutoRepeaterOffsetFrequencys doesn't exist (but the list has others)
- Auto repeater: Auto Repeater(VHF): if line of list AutoRepeaterOffsetFrequencys doesn't exist (but the list has others)
- Auto repeater: Roaming Zone: if line of list RoamingZone doesn't exist (but the list has others)
- Other: Priority Zone A: if line of list Zone doesn't exist (but the list has others)
- Other: Priority Zone B: if line of list Zone doesn't exist (but the list has others)
- Power-on: Startup Channel A: if the zone doesn't exist or has fewer members
- Power-on: Startup Channel B: if the zone doesn't exist or has fewer members
- Power-on: Startup Zone A: if line of list Zone doesn't exist (but the list has others)
- Power-on: Startup Zone B: if line of list Zone doesn't exist (but the list has others)
- VFO Scan: VFO Scan End Freq(UHF): if the number has more than 7 figures
- VFO Scan: VFO Scan End Freq(VHF): if the number has more than 7 figures
- VFO Scan: VFO Scan Start Freq(UHF): if the number has more than 7 figures
- VFO Scan: VFO Scan Start Freq(VHF): if the number has more than 7 figures
- Work Mode: MEM Zone(A): if line of list Zone doesn't exist (but the list has others)
- Work Mode: MEM Zone(B): if line of list Zone doesn't exist (but the list has others)
- List HotKey_HotKey, column "Call Object": if line of list ContactTalkGroups doesn't exist
- List HotKey_HotKey, column "Call Object Call Type": other lines than line 1, if line 1 has something else there than an empty text
- List HotKey_HotKey, column "Call Object Call Type": if line of list ContactTalkGroups doesn't exist
- List HotKey_HotKey, column "Call Object TG/DMR ID": line k, if there is no line k in list Channel. The CPS exports something that isn't in the file: the same file was exported in different ways
- List HotKey_HotKey, column "Digi Call Type": other lines than line 1, if line 1 has something else there than an empty text or `-1`
- List HotKey_HotKey, column "Digi Call Type": if line of list ContactTalkGroups doesn't exist
- List Channel, column "Scan List": if line of list ScanList doesn't exist
- List Channel, column "Receive Group List": if line of list ReceiveGroupCallList doesn't exist
- Channel: AES Digital Encryption: if the code can mean different lines of AES Encryption Code (as its line, its number, or its place among the lines that have one)
- List Zone, column "Zone Channel Member": if line of list Channel doesn't exist
- List Zone, column "Zone Channel Member RX Frequency": if line of list Channel doesn't exist
- List Zone, column "Zone Channel Member TX Frequency": if line of list Channel doesn't exist
- List Zone, column "A Channel": if line of list Channel doesn't exist
- List Zone, column "A Channel RX Frequency": if line of list Channel doesn't exist
- List Zone, column "A Channel TX Frequency": if line of list Channel doesn't exist
- List Zone, column "": if line of list Channel doesn't exist
- List Zone, column "B Channel RX Frequency": if line of list Channel doesn't exist
- List Zone, column "B Channel TX Frequency": if line of list Channel doesn't exist
- List ScanList, column "Scan Channel Member": if line of list Channel doesn't exist
- List ScanList, column "Scan Channel Member RX Frequency": if line of list Channel doesn't exist
- List ScanList, column "Scan Channel Member TX Frequency": if line of list Channel doesn't exist
- List ScanList, column "Priority Channel 2": if line of list Channel doesn't exist
- List ScanList, column "Priority Channel 2 RX Frequency": if line of list Channel doesn't exist
- List ScanList, column "Priority Channel 2 TX Frequency": if line of list Channel doesn't exist
- Friend List: TG/DMR ID: if line of list DigitalContactList doesn't exist
- List ReceiveGroupCallList, column "Contact": if line of list ContactTalkGroups doesn't exist
- List ReceiveGroupCallList, column "Contact TG/DMR ID": if line of list ContactTalkGroups doesn't exist
- List RoamingZone, column "Roaming Channel Member": if line of list RoamingChannel doesn't exist
- Every field: if its code isn't in the table given for it.


## What depends on other parts

- The size in n2 depends on the whole file.
- A reference holds a line number, not a name: a name that is changed in one list shows in all that point there. What is shown for a reference to a line that doesn't exist is given with the reference; where nothing is said there, it is unknown.
- Bytes that hold the number of letters of a text: n21 + 3 for n22, n35 + 1 for n36, n125 + 1 for n126, n3 + 17 for n9, n24 + 0 for n25, n27 + 0 for n28, n38 + 0 for n39, n40 + 0 for n41, n42 + 0 for n43, n44 + 0 for n45.
- Meanings that depend on another field say so ("depends on").
- There is no checksum: samples that differ in one setting differ in the bytes of this setting only.

## How to tell a damaged file

Refuse the file if one of these doesn't hold:

- the letters at the beginning, behind the size and at the end stand there
- the size in the file fits the file
- reading part by part ends exactly at the end of the file
- the frequency mode is one of the table
- the numbers of the records go up and none is there twice
- a list with its size is filled exactly by its records
- the bytes with a number of letters fit their texts
- texts hold no control characters

A changed byte that breaks none of these can't be told from a wanted change; a reader then gives another value. A code that isn't in the tables above has to be given as unknown, and a changed constant to be reported.
