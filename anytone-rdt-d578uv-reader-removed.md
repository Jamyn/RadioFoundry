<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 The RadioFoundry Authors -->

# What the copy holds and what was removed

`anytone-rdt-d578uv-reader-export.py` makes `tree/` from RadioFoundry commit `2483f4d95751021bd58f127d80553638598faade`. It takes only the files on its list. A cut line is
empty or has a neutral replacement, so all line numbers are the repository's. Make a patch for the repository with
`git diff -U1`: next to a cut line, more context doesn't match.

## What the tree holds

| Folder | Files |
|---|---|
| `.` | 2 |
| `LICENSES` | 2 |
| `core/app` | 1 |
| `core/codeplug` | 9 |
| `core` | 1 |
| `core/cps` | 6 |
| `core/debuglink` | 6 |
| `core/p25` | 1 |
| `core/radio` | 5 |
| `core/settings` | 2 |
| `core/storage` | 2 |
| `docs` | 1 |
| `docs/dev` | 2 |
| `docs/examples` | 2 |
| `docs/spec` | 5 |
| `docs/user` | 1 |
| `hal` | 26 |
| `site/i18n` | 4 |
| `site` | 1 |
| `site/static/css` | 2 |
| `site/static/js/codeplug` | 30 |
| `site/static/js/codeplug/sources` | 4 |
| `site/static/js` | 4 |
| `site/static/js/editor` | 14 |
| `site/static/js/flasher` | 12 |
| `site/static/vendor/tom-select` | 3 |
| `site/templates` | 2 |
| `site/templates/partials` | 1 |
| `site/tests` | 20 |
| `tests/host` | 1 |
| `tests/host/sim` | 2 |
| `tests/vectors` | 1 |

175 files in all. `core/`, `hal/` and `tests/` are what the tests' simulated radio (`cpsSim`) is built from,
and two files the tests read.

## Files that are not the repository's

| File | What it is |
|---|---|
| `site/static/js/codeplug/stock_tyt.js` | a stub: the TYT layout is left out |
| `site/tests/fixtures.py` | a shorter version: only the codeplug editor's fixtures, without the AnyTone radio in its list of radios |

## Cuts

Lines are those of the original file.

