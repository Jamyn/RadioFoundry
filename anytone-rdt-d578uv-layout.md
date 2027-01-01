<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 The RadioFoundry Authors -->

# How the CPS of the AnyTone AT-D578UV writes a .rdt file

Written by `anytone-rdt-d578uv-analyse.py` from the open samples, together with `anytone-rdt-d578uv-layout.json`, which holds the same. AnyTone AT-D578UV CPS, .rdt.

The samples `random-*` and `edited-*` are the first set of `anytone-rdt-d578uv-deviations.md`, section 17: they were held back until the fourth layout was tried on them, and are open samples since then, used here like all others. The same holds for `fresh-*`, the second set, and `third-*`, the third set (section 29). The samples `tick-*` (section 21) were made to find out when the box Talk Around(Simplex) shows its tick.

## How to read this

The file is a row of parts without gaps. Many parts have a length that depends on the content, so there are no fixed positions in the file: a reader goes through it part by part from the left. The parts have the names n1, n2 ... in the order of the file; a part inside a list or an optional part has a name of its own. `n58 + 23` is byte 23 of part n58, counted from 0.

- Numbers are unsigned, with the low byte first, if nothing else is said. Bits are given as a hexadecimal mask of the byte.
- Texts are in code page 1252 (`cp1252`), but the packed texts have letters of 7 bits.
- "Line" is the line number that the CPS shows, counted from 1.
- "Code 3 ... 9 = `a`, `b` ... `c`" means even steps.
- **sure**: shown by samples that differ from each other in just this. **likely**: the samples show it, but one thing is taken over from another field or not settled; the text says what. **unknown**: not settled.
- "Judged by": what shows the right value of a field. `export`: the CSV export. `window`: what the window shows, since there is no export of it. `as typed`: neither shows it.

Of the 552 fields of windows 548 are sure, 3 are likely, 1 are unknown. The columns of the exports are counted by themselves: of 342 337 are sure, 2 are likely, 3 are unknown. A field or column that is sure can still be unknown in some files: "Where a value can be unknown" names each condition.

**What a window shows** means here: what it shows when it has just been opened, before any key or click. The CPS can change a box while the focus moves through the window, although nothing is typed: with two different frequencies the tick of Talk Around(Simplex) goes when the focus leaves one of the three frequency boxes (`anytone-rdt-d578uv-tick.md`; pictures `tick-*-look-*-3`). The file and the export keep the value until OK is pressed. Many older pictures were taken after one or two Tabs. Where only such pictures show that a box has something else than the file, the value is unknown, unless the record says that the box never looked otherwise.

## Model, frequency mode, version of the CPS

- The file begins with the letters `V1053`, and ends with them. Behind the size stand the letters `D578UV`, then `V111`. They are the same in all samples of every build, for both models that the CPS offers. So the file **doesn't tell** the version of the CPS or whether the model was D578UV or D578UVII; what the letters mean is unknown.
- The size of the file less 14 stands in n2 + 0, 4 bytes.
- The frequency mode is in n3 + 8 (14 modes in the samples, for example `fresh-random-06`, `fresh-random-12`, `fresh-random-18`):

| code | mode | range shown |
|---|---|---|
| 0 | Commercial Europe Mode:00000 | `UHF{400 - 480 MHz} VHF{136 - 174 MHz}` |
| 1 | Commercial US Mode:000001 | `UHF{400 - 480 MHz} VHF{136 - 174 MHz}` |
| 2 | Mode:000002 | `UHF{430 - 440 MHz} VHF{144 - 146 MHz}` |
| 3 | Amateur Europe Mode:000003 | `UHF{Rx(400 - 480 MHz) Tx(430 - 440 MHz)} VHF{Rx(136 - 174 MHz) Tx(144 - 146 MHz)}` |
| 4 | Band4 Mode:000004 | `UHF{434 - 438 MHz}`, CR LF, `VHF{144 - 146 MHz}` |
| 5 | Band5 Mode:000005 | `UHF{434 - 447 MHz}`, CR LF, `VHF{144 - 146 MHz}` |
| 7 | Amateur US Mode:000007 | `UHF{Rx(400 - 480 MHz) Tx(420 - 450 MHz)} VHF{Rx(136 - 174 MHz) VHF Tx(144 - 148 MHz)}` |
| 8 | Commercial Mode:000008 | `UHF{400 - 470 MHz} VHF{136 - 174 MHz}` |
| 10 | Amateur Australia / Canada Mode:000010 | `UHF{Rx(400 - 480 MHz) Tx(430 - 450 MHz)} VHF{Rx(136 - 174 MHz) Tx(144 - 148 MHz)}` |
| 11 | Band11 Mode:000011 | `UHF{400 - 520 MHz} VHF{136 - 174 MHz}` |
| 13 | Commercial Mode:000013 | `UHF{Rx(400 - 480 MHz) Tx(403 - 470 MHz)} VHF{136 - 174 MHz}` |
| 16 | Amateur Thailand Mode:000016 | `UHF{430 - 440 MHz} VHF{144 - 147 MHz}` |
| 17 | Commercial Thailand Mode:000017 | `UHF{Rx(430 - 440 MHz) Tx(Off)} VHF{136 - 174 MHz}` |
| 18 | Band19 Mode:000018 | `UHF{Rx(400 - 480 MHz) Tx(420 - 450 MHz)}  MHF{Rx(220 - 225 MHz) Tx(222 - 225 MHz)} VHF{Rx(136 - 174 MHz) Tx(144 - 148MHz)}` |

**Builds.** The files of the other builds of the CPS were compared byte by byte with those of the main build that have the same name (`opened-by-...`: the build opened a file of the main build and saved it again; it is compared with the file as it was before):

| folder of the bundle | files that are the same | files that differ |
|---|---|---|
| control | 359 | none |
| opened-by-control | 780 | `text-contact-Name-empty` (2 bytes) |
| opened-by-second | 780 | `text-contact-Name-empty` (2 bytes) |
| second | 1491 | none |

Where one differs, it is only in the byte behind a list without records, which carries no value (see n80 and n83). So the build doesn't change the file. 1556 files with the same content were exported by two builds: the exports are the same, but for column 7 ("Call Object TG/DMR ID") of HotKey_HotKey.

## The parts of the file in their order

| part | kind | content |
|---|---|---|
| n1 | fixed | 5 bytes |
| n2 | fixed | 4 bytes |
| n3 | fixed | 19 bytes |
| n4 | text | a text of at most 7 letters; a shorter one is closed by a byte 0, one of 7 letters is not. 5Tone Setting: Self ID. n3 + 17 holds its number of letters |
| n5 | fixed | 11 bytes |
| n6 | list | list 5Tone information: one byte with the number of records, then the records |
|     n7 | fixed | 4 bytes |
|     n8 | text | a text, closed by a byte 0. n7 + 3 holds its number of letters |
|     n9 | text | a text, closed by a byte 0; the longest in the samples has 7 letters, so it isn't known whether a longer one may stand without its 0 |
| n10 | switch | one byte: 0 = nothing follows, else the parts inside follow |
|     n11 | text | a text, closed by a byte 0. 5Tone Setting: BOT Encode ID. n10 + 0 holds its number of letters |
|     n12 | fixed | 2 bytes |
| n13 | switch | one byte: 0 = nothing follows, else the parts inside follow |
|     n14 | text | a text, closed by a byte 0. 5Tone Setting: EOT Encode ID. n13 + 0 holds its number of letters |
|     n15 | fixed | 2 bytes |
| n16 | list | list 5ToneEncode: one byte with the number of records, then the records |
|     n17 | fixed | 5 bytes |
|     n18 | text | a text of at most 40 letters; a shorter one is closed by a byte 0, one of 40 letters is not. n17 + 3 holds its number of letters |
|     n19 | text | a text of at most 8 letters; a shorter one is closed by a byte 0, one of 8 letters is not |
| n20 | fixed | 2 bytes |
| n21 | list | list DTMFEncode: one byte with the number of records, then the records |
|     n22 | fixed | 2 bytes |
|     n23 | text | a text, closed by a byte 0. n22 + 1 holds its number of letters |
| n24 | switch | one byte: 0 = nothing follows, else the parts inside follow |
|     n25 | text | a text of at most 16 letters; a shorter one is closed by a byte 0, one of 16 letters is not. DTMF Setting: PTT ID Starting(BOT). n24 + 0 holds its number of letters |
| n26 | switch | one byte: 0 = nothing follows, else the parts inside follow |
|     n27 | text | a text of at most 16 letters; a shorter one is closed by a byte 0, one of 16 letters is not. DTMF Setting: PTT ID Ending(EOT). n26 + 0 holds its number of letters |
| n28 | switch | one byte: 0 = nothing follows, else the parts inside follow |
|     n29 | text | a text, closed by a byte 0; the longest in the samples has 14 letters, so it isn't known whether a longer one may stand without its 0. DTMF Setting: Remotely Kill. n28 + 0 holds its number of letters |
| n30 | switch | one byte: 0 = nothing follows, else the parts inside follow |
|     n31 | text | a text, closed by a byte 0; the longest in the samples has 14 letters, so it isn't known whether a longer one may stand without its 0. DTMF Setting: Remotely Stun. n30 + 0 holds its number of letters |
| n32 | fixed | 6 bytes |
| n33 | text | a text of 3 letters, without a byte 0 behind it. No sample has a shorter one: whether that would be closed by a byte 0 or filled up is unknown. DTMF Setting: DTMF Self ID |
| n34 | fixed | 12 bytes |
| n35 | list | list 2ToneEncode: one byte with the number of records, then the records |
|     n36 | fixed | 5 bytes |
|     n37 | text | a text of at most 8 letters; a shorter one is closed by a byte 0, one of 8 letters is not |
| n38 | fixed | 61 bytes |
| n39 | text | a text of at most 14 letters; a shorter one is closed by a byte 0, one of 14 letters is not. Power-on: Power-on Display, line 1 |
| n40 | text | a text of at most 8 letters; a shorter one is closed by a byte 0, one of 8 letters is not. Power-on: Power-on Password Char |
| n41 | fixed | 9 bytes |
| n42 | text | a text of at most 14 letters; a shorter one is closed by a byte 0, one of 14 letters is not. Power-on: Power-on Display, line 2 |
| n43 | fixed | 75 bytes |
| n44 | switch | one byte: 0 = nothing follows, else the parts inside follow |
|     n45 | fixed | 2 bytes |
| n46 | switch | one byte: 0 = nothing follows, else the parts inside follow |
|     n47 | fixed | 2 bytes |
| n48 | switch | one byte: 0 = nothing follows, else the parts inside follow |
|     n49 | fixed | 2 bytes |
| n50 | switch | one byte: 0 = nothing follows, else the parts inside follow |
|     n51 | fixed | 2 bytes |
| n52 | list | list HotKey_State: one byte with the number of records, then the records |
|     n53 | fixed | 1 byte |
|     n54 | text | a text of at most 32 letters; a shorter one is closed by a byte 0, one of 32 letters is not |
| n55 | list | list HotKey_HotKey: one byte with the number of records, then the records |
|     n56 | fixed | 8 bytes |
| n57 | list | list Channel: 2 bytes with the number of records, then the records |
|     n58 | fixed | 48 bytes |
|     n59 | text | a text of at most 16 letters; a shorter one is closed by a byte 0, one of 16 letters is not |
|     n60 | fixed | 32 bytes |
| n61 | list | list RadioIDList: one byte with the number of records, then the records |
|     n62 | fixed | 4 bytes |
|     n63 | text | a text of at most 26 letters; a shorter one is closed by a byte 0, one of 26 letters is not |
| n64 | list | list Zone: one byte with the number of records, then the records |
|     n65 | fixed | 1 byte |
|     n66 | members | one byte with the number of members, then 2 bytes for each |
|     n67 | fixed | 4 bytes |
|     n68 | text | a text of at most 16 letters; a shorter one is closed by a byte 0, one of 16 letters is not |
| n69 | one for each record | for each record of list Zone, in the same order |
|     n70 | fixed | 1 byte |
| n71 | list | list ScanList: one byte with the number of records, then the records |
|     n72 | fixed | 1 byte |
|     n73 | text | a text of at most 16 letters; a shorter one is closed by a byte 0, one of 16 letters is not |
|     n74 | fixed | 14 bytes |
|     n75 | members | one byte with the number of members, then 3 bytes for each |
| n76 | list | list AnalogAddressBook: one byte with the number of records, then the records |
|     n77 | fixed | 2 bytes |
|     n78 | text | a text without a closing 0; its number of letters is in n77 + 1 |
|     n79 | text | a text of at most 15 letters; a shorter one is closed by a byte 0, one of 15 letters is not |
| n80 | list with its size | list ContactTalkGroups: 3 bytes with the size in bytes of all that follows of this list, then the records, then one more byte, which counts in the size and carries no value (with records 00; without records it was left over from before: 01) |
|     n81 | fixed | 6 bytes |
|     n82 | packed texts | 6 texts of letters of 7 bits, one directly behind the other, each closed by a letter 0; the lowest bits of a byte come first; the last byte is filled up with bits 0 |
| n83 | list with its size | list DigitalContactList: 4 bytes with the size in bytes of all that follows of this list, then the records, then one more byte, which counts in the size and carries no value (with records 00; without records it was left over from before: 00, 01, 05, 0f, 10, 12, 19, 1b, 21, 29, 2b, 37, 3b, 3f, 45, 4b, 4c, 51, 54, 5b, 62, 65, 67, 71, 7c, 80, 87, 8a, 90, 91, 95, 9a, a4, a6, a8, b0, b1, b4, b6, b7, bb, bc, c8, c9, cb, d1, d4, d6, da, df, e1, e3, eb, ed, f0, f5, fa, fb, fc, fd, fe, ff) |
|     n84 | fixed | 6 bytes |
|     n85 | packed texts | 6 texts of letters of 7 bits, one directly behind the other, each closed by a letter 0; the lowest bits of a byte come first; the last byte is filled up with bits 0 |
| n86 | list | list Friend List: 2 bytes with the number of records, then the records |
|     n87 | fixed | 3 bytes |
| n88 | list | list PrefabricatedSMS: one byte with the number of records, then the records |
|     n89 | fixed | 1 byte |
|     n90 | text | a text, closed by a byte 0; the longest in the samples has 100 letters, so it isn't known whether a longer one may stand without its 0 |
| n91 | list | list FM: one byte with the number of records, then the records |
|     n92 | fixed | 4 bytes |
| n93 | list | list ReceiveGroupCallList: one byte with the number of records, then the records |
|     n94 | fixed | 1 byte |
|     n95 | text | a text, closed by a byte 0; the longest in the samples has 16 letters, so it isn't known whether a longer one may stand without its 0 |
|     n96 | members | one byte with the number of members, then 2 bytes for each |
| n97 | list | list Encryption Code: one byte with the number of records, then the records |
|     n98 | fixed | 5 bytes |
| n99 | list | list AutoRepeaterOffsetFrequencys: one byte with the number of records, then the records |
|     n100 | fixed | 4 bytes |
| n101 | list | list 2Tone decode: one byte with the number of records, then the records |
|     n102 | fixed | 6 bytes |
|     n103 | text | a text, closed by a byte 0; the longest in the samples has 7 letters, so it isn't known whether a longer one may stand without its 0 |
| n104 | fixed | 100 bytes |
| n105 | text | a text of at most 32 letters; a shorter one is closed by a byte 0, one of 32 letters is not. GPS/Ranging: GPS Template Text |
| n106 | fixed | 22 bytes |
| n107 | text | a text of at most 6 letters; a shorter one is closed by a byte 0, one of 6 letters is not. APRS: TOCALL |
| n108 | fixed | 1 byte |
| n109 | text | a text of at most 6 letters; a shorter one is closed by a byte 0, one of 6 letters is not. APRS: Your Call Sign |
| n110 | fixed | 1 byte |
| n111 | text | a text of at most 20 letters; a shorter one is closed by a byte 0, one of 20 letters is not. APRS: Digipeater Path |
| n112 | fixed | 2 bytes |
| n113 | text | a text of at most 60 letters; a shorter one is closed by a byte 0, one of 60 letters is not. APRS: Enter Your Sending Text |
| n114 | fixed | 2 bytes |
| n115 | list | list RoamingChannel: 2 bytes with the number of records, then the records |
|     n116 | fixed | 12 bytes |
|     n117 | text | a text of at most 16 letters; a shorter one is closed by a byte 0, one of 16 letters is not |
| n118 | list | list RoamingZone: 2 bytes with the number of records, then the records |
|     n119 | fixed | 2 bytes |
|     n120 | text | a text of at most 16 letters; a shorter one is closed by a byte 0, one of 16 letters is not |
|     n121 | members | one byte with the number of members, then 1 byte for each |
| n122 | fixed | 17354 bytes |
| n123 | list | list AMAir: one byte with the number of records, then the records |
|     n124 | fixed | 6 bytes |
| n125 | one for each record | for each record of list AMAir, in the same order |
|     n126 | fixed | 16 bytes |
| n127 | fixed | 3194 bytes |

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
| 17 |  | number of letters of the text n4 |
| 18 |  | 5Tone Setting: Time Of Decode Tone[ms] |

### n5 (11 bytes)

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

### n7 (in each record of 5Tone information, 4 bytes)

| byte | bits | what |
|---|---|---|
| 0 |  | number of the line |
| 1 |  | 5Tone Setting: Information Function Name; 5Tone Setting: Information Function Option |
| 2 |  | 5Tone Setting: Information Decoding Response |
| 3 |  | number of letters of the text n8 |

### n12 (2 bytes)

| byte | bits | what |
|---|---|---|
| 0 |  | 5Tone Setting: BOT Standard |
| 1 |  | 5Tone Setting: BOT Time Of Tone[ms] |

### n15 (2 bytes)

| byte | bits | what |
|---|---|---|
| 0 |  | 5Tone Setting: EOT Standard |
| 1 |  | 5Tone Setting: EOT Time Of Tone[ms] |

### n17 (in each record of 5ToneEncode, 5 bytes)

| byte | bits | what |
|---|---|---|
| 0 ... 1 |  | number of the line |
| 2 |  | export column "Encode Standard" |
| 3 |  | number of letters of the text n18 |
| 4 |  | export column "Time Of Encode Tone[ms]" |

### n20 (2 bytes)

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

### n22 (in each record of DTMFEncode, 2 bytes)

| byte | bits | what |
|---|---|---|
| 0 |  | number of the line, less 1: 0 in the file is line 1, 1 is line 2 |
| 1 |  | number of letters of the text n23 |

### n32 (6 bytes)

| byte | bits | what |
|---|---|---|
| 0 |  | DTMF Setting: DTMF Interval Character |
| 1 |  | DTMF Setting: Group Code |
| 2 |  | DTMF Setting: Decoding Response |
| 3 |  | DTMF Setting: Pretime[ms] |
| 4 |  | DTMF Setting: First Digit Time[ms] |
| 5 |  | DTMF Setting: Auto Reset Time[s] |

### n34 (12 bytes)

| byte | bits | what |
|---|---|---|
| 0 |  | DTMF Setting: Side Tone |
| 1 |  | DTMF Setting: Time-Lapse After Encode[ms] |
| 2 |  | DTMF Setting: PTT ID Pause Time[s] |
| 3 |  | DTMF Setting: DTMF Transmitting Time |
| 4 |  | DTMF Setting: PTT ID |
| 5 |  | DTMF Setting: D Code Pause |
| 6 |  | 2Tone Setting: 1st Tone Duration[s] |
| 7 |  | 2Tone Setting: 2nd Tone Duration[s] |
| 8 |  | 2Tone Setting: Long Tone Duration[s] |
| 9 |  | 2Tone Setting: Gap Time[ms] |
| 10 |  | 2Tone Setting: Auto Reset Time[s] |
| 11 |  | 2Tone Setting: Side Tone |

### n36 (in each record of 2ToneEncode, 5 bytes)

| byte | bits | what |
|---|---|---|
| 0 |  | number of the line |
| 1 ... 2 |  | export column "1st Tone Frequency[Hz]" |
| 3 ... 4 |  | export column "2nd Tone Frequency[Hz]" |

### n38 (61 bytes)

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

### n41 (9 bytes)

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

### n43 (75 bytes)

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
| 49 |  | Alarm Setting: Analog ENI Type Select; Alarm Setting: Analog Emergency ID |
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

### n45 (2 bytes)

| byte | bits | what |
|---|---|---|
| 0 |  | table HotKey_QuickCall, line 1: Call ID |
| 1 |  | constant 00 in all samples, meaning unknown |

### n47 (2 bytes)

| byte | bits | what |
|---|---|---|
| 0 |  | table HotKey_QuickCall, line 2: Call ID |
| 1 |  | constant 00 in all samples, meaning unknown |

### n49 (2 bytes)

| byte | bits | what |
|---|---|---|
| 0 |  | table HotKey_QuickCall, line 3: Call ID |
| 1 |  | constant 00 in all samples, meaning unknown |

### n51 (2 bytes)

| byte | bits | what |
|---|---|---|
| 0 |  | table HotKey_QuickCall, line 4: Call ID |
| 1 |  | constant 00 in all samples, meaning unknown |

### n53 (in each record of HotKey_State, 1 byte)

| byte | bits | what |
|---|---|---|
| 0 |  | number of the line, less 1: 0 in the file is line 1, 1 is line 2 |

### n56 (in each record of HotKey_HotKey, 8 bytes)

| byte | bits | what |
|---|---|---|
| 0 |  | number of the line, less 1: 0 in the file is line 1, 1 is line 2 |
| 1 |  | export column "Mode" |
| 2 |  | export column "Menu" |
| 3 |  | Hot Key: Digi Call Type |
| 4 ... 5 |  | Hot Key: Digi Call Type |
| 4 |  | export column "Call Object" |
| 6 |  | Hot Key: Digi Call Type; Hot Key: Content |
| 7 |  | Hot Key: Content |

### n58 (in each record of Channel, 48 bytes)

| byte | bits | what |
|---|---|---|
| 0 ... 1 |  | number of the line, less 1: 0 in the file is line 1, 1 is line 2 |
| 2 ... 5 |  | Channel: Receive Frequency |
| 6 |  | export column "Transmit Frequency" |
| 7 ... 10 |  | export column "Transmit Frequency" |
| 11 |  | Channel: Band Width; Channel: Channel Type; Channel: Optional Signal; Channel: Squelch Mode; Channel: Talk Around(Simplex) |
| 12 |  | Channel: Transmit Power |
| 13 |  | Channel: Band Width |
| 14 |  | Channel: Reverse; Channel: Squelch Mode; Channel: Talk Around(Simplex) |
| 15 |  | Channel: PTT Prohibit |
| 16 |  | Channel: Call Confirmation |
| 17 |  | Channel: Talk Around(Simplex) |
| 18 |  | Channel: CTCSS/DCS Decode; Channel: Squelch Mode |
| 19 |  | export column "CTCSS/DCS Decode" |
| 20 ... 21 |  | export column "CTCSS/DCS Decode" |
| 22 |  | Channel: CTCSS/DCS Encode; Channel: Squelch Mode |
| 23 |  | export column "CTCSS/DCS Encode" |
| 24 ... 25 |  | export column "CTCSS/DCS Encode" |
| 26 ... 27 |  | Channel: Custom CTCSS |
| 28 ... 29 |  | export column "Contact"; export column "Contact Call Type"; export column "Contact TG/DMR ID" |
| 30 |  | Channel: Radio ID |
| 31 |  | Channel: PTT ID |
| 32 |  | export column "Busy Lock/TX Permit" |
| 33 |  | Channel: Squelch Mode |
| 34 |  | export column "Scan List" |
| 35 |  | export column "Receive Group List" |
| 36 |  | Channel: Optional Signal; Channel: Squelch Mode |
| 37 |  | Channel: 2Tone ID |
| 38 |  | Channel: 5Tone ID |
| 39 |  | Channel: DTMF ID |
| 40 |  | Channel: Color Code |
| 41 |  | Channel: Slot |
| 42 |  | export column "TDMA" |
| 43 |  | Channel: TDMA Adaptive |
| 44 |  | Channel: APRS RX |
| 45 |  | Channel: AES Digital Encryption |
| 46 |  | Channel: Work Alone |
| 47 |  | constant 00 in all samples, meaning unknown |

### n60 (in each record of Channel, 32 bytes)

| byte | bits | what |
|---|---|---|
| 0 |  | Channel: 2TONE Decode |
| 1 |  | Channel: Ranging |
| 2 |  | Channel: Color Code; Channel: DMR MODE; Channel: Talk Around(Simplex) |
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
| 17 |  | Channel: Color Code; Channel: DMR MODE; Channel: Talk Around(Simplex) |
| 18 |  | Channel: Digital Encryption |
| 19 |  | Channel: Multiple key |
| 20 |  | Channel: Random key |
| 21 |  | Channel: SMS Forbid |
| 22 |  | Channel: DataACK Disable |
| 23 |  | Channel: R5toneBot |
| 24 |  | Channel: R5ToneEot |
| 25 |  | Channel: Auto Scan |
| 26 |  | Channel: Send Talker Alias |
| 27 ... 28 |  | constant 0000 in all samples, meaning unknown |
| 29 |  | Channel: Analog APRS Report Freq |
| 30 |  | Channel: ARC4 Encryption Code |
| 31 |  | Channel: Extend Encryption Type |

### n62 (in each record of RadioIDList, 4 bytes)

| byte | bits | what |
|---|---|---|
| 0 |  | number of the line, less 1: 0 in the file is line 1, 1 is line 2 |
| 1 ... 3 |  | Radio ID List: Radio ID |

### n65 (in each record of Zone, 1 byte)

| byte | bits | what |
|---|---|---|
| 0 |  | number of the line, less 1: 0 in the file is line 1, 1 is line 2 |

### n67 (in each record of Zone, 4 bytes)

| byte | bits | what |
|---|---|---|
| 0 ... 1 |  | Zone: A Channel |
| 2 ... 3 |  | Zone: B Channel |

### n70 (in each record of Zone, behind it, 1 byte)

| byte | bits | what |
|---|---|---|
| 0 |  | Zone: Zone Hide |

### n72 (in each record of ScanList, 1 byte)

| byte | bits | what |
|---|---|---|
| 0 |  | number of the line, less 1: 0 in the file is line 1, 1 is line 2 |

### n74 (in each record of ScanList, 14 bytes)

| byte | bits | what |
|---|---|---|
| 0 |  | constant 00 in all samples, meaning unknown |
| 1 |  | Scan List: Priority Channel Select |
| 2 ... 3 |  | Scan List: Priority Channel 1 |
| 4 ... 5 |  | Scan List: Priority Channel 2 |
| 6 |  | export column "Revert Channel" |
| 7 |  | Scan List: Look Back Time A[s] |
| 8 |  | Scan List: Look Back Time B[s] |
| 9 |  | Scan List: Dropout Delay Time[s] |
| 10 |  | Scan List: Dwell Time[s] |
| 11 |  | Scan List: Digi Group Hold Times |
| 12 |  | Scan List: Digi Pri Hold Times |
| 13 |  | constant 00 in all samples, meaning unknown |

### n77 (in each record of AnalogAddressBook, 2 bytes)

| byte | bits | what |
|---|---|---|
| 0 |  | number of the line, less 1: 0 in the file is line 1, 1 is line 2 |
| 1 |  | number of letters of the text n78 |

### n81 (in each record of ContactTalkGroups, 6 bytes)

| byte | bits | what |
|---|---|---|
| 0 ... 2 |  | Hot Key: Digi Call Type; Contact/Talk Groups: Call Alert; Contact/Talk Groups: Call Type; Contact/Talk Groups: TG/DMR ID; Digital Contact List 1: Call Alert; Digital Contact List 1: Call Type; Digital Contact List 1: TG/DMR ID |
| 3 ... 4 |  | number of the line |
| 5 | 0f | constant 00 in all samples, meaning unknown |
| 5 | 30 | Hot Key: Digi Call Type; Contact/Talk Groups: Call Alert; Contact/Talk Groups: Call Type; Contact/Talk Groups: TG/DMR ID; Digital Contact List 1: Call Alert; Digital Contact List 1: Call Type; Digital Contact List 1: TG/DMR ID |
| 5 | c0 | Contact/Talk Groups: Call Alert |

### n84 (in each record of DigitalContactList, 6 bytes)

| byte | bits | what |
|---|---|---|
| 0 ... 2 |  | Digital Contact List 1: Call Alert; Digital Contact List 1: Call Type; Digital Contact List 1: TG/DMR ID |
| 3 ... 4 |  | number of the line |
| 5 | 07 | the highest bits of the number of the line |
| 5 | 08 | constant 00 in all samples, meaning unknown |
| 5 | 30 | Digital Contact List 1: Call Alert; Digital Contact List 1: Call Type; Digital Contact List 1: TG/DMR ID |
| 5 | c0 | Digital Contact List 1: Call Alert |

### n87 (in each record of Friend List, 3 bytes)

| byte | bits | what |
|---|---|---|
| 0 ... 2 |  | Digital Contact List 1: Call Alert; Friend List: TG/DMR ID |

### n89 (in each record of PrefabricatedSMS, 1 byte)

| byte | bits | what |
|---|---|---|
| 0 |  | number of the line, less 1: 0 in the file is line 1, 1 is line 2 |

### n92 (in each record of FM, 4 bytes)

| byte | bits | what |
|---|---|---|
| 0 |  | number of the line, less 1: 0 in the file is line 1, 1 is line 2 |
| 1 |  | FM: Scan |
| 2 ... 3 |  | FM: Frequency[MHz] |

### n94 (in each record of ReceiveGroupCallList, 1 byte)

| byte | bits | what |
|---|---|---|
| 0 |  | number of the line, less 1: 0 in the file is line 1, 1 is line 2 |

### n98 (in each record of Encryption Code, 5 bytes)

| byte | bits | what |
|---|---|---|
| 0 |  | number of the line, less 1: 0 in the file is line 1, 1 is line 2 |
| 1 ... 2 |  | Encryption Code: Encryption Id |
| 3 ... 4 |  | Encryption Code: Encryption Key |

### n100 (in each record of AutoRepeaterOffsetFrequencys, 4 bytes)

| byte | bits | what |
|---|---|---|
| 0 |  | number of the line, less 1: 0 in the file is line 1, 1 is line 2 |
| 1 ... 3 |  | Auto Repeater Offset Frequencys: Offset Frequency[MHz] |

### n102 (in each record of 2Tone decode, 6 bytes)

| byte | bits | what |
|---|---|---|
| 0 |  | number of the line, less 1: 0 in the file is line 1, 1 is line 2 |
| 1 ... 2 |  | 2Tone decode: 1st Tone Frequency[Hz] |
| 3 ... 4 |  | 2Tone decode: 2nd Tone Frequency[Hz] |
| 5 |  | 2Tone decode: Response |

### n104 (100 bytes)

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

### n106 (22 bytes)

| byte | bits | what |
|---|---|---|
| 0 |  | constant 00 in all samples, meaning unknown |
| 1 ... 4 |  | export column "Transmission Frequency [MHz]" of APRS |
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

### n108 (1 byte)

| byte | bits | what |
|---|---|---|
| 0 |  | APRS: TOCALL SSID |

### n110 (1 byte)

| byte | bits | what |
|---|---|---|
| 0 |  | APRS: Your SSID |

### n112 (2 bytes)

| byte | bits | what |
|---|---|---|
| 0 |  | APRS: APRS Symbol Table |
| 1 |  | APRS: APRS Map Icon |

### n114 (2 bytes)

| byte | bits | what |
|---|---|---|
| 0 |  | APRS: Transmit Power |
| 1 |  | APRS: Prewave Time[ms] |

### n116 (in each record of RoamingChannel, 12 bytes)

| byte | bits | what |
|---|---|---|
| 0 ... 1 |  | number of the line, less 1: 0 in the file is line 1, 1 is line 2 |
| 2 ... 5 |  | Roaming Channel: Receive Frequency |
| 6 ... 9 |  | Roaming Channel: Transmit Frequency |
| 10 |  | Roaming Channel: Color Code |
| 11 |  | Roaming Channel: Slot |

### n119 (in each record of RoamingZone, 2 bytes)

| byte | bits | what |
|---|---|---|
| 0 ... 1 |  | number of the line, less 1: 0 in the file is line 1, 1 is line 2 |

### n122 (17354 bytes)

| byte | bits | what |
|---|---|---|
| 0 ... 1 |  | constant 0000 in all samples, meaning unknown |
| 2 |  | UNKNOWN: differs between samples (1 in 4452, 0 in 150) |
| 3 |  | export column "Call Type" of APRS |
| 4 ... 6 |  | export column "APRS TG" of APRS |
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
| 457 |  | GPS/Ranging: Distance Unit; table GPSRoaming, line 1: Radius (next line: + 12) |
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
| 524 ... 587 |  | Channel: AES Digital Encryption; table AES Encryption Code, line 1: Encryption Key (next line: + 66) |
| 588 |  | table AES Encryption Code, line 1: Encryption Id (next line: + 66) |
| 589 |  | table AES Encryption Code, line 1: Encryption Key (next line: + 66) |

### n124 (in each record of AMAir, 6 bytes)

| byte | bits | what |
|---|---|---|
| 0 |  | number of the line, less 1: 0 in the file is line 1, 1 is line 2 |
| 1 |  | AM Air: Scan |
| 2 ... 4 |  | AM Air: Frequency[MHz] |
| 5 |  | constant 00 in all samples, meaning unknown |

### n126 (in each record of AMAir, behind it, 16 bytes)

nothing known

### n127 (3194 bytes)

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
| 385 ... 394 |  | Channel: ARC4 Encryption Code; table ARC4 Encryption Code, line 1: Encryption ID (next line: + 11) |
| 3189 ... 3193 |  | always the letters `V1053` |

## Fields of the windows that are there once

### 2Tone Setting

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| 1st Tone Duration[s] | n34 + 6: 5 ... 100 = `0.5`, `0.6` ... `10.0` | sure | window | 96 | `single-2tone-1st_Tone_Duration_s-a`, `single-2tone-1st_Tone_Duration_s-b`, `edited-05`, ... 343 different files in all |
| 2nd Tone Duration[s] | n34 + 7: 5 ... 100 = `0.5`, `0.6` ... `10.0` | sure | window | 96 | `single-2tone-2nd_Tone_Duration_s-a`, `single-2tone-2nd_Tone_Duration_s-b`, `edited-05`, ... 343 different files in all |
| Auto Reset Time[s] | n34 + 10: 0 ... 250 = `0`, `1` ... `250` | sure | window | 251 | `single-2tone-Auto_Reset_Time_s-a`, `single-2tone-Auto_Reset_Time_s-b`, `edited-05`, ... 343 different files in all |
| Gap Time[ms] | n34 + 9: 0 ... 20 = `0`, `100` ... `2000` | sure | window | 21 | `single-2tone-Gap_Time_ms-a`, `single-2tone-Gap_Time_ms-b`, `edited-05`, ... 138 different files in all |
| Long Tone Duration[s] | n34 + 8: 5 ... 100 = `0.5`, `0.6` ... `10.0` | sure | window | 96 | `single-2tone-Long_Tone_Duration_s-a`, `single-2tone-Long_Tone_Duration_s-b`, `edited-05`, ... 343 different files in all |
| Side Tone | n34 + 11: 1 = ticked, 0 = not ticked | sure | window | 2 | `single-2tone-Side_Tone-a`, `edited-05`, `single-2tone-Side_Tone-b`, ... 87 different files in all |

### 5Tone Setting

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| 5TONE Dec Units 1 | n20 + 0, bits 01: 1 = ticked, 0 = not ticked | sure | window | 2 | `single-5tone-5TONE_Dec_Units_1-a`, `fresh-edited-10`, `single-5tone-5TONE_Dec_Units_1-b`, ... 91 different files in all |
| 5TONE Dec Units 2 | n20 + 0, bits 02: 2 = ticked, 0 = not ticked | sure | window | 2 | `single-5tone-5TONE_Dec_Units_2-a`, `edited-06`, `single-5tone-5TONE_Dec_Units_2-b`, ... 91 different files in all |
| 5TONE Dec Units 3 | n20 + 0, bits 04: 4 = ticked, 0 = not ticked | sure | window | 2 | `single-5tone-5TONE_Dec_Units_3-a`, `edited-05`, `single-5tone-5TONE_Dec_Units_3-b`, ... 91 different files in all |
| 5TONE Dec Units 4 | n20 + 0, bits 08: 8 = ticked, 0 = not ticked | sure | window | 2 | `single-5tone-5TONE_Dec_Units_4-a`, `edited-05`, `single-5tone-5TONE_Dec_Units_4-b`, ... 91 different files in all |
| 5TONE Dec Units 5 | n20 + 0, bits 10: 16 = ticked, 0 = not ticked | sure | window | 2 | `single-5tone-5TONE_Dec_Units_5-a`, `edited-05`, `single-5tone-5TONE_Dec_Units_5-b`, ... 91 different files in all |
| 5TONE Dec Units 6 | n20 + 0, bits 20: 32 = ticked, 0 = not ticked | sure | window | 2 | `single-5tone-5TONE_Dec_Units_6-a`, `fresh-edited-10`, `single-5tone-5TONE_Dec_Units_6-b`, ... 91 different files in all |
| 5TONE Dec Units 7 | n20 + 0, bits 40: 64 = ticked, 0 = not ticked | sure | window | 2 | `single-5tone-5TONE_Dec_Units_7-a`, `fresh-edited-10`, `single-5tone-5TONE_Dec_Units_7-b`, ... 91 different files in all |
| Auto Reset Time[s] | n5 + 3: 0 ... 250 = `0`, `1` ... `250` | sure | window | 251 | `single-5tone-Auto_Reset_Time_s-a`, `single-5tone-Auto_Reset_Time_s-b`, `fresh-edited-10`, ... 597 different files in all |
| BOT Encode ID | the text n11 | sure | window | 52 | `single-5tone-BOT_Encode_ID-a`, `single-5tone-BOT_Encode_ID-b`, `edited-06`, ... 372 different files in all |
| BOT Standard | n12 + 0: 0 = `ZVEI1`, 1 = `ZVEI2`, 2 = `ZVEI3`, 3 = `PZVEI`, 4 = `DZVEI`, 5 = `PDZVEI`, 6 = `CCIR1`, 7 = `CCIR2`, 8 = `PCCIR`, 9 = `EEA`, 10 = `EURO SIGNAL`, 11 = `NATEL`, 12 = `MODAT`, 13 = `CCITT`, 14 = `EIA` | sure | window | 15 | `single-5tone-BOT_Standard-a`, `single-5tone-BOT_Standard-b`, `edited-05`, ... 106 different files in all |
| BOT Time Of Tone[ms] | n12 + 1: 30 ... 100 = `30`, `31` ... `100`; 0 = never touched, shown as `70` | sure | window | 71 | `single-5tone-BOT_Time_Of_Tone_ms-a`, `single-5tone-BOT_Time_Of_Tone_ms-b`, `edited-05`, ... 347 different files in all |
| Decode Standard | n3 + 16: 0 = `ZVEI1`, 1 = `ZVEI2`, 2 = `ZVEI3`, 3 = `PZVEI`, 4 = `DZVEI`, 5 = `PDZVEI`, 6 = `CCIR1`, 7 = `CCIR2`, 8 = `PCCIR`, 9 = `EEA`, 10 = `EURO SIGNAL`, 11 = `NATEL`, 12 = `MODAT`, 13 = `CCITT`, 14 = `EIA` | sure | window | 15 | `single-5tone-Decode_Standard-a`, `single-5tone-Decode_Standard-b`, `edited-05`, ... 142 different files in all |
| Decode Time[ms] | n5 + 9: 0 ... 200 = `0`, `10` ... `2000` | sure | window | 201 | `single-5tone-Decode_Time_ms-a`, `single-5tone-Decode_Time_ms-b`, `edited-05`, ... 347 different files in all |
| Decoding Response | n3 + 15: 0 = `None`, 1 = `Beep Tone`, 2 = `Beep Tone & Respond` | sure | window | 3 | `single-5tone-Decoding_Response-a`, `single-5tone-Decoding_Response-b`, `edited-05`, ... 142 different files in all |
| Disp AnyId | n20 + 1: 1 = ticked, 0 = not ticked | sure | window | 2 | `single-5tone-Disp_AnyId-a`, `edited-05`, `single-5tone-Disp_AnyId-b`, ... 91 different files in all |
| EOT Encode ID | the text n14 | sure | window | 48 | `single-5tone-EOT_Encode_ID-a`, `single-5tone-EOT_Encode_ID-b`, `edited-05`, ... 372 different files in all |
| EOT Standard | n15 + 0: 0 = `ZVEI1`, 1 = `ZVEI2`, 2 = `ZVEI3`, 3 = `PZVEI`, 4 = `DZVEI`, 5 = `PDZVEI`, 6 = `CCIR1`, 7 = `CCIR2`, 8 = `PCCIR`, 9 = `EEA`, 10 = `EURO SIGNAL`, 11 = `NATEL`, 12 = `MODAT`, 13 = `CCITT`, 14 = `EIA` | sure | window | 15 | `single-5tone-EOT_Standard-a`, `single-5tone-EOT_Standard-b`, `edited-05`, ... 106 different files in all |
| EOT Time Of Tone[ms] | n15 + 1: 30 ... 100 = `30`, `31` ... `100`; 0 = never touched, shown as `70` | sure | window | 71 | `single-5tone-EOT_Time_Of_Tone_ms-a`, `single-5tone-EOT_Time_Of_Tone_ms-b`, `edited-05`, ... 347 different files in all |
| First Tone Length After Stop[ms] | n5 + 10: 0 ... 250 = `0`, `10` ... `2500` | sure | window | 251 | `single-5tone-First_Tone_Length_After_Stop_ms-a`, `single-5tone-First_Tone_Length_After_Stop_ms-b`, `edited-05`, ... 349 different files in all |
| First Tone Length[ms] | n5 + 4: 1 ... 255 = `10`, `20` ... `2550` | sure | window | 255 | `single-5tone-First_Tone_Length_ms-a`, `single-5tone-First_Tone_Length_ms-b`, `edited-05`, ... 347 different files in all |
| PTT ID Pause Time[s] | n5 + 2: 0 = `Off`, 5 ... 75 = `5`, `6` ... `75` | sure | window | 72 | `single-5tone-PTT_ID_Pause_Time_s-a`, `single-5tone-PTT_ID_Pause_Time_s-b`, `edited-05`, ... 338 different files in all |
| Pretime[ms] | n5 + 0: 1 ... 255 = `10`, `20` ... `2550` | sure | window | 255 | `single-5tone-Pretime_ms-a`, `single-5tone-Pretime_ms-b`, `edited-05`, ... 347 different files in all |
| Self ID | the text n4 | sure | window | 94 | `single-5tone-Self_ID-a`, `single-5tone-Self_ID-b`, `edited-05`, ... 96 different files in all |
| Side Tone | n5 + 5: 1 = ticked, 0 = not ticked | sure | window | 2 | `single-5tone-Side_Tone-a`, `edited-05`, `single-5tone-Side_Tone-b`, ... 91 different files in all |
| Stop Code | n5 + 7: 0 = `Off`, 11 = `B`, 12 = `C`, 13 = `D`, 15 = `F` | sure | window | 5 | `single-5tone-Stop_Code-a`, `single-5tone-Stop_Code-b`, `single-5tone-Stop_Time_Length_ms-a`, ... 384 different files in all |
| Stop Time Length[ms] | n5 + 8: 0 ... 255 = `0`, `10` ... `2550` | sure | window | 256 | `single-5tone-Stop_Time_Length_ms-a`, `single-5tone-Stop_Time_Length_ms-b`, `edited-05`, ... 324 different files in all |
| Time Of Decode Tone[ms] | n3 + 18: 30 ... 100 = `30`, `31` ... `100` | sure | window | 71 | `single-5tone-Time_Of_Decode_Tone_ms-a`, `single-5tone-Time_Of_Decode_Tone_ms-b`, `edited-05`, ... 347 different files in all |
| Time-Lapse After Encode[ms] | n5 + 1: 1 ... 255 = `10`, `20` ... `2550` | sure | window | 255 | `single-5tone-Time_Lapse_After_Encode_ms-a`, `single-5tone-Time_Lapse_After_Encode_ms-b`, `edited-06`, ... 347 different files in all |

### AM/FM

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| AM VFO/MEM | n122 + 480: 0 = `MEM`, 1 = `VFO` | sure | window | 2 | `single-AM_FM-AM_VFO_MEM-a`, `random-04`, `edited-07`, ... 48 different files in all |
| AM Work Channel | n122 + 481: the number of a line of list AMAir, less 1: 0 in the file is line 1, 1 is line 2; shown is the number of the line; a line that doesn't exist, while the list has others: the first line that is there, **but only for** a line that is missing behind the last one. For a line that is missing between two others it is **unknown**: no picture shows this box then (pictures: a line that is missing behind the last one: `asked5-1-c2-2-first-004`, `asked5-1-e1-2-first-002`); line 1 is always there, also without a record | sure | window | 20 | `single-AM_FM-AM_Work_Channel-a`, `single-AM_FM-AM_Work_Channel-b`, `random-04`, ... 28 different files in all |
| AM/FM Function | n38 + 45: 0 = `Off`, 1 = `FM`, 2 = `AM(A)`, 3 = `AM(B)` | sure | window | 4 | `single-AM_FM-AM_FM_Function-a`, `single-AM_FM-AM_FM_Function-b`, `edited-07`, ... 212 different files in all |
| Am SqLevel | n122 + 483: 0 = `Off`, 1 ... 5 = `1`, `2` ... `5` | sure | window | 6 | `single-AM_FM-Am_SqLevel-a`, `single-AM_FM-Am_SqLevel-b`, `edited-07`, ... 49 different files in all |
| AmOffset | n122 + 482: 0 = `Positive`, 1 = `Negative` | sure | window | 2 | `single-AM_FM-AmOffset-a`, `edited-07`, `fresh-random-14`, ... 46 different files in all |
| FM Monitor | n38 + 53: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-AM_FM-FM_Monitor-a`, `fresh-edited-04`, `fresh-edited-09`, ... 56 different files in all |
| FM VFO/MEM | n38 + 42: 0 = `MEM`, 1 = `VFO` | sure | window | 2 | `single-AM_FM-FM_VFO_MEM-a`, `fresh-edited-09`, `fresh-edited-04`, ... 66 different files in all |
| FM Work Channel | n38 + 41: the number of a line of list FM, less 1: 0 in the file is line 1, 1 is line 2; shown is the number of the line; a line that doesn't exist, while the list has others: the first line that is there, **but only for** a line that is missing in front of the first one and a line that is missing behind the last one and a line that is missing between two others (pictures: a line that is missing in front of the first one: `asked4-a7-a-first-002`, `asked4-a7-b-first-002`, `asked5-1-a1-first-002` and others, 5 pictures of 5 samples; a line that is missing behind the last one: `asked5-1-c1-first-002`, `asked5-1-c2-2-first-004`; a line that is missing between two others: `asked5-1-b1-first-002`, `asked5-1-b2-first-004`, `asked5-1-e1-2-first-002`); if there is no line to choose at all: an empty box (pictures: `asked4-a7-c-first-002`, `asked5-1-d1-first-002`, `asked5-1-d2-2-first-004`) | sure | window | 29 | `single-AM_FM-FM_Work_Channel-a`, `single-AM_FM-FM_Work_Channel-b`, `fresh-edited-09`, ... 37 different files in all |

### APRS

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| APRS Auto TX Interval[s] | n106 + 11: 0 = `Off`, 1 ... 255 = `60`, `75` ... `3870` | sure | export, column "APRS Auto TX Interval[s]" (other words than the window) | 256 | `single-aprs-APRS_Auto_TX_Interval_s-a`, `single-aprs-APRS_Auto_TX_Interval_s-b`, `edited-09`, ... 344 different files in all |
| APRS Map Icon | n112 + 1: one letter | sure | export, column "APRS Map Icon" | 13 | `single-aprs-APRS_Map_Icon-a`, `single-aprs-APRS_Map_Icon-b`, `asked4-a15-a`, ... 96 different files in all |
| APRS Symbol Table | n112 + 0: one letter | sure | export, column "APRS Symbol Table" | 20 | `single-aprs-APRS_Symbol_Table-a`, `single-aprs-APRS_Symbol_Table-b`, `asked4-a15-a`, ... 94 different files in all |
| APRS TG 1 | n122 + 33, 3 bytes: number | sure | export, column "Aprs Tg1" | 90 | `single-aprs-APRS_TG_1-a`, `single-aprs-APRS_TG_1-b`, `edited-09`, ... 90 different files in all |
| APRS TG 2 | n122 + 37, 3 bytes: number | sure | export, column "Aprs Tg2" | 90 | `single-aprs-APRS_TG_2-a`, `single-aprs-APRS_TG_2-b`, `edited-09`, ... 90 different files in all |
| APRS TG 3 | n122 + 41, 3 bytes: number | sure | export, column "Aprs Tg3" | 90 | `single-aprs-APRS_TG_3-a`, `single-aprs-APRS_TG_3-b`, `edited-09`, ... 90 different files in all |
| APRS TG 4 | n122 + 45, 3 bytes: number | sure | export, column "Aprs Tg4" | 90 | `single-aprs-APRS_TG_4-a`, `single-aprs-APRS_TG_4-b`, `edited-09`, ... 90 different files in all |
| APRS TG 5 | n122 + 49, 3 bytes: number | sure | export, column "Aprs Tg5" | 90 | `single-aprs-APRS_TG_5-a`, `single-aprs-APRS_TG_5-b`, `edited-09`, ... 90 different files in all |
| APRS TG 6 | n122 + 53, 3 bytes: number | sure | export, column "Aprs Tg6" | 90 | `single-aprs-APRS_TG_6-a`, `single-aprs-APRS_TG_6-b`, `edited-09`, ... 90 different files in all |
| APRS TG 7 | n122 + 57, 3 bytes: number | sure | export, column "Aprs Tg7" | 90 | `single-aprs-APRS_TG_7-a`, `single-aprs-APRS_TG_7-b`, `edited-09`, ... 90 different files in all |
| APRS TG 8 | n122 + 61, 3 bytes: number | sure | export, column "Aprs Tg8" | 90 | `single-aprs-APRS_TG_8-a`, `single-aprs-APRS_TG_8-b`, `edited-09`, ... 90 different files in all |
| APRS TX Tone | n106 + 12: 0 = `Off`, 1 = `On` | sure | export, column "APRS TX Tone" (other words than the window) | 2 | `single-aprs-APRS_TX_Tone-a`, `edited-09`, `single-aprs-APRS_TX_Tone-b`, ... 139 different files in all |
| Ana AprsTx | n122 + 380: 0 = `Narrow`, 1 = `Wide` | sure | window | 2 | `single-aprs-Ana_AprsTx-a`, `edited-09`, `single-aprs-Ana_AprsTx-b`, ... 139 different files in all |
| Aprs Alt Data | depends on n122 + 381 (APRS: Aprs Alt Data unit): 0: n122 + 367, 2 bytes: number; 1: n122 + 367, 2 bytes: number x 381/1250, rounded (a foot is 0.3048 m); unknown where another number comes out if a half is rounded up or down or the factor is calculated with fewer decimals (0.304799990 to 0.304803706; the samples allow 0.3047876 to 0.3048151) | sure | window | 97 | `single-aprs-Aprs_Alt_Data-a`, `single-aprs-Aprs_Alt_Data-b`, `edited-09`, ... 101 different files in all |
| Aprs Alt Data unit | n122 + 381: 0 = `Feet`, 1 = `Meter` | sure | window | 2 | `single-aprs-Aprs_Alt_Data_unit-a`, `edited-10`, `single-aprs-Aprs_Alt_Data_unit-b`, ... 154 different files in all |
| AprsDisTime | n122 + 366: 0 ... 12 = `3S`, `4S` ... `15S`, 13 = `Infinity` | sure | window | 14 | `single-aprs-AprsDisTime-a`, `single-aprs-AprsDisTime-b`, `edited-09`, ... 137 different files in all |
| CTCSS | n106 + 7: see row of choices 1 | sure | export, column "CTCSS" (other words than the window) | 51 | `single-aprs-CTCSS-a`, `single-aprs-CTCSS-b`, `edited-09`, ... 141 different files in all |
| Call Type 1 | n122 + 65: 0 = `Private Call`, 1 = `Group Call`, 2 = `All Call` | sure | export, column "Call Type1" (other words than the window) | 3 | `single-aprs-Call_Type_1-a`, `single-aprs-Call_Type_1-b`, `fresh-random-05`, ... 139 different files in all |
| Call Type 2 | n122 + 66: 0 = `Private Call`, 1 = `Group Call`, 2 = `All Call` | sure | export, column "Call Type2" (other words than the window) | 3 | `single-aprs-Call_Type_2-a`, `single-aprs-Call_Type_2-b`, `edited-12`, ... 139 different files in all |
| Call Type 3 | n122 + 67: 0 = `Private Call`, 1 = `Group Call`, 2 = `All Call` | sure | export, column "Call Type3" (other words than the window) | 3 | `single-aprs-Call_Type_3-a`, `single-aprs-Call_Type_3-b`, `fresh-random-01`, ... 139 different files in all |
| Call Type 4 | n122 + 68: 0 = `Private Call`, 1 = `Group Call`, 2 = `All Call` | sure | export, column "Call Type4" (other words than the window) | 3 | `single-aprs-Call_Type_4-a`, `single-aprs-Call_Type_4-b`, `edited-12`, ... 139 different files in all |
| Call Type 5 | n122 + 69: 0 = `Private Call`, 1 = `Group Call`, 2 = `All Call` | sure | export, column "Call Type5" (other words than the window) | 3 | `single-aprs-Call_Type_5-a`, `single-aprs-Call_Type_5-b`, `edited-10`, ... 139 different files in all |
| Call Type 6 | n122 + 70: 0 = `Private Call`, 1 = `Group Call`, 2 = `All Call` | sure | export, column "Call Type6" (other words than the window) | 3 | `single-aprs-Call_Type_6-a`, `single-aprs-Call_Type_6-b`, `fresh-random-02`, ... 139 different files in all |
| Call Type 7 | n122 + 71: 0 = `Private Call`, 1 = `Group Call`, 2 = `All Call` | sure | export, column "Call Type7" (other words than the window) | 3 | `single-aprs-Call_Type_7-a`, `single-aprs-Call_Type_7-b`, `edited-10`, ... 139 different files in all |
| Call Type 8 | n122 + 72: 0 = `Private Call`, 1 = `Group Call`, 2 = `All Call` | sure | export, column "Call Type8" (other words than the window) | 3 | `single-aprs-Call_Type_8-a`, `single-aprs-Call_Type_8-b`, `edited-09`, ... 139 different files in all |
| DCS | n106 + 8, 2 bytes: see row of choices 2 | sure | export, column "DCS" (other words than the window) | 512 | `single-aprs-DCS-a`, `single-aprs-DCS-b`, `edited-09`, ... 600 different files in all |
| Digipeater Path | the text n111 | sure | export, column "Digipeater Path" | 97 | `single-aprs-Digipeater_Path-a`, `single-aprs-Digipeater_Path-b`, `edited-09`, ... 97 different files in all |
| East or West Hemisphere | n106 + 21: 0 = `E`, 1 = `W` | sure | export, column "East or West Hemisphere" (other words than the window) | 2 | `single-aprs-East_or_West_Hemisphere-a`, `edited-09`, `single-aprs-East_or_West_Hemisphere-b`, ... 80 different files in all |
| Enter Your Sending Text | the text n113 | sure | export, column "Enter Your Sending Text" | 97 | `single-aprs-Enter_Your_Sending_Text-a`, `single-aprs-Enter_Your_Sending_Text-b`, `edited-09`, ... 97 different files in all |
| Fixed Location Beacon | n106 + 13: 0 = `Off`, 1 = `On` | sure | export, column "Fixed Location Beacon" (other words than the window) | 2 | `single-aprs-East_or_West_Hemisphere-a`, `fresh-random-12`, `single-aprs-East_or_West_Hemisphere-b`, ... 152 different files in all |
| ITEM | n122 + 374: 1 = ticked, 0 = not ticked | sure | export, column "ITEM" | 2 | `single-aprs-ITEM-a`, `edited-09`, `single-aprs-ITEM-b`, ... 88 different files in all |
| Latitude | n106 + 14: whole degrees d, n106 + 15: whole minutes m, n106 + 16: hundredths of a minute h; shown is d + (m + h/100)/60 with 5 decimals | sure | export, column "LatiDegree" and "LatiMinInt" and "LatiMinMark" (other words than the window) | 72 | `single-aprs-Latitude-a`, `single-aprs-Latitude-b`, `edited-09`, ... 72 different files in all |
| Longitude | n106 + 18: whole degrees d, n106 + 19: whole minutes m, n106 + 20: hundredths of a minute h; shown is d + (m + h/100)/60 with 5 decimals | sure | export, column "LongtiDegree" and "LongtiMinInt" and "LongtiMinMark" (other words than the window) | 72 | `single-aprs-Longitude-a`, `single-aprs-Longitude-b`, `edited-09`, ... 72 different files in all |
| MESSAGE | n122 + 375: 1 = ticked, 0 = not ticked | sure | export, column "MESSAGE" | 2 | `single-aprs-MESSAGE-a`, `edited-09`, `single-aprs-MESSAGE-b`, ... 88 different files in all |
| MIC-E | n122 + 372: 1 = ticked, 0 = not ticked | sure | export, column "MIC-E" | 2 | `single-aprs-MIC_E-a`, `fresh-edited-12`, `single-aprs-MIC_E-b`, ... 88 different files in all |
| Manual TX Interval[s] | n106 + 10: 0 ... 255 = `0`, `1` ... `255` | sure | export, column "Manual TX Interval[s]" | 256 | `single-aprs-Manual_TX_Interval_s-a`, `single-aprs-Manual_TX_Interval_s-b`, `edited-09`, ... 344 different files in all |
| NMEA REPORT | n122 + 377: 1 = ticked, 0 = not ticked | sure | export, column "NMEA REPORT" | 2 | `single-aprs-NMEA_REPORT-a`, `edited-09`, `single-aprs-NMEA_REPORT-b`, ... 88 different files in all |
| North or South | n106 + 17: 0 = `N`, 1 = `S` | sure | export, column "North or South" (other words than the window) | 2 | `single-aprs-North_or_South-a`, `edited-09`, `single-aprs-North_or_South-b`, ... 80 different files in all |
| OBJECT | n122 + 373: 1 = ticked, 0 = not ticked | sure | export, column "OBJECT" | 2 | `single-aprs-OBJECT-a`, `edited-09`, `single-aprs-OBJECT-b`, ... 88 different files in all |
| OTHER | n122 + 379: 1 = ticked, 0 = not ticked | sure | export, column "OTHER" | 2 | `single-aprs-OTHER-a`, `edited-09`, `single-aprs-OTHER-b`, ... 88 different files in all |
| PASS ALL | n122 + 414: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-aprs-PASS_ALL-a`, `edited-12`, `single-aprs-PASS_ALL-b`, ... 139 different files in all |
| POSITION | n122 + 371: 1 = ticked, 0 = not ticked | sure | export, column "POSITION" | 2 | `single-aprs-POSITION-a`, `edited-10`, `single-aprs-POSITION-b`, ... 88 different files in all |
| Prewave Time[ms] | n114 + 1: 0 ... 255 = `0`, `10` ... `2550` | sure | export, column "Prewave Time[ms]" | 256 | `single-aprs-Prewave_Time_ms-a`, `single-aprs-Prewave_Time_ms-b`, `edited-09`, ... 344 different files in all |
| Repeater Activation Delay[ms] | n122 + 32: 0 = `Off`, 1 ... 10 = `100`, `200` ... `1000` | sure | export, column "Repeater Activation Delay[ms]" (other words than the window) | 11 | `single-aprs-Repeater_Activation_Delay_ms-a`, `single-aprs-Repeater_Activation_Delay_ms-b`, `edited-09`, ... 139 different files in all |
| Report Channel 1 | n122 + 7, 2 bytes: the number of a line of list Channel; 0 = `Current Channel`; shown is column "Channel Name" of that line; offered are only lines whose Channel Type begins with `D`, lines 4001 and 4002 by their type like the others; a line that doesn't exist or isn't offered: `Current Channel`, **but only for** a line that doesn't exist in front of the first one and a line that exists but isn't offered in front of the first one and a line that doesn't exist between two others and a line that exists but isn't offered between two others. For a line that doesn't exist behind the last one or a line that exists but isn't offered behind the last one it is **unknown**: no picture shows this box then (pictures: a line that doesn't exist in front of the first one: `asked5-1-d2-1-first-011`; a line that exists but isn't offered in front of the first one: `asked5-2-a-first-001`, `asked5-2-g-first-001`; a line that doesn't exist between two others: `asked5-1-b1-first-011`, `asked5-1-c2-1-first-011`, `edited-12-8` and others, 10 pictures of 10 samples; a line that exists but isn't offered between two others: `asked5-2-b-first-002`, `asked5-2-d-first-002`, `asked5-2-f-first-002` and others, 6 pictures of 6 samples); if there is no line to choose at all: **unknown**, no picture shows it | sure | window | 90 | `single-aprs-Report_Channel_1-a`, `single-aprs-Report_Channel_1-b`, `asked5-2-a`, ... 96 different files in all |
| Report Channel 2 | n122 + 9, 2 bytes: the number of a line of list Channel; 0 = `Current Channel`; shown is column "Channel Name" of that line; offered are only lines whose Channel Type begins with `D`, lines 4001 and 4002 by their type like the others; a line that doesn't exist or isn't offered: `Current Channel`, **but only for** a line that doesn't exist in front of the first one and a line that exists but isn't offered in front of the first one and a line that exists but isn't offered behind the last one and a line that doesn't exist between two others and a line that exists but isn't offered between two others. For a line that doesn't exist behind the last one it is **unknown**: no picture shows this box then (pictures: a line that doesn't exist in front of the first one: `asked5-1-d2-1-first-011`; a line that exists but isn't offered in front of the first one: `asked5-2-a-first-001`, `asked5-2-g-first-001`; a line that exists but isn't offered behind the last one: `wanted-08-e-82`; a line that doesn't exist between two others: `asked5-1-b1-first-011`, `asked5-1-c1-first-011`, `asked5-1-e1-1-first-011` and others, 7 pictures of 7 samples; a line that exists but isn't offered between two others: `asked5-2-b-first-002`, `asked5-2-d-first-002`, `asked5-2-f-first-002` and others, 6 pictures of 6 samples); if there is no line to choose at all: **unknown**, no picture shows it | sure | window | 92 | `single-aprs-Report_Channel_2-a`, `single-aprs-Report_Channel_2-b`, `asked5-2-a`, ... 96 different files in all |
| Report Channel 3 | n122 + 11, 2 bytes: the number of a line of list Channel; 0 = `Current Channel`; shown is column "Channel Name" of that line; offered are only lines whose Channel Type begins with `D`, lines 4001 and 4002 by their type like the others; a line that doesn't exist or isn't offered: `Current Channel`, **but only for** a line that doesn't exist in front of the first one and a line that exists but isn't offered in front of the first one and a line that doesn't exist between two others and a line that exists but isn't offered between two others. For a line that doesn't exist behind the last one or a line that exists but isn't offered behind the last one it is **unknown**: no picture shows this box then (pictures: a line that doesn't exist in front of the first one: `asked5-1-d2-1-first-011`; a line that exists but isn't offered in front of the first one: `asked5-2-a-first-001`, `asked5-2-g-first-001`; a line that doesn't exist between two others: `asked5-1-b1-first-011`, `asked5-1-c1-first-011`, `asked5-1-e1-1-first-011` and others, 8 pictures of 8 samples; a line that exists but isn't offered between two others: `asked5-2-b-first-002`, `asked5-2-c-first-001`, `asked5-2-d-first-002` and others, 5 pictures of 5 samples); if there is no line to choose at all: **unknown**, no picture shows it | sure | window | 92 | `single-aprs-Report_Channel_3-a`, `single-aprs-Report_Channel_3-b`, `asked5-2-a`, ... 96 different files in all |
| Report Channel 4 | n122 + 13, 2 bytes: the number of a line of list Channel; 0 = `Current Channel`; shown is column "Channel Name" of that line; offered are only lines whose Channel Type begins with `D`, lines 4001 and 4002 by their type like the others; a line that doesn't exist or isn't offered: `Current Channel`, **but only for** a line that doesn't exist in front of the first one and a line that exists but isn't offered in front of the first one and a line that doesn't exist between two others and a line that exists but isn't offered between two others. For a line that doesn't exist behind the last one or a line that exists but isn't offered behind the last one it is **unknown**: no picture shows this box then (pictures: a line that doesn't exist in front of the first one: `asked5-1-d2-1-first-011`; a line that exists but isn't offered in front of the first one: `asked5-2-a-first-001`, `asked5-2-g-first-001`; a line that doesn't exist between two others: `asked5-1-b1-first-011`, `asked5-1-c1-first-011`, `asked5-1-e1-1-first-011` and others, 8 pictures of 8 samples; a line that exists but isn't offered between two others: `asked5-2-b-first-002`, `asked5-2-c-first-001`, `asked5-2-d-first-002` and others, 5 pictures of 5 samples); if there is no line to choose at all: **unknown**, no picture shows it | sure | window | 90 | `single-aprs-Report_Channel_4-a`, `single-aprs-Report_Channel_4-b`, `asked5-2-a`, ... 95 different files in all |
| Report Channel 5 | n122 + 15, 2 bytes: the number of a line of list Channel; 0 = `Current Channel`; shown is column "Channel Name" of that line; offered are only lines whose Channel Type begins with `D`, lines 4001 and 4002 by their type like the others; a line that doesn't exist or isn't offered: `Current Channel`, **but only for** a line that doesn't exist in front of the first one and a line that exists but isn't offered in front of the first one and a line that doesn't exist between two others and a line that exists but isn't offered between two others. For a line that doesn't exist behind the last one or a line that exists but isn't offered behind the last one it is **unknown**: no picture shows this box then (pictures: a line that doesn't exist in front of the first one: `asked5-1-d2-1-first-011`; a line that exists but isn't offered in front of the first one: `asked5-2-a-first-001`, `asked5-2-g-first-001`; a line that doesn't exist between two others: `asked5-1-b1-first-011`, `asked5-1-c2-1-first-011`, `edited-12-8` and others, 11 pictures of 11 samples; a line that exists but isn't offered between two others: `asked5-2-b-first-002`, `asked5-2-c-first-001`, `asked5-2-d-first-002` and others, 5 pictures of 5 samples); if there is no line to choose at all: **unknown**, no picture shows it | sure | window | 91 | `single-aprs-Report_Channel_5-a`, `single-aprs-Report_Channel_5-b`, `asked5-2-a`, ... 96 different files in all |
| Report Channel 6 | n122 + 17, 2 bytes: the number of a line of list Channel; 0 = `Current Channel`; shown is column "Channel Name" of that line; offered are only lines whose Channel Type begins with `D`, lines 4001 and 4002 by their type like the others; a line that doesn't exist or isn't offered: `Current Channel`, **but only for** a line that doesn't exist in front of the first one and a line that exists but isn't offered in front of the first one and a line that doesn't exist between two others and a line that exists but isn't offered between two others. For a line that doesn't exist behind the last one or a line that exists but isn't offered behind the last one it is **unknown**: no picture shows this box then (pictures: a line that doesn't exist in front of the first one: `asked5-1-d2-1-first-011`; a line that exists but isn't offered in front of the first one: `asked5-2-a-first-001`, `asked5-2-g-first-001`; a line that doesn't exist between two others: `asked5-1-b1-first-011`, `asked5-1-c1-first-011`, `asked5-1-e1-1-first-011` and others, 8 pictures of 8 samples; a line that exists but isn't offered between two others: `asked5-2-b-first-002`, `asked5-2-c-first-001`, `asked5-2-d-first-002` and others, 5 pictures of 5 samples); if there is no line to choose at all: **unknown**, no picture shows it | sure | window | 91 | `single-aprs-Report_Channel_6-a`, `single-aprs-Report_Channel_6-b`, `asked5-2-a`, ... 95 different files in all |
| Report Channel 7 | n122 + 19, 2 bytes: the number of a line of list Channel; 0 = `Current Channel`; shown is column "Channel Name" of that line; offered are only lines whose Channel Type begins with `D`, lines 4001 and 4002 by their type like the others; a line that doesn't exist or isn't offered: `Current Channel`, **but only for** a line that doesn't exist in front of the first one and a line that exists but isn't offered in front of the first one and a line that doesn't exist between two others and a line that exists but isn't offered between two others. For a line that doesn't exist behind the last one or a line that exists but isn't offered behind the last one it is **unknown**: no picture shows this box then (pictures: a line that doesn't exist in front of the first one: `asked5-1-d2-1-first-011`; a line that exists but isn't offered in front of the first one: `asked5-2-a-first-001`, `asked5-2-g-first-001`; a line that doesn't exist between two others: `asked5-1-b1-first-011`, `edited-12-8`; a line that exists but isn't offered between two others: `asked5-2-b-first-002`, `asked5-2-d-first-002`, `asked5-2-f-first-002` and others, 6 pictures of 6 samples); if there is no line to choose at all: **unknown**, no picture shows it | sure | window | 91 | `single-aprs-Report_Channel_7-a`, `single-aprs-Report_Channel_7-b`, `asked5-2-a`, ... 96 different files in all |
| Report Channel 8 | n122 + 21, 2 bytes: the number of a line of list Channel; 0 = `Current Channel`; shown is column "Channel Name" of that line; offered are only lines whose Channel Type begins with `D`, lines 4001 and 4002 by their type like the others; a line that doesn't exist or isn't offered: `Current Channel`, **but only for** a line that doesn't exist in front of the first one and a line that exists but isn't offered in front of the first one and a line that doesn't exist between two others and a line that exists but isn't offered between two others. For a line that doesn't exist behind the last one or a line that exists but isn't offered behind the last one it is **unknown**: no picture shows this box then (pictures: a line that doesn't exist in front of the first one: `asked5-1-d2-1-first-011`; a line that exists but isn't offered in front of the first one: `asked5-2-a-first-001`, `asked5-2-g-first-001`; a line that doesn't exist between two others: `asked5-1-b1-first-011`, `edited-12-8`, `wanted-08-c-81` and others, 4 pictures of 4 samples; a line that exists but isn't offered between two others: `asked5-2-b-first-002`, `asked5-2-c-first-001`, `asked5-2-d-first-002` and others, 5 pictures of 5 samples); if there is no line to choose at all: **unknown**, no picture shows it | sure | window | 90 | `single-aprs-Report_Channel_8-a`, `single-aprs-Report_Channel_8-b`, `asked5-2-a`, ... 95 different files in all |
| Report Slot 1 | n122 + 24: 0 = `Channel Slot`, 1 = `Slot1`, 2 = `Slot2` | sure | export, column "slot1" (other words than the window) | 3 | `single-aprs-Report_Slot_1-a`, `single-aprs-Report_Slot_1-b`, `edited-12`, ... 139 different files in all |
| Report Slot 2 | n122 + 25: 0 = `Channel Slot`, 1 = `Slot1`, 2 = `Slot2` | sure | export, column "slot2" (other words than the window) | 3 | `single-aprs-Report_Slot_2-a`, `single-aprs-Report_Slot_2-b`, `edited-09`, ... 139 different files in all |
| Report Slot 3 | n122 + 26: 0 = `Channel Slot`, 1 = `Slot1`, 2 = `Slot2` | sure | export, column "slot3" (other words than the window) | 3 | `single-aprs-Report_Slot_3-a`, `single-aprs-Report_Slot_3-b`, `edited-09`, ... 139 different files in all |
| Report Slot 4 | n122 + 27: 0 = `Channel Slot`, 1 = `Slot1`, 2 = `Slot2` | sure | export, column "slot4" (other words than the window) | 3 | `single-aprs-Report_Slot_4-a`, `single-aprs-Report_Slot_4-b`, `edited-10`, ... 139 different files in all |
| Report Slot 5 | n122 + 28: 0 = `Channel Slot`, 1 = `Slot1`, 2 = `Slot2` | sure | export, column "slot5" (other words than the window) | 3 | `single-aprs-Report_Slot_5-a`, `single-aprs-Report_Slot_5-b`, `edited-09`, ... 139 different files in all |
| Report Slot 6 | n122 + 29: 0 = `Channel Slot`, 1 = `Slot1`, 2 = `Slot2` | sure | export, column "slot6" (other words than the window) | 3 | `single-aprs-Report_Slot_6-a`, `single-aprs-Report_Slot_6-b`, `fresh-edited-12`, ... 139 different files in all |
| Report Slot 7 | n122 + 30: 0 = `Channel Slot`, 1 = `Slot1`, 2 = `Slot2` | sure | export, column "slot7" (other words than the window) | 3 | `single-aprs-Report_Slot_7-a`, `single-aprs-Report_Slot_7-b`, `edited-10`, ... 139 different files in all |
| Report Slot 8 | n122 + 31: 0 = `Channel Slot`, 1 = `Slot1`, 2 = `Slot2` | sure | export, column "slot8" (other words than the window) | 3 | `single-aprs-Report_Slot_8-a`, `single-aprs-Report_Slot_8-b`, `edited-12`, ... 139 different files in all |
| STATUS REPORT | n122 + 378: 1 = ticked, 0 = not ticked | sure | export, column "STATUS REPORT" | 2 | `single-aprs-STATUS_REPORT-a`, `edited-09`, `single-aprs-STATUS_REPORT-b`, ... 88 different files in all |
| Send Sub Tone | n106 + 6: 0 = `Off`, 1 = `CTC`, 2 = `DCS` | sure | export, column "Send Sub Tone" (other words than the window) | 3 | `single-aprs-Send_Sub_Tone-a`, `single-aprs-Send_Sub_Tone-b`, `edited-09`, ... 142 different files in all |
| Support For Roaming | n122 + 23: 0 = `Off`, 1 = `On` | sure | export, column "Support For Roaming" (other words than the window) | 2 | `single-aprs-Support_For_Roaming-a`, `edited-09`, `single-aprs-Support_For_Roaming-b`, ... 139 different files in all |
| TOCALL | the text n107 | sure | export, column "TOCALL" | 83 | `single-aprs-TOCALL-a`, `single-aprs-TOCALL-b`, `edited-09`, ... 93 different files in all |
| TOCALL SSID | n108 + 0: 0 ... 15 = `0`, `-1` ... `-15` | sure | export, column "TOCALL SSID   (default is 0)" (other words than the window) | 16 | `single-aprs-TOCALL_SSID-a`, `single-aprs-TOCALL_SSID-b`, `edited-09`, ... 139 different files in all |
| Transmission Frequency1[MHz] | n122 + 382, 4 bytes: number x 1/100000, written with 5 decimals | sure | export, column "Transmission Frequency0" (other words than the window) | 89 | `single-aprs-Transmission_Frequency1_MHz-a`, `single-aprs-Transmission_Frequency1_MHz-b`, `edited-09`, ... 90 different files in all |
| Transmission Frequency2[MHz] | n122 + 386, 4 bytes: number x 1/100000, written with 5 decimals | sure | export, column "Transmission Frequency1" (other words than the window) | 90 | `single-aprs-Transmission_Frequency2_MHz-a`, `single-aprs-Transmission_Frequency2_MHz-b`, `edited-09`, ... 90 different files in all |
| Transmission Frequency3[MHz] | n122 + 390, 4 bytes: number x 1/100000, written with 5 decimals | sure | export, column "Transmission Frequency2" (other words than the window) | 90 | `single-aprs-Transmission_Frequency3_MHz-a`, `single-aprs-Transmission_Frequency3_MHz-b`, `edited-09`, ... 90 different files in all |
| Transmission Frequency4[MHz] | n122 + 394, 4 bytes: number x 1/100000, written with 5 decimals | sure | export, column "Transmission Frequency3" (other words than the window) | 89 | `single-aprs-Transmission_Frequency4_MHz-a`, `single-aprs-Transmission_Frequency4_MHz-b`, `edited-09`, ... 90 different files in all |
| Transmission Frequency5[MHz] | n122 + 398, 4 bytes: number x 1/100000, written with 5 decimals | sure | export, column "Transmission Frequency4" (other words than the window) | 90 | `single-aprs-Transmission_Frequency5_MHz-a`, `single-aprs-Transmission_Frequency5_MHz-b`, `edited-09`, ... 90 different files in all |
| Transmission Frequency6[MHz] | n122 + 402, 4 bytes: number x 1/100000, written with 5 decimals | sure | export, column "Transmission Frequency5" (other words than the window) | 90 | `single-aprs-Transmission_Frequency6_MHz-a`, `single-aprs-Transmission_Frequency6_MHz-b`, `edited-09`, ... 90 different files in all |
| Transmission Frequency7[MHz] | n122 + 406, 4 bytes: number x 1/100000, written with 5 decimals | sure | export, column "Transmission Frequency6" (other words than the window) | 90 | `single-aprs-Transmission_Frequency7_MHz-a`, `single-aprs-Transmission_Frequency7_MHz-b`, `edited-09`, ... 90 different files in all |
| Transmission Frequency8[MHz] | n122 + 410, 4 bytes: number x 1/100000, written with 5 decimals | sure | export, column "Transmission Frequency7" (other words than the window) | 90 | `single-aprs-Transmission_Frequency8_MHz-a`, `single-aprs-Transmission_Frequency8_MHz-b`, `edited-09`, ... 90 different files in all |
| Transmit Delay[ms] | n106 + 5: 0 ... 255 = `0`, `20` ... `5100` | sure | export, column "Transmit Delay[ms]" | 256 | `single-aprs-Transmit_Delay_ms-a`, `single-aprs-Transmit_Delay_ms-b`, `edited-09`, ... 344 different files in all |
| Transmit Power | n114 + 0: 0 = `Low`, 1 = `Mid`, 2 = `High`, 3 = `Turbo` | sure | export, column "Transmit Power" (other words than the window) | 4 | `single-aprs-Transmit_Power-a`, `single-aprs-Transmit_Power-b`, `edited-10`, ... 139 different files in all |
| WX REPORT | n122 + 376: 1 = ticked, 0 = not ticked | sure | export, column "WX REPORT" | 2 | `single-aprs-WX_REPORT-a`, `edited-09`, `single-aprs-WX_REPORT-b`, ... 88 different files in all |
| Your Call Sign | the text n109 | sure | export, column "Your Call Sign" | 82 | `single-aprs-Your_Call_Sign-a`, `single-aprs-Your_Call_Sign-b`, `edited-09`, ... 93 different files in all |
| Your SSID | n110 + 0: 0 ... 15 = `0`, `-1` ... `-15` | sure | export, column "Your SSID" (other words than the window) | 16 | `single-aprs-Your_SSID-a`, `single-aprs-Your_SSID-b`, `edited-09`, ... 139 different files in all |

### Alarm Setting

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| Analog Alarm Time[s] | n43 + 51: 1 ... 255 = `1`, `2` ... `255` | sure | window | 255 | `single-alarm-Analog_Alarm_Time_s-a`, `single-alarm-Analog_Alarm_Time_s-b`, `fresh-random-14`, ... 273 different files in all |
| Analog Duration of RX[s] | n43 + 53: 1 ... 255 = `1`, `2` ... `255` | sure | window | 255 | `single-alarm-Analog_Duration_of_RX_s-a`, `single-alarm-Analog_Duration_of_RX_s-b`, `edited-04`, ... 328 different files in all |
| Analog Duration of TX[s] | n43 + 52: 1 ... 255 = `1`, `2` ... `255` | sure | window | 255 | `single-alarm-Analog_Duration_of_TX_s-a`, `single-alarm-Analog_Duration_of_TX_s-b`, `edited-04`, ... 328 different files in all |
| Analog ENI Type Select | n43 + 49: 0 = `None`, 1 = `DTMF`, 2 = `5Tone` | sure | window | 3 | `single-alarm-Analog_ENI_Type_Select-a`, `single-alarm-Analog_ENI_Type_Select-b`, `fresh-random-22`, ... 118 different files in all |
| Analog Emergency Alarm | n43 + 48: 0 = `Alarm`, 1 = `Transpond+Backgound`, 2 = `Transpond+Alarm`, 3 = `Both` | sure | window | 4 | `single-alarm-Analog_Duration_of_RX_s-a`, `single-alarm-Analog_Emergency_Alarm-a`, `fresh-random-14`, ... 456 different files in all |
| Analog Emergency Channel | n43 + 54, 2 bytes: the number of a line of list Channel, less 1: 0 in the file is line 1, 1 is line 2; shown is column "Channel Name" of that line; offered are only lines whose Channel Type begins with `A`, without lines 4001 and 4002; a line that doesn't exist or isn't offered, while the list has others: the first line that is offered, **but only for** a line that doesn't exist in front of the first one and a line that exists but isn't offered in front of the first one and a line that doesn't exist behind the last one and a line that doesn't exist between two others. For a line that exists but isn't offered behind the last one or a line that exists but isn't offered between two others it is **unknown**: no picture shows this box then (pictures: a line that doesn't exist in front of the first one: `asked5-1-a1-first-012`, `asked5-1-a2-first-012`, `asked5-1-a3-first-012`; a line that exists but isn't offered in front of the first one: `asked5-1-d1-first-012`, `asked5-1-e1-1-first-012`, `program-only-ok-alarm-filled-entered-0, with baseline-filled open`; a line that doesn't exist behind the last one: `asked5-1-c1-first-012`; a line that doesn't exist between two others: `asked4-a6-b-first-001`, `asked5-1-b2-first-012`); if there is no line to choose at all: an empty box (pictures: `asked4-a6-h-first-001`, `single-alarm-Analog_Alarm_Time_s-a-0`, `single-alarm-Digital_Duration_of_RX_s-a-0` and others, 28 pictures of 28 samples) | sure | window | 66 | `single-alarm-Analog_Emergency_Channel-a`, `single-alarm-Analog_Emergency_Channel-b`, `asked4-a6-c`, ... 89 different files in all |
| Analog Emergency Cycle | n43 + 57: 0 = `Continuous`, 1 ... 255 = `1`, `2` ... `255` | sure | window | 256 | `single-alarm-Analog_Emergency_Cycle-a`, `single-alarm-Analog_Emergency_Cycle-b`, `edited-04`, ... 345 different files in all |
| Analog Emergency ENI Send Select | n43 + 56: 0 = `Assigned Channel`, 1 = `Selected Channel` | sure | window | 2 | `single-alarm-Analog_Emergency_Channel-a`, `single-alarm-Analog_Emergency_ENI_Send_Select-a`, `single-alarm-Analog_Emergency_Channel-b`, ... 194 different files in all |
| Analog Emergency ID | depends on n43 + 49 (Alarm Setting: Analog ENI Type Select): 0: always an empty text; 1: n43 + 50: the number of a line of list DTMFEncode, less 1: 0 in the file is line 1, 1 is line 2; shown is the number of the line; a line that doesn't exist, while the list has others: the first line that is there, **but only for** a line that is missing between two others. For a line that is missing in front of the first one or a line that is missing behind the last one it is **unknown**: no picture shows this box then (pictures: a line that is missing between two others: `asked4-a6-k-first-001`); if there is no line to choose at all: an empty box (pictures: `asked5-1-a3-first-012`, `asked5-1-e1-2-first-012`, `fresh-edited-04-3` and others, 10 pictures of 10 samples); 2: n43 + 50: the number of a line of list 5ToneEncode, less 1: 0 in the file is line 1, 1 is line 2; shown is the number of the line; a line that doesn't exist, while the list has others: unknown; if there is no line to choose at all: an empty box (pictures: `asked4-a6-i-first-001`, `asked5-1-d2-2-first-012`) | sure | window | 27 | `single-alarm-Analog_Emergency_ID-a`, `single-alarm-Analog_Emergency_ID-b`, `asked5-1-f1`, ... 74 different files in all |
| Digital Alarm Time[s] | n43 + 61: 1 ... 255 = `1`, `2` ... `255` | sure | window | 255 | `single-alarm-Digital_Alarm_Time_s-a`, `single-alarm-Digital_Alarm_Time_s-b`, `edited-04`, ... 345 different files in all |
| Digital Call Type | n43 + 70: 0 = `Private Call`, 1 = `Group Call`, 2 = `All Call` | sure | window | 3 | `single-alarm-Digital_Call_Type-a`, `single-alarm-Digital_Call_Type-b`, `edited-04`, ... 142 different files in all |
| Digital Duration of RX[s] | n43 + 63: 1 ... 255 = `1`, `2` ... `255` | sure | window | 255 | `single-alarm-Digital_Duration_of_RX_s-a`, `single-alarm-Digital_Duration_of_RX_s-b`, `edited-04`, ... 345 different files in all |
| Digital Duration of TX[s] | n43 + 62: 1 ... 255 = `1`, `2` ... `255` | sure | window | 255 | `single-alarm-Digital_Duration_of_TX_s-a`, `single-alarm-Digital_Duration_of_TX_s-b`, `edited-04`, ... 345 different files in all |
| Digital Emergency Alarm | n43 + 58: 0 = `Alarm`, 1 = `Transpond+Backgound`, 2 = `Transpond+NoLocalAlarm`, 3 = `Transpond+LocalAlarm` | sure | window | 4 | `single-alarm-Digital_Emergency_Alarm-a`, `single-alarm-Digital_Emergency_Alarm-b`, `edited-04`, ... 141 different files in all |
| Digital Emergency Channel | n43 + 59, 2 bytes: the number of a line of list Channel, less 1: 0 in the file is line 1, 1 is line 2; shown is column "Channel Name" of that line; offered are only lines whose Channel Type begins with `D`, without lines 4001 and 4002; a line that doesn't exist or isn't offered, while the list has others: the first line that is offered, **but only for** a line that doesn't exist in front of the first one and a line that doesn't exist behind the last one and a line that doesn't exist between two others and a line that exists but isn't offered between two others. For a line that exists but isn't offered in front of the first one or a line that exists but isn't offered behind the last one it is **unknown**: no picture shows this box then (pictures: a line that doesn't exist in front of the first one: `asked5-1-a1-first-012`, `asked5-1-a2-first-012`, `asked5-1-a3-first-012`; a line that doesn't exist behind the last one: `asked5-1-c1-first-012`; a line that doesn't exist between two others: `asked5-1-b2-first-012`; a line that exists but isn't offered between two others: `asked4-a6-b-first-001`); if there is no line to choose at all: an empty box (pictures: `asked4-a6-g-first-001`, `asked5-1-d2-1-first-012`, `asked5-1-f1-first-006` and others, 5 pictures of 5 samples) | sure | window | 73 | `single-alarm-Digital_Emergency_Channel-a`, `single-alarm-Digital_Emergency_Channel-b`, `asked4-a6-c`, ... 107 different files in all |
| Digital Emergency Cycle | n43 + 65: 0 = `Continuous`, 1 ... 255 = `1`, `2` ... `255` | sure | window | 256 | `single-alarm-Digital_Emergency_Cycle-a`, `single-alarm-Digital_Emergency_Cycle-b`, `edited-04`, ... 345 different files in all |
| Digital Emergency ENI Send Select | n43 + 64: 0 = `Assigned Channel`, 1 = `Selected Channel` | sure | window | 2 | `single-alarm-Digital_Emergency_Channel-a`, `single-alarm-Digital_Emergency_ENI_Send_Select-a`, `single-alarm-Digital_Emergency_Channel-b`, ... 206 different files in all |
| Digital TG/DMR ID | n43 + 71, 3 bytes: number | sure | window | 90 | `single-alarm-Digital_TG_DMR_ID-a`, `single-alarm-Digital_TG_DMR_ID-b`, `edited-04`, ... 91 different files in all |
| Receive Alarm | n43 + 69: 1 = ticked, 0 = not ticked | sure | window | 2 | `single-alarm-Receive_Alarm-a`, `edited-04`, `single-alarm-Receive_Alarm-b`, ... 89 different files in all |
| Work Alone Response | n43 + 68: 0 = `Key`, 1 = `Voice Transmit` | sure | window | 2 | `single-alarm-Work_Alone_Response-a`, `edited-04`, `single-alarm-Work_Alone_Response-b`, ... 140 different files in all |
| Work Alone Response Time | n43 + 66: 0 ... 255 = `1m`, `2m` ... `256m` | sure | window | 256 | `single-alarm-Work_Alone_Response_Time-a`, `single-alarm-Work_Alone_Response_Time-b`, `edited-04`, ... 345 different files in all |
| Work Alone Warning Time | n43 + 67: 0 ... 255 = `1s`, `2s` ... `256s` | sure | window | 256 | `single-alarm-Work_Alone_Warning_Time-a`, `single-alarm-Work_Alone_Warning_Time-b`, `edited-04`, ... 345 different files in all |

### Alert Tone

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| Ana Idle Channel Tone | n122 + 485: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-Alert_Tone-Ana_Idle_Channel_Tone-a`, `fresh-random-08`, `single-Alert_Tone-Ana_Idle_Channel_Tone-b`, ... 147 different files in all |
| Call Alert | n38 + 57: 0 = `None`, 1 = `Ring` | sure | window | 2 | `single-Alert_Tone-Call_Alert-a`, `edited-05`, `single-Alert_Tone-Call_Alert-b`, ... 147 different files in all |
| Call Permit Tone, Fifth Tone Frequency[Hz] | n104 + 16, 2 bytes: number | sure | window | 74 | `single-Alert_Tone-Call_Permit_Tone_Fifth_Tone_Frequency_Hz-a`, `single-Alert_Tone-Call_Permit_Tone_Fifth_Tone_Frequency_Hz-b`, `edited-05`, ... 89 different files in all |
| Call Permit Tone, Fifth Tone Period[10ms] | n104 + 18: number | sure | window | 21 | `single-Alert_Tone-Call_Permit_Tone_Fifth_Tone_Period_10ms-a`, `single-Alert_Tone-Call_Permit_Tone_Fifth_Tone_Period_10ms-b`, `edited-05`, ... 89 different files in all |
| Call Permit Tone, First Tone Frequency[Hz] | n104 + 0, 2 bytes: number | sure | window | 69 | `single-Alert_Tone-Call_Permit_Tone_First_Tone_Frequency_Hz-a`, `single-Alert_Tone-Call_Permit_Tone_First_Tone_Frequency_Hz-b`, `edited-05`, ... 89 different files in all |
| Call Permit Tone, First Tone Period[10ms] | n104 + 2: number | sure | window | 21 | `single-Alert_Tone-Call_Permit_Tone_First_Tone_Period_10ms-a`, `single-Alert_Tone-Call_Permit_Tone_First_Tone_Period_10ms-b`, `edited-05`, ... 89 different files in all |
| Call Permit Tone, Fourth Tone Frequency[Hz] | n104 + 12, 2 bytes: number | sure | window | 71 | `single-Alert_Tone-Call_Permit_Tone_Fourth_Tone_Frequency_Hz-a`, `single-Alert_Tone-Call_Permit_Tone_Fourth_Tone_Frequency_Hz-b`, `edited-05`, ... 89 different files in all |
| Call Permit Tone, Fourth Tone Period[10ms] | n104 + 14: number | sure | window | 21 | `single-Alert_Tone-Call_Permit_Tone_Fourth_Tone_Period_10ms-a`, `single-Alert_Tone-Call_Permit_Tone_Fourth_Tone_Period_10ms-b`, `edited-05`, ... 89 different files in all |
| Call Permit Tone, Second Tone Frequency[Hz] | n104 + 4, 2 bytes: number | sure | window | 68 | `single-Alert_Tone-Call_Permit_Tone_Second_Tone_Frequency_Hz-a`, `single-Alert_Tone-Call_Permit_Tone_Second_Tone_Frequency_Hz-b`, `edited-05`, ... 89 different files in all |
| Call Permit Tone, Second Tone Period[10ms] | n104 + 6: number | sure | window | 21 | `single-Alert_Tone-Call_Permit_Tone_Second_Tone_Period_10ms-a`, `single-Alert_Tone-Call_Permit_Tone_Second_Tone_Period_10ms-b`, `edited-05`, ... 89 different files in all |
| Call Permit Tone, Third Tone Frequency[Hz] | n104 + 8, 2 bytes: number | sure | window | 72 | `single-Alert_Tone-Call_Permit_Tone_Third_Tone_Frequency_Hz-a`, `single-Alert_Tone-Call_Permit_Tone_Third_Tone_Frequency_Hz-b`, `edited-05`, ... 89 different files in all |
| Call Permit Tone, Third Tone Period[10ms] | n104 + 10: number | sure | window | 21 | `single-Alert_Tone-Call_Permit_Tone_Third_Tone_Period_10ms-a`, `single-Alert_Tone-Call_Permit_Tone_Third_Tone_Period_10ms-b`, `edited-05`, ... 89 different files in all |
| Call Reset Tone, Fifth Tone Frequency[Hz] | n104 + 56, 2 bytes: number | sure | window | 76 | `single-Alert_Tone-Call_Reset_Tone_Fifth_Tone_Frequency_Hz-a`, `single-Alert_Tone-Call_Reset_Tone_Fifth_Tone_Frequency_Hz-b`, `edited-05`, ... 89 different files in all |
| Call Reset Tone, Fifth Tone Period[10ms] | n104 + 58: number | sure | window | 21 | `single-Alert_Tone-Call_Reset_Tone_Fifth_Tone_Period_10ms-a`, `single-Alert_Tone-Call_Reset_Tone_Fifth_Tone_Period_10ms-b`, `fresh-random-01`, ... 89 different files in all |
| Call Reset Tone, First Tone Frequency[Hz] | n104 + 40, 2 bytes: number | sure | window | 70 | `single-Alert_Tone-Call_Reset_Tone_First_Tone_Frequency_Hz-a`, `single-Alert_Tone-Call_Reset_Tone_First_Tone_Frequency_Hz-b`, `edited-05`, ... 89 different files in all |
| Call Reset Tone, First Tone Period[10ms] | n104 + 42: number | sure | window | 21 | `single-Alert_Tone-Call_Reset_Tone_First_Tone_Period_10ms-a`, `single-Alert_Tone-Call_Reset_Tone_First_Tone_Period_10ms-b`, `edited-05`, ... 89 different files in all |
| Call Reset Tone, Fourth Tone Frequency[Hz] | n104 + 52, 2 bytes: number | sure | window | 72 | `single-Alert_Tone-Call_Reset_Tone_Fourth_Tone_Frequency_Hz-a`, `single-Alert_Tone-Call_Reset_Tone_Fourth_Tone_Frequency_Hz-b`, `edited-05`, ... 89 different files in all |
| Call Reset Tone, Fourth Tone Period[10ms] | n104 + 54: number | sure | window | 20 | `single-Alert_Tone-Call_Reset_Tone_Fourth_Tone_Period_10ms-a`, `single-Alert_Tone-Call_Reset_Tone_Fourth_Tone_Period_10ms-b`, `edited-05`, ... 89 different files in all |
| Call Reset Tone, Second Tone Frequency[Hz] | n104 + 44, 2 bytes: number | sure | window | 72 | `single-Alert_Tone-Call_Reset_Tone_Second_Tone_Frequency_Hz-a`, `single-Alert_Tone-Call_Reset_Tone_Second_Tone_Frequency_Hz-b`, `edited-05`, ... 89 different files in all |
| Call Reset Tone, Second Tone Period[10ms] | n104 + 46: number | sure | window | 20 | `single-Alert_Tone-Call_Reset_Tone_Second_Tone_Period_10ms-a`, `single-Alert_Tone-Call_Reset_Tone_Second_Tone_Period_10ms-b`, `edited-05`, ... 89 different files in all |
| Call Reset Tone, Third Tone Frequency[Hz] | n104 + 48, 2 bytes: number | sure | window | 75 | `single-Alert_Tone-Call_Reset_Tone_Third_Tone_Frequency_Hz-a`, `single-Alert_Tone-Call_Reset_Tone_Third_Tone_Frequency_Hz-b`, `edited-05`, ... 89 different files in all |
| Call Reset Tone, Third Tone Period[10ms] | n104 + 50: number | sure | window | 21 | `single-Alert_Tone-Call_Reset_Tone_Third_Tone_Period_10ms-a`, `single-Alert_Tone-Call_Reset_Tone_Third_Tone_Period_10ms-b`, `edited-05`, ... 89 different files in all |
| Digi Call ResetTone | n38 + 60: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-Alert_Tone-Digi_Call_ResetTone-a`, `fresh-random-07`, `single-Alert_Tone-Digi_Call_ResetTone-b`, ... 147 different files in all |
| Digi Idle Channel Tone | n41 + 0: 0 = `Off`, 1 = `Type 1`, 2 = `Type 2`, 3 = `Type 3` | sure | window | 4 | `single-Alert_Tone-Digi_Idle_Channel_Tone-a`, `single-Alert_Tone-Digi_Idle_Channel_Tone-b`, `edited-05`, ... 147 different files in all |
| Idle Channel Tone, Fifth Tone Frequency[Hz] | n104 + 36, 2 bytes: number | sure | window | 68 | `single-Alert_Tone-Idle_Channel_Tone_Fifth_Tone_Frequency_Hz-a`, `single-Alert_Tone-Idle_Channel_Tone_Fifth_Tone_Frequency_Hz-b`, `edited-05`, ... 89 different files in all |
| Idle Channel Tone, Fifth Tone Period[10ms] | n104 + 38: number | sure | window | 20 | `single-Alert_Tone-Idle_Channel_Tone_Fifth_Tone_Period_10ms-a`, `single-Alert_Tone-Idle_Channel_Tone_Fifth_Tone_Period_10ms-b`, `fresh-random-01`, ... 89 different files in all |
| Idle Channel Tone, First Tone Frequency[Hz] | n104 + 20, 2 bytes: number | sure | window | 70 | `single-Alert_Tone-Idle_Channel_Tone_First_Tone_Frequency_Hz-a`, `single-Alert_Tone-Idle_Channel_Tone_First_Tone_Frequency_Hz-b`, `edited-05`, ... 89 different files in all |
| Idle Channel Tone, First Tone Period[10ms] | n104 + 22: number | sure | window | 20 | `single-Alert_Tone-Idle_Channel_Tone_First_Tone_Period_10ms-a`, `single-Alert_Tone-Idle_Channel_Tone_First_Tone_Period_10ms-b`, `edited-05`, ... 89 different files in all |
| Idle Channel Tone, Fourth Tone Frequency[Hz] | n104 + 32, 2 bytes: number | sure | window | 71 | `single-Alert_Tone-Idle_Channel_Tone_Fourth_Tone_Frequency_Hz-a`, `single-Alert_Tone-Idle_Channel_Tone_Fourth_Tone_Frequency_Hz-b`, `edited-05`, ... 89 different files in all |
| Idle Channel Tone, Fourth Tone Period[10ms] | n104 + 34: number | sure | window | 21 | `single-Alert_Tone-Idle_Channel_Tone_Fourth_Tone_Period_10ms-a`, `single-Alert_Tone-Idle_Channel_Tone_Fourth_Tone_Period_10ms-b`, `edited-05`, ... 89 different files in all |
| Idle Channel Tone, Second Tone Frequency[Hz] | n104 + 24, 2 bytes: number | sure | window | 75 | `single-Alert_Tone-Idle_Channel_Tone_Second_Tone_Frequency_Hz-a`, `single-Alert_Tone-Idle_Channel_Tone_Second_Tone_Frequency_Hz-b`, `edited-05`, ... 89 different files in all |
| Idle Channel Tone, Second Tone Period[10ms] | n104 + 26: number | sure | window | 20 | `single-Alert_Tone-Idle_Channel_Tone_Second_Tone_Period_10ms-a`, `single-Alert_Tone-Idle_Channel_Tone_Second_Tone_Period_10ms-b`, `fresh-random-01`, ... 89 different files in all |
| Idle Channel Tone, Third Tone Frequency[Hz] | n104 + 28, 2 bytes: number | sure | window | 68 | `single-Alert_Tone-Idle_Channel_Tone_Third_Tone_Frequency_Hz-a`, `single-Alert_Tone-Idle_Channel_Tone_Third_Tone_Frequency_Hz-b`, `edited-05`, ... 89 different files in all |
| Idle Channel Tone, Third Tone Period[10ms] | n104 + 30: number | sure | window | 21 | `single-Alert_Tone-Idle_Channel_Tone_Third_Tone_Period_10ms-a`, `single-Alert_Tone-Idle_Channel_Tone_Third_Tone_Period_10ms-b`, `edited-05`, ... 89 different files in all |
| Key Tone | n38 + 0: 0 = `Off`, 1 ... 8 = `1`, `2` ... `8`, 9 = `With The Receive Tone A`, 10 = `With The Receive Tone B` | sure | window | 11 | `single-Alert_Tone-Key_Tone-a`, `single-Alert_Tone-Key_Tone-b`, `edited-05`, ... 147 different files in all |
| SMS Alert | n38 + 51: 0 = `None`, 1 = `Ring` | sure | window | 2 | `single-Alert_Tone-SMS_Alert-a`, `edited-05`, `single-Alert_Tone-SMS_Alert-b`, ... 147 different files in all |
| Startup Sound | n41 + 3: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-Alert_Tone-Startup_Sound-a`, `fresh-random-01`, `single-Alert_Tone-Startup_Sound-b`, ... 147 different files in all |
| Talk Permit | n38 + 59: 0 = `Off`, 1 = `Digital`, 2 = `Analog`, 3 = `Digital&Analog` | sure | window | 4 | `single-Alert_Tone-Talk_Permit-a`, `single-Alert_Tone-Talk_Permit-b`, `edited-05`, ... 147 different files in all |
| plug-in recording tone | n43 + 38: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-Alert_Tone-plug_in_recording_tone-a`, `fresh-random-02`, `single-Alert_Tone-plug_in_recording_tone-b`, ... 147 different files in all |

### Alert Tone 1

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| Call All Tone, Fifth Tone Frequency[Hz] | n104 + 96, 2 bytes: number | sure | window | 77 | `single-Alert_Tone_1-Call_All_Tone_Fifth_Tone_Frequency_Hz-a`, `single-Alert_Tone_1-Call_All_Tone_Fifth_Tone_Frequency_Hz-b`, `edited-03`, ... 93 different files in all |
| Call All Tone, Fifth Tone Period[10ms] | n104 + 98: number | sure | window | 21 | `single-Alert_Tone_1-Call_All_Tone_Fifth_Tone_Period_10ms-a`, `single-Alert_Tone_1-Call_All_Tone_Fifth_Tone_Period_10ms-b`, `edited-03`, ... 93 different files in all |
| Call All Tone, First Tone Frequency[Hz] | n104 + 80, 2 bytes: number | sure | window | 71 | `single-Alert_Tone_1-Call_All_Tone_First_Tone_Frequency_Hz-a`, `single-Alert_Tone_1-Call_All_Tone_First_Tone_Frequency_Hz-b`, `edited-03`, ... 93 different files in all |
| Call All Tone, First Tone Period[10ms] | n104 + 82: number | sure | window | 21 | `single-Alert_Tone_1-Call_All_Tone_First_Tone_Period_10ms-a`, `single-Alert_Tone_1-Call_All_Tone_First_Tone_Period_10ms-b`, `edited-03`, ... 93 different files in all |
| Call All Tone, Fourth Tone Frequency[Hz] | n104 + 92, 2 bytes: number | sure | window | 74 | `single-Alert_Tone_1-Call_All_Tone_Fourth_Tone_Frequency_Hz-a`, `single-Alert_Tone_1-Call_All_Tone_Fourth_Tone_Frequency_Hz-b`, `edited-03`, ... 93 different files in all |
| Call All Tone, Fourth Tone Period[10ms] | n104 + 94: number | sure | window | 21 | `single-Alert_Tone_1-Call_All_Tone_Fourth_Tone_Period_10ms-a`, `single-Alert_Tone_1-Call_All_Tone_Fourth_Tone_Period_10ms-b`, `edited-03`, ... 93 different files in all |
| Call All Tone, Second Tone Frequency[Hz] | n104 + 84, 2 bytes: number | sure | window | 67 | `single-Alert_Tone_1-Call_All_Tone_Second_Tone_Frequency_Hz-a`, `single-Alert_Tone_1-Call_All_Tone_Second_Tone_Frequency_Hz-b`, `edited-03`, ... 93 different files in all |
| Call All Tone, Second Tone Period[10ms] | n104 + 86: number | sure | window | 21 | `single-Alert_Tone_1-Call_All_Tone_Second_Tone_Period_10ms-a`, `single-Alert_Tone_1-Call_All_Tone_Second_Tone_Period_10ms-b`, `edited-03`, ... 93 different files in all |
| Call All Tone, Third Tone Frequency[Hz] | n104 + 88, 2 bytes: number | sure | window | 76 | `single-Alert_Tone_1-Call_All_Tone_Third_Tone_Frequency_Hz-a`, `single-Alert_Tone_1-Call_All_Tone_Third_Tone_Frequency_Hz-b`, `edited-03`, ... 93 different files in all |
| Call All Tone, Third Tone Period[10ms] | n104 + 90: number | sure | window | 21 | `single-Alert_Tone_1-Call_All_Tone_Third_Tone_Period_10ms-a`, `single-Alert_Tone_1-Call_All_Tone_Third_Tone_Period_10ms-b`, `edited-03`, ... 93 different files in all |
| Call End Tone, Fifth Tone Frequency[Hz] | n104 + 76, 2 bytes: number | sure | window | 74 | `single-Alert_Tone_1-Call_End_Tone_Fifth_Tone_Frequency_Hz-a`, `single-Alert_Tone_1-Call_End_Tone_Fifth_Tone_Frequency_Hz-b`, `edited-03`, ... 93 different files in all |
| Call End Tone, Fifth Tone Period[10ms] | n104 + 78: number | sure | window | 21 | `single-Alert_Tone_1-Call_End_Tone_Fifth_Tone_Period_10ms-a`, `single-Alert_Tone_1-Call_End_Tone_Fifth_Tone_Period_10ms-b`, `edited-03`, ... 93 different files in all |
| Call End Tone, First Tone Frequency[Hz] | n104 + 60, 2 bytes: number | sure | window | 75 | `single-Alert_Tone_1-Call_End_Tone_First_Tone_Frequency_Hz-a`, `single-Alert_Tone_1-Call_End_Tone_First_Tone_Frequency_Hz-b`, `edited-03`, ... 93 different files in all |
| Call End Tone, First Tone Period[10ms] | n104 + 62: number | sure | window | 21 | `single-Alert_Tone_1-Call_End_Tone_First_Tone_Period_10ms-a`, `single-Alert_Tone_1-Call_End_Tone_First_Tone_Period_10ms-b`, `edited-03`, ... 93 different files in all |
| Call End Tone, Fourth Tone Frequency[Hz] | n104 + 72, 2 bytes: number | sure | window | 70 | `single-Alert_Tone_1-Call_End_Tone_Fourth_Tone_Frequency_Hz-a`, `single-Alert_Tone_1-Call_End_Tone_Fourth_Tone_Frequency_Hz-b`, `edited-03`, ... 93 different files in all |
| Call End Tone, Fourth Tone Period[10ms] | n104 + 74: number | sure | window | 21 | `single-Alert_Tone_1-Call_End_Tone_Fourth_Tone_Period_10ms-a`, `single-Alert_Tone_1-Call_End_Tone_Fourth_Tone_Period_10ms-b`, `edited-03`, ... 93 different files in all |
| Call End Tone, Second Tone Frequency[Hz] | n104 + 64, 2 bytes: number | sure | window | 80 | `single-Alert_Tone_1-Call_End_Tone_Second_Tone_Frequency_Hz-a`, `single-Alert_Tone_1-Call_End_Tone_Second_Tone_Frequency_Hz-b`, `edited-03`, ... 93 different files in all |
| Call End Tone, Second Tone Period[10ms] | n104 + 66: number | sure | window | 20 | `single-Alert_Tone_1-Call_End_Tone_Second_Tone_Period_10ms-a`, `single-Alert_Tone_1-Call_End_Tone_Second_Tone_Period_10ms-b`, `edited-03`, ... 93 different files in all |
| Call End Tone, Third Tone Frequency[Hz] | n104 + 68, 2 bytes: number | sure | window | 77 | `single-Alert_Tone_1-Call_End_Tone_Third_Tone_Frequency_Hz-a`, `single-Alert_Tone_1-Call_End_Tone_Third_Tone_Frequency_Hz-b`, `edited-03`, ... 93 different files in all |
| Call End Tone, Third Tone Period[10ms] | n104 + 70: number | sure | window | 21 | `single-Alert_Tone_1-Call_End_Tone_Third_Tone_Period_10ms-a`, `single-Alert_Tone_1-Call_End_Tone_Third_Tone_Period_10ms-b`, `edited-03`, ... 93 different files in all |

### Auto repeater

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| Auto Repeater A | n43 + 2: 0 = `Off`, 1 = `Positive`, 2 = `Negative` | sure | window | 3 | `single-Auto_repeater-Auto_Repeater_A-a`, `single-Auto_repeater-Auto_Repeater_A-b`, `edited-05`, ... 149 different files in all |
| Auto Repeater B | n122 + 415: 0 = `Off`, 1 = `Positive`, 2 = `Negative` | sure | window | 3 | `single-Auto_repeater-Auto_Repeater_B-a`, `single-Auto_repeater-Auto_Repeater_B-b`, `fresh-random-05`, ... 148 different files in all |
| Auto Repeater(UHF) | n43 + 22: the number of a line of list AutoRepeaterOffsetFrequencys; 0 = `Off`; shown is column "Offset Frequency" of that line; a line that doesn't exist, while the list has others: unknown; if there is no line to choose at all: **unknown**, no picture shows it | sure | window | 10 | `single-Auto_repeater-Auto_Repeater_UHF-a`, `single-Auto_repeater-Auto_Repeater_UHF-b`, `edited-05`, ... 148 different files in all |
| Auto Repeater(VHF) | n43 + 23: the number of a line of list AutoRepeaterOffsetFrequencys; 0 = `Off`; shown is column "Offset Frequency" of that line; a line that doesn't exist, while the list has others: unknown; if there is no line to choose at all: **unknown**, no picture shows it | sure | window | 10 | `single-Auto_repeater-Auto_Repeater_VHF-a`, `single-Auto_repeater-Auto_Repeater_VHF-b`, `edited-05`, ... 148 different files in all |
| Auto Roaming | n122 + 448: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-Auto_repeater-Auto_Roaming-a`, `edited-05`, `single-Auto_repeater-Auto_Roaming-b`, ... 148 different files in all |
| Auto Roaming Start Condition | n122 + 441: 0 = `Fixed time`, 1 = `Repeater Check` | sure | window | 2 | `single-Auto_repeater-Auto_Roaming_Start_Condition-a`, `edited-09`, `single-Auto_repeater-Auto_Roaming_Start_Condition-b`, ... 148 different files in all |
| Auto Roaming at Fixed Time[m] | n43 + 44: 0 ... 255 = `1`, `2` ... `256` | sure | window | 256 | `single-Auto_repeater-Auto_Roaming_at_Fixed_Time_m-a`, `single-Auto_repeater-Auto_Roaming_at_Fixed_Time_m-b`, `edited-05`, ... 343 different files in all |
| Max Freq Of Auto Repeater(UHF) | n122 + 428, 4 bytes: number x 1/100000, written with 5 decimals | sure | window | 87 | `single-Auto_repeater-Max_Freq_Of_Auto_Repeater_UHF-a`, `single-Auto_repeater-Max_Freq_Of_Auto_Repeater_UHF-b`, `edited-05`, ... 89 different files in all |
| Max Freq Of Auto Repeater(VHF) | n122 + 420, 4 bytes: number x 1/100000, written with 5 decimals | sure | window | 88 | `single-Auto_repeater-Max_Freq_Of_Auto_Repeater_VHF-a`, `single-Auto_repeater-Max_Freq_Of_Auto_Repeater_VHF-b`, `edited-05`, ... 89 different files in all |
| Min Freq Of Auto Repeater(UHF) | n122 + 424, 4 bytes: number x 1/100000, written with 5 decimals | sure | window | 89 | `single-Auto_repeater-Min_Freq_Of_Auto_Repeater_UHF-a`, `single-Auto_repeater-Min_Freq_Of_Auto_Repeater_UHF-b`, `edited-05`, ... 89 different files in all |
| Min Freq Of Auto Repeater(VHF) | n122 + 416, 3 bytes: number x 1/100000, written with 5 decimals | sure | window | 89 | `single-Auto_repeater-Min_Freq_Of_Auto_Repeater_VHF-a`, `single-Auto_repeater-Min_Freq_Of_Auto_Repeater_VHF-b`, `edited-05`, ... 89 different files in all |
| Out of Range Notify(Times) | n122 + 450: 0 ... 9 = `1`, `2` ... `10` | sure | window | 10 | `single-Auto_repeater-Out_of_Range_Notify_Times-a`, `single-Auto_repeater-Out_of_Range_Notify_Times-b`, `edited-05`, ... 147 different files in all |
| Rep Cc Limit | n122 + 499: 0 = `Off`, 1 = `Match Channel A Color Code`, 2 = `Match Channel B Color Code` | sure | window | 3 | `single-Auto_repeater-Rep_Cc_Limit-a`, `single-Auto_repeater-Rep_Cc_Limit-b`, `edited-05`, ... 147 different files in all |
| Rep Slot PathA | n122 + 501: 0 = `Off`, 1 = `Channel A Fixed Time Slot 1`, 2 = `Channel A Fixed Time Slot 2` | sure | window | 3 | `single-Auto_repeater-Rep_Slot_PathA-a`, `single-Auto_repeater-Rep_Slot_PathA-b`, `fresh-edited-03`, ... 147 different files in all |
| Rep Slot PathB | n122 + 502: 0 = `Off`, 1 = `Channel B Fixed Time Slot 1`, 2 = `Channel B Fixed Time Slot 2` | sure | window | 3 | `single-Auto_repeater-Rep_Slot_PathB-a`, `single-Auto_repeater-Rep_Slot_PathB-b`, `edited-05`, ... 147 different files in all |
| Repeater Check | n122 + 438: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-Auto_repeater-Repeater_Check-a`, `fresh-edited-03`, `single-Auto_repeater-Repeater_Check-b`, ... 147 different files in all |
| Repeater Check Reconnections | n122 + 440: 0 = `1`, 1 = `2`, 2 = `3` | sure | window | 3 | `single-Auto_repeater-Repeater_Check_Reconnections-a`, `single-Auto_repeater-Repeater_Check_Reconnections-b`, `fresh-edited-03`, ... 147 different files in all |
| Repeater Out of Range Notify | n122 + 446: 0 = `Off`, 1 = `Bell`, 2 = `Voice` | sure | window | 3 | `single-Auto_repeater-Repeater_Out_of_Range_Notify-a`, `single-Auto_repeater-Repeater_Out_of_Range_Notify-b`, `fresh-random-04`, ... 147 different files in all |
| Repeater check Interval Set | n122 + 439: 0 ... 9 = `5`, `10` ... `50` | sure | window | 10 | `single-Auto_repeater-Repeater_check_Interval_Set-a`, `single-Auto_repeater-Repeater_check_Interval_Set-b`, `edited-05`, ... 147 different files in all |
| Repeater mode | n122 + 520: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-Auto_repeater-Repeater_mode-a`, `edited-09`, `single-Auto_repeater-Repeater_mode-b`, ... 147 different files in all |
| Roaming Effect Wait[s] | n43 + 46: 0 = `Off`, 1 ... 30 = `1`, `2` ... `30` | sure | window | 31 | `single-Auto_repeater-Roaming_Effect_Wait_s-a`, `single-Auto_repeater-Roaming_Effect_Wait_s-b`, `edited-05`, ... 147 different files in all |
| Roaming Zone | n122 + 449: the number of a line of list RoamingZone, less 1: 0 in the file is line 1, 1 is line 2; shown is column "Name" of that line; a line that doesn't exist, while the list has others: the first line that is there, **but only for** a line that is missing in front of the first one and a line that is missing behind the last one and a line that is missing between two others (pictures: a line that is missing in front of the first one: `asked5-1-a1-first-010`, `asked5-1-a2-first-010`, `asked5-1-a3-first-010`; a line that is missing behind the last one: `asked5-1-c1-first-010`, `asked5-1-c2-2-first-010`, `wanted2-01-c-after-03` and others, 4 pictures of 4 samples; a line that is missing between two others: `asked5-1-b1-first-010`, `asked5-11-4b-first-006`, `wanted2-01-a-after-03` and others, 17 pictures of 17 samples); if there is no line to choose at all: an empty box (pictures: `asked4-a7-o-first-002`, `asked4-a7-p-first-002`, `asked5-1-d1-first-010` and others, 4 pictures of 4 samples) | sure | window | 34 | `single-Auto_repeater-Roaming_Zone-a`, `single-Auto_repeater-Roaming_Zone-b`, `edited-05`, ... 119 different files in all |

### BT

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| BT + int mic | n43 + 36: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-BT-BT_int_mic-a`, `edited-10`, `single-BT-BT_int_mic-b`, ... 148 different files in all |
| BT + int spk | n43 + 37: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-BT-BT_int_spk-a`, `fresh-random-01`, `single-BT-BT_int_spk-b`, ... 148 different files in all |
| BT Hold Time | n122 + 454: 0 = `Off`, 1 ... 30 = `1s`, `2s` ... `30s`, 31 = `Infinite` | sure | window | 32 | `single-BT-BT_Hold_Time-a`, `single-BT-BT_Hold_Time-b`, `edited-02`, ... 148 different files in all |
| BT MIC Gain | n43 + 40: 0 ... 4 = `1`, `2` ... `5` | sure | window | 5 | `single-BT-BT_MIC_Gain-a`, `single-BT-BT_MIC_Gain-b`, `edited-10`, ... 148 different files in all |
| BT On/Off | n43 + 35: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-BT-BT_On_Off-a`, `fresh-random-03`, `single-BT-BT_On_Off-b`, ... 148 different files in all |
| BT Ptt Hold | n122 + 458: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-BT-BT_Ptt_Hold-a`, `fresh-random-03`, `single-BT-BT_Ptt_Hold-b`, ... 148 different files in all |
| BT RX Delay | n122 + 473: 0 = `30ms`, 1 ... 10 = `1.0s`, `1.5s` ... `5.5s` | sure | window | 11 | `single-BT-BT_RX_Delay-a`, `single-BT-BT_RX_Delay-b`, `edited-02`, ... 148 different files in all |
| BT Spk Gain | n43 + 41: 0 ... 4 = `1`, `2` ... `5` | sure | window | 5 | `single-BT-BT_Spk_Gain-a`, `single-BT-BT_Spk_Gain-b`, `edited-02`, ... 148 different files in all |
| Backlight Duration | n122 + 496: 0 = `Always`, 1 ... 5 = `5s`, `10s` ... `25s`, 6 ... 10 = `1min`, `2min` ... `5min`, 11 = `15min`, 12 = `35min`, 13 = `45min`, 14 = `1Hour` | sure | window | 15 | `single-BT-Backlight_Duration-a`, `single-BT-Backlight_Duration-b`, `edited-02`, ... 148 different files in all |
| Bt Synchronization ShutDown Host | n122 + 504: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-BT-Bt_Synchronization_ShutDown_Host-a`, `edited-02`, `single-BT-Bt_Synchronization_ShutDown_Host-b`, ... 148 different files in all |
| Bt Vol A | n122 + 511: 0 ... 32 = `0`, `1` ... `32` | sure | window | 33 | `single-BT-Bt_Vol_A-a`, `single-BT-Bt_Vol_A-b`, `edited-02`, ... 148 different files in all |
| Bt Vol B | n122 + 512: 0 ... 32 = `0`, `1` ... `32` | sure | window | 33 | `single-BT-Bt_Vol_B-a`, `single-BT-Bt_Vol_B-b`, `edited-02`, ... 148 different files in all |
| Handset Long Key1 P1 | n122 + 491: see row of choices 3 | sure | window | 54 | `single-BT-Handset_Long_Key1_P1-a`, `single-BT-Handset_Long_Key1_P1-b`, `edited-02`, ... 143 different files in all |
| Handset Long Key1 P2 | n122 + 492: see row of choices 3 | sure | window | 54 | `single-BT-Handset_Long_Key1_P2-a`, `single-BT-Handset_Long_Key1_P2-b`, `edited-02`, ... 146 different files in all |
| Handset Long Key1 P3 | n122 + 493: see row of choices 3 | sure | window | 54 | `single-BT-Handset_Long_Key1_P3-a`, `single-BT-Handset_Long_Key1_P3-b`, `edited-02`, ... 145 different files in all |
| Handset Long Key2 P1 | n122 + 505: see row of choices 3 | sure | window | 54 | `single-BT-Handset_Long_Key2_P1-a`, `single-BT-Handset_Long_Key2_P1-b`, `edited-02`, ... 143 different files in all |
| Handset Long Key2 P2 | n122 + 506: see row of choices 3 | sure | window | 54 | `single-BT-Handset_Long_Key2_P2-a`, `single-BT-Handset_Long_Key2_P2-b`, `edited-02`, ... 146 different files in all |
| Handset Long Key2 P3 | n122 + 507: see row of choices 3 | sure | window | 54 | `single-BT-Handset_Long_Key2_P3-a`, `single-BT-Handset_Long_Key2_P3-b`, `edited-02`, ... 145 different files in all |
| Handset Mic Gain | n122 + 494: 0 ... 4 = `1`, `2` ... `5` | sure | window | 5 | `single-BT-Handset_Mic_Gain-a`, `single-BT-Handset_Mic_Gain-b`, `edited-10`, ... 148 different files in all |
| Handset Short Key P1 | n122 + 488: see row of choices 4 | sure | window | 57 | `single-BT-Handset_Short_Key_P1-a`, `single-BT-Handset_Short_Key_P1-b`, `edited-02`, ... 156 different files in all |
| Handset Short Key P2 | n122 + 489: see row of choices 4 | sure | window | 57 | `single-BT-Handset_Short_Key_P2-a`, `single-BT-Handset_Short_Key_P2-b`, `edited-02`, ... 156 different files in all |
| Handset Short Key P3 | n122 + 490: see row of choices 4 | sure | window | 57 | `single-BT-Handset_Short_Key_P3-a`, `single-BT-Handset_Short_Key_P3-b`, `edited-02`, ... 156 different files in all |
| Ptt Sleep Time | n122 + 459: 0 = `infinity`, 1 ... 4 = `1min`, `2min` ... `4min` | sure | window | 5 | `single-BT-Ptt_Sleep_Time-a`, `single-BT-Ptt_Sleep_Time-b`, `edited-02`, ... 148 different files in all |
| Rx Noise Reduction Level | n122 + 503: 0 = `Off`, 1 ... 9 = `1`, `2` ... `9` | sure | window | 10 | `single-BT-Rx_Noise_Reduction_Level-a`, `single-BT-Rx_Noise_Reduction_Level-b`, `edited-02`, ... 148 different files in all |
| Tx Noise Reduction Level | n122 + 508: 0 = `Off`, 1 ... 9 = `1`, `2` ... `9` | sure | window | 10 | `single-BT-Tx_Noise_Reduction_Level-a`, `single-BT-Tx_Noise_Reduction_Level-b`, `edited-02`, ... 148 different files in all |
| UpDn Kind | n122 + 497: 0 = `Channel/frequency`, 1 = `Volume` | sure | window | 2 | `single-BT-UpDn_Kind-a`, `edited-02`, `single-BT-UpDn_Kind-b`, ... 148 different files in all |
| VoxDelay | n122 + 509: 0 ... 9 = `0.5`, `1.0` ... `5.0` | sure | window | 10 | `single-BT-VoxDelay-a`, `single-BT-VoxDelay-b`, `edited-02`, ... 148 different files in all |
| VoxLevel | n122 + 510: 0 ... 8 = `1`, `2` ... `9` | sure | window | 9 | `single-BT-VoxLevel-a`, `single-BT-VoxLevel-b`, `edited-02`, ... 148 different files in all |

### DTMF Setting

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| Auto Reset Time[s] | n32 + 5: 0 ... 250 = `0`, `1` ... `250` | sure | window | 251 | `single-dtmf-Auto_Reset_Time_s-a`, `single-dtmf-Auto_Reset_Time_s-b`, `fresh-random-01`, ... 595 different files in all |
| D Code Pause | n34 + 5: 0 = `Off`, 1 ... 16 = `1Second`, `2Second` ... `16Second` | sure | window | 17 | `single-dtmf-D_Code_Pause-a`, `single-dtmf-D_Code_Pause-b`, `edited-02`, ... 140 different files in all |
| DTMF Interval Character | n32 + 0: 10 = `A`, 11 = `B`, 12 = `C`, 13 = `D`, 14 = `*`, 15 = `#` | sure | window | 6 | `single-dtmf-DTMF_Interval_Character-a`, `single-dtmf-DTMF_Interval_Character-b`, `edited-02`, ... 140 different files in all |
| DTMF Self ID | the text n33, letter `F` stands for `#`, letter `E` stands for `*` | sure | window | 89 | `single-dtmf-DTMF_Self_ID-a`, `single-dtmf-DTMF_Self_ID-b`, `edited-02`, ... 94 different files in all |
| DTMF Transmitting Time | n34 + 3: 0 = `50Millisecond`, 1 = `100Millisecond`, 2 = `200Millisecond`, 3 = `300Millisecond`, 4 = `500Millisecond` | sure | window | 5 | `single-dtmf-DTMF_Transmitting_Time-a`, `single-dtmf-DTMF_Transmitting_Time-b`, `edited-05`, ... 140 different files in all |
| Decoding Response | n32 + 2: 0 = `None`, 1 = `Beep Tone`, 2 = `Beep Tone & Respond` | sure | window | 3 | `single-dtmf-Decoding_Response-a`, `single-dtmf-Decoding_Response-b`, `edited-05`, ... 140 different files in all |
| First Digit Time[ms] | n32 + 4: 0 ... 250 = `0`, `10` ... `2500` | sure | window | 251 | `single-dtmf-First_Digit_Time_ms-a`, `single-dtmf-First_Digit_Time_ms-b`, `edited-02`, ... 345 different files in all |
| Group Code | n32 + 1: 10 = `A`, 11 = `B`, 12 = `C`, 13 = `D`, 14 = `*`, 15 = `#`, 255 = `Off` | sure | window | 7 | `single-dtmf-Group_Code-a`, `single-dtmf-Group_Code-b`, `edited-08`, ... 140 different files in all |
| M1 | the text n23 of line 1 of list DTMFEncode, letter `F` stands for `#`, letter `E` stands for `*`; no such line: empty | sure | window | 102 | `single-dtmf-M1-a`, `single-dtmf-M1-b`, `asked4-a1-b`, ... 131 different files in all |
| M10 | the text n23 of line 10 of list DTMFEncode, letter `F` stands for `#`, letter `E` stands for `*`; no such line: empty | sure | window | 93 | `single-dtmf-M10-a`, `single-dtmf-M10-b`, `asked5-1-f1`, ... 94 different files in all |
| M11 | the text n23 of line 11 of list DTMFEncode, letter `F` stands for `#`, letter `E` stands for `*`; no such line: empty | sure | window | 91 | `single-dtmf-M11-a`, `single-dtmf-M11-b`, `asked5-dtmf-b`, ... 92 different files in all |
| M12 | the text n23 of line 12 of list DTMFEncode, letter `F` stands for `#`, letter `E` stands for `*`; no such line: empty | sure | window | 92 | `single-dtmf-M12-a`, `single-dtmf-M12-b`, `asked5-1-c2-1`, ... 95 different files in all |
| M13 | the text n23 of line 13 of list DTMFEncode, letter `F` stands for `#`, letter `E` stands for `*`; no such line: empty | sure | window | 91 | `single-dtmf-M13-a`, `single-dtmf-M13-b`, `asked5-1-f2`, ... 91 different files in all |
| M14 | the text n23 of line 14 of list DTMFEncode, letter `F` stands for `#`, letter `E` stands for `*`; no such line: empty | sure | window | 88 | `single-dtmf-M14-a`, `single-dtmf-M14-b`, `asked5-dtmf-b`, ... 92 different files in all |
| M15 | the text n23 of line 15 of list DTMFEncode, letter `F` stands for `#`, letter `E` stands for `*`; no such line: empty | sure | window | 95 | `single-dtmf-M15-a`, `single-dtmf-M15-b`, `asked5-1-c2-1`, ... 97 different files in all |
| M16 | the text n23 of line 16 of list DTMFEncode, letter `F` stands for `#`, letter `E` stands for `*`; no such line: empty | sure | window | 93 | `single-dtmf-M16-a`, `single-dtmf-M16-b`, `asked5-1-f1`, ... 96 different files in all |
| M2 | the text n23 of line 2 of list DTMFEncode, letter `F` stands for `#`, letter `E` stands for `*`; no such line: empty | sure | window | 102 | `single-dtmf-M2-a`, `single-dtmf-M2-b`, `asked4-a1-b`, ... 136 different files in all |
| M3 | the text n23 of line 3 of list DTMFEncode, letter `F` stands for `#`, letter `E` stands for `*`; no such line: empty | sure | window | 106 | `single-dtmf-M3-a`, `single-dtmf-M3-b`, `asked4-a1-b`, ... 138 different files in all |
| M4 | the text n23 of line 4 of list DTMFEncode, letter `F` stands for `#`, letter `E` stands for `*`; no such line: empty | sure | window | 100 | `single-dtmf-M4-a`, `single-dtmf-M4-b`, `asked4-a1-b`, ... 104 different files in all |
| M5 | the text n23 of line 5 of list DTMFEncode, letter `F` stands for `#`, letter `E` stands for `*`; no such line: empty | sure | window | 102 | `single-dtmf-M5-a`, `single-dtmf-M5-b`, `asked4-a1-b`, ... 107 different files in all |
| M6 | the text n23 of line 6 of list DTMFEncode, letter `F` stands for `#`, letter `E` stands for `*`; no such line: empty | sure | window | 97 | `single-dtmf-M6-a`, `single-dtmf-M6-b`, `asked4-a6-k`, ... 99 different files in all |
| M7 | the text n23 of line 7 of list DTMFEncode, letter `F` stands for `#`, letter `E` stands for `*`; no such line: empty | sure | window | 91 | `single-dtmf-M7-a`, `single-dtmf-M7-b`, `asked5-3-i`, ... 93 different files in all |
| M8 | the text n23 of line 8 of list DTMFEncode, letter `F` stands for `#`, letter `E` stands for `*`; no such line: empty | sure | window | 90 | `single-dtmf-M8-a`, `single-dtmf-M8-b`, `asked5-dtmf-b`, ... 91 different files in all |
| M9 | the text n23 of line 9 of list DTMFEncode, letter `F` stands for `#`, letter `E` stands for `*`; no such line: empty | sure | window | 97 | `single-dtmf-M9-a`, `single-dtmf-M9-b`, `asked5-1-c2-1`, ... 98 different files in all |
| PTT ID | n34 + 4: 1 = ticked, 0 = not ticked; 10 = never touched, shown not ticked | sure | window | 2 | `single-dtmf-PTT_ID-a`, `edited-08`, `single-dtmf-PTT_ID-b`, ... 89 different files in all |
| PTT ID Ending(EOT) | the text n27, letter `F` stands for `#`, letter `E` stands for `*` | sure | window | 93 | `single-dtmf-PTT_ID_Ending_EOT-a`, `single-dtmf-PTT_ID_Ending_EOT-b`, `edited-02`, ... 94 different files in all |
| PTT ID Pause Time[s] | n34 + 2: 0 = `Off`, 5 ... 75 = `5`, `6` ... `75`; 76 and more = `Off` | likely | window | 99 | `edited-06`, `fresh-random-01`, `fresh-random-02`, ... 110 different files in all |
| PTT ID Starting(BOT) | the text n25, letter `F` stands for `#`, letter `E` stands for `*` | sure | window | 92 | `single-dtmf-PTT_ID_Starting_BOT-a`, `single-dtmf-PTT_ID_Starting_BOT-b`, `edited-02`, ... 94 different files in all |
| Pretime[ms] | n32 + 3: 1 ... 250 = `10`, `20` ... `2500` | sure | window | 250 | `single-dtmf-Pretime_ms-a`, `single-dtmf-Pretime_ms-b`, `edited-02`, ... 345 different files in all |
| Remotely Kill | the text n29, letter `F` stands for `#`, letter `E` stands for `*` | sure | window | 91 | `single-dtmf-Remotely_Kill-a`, `single-dtmf-Remotely_Kill-b`, `edited-02`, ... 93 different files in all |
| Remotely Stun | the text n31, letter `F` stands for `#`, letter `E` stands for `*` | sure | window | 92 | `single-dtmf-Remotely_Stun-a`, `single-dtmf-Remotely_Stun-b`, `edited-02`, ... 93 different files in all |
| Side Tone | n34 + 0: 1 = ticked, 0 = not ticked | sure | window | 2 | `single-dtmf-Side_Tone-a`, `edited-02`, `single-dtmf-Side_Tone-b`, ... 89 different files in all |
| Time-Lapse After Encode[ms] | n34 + 1: 1 ... 250 = `10`, `20` ... `2500` | sure | window | 250 | `single-dtmf-Time_Lapse_After_Encode_ms-a`, `single-dtmf-Time_Lapse_After_Encode_ms-b`, `edited-02`, ... 345 different files in all |

### Digital Func

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| Digital Monitor | n43 + 3: 0 = `Off`, 1 = `Single Slot`, 2 = `Double Slot` | sure | window | 3 | `single-Digital_Func-Digital_Monitor-a`, `single-Digital_Func-Digital_Monitor-b`, `edited-06`, ... 149 different files in all |
| Digital Monitor CC | n43 + 28: 0 = `Any`, 1 = `Same` | sure | window | 2 | `single-Digital_Func-Digital_Monitor_CC-a`, `edited-06`, `single-Digital_Func-Digital_Monitor_CC-b`, ... 151 different files in all |
| Digital Monitor ID | n43 + 29: 0 = `Any`, 1 = `Same` | sure | window | 2 | `single-Digital_Func-Digital_Monitor_ID-a`, `edited-06`, `single-Digital_Func-Digital_Monitor_ID-b`, ... 149 different files in all |
| Digital Remote Stun&Kill | n41 + 6: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-Digital_Func-Digital_Remote_Stun_Kill-a`, `edited-06`, `single-Digital_Func-Digital_Remote_Stun_Kill-b`, ... 149 different files in all |
| Filter Own ID In MissCall | n41 + 2: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-Digital_Func-Filter_Own_ID_In_MissCall-a`, `edited-06`, `single-Digital_Func-Filter_Own_ID_In_MissCall-b`, ... 149 different files in all |
| Group Call Hold Time | n38 + 37: 1 ... 30 = `1s`, `2s` ... `30s`, 31 = `30min`, 32 = `Infinite` | sure | window | 32 | `single-Digital_Func-Group_Call_Hold_Time-a`, `single-Digital_Func-Group_Call_Hold_Time-b`, `edited-06`, ... 149 different files in all |
| Manual Dial -Group TG Hold Time | n122 + 463: 1 ... 30 = `1s`, `2s` ... `30s`, 31 = `30min`, 32 = `Infinite`; 0 = never touched, shown as `1s` | sure | window | 32 | `single-Digital_Func-Manual_Dial_Group_TG_Hold_Time-a`, `single-Digital_Func-Manual_Dial_Group_TG_Hold_Time-b`, `edited-06`, ... 149 different files in all |
| Manual Dial -Private TG Hold Time | n122 + 464: 1 ... 30 = `1s`, `2s` ... `30s`, 31 = `30min`, 32 = `Infinite`; 0 = never touched, shown as `1s` | sure | window | 32 | `single-Digital_Func-Manual_Dial_Private_TG_Hold_Time-a`, `single-Digital_Func-Manual_Dial_Private_TG_Hold_Time-b`, `edited-06`, ... 149 different files in all |
| Monitor Slot Hold | n43 + 30: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-Digital_Func-Monitor_Slot_Hold-a`, `fresh-random-04`, `single-Digital_Func-Monitor_Slot_Hold-b`, ... 149 different files in all |
| Private Call Hold Time | n38 + 38: 1 ... 30 = `1s`, `2s` ... `30s`, 31 = `30min`, 32 = `Infinite` | sure | window | 32 | `single-Digital_Func-Private_Call_Hold_Time-a`, `single-Digital_Func-Private_Call_Hold_Time-b`, `edited-06`, ... 149 different files in all |
| Remote Monitor | n41 + 7: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-Digital_Func-Remote_Monitor-a`, `fresh-random-01`, `single-Digital_Func-Remote_Monitor-b`, ... 149 different files in all |
| SMS Format | n122 + 479: 0 = `M-SMS`, 1 = `H-SMS`, 2 = `DMR Standard` | sure | window | 3 | `single-Digital_Func-SMS_Format-a`, `single-Digital_Func-SMS_Format-b`, `edited-06`, ... 149 different files in all |
| TX preamble duration | n38 + 40: 0 ... 40 = `0ms`, `60ms` ... `2400ms` | sure | window | 41 | `single-Digital_Func-TX_preamble_duration-a`, `single-Digital_Func-TX_preamble_duration-b`, `edited-06`, ... 149 different files in all |
| Voice header repetitions | n122 + 513: 0 ... 6 = `2`, `3` ... `8` | sure | window | 7 | `single-Digital_Func-Voice_header_repetitions-a`, `single-Digital_Func-Voice_header_repetitions-b`, `edited-06`, ... 149 different files in all |

### Display

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| A Channel Name Color | n122 + 445: 0 = `ORANGE`, 1 = `Red`, 2 = `Yellow`, 3 = `Green`, 4 = `Turquoise`, 5 = `Blue`, 6 = `White` | sure | window | 7 | `single-Display-A_Channel_Name_Color-a`, `single-Display-A_Channel_Name_Color-b`, `edited-04`, ... 151 different files in all |
| A Zone Name Colour | n122 + 476: 0 = `ORANGE`, 1 = `Red`, 2 = `Yellow`, 3 = `Green`, 4 = `Turquoise`, 5 = `Blue`, 6 = `White` | sure | window | 7 | `single-Display-A_Zone_Name_Colour-a`, `single-Display-A_Zone_Name_Colour-b`, `edited-04`, ... 151 different files in all |
| B Channel Name Color | n122 + 467: 0 = `ORANGE`, 1 = `Red`, 2 = `Yellow`, 3 = `Green`, 4 = `Turquoise`, 5 = `Blue`, 6 = `White` | sure | window | 7 | `single-Display-B_Channel_Name_Color-a`, `single-Display-B_Channel_Name_Color-b`, `edited-06`, ... 151 different files in all |
| B Zone Name Colour | n122 + 477: 0 = `ORANGE`, 1 = `Red`, 2 = `Yellow`, 3 = `Green`, 4 = `Turquoise`, 5 = `Blue`, 6 = `White` | sure | window | 7 | `single-Display-B_Zone_Name_Colour-a`, `single-Display-B_Zone_Name_Colour-b`, `edited-11`, ... 151 different files in all |
| Backlight Delay of TX[s] | n122 + 447: 0 = `Off`, 1 ... 30 = `1`, `2` ... `30` | sure | window | 31 | `single-Display-Backlight_Delay_of_TX_s-a`, `single-Display-Backlight_Delay_of_TX_s-b`, `edited-04`, ... 151 different files in all |
| Brightness | n38 + 48: 0 ... 4 = `1`, `2` ... `5` | sure | window | 5 | `single-Display-Brightness-a`, `single-Display-Brightness-b`, `edited-06`, ... 151 different files in all |
| CH Switching Keeps Last Caller | n122 + 444: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-Display-CH_Switching_Keeps_Last_Caller-a`, `edited-11`, `single-Display-CH_Switching_Keeps_Last_Caller-b`, ... 151 different files in all |
| Call Display Mode | n43 + 34: 0 = `Name Based`, 1 = `Call Sign Based` | sure | window | 2 | `single-Display-Call_Display_Mode-a`, `edited-04`, `single-Display-Call_Display_Mode-b`, ... 151 different files in all |
| Call End Prompt Box | n41 + 4: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-Display-Call_End_Prompt_Box-a`, `edited-04`, `single-Display-Call_End_Prompt_Box-b`, ... 151 different files in all |
| Call Sign Display Color | n122 + 456: 0 = `ORANGE`, 1 = `Red`, 2 = `Yellow`, 3 = `Green`, 4 = `Turquoise`, 5 = `Blue`, 6 = `White` | sure | window | 7 | `single-Display-Call_Sign_Display_Color-a`, `single-Display-Call_Sign_Display_Color-b`, `edited-04`, ... 151 different files in all |
| Date Display Format | n122 + 486: 0 = `yyyy/m/d`, 1 = `d/m/yyyy` | sure | window | 2 | `single-Display-Date_Display_Format-a`, `edited-06`, `single-Display-Date_Display_Format-b`, ... 151 different files in all |
| Display Channel Number | n43 + 42: 0 = `Actual Channel Number`, 1 = `Sequence Number In Zone` | sure | window | 2 | `single-Display-Display_Channel_Number-a`, `edited-11`, `single-Display-Display_Channel_Number-b`, ... 151 different files in all |
| Display Current Contact | n43 + 43: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-Display-Display_Current_Contact-a`, `edited-04`, `single-Display-Display_Current_Contact-b`, ... 151 different files in all |
| Display channel type | n122 + 484, bits 01: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-Display-Display_channel_type-a`, `edited-04`, `single-Display-Display_channel_type-b`, ... 151 different files in all |
| Display color code | n122 + 484, bits 04: 0 = `Off`, 4 = `On` | sure | window | 2 | `single-Display-Display_color_code-a`, `fresh-random-01`, `single-Display-Display_color_code-b`, ... 151 different files in all |
| Display time slot | n122 + 484, bits 02: 0 = `Off`, 2 = `On` | sure | window | 2 | `single-Display-Display_time_slot-a`, `edited-04`, `single-Display-Display_time_slot-b`, ... 151 different files in all |
| Last Caller | n43 + 31: 0 = `Off`, 1 = `Display ID`, 2 = `Display Callsign`, 3 = `Show Both` | sure | window | 4 | `single-Display-Last_Caller-a`, `single-Display-Last_Caller-b`, `edited-11`, ... 151 different files in all |
| Menu Exit Time[s] | n41 + 1: 0 ... 11 = `5`, `10` ... `60` | sure | window | 12 | `single-Display-Menu_Exit_Time_s-a`, `single-Display-Menu_Exit_Time_s-b`, `edited-04`, ... 151 different files in all |
| Separate display | n122 + 443: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-Display-Separate_display-a`, `edited-06`, `single-Display-Separate_display-b`, ... 151 different files in all |
| Show Last Call On Launch | n43 + 47: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-Display-Show_Last_Call_On_Launch-a`, `edited-06`, `single-Display-Show_Last_Call_On_Launch-b`, ... 151 different files in all |
| Standby BK Picture | n122 + 471: 0 = `Default`, 1 = `Custom1`, 2 = `Custom2` | sure | window | 3 | `single-Display-Standby_BK_Picture-a`, `single-Display-Standby_BK_Picture-b`, `edited-06`, ... 151 different files in all |
| Standby Char Color | n122 + 468: 0 = `White`, 1 = `Black`, 2 = `Orange`, 3 = `Red`, 4 = `Yellow`, 5 = `Green`, 6 = `Turquoise`, 7 = `Blue` | sure | window | 8 | `single-Display-Standby_Char_Color-a`, `single-Display-Standby_Char_Color-b`, `edited-04`, ... 151 different files in all |
| Time Display | n43 + 5: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-Display-Time_Display-a`, `edited-04`, `single-Display-Time_Display-b`, ... 151 different files in all |
| Volume Bar | n43 + 1: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-Display-Volume_Bar-a`, `edited-04`, `single-Display-Volume_Bar-b`, ... 151 different files in all |

### GPS/Ranging

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| Distance Unit | n122 + 457: 0 = `Metric`, 1 = `Inch System` | sure | window | 2 | `single-GPS_Ranging-Distance_Unit-a`, `fresh-edited-01`, `single-GPS_Ranging-Distance_Unit-b`, ... 157 different files in all |
| GPS | n38 + 50: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-GPS_Ranging-GPS-a`, `fresh-random-01`, `single-GPS_Ranging-GPS-b`, ... 164 different files in all |
| GPS Mode | n122 + 462: 0 = `GPS`, 1 = `BDS`, 2 = `GPS+BDS` | sure | window | 3 | `single-GPS_Ranging-GPS_Mode-a`, `single-GPS_Ranging-GPS_Mode-b`, `fresh-edited-07`, ... 153 different files in all |
| GPS Roaming | n122 + 498: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-GPS_Ranging-GPS_Roaming-a`, `fresh-edited-11`, `edited-02`, ... 64 different files in all |
| GPS Template Information | n43 + 32: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-GPS_Ranging-GPS_Template_Information-a`, `edited-02`, `single-GPS_Ranging-GPS_Template_Information-b`, ... 152 different files in all |
| GPS Template Text | the text n105 | sure | window | 101 | `single-GPS_Ranging-GPS_Template_Text-a`, `single-GPS_Ranging-GPS_Template_Text-b`, `edited-02`, ... 102 different files in all |
| Get GPS Positioning | n41 + 8: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-GPS_Ranging-Get_GPS_Positioning-a`, `edited-02`, `single-GPS_Ranging-Get_GPS_Positioning-b`, ... 151 different files in all |
| Ranging Interval[s] | n43 + 39: 5 ... 255 = `5`, `6` ... `255` | sure | window | 251 | `single-GPS_Ranging-Ranging_Interval_s-a`, `single-GPS_Ranging-Ranging_Interval_s-b`, `edited-02`, ... 347 different files in all |
| Time Zone | n38 + 58: see row of choices 5 | sure | window | 32 | `single-GPS_Ranging-Time_Zone-a`, `single-GPS_Ranging-Time_Zone-b`, `edited-02`, ... 151 different files in all |

### Key Function

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| Forced Lock Key | n43 + 45, bits 01: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-Key_Function-Forced_Lock_Key-a`, `edited-12`, `single-Key_Function-Forced_Lock_Key-b`, ... 150 different files in all |
| Key Lock | n38 + 2: 0 = `Manual`, 1 = `Auto` | sure | window | 2 | `single-Key_Function-Key_Lock-a`, `edited-03`, `single-Key_Function-Key_Lock-b`, ... 149 different files in all |
| Keyboard Lock | n43 + 45, bits 10: 0 = `Off`, 16 = `On` | sure | window | 2 | `single-Key_Function-Keyboard_Lock-a`, `edited-01`, `single-Key_Function-Keyboard_Lock-b`, ... 149 different files in all |
| Knob Lock | n43 + 45, bits 08: 0 = `Off`, 8 = `On` | sure | window | 2 | `single-Key_Function-Knob_Lock-a`, `edited-01`, `single-Key_Function-Knob_Lock-b`, ... 150 different files in all |
| Long Key P1 | n38 + 23: see row of choices 6 | sure | window | 55 | `single-Key_Function-Long_Key_P1-a`, `single-Key_Function-Long_Key_P1-b`, `edited-01`, ... 147 different files in all |
| Long Key P2 | n38 + 24: see row of choices 7 | sure | window | 55 | `single-Key_Function-Long_Key_P2-a`, `single-Key_Function-Long_Key_P2-b`, `edited-01`, ... 148 different files in all |
| Long Key P3 | n38 + 25: see row of choices 7 | sure | window | 55 | `single-Key_Function-Long_Key_P3-a`, `single-Key_Function-Long_Key_P3-b`, `edited-01`, ... 147 different files in all |
| Long Key P4 | n38 + 26: see row of choices 7 | sure | window | 55 | `single-Key_Function-Long_Key_P4-a`, `single-Key_Function-Long_Key_P4-b`, `edited-01`, ... 144 different files in all |
| Long Key P5 | n38 + 27: see row of choices 7 | sure | window | 55 | `single-Key_Function-Long_Key_P5-a`, `single-Key_Function-Long_Key_P5-b`, `edited-01`, ... 147 different files in all |
| Long Key P6 | n38 + 28: see row of choices 7 | sure | window | 55 | `single-Key_Function-Long_Key_P6-a`, `single-Key_Function-Long_Key_P6-b`, `edited-01`, ... 145 different files in all |
| Long Key PA | n38 + 29: see row of choices 8 | sure | window | 55 | `single-Key_Function-Long_Key_PA-a`, `single-Key_Function-Long_Key_PA-b`, `edited-01`, ... 143 different files in all |
| Long Key PB | n38 + 30: see row of choices 7 | sure | window | 55 | `single-Key_Function-Long_Key_PB-a`, `single-Key_Function-Long_Key_PB-b`, `edited-01`, ... 147 different files in all |
| Long Key PC | n38 + 31: see row of choices 7 | sure | window | 55 | `single-Key_Function-Long_Key_PC-a`, `single-Key_Function-Long_Key_PC-b`, `edited-01`, ... 145 different files in all |
| Long Key PD | n38 + 32: see row of choices 7 | sure | window | 55 | `single-Key_Function-Long_Key_PD-a`, `single-Key_Function-Long_Key_PD-b`, `edited-01`, ... 143 different files in all |
| Long Key Push(CH selector) | n122 + 466: see row of choices 7 | sure | window | 55 | `single-Key_Function-Long_Key_Push_CH_selector-a`, `single-Key_Function-Long_Key_Push_CH_selector-b`, `edited-01`, ... 146 different files in all |
| Long Key Time[s] | n43 + 0: 0 ... 4 = `1`, `2` ... `5` | sure | window | 5 | `single-Key_Function-Long_Key_Time_s-a`, `single-Key_Function-Long_Key_Time_s-b`, `edited-01`, ... 149 different files in all |
| Short Key P1 | n38 + 13: see row of choices 9 | sure | window | 58 | `single-Key_Function-Short_Key_P1-a`, `single-Key_Function-Short_Key_P1-b`, `edited-01`, ... 157 different files in all |
| Short Key P2 | n38 + 14: see row of choices 9 | sure | window | 58 | `single-Key_Function-Short_Key_P2-a`, `single-Key_Function-Short_Key_P2-b`, `edited-01`, ... 157 different files in all |
| Short Key P3 | n38 + 15: see row of choices 9 | sure | window | 58 | `single-Key_Function-Short_Key_P3-a`, `single-Key_Function-Short_Key_P3-b`, `edited-01`, ... 157 different files in all |
| Short Key P4 | n38 + 16: see row of choices 9 | sure | window | 58 | `single-Key_Function-Short_Key_P4-a`, `single-Key_Function-Short_Key_P4-b`, `edited-01`, ... 157 different files in all |
| Short Key P5 | n38 + 17: see row of choices 9 | sure | window | 58 | `single-Key_Function-Short_Key_P5-a`, `single-Key_Function-Short_Key_P5-b`, `edited-01`, ... 157 different files in all |
| Short Key P6 | n38 + 18: see row of choices 9 | sure | window | 58 | `single-Key_Function-Short_Key_P6-a`, `single-Key_Function-Short_Key_P6-b`, `edited-01`, ... 157 different files in all |
| Short Key PA | n38 + 19: see row of choices 10 | sure | window | 60 | `single-Key_Function-Short_Key_PA-a`, `single-Key_Function-Short_Key_PA-b`, `edited-01`, ... 157 different files in all |
| Short Key PB | n38 + 20: see row of choices 10 | sure | window | 60 | `single-Key_Function-Short_Key_PB-a`, `single-Key_Function-Short_Key_PB-b`, `edited-01`, ... 157 different files in all |
| Short Key PC | n38 + 21: see row of choices 10 | sure | window | 60 | `single-Key_Function-Short_Key_PC-a`, `single-Key_Function-Short_Key_PC-b`, `edited-03`, ... 157 different files in all |
| Short Key PD | n38 + 22: see row of choices 10 | sure | window | 60 | `single-Key_Function-Short_Key_PD-a`, `single-Key_Function-Short_Key_PD-b`, `edited-01`, ... 157 different files in all |
| Short Key Push(CH selector) | n122 + 465: see row of choices 11 | sure | window | 57 | `single-Key_Function-Short_Key_Push_CH_selector-a`, `single-Key_Function-Short_Key_Push_CH_selector-b`, `edited-01`, ... 157 different files in all |
| Side Key Lock | n43 + 45, bits 20: 0 = `Off`, 32 = `On` | sure | window | 2 | `single-Key_Function-Side_Key_Lock-a`, `edited-03`, `single-Key_Function-Side_Key_Lock-b`, ... 149 different files in all |

### Other

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| Address Book Is Sent With Its Own Code | n122 + 432: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-Other-Address_Book_Is_Sent_With_Its_Own_Code-a`, `fresh-edited-04`, `single-Other-Address_Book_Is_Sent_With_Its_Own_Code-b`, ... 151 different files in all |
| Analog Call Hold Time[s] | n43 + 4: 0 ... 30 = `0`, `1` ... `30` | sure | window | 31 | `single-Other-Analog_Call_Hold_Time_s-a`, `single-Other-Analog_Call_Hold_Time_s-b`, `edited-07`, ... 151 different files in all |
| Encryption Type | n122 + 469: 0 = `Common`, 1 = `Extend Encryption` | sure | window | 2 | `single-Other-Encryption_Type-a`, `asked4-a5-g`, `single-Other-Encryption_Type-b`, ... 210 different files in all |
| Fan Open | n122 + 460: 0 = `Ptt`, 1 = `temperature`, 2 = `BOTH` | sure | window | 3 | `single-Other-Fan_Open-a`, `single-Other-Fan_Open-b`, `edited-07`, ... 151 different files in all |
| Frequency Step | n38 + 8: 0 = `2.5K`, 1 = `5K`, 2 = `6.25K`, 3 = `8.33K`, 4 = `10K`, 5 = `12.5K`, 6 = `20K`, 7 = `25K`, 8 = `30K`, 9 = `50K` | sure | window | 10 | `single-Other-Frequency_Step-a`, `single-Other-Frequency_Step-b`, `edited-07`, ... 151 different files in all |
| HandOpMode | n122 + 475: 0 = `Serial port detection`, 1 = `Level detection` | sure | window | 2 | `single-Other-HandOpMode-a`, `fresh-edited-02`, `single-Other-HandOpMode-b`, ... 151 different files in all |
| Language | not found in the samples; in all samples it is `English`, but whether another value can stand there isn't known | unknown | window | 1 | `single-Other-Language-a`, `single-Other-Language-b`, `edited-07`, ... 91 different files in all |
| Microphone Speaker Path | n122 + 455: 0 = `Master`, 1 = `Slave` | sure | window | 2 | `single-Other-Microphone_Speaker_Path-a`, `edited-07`, `single-Other-Microphone_Speaker_Path-b`, ... 151 different files in all |
| Priority Zone A | n43 + 25: the number of a line of list Zone, less 1: 0 in the file is line 1, 1 is line 2; shown is column "Zone Name" of that line; a line that doesn't exist, while the list has others: the first line that is there, **but only for** a line that is missing in front of the first one and a line that is missing behind the last one and a line that is missing between two others (pictures: a line that is missing in front of the first one: `asked5-1-a1-first-006`, `asked5-11-3a-first-006`, `wanted2-01-b-after-01` and others, 13 pictures of 13 samples; a line that is missing behind the last one: `asked5-1-c1-first-006`, `asked5-1-c2-2-first-006`; a line that is missing between two others: `asked5-1-b1-first-006`, `asked5-11-4a-first-004`, `wanted-02-c-5` and others, 11 pictures of 11 samples); if there is no line to choose at all: an empty box (pictures: `asked5-1-d1-first-006`, `single-Other-HandOpMode-a-0`, `single-Other-TOT_Predict-a-0` and others, 25 pictures of 25 samples) | sure | window | 50 | `single-Other-Priority_Zone_A-a`, `single-Other-Priority_Zone_A-b`, `edited-07`, ... 121 different files in all |
| Priority Zone B | n43 + 26: the number of a line of list Zone, less 1: 0 in the file is line 1, 1 is line 2; shown is column "Zone Name" of that line; a line that doesn't exist, while the list has others: the first line that is there, **but only for** a line that is missing in front of the first one and a line that is missing behind the last one and a line that is missing between two others (pictures: a line that is missing in front of the first one: `asked5-1-a1-first-006`, `asked5-11-3a-first-006`, `wanted2-01-b-after-01` and others, 13 pictures of 13 samples; a line that is missing behind the last one: `asked5-1-c1-first-006`, `asked5-1-c2-2-first-006`; a line that is missing between two others: `asked5-1-b1-first-006`, `asked5-1-e1-2-first-006`, `asked5-11-4b-first-002` and others, 6 pictures of 6 samples); if there is no line to choose at all: an empty box (pictures: `asked5-1-d1-first-006`, `single-Other-HandOpMode-a-0`, `single-Other-TOT_Predict-a-0` and others, 25 pictures of 25 samples) | sure | window | 50 | `single-Other-Priority_Zone_B-a`, `single-Other-Priority_Zone_B-b`, `edited-07`, ... 120 different files in all |
| SQL Level(A) | n38 + 9: 0 = `Off`, 1 ... 5 = `1`, `2` ... `5` | sure | window | 6 | `single-Other-SQL_Level_A-a`, `single-Other-SQL_Level_A-b`, `fresh-edited-02`, ... 151 different files in all |
| SQL Level(B) | n38 + 10: 0 = `Off`, 1 ... 5 = `1`, `2` ... `5` | sure | window | 6 | `single-Other-SQL_Level_B-a`, `single-Other-SQL_Level_B-b`, `edited-07`, ... 151 different files in all |
| Speaker Mode | n122 + 522: 0 = `Microphone`, 1 = `Radio`, 2 = `Both` | sure | window | 3 | `single-Other-Speaker_Mode-a`, `single-Other-Speaker_Mode-b`, `fresh-edited-02`, ... 151 different files in all |
| TBST | n38 + 56: 0 = `1000Hz`, 1 = `1450Hz`, 2 = `1750Hz`, 3 = `2100Hz` | sure | window | 4 | `single-Other-TBST-a`, `single-Other-TBST-b`, `fresh-edited-02`, ... 151 different files in all |
| TOT | n38 + 4: 0 = `Off`, 1 ... 8 = `30s`, `60s` ... `240s` | sure | window | 9 | `single-Other-TOT-a`, `single-Other-TOT-b`, `edited-07`, ... 151 different files in all |
| TOT Predict | n122 + 472: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-Other-TOT_Predict-a`, `fresh-edited-04`, `single-Other-TOT_Predict-b`, ... 151 different files in all |
| TOT rekey time[s] | n122 + 451: 0 = `Off`, 1 ... 255 = `1`, `2` ... `255` | sure | window | 256 | `single-Other-TOT_rekey_time_s-a`, `single-Other-TOT_rekey_time_s-b`, `edited-07`, ... 347 different files in all |
| Weather Alarm | n122 + 519: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-Other-Weather_Alarm-a`, `fresh-edited-02`, `single-Other-Weather_Alarm-b`, ... 151 different files in all |
| Weather Channel | n122 + 461: 0 ... 9 = `1`, `2` ... `10` | sure | window | 10 | `single-Other-Weather_Channel-a`, `single-Other-Weather_Channel-b`, `edited-07`, ... 151 different files in all |

### Power Save

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| Auto Shutdown | n38 + 3: 0 = `Off`, 1 = `10m`, 2 = `30m`, 3 = `60m`, 4 = `120m` | sure | window | 5 | `single-Power_Save-Auto_Shutdown-a`, `single-Power_Save-Auto_Shutdown-b`, `fresh-edited-07`, ... 160 different files in all |
| Auto Shutdown Type | n122 + 478: 0 = `is affected by call`, 1 = `is not affected by call` | sure | window | 2 | `single-Power_Save-Auto_Shutdown_Type-a`, `fresh-edited-07`, `single-Power_Save-Auto_Shutdown_Type-b`, ... 97 different files in all |

### Power-on

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| Default Startup Channel | n122 + 433: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-Power_on-Default_Startup_Channel-a`, `fresh-random-04`, `single-Power_on-Default_Startup_Channel-b`, ... 214 different files in all |
| Power-on Display, line 1 | the text n39 | sure | window | 4 | `single-Power_on-Startup_Channel_A-a`, `cell-power-on-text-2`, `cell-power-on-text-4`, ... 5 different files in all |
| Power-on Display, line 2 | the text n42 | sure | window | 4 | `single-Power_on-Startup_Channel_A-a`, `cell-power-on-text-3`, `cell-power-on-text-4`, ... 5 different files in all |
| Power-on Interface | n38 + 6: 0 = `Default Interface`, 1 = `Custom Char`, 2 = `Custom Picture` | sure | window | 3 | `single-Power_on-Power_on_Interface-a`, `single-Power_on-Power_on_Interface-b`, `edited-09`, ... 162 different files in all |
| Power-on Password | n38 + 7: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-Power_on-Power_on_Password-a`, `edited-05`, `single-Power_on-Power_on_Password-b`, ... 158 different files in all |
| Power-on Password Char | the text n40 | sure | window | 98 | `single-Power_on-Power_on_Password_Char-a`, `single-Power_on-Power_on_Password_Char-b`, `edited-05`, ... 99 different files in all |
| Startup Channel A | n122 + 436; if there is no zone at all: `VFO`, whatever member it names (pictures: `asked4-a7-l-first-002`, `asked5-1-d2-1-first-008`, `asked5-1-d2-2-first-008`). Else 0 = `VFO`, else the n-th member of the zone in n122 + 434 (if that zone doesn't exist: of the first zone that does, **but only for** a line that is missing behind the last one (pictures: `asked5-1-c1-first-008`, `asked5-1-c2-2-first-008`, `wanted2-01-c-after-02`) and a line that is missing between two others (pictures: `asked5-1-b1-first-008`, `asked5-11-4b-first-008`, `wanted-02-e-6` and others, 17 pictures of 17 samples); for a line that is missing in front of the first one it is **unknown**, no picture shows it); if the zone has fewer members: `VFO` | sure | window | 63 | `single-Power_on-Startup_Channel_A-a`, `single-Power_on-Startup_Channel_A-b`, `edited-05`, ... 104 different files in all |
| Startup Channel B | n122 + 437; if there is no zone at all: `VFO`, whatever member it names (pictures: `asked4-a7-l-first-002`, `asked5-1-d2-1-first-008`, `asked5-1-d2-2-first-008`). Else 0 = `VFO`, else the n-th member of the zone in n122 + 435 (if that zone doesn't exist: of the first zone that does, **but only for** a line that is missing behind the last one (pictures: `asked5-1-c1-first-008`, `asked5-1-c2-2-first-008`, `wanted2-01-c-after-02` and others, 4 pictures of 4 samples) and a line that is missing between two others (pictures: `asked5-1-b1-first-008`, `asked5-1-e2-first-008`, `wanted-02-c-6` and others, 9 pictures of 9 samples); for a line that is missing in front of the first one it is **unknown**, no picture shows it); if the zone has fewer members: `VFO` | sure | window | 67 | `single-Power_on-Startup_Channel_B-a`, `single-Power_on-Startup_Channel_B-b`, `edited-05`, ... 106 different files in all |
| Startup Zone A | n122 + 434: the number of a line of list Zone, less 1: 0 in the file is line 1, 1 is line 2; shown is column "Zone Name" of that line; a line that doesn't exist, while the list has others: the first line that is there, **but only for** a line that is missing in front of the first one and a line that is missing behind the last one and a line that is missing between two others (pictures: a line that is missing in front of the first one: `asked5-1-a1-first-008`, `asked5-1-a2-first-008`, `asked5-1-a3-first-008` and others, 4 pictures of 4 samples; a line that is missing behind the last one: `asked5-1-c1-first-008`, `asked5-1-c2-2-first-008`, `wanted2-01-c-after-02`; a line that is missing between two others: `asked5-1-b1-first-008`, `asked5-11-4b-first-008`, `wanted-02-e-6` and others, 17 pictures of 17 samples); if there is no line to choose at all: an empty box (pictures: `asked4-a7-k-first-002`, `cell-power-on-text-1-0`, `single-Power_on-Power_on_Password_Char-a-0` and others, 19 pictures of 15 samples) | sure | window | 55 | `single-Power_on-Startup_Zone_A-a`, `single-Power_on-Startup_Zone_A-b`, `edited-05`, ... 85 different files in all |
| Startup Zone B | n122 + 435: the number of a line of list Zone, less 1: 0 in the file is line 1, 1 is line 2; shown is column "Zone Name" of that line; a line that doesn't exist, while the list has others: the first line that is there, **but only for** a line that is missing in front of the first one and a line that is missing behind the last one and a line that is missing between two others (pictures: a line that is missing in front of the first one: `asked5-1-a1-first-008`, `asked5-1-a2-first-008`, `asked5-1-a3-first-008` and others, 4 pictures of 4 samples; a line that is missing behind the last one: `asked5-1-c1-first-008`, `asked5-1-c2-2-first-008`, `wanted2-01-c-after-02` and others, 4 pictures of 4 samples; a line that is missing between two others: `asked5-1-b1-first-008`, `asked5-1-e2-first-008`, `wanted-02-c-6` and others, 9 pictures of 9 samples); if there is no line to choose at all: an empty box (pictures: `asked4-a7-k-first-002`, `cell-power-on-text-1-0`, `single-Power_on-Power_on_Password_Char-a-0` and others, 19 pictures of 15 samples) | sure | window | 51 | `single-Power_on-Startup_Zone_B-a`, `single-Power_on-Startup_Zone_B-b`, `edited-05`, ... 81 different files in all |

### Record

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| Record Function | n38 + 46: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-Record-Record_Function-a`, `fresh-edited-11`, `single-Record-Record_Function-b`, ... 150 different files in all |

### STE

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| STE Type Of CTCSS | n38 + 35: 0 = `Off`, 1 = `Silent`, 2 = `120 Degree`, 3 = `180 Degree`, 4 = `240 Degree`, 5 = `55HZ` | sure | window | 6 | `single-STE-STE_Type_Of_CTCSS-a`, `single-STE-STE_Type_Of_CTCSS-b`, `fresh-random-03`, ... 145 different files in all |
| STE When No Signal | n38 + 36: 0 = `Off`, 1 = `55.2Hz`, 2 = `259.2Hz` | sure | window | 3 | `single-STE-STE_When_No_Signal-a`, `single-STE-STE_When_No_Signal-b`, `fresh-random-04`, ... 145 different files in all |
| Ste Time | n122 + 474: 0 ... 99 = `10MS`, `20MS` ... `1000MS` | sure | window | 100 | `single-STE-Ste_Time-a`, `single-STE-Ste_Time-b`, `fresh-random-01`, ... 341 different files in all |

### Talk Alias Settings

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| Alias Data Format | n122 + 517: 0 = `ISO 8`, 1 = `ISO 7`, 2 = `Unicode` | sure | window | 3 | `single-alias-Alias_Data_Format-a`, `single-alias-Alias_Data_Format-b`, `fresh-edited-08`, ... 136 different files in all |
| Alias Display Priority | n122 + 516: 0 = `Off`, 1 = `Contact Alias`, 2 = `Air Alias` | sure | window | 3 | `single-alias-Alias_Display_Priority-a`, `single-alias-Alias_Display_Priority-b`, `fresh-random-01`, ... 136 different files in all |

### VFO Scan

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| VFO Scan End Freq(UHF) | n43 + 10, 4 bytes: number x 1/100000, written with 5 decimals, rounded to 7 figures, then filled with zeros (all codes in the samples are within 1 of such a number; what is shown for others is unknown) | sure | window | 91 | `single-VFO_Scan-VFO_Scan_End_Freq_UHF-a`, `single-VFO_Scan-VFO_Scan_End_Freq_UHF-b`, `fresh-random-01`, ... 92 different files in all |
| VFO Scan End Freq(VHF) | n43 + 18, 4 bytes: number x 1/100000, written with 5 decimals, rounded to 7 figures, then filled with zeros (all codes in the samples are within 1 of such a number; what is shown for others is unknown) | sure | window | 89 | `single-VFO_Scan-VFO_Scan_End_Freq_VHF-a`, `single-VFO_Scan-VFO_Scan_End_Freq_VHF-b`, `fresh-random-01`, ... 92 different files in all |
| VFO Scan Start Freq(UHF) | n43 + 6, 4 bytes: number x 1/100000, written with 5 decimals, rounded to 7 figures, then filled with zeros (all codes in the samples are within 1 of such a number; what is shown for others is unknown) | sure | window | 89 | `single-VFO_Scan-VFO_Scan_Start_Freq_UHF-a`, `single-VFO_Scan-VFO_Scan_Start_Freq_UHF-b`, `fresh-random-01`, ... 92 different files in all |
| VFO Scan Start Freq(VHF) | n43 + 14, 4 bytes: number x 1/100000, written with 5 decimals, rounded to 7 figures, then filled with zeros (all codes in the samples are within 1 of such a number; what is shown for others is unknown) | sure | window | 89 | `single-VFO_Scan-VFO_Scan_Start_Freq_VHF-a`, `single-VFO_Scan-VFO_Scan_Start_Freq_VHF-b`, `fresh-random-01`, ... 92 different files in all |
| VFO Scan Type | n38 + 11: 0 = `TO`, 1 = `CO`, 2 = `SE` | sure | window | 3 | `single-VFO_Scan-VFO_Scan_Type-a`, `single-VFO_Scan-VFO_Scan_Type-b`, `fresh-random-01`, ... 146 different files in all |

### Volume/Audio

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| Ana Mic Gain | n122 + 487: 0 ... 4 = `1`, `2` ... `5` | sure | window | 5 | `single-Volume_Audio-Ana_Mic_Gain-a`, `single-Volume_Audio-Ana_Mic_Gain-b`, `edited-10`, ... 152 different files in all |
| Digi Mic Gain | n38 + 12: 0 ... 4 = `1`, `2` ... `5` | sure | window | 5 | `single-Volume_Audio-Digi_Mic_Gain-a`, `single-Volume_Audio-Digi_Mic_Gain-b`, `fresh-edited-06`, ... 152 different files in all |
| Enhanced Sound Quality | n43 + 27: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-Volume_Audio-Enhanced_Sound_Quality-a`, `fresh-edited-04`, `single-Volume_Audio-Enhanced_Sound_Quality-b`, ... 152 different files in all |
| Maximum Volume | n41 + 5: 0 = `Indoors`, 1 ... 8 = `1`, `2` ... `8` | sure | window | 9 | `single-Volume_Audio-Maximum_Volume-a`, `single-Volume_Audio-Maximum_Volume-b`, `edited-10`, ... 152 different files in all |

### Work Mode

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| Choose Working Mode | n122 + 470: 0 = `Amateur mode`, 1 = `Professional mode` | sure | window | 2 | `single-Work_Mode-Choose_Working_Mode-a`, `edited-02`, `single-Work_Mode-Choose_Working_Mode-b`, ... 150 different files in all |
| Display mode | n38 + 1: 0 = `Channel`, 1 = `Frequency` | sure | window | 2 | `single-Work_Mode-Display_mode-a`, `rehearsal3-edited-02`, `single-Work_Mode-Display_mode-b`, ... 203 different files in all |
| MEM Zone(A) | n38 + 43: the number of a line of list Zone, less 1: 0 in the file is line 1, 1 is line 2; shown is column "Zone Name" of that line; a line that doesn't exist, while the list has others: the first line that is there, **but only for** a line that is missing in front of the first one and a line that is missing between two others. For a line that is missing behind the last one it is **unknown**: no picture shows this box then (pictures: a line that is missing in front of the first one: `asked5-1-a1-first-004`, `asked5-1-a3-first-004`, `asked5-1-e1-2-first-004` and others, 8 pictures of 8 samples; a line that is missing between two others: `wanted2-03-a-after-06`, `wanted2-03-c-after-06`); if there is no line to choose at all: an empty box (pictures: `asked5-1-d1-first-004`, `asked5-1-d2-2-first-002`, `single-Work_Mode-Choose_Working_Mode-a-0` and others, 8 pictures of 8 samples) | sure | window | 46 | `single-Work_Mode-MEM_Zone_A-a`, `single-Work_Mode-MEM_Zone_A-b`, `edited-02`, ... 67 different files in all |
| MEM Zone(B) | n38 + 44: the number of a line of list Zone, less 1: 0 in the file is line 1, 1 is line 2; shown is column "Zone Name" of that line; a line that doesn't exist, while the list has others: the first line that is there, **but only for** a line that is missing in front of the first one. For a line that is missing behind the last one or a line that is missing between two others it is **unknown**: no picture shows this box then (pictures: a line that is missing in front of the first one: `asked5-1-a1-first-004`, `asked5-1-a3-first-004`, `asked5-1-e1-2-first-004` and others, 8 pictures of 8 samples); if there is no line to choose at all: an empty box (pictures: `asked5-1-d1-first-004`, `asked5-1-d2-2-first-002`, `single-Work_Mode-Choose_Working_Mode-a-0` and others, 8 pictures of 8 samples) | sure | window | 53 | `single-Work_Mode-MEM_Zone_B-a`, `single-Work_Mode-MEM_Zone_B-b`, `edited-02`, ... 76 different files in all |
| Main Channel Set | n38 + 54: 0 = `A`, 1 = `B` | sure | window | 2 | `single-Work_Mode-Main_Channel_Set-a`, `edited-02`, `single-Work_Mode-Main_Channel_Set-b`, ... 150 different files in all |
| Sub-Channel Mode | n38 + 55: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-Work_Mode-Sub_Channel_Mode-a`, `edited-02`, `single-Work_Mode-Sub_Channel_Mode-b`, ... 150 different files in all |
| VF/MR(A) | n38 + 33: 0 = `MEM`, 1 = `VFO` | sure | window | 2 | `single-Work_Mode-VF_MR_A-a`, `edited-02`, `edited-10`, ... 79 different files in all |
| VF/MR(B) | n38 + 34: 0 = `MEM`, 1 = `VFO` | sure | window | 2 | `single-Work_Mode-VF_MR_B-a`, `edited-10`, `edited-02`, ... 79 different files in all |

"5Tone Setting: Information ID NO." isn't in the file: it only chooses which line of the list 5Tone information the window shows (source: notes of the bundle).

## Lists

The number of records stands in front of the records (one byte or two, or the size in bytes; see the parts). Only lines that exist are in the file. Each record begins with the number of its line, so lines may have gaps; the records are in ascending order of that number in all samples of all lists that have one. No number is there twice. A line that was deleted or emptied is simply not there: no mark of it is left. In an empty list only the number 0 is there.

### 5Tone information

Part n6, records of n7 + n8 + n9. At most 16 records in a sample; highest line in a sample: 16. Which line it is stands in n7 + 0: the number of the line. Windows of lines that stand behind a missing one are in pictures, and show what the record of the line has, but for what is said at the fields: `asked4-a13-a-first-002`, `fresh-edited-01-5`, `fresh-random-08-77`, `fresh-random-16-77`, `random-01-77`, `random-10-77`, `random-18-77`, `rehearsal3-random-02-79`, `third-random-01-79`, `third-random-09-79`, `third-random-17-79`, `tick-01-a-77` and others, 168 pictures of 100 samples.

The window always has 16 lines. For one without a record it shows: 5Tone Setting: Information Function Option `Squelch Off`, 5Tone Setting: Information Decoding Response `None`, 5Tone Setting: Information ID empty, 5Tone Setting: Information Function Name empty.

Fields of the window:

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| Information Decoding Response | n7 + 2: 0 = `None`, 1 = `Beep Tone`, 2 = `Beep Tone & Respond` | sure | window | 5 | `single-5tone-Information_Decoding_Response-a`, `single-5tone-Information_Decoding_Response-b`, `edited-06`, ... 66 different files in all |
| Information Function Name | depends on n7 + 1 (5Tone Setting: Information Function Option): 0: the text n9, which is empty in all samples (if it isn't: unknown); 1: the text n9; 2: the text n9; 3: the text n9; 4: the text n9; 5: the text n9; 6: always an empty text | sure | window | 199 | `single-5tone-Information_Function_Name-a`, `single-5tone-Information_Function_Name-b`, `cell-5tone-information-1`, ... 113 different files in all |
| Information Function Option | n7 + 1: 0 = `Squelch Off`, 1 = `Call All`, 2 = `Emergency Alarm`, 3 = `Remotely Kill`, 4 = `Remotely Stun`, 5 = `Remotely Wake Up`, 6 = `Msg Group` | sure | window | 7 | `single-5tone-Information_Function_Name-a`, `single-5tone-Information_Function_Option-a`, `single-5tone-Information_Function_Option-b`, ... 134 different files in all |
| Information ID | the text n8 | sure | window | 145 | `single-5tone-Information_Decoding_Response-a`, `single-5tone-Information_Function_Option-a`, `single-5tone-Information_ID-b`, ... 133 different files in all |

### 5ToneEncode

Part n16, records of n17 + n18 + n19. At most 100 records in a sample; highest line in a sample: 100. Which line it is stands in n17 + 0, 2 bytes: the number of the line.

Export:

| column | name | where and how | how sure | values seen |
|---|---|---|---|---|
| 1 | NO. | the line number of the record | sure | 100 |
| 2 | Encode ID | the text n18 | sure | 1727 |
| 3 | Encode Standard | n17 + 2: 0 = `ZVEI1`, 1 = `ZVEI2`, 2 = `ZVEI3`, 3 = `PZVEI`, 4 = `DZVEI`, 5 = `PDZVEI`, 6 = `CCIR1`, 7 = `CCIR2`, 8 = `PCCIR`, 9 = `EEA`, 10 = `EURO SIGNAL`, 11 = `NATEL`, 12 = `MODAT`, 13 = `CCITT`, 14 = `EIA` | sure | 15 |
| 4 | Time Of Encode Tone[ms] | n17 + 4: number | sure | 71 |
| 5 | Name | the text n19 | sure | 2464 |

### DTMFEncode

Part n21, records of n22 + n23. At most 16 records in a sample; highest line in a sample: 16. Which line it is stands in n22 + 0: the number of the line, less 1: 0 in the file is line 1, 1 is line 2.

Export:

| column | name | where and how | how sure | values seen |
|---|---|---|---|---|
| 1 | DTMF ID | the line number of the record | sure | 16 |
| 2 | DTMF Encode | the same for all lines: from line 1, the text n23, cut to the number of letters in n22 + 1 of the line's own record | sure | 435 |

### 2ToneEncode

Part n35, records of n36 + n37. At most 24 records in a sample; highest line in a sample: 24. Which line it is stands in n36 + 0: the number of the line.

Export:

| column | name | where and how | how sure | values seen |
|---|---|---|---|---|
| 1 | NO. | the line number of the record | sure | 24 |
| 2 | 1st Tone Frequency[Hz] | n36 + 1, 2 bytes: number x 1/10, written with 1 decimals | sure | 1532 |
| 3 | 2nd Tone Frequency[Hz] | n36 + 3, 2 bytes: number x 1/10, written with 1 decimals | sure | 1549 |
| 4 | Name | the text n37 | sure | 1642 |

### HotKey_State

Part n52, records of n53 + n54. At most 32 records in a sample; highest line in a sample: 32. Which line it is stands in n53 + 0: the number of the line, less 1: 0 in the file is line 1, 1 is line 2.

Export:

| column | name | where and how | how sure | values seen |
|---|---|---|---|---|
| 1 | No. | the line number of the record | sure | 32 |
| 2 | State Content | the text n54 | sure | 2179 |

Fields of the window:

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| State Information | the text n54 | sure | export, column "State Content" | 2179 | `single-2tone-1st_Tone_Duration_s-b`, `asked4-a15-a`, `asked4-a15-b`, ... 2856 different files in all |

### HotKey_HotKey

Part n55, records of n56. At most 24 records in a sample; highest line in a sample: 24. Which line it is stands in n56 + 0: the number of the line, less 1: 0 in the file is line 1, 1 is line 2. The CPS exports these lines even if they aren't in the file, with texts of its own: line 1: `1`, `Menu`, `SMS`, `Analog`, `Off`, (empty), (as for a line that is there, see below), (empty), `Off`, `0`; line 2: `2`, `Menu`, `New SMS`, `Analog`, `Off`, (empty), (as for a line that is there, see below), (empty), `Off`, `0`; line 3: `3`, `Menu`, `Hot Text`, `Analog`, `Off`, (empty), (as for a line that is there, see below), (empty), `Off`, `0`; line 4: `4`, `Menu`, `Received SMS`, `Analog`, `Off`, (empty), (as for a line that is there, see below), (empty), `Off`, `0`; line 5: `5`, `Menu`, `Send SMS`, `Analog`, `Off`, (empty), (as for a line that is there, see below), (empty), `Off`, `0`; line 6: `6`, `Menu`, `Contact List`, `Analog`, `Off`, (empty), (as for a line that is there, see below), (empty), `Off`, `0`; line 7: `7`, `Menu`, `Manual Dial`, `Analog`, `Off`, (empty), (as for a line that is there, see below), (empty), `Off`, `0`; line 8: `8`, `Menu`, `Call Log`, `Analog`, `Off`, (empty), (as for a line that is there, see below), (empty), `Off`, `0`; line 9: `9`, `Menu`, `Dialed Call`, `Analog`, `Off`, (empty), (as for a line that is there, see below), (empty), `Off`, `0`; line 10: `10`, `Menu`, `Received Call`, `Analog`, `Off`, (empty), (as for a line that is there, see below), (empty), `Off`, `0`; line 11: `11`, `Menu`, `Missed Call`, `Analog`, `Off`, (empty), (as for a line that is there, see below), (empty), `Off`, `0`; line 12: `12`, `Menu`, `Zone`, `Analog`, `Off`, (empty), (as for a line that is there, see below), (empty), `Off`, `0`; line 13: `13`, `Menu`, `Radio Set`, `Analog`, `Off`, (empty), (as for a line that is there, see below), (empty), `Off`, `0`; line 14: `14`, `Menu`, `SMS`, `Analog`, `Off`, (empty), (as for a line that is there, see below), (empty), `Off`, `0`; line 15: `15`, `Menu`, `New SMS`, `Analog`, `Off`, (empty), (as for a line that is there, see below), (empty), `Off`, `0`; line 16: `16`, `Menu`, `Hot Text`, `Analog`, `Off`, (empty), (as for a line that is there, see below), (empty), `Off`, `0`; line 17: `17`, `Menu`, `Received SMS`, `Analog`, `Off`, (empty), (as for a line that is there, see below), (empty), `Off`, `0`; line 18: `18`, `Menu`, `Send SMS`, `Analog`, `Off`, (empty), (as for a line that is there, see below), (empty), `Off`, `0`; line 19: `19`, `Menu`, `Contact List`, `Analog`, `Off`, (empty), (as for a line that is there, see below), (empty), `Off`, `0`; line 20: `20`, `Menu`, `Manual Dial`, `Analog`, `Off`, (empty), (as for a line that is there, see below), (empty), `Off`, `0`; line 21: `21`, `Menu`, `Call Log`, `Analog`, `Off`, (empty), (as for a line that is there, see below), (empty), `Off`, `0`; line 22: `22`, `Menu`, `Dialed Call`, `Analog`, `Off`, (empty), (as for a line that is there, see below), (empty), `Off`, `0`; line 23: `23`, `Menu`, `Received Call`, `Analog`, `Off`, (empty), (as for a line that is there, see below), (empty), `Off`, `0`; line 24: `24`, `Menu`, `Missed Call`, `Analog`, `Off`, (empty), (as for a line that is there, see below), (empty), `Off`, `0`.

**The lines that aren't in the file, in the words of the window:** Hot Key: Mode `Menu` (the words of the export, which the pictures show too); Hot Key: Menu `SMS` or `New SMS` or `Hot Text` or `Received SMS` or `Send SMS` or `Contact List` or `Manual Dial` or `Call Log` or `Dialed Call` or `Received Call` or `Missed Call` or `Zone` or `Radio Set` (the words of the export, which the pictures show too); Hot Key: Call Type `Analog` (the words of the export, which the pictures show too); Hot Key: Call Object `Off` (the words of the export, which the pictures show too); Hot Key: Digi Call Type `Off` (as in the pictures); Hot Key: Content `Off` (as in the pictures).

Export:

The first line of this export has other names than its columns: `Key`, `Mode`, `Menu`, `Call Type`, `Call Object`, `Call Object Call Type`, `Call Object TG/DMR ID`, `Digi Call Type`, `Content`. The columns are counted here by their values.

| column | name | where and how | how sure | values seen |
|---|---|---|---|---|
| 1 | Key | the line number of the record | sure | 24 |
| 2 | Mode | n56 + 1: 0 = `Call`, 1 = `Menu` | sure | 2 |
| 3 | Menu | n56 + 2: 0 = `Off`, 1 = `SMS`, 2 = `New SMS`, 3 = `Hot Text`, 4 = `Received SMS`, 5 = `Send SMS`, 6 = `Contact List`, 7 = `Manual Dial`, 8 = `Call Log`, 9 = `Dialed Call`, 10 = `Received Call`, 11 = `Missed Call`, 12 = `Zone`, 13 = `Radio Set` | sure | 14 |
| 4 | Call Type | n56 + 3: 0 = `Off`, 1 = `Analog`, 2 = `Digital` | sure | 3 |
| 5 | Call Object | depends on n56 + 3: 0: always `Off`; 1: n56 + 4: 0 = `Off`, 1 ... 4 = `QuickCall 1`, `QuickCall 2` ... `QuickCall 4`; 2: n56 + 4, 2 bytes: the number of a line of list ContactTalkGroups; shown is column "Name"; 0 = `Off`; no such line: an empty text, **but only for** a line that is missing in front of the first one (exports: `asked5-11-2b`, `asked5-11-2d`, `asked5-4-c`); a line that is missing behind the last one (exports: `asked5-4-d`); a line that is missing between two others (exports: `asked4-a2-a`, `asked5-11-1a`, `asked5-4-d` and others, 22 samples); for a line that is named while the whole list is empty it is **unknown**, no sample has that | sure | 641 |
| 6 | Call Object Call Type | depends on n56 + 3: 0: always an empty text; 1: always an empty text; 2: the same for all lines: from line 1, n56 + 4, 2 bytes: the number of a line of list ContactTalkGroups; shown is column "Call Type"; 0 = an empty text; no such line: an empty text, **but only for** a line that is missing in front of the first one (exports: `asked4-a2-i`, `asked5-11-2d`); a line that is missing between two others (exports: `asked4-a2-b-1`, `asked5-4-a`, `asked5-4-d` and others, 11 samples); for a line that is missing behind the last one or a line that is named while the whole list is empty it is **unknown**, no sample has that | likely | 4 |
| 7 | Call Object TG/DMR ID | not in the record: line k shows column "Contact Call Type" of line k of list Channel; if there is no such line it isn't in the file and is unknown | sure | 4 |
| 8 | Digi Call Type | depends on n56 + 3: 0: always an empty text; 1: always an empty text; 2: the same for all lines: from line 1, n56 + 4, 2 bytes: the number of a line of list ContactTalkGroups; shown is column "Radio ID"; 0 = `-1`; no such line: `-1`, **but only for** a line that is missing in front of the first one (exports: `asked4-a2-i`, `asked5-11-2d`); a line that is missing between two others (exports: `asked4-a2-b-1`, `asked5-4-a`, `asked5-4-d` and others, 11 samples); for a line that is missing behind the last one or a line that is named while the whole list is empty it is **unknown**, no sample has that | likely | 40 |
| 9 | Content | n56 + 6: 0 = `Off`, 1 = `Group Call`, 2 = `Person Call`, 3 = `All Call`, 4 = `Hot Text`, 5 = `Call Tip`, 6 = `State Information` | sure | 7 |
| 10 | (no name) | n56 + 7: number | sure | 28 |

Fields of the window:

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| Mode | n56 + 1: 0 = `Call`, 1 = `Menu` | sure | export, column "Mode" | 2 | `asked4-a2-a`, `asked4-a2-b-1`, `asked4-a2-b-2`, ... 175 different files in all |
| Menu | n56 + 2: 0 = `Off`, 1 = `SMS`, 2 = `New SMS`, 3 = `Hot Text`, 4 = `Received SMS`, 5 = `Send SMS`, 6 = `Contact List`, 7 = `Manual Dial`, 8 = `Call Log`, 9 = `Dialed Call`, 10 = `Received Call`, 11 = `Missed Call`, 12 = `Zone`, 13 = `Radio Set` | sure | export, column "Menu" | 14 | `single-2tone-1st_Tone_Duration_s-a`, `asked4-a2-d`, `cell-hotkey-menu-1-a`, ... 4166 different files in all |
| Call Type | n56 + 3: 0 = `Off`, 1 = `Analog`, 2 = `Digital` | sure | export, column "Call Type" | 3 | `asked4-a2-a`, `cell-hotkey-call-type-0-1`, `asked4-a2-b-1`, ... 169 different files in all |
| Call Object | depends on n56 + 3: 0: always `Off`; 1: n56 + 4: 0 = `Off`, 1 ... 4 = `QuickCall 1`, `QuickCall 2` ... `QuickCall 4`; 2: n56 + 4, 2 bytes: the number of a line of list ContactTalkGroups; shown is column "Name"; 0 = `Off`; no such line: an empty text, **but only for** a line that is missing in front of the first one (exports: `asked5-11-2b`, `asked5-11-2d`, `asked5-4-c`); a line that is missing behind the last one (exports: `asked5-4-d`); a line that is missing between two others (exports: `asked4-a2-a`, `asked5-11-1a`, `asked5-4-d` and others, 22 samples); for a line that is named while the whole list is empty it is **unknown**, no sample has that. In the window: a line that is missing in front of the first one: pictures `asked5-11-2b-first-001:22`, `asked5-11-2d-first-001:13`, `asked5-4-c-first-001:2` and others, 4 lines in 3 pictures of 3 samples; a line that is missing behind the last one: pictures `asked5-4-d-first-001:7`; a line that is missing between two others: pictures `asked4-a2-a-first-001:23`, `asked5-11-1a-first-001:12`, `asked5-4-d-first-001:1` and others, 150 lines in 22 pictures of 22 samples | sure | export, column "Call Object" | 641 | `asked4-a2-a`, `asked4-a2-b-1`, `asked4-a2-c`, ... 166 different files in all |
| Digi Call Type | n56 + 6: 0 = `Off`, 1 = `Group Call`, 2 = `Person Call`, 3 = `All Call`, 4 = `Hot Text`, 5 = `Call Tip`, 6 = `State Information`. **What the box shows depends on another setting.** It shows just this for: `Off` if Hot Key: Call Object in n56 + 4, 2 bytes names no line (0) or a line that is there with `All Call` in "Call Type" or a line that is there with `Group Call` in "Call Type" or a line that is there with `Private Call` in "Call Type" or a line that is missing between two others, in list ContactTalkGroups, or Hot Key: Call Type in n56 + 3 isn't 2 (Digital), so that the place holds something else (pictures: `asked4-a2-a-first-001:10`, `asked5-4-a-first-001:10`, `cell-hotkey-call-type-1-3-table-0:3` and others, 215 lines in 88 pictures of 44 samples); `Group Call` if Hot Key: Call Object in n56 + 4, 2 bytes names a line that is there with `Group Call` in "Call Type", in list ContactTalkGroups, with 2 (Digital) in n56 + 3 (pictures: `asked4-a2-a-first-001:1`, `asked5-10-3a-first-001:2`, `asked5-4-b-first-001:13` and others, 119 lines in 69 pictures of 22 samples); `Person Call` if Hot Key: Call Object in n56 + 4, 2 bytes names a line that is there with `Private Call` in "Call Type", in list ContactTalkGroups, with 2 (Digital) in n56 + 3 (pictures: `asked4-a2-b-1-first-001:15`, `asked5-10-3a-first-001:14`, `asked5-4-b-first-001:14` and others, 108 lines in 66 pictures of 23 samples); `All Call` if Hot Key: Call Object in n56 + 4, 2 bytes names a line that is there with `All Call` in "Call Type", in list ContactTalkGroups, with 2 (Digital) in n56 + 3 (pictures: `asked4-a2-a-first-001:8`, `asked5-4-b-first-001:15`, `asked5-4-e-first-001:15` and others, 79 lines in 43 pictures of 11 samples); `Hot Text` and `Call Tip` if Hot Key: Call Object in n56 + 4, 2 bytes names no line (0) or a line that is there with `All Call` in "Call Type" or a line that is there with `Group Call` in "Call Type" or a line that is there with `Private Call` in "Call Type" or a line that is missing between two others, in list ContactTalkGroups, with 2 (Digital) in n56 + 3 (pictures: `asked4-a2-a-first-001:11`, `asked5-10-3b-first-001:22`, `cell-hotkey-content-2-99-3-table-0:3` and others, 282 lines in 99 pictures of 44 samples); `State Information` if Hot Key: Call Object in n56 + 4, 2 bytes names no line (0) or a line that is there with `All Call` in "Call Type" or a line that is there with `Group Call` in "Call Type" or a line that is there with `Private Call` in "Call Type" or a line that is missing in front of the first one or a line that is missing between two others, in list ContactTalkGroups, with 2 (Digital) in n56 + 3 (pictures: `asked4-a2-a-first-001:22`, `asked4-a8-b-first-001:14`, `cell-hotkey-content-4-40-3-table-0:3` and others, 148 lines in 88 pictures of 38 samples). It shows **`Off`** instead of `Group Call` if Hot Key: Call Object in n56 + 4, 2 bytes names no line (0) or a line that is missing in front of the first one or a line that is missing between two others or a line that is missing behind the last one, in list ContactTalkGroups, with 2 (Digital) in n56 + 3 (pictures: `asked4-a2-b-1-first-001:4`, `asked4-a2-i-first-001:3`, `asked5-4-b-first-001:1` and others, 117 lines in 50 pictures of 16 samples); **`Person Call`** instead of `Group Call` if Hot Key: Call Object in n56 + 4, 2 bytes names a line that is there with `Private Call` in "Call Type", in list ContactTalkGroups, with 2 (Digital) in n56 + 3 (pictures: `asked4-a2-b-2-first-001:10`, `asked4-a2-c-first-001:1`, `asked4-a2-i-first-001:8` and others, 24 lines in 12 pictures of 4 samples); **`Off`** instead of `Person Call` if Hot Key: Call Object in n56 + 4, 2 bytes names no line (0) or a line that is missing in front of the first one or a line that is missing between two others, in list ContactTalkGroups, with 2 (Digital) in n56 + 3 (pictures: `asked4-a2-b-1-first-001:10`, `asked4-a2-g-2-first-001:1`, `asked5-4-a-first-001:2` and others, 140 lines in 56 pictures of 16 samples); **`Group Call`** instead of `Person Call` and `All Call` if Hot Key: Call Object in n56 + 4, 2 bytes names a line that is there with `Group Call` in "Call Type", in list ContactTalkGroups, with 2 (Digital) in n56 + 3 (pictures: `asked4-a2-a-first-001:7`, `asked4-a2-c-first-001:12`, `asked4-a2-d-first-001:7` and others, 8 pictures of 4 samples); **`Off`** instead of `All Call` if Hot Key: Call Object in n56 + 4, 2 bytes names no line (0) or a line that is missing between two others, in list ContactTalkGroups, with 2 (Digital) in n56 + 3 (pictures: `asked4-a2-b-1-first-001:1`, `asked4-a2-g-1-first-001:13`, `asked5-4-c-first-001:3` and others, 124 lines in 48 pictures of 12 samples). For `Group Call` that shows `Off` there are 32 lines with a picture of the window before any key or click (for example asked4-a2-f (line 1)) (4 combinations of these settings, the rarest with 1 line). For `All Call` that shows `Off` there are 26 lines with a picture of the window before any key or click (for example asked4-a2-b-1 (line 1)) (2 combinations of these settings, the rarest with 3 lines). For `Person Call` that shows `Off` there are 34 lines with a picture of the window before any key or click (for example asked4-a2-b-1 (line 9)) (3 combinations of these settings, the rarest with 1 line). For `Person Call` that shows `Group Call` there is a picture of a window before any key or click (for example asked4-a2-a (line 7)). **Only this one line shows it**, so it isn't settled that nothing else of the line matters. For `All Call` that shows `Group Call` there are 3 lines with a picture of the window before any key or click (for example asked4-a2-c (line 12)). For `Group Call` that shows `Person Call` there are 6 lines with a picture of the window before any key or click (for example asked4-a2-b-2 (line 10)). Else: unknown | likely | window, column "Content" (other words than the window) | 7 | `asked4-a2-a`, `asked4-a2-b-1`, `asked4-a2-b-2`, ... 145 different files in all |
| Content | depends on n56 + 6 (Hot Key: Digi Call Type): 0: always `Off`; 1: always `Off`; 2: always `Off`; 3: n56 + 7: 0 = `Off`; 4: n56 + 7: the number of a line of list PrefabricatedSMS; shown is column "Text"; 0 = `Off`; a line that is missing between two others: `Off` (pictures: `asked4-a8-a-first-001:13`, `asked5-4-a-first-001:23`, `asked5-4-d-first-001:23` and others, 50 lines in 42 pictures of 9 samples); for a line that is missing in front of the first one or a line that is missing behind the last one or a line that is named while the whole list is empty it is **unknown**, no picture shows the box then; 5: always `Off`; 6: n56 + 7: the number of a line of list HotKey_State; shown is column "State Content"; 0 = `Off`; a line that is missing between two others: `Off` (pictures: `asked4-a8-b-first-001:14`, `asked5-4-b-first-001:24`, `asked5-4-d-first-001:24` and others, 40 lines in 38 pictures of 7 samples); for a line that is missing in front of the first one or a line that is missing behind the last one or a line that is named while the whole list is empty it is **unknown**, no picture shows the box then | sure | window, column "" (other words than the window) | 28 | `asked4-a2-a`, `asked4-a2-b-1`, `asked4-a2-c`, ... 67 different files in all |

### Channel

Part n57, records of n58 + n59 + n60. At most 4002 records in a sample; highest line in a sample: 4002. Which line it is stands in n58 + 0, 2 bytes: the number of the line, less 1: 0 in the file is line 1, 1 is line 2. Windows of lines that stand behind a missing one are in pictures, and show what the record of the line has, but for what is said at the fields: `asked4-a1-a-first-001`, `asked4-a15-b-first-002`, `asked5-1-a3-first-016`, `asked5-1-f1-first-001`, `asked5-3-f-first-001`, `asked5-vfo-a-first-001`, `third-edited-01-first-022`, `third-edited-12-first-024`, `third-random-03-first-114`, `third-random-14-first-114`, `tick-01-c-look-012-0`, `wanted-03-contact-b-0` and others, 1567 pictures of 136 samples.

**The window of line 4001 (Channel VFO A).** The first table below holds for the export of this line as for all others. Its window is known only as far as pictures of this line show it (`third-edited-04-first-043`, `third-edited-06-first-043`, `third-random-09-first-131`, `third-long-03-first-021`, `third-random-24-first-134`, `asked4-a1-a-first-001`, `asked4-a1-a-first-002`, `asked4-a1-b-first-001`, `asked4-a1-b-first-002`, `asked4-a1-c-first-001`, `asked4-a1-c-first-002`, `asked4-a1-d-first-001`, `asked4-a1-d-first-002`, `asked5-3-a-first-001`, `asked5-3-a-first-002`, `asked5-3-a-first-007`, `asked5-3-a-first-008`, `asked5-3-b-first-001`, `asked5-3-b-first-002`, `asked5-3-b-first-007`, `asked5-3-b-first-008`, `asked5-3-c-first-001`, `asked5-3-c-first-002`, `asked5-3-c-first-007`, `asked5-3-c-first-008`, `asked5-3-d-first-001`, `asked5-3-d-first-002`, `asked5-3-d-first-007`, `asked5-3-d-first-008`, `asked5-3-e-first-001`, `asked5-3-e-first-002`, `asked5-3-e-first-007`, `asked5-3-e-first-008`, `asked5-3-f-first-001`, `asked5-3-f-first-002`, `asked5-3-f-first-007`, `asked5-3-f-first-008`, `asked5-3-g-first-001`, `asked5-3-g-first-002`, `asked5-3-g-first-007`, `asked5-3-g-first-008`, `asked5-3-h-first-001`, `asked5-3-h-first-002`, `asked5-3-h-first-007`, `asked5-3-h-first-008`, `asked5-3-i-first-001`, `asked5-3-i-first-002`, `asked5-3-i-first-007`, `asked5-3-i-first-008`, `asked5-vfo-a-first-001`, `asked5-vfo-a-first-002`, `asked5-vfo-a-first-003`, `asked5-vfo-a-first-004`, `asked5-vfo-b-first-001`, `asked5-vfo-b-first-002`, `asked5-vfo-b-first-003`, `asked5-vfo-b-first-004`): each field of the second table is as said there, for every value that it can have, or else it is **unknown** in this line under this condition: "2TONE Decode" unless it names a line, while the whole list is empty (it shows an empty box) or 0, which is no line at all or a line that is there, in list 2Tone decode: no picture of these two lines shows another case; "2Tone ID" unless it names a line that is there or a line, while the whole list is empty (it shows an empty box), in list 2ToneEncode: no picture of these two lines shows another case; "5Tone ID" unless it names a line that is there or a line, while the whole list is empty (it shows an empty box), in list 5ToneEncode: no picture of these two lines shows another case; "AES Digital Encryption" never; "APRS RX" never; "APRS Report Type" never; "ARC4 Encryption Code" never; "Analog APRS PTT Mode" never; "Analog APRS Report Freq" never; "Auto Scan" never; "BT Hands Free" never; "Band Width" unless it has `12.5K`; or it has `25K` and Channel: Channel Type in n58 + 11 is 0 (A-Analog): no picture of these two lines shows another case; "Busy Lock/TX Permit" never; "CTCSS/DCS Decode" never; "CTCSS/DCS Encode" never; "Call Confirmation" never; "Channel Name" unless it is `Channel VFO A` or `Channel VFO B`: no picture of these two lines shows another value; "Channel Type" never; "Color Code" unless it has `0` or `1` or `2` or `3` or `4` or `5` or `6` or `7` or `8` or `9` or `10` or `11` or `12` or `13` or `14`; or it has `15` and export column "DMR MODE" in n60 + 17 is one of 0, 1: no picture of these two lines shows another case; "Compander" never; "Correct Frequency[Hz]" never; "Custom CTCSS" never; "Custom Scrambler" unless it is `2.6k` or `1.7k`: no picture of these two lines shows another value; "DMR MODE" unless it has `DMO/simplex` and export column "Simplex" in n60 + 2 is 0 (Off); or it has `DMO/simplex` or `DCDM/Double Slot` or `DCDM TS split` and export column "Simplex" in n60 + 2 is 1 (On): no picture of these two lines shows another case; "DTMF ID" unless it names a line, while the whole list is empty (it shows an empty box) or a line that is there, in list DTMFEncode: no picture of these two lines shows another case; "DataACK Disable" never; "Decode Tone" never; "Digital APRS PTT Mode" never; "Digital APRS Report Channel" never; "Digital Encryption" unless it is `Off`: no picture of these two lines shows another value; "Encode Tone" never; "Exclude Channel From Roaming" never; "Extend Encryption Type" never; "Multiple key" never; "Optional Signal" unless it has `Off`; or it has `DTMF` or `2Tone` or `5Tone` and Channel: Channel Type in n58 + 11 is one of 0 (A-Analog), 1 (D-Digital): no picture of these two lines shows another case; "PTT ID" never; "PTT Prohibit" never; "R5ToneEot" unless it names a line that is missing in front of the first one or a line, while the whole list is empty (it shows `customize`) or a line that is there, in list 5ToneEncode: no picture of these two lines shows another case; "R5toneBot" unless it names a line that is missing in front of the first one or a line, while the whole list is empty (it shows `customize`) or a line that is there, in list 5ToneEncode: no picture of these two lines shows another case; "Radio ID" unless it names a line that is there or a line, while the whole list is empty (it shows an empty box), in list RadioIDList: no picture of these two lines shows another case; "Random key" never; "Ranging" never; "Receive Frequency" never; "Receive Group List" unless it names `None` or a line that is there, in list ReceiveGroupCallList: no picture of these two lines shows another case; "Reverse" never; "SMS Confirmation" never; "SMS Forbid" never; "Scan List" unless it names `None` or a line that is there, in list ScanList: no picture of these two lines shows another case; "Scrambler Set" never; "Send Talker Alias" never; "Slot" never; "Squelch Mode" unless it has `Carrier`; or it has `CTCSS/DCS` and Channel: CTCSS/DCS Encode in n58 + 22 is not 0 (Off) and Channel: Reverse in n58 + 14 is 1 (ticked); or it has `CTCSS/DCS` and Channel: CTCSS/DCS Decode in n58 + 18 is not 0 (Off) and Channel: Reverse in n58 + 14 is 0 (not ticked); or it has `Optional Signal` and export column "Optional Signal" in n58 + 36 is not 0 (Off) and Channel: Channel Type in n58 + 11 is one of 0 (A-Analog), 1 (D-Digital); or it has `CTC/DCS&Optional Signal` or `CTC/DCS|Optional Signal` and Channel: CTCSS/DCS Encode in n58 + 22 is not 0 (Off) and Channel: Reverse in n58 + 14 is 1 (ticked) and export column "Optional Signal" in n58 + 36 is not 0 (Off) and Channel: Channel Type in n58 + 11 is one of 0 (A-Analog), 1 (D-Digital); or it has `CTC/DCS&Optional Signal` or `CTC/DCS|Optional Signal` and Channel: CTCSS/DCS Decode in n58 + 18 is not 0 (Off) and Channel: Reverse in n58 + 14 is 0 (not ticked) and export column "Optional Signal" in n58 + 36 is not 0 (Off) and Channel: Channel Type in n58 + 11 is one of 0 (A-Analog), 1 (D-Digital): no picture of these two lines shows another case; "TDMA Adaptive" never; "TX Interrupt" unless it is `Off` or `Low priority`: no picture of these two lines shows another value; "Talk Around(Simplex)" unless it has a tick and Channel: Reverse in n58 + 14 is 0 (not ticked); or it has no tick: no picture of these two lines shows another case; "Transmit Frequency" never; "Transmit Power" never; "Work Alone" never.

**The window of line 4002 (Channel VFO B).** The first table below holds for the export of this line as for all others. Its window is known only as far as pictures of this line show it (`third-edited-04-first-043`, `third-edited-06-first-043`, `third-random-09-first-131`, `third-long-03-first-021`, `third-random-24-first-134`, `asked4-a1-a-first-001`, `asked4-a1-a-first-002`, `asked4-a1-b-first-001`, `asked4-a1-b-first-002`, `asked4-a1-c-first-001`, `asked4-a1-c-first-002`, `asked4-a1-d-first-001`, `asked4-a1-d-first-002`, `asked5-3-a-first-001`, `asked5-3-a-first-002`, `asked5-3-a-first-007`, `asked5-3-a-first-008`, `asked5-3-b-first-001`, `asked5-3-b-first-002`, `asked5-3-b-first-007`, `asked5-3-b-first-008`, `asked5-3-c-first-001`, `asked5-3-c-first-002`, `asked5-3-c-first-007`, `asked5-3-c-first-008`, `asked5-3-d-first-001`, `asked5-3-d-first-002`, `asked5-3-d-first-007`, `asked5-3-d-first-008`, `asked5-3-e-first-001`, `asked5-3-e-first-002`, `asked5-3-e-first-007`, `asked5-3-e-first-008`, `asked5-3-f-first-001`, `asked5-3-f-first-002`, `asked5-3-f-first-007`, `asked5-3-f-first-008`, `asked5-3-g-first-001`, `asked5-3-g-first-002`, `asked5-3-g-first-007`, `asked5-3-g-first-008`, `asked5-3-h-first-001`, `asked5-3-h-first-002`, `asked5-3-h-first-007`, `asked5-3-h-first-008`, `asked5-3-i-first-001`, `asked5-3-i-first-002`, `asked5-3-i-first-007`, `asked5-3-i-first-008`, `asked5-vfo-a-first-001`, `asked5-vfo-a-first-002`, `asked5-vfo-a-first-003`, `asked5-vfo-a-first-004`, `asked5-vfo-b-first-001`, `asked5-vfo-b-first-002`, `asked5-vfo-b-first-003`, `asked5-vfo-b-first-004`): each field of the second table is as said there, for every value that it can have, or else it is **unknown** in this line under this condition: "2TONE Decode" unless it names a line, while the whole list is empty (it shows an empty box) or 0, which is no line at all or a line that is there, in list 2Tone decode: no picture of these two lines shows another case; "2Tone ID" unless it names a line that is there or a line, while the whole list is empty (it shows an empty box), in list 2ToneEncode: no picture of these two lines shows another case; "5Tone ID" unless it names a line that is there or a line, while the whole list is empty (it shows an empty box), in list 5ToneEncode: no picture of these two lines shows another case; "AES Digital Encryption" never; "APRS RX" never; "APRS Report Type" never; "ARC4 Encryption Code" never; "Analog APRS PTT Mode" never; "Analog APRS Report Freq" never; "Auto Scan" never; "BT Hands Free" never; "Band Width" unless it has `12.5K`; or it has `25K` and Channel: Channel Type in n58 + 11 is 0 (A-Analog): no picture of these two lines shows another case; "Busy Lock/TX Permit" never; "CTCSS/DCS Decode" never; "CTCSS/DCS Encode" never; "Call Confirmation" never; "Channel Name" unless it is `Channel VFO A` or `Channel VFO B`: no picture of these two lines shows another value; "Channel Type" never; "Color Code" unless it has `0` or `1` or `2` or `3` or `4` or `5` or `6` or `7` or `8` or `9` or `10` or `11` or `12` or `13` or `14`; or it has `15` and export column "DMR MODE" in n60 + 17 is one of 0, 1: no picture of these two lines shows another case; "Compander" never; "Correct Frequency[Hz]" never; "Custom CTCSS" never; "Custom Scrambler" unless it is `2.6k` or `1.7k`: no picture of these two lines shows another value; "DMR MODE" unless it has `DMO/simplex` and export column "Simplex" in n60 + 2 is 0 (Off); or it has `DMO/simplex` or `DCDM/Double Slot` or `DCDM TS split` and export column "Simplex" in n60 + 2 is 1 (On): no picture of these two lines shows another case; "DTMF ID" unless it names a line, while the whole list is empty (it shows an empty box) or a line that is there, in list DTMFEncode: no picture of these two lines shows another case; "DataACK Disable" never; "Decode Tone" never; "Digital APRS PTT Mode" never; "Digital APRS Report Channel" never; "Digital Encryption" unless it is `Off`: no picture of these two lines shows another value; "Encode Tone" never; "Exclude Channel From Roaming" never; "Extend Encryption Type" never; "Multiple key" never; "Optional Signal" unless it has `Off`; or it has `DTMF` or `2Tone` or `5Tone` and Channel: Channel Type in n58 + 11 is one of 0 (A-Analog), 1 (D-Digital): no picture of these two lines shows another case; "PTT ID" never; "PTT Prohibit" never; "R5ToneEot" unless it names a line that is missing in front of the first one or a line, while the whole list is empty (it shows `customize`) or a line that is there, in list 5ToneEncode: no picture of these two lines shows another case; "R5toneBot" unless it names a line that is missing in front of the first one or a line, while the whole list is empty (it shows `customize`) or a line that is there, in list 5ToneEncode: no picture of these two lines shows another case; "Radio ID" unless it names a line that is there or a line, while the whole list is empty (it shows an empty box), in list RadioIDList: no picture of these two lines shows another case; "Random key" never; "Ranging" never; "Receive Frequency" never; "Receive Group List" unless it names `None` or a line that is there, in list ReceiveGroupCallList: no picture of these two lines shows another case; "Reverse" never; "SMS Confirmation" never; "SMS Forbid" never; "Scan List" unless it names `None` or a line that is there, in list ScanList: no picture of these two lines shows another case; "Scrambler Set" never; "Send Talker Alias" never; "Slot" never; "Squelch Mode" unless it has `Carrier`; or it has `CTCSS/DCS` and Channel: CTCSS/DCS Encode in n58 + 22 is not 0 (Off) and Channel: Reverse in n58 + 14 is 1 (ticked); or it has `CTCSS/DCS` and Channel: CTCSS/DCS Decode in n58 + 18 is not 0 (Off) and Channel: Reverse in n58 + 14 is 0 (not ticked); or it has `Optional Signal` and export column "Optional Signal" in n58 + 36 is not 0 (Off) and Channel: Channel Type in n58 + 11 is one of 0 (A-Analog), 1 (D-Digital); or it has `CTC/DCS&Optional Signal` or `CTC/DCS|Optional Signal` and Channel: CTCSS/DCS Encode in n58 + 22 is not 0 (Off) and Channel: Reverse in n58 + 14 is 1 (ticked) and export column "Optional Signal" in n58 + 36 is not 0 (Off) and Channel: Channel Type in n58 + 11 is one of 0 (A-Analog), 1 (D-Digital); or it has `CTC/DCS&Optional Signal` or `CTC/DCS|Optional Signal` and Channel: CTCSS/DCS Decode in n58 + 18 is not 0 (Off) and Channel: Reverse in n58 + 14 is 0 (not ticked) and export column "Optional Signal" in n58 + 36 is not 0 (Off) and Channel: Channel Type in n58 + 11 is one of 0 (A-Analog), 1 (D-Digital): no picture of these two lines shows another case; "TDMA Adaptive" never; "TX Interrupt" unless it is `Off` or `Low priority`: no picture of these two lines shows another value; "Talk Around(Simplex)" unless it has a tick and Channel: Reverse in n58 + 14 is 0 (not ticked); or it has no tick: no picture of these two lines shows another case; "Transmit Frequency" never; "Transmit Power" never; "Work Alone" never.

Export:

| column | name | where and how | how sure | values seen |
|---|---|---|---|---|
| 1 | No. | the line number of the record | sure | 4002 |
| 2 | Channel Name | the text n59 | sure | 22134 |
| 3 | Receive Frequency | n58 + 2, 4 bytes: number x 1/100000, written with 5 decimals | sure | 17490 |
| 4 | Transmit Frequency | A (n58 + 2, 4 bytes: number x 1/100000, written with 5 decimals) plus or minus B (n58 + 7, 4 bytes: number x 1/100000, written with 5 decimals); sign: n58 + 6: 0 = `0`, 1 = `+`, 2 = `-`; 0 = just A. Written with 5 decimals | sure | 17450 |
| 5 | Channel Type | n58 + 11: 0 = `A-Analog`, 1 = `D-Digital`, 2 = `A+D TX A`, 3 = `D+A TX D` | sure | 4 |
| 6 | Transmit Power | n58 + 12: 0 = `Low`, 1 = `Mid`, 2 = `High`, 3 = `Turbo` | sure | 4 |
| 7 | Band Width | n58 + 13: 0 = `12.5K`, 1 = `25K` | sure | 2 |
| 8 | CTCSS/DCS Decode | depends on n58 + 18: see row of choices 12 | sure | 1076 |
| 9 | CTCSS/DCS Encode | depends on n58 + 22: see row of choices 13 | sure | 1076 |
| 10 | Contact | n58 + 28, 2 bytes: the number of a line of list ContactTalkGroups, less 1: 0 in the file is line 1, 1 is line 2; shown is column "Name"; no such line: an empty text, **but only for** a line that is missing in front of the first one (exports: `asked5-1-a1`, `asked5-1-a3`, `asked5-11-2d` and others, 8 samples); a line that is missing behind the last one (exports: `asked5-1-c1`); a line that is missing between two others (exports: `asked5-1-b1`, `rehearsal3-edited-02`, `third-edited-06` and others, 20 samples); a line that is named while the whole list is empty (exports: `text-contact-Name-empty`); for  it is **unknown**, no sample has that | sure | 6259 |
| 11 | Contact Call Type | n58 + 28, 2 bytes: the number of a line of list ContactTalkGroups, less 1: 0 in the file is line 1, 1 is line 2; shown is column "Call Type"; no such line: an empty text, **but only for** a line that is missing in front of the first one (exports: `asked5-1-a1`, `asked5-1-a3`, `asked5-11-2d` and others, 8 samples); a line that is missing behind the last one (exports: `asked5-1-c1`); a line that is missing between two others (exports: `asked5-1-b1`, `rehearsal3-edited-02`, `third-edited-06` and others, 20 samples); a line that is named while the whole list is empty (exports: `text-contact-Name-empty`); for  it is **unknown**, no sample has that | sure | 4 |
| 12 | Contact TG/DMR ID | n58 + 28, 2 bytes: the number of a line of list ContactTalkGroups, less 1: 0 in the file is line 1, 1 is line 2; shown is column "Radio ID"; no such line: `-1`, **but only for** a line that is missing in front of the first one (exports: `asked5-1-a1`, `asked5-1-a3`, `asked5-11-2d` and others, 8 samples); a line that is missing behind the last one (exports: `asked5-1-c1`); a line that is missing between two others (exports: `asked5-1-b1`, `rehearsal3-edited-02`, `third-edited-06` and others, 20 samples); a line that is named while the whole list is empty (exports: `text-contact-Name-empty`); for  it is **unknown**, no sample has that | sure | 6200 |
| 13 | Radio ID | n58 + 30: the number of a line of list RadioIDList, less 1: 0 in the file is line 1, 1 is line 2; shown is column "Name"; no such line: an empty text, **but only for** a line that is missing in front of the first one (exports: `asked5-3-c`, `asked5-3-e`, `asked5-3-g` and others, 6 samples); a line that is named while the whole list is empty (exports: `allcall-a`, `number-dtmf-M9-short`, `single-BT-Backlight_Duration-a` and others, 1331 samples); for a line that is missing behind the last one or a line that is missing between two others it is **unknown**, no sample has that | sure | 1338 |
| 14 | Busy Lock/TX Permit | depends on n58 + 11: 0: n58 + 32: 0 = `Off`, 1 = `Different CDT`, 2 = `Channel Free`, 3 = `Off`; 1: n58 + 32: 0 = `Always`, 1 = `ChannelFree`, 2 = `Different Color Code`, 3 = `Same Color Code`; 2: n58 + 32: 0 = `Off`, 1 = `Different CDT`, 2 = `Channel Free`, 3 = `Off`; 3: n58 + 32: 0 = `Always`, 1 = `ChannelFree`, 2 = `Different Color Code`, 3 = `Same Color Code` | sure | 7 |
| 15 | Squelch Mode | n58 + 33: 0 = `Carrier`, 1 = `CTCSS/DCS`, 2 = `Optional Signal`, 3 = `CTC/DCS&Optional Signal`, 4 = `CTC/DCS\|Optional Signal` | sure | 5 |
| 16 | Optional Signal | n58 + 36: 0 = `Off`, 1 = `DTMF`, 2 = `2Tone`, 3 = `5Tone` | sure | 4 |
| 17 | DTMF ID | n58 + 39: number + 1 | sure | 16 |
| 18 | 2Tone ID | n58 + 37: number + 1 | sure | 22 |
| 19 | 5Tone ID | n58 + 38: number + 1 | sure | 38 |
| 20 | PTT ID | n58 + 31: 0 = `Off`, 1 = `Start`, 2 = `End`, 3 = `Start&End` | sure | 4 |
| 21 | Color Code | n58 + 40: number | sure | 16 |
| 22 | Slot | n58 + 41: 0 = `1`, 1 = `2` | sure | 2 |
| 23 | Scan List | n58 + 34: the number of a line of list ScanList, less 1: 0 in the file is line 1, 1 is line 2; shown is column "Scan List Name"; 255 = `None`; no such line: `None`, **but only for** a line that is named while the whole list is empty (exports: `wanted2-03-a`, `wanted2-03-c`); for a line that is missing in front of the first one or a line that is missing behind the last one or a line that is missing between two others it is **unknown**, no sample has that | sure | 867 |
| 24 | Receive Group List | n58 + 35: the number of a line of list ReceiveGroupCallList; shown is column "Group Name"; 0 = `None` | sure | 1197 |
| 25 | PTT Prohibit | n58 + 15: 0 = `Off`, 1 = `On` | sure | 2 |
| 26 | Reverse | n58 + 14: 0 = `Off`, 1 = `On` | sure | 2 |
| 27 | TDMA | n58 + 42: 0 = `Off`, 1 = `On`, 2 = `Off` | sure | 2 |
| 28 | TDMA Adaptive | n58 + 43: 0 = `Off`, 1 = `On` | sure | 2 |
| 29 | AES Digital Encryption | not found in the samples; in all samples it is `Normal Encryption`, but whether another value can stand there isn't known | unknown | 1 |
| 30 | Digital Encryption | n58 + 45: number; 0 = `Off` | sure | 15 |
| 31 | Call Confirmation | n58 + 16: 0 = `Off`, 1 = `On` | sure | 2 |
| 32 | Talk Around(Simplex) | n58 + 17: 0 = `Off`, 1 = `On` | sure | 2 |
| 33 | Work Alone | n58 + 46: 0 = `Off`, 1 = `On` | sure | 2 |
| 34 | Custom CTCSS | n58 + 26, 2 bytes: number x 1/10, written with 1 decimals | sure | 469 |
| 35 | 2TONE Decode | n60 + 0: number | sure | 10 |
| 36 | Ranging | n60 + 1: 0 = `Off`, 1 = `On` | sure | 2 |
| 37 | Simplex | n60 + 2: 0 = `Off`, 1 = `On` | sure | 2 |
| 38 | APRS RX | n58 + 44: 0 = `Off`, 1 = `On` | sure | 2 |
| 39 | Analog APRS PTT Mode | n60 + 3: 0 = `Off`, 1 = `Start Of Transmission`, 2 = `End Of Transmission` | sure | 3 |
| 40 | Digital APRS PTT Mode | n60 + 4: 0 = `Off`, 1 = `On` | sure | 2 |
| 41 | APRS Report Type | n60 + 5: 0 = `Off`, 1 = `Analog`, 2 = `Digital` | sure | 3 |
| 42 | Digital APRS Report Channel | n60 + 6: number + 1 | sure | 8 |
| 43 | Correct Frequency[Hz] | n60 + 7: number x 10 | sure | 128 |
| 44 | SMS Confirmation | n60 + 10: 0 = `Off`, 1 = `On` | sure | 2 |
| 45 | Exclude Channel From Roaming | n60 + 16: 0 = `0`, 1 = `1` | sure | 2 |
| 46 | DMR MODE | n60 + 17: number | sure | 4 |
| 47 | DataACK Disable | n60 + 22: 0 = `0`, 1 = `1` | sure | 2 |
| 48 | R5toneBot | n60 + 23: number | sure | 37 |
| 49 | R5ToneEot | n60 + 24: number | sure | 34 |
| 50 | Auto Scan | n60 + 25: 0 = `0`, 1 = `1` | sure | 2 |
| 51 | Send Talker Alias | n60 + 26: 0 = `0`, 1 = `1` | sure | 2 |
| 52 | ARC4 | n60 + 30: number | sure | 14 |
| 53 | ex_emg_kind | n60 + 31: 0 = `0`, 1 = `1` | sure | 2 |

Fields of the window:

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| 2TONE Decode | n60 + 0: the number of a line of list 2Tone decode; shown is the number of the line; a line that doesn't exist, while the list has others: the first line that is there, **but only for** 0, which is no line at all. For a line that is missing in front of the first one or a line that is missing behind the last one or a line that is missing between two others it is **unknown**: no picture shows this box then (pictures: 0, which is no line at all: `asked4-a5-c-first-004`, `pair-20-b-0`, `sweep-needed-1-007-5` and others, 1414 pictures of 444 samples); if there is no line to choose at all: an empty box (pictures: `asked4-a1-a-first-001`, `number-channel-Transmit_Frequency-low-0`, `third-edited-09-14` and others, 2409 pictures of 194 samples) | sure | window, column "2TONE Decode" (other words than the window) | 11 | `single-channel-2TONE_Decode-a`, `single-channel-2TONE_Decode-b`, `asked5-1-b2`, ... 30 different files in all |
| 2Tone ID | n58 + 37: the number of a line of list 2ToneEncode, less 1: 0 in the file is line 1, 1 is line 2; shown is the number of the line; a line that doesn't exist, while the list has others: the first line that is there, **but only for** a line that is missing in front of the first one. For a line that is missing behind the last one or a line that is missing between two others it is **unknown**: no picture shows this box then (pictures: a line that is missing in front of the first one: `asked5-3-g-first-003`, `asked5-own-a-first-001` and others, 9 pictures of 2 samples); if there is no line to choose at all: an empty box (pictures: `asked4-a1-a-first-001`, `single-channel-BT_Hands_Free-a-0`, `single-channel-Talk_Around_Simplex-a-0` and others, 689 pictures of 112 samples) | sure | window, column "2Tone ID" (other words than the window) | 44 | `single-channel-2Tone_ID-a`, `single-channel-2Tone_ID-b`, `asked4-a1-b`, ... 66 different files in all |
| 5Tone ID | n58 + 38: the number of a line of list 5ToneEncode, less 1: 0 in the file is line 1, 1 is line 2; shown is the number of the line; a line that doesn't exist, while the list has others: the first line that is there, **but only for** a line that is missing in front of the first one. For a line that is missing behind the last one or a line that is missing between two others it is **unknown**: no picture shows this box then (pictures: a line that is missing in front of the first one: `asked5-3-g-first-003`, `asked5-own-a-first-001` and others, 9 pictures of 2 samples); if there is no line to choose at all: an empty box (pictures: `asked4-a1-a-first-001`, `single-channel-BT_Hands_Free-a-0`, `single-channel-Talk_Around_Simplex-a-0` and others, 689 pictures of 112 samples) | sure | window, column "5Tone ID" (other words than the window) | 35 | `single-channel-5Tone_ID-a`, `single-channel-5Tone_ID-b`, `asked4-a1-b`, ... 56 different files in all |
| AES Digital Encryption | n58 + 45: see row of choices 14 | sure | window | 8 | `single-channel-AES_Digital_Encryption-a`, `single-channel-AES_Digital_Encryption-b`, `asked5-1-c2-1`, ... 71 different files in all |
| APRS RX | n58 + 44: 1 = ticked, 0 = not ticked | sure | export, column "APRS RX" | 2 | `single-channel-APRS_RX-a`, `asked5-3-b`, `single-channel-APRS_RX-b`, ... 114 different files in all |
| APRS Report Type | n60 + 5: 0 = `Off`, 1 = `Analog`, 2 = `Digital` | sure | export, column "APRS Report Type" | 3 | `single-channel-APRS_Report_Type-a`, `single-channel-APRS_Report_Type-b`, `edited-08`, ... 197 different files in all |
| ARC4 Encryption Code | n60 + 30: see row of choices 15 | sure | window | 18 | `single-channel-ARC4_Encryption_Code-a`, `single-channel-ARC4_Encryption_Code-b`, `asked5-1-c2-1`, ... 61 different files in all |
| Analog APRS PTT Mode | n60 + 3: 0 = `Off`, 1 = `Start Of Transmission`, 2 = `End Of Transmission` | sure | export, column "Analog APRS PTT Mode" | 5 | `single-channel-Analog_APRS_PTT_Mode-a`, `single-channel-Analog_APRS_PTT_Mode-b`, `asked4-a1-b`, ... 93 different files in all |
| Analog APRS Report Freq | n60 + 29: 0 ... 7 = `1`, `2` ... `8` | sure | window | 12 | `single-channel-Analog_APRS_Report_Freq-a`, `single-channel-Analog_APRS_Report_Freq-b`, `asked4-a1-b`, ... 111 different files in all |
| Auto Scan | n60 + 25: 1 = ticked, 0 = not ticked | sure | export, column "Auto Scan" | 2 | `single-channel-Auto_Scan-a`, `edited-12`, `single-channel-Auto_Scan-b`, ... 112 different files in all |
| BT Hands Free | n60 + 14: 1 = ticked, 0 = not ticked | sure | window | 2 | `single-channel-BT_Hands_Free-a`, `asked5-3-b`, `single-channel-BT_Hands_Free-b`, ... 96 different files in all |
| Band Width | n58 + 13: 0 = `12.5K`, 1 = `25K`. **What the box shows depends on another setting.** It shows just this for: `12.5K` always (pictures: `asked4-a1-a-first-001`, `asked5-1-c2-2-first-016`, `asked5-vfo-b-first-002` and others, 1277 pictures of 83 samples); `25K` if Channel: Channel Type in n58 + 11 is 0 (A-Analog) (pictures: `asked4-a1-b-first-002`, `asked5-vfo-b-first-001`, `single-channel-Band_Width-a-0` and others, 175 pictures of 21 samples). It shows **`12.5K`** instead of `25K` if Channel: Channel Type in n58 + 11 is one of 1 (D-Digital), 2 (A+D TX A), 3 (D+A TX D) (pictures: `asked5-11-6a-first-006`, `rehearsal3-random-01-first-112`, `wanted3-02-da25-both-first-002` and others, 510 pictures of 20 samples). For `25K` that shows `12.5K` there are 510 lines with a picture of the window before any key or click (for example asked5-11-6a (line 10)) (3 combinations of these settings, the rarest with 146 lines). Else: unknown | sure | window, column "Band Width" (other words than the window) | 2 | `single-channel-Band_Width-a`, `edited-07`, `single-channel-Band_Width-b`, ... 154 different files in all |
| Busy Lock/TX Permit | depends on n58 + 11: 0: n58 + 32: 0 = `Off`, 1 = `Different CDT`, 2 = `Channel Free`, 3 = `Off`; 1: n58 + 32: 0 = `Always`, 1 = `ChannelFree`, 2 = `Different Color Code`, 3 = `Same Color Code`; 2: n58 + 32: 0 = `Off`, 1 = `Different CDT`, 2 = `Channel Free`, 3 = `Off`; 3: n58 + 32: 0 = `Always`, 1 = `ChannelFree`, 2 = `Different Color Code`, 3 = `Same Color Code` | sure | export, column "Busy Lock/TX Permit" | 9 | `single-channel-Busy_Lock_TX_Permit-a`, `single-channel-Busy_Lock_TX_Permit-b`, `asked4-a1-b`, ... 163 different files in all |
| CTCSS/DCS Decode | n58 + 18: 0 = `Off`, 1 = `CTCSS`, 2 = `DCS` | sure | window | 3 | `single-channel-CTCSS_DCS_Decode-a`, `single-channel-CTCSS_DCS_Decode-b`, `edited-01`, ... 171 different files in all |
| CTCSS/DCS Encode | n58 + 22: 0 = `Off`, 1 = `CTCSS`, 2 = `DCS` | sure | window | 3 | `single-channel-CTCSS_DCS_Encode-a`, `single-channel-CTCSS_DCS_Encode-b`, `fresh-random-04`, ... 166 different files in all |
| Call Confirmation | n58 + 16: 1 = ticked, 0 = not ticked | sure | export, column "Call Confirmation" | 2 | `single-channel-Call_Confirmation-a`, `fresh-edited-04`, `single-channel-Call_Confirmation-b`, ... 96 different files in all |
| Channel Name | the text n59 | sure | export, column "Channel Name" | 255 | `single-channel-Channel_Name-a`, `single-channel-Channel_Name-b`, `asked4-a10-a`, ... 99 different files in all |
| Channel Type | n58 + 11: 0 = `A-Analog`, 1 = `D-Digital`, 2 = `A+D TX A`, 3 = `D+A TX D` | sure | export, column "Channel Type" | 4 | `single-channel-Band_Width-a`, `single-channel-Channel_Type-a`, `single-channel-Channel_Type-b`, ... 163 different files in all |
| Color Code | n58 + 40: 0 ... 15 = `0`, `1` ... `15`. **What the box shows depends on another setting.** It shows just this for: `0` and `1` and `2` and `3` and `4` and `5` and `6` and `7` and `8` and `9` and `10` and `11` and `12` and `13` and `14` always (pictures: `rehearsal3-edited-01-first-009`, `wanted3-02-ad25-random-first-002`, `wanted3-02-da12-reverse-first-002` and others, 1225 pictures of 34 samples); `15` if export column "DMR MODE" in n60 + 17 is one of 0, 1 (pictures: `rehearsal3-edited-02-first-041`, `rehearsal3-random-01-first-122`, `wanted3-02-an25-random-first-015` and others, 14 pictures of 10 samples). It shows **`0`** instead of `15` if export column "DMR MODE" in n60 + 17 is one of 2, 3 (pictures: `rehearsal3-edited-01-first-029`, `wanted3-02-ad12-random-first-008`, `wanted3-02-an25-random-first-008` and others, 12 pictures of 9 samples). For `15` that shows `0` there are 12 lines with a picture of the window before any key or click (for example rehearsal3-edited-01 (line 360)) (2 combinations of these settings, the rarest with 4 lines). **Unknown**, whatever is said before, because no picture has these settings together: `0` and `1` and `2` and `3` and `4` and `5` and `6` and `7` and `8` and `9` and `10` and `11` and `12` and `13` and `14` and `15` if export column "DMR MODE" in n60 + 17 is one of 2, 3 and export column "Simplex" in n60 + 2 is 0 (Off); `0` and `1` and `2` and `3` and `4` and `5` and `6` and `7` and `8` and `9` and `10` and `11` and `12` and `13` and `14` and `15` if export column "DMR MODE" in n60 + 17 is 1 and export column "Simplex" in n60 + 2 is 1 (On). Else: unknown | sure | window, column "Color Code" (other words than the window) | 16 | `single-channel-Color_Code-a`, `single-channel-Color_Code-b`, `asked4-a1-b`, ... 151 different files in all |
| Compander | n60 + 13: 1 = ticked, 0 = not ticked | sure | window | 2 | `single-channel-Compander-a`, `asked5-vfo-a`, `single-channel-Compander-b`, ... 104 different files in all |
| Correct Frequency[Hz] | n60 + 7: number x 10 | sure | export, column "Correct Frequency[Hz]" | 118 | `single-channel-Correct_Frequency_Hz-a`, `single-channel-Correct_Frequency_Hz-b`, `asked4-a1-b`, ... 112 different files in all |
| Custom CTCSS | n58 + 26, 2 bytes: number x 1/10, written with 1 decimals | sure | export, column "Custom CTCSS" | 213 | `single-channel-Custom_CTCSS-a`, `single-channel-Custom_CTCSS-b`, `asked4-a1-b`, ... 112 different files in all |
| Custom Scrambler | n60 + 12: 0 ... 6 = `1.3k`, `1.4k` ... `1.9k`, 7 = `2k`, 8 ... 16 = `2.1k`, `2.2k` ... `2.9k`, 17 = `3k`, 18 ... 26 = `3.1k`, `3.2k` ... `3.9k`, 27 = `4k`, 28 = `4.1k` | sure | window | 29 | `single-channel-Custom_Scrambler-a`, `single-channel-Custom_Scrambler-b`, `asked5-3-c`, ... 106 different files in all |
| DMR MODE | n60 + 17: 0 = `DMO/simplex`, 1 = `Repeater`, 2 = `DCDM/Double Slot`, 3 = `DCDM TS split`. **What the box shows depends on another setting.** It shows just this for: `DMO/simplex` and `DCDM/Double Slot` and `DCDM TS split` if export column "Simplex" in n60 + 2 is 1 (On) (pictures: `asked4-a1-b-first-004`, `asked5-1-c1-first-016`, `asked5-gap-b-first-001` and others, 614 pictures of 62 samples); `Repeater` if export column "Simplex" in n60 + 2 is 0 (Off) (pictures: `asked4-a1-b-first-003`, `asked5-7-c-first-002`, `rehearsal3-long-02-first-004` and others, 79 pictures of 16 samples). It shows **`Repeater`** instead of `DMO/simplex` if export column "Simplex" in n60 + 2 is 0 (Off) (pictures: `asked4-a1-a-first-001`, `asked5-3-a-first-001`, `asked5-own-a-first-001` and others, 160 pictures of 24 samples). For `DMO/simplex` that shows `Repeater` there are 112 lines with a picture of the window before any key or click (for example asked4-a1-a (line 4001)). Else: unknown | sure | window, column "DMR MODE" (other words than the window) | 4 | `single-channel-DMR_MODE-a`, `single-channel-DMR_MODE-b`, `asked4-a1-b`, ... 165 different files in all |
| DTMF ID | n58 + 39: the number of a line of list DTMFEncode, less 1: 0 in the file is line 1, 1 is line 2; shown is the number of the line; a line that doesn't exist, while the list has others: the first line that is there, **but only for** a line that is missing in front of the first one. For a line that is missing behind the last one or a line that is missing between two others it is **unknown**: no picture shows this box then (pictures: a line that is missing in front of the first one: `asked5-3-g-first-003`, `asked5-own-a-first-001` and others, 9 pictures of 2 samples); if there is no line to choose at all: an empty box (pictures: `asked4-a1-a-first-001`, `fresh-edited-12-12`, `single-channel-Talk_Around_Simplex-a-0` and others, 1315 pictures of 167 samples) | sure | window, column "DTMF ID" (other words than the window) | 27 | `single-channel-DTMF_ID-a`, `single-channel-DTMF_ID-b`, `asked4-a1-b`, ... 68 different files in all |
| DataACK Disable | n60 + 22: 1 = ticked, 0 = not ticked | sure | export, column "DataACK Disable" | 2 | `single-channel-DataACK_Disable-a`, `asked5-3-b`, `single-channel-DataACK_Disable-b`, ... 109 different files in all |
| Decode Tone | depends on n58 + 18: see row of choices 12 | sure | export, column "CTCSS/DCS Decode" | 94 | `single-channel-Decode_Tone-a`, `single-channel-Decode_Tone-b`, `asked4-a1-c`, ... 97 different files in all |
| Digital APRS PTT Mode | n60 + 4: 0 = `Off`, 1 = `On` | sure | export, column "Digital APRS PTT Mode" | 3 | `single-channel-Digital_APRS_PTT_Mode-a`, `asked4-a1-b`, `fresh-random-01`, ... 74 different files in all |
| Digital APRS Report Channel | n60 + 6: 0 ... 7 = `1`, `2` ... `8` | sure | export, column "Digital APRS Report Channel" | 12 | `single-channel-Digital_APRS_Report_Channel-a`, `single-channel-Digital_APRS_Report_Channel-b`, `asked4-a1-b`, ... 74 different files in all |
| Digital Encryption | n60 + 18: 0 = `Off`, 1 ... 32 = `1`, `2` ... `32` | sure | window | 33 | `single-channel-Digital_Encryption-a`, `single-channel-Digital_Encryption-b`, `fresh-random-08`, ... 74 different files in all |
| Encode Tone | depends on n58 + 22: see row of choices 13 | sure | export, column "CTCSS/DCS Encode" | 83 | `single-channel-Encode_Tone-a`, `single-channel-Encode_Tone-b`, `asked4-a1-b`, ... 84 different files in all |
| Exclude Channel From Roaming | n60 + 16: 0 = `Off`, 1 = `On` | sure | export, column "Exclude Channel From Roaming" (other words than the window) | 2 | `single-channel-Exclude_Channel_From_Roaming-a`, `edited-01`, `single-channel-Exclude_Channel_From_Roaming-b`, ... 160 different files in all |
| Extend Encryption Type | n60 + 31: 0 = `AES`, 1 = `ARC4` | sure | window | 2 | `single-channel-ARC4_Encryption_Code-a`, `asked4-a5-g`, `single-channel-ARC4_Encryption_Code-b`, ... 91 different files in all |
| Multiple key | n60 + 19: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-channel-Multiple_key-a`, `fresh-random-05`, `single-channel-Multiple_key-b`, ... 70 different files in all |
| Optional Signal | n58 + 36: 0 = `Off`, 1 = `DTMF`, 2 = `2Tone`, 3 = `5Tone`. **What the box shows depends on another setting.** It shows just this for: `Off` always (pictures: `asked4-a1-a-first-001`, `asked5-11-6a-first-002`, `tick-02-look-053-0` and others, 761 pictures of 87 samples); `DTMF` and `2Tone` and `5Tone` if Channel: Channel Type in n58 + 11 is one of 0 (A-Analog), 1 (D-Digital) (pictures: `asked4-a1-b-first-002`, `asked5-11-3a-first-018`, `rehearsal3-long-02-first-002` and others, 725 pictures of 71 samples). It shows **`Off`** instead of `DTMF` and `2Tone` and `5Tone` if Channel: Channel Type in n58 + 11 is one of 2 (A+D TX A), 3 (D+A TX D) (pictures: `asked5-11-6a-first-001`, `rehearsal3-random-02-first-116`, `wanted3-02-ad25-random-first-012` and others, 488 pictures of 23 samples). For `2Tone` that shows `Off` there are 160 lines with a picture of the window before any key or click (for example asked5-11-6a (line 9)) (2 combinations of these settings, the rarest with 78 lines). For `5Tone` that shows `Off` there are 161 lines with a picture of the window before any key or click (for example asked5-11-6a (line 10)) (2 combinations of these settings, the rarest with 79 lines). For `DTMF` that shows `Off` there are 167 lines with a picture of the window before any key or click (for example asked5-11-6a (line 24)) (2 combinations of these settings, the rarest with 80 lines). Else: unknown | sure | window, column "Optional Signal" (other words than the window) | 4 | `single-channel-2TONE_Decode-a`, `single-channel-5Tone_ID-a`, `single-channel-DTMF_ID-a`, ... 235 different files in all |
| PTT ID | n58 + 31: 0 = `Off`, 1 = `Start`, 2 = `End`, 3 = `Start&End` | sure | export, column "PTT ID" | 4 | `single-channel-PTT_ID-a`, `single-channel-PTT_ID-b`, `asked4-a1-b`, ... 109 different files in all |
| PTT Prohibit | n58 + 15: 1 = ticked, 0 = not ticked | sure | export, column "PTT Prohibit" | 2 | `single-channel-PTT_Prohibit-a`, `edited-01`, `single-channel-PTT_Prohibit-b`, ... 112 different files in all |
| R5ToneEot | n60 + 24: the number of a line of list 5ToneEncode, less 1: 0 in the file is line 1, 1 is line 2; 100 = `customize`; shown is the number of the line; a line that doesn't exist, while the list has others: the first line that is there, **but only for** a line that is missing in front of the first one and a line that is missing behind the last one and a line that is missing between two others (pictures: a line that is missing in front of the first one: `asked4-a5-a-first-001`, `rehearsal3-long-02-first-002`, `third-random-05-34` and others, 759 pictures of 67 samples; a line that is missing behind the last one: `asked5-1-c1-first-020`, `wanted3-02-ad25-random-first-003`, `wanted3-02-da12-random-first-002` and others, 81 pictures of 10 samples; a line that is missing between two others: `asked5-1-b1-first-020`, `third-edited-02-first-024`, `third-random-04-first-113` and others, 184 pictures of 27 samples); if there is no line to choose at all: `customize` for every number: 10 different ones are in pictures, from 0, 1 to 99 (pictures: `asked4-a1-a-first-001`, `single-channel-BT_Hands_Free-a-0`, `single-channel-Talk_Around_Simplex-a-0` and others, 688 pictures of 112 samples) | sure | window, column "R5ToneEot" (other words than the window) | 36 | `single-channel-R5ToneEot-a`, `single-channel-R5ToneEot-b`, `asked4-a1-b`, ... 49 different files in all |
| R5toneBot | n60 + 23: the number of a line of list 5ToneEncode, less 1: 0 in the file is line 1, 1 is line 2; 100 = `customize`; shown is the number of the line; a line that doesn't exist, while the list has others: the first line that is there, **but only for** a line that is missing in front of the first one and a line that is missing behind the last one and a line that is missing between two others (pictures: a line that is missing in front of the first one: `asked4-a5-a-first-001`, `rehearsal3-long-02-first-002`, `third-random-05-34` and others, 749 pictures of 68 samples; a line that is missing behind the last one: `asked5-1-c1-first-020`, `wanted3-02-ad25-random-first-003`, `wanted3-02-da12-random-first-003` and others, 83 pictures of 10 samples; a line that is missing between two others: `asked5-1-b1-first-020`, `third-edited-02-first-027`, `third-random-04-first-113` and others, 182 pictures of 27 samples); if there is no line to choose at all: `customize` for every number: 10 different ones are in pictures, from 0, 1 to 99 (pictures: `asked4-a1-a-first-001`, `single-channel-BT_Hands_Free-a-0`, `single-channel-Talk_Around_Simplex-a-0` and others, 688 pictures of 112 samples) | sure | window, column "R5toneBot" (other words than the window) | 36 | `single-channel-R5toneBot-a`, `single-channel-R5toneBot-b`, `asked4-a1-b`, ... 50 different files in all |
| Radio ID | n58 + 30: the number of a line of list RadioIDList, less 1: 0 in the file is line 1, 1 is line 2; shown is column "Name" of that line; a line that doesn't exist, while the list has others: the first line that is there, **but only for** a line that is missing in front of the first one. For a line that is missing behind the last one or a line that is missing between two others it is **unknown**: no picture shows this box then (pictures: a line that is missing in front of the first one: `asked5-3-c-first-003`, `asked5-3-e-first-003`, `asked5-3-g-first-003` and others, 17 pictures of 6 samples); if there is no line to choose at all: an empty box (pictures: `asked4-a1-a-first-001`, `number-channel-Custom_CTCSS-low-0`, `single-channel-PTT_Prohibit-a-0` and others, 532 pictures of 96 samples) | sure | window, column "Radio ID" (other words than the window) | 100 | `single-channel-Radio_ID-a`, `asked4-a1-b`, `asked4-a1-c`, ... 136 different files in all |
| Random key | n60 + 20: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-channel-Random_key-a`, `edited-01`, `single-channel-Random_key-b`, ... 70 different files in all |
| Ranging | n60 + 1: 1 = ticked, 0 = not ticked | sure | export, column "Ranging" | 2 | `single-channel-Ranging-a`, `edited-01`, `single-channel-Ranging-b`, ... 96 different files in all |
| Receive Frequency | n58 + 2, 4 bytes: number x 1/100000, written with 5 decimals | sure | export, column "Receive Frequency" | 250 | `single-channel-Receive_Frequency-a`, `single-channel-Receive_Frequency-b`, `asked4-a1-b`, ... 69 different files in all |
| Receive Group List | n58 + 35: the number of a line of list ReceiveGroupCallList; shown is column "Group Name"; 0 = `None` | sure | export, column "Receive Group List" | 81 | `single-channel-Receive_Group_List-a`, `single-channel-Receive_Group_List-b`, `asked4-a1-b`, ... 141 different files in all |
| Reverse | n58 + 14: 1 = ticked, 0 = not ticked | sure | export, column "Reverse" | 2 | `single-channel-Reverse-a`, `asked4-a10-c`, `single-channel-Reverse-b`, ... 104 different files in all |
| SMS Confirmation | n60 + 10: 1 = ticked, 0 = not ticked | sure | export, column "SMS Confirmation" | 2 | `single-channel-SMS_Confirmation-a`, `asked5-3-b`, `single-channel-SMS_Confirmation-b`, ... 109 different files in all |
| SMS Forbid | n60 + 21: 0 = `Off`, 1 = `On` | sure | window | 2 | `single-channel-SMS_Forbid-a`, `edited-06`, `single-channel-SMS_Forbid-b`, ... 160 different files in all |
| Scan List | n58 + 34: the number of a line of list ScanList, less 1: 0 in the file is line 1, 1 is line 2; shown is column "Scan List Name"; 255 = `None`; no such line: `None`, **but only for** a line that is named while the whole list is empty (exports: `wanted2-03-a`, `wanted2-03-c`); for a line that is missing in front of the first one or a line that is missing behind the last one or a line that is missing between two others it is **unknown**, no sample has that. In the window: a line that is named while the whole list is empty: pictures `wanted2-03-a-after-08`, `wanted2-03-c-after-08` and others, 4 pictures of 2 samples | sure | export, column "Scan List" | 84 | `single-channel-Scan_List-a`, `single-channel-Scan_List-b`, `asked4-a1-b`, ... 167 different files in all |
| Scrambler Set | n60 + 11: 0 = `Off`, 1 = `3.3k`, 2 = `3.2k`, 3 = `3.1k`, 4 = `3k`, 5 ... 9 = `2.9k`, `2.8k` ... `2.5k`, 10 = `4.095k`, 11 = `3.458k`, 12 = `customize` | sure | window | 13 | `single-channel-Custom_Scrambler-a`, `single-channel-Scrambler_Set-a`, `asked4-a1-c`, ... 193 different files in all |
| Send Talker Alias | n60 + 26: 1 = ticked, 0 = not ticked | sure | export, column "Send Talker Alias" | 2 | `single-channel-Send_Talker_Alias-a`, `fresh-edited-08`, `single-channel-Send_Talker_Alias-b`, ... 89 different files in all |
| Slot | n58 + 41: 0 = `Slot1`, 1 = `Slot2` | sure | export, column "Slot" (other words than the window) | 2 | `single-channel-Slot-a`, `fresh-random-01`, `single-channel-Slot-b`, ... 150 different files in all |
| Squelch Mode | n58 + 33: 0 = `Carrier`, 1 = `CTCSS/DCS`, 2 = `Optional Signal`, 3 = `CTC/DCS&Optional Signal`, 4 = `CTC/DCS\|Optional Signal`. **What the box shows depends on another setting.** It shows just this for: `Carrier` always (pictures: `asked4-a1-a-first-001`, `asked5-1-f1-first-001`, `rehearsal3-long-02-first-010` and others, 876 pictures of 101 samples); `CTCSS/DCS` if Channel: CTCSS/DCS Encode in n58 + 22 is not 0 (Off) and Channel: Reverse in n58 + 14 is 1 (ticked) (pictures: `asked5-11-6a-first-009`, `rehearsal3-long-02-first-003`, `wanted3-02-an12-both-first-004` and others, 89 pictures of 23 samples); `CTCSS/DCS` if Channel: CTCSS/DCS Decode in n58 + 18 is not 0 (Off) and Channel: Reverse in n58 + 14 is 0 (not ticked) (pictures: `asked5-11-6a-first-015`, `rehearsal3-long-02-first-007`, `wanted3-02-an12-random-first-015` and others, 86 pictures of 36 samples); `Optional Signal` if export column "Optional Signal" in n58 + 36 is not 0 (Off) and Channel: Channel Type in n58 + 11 is one of 0 (A-Analog), 1 (D-Digital) (pictures: `asked5-11-6a-first-011`, `single-channel-Squelch_Mode-a-0`, `wanted3-02-an25-random-first-016` and others, 105 pictures of 25 samples); `CTC/DCS&Optional Signal` and `CTC/DCS\|Optional Signal` if Channel: CTCSS/DCS Encode in n58 + 22 is not 0 (Off) and Channel: Reverse in n58 + 14 is 1 (ticked) and export column "Optional Signal" in n58 + 36 is not 0 (Off) and Channel: Channel Type in n58 + 11 is one of 0 (A-Analog), 1 (D-Digital) (pictures: `asked5-11-6b-first-008`, `random-19-31`, `wanted3-02-an12-both-first-018` and others, 74 pictures of 18 samples); `CTC/DCS&Optional Signal` and `CTC/DCS\|Optional Signal` if Channel: CTCSS/DCS Decode in n58 + 18 is not 0 (Off) and Channel: Reverse in n58 + 14 is 0 (not ticked) and export column "Optional Signal" in n58 + 36 is not 0 (Off) and Channel: Channel Type in n58 + 11 is one of 0 (A-Analog), 1 (D-Digital) (pictures: `asked4-a1-b-first-002`, `rehearsal3-random-01-first-114`, `wanted3-02-an12-random-first-021` and others, 73 pictures of 22 samples). It shows **`Carrier`** instead of `CTCSS/DCS` and `CTC/DCS&Optional Signal` and `CTC/DCS\|Optional Signal` if Channel: CTCSS/DCS Decode in n58 + 18 is 0 (Off) and Channel: Reverse in n58 + 14 is 0 (not ticked) (pictures: `asked5-11-6a-first-003`, `wanted3-02-ad12-random-first-008`, `wanted3-02-da12-plain-first-004` and others, 209 pictures of 26 samples); **`Carrier`** instead of `CTCSS/DCS` and `CTC/DCS&Optional Signal` and `CTC/DCS\|Optional Signal` if Channel: CTCSS/DCS Encode in n58 + 22 is 0 (Off) and Channel: Reverse in n58 + 14 is 1 (ticked) (pictures: `asked5-11-6a-first-010`, `rehearsal3-long-01-first-014`, `rehearsal3-random-02-first-120` and others, 116 pictures of 11 samples); **`Carrier`** instead of `Optional Signal` and `CTC/DCS&Optional Signal` and `CTC/DCS\|Optional Signal` if export column "Optional Signal" in n58 + 36 is 0 (Off) (pictures: `asked5-11-6a-first-002`, `wanted3-02-ad12-both-first-006`, `wanted3-02-da12-plain-first-006` and others, 201 pictures of 42 samples); **`Carrier`** instead of `Optional Signal` and `CTC/DCS&Optional Signal` and `CTC/DCS\|Optional Signal` if Channel: Channel Type in n58 + 11 is one of 2 (A+D TX A), 3 (D+A TX D) (pictures: `asked5-11-6a-first-001`, `wanted3-02-ad12-both-first-006`, `wanted3-02-da12-plain-first-006` and others, 495 pictures of 42 samples). For `CTCSS/DCS` that shows `Carrier` there are 111 lines with a picture of the window before any key or click (for example tick-07 (line 18)) (32 combinations of these settings, the rarest with 3 lines). For `CTC/DCS&Optional Signal` that shows `Carrier` there are 202 lines with a picture of the window before any key or click (for example edited-07 (line 1)) (56 combinations of these settings, the rarest with 3 lines). For `CTC/DCS\|Optional Signal` that shows `Carrier` there are 208 lines with a picture of the window before any key or click (for example asked5-11-6b (line 17)) (56 combinations of these settings, the rarest with 3 lines). For `Optional Signal` that shows `Carrier` there are 164 lines with a picture of the window before any key or click (for example asked5-11-6b (line 37)) (48 combinations of these settings, the rarest with 3 lines). Else: unknown | sure | window, column "Squelch Mode" (other words than the window) | 7 | `single-channel-Squelch_Mode-a`, `single-channel-Squelch_Mode-b`, `asked4-a1-b`, ... 112 different files in all |
| TDMA Adaptive | n58 + 43: 1 = ticked, 0 = not ticked | sure | export, column "TDMA Adaptive" | 2 | `single-channel-TDMA_Adaptive-a`, `asked5-3-b`, `single-channel-TDMA_Adaptive-b`, ... 96 different files in all |
| TX Interrupt | n60 + 15: 0 = `Off`, 1 = `Low priority`, 2 = `High priority` | sure | window | 3 | `single-channel-TX_Interrupt-a`, `single-channel-TX_Interrupt-b`, `fresh-edited-06`, ... 115 different files in all |
| Talk Around(Simplex) | n58 + 17: 1 = ticked, 0 = not ticked. **What the box shows depends on another setting.** It shows just this for: a tick if Channel: Reverse in n58 + 14 is 0 (not ticked) (pictures: `asked4-a1-b-first-001`, `random-06-32`, `tick-01-c-ok-at-once-look-016-0` and others, 891 pictures of 50 samples); no tick always (pictures: `asked4-a1-a-first-001`, `asked5-3-e-first-001`, `tick-01-d-look-012-0` and others, 1648 pictures of 123 samples). It shows **no tick** instead of a tick if Channel: Reverse in n58 + 14 is 1 (ticked) (pictures: `asked5-7-a-first-001`, `rehearsal3-long-02-first-004`, `wanted3-02-ad25-random-first-005` and others, 198 pictures of 19 samples). For a tick that shows no tick there are 176 lines with a picture of the window before any key or click (for example asked5-7-a (line 2)). **Unknown**, whatever is said before, because no picture has these settings together: a tick and no tick if export column "DMR MODE" in n60 + 17 is one of 2, 3 and export column "Simplex" in n60 + 2 is 0 (Off); a tick and no tick if export column "DMR MODE" in n60 + 17 is 1 and export column "Simplex" in n60 + 2 is 1 (On); a tick if Channel: Reverse in n58 + 14 is 1 (ticked) and export column "DMR MODE" in n60 + 17 is one of 0, 2, 3 and export column "Simplex" in n60 + 2 is 0 (Off); no tick if Channel: Reverse in n58 + 14 is 1 (ticked) and Channel: Channel Type in n58 + 11 is one of 1 (D-Digital), 3 (D+A TX D) and export column "DMR MODE" in n60 + 17 is one of 0, 2, 3 and export column "Simplex" in n60 + 2 is 0 (Off). Else: unknown. Not used: `random-13-30` (line 1: no tick, the file has a tick) and `wanted-08-alias-37` (line 3: no tick, the file has a tick), which were taken after the focus had left another box; the record says that the window looked as before OK at first | sure | window, column "Talk Around(Simplex)" (other words than the window) | 2 | `single-channel-Talk_Around_Simplex-a`, `asked4-a10-c`, `single-channel-Talk_Around_Simplex-b`, ... 108 different files in all |
| Transmit Frequency | A (n58 + 2, 4 bytes: number x 1/100000, written with 5 decimals) plus or minus B (n58 + 7, 4 bytes: number x 1/100000, written with 5 decimals); sign: n58 + 6: 0 = `0`, 1 = `+`, 2 = `-`; 0 = just A. Written with 5 decimals | sure | export, column "Transmit Frequency" | 245 | `single-channel-Transmit_Frequency-a`, `single-channel-Transmit_Frequency-b`, `asked4-a1-b`, ... 70 different files in all |
| Transmit Power | n58 + 12: 0 = `Low`, 1 = `Mid`, 2 = `High`, 3 = `Turbo` | sure | export, column "Transmit Power" | 4 | `single-channel-Transmit_Power-a`, `single-channel-Transmit_Power-b`, `asked4-a1-b`, ... 166 different files in all |
| Work Alone | n58 + 46: 1 = ticked, 0 = not ticked | sure | export, column "Work Alone" | 2 | `single-channel-Work_Alone-a`, `asked5-3-b`, `single-channel-Work_Alone-b`, ... 110 different files in all |

### RadioIDList

Part n61, records of n62 + n63. At most 250 records in a sample; highest line in a sample: 250. Which line it is stands in n62 + 0: the number of the line, less 1: 0 in the file is line 1, 1 is line 2. Windows of lines that stand behind a missing one are in pictures, and show what the record of the line has, but for what is said at the fields: `asked4-a15-a-first-017`, `fresh-edited-10-2`, `third-edited-02-9`, `third-edited-10-8`, `third-random-03-62`, `third-random-06-62`, `third-random-09-62`, `third-random-12-62`, `third-random-15-62`, `third-random-18-62`, `third-random-21-63`, `third-random-24-62` and others, 119 pictures of 43 samples.

Export:

The first line of this export has other names than its columns: `No.`, `Radio ID`, `Name`, `Name`. The columns are counted here by their values.

| column | name | where and how | how sure | values seen |
|---|---|---|---|---|
| 1 | No. | the line number of the record | sure | 250 |
| 2 | Radio ID | n62 + 1, 3 bytes: number | sure | 1721 |
| 3 | Name | the text n63 | sure | 1729 |

Fields of the window:

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| Radio ID | n62 + 1, 3 bytes: number | sure | export, column "Radio ID" | 268 | `single-radioid-Radio_ID-a`, `single-radioid-Radio_ID-b`, `edited-03`, ... 103 different files in all |
| Radio ID Name | the text n63 | sure | export, column "Name" | 275 | `single-radioid-Radio_ID_Name-a`, `single-radioid-Radio_ID_Name-b`, `edit-radioid-rename-2`, ... 110 different files in all |

### Zone

Part n64, records of n65 + n66 + n67 + n68. At most 250 records in a sample; highest line in a sample: 250. Which line it is stands in n65 + 0: the number of the line, less 1: 0 in the file is line 1, 1 is line 2. 1 byte for each record stands in a row of its own, part n69. Windows of lines that stand behind a missing one are in pictures, and show what the record of the line has, but for what is said at the fields: `asked4-a15-a-first-007`, `asked4-a3-d-first-001`, `asked5-1-a1-first-021`, `asked5-1-c2-2-first-021`, `asked5-5-b-first-001`, `third-edited-03-7`, `third-random-02-37`, `third-random-09-37`, `third-random-16-37`, `third-random-23-37`, `wanted-08-c-38`, `wanted2-02-d-after-01` and others, 241 pictures of 85 samples.

Export:

The first line of this export has other names than its columns: `No.`, `Zone Name`, `Zone Channel Member`, `Zone Channel Member RX Frequency`, `Zone Channel Member TX Frequency`, `A Channel`, `A Channel RX Frequency`, `A Channel TX Frequency`, (empty), `B Channel RX Frequency`, `B Channel TX Frequency`, `Zone Hide `. The columns are counted here by their values.

| column | name | where and how | how sure | values seen |
|---|---|---|---|---|
| 1 | No. | the line number of the record | sure | 250 |
| 2 | Zone Name | the text n68 | sure | 1988 |
| 3 | Zone Channel Member | members in n66, 2 bytes each: the number of a line of list Channel, less 1: 0 in the file is line 1, 1 is line 2; shown is column "Channel Name" of each in their order, with `\|` between; no such line: an empty text, **but only for** a line that is missing in front of the first one (exports: `asked5-1-a1`, `asked5-1-a3`); a line that is missing between two others (exports: `asked4-a3-b-1`, `asked5-1-a2`, `asked5-5-d` and others, 19 samples); for a line that is missing behind the last one or a line that is named while the whole list is empty it is **unknown**, no sample has that | sure | 2008 |
| 4 | Zone Channel Member RX Frequency | members in n66, 2 bytes each: the number of a line of list Channel, less 1: 0 in the file is line 1, 1 is line 2; shown is column "Receive Frequency" of each in their order, with `\|` between; no such line: an empty text, **but only for** a line that is missing in front of the first one (exports: `asked5-1-a1`, `asked5-1-a3`); a line that is missing between two others (exports: `asked4-a3-b-1`, `asked5-1-a2`, `asked5-5-d` and others, 19 samples); for a line that is missing behind the last one or a line that is named while the whole list is empty it is **unknown**, no sample has that | sure | 2009 |
| 5 | Zone Channel Member TX Frequency | members in n66, 2 bytes each: the number of a line of list Channel, less 1: 0 in the file is line 1, 1 is line 2; shown is column "Transmit Frequency" of each in their order, with `\|` between; no such line: an empty text, **but only for** a line that is missing in front of the first one (exports: `asked5-1-a1`, `asked5-1-a3`); a line that is missing between two others (exports: `asked4-a3-b-1`, `asked5-1-a2`, `asked5-5-d` and others, 19 samples); for a line that is missing behind the last one or a line that is named while the whole list is empty it is **unknown**, no sample has that | sure | 2011 |
| 6 | A Channel | n67 + 0, 2 bytes: the number of a line of list Channel, less 1: 0 in the file is line 1, 1 is line 2; shown is column "Channel Name"; no such line: an empty text, **but only for** a line that is missing between two others (exports: `asked4-a3-b-1`, `asked4-a9-c`, `asked5-5-c` and others, 9 samples); for a line that is missing in front of the first one or a line that is missing behind the last one or a line that is named while the whole list is empty it is **unknown**, no sample has that; a line that is there but is none of the members in n66: **unknown**, no sample has that (11505 lines were looked at) | sure | 1777 |
| 7 | A Channel RX Frequency | n67 + 0, 2 bytes: the number of a line of list Channel, less 1: 0 in the file is line 1, 1 is line 2; shown is column "Receive Frequency"; no such line: an empty text, **but only for** a line that is missing between two others (exports: `asked4-a3-b-1`, `asked4-a9-c`, `asked5-5-c` and others, 9 samples); for a line that is missing in front of the first one or a line that is missing behind the last one or a line that is named while the whole list is empty it is **unknown**, no sample has that; a line that is there but is none of the members in n66: **unknown**, no sample has that (11505 lines were looked at) | sure | 1734 |
| 8 | A Channel TX Frequency | n67 + 0, 2 bytes: the number of a line of list Channel, less 1: 0 in the file is line 1, 1 is line 2; shown is column "Transmit Frequency"; no such line: an empty text, **but only for** a line that is missing between two others (exports: `asked4-a3-b-1`, `asked4-a9-c`, `asked5-5-c` and others, 9 samples); for a line that is missing in front of the first one or a line that is missing behind the last one or a line that is named while the whole list is empty it is **unknown**, no sample has that; a line that is there but is none of the members in n66: **unknown**, no sample has that (11505 lines were looked at) | sure | 1736 |
| 9 | (no name) | n67 + 2, 2 bytes: the number of a line of list Channel, less 1: 0 in the file is line 1, 1 is line 2; shown is column "Channel Name"; no such line: an empty text, **but only for** a line that is missing in front of the first one (exports: `asked4-a15-a`, `asked5-1-c1`, `wanted2-01-c` and others, 43 samples); a line that is missing between two others (exports: `asked4-a3-c-1`, `asked5-5-a`, `asked5-5-c` and others, 6 samples); for a line that is missing behind the last one or a line that is named while the whole list is empty it is **unknown**, no sample has that | sure | 469 |
| 10 | B Channel RX Frequency | n67 + 2, 2 bytes: the number of a line of list Channel, less 1: 0 in the file is line 1, 1 is line 2; shown is column "Receive Frequency"; no such line: an empty text, **but only for** a line that is missing in front of the first one (exports: `asked4-a15-a`, `asked5-1-c1`, `wanted2-01-c` and others, 43 samples); a line that is missing between two others (exports: `asked4-a3-c-1`, `asked5-5-a`, `asked5-5-c` and others, 6 samples); for a line that is missing behind the last one or a line that is named while the whole list is empty it is **unknown**, no sample has that | sure | 467 |
| 11 | B Channel TX Frequency | n67 + 2, 2 bytes: the number of a line of list Channel, less 1: 0 in the file is line 1, 1 is line 2; shown is column "Transmit Frequency"; no such line: an empty text, **but only for** a line that is missing in front of the first one (exports: `asked4-a15-a`, `asked5-1-c1`, `wanted2-01-c` and others, 43 samples); a line that is missing between two others (exports: `asked4-a3-c-1`, `asked5-5-a`, `asked5-5-c` and others, 6 samples); for a line that is missing behind the last one or a line that is named while the whole list is empty it is **unknown**, no sample has that | sure | 465 |
| 12 | Zone Hide | n70 + 0: 0 = `0`, 1 = `1` | sure | 2 |

Fields of the window:

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| A Channel | n67 + 0, 2 bytes: the number of a line of list Channel, less 1: 0 in the file is line 1, 1 is line 2; shown is column "Channel Name"; a line that is missing between two others: the first member that is there (pictures: `asked4-a3-b-1-first-001`, `asked4-a3-d-first-001`, `asked5-5-b-first-002` and others, 49 pictures of 7 samples), and if no member is there: an empty box (pictures: `asked4-a9-c-first-004`, `asked5-5-b-first-001` and others, 3 pictures of 2 samples); for a line that is missing in front of the first one or a line that is missing behind the last one or a line that is named while the whole list is empty or a line that is there but is no member it is **unknown**, no picture shows the box then. The members: members in n66, 2 bytes each: the number of a line of list Channel, less 1: 0 in the file is line 1, 1 is line 2; shown is column "Channel Name" of each in their order, with `\|` between; no such line: an empty text, **but only for** a line that is missing in front of the first one (exports: `asked5-1-a1`, `asked5-1-a3`); a line that is missing between two others (exports: `asked4-a3-b-1`, `asked5-1-a2`, `asked5-5-d` and others, 19 samples); for a line that is missing behind the last one or a line that is named while the whole list is empty it is **unknown**, no sample has that | sure | window, column "A Channel" (other words than the window) | 198 | `single-zone-A_Channel-a`, `single-zone-A_Channel-b`, `asked4-a3-a`, ... 173 different files in all |
| B Channel | n67 + 2, 2 bytes: the number of a line of list Channel, less 1: 0 in the file is line 1, 1 is line 2; shown is column "Channel Name"; a line that is missing in front of the first one: the first member that is there, **but only if** this is also the next one behind the line that is named, if this is a member (pictures: `asked4-a15-a-first-007`, `asked5-1-a3-first-021`, `wanted2-02-a-after-01` and others, 54 pictures of 28 samples); a line that is missing between two others: the first member that is there (pictures: `asked4-a3-c-1-first-001`, `asked5-5-a-first-001`, `asked5-5-c-first-001` and others, 52 pictures of 6 samples), and if no member is there: an empty box (pictures: `asked5-5-b-first-001` and others, 2 pictures of 1 samples); a line that is there but is no member (only with 0 in the file): the first member that is there (pictures: `asked4-a3-b-1-first-005`, `asked4-a3-c-2-first-005`, `asked4-a3-g-first-006` and others, 13 pictures of 7 samples), and if no member is there (only with 0 in the file): an empty box (pictures: `asked4-a9-c-first-004`); for a line that is missing behind the last one or a line that is named while the whole list is empty it is **unknown**, no picture shows the box then. The members: members in n66, 2 bytes each: the number of a line of list Channel, less 1: 0 in the file is line 1, 1 is line 2; shown is column "Channel Name" of each in their order, with `\|` between; no such line: an empty text, **but only for** a line that is missing in front of the first one (exports: `asked5-1-a1`, `asked5-1-a3`); a line that is missing between two others (exports: `asked4-a3-b-1`, `asked5-1-a2`, `asked5-5-d` and others, 19 samples); for a line that is missing behind the last one or a line that is named while the whole list is empty it is **unknown**, no sample has that | sure | window, column "" (other words than the window) | 200 | `single-zone-B_Channel-a`, `single-zone-B_Channel-b`, `asked4-a3-a`, ... 170 different files in all |
| Zone Hide | n70 + 0: 1 = ticked, 0 = not ticked | sure | export, column "Zone Hide" | 2 | `single-zone-Zone_Hide-a`, `edited-03`, `single-zone-Zone_Hide-b`, ... 101 different files in all |
| Zone Name | the text n68 | sure | export, column "Zone Name" | 275 | `single-zone-Zone_Name-a`, `single-zone-Zone_Name-b`, `edit-zone-rename-2`, ... 110 different files in all |

### ScanList

Part n71, records of n72 + n73 + n74 + n75. At most 250 records in a sample; highest line in a sample: 250. Which line it is stands in n72 + 0: the number of the line, less 1: 0 in the file is line 1, 1 is line 2. Windows of lines that stand behind a missing one are in pictures, and show what the record of the line has, but for what is said at the fields: `asked4-a4-a-first-001`, `asked4-a9-f-first-004`, `asked5-1-b2-first-022`, `asked5-1-e1-2-first-022`, `asked5-5-b-first-007`, `rehearsal3-random-01-40`, `third-edited-07-10`, `third-random-03-40`, `third-random-08-40`, `third-random-13-41`, `third-random-18-40`, `third-random-23-40` and others, 185 pictures of 71 samples.

Export:

| column | name | where and how | how sure | values seen |
|---|---|---|---|---|
| 1 | No. | the line number of the record | sure | 250 |
| 2 | Scan List Name | the text n73 | sure | 1315 |
| 3 | Scan Channel Member | members in n75, 3 bytes each, the number in the last 2: the number of a line of list Channel, less 1: 0 in the file is line 1, 1 is line 2; shown is column "Channel Name" of each in their order, with `\|` between; no such line: an empty text, **but only for** a line that is missing in front of the first one (exports: `asked5-1-a2`); a line that is missing between two others (exports: `asked4-a4-c`, `asked5-1-c1`, `edited-10` and others, 16 samples); for a line that is missing behind the last one or a line that is named while the whole list is empty it is **unknown**, no sample has that | sure | 1314 |
| 4 | Scan Channel Member RX Frequency | members in n75, 3 bytes each, the number in the last 2: the number of a line of list Channel, less 1: 0 in the file is line 1, 1 is line 2; shown is column "Receive Frequency" of each in their order, with `\|` between; no such line: an empty text, **but only for** a line that is missing in front of the first one (exports: `asked5-1-a2`); a line that is missing between two others (exports: `asked4-a4-c`, `asked5-1-c1`, `edited-10` and others, 16 samples); for a line that is missing behind the last one or a line that is named while the whole list is empty it is **unknown**, no sample has that | sure | 1315 |
| 5 | Scan Channel Member TX Frequency | members in n75, 3 bytes each, the number in the last 2: the number of a line of list Channel, less 1: 0 in the file is line 1, 1 is line 2; shown is column "Transmit Frequency" of each in their order, with `\|` between; no such line: an empty text, **but only for** a line that is missing in front of the first one (exports: `asked5-1-a2`); a line that is missing between two others (exports: `asked4-a4-c`, `asked5-1-c1`, `edited-10` and others, 16 samples); for a line that is missing behind the last one or a line that is named while the whole list is empty it is **unknown**, no sample has that | sure | 1317 |
| 6 | Scan Mode | not found in the samples; in all samples it is `Off`, but whether another value can stand there isn't known | unknown | 1 |
| 7 | Priority Channel Select | n74 + 1: 0 = `Off`, 1 = `Priority Channel Select1`, 2 = `Priority Channel Select2`, 3 = `Priority Channel Select1 + Priority Channel Select2` | sure | 4 |
| 8 | Priority Channel 1 | n74 + 2, 2 bytes: the number of a line of list Channel, plus 1: 2 in the file is line 1, 3 is line 2; shown is column "Channel Name"; 0 = `Off`; 1 = `Current Channel`; no such line: an empty text, **but only for** a line that is missing in front of the first one (exports: `asked4-a4-b`, `edit-channel-delete-1`, `edit-channel-delete-1-2`); a line that is missing between two others (exports: `asked4-a4-c`, `asked5-5-a`, `asked5-5-b` and others, 5 samples); for a line that is missing behind the last one or a line that is named while the whole list is empty it is **unknown**, no sample has that; a line that is there but is none of the members in n75: **unknown**, no sample has that (3023 lines were looked at) | sure | 139 |
| 9 | Priority Channel 1 RX Frequency | n74 + 2, 2 bytes: the number of a line of list Channel, plus 1: 2 in the file is line 1, 3 is line 2; shown is column "Receive Frequency"; 0 = an empty text; 1 = an empty text; no such line: an empty text, **but only for** a line that is missing in front of the first one (exports: `asked4-a4-b`, `edit-channel-delete-1`, `edit-channel-delete-1-2`); a line that is missing between two others (exports: `asked4-a4-c`, `asked5-5-a`, `asked5-5-b` and others, 5 samples); for a line that is missing behind the last one or a line that is named while the whole list is empty it is **unknown**, no sample has that; a line that is there but is none of the members in n75: **unknown**, no sample has that (3023 lines were looked at) | sure | 137 |
| 10 | Priority Channel 1 TX Frequency | n74 + 2, 2 bytes: the number of a line of list Channel, plus 1: 2 in the file is line 1, 3 is line 2; shown is column "Transmit Frequency"; 0 = an empty text; 1 = an empty text; no such line: an empty text, **but only for** a line that is missing in front of the first one (exports: `asked4-a4-b`, `edit-channel-delete-1`, `edit-channel-delete-1-2`); a line that is missing between two others (exports: `asked4-a4-c`, `asked5-5-a`, `asked5-5-b` and others, 5 samples); for a line that is missing behind the last one or a line that is named while the whole list is empty it is **unknown**, no sample has that; a line that is there but is none of the members in n75: **unknown**, no sample has that (3023 lines were looked at) | sure | 139 |
| 11 | Priority Channel 2 | n74 + 4, 2 bytes: the number of a line of list Channel, plus 1: 2 in the file is line 1, 3 is line 2; shown is column "Channel Name"; 0 = `Off`; 1 = `Current Channel`; no such line: an empty text, **but only for** a line that is missing between two others (exports: `asked5-5-a`, `asked5-5-b`, `asked5-5-c` and others, 4 samples); for a line that is missing in front of the first one or a line that is missing behind the last one or a line that is named while the whole list is empty it is **unknown**, no sample has that; a line that is there but is none of the members in n75: **unknown**, no sample has that (2989 lines were looked at) | sure | 117 |
| 12 | Priority Channel 2 RX Frequency | n74 + 4, 2 bytes: the number of a line of list Channel, plus 1: 2 in the file is line 1, 3 is line 2; shown is column "Receive Frequency"; 0 = an empty text; 1 = an empty text; no such line: an empty text, **but only for** a line that is missing between two others (exports: `asked5-5-a`, `asked5-5-b`, `asked5-5-c` and others, 4 samples); for a line that is missing in front of the first one or a line that is missing behind the last one or a line that is named while the whole list is empty it is **unknown**, no sample has that; a line that is there but is none of the members in n75: **unknown**, no sample has that (2989 lines were looked at) | sure | 113 |
| 13 | Priority Channel 2 TX Frequency | n74 + 4, 2 bytes: the number of a line of list Channel, plus 1: 2 in the file is line 1, 3 is line 2; shown is column "Transmit Frequency"; 0 = an empty text; 1 = an empty text; no such line: an empty text, **but only for** a line that is missing between two others (exports: `asked5-5-a`, `asked5-5-b`, `asked5-5-c` and others, 4 samples); for a line that is missing in front of the first one or a line that is missing behind the last one or a line that is named while the whole list is empty it is **unknown**, no sample has that; a line that is there but is none of the members in n75: **unknown**, no sample has that (2989 lines were looked at) | sure | 113 |
| 14 | Revert Channel | n74 + 6: 0 = `Selected`, 1 = `Selected + TalkBack`, 2 = `Priority Channel Select1`, 3 = `Priority Channel Select2`, 4 = `Last Called`, 5 = `Last Used`, 6 = `Priority Channel Select1 + TalkBack`, 7 = `Priority Channel Select2 + TalkBack` | sure | 8 |
| 15 | Look Back Time A[s] | n74 + 7: number x 1/10, written with 1 decimals | sure | 46 |
| 16 | Look Back Time B[s] | n74 + 8: number x 1/10, written with 1 decimals | sure | 46 |
| 17 | Dropout Delay Time[s] | n74 + 9: number x 1/10, written with 1 decimals | sure | 50 |
| 18 | Dwell Time[s] | n74 + 10: number x 1/10, written with 1 decimals | sure | 50 |

Fields of the window:

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| Digi Group Hold Times | n74 + 11: 0 ... 29 = `1s`, `2s` ... `30s`, 30 = `30min`, 31 = `Infinite` | sure | window | 32 | `single-scan-Digi_Group_Hold_Times-a`, `single-scan-Digi_Group_Hold_Times-b`, `edited-04`, ... 148 different files in all |
| Digi Pri Hold Times | n74 + 12: 0 ... 29 = `1s`, `2s` ... `30s`, 30 = `30min`, 31 = `Infinite` | sure | window | 32 | `single-scan-Digi_Pri_Hold_Times-a`, `single-scan-Digi_Pri_Hold_Times-b`, `edited-01`, ... 148 different files in all |
| Dropout Delay Time[s] | n74 + 9: 1 ... 50 = `0.1`, `0.2` ... `5.0` | sure | export, column "Dropout Delay Time[s]" | 50 | `single-scan-Dropout_Delay_Time_s-a`, `single-scan-Dropout_Delay_Time_s-b`, `edited-01`, ... 148 different files in all |
| Dwell Time[s] | n74 + 10: 1 ... 50 = `0.1`, `0.2` ... `5.0` | sure | export, column "Dwell Time[s]" | 50 | `single-scan-Dwell_Time_s-a`, `single-scan-Dwell_Time_s-b`, `edited-01`, ... 150 different files in all |
| Look Back Time A[s] | n74 + 7: 5 ... 50 = `0.5`, `0.6` ... `5.0` | sure | export, column "Look Back Time A[s]" | 46 | `single-scan-Look_Back_Time_A_s-a`, `single-scan-Look_Back_Time_A_s-b`, `edited-01`, ... 148 different files in all |
| Look Back Time B[s] | n74 + 8: 5 ... 50 = `0.5`, `0.6` ... `5.0` | sure | export, column "Look Back Time B[s]" | 46 | `single-scan-Look_Back_Time_B_s-a`, `single-scan-Look_Back_Time_B_s-b`, `edited-01`, ... 148 different files in all |
| Priority Channel 1 | n74 + 2, 2 bytes: the number of a line of list Channel, plus 1: 2 in the file is line 1, 3 is line 2; shown is column "Channel Name"; 0 = `Off`; 1 = `Current Channel`; a line that is missing in front of the first one: `Off` (pictures: `asked4-a4-b-first-001`); a line that is missing between two others: `Off` (pictures: `asked4-a4-c-first-001`, `asked5-5-a-first-007`, `asked5-5-b-first-008` and others, 47 pictures of 5 samples), and if no member is there: `Off` (pictures: `asked5-5-b-first-007` and others, 2 pictures of 1 samples); for a line that is missing behind the last one or a line that is named while the whole list is empty or a line that is there but is no member it is **unknown**, no picture shows the box then. The members: members in n75, 3 bytes each, the number in the last 2: the number of a line of list Channel, less 1: 0 in the file is line 1, 1 is line 2; shown is column "Channel Name" of each in their order, with `\|` between; no such line: an empty text, **but only for** a line that is missing in front of the first one (exports: `asked5-1-a2`); a line that is missing between two others (exports: `asked4-a4-c`, `asked5-1-c1`, `edited-10` and others, 16 samples); for a line that is missing behind the last one or a line that is named while the whole list is empty it is **unknown**, no sample has that | sure | window, column "Priority Channel 1" (other words than the window) | 114 | `single-scan-Priority_Channel_1-a`, `single-scan-Priority_Channel_1-b`, `asked4-a4-a`, ... 96 different files in all |
| Priority Channel 2 | n74 + 4, 2 bytes: the number of a line of list Channel, plus 1: 2 in the file is line 1, 3 is line 2; shown is column "Channel Name"; 0 = `Off`; 1 = `Current Channel`; a line that is missing between two others: `Off` (pictures: `asked5-5-a-first-007`, `asked5-5-b-first-008`, `asked5-5-c-first-007` and others, 46 pictures of 4 samples), and if no member is there: `Off` (pictures: `asked5-5-b-first-007` and others, 2 pictures of 1 samples); for a line that is missing in front of the first one or a line that is missing behind the last one or a line that is named while the whole list is empty or a line that is there but is no member it is **unknown**, no picture shows the box then. The members: members in n75, 3 bytes each, the number in the last 2: the number of a line of list Channel, less 1: 0 in the file is line 1, 1 is line 2; shown is column "Channel Name" of each in their order, with `\|` between; no such line: an empty text, **but only for** a line that is missing in front of the first one (exports: `asked5-1-a2`); a line that is missing between two others (exports: `asked4-a4-c`, `asked5-1-c1`, `edited-10` and others, 16 samples); for a line that is missing behind the last one or a line that is named while the whole list is empty it is **unknown**, no sample has that | sure | window, column "Priority Channel 2" (other words than the window) | 89 | `single-scan-Priority_Channel_2-a`, `single-scan-Priority_Channel_2-b`, `asked4-a4-a`, ... 88 different files in all |
| Priority Channel Select | n74 + 1: 0 = `Off`, 1 = `Priority Channel Select1`, 2 = `Priority Channel Select2`, 3 = `Priority Channel Select1 + Priority Channel Select2` | sure | export, column "Priority Channel Select" | 4 | `single-scan-Priority_Channel_1-a`, `single-scan-Priority_Channel_2-a`, `single-scan-Priority_Channel_Select-b`, ... 193 different files in all |
| Revert Channel | n74 + 6: 0 = `Selected`, 1 = `Selected + TalkBack`, 2 = `Priority Channel Select1`, 3 = `Priority Channel Select2`, 4 = `Last Called`, 5 = `Last Used`, 6 = `Priority Channel Select1 + TalkBack`, 7 = `Priority Channel Select2 + TalkBack` | sure | export, column "Revert Channel" | 17 | `single-scan-Revert_Channel-a`, `single-scan-Revert_Channel-b`, `edited-01`, ... 153 different files in all |
| Scan List Name | the text n73 | sure | export, column "Scan List Name" | 272 | `single-scan-Scan_List_Name-a`, `single-scan-Scan_List_Name-b`, `edit-scan-rename-2`, ... 106 different files in all |

### AnalogAddressBook

Part n76, records of n77 + n78 + n79. At most 128 records in a sample; highest line in a sample: 128. Which line it is stands in n77 + 0: the number of the line, less 1: 0 in the file is line 1, 1 is line 2. Windows of lines that stand behind a missing one are in pictures, and show what the record of the line has, but for what is said at the fields: `edited-01-5`, `rehearsal3-random-02-75`, `third-random-01-75`, `third-random-04-75`, `third-random-07-75`, `third-random-10-75`, `third-random-13-75`, `third-random-16-75`, `third-random-19-75`, `third-random-22-75`, `tick-01-b-77`, `wanted-08-amateur-76` and others, 104 pictures of 39 samples.

Export:

| column | name | where and how | how sure | values seen |
|---|---|---|---|---|
| 1 | No. | the line number of the record | sure | 128 |
| 2 | Number | the text n78 | sure | 2158 |
| 3 | Name | the text n79 | sure | 2352 |

Fields of the window:

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| Name | the text n79 | sure | export, column "Name" | 273 | `single-book-Name-a`, `single-book-Name-b`, `edit-book-rename-2`, ... 107 different files in all |
| Number | the text n78 | sure | export, column "Number" | 247 | `single-book-Number-a`, `single-book-Number-b`, `edited-01`, ... 98 different files in all |

### ContactTalkGroups

Part n80, records of n81 + n82. At most 10000 records in a sample; highest line in a sample: 10000. Which line it is stands in n81 + 3, 2 bytes: the number of the line.

The size in front of the records has 3 bytes. The largest one in a sample is 178,895 bytes (`records-ContactTalkGroups-count-10000`), which needs all of them. Windows of lines that stand behind a missing one are in pictures, and show what the record of the line has, but for what is said at the fields: `allcall-b-first-004`, `asked4-a15-a-first-012`, `asked5-8-c-first-002`, `third-edited-04-9`, `third-random-02-65`, `third-random-06-65`, `third-random-10-65`, `third-random-14-65`, `third-random-18-65`, `third-random-22-65`, `wanted-08-a-66`, `wanted-08-c-66` and others, 189 pictures of 48 samples.

Export:

| column | name | where and how | how sure | values seen |
|---|---|---|---|---|
| 1 | No. | the line number of the record | sure | 10000 |
| 2 | Radio ID | n81 + 0, 3 bytes: number | sure | 20120 |
| 3 | Name | text 1 of the packed texts n82 | sure | 20218 |
| 4 | Call Type | n81 + 5, bits 30: 0 = `Private Call`, 16 = `Group Call`, 32 = `All Call` | sure | 3 |
| 5 | Call Alert | n81 + 5, bits c0: 0 = `None`, 64 = `Ring`, 128 = `Online Alert` | sure | 3 |

Fields of the window:

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| Call Alert | n81 + 5, bits c0: 0 = `None`, 64 = `Ring`, 128 = `Online Alert`. **What the box shows depends on another setting.** It shows just this for: `None` if (it is no All Call or no contact of ContactTalkGroups has the number 16777215 or the All Call with 16777215 in ContactTalkGroups is on the line with the same number, this one or the All Call with 16777215 in ContactTalkGroups is on a line with another number) (pictures: `allcall-e-first-004`, `asked4-a15-a-first-012`, `number-contact-TG_DMR_ID-high-0` and others, 62 pictures of 20 samples); `Ring` and `Online Alert` if Contact/Talk Groups: Call Type in n81 + 5, bits 30 is 0 (Private Call) (pictures: `asked5-8-a-first-003`, `sweep-contact-private-alert-3-0`, `sweep-windows-009-9` and others, 18 pictures of 8 samples). It shows **`Online Alert`** instead of `Ring` if Contact/Talk Groups: Call Type in n81 + 5, bits 30 is one of 16 (Group Call), 32 (All Call) and (it is no All Call or no contact of ContactTalkGroups has the number 16777215 or the All Call with 16777215 in ContactTalkGroups is on the line with the same number, this one) (pictures: `asked4-a11-b-first-002`, `asked5-8-a-first-001`, `asked5-8-b-first-039` and others, 16 pictures of 3 samples); **`None`** instead of `Online Alert` if Contact/Talk Groups: Call Type in n81 + 5, bits 30 is one of 16 (Group Call), 32 (All Call) and (it is no All Call or no contact of ContactTalkGroups has the number 16777215 or the All Call with 16777215 in ContactTalkGroups is on the line with the same number, this one) (pictures: `allcall-b-first-004`, `asked5-8-c-first-002`, `single-contact-Call_Alert-b-0` and others, 25 pictures of 12 samples). For `Online Alert` that shows `None` there are 20 lines with a picture of the window before any key or click (for example asked5-8-a (line 7)) (2 combinations of these settings, the rarest with 12 lines). For `Ring` that shows `Online Alert` there are 16 lines with a picture of the window before any key or click (for example asked4-a11-b (line 13)) (2 combinations of these settings, the rarest with 8 lines). Else: unknown | sure | window, column "Call Alert" (other words than the window) | 5 | `asked4-a11-a`, `edited-02`, `edited-06`, ... 123 different files in all |
| Call Type | n81 + 5, bits 30: 0 = `Private Call`, 16 = `Group Call`, 32 = `All Call`. **What the box shows depends on another setting.** It shows just this for: `Private Call` and `Group Call` if export column "Radio ID" in n81 + 0, 3 bytes is not 16777215 (pictures: `asked4-a11-a-first-003`, `asked5-8-a-first-003`, `asked5-8-c-first-003` and others, 10 pictures of 7 samples); `All Call` if (no contact of ContactTalkGroups has the number 16777215 or the All Call with 16777215 in ContactTalkGroups is on the line with the same number, this one) (pictures: `allcall-b-first-004`, `allcall-i-first-004`, `third-random-22-first-082` and others, 21 pictures of 13 samples). It shows **`Group Call`** instead of `All Call` if the All Call with 16777215 in ContactTalkGroups is on a line with another number and export column "Radio ID" in n81 + 0, 3 bytes is not 16777215 (pictures: `allcall-j-first-008` and others, 2 pictures of 1 samples). For `All Call` that shows `Group Call` there is a picture of a window before any key or click (for example allcall-j (line 8)). **Only this one line shows it**, so it isn't settled that nothing else of the line matters. Else: unknown | likely | window, column "Call Type" (other words than the window) | 3 | `single-contact-Call_Type-a`, `allcall-b`, `asked5-8-c`, ... 139 different files in all |
| Name | text 1 of the packed texts n82 | sure | export, column "Name" | 280 | `single-contact-Name-a`, `single-contact-Name-b`, `allcall-b`, ... 116 different files in all |
| TG/DMR ID | n81 + 0, 3 bytes: number. **What the box shows depends on another setting.** It shows just this for: any number if (it is no All Call or the All Call with 16777215 in ContactTalkGroups is on a line with another number) and export column "Radio ID" in n81 + 0, 3 bytes is not 16777215 (pictures: `allcall-j-first-008`, `asked5-8-b-first-037`, `single-contact-Call_Type-a-0` and others, 74 pictures of 20 samples). It shows **`16777215`** instead of any number if it is an All Call and (no contact of ContactTalkGroups has the number 16777215 or the All Call with 16777215 in ContactTalkGroups is on the line with the same number, this one) (pictures: `allcall-b-first-004`, `asked4-a11-a-first-001`, `late-edited-02-first-005` and others, 45 pictures of 18 samples). For any number that shows `16777215` there are 34 lines with a picture of the window before any key or click (for example allcall-b (line 3)) (2 combinations of these settings, the rarest with 14 lines). Else: unknown | sure | window, column "Radio ID" (other words than the window) | 195 | `single-contact-TG_DMR_ID-a`, `single-contact-TG_DMR_ID-b`, `edited-02`, ... 97 different files in all |

### DigitalContactList

Part n83, records of n84 + n85. At most 500000 records in a sample; highest line in a sample: 500000. Which line it is stands in n84 + 3, 2 bytes, its highest bits in n84 + 5, bits 07: the number of the line.

**From line 65,536 on the number doesn't fit into 2 bytes.** Up to line 65,535 the bits 07 of byte 5 of the record are 0. From line 65,536 on they hold how many times 65,536 has to be added: line = n84 + 3, 2 bytes + 65,536 x (the bits as a number). So line 65,536 has 0 in the 2 bytes and 1 in the bits. It is the number of the line that decides, not how many lines there are. What the other bits of byte 5 mean doesn't change. These samples have such lines: `long-066007` (66,007 lines, the highest is 66,007), `third-long-03` (68,204 lines, the highest is 68,210), `long-070013` (70,013 lines, the highest is 70,013), `long-070013-edited` (70,009 lines, the highest is 70,014), `third-long-04` (91,352 lines, the highest is 91,358), `long-100000` (100,000 lines, the highest is 100,000), `long-100003-filled` (100,003 lines, the highest is 100,003), `rehearsal3-long-01` (110,021 lines, the highest is 110,021), `third-long-05` (138,017 lines, the highest is 138,017), `long-150029` (150,029 lines, the highest is 150,029), `long-200000` (200,000 lines, the highest is 200,000), `wanted3-01-a` (200,000 lines, the highest is 200,000), `wanted3-01-c` (199,998 lines, the highest is 200,000), `third-long-06` (262,147 lines, the highest is 262,147), `long-300007` (300,007 lines, the highest is 300,007), `third-long-07` (417,923 lines, the highest is 417,923), `third-long-08` (499,993 lines, the highest is 499,993), `long-500000` (500,000 lines, the highest is 500,000), `long-500001` (500,000 lines, the highest is 500,000), `wanted3-01-b` (500,000 lines, the highest is 500,000). All of them have both line 65,535 and line 65,536, so the place of the change is exact. The highest line in a sample without such lines is 65,003 (`long-065003`). The bits 08 of byte 5 are 0 in all samples. A line that needs more bits would be 524,288 or higher, and no sample has one: the CPS keeps at most 500,000 lines (notes of the bundle). So it isn't known what these bits mean. The number of the line can't be told if they aren't 0; the file has to be refused then.

The size in front of the records has 4 bytes. The largest one in a sample is 24,438,403 bytes (`wanted3-01-b`), which needs all of them. Windows of lines that stand behind a missing one are in pictures, and show what the record of the line has, but for what is said at the fields: `allcall-a-first-001`, `asked4-a11-c-first-001`, `asked4-a12-e-first-001`, `asked5-9-b-first-002`, `long-070013-edited-after-line-2`, `third-edited-04-11`, `third-long-01-after-line-12928`, `third-random-03-71`, `third-random-08-71`, `third-random-13-71`, `third-random-18-71`, `third-random-23-71` and others, 264 pictures of 68 samples.

Export:

| column | name | where and how | how sure | values seen |
|---|---|---|---|---|
| 1 | No. | the line number of the record | sure | 500000 |
| 2 | Radio ID | n84 + 0, 3 bytes: number | sure | 4098927 |
| 3 | Callsign | text 3 of the packed texts n85 | sure | 2868331 |
| 4 | Name | text 1 of the packed texts n85 | sure | 2960271 |
| 5 | City | text 2 of the packed texts n85 | sure | 2823688 |
| 6 | State | text 4 of the packed texts n85 | sure | 2839094 |
| 7 | Country | text 5 of the packed texts n85 | sure | 2855706 |
| 8 | Remarks | text 6 of the packed texts n85 | sure | 2839115 |
| 9 | Call Type | n84 + 5, bits 30: 0 = `Private Call`, 16 = `Group Call`, 32 = `All Call` | sure | 3 |
| 10 | Call Alert | n84 + 5, bits c0: 0 = `None`, 64 = `Ring`, 128 = `Online Alert`; `Online Alert` turns into `Online Reminder` if the line is in Friend List | sure | 4 |

Fields of the window:

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| Call Alert | n84 + 5, bits c0: 0 = `None`, 64 = `Ring`, 128 = `Online Alert`; `Online Alert` turns into `Online Reminder` if the line is in Friend List. **What the box shows depends on another setting.** It shows just this for: `None` if (it is no All Call or no contact of ContactTalkGroups has the number 16777215 and no other one of DigitalContactList or the All Call with 16777215 in ContactTalkGroups is on the line with the same number or the All Call with 16777215 in ContactTalkGroups is on a line with another number) (pictures: `allcall-b-first-001`, `asked4-a12-c-first-001`, `asked5-9-c-first-001` and others, 133 pictures of 26 samples); `Ring` and `Online Alert` and `Online Reminder` if Digital Contact List 1: Call Type in n84 + 5, bits 30 is 0 (Private Call) (pictures: `asked5-8-a-first-034`, `single-digital-Call_Alert-a-0`, `single-digital-Name-b-0` and others, 19 pictures of 9 samples). It shows **`Online Alert`** instead of `Ring` if Digital Contact List 1: Call Type in n84 + 5, bits 30 is one of 16 (Group Call), 32 (All Call) and (it is no All Call or no contact of ContactTalkGroups has the number 16777215 and no other one of DigitalContactList or the All Call with 16777215 in ContactTalkGroups is on the line with the same number or the All Call with 16777215 in ContactTalkGroups is on a line with another number) (pictures: `allcall-e-first-001`, `allcall-j-first-001`, `asked4-a11-d-first-001` and others, 22 pictures of 5 samples); **`None`** instead of `Online Alert` if Digital Contact List 1: Call Type in n84 + 5, bits 30 is one of 16 (Group Call), 32 (All Call) and (it is no All Call or no contact of ContactTalkGroups has the number 16777215 and no other one of DigitalContactList or the All Call with 16777215 in ContactTalkGroups is on the line with the same number or the All Call with 16777215 in ContactTalkGroups is on a line with another number) (pictures: `allcall-a-first-001`, `asked5-8-c-first-009`, `random-05-69` and others, 49 pictures of 25 samples). For `Online Alert` that shows `None` there are 33 lines with a picture of the window before any key or click (for example asked4-a11-d (line 6)) (3 combinations of these settings, the rarest with 3 lines). For `Ring` that shows `Online Alert` there are 19 lines with a picture of the window before any key or click (for example asked4-a11-d (line 1)) (3 combinations of these settings, the rarest with 2 lines). Else: unknown | sure | window, column "Call Alert" (other words than the window) | 4 | `single-digital-Call_Alert-a`, `single-digital-Call_Alert-b`, `edited-06`, ... 144 different files in all |
| Call Type | n84 + 5, bits 30: 0 = `Private Call`, 16 = `Group Call`, 32 = `All Call`. **What the box shows depends on another setting.** It shows just this for: `Private Call` and `Group Call` if export column "Radio ID" in n84 + 0, 3 bytes is not 16777215 (pictures: `asked4-a11-c-first-001`, `asked4-a12-e-first-002`, `asked5-9-c-first-005` and others, 113 pictures of 19 samples); `All Call` if (no contact of ContactTalkGroups has the number 16777215 and no other one of DigitalContactList or the All Call with 16777215 in ContactTalkGroups is on the line with the same number) (pictures: `allcall-a-first-001`, `asked4-a11-c-first-002`, `asked5-9-a-first-001` and others, 74 pictures of 29 samples). It shows **`Group Call`** instead of `All Call` if the All Call with 16777215 in ContactTalkGroups is on a line with another number (pictures: `allcall-g-first-001`, `allcall-i-first-001`, `allcall-j-first-001` and others, 19 pictures of 5 samples). For `All Call` that shows `Group Call` there are 9 lines with a picture of the window before any key or click (for example allcall-g (line 3)) (2 combinations of these settings, the rarest with 5 lines). Else: unknown | sure | window, column "Call Type" (other words than the window) | 3 | `single-digital-Call_Type-a`, `allcall-a`, `edited-06`, ... 140 different files in all |
| City | text 2 of the packed texts n85 | sure | export, column "City" | 279 | `single-digital-City-a`, `single-digital-City-b`, `allcall-a`, ... 116 different files in all |
| Country | text 5 of the packed texts n85 | sure | export, column "Country" | 274 | `single-digital-Country-a`, `single-digital-Country-b`, `allcall-a`, ... 115 different files in all |
| Name | text 1 of the packed texts n85 | sure | export, column "Name" | 277 | `single-digital-Name-a`, `single-digital-Name-b`, `allcall-a`, ... 116 different files in all |
| Remarks | text 6 of the packed texts n85 | sure | export, column "Remarks" | 279 | `single-digital-Remarks-a`, `single-digital-Remarks-b`, `allcall-a`, ... 115 different files in all |
| Repeater Number | text 3 of the packed texts n85 | sure | export, column "Callsign" | 246 | `single-digital-Repeater_Number-a`, `single-digital-Repeater_Number-b`, `allcall-a`, ... 107 different files in all |
| State/Prov | text 4 of the packed texts n85 | sure | export, column "State" | 275 | `single-digital-State_Prov-a`, `single-digital-State_Prov-b`, `allcall-a`, ... 115 different files in all |
| TG/DMR ID | n84 + 0, 3 bytes: number. **What the box shows depends on another setting.** It shows just this for: any number if (it is no All Call or the All Call with 16777215 in ContactTalkGroups is on a line with another number) and export column "Radio ID" in n84 + 0, 3 bytes is not 16777215 (pictures: `allcall-i-first-001`, `asked4-a12-d-first-002`, `asked5-9-c-first-005` and others, 123 pictures of 21 samples). It shows **`16777215`** instead of any number if it is an All Call and (no contact of ContactTalkGroups has the number 16777215 and no other one of DigitalContactList or the All Call with 16777215 in ContactTalkGroups is on the line with the same number) (pictures: `allcall-a-first-001`, `asked4-a11-c-first-002`, `asked5-9-a-first-001` and others, 74 pictures of 29 samples); **an empty box** instead of any number if it is an All Call and the All Call with 16777215 in ContactTalkGroups is on a line with another number and export column "Radio ID" in n84 + 0, 3 bytes is 16777215 (pictures: `allcall-g-first-001`, `allcall-i-first-003`, `allcall-j-first-006` and others, 9 pictures of 5 samples). For any number that shows an empty box there are 4 lines with a picture of the window before any key or click (for example allcall-g (line 3)). For any number that shows `16777215` there are 58 lines with a picture of the window before any key or click (for example allcall-a (line 3)) (4 combinations of these settings, the rarest with 3 lines). Else: unknown | sure | window, column "Radio ID" (other words than the window) | 242 | `single-digital-TG_DMR_ID-a`, `single-digital-TG_DMR_ID-b`, `asked4-a12-b`, ... 99 different files in all |

### Friend List

Part n86, records of n87. At most 11 records in a sample; highest line in a sample: 11. The records have no number: the n-th record is line n.

Fields of the window:

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| TG/DMR ID | n87 + 0, 3 bytes: the number of a line of list DigitalContactList, less 1: 0 in the file is line 1, 1 is line 2; shown is column "Radio ID"; a line with something else in column "Call Type" than `Private Call`: **unknown**, no sample names one | sure | window | 108 | `asked4-a8-c`, `asked4-a8-d`, `cell-friends-1`, ... 109 different files in all |

### PrefabricatedSMS

Part n88, records of n89 + n90. At most 100 records in a sample; highest line in a sample: 100. Which line it is stands in n89 + 0: the number of the line, less 1: 0 in the file is line 1, 1 is line 2. Windows of lines that stand behind a missing one are in pictures, and show what the record of the line has, but for what is said at the fields: `asked4-a15-a-first-022`, `rehearsal3-edited-01-11`, `third-edited-03-10`, `third-edited-06-12`, `third-random-01-68`, `third-random-04-69`, `third-random-07-69`, `third-random-10-68`, `third-random-13-68`, `third-random-16-68`, `third-random-19-70`, `third-random-22-68` and others, 115 pictures of 45 samples.

Export:

| column | name | where and how | how sure | values seen |
|---|---|---|---|---|
| 1 | No. | the line number of the record | sure | 100 |
| 2 | Text | the text n90 | sure | 2618 |

Fields of the window:

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| Content | the text n90 | sure | export, column "Text" | 272 | `single-sms-Content-a`, `single-sms-Content-b`, `edit-sms-rename-2`, ... 106 different files in all |

### FM

Part n91, records of n92. At most 101 records in a sample; highest line in a sample: 101. Which line it is stands in n92 + 0: the number of the line, less 1: 0 in the file is line 1, 1 is line 2. Record 101 is in every file, though the CPS neither shows nor exports it (unknown what it is for). Windows of lines that stand behind a missing one are in pictures, and show what the record of the line has, but for what is said at the fields: `edited-03-11`, `third-edited-01-10`, `third-edited-09-11`, `third-random-03-55`, `third-random-06-55`, `third-random-09-55`, `third-random-12-55`, `third-random-15-55`, `third-random-18-55`, `third-random-21-55`, `third-random-24-55`, `wanted-08-alias-56` and others, 110 pictures of 40 samples.

Export:

| column | name | where and how | how sure | values seen |
|---|---|---|---|---|
| 1 | No. | the line number of the record | sure | 100 |
| 2 | Frequency[MHz] | n92 + 2, 2 bytes: number x 1/100, written with 3 decimals | sure | 401 |
| 3 | Scan | n92 + 1: 0 = `Del`, 1 = `Add` | sure | 2 |

Fields of the window:

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| Frequency[MHz] | n92 + 2, 2 bytes: number x 1/100, written with 2 decimals | sure | export, column "Frequency[MHz]" (other words than the window) | 192 | `single-fm-Frequency_MHz-a`, `single-fm-Frequency_MHz-b`, `edited-03`, ... 99 different files in all |
| Scan | n92 + 1: 0 = `Del`, 1 = `Add` | sure | export, column "Scan" | 2 | `single-fm-Scan-a`, `edited-03`, `single-fm-Scan-b`, ... 148 different files in all |

### ReceiveGroupCallList

Part n93, records of n94 + n95 + n96. At most 250 records in a sample; highest line in a sample: 250. Which line it is stands in n94 + 0: the number of the line, less 1: 0 in the file is line 1, 1 is line 2. Windows of lines that stand behind a missing one are in pictures, and show what the record of the line has, but for what is said at the fields: `asked4-a9-a-first-001`, `asked5-1-a3-first-023`, `asked5-1-c2-1-first-023`, `asked5-1-e1-2-first-023`, `asked5-gap-a-first-011`, `rehearsal3-random-02-49`, `third-edited-12-8`, `third-random-04-49`, `third-random-08-49`, `third-random-12-49`, `third-random-16-49`, `third-random-20-49` and others, 134 pictures of 59 samples.

Export:

| column | name | where and how | how sure | values seen |
|---|---|---|---|---|
| 1 | No. | the line number of the record | sure | 250 |
| 2 | Group Name | the text n95 | sure | 1613 |
| 3 | Contact | members in n96, 2 bytes each: the number of a line of list ContactTalkGroups, less 1: 0 in the file is line 1, 1 is line 2; shown is column "Name" of each in their order, with `\|` between; no such line: an empty text, **but only for** a line that is missing in front of the first one (exports: `asked5-1-a1`, `asked5-1-a2`, `asked5-1-a3`); a line that is missing behind the last one (exports: `asked5-1-c1`); a line that is missing between two others (exports: `asked4-a9-a`, `third-edited-01`, `third-edited-07` and others, 19 samples); for a line that is named while the whole list is empty it is **unknown**, no sample has that | sure | 1460 |
| 4 | Contact TG/DMR ID | members in n96, 2 bytes each: the number of a line of list ContactTalkGroups, less 1: 0 in the file is line 1, 1 is line 2; shown is column "Radio ID" of each in their order, with `\|` between; no such line: `-1`, **but only for** a line that is missing in front of the first one (exports: `asked5-1-a1`, `asked5-1-a2`, `asked5-1-a3`); a line that is missing behind the last one (exports: `asked5-1-c1`); a line that is missing between two others (exports: `asked4-a9-a`, `third-edited-01`, `third-edited-07` and others, 19 samples); for a line that is named while the whole list is empty it is **unknown**, no sample has that | sure | 1458 |

Fields of the window:

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| Receive Group Name | the text n95 | sure | export, column "Group Name" | 261 | `single-group-Receive_Group_Name-a`, `single-group-Receive_Group_Name-b`, `edit-group-rename-2`, ... 101 different files in all |

### Encryption Code

Part n97, records of n98. At most 5 records in a sample; highest line in a sample: 20. Which line it is stands in n98 + 0: the number of the line, less 1: 0 in the file is line 1, 1 is line 2. Windows of lines that stand behind a missing one are in pictures, and show what the record of the line has, but for what is said at the fields: `edited-10-10`, `fresh-edited-08-4`, `rehearsal3-random-01-0`, `third-edited-06-0`, `third-random-02-1`, `third-random-05-2`, `third-random-08-1`, `third-random-11-1`, `third-random-14-1`, `third-random-17-1`, `third-random-20-1`, `third-random-23-1` and others, 174 pictures of 44 samples.

Fields of the window:

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| Encryption Id | n98 + 1, 2 bytes: 4 hexadecimal figures | sure | window | 330 | `single-code-Encryption_Id-a`, `single-code-Encryption_Id-b`, `edited-01`, ... 96 different files in all |
| Encryption Key | n98 + 3, 2 bytes: 4 hexadecimal figures | sure | as typed | 330 | `single-code-Encryption_Key-a`, `single-code-Encryption_Key-b`, `edited-01`, ... 96 different files in all |

### AutoRepeaterOffsetFrequencys

Part n99, records of n100. At most 7 records in a sample; highest line in a sample: 34. Which line it is stands in n100 + 0: the number of the line, less 1: 0 in the file is line 1, 1 is line 2. Windows of lines that stand behind a missing one are in pictures, and show what the record of the line has, but for what is said at the fields: `edited-01-8`, `edited-07-3`, `fresh-edited-06-11`, `rehearsal3-random-01-14`, `third-edited-07-4`, `third-edited-12-2`, `third-random-04-14`, `third-random-08-14`, `third-random-12-14`, `third-random-16-14`, `third-random-20-14`, `third-random-24-15` and others, 153 pictures of 57 samples.

Export:

| column | name | where and how | how sure | values seen |
|---|---|---|---|---|
| 1 | No. | the line number of the record | sure | 29 |
| 2 | Offset Frequency | n100 + 1, 3 bytes: number x 10 Hz, written in KHz with 2 decimals below 1000000, else in MHz with 5 decimals | sure | 383 |

Fields of the window:

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| Offset Frequency[MHz] | n100 + 1, 3 bytes: number x 1/100000, written with 5 decimals | sure | export, column "Offset Frequency" (other words than the window) | 299 | `single-offset-Offset_Frequency_MHz-a`, `single-offset-Offset_Frequency_MHz-b`, `edited-01`, ... 109 different files in all |

### 2Tone decode

Part n101, records of n102 + n103. At most 16 records in a sample; highest line in a sample: 16. Which line it is stands in n102 + 0: the number of the line, less 1: 0 in the file is line 1, 1 is line 2.

Fields of the window:

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| Response | n102 + 5: 0 = `None`, 1 = `Beep Tone`, 2 = `Beep Tone & Respond` | sure | window | 3 | `asked4-a5-c`, `asked4-a5-d`, `asked5-1-a3`, ... 120 different files in all |
| 2nd Tone Frequency[Hz] | n102 + 3, 2 bytes: number x 1/10, written with 1 decimals; 0 = an empty text | sure | window | 560 | `asked4-a5-c`, `asked4-a5-d`, `asked5-1-a1`, ... 120 different files in all |
| Name | the text n103 | sure | window | 568 | `asked4-a5-c`, `asked4-a5-d`, `asked5-1-a1`, ... 120 different files in all |
| 1st Tone Frequency[Hz] | n102 + 1, 2 bytes: number x 1/10, written with 1 decimals | sure | window | 556 | `asked4-a5-c`, `asked4-a5-d`, `asked5-1-a1`, ... 132 different files in all |

### RoamingChannel

Part n115, records of n116 + n117. At most 250 records in a sample; highest line in a sample: 250. Which line it is stands in n116 + 0, 2 bytes: the number of the line, less 1: 0 in the file is line 1, 1 is line 2. Windows of lines that stand behind a missing one are in pictures, and show what the record of the line has, but for what is said at the fields: `fresh-edited-03-9`, `rehearsal3-random-01-43`, `third-edited-05-7`, `third-edited-12-7`, `third-random-03-43`, `third-random-06-43`, `third-random-09-43`, `third-random-12-43`, `third-random-15-44`, `third-random-18-43`, `third-random-21-43`, `third-random-24-43` and others, 109 pictures of 43 samples.

Export:

| column | name | where and how | how sure | values seen |
|---|---|---|---|---|
| 1 | No. | the line number of the record | sure | 250 |
| 2 | Receive Frequency | n116 + 2, 4 bytes: number x 1/100000, written with 5 decimals | sure | 2609 |
| 3 | Transmit Frequency | n116 + 6, 4 bytes: number x 1/100000, written with 5 decimals | sure | 2621 |
| 4 | Color Code | n116 + 10: number; 16 = `No Use` | sure | 17 |
| 5 | Slot | n116 + 11: 0 = `Slot1`, 1 = `Slot2`, 2 = `No Use` | sure | 3 |
| 6 | Name | the text n117 | sure | 2736 |

Fields of the window:

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| Color Code | n116 + 10: 0 ... 15 = `0`, `1` ... `15`, 16 = `No Use` | sure | export, column "Color Code" | 17 | `single-roamch-Color_Code-a`, `single-roamch-Color_Code-b`, `edited-01`, ... 151 different files in all |
| Name | the text n117 | sure | export, column "Name" | 270 | `single-roamch-Name-a`, `single-roamch-Name-b`, `edit-roamch-rename-2`, ... 110 different files in all |
| Receive Frequency | n116 + 2, 4 bytes: number x 1/100000, written with 5 decimals | sure | export, column "Receive Frequency" | 265 | `single-roamch-Receive_Frequency-a`, `single-roamch-Receive_Frequency-b`, `edited-01`, ... 102 different files in all |
| Slot | n116 + 11: 0 = `Slot1`, 1 = `Slot2`, 2 = `No Use` | sure | export, column "Slot" | 3 | `single-roamch-Slot-a`, `single-roamch-Slot-b`, `fresh-edited-11`, ... 151 different files in all |
| Transmit Frequency | n116 + 6, 4 bytes: number x 1/100000, written with 5 decimals | sure | export, column "Transmit Frequency" | 263 | `single-roamch-Transmit_Frequency-a`, `single-roamch-Transmit_Frequency-b`, `edited-01`, ... 102 different files in all |

### RoamingZone

Part n118, records of n119 + n120 + n121. At most 64 records in a sample; highest line in a sample: 64. Which line it is stands in n119 + 0, 2 bytes: the number of the line, less 1: 0 in the file is line 1, 1 is line 2. Windows of lines that stand behind a missing one are in pictures, and show what the record of the line has, but for what is said at the fields: `asked4-a9-g-first-003`, `asked5-1-a3-first-024`, `asked5-1-c2-1-first-024`, `asked5-1-e1-2-first-024`, `edited-04-6`, `third-edited-05-8`, `third-random-02-46`, `third-random-06-46`, `third-random-10-46`, `third-random-14-46`, `third-random-18-46`, `third-random-22-46` and others, 130 pictures of 57 samples.

Export:

The first line of this export has other names than its columns: `No.`, `Name`, `Roaming Channel Member`, (empty). The columns are counted here by their values.

| column | name | where and how | how sure | values seen |
|---|---|---|---|---|
| 1 | No. | the line number of the record | sure | 64 |
| 2 | Name | the text n120 | sure | 1120 |
| 3 | Roaming Channel Member | members in n121, 1 byte each: the number of a line of list RoamingChannel, less 1: 0 in the file is line 1, 1 is line 2; shown is column "Name" of each in their order, with `\|` between | sure | 1114 |

Fields of the window:

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| Roaming Zone Name | the text n120 | sure | export, column "Name" | 271 | `single-roamzone-Roaming_Zone_Name-a`, `single-roamzone-Roaming_Zone_Name-b`, `edit-roamzone-rename-2`, ... 109 different files in all |

### AMAir

Part n123, records of n124. At most 101 records in a sample; highest line in a sample: 101. Which line it is stands in n124 + 0: the number of the line, less 1: 0 in the file is line 1, 1 is line 2. 16 bytes for each record stand in a row of its own, part n125. They hold a text up to the first 0; behind it there are only zeros in all samples. Record 101 is in every file, though the CPS neither shows nor exports it (unknown what it is for). Windows of lines that stand behind a missing one are in pictures, and show what the record of the line has, but for what is said at the fields: `asked4-a7-f-first-002`, `asked4-a7-g-first-002`, `asked5-10-1a-first-002`, `asked5-10-1b-first-002`, `edited-12-5`, `fresh-edited-10-5`, `late-edited-02-first-022`, `third-edited-01-first-054`, `third-edited-03-first-046`, `third-edited-06-first-047`, `third-edited-09-first-052`, `tick-01-b-54` and others, 48 pictures of 20 samples. The CPS exports these lines even if they aren't in the file, with texts of its own: line 1: `1`, `108.0000`, `1`, (as for a line that is there, see below).

**The lines that aren't in the file, in the words of the window:** AM Air: Frequency[MHz] `108.00000` (pictures: `asked4-a7-f-first-001`, `asked4-a7-g-first-001`, `asked5-10-1a-first-001` and others, 4 pictures of 4 samples); AM Air: Name as in the export, up to a zero and without the spaces that fill it up (pictures: `asked4-a7-f-first-001`, `asked4-a7-g-first-001`, `asked5-10-1a-first-001` and others, 4 pictures of 4 samples); AM Air: Scan `Add` (pictures: `asked4-a7-f-first-001`, `asked4-a7-g-first-001`, `asked5-10-1a-first-001` and others, 4 pictures of 4 samples).

Export:

| column | name | where and how | how sure | values seen |
|---|---|---|---|---|
| 1 | No. | the line number of the record | sure | 100 |
| 2 | Frequency[MHz] | n124 + 2, 3 bytes: number x 1/100000, written with 4 decimals | sure | 1033 |
| 3 | Scan | n124 + 1: 0 = `0`, 1 = `1` | sure | 2 |
| 4 | Name | the 16 bytes that stand behind the list for the record: letters up to the first 0; the export adds that 0 and fills up with spaces to 16 bytes. The n-th exported line gets the bytes of line n, not of the n-th record | sure | 2457 |

Fields of the window:

| field | where and how | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|
| Frequency[MHz] | n124 + 2, 3 bytes: number x 1/100000, written with 5 decimals | sure | export, column "Frequency[MHz]" (other words than the window) | 297 | `single-am-Frequency_MHz-a`, `single-am-Frequency_MHz-b`, `asked4-a14-i`, ... 112 different files in all |
| Name | the bytes that stand behind the list for its records (part n125): the n-th 16 bytes for LINE n, not for the n-th record; the letters up to the first 0; empty if there are fewer than n | sure | window | 259 | `single-am-Name-a`, `single-am-Name-b`, `asked4-a14-i`, ... 107 different files in all |
| Scan | n124 + 1: 0 = `Del`, 1 = `Add` | sure | export, column "Scan" (other words than the window) | 2 | `single-am-Scan-a`, `edited-05`, `single-am-Scan-b`, ... 147 different files in all |

## Tables of a fixed number of lines

### APRS

1 line, all always in the file.

| column | name | line 1 | step | how sure | values seen |
|---|---|---|---|---|---|
| 1 | Manual TX Interval[s] | n106 + 10: number |  | sure | 256 |
| 2 | APRS Auto TX Interval[s] | n106 + 11: number |  | sure | 256 |
| 3 | Support For Roaming | n122 + 23: number |  | sure | 2 |
| 4 | Fixed Location Beacon | n106 + 13: number |  | sure | 2 |
| 5 | LatiDegree | n106 + 14: number |  | sure | 50 |
| 6 | LatiMinInt | n106 + 15: number |  | sure | 45 |
| 7 | LatiMinMark | n106 + 16: number |  | sure | 58 |
| 8 | North or South | n106 + 17: number |  | sure | 2 |
| 9 | LongtiDegree | n106 + 18: number |  | sure | 68 |
| 10 | LongtiMinInt | n106 + 19: number |  | sure | 44 |
| 11 | LongtiMinMark | n106 + 20: number |  | sure | 58 |
| 12 | East or West Hemisphere | n106 + 21: number |  | sure | 2 |
| 13 | channel1 | n122 + 7, 2 bytes: number |  | sure | 433 |
| 14 | slot1 | n122 + 24: number |  | sure | 3 |
| 15 | Aprs Tg1 | n122 + 33, 3 bytes: number |  | sure | 707 |
| 16 | Call Type1 | n122 + 65: number |  | sure | 3 |
| 17 | channel2 | n122 + 9, 2 bytes: number |  | sure | 433 |
| 18 | slot2 | n122 + 25: number |  | sure | 3 |
| 19 | Aprs Tg2 | n122 + 37, 3 bytes: number |  | sure | 707 |
| 20 | Call Type2 | n122 + 66: number |  | sure | 3 |
| 21 | channel3 | n122 + 11, 2 bytes: number |  | sure | 433 |
| 22 | slot3 | n122 + 26: number |  | sure | 3 |
| 23 | Aprs Tg3 | n122 + 41, 3 bytes: number |  | sure | 707 |
| 24 | Call Type3 | n122 + 67: number |  | sure | 3 |
| 25 | channel4 | n122 + 13, 2 bytes: number |  | sure | 433 |
| 26 | slot4 | n122 + 27: number |  | sure | 3 |
| 27 | Aprs Tg4 | n122 + 45, 3 bytes: number |  | sure | 707 |
| 28 | Call Type4 | n122 + 68: number |  | sure | 3 |
| 29 | channel5 | n122 + 15, 2 bytes: number |  | sure | 433 |
| 30 | slot5 | n122 + 28: number |  | sure | 3 |
| 31 | Aprs Tg5 | n122 + 49, 3 bytes: number |  | sure | 707 |
| 32 | Call Type5 | n122 + 69: number |  | sure | 3 |
| 33 | channel6 | n122 + 17, 2 bytes: number |  | sure | 433 |
| 34 | slot6 | n122 + 29: number |  | sure | 3 |
| 35 | Aprs Tg6 | n122 + 53, 3 bytes: number |  | sure | 707 |
| 36 | Call Type6 | n122 + 70: number |  | sure | 3 |
| 37 | channel7 | n122 + 19, 2 bytes: number |  | sure | 433 |
| 38 | slot7 | n122 + 30: number |  | sure | 3 |
| 39 | Aprs Tg7 | n122 + 57, 3 bytes: number |  | sure | 707 |
| 40 | Call Type7 | n122 + 71: number |  | sure | 3 |
| 41 | channel8 | n122 + 21, 2 bytes: number |  | sure | 433 |
| 42 | slot8 | n122 + 31: number |  | sure | 3 |
| 43 | Aprs Tg8 | n122 + 61, 3 bytes: number |  | sure | 707 |
| 44 | Call Type8 | n122 + 72: number |  | sure | 3 |
| 45 | APRS TG | n122 + 4, 3 bytes: number |  | sure | 4 |
| 46 | Call Type | n122 + 3: number |  | sure | 3 |
| 47 | Repeater Activation Delay[ms] | n122 + 32: number |  | sure | 11 |
| 48 | APRS TX Tone | n106 + 12: number |  | sure | 2 |
| 49 | TOCALL | the text n107 |  | sure | 85 |
| 50 | TOCALL SSID   (default is 0) | n108 + 0: number |  | sure | 16 |
| 51 | Your Call Sign | the text n109 |  | sure | 87 |
| 52 | Your SSID | n110 + 0: number |  | sure | 16 |
| 53 | APRS Symbol Table | n112 + 0: one letter |  | sure | 20 |
| 54 | APRS Map Icon | n112 + 1: one letter |  | sure | 14 |
| 55 | Digipeater Path | the text n111 |  | sure | 98 |
| 56 | Enter Your Sending Text | the text n113 |  | sure | 101 |
| 57 | Transmission Frequency [MHz] | n106 + 1, 4 bytes: number x 1/100000 |  | sure | 4 |
| 58 | Transmit Delay[ms] | n106 + 5: number x 20 |  | sure | 256 |
| 59 | Send Sub Tone | n106 + 6: number |  | sure | 3 |
| 60 | CTCSS | n106 + 7: number |  | sure | 51 |
| 61 | DCS | n106 + 8, 2 bytes: number |  | sure | 512 |
| 62 | Prewave Time[ms] | n114 + 1: number x 10 |  | sure | 256 |
| 63 | Transmit Power | n114 + 0: number |  | sure | 4 |
| 64 | (no name) | not found in the samples; in all samples it is `0`, but whether another value can stand there isn't known |  | unknown | 1 |
| 65 | Receive Filter1 | n122 + 74: number |  | sure | 2 |
| 66 | Call Sign1 | n122 + 75, 6 bytes: letters, filled up behind with byte 00 |  | sure | 146 |
| 67 | SSID1 | n122 + 298: number |  | sure | 17 |
| 68 | Receive Filter2 | n122 + 81: number |  | sure | 2 |
| 69 | Call Sign2 | n122 + 82, 6 bytes: letters, filled up behind with byte 00 |  | sure | 146 |
| 70 | SSID2 | n122 + 299: number |  | sure | 17 |
| 71 | Receive Filter3 | n122 + 88: number |  | sure | 2 |
| 72 | Call Sign3 | n122 + 89, 6 bytes: letters, filled up behind with byte 00 |  | sure | 146 |
| 73 | SSID3 | n122 + 300: number |  | sure | 17 |
| 74 | Receive Filter4 | n122 + 95: number |  | sure | 2 |
| 75 | Call Sign4 | n122 + 96, 6 bytes: letters, filled up behind with byte 00 |  | sure | 146 |
| 76 | SSID4 | n122 + 301: number |  | sure | 17 |
| 77 | Receive Filter5 | n122 + 102: number |  | sure | 2 |
| 78 | Call Sign5 | n122 + 103, 6 bytes: letters, filled up behind with byte 00 |  | sure | 146 |
| 79 | SSID5 | n122 + 302: number |  | sure | 17 |
| 80 | Receive Filter6 | n122 + 109: number |  | sure | 2 |
| 81 | Call Sign6 | n122 + 110, 6 bytes: letters, filled up behind with byte 00 |  | sure | 146 |
| 82 | SSID6 | n122 + 303: number |  | sure | 17 |
| 83 | Receive Filter7 | n122 + 116: number |  | sure | 2 |
| 84 | Call Sign7 | n122 + 117, 6 bytes: letters, filled up behind with byte 00 |  | sure | 146 |
| 85 | SSID7 | n122 + 304: number |  | sure | 17 |
| 86 | Receive Filter8 | n122 + 123: number |  | sure | 2 |
| 87 | Call Sign8 | n122 + 124, 6 bytes: letters, filled up behind with byte 00 |  | sure | 146 |
| 88 | SSID8 | n122 + 305: number |  | sure | 17 |
| 89 | Receive Filter9 | n122 + 130: number |  | sure | 2 |
| 90 | Call Sign9 | n122 + 131, 6 bytes: letters, filled up behind with byte 00 |  | sure | 146 |
| 91 | SSID9 | n122 + 306: number |  | sure | 17 |
| 92 | Receive Filter10 | n122 + 137: number |  | sure | 2 |
| 93 | Call Sign10 | n122 + 138, 6 bytes: letters, filled up behind with byte 00 |  | sure | 146 |
| 94 | SSID10 | n122 + 307: number |  | sure | 17 |
| 95 | Receive Filter11 | n122 + 144: number |  | sure | 2 |
| 96 | Call Sign11 | n122 + 145, 6 bytes: letters, filled up behind with byte 00 |  | sure | 146 |
| 97 | SSID11 | n122 + 308: number |  | sure | 17 |
| 98 | Receive Filter12 | n122 + 151: number |  | sure | 2 |
| 99 | Call Sign12 | n122 + 152, 6 bytes: letters, filled up behind with byte 00 |  | sure | 146 |
| 100 | SSID12 | n122 + 309: number |  | sure | 17 |
| 101 | Receive Filter13 | n122 + 158: number |  | sure | 2 |
| 102 | Call Sign13 | n122 + 159, 6 bytes: letters, filled up behind with byte 00 |  | sure | 146 |
| 103 | SSID13 | n122 + 310: number |  | sure | 17 |
| 104 | Receive Filter14 | n122 + 165: number |  | sure | 2 |
| 105 | Call Sign14 | n122 + 166, 6 bytes: letters, filled up behind with byte 00 |  | sure | 146 |
| 106 | SSID14 | n122 + 311: number |  | sure | 17 |
| 107 | Receive Filter15 | n122 + 172: number |  | sure | 2 |
| 108 | Call Sign15 | n122 + 173, 6 bytes: letters, filled up behind with byte 00 |  | sure | 146 |
| 109 | SSID15 | n122 + 312: number |  | sure | 17 |
| 110 | Receive Filter16 | n122 + 179: number |  | sure | 2 |
| 111 | Call Sign16 | n122 + 180, 6 bytes: letters, filled up behind with byte 00 |  | sure | 146 |
| 112 | SSID16 | n122 + 313: number |  | sure | 17 |
| 113 | Receive Filter17 | n122 + 186: number |  | sure | 2 |
| 114 | Call Sign17 | n122 + 187, 6 bytes: letters, filled up behind with byte 00 |  | sure | 146 |
| 115 | SSID17 | n122 + 314: number |  | sure | 17 |
| 116 | Receive Filter18 | n122 + 193: number |  | sure | 2 |
| 117 | Call Sign18 | n122 + 194, 6 bytes: letters, filled up behind with byte 00 |  | sure | 146 |
| 118 | SSID18 | n122 + 315: number |  | sure | 17 |
| 119 | Receive Filter19 | n122 + 200: number |  | sure | 2 |
| 120 | Call Sign19 | n122 + 201, 6 bytes: letters, filled up behind with byte 00 |  | sure | 146 |
| 121 | SSID19 | n122 + 316: number |  | sure | 17 |
| 122 | Receive Filter20 | n122 + 207: number |  | sure | 2 |
| 123 | Call Sign20 | n122 + 208, 6 bytes: letters, filled up behind with byte 00 |  | sure | 146 |
| 124 | SSID20 | n122 + 317: number |  | sure | 17 |
| 125 | Receive Filter21 | n122 + 214: number |  | sure | 2 |
| 126 | Call Sign21 | n122 + 215, 6 bytes: letters, filled up behind with byte 00 |  | sure | 146 |
| 127 | SSID21 | n122 + 318: number |  | sure | 17 |
| 128 | Receive Filter22 | n122 + 221: number |  | sure | 2 |
| 129 | Call Sign22 | n122 + 222, 6 bytes: letters, filled up behind with byte 00 |  | sure | 146 |
| 130 | SSID22 | n122 + 319: number |  | sure | 17 |
| 131 | Receive Filter23 | n122 + 228: number |  | sure | 2 |
| 132 | Call Sign23 | n122 + 229, 6 bytes: letters, filled up behind with byte 00 |  | sure | 146 |
| 133 | SSID23 | n122 + 320: number |  | sure | 17 |
| 134 | Receive Filter24 | n122 + 235: number |  | sure | 2 |
| 135 | Call Sign24 | n122 + 236, 6 bytes: letters, filled up behind with byte 00 |  | sure | 146 |
| 136 | SSID24 | n122 + 321: number |  | sure | 17 |
| 137 | Receive Filter25 | n122 + 242: number |  | sure | 2 |
| 138 | Call Sign25 | n122 + 243, 6 bytes: letters, filled up behind with byte 00 |  | sure | 146 |
| 139 | SSID25 | n122 + 322: number |  | sure | 17 |
| 140 | Receive Filter26 | n122 + 249: number |  | sure | 2 |
| 141 | Call Sign26 | n122 + 250, 6 bytes: letters, filled up behind with byte 00 |  | sure | 146 |
| 142 | SSID26 | n122 + 323: number |  | sure | 17 |
| 143 | Receive Filter27 | n122 + 256: number |  | sure | 2 |
| 144 | Call Sign27 | n122 + 257, 6 bytes: letters, filled up behind with byte 00 |  | sure | 146 |
| 145 | SSID27 | n122 + 324: number |  | sure | 17 |
| 146 | Receive Filter28 | n122 + 263: number |  | sure | 2 |
| 147 | Call Sign28 | n122 + 264, 6 bytes: letters, filled up behind with byte 00 |  | sure | 146 |
| 148 | SSID28 | n122 + 325: number |  | sure | 17 |
| 149 | Receive Filter29 | n122 + 270: number |  | sure | 2 |
| 150 | Call Sign29 | n122 + 271, 6 bytes: letters, filled up behind with byte 00 |  | sure | 146 |
| 151 | SSID29 | n122 + 326: number |  | sure | 17 |
| 152 | Receive Filter30 | n122 + 277: number |  | sure | 2 |
| 153 | Call Sign30 | n122 + 278, 6 bytes: letters, filled up behind with byte 00 |  | sure | 146 |
| 154 | SSID30 | n122 + 327: number |  | sure | 17 |
| 155 | Receive Filter31 | n122 + 284: number |  | sure | 2 |
| 156 | Call Sign31 | n122 + 285, 6 bytes: letters, filled up behind with byte 00 |  | sure | 146 |
| 157 | SSID31 | n122 + 328: number |  | sure | 17 |
| 158 | Receive Filter32 | n122 + 291: number |  | sure | 2 |
| 159 | Call Sign32 | n122 + 292, 6 bytes: letters, filled up behind with byte 00 |  | sure | 146 |
| 160 | SSID32 | n122 + 329: number |  | sure | 17 |
| 161 | POSITION | n122 + 371: number |  | sure | 2 |
| 162 | MIC-E | n122 + 372: number |  | sure | 2 |
| 163 | OBJECT | n122 + 373: number |  | sure | 2 |
| 164 | ITEM | n122 + 374: number |  | sure | 2 |
| 165 | MESSAGE | n122 + 375: number |  | sure | 2 |
| 166 | WX REPORT | n122 + 376: number |  | sure | 2 |
| 167 | NMEA REPORT | n122 + 377: number |  | sure | 2 |
| 168 | STATUS REPORT | n122 + 378: number |  | sure | 2 |
| 169 | OTHER | n122 + 379: number |  | sure | 2 |
| 170 | Transmission Frequency0 | n122 + 382, 4 bytes: number x 1/100000 |  | sure | 688 |
| 171 | Transmission Frequency1 | n122 + 386, 4 bytes: number x 1/100000 |  | sure | 688 |
| 172 | Transmission Frequency2 | n122 + 390, 4 bytes: number x 1/100000 |  | sure | 688 |
| 173 | Transmission Frequency3 | n122 + 394, 4 bytes: number x 1/100000 |  | sure | 688 |
| 174 | Transmission Frequency4 | n122 + 398, 4 bytes: number x 1/100000 |  | sure | 688 |
| 175 | Transmission Frequency5 | n122 + 402, 4 bytes: number x 1/100000 |  | sure | 688 |
| 176 | Transmission Frequency6 | n122 + 406, 4 bytes: number x 1/100000 |  | sure | 688 |
| 177 | Transmission Frequency7 | n122 + 410, 4 bytes: number x 1/100000 |  | sure | 688 |

### GPSRoaming

32 lines, all always in the file. The place given is that of line 1; line n is (n - 1) x step further.

| column | name | line 1 | step | how sure | values seen |
|---|---|---|---|---|---|
| 1 | OnOff | n127 + 0: number | 12 | sure | 2 |
| 2 | Zone | n127 + 1: number | 12 | sure | 32 |
| 3 | Latitude Degree | n127 + 2: number | 12 | sure | 91 |
| 4 | North or South | n127 + 5: number | 12 | sure | 2 |
| 5 | Longtitude Degree | n127 + 6: number | 12 | sure | 181 |
| 6 | East or West | n127 + 9: number | 12 | sure | 2 |
| 7 | Latitude Minute | n127 + 3: number, written with 2 decimals, written `NN` | 12 | sure | 61 |
| 8 | Latitude Minute1 | n127 + 4: number, written with 2 decimals, written `NN` | 12 | sure | 100 |
| 9 | Longtitude Minute | n127 + 7: number, written with 2 decimals, written `NN` | 12 | sure | 61 |
| 10 | Longtitude Minute1 | n127 + 8: number, written with 2 decimals, written `NN` | 12 | sure | 100 |
| 11 | Radius(Meter) | n127 + 10, 2 bytes: number | 12 | sure | 2456 |

| field | where and how | step | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|---|
| East or West | n127 + 9: 0 = `E`, 1 = `W` | 12 | sure | export, column "East or West" (other words than the window) | 2 | `single-gpsroam-East_or_West-a`, `single-gpsroam-East_or_West-b`, `edited-01`, ... 143 different files in all |
| Latitude Degree | n127 + 2: 0 ... 90 = `0`, `1` ... `90` | 12 | sure | export, column "Latitude Degree" | 91 | `single-gpsroam-Latitude_Degree-a`, `single-gpsroam-Latitude_Degree-b`, `edited-01`, ... 348 different files in all |
| Latitude Minute | n127 + 3, 2 bytes: each a number of 2 figures, with `.` between | 12 | sure | export, column "Latitude Minute" and "Latitude Minute1" (other words than the window) | 220 | `single-gpsroam-Latitude_Minute-a`, `single-gpsroam-Latitude_Minute-b`, `edited-01`, ... 94 different files in all |
| Longtitude Degree | n127 + 6: 0 ... 180 = `0`, `1` ... `180` | 12 | sure | export, column "Longtitude Degree" | 181 | `single-gpsroam-Longtitude_Degree-a`, `single-gpsroam-Longtitude_Degree-b`, `edited-01`, ... 348 different files in all |
| Longtitude Minute | n127 + 7, 2 bytes: each a number of 2 figures, with `.` between | 12 | sure | export, column "Longtitude Minute" and "Longtitude Minute1" (other words than the window) | 223 | `single-gpsroam-Longtitude_Minute-a`, `single-gpsroam-Longtitude_Minute-b`, `edited-01`, ... 94 different files in all |
| North or South | n127 + 5: 0 = `N`, 1 = `S` | 12 | sure | export, column "North or South" (other words than the window) | 2 | `single-gpsroam-North_or_South-a`, `edited-01`, `single-gpsroam-North_or_South-b`, ... 143 different files in all |
| OnOff | n127 + 0: 0 = `Off`, 1 = `On` | 12 | sure | export, column "OnOff" (other words than the window) | 2 | `single-gpsroam-OnOff-a`, `asked5-1-b1`, `single-gpsroam-OnOff-b`, ... 157 different files in all |
| Radius | n127 + 10, 2 bytes: number; if n122 + 457 is 1 (GPS/Ranging: Distance Unit: `Inch System`) the window shows it times 10000/3048, rounded to a whole number, but only after the window Optional Setting has been opened since the CPS was started; until then it shows the number as it is (pictures: `asked5-10-4a-first-001`, `asked5-10-4b-first-001`, `asked5-unit-a-first-001`, `asked5-unit-b-first-001` and others, 76 pictures of 4 samples). The file doesn't say which, so the value of the box is unknown then, unless it is 0. The export always shows it as it is; a factor with fewer decimals (3.28083989 to 3.2808399; the pictures allow 3.2808399 to 3.2808399) gives the same for every number up to 30000. Pictures in this unit: `asked4-a14-a-first-003`, `random-06-54`, `random-16-54`, `wanted-08-a-59` and others, 99 pictures of 26 samples; in the other one: `asked5-1-b1-first-014`, `edited-03-7`, `random-03-54`, `third-random-01-58` and others, 174 pictures of 63 samples | 12 | sure | export, column "Radius(Meter)" (in metres; the window can show feet) | 193 | `single-gpsroam-Radius-a`, `single-gpsroam-Radius-b`, `asked4-a14-a`, ... 97 different files in all |
| Zone | n127 + 1: the number of a line of list Zone, less 1: 0 in the file is line 1, 1 is line 2; shown is column "Zone Name" of that line; a line that doesn't exist: an empty box, **but only for** a line that is missing in front of the first one and a line that is missing behind the last one and a line that is missing between two others (pictures: a line that is missing in front of the first one: `asked5-1-a1-first-013`, `asked5-1-a2-first-013`, `asked5-1-a3-first-013` and others, 21 pictures of 5 samples; a line that is missing behind the last one: `asked5-1-c1-first-013`, `asked5-1-c2-2-first-013`, `single-gpsroam-Zone-b-0` and others, 9 pictures of 3 samples; a line that is missing between two others: `asked5-1-b1-first-013`, `asked5-1-e1-1-first-014`, `asked5-11-4b-first-009` and others, 48 pictures of 17 samples); if there is no line to choose at all: an empty box | 12 | sure | window, column "Zone" (other words than the window) | 18 | `single-gpsroam-Zone-a`, `edited-08`, `fresh-random-01`, ... 49 different files in all |
| East or West | n127 + 9: 0 = `E`, 1 = `W` | 12 | sure | export, column "East or West" (other words than the window) | 2 | `single-gpsdeg-East_or_West-a`, `single-gpsdeg-East_or_West-b`, `edited-01`, ... 149 different files in all |
| Latitude Degree | n127 + 2: whole degrees d, n127 + 3: whole minutes m, n127 + 4: hundredths of a minute h; shown is d + (m + h/100)/60 with 5 decimals | 12 | sure | export, column "Latitude Degree" and "Latitude Minute" and "Latitude Minute1" (other words than the window) | 232 | `single-gpsdeg-Latitude_Degree-a`, `single-gpsdeg-Latitude_Degree-b`, `edited-01`, ... 100 different files in all |
| Longtitude Degree | n127 + 6: whole degrees d, n127 + 7: whole minutes m, n127 + 8: hundredths of a minute h; shown is d + (m + h/100)/60 with 5 decimals | 12 | sure | export, column "Longtitude Degree" and "Longtitude Minute" and "Longtitude Minute1" (other words than the window) | 232 | `single-gpsdeg-Longtitude_Degree-a`, `single-gpsdeg-Longtitude_Degree-b`, `edited-01`, ... 100 different files in all |
| North or South | n127 + 5: 0 = `N`, 1 = `S` | 12 | sure | export, column "North or South" (other words than the window) | 2 | `single-gpsdeg-North_or_South-a`, `edited-02`, `single-gpsdeg-North_or_South-b`, ... 149 different files in all |

### HotKey_QuickCall

4 lines, all always in the file. The place given is that of line 1; line n is (n - 1) x step further.

| column | name | line | where and how | how sure | values seen |
|---|---|---|---|---|---|
| 1 | No. | all | the line number of the record | sure | 4 |
| 2 | Operation Type | 1 | n44 + 0: 0 = `Off`, 1 = `DTMF`, 2 = `2Tone`, 3 = `5Tone` | sure | 4 |
| 2 | Operation Type | 2 | n46 + 0: 0 = `Off`, 1 = `DTMF`, 2 = `2Tone`, 3 = `5Tone` | sure | 4 |
| 2 | Operation Type | 3 | n48 + 0: 0 = `Off`, 1 = `DTMF`, 2 = `2Tone`, 3 = `5Tone` | sure | 4 |
| 2 | Operation Type | 4 | n50 + 0: 0 = `Off`, 1 = `DTMF`, 2 = `2Tone`, 3 = `5Tone` | sure | 4 |
| 3 | Call ID | 1 | n45 + 0: number; 0 = `Off` | sure | 19 |
| 3 | Call ID | 2 | n47 + 0: number; 0 = `Off` | sure | 19 |
| 3 | Call ID | 3 | n49 + 0: number; 0 = `Off` | sure | 19 |
| 3 | Call ID | 4 | n51 + 0: number; 0 = `Off` | sure | 19 |

### AES Encryption Code

255 lines, all always in the file. Each has 66 bytes; the place given is that of line 1, line n is (n - 1) x 66 further. A line that isn't used holds the bytes `300000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000`.

| field | where and how | step | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|---|
| Encryption Id | n122 + 588: number; 0 = `Off` | 66 | sure | window | 102 | `single-aes-Encryption_Id-a`, `single-aes-Encryption_Id-b`, `asked4-a5-g`, ... 124 different files in all |
| Encryption Key | n122 + 524, 64 bytes: the text stands at the end, filled up in front with byte 30; n122 + 589 is the number of its letters | 66 | sure | as typed | 359 | `single-aes-Encryption_Key-a`, `single-aes-Encryption_Key-b`, `asked4-a5-g`, ... 123 different files in all |

### ARC4 Encryption Code

255 lines, all always in the file. Each has 11 bytes; the place given is that of line 1, line n is (n - 1) x 11 further. A line that isn't used holds the bytes `0030000000000000000000`.

| field | where and how | step | how sure | judged by | values seen | samples that show it |
|---|---|---|---|---|---|---|
| Encryption ID | n127 + 385, 10 bytes: letters; a shorter text was filled up in front with byte 30 and is shown with them | 11 | sure | as typed | 357 | `single-arc4-Encryption_ID-a`, `single-arc4-Encryption_ID-b`, `asked4-a5-g`, ... 123 different files in all |
| No. | n127 + 384: number; 0 = `Off` | 11 | sure | window | 200 | `single-arc4-No-a`, `single-arc4-No-b`, `asked4-a5-g`, ... 125 different files in all |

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

**row of choices 12:** 0: always `Off`; 1: n58 + 19: 0 = `62.5`, 1 = `67.0`, 2 = `69.3`, 3 = `71.9`, 4 = `74.4`, 5 = `77.0`, 6 = `79.7`, 7 = `82.5`, 8 = `85.4`, 9 = `88.5`, 10 = `91.5`, 11 = `94.8`, 12 = `97.4`, 13 = `100.0`, 14 = `103.5`, 15 = `107.2`, 16 = `110.9`, 17 = `114.8`, 18 = `118.8`, 19 = `123.0`, 20 = `127.3`, 21 = `131.8`, 22 = `136.5`, 23 = `141.3`, 24 = `146.2`, 25 = `151.4`, 26 = `156.7`, 27 = `159.8`, 28 = `162.2`, 29 = `165.5`, 30 = `167.9`, 31 = `171.3`, 32 = `173.8`, 33 = `177.3`, 34 = `179.9`, 35 = `183.5`, 36 = `186.2`, 37 = `189.9`, 38 = `192.8`, 39 = `196.6`, 40 = `199.5`, 41 = `203.5`, 42 = `206.5`, 43 = `210.7`, 44 = `218.1`, 45 = `225.7`, 46 = `229.1`, 47 = `233.6`, 48 = `241.8`, 49 = `250.3`, 50 = `254.1`; 2: n58 + 20, 2 bytes: 3 octal figures, written `DnnnI` for the number less 512 or `DnnnN`

**row of choices 13:** 0: always `Off`; 1: n58 + 23: 0 = `62.5`, 1 = `67.0`, 2 = `69.3`, 3 = `71.9`, 4 = `74.4`, 5 = `77.0`, 6 = `79.7`, 7 = `82.5`, 8 = `85.4`, 9 = `88.5`, 10 = `91.5`, 11 = `94.8`, 12 = `97.4`, 13 = `100.0`, 14 = `103.5`, 15 = `107.2`, 16 = `110.9`, 17 = `114.8`, 18 = `118.8`, 19 = `123.0`, 20 = `127.3`, 21 = `131.8`, 22 = `136.5`, 23 = `141.3`, 24 = `146.2`, 25 = `151.4`, 26 = `156.7`, 27 = `159.8`, 28 = `162.2`, 29 = `165.5`, 30 = `167.9`, 31 = `171.3`, 32 = `173.8`, 33 = `177.3`, 34 = `179.9`, 35 = `183.5`, 36 = `186.2`, 37 = `189.9`, 38 = `192.8`, 39 = `196.6`, 40 = `199.5`, 41 = `203.5`, 42 = `206.5`, 43 = `210.7`, 44 = `218.1`, 45 = `225.7`, 46 = `229.1`, 47 = `233.6`, 48 = `241.8`, 49 = `250.3`, 50 = `254.1`; 2: n58 + 24, 2 bytes: 3 octal figures, written `DnnnI` for the number less 512 or `DnnnN`

**row of choices 14:** 0 = `Off`; `Off` too if the line that it names has no number, and it is in front of all lines that have one, and `Encryption Key` of that line isn't empty; or it is behind all lines that have one, and `Encryption Key` of that line isn't empty; or it is between two lines that have one, and `Encryption Key` of that line isn't empty; or no line has one, and `Encryption Key` of that line isn't empty (pictures: `asked5-1-a3-first-016`; `asked5-1-c1-first-016`, `asked5-1-c2-2-first-016`; `asked4-a5-g-first-002`, `asked5-1-b1-first-016`, `asked5-1-e1-2-first-016` and others, 6 pictures of 6 samples; `asked5-1-d2-2-first-016`); unknown for other lines without a number; else the line of table AES Encryption Code; shown is its "Encryption Id"; lines with number 0 aren't offered

**row of choices 15:** 0 = `Off`; `Off` too if the line that it names has no number, and it is in front of all lines that have one, and `Encryption ID` of that line is empty; or it is behind all lines that have one, and `Encryption ID` of that line is empty; or it is between two lines that have one, and `Encryption ID` of that line is empty; or no line has one, and `Encryption ID` of that line is empty (pictures: `asked5-1-a3-first-017`; `asked5-1-c1-first-017`, `asked5-1-c2-2-first-017`; `asked4-a5-g-first-005`, `asked4-a5-h-first-005`, `asked5-1-b2-first-017` and others, 5 pictures of 5 samples; `asked5-1-d2-2-first-017`); unknown for other lines without a number; else the line of table ARC4 Encryption Code; shown is its "No."; lines with number 0 aren't offered

## Bytes that carry no value, or none sometimes

| where | list | why |
|---|---|---|
| n43 + 50 |  | used only if n43 + 49 is 1 or n43 + 49 is 2 |
| n122 + 367, 2 bytes |  | used only if n122 + 381 is 0 or n122 + 381 is 1 |
| n56 + 4 | HotKey_HotKey | used only if n56 + 3 is 1 or n56 + 3 is 2 |
| n56 + 5 | HotKey_HotKey | used only if n56 + 3 is 2 |
| n58 + 7, 4 bytes | Channel | used only if n58 + 6 is 1 or 2 |
| n58 + 19 | Channel | used only if n58 + 18 is 1 |
| n58 + 20, 2 bytes | Channel | used only if n58 + 18 is 2 |
| n58 + 23 | Channel | used only if n58 + 22 is 1 |
| n58 + 24, 2 bytes | Channel | used only if n58 + 22 is 2 |
| n58 + 32 | Channel | used only if n58 + 11 is 0 or n58 + 11 is 1 or n58 + 11 is 2 or n58 + 11 is 3 |
| n43 + 10, 4 bytes |  | the window shows only 7 figures: the last digits aren't shown |
| n43 + 18, 4 bytes |  | the window shows only 7 figures: the last digits aren't shown |
| n43 + 6, 4 bytes |  | the window shows only 7 figures: the last digits aren't shown |
| n43 + 14, 4 bytes |  | the window shows only 7 figures: the last digits aren't shown |
| n126 + 0, 16 bytes | AMAir | the n-th entry belongs to line n; where the list has no line n, it holds what was left there and is shown nowhere (105 such entries in the samples) |
| the last byte of n80 | ContactTalkGroups | carries no value; with records always 00 |
| the last byte of n83 | DigitalContactList | carries no value; with records always 00 |
| text 2 of n82 | ContactTalkGroups | not shown anywhere; in the samples empty or `Unknown` |
| text 3 of n82 | ContactTalkGroups | not shown anywhere; in the samples empty |
| text 4 of n82 | ContactTalkGroups | not shown anywhere; in the samples empty |
| text 5 of n82 | ContactTalkGroups | not shown anywhere; in the samples empty |
| text 6 of n82 | ContactTalkGroups | not shown anywhere; in the samples empty |
| byte 0 of each 3 of a member in n75 | ScanList | always 0; meaning unknown |

## Bytes that differ between samples and belong to no field

| where | list | values (in how many samples) | samples |
|---|---|---|---|
| n122 + 2 |  | 1 (4452), 0 (150) | `asked4-a14-l`, `asked4-a14-m`, `asked4-a15-e-1`, `asked4-a15-e-2`, `column-aprs-filter-3`, `column-aprs-filters` |

All other bytes that differ between samples belong to a field, to a number of records or letters, or to the places in the table above.

## Bytes that are the same in all samples

What they are for, and whether another value is possible, is unknown.

| where | list | value |
|---|---|---|
| n20 + 0, bits 80 |  | 00 |
| n43 + 45, bits c6 |  | 00 |
| n122 + 484, bits f8 |  | 00 |
| n3 + 6, 2 bytes |  | 0000 |
| n3 + 9 |  | 00 |
| n3 + 14 |  | 01 |
| n5 + 6 |  | 0d |
| n38 + 5 |  | 00 |
| n38 + 39 |  | 00 |
| n38 + 47 |  | 00 |
| n38 + 49 |  | 00 |
| n38 + 52 |  | 00 |
| n43 + 24 |  | 00 |
| n43 + 33 |  | 00 |
| n43 + 74 |  | 00 |
| n45 + 1 |  | 00 |
| n47 + 1 |  | 00 |
| n49 + 1 |  | 00 |
| n51 + 1 |  | 00 |
| n104 + 3 |  | 00 |
| n104 + 7 |  | 00 |
| n104 + 11 |  | 00 |
| n104 + 15 |  | 00 |
| n104 + 19 |  | 00 |
| n104 + 23 |  | 00 |
| n104 + 27 |  | 00 |
| n104 + 31 |  | 00 |
| n104 + 35 |  | 00 |
| n104 + 39 |  | 00 |
| n104 + 43 |  | 00 |
| n104 + 47 |  | 00 |
| n104 + 51 |  | 00 |
| n104 + 55 |  | 00 |
| n104 + 59 |  | 00 |
| n104 + 63 |  | 00 |
| n104 + 67 |  | 00 |
| n104 + 71 |  | 00 |
| n104 + 75 |  | 00 |
| n104 + 79 |  | 00 |
| n104 + 83 |  | 00 |
| n104 + 87 |  | 00 |
| n104 + 91 |  | 00 |
| n104 + 95 |  | 00 |
| n104 + 99 |  | 00 |
| n106 + 0 |  | 00 |
| n122 + 0, 2 bytes |  | 0000 |
| n122 + 36 |  | 00 |
| n122 + 40 |  | 00 |
| n122 + 44 |  | 00 |
| n122 + 48 |  | 00 |
| n122 + 52 |  | 00 |
| n122 + 56 |  | 00 |
| n122 + 60 |  | 00 |
| n122 + 64 |  | 00 |
| n122 + 73 |  | 00 |
| n122 + 330, 36 bytes |  | 000000000000000000000000000000000000000000000000000000000000000000000000 |
| n122 + 369, 2 bytes |  | 0000 |
| n122 + 419 |  | 00 |
| n122 + 442 |  | 00 |
| n122 + 452, 2 bytes |  | 0000 |
| n122 + 495 |  | 00 |
| n122 + 500 |  | 00 |
| n122 + 514, 2 bytes |  | 0000 |
| n122 + 518 |  | 00 |
| n122 + 521 |  | 00 |
| n122 + 523 |  | 00 |
| n58 + 47 | Channel | 00 |
| n60 + 8, 2 bytes | Channel | 0000 |
| n60 + 27, 2 bytes | Channel | 0000 |
| n74 + 0 | ScanList | 00 |
| n74 + 13 | ScanList | 00 |
| n81 + 5, bits 0f | ContactTalkGroups | 00 |
| n84 + 5, bits 08 | DigitalContactList | 00 |
| n124 + 5 | AMAir | 00 |

## Where a value can be unknown

A reader has to give these as unknown, not guess them. This is the whole list: what isn't in it has a value in every file that isn't refused.

| field or column | unknown |
|---|---|
| 2Tone Setting: 1st Tone Duration[s] | if the code in n34 + 6 isn't one of those given |
| 2Tone Setting: 2nd Tone Duration[s] | if the code in n34 + 7 isn't one of those given |
| 2Tone Setting: Auto Reset Time[s] | if the code in n34 + 10 isn't one of those given |
| 2Tone Setting: Gap Time[ms] | if the code in n34 + 9 isn't one of those given |
| 2Tone Setting: Long Tone Duration[s] | if the code in n34 + 8 isn't one of those given |
| 2Tone Setting: Side Tone | if the code in n34 + 11 isn't one of those given |
| 5Tone Setting: Auto Reset Time[s] | if the code in n5 + 3 isn't one of those given |
| 5Tone Setting: BOT Standard | if the code in n12 + 0 isn't one of those given |
| 5Tone Setting: BOT Time Of Tone[ms] | if the code in n12 + 1 isn't one of those given |
| 5Tone Setting: Decode Standard | if the code in n3 + 16 isn't one of those given |
| 5Tone Setting: Decode Time[ms] | if the code in n5 + 9 isn't one of those given |
| 5Tone Setting: Decoding Response | if the code in n3 + 15 isn't one of those given |
| 5Tone Setting: Disp AnyId | if the code in n20 + 1 isn't one of those given |
| 5Tone Setting: EOT Standard | if the code in n15 + 0 isn't one of those given |
| 5Tone Setting: EOT Time Of Tone[ms] | if the code in n15 + 1 isn't one of those given |
| 5Tone Setting: First Tone Length After Stop[ms] | if the code in n5 + 10 isn't one of those given |
| 5Tone Setting: First Tone Length[ms] | if the code in n5 + 4 isn't one of those given |
| 5Tone Setting: PTT ID Pause Time[s] | if the code in n5 + 2 isn't one of those given |
| 5Tone Setting: Pretime[ms] | if the code in n5 + 0 isn't one of those given |
| 5Tone Setting: Side Tone | if the code in n5 + 5 isn't one of those given |
| 5Tone Setting: Stop Code | if the code in n5 + 7 isn't one of those given |
| 5Tone Setting: Time Of Decode Tone[ms] | if the code in n3 + 18 isn't one of those given |
| 5Tone Setting: Time-Lapse After Encode[ms] | if the code in n5 + 1 isn't one of those given |
| AM/FM: AM VFO/MEM | if the code in n122 + 480 isn't one of those given |
| AM/FM: AM Work Channel | if it names a line that is missing between two others, in list AMAir: no picture shows the box then |
| AM/FM: AM/FM Function | if the code in n38 + 45 isn't one of those given |
| AM/FM: Am SqLevel | if the code in n122 + 483 isn't one of those given |
| AM/FM: AmOffset | if the code in n122 + 482 isn't one of those given |
| AM/FM: FM Monitor | if the code in n38 + 53 isn't one of those given |
| AM/FM: FM VFO/MEM | if the code in n38 + 42 isn't one of those given |
| APRS: APRS Map Icon | if there is a control character other than a tab in n112 + 1 |
| APRS: APRS Symbol Table | if there is a control character in n112 + 0 |
| APRS: APRS TX Tone | if the code in n106 + 12 isn't one of those given |
| APRS: Ana AprsTx | if the code in n122 + 380 isn't one of those given |
| APRS: Aprs Alt Data | if n122 + 381 is 1 (APRS: Aprs Alt Data unit) and the number in n122 + 367, 2 bytes gives different whole numbers times 0.304799990 and times 0.304803706, both rounded, or exactly a half: 189 of the numbers up to 9999. With exactly a half: 625, 1875, 3125, 4375, 5625, 6875, 8125, 9375; the smallest of the others is 812. The samples leave open how a half is rounded and with how many decimals the CPS has the factor; if n122 + 381 (APRS: Aprs Alt Data unit) has none of the codes 0, 1 |
| APRS: Aprs Alt Data unit | if the code in n122 + 381 isn't one of those given |
| APRS: AprsDisTime | if the code in n122 + 366 isn't one of those given |
| APRS: CTCSS | if the code in n106 + 7 isn't one of those given |
| APRS: Call Type 1 | if the code in n122 + 65 isn't one of those given |
| APRS: Call Type 2 | if the code in n122 + 66 isn't one of those given |
| APRS: Call Type 3 | if the code in n122 + 67 isn't one of those given |
| APRS: Call Type 4 | if the code in n122 + 68 isn't one of those given |
| APRS: Call Type 5 | if the code in n122 + 69 isn't one of those given |
| APRS: Call Type 6 | if the code in n122 + 70 isn't one of those given |
| APRS: Call Type 7 | if the code in n122 + 71 isn't one of those given |
| APRS: Call Type 8 | if the code in n122 + 72 isn't one of those given |
| APRS: DCS | if the code in n106 + 8, 2 bytes isn't one of those given |
| APRS: East or West Hemisphere | if the code in n106 + 21 isn't one of those given |
| APRS: Fixed Location Beacon | if the code in n106 + 13 isn't one of those given |
| APRS: ITEM | if the code in n122 + 374 isn't one of those given |
| APRS: MESSAGE | if the code in n122 + 375 isn't one of those given |
| APRS: MIC-E | if the code in n122 + 372 isn't one of those given |
| APRS: NMEA REPORT | if the code in n122 + 377 isn't one of those given |
| APRS: North or South | if the code in n106 + 17 isn't one of those given |
| APRS: OBJECT | if the code in n122 + 373 isn't one of those given |
| APRS: OTHER | if the code in n122 + 379 isn't one of those given |
| APRS: PASS ALL | if the code in n122 + 414 isn't one of those given |
| APRS: POSITION | if the code in n122 + 371 isn't one of those given |
| APRS: Repeater Activation Delay[ms] | if the code in n122 + 32 isn't one of those given |
| APRS: Report Channel 1 | if it names a line that doesn't exist behind the last one or a line that exists but isn't offered behind the last one, in list Channel: no picture shows the box then; if it names a line of list Channel and none is offered: no picture shows the box then |
| APRS: Report Channel 2 | if it names a line that doesn't exist behind the last one, in list Channel: no picture shows the box then; if it names a line of list Channel and none is offered: no picture shows the box then |
| APRS: Report Channel 3 | if it names a line that doesn't exist behind the last one or a line that exists but isn't offered behind the last one, in list Channel: no picture shows the box then; if it names a line of list Channel and none is offered: no picture shows the box then |
| APRS: Report Channel 4 | if it names a line that doesn't exist behind the last one or a line that exists but isn't offered behind the last one, in list Channel: no picture shows the box then; if it names a line of list Channel and none is offered: no picture shows the box then |
| APRS: Report Channel 5 | if it names a line that doesn't exist behind the last one or a line that exists but isn't offered behind the last one, in list Channel: no picture shows the box then; if it names a line of list Channel and none is offered: no picture shows the box then |
| APRS: Report Channel 6 | if it names a line that doesn't exist behind the last one or a line that exists but isn't offered behind the last one, in list Channel: no picture shows the box then; if it names a line of list Channel and none is offered: no picture shows the box then |
| APRS: Report Channel 7 | if it names a line that doesn't exist behind the last one or a line that exists but isn't offered behind the last one, in list Channel: no picture shows the box then; if it names a line of list Channel and none is offered: no picture shows the box then |
| APRS: Report Channel 8 | if it names a line that doesn't exist behind the last one or a line that exists but isn't offered behind the last one, in list Channel: no picture shows the box then; if it names a line of list Channel and none is offered: no picture shows the box then |
| APRS: Report Slot 1 | if the code in n122 + 24 isn't one of those given |
| APRS: Report Slot 2 | if the code in n122 + 25 isn't one of those given |
| APRS: Report Slot 3 | if the code in n122 + 26 isn't one of those given |
| APRS: Report Slot 4 | if the code in n122 + 27 isn't one of those given |
| APRS: Report Slot 5 | if the code in n122 + 28 isn't one of those given |
| APRS: Report Slot 6 | if the code in n122 + 29 isn't one of those given |
| APRS: Report Slot 7 | if the code in n122 + 30 isn't one of those given |
| APRS: Report Slot 8 | if the code in n122 + 31 isn't one of those given |
| APRS: STATUS REPORT | if the code in n122 + 378 isn't one of those given |
| APRS: Send Sub Tone | if the code in n106 + 6 isn't one of those given |
| APRS: Support For Roaming | if the code in n122 + 23 isn't one of those given |
| APRS: TOCALL SSID | if the code in n108 + 0 isn't one of those given |
| APRS: Transmit Power | if the code in n114 + 0 isn't one of those given |
| APRS: WX REPORT | if the code in n122 + 376 isn't one of those given |
| APRS: Your SSID | if the code in n110 + 0 isn't one of those given |
| Alarm Setting: Analog Alarm Time[s] | if the code in n43 + 51 isn't one of those given |
| Alarm Setting: Analog Duration of RX[s] | if the code in n43 + 53 isn't one of those given |
| Alarm Setting: Analog Duration of TX[s] | if the code in n43 + 52 isn't one of those given |
| Alarm Setting: Analog ENI Type Select | if the code in n43 + 49 isn't one of those given |
| Alarm Setting: Analog Emergency Alarm | if the code in n43 + 48 isn't one of those given |
| Alarm Setting: Analog Emergency Channel | if it names a line that exists but isn't offered behind the last one or a line that exists but isn't offered between two others, in list Channel: no picture shows the box then |
| Alarm Setting: Analog Emergency ENI Send Select | if the code in n43 + 56 isn't one of those given |
| Alarm Setting: Analog Emergency ID | if n43 + 49 (Alarm Setting: Analog ENI Type Select) has none of the codes 0, 1, 2; if it names a line that is missing in front of the first one or a line that is missing behind the last one, in list DTMFEncode: no picture shows the box then; if it names a line of list 5ToneEncode that doesn't exist (and the list has others) |
| Alarm Setting: Digital Alarm Time[s] | if the code in n43 + 61 isn't one of those given |
| Alarm Setting: Digital Call Type | if the code in n43 + 70 isn't one of those given |
| Alarm Setting: Digital Duration of RX[s] | if the code in n43 + 63 isn't one of those given |
| Alarm Setting: Digital Duration of TX[s] | if the code in n43 + 62 isn't one of those given |
| Alarm Setting: Digital Emergency Alarm | if the code in n43 + 58 isn't one of those given |
| Alarm Setting: Digital Emergency Channel | if it names a line that exists but isn't offered in front of the first one or a line that exists but isn't offered behind the last one, in list Channel: no picture shows the box then |
| Alarm Setting: Digital Emergency ENI Send Select | if the code in n43 + 64 isn't one of those given |
| Alarm Setting: Receive Alarm | if the code in n43 + 69 isn't one of those given |
| Alarm Setting: Work Alone Response | if the code in n43 + 68 isn't one of those given |
| Alert Tone: Ana Idle Channel Tone | if the code in n122 + 485 isn't one of those given |
| Alert Tone: Call Alert | if the code in n38 + 57 isn't one of those given |
| Alert Tone: Digi Call ResetTone | if the code in n38 + 60 isn't one of those given |
| Alert Tone: Digi Idle Channel Tone | if the code in n41 + 0 isn't one of those given |
| Alert Tone: Key Tone | if the code in n38 + 0 isn't one of those given |
| Alert Tone: SMS Alert | if the code in n38 + 51 isn't one of those given |
| Alert Tone: Startup Sound | if the code in n41 + 3 isn't one of those given |
| Alert Tone: Talk Permit | if the code in n38 + 59 isn't one of those given |
| Alert Tone: plug-in recording tone | if the code in n43 + 38 isn't one of those given |
| Auto repeater: Auto Repeater A | if the code in n43 + 2 isn't one of those given |
| Auto repeater: Auto Repeater B | if the code in n122 + 415 isn't one of those given |
| Auto repeater: Auto Repeater(UHF) | if it names a line of list AutoRepeaterOffsetFrequencys that doesn't exist (and the list has others); if it names a line of list AutoRepeaterOffsetFrequencys and the list is empty: no picture shows the box then |
| Auto repeater: Auto Repeater(VHF) | if it names a line of list AutoRepeaterOffsetFrequencys that doesn't exist (and the list has others); if it names a line of list AutoRepeaterOffsetFrequencys and the list is empty: no picture shows the box then |
| Auto repeater: Auto Roaming | if the code in n122 + 448 isn't one of those given |
| Auto repeater: Auto Roaming Start Condition | if the code in n122 + 441 isn't one of those given |
| Auto repeater: Out of Range Notify(Times) | if the code in n122 + 450 isn't one of those given |
| Auto repeater: Rep Cc Limit | if the code in n122 + 499 isn't one of those given |
| Auto repeater: Rep Slot PathA | if the code in n122 + 501 isn't one of those given |
| Auto repeater: Rep Slot PathB | if the code in n122 + 502 isn't one of those given |
| Auto repeater: Repeater Check | if the code in n122 + 438 isn't one of those given |
| Auto repeater: Repeater Check Reconnections | if the code in n122 + 440 isn't one of those given |
| Auto repeater: Repeater Out of Range Notify | if the code in n122 + 446 isn't one of those given |
| Auto repeater: Repeater check Interval Set | if the code in n122 + 439 isn't one of those given |
| Auto repeater: Repeater mode | if the code in n122 + 520 isn't one of those given |
| Auto repeater: Roaming Effect Wait[s] | if the code in n43 + 46 isn't one of those given |
| BT: BT + int mic | if the code in n43 + 36 isn't one of those given |
| BT: BT + int spk | if the code in n43 + 37 isn't one of those given |
| BT: BT Hold Time | if the code in n122 + 454 isn't one of those given |
| BT: BT MIC Gain | if the code in n43 + 40 isn't one of those given |
| BT: BT On/Off | if the code in n43 + 35 isn't one of those given |
| BT: BT Ptt Hold | if the code in n122 + 458 isn't one of those given |
| BT: BT RX Delay | if the code in n122 + 473 isn't one of those given |
| BT: BT Spk Gain | if the code in n43 + 41 isn't one of those given |
| BT: Backlight Duration | if the code in n122 + 496 isn't one of those given |
| BT: Bt Synchronization ShutDown Host | if the code in n122 + 504 isn't one of those given |
| BT: Bt Vol A | if the code in n122 + 511 isn't one of those given |
| BT: Bt Vol B | if the code in n122 + 512 isn't one of those given |
| BT: Handset Long Key1 P1 | if the code in n122 + 491 isn't one of those given |
| BT: Handset Long Key1 P2 | if the code in n122 + 492 isn't one of those given |
| BT: Handset Long Key1 P3 | if the code in n122 + 493 isn't one of those given |
| BT: Handset Long Key2 P1 | if the code in n122 + 505 isn't one of those given |
| BT: Handset Long Key2 P2 | if the code in n122 + 506 isn't one of those given |
| BT: Handset Long Key2 P3 | if the code in n122 + 507 isn't one of those given |
| BT: Handset Mic Gain | if the code in n122 + 494 isn't one of those given |
| BT: Handset Short Key P1 | if the code in n122 + 488 isn't one of those given |
| BT: Handset Short Key P2 | if the code in n122 + 489 isn't one of those given |
| BT: Handset Short Key P3 | if the code in n122 + 490 isn't one of those given |
| BT: Ptt Sleep Time | if the code in n122 + 459 isn't one of those given |
| BT: Rx Noise Reduction Level | if the code in n122 + 503 isn't one of those given |
| BT: Tx Noise Reduction Level | if the code in n122 + 508 isn't one of those given |
| BT: UpDn Kind | if the code in n122 + 497 isn't one of those given |
| BT: VoxDelay | if the code in n122 + 509 isn't one of those given |
| BT: VoxLevel | if the code in n122 + 510 isn't one of those given |
| DTMF Setting: Auto Reset Time[s] | if the code in n32 + 5 isn't one of those given |
| DTMF Setting: D Code Pause | if the code in n34 + 5 isn't one of those given |
| DTMF Setting: DTMF Interval Character | if the code in n32 + 0 isn't one of those given |
| DTMF Setting: DTMF Transmitting Time | if the code in n34 + 3 isn't one of those given |
| DTMF Setting: Decoding Response | if the code in n32 + 2 isn't one of those given |
| DTMF Setting: First Digit Time[ms] | if the code in n32 + 4 isn't one of those given |
| DTMF Setting: Group Code | if the code in n32 + 1 isn't one of those given |
| DTMF Setting: PTT ID | if the code in n34 + 4 isn't one of those given |
| DTMF Setting: PTT ID Pause Time[s] | if the code in n34 + 2 isn't one of those given |
| DTMF Setting: Pretime[ms] | if the code in n32 + 3 isn't one of those given |
| DTMF Setting: Side Tone | if the code in n34 + 0 isn't one of those given |
| DTMF Setting: Time-Lapse After Encode[ms] | if the code in n34 + 1 isn't one of those given |
| Digital Func: Digital Monitor | if the code in n43 + 3 isn't one of those given |
| Digital Func: Digital Monitor CC | if the code in n43 + 28 isn't one of those given |
| Digital Func: Digital Monitor ID | if the code in n43 + 29 isn't one of those given |
| Digital Func: Digital Remote Stun&Kill | if the code in n41 + 6 isn't one of those given |
| Digital Func: Filter Own ID In MissCall | if the code in n41 + 2 isn't one of those given |
| Digital Func: Group Call Hold Time | if the code in n38 + 37 isn't one of those given |
| Digital Func: Manual Dial -Group TG Hold Time | if the code in n122 + 463 isn't one of those given |
| Digital Func: Manual Dial -Private TG Hold Time | if the code in n122 + 464 isn't one of those given |
| Digital Func: Monitor Slot Hold | if the code in n43 + 30 isn't one of those given |
| Digital Func: Private Call Hold Time | if the code in n38 + 38 isn't one of those given |
| Digital Func: Remote Monitor | if the code in n41 + 7 isn't one of those given |
| Digital Func: SMS Format | if the code in n122 + 479 isn't one of those given |
| Digital Func: TX preamble duration | if the code in n38 + 40 isn't one of those given |
| Digital Func: Voice header repetitions | if the code in n122 + 513 isn't one of those given |
| Display: A Channel Name Color | if the code in n122 + 445 isn't one of those given |
| Display: A Zone Name Colour | if the code in n122 + 476 isn't one of those given |
| Display: B Channel Name Color | if the code in n122 + 467 isn't one of those given |
| Display: B Zone Name Colour | if the code in n122 + 477 isn't one of those given |
| Display: Backlight Delay of TX[s] | if the code in n122 + 447 isn't one of those given |
| Display: Brightness | if the code in n38 + 48 isn't one of those given |
| Display: CH Switching Keeps Last Caller | if the code in n122 + 444 isn't one of those given |
| Display: Call Display Mode | if the code in n43 + 34 isn't one of those given |
| Display: Call End Prompt Box | if the code in n41 + 4 isn't one of those given |
| Display: Call Sign Display Color | if the code in n122 + 456 isn't one of those given |
| Display: Date Display Format | if the code in n122 + 486 isn't one of those given |
| Display: Display Channel Number | if the code in n43 + 42 isn't one of those given |
| Display: Display Current Contact | if the code in n43 + 43 isn't one of those given |
| Display: Last Caller | if the code in n43 + 31 isn't one of those given |
| Display: Menu Exit Time[s] | if the code in n41 + 1 isn't one of those given |
| Display: Separate display | if the code in n122 + 443 isn't one of those given |
| Display: Show Last Call On Launch | if the code in n43 + 47 isn't one of those given |
| Display: Standby BK Picture | if the code in n122 + 471 isn't one of those given |
| Display: Standby Char Color | if the code in n122 + 468 isn't one of those given |
| Display: Time Display | if the code in n43 + 5 isn't one of those given |
| Display: Volume Bar | if the code in n43 + 1 isn't one of those given |
| GPS/Ranging: Distance Unit | if the code in n122 + 457 isn't one of those given |
| GPS/Ranging: GPS | if the code in n38 + 50 isn't one of those given |
| GPS/Ranging: GPS Mode | if the code in n122 + 462 isn't one of those given |
| GPS/Ranging: GPS Roaming | if the code in n122 + 498 isn't one of those given |
| GPS/Ranging: GPS Template Information | if the code in n43 + 32 isn't one of those given |
| GPS/Ranging: Get GPS Positioning | if the code in n41 + 8 isn't one of those given |
| GPS/Ranging: Ranging Interval[s] | if the code in n43 + 39 isn't one of those given |
| GPS/Ranging: Time Zone | if the code in n38 + 58 isn't one of those given |
| Key Function: Key Lock | if the code in n38 + 2 isn't one of those given |
| Key Function: Long Key P1 | if the code in n38 + 23 isn't one of those given |
| Key Function: Long Key P2 | if the code in n38 + 24 isn't one of those given |
| Key Function: Long Key P3 | if the code in n38 + 25 isn't one of those given |
| Key Function: Long Key P4 | if the code in n38 + 26 isn't one of those given |
| Key Function: Long Key P5 | if the code in n38 + 27 isn't one of those given |
| Key Function: Long Key P6 | if the code in n38 + 28 isn't one of those given |
| Key Function: Long Key PA | if the code in n38 + 29 isn't one of those given |
| Key Function: Long Key PB | if the code in n38 + 30 isn't one of those given |
| Key Function: Long Key PC | if the code in n38 + 31 isn't one of those given |
| Key Function: Long Key PD | if the code in n38 + 32 isn't one of those given |
| Key Function: Long Key Push(CH selector) | if the code in n122 + 466 isn't one of those given |
| Key Function: Long Key Time[s] | if the code in n43 + 0 isn't one of those given |
| Key Function: Short Key P1 | if the code in n38 + 13 isn't one of those given |
| Key Function: Short Key P2 | if the code in n38 + 14 isn't one of those given |
| Key Function: Short Key P3 | if the code in n38 + 15 isn't one of those given |
| Key Function: Short Key P4 | if the code in n38 + 16 isn't one of those given |
| Key Function: Short Key P5 | if the code in n38 + 17 isn't one of those given |
| Key Function: Short Key P6 | if the code in n38 + 18 isn't one of those given |
| Key Function: Short Key PA | if the code in n38 + 19 isn't one of those given |
| Key Function: Short Key PB | if the code in n38 + 20 isn't one of those given |
| Key Function: Short Key PC | if the code in n38 + 21 isn't one of those given |
| Key Function: Short Key PD | if the code in n38 + 22 isn't one of those given |
| Key Function: Short Key Push(CH selector) | if the code in n122 + 465 isn't one of those given |
| Other: Address Book Is Sent With Its Own Code | if the code in n122 + 432 isn't one of those given |
| Other: Analog Call Hold Time[s] | if the code in n43 + 4 isn't one of those given |
| Other: Encryption Type | if the code in n122 + 469 isn't one of those given |
| Other: Fan Open | if the code in n122 + 460 isn't one of those given |
| Other: Frequency Step | if the code in n38 + 8 isn't one of those given |
| Other: HandOpMode | if the code in n122 + 475 isn't one of those given |
| Other: Language | always: no place in the file was found for it |
| Other: Microphone Speaker Path | if the code in n122 + 455 isn't one of those given |
| Other: SQL Level(A) | if the code in n38 + 9 isn't one of those given |
| Other: SQL Level(B) | if the code in n38 + 10 isn't one of those given |
| Other: Speaker Mode | if the code in n122 + 522 isn't one of those given |
| Other: TBST | if the code in n38 + 56 isn't one of those given |
| Other: TOT | if the code in n38 + 4 isn't one of those given |
| Other: TOT Predict | if the code in n122 + 472 isn't one of those given |
| Other: Weather Alarm | if the code in n122 + 519 isn't one of those given |
| Other: Weather Channel | if the code in n122 + 461 isn't one of those given |
| Power Save: Auto Shutdown | if the code in n38 + 3 isn't one of those given |
| Power Save: Auto Shutdown Type | if the code in n122 + 478 isn't one of those given |
| Power-on: Default Startup Channel | if the code in n122 + 433 isn't one of those given |
| Power-on: Power-on Interface | if the code in n38 + 6 isn't one of those given |
| Power-on: Power-on Password | if the code in n38 + 7 isn't one of those given |
| Power-on: Startup Channel A | if the box with the zone names a line that is missing in front of the first one, and this box a member: no picture shows it |
| Power-on: Startup Channel B | if the box with the zone names a line that is missing in front of the first one, and this box a member: no picture shows it |
| Record: Record Function | if the code in n38 + 46 isn't one of those given |
| STE: STE Type Of CTCSS | if the code in n38 + 35 isn't one of those given |
| STE: STE When No Signal | if the code in n38 + 36 isn't one of those given |
| STE: Ste Time | if the code in n122 + 474 isn't one of those given |
| Talk Alias Settings: Alias Data Format | if the code in n122 + 517 isn't one of those given |
| Talk Alias Settings: Alias Display Priority | if the code in n122 + 516 isn't one of those given |
| VFO Scan: VFO Scan End Freq(UHF) | if the number in n43 + 10, 4 bytes has more than 7 figures and is more than 1 off from the rounded one |
| VFO Scan: VFO Scan End Freq(VHF) | if the number in n43 + 18, 4 bytes has more than 7 figures and is more than 1 off from the rounded one |
| VFO Scan: VFO Scan Start Freq(UHF) | if the number in n43 + 6, 4 bytes has more than 7 figures and is more than 1 off from the rounded one |
| VFO Scan: VFO Scan Start Freq(VHF) | if the number in n43 + 14, 4 bytes has more than 7 figures and is more than 1 off from the rounded one |
| VFO Scan: VFO Scan Type | if the code in n38 + 11 isn't one of those given |
| Volume/Audio: Ana Mic Gain | if the code in n122 + 487 isn't one of those given |
| Volume/Audio: Digi Mic Gain | if the code in n38 + 12 isn't one of those given |
| Volume/Audio: Enhanced Sound Quality | if the code in n43 + 27 isn't one of those given |
| Volume/Audio: Maximum Volume | if the code in n41 + 5 isn't one of those given |
| Work Mode: Choose Working Mode | if the code in n122 + 470 isn't one of those given |
| Work Mode: Display mode | if the code in n38 + 1 isn't one of those given |
| Work Mode: MEM Zone(A) | if it names a line that is missing behind the last one, in list Zone: no picture shows the box then |
| Work Mode: MEM Zone(B) | if it names a line that is missing behind the last one or a line that is missing between two others, in list Zone: no picture shows the box then |
| Work Mode: Main Channel Set | if the code in n38 + 54 isn't one of those given |
| Work Mode: Sub-Channel Mode | if the code in n38 + 55 isn't one of those given |
| Work Mode: VF/MR(A) | if the code in n38 + 33 isn't one of those given |
| Work Mode: VF/MR(B) | if the code in n38 + 34 isn't one of those given |
| 5Tone Setting: Information Decoding Response | if the code in n7 + 2 isn't one of those given |
| 5Tone Setting: Information Function Name | if n7 + 1 (5Tone Setting: Information Function Option) has none of the codes 0, 1, 2, 3, 4, 5, 6; if n7 + 1 (5Tone Setting: Information Function Option) has the code 0 and the text n9 isn't empty |
| 5Tone Setting: Information Function Option | if the code in n7 + 1 isn't one of those given |
| 5ToneEncode, column "Encode Standard" | if the code in n17 + 2 isn't one of those given |
| HotKey_HotKey, column "Mode" | if the code in n56 + 1 isn't one of those given |
| HotKey_HotKey, column "Menu" | if the code in n56 + 2 isn't one of those given |
| HotKey_HotKey, column "Call Type" | if the code in n56 + 3 isn't one of those given |
| HotKey_HotKey, column "Call Object" | if n56 + 3 has none of the codes 0, 1, 2; if the code in n56 + 4 isn't one of those given; if it names a line that is named while the whole list is empty, in list ContactTalkGroups: no sample has that |
| HotKey_HotKey, column "Call Object Call Type" | if n56 + 3 has none of the codes 0, 1, 2; if it names a line that is missing behind the last one or a line that is named while the whole list is empty, in list ContactTalkGroups: no sample has that |
| HotKey_HotKey, column "Call Object TG/DMR ID" | in line k, if there is no line k in list Channel: the CPS exports something there that isn't in the file (the same file was exported in different ways) |
| HotKey_HotKey, column "Digi Call Type" | if n56 + 3 has none of the codes 0, 1, 2; if it names a line that is missing behind the last one or a line that is named while the whole list is empty, in list ContactTalkGroups: no sample has that |
| HotKey_HotKey, column "Content" | if the code in n56 + 6 isn't one of those given |
| Hot Key: Mode | if the code in n56 + 1 isn't one of those given |
| Hot Key: Menu | if the code in n56 + 2 isn't one of those given |
| Hot Key: Call Type | if the code in n56 + 3 isn't one of those given |
| Hot Key: Call Object | if n56 + 3 has none of the codes 0, 1, 2; if the code in n56 + 4 isn't one of those given; if it names a line that is named while the whole list is empty, in list ContactTalkGroups: no sample has that |
| Hot Key: Digi Call Type | if it has `Off` and Hot Key: Call Object in n56 + 4, 2 bytes names a line that is there with `All Call` in "Call Type", while another contact of this list has the number 16777215 or a line that is missing in front of the first one or a line that is missing behind the last one or a line, while the whole list is empty, in list ContactTalkGroups, with 2 (Digital) in n56 + 3: no picture shows it; if it has `Group Call` and Hot Key: Call Object in n56 + 4, 2 bytes names a line that is there with `All Call` in "Call Type" or a line that is there with `All Call` in "Call Type", while another contact of this list has the number 16777215 or a line, while the whole list is empty, in list ContactTalkGroups, or Hot Key: Call Type in n56 + 3 isn't 2 (Digital), so that the place holds something else: no picture shows it; if it has `Person Call` and Hot Key: Call Object in n56 + 4, 2 bytes names a line that is there with `All Call` in "Call Type" or a line that is there with `All Call` in "Call Type", while another contact of this list has the number 16777215 or a line that is missing behind the last one or a line, while the whole list is empty, in list ContactTalkGroups, or Hot Key: Call Type in n56 + 3 isn't 2 (Digital), so that the place holds something else: no picture shows it; if it has `All Call` and Hot Key: Call Object in n56 + 4, 2 bytes names a line that is there with `Private Call` in "Call Type" or a line that is there with `All Call` in "Call Type", while another contact of this list has the number 16777215 or a line that is missing in front of the first one or a line that is missing behind the last one or a line, while the whole list is empty, in list ContactTalkGroups, or Hot Key: Call Type in n56 + 3 isn't 2 (Digital), so that the place holds something else: no picture shows it; if it has `Hot Text` or `Call Tip` and Hot Key: Call Object in n56 + 4, 2 bytes names a line that is there with `All Call` in "Call Type", while another contact of this list has the number 16777215 or a line that is missing in front of the first one or a line that is missing behind the last one or a line, while the whole list is empty, in list ContactTalkGroups, or Hot Key: Call Type in n56 + 3 isn't 2 (Digital), so that the place holds something else: no picture shows it; if it has `State Information` and Hot Key: Call Object in n56 + 4, 2 bytes names a line that is there with `All Call` in "Call Type", while another contact of this list has the number 16777215 or a line that is missing behind the last one or a line, while the whole list is empty, in list ContactTalkGroups, or Hot Key: Call Type in n56 + 3 isn't 2 (Digital), so that the place holds something else: no picture shows it; if the code in n56 + 6 isn't one of those given |
| Hot Key: Content | if n56 + 6 (Hot Key: Digi Call Type) has none of the codes 0, 1, 2, 3, 4, 5, 6; if Hot Key: Digi Call Type has the code 3 and the code in n56 + 7 isn't one of those given; if it names a line that is missing in front of the first one or a line that is missing behind the last one or a line that is named while the whole list is empty, in list PrefabricatedSMS: no picture shows the box then; if it names a line that is missing in front of the first one or a line that is missing behind the last one or a line that is named while the whole list is empty, in list HotKey_State: no picture shows the box then |
| Channel, column "Transmit Frequency" | if the code in n58 + 6 isn't one of those given |
| Channel, column "Channel Type" | if the code in n58 + 11 isn't one of those given |
| Channel, column "Transmit Power" | if the code in n58 + 12 isn't one of those given |
| Channel, column "Band Width" | if the code in n58 + 13 isn't one of those given |
| Channel, column "CTCSS/DCS Decode" | if n58 + 18 has none of the codes 0, 1, 2; if the code in n58 + 19 isn't one of those given; if the number in n58 + 20, 2 bytes is too large for 3 figures |
| Channel, column "CTCSS/DCS Encode" | if n58 + 22 has none of the codes 0, 1, 2; if the code in n58 + 23 isn't one of those given; if the number in n58 + 24, 2 bytes is too large for 3 figures |
| Channel, column "Radio ID" | if it names a line that is missing behind the last one or a line that is missing between two others, in list RadioIDList: no sample has that |
| Channel, column "Busy Lock/TX Permit" | if n58 + 11 has none of the codes 0, 1, 2, 3; if the code in n58 + 32 isn't one of those given |
| Channel, column "Squelch Mode" | if the code in n58 + 33 isn't one of those given |
| Channel, column "Optional Signal" | if the code in n58 + 36 isn't one of those given |
| Channel, column "PTT ID" | if the code in n58 + 31 isn't one of those given |
| Channel, column "Slot" | if the code in n58 + 41 isn't one of those given |
| Channel, column "Scan List" | if it names a line that is missing in front of the first one or a line that is missing behind the last one or a line that is missing between two others, in list ScanList: no sample has that |
| Channel, column "Receive Group List" | if it names a line that doesn't exist in list ReceiveGroupCallList |
| Channel, column "PTT Prohibit" | if the code in n58 + 15 isn't one of those given |
| Channel, column "Reverse" | if the code in n58 + 14 isn't one of those given |
| Channel, column "TDMA" | if the code in n58 + 42 isn't one of those given |
| Channel, column "TDMA Adaptive" | if the code in n58 + 43 isn't one of those given |
| Channel, column "AES Digital Encryption" | always: no place in the file was found for it |
| Channel, column "Call Confirmation" | if the code in n58 + 16 isn't one of those given |
| Channel, column "Talk Around(Simplex)" | if the code in n58 + 17 isn't one of those given |
| Channel, column "Work Alone" | if the code in n58 + 46 isn't one of those given |
| Channel, column "Ranging" | if the code in n60 + 1 isn't one of those given |
| Channel, column "Simplex" | if the code in n60 + 2 isn't one of those given |
| Channel, column "APRS RX" | if the code in n58 + 44 isn't one of those given |
| Channel, column "Analog APRS PTT Mode" | if the code in n60 + 3 isn't one of those given |
| Channel, column "Digital APRS PTT Mode" | if the code in n60 + 4 isn't one of those given |
| Channel, column "APRS Report Type" | if the code in n60 + 5 isn't one of those given |
| Channel, column "SMS Confirmation" | if the code in n60 + 10 isn't one of those given |
| Channel, column "Exclude Channel From Roaming" | if the code in n60 + 16 isn't one of those given |
| Channel, column "DataACK Disable" | if the code in n60 + 22 isn't one of those given |
| Channel, column "Auto Scan" | if the code in n60 + 25 isn't one of those given |
| Channel, column "Send Talker Alias" | if the code in n60 + 26 isn't one of those given |
| Channel, column "ex_emg_kind" | if the code in n60 + 31 isn't one of those given |
| Channel: 2TONE Decode | if it names a line that is missing in front of the first one or a line that is missing behind the last one or a line that is missing between two others, in list 2Tone decode: no picture shows the box then; in line 4001, unless it names a line, while the whole list is empty (it shows an empty box) or 0, which is no line at all or a line that is there, in list 2Tone decode: no picture of these two lines shows another case. The cells of the export are known; in line 4002, unless it names a line, while the whole list is empty (it shows an empty box) or 0, which is no line at all or a line that is there, in list 2Tone decode: no picture of these two lines shows another case. The cells of the export are known |
| Channel: 2Tone ID | if it names a line that is missing behind the last one or a line that is missing between two others, in list 2ToneEncode: no picture shows the box then; in line 4001, unless it names a line that is there or a line, while the whole list is empty (it shows an empty box), in list 2ToneEncode: no picture of these two lines shows another case. The cells of the export are known; in line 4002, unless it names a line that is there or a line, while the whole list is empty (it shows an empty box), in list 2ToneEncode: no picture of these two lines shows another case. The cells of the export are known |
| Channel: 5Tone ID | if it names a line that is missing behind the last one or a line that is missing between two others, in list 5ToneEncode: no picture shows the box then; in line 4001, unless it names a line that is there or a line, while the whole list is empty (it shows an empty box), in list 5ToneEncode: no picture of these two lines shows another case. The cells of the export are known; in line 4002, unless it names a line that is there or a line, while the whole list is empty (it shows an empty box), in list 5ToneEncode: no picture of these two lines shows another case. The cells of the export are known |
| Channel: AES Digital Encryption | if it names a line of table AES Encryption Code that has no number, unless this line is in front of all lines with a number and its "Encryption Key" is still there or this line is behind all lines with a number and its "Encryption Key" is still there or this line is between two lines with a number and its "Encryption Key" is still there or this line is in a table in which no line has a number and its "Encryption Key" is still there |
| Channel: APRS RX | if the code in n58 + 44 isn't one of those given |
| Channel: APRS Report Type | if the code in n60 + 5 isn't one of those given |
| Channel: ARC4 Encryption Code | if it names a line of table ARC4 Encryption Code that has no number, unless this line is in front of all lines with a number and its "Encryption ID" is empty or this line is behind all lines with a number and its "Encryption ID" is empty or this line is between two lines with a number and its "Encryption ID" is empty or this line is in a table in which no line has a number and its "Encryption ID" is empty |
| Channel: Analog APRS PTT Mode | if the code in n60 + 3 isn't one of those given |
| Channel: Analog APRS Report Freq | if the code in n60 + 29 isn't one of those given |
| Channel: Auto Scan | if the code in n60 + 25 isn't one of those given |
| Channel: BT Hands Free | if the code in n60 + 14 isn't one of those given |
| Channel: Band Width | if the code in n58 + 13 isn't one of those given; in line 4001, unless it has `12.5K`; or it has `25K` and Channel: Channel Type in n58 + 11 is 0 (A-Analog): no picture of these two lines shows another case. The cells of the export are known; in line 4002, unless it has `12.5K`; or it has `25K` and Channel: Channel Type in n58 + 11 is 0 (A-Analog): no picture of these two lines shows another case. The cells of the export are known |
| Channel: Busy Lock/TX Permit | if n58 + 11 has none of the codes 0, 1, 2, 3; if the code in n58 + 32 isn't one of those given |
| Channel: CTCSS/DCS Decode | if the code in n58 + 18 isn't one of those given |
| Channel: CTCSS/DCS Encode | if the code in n58 + 22 isn't one of those given |
| Channel: Call Confirmation | if the code in n58 + 16 isn't one of those given |
| Channel: Channel Type | if the code in n58 + 11 isn't one of those given |
| Channel: Color Code | if it has `0` or `1` or `2` or `3` or `4` or `5` or `6` or `7` or `8` or `9` or `10` or `11` or `12` or `13` or `14` or `15` and export column "DMR MODE" in n60 + 17 is one of 2, 3 and export column "Simplex" in n60 + 2 is 0 (Off): no picture has these settings together; if it has `0` or `1` or `2` or `3` or `4` or `5` or `6` or `7` or `8` or `9` or `10` or `11` or `12` or `13` or `14` or `15` and export column "DMR MODE" in n60 + 17 is 1 and export column "Simplex" in n60 + 2 is 1 (On): no picture has these settings together; if the code in n58 + 40 isn't one of those given; in line 4001, unless it has `0` or `1` or `2` or `3` or `4` or `5` or `6` or `7` or `8` or `9` or `10` or `11` or `12` or `13` or `14`; or it has `15` and export column "DMR MODE" in n60 + 17 is one of 0, 1: no picture of these two lines shows another case. The cells of the export are known; in line 4002, unless it has `0` or `1` or `2` or `3` or `4` or `5` or `6` or `7` or `8` or `9` or `10` or `11` or `12` or `13` or `14`; or it has `15` and export column "DMR MODE" in n60 + 17 is one of 0, 1: no picture of these two lines shows another case. The cells of the export are known |
| Channel: Compander | if the code in n60 + 13 isn't one of those given |
| Channel: Custom Scrambler | if the code in n60 + 12 isn't one of those given; in line 4001, unless it is `2.6k` or `1.7k`: no picture of these two lines shows another value. No export has this box; in line 4002, unless it is `2.6k` or `1.7k`: no picture of these two lines shows another value. No export has this box |
| Channel: DMR MODE | if it has `Repeater` and export column "Simplex" in n60 + 2 is 1 (On): no picture shows it; if it has `DCDM/Double Slot` or `DCDM TS split` and export column "Simplex" in n60 + 2 is 0 (Off): no picture shows it; if the code in n60 + 17 isn't one of those given; in line 4001, unless it has `DMO/simplex` and export column "Simplex" in n60 + 2 is 0 (Off); or it has `DMO/simplex` or `DCDM/Double Slot` or `DCDM TS split` and export column "Simplex" in n60 + 2 is 1 (On): no picture of these two lines shows another case. The cells of the export are known; in line 4002, unless it has `DMO/simplex` and export column "Simplex" in n60 + 2 is 0 (Off); or it has `DMO/simplex` or `DCDM/Double Slot` or `DCDM TS split` and export column "Simplex" in n60 + 2 is 1 (On): no picture of these two lines shows another case. The cells of the export are known |
| Channel: DTMF ID | if it names a line that is missing behind the last one or a line that is missing between two others, in list DTMFEncode: no picture shows the box then; in line 4001, unless it names a line, while the whole list is empty (it shows an empty box) or a line that is there, in list DTMFEncode: no picture of these two lines shows another case. The cells of the export are known; in line 4002, unless it names a line, while the whole list is empty (it shows an empty box) or a line that is there, in list DTMFEncode: no picture of these two lines shows another case. The cells of the export are known |
| Channel: DataACK Disable | if the code in n60 + 22 isn't one of those given |
| Channel: Decode Tone | if n58 + 18 has none of the codes 0, 1, 2; if the code in n58 + 19 isn't one of those given; if the number in n58 + 20, 2 bytes is too large for 3 figures |
| Channel: Digital APRS PTT Mode | if the code in n60 + 4 isn't one of those given |
| Channel: Digital APRS Report Channel | if the code in n60 + 6 isn't one of those given |
| Channel: Digital Encryption | if the code in n60 + 18 isn't one of those given; in line 4001, unless it is `Off`: no picture of these two lines shows another value. No export has this box; in line 4002, unless it is `Off`: no picture of these two lines shows another value. No export has this box |
| Channel: Encode Tone | if n58 + 22 has none of the codes 0, 1, 2; if the code in n58 + 23 isn't one of those given; if the number in n58 + 24, 2 bytes is too large for 3 figures |
| Channel: Exclude Channel From Roaming | if the code in n60 + 16 isn't one of those given |
| Channel: Extend Encryption Type | if the code in n60 + 31 isn't one of those given |
| Channel: Multiple key | if the code in n60 + 19 isn't one of those given |
| Channel: Optional Signal | if the code in n58 + 36 isn't one of those given; in line 4001, unless it has `Off`; or it has `DTMF` or `2Tone` or `5Tone` and Channel: Channel Type in n58 + 11 is one of 0 (A-Analog), 1 (D-Digital): no picture of these two lines shows another case. The cells of the export are known; in line 4002, unless it has `Off`; or it has `DTMF` or `2Tone` or `5Tone` and Channel: Channel Type in n58 + 11 is one of 0 (A-Analog), 1 (D-Digital): no picture of these two lines shows another case. The cells of the export are known |
| Channel: PTT ID | if the code in n58 + 31 isn't one of those given |
| Channel: PTT Prohibit | if the code in n58 + 15 isn't one of those given |
| Channel: Radio ID | if it names a line that is missing behind the last one or a line that is missing between two others, in list RadioIDList: no picture shows the box then; in line 4001, unless it names a line that is there or a line, while the whole list is empty (it shows an empty box), in list RadioIDList: no picture of these two lines shows another case. The cells of the export are known; in line 4002, unless it names a line that is there or a line, while the whole list is empty (it shows an empty box), in list RadioIDList: no picture of these two lines shows another case. The cells of the export are known |
| Channel: Random key | if the code in n60 + 20 isn't one of those given |
| Channel: Ranging | if the code in n60 + 1 isn't one of those given |
| Channel: Receive Group List | if it names a line that doesn't exist in list ReceiveGroupCallList; in line 4001, unless it names `None` or a line that is there, in list ReceiveGroupCallList: no picture of these two lines shows another case. The cells of the export are known; in line 4002, unless it names `None` or a line that is there, in list ReceiveGroupCallList: no picture of these two lines shows another case. The cells of the export are known |
| Channel: Reverse | if the code in n58 + 14 isn't one of those given |
| Channel: SMS Confirmation | if the code in n60 + 10 isn't one of those given |
| Channel: SMS Forbid | if the code in n60 + 21 isn't one of those given |
| Channel: Scan List | if it names a line that is missing in front of the first one or a line that is missing behind the last one or a line that is missing between two others, in list ScanList: no sample has that; in line 4001, unless it names `None` or a line that is there, in list ScanList: no picture of these two lines shows another case. The cells of the export are known; in line 4002, unless it names `None` or a line that is there, in list ScanList: no picture of these two lines shows another case. The cells of the export are known |
| Channel: Scrambler Set | if the code in n60 + 11 isn't one of those given |
| Channel: Send Talker Alias | if the code in n60 + 26 isn't one of those given |
| Channel: Slot | if the code in n58 + 41 isn't one of those given |
| Channel: Squelch Mode | if the code in n58 + 33 isn't one of those given; in line 4001, unless it has `Carrier`; or it has `CTCSS/DCS` and Channel: CTCSS/DCS Encode in n58 + 22 is not 0 (Off) and Channel: Reverse in n58 + 14 is 1 (ticked); or it has `CTCSS/DCS` and Channel: CTCSS/DCS Decode in n58 + 18 is not 0 (Off) and Channel: Reverse in n58 + 14 is 0 (not ticked); or it has `Optional Signal` and export column "Optional Signal" in n58 + 36 is not 0 (Off) and Channel: Channel Type in n58 + 11 is one of 0 (A-Analog), 1 (D-Digital); or it has `CTC/DCS&Optional Signal` or `CTC/DCS\|Optional Signal` and Channel: CTCSS/DCS Encode in n58 + 22 is not 0 (Off) and Channel: Reverse in n58 + 14 is 1 (ticked) and export column "Optional Signal" in n58 + 36 is not 0 (Off) and Channel: Channel Type in n58 + 11 is one of 0 (A-Analog), 1 (D-Digital); or it has `CTC/DCS&Optional Signal` or `CTC/DCS\|Optional Signal` and Channel: CTCSS/DCS Decode in n58 + 18 is not 0 (Off) and Channel: Reverse in n58 + 14 is 0 (not ticked) and export column "Optional Signal" in n58 + 36 is not 0 (Off) and Channel: Channel Type in n58 + 11 is one of 0 (A-Analog), 1 (D-Digital): no picture of these two lines shows another case. The cells of the export are known; in line 4002, unless it has `Carrier`; or it has `CTCSS/DCS` and Channel: CTCSS/DCS Encode in n58 + 22 is not 0 (Off) and Channel: Reverse in n58 + 14 is 1 (ticked); or it has `CTCSS/DCS` and Channel: CTCSS/DCS Decode in n58 + 18 is not 0 (Off) and Channel: Reverse in n58 + 14 is 0 (not ticked); or it has `Optional Signal` and export column "Optional Signal" in n58 + 36 is not 0 (Off) and Channel: Channel Type in n58 + 11 is one of 0 (A-Analog), 1 (D-Digital); or it has `CTC/DCS&Optional Signal` or `CTC/DCS\|Optional Signal` and Channel: CTCSS/DCS Encode in n58 + 22 is not 0 (Off) and Channel: Reverse in n58 + 14 is 1 (ticked) and export column "Optional Signal" in n58 + 36 is not 0 (Off) and Channel: Channel Type in n58 + 11 is one of 0 (A-Analog), 1 (D-Digital); or it has `CTC/DCS&Optional Signal` or `CTC/DCS\|Optional Signal` and Channel: CTCSS/DCS Decode in n58 + 18 is not 0 (Off) and Channel: Reverse in n58 + 14 is 0 (not ticked) and export column "Optional Signal" in n58 + 36 is not 0 (Off) and Channel: Channel Type in n58 + 11 is one of 0 (A-Analog), 1 (D-Digital): no picture of these two lines shows another case. The cells of the export are known |
| Channel: TDMA Adaptive | if the code in n58 + 43 isn't one of those given |
| Channel: TX Interrupt | if the code in n60 + 15 isn't one of those given; in line 4001, unless it is `Off` or `Low priority`: no picture of these two lines shows another value. No export has this box; in line 4002, unless it is `Off` or `Low priority`: no picture of these two lines shows another value. No export has this box |
| Channel: Talk Around(Simplex) | if it has a tick or no tick and export column "DMR MODE" in n60 + 17 is one of 2, 3 and export column "Simplex" in n60 + 2 is 0 (Off): no picture has these settings together; if it has a tick or no tick and export column "DMR MODE" in n60 + 17 is 1 and export column "Simplex" in n60 + 2 is 1 (On): no picture has these settings together; if it has a tick and Channel: Reverse in n58 + 14 is 1 (ticked) and export column "DMR MODE" in n60 + 17 is one of 0, 2, 3 and export column "Simplex" in n60 + 2 is 0 (Off): no picture has these settings together; if it has no tick and Channel: Reverse in n58 + 14 is 1 (ticked) and Channel: Channel Type in n58 + 11 is one of 1 (D-Digital), 3 (D+A TX D) and export column "DMR MODE" in n60 + 17 is one of 0, 2, 3 and export column "Simplex" in n60 + 2 is 0 (Off): no picture has these settings together; if the code in n58 + 17 isn't one of those given; in line 4001, unless it has a tick and Channel: Reverse in n58 + 14 is 0 (not ticked); or it has no tick: no picture of these two lines shows another case. The cells of the export are known; in line 4002, unless it has a tick and Channel: Reverse in n58 + 14 is 0 (not ticked); or it has no tick: no picture of these two lines shows another case. The cells of the export are known |
| Channel: Transmit Frequency | if the code in n58 + 6 isn't one of those given |
| Channel: Transmit Power | if the code in n58 + 12 isn't one of those given |
| Channel: Work Alone | if the code in n58 + 46 isn't one of those given |
| Zone, column "Zone Channel Member" | if it names a line that is missing behind the last one or a line that is named while the whole list is empty, in list Channel: no sample has that |
| Zone, column "Zone Channel Member RX Frequency" | if it names a line that is missing behind the last one or a line that is named while the whole list is empty, in list Channel: no sample has that |
| Zone, column "Zone Channel Member TX Frequency" | if it names a line that is missing behind the last one or a line that is named while the whole list is empty, in list Channel: no sample has that |
| Zone, column "A Channel" | if it names a line that is missing in front of the first one or a line that is missing behind the last one or a line that is named while the whole list is empty, in list Channel: no sample has that; if it names a line of list Channel that is there but is none of the members in n66: no sample has that |
| Zone, column "A Channel RX Frequency" | if it names a line that is missing in front of the first one or a line that is missing behind the last one or a line that is named while the whole list is empty, in list Channel: no sample has that; if it names a line of list Channel that is there but is none of the members in n66: no sample has that |
| Zone, column "A Channel TX Frequency" | if it names a line that is missing in front of the first one or a line that is missing behind the last one or a line that is named while the whole list is empty, in list Channel: no sample has that; if it names a line of list Channel that is there but is none of the members in n66: no sample has that |
| Zone, column "" | if it names a line that is missing behind the last one or a line that is named while the whole list is empty, in list Channel: no sample has that |
| Zone, column "B Channel RX Frequency" | if it names a line that is missing behind the last one or a line that is named while the whole list is empty, in list Channel: no sample has that |
| Zone, column "B Channel TX Frequency" | if it names a line that is missing behind the last one or a line that is named while the whole list is empty, in list Channel: no sample has that |
| Zone, column "Zone Hide" | if the code in n70 + 0 isn't one of those given |
| Zone: A Channel | if it names a line that is missing in front of the first one or a line that is missing behind the last one or a line that is named while the whole list is empty or a line that is there but is no member, in list Channel: no picture shows the box then |
| Zone: B Channel | if it names a line that is missing behind the last one or a line that is named while the whole list is empty, in list Channel: no picture shows the box then; if it names a line that is missing in front of the first one, in list Channel, unless the first member that is there is also the next one behind the line that is named, if this is a member: the pictures leave open which of them is shown; if it names a line that is missing in front of the first one, in list Channel, and no member is there; if it names a line that is there but is no member, in list Channel, and this is another line than 1: no picture shows the box then |
| Zone: Zone Hide | if the code in n70 + 0 isn't one of those given |
| ScanList, column "Scan Channel Member" | if it names a line that is missing behind the last one or a line that is named while the whole list is empty, in list Channel: no sample has that |
| ScanList, column "Scan Channel Member RX Frequency" | if it names a line that is missing behind the last one or a line that is named while the whole list is empty, in list Channel: no sample has that |
| ScanList, column "Scan Channel Member TX Frequency" | if it names a line that is missing behind the last one or a line that is named while the whole list is empty, in list Channel: no sample has that |
| ScanList, column "Scan Mode" | always: no place in the file was found for it |
| ScanList, column "Priority Channel Select" | if the code in n74 + 1 isn't one of those given |
| ScanList, column "Priority Channel 1" | if it names a line that is missing behind the last one or a line that is named while the whole list is empty, in list Channel: no sample has that; if it names a line of list Channel that is there but is none of the members in n75: no sample has that |
| ScanList, column "Priority Channel 1 RX Frequency" | if it names a line that is missing behind the last one or a line that is named while the whole list is empty, in list Channel: no sample has that; if it names a line of list Channel that is there but is none of the members in n75: no sample has that |
| ScanList, column "Priority Channel 1 TX Frequency" | if it names a line that is missing behind the last one or a line that is named while the whole list is empty, in list Channel: no sample has that; if it names a line of list Channel that is there but is none of the members in n75: no sample has that |
| ScanList, column "Priority Channel 2" | if it names a line that is missing in front of the first one or a line that is missing behind the last one or a line that is named while the whole list is empty, in list Channel: no sample has that; if it names a line of list Channel that is there but is none of the members in n75: no sample has that |
| ScanList, column "Priority Channel 2 RX Frequency" | if it names a line that is missing in front of the first one or a line that is missing behind the last one or a line that is named while the whole list is empty, in list Channel: no sample has that; if it names a line of list Channel that is there but is none of the members in n75: no sample has that |
| ScanList, column "Priority Channel 2 TX Frequency" | if it names a line that is missing in front of the first one or a line that is missing behind the last one or a line that is named while the whole list is empty, in list Channel: no sample has that; if it names a line of list Channel that is there but is none of the members in n75: no sample has that |
| ScanList, column "Revert Channel" | if the code in n74 + 6 isn't one of those given |
| Scan List: Digi Group Hold Times | if the code in n74 + 11 isn't one of those given |
| Scan List: Digi Pri Hold Times | if the code in n74 + 12 isn't one of those given |
| Scan List: Dropout Delay Time[s] | if the code in n74 + 9 isn't one of those given |
| Scan List: Dwell Time[s] | if the code in n74 + 10 isn't one of those given |
| Scan List: Look Back Time A[s] | if the code in n74 + 7 isn't one of those given |
| Scan List: Look Back Time B[s] | if the code in n74 + 8 isn't one of those given |
| Scan List: Priority Channel 1 | if it names a line that is missing behind the last one or a line that is named while the whole list is empty or a line that is there but is no member, in list Channel: no picture shows the box then |
| Scan List: Priority Channel 2 | if it names a line that is missing in front of the first one or a line that is missing behind the last one or a line that is named while the whole list is empty or a line that is there but is no member, in list Channel: no picture shows the box then |
| Scan List: Priority Channel Select | if the code in n74 + 1 isn't one of those given |
| Scan List: Revert Channel | if the code in n74 + 6 isn't one of those given |
| ContactTalkGroups, column "Call Type" | if the code in n81 + 5, bits 30 isn't one of those given |
| ContactTalkGroups, column "Call Alert" | if the code in n81 + 5, bits c0 isn't one of those given |
| Contact/Talk Groups: Call Alert | if it has `None` and it is an All Call and (two or more All Calls of ContactTalkGroups have the number 16777215 or a contact of ContactTalkGroups with the number 16777215 is no All Call): no picture shows it; if it has `Ring` or `Online Alert` and it is an All Call and (the All Call with 16777215 in ContactTalkGroups is on a line with another number or two or more All Calls of ContactTalkGroups have the number 16777215 or a contact of ContactTalkGroups with the number 16777215 is no All Call): no picture shows it; if the code in n81 + 5, bits c0 isn't one of those given |
| Contact/Talk Groups: Call Type | if it has `Private Call` or `Group Call` and export column "Radio ID" in n81 + 0, 3 bytes is 16777215: no picture shows it; if it has `All Call` and (two or more All Calls of ContactTalkGroups have the number 16777215 or a contact of ContactTalkGroups with the number 16777215 is no All Call): no picture shows it; if the code in n81 + 5, bits 30 isn't one of those given |
| Contact/Talk Groups: TG/DMR ID | if it has any number and it is an All Call and (two or more All Calls of ContactTalkGroups have the number 16777215 or a contact of ContactTalkGroups with the number 16777215 is no All Call): no picture shows it; if it has any number and (it is no All Call or two or more All Calls of ContactTalkGroups have the number 16777215 or a contact of ContactTalkGroups with the number 16777215 is no All Call) and export column "Radio ID" in n81 + 0, 3 bytes is 16777215: no picture shows it |
| DigitalContactList, column "Call Type" | if the code in n84 + 5, bits 30 isn't one of those given |
| DigitalContactList, column "Call Alert" | if the code in n84 + 5, bits c0 isn't one of those given |
| Digital Contact List 1: Call Alert | if it has `None` or `Ring` or `Online Alert` and it is an All Call and (no contact of ContactTalkGroups has the number 16777215, but another one of DigitalContactList or two or more All Calls of ContactTalkGroups have the number 16777215 or a contact of ContactTalkGroups with the number 16777215 is no All Call): no picture shows it; if it has `Online Reminder` and Digital Contact List 1: Call Type in n84 + 5, bits 30 is one of 16 (Group Call), 32 (All Call): no picture shows it; if the code in n84 + 5, bits c0 isn't one of those given |
| Digital Contact List 1: Call Type | if it has `Private Call` or `Group Call` and export column "Radio ID" in n84 + 0, 3 bytes is 16777215: no picture shows it; if it has `All Call` and (no contact of ContactTalkGroups has the number 16777215, but another one of DigitalContactList or two or more All Calls of ContactTalkGroups have the number 16777215 or a contact of ContactTalkGroups with the number 16777215 is no All Call): no picture shows it; if the code in n84 + 5, bits 30 isn't one of those given |
| Digital Contact List 1: TG/DMR ID | if it has any number and it is an All Call and (no contact of ContactTalkGroups has the number 16777215, but another one of DigitalContactList or two or more All Calls of ContactTalkGroups have the number 16777215 or a contact of ContactTalkGroups with the number 16777215 is no All Call): no picture shows it; if it has any number and (it is no All Call or no contact of ContactTalkGroups has the number 16777215, but another one of DigitalContactList or two or more All Calls of ContactTalkGroups have the number 16777215 or a contact of ContactTalkGroups with the number 16777215 is no All Call) and export column "Radio ID" in n84 + 0, 3 bytes is 16777215: no picture shows it |
| Friend List: TG/DMR ID | if it names a line that doesn't exist in list DigitalContactList; if the line of list DigitalContactList that it names has something else in column "Call Type" than `Private Call`: no sample has that |
| FM, column "Scan" | if the code in n92 + 1 isn't one of those given |
| FM: Scan | if the code in n92 + 1 isn't one of those given |
| ReceiveGroupCallList, column "Contact" | if it names a line that is named while the whole list is empty, in list ContactTalkGroups: no sample has that |
| ReceiveGroupCallList, column "Contact TG/DMR ID" | if it names a line that is named while the whole list is empty, in list ContactTalkGroups: no sample has that |
| 2Tone decode: Response | if the code in n102 + 5 isn't one of those given |
| RoamingChannel, column "Slot" | if the code in n116 + 11 isn't one of those given |
| Roaming Channel: Color Code | if the code in n116 + 10 isn't one of those given |
| Roaming Channel: Slot | if the code in n116 + 11 isn't one of those given |
| RoamingZone, column "Roaming Channel Member" | if it names a line that doesn't exist in list RoamingChannel |
| AMAir, column "Scan" | if the code in n124 + 1 isn't one of those given |
| AM Air: Scan | if the code in n124 + 1 isn't one of those given |
| APRS, column "APRS Symbol Table" | if there is a control character in n112 + 0 |
| APRS, column "APRS Map Icon" | if there is a control character other than a tab in n112 + 1 |
| APRS, column "" | always: no place in the file was found for it |
| APRS, column "Call Sign1" | if there is a control character in n122 + 75, 6 bytes |
| APRS, column "Call Sign2" | if there is a control character in n122 + 82, 6 bytes |
| APRS, column "Call Sign3" | if there is a control character in n122 + 89, 6 bytes |
| APRS, column "Call Sign4" | if there is a control character in n122 + 96, 6 bytes |
| APRS, column "Call Sign5" | if there is a control character in n122 + 103, 6 bytes |
| APRS, column "Call Sign6" | if there is a control character in n122 + 110, 6 bytes |
| APRS, column "Call Sign7" | if there is a control character in n122 + 117, 6 bytes |
| APRS, column "Call Sign8" | if there is a control character in n122 + 124, 6 bytes |
| APRS, column "Call Sign9" | if there is a control character in n122 + 131, 6 bytes |
| APRS, column "Call Sign10" | if there is a control character in n122 + 138, 6 bytes |
| APRS, column "Call Sign11" | if there is a control character in n122 + 145, 6 bytes |
| APRS, column "Call Sign12" | if there is a control character in n122 + 152, 6 bytes |
| APRS, column "Call Sign13" | if there is a control character in n122 + 159, 6 bytes |
| APRS, column "Call Sign14" | if there is a control character in n122 + 166, 6 bytes |
| APRS, column "Call Sign15" | if there is a control character in n122 + 173, 6 bytes |
| APRS, column "Call Sign16" | if there is a control character in n122 + 180, 6 bytes |
| APRS, column "Call Sign17" | if there is a control character in n122 + 187, 6 bytes |
| APRS, column "Call Sign18" | if there is a control character in n122 + 194, 6 bytes |
| APRS, column "Call Sign19" | if there is a control character in n122 + 201, 6 bytes |
| APRS, column "Call Sign20" | if there is a control character in n122 + 208, 6 bytes |
| APRS, column "Call Sign21" | if there is a control character in n122 + 215, 6 bytes |
| APRS, column "Call Sign22" | if there is a control character in n122 + 222, 6 bytes |
| APRS, column "Call Sign23" | if there is a control character in n122 + 229, 6 bytes |
| APRS, column "Call Sign24" | if there is a control character in n122 + 236, 6 bytes |
| APRS, column "Call Sign25" | if there is a control character in n122 + 243, 6 bytes |
| APRS, column "Call Sign26" | if there is a control character in n122 + 250, 6 bytes |
| APRS, column "Call Sign27" | if there is a control character in n122 + 257, 6 bytes |
| APRS, column "Call Sign28" | if there is a control character in n122 + 264, 6 bytes |
| APRS, column "Call Sign29" | if there is a control character in n122 + 271, 6 bytes |
| APRS, column "Call Sign30" | if there is a control character in n122 + 278, 6 bytes |
| APRS, column "Call Sign31" | if there is a control character in n122 + 285, 6 bytes |
| APRS, column "Call Sign32" | if there is a control character in n122 + 292, 6 bytes |
| GPS Roaming: East or West | if the code in n127 + 9 isn't one of those given |
| GPS Roaming: Latitude Degree | if the code in n127 + 2 isn't one of those given |
| GPS Roaming: Longtitude Degree | if the code in n127 + 6 isn't one of those given |
| GPS Roaming: North or South | if the code in n127 + 5 isn't one of those given |
| GPS Roaming: OnOff | if the code in n127 + 0 isn't one of those given |
| GPS Roaming: Radius | if n122 + 457 is 1 (GPS/Ranging: Distance Unit: `Inch System`) and the number in n127 + 10, 2 bytes isn't 0: the window shows the number as it is, like the export, until the window Optional Setting has been opened since the CPS was started, and the number times 10000/3048, rounded, from then on. The file doesn't say which |
| GPS Roaming, tab ddd.ddddd: East or West | if the code in n127 + 9 isn't one of those given |
| GPS Roaming, tab ddd.ddddd: North or South | if the code in n127 + 5 isn't one of those given |
| HotKey_QuickCall, column "Operation Type" | if the code in n44 + 0 isn't one of those given; if the code in n46 + 0 isn't one of those given; if the code in n48 + 0 isn't one of those given; if the code in n50 + 0 isn't one of those given |
| AES Encryption Code: Encryption Key | if there is a control character in n122 + 524, 64 bytes, or its number of letters doesn't fit |
| ARC4 Encryption Code: Encryption ID | if there is a control character in n127 + 385, 10 bytes |
| Channel: Channel Name | in line 4001, unless it is `Channel VFO A` or `Channel VFO B`: no picture of these two lines shows another value. The cells of the export are known; in line 4002, unless it is `Channel VFO A` or `Channel VFO B`: no picture of these two lines shows another value. The cells of the export are known |
| Channel: R5ToneEot | in line 4001, unless it names a line that is missing in front of the first one or a line, while the whole list is empty (it shows `customize`) or a line that is there, in list 5ToneEncode: no picture of these two lines shows another case. The cells of the export are known; in line 4002, unless it names a line that is missing in front of the first one or a line, while the whole list is empty (it shows `customize`) or a line that is there, in list 5ToneEncode: no picture of these two lines shows another case. The cells of the export are known |
| Channel: R5toneBot | in line 4001, unless it names a line that is missing in front of the first one or a line, while the whole list is empty (it shows `customize`) or a line that is there, in list 5ToneEncode: no picture of these two lines shows another case. The cells of the export are known; in line 4002, unless it names a line that is missing in front of the first one or a line, while the whole list is empty (it shows `customize`) or a line that is there, in list 5ToneEncode: no picture of these two lines shows another case. The cells of the export are known |

## What depends on other parts

- The size in n2 depends on the whole file.
- A reference holds a line number, not a name: a name that is changed in one list shows in all that point there. What is shown for a reference to a line that doesn't exist is given with the reference; where nothing is said there, it is unknown.
- Bytes that hold the number of letters of a text: n7 + 3 for n8, n17 + 3 for n18 (a longer text was cut to 40 letters, and the byte still holds the longer number), n22 + 1 for n23, n77 + 1 for n78, n3 + 17 for n4, n10 + 0 for n11, n13 + 0 for n14, n24 + 0 for n25, n26 + 0 for n27, n28 + 0 for n29, n30 + 0 for n31.
- Meanings that depend on another field say so ("depends on").
- There is no checksum: samples that differ in one setting differ in the bytes of this setting only.

## How to tell a damaged file

Refuse the file if one of these doesn't hold:

- the letters at the beginning, behind the size and at the end stand there
- the size in the file fits the file
- reading part by part ends exactly at the end of the file
- the frequency mode is one of the table
- no list has a line number below 1
- the numbers of the records go up and none is there twice
- a list with its size is filled exactly by its records
- the bytes with a number of letters fit their texts
- texts hold no control characters

A changed byte that breaks none of these can't be told from a wanted change; a reader then gives another value. A code that isn't in the tables above has to be given as unknown, and a changed constant to be reported.
