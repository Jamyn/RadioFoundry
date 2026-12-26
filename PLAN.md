# Test plan: deriving the .g77 layout from generated files

The objective is to work out the file format, not the software. The CPS is used only as a tool that writes files; how it works inside is
not studied.

Goal: describe the `.g77` file well enough to import it, using only files that a script made with the OpenGD77 CPS. Every statement
about the layout must point to the samples that show it. The outcome is an importer developed from those files, with a set of test files that
anyone can make again, and with nothing in it that would stop RadioFoundry from publishing it under its MIT license.

This plan is committed before the samples it describes are made. It says what will be generated, how the layout is worked out, and
what counts as success. The pilot in section 4 is done, and the plan is locked with the tag `plan-locked`.

## 1. Sources

Allowed:

- the CPS's own windows, and the files it saves and exports;
- the public guide "CSV Export and Import Features" (`OpenGD77_CPS_CSV Features.pdf` on opengd77.com, SHA-256
  `47d9235ed7e8246754f77f4c69a16740d3f8788bfde218bbbdbaac3cab40b408`).

Not allowed: OpenGD77 source code, decompiling or searching inside the CPS's program files, other descriptions of the format, other
readers of it, and codeplugs from users.

Pinned software: installer E2026.05.26.01, SHA-256 `74b5d81e1076d3213ce3ecc57b112601a9502b33ae43ec1b6543447887a3ca18`;
`OpenGD77CPS.exe`, SHA-256 `3836ef164bae1f128793d5bdd5e92e4b6c7620c69eae6191fe7dd1e1773b07d3`.

The guide is from 2023. It lists only Digital and Analogue channels and doesn't mention `APRS.csv` or the channel columns APRS, Latitude,
Longitude and Use Location. For those, the CPS itself is the source: section 4 finds the words it uses.

## 2. What we disclose

- A `.g77` reader already exists on another branch of this fork. It was based on one file from a user and on RadioFoundry's spec. It is
  not an input here, and is only compared with the result at the end (section 8).
- The AI session that wrote this plan and the generator had read that reader and part of that spec. It must not do the derivation.
  It had also loaded notes about other radio firmware. The samples below are chosen from the CPS's windows and the public guide, not from
  the layout.
- Development samples were made earlier, on a PC and in this branch's public runs, to get the generator working. They were hashed and never
  analysed. They are not evidence and are not used.
- OpenGD77's source is public, so an AI model may have seen it in training. That can't be ruled out. This is why the layout must come
  out of a script that reads the samples, and why anything the samples don't show is reported as unknown.
- This shows how the layout was obtained. It can't prove that nobody ever read the source.

## 3. Roles

| Role | Sees | Produces |
|---|---|---|
| Generator | The CPS, the guide, this plan | Input CSVs, samples, hashes, log |
| Preparer | The encrypted samples and the attested hashes | Two bundles: the open samples (A-E, G, H0-H5) for the derivation, the held-back ones (F, H6) for the check |
| Derivation | The open bundle, the guide, this plan | Analysis script, decoder and layout |
| Check | The held-back bundle and the frozen decoder | Pass or fail, with every mismatch |
| Reader | The frozen layout | Import code and tests |

The preparer is a script, not a person or an AI session. Each sample is made on two GitHub runners. Both must log the same hash, and that list is
attested. The second runner's files leave it only encrypted, with a public key whose private key is on the maintainer's PC; the open and the
held-back samples are separate archives. The preparer decrypts them, stops unless every hash matches the attested list, and writes the
bundles. The open bundle holds the samples, the CPS's CSV exports, and the manifest and results of section 6. The generator and anything about
the held-back samples are never in it.

The derivation runs in a container that holds only its inputs. Web access, memory and plugins are off, and only the model's own API is
reachable. The full transcript is kept.

## 4. Survey and pilot

