<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 The RadioFoundry Authors -->

# AnyTone `.rdt`, quick check of 15 other CPS: plan

**Question:** which of these CPS write files that the decoder for the D578UV reads. This work only makes the files and says what is in them. It says nothing about bytes.

**What is made:** for each key in `anytone-rdt-cps.tsv`, on one runner, all in one job:

| File | What |
|---|---|
| `KEY-new` | File, New, then saved |
| `KEY-small` | File, New, then lists imported: 12 channels, contacts of each call type, radio IDs, zones, scan lists, receive groups, with references between them |
| `KEY-more` | the same lists with other values, 150 channels with gaps between their numbers, and lines in every other list that this CPS imports |
| `d168uv-105-new-none` | `KEY-new` with none of GPS, Bluetooth, APRS ticked. All other files of that CPS have all three ticked |

**How**

1. Install the listed installer without questions. Its pages were gone through in the trial and showed no terms.
2. Start, look at the options, the model window and the tree. Nothing is changed there: the model, mode and options are those that the CPS starts with. What else they offer is written down from pictures.
3. File, New, save as `KEY-new`. Export everything. The columns of the lists come from this export, for each CPS its own.
4. File, New, import the lines, save. The lines are made by a script from made-up values. No name, number or frequency comes up twice in a file, and no two lists that were filled have the same number of lines.
5. For each file: start the CPS anew, open the file, save it under another name, compare the SHA-256, export everything, compare the export with what was imported.
6. Last, in `KEY-new`: open each window of the tree once, take a picture, cancel.

**What counts** is what came back in the export, not what was entered. The record of each file holds both, the differences, what the CPS said, the options in use, the key and the hashes.

**Never used:** menu items for the radio, the port, firmware, pictures, satellites or recordings; the item Local Information of the tree, which opens the port. Menu items are chosen by their text from a short list of allowed ones. A window with terms ends that CPS.

**Order:** `d878uv-400` alone, one CPS of another family, then all, at most 6 machines at a time. First for `KEY-new` and its export, then, when the columns are known, for the other files. About of `d168uv-105` and `d578uv-122` is looked at before any file of them is used. `d578uv-122` is tried after a D578UV version from `anytone-rdt-d578uv-fetch.ps1` was installed.

**When something fails:** two tries, then a note, and on with the next. No second runner, no held-back samples.
