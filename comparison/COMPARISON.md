# The frozen layout, the older reader and RadioFoundry's spec

This is step 8 of section 8 of [PLAN.md](../PLAN.md). It compares three descriptions of the `.g77` file:

- **Layout**: [layout/layout.md](../layout/layout.md), frozen before this comparison and not changed by it.
- **Reader**: the older `.g77` reader on another branch of this fork (`g77.js`, with the editor's own `records.js`).
- **Spec**: RadioFoundry's `docs/spec/open-firmware-cps.md`, sections 7.1 to 7.8.

Where they differ, the open samples decide. We looked up the bytes again with separate scripts. The reader was also run on all 4271 open samples, and its values were
compared with the 493 sets of CSV files that the CPS exported.

## Result

All tables are in the same places, with the same record sizes, counts and in-use marks. The fields of channels, contacts, TG lists, zones and DTMF contacts are in the
same places too, with the same encoding. The reader opens all 4271 samples.

The samples contradict the spec and the reader in one record, the APRS configuration (frequency, position and icon), and in the channel modes FM Broadcast and AM.
We found no error in the frozen layout. It leaves some bytes unnamed that the spec names.

## What agrees

Positions are file positions.

| Table | Position | Record | Count | In use |
|---|---|---|---|---|
| Channels | 0x3790, then 0xB1C0 + 0x1C10 for each further 128 | 56 | 1024 | one bit each, in the 16 bytes before each bank |
| Contacts | 0x17620 | 24 | 1024 | first byte is not 0xFF |
| TG lists | 0x1D6A0 | 80 | 76 | byte at 0x1D620 + (n - 1): 0 = unused, else members + 1 |
| Zones | 0x8030 | 176, 80 channels | 68 | one bit each, from 0x8010 |
| DTMF contacts | 0x2F88 | 32 | 63 | first byte is not 0xFF |
| APRS configurations | 0x1588 | 64 | 8 | first byte is not 0xFF |
| Callsign, DMR ID | 0xE0, 0xE8 | 8, 4 | | |
| Band limits | 0x80 (UHF), 0x84 (VHF) | 4 x 2 | | |
| DTMF settings | 0x1472 | 5 x 1 | | |
| Boot screen: mode, password switch, password, lines | 0x7518, 0x7519, 0x751C, 0x7540 | | | |
| VFO A, VFO B | 0x7590, 0x75C8 | 56, as a channel | 2 | |

These channel fields agree in place, encoding and values: name, both frequencies, bandwidth, colour code, timeslot, contact, TG list, DMR ID override, both talker aliases,
both tones, squelch (0 to 21), power (0 to 10), Rx Only, Zone Skip, All Skip, TOT, VOX, No Beep, No Eco, APRS, latitude, longitude, Use Location and Force DMO.
So do the APRS name, SSIDs, paths, comment and switches.

- **Squelch**: the byte is the same, and only the words for 0 differ: `Disabled` in the CSV, `Master` in a VFO's window, "the radio's default" in the spec. 1 is Open, 21 is Closed.
- **Power**: 0 is Master, 1 to 9 are P1 to P9 and 10 is `-W+`. This fits the spec's 0 to 10.
- **Not read by the reader**: the band limits, DTMF settings, boot display mode, password and its switch, and the VFO's offset step. For these only the layout and the spec were compared.
- **In-use marks**: the reader also takes a first byte of 0x00 as empty for zones, DTMF contacts and APRS configurations. No sample has such a record.

## Differences where the samples contradict the spec or the reader

### 1. APRS frequency (offset 0x37)

The layout says a plain 4-byte integer, low byte first, in units of 10 Hz. The spec and the reader say packed decimal, as in a channel.

**The layout is right.** All 124 different frequencies in the exports fit an integer and none fits packed decimal. `D5-1/D5-003-r` record 2 is 493.10204 MHz and holds
`FC 69 F0 02`, which is 49310204. These bytes are not even decimal digits. The reader gives no frequency for 248 of the 254 records that have one, and a wrong one for 6:
`D5-2/D5-001-r` record 6 holds `55 93 50 03`, which is 556.12245 MHz, and it reads 35.09355 MHz.

### 2. APRS latitude and longitude (offsets 0x09 and 0x0C)

The layout says low byte first. The reader takes the high byte first. The spec says "24-bit (as for channels)" and gives no byte order.

**The layout is right.** `D5-1/D5-042-r` record 2 has latitude 42.2449 and holds `91 09 15`. Low byte first this gives 42 degrees and 2449 ten-thousandths. The reader gives
-34.2325. The bits inside the 24-bit value are the same as in a channel, as the spec says.

### 3. APRS icon (offsets 0x1D and 0x1E)

The layout says two numbers: the table, 0 or 1, and the icon, 0 to 93. The spec calls them "symbol table" and "symbol index". The reader takes both bytes as characters.

**The layout is right.** `D5-1/D5-067-f` record 6 has table 1 and holds `01`. `D5-1/D5-070-f` record 2 has icon 13 and holds `0D`. The CPS's own window gives the meaning
([pilot.txt](../pilot.txt)): table 0 is `/`, table 1 is `\`, icon 15 shows `0` and icon 4 shows `%`. So the character is `!` plus the number. Only these two icons were checked that way.

### 4. Channel modes (offset 0x18)

The layout has four modes: 0 Analog, 1 Digital, 2 FM Broadcast, 3 AM. The spec has only 0 and 1. The reader takes every value but 1 as FM.

**The layout is right.** All 639 channels of `B-F/B-1-F-f` hold 2 and all 639 of `B-M/B-1-M-f` hold 3. The VFOs have the same four values (series E5). A CSV file can't show this,
because the CPS writes `Analogue` for 0, 2 and 3.

### 5. End of the texts

The spec says that strings are padded with 0xFF. Two kinds of text differ in the samples:

- The two paths and the comment of an APRS configuration end with 0x00 (`D5-1/D5-049-f`, `D5-1/D5-060-r`). Its name ends with 0xFF.
- The name of a TG list can end with either. An import writes 0x00 behind it (`H/H4-tg-fresh` list 5). A name typed in the CPS's window gets 0xFF (`H/H4-tg` list 5).

The layout has this right. The reader accepts both, so it reads these texts well.

### 6. DMR ID override that isn't set (offset 0x27)

The spec says the CPS then writes `00 16 00`. In imported channels it is `00 00 00`. `00 16 00` appears in a channel that was added in the CPS's window (`H/H5-channel` channel 10).
The layout and the reader both go by the switch, so no value is wrong.

### 7. Contact of a VFO (offset 0x2E)

The spec and the reader use two bytes, as in a channel. The layout uses one, because the CPS keeps only the low byte: choosing contact 257 in VFO A stores 1 (`E5-A-D/E5-A-D-0326`). The second byte
is 0 in all samples, so both ways of reading give the same number.

## Differences where the reader changes or limits a value

The bytes are understood in the same way here, but the reader gives something else than the file holds.

| Field | File and layout | Reader | Sample |
|---|---|---|---|
| ID of an All Call contact | the ID that was entered | always 16777215 | `D/D1-1-f` record 38: ID 100, `00 00 01 00` |
| Contact ID above 16777215 | kept | the contact is left out | `D/D1-1-f` record 35: 99999999 |
| DMR ID above 16777215 | kept | none | `E/E1-0033` |
| APRS ambiguity | 0 to 7 | at most 4 | `D5-1/D5-057-r` record 7: 7 |
| APRS comment | 24 characters | 23 | `D5-2/D5-076-r` record 5 |
| Rx Only and Tx frequency of a channel between 65 and 137 MHz | as stored | made Rx Only. Tx is set to Rx when Rx is in that range | `B-A/B-1-A-f` channel 6 |

The last one is a rule of RadioFoundry's editor, not of the file. An ID above 16777215 can't be used in DMR, but leaving the contact out without a message is not good.

## Text outside ASCII

Neither side is simply right.

- In names, the CPS's import keeps one byte of each character: `é1` is `E9 31` in `B-A/B12-A-f` channel 118. The reader shows `é1`, which is what was entered. The layout gives `?`, which is
  what the CPS exports for a channel name. For contacts, TG lists, zones and DTMF contacts both give `é1`.
- APRS texts are stored in a Chinese code page: `Ж4` is `A7 A8 34` in `D5-1/D5-060-r` record 2. The layout reads it. The reader gives wrong characters.
- The CPS exports a comma in a name as a point. The file holds the comma (`2C`). The layout gives the point, as in the CSV, and the reader the comma.

## What the spec names and the layout doesn't

The layout only claims what the samples show. These bytes were the same everywhere, or changed without a visible cause. The samples don't contradict the spec, but they don't confirm it either.

| Where | Spec | Samples |
|---|---|---|
| Channel 0x33, bits 7 and 0 | old power and squelch bits | unknown: both set in channel 1 of 140 samples, else 0 |
| Channel 0x33 bit 3; 0x32 | talkaround; STE | always 0 in used channels |
| Channel 0x26, bits 4, 1 and 0 | out of band, SFR, roaming | always 0 |
| Channel 0x25 and 0x2A | RadioFoundry's own SFR bytes | 0x25 always 0. 0x2A is 1 in channel 1 of the same 140 samples, listed as unknown. A 1 has no effect in RadioFoundry without the SFR switch |
| VFO 0x00 and 0x19 | name and power, as in a channel. The reader reads both | constant. No sample changes them |
| VFO 0x1C, 0x1E, and some bits of 0x2A, 0x30, 0x31 and 0x33 | as in a channel: parts of the position, and flags | listed as unknown: they change when the VFO's window is opened and closed |
| VFO 0x34 and 0x36, bits 2 and 3 | offset frequency and offset mode | 0x34 holds 1000 or 0, listed as unknown. No window shows it |
| Contact 0x15 and 0x16 | receive tone, ring style | 0x15 is 0 or 1, listed as unknown. 0x16 is 0 |
| APRS 0x3E | version: 0x4153, older 0x4152 | `53 41` in every used record. The older one was not seen |
| 0x88 to 0xDF, 0xEC to 0x107 | rest of the device information and general settings | constant |
| 0x1400 to 0x1471 | rest of the DTMF signalling | constant |
| 0x6000 | last used channel of each zone | constant |
| 0x7524 | quick keys | constant |
| 0x1EE60 to the end | "not identified" | constant |

## Zones with 16 channels

The spec describes an older layout with 16 channels in a zone, told by the byte at 0x806F. The reader refuses such a file. All samples have 80 channels in a zone, and 0x806F is 0 in
each of them. So the layout has nothing on the older form, and can't confirm or deny the spec's rule.

## Telling a `.g77` file from others

- The reader takes a file of 131072 bytes that starts with `MD-760P`, has mostly valid records and has 80-channel zones. All samples pass.
- The frozen decoder asks for the same size, and for every byte that was constant in the samples. The first 128 bytes, with the signature, are one of these ranges.

The decoder's rule is right for a check on samples, but it's stricter than an importer needs. The constant ranges include places where the spec has settings, such as the quick keys, and a codeplug from a radio can hold other values there.
The size, the first 128 bytes and valid records are enough to identify a file.

A file from a user was tested separately.

## What to correct in the spec

1. 7.3.8, offset 0x37: a 32-bit integer in units of 10 Hz, low byte first, not packed decimal. `aprs.md` says the same thing and needs the same correction.
2. 7.3.8, offsets 0x09 and 0x0C: low byte first. `aprs.md` calls this encoding unknown.
3. 7.3.8, offsets 0x1D and 0x1E: table 0 = `/`, 1 = `\`; the icon is a number from 0, and the character is `!` plus that number.
4. 7.3.8: paths and comment end with 0x00. 7.3.6: the name of a TG list ends with 0x00 or 0xFF.
5. 7.3.3, offset 0x18: add 2 = FM Broadcast and 3 = AM.
6. 7.3.3, offset 0x27: an unset override is not always `00 16 00`.
7. 7.3.1: the band limits are packed decimal in MHz, low byte first. The spec gives no encoding.
8. 7.3.3, offset 0x2E: in a VFO the CPS keeps only the low byte.

All of this is shown for files saved by the CPS version named in the plan. No radio was read, so what a radio's memory holds after a write from this CPS was not tested.