| File | Lines | Now | Reason |
|---|---|---|---|
| `docs/user/04-programming.md` | 290 | replaced | a detail of another maker's codeplug |
| `hal/board.h` | 157 | replaced | names a radio |
| `site/static/js/codeplug/detect.js` | 15 | replaced | about another maker's .rdt file |
| `site/static/js/codeplug/detect.js` | 88 | empty | about another maker's .rdt file |
| `site/static/js/codeplug/detect.js` | 94 | replaced | about another maker's .rdt file |
| `site/static/js/codeplug/detect.js` | 96 | empty | about another maker's .rdt file |
| `site/static/js/codeplug/detect.js` | 97 | replaced | about another maker's .rdt file |
| `site/static/js/codeplug/detect.js` | 108-110 | empty | a comment about the TYT layout |
| `site/static/js/codeplug/detect.js` | 150 | replaced | about another maker's .rdt file |
| `site/static/js/codeplug/detect.js` | 166 | empty | a comment about the TYT layout |
| `site/static/js/codeplug/open.js` | 61 | replaced | about another maker's .rdt file |
| `site/static/js/codeplug/open.js` | 132 | empty | a comment about the TYT layout |
| `site/static/js/codeplug/open.js` | 133 | replaced | a size of the TYT layout; the replacement never holds in this tree |
| `site/static/js/editor/app.js` | 653 | replaced | about another maker's .rdt file |
| `site/static/js/flasher/link.js` | 315 | replaced | about an AnyTone module |
| `site/static/js/flasher/link.js` | 316 | empty | about an AnyTone module |
| `site/static/js/flasher/readers.js` | 18 | empty | imports a firmware loader, which is left out |
| `site/static/js/flasher/readers.js` | 37-89 | empty | the reader that uses the firmware loader; the editor doesn't use it |
| `site/tests/codeplug-detect.test.mjs` | 17 | empty | imports the TYT layout, or its test fixture |
| `site/tests/codeplug-detect.test.mjs` | 22 | empty | imports the installer's restore, which is left out |
| `site/tests/codeplug-detect.test.mjs` | 23 | empty | imports the Tools page's converters, which are left out |
| `site/tests/codeplug-detect.test.mjs` | 24 | empty | imports the installer's codeplug step, which is left out |
| `site/tests/codeplug-detect.test.mjs` | 25 | empty | imports the TYT layout, or its test fixture |
| `site/tests/codeplug-detect.test.mjs` | 146 | empty | uses the installer's restore |
| `site/tests/codeplug-detect.test.mjs` | 147-148 | empty | uses the Tools page's converters |
| `site/tests/codeplug-detect.test.mjs` | 169-183 | empty | test of the installer's codeplug step |
| `site/tests/codeplug-detect.test.mjs` | 185-193 | empty | uses the TYT layout |
| `site/tests/codeplug-detect.test.mjs` | 197-238 | empty | uses the TYT layout |
| `site/tests/codeplug.test.mjs` | 19 | empty | imports the installer's restore, which is left out |
| `site/tests/codeplug.test.mjs` | 487 | empty | imports the Tools page's converters, which are left out |
| `site/tests/codeplug.test.mjs` | 1160-1173 | empty | uses the installer's restore |
| `site/tests/codeplug.test.mjs` | 1196-1203 | empty | uses the Tools page's converters |
| `site/tests/codeplugfiles.test.mjs` | 19 | empty | imports the Tools page's converters, which are left out |
| `site/tests/codeplugfiles.test.mjs` | 21-22 | empty | imports the TYT layout, or its test fixture |
| `site/tests/codeplugfiles.test.mjs` | 58-62 | empty | uses the Tools page's converters |
| `site/tests/codeplugfiles.test.mjs` | 68-69 | empty | uses the Tools page's converters |
| `site/tests/codeplugfiles.test.mjs` | 101 | empty | uses the Tools page's converters |
| `site/tests/codeplugfiles.test.mjs` | 122-203 | empty | uses the Tools page's converters |
| `site/tests/codeplugfiles.test.mjs` | 205-212 | empty | uses the TYT layout |
| `site/tests/codeplugfiles.test.mjs` | 235-247 | empty | uses the TYT layout |
| `site/tests/codeplugfiles.test.mjs` | 249-281 | empty | uses the Tools page's converters |
| `site/tests/codeplugfiles.test.mjs` | 283-311 | empty | uses the TYT layout |
| `site/tests/codeplugfiles.test.mjs` | 313-347 | empty | uses the Tools page's converters |
| `site/tests/codeplugfiles.test.mjs` | 362-371 | empty | uses the TYT layout |
| `site/tests/codeplugfiles.test.mjs` | 373-393 | empty | uses the Tools page's converters |
| `site/tests/editor-state-keys.test.mjs` | 41-60 | empty | runs tools/cps_fast.py, whose imports are left out |
| `site/tests/editor-state-keys.test.mjs` | 97-112 | empty | uses the fixture of lines 41-60 |
| `site/tests/editor-state-keys.test.mjs` | 213-259 | empty | uses the Tools page's converters |
| `site/tests/editor-state-keys.test.mjs` | 261-279 | empty | uses the fixture of lines 41-60 |
| `site/tests/editor-state-keys.test.mjs` | 289-296 | empty | uses the fixture of lines 41-60 |
| `site/tests/editor-state-open.test.mjs` | 9-10 | empty | imports the TYT layout, or its test fixture |
| `site/tests/editor-state-open.test.mjs` | 56-66 | empty | uses the TYT layout |
| `site/tests/g77.test.mjs` | 11 | empty | imports the TYT layout, or its test fixture |
| `site/tests/g77.test.mjs` | 14 | empty | imports the TYT layout, or its test fixture |
| `site/tests/g77.test.mjs` | 314-325 | empty | uses the TYT layout |
| `site/tests/qdmr.test.mjs` | 18 | empty | imports the Tools page's converters, which are left out |
| `site/tests/qdmr.test.mjs` | 519-536 | empty | uses the Tools page's converters |
| `site/tests/stock_baofeng.test.mjs` | 16 | empty | imports the Tools page's converters, which are left out |
| `site/tests/stock_baofeng.test.mjs` | 17 | empty | imports the installer's codeplug step, which is left out |
| `site/tests/stock_baofeng.test.mjs` | 211 | empty | test of the installer's codeplug step |
| `site/tests/stock_baofeng.test.mjs` | 374 | empty | uses the Tools page's converters |
| `site/tests/stock_baofeng.test.mjs` | 378-400 | empty | uses the Tools page's converters |
| `site/tests/stock_baofeng.test.mjs` | 402-449 | empty | test of the installer's codeplug step |

