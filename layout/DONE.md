# Derivation: done

Date: 2026-12-27. Role: Derivation (section 3 of PLAN.md). Steps 1 to 6 of section 8.

## Steps

| Step | State | Where |
|---|---|---|
| 1. Script prints the layout, twice the same | Done. Text, `layout.md` and `layout.json` of two runs are equal | `analyse.py`, `control.txt` |
| 2. Random number of bytes in front | Done. 195 fields and marks and 28 constant runs all moved by that number (1492 in the run kept), 0 mismatches | `control.py`, `control.txt` |
| 3. Position, size, encoding, values and samples per field | Done | `layout.md`, `layout.json` |
| 4. Grades | Done, see below | `layout.md` |
| 5. Every differing byte in a field or listed as unknown | Done. 58829 bytes differ; 54688 are explained in full, 4141 have some or all changing bits listed as unknown | `coverage.py`, `control.txt` |
| 6. Layout and decoder generated and frozen | Generated. **Not committed**: `/work` isn't a git repository. SHA-256 of the files at the end | `make_decoder.py`, `decoder.py` |

`./final.sh` repeats all of it in about 50 seconds. `python3 decoder.py FILE.g77 OUT` runs the decoder. It needs only `decoder.py`.

## Fields in each grade

| | Shown | Partly shown | Unknown |
|---|---|---|---|
| CSV fields and the marks of used records | 47 | 15 | |
| Fields of the windows | 47 | 17 | |
| Entries of the Unknown list | | | 18 |
| Total | 94 | 32 | 18 |

## Result on the samples of the bundle

- 4271 of 4271 samples decoded, none refused. All 2958 CSV files equal the CPS's exports byte for byte.
- 11525 window values compared, 10 mismatches, all of them cases that NOTES.md describes; `selftest.txt` lists each:
  - E1-0029 and E1-0030: the DMR ID window shows 00000001 for 1000000 and 10000000. The decoder gives the number that was entered.
  - E5-B-D-0321 to 0324 and 0326 to 0328: the VFO B contact always shows N/A in the window. The decoder gives the contact that is stored.
  - E5-B-F-0293: a misread APRS value.
- These are the samples the layout was worked out from, so this isn't a test on new files. The nearest to that: I left samples out of the analysis and decoded
  them afterwards (193 reversed files, 11 of B13 and G, 75 of H). All CSV files were equal and no window value was wrong. I had already seen those samples
  while writing the script, so only the held-back samples are a real test.

## Gaps

- **Text outside ASCII.** Few characters were tried and the CPS changes most of them. Several code pages fit.
- **Contact ID and the DMR ID of the settings window:** bits 1 and 2 of the 8th digit never changed.
- **Seen in one record only:** Force DMO, Beaconing Silently, Use position (True), Icon table (1).
- **Zones:** record 1 is in use in every sample with an export.
- **Few values tried:** callsign, boot lines, password, band limits, all five DTMF settings, VFO TG List.
- **VFO B contact:** the window always shows N/A. The place is found from the choice that was made, not from what the window showed.
- **VFO contact:** kept in one byte, so choices above 255 come out as another contact. This is what the CPS does.
- **Marks of used records** rest on the samples of section H. Without deleted records many rules fit.
- **Unknown:** channel offsets 42 (bit 0) and 51 (bits 0 and 7), contact offset 21, bytes of unused contact and APRS records, and ten places in the two VFOs
  (positions 30124 to 30149 and the same 56 further) that differ between a new codeplug and one that was opened or imported.
- **No lines in results.csv**, so the decoder doesn't give them: VFO power, latitude and the other VFO settings that aren't in the results table.
- **A codeplug read from a radio** may hold things that no sample shows.

## Where I expect the decoder to fail

It refuses (exit code 2, no output):
- text outside ASCII where the fitting code pages disagree, and control characters that no sample has;
- a byte that is the same in all samples and different in the file, a value of a field that no sample has, a reference in a list to a record that isn't in use.
  Edited codeplugs (H6) are the most likely to run into this, for instance with bytes left over in places that were used, freed and used again.

It gives output that may be wrong:
- **Names and DTMF codes that look like numbers.** The CPS puts a tab in front of them. This is known up to 1234567890 and for -5. For longer numbers, decimals,
  "+5" or "1E5" the decoder guesses the tab and prints a warning. The CSV can then differ by a tab, also where the name is used in another list.
- **VFO B contact:** differs from the window every time a contact is set. The window shows N/A.
- **DMR ID in the settings window:** differs from the window for 1000000 and 10000000, maybe for other round numbers.
- **VFO that points to a deleted contact:** `null` and a warning. No sample shows what the window says.
- **Few-valued window fields** (list above) follow the rule found, also for values that weren't tried. For packed decimals this includes bits that never changed.

A comma in an APRS text shifts the row of the CSV. The CPS does that, and the decoder copies it.

## What I didn't follow in the plan, or did differently

- Step 6: no commit, see above.
- `analyse.py` holds the names of three samples: E1-0029 and E1-0030 (the window shows another number than was stored) and E5-B-F-0293 (misread). They come
  from NOTES.md and are left out of single searches. It holds no positions, record sizes or signatures.
- Force DMO, the mode of the VFOs and the channel modes of G have no lines in results.csv. Their values come from provenance.csv.
- Constant bytes are listed with position, size and SHA-256 instead of their content, because New puts default data of the CPS there.
- Added to the plan: `control.py`, `coverage.py`, `holdout.sh`, `final.sh`, `diffs.csv` (which bytes changed for each line of the results).
- Things I noticed that I remembered about the format are in `RECALLED.md`. None were used.

`run/` and `x/` hold logs and trial scripts. Nothing depends on them, except that `final.sh` and `holdout.sh` write to `run/`.

## SHA-256

```
b2158e2b38b135d84ae6fd573eb5606ee0c9b0ea2f69893db1510cd8328862fb  analyse.py
b557acf804b28be94b5f16e8189f84f86ae0f6e2aab8c135fadceda1d6364e8e  layout.json
b037f73d49e5f7af2e2154214c00738cbfc25bc7e9f6779bd093265445869a40  layout.md
47a0a62a9b8518e0976c72e4730706f339b433ae74a1bed77ad80b448b7f729a  make_decoder.py
e75bacb71f382a34fea388072ca47361138b60a76f8d38cd05c9184171c64cc7  decoder_template.py
71f11531d35df0e923d21d564d786380df84f5257c20192dd0c84fe12ee49a05  decoder.py
2009b4f9f846da3ea3f15fbfb07f1af951e0444144511fee66747ecadb0c7c29  selftest.py
93009f9d340c3717d814d698f21eb4fa24f519e04ba28dfb089c56e000df5199  selftest.txt
1202fd4b3666d2f8e5079ae0d96518c302ad9650dad4c24e448fab003a074dbe  control.txt
```
