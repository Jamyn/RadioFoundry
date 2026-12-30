<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 The RadioFoundry Authors -->

# AnyTone CPS: how each group differs from the D578UV

For whoever works on one of these radios next. The table and the order are in `anytone-rdt-quick-map.md`.

All of this comes from an **experiment**: a copy of the D578UV layout was changed until the frozen decoder read the files and the result fitted the exports. It is a place to start, not a format. To repeat it:

    python3 -I anytone-rdt-quick-compare.py BUNDLE OUT.tsv --experiment --details

How to read it:

- n60 and the like are the parts in `anytone-rdt-d578uv-layout.md`. "n60 + 11" is byte 11 of the part, counted from 0, **as in the D578UV**.
- **Placed** means that exported values on both sides fit, so the bytes are there or very near.
- **Sum only** means that just the number of bytes is certain. The layout has the change at some place, but nothing exported shows that it is the right one.
- The windows' settings (`fields` in the decoder's output) were compared with nothing. In n38, n41, n43, n104 and n122 they may be wrong although the file is read.
- "Missing" counts are for the file `more`.

## The texts that name program, model and version

The decoder wants these four texts and checks them last. The fourth, at the end of the file, repeats the first.

| files | first and last | model | version |
|---|---|---|---|
| D578UV 1.20, 1.21 (known) | `V1053` | `D578UV` | `V111` |
| D578UV 1.22 | `V1057` | `D578UV` | `V111` |
| D578UV 1.16 | `V1048` | `D578UV` | `V110` |
| D578UV 1.05 | `V1021` | `D578UV` | `V100` |
| AT10G and D878S 3.03 | `V1299` | `D878S` | `V101` |
| D878UV 3.06 and 4.00 | `V1302` | `D878UV` | `V101` |
| D878UVII 3.08 and 4.00 | `V1303` | `D878UVII` | `V101` |
| D168UV 1.05 and 1.07, GD-168 1.07 | `V1292` | `D168UV` | `V100` |
| D890UV and Maverick 1.05 | `V1323` | `D890UV` | `V100` |
| D868UV 1.40 | `V1244` | `D868UVE` | `V102` |

The texts tell the groups apart, but not the radios within a group (AT10G or D878S, D168UV or GD-168, D890UV or Maverick) and not the CPS version (D878UV 3.06 or 4.00).

## 1. D578UV 1.22

**Refusal:** `more` and `small` "a control character in the text n59", `new` "a control character in the text n63". Both texts are in the channel record. It is one byte longer than in 1.21, so the second channel already starts wrongly.

**Changed:**

| part | change | certainty |
|---|---|---|
| n60, channel | 1 byte more at the end | placed at the end; the export has one new column, `AnaAprsTxPath`, but its value never changes in the samples |
| n122, APRS block | 56 bytes more, between + 330 and + 416 | the number fits 7 x 8 new columns (eight fixed positions); the exact place is sum only |
| n122 | 23 bytes more, in front of the AES lines (around + 523) | sum only |
| n127, end | 5 bytes more behind the last known table | placed |