The generator can already do File > New, save, and import and export CSVs. Before the inputs are written, a survey run on a GitHub
runner lists every settings window, for each of the three choices under **Radio type**: field names, choices, maximum lengths and
default values. It changes only the radio type, and adds one APRS configuration to see its editor. The result is committed as `survey.txt`, with every choice of every list written out.

For fields that the guide doesn't cover, a discovery step sets each choice in its window, exports the CSVs, and records the CPS's own wording.
The FM Broadcast and AM baselines come from this.

A throwaway pilot then tries every action that hasn't been tested yet: Open, Append, changing the radio type, opening a channel's own window,
and typing into each settings window. Pilot files are deleted and never analysed. The plan is locked after it.

The survey has been run ([survey.txt](survey.txt), GitHub Actions run 51889540231). The order of controls on the same line can differ between
sections. What it showed:

- All 13 windows have the same fields, choices and defaults under the three radio types.
- APRS has settings that `APRS.csv` has no column for: Beaconing Silently. Transmit QSY can't be ticked until a Tx frequency is entered.
- The Contacts window offers only Group Call and Private Call. A contact's own window also has All Call.
- The survey did not open a single channel's own editing window. The pilot does.

The pilot has been run too ([pilot.txt](pilot.txt), GitHub Actions run 51896458348). What it showed:

- Open, Append, typing into the settings windows and typing into the APRS editor work. Values are still there when the window is opened again.
- Open followed by Save gives an identical file.
- The radio type takes effect (the CPS marks it in its menu) and is kept after New and after a restart. A blank codeplug is byte for byte the
  same under all three types.
- **FM Broadcast and AM exist only in the window and in the `.g77`.** The CSV export writes `Analogue` for Analog, FM Broadcast and AM. An import
  with `FM Broadcast` or `AM` as the channel type gives an Analog channel, and so does an Append over a channel that had one of these modes. Saving
  and opening the `.g77` keeps the mode.
- Opening a VFO's or a channel's window and closing it changes the file. Opening the channel table, contacts, TG lists, zones or APRS doesn't.
- Deleting, moving, renaming and adding work in the CPS's windows. TG lists are deleted from the right-click menu of the tree, which needs the
  real mouse and so runs only on GitHub. The first zone and the first channel can't be deleted in their own windows; the channel table does
  delete the first channel.
- A contact has a window of its own, opened from the tree, for its name, ID, type (All Call too) and TS override. Opening it doesn't change the file.
- New clears everything: after an import that fills a list, New gives the same file as in a CPS that was just started. Samples made one after
  another don't affect each other.
- The CPS's message after an import can show a wrong number. It once said 8 APRS configurations when the export and the file had none. Rows are
  counted in the export, never taken from the message.
- An import changes the file even when nothing was edited, but the same import always gives the same file. After an import, a codeplug with one
  contact deleted is not the same file as an import of its own export, while an unedited one is. So an edit leaves something that the CSVs don't
  show. Section H looks for it.
- The CPS's wording for the columns that the guide leaves out: latitude and longitude are decimal degrees with a minus sign, Use Location is
  `Yes` or `No`, and the channel's APRS column holds the configuration's name or `None`. In `APRS.csv` the icon, icon table, ambiguity and baud
  rate are the position in the window's list, counted from 0, and the switches are `True` or `False`.
- Frequencies are kept from 80 to 282 MHz and from 380 to 564 MHz, in FM Broadcast and AM too. Other values are moved to the nearest edge.
- In a VFO, tones, squelch and bandwidth can only be set in Analog mode, and the DMR fields only in Digital mode. Going back to the first value
  gives back the same file, so values can be tried one after another without New.

The windows:

| Window | Fields | In the CSVs? |
|---|---|---|
| Channels | Analog, Digital, FM Broadcast and AM; the CSV columns | Yes, except Force DMO and the difference between Analog, FM Broadcast and AM |
| Contacts, TG lists, zones, DTMF contacts | As in the CSVs | Yes |
| APRS configurations | Name, SSID, two via paths, icon (2 tables of 94), comment, position masking (8 choices), fixed position, Tx frequency, Transmit QSY, Beaconing Silently, baud rate (2 choices) | Yes, except Beaconing Silently; not in the guide |
| VFO A, VFO B | A channel's fields, plus Offset Step (8 choices) | No |
| DMR ID and callsign | DMR ID, callsign | No |
| Boot screen | Display mode, lines 1 and 2, power-on password and its switch | No |
| Band limits | VHF and UHF, low and high | No |
| DTMF settings | Rate, first digit delay and duration, `*`/`#` duration, tail | No |

