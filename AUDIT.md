# Audit of the derivation

Done after the held-back check by another AI session, which had taken no part in the work. It read the scripts, the transcript, the bundle and the check.

**Result:** every position, size and byte order it tested comes out of the samples. It found no use of the web, of files outside the bundle, or of a way out of the container.

What it tested itself:

- `analyse.py` on samples changed in memory. With longer records and uneven gaps between blocks it found the new sizes and positions. With five fields stored in reverse
  byte order it reported all five as reversed.
- 23 fields read straight from the bytes of the samples: all as the layout says.
- The check program, run again: the same 449 differences.

What it criticised:

- **The model remembered some things before it searched.** It wrote them in [layout/RECALLED.md](layout/RECALLED.md) next to its first search: lists in banks with a bitmap in front, frequencies in
  packed decimal, tones whose top bits mean DCS and inverted. All three are in the layout. Each was then seen in the samples before it was used. That the memory had no influence can't be shown.
- **The transcript doesn't show what the model thought.** Most of its reasoning isn't recorded, so `RECALLED.md` rests on the model's own word.
- **The script came after a search by hand.** It reproduces the layout from the samples. It didn't discover it alone.
- **The control with added bytes** tests positions only, not record sizes or encodings.
- **Some fields are graded Shown on one sample:** the boot screen's display mode, the password's switch, and the VFOs' Force DMO.
- **The first text of the check's result claimed too much.** It is corrected.
- **The held-back samples lay on the same PC during the derivation**, outside the container. The container's own test found none inside.

Small corrections: `layout/KEPT.txt` says 103 model calls. It is 51 requests, 51 answers and a log. The container also held the PC's own system programs (`/usr`).
