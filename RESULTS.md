# The samples that count

Run [51912383591](https://github.com/Jamyn/RadioFoundry/actions/runs/51912383591), commit `b4902475`. Earlier runs were trials and aren't used.

- 27 groups, each made on two runners: 7,761 files listed (4,317 `.g77`, the rest CSV exports), and every hash is the same in both copies.
- The five tables in `run/` are signed by GitHub. Unpack one and check it with `gh attestation verify hashes.csv -R Jamyn/RadioFoundry`.
  `run/attestation.jsonl` is the signature, for checking without GitHub's copy.
- All 7,761 files in the encrypted archives were decrypted and match `hashes.csv`.
- For the held-back groups F and H6 only names and hashes are here.
- **Provisional** until A1 has been made again on another day (PLAN.md, section 7).

## Where the CPS gave back something else

Counted in `results.csv`, 101,500 lines. None of this comes from looking inside a `.g77` file.

| What | Result |
|---|---|
| Names over 16 characters (APRS 8, Via 6, APRS comment 24), DTMF codes over 16 | Cut |
| Rows without a name | Left out; the others keep their numbers |
| Fields that don't belong to a channel's mode, such as Colour Code on an analogue channel | Exported blank |
| Latitude and longitude very close to 0 | Exported as 0. Values beyond 90 or 180 become 90 or 180 |
| A comma in an APRS name, Via or comment | The export has no quotes, so the columns after it shift. Read these rows with care |
| `ß` in an APRS text | `?` |
| Channel DMR ID 99999999 from a CSV | 16113919 |
| First Digit Delay 0 | 100 |
| VFO contact 256 to 1024 | Saved as the number modulo 256, 0 being no contact |
| VFO B's contact | The window always shows N/A when opened again. The saved files differ in the same pattern as VFO A's |

## Not explained

- DMR ID 1000000 and 10000000 typed in a window. VFO A and B show a blank afterwards and save the same file as a cleared ID. "DMR ID and
  callsign" shows 00000001 for both, but saves two different files. Both runners agree. A CSV import keeps both numbers in a channel and in a
  contact, and other numbers of 7 and 8 digits work in the window. Don't take these six samples (E1-0029, E1-0030, E5-A-D-0370, E5-A-D-0371,
  E5-B-D-0370, E5-B-D-0371) as samples of the number typed.

One value was misread from a window in the first copy: E5-B-F-0293, APRS, shown as blank. The second copy read APRS7, as entered, and both saved
the same file.