If the survey finds a field that this plan doesn't cover, it is added to section 5 before the plan is locked.

## 5. Samples

All data is made up. IDs, names and callsigns are invented; callsigns use forms that are not issued. Every row has a name that says
which experiment it is.

Three rules apply to every one-field experiment:

- **One change.** A row or file differs from its baseline in one field, plus two that always vary between rows: the name and the channel
  number. Those two are worked out first, from B12 and C1-C3, and their bytes are left out when the other experiments are read. There is a
  baseline row at the start and at the end.
- **Windows have their own baseline.** Opening a VFO's or a channel's window and closing it again changes the file, also when nothing is
  edited. An experiment made through a window is therefore compared with a file where the same window was only opened and closed.
- **Two places.** Row experiments are made twice, the second time in reverse order. A real field moves with its row, and a coincidence
  doesn't.

Everything except A2, G and three of the F1 samples uses the radio type MD-9600/RT-90, MD-UV380/RT-3S, DM-1701/RT-84, MD-2017/RT-82. The three
types have the same fields. Windows is set to en-US in every run and the setting is logged, because the guide says the CSV separators follow it.

Counted before the lock: about 4,300 `.g77` files per copy, 9 hours of CPS time, divided over 27 jobs that run at the same time.

### A. Controls

| ID | Sample | Question |
|---|---|---|
| A1 | New, saved twice; again after a restart; again on another runner on another day | Which bytes change by themselves? |
| A2 | New under each radio type | Does the layout depend on the radio type? |
| A3 | The same CSVs imported after New, and over a full codeplug | Is old data left behind? |
| A4 | Save, open, save | Does opening a file change it? |
| A5 | Import, then Append of an empty set | Does Append change records it doesn't touch? |

### B. Channel fields

Baselines: one Digital, one Analogue, one FM Broadcast, one AM. Every experiment below is made on all four, also where the field seems not to
apply to that type: the export then shows whether the CPS keeps, changes or drops the value.

A CSV can't carry FM Broadcast or AM. Those rows are imported as Analogue, and the mode is then set in each channel's window as the last step
before saving. They are compared with a baseline row made in the same way. Three Analogue controls show what the window itself does: untouched,
opened and closed, and switched to FM Broadcast and back. Because the CSV can't confirm the mode, it is read back from the window after Open, and
`results.csv` takes that value.

A field the guide doesn't describe (FM Broadcast, AM, APRS, latitude, longitude, use location) gets more values, not fewer: every choice of a
list, and for a number the values in the table plus 50 spread evenly over the accepted range.

| ID | Field | Values |
|---|---|---|
| B1 | Rx and Tx frequency, each alone | Each decimal digit position taken through 0-9 where the band allows; lowest and highest accepted; steps of 0.00001 MHz |
| B2 | Bandwidth, timeslot, colour code, channel type | All |
| B3 | Contact, TG list, APRS | None, first, second, last; for APRS, every configuration in a full list |
| B4 | DMR ID override | None, 1, each power of two, each power of ten, highest accepted |
| B5 | Talker alias, timeslots 1 and 2 | All 4 choices each, and all 16 pairs |
| B6 | Rx and Tx tone, each alone | All 217 choices, in a file of their own |
| B7 | Squelch, power | All 22; all 11. In the window several power choices have the same text, so they are picked and recorded by their position in the list |
| B8 | TOT | All 34 values, 0-495 in steps of 15 |
| B9 | Yes/No and On/Off fields | Each alone, then every pair |
| B10 | Latitude, longitude, use location | Zero, both signs, each decimal place, both limits |
| B11 | Force DMO, through the window | On, off |
| B12 | Channel name | Lengths 0-20; every printable ASCII character; some accented and non-Latin ones; leading and trailing spaces. In a file of their own, with nothing referring to them |
| B13 | Pairs of different fields | Rows chosen so that every pair of choices from two different fields appears together at least once. Fields: bandwidth, timeslot, colour code, talker alias 1 and 2, squelch, power, TOT, the Yes/No and On/Off fields, and 12 tones for each of Rx and Tx (None, the lowest and highest CTCSS, three others, and three DCS codes in both polarities). For Digital these are the fields that a Digital channel has, for the other three modes those of an Analogue one; what the CPS does with the rest is seen in B2-B7. Made for Digital and Analogue through the CSV, and for FM Broadcast and AM with the mode set in the window |

