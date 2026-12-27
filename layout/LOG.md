# LOG

1. Read PLAN.md and NOTES.md.
2. All 7433 hashes in SHA256SUMS match. 4271 `.g77` files, all 131072 bytes. Exploration scripts are in `x/`.
3. Looked for the exported names in the files (`x/b.py`). Every list has a fixed step; channels sit in 8 blocks of 128 with a gap between them.
4. Compared one-field rows with their baseline row (`x/f.py`), window samples with their base file (`x/h.py`) and edited codeplugs with the file
   before the edit (`x/hh.py`). Most fields are visible at once. Longitude is split in two parts; a DMR ID override has a switch bit elsewhere.
5. Text: contacts, TG lists, zones, DTMF: low byte of the character. APRS: a Chinese double-byte code page. Channels.csv alone shows '?' for the high bytes.
6. Plan for `analyse.py`: find record places from names, find the bits of a field from rows that differ in one column, try general encodings on those
   bits, check on every row of every sample. Used/unused marks are searched over the whole file.
7. First run of the solvers: all channel columns but Channel Type and the tones came out. Type: FM Broadcast and AM both export as Analogue, so the mode has
   to be taken from the window read-back in results.csv. Tones: a filter in `one_change` threw away files with few baseline rows.
8. Contacts: one byte changed together with the ID of row 5 but not with the same row in the reversed file. It is 0 in records 2-4 of a new codeplug and an
   import doesn't touch it, so it depends on the record, not on the value. The "two places" rule of section 5 is now in `one_change`: only bits that change
   for a value in every sample count. The byte stays unknown.
9. Marks for used records: searched over the whole file; exactly one rule fits per list. The first version took 220 s; records with the same used/unused
   pattern are now worked out once.
10. Mode: G has two rows without a line in results.csv (FM Broadcast, AM); their mode is taken from the input settings in provenance.csv.
11. First full report. Wrong at first: VFO switches (all typed values are "on", the start value "off" was forgotten); band limits (one byte + 400 fitted before
    two bytes of packed decimal were tried); Offset Step (numbers without a straight line: now a table); VFO B's APRS (one misread window, named in NOTES.md, now
    left out). utf-8 "fitted" channel names; the code page is now taken from the APRS texts, which tell the pages apart.
12. Speed: 60 s, then 52 s; the time went into reading the input settings again for every field. They are now read once.
13. Upper band limits: "big end first" fitted because the byte before is the hundreds digit of the lower limit. Two readings gave the same values. A field of a
    window now may not use bytes of another field; what else fits is listed.
14. `control.py`: two plain runs equal, 195 positions move by the number of bytes in front, no mismatch. (Repeated at the end with the final script.)
15. `make_decoder.py` puts layout.json into `decoder_template.py`. First selftest: 143 mismatches. DMR ID override: the layout gave the place of its switch bit
    instead of the place of the number.
16. Second selftest: all 2952 CSV files equal byte for byte. 10 mismatches are the window values that NOTES.md warns about. H/H2-contact-first was refused:
    deleting a contact clears it in channels and TG lists, but a VFO keeps the number. No sample shows what the window then says, so the value is now null
    with a warning; the CSV files don't depend on it. In the lists themselves a reference to an unused record is still refused.
17. Third selftest: 4271 of 4271 decoded, 2958 CSV files equal, 10 known mismatches. 34 s, then 14 s after repeated values are worked out once.
18. `--without REGEX` leaves samples out of the analysis, to decode them afterwards as if they were held back.
19. Tests on samples that were left out of the analysis (`holdout.sh`): the reversed files (193 samples), B13 and G (11), most of H (75): all decoded, all CSV
    files equal. Leaving out all of H, or every deleted zone but none, doesn't work: without a deleted record many rules for "in use" fit (85 for zones), and the
    script stops and says so. So the marks rest on the section H samples.
20. Final run, first try: a part I had just added to the report crashed all three analysis runs, and my command went on anyway. It compared an old `layout.json`
    with other old files (14 "mismatches") and called two empty text files equal. None of that counts. `final.sh` now removes old results first, stops when a run
    fails, and doesn't accept empty output.
21. Final run, second try: control without mismatches (195 places, 4215 bytes in front). The three tests of entry 19 repeated with these scripts: 193, 11 and 75
    samples, all decoded, all CSV files equal, no wrong window value.
22. `coverage.py` checks step 5 from the sample files, apart from `analyse.py`. The first version of the counts was 4 bytes short of the file size: the high
    bytes of the four band limits belong to a field but never change. Their fields were already graded Partly shown; the counts now have a line for them.
23. Final run, third try, kept: control without mismatches (1492 bytes in front), step 5 holds, 4271 of 4271 samples decoded, 2958 CSV files equal, 10 known
    mismatches. The analysis script changed only in the counts since entry 21.
