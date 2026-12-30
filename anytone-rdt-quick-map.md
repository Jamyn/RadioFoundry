<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 The RadioFoundry Authors -->

# AnyTone CPS: which write files that the D578UV decoder reads

The decoder and layout are those made from the D578UV's CPS 1.20 and 1.21, unchanged. Names such as n60 are the parts in `anytone-rdt-d578uv-layout.md`.

**No CPS writes files that the decoder reads: it refuses all 48 files, with exit code 1.** With a changed copy of the layout (an experiment, see below) all 15 turn out to be relatives of the known format; none is another format from the start.

| key | radio and CPS version | files tried | verdict | the difference in one sentence |
|---|---|---|---|---|
| `d578uv-122` | D578UV 1.22 | 3 | **refuses**, in the channel records (text n59 or n63); experiment: *nearly the same* | Each channel has one byte more, and the APRS block and the file's end are longer (56 + 23 and 5 bytes); all else is in the known place. |
| `d578uv-116` | D578UV 1.16 | 3 | **refuses**, in the channel records (text n63), or behind them at the talk groups (n80); experiment: *nearly the same* | Each channel has two bytes fewer, there are 10 tone pairs fewer and no ARC4 table; the APRS block is 5 bytes shorter. |
| `d578uv-105` | D578UV 1.05 | 3 | **refuses**, at a text of the DTMF settings (n25 or n29); experiment: *nearly the same, much missing* | Parts are absent or shorter (5-tone bytes n20, 10 bytes of each channel, zone hide, AM, most of the later APRS settings, everything behind the AES lines). |
| `at10g-303` | Radioddity GD-AT10G 3.03 | 3 | **refuses**, at the talk groups (n80); experiment: *nearly the same* | Another settings block in front of the channels, 5 bytes fewer in each channel, no hold times in the scan list, a shorter size in front of the contact list, no AM list. |
| `d878s-303` | D878S 3.03 | 3 | **refuses**, as at10g-303; experiment: *nearly the same* | The same files as at10g-303, by SHA-256. |
| `d878uv-306` | D878UV 3.06 | 3 | **refuses**, at the talk groups (n80); experiment: *nearly the same* | As at10g-303, and one byte more in each channel (TxCC), 57 bytes more in the APRS block and 5 at the end. |
| `d878uv-400` | D878UV 4.00 | 3 | **refuses**, as d878uv-306; experiment: *nearly the same* | The same files as d878uv-306, by SHA-256. |
| `d878uvii-308` | D878UVII 3.08 | 3 | **refuses**, at the talk groups (n80); experiment: *nearly the same* | As d878uv-306, but the size in front of the contact list has 4 bytes, as in the D578UV, not 3. |
| `d878uvii-400` | D878UVII 4.00 | 3 | **refuses**, as d878uvii-308; experiment: *nearly the same* | The same files as d878uvii-308, by SHA-256. |
| `d168uv-107` | D168UV 1.07 | 3 | **refuses**, at the talk groups (n80, or n82 in their packed texts); experiment: *nearly the same, with other lists* | As the D878UV in front, 8 bytes more in each channel, zone hide in the zone record, and three QDC1200 lists behind the known ones. |
| `d168uv-105` | D168UV 1.05 | 4 | **refuses**, as d168uv-107; experiment: *nearly the same, with other lists* | The same kind of file as d168uv-107; `small` is the same file. |
| `gd168-107` | Radioddity GD-168 1.07 | 3 | **refuses**, as d168uv-107; experiment: *nearly the same, with other lists* | The same files as d168uv-107, by SHA-256; the text in the file says D168UV here too. |
| `d890uv-105` | D890UV 1.05 | 3 + 1 saved again | **refuses**, at the talk groups (n80); experiment: *nearly the same in the known part, then 2032 to 3554 bytes of other lists* | 23 bytes more in each channel (NXDN), counts in front of two lists, names in the FM list, and many lists of its own at the end that nothing here reads. |
| `maverick-105` | BridgeCom Maverick 1.05 | 3 + 1 saved again | **refuses**, as d890uv-105; experiment: *as d890uv-105* | The same kind of file as d890uv-105; `new` and `small` are the same files, and `more` differs only in the APRS sending text. |
| `d868uv-140` | D868UV 1.40 | 3 | **refuses**, at a text of the DTMF settings (n25 or n29); experiment: *nearly the same up to the GPS text, another end* | The oldest and smallest: 26 bytes fewer in each channel, no roaming, AM, APRS, AES or ARC4 parts, and only 71 bytes behind the GPS text. |

The exact message for each file is in `anytone-rdt-quick-map.tsv`. What was changed in the experiment is in `anytone-rdt-quick-differences.md` and, as code, under `PATCHES` in `anytone-rdt-quick-compare.py`.

## What the point of refusal means

The decoder reads part after part and stops where a part can't be right. That is later than the first difference: talk groups (n80) are the first list with a size that can be checked, so most files get that far although they already differ in the settings in front of the channels. The program, model and version texts are checked only after that. They are different in every group, so the decoder would refuse all of these files even if every part fitted.

## Is the comparison right?

The four files of `d578uv/` (CPS 1.21) are read by the unchanged decoder. Of 35,866 exported values 35,269 were compared, and **all are the same**. The other 597 are only in places that `anytone-rdt-d578uv-output.md` names as unknown.