For B13 the rows are picked by a script from a fixed seed, and a test checks that no pair is missing. Pairs that the CPS doesn't keep, as the
export shows, are listed.

### C. Position and capacity

| ID | Sample | Question |
|---|---|---|
| C1 | All 1024 channel numbers used; also 1-1023, the guide's limit | Where is each record? |
| C2 | Only channel 1; only 1023; only 1024; only the powers of two | How is an unused channel marked? |
| C3 | Two channels swapped | Do references follow the number or the order in the CSV? |
| C4 | Contacts, TG lists, zones, DTMF contacts and APRS: 0, 1, 2, and the most the CPS accepts | Where is each record, and what are the limits? |
| C5 | References to the first, 255th, 256th, 257th and last item of a list | How wide is a reference? |

The pilot found the limits by importing too many rows. The CPS keeps the first ones in order, drops the rest without saying so, and shows no
other popup:

| List | Kept |
|---|---|
| Channels | 1024 (the guide says 1023) |
| Contacts | 1024 |
| TG lists; members in one | 76; 32 |
| Zones; channels in one | 68; 80 |
| DTMF contacts | 63 |
| APRS configurations | 8 |

These are limits of the import. Whether the file has room for more is for the derivation to say.

### D. Lists

| ID | Sample | Values |
|---|---|---|
| D1 | Contacts | Group, Private, AllCall; TS override Disabled, 1, 2; IDs as in B4; names as in B12 |
| D2 | TG lists | 0, 1, 2, 31, 32 members; the same members in another order; a contact twice; names as in B12 |
| D3 | Zones | 0, 1, 2, 79, 80 members; the same members in another order; a channel in two zones and twice in one; names as in B12 |
| D4 | DTMF contacts | Each of `0123456789ABCD*#`; lengths 1 to the highest accepted; names as in B12 |
| D5 | APRS configurations | Every column alone: all choices, texts as in B12, frequencies as in B1, positions as in B10, other numbers at every value up to 256 choices and 50 spread evenly above that |

### E. Settings that aren't in the CSVs

These are typed into the CPS's windows, one value per file. The values are tried one after another. After each field the first value is entered
again, and that file must be the same as the one at the start; if not, the run says so and the difference is a result.

| ID | Window | Values |
|---|---|---|
| E1 | DMR ID and callsign | IDs as in B4; callsign lengths 1-8 |
| E2 | Boot screen | Both modes; line lengths 0 to the highest accepted; password `000000`, `123456`, `999999`; its switch |
| E3 | Band limits | Each of the 4 numbers alone, 2 values each |
| E4 | DTMF settings | Each field alone: lowest, middle, highest accepted |
| E5 | VFO A and VFO B | Every field alone: every choice of a list, both states of a switch, frequencies as in B1, other numbers as for channels; in all four modes, as far as the CPS offers the field in that mode |
| E6 | APRS configuration | Beaconing Silently on and off, with each of: no Tx frequency, a Tx frequency, Transmit QSY on |

### G. Other radio types

