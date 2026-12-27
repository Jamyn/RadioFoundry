# Departures from the locked plan

Written before the samples they affect were made. None of them comes from looking inside a `.g77` file.

| Section 5 | What changed | Why |
|---|---|---|
| C4 | "0 contacts" and "0 TG lists" are made by deleting them in the CPS, besides the import of an empty list. 0 zones can't be made | Importing a CSV with only a header leaves the default contacts, TG lists and zone in place |
| E2 | The password's own series runs with its switch on | The CPS doesn't offer the password while the switch is off |
| B12, FM Broadcast and AM | The channel without a name isn't there to set a mode on | The CPS leaves it out: 126 windows and 126 exported channels for 127 rows |
| E5 | The VFO's contact is also tested around number 256 | The CPS keeps only contacts 1 to 255 in the VFO. 256 saves the same file as no contact, 257 becomes 1, 499 becomes 243. The channel window keeps all 1024 |
| E5 | The DMR ID is the VFO's last test | Clearing it again doesn't give back the file from before, so later samples would carry a trace of it |
| B4, E5 | After typing a DMR ID in a window, the script clicks in another field | The CPS doesn't keep the ID otherwise, and saves the same file as before |
| E | The codeplug is saved before a value is read back from its window, not after | Opening a window can change the codeplug. A pilot then found no difference between the two orders in 24 cases |

## After the samples, before the derivation

| Section | What changed | Why |
|---|---|---|
| 3 | The open bundle also holds `NOTES.md` ([bundle-notes.md](bundle-notes.md)): samples whose Exported value doesn't say what was saved | Section 7 tells the derivation to use the exported value. For these samples that would be wrong. The notes come from windows, CSVs and hashes only, but were written by a session that had read the notes about the existing reader |
| 3 | The open bundle also holds `provenance.csv`, without the held-back samples | It says which steps made each sample, which sections A, E and H need. Section 6 describes it, but section 3 doesn't name it |
| 3 | The CSVs that our script wrote for the imports are left out | The plan gives the derivation the CPS's exports. The manifest holds what was entered |
| 4 | One more pilot, after the samples: `pilot_id.ps1` on the maintainer's PC, with the radio type GD77 | To find out why two DMR IDs came back wrong ([RESULTS.md](RESULTS.md)). Its files were hashed and deleted |
| 3 | The container is made with bubblewrap ([derive/box.sh](derive/box.sh)), from the PC's own system programs, not from an image | No Docker on the PC. `check_box.sh` tests it before every start |
| 3 | Model calls go through [derive/gateway.py](derive/gateway.py), which keeps each one, holds the token outside the container, and refuses web search, web fetch, MCP servers and files by link | Those run on the model provider's servers, so closing the network doesn't stop them |
| 3 | The task ([derive/PROMPT.md](derive/PROMPT.md)) was written by the session that made the bundle, which had read the notes about the existing reader | It holds the plan's steps and the names of the files to write, and says nothing about the format |

## After the derivation, before the check

| Section | What changed | Why |
|---|---|---|
| 8, step 6 | The derivation's files were committed by another session, unchanged, to [layout/](layout/) | The container has no git repository. That session had read the notes about the existing reader. `layout/DONE.md` holds the hashes that the derivation wrote itself |
| 3 | The transcript and the model calls are kept but not published; their hashes are in [layout/KEPT.txt](layout/KEPT.txt) | They hold parts of the samples, and with them the CPS's default data |
| 11 | GitHub also signs the hashes of the frozen files (`freeze.yml`) | It shows from outside the PC that they existed before the check |

## After the check

| Section | What changed | Why |
|---|---|---|
| 8, step 7 | The check program was corrected after its first run on the held-back samples, and run again | It looked up channel modes under the wrong channel. [check/RESULT.md](check/RESULT.md) has the evidence, which doesn't come from the decoder. The first output is kept |

## The reader

| Section | What changed | Why |
|---|---|---|
| 3 | The new reader was written by a fresh AI session from [layout/](layout/), the open samples, the bundle's notes, the guide and [pilot.txt](pilot.txt), in a current checkout of the repository | The plan names only the layout. The samples were used to test the reader, and `pilot.txt` shows which icon the CPS's numbers mean. The checkout holds RadioFoundry's spec of its own codeplug, which the output side needs. The session reports that it took no `.g77` position or encoding from it |
| 3 | A tool on the PC showed that session a few lines from the session that ran the check: that the layout and the older reader agree on nearly everything, that the samples back the layout where they differ, and that a user's file differs from the samples in four areas | Not intended, and reported by the session itself. The lines held no position, encoding or value. All but the APRS part of the reader was written before |
| 3 | The reader takes accented letters in channel names as Latin-1, which the frozen layout doesn't say | A review of the reader found it in an open sample: `B12-A-f` has channels entered as é1, ü2 and ß3 ([make_samples.py](make_samples.py)), and the file holds 0xE9, 0xFC and 0xDF. The layout was compared with the CPS's CSV, which shows only `?` for them |
