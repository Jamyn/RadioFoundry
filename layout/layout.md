# Layout of `.g77` files

Printed by `analyse.py` from 4271 samples. Positions count from 0, bit 0 is the lowest bit. Offsets count from the start of a record.

File size: 131072 bytes, in every sample.

| Bytes | |
|---|---|
| Differ between samples | 58829 |
| of these: every changing bit belongs to a field or a mark | 54688 |
| of these: some or all changing bits are unknown | 4141 |
| Never differ, outside the records | 28237 |
| Never differ, inside the records | 44002 |
| Never differ, but belong to a field of a window (its row names the bits) | 4 |

Grades: Partly shown 32, Shown 94, Unknown 18. The marks of used records and the entries of the Unknown list count as fields here.

## Channels.csv

1024 records of 56 bytes. Places found in A/A3-full.

| Records | Position of the first |
|---|---|
| 1-128 | 14224 (0x03790) |
| 129-256 | 45504 (0x0b1c0) |
| 257-384 | 52688 (0x0cdd0) |
| 385-512 | 59872 (0x0e9e0) |
| 513-640 | 67056 (0x105f0) |
| 641-768 | 74240 (0x12200) |
| 769-896 | 81424 (0x13e10) |
| 897-1024 | 88608 (0x15a20) |

In use: one bit per record, 1 = used, lowest bit first. records from 1: byte 14208 (0x03780) bit 0; records from 129: byte 45488 (0x0b1b0) bit 0; records from 257: byte 52672 (0x0cdc0) bit 0; records from 385: byte 59856 (0x0e9d0) bit 0; records from 513: byte 67040 (0x105e0) bit 0; records from 641: byte 74224 (0x121f0) bit 0; records from 769: byte 81408 (0x13e00) bit 0; records from 897: byte 88592 (0x15a10) bit 0. Grade: Shown.

| Field | Offset | Size | Encoding and values | Grade | Shown by |
|---|---|---|---|---|---|
| Channel Name | 0 | 16 | text, 16 characters, ends at 0xff; the export shows 0x2c as '.'; code page gb2312 (also fit: utf-8, euc_jp, gbk, gb18030, big5, cp950, euc_kr, cp949). The CSV has a tab in front when the text is a number | Partly shown: characters outside ASCII: only a few were tried, and the CPS changes most of them | all rows. Fits all 23058 rows of 493 exports |
| Channel Type | 24 | 2 bit | bits 0x03: 0=Analogue, 1=Digital, 2=Analogue, 3=Analogue | Shown | Analogue: B-A/B-1-A-f record 1; Digital: A/A2-1 record 1; Analogue: B-F/B-1-F-f record 1; Analogue: B-M/B-1-M-f record 1. Fits all 23058 rows of 493 exports |
| Rx Frequency | 16 | 4 | packed decimal, little end first; #: 8000000..56400000 x 1/100000. The CSV has a tab in front always | Shown | B-A/B-1-A-f rows 3-124; B-A/B-1-A-r rows 516-637; B-D/B-1-D-f rows 3-124; B-D/B-1-D-r rows 516-637; and 4 more samples. Fits all 23058 rows of 493 exports |
| Tx Frequency | 20 | 4 | packed decimal, little end first; #: 8000000..56400000 x 1/100000. The CSV has a tab in front always | Shown | B-A/B-1-A-f rows 126-247; B-A/B-1-A-r rows 393-514; B-D/B-1-D-f rows 126-247; B-D/B-1-D-r rows 393-514; and 4 more samples. Fits all 23058 rows of 493 exports |
| Bandwidth (kHz) | 51 | 1 bit | bits 0x02: 0=12.5, 2=25. Blank in the CSV when Channel Type is Digital | Shown | B-A/B-1-A-f rows 249; B-A/B-1-A-r rows 391; B-F/B-1-F-f rows 249; B-F/B-1-F-r rows 391; and 5 more samples. Fits all 23058 rows of 493 exports |
| Colour Code | 44 | 1 | integer, one byte; #: 0..15. Blank in the CSV when Channel Type is Analogue | Shown | B-D/B-1-D-f rows 252, 254-267; B-D/B-1-D-r rows 373-386, 388. Fits all 23058 rows of 493 exports |
| Timeslot | 49 | 1 bit | bits 0x40: 0=1, 64=2. Blank in the CSV when Channel Type is Analogue | Shown | B-D/B-1-D-f rows 251; B-D/B-1-D-r rows 389. Fits all 23058 rows of 493 exports |
| Contact | 46 | 2 | integer, little end first; 0x0=None; record number in Contacts.csv: 1..1024. Blank in the CSV when Channel Type is Analogue | Shown | B-D/B-1-D-f rows 268-270; B-D/B-1-D-r rows 370-372. Fits all 23058 rows of 493 exports |
| TG List | 43 | 1 | integer, one byte; 0x0=None; record number in TG_Lists.csv: 1..76. Blank in the CSV when Channel Type is Analogue | Shown | B-D/B-1-D-f rows 271-273; B-D/B-1-D-r rows 367-369. Fits all 23058 rows of 493 exports |
| DMR ID | 39 | 3 | integer, big end first; #: 1..16777215; None when bit +38.7 is 0. Blank in the CSV when Channel Type is Analogue | Shown | B-D/B-1-D-f rows 282-315; B-D/B-1-D-r rows 325-358. Fits all 23058 rows of 493 exports |
| TS1_TA_Tx | 48 | 2 bit | bits 0x03: 0=Off, 1=APRS, 2=Text, 3=APRS+Text. Blank in the CSV when Channel Type is Analogue | Shown | B-D/B-1-D-f rows 320, 324, 328; B-D/B-1-D-r rows 312, 316, 320. Fits all 23058 rows of 493 exports |
| TS2_TA_Tx ID | 48 | 2 bit | bits 0x0c: 0=Off, 4=APRS, 8=Text, 12=APRS+Text. Blank in the CSV when Channel Type is Analogue | Shown | B-D/B-1-D-f rows 317-319; B-D/B-1-D-r rows 321-323. Fits all 23058 rows of 493 exports |
| RX Tone | 32 | 2 | packed decimal, little end first, 2 top bits apart; 0xffff=None; D#N: 23..754 (top bits 2); D#I: 23..754 (top bits 3); #: 670..2541 x 1/10 (top bits 0). Blank in the CSV when Channel Type is Digital | Shown | B-A/B6-1-A-f rows 3-218; B-A/B6-1-A-r rows 219-434; B-F/B6-1-F-f rows 3-218; B-F/B6-1-F-r rows 219-434; and 2 more samples. Fits all 23058 rows of 493 exports |
| TX Tone | 34 | 2 | packed decimal, little end first, 2 top bits apart; 0xffff=None; #: 670..2541 x 1/10 (top bits 0); D#N: 23..754 (top bits 2); D#I: 23..754 (top bits 3). Blank in the CSV when Channel Type is Digital | Shown | B-A/B6-1-A-f rows 220-435; B-A/B6-1-A-r rows 2-217; B-F/B6-1-F-f rows 220-435; B-F/B6-1-F-r rows 2-217; and 2 more samples. Fits all 23058 rows of 493 exports |
| Squelch | 55 | 5 bit | bits 0x1f: 0=Disabled, 1=Open, 2=5%, 3=10%, 4=15%, 5=20%, 6=25%, 7=30%, 8=35%, 9=40%, 10=45%, 11=50%, 12=55%, 13=60%, 14=65%, 15=70%, 16=75%, 17=80%, 18=85%, 19=90%, 20=95%, 21=Closed. Blank in the CSV when Channel Type is Digital | Shown | B-A/B-1-A-f rows 333-353; B-A/B-1-A-r rows 287-307; B-F/B-1-F-f rows 333-353; B-F/B-1-F-r rows 287-307; and 5 more samples. Fits all 23058 rows of 493 exports |
| Power | 25 | 4 bit | bits 0x0f: 0=Master, 1=P1, 2=P2, 3=P3, 4=P4, 5=P5, 6=P6, 7=P7, 8=P8, 9=P9, 10=-W+ | Shown | B-A/B-1-A-f rows 355-364; B-A/B-1-A-r rows 276-285; B-D/B-1-D-f rows 355-364; B-D/B-1-D-r rows 276-285; and 7 more samples. Fits all 23058 rows of 493 exports |
| Rx Only | 51 | 1 bit | bits 0x04: 0=No, 4=Yes | Shown | B-A/B-1-A-f rows 399; B-A/B-1-A-r rows 241; B-D/B-1-D-f rows 399; B-D/B-1-D-r rows 241; and 7 more samples. Fits all 23058 rows of 493 exports |
| Zone Skip | 51 | 1 bit | bits 0x20: 0=No, 32=Yes | Shown | B-A/B-1-A-f rows 400; B-A/B-1-A-r rows 240; B-D/B-1-D-f rows 400; B-D/B-1-D-r rows 240; and 7 more samples. Fits all 23058 rows of 493 exports |
| All Skip | 51 | 1 bit | bits 0x10: 0=No, 16=Yes | Shown | B-A/B-1-A-f rows 401; B-A/B-1-A-r rows 239; B-D/B-1-D-f rows 401; B-D/B-1-D-r rows 239; and 7 more samples. Fits all 23058 rows of 493 exports |
| TOT | 27 | 1 | integer, one byte; #: 0..33 x 15 | Shown | B-A/B-1-A-f rows 366-398; B-A/B-1-A-r rows 242-274; B-D/B-1-D-f rows 366-398; B-D/B-1-D-r rows 242-274; and 4 more samples. Fits all 23058 rows of 493 exports |
| VOX | 51 | 1 bit | bits 0x40: 0=Off, 64=On | Shown | B-A/B-1-A-f rows 402; B-A/B-1-A-r rows 238; B-D/B-1-D-f rows 402; B-D/B-1-D-r rows 238; and 7 more samples. Fits all 23058 rows of 493 exports |
| No Beep | 38 | 1 bit | bits 0x40: 0=No, 64=Yes | Shown | B-A/B-1-A-f rows 403; B-A/B-1-A-r rows 237; B-D/B-1-D-f rows 403; B-D/B-1-D-r rows 237; and 7 more samples. Fits all 23058 rows of 493 exports |
| No Eco | 38 | 1 bit | bits 0x20: 0=No, 32=Yes | Shown | B-A/B-1-A-f rows 404; B-A/B-1-A-r rows 236; B-D/B-1-D-f rows 404; B-D/B-1-D-r rows 236; and 7 more samples. Fits all 23058 rows of 493 exports |
| APRS | 45 | 1 | integer, one byte; 0x0=None; record number in APRS.csv: 1..8 | Shown | B-A/B-1-A-f rows 274-281; B-A/B-1-A-r rows 359-366; B-D/B-1-D-f rows 274-281; B-D/B-1-D-r rows 359-366; and 4 more samples. Fits all 23058 rows of 493 exports |
| Latitude | 26 | 22 bit | sum of bits (byte.bit=weight) +26.0=1; +26.1=2; +26.2=4; +26.3=8; +26.4=16; +26.5=32; +26.6=64; +26.7=128; +28.0=256; +28.1=512; +28.2=1024; +28.3=2048; +28.4=4096; +28.5=8192; +28.7=10000; +29.0=20000; +29.1=40000; +29.2=80000; +29.3=160000; +29.4=320000; +29.5=640000; unit 1/10000, up to 900001 seen; sign +29.7 | Shown | B-A/B-1-A-f rows 428-473, 483-532; B-A/B-1-A-r rows 108-157, 167-212; B-D/B-1-D-f rows 428-473, 483-532; B-D/B-1-D-r rows 108-157, 167-212; and 4 more samples. Fits all 23058 rows of 493 exports |
| Longitude | 30 | 23 bit | sum of bits (byte.bit=weight) +30.0=1; +30.1=2; +30.2=4; +30.3=8; +30.4=16; +30.5=32; +30.6=64; +30.7=128; +31.0=256; +31.1=512; +31.2=1024; +31.3=2048; +31.4=4096; +31.5=8192; +31.7=10000; +36.0=20000; +36.1=40000; +36.2=80000; +36.3=160000; +36.4=320000; +36.5=640000; +36.6=1280000; unit 1/10000, up to 1800001 seen; sign +36.7 | Shown | B-A/B-1-A-f rows 534-579, 589-638; B-A/B-1-A-r rows 2-51, 61-106; B-D/B-1-D-f rows 534-579, 589-638; B-D/B-1-D-r rows 2-51, 61-106; and 4 more samples. Fits all 23058 rows of 493 exports |
| Use Location | 38 | 1 bit | bits 0x08: 0=No, 8=Yes | Shown | B-A/B-1-A-f rows 405; B-A/B-1-A-r rows 235; B-D/B-1-D-f rows 405; B-D/B-1-D-r rows 235; and 7 more samples. Fits all 23058 rows of 493 exports |
| Mode (only in the window) | 24 | 2 bit | bits 0x03: 0=Analog, 1=Digital, 2=FM Broadcast, 3=AM | Shown | Analog: B-A/B-1-A-f record 1; Digital: A/A2-1 record 1; FM Broadcast: B-F/B-1-F-f record 1; AM: B-M/B-1-M-f record 1. Fits all 23058 rows of 493 exports |
| Force DMO (only in the window) | 38 | 1 bit | bits 0x04: 0=off, 4=on | Partly shown: tried in one record only (B-D/B11-D-off, B-D/B11-D-off-again, B-D/B11-D-on) | B-D/B11-D-off, B-D/B11-D-off-again, B-D/B11-D-on |