One file with all baselines and one row for each value of B2, B5, B7 and B9, and full lists as in C4, is made under each of the three radio types. Three of the F1
codeplugs are also made under each type; they are held back with the rest of F. If G or A2 shows any difference beyond the bytes that A1 lists, sections B to E are made in full
for that type too. Otherwise the layout is reported as the same for all three.

### H. Edited codeplugs

Real codeplugs have been changed many times. These start from one codeplug with 20 items in every list, and make one kind of change in the CPS's
own windows. The starting codeplug is itself made by an import, because an import changes the file even when nothing was edited. Each result is
compared with the codeplug before the change, and with an import of its own CSV export in which the same windows were opened and closed. An
unedited codeplug goes through the same steps as a control and must come out identical.

| ID | Change | Question |
|---|---|---|
| H1 | Delete the first, a middle and the last channel; then all but one | Is old data left behind, and how is a deleted record marked? |
| H2 | The same for contacts, TG lists, zones and APRS configurations, also ones that are in use | What happens to a reference to something deleted? |
| H3 | Move zones up and down; move members in a zone and in a TG list | What does the order depend on? |
| H4 | Give a channel, contact, TG list and zone a shorter name | Are the old characters left behind the new name? |
| H5 | Add an item after deleting one | Is the freed place used again? |
| H6 | 5 codeplugs with 50 random edits each, from the seeds 31-35 | Held back with F |

### F. Held back

| ID | Sample |
|---|---|
| F1 | 20 codeplugs with random valid values in every field that the CSVs carry, from the fixed seeds 1-20, with different numbers of channels, contacts, lists and zones |
| F2 | 5 codeplugs that also have random values in the windows of section E, and channels of all four modes, seeds 21-25 |
| F3 | 10 codeplugs with channels of all four modes mixed and random values in every channel field, seeds 41-50 |

F and H6 are made in the same run as the rest. Its hashes are published, but the files and their inputs are not given to the derivation. The seeds
are public, so the check only means something because the derivation has no generator, no CPS and no network to make them with.

## 6. Manifest and results

`manifest.csv` has one line for every value we test. The generator writes it, and logs its hash, before the CPS imports or is given any of
those values.

| Column | Content |
|---|---|
| Sample, File, Row, Name | Where the value is: the sample, the CSV file and its data row, and the row's name. For a value typed into a window, File is the window's name and Row is empty |
| Test | The ID in section 5 |
| Field | The CSV column or the window's label |
| Baseline, Entered | The baseline's value, and the one we entered |

`results.csv` is the same table with two more columns, filled in after the CPS has run:

- **Exported**: the value in the CPS's own CSV export, or read back from the window.
- **Result**: `same`; `reformatted` (the same value written differently, such as 67 and 67.0); `changed`; `dropped` (blank, or back to the
  baseline); `missing` (the row or column is gone).

Every other cell of every CSV file is compared too. One that comes back different gets a line of its own, marked `untested cell`, so side effects
show up. A manifest that doesn't match the input file stops the run.

The `.g77` side is added in two steps, because its values can't be read before the layout is known. The analysis script first writes, for each
line, which bytes differ from the baseline. The frozen decoder then adds what the `.g77` holds. The final table shows what we entered, what the
CPS exported and what the `.g77` holds on one line.

Both files are published. Those for the held-back samples (F and H6) are published only after the check.

### Provenance

`provenance.csv` has one line for every file the CPS writes, `.g77` and CSV. The generator writes the line when the file is saved.

| Column | Content |
|---|---|
| File, SHA-256, Bytes | The file's name, hash and size |
| CPS version, CPS SHA-256, Installer SHA-256 | The program that made it |
| Radio type, Locale | The settings it ran with |
| Input settings | Every step since File > New or Open: the CSV set that was imported, the windows that were opened, and each value entered |
| Input SHA-256 | One hash for each CSV set or opened file that went in. For a CSV set it is the SHA-256 of a list with a line `name hash` for each file, sorted by name |
| Commit, Run | The generator's commit and the GitHub run |

For the held-back samples only the names and hashes are published at first; the lines with their input settings follow after the check.

