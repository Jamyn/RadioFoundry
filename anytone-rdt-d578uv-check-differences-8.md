<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 The RadioFoundry Authors -->

# AnyTone AT-D578UV `.rdt`: what is left with the fourth candidate

For the author of the format. Only what isn't in `-check-differences-7.md` is here, and only what has to be changed. **No value of the decoder is concerned. It is one cell of a table in `-output.md`.**

## Friend List: TG/DMR ID of a friend with another type

In "Fields that may be unknown" the last column of this row says "only the file":

> if the line of list DigitalContactList that it names has something else in column "Call Type" than `Private Call`: no sample has that

The window and the export can show it. The window Friend List has the name, the TG/DMR ID and the call sign of each friend. The export of Digital Contact List has the contact with these, and its type in the column "Call Type". So a reader with these two knows when the value is unknown.

- The table of the lists says it rightly: "It is unknown if this contact is a Group Call or an All Call".
- The row above it, a friend whose line doesn't exist, is rightly "only the file": neither the window nor the export has this friend any more.

Suggestion for the last column: "the window Friend List and the export of Digital Contact List".

## What is settled

- **The All Calls:** Call Type and TG/DMR ID are right in every picture of `late-edited-02`, `allcall-g`, `-i`, `-j` and `edited-02`. That was W2 in `-check-differences-7.md`.
- **The words that were not clear** in L1, L3 and L5 there are clear now.

What else is left is in `-check-differences-7.md` already: W1, W3 and the limits. Nothing was added to them.