## Contacts.csv

1024 records of 24 bytes. Places found in A/A3-full.

| Records | Position of the first |
|---|---|
| 1-1024 | 95776 (0x17620) |

In use: the byte at 95776 (0x17620) + 24 x (record - 1) is not 0xff. Grade: Shown.

| Field | Offset | Size | Encoding and values | Grade | Shown by |
|---|---|---|---|---|---|
| Contact Name | 0 | 16 | text, 16 characters, ends at 0xff; the export shows 0x2c as '.'; code page latin-1 (also fit: cp1250, cp1252). The CSV has a tab in front when the text is a number | Partly shown: characters outside ASCII: only a few were tried, and the CPS changes most of them | all rows. Fits all 36345 rows of 493 exports |
| ID | 16 | 4 | packed decimal, big end first; #: 1..99999999 | Partly shown: digit 8 from the right: bit(s) 1, 2 never changed | D/D1-1-f rows 2-26, 28-35; D/D1-1-r rows 17-24, 26-50. Fits all 36345 rows of 493 exports |
| ID Type | 20 | 2 bit | bits 0x03: 0=Group, 1=Private, 2=AllCall | Shown | D/D1-1-f rows 37-38, 45, 48; D/D1-1-r rows 4, 7, 14-15. Fits all 36345 rows of 493 exports |
| TS Override | 23 | 2 bit | bits 0x03: 0=1, 1=Disabled, 2=2 | Shown | D/D1-1-f rows 40-41, 43-44; D/D1-1-r rows 8-9, 11-12. Fits all 36345 rows of 493 exports |

## TG_Lists.csv

76 records of 80 bytes. Places found in A/A3-full.

| Records | Position of the first |
|---|---|
| 1-76 | 120480 (0x1d6a0) |

In use: the byte at 120352 (0x1d620) + 1 x (record - 1) is not 0x00. Members = 1 * mark -1 (0-32 seen). Grade: Shown.

| Field | Offset | Size | Encoding and values | Grade | Shown by |
|---|---|---|---|---|---|
| TG List Name | 0 | 16 | text, 16 characters, ends at 0x00 or 0xff; the export shows 0x2c as '.'; code page latin-1 (also fit: cp1250, cp1252). The CSV has a tab in front when the text is a number | Partly shown: characters outside ASCII: only a few were tried, and the CPS changes most of them | all rows. Fits all 4674 rows of 493 exports |
| Contact1-32 | 16 | 32 x 2 | 32 numbers of 2 bytes (little), record numbers in Contacts.csv, 0 = none | Shown | all rows. Fits all 4674 rows of 493 exports |

## Zones.csv

68 records of 176 bytes. Places found in A/A3-full.

| Records | Position of the first |
|---|---|
| 1-68 | 32816 (0x08030) |

In use: one bit per record, 1 = used, lowest bit first. records from 1: byte 32784 (0x08010) bit 0. Grade: Partly shown. Gap: record(s) 1 in use in every sample with an export.

| Field | Offset | Size | Encoding and values | Grade | Shown by |
|---|---|---|---|---|---|
| Zone Name | 0 | 16 | text, 16 characters, ends at 0xff; the export shows 0x2c as '.'; code page latin-1 (also fit: cp1250, cp1252). The CSV has a tab in front when the text is a number | Partly shown: characters outside ASCII: only a few were tried, and the CPS changes most of them | all rows. Fits all 2329 rows of 493 exports |
| Channel1-80 | 16 | 80 x 2 | 80 numbers of 2 bytes (little), record numbers in Channels.csv, 0 = none | Shown | all rows. Fits all 2329 rows of 493 exports |

## DTMF.csv

63 records of 32 bytes. Places found in A/A3-full.

| Records | Position of the first |
|---|---|
| 1-63 | 12168 (0x02f88) |

In use: the byte at 12168 (0x02f88) + 32 x (record - 1) is not 0xff. Grade: Shown.

| Field | Offset | Size | Encoding and values | Grade | Shown by |
|---|---|---|---|---|---|
| Contact Name | 0 | 16 | text, 16 characters, ends at 0xff; the export shows 0x2c as '.'; code page latin-1 (also fit: cp1250, cp1252). The CSV has a tab in front when the text is a number | Partly shown: characters outside ASCII: only a few were tried, and the CPS changes most of them | all rows. Fits all 2062 rows of 493 exports |
| Code | 16 | 16 | text, 16 characters, ends at 0xff; 0=0 1=1 2=2 3=3 4=4 5=5 6=6 7=7 8=8 9=9 10=A 11=B 12=C 13=D 14=* 15=#. The CSV has a tab in front when the text is a number | Shown | D/D4-1-f rows 1-31, 37; D/D4-1-r rows 1, 7-37. Fits all 2062 rows of 493 exports |

## APRS.csv

8 records of 64 bytes. Places found in A/A3-full.

| Records | Position of the first |
|---|---|
| 1-8 | 5512 (0x01588) |

In use: the byte at 5512 (0x01588) + 64 x (record - 1) is not 0xff. Grade: Shown.

