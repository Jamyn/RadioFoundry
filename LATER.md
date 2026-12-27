# Learned after the freeze

[layout/layout.md](layout/layout.md) stays as it was frozen. This page adds what we found later, always with the evidence. Positions are in bytes, decimal.

## Accented and other characters

The frozen layout leaves this open for channel names and APRS texts, because it was compared with the CPS's CSV files, which show only `?` for many of them.
What was typed is in [make_samples.py](make_samples.py). What the files hold:

| Typed | Names of channels and contacts | Names of APRS configurations |
|---|---|---|
| é | E9 | A8 A6 |
| ü | FC | A8 B9 |
| ß | DF | Not kept (`?`) |
| Ж | 16 | A7 A8 |
| 中 | 2D | D6 D0 |
| € | AC | 80 |

- Names of channels and contacts keep the low byte of the character's Unicode number. So é, ü and ß read as Latin-1, and the others can't be recovered.
- APRS configurations use another encoding, with one or two bytes. The six results fit code page 936 (GBK). That is a guess from six characters, and may depend on the computer: the samples were
  all made on GitHub's Windows runners.
- Samples: `B12-A-f` (channels 118-123), `D1n-1-f` (contacts 117-122), `D5-2/D5-020-f`, `D5-3/D5-021-f`, `D5-3/D5-143-r`.

## The CPS's CSV files

- The CPS puts a tab in front of a name that looks like a number. The tab isn't in the `.g77` file ([check/RESULT.md](check/RESULT.md)).
- It exported one APRS frequency, entered as 560.89625, as 560.00000. The file holds the number that was entered (held-back sample `F1-18`, configuration 5).

## Still open

- Files from other versions of the CPS, and what a radio may change in a codeplug.
- Everything listed under "Unknown" and "Constant" in the frozen layout.