A run fails if a file has no line, has two, has a wrong hash, or has an empty cell. Only Input SHA-256 may be empty, for a file made from New alone. Test files that a reader's tests use later keep their line from
this table. A test that builds its own bytes names the samples that its layout facts come from.

## 7. How samples are accepted

- Each sample is made twice, on two runners. The hashes must match. If some don't, only the derivation may look at which bytes differ.
- A1 is made once more on another day. Until then the samples count as provisional.
- The CSV export of each sample is compared with its input (section 6). Where the CPS changed or dropped a value, the exported value is the one
  the derivation uses.
- For section E, the script closes and reopens the window after every value and reads it back. The last file of each series is also opened and
  read back.
- A popup the script doesn't know stops the run.
- The installer comes from the build cache, and its hash is checked in every job, because some runners couldn't reach the CPS's site.

## 8. Working out the layout

1. The analysis script reads the samples and the manifest and prints the layout. A second run must print the same. The script holds no
   positions, record sizes or signatures. It holds only general encodings to try: integers in both byte orders, decimal digits packed in
   bytes, bit fields, scaled numbers, and text.
2. As a control, the script also reads copies of the samples with a random number of bytes added at the front. Every position it reports must
   move by that number. A position that was written into the script, or remembered, wouldn't.
3. Each field is reported with its position, size, encoding, allowed values, and the sample rows that show it.
4. Each field gets a grade:
   - **Shown**: every value tried fits, in both places, and no other field explains it.
   - **Partly shown**: some values weren't tried or weren't accepted. The gap is named.
   - **Unknown**: the bytes change, or hold data, and we can't say why.
5. Every byte that differs between any two samples must belong to a field or be listed as unknown. Bytes that never change are listed as
   constant, with their position, and no meaning is claimed for them.
6. The layout and a decoder generated from it are committed. From then on both are frozen.
7. The check decodes the held-back samples (F and H6) with the frozen decoder and compares them with the CPS's own CSV exports and typed values.
8. Only then is the layout compared with the existing reader and RadioFoundry's spec. Each difference is explained in writing. The frozen
   layout is not changed to match them.

If the check fails, the failure stays in the record. A corrected layout is a new version, and it is checked with new held-back samples from
seeds that haven't been used.

## 9. Success

- All held-back samples (F and H6), under every radio type tested, decode with no wrong value in a field graded Shown.
- Every field in the CSVs is Shown, or its gap is named.
- A reader built from the layout refuses files it can't be sure about, instead of guessing.
- Someone else can run the generator and the analysis and get the same hashes and the same layout.

The CPS never reads a radio here, so these samples can't show what a codeplug read from a radio may hold besides what the CPS writes. That
is named as a gap.

Not a goal: writing `.g77` files, the DMR ID database, themes, firmware or calibration, and files from other CPS versions. A file from
another version is tested afterwards, and the result is reported separately.

## 10. Safety

The script may only use the menu items it needs: New, Open, Save, the CSV items, Radio type, the Setting windows with
their Add, Delete, Up, Down and Next buttons, and Delete in the tree's right-click menu. It never uses
Program > Read or Write, Firmware loader, Calibration, Download callsign database or "Lookup Id for Callsign". No radio is connected.

## 11. Record

Commits are pushed in this order, so GitHub shows the sequence: plan, survey, locked plan, inputs and generator, hashes and log, analysis script and
layout, check result, comparison, reader.

Kept for each run: the commit, the run's log, `provenance.csv`, `manifest.csv` and `results.csv`, and a signed GitHub attestation for
`provenance.csv`. Logs are saved outside GitHub too, because it deletes old ones.

The `.g77` files are not published, because New puts the CPS's own default data in them. The encrypted archives (section 3) are deleted after a
few days. Anyone else can make the files again with the generator and check them against the attested hashes.

Any departure from this plan goes in `DEVIATIONS.md` with the reason, before the result it affects is known where that is possible. This
file isn't edited after it is locked.
