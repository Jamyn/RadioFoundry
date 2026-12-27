# The samples that count

Run [51912383591](https://github.com/Jamyn/RadioFoundry/actions/runs/51912383591), commit `b4902475`. Earlier runs were trials and aren't used.

- 27 groups, each made on two runners: 7,761 files listed (4,317 `.g77`, the rest CSV exports), and every hash is the same in both copies.
- The five tables in `run/` are signed by GitHub. Unpack one and check it with `gh attestation verify hashes.csv -R Jamyn/RadioFoundry`.
  `run/attestation.jsonl` is the signature, for checking without GitHub's copy.
- All 7,761 files in the encrypted archives were decrypted and match `hashes.csv`.
- The held-back groups F and H6: only names and hashes until the check, their tables are in `run/held-back/` since then.
- The layout: [layout/layout.md](layout/layout.md). The check on the held-back samples: [check/RESULT.md](check/RESULT.md). An audit of the derivation: [AUDIT.md](AUDIT.md). How the layout compares
  with the older reader and RadioFoundry's spec: [comparison/COMPARISON.md](comparison/COMPARISON.md).
- A1, made again on another day on two runners, gave the same 3 files: run [52030376794](https://github.com/Jamyn/RadioFoundry/actions/runs/52030376794), commit `990bd399` (PLAN.md, section 7).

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

## DMR IDs that are whole millions

The CPS's windows can't show a DMR ID that is a whole number of millions. Our typing isn't the cause: the same happens to IDs that came in by CSV
and were never typed ([pilot_id.txt](pilot_id.txt), `pilot_id.ps1`). Tested: 1000000, 2000000, 3000000, 10000000 and 12000000. The neighbours 999999, 1000001,
1100000, 9999999 and 10000001 are fine.

| Where | What happens to a whole million |
|---|---|
| Channel ID imported by CSV | Kept, and exported correctly, also after its window was opened and closed. The window shows a blank |
| Channel ID or VFO ID typed in the window | Lost when the cursor leaves the field: the channel exports `None`, and in the VFO 1000000 and 2000000 save the same file |
| "DMR ID and callsign" | Shows 00000001 when opened again. 1000000, 2000000 and 10000000 save different files. No CSV holds this ID, so the CPS can't confirm what was saved |

Six samples are affected: E1-0029, E1-0030, E5-A-D-0370, E5-A-D-0371, E5-B-D-0370 and E5-B-D-0371. Don't use them as samples of the number typed, nor
E1-0029 and E1-0030 as samples of 1. The CSV samples of 1000000 and 10000000 (B4, D1) are good.
Test 1000000 made on the maintainer's PC gave the same file as E1-0029.

One value was misread from a window in the first copy: E5-B-F-0293, APRS, shown as blank. The second copy read APRS7, as entered, and both saved
the same file.
