# The held-back check: result

The decoder of `layout-frozen` read all 46 held-back samples and refused none. **No value it read from a `.g77` file was wrong.** By the strict rule in [RULES.md](RULES.md),
where every exported file must be equal byte for byte, the check is **not passed**: 35 of 276 CSV files differ, in 449 of 349,771 cells.

| Compared | Equal |
|---|---|
| Samples decoded | 46 of 46 |
| Values the CPS showed in its windows (channel modes, VFOs, settings) | 1,593 of 1,593 |
| CSV files of the five edited codeplugs (H6) | 30 of 30 |
| CSV files of the random codeplugs (F) | 211 of 246 |

The 449 cells:

- **448: a tab.** The CPS puts a tab in front of a name that looks like a number, such as `7`, when it writes a CSV file. The decoder guessed wrong when that name is
  used in another list, and for two names like `.8`. It printed a warning each time, and `layout/DONE.md` had said this would happen. The tab isn't in the `.g77` file.
- **1: an APRS frequency** (F1-18, configuration 5). We entered 560.89625. The decoder reads 560.89625, the CPS exported 560.00000. So the file holds
  what was entered. Other values up to 564 MHz are exported as entered. Why the CPS changed this one is not known.

By section 9 of the plan (no wrong value in a field graded Shown) the layout holds. It was not changed.

## A mistake in the check program

The first run ([result.txt](result.txt)) also listed 1,389 wrong channel modes. The check program took the column `Row` of `windows.csv` for the channel's number. It is
the place in the CPS's channel list; only when the CPS left out a row without a name is it the number (`samples.ps1`, `EachChannel`). The CPS's own exports show it: read as a place,
all 1,498 rows are analogue channels, as FM Broadcast, AM and Analog must be; read as a number, 907 of those channels don't exist.
The dry run missed it because the channels there are numbered from 1 without gaps.

Only that lookup was changed, and a count of the tab cells was added. The decoder and layout stayed as they were. Results after it: [result-2.txt](result-2.txt), and on the
open samples [dry-run-2.txt](dry-run-2.txt), the same as before.