| Field | Offset | Size | Encoding and values | Grade | Shown by |
|---|---|---|---|---|---|
| APRS config Name | 0 | 8 | text, 8 characters, ends at 0xff; code page gb2312 (also fit: gbk, gb18030), 0x80=€ | Partly shown: characters outside ASCII: only a few were tried, and the CPS changes most of them | all rows. Fits all 3335 rows of 493 exports |
| SSID | 8 | 1 | integer, one byte; #: 0..15 | Shown | D5-1/D5-022-f rows 2-7; D5-1/D5-141-r rows 2-3, 5-7; D5-2/D5-023-f rows 3-7; D5-2/D5-142-r rows 2-5; and 3 more samples. Fits all 3335 rows of 493 exports |
| Via1 | 15 | 6 | text, 6 characters, ends at 0x00; code page gb2312 (also fit: gbk, gb18030), 0x80=€ | Partly shown: characters outside ASCII: only a few were tried, and the CPS changes most of them | D5-1/D5-025-f rows 1-4, 8; D5-1/D5-028-f rows 2-7; D5-1/D5-031-f rows 2-7; D5-1/D5-034-f rows 2-7; and 35 more samples. Fits all 3335 rows of 493 exports |
| Via2 | 22 | 6 | text, 6 characters, ends at 0x00; code page gb2312 (also fit: gbk, gb18030), 0x80=€ | Partly shown: characters outside ASCII: only a few were tried, and the CPS changes most of them | D5-1/D5-046-f rows 2-7; D5-1/D5-049-f rows 2-7; D5-1/D5-052-f rows 2-7; D5-1/D5-055-f rows 2-7; and 35 more samples. Fits all 3335 rows of 493 exports |
| Via1 SSID | 21 | 1 | integer, one byte; #: 0..15 | Shown | D5-1/D5-043-f rows 4, 6-7; D5-1/D5-120-r rows 2-6; D5-2/D5-044-f rows 2-7; D5-2/D5-118-r rows 5-7; and 3 more samples. Fits all 3335 rows of 493 exports |
| Via2 SSID | 28 | 1 | integer, one byte; #: 0..15 | Shown | D5-1/D5-064-f rows 7; D5-1/D5-067-f rows 2-4; D5-1/D5-099-r rows 2-3, 5; D5-2/D5-065-f rows 3-7; and 3 more samples. Fits all 3335 rows of 493 exports |
| Icon table | 29 | 1 bit | bits 0x01: 0=0, 1=1 | Partly shown: changed in one record only; 1 in one record only | D5-1/D5-067-f rows 6; D5-1/D5-096-r rows 6. Fits all 3335 rows of 493 exports |
| Icon | 30 | 1 | integer, one byte; #: 0..93 | Shown | D5-1/D5-067-f rows 7; D5-1/D5-070-f rows 2-3, 5-7; D5-1/D5-073-f rows 2-7; D5-1/D5-076-f rows 2-7; and 29 more samples. Fits all 3335 rows of 493 exports |
| Comment text | 31 | 24 | text, 24 characters, ends at 0x00; code page gb2312 (also fit: gbk, gb18030), 0x80=€ | Partly shown: characters outside ASCII: only a few were tried, and the CPS changes most of them | D5-1/D5-060-r rows 2-7; D5-1/D5-063-r rows 2-7; D5-1/D5-066-r rows 2-7; D5-1/D5-069-r rows 2-7; and 41 more samples. Fits all 3335 rows of 493 exports |
| Ambiguity | 61 | 3 bit | sum of bits (byte.bit=weight) +61.5=1; +61.6=2; +61.7=4; unit 1, up to 7 seen | Shown | D5-1/D5-057-r rows 7; D5-1/D5-106-f rows 2-5; D5-2/D5-058-r rows 2-7; D5-3/D5-105-f rows 5-7. Fits all 3335 rows of 493 exports |
| Use position | 61 | 1 bit | bits 0x02: 0=False, 2=True | Partly shown: changed in one record only; True in one record only | D5-1/D5-057-r rows 6; D5-1/D5-106-f rows 6. Fits all 3335 rows of 493 exports |
| Latitude | 9 | 22 bit | sum of bits (byte.bit=weight) +9.0=1; +9.1=2; +9.2=4; +9.3=8; +9.4=16; +9.5=32; +9.6=64; +9.7=128; +10.0=256; +10.1=512; +10.2=1024; +10.3=2048; +10.4=4096; +10.5=8192; +10.7=10000; +11.0=20000; +11.1=40000; +11.2=80000; +11.3=160000; +11.4=320000; +11.5=640000; unit 1/10000, up to 900000 seen; sign +11.7 | Shown | D5-1/D5-039-r rows 7; D5-1/D5-042-r rows 2-7; D5-1/D5-045-r rows 2-7; D5-1/D5-048-r rows 2; and 32 more samples. Fits all 3335 rows of 493 exports |
| Longitude | 12 | 23 bit | sum of bits (byte.bit=weight) +12.0=1; +12.1=2; +12.2=4; +12.3=8; +12.4=16; +12.5=32; +12.6=64; +12.7=128; +13.0=256; +13.1=512; +13.2=1024; +13.3=2048; +13.4=4096; +13.5=8192; +13.7=10000; +14.0=20000; +14.1=40000; +14.2=80000; +14.3=160000; +14.4=320000; +14.5=640000; +14.6=1280000; unit 1/10000, up to 1800000 seen; sign +14.7 | Shown | D5-1/D5-024-r rows 2-7; D5-1/D5-027-r rows 2-7; D5-1/D5-030-r rows 2-4; D5-1/D5-033-r rows 2-7; and 31 more samples. Fits all 3335 rows of 493 exports |
| TX Frequency | 55 | 4 | integer, little end first; 0x0=blank; #: 8000000..56400000 x 1/100000 | Shown | D5-1/D5-003-r rows 2-7; D5-1/D5-006-r rows 2-7; D5-1/D5-009-r rows 2-7; D5-1/D5-012-r rows 2-7; and 40 more samples. Fits all 3335 rows of 493 exports |
| Transmit QSY | 61 | 1 bit | bits 0x04: 0=False, 4=True | Shown | False: A/A3-full record 1; True: D5-1/D5-163-f record 4. Fits all 3335 rows of 493 exports |
| Baud rate setting | 61 | 1 bit | bits 0x01: 0=0, 1=1 | Shown | D5-1/D5-163-f rows 2; D5-2/D5-001-r rows 4. Fits all 3335 rows of 493 exports |
| Beaconing Silently (only in the window) | 61 | 1 bit | bits 0x08: 0=off, 8=on | Partly shown: tried in one record only (E/E6-1-on, E/E6-2-off, E/E6-3-on, E/E6-4-off, E/E6-5-on, E/E6-6-off) | E/E6-1-on, E/E6-2-off, E/E6-3-on, E/E6-4-off, E/E6-5-on, E/E6-6-off |

## Windows

