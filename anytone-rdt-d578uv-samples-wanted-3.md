<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 The RadioFoundry Authors -->

# Open samples that are still wanted, third text

**Question:** when does the window Channel show the tick of Talk Around(Simplex) after a codeplug was saved and opened again, and when doesn't it?

In almost all samples the box is ticked when the export has `On`. In four pictures of windows that were opened again it isn't: `random-13-30`, `wanted-08-alias-37`, `fresh-random-14-30`, `fresh-random-20-30`. The export has `On` for all four channels, and the pictures before OK have the tick. In all four channels the receive and the transmit frequency are far apart. Other channels with frequencies as far apart have the tick. So it may be the distance, the channel type, something else in the window, what the script did before the picture, or chance. The samples have to tell these apart.

These samples explain what the CPS shows. The layout and the decoder stay as they are.

For every look at a window:

- The first picture is made as soon as the window stands, before any key or click in it. Then one after each Tab, up to three. The window is closed without OK, unless something else is said.
- It is written down for each picture whether the box is ticked, not ticked or greyed out, and which channel, how many looks before, and which channel's window was open before it.
- A look that the script makes by itself to compare fields counts as a look, and is written down too.

## 1. The four samples themselves

Open each of the four files again as it is. Look at the same channel five times: twice as the first window after a new start of the CPS, then three times one after the other without a new start. Then look at a channel in the same file whose export has `Off`, and at the first one again. Last, press OK in that window without changing anything, save under another name, export, and compare the file and the exported cell with those before.

## 2. The distance and the channel type

One codeplug from `new`, made by the import, with channels that are the same but for this:

- Channel Type: each of the choices that the CPS has;
- receive and transmit frequency: the same; 5 MHz apart; 46, 47, 47.25, 47.375, 47.4, 47.5 and 48 MHz apart; 60 MHz apart; one in VHF and the other in UHF, about 260 and about 300 MHz apart. Each once with the receive frequency as the higher one and once as the lower one, as far as the CPS takes it;
- Talk Around(Simplex) `On` for all of them, and for each channel type three more with `Off`: the same frequency, 48 MHz and 260 MHz apart.

Look at each channel once in the order of the lines, and once in the opposite order after a new start of the CPS. Then take the channels in which the tick was missing at least once, and as many in which it wasn't, and look at each three times more in a row.

If the CPS refuses a distance, that is an answer. The rest is still wanted.

## 3. Set by hand

Six channels of number 2, some with and some without a missing tick, or six of different types if none is missing: set the box in the window instead of by the import, press OK, look again at once, then save, open again and look again.

## 4. Other builds

Number 1, and the first round of looks of number 2, with each of the other two builds.

**Answer wanted besides the samples:** a table with one line for each look: sample, build, runner, channel type, both frequencies, what the export has, which look it was, which window was open before, what the box showed. Both runners.