**Result:** every compared value is the same. **Missing:** the 58 APRS columns (56 of them the fixed positions), `AnaAprsTxPath`, OptionalSetting (201 columns, a list that 1.21 doesn't export), and what is unknown in 1.21 too.

**Start with:** the fixed positions in APRS. Then OptionalSetting: its export names the settings one by one, and eight of the nine columns that were entered came back as entered (in all other CPS none did). They weren't looked for in the file here.

## 2. D578UV 1.16

**Refusal:** `more` and `small` "a control character in the text n63"; `new` "the records of n80 don't fill the size that is given for them". The channel record is 2 bytes shorter.

**Changed:**

| part | change | certainty |
|---|---|---|
| n60 | bytes 30 and 31 absent (ARC4 code, Extend Encryption Type) | placed at the end; the export lacks these two columns as well |
| n104 | 40 bytes fewer: 15 pairs of 4 bytes, not 25 | the number is certain |
| n122 | 5 bytes fewer, between + 519 and + 523 | sum only, but in this short stretch |
| n127 | no ARC4 table, nothing behind GPSRoaming but 5 bytes | placed |

**Result:** every compared value is the same. **Missing:** only what is unknown in 1.21 too, and one APRS column (`APRS TG`) in the lines where the decoder leaves it open. Nothing new was seen in this version.

## 3. D578UV 1.05

**Refusal:** `more` "a control character in the text n25"; `new` and `small` "a control character in the text n29". These are DTMF texts right behind n20, which isn't there.

**Changed:**

| part | change | certainty |
|---|---|---|
| n20, 5-tone | absent (2 bytes) | placed |
| n60 | 10 bytes fewer, + 22 to + 31 | placed at the end |
| n69, zone hide | absent | placed |
| n74, scan list | 3 bytes fewer (the hold times) | placed at + 11 |
| n83, contact list | its size has 3 bytes, not 4 | placed |
| n104 | 40 bytes fewer, as in 1.16 | the number is certain |
| n122 | 342 bytes fewer from + 74, and 40 fewer behind + 432 | sums; the settings that belong there aren't in the export either |
| AMAir, GPSRoaming, ARC4 | absent; the file ends right behind the AES lines | placed |

**Result:** every compared value is the same. **Missing:** only what is unknown in 1.21 too.

**In the exports:** no AMAir, GPSRoaming, AES or ARC4 list, although the tree has a window AES Encryption Code. Channel has 43 columns. APRS has 49 headings but 64 cells; the cells stand in the order of the first 64 columns of 1.21, so they were compared by place.

## What groups 4 to 7 have in common

The D868UV has the first two of these as well, and some of the others in another form.

| part | change | certainty |
|---|---|---|
| n38, settings | 56 bytes, not 61: 10 key functions, not 20, and 5 bytes elsewhere | 10 and the total are certain; the other places are taken from the order of headings in OptionalSetting |
| n41, settings | 11 bytes, not 9 | sum only |
| n43, settings | 78 bytes, not 75 | sum only |
| n60, channel | bytes + 11 to + 15 absent (Scrambler Set to TX Interrupt) | placed |
| n74, scan list | the 3 bytes of the hold times absent; the D890UV and Maverick have them | placed |
| n83, contact list | its size has 3 bytes, not 4; the D878UVII, D168UV and GD-168 have 4 | placed |
| AMAir | absent; the D890UV and Maverick have it in another form | placed |
| n122 | 6 bytes more in front of the talk groups for APRS (+ 33) | the number and the place between exported values |

HotKey_HotKey has 18 lines in these exports and in the D868UV's, 24 in the D578UV's. The decoder still shows 24; the 18 fit.

The width of the contact list's size goes with the longest range that the tree shows: 3 bytes up to 300,000 contacts (D578UV 1.05, AT10G, D878S, D878UV, D868UV), 4 bytes up to 500,000 (D578UV 1.16 and 1.22, D878UVII, D168UV, GD-168). The D890UV and Maverick don't follow this: 500,000 contacts and 3 bytes, but with a count in front.

**Refusal in all of them:** at the talk groups, "the records of n80 don't fill the size that is given for them", except where another message is given below. The first difference is far in front of that, in n38.

## 4. AT10G 3.03 and D878S 3.03

The three files of one are those of the other.

**Refusal:** `more` "the file ends in n80"; `new` and `small` "the records of n80 don't fill the size that is given for them".

**Changed, besides the common part:** n122 is 14 bytes shorter in front of the AES lines (around + 510), sum only.

**Result:** all is the same but **32 values: the zone in the 32 lines of GPSRoaming**. In these lines the file has a byte 00 where the D578UV's files have ff, and the export shows another number than the decoder. No line of that list came back as entered, so the samples can't say what the byte means here. *Unknown.*

**Missing:** the channel columns `Ana Aprs Mute` and `AnaAprsTxPath`, and what is unknown in 1.21 too. There is no OptionalSetting export here, so the settings block has to be found with changes in the windows, or with the help of group 5.

The export calls the ARC4 list AR4EncryptionCode.

## 5. D878UV 3.06 and 4.00, D878UVII 3.08 and 4.00

3.06 and 4.00 write the same files, and so do 3.08 and 4.00.

**Changed, besides the common part:**

| part | change | certainty |
|---|---|---|
| n60 | 1 byte more, the last one | placed: `TxCC`, 16 different values that go one to one with this byte |
| n122 | 57 bytes more between + 330 and + 416 | 56 fit the fixed positions, whose headings are those of D578UV 1.22; the 57th is unknown |
| n122 | 11 bytes fewer in front of the AES lines (around + 513) | sum only |
| n127 | 5 bytes more at the end | placed |

**D878UVII against D878UV:** with the same content the files differ in one byte only, besides the texts: the size of the contact list has 4 bytes here, 3 there.

**Result:** every compared value is the same. **Missing:** 57 APRS columns, AlertTone (51 columns), OptionalSetting (177 columns), the channel columns `Ana Aprs Mute`, `AnaAprsTxPath` and `TxCC`, and what is unknown in 1.21 too. In the APRS export two headings run together because a quote is missing.

## 6. D168UV 1.05 and 1.07, GD-168 1.07

**Refusal:** `more` "the records of n80 don't fill the size that is given for them"; the others "a control character in the text n82", which is a talk group's packed texts.

**Changed, besides the common part:**

| part | change | certainty |
|---|---|---|
| in front of HotKey_State (behind n50) | 6 bytes more | placed; meaning unknown |
| n60 | 8 bytes more at the end | the last one is placed: `TxCc`, as in the D878UV. The other 7 never change; the export has 6 columns that the D878UV lacks (idle_tx, Compand, DisturEn, DisturFreq, Rpga_Mdc, dmr_crc_ignore) |
| n69, zone hide | absent; instead one byte in each zone record, behind the name | placed |
| n122 | 56 bytes more between + 330 and + 416 | the number fits the fixed positions |
| n122 | 9 bytes more in front of the AES lines | sum only |
| behind the AES lines | 3214 bytes: 100 QDC1200 encode lines of 32 bytes, and 14 more | the lines are placed; the 14 are unknown |
| then | the ARC4 lines, **in front of** GPSRoaming | placed |
| at the end | the QDC1200 address book: one byte with the count, then records of 8 bytes and a text of at most 16 letters | placed |

**Result:** every compared value is the same. The QDC1200 lists were only stepped over, not compared.

**Missing:** AlertTone (51), OptionalSetting (195), the three QDC1200 lists (7 columns each), 57 APRS columns, 9 channel columns, and what is unknown in 1.21 too.

**The three keys:** `small` is the same file in all three. `new` and `more` are the same in the two 1.07. `new` of 1.05 differs from that of 1.07 only in the name of contact 1.

## 7. D890UV 1.05 and Maverick 1.05

**Changed, besides the common part:**

| part | change | certainty |
|---|---|---|
| in front of HotKey_State (behind n50) | 10 bytes more | placed; meaning unknown |
| n60 | 23 bytes more at the end | the last one is placed: `txcc`, as in the D878UV. The other 22 never change; the export has 25 columns that the decoder has no place for, many of them for NXDN |
| n69 | 2 bytes more for each zone behind the zone hide list | placed; meaning unknown |
| n80, talk groups | a count of 2 bytes in front of the size | placed |
| n83, contact list | a count of 3 bytes in front of the size of 3 bytes | placed |
| n92, FM | each line has a name, at most 16 letters | placed |
| n122 | 65 bytes more between + 330 and + 416, 18 more in front of the AES lines | sums only |
| behind the ARC4 lines | nothing read: 2032 bytes in `new` and `small`, 3543 in `more`, 3554 in `opened/…-more` | see below |

**What stands in the bytes that were not read,** found by looking for the entered or exported values in `more`. Places are counted from the byte behind the ARC4 lines:

| bytes, about | what was found there |
|---|---|
| 30 to 690 | the names of all 25 MDC1200Encode lines |
| 1817 to 2190 | the names of all 19 AM air lines |
| 2201 to 2780 | the names of all 26 MDC1200AddressBook lines |
| 3276 to 3380 | the names of the 4 AM zones |
| 3400 to 3469 | the 23 codes of the talk group whitelist, 3 bytes each, low byte first |
| 3471 to 3543 | the 24 codes of the contact whitelist, in the same way |

What stands between them is unknown. EncryptionCode, AlertTone and the NX lists were not found; the NX lists had no entered lines.

**Result:** every compared value is the same. **Missing:** AMAir, AMZone, EncryptionCode, both MDC1200 lists, both whitelists, the NX lists, AlertTone, OptionalSetting (199), 25 channel columns, the names in FM, one FM line, and what is unknown in 1.21 too.

**The second saving** (`opened/`) of `more` is 11 bytes longer because the AM air list gets one more record, number 257. That answers the "why is unknown" in `quick-notes.md`. The exports are the same.

**D890UV against Maverick:** `new` and `small` are the same files; `more` differs only in the APRS sending text.

## 8. D868UV 1.40

**Refusal:** as D578UV 1.05, for the same reason: `more` "a control character in the text n25"; `new` and `small` "a control character in the text n29".

**Changed:**

| part | change | certainty |
|---|---|---|
| n20, 5-tone | absent (2 bytes) | placed |
| n38, n41 | as in groups 4 to 7 | as there |
| n43 | 67 bytes, not 75 | sum only |
| n60 | 26 bytes fewer: 6 are left behind the channel name | placed |
| n69, zone hide | absent | placed |
| n74 | the hold times absent | placed |
| n83 | size of 3 bytes | placed |
| n104 | 40 bytes fewer | the number is certain |
| AMAir, roaming lists, APRS, GPSRoaming, AES, ARC4 | absent | placed |
| behind the GPS text (n105) | 71 bytes and nothing else | not looked into; the tree has a window Digital APRS Information |

**Result:** every compared value is the same. **Missing:** `Encryption Type`, `APRS Report Channel` and the scan mode, which is unknown in 1.21 too. The decoder has more notes here than elsewhere (7 to 16 in each file, 0 to 3 in the others), about bytes that are always the same in the D578UV's files.

Scan lists that came back with fewer members than entered really have fewer in the file: it is the import that loses them, not the export.

## Lists and columns, by the exports

**Lists that the D578UV 1.21 doesn't export:**

| list | columns | in |
|---|---|---|
| OptionalSetting | 201, 195, 177, 199 | D578UV 1.22; D168UV and GD-168; D878UV and D878UVII; D890UV and Maverick |
| AlertTone | 51 | D878UV, D878UVII, D168UV, GD-168, D890UV, Maverick |
| QDC1200AddressBook, QDC1200DECodeTable, QDC1200EnCodeTable | 7 each | D168UV, GD-168 |
| MDC1200AddressBook, MDC1200Encode | 7 each | D890UV, Maverick |
| AMZone | 5 | D890UV, Maverick |
| EncryptionCode, NXEncryptionCode | 3 each | D890UV, Maverick |
| two whitelists of the repeater | 2 and 1 | D890UV, Maverick |
| NXDigitalContactList, NXReceiveGroupCallList, NXSetting, NXStateMSG | 10, 4, 43, 5 | D890UV, Maverick |
| a list of NX talk groups | 10 | D890UV (NXTalkGroup), Maverick (ContactTG) |

**Lists that it has and others don't export:**

| list | not in |
|---|---|
| AMAir | D578UV 1.05, AT10G, D878S, D878UV, D878UVII, D168UV, GD-168, D868UV |
| GPSRoaming | D578UV 1.05, D868UV |
| AES and ARC4 codes | D578UV 1.05, D578UV 1.16, D868UV |
| APRS, roaming channels, roaming zones, repeater offsets | D868UV |

**Number of columns:**

| CPS | Channel | APRS |
|---|---|---|
| D578UV 1.21 | 53 | 177 |
| D578UV 1.22 | 54 | 233 |
| D578UV 1.16 | 51 | 177 |
| D578UV 1.05 | 43 | 49 headings, 64 cells |
| AT10G, D878S | 55 | 176 |
| D878UV, D878UVII | 56 | 231 (two headings run together) |
| D168UV, GD-168 | 61 | 232 |
| D890UV, Maverick | 77 | 176 |
| D868UV | 38 | no such list |

Zone has 5 columns, not 12, ScanList 12, not 18, and ReceiveGroupCallList 3, not 4, in D578UV 1.05, D168UV, GD-168 and D868UV. FM has a name in the D890UV and Maverick only. HotKey_HotKey has 8 headings, not 9, in those four too. RadioIDList has 4 headings in the D578UV 1.16 to 1.22 and 3 elsewhere. Channel has no contact number (`Contact TG/DMR ID`) in those four.

**Models and bands that the CPS offers** (`quick-notes.md` and the pictures; only the first choice was used):

| CPS | bands | models |
|---|---|---|
| D578UV 1.05, 1.16, 1.22 | 10, 13, 14 | D578UV; from 1.16 also D578UVII |
| AT10G, D878S | 5 | UHF, VHF, LHF, MHF |
| D168UV, GD-168 | 15 | |
| D878UV, D878UVII, D890UV, Maverick, D868UV | 13 | |

D168UV, GD-168, AT10G, D878S and D578UV 1.05 export an APRS list, but have no APRS window in the tree.

## The ARC4 codes are in the files

The ARC4 list was imported in ten keys: `d578uv-122`, `at10g-303`, `d878s-303`, `d878uv-306`, `d878uv-400`, `d878uvii-308`, `d878uvii-400`, `d168uv-105`, `d168uv-107` and `gd168-107`. In each of them the codes as entered stand in `more` as letters, in the ARC4 lines, although the CPS exports the list without lines. So these files can be used to find that table. The AES codes were found in no file, neither as letters nor as bytes.