| Window | Field | Position | Size | Encoding and values | Grade | Shown by |
|---|---|---|---|---|---|---|
| DMR ID and callsign | DMR ID | 232 (0x000e8) | 4 | packed decimal, big end first; #: 1..99999999 | Partly shown: digit 8 from the right: bit(s) 1, 2 never changed | E/E1-0001 ... E/E1-0033 (31 files). Fits all 41 files of the series |
| DMR ID and callsign | Callsign | 224 (0x000e0) | 8 | text, 8 characters, ends at 0xff | Partly shown: characters tried: 037DGSTX | E/E1-0034 ... E/E1-0041 (8 files). Fits all 41 files of the series |
| Boot screen | Display mode | 29976 (0x07518) | 1 bit | bits 0x01: 0=Picture, 1=Text | Shown | E/E2-0001. Fits all 48 files of the series |
| Boot screen | Line 1 | 30016 (0x07540) | 16 | text, 16 characters, ends at 0xff | Partly shown: characters tried: ABCDEFGHIJKLMNOPRadioty | E/E2-0002 ... E/E2-0022 (21 files). Fits all 48 files of the series |
| Boot screen | Line 2 | 30032 (0x07550) | 16 | text, 16 characters, ends at 0xff | Partly shown: characters tried: -7ABCDEFGHIJKLMNOP | E/E2-0023 ... E/E2-0043 (21 files). Fits all 48 files of the series |
| Boot screen | Power On Password Enable | 29977 (0x07519) | 1 bit | bits 0x01: 0=off, 1=on | Shown | E/E2-0044. Fits all 48 files of the series |
| Boot screen | Power On Password | 29980 (0x0751c) | 3 | packed decimal, big end first; #: 0..999999 | Partly shown: digit 2 from the right: bit(s) 1 never changed; digit 3 from the right: bit(s) 1 never changed; digit 4 from the right: bit(s) 2 never changed; digit 5 from the right: bit(s) 2 never changed; digit 6 from the right: bit(s) 1, 2 never changed | E/E2p-0001, E/E2p-0002, E/E2p-0003. Fits all 4 files of the series |
| Band limits | VHF band limits [MHz] | 132 (0x00084) | 2 | packed decimal, little end first; #: 136..144 | Partly shown: digit 1 from the right: bit(s) 0 never changed; digit 3 from the right: bit(s) 0 never changed | E/E3-0001, E/E3-0002. Fits all 12 files of the series |
| Band limits | VHF band limits [MHz] (2) | 134 (0x00086) | 2 | packed decimal, little end first; #: 148..174. Fits too, but uses a byte of another field: bcd, big end first, 2 byte(s) from 133 | Partly shown: digit 1 from the right: bit(s) 0, 1 never changed; digit 2 from the right: bit(s) 2 never changed; digit 3 from the right: bit(s) 0 never changed | E/E3-0003, E/E3-0004. Fits all 12 files of the series |
| Band limits | UHF band limits [MHz] | 128 (0x00080) | 2 | packed decimal, little end first; #: 400..430 | Partly shown: digit 3 from the right: bit(s) 2 never changed | E/E3-0005, E/E3-0006. Fits all 12 files of the series |
| Band limits | UHF band limits [MHz] (2) | 130 (0x00082) | 2 | packed decimal, little end first; #: 440..470. Fits too, but uses a byte of another field: bcd, big end first, 2 byte(s) from 129 | Partly shown: digit 2 from the right: bit(s) 2 never changed; digit 3 from the right: bit(s) 2 never changed | E/E3-0007, E/E3-0008. Fits all 12 files of the series |
| DTMF Settings | First Digit Delay [ms] | 5234 (0x01472) | 1 | integer, one byte; #: 1..10 x 100 | Partly shown: 4 of the 10 values between the lowest and the highest were tried | E/E4-0001, E/E4-0002, E/E4-0003. Fits all 20 files of the series |
| DTMF Settings | First Digit Duration [ms] | 5235 (0x01473) | 1 | integer, one byte; #: 0..10 x 100 | Partly shown: the number: bit(s) 2 never changed; 4 of the 11 values between the lowest and the highest were tried | E/E4-0004, E/E4-0005, E/E4-0006. Fits all 20 files of the series |
| DTMF Settings | *# Duration [ms] | 5236 (0x01474) | 1 | integer, one byte; #: 0..10 x 100 | Partly shown: the number: bit(s) 2 never changed; 4 of the 11 values between the lowest and the highest were tried | E/E4-0007, E/E4-0008, E/E4-0009. Fits all 20 files of the series |
| DTMF Settings | DTMF Tail [ms] | 5238 (0x01476) | 1 | integer, one byte; #: 0..10 x 100 | Partly shown: 4 of the 11 values between the lowest and the highest were tried | E/E4-0010, E/E4-0011, E/E4-0012. Fits all 20 files of the series |
| DTMF Settings | DTMF Rate | 5237 (0x01475) | 1 | integer, one byte; #: 1..10 | Partly shown: 4 of the 10 values between the lowest and the highest were tried | E/E4-0013, E/E4-0014, E/E4-0015. Fits all 20 files of the series |
| VFO A | Rx Freq [MHz] | 30112 (0x075a0) | 4 | packed decimal, little end first; #: 8000000..56400000 x 1/100000 | Shown | E5-A-A1/E5-A-A1-0001 ... E5-A-M/E5-A-M-0122 (488 files). Fits all 1352 files of the series |
| VFO A | Tx Freq [MHz] | 30116 (0x075a4) | 4 | packed decimal, little end first; #: 8000000..56400000 x 1/100000 | Shown | E5-A-A1/E5-A-A1-0123 ... E5-A-M/E5-A-M-0244 (488 files). Fits all 1352 files of the series |
| VFO A | Offset Step | 30150 (0x075c6) | 3 bit | bits 0x70: 0=2.5, 16=5, 32=6.25, 48=10, 64=12.5, 80=25, 96=30, 112=50 | Shown | E5-A-A1/E5-A-A1-0245 ... E5-A-M/E5-A-M-0252 (32 files). Fits all 1352 files of the series |
| VFO A | TOT [s] | 30123 (0x075ab) | 6 bit | bits 0x3f: 0=∞, 1=15, 2=30, 3=45, 4=60, 5=75, 6=90, 7=105, 8=120, 9=135, 10=150, 11=165, 12=180, 13=195, 14=210, 15=225, 16=240, 17=255, 18=270, 19=285, 20=300, 21=315, 22=330, 23=345, 24=360, 25=375, 26=390, 27=405, 28=420, 29=435, 30=450, 31=465, 32=480, 33=495 | Shown | E5-A-A1/E5-A-A1-0253 ... E5-A-M/E5-A-M-0285 (132 files). Fits all 1352 files of the series |
| VFO A | APRS | 30141 (0x075bd) | 1 | integer, one byte; 0x0=None; record number in APRS.csv: 1..8. Also fits: bcd, little end first, 1 byte(s) from 30141 | Shown | E5-A-A1/E5-A-A1-0286 ... E5-A-M/E5-A-M-0294 (36 files). Fits all 1352 files of the series |
| VFO A | Scan: Zone skip | 30147 (0x075c3) | 1 bit | bits 0x20: 0=off, 32=on | Shown | E5-A-A1/E5-A-A1-0295 ... E5-A-M/E5-A-M-0295 (4 files). Fits all 1352 files of the series |
| VFO A | Scan: All skip | 30147 (0x075c3) | 1 bit | bits 0x10: 0=off, 16=on | Shown | E5-A-A1/E5-A-A1-0296 ... E5-A-M/E5-A-M-0296 (4 files). Fits all 1352 files of the series |
| VFO A | Vox | 30147 (0x075c3) | 1 bit | bits 0x40: 0=off, 64=on | Shown | E5-A-A1/E5-A-A1-0297 ... E5-A-M/E5-A-M-0297 (4 files). Fits all 1352 files of the series |
| VFO A | Rx Only | 30147 (0x075c3) | 1 bit | bits 0x04: 0=off, 4=on | Shown | E5-A-A1/E5-A-A1-0298 ... E5-A-M/E5-A-M-0298 (4 files). Fits all 1352 files of the series |
| VFO A | No Beep | 30134 (0x075b6) | 1 bit | bits 0x40: 0=off, 64=on | Shown | E5-A-A1/E5-A-A1-0299 ... E5-A-M/E5-A-M-0299 (4 files). Fits all 1352 files of the series |
| VFO A | No Eco | 30134 (0x075b6) | 1 bit | bits 0x20: 0=off, 32=on | Shown | E5-A-A1/E5-A-A1-0300 ... E5-A-M/E5-A-M-0300 (4 files). Fits all 1352 files of the series |
| VFO A | Bandwidth [KHz] | 30147 (0x075c3) | 1 bit | bits 0x02: 0=12.5, 2=25. Offered in mode Analog only | Shown | E5-A-A1/E5-A-A1-0301, E5-A-A1/E5-A-A1-0302. Fits all 337 files of the series |
| VFO A | OpenGD77 Squelch Level | 30151 (0x075c7) | 5 bit | bits 0x1f: 0=Master, 1=Open, 2=5%, 3=10%, 4=15%, 5=20%, 6=25%, 7=30%, 8=35%, 9=40%, 10=45%, 11=50%, 12=55%, 13=60%, 14=65%, 15=70%, 16=75%, 17=80%, 18=85%, 19=90%, 20=95%, 21=Closed. Offered in mode Analog only | Shown | E5-A-A1/E5-A-A1-0303 ... E5-A-A1/E5-A-A1-0324 (22 files). Fits all 337 files of the series |
| VFO A | Tx Tone [Hz] | 30130 (0x075b2) | 2 | packed decimal, little end first, 2 top bits apart; 0xffff=None; #: 670..2541 x 1/10 (top bits 0); D#N: 23..754 (top bits 2); D#I: 23..754 (top bits 3). Offered in mode Analog only | Shown | E5-A-A2/E5-A-A2-0001 ... E5-A-A2/E5-A-A2-0217 (217 files). Fits all 218 files of the series |
| VFO A | Rx Tone [Hz] | 30128 (0x075b0) | 2 | packed decimal, little end first, 2 top bits apart; 0xffff=None; #: 670..2541 x 1/10 (top bits 0); D#N: 23..754 (top bits 2); D#I: 23..754 (top bits 3). Offered in mode Analog only | Shown | E5-A-A3/E5-A-A3-0001 ... E5-A-A3/E5-A-A3-0217 (217 files). Fits all 218 files of the series |
| VFO A | TG List | 30139 (0x075bb) | 1 | integer, one byte; 0x0=None; record number in TG_Lists.csv: 1..76. Offered in mode Digital only | Partly shown: the number: bit(s) 4, 5 never changed | E5-A-D/E5-A-D-0301 ... E5-A-D/E5-A-D-0304 (4 files). Fits all 393 files of the series |
| VFO A | Color Code | 30140 (0x075bc) | 1 | integer, one byte; #: 0..15. Offered in mode Digital only | Shown | E5-A-D/E5-A-D-0305 ... E5-A-D/E5-A-D-0319 (15 files). Fits all 393 files of the series |
| VFO A | Contact | 30142 (0x075be) | 1 | integer, one byte; 0x0=N/A; record number in Contacts.csv: 1..255. a choice above 255 is stored without its higher bits. Offered in mode Digital only | Shown | E5-A-D/E5-A-D-0320 ... E5-A-D/E5-A-D-0329 (10 files). Fits all 393 files of the series |
| VFO A | Repeater Slot | 30145 (0x075c1) | 1 bit | bits 0x40: 0=1, 64=2. Offered in mode Digital only | Shown | E5-A-D/E5-A-D-0330, E5-A-D/E5-A-D-0331. Fits all 393 files of the series |
| VFO A | TS1 Talker Alias Tx | 30144 (0x075c0) | 2 bit | bits 0x03: 0=Off, 1=APRS, 2=Text, 3=APRS & Text. Offered in mode Digital only | Shown | E5-A-D/E5-A-D-0332 ... E5-A-D/E5-A-D-0335 (4 files). Fits all 393 files of the series |
| VFO A | TS2 Talker Alias Tx | 30144 (0x075c0) | 2 bit | bits 0x0c: 0=Off, 4=APRS, 8=Text, 12=APRS & Text. Offered in mode Digital only | Shown | E5-A-D/E5-A-D-0336 ... E5-A-D/E5-A-D-0339 (4 files). Fits all 393 files of the series |
| VFO A | Force DMO | 30134 (0x075b6) | 1 bit | bits 0x04: 0=off, 4=on. Offered in mode Digital only | Shown | E5-A-D/E5-A-D-0340. Fits all 393 files of the series |
| VFO A | Override master DMR ID | 30135 (0x075b7) | 3 | integer, big end first; #: 1..16777215; blank when bit 30134.7 is 0. Offered in mode Digital only | Shown | E5-A-D/E5-A-D-0341 ... E5-A-D/E5-A-D-0374 (34 files). Fits all 393 files of the series |
| VFO B | Rx Freq [MHz] | 30168 (0x075d8) | 4 | packed decimal, little end first; #: 8000000..56400000 x 1/100000 | Shown | E5-B-A1/E5-B-A1-0001 ... E5-B-M/E5-B-M-0122 (488 files). Fits all 1352 files of the series |
| VFO B | Tx Freq [MHz] | 30172 (0x075dc) | 4 | packed decimal, little end first; #: 8000000..56400000 x 1/100000 | Shown | E5-B-A1/E5-B-A1-0123 ... E5-B-M/E5-B-M-0244 (488 files). Fits all 1352 files of the series |
| VFO B | Offset Step | 30206 (0x075fe) | 3 bit | bits 0x70: 0=2.5, 16=5, 32=6.25, 48=10, 64=12.5, 80=25, 96=30, 112=50 | Shown | E5-B-A1/E5-B-A1-0245 ... E5-B-M/E5-B-M-0252 (32 files). Fits all 1352 files of the series |
| VFO B | TOT [s] | 30179 (0x075e3) | 6 bit | bits 0x3f: 0=∞, 1=15, 2=30, 3=45, 4=60, 5=75, 6=90, 7=105, 8=120, 9=135, 10=150, 11=165, 12=180, 13=195, 14=210, 15=225, 16=240, 17=255, 18=270, 19=285, 20=300, 21=315, 22=330, 23=345, 24=360, 25=375, 26=390, 27=405, 28=420, 29=435, 30=450, 31=465, 32=480, 33=495 | Shown | E5-B-A1/E5-B-A1-0253 ... E5-B-M/E5-B-M-0285 (132 files). Fits all 1352 files of the series |
| VFO B | APRS | 30197 (0x075f5) | 1 | integer, one byte; 0x0=None; record number in APRS.csv: 1..8. Also fits: bcd, little end first, 1 byte(s) from 30197 | Shown | E5-B-A1/E5-B-A1-0286 ... E5-B-M/E5-B-M-0294 (35 files). Fits all 1351 files of the series |
| VFO B | Scan: Zone skip | 30203 (0x075fb) | 1 bit | bits 0x20: 0=off, 32=on | Shown | E5-B-A1/E5-B-A1-0295 ... E5-B-M/E5-B-M-0295 (4 files). Fits all 1352 files of the series |
| VFO B | Scan: All skip | 30203 (0x075fb) | 1 bit | bits 0x10: 0=off, 16=on | Shown | E5-B-A1/E5-B-A1-0296 ... E5-B-M/E5-B-M-0296 (4 files). Fits all 1352 files of the series |
| VFO B | Vox | 30203 (0x075fb) | 1 bit | bits 0x40: 0=off, 64=on | Shown | E5-B-A1/E5-B-A1-0297 ... E5-B-M/E5-B-M-0297 (4 files). Fits all 1352 files of the series |
| VFO B | Rx Only | 30203 (0x075fb) | 1 bit | bits 0x04: 0=off, 4=on | Shown | E5-B-A1/E5-B-A1-0298 ... E5-B-M/E5-B-M-0298 (4 files). Fits all 1352 files of the series |
| VFO B | No Beep | 30190 (0x075ee) | 1 bit | bits 0x40: 0=off, 64=on | Shown | E5-B-A1/E5-B-A1-0299 ... E5-B-M/E5-B-M-0299 (4 files). Fits all 1352 files of the series |
| VFO B | No Eco | 30190 (0x075ee) | 1 bit | bits 0x20: 0=off, 32=on | Shown | E5-B-A1/E5-B-A1-0300 ... E5-B-M/E5-B-M-0300 (4 files). Fits all 1352 files of the series |
| VFO B | Bandwidth [KHz] | 30203 (0x075fb) | 1 bit | bits 0x02: 0=12.5, 2=25. Offered in mode Analog only | Shown | E5-B-A1/E5-B-A1-0301, E5-B-A1/E5-B-A1-0302. Fits all 337 files of the series |
| VFO B | OpenGD77 Squelch Level | 30207 (0x075ff) | 5 bit | bits 0x1f: 0=Master, 1=Open, 2=5%, 3=10%, 4=15%, 5=20%, 6=25%, 7=30%, 8=35%, 9=40%, 10=45%, 11=50%, 12=55%, 13=60%, 14=65%, 15=70%, 16=75%, 17=80%, 18=85%, 19=90%, 20=95%, 21=Closed. Offered in mode Analog only | Shown | E5-B-A1/E5-B-A1-0303 ... E5-B-A1/E5-B-A1-0324 (22 files). Fits all 337 files of the series |
| VFO B | Tx Tone [Hz] | 30186 (0x075ea) | 2 | packed decimal, little end first, 2 top bits apart; 0xffff=None; #: 670..2541 x 1/10 (top bits 0); D#N: 23..754 (top bits 2); D#I: 23..754 (top bits 3). Offered in mode Analog only | Shown | E5-B-A2/E5-B-A2-0001 ... E5-B-A2/E5-B-A2-0217 (217 files). Fits all 218 files of the series |
| VFO B | Rx Tone [Hz] | 30184 (0x075e8) | 2 | packed decimal, little end first, 2 top bits apart; 0xffff=None; #: 670..2541 x 1/10 (top bits 0); D#N: 23..754 (top bits 2); D#I: 23..754 (top bits 3). Offered in mode Analog only | Shown | E5-B-A3/E5-B-A3-0001 ... E5-B-A3/E5-B-A3-0217 (217 files). Fits all 218 files of the series |
| VFO B | TG List | 30195 (0x075f3) | 1 | integer, one byte; 0x0=None; record number in TG_Lists.csv: 1..76. Offered in mode Digital only | Partly shown: the number: bit(s) 4, 5 never changed | E5-B-D/E5-B-D-0301 ... E5-B-D/E5-B-D-0304 (4 files). Fits all 393 files of the series |
| VFO B | Color Code | 30196 (0x075f4) | 1 | integer, one byte; #: 0..15. Offered in mode Digital only | Shown | E5-B-D/E5-B-D-0305 ... E5-B-D/E5-B-D-0319 (15 files). Fits all 393 files of the series |
| VFO B | Contact | 30198 (0x075f6) | 1 | integer, one byte; 0x0=N/A; record number in Contacts.csv: 1..255. a choice above 255 is stored without its higher bits. Offered in mode Digital only | Partly shown: the window always shows 'N/A'; the position in the list that was chosen is used instead | E5-B-D/E5-B-D-0320 ... E5-B-D/E5-B-D-0329 (10 files). Fits all 393 files of the series |
| VFO B | Repeater Slot | 30201 (0x075f9) | 1 bit | bits 0x40: 0=1, 64=2. Offered in mode Digital only | Shown | E5-B-D/E5-B-D-0330, E5-B-D/E5-B-D-0331. Fits all 393 files of the series |
| VFO B | TS1 Talker Alias Tx | 30200 (0x075f8) | 2 bit | bits 0x03: 0=Off, 1=APRS, 2=Text, 3=APRS & Text. Offered in mode Digital only | Shown | E5-B-D/E5-B-D-0332 ... E5-B-D/E5-B-D-0335 (4 files). Fits all 393 files of the series |
| VFO B | TS2 Talker Alias Tx | 30200 (0x075f8) | 2 bit | bits 0x0c: 0=Off, 4=APRS, 8=Text, 12=APRS & Text. Offered in mode Digital only | Shown | E5-B-D/E5-B-D-0336 ... E5-B-D/E5-B-D-0339 (4 files). Fits all 393 files of the series |
| VFO B | Force DMO | 30190 (0x075ee) | 1 bit | bits 0x04: 0=off, 4=on. Offered in mode Digital only | Shown | E5-B-D/E5-B-D-0340. Fits all 393 files of the series |
| VFO B | Override master DMR ID | 30191 (0x075ef) | 3 | integer, big end first; #: 1..16777215; blank when bit 30190.7 is 0. Offered in mode Digital only | Shown | E5-B-D/E5-B-D-0341 ... E5-B-D/E5-B-D-0374 (34 files). Fits all 393 files of the series |
| VFO A | Mode | 30120 (0x075a8) | 2 bit | bits 0x03: 0=Analog, 1=Digital, 2=FM Broadcast, 3=AM | Shown | E5-A-A1/E5-A-A1-0001 ... E5-A-M/E5-A-M-base11 (1788 files). Fits all 1788 files of the series |
| VFO B | Mode | 30176 (0x075e0) | 2 bit | bits 0x03: 0=Analog, 1=Digital, 2=FM Broadcast, 3=AM | Shown | E5-B-A1/E5-B-A1-0001 ... E5-B-M/E5-B-M-base11 (1788 files). Fits all 1788 files of the series |

