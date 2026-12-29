<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 The RadioFoundry Authors -->

# AnyTone AT-D578UV `.rdt`: where the corrected decoder and the CPS differ

For whoever wrote the layout and the decoder (`anytone-rdt-d578uv-deviations.md`, sections 14, 17 and 18). It is about these files:

| SHA-256 | file |
|---|---|
| `2f09fa9590ebb42349c2d03c22944651d64cf40741e175670470bc9e49af93f0` | `anytone-rdt-d578uv-layout.json` |
| `39e0bde8c0f856dd071ad04e9571d5bd005404cb7a25750996470fc289071c65` | `anytone-rdt-d578uv-decode.py` |
| `fe246de6df03f23f648d3171cd717ffe5129d392517df7d2fc7664efc8eb52b4` | `anytone-rdt-d578uv-output.md` |

- The samples are the open ones of all builds and the first set. Pictures are `pictures/<name>.png`, exports `exports/<sample>/<list>.CSV`, records `records/<sample>.json`, in the folder of the build. The sample named below is in `first-set`. Columns count from 0.
- "Seen" means that a picture of the same sample shows this field on this line.
- **No value that the decoder gives differs from the CPS.** The one letter that the second list is about, APRS Symbol Table, comes out as the CPS exports it. What is left are two fields for which the decoder says "unknown" and a picture shows the value.

## Where the decoder says "unknown" and a picture shows the value

Values, and in brackets the samples that have them.

| No. | Field | main | second | control |
|---|---|---|---|---|
| 1 | Digital Contact List 1: Call Type | 1 (1) | 1 (1) | 1 (1) |
| 2 | Digital Contact List 1: TG/DMR ID | 1 (1) | 1 (1) | 1 (1) |

**When:** the contact has `All Call` in the export, and a line in front of it is missing. The layout names this condition for both fields, and names this sample there. It is line 3 of `edited-02`, the same sample in the three builds. Line 2 was deleted after line 3 was filled in.

**The CPS shows** in `edited-02-0`, the window of line 3 opened again:

| field | the window | `DigitalContactList.CSV`, line 3 | the decoder, `fields` |
|---|---|---|---|
| Call Type | `Group Call` | `All Call` (column 8) | unknown |
| TG/DMR ID | an empty box | an ID (column 1) | unknown |

Both values are seen; none is taken over. In `export` the decoder gives the cells as the CPS exports them. Before OK, when line 2 was still there, the window of the same line showed `All Call`. The record names Call Type under `other`: the opened window looked different from before OK. By section 18 of the departures the picture counts here.

**For comparison:** a contact with `All Call` and no line missing in front of it shows `All Call` and its ID, for example `random-05-69` (line 1) and `random-07-70` (line 2).

One sample is all there is for this state. Whether the CPS shows every such contact like this isn't known. No other open sample has such a contact.

## Two pictures that the second list explained differently

The second list says of `wanted-08-alias-37` and `random-13-30` (Channel: Talk Around(Simplex), no tick) and of `edited-02-0` that they show the window after something was done in it. Section 18 replaces this. The first two are set aside for this one field, because of what the record says; why the tick goes isn't known. The third counts as it is. The picture before OK of `wanted-08-alias-37` is `wanted-08-alias-entered-43`, not `-44` as the second list has it.

## Where the texts don't agree with the samples

1. **Output, table of the fields, Digital Contact List 1: Call Type and TG/DMR ID.** It says that the fields are to be compared with `export[8]` and `export[1]`, "sure", and the text above the table says that such a value "is the same in the words of the window". On line 3 of `edited-02` the window shows something else than the export. The table "Boxes that depend on a second setting" in the same text says so.
2. **Layout, Digital Contact List 1: Call Type and TG/DMR ID**: the table of the window's fields has "sure" and "export" for them, without the exception that "Where a value can be unknown" has.
