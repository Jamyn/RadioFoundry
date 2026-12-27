# The held-back check: result

**Not passed**, by the rule in [RULES.md](RULES.md) that every value and every exported file must be equal. The decoder of `layout-frozen` read all 46 held-back samples and refused
none, but 35 of 276 CSV files differ, in 449 of 349,771 cells. Each of those cells is explained below; 448 of them are a tab that isn't in the `.g77` file.

| Compared | Equal |
|---|---|
| Samples decoded | 46 of 46 |
| Values the CPS showed in its windows (channel modes, VFOs, settings) | 1,593 of 1,593 |
| CSV files of the five edited codeplugs (H6) | 30 of 30 |
| CSV files of the random codeplugs (F) | 211 of 246 |

The 449 cells:

- **448: a tab.** The CPS puts a tab in front of a name that looks like a number, such as `7`, when it writes a CSV file. The decoder guessed wrong when that name is
  used in another list, and for the names `.8`, `.5`, `.46`, `0.` and `2E4`. It printed a warning each time, and `layout/DONE.md` had said this would happen. The tab isn't in the `.g77` file.
- **1: an APRS frequency** (F1-18, configuration 5). We entered 560.89625 and the decoder reads 560.89625, but the CPS exported 560.00000. Other values up to 564 MHz are
  exported as entered. Why the CPS changed this one is not known.

The frequency is in a field graded Shown, and RULES.md says that a wrong value there means the layout is wrong. We make an exception, decided after seeing the result: the decoder
could not have found the number we entered if it weren't in the file. The layout was not changed.

## What the check doesn't cover

- The 46 samples are 40 different files. F1-01, F1-02 and F1-03 are the same under all three radio types, so the counts above include them three times.
- 1,498 of the 1,593 window values are channel modes. The other 95 cover 19 fields. The held-back samples have no values for the band limits, the password, four of the
  five DTMF settings, most VFO fields, Force DMO, Beaconing Silently, or text outside ASCII. For those only the open samples speak.

## A mistake in the check program

The first run ([result.txt](result.txt)) also listed 1,389 wrong channel modes. The check program took the column `Row` of `windows.csv` for the channel's number. It is
the place in the CPS's channel list; only when the CPS left out a row without a name is it the number (`samples.ps1`, `EachChannel`). The CPS's own exports show it: read as a place,
all 1,498 rows are analogue channels, as FM Broadcast, AM and Analog must be; read as a number, 907 of those channels don't exist.
The dry run missed it because the channels there are numbered from 1 without gaps.

Only that lookup was changed, and a count of the tab cells was added. The decoder and layout stayed as they were. Results after it: [result-2.txt](result-2.txt), and on the
open samples [dry-run-2.txt](dry-run-2.txt), the same as before.