VFO A next to a channel record that starts at 30096: the same places for Rx Freq [MHz] = Rx Frequency; Tx Freq [MHz] = Tx Frequency; TOT [s] = TOT; APRS = APRS; Scan: Zone skip = Zone Skip; Scan: All skip = All Skip; Vox = VOX; Rx Only = Rx Only; No Beep = No Beep; No Eco = No Eco; Bandwidth [KHz] = Bandwidth (kHz); OpenGD77 Squelch Level = Squelch; Tx Tone [Hz] = TX Tone; Rx Tone [Hz] = RX Tone; TG List = TG List; Color Code = Colour Code; Contact = Contact; Repeater Slot = Timeslot; TS1 Talker Alias Tx = TS1_TA_Tx; TS2 Talker Alias Tx = TS2_TA_Tx ID; Force DMO = Force DMO; Override master DMR ID = DMR ID; Mode = Channel Type. No such field in a channel: Offset Step.

VFO B next to a channel record that starts at 30152: the same places for Rx Freq [MHz] = Rx Frequency; Tx Freq [MHz] = Tx Frequency; TOT [s] = TOT; APRS = APRS; Scan: Zone skip = Zone Skip; Scan: All skip = All Skip; Vox = VOX; Rx Only = Rx Only; No Beep = No Beep; No Eco = No Eco; Bandwidth [KHz] = Bandwidth (kHz); OpenGD77 Squelch Level = Squelch; Tx Tone [Hz] = TX Tone; Rx Tone [Hz] = RX Tone; TG List = TG List; Color Code = Colour Code; Contact = Contact; Repeater Slot = Timeslot; TS1 Talker Alias Tx = TS1_TA_Tx; TS2 Talker Alias Tx = TS2_TA_Tx ID; Force DMO = Force DMO; Override master DMR ID = DMR ID; Mode = Channel Type. No such field in a channel: Offset Step.


