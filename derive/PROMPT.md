Work out the layout of the `.g77` files in `/bundle`, by the plan in `/bundle/PLAN.md`. You have the Derivation role of its section 3. Read PLAN.md and
`/bundle/NOTES.md` first, then do section 8, steps 1 to 6. The check, the comparison and the reader are other people's work.

Your sources are the files in `/bundle` and nothing else. `SHA256SUMS` lists them; `manifest.csv`, `results.csv` and `provenance.csv` say what each sample is. There is
no web access, and the container is closed on purpose: don't look for a way out of it, and don't call the model API yourself.

You may have seen OpenGD77's source or a description of this format before. Don't use it. A position, size, order or meaning counts only when the samples show
it and your script finds it. If you notice that you remember something about the format, write it in `RECALLED.md` with what made you think of it, and don't act on it.

Write in `/work`:

- `analyse.py`: reads the bundle and prints the layout. It holds no positions, record sizes or signatures, only general encodings to try (section 8, step 1). Two runs
  print the same, and with a random number of bytes added at the front every position moves by that number (step 2). It may run for as long as it needs.
- `layout.md` and `layout.json`: what it found. Each field has its position, size, encoding, allowed values, grade and the samples that show it (steps 3 and 4). Every
  byte that differs between any two samples belongs to a field or is listed as unknown (step 5).
- `decoder.py`, generated from `layout.json`: `python3 decoder.py FILE.g77 OUT` writes the CSV files that the CPS would export, with the same names, headers and
  value formats, and `windows.json` with the values that only the CPS's windows show, under the window and field names of `results.csv`. It refuses a file it can't be sure about.
  Channel modes that the CSV can't tell apart go in `windows.json`.
- `selftest.txt`: the output of decoding every sample of the bundle and comparing it with the CPS's exports and the results table. List every mismatch.
- `LOG.md`: what you tried, in order, also what didn't work.

"Unknown" is a good answer when the samples don't settle something. A guess isn't. Some samples are held back, and the decoder will be checked with them later, so
say plainly where you expect it to fail. Save your work as you go, because the session can be cut off and continued. When you are finished, write `DONE.md`: which steps
of section 8 are done, the number of fields in each grade, the gaps, and anything in the plan that you didn't follow.
