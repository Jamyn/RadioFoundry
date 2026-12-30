<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 The RadioFoundry Authors -->

# Quick samples of 15 AnyTone(-like) CPS: notes for whoever works with the files

Which files there are, with sizes, SHA-256 and lines of each list, is in `anytone-rdt-quick-samples.tsv`. Take only the run named there: older runs hold files that don't count. Nothing here says anything about bytes, and whether a decoder reads the files hasn't been tried.

## The archives

Each `samples-quick-KEY` is an encrypted tar:

| In it | What |
|---|---|
| `KEY-new.rdt`, `KEY-small.rdt`, `KEY-more.rdt` | the files as first saved |
| `opened/` | the file saved a second time, only where it was **not** the same as the first |
| `exports/KEY-…/` | everything the CPS exported after a new start and opening the file |
| `records/KEY-….json` | what was done, see below |
| `pictures/` | `tree.png`; `window-….png`: every window of the tree in a new codeplug, the numbers are the place in the tree counted from 0; `…-line-1`: the first line of that list; of the ranges of the digital contact list only the first was opened; windows with tabs show the tab that was in front; options, model choices, import window |

In a record:

- `entered`: the lines that were imported, heads first. `came_back`: the export. **`came_back` is what counts.**
- `differs`: list, line, column, entered, came back. `lines`: lines of each list in the export.
- `notes`: columns and lists this CPS doesn't have, columns left at the value of a new codeplug, and lists left out.
- `made`: how the codeplug was started. `said`: what the CPS said during the import. `options`: boxes of Tool > Options from top to bottom, ticked or not. `title`: the window title, with the band.
- `saved_again`, `saved_again_same`: the second saving. `machine`: installer and program with their SHA-256.

## The values

All made up. Names say what they are and end in their number: `TG`, `ID`, `ZONE`, `AIR`, `AMZ`, `MDC`, `MBOOK`, `QDC` and so on; channels are named after birds. `small` has 12 channels, 9 contacts, 5 radio IDs, 4 scan lists, 3 zones and 2 receive groups. `more` has 150 channels with gaps between the numbers, other values, and lines in the other lists. Filled lists have different numbers of lines, except lists whose number of lines is fixed.

AT10G and D878S as started here have UHF only, so all their channels are UHF.

## True for all or most

- Channel comes back with two lines more than were entered: the CPS adds its two VFO lines.
- Analog channels come back with the first contact and the first radio ID, whatever was entered.
- DTMFEncode: all lines come back with the code of the first one. Names and numbers are right.
- The import refuses the lists of repeater offsets and of AES codes ("ImportFromFileErrorr" with the file name), and takes the ARC4 list without a word but leaves it empty. **No file has lines in these three lists.** D868UVE doesn't have them.
- HotKey_QuickCall isn't taken. In D168UV, GD168 and `d578uv-105` the content column of HotKey_HotKey comes back otherwise. HotKey_HotKey also changes in most `small` files, where it wasn't imported.
- OptionalSetting: nine columns were filled. They come back as 0 or empty, except in `d578uv-122`, where eight of the nine come back as entered.
- Through Mode, Idle TX or Simplex (the name depends on the CPS) comes back as On in channels entered as Off. Not in `d868uv-140` and `d578uv-105`.
- One column of APRS, `LatiMinMark`, comes back as 0, except in D168UV, GD168 and the D878UV and D878UVII.

## Each CPS

The model and band are always those the CPS starts with. "Options" are the boxes of Tool > Options; none is ticked at the start, except in `d168uv-105`.

### d868uv-140
UHF 400-480, VHF 136-174; 13 bands to choose from. No Options menu. The oldest and smallest: no roaming, AM, APRS, GPS roaming, offset, AES or ARC4 list in the export, though the tree has a window Digital APRS Information. A new codeplug already has lines in many lists. Scan lists come back with fewer members than entered; which ones go missing follows no rule that was found.

### d578uv-105, d578uv-116, d578uv-122
Model D578UV; 1.16 and 1.22 also offer D578UVII. Bands: 10, 13 and 14. Options: GPS, Bluetooth, 500 hours record, APRS; from 1.16 also analog APRS RX, AM and BT handset.