## Values that the CPS did not keep

| Field | Entered -> exported |
|---|---|
| Channels.csv: Channel Name |  -> blank (missing); ABCDEFGHIJKLMNOPQ -> ABCDEFGHIJKLMNOP (changed); ABCDEFGHIJKLMNOPQR -> ABCDEFGHIJKLMNOP (changed); ABCDEFGHIJKLMNOPQRS -> ABCDEFGHIJKLMNOP (changed); ABCDEFGHIJKLMNOPQRST -> ABCDEFGHIJKLMNOP (changed); x,y44 -> x.y44 (changed); é1 -> ? (changed); ü2 -> ? (changed); ß3 -> ? (changed); Ж4 -> 4 (changed); 中5 -> 	-5 (changed); €6 -> ? (changed) |
| Channels.csv: DMR ID | 99999999 -> 16113919 (changed) |
| Channels.csv: Latitude | 0.00001 -> 0 (dropped); 0.00002 -> 0 (dropped); 0.00003 -> 0 (dropped); 0.00004 -> 0 (dropped); 0.00005 -> 0 (dropped); 0.00006 -> 0 (dropped); 0.00007 -> 0 (dropped); 0.00008 -> 0 (dropped); 0.00009 -> 0 (dropped); 90.0001 -> 0 (dropped); -90.0001 -> 0 (dropped) |
| Channels.csv: Longitude | 0.00001 -> 0 (dropped); 0.00002 -> 0 (dropped); 0.00003 -> 0 (dropped); 0.00004 -> 0 (dropped); 0.00005 -> 0 (dropped); 0.00006 -> 0 (dropped); 0.00007 -> 0 (dropped); 0.00008 -> 0 (dropped); 0.00009 -> 0 (dropped); 180.0001 -> 0 (dropped); -180.0001 -> 0 (dropped) |
| Contacts.csv: Contact Name |  -> blank (missing); ABCDEFGHIJKLMNOPQ -> ABCDEFGHIJKLMNOP (changed); ABCDEFGHIJKLMNOPQR -> ABCDEFGHIJKLMNOP (changed); ABCDEFGHIJKLMNOPQRS -> ABCDEFGHIJKLMNOP (changed); ABCDEFGHIJKLMNOPQRST -> ABCDEFGHIJKLMNOP (changed); x,y44 -> x.y44 (changed); Ж4 -> 4 (changed); 中5 -> 	-5 (changed); €6 -> ¬6 (changed) |
| TG_Lists.csv: TG List Name |  -> blank (missing); ABCDEFGHIJKLMNOPQ -> ABCDEFGHIJKLMNOP (changed); ABCDEFGHIJKLMNOPQR -> ABCDEFGHIJKLMNOP (changed); ABCDEFGHIJKLMNOPQRS -> ABCDEFGHIJKLMNOP (changed); ABCDEFGHIJKLMNOPQRST -> ABCDEFGHIJKLMNOP (changed); x,y44 -> x.y44 (changed); Ж4 -> 4 (changed); 中5 -> 	-5 (changed); €6 -> ¬6 (changed) |
| Zones.csv: Zone Name |  -> blank (missing); ABCDEFGHIJKLMNOPQ -> ABCDEFGHIJKLMNOP (changed); ABCDEFGHIJKLMNOPQR -> ABCDEFGHIJKLMNOP (changed); ABCDEFGHIJKLMNOPQRS -> ABCDEFGHIJKLMNOP (changed); ABCDEFGHIJKLMNOPQRST -> ABCDEFGHIJKLMNOP (changed); x,y44 -> x.y44 (changed); Ж4 -> 4 (changed); 中5 -> 	-5 (changed); €6 -> ¬6 (changed) |
| DTMF.csv: Contact Name |  -> blank (missing); ABCDEFGHIJKLMNOPQ -> ABCDEFGHIJKLMNOP (changed); ABCDEFGHIJKLMNOPQR -> ABCDEFGHIJKLMNOP (changed); ABCDEFGHIJKLMNOPQRS -> ABCDEFGHIJKLMNOP (changed); ABCDEFGHIJKLMNOPQRST -> ABCDEFGHIJKLMNOP (changed); x,y44 -> x.y44 (changed); Ж4 -> 4 (changed); 中5 -> 	-5 (changed); €6 -> ¬6 (changed) |
| DTMF.csv: Code | 1234567890ABCD*#1 -> 1234567890ABCD*# (changed); 1234567890ABCD*#12 -> 1234567890ABCD*# (changed); 1234567890ABCD*#123 -> 1234567890ABCD*# (changed); 1234567890ABCD*#1234 -> 1234567890ABCD*# (changed) |
| APRS.csv: APRS config Name |  -> blank (missing); ABCDEFGHIJKLMNOPQR -> ABCDEFGH (changed); ABCDEFGHIJKLMNOPQRS -> ABCDEFGH (changed); ABCDEFGHIJKLMNOPQRST -> ABCDEFGH (changed); ABCDEFGHI -> ABCDEFGH (changed); ABCDEFGHIJ -> ABCDEFGH (changed); ABCDEFGHIJK -> ABCDEFGH (changed); ß3 -> ?3 (changed); x,y44 -> x (changed); ABCDEFGHIJKLMNOPQ -> ABCDEFGH (changed); ABCDEFGHIJKLMNOP -> ABCDEFGH (changed); ABCDEFGHIJKLMNO -> ABCDEFGH (changed); ABCDEFGHIJKL -> ABCDEFGH (changed); ABCDEFGHIJKLM -> ABCDEFGH (changed); ABCDEFGHIJKLMN -> ABCDEFGH (changed) |
| APRS.csv: Via1 | ABCDEFG -> ABCDEF (changed); ABCDEFGH -> ABCDEF (changed); x,y44 -> x (changed); ß3 -> ?3 (changed) |
| APRS.csv: Via2 | x,y44 -> x (changed); ABCDEFGH -> ABCDEF (changed); ABCDEFG -> ABCDEF (changed); ß3 -> ?3 (changed) |
| APRS.csv: Comment text | ß3 -> ?3 (changed); ABCDEFGHIJKLMNOPQRSTUVWXYZ -> ABCDEFGHIJKLMNOPQRSTUVWX (changed); ABCDEFGHIJKLMNOPQRSTUVWXY -> ABCDEFGHIJKLMNOPQRSTUVWX (changed); x,y44 -> x (changed) |
| APRS.csv: Latitude | 0.00002 -> 0 (dropped); 0.00003 -> 0 (dropped); 0.00004 -> 0 (dropped); 0.00005 -> 0 (dropped); 0.00006 -> 0 (dropped); 0.00007 -> 0 (dropped); 0.00009 -> 0 (dropped); 0.00008 -> 0 (dropped); 0.00001 -> 0 (dropped); -90.0001 -> -90 (changed); 90.0001 -> 90 (changed) |
| APRS.csv: Longitude | 0.00004 -> 0 (dropped); 0.00005 -> 0 (dropped); 0.00006 -> 0 (dropped); 0.00007 -> 0 (dropped); 0.00008 -> 0 (dropped); 0.00009 -> 0 (dropped); 0.00003 -> 0 (dropped); 0.00002 -> 0 (dropped); 0.00001 -> 0 (dropped); 180.0001 -> 180 (changed); -180.0001 -> -180 (changed) |
| DMR ID and callsign: DMR ID | 1000000 -> 00000001 (changed); 10000000 -> 00000001 (changed) |
| Boot screen: Line 1 | ABCDEFGHIJKLMNOPQ -> ABCDEFGHIJKLMNOP (changed); ABCDEFGHIJKLMNOPQR -> ABCDEFGHIJKLMNOP (changed); ABCDEFGHIJKLMNOPQRS -> ABCDEFGHIJKLMNOP (changed); ABCDEFGHIJKLMNOPQRST -> ABCDEFGHIJKLMNOP (changed) |
| Boot screen: Line 2 | ABCDEFGHIJKLMNOPQ -> ABCDEFGHIJKLMNOP (changed); ABCDEFGHIJKLMNOPQR -> ABCDEFGHIJKLMNOP (changed); ABCDEFGHIJKLMNOPQRS -> ABCDEFGHIJKLMNOP (changed); ABCDEFGHIJKLMNOPQRST -> ABCDEFGHIJKLMNOP (changed) |
| DTMF Settings: First Digit Delay [ms] | 0 -> 100 (changed) |
| VFO A: Contact | #1024 -> C0255 (changed); #1025 -> N/A (changed); #257 -> N/A (changed); #258 -> C0001 (changed); #500 -> C0243 (changed) |
| VFO A: Override master DMR ID | 1000000 -> blank (changed); 10000000 -> blank (changed); 99999999 -> 16777215 (changed) |
| VFO B: APRS | #8 -> blank (changed) |
| VFO B: Contact | #1024 -> N/A (changed); #1025 -> N/A (changed); #2 -> N/A (changed); #255 -> N/A (changed); #256 -> N/A (changed); #257 -> N/A (changed); #258 -> N/A (changed); #3 -> N/A (changed); #500 -> N/A (changed) |
| VFO B: Override master DMR ID | 1000000 -> blank (changed); 10000000 -> blank (changed); 99999999 -> 16777215 (changed) |

