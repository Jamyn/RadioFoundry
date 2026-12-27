# The held-back check: rules

Written and pushed before the check is run (PLAN.md, section 8, step 7). `check.py` runs once on the held-back bundle with the decoder of
the tag `layout-frozen`. Its output is committed as it is, whatever it says.

It compares, for each of the 46 held-back samples (41 of F, 5 of H6):

- every CSV file the CPS exported, byte for byte, with the one the decoder writes;
- every value the CPS showed in a window (`windows.csv`), with the decoder's `windows.json`. This is the only place where FM Broadcast, AM, the VFOs
  and the settings can be seen. If a value was set twice, the last one counts.

**Passed** means: all 46 decoded, none refused, every CSV file equal, every window value equal.

**Not passed**: anything else. Each difference is listed. A refused sample is a failure too, although `layout/DONE.md` expects some for H6. A wrong value in a field
graded Shown means the layout is wrong. A wrong value in a field graded Partly shown is reported as a gap of that field.

Not compared, and counted in the output:

- values that the CPS did not offer (`not offered`: the power-on password while its switch is off);
- the edits of H6, which `windows.csv` lists one by one. Later edits can undo earlier ones, so H6 is compared through its CSV files;
- the notes in `windows.csv` that two files are equal;
- folders with CSV files but no `.g77`.

The check stops with an error if a file's hash is wrong, if the decoder isn't the frozen one, or if a sample has fewer than the six CSV files, so that nothing
can be skipped without notice. It was tried on the open samples first ([dry-run.txt](dry-run.txt)). They give the known result of `layout/selftest.txt`.