- 1.05: no AM Air, GPS roaming, AES or ARC4 list, no APRS window in the tree. The import complained about APRS, and part of that list came back as 0.
- 1.16: has AMAir and GPSRoaming, and calls the contacts ContactTalkGroups. In Zone the column for the B channel has no heading; what was entered there isn't taken: the first channel or nothing comes back.
- 1.22: also has AES, ARC4 and OptionalSetting lists, and the B channel comes back right. It installs only after another D578UV version; 1.21 was installed first.
- 1.16 and 1.22: AM Air names come back from the export with an extra character and spaces behind them.

### at10g-303, d878s-303
The three files of one are the same as those of the other, by SHA-256. Models: UHF (used here), VHF, LHF and MHF; 5 bands. Options: GPS, Bluetooth, 500 hours record, APRS, analog APRS RX. The ARC4 list is called AR4EncryptionCode. GPSRoaming was entered in three lines and came back as in a new codeplug.

### d168uv-105, d168uv-107, gd168-107
By SHA-256, `small` is the same in all three; `new` and `more` are the same in the two 1.07. `more` of `d168uv-105` has other values in APRS and the two longer QDC lists, because the script that makes the lines changed between the runs. With the same lines it was the same file as in the two 1.07 (run 52715671985). 15 bands. Options: GPS, BT Wireless, APRS. Only these have QDC1200EnCodeTable, QDC1200DECodeTable and QDC1200AddressBook. They have an APRS list but no APRS window in the tree, like AT10G, D878S and `d578uv-105`. In the two longer QDC lists the IDs and names are right; choices given as words come back as 0. The import refuses the decode table.

- `d168uv-105` asks at its first start which functions the radio has. All three (GPS, Bluetooth, APRS) are ticked in `new`, `small` and `more`, none in `new-none`. **`new-none` is the same file as `new`, by SHA-256.**
- In `d168uv-105`, File, New doesn't clear everything: with a codeplug open that had lines in APRS, AlertTone, GPSRoaming and QDC1200EnCodeTable, the new one still had them. The CPS opens its last file when it starts, so a new start doesn't help. In the run that counts, `new` and `new-none` were made before any import. The `new-none` of run 52715671985 has such lines and doesn't count. Whether File, New does the same in the other CPS wasn't tried.

### d890uv-105, maverick-105
`new` and `small` are the same in both, by SHA-256; `more` isn't, and one APRS column wasn't filled in the Maverick. 13 bands. Options: GPS, BT Wireless, APRS, analog APRS RX.

- **`more` isn't the same after opening and saving again**, in both. Why is unknown. The second one is in `opened/`; the export is of the first one, opened.
- Only these have AMZone, both repeater whitelists, MDC1200AddressBook, MDC1200Encode and EncryptionCode as lists. Several lists have other names than elsewhere, and other names in one than in the other.
- They export lists that start with NX (the Maverick also ContactTG), but the import window has no button for them. They were left as in a new codeplug.
- The import's progress window stayed open when the lists of offsets, AES and ARC4 were among the files. They were left out, and then it went through.
- Whitelists: the numbers and call types come back otherwise than entered. MDC1200Encode: each line comes back with the values of the next one, and the last line is missing. EncryptionCode: the ID column isn't taken. AMAir: one line more than entered, names with an extra character; the Maverick calls the name column Scan.

### d878uv-306, d878uv-400, d878uvii-308, d878uvii-400
By SHA-256, the three files of `d878uv-306` are the same as those of `d878uv-400`, and those of `d878uvii-308` the same as those of `d878uvii-400`. UHF 400-480, VHF 136-174; 13 bands. Options: GPS, BT Wireless, 500 hours record, APRS, analog APRS RX. Lists: those of the D168UV without QDC1200.

- **File, New does nothing.** In `d878uv-400` it was tried with a filled codeplug open, by menu, keys, icon and Ctrl+N: no question, the title stayed, and the file saved afterwards was the same as before (run 52718500831). The other three didn't react to it either; there the saved files weren't compared.
- So `new` is the codeplug of the first start after installing. For `small` and `more` that codeplug was saved, opened again, checked by SHA-256, and then the lists were imported. When started again, these CPS open the last file.

## Not made

- Lines in the lists of offsets, AES and ARC4 codes (refused, see above) and in the NX lists.
- Settings that are only in windows (Optional Setting, Alarm Setting, Master ID, Talk Alias, encryption and others): not changed in any file.
- Files with another model, band or option, except `d168uv-105-new-none`. What else can be chosen is in the pictures `model-choices-…` and `options`.
- The window Local Information wasn't opened, because it opens the port.