## Unknown

Bits that differ between samples and that no field explains.

| Where | Bits | Values in used records | Other values in |
|---|---|---|---|
| Channels.csv offset 42 | 0x01 | 0, 1 (usual 0) | 140 samples, records 1; such as A/A1-1 |
| Channels.csv offset 51 | 0x81 | 0, 129 (usual 0) | 140 samples, records 1; such as A/A1-1 |
| Contacts.csv offset 20 | 0xfc | 0 (usual 0) | records that are not in use |
| Contacts.csv offset 21 | 0xfe | 0, 1 (usual 1) | 4247 samples, records 2-4; such as A/A1-1 |
| Contacts.csv offset 22 | 0xff | 0 (usual 0) | records that are not in use |
| Contacts.csv offset 23 | 0xfc | 0 (usual 0) | records that are not in use |
| APRS.csv offset 62 | 0x53 | 83 (usual 83) | records that are not in use |
| APRS.csv offset 63 | 0x41 | 65 (usual 65) | records that are not in use |
| position 30124 (0x075ac), 1 bytes | 05 | | 1794 samples, such as E5-A-A1/E5-A-A1-0001 |
| position 30126 (0x075ae), 1 bytes | 50 | | 1794 samples, such as E5-A-A1/E5-A-A1-0001 |
| position 30138 (0x075ba), 1 bytes | 01 | | 1794 samples, such as E5-A-A1/E5-A-A1-0001 |
| position 30144 (0x075c0), 2 bytes | 20 08 | | 1794 samples, such as E5-A-A1/E5-A-A1-0001 |
| position 30147 (0x075c3), 3 bytes | 81 e8 03 | | 1794 samples, such as E5-A-A1/E5-A-A1-0001 |
| position 30180 (0x075e4), 1 bytes | 05 | | 1794 samples, such as E5-B-A1/E5-B-A1-0001 |
| position 30182 (0x075e6), 1 bytes | 50 | | 1794 samples, such as E5-B-A1/E5-B-A1-0001 |
| position 30194 (0x075f2), 1 bytes | 01 | | 1794 samples, such as E5-B-A1/E5-B-A1-0001 |
| position 30200 (0x075f8), 2 bytes | 20 08 | | 1794 samples, such as E5-B-A1/E5-B-A1-0001 |
| position 30203 (0x075fb), 3 bytes | 81 e8 03 | | 1794 samples, such as E5-B-A1/E5-B-A1-0001 |

## Constant

The same in all samples. No meaning is claimed. The content is not printed, because New puts default data of the CPS there; `layout.json` has a hash for each run.

| Position | Bytes |
|---|---|
| 0 (0x00000) | 128 |
| 136 (0x00088) | 88 |
| 236 (0x000ec) | 4998 |
| 5239 (0x01477) | 273 |
| 6024 (0x01788) | 6144 |
| 14184 (0x03768) | 24 |
| 21392 (0x05390) | 8584 |
| 29978 (0x0751a) | 2 |
| 29983 (0x0751f) | 33 |
| 30048 (0x07560) | 64 |
| 30121 (0x075a9) | 2 |
| 30125 (0x075ad) | 1 |
| 30127 (0x075af) | 1 |
| 30132 (0x075b4) | 2 |
| 30143 (0x075bf) | 1 |
| 30146 (0x075c2) | 1 |
| 30152 (0x075c8) | 16 |
| 30177 (0x075e1) | 2 |
| 30181 (0x075e5) | 1 |
| 30183 (0x075e7) | 1 |
| 30188 (0x075ec) | 2 |
| 30199 (0x075f7) | 1 |
| 30202 (0x075fa) | 1 |
| 30208 (0x07600) | 2576 |
| 32793 (0x08019) | 23 |
| 44784 (0x0aef0) | 704 |
| 120428 (0x1d66c) | 52 |
| 126560 (0x1ee60) | 4512 |

Bits that never change in bytes that otherwise do: 29976 mask 0xfe, 29977 mask 0xfe, 30120 mask 0xfc, 30123 mask 0xc0, 30124 mask 0xfa, 30126 mask 0xaf, 30134 mask 0x1b, 30138 mask 0xfe, 30144 mask 0xd0, 30145 mask 0xb7, 30147 mask 0x08, 30148 mask 0x17, 30149 mask 0xfc, 30150 mask 0x8f, 30151 mask 0xe0, 30176 mask 0xfc, 30179 mask 0xc0, 30180 mask 0xfa, 30182 mask 0xaf, 30190 mask 0x1b, 30194 mask 0xfe, 30200 mask 0xd0, 30201 mask 0xb7, 30203 mask 0x08, 30204 mask 0x17, 30205 mask 0xfc, 30206 mask 0x8f, 30207 mask 0xe0, 32792 mask 0xf0.

Offsets of records with bits that no field uses and that are the same in every used record: Channels.csv 24 (0xfc), 25 (0xf0), 28 (0x40), 29 (0x40), 31 (0x40), 37 (0xff), 38 (0x13), 48 (0xf0), 49 (0xbf), 50 (0xff), 52 (0xff), 53 (0xff), 54 (0xff), 55 (0xe0); Contacts.csv 20 (0xfc), 22 (0xff), 23 (0xfc); TG_Lists.csv none; Zones.csv none; DTMF.csv none; APRS.csv 10 (0x40), 11 (0x40), 13 (0x40), 29 (0xfe), 59 (0xff), 60 (0xff), 61 (0x10), 62 (0xff), 63 (0xff).

## Controls