## The experiment: how much fits

This never counts as "reads". The decoder stayed as it is; only a copy of the layout was changed. Numbers are for the file `more`, which has the most in it.

| group | changes to the layout | exported | compared | the same | of these not empty, 0 or Off | differ | missing |
|---|---|---|---|---|---|---|---|
| D578UV 1.22 | 4 | 10,635 | 10,042 | 10,042 | 5,328 | 0 | 593 |
| D578UV 1.16 | 5 | 9,922 | 9,738 | 9,738 | 5,304 | 0 | 184 |
| D578UV 1.05 | 12 | 8,024 | 7,841 | 7,841 | 4,658 | 0 | 183 |
| AT10G, D878S | 14 | 10,393 | 9,911 | 9,879 | 5,273 | 32 | 482 |
| D878UV | 17 | 10,828 | 9,910 | 9,910 | 5,291 | 0 | 918 |
| D878UVII | 16 | 10,828 | 9,910 | 9,910 | 5,291 | 0 | 918 |
| D168UV, GD-168 | 25 | 11,780 | 9,624 | 9,624 | 5,027 | 0 | 2,156 |
| D890UV, Maverick | 20, and the end not read | 14,991 | 9,911 | 9,911 | 5,289 | 0 | 5,080 |
| D868UV | 32, mostly parts that are absent | 7,008 | 6,679 | 6,679 | 4,465 | 0 | 329 |

- *Changes* counts the steps in `PATCHES`, without the four texts for program, model and version. A step is a length, a part or a table.
- *Missing* are values that the decoder has no place for: columns and lists that the D578UV lacks, and the places that are unknown there too.
- *The same* is weaker than it looks. About half of the values are empty, 0 or Off, and would also fit by chance. The changes were made while looking at these same files, so a good fit was to be expected.

## Groups that write the same kind of file

1. **D578UV 1.22**
2. **D578UV 1.16**
3. **D578UV 1.05**
4. **AT10G 3.03, D878S 3.03**: the same files.
5. **D878UV 3.06, 4.00; D878UVII 3.08, 4.00**: the same files within each model. Between the models, only the width of one size and the program, model and version texts differ.
6. **D168UV 1.05, 1.07; GD-168 1.07**
7. **D890UV 1.05, Maverick 1.05**
8. **D868UV 1.40**

Groups 4 to 7 share one front part: the same other settings block (10 key functions, not 20) and 5 bytes fewer behind the channel name. What is found there for one helps with the others. The D868UV has part of it.

## The order I'd work in, closest first

1. **D578UV 1.22.** Four longer places. What was added goes with new columns in its own export (56 for APRS, one for channels), so it can be named soon. It is also the newest version of the radio that is already done.
2. **D578UV 1.16.** Nothing new to find, only shorter places and one table that isn't there.
3. **D578UV 1.05.** Again only things that aren't there, but many. Old: do it only if files from it matter.
4. **AT10G and D878S.** The simplest of the family with the other settings block. That block is the real work, and it serves groups 5 to 7 too. One question is open: 32 values of GPSRoaming.
5. **D878UV and D878UVII.** Group 4 with a longer APRS block, whose 56 new columns are those of 1.22. This covers four keys in one go: if the number of radios counts more than closeness, do it before group 4.
6. **D168UV and GD-168.** Adds three QDC1200 lists, more columns in the channel record and another order at the end.
7. **D890UV and Maverick.** Adds 23 bytes in each channel and many lists of its own. There is more new here than in any other group.
8. **D868UV.** Its known part fits well, but more parts are absent than in any other group, and what stands behind the GPS text has to be found anew.

Places 1 and 2 are clear from the numbers. 3 to 5 are close to each other. 6 to 8 are a judgement: 8 has less to find than 7, but also shares less with the rest.

## What the samples don't show

- **The settings windows.** Optional Setting, Alarm, DTMF, 2Tone, 5Tone and the like were not changed in the windows, and the few columns of OptionalSetting that were imported came back only in 1.22. So their places in the other groups are unchecked. The experiment reads something there; nothing says that it is right. The pictures of the windows were not compared with it.
- **The place of many extra bytes.** Where bytes were added or removed and nothing exported stands nearby, only their number is certain. The details name these places.
- **Columns that stayed as they are in a new codeplug**, such as many of the PTT ID, tone and encryption columns, and nearly all channel columns that the D578UV lacks (all but TxCC).
- **Lists without lines:** repeater offsets (but for lines that the D868UV has from the start), AES codes, and the lists of NX contacts and talk groups. The import refused them or they were left out.
- **Other models, bands and options.** All files but `d168uv-105-new-none` have those that the CPS starts with.
- **Large lists.** Whether a count or size gets wider with more lines isn't known.
- **What a radio does with such a file.** Everything here is about the CPS.

One correction to `quick-notes.md`: it says that the ARC4 list stays empty after the import. The *export* is empty, but the ARC4 codes as entered do stand in the file `more` of the 10 keys where that list was imported (all but `d578uv-116`, `d578uv-105`, `d868uv-140`, `d890uv-105` and `maverick-105`). The AES codes were not found in any file.