The texts of the page keep only the keys its code uses. The lines below are empty, except one that is replaced:

| File | Lines | Reason |
|---|---|---|
| `site/i18n/en.json` | 3, 34-281, 283-702, 704-1047, 1049-1069, 1078, 1081-1082, 1084-1085, 1088, 1090-1106, 1108, 1111-1113, 1115-1270, 1272-1349, 1351-1670, 2607-2706, 2708-2743, 2754-2757 | a text the editor page doesn't use |
| `site/i18n/en.json` | 1805, 1810-1811, 2480, 2487 | says something about a file or codeplug that is left out |
| `site/i18n/en.json` | 2538 | replaced: a detail of another maker's codeplug |
| `site/i18n/es.json` | 3, 34-281, 283-702, 704-1047, 1049-1069, 1078, 1081-1082, 1084-1085, 1088, 1090-1106, 1108, 1111-1113, 1115-1270, 1272-1349, 1351-1670, 2607-2706, 2708-2743, 2754-2757 | a text the editor page doesn't use |
| `site/i18n/es.json` | 1805-1806, 1811, 2480, 2487 | says something about a file or codeplug that is left out |
| `site/i18n/es.json` | 2538 | replaced: a detail of another maker's codeplug |
| `site/i18n/it.json` | 3, 34-281, 283-702, 704-1047, 1049-1069, 1078, 1081-1082, 1084-1085, 1088, 1090-1106, 1108, 1111-1113, 1115-1270, 1272-1349, 1351-1670, 2607-2706, 2708-2743, 2754-2757 | a text the editor page doesn't use |
| `site/i18n/it.json` | 1805, 1810-1811, 2480, 2487 | says something about a file or codeplug that is left out |
| `site/i18n/it.json` | 2538 | replaced: a detail of another maker's codeplug |
| `site/i18n/zh.json` | 3, 34-281, 283-702, 704-1047, 1049-1069, 1078, 1081-1082, 1084-1085, 1088, 1090-1106, 1108, 1111-1113, 1115-1270, 1272-1349, 1351-1670, 2607-2706, 2708-2743, 2754-2757 | a text the editor page doesn't use |
| `site/i18n/zh.json` | 1805, 1810-1811, 2480, 2487 | says something about a file or codeplug that is left out |
| `site/i18n/zh.json` | 2538 | replaced: a detail of another maker's codeplug |

## Accepted words

Lines of the tree that still name AnyTone, TYT or `.rdt`:

| File | Lines | Why |
|---|---|---|
| `core/codeplug/codeplug.c` | 115, 493 | names a file that is left out |
| `core/codeplug/codeplug.h` | 90 | names a file that is left out |
| `docs/dev/codeplug-editor.md` | 26, 76 | names a file that is left out |
| `docs/dev/codeplug-editor.md` | 75 | says that a TYT codeplug and RadioFoundry's are told apart, not how the TYT one is laid out |
| `docs/spec/codeplug-native.md` | 41, 65 | names a file that is left out |
| `site/i18n/en.json` | 2474, 2485, 2486 | names a radio |
| `site/i18n/es.json` | 2474, 2485, 2486 | names a radio |
| `site/i18n/it.json` | 2474, 2485, 2486 | names a radio |
| `site/i18n/zh.json` | 2474, 2485, 2486 | names a radio |
| `site/static/js/codeplug/detect.js` | 3, 15 | names a file that is left out |
| `site/static/js/codeplug/detect.js` | 4, 86, 87, 94 | names a radio |
| `site/static/js/codeplug/detect.js` | 158 | says that a TYT codeplug and RadioFoundry's are told apart, not how the TYT one is laid out |
| `site/static/js/codeplug/open.js` | 12 | names a file that is left out |
| `site/static/js/codeplug/stock_baofeng.js` | 5, 115, 221 | names a file that is left out |
| `site/static/js/codeplug/stock_tyt.js` | 3 | the stub says what it stands in for |
| `site/static/js/flasher/backup.js` | 192 | the file extension alone, in a list of codeplug files' extensions |
| `site/tests/codeplug-detect.test.mjs` | 3 | names a file that is left out |
| `site/tests/fixtures.py` | 29, 30, 31 | names a radio |

## Left out

175 files that are not in the tree name an AnyTone radio, an `.rdt` file or the TYT codeplug layout. Many only
mention one. They were found by searching every file of the commit.