| Compared | Bytes that differ |
|---|---|
| A/A1-1, A/A1-2 | none |
| A/A1-1, A/A1-3 | none |
| A/A2-1, A/A2-2 | none |
| A/A2-1, A/A2-3 | none |
| A/A3-after-new, A/A3-full | 40358: Channels: Channel Name 16336, Contacts: Contact Name 5105, Contacts: ID 2957, Channels: Rx Frequency 2042, Channels: Tx Frequency 2042, Channels: RX Tone 2042, Channels: TX Tone 2042, Zones: Zone Name 1072, Channels: Channel Type 1021, ... |
| A/A3-after-new, A/A3-over-full | 2860: Contacts: offset 21 1019, Contacts: offset 22 1019, DTMF: Code 262, DTMF: Contact Name 252, APRS: Comment text 120, APRS: Via1 48, APRS: APRS config Name 40, APRS: Via2 40, APRS: SSID 8, ... |
| A/A4-1, A/A4-2 | none |
| G/G-1, G/G-2 | none |
| G/G-1, G/G-3 | none |
| A/A3-full, A/A5 | none |
| H/H0-fresh, H/H0 | none |
| H/H1-all-but-one-before, H/H1-all-but-one | 290: Channels: Channel Name 114, Zones: Channel1-80 59, Channels: Latitude 19, Channels: Longitude 19, Channels: DMR ID 19, Channels: Bandwidth (kHz) 19, Channels: Channel Type 10, Channels: Colour Code 10, Channels: APRS 9, ... |
| H/H1-all-but-one-fresh, H/H1-all-but-one | 579: Channels: Channel Name 304, Channels: Rx Frequency 38, Channels: Tx Frequency 38, Channels: RX Tone 38, Channels: TX Tone 38, Channels: Channel Type 19, Channels: Latitude 19, Channels: Longitude 19, Channels: DMR ID 19, ... |
| H/H1-first-before, H/H1-first | 19: Channels: Channel Name 6, Zones: Channel1-80 6, outside the records 1, Channels: Latitude 1, Channels: Longitude 1, Channels: DMR ID 1, Channels: APRS 1, Channels: Contact 1, Channels: Bandwidth (kHz) 1 |
| H/H1-first-fresh, H/H1-first | 31: Channels: Channel Name 16, Channels: Rx Frequency 2, Channels: Tx Frequency 2, Channels: RX Tone 2, Channels: TX Tone 2, Channels: Channel Type 1, Channels: Latitude 1, Channels: Longitude 1, Channels: DMR ID 1, ... |
| H/H1-last-before, H/H1-last | 19: Channels: Channel Name 6, Zones: Channel1-80 6, outside the records 1, Channels: Channel Type 1, Channels: Latitude 1, Channels: Longitude 1, Channels: DMR ID 1, Channels: Colour Code 1, Channels: Bandwidth (kHz) 1 |
| H/H1-last-fresh, H/H1-last | 30: Channels: Channel Name 16, Channels: Rx Frequency 2, Channels: Tx Frequency 2, Channels: RX Tone 2, Channels: TX Tone 2, Channels: Channel Type 1, Channels: Latitude 1, Channels: Longitude 1, Channels: DMR ID 1, ... |
| H/H1-middle-before, H/H1-middle | 19: Channels: Channel Name 6, Zones: Channel1-80 6, outside the records 1, Channels: Channel Type 1, Channels: Latitude 1, Channels: Longitude 1, Channels: DMR ID 1, Channels: Colour Code 1, Channels: Bandwidth (kHz) 1 |
| H/H1-middle-fresh, H/H1-middle | 30: Channels: Channel Name 16, Channels: Rx Frequency 2, Channels: Tx Frequency 2, Channels: RX Tone 2, Channels: TX Tone 2, Channels: Channel Type 1, Channels: Latitude 1, Channels: Longitude 1, Channels: DMR ID 1, ... |
| H/H2-aprs-all-but-one-before, H/H2-aprs-all-but-one | 42: APRS: APRS config Name 35, Channels: APRS 7 |
| H/H2-aprs-all-but-one-fresh, H/H2-aprs-all-but-one | none |
| H/H2-aprs-first-before, H/H2-aprs-first | 15: APRS: APRS config Name 12, Channels: APRS 3 |
| H/H2-aprs-first-fresh, H/H2-aprs-first | none |
| H/H2-aprs-last-before, H/H2-aprs-last | 5: APRS: APRS config Name 5 |
| H/H2-aprs-last-fresh, H/H2-aprs-last | none |
| H/H2-aprs-middle-before, H/H2-aprs-middle | 10: APRS: APRS config Name 8, Channels: APRS 2 |
| H/H2-aprs-middle-fresh, H/H2-aprs-middle | none |
| H/H2-contact-all-but-one-before, H/H2-contact-all-but-one | 183: Contacts: Contact Name 95, TG_Lists: Contact1-32 59, outside the records 20, Channels: Contact 9 |
| H/H2-contact-all-but-one-fresh, H/H2-contact-all-but-one | 87: Contacts: ID 38, Contacts: TS Override 19, Contacts: offset 21 15, Contacts: offset 22 15 |
| H/H2-contact-first-before, H/H2-contact-first | 15: TG_Lists: Contact1-32 6, Contacts: Contact Name 5, outside the records 3, Channels: Contact 1 |
| H/H2-contact-first-fresh, H/H2-contact-first | 120: TG_Lists: Contact1-32 57, Contacts: Contact Name 30, Contacts: ID 21, Channels: Contact 9, Contacts: offset 21 1, Contacts: offset 22 1, Contacts: TS Override 1 |
| H/H2-contact-last-before, H/H2-contact-last | 14: TG_Lists: Contact1-32 6, Contacts: Contact Name 5, outside the records 3 |
| H/H2-contact-last-fresh, H/H2-contact-last | 5: Contacts: ID 2, Contacts: offset 21 1, Contacts: offset 22 1, Contacts: TS Override 1 |
| H/H2-contact-middle-before, H/H2-contact-middle | 14: TG_Lists: Contact1-32 6, Contacts: Contact Name 5, outside the records 3 |
| H/H2-contact-middle-fresh, H/H2-contact-middle | 70: TG_Lists: Contact1-32 30, Contacts: Contact Name 20, Contacts: ID 12, Channels: Contact 5, Contacts: offset 21 1, Contacts: offset 22 1, Contacts: TS Override 1 |
| H/H2-tg-first-before, H/H2-tg-first | 7: outside the records 3, TG_Lists: Contact1-32 3, Channels: TG List 1 |
| H/H2-tg-first-fresh, H/H2-tg-first | 98: TG_Lists: Contact1-32 60, TG_Lists: TG List Name 25, Channels: TG List 9, outside the records 4 |
| H/H2-tg-last-before, H/H2-tg-last | 4: TG_Lists: Contact1-32 3, outside the records 1 |
| H/H2-tg-last-fresh, H/H2-tg-last | 4: TG_Lists: TG List Name 4 |
| H/H2-tg-middle-before, H/H2-tg-middle | 4: TG_Lists: Contact1-32 3, outside the records 1 |
| H/H2-tg-middle-fresh, H/H2-tg-middle | 55: TG_Lists: Contact1-32 33, TG_Lists: TG List Name 15, Channels: TG List 5, outside the records 2 |
| H/H2-zone-all-but-one-before, H/H2-zone-all-but-one | 2929: Zones: Channel1-80 2926, outside the records 3 |
| H/H2-zone-all-but-one-fresh, H/H2-zone-all-but-one | 3287: Zones: Channel1-80 2983, Zones: Zone Name 304 |
| H/H2-zone-last-before, H/H2-zone-last | 155: Zones: Channel1-80 154, outside the records 1 |
| H/H2-zone-last-fresh, H/H2-zone-last | 173: Zones: Channel1-80 157, Zones: Zone Name 16 |
| H/H2-zone-middle-before, H/H2-zone-middle | 155: Zones: Channel1-80 154, outside the records 1 |
| H/H2-zone-middle-fresh, H/H2-zone-middle | 216: Zones: Channel1-80 187, Zones: Zone Name 27, outside the records 2 |
| H/H2-zone-second-before, H/H2-zone-second | 155: Zones: Channel1-80 154, outside the records 1 |
| H/H2-zone-second-fresh, H/H2-zone-second | 249: Zones: Channel1-80 211, Zones: Zone Name 36, outside the records 2 |
| H/H3-tg-member-before, H/H3-tg-member | 14: TG_Lists: TG List Name 12, TG_Lists: Contact1-32 2 |
| H/H3-tg-member-fresh, H/H3-tg-member | 12: TG_Lists: TG List Name 12 |
| H/H3-zone-down-before, H/H3-zone-down | 8: Zones: Channel1-80 6, Zones: Zone Name 2 |
| H/H3-zone-down-fresh, H/H3-zone-down | none |
| H/H3-zone-member-before, H/H3-zone-member | 2: Zones: Channel1-80 2 |
| H/H3-zone-member-fresh, H/H3-zone-member | none |
| H/H3-zone-up-before, H/H3-zone-up | 10: Zones: Channel1-80 6, Zones: Zone Name 4 |
| H/H3-zone-up-fresh, H/H3-zone-up | none |
| H/H4-channel-before, H/H4-channel | 6: Channels: Channel Name 5, Channels: Contact 1 |
| H/H4-channel-fresh, H/H4-channel | none |
| H/H4-contact-before, H/H4-contact | 5: Contacts: Contact Name 5 |
| H/H4-contact-fresh, H/H4-contact | none |
| H/H4-tg-before, H/H4-tg | 16: TG_Lists: TG List Name 16 |
| H/H4-tg-fresh, H/H4-tg | 15: TG_Lists: TG List Name 15 |
| H/H4-zone-before, H/H4-zone | 3: Zones: Zone Name 3 |
| H/H4-zone-fresh, H/H4-zone | none |
| H/H5-aprs-before, H/H5-aprs | 5: APRS: APRS config Name 3, Channels: APRS 2 |
| H/H5-aprs-fresh, H/H5-aprs | none |
| H/H5-channel-before, H/H5-channel | 21: Channels: Channel Name 7, Zones: Channel1-80 6, Channels: Rx Frequency 2, Channels: Tx Frequency 2, Channels: Latitude 1, Channels: Longitude 1, Channels: DMR ID 1, Channels: Colour Code 1 |
| H/H5-channel-fresh, H/H5-channel | 2: Channels: DMR ID 1, Channels: Colour Code 1 |
| H/H5-contact-before, H/H5-contact | 18: Contacts: Contact Name 8, TG_Lists: Contact1-32 6, outside the records 3, Contacts: ID 1 |
| H/H5-contact-fresh, H/H5-contact | none |
| H/H5-zone-before, H/H5-zone | 5: Zones: Zone Name 5 |
| H/H5-zone-fresh, H/H5-zone | none |