- `.github/ISSUE_TEMPLATE/`: `bug_report.yml`
- `.github/`: `PULL_REQUEST_TEMPLATE.md`
- `./`: `README.md`, `README.zh.md`
- `boards/d578uv/`: `afsk_d578uv.c`, `board.c`, `board.mk`, `board.toml`, `bt_d578uv.c`, `config.mk`, `d578uv.h`, `diag_d578uv.c`, `display_d578uv.c`, `front_io.h`, `gps_d578uv.c`, `input_d578uv.c`, `lcd_d578uv.c`, `lcd_d578uv.h`, `memory.ld`, `model_line.h`, `modem_d578uv.c`, `nand_d578uv.c`, `pa_gate.h`, `pins.h`, `power_d578uv.c`, `radio_d578uv.c`, `rf_plan.h`, `rxtap_d578uv.c`, `stage_d578uv.c`, `tone_d578uv.c`, `usb_d578uv.c`, `wx_noise.h`
- `boards/d578uv/tests/`: `d578uvFrontIoTest.c`, `d578uvPaGateTest.c`, `d578uvPowerTest.c`, `d578uvRfPlanTest.c`, `d578uvToneSynthTest.c`, `d578uvWxNoiseTest.c`, `host.mk`
- `boards/d578uv/tests/power_stub/`: `FreeRTOS.h`, `mcu_io.h`, `task.h`
- `boards/d578uva/`: `board.mk`, `board.toml`, `config.mk`, `memory.ld`
- `boards/d578uva/hil/`: `test_bcast_side_a.py`
- `codecs/`: `README.md`
- `core/dmr/`: `dmrPrivacy.c`, `dmrPrivacy.h`
- `core/ui/`: `ui_app.c`, `ui_menus.c`
- `docs/`: `build-config.md`, `feature-matrix.md`, `glossary.json`
- `docs/dev/`: `adding-a-radio.md`, `board-registry.md`, `web-flasher.md`
- `docs/i18n/zh/user/`: `09-dmr.md`, `18-moving-from-stock-md380.md`, `22-glossary.md`, `23-radios.md`
- `docs/spec/`: `README.md`, `codeplug-stock-anytone.md`, `codeplug-stock-tyt.md`, `debuglink.md`, `dm32-stock-codeplug.md`, `dmr-data.md`, `dmr-modem.md`, `dmr-voice.md`, `hardware-anytone.md`, `hardware-md380.md`, `image-stamp.md`, `md380-migration.md`, `radios.md`, `settings-store.md`, `ui.md`
- `docs/testing/`: `backlight-curve.md`, `dm32-bringup.md`, `md380-bringup.md`, `rssi-calibration.md`
- `docs/testing/results/d578uv/`: 28 test results
- `docs/user/`: `09-dmr.md`, `18-moving-from-stock-md380.md`, `22-glossary.md`, `23-radios.md`
- `docs/ux/`: `dual-watch.md`, `principles.md`, `survey.md`, `usability-tests.md`
- `drivers/input/anytone_mic/`: `anytone_mic.h`
- `platform/gd32f30x/`: `mcu_io.h`
- `site/rfoundrysite/`: `repo.py`
- `site/static/img/radios/src/`: `d578uv-mic.svg`, `d578uv.svg`
- `site/static/js/codeplug/`: `stock_anytone.js`, `stock_tyt.js`
- `site/static/js/flasher/`: `anytone.js`, `anytonedetect.js`, `anytoneui.js`, `app.js`, `codeplug.js`, `detect.js`, `fake.js`, `fakeanytone.js`, `manual.js`, `migrate.js`
- `site/tests/`: `anytone.test.mjs`, `anytoneui.test.mjs`, `detect.test.mjs`, `fixtures.py`, `flash_cta_test.py`, `flasher.test.mjs`, `flasherpage.test.mjs`, `migrate.test.mjs`, `stephistory.test.mjs`, `stock.test.mjs`, `stock_anytone.test.mjs`, `stockfix.mjs`
- `stub/at32f43x/`: `at32stub_usb.c`
- `stub/stm32f4/`: `f4stub_usb.c`
- `stub/`: `stubtool.py`
- `tests/hil/`: `features.toml`, `rfoundry_hil.py`, `test_dmr_call_features.py`, `test_dmr_data_privacy.py`
- `tests/host/`: `Makefile`, `anytoneMicTest.c`, `codeplugEditTest.c`, `codeplugTest.c`, `dmrPrivacyTest.c`, `spiNandBbtTest.c`, `uiFlowTest.c`
- `tools/`: `anytone_update.py`, `boards.py`, `check_protocol_ids.py`, `generic_allow.txt`, `md380_migrate.py`, `rfoundry_debug.py`, `stack_check_edges.txt`
- `tools/rfoundry/`: `README.md`
- `tools/rfoundry/rfoundry/`: `anytone.py`, `boards.py`, `cli.py`, `registry.json`
- `tools/rfoundry/tests/`: `test_anytone.py`, `test_rfoundry.py`, `test_stamp.py`

35 more match a search word only as part of a hash, a size or another word:

- `boards/md380/`: `vocoder_md380.c`
- `core/dsp/`: `fxp.h`
- `docs/spec/`: `codec-dm1701.md`, `codec-md380.md`, `codec-mduv380.md`
- `docs/testing/results/md9600/`: 18 test results
- `docs/testing/results/mduv380/`: 1 test result
- `docs/testing/results/rt10/`: 1 test result
- `docs/ux/screens/240x320/`: `home_dual_pill_row3.png`
- `docs/ux/wireframes/`: `160x128.md`, `240x320.md`
- `tools/rfoundry/rfoundry/codec_maps/dm1701/`: `dm1701-v0206-nocsv.json`
- `tools/rfoundry/rfoundry/codec_maps/md9600/`: `md9600-v06-09-gps-csv.json`, `md9600-v06-24-csv.json`, `md9600-v16-45-rec.json`
- `tools/rfoundry/rfoundry/codec_maps/mduv380/`: `mduv390-p1933-csvgps.json`
- `tools/rfoundry/rfoundry/`: `stockfw.py`
- `tools/rfoundry/tests/`: `codecmap_vectors.json`

Left out as well, although no search word is in them: the rest of the flasher, the firmware loaders, the Tools page and
the site's build, which the editor doesn't import.
