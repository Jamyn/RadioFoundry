<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 The RadioFoundry Authors -->

# AnyTone AT-D578UV `.rdt`: what was already known

Written before the plan, the samples and any look at a `.rdt` file. It lists material about AnyTone radios and codeplugs that existed when this work
started, and who is kept from it. This branch has no history in common with RadioFoundry's `main`, so nothing listed here comes with it.

The roles are planner, derivation, checker, reader's author, auditor, comparison and coordinator. The first five are the clean roles. The coordinator prepares and
carries files, and does none of the clean roles.

## Material

| Material | What it is | Kept from | Used in |
|---|---|---|---|
| `docs/spec/codeplug-stock-anytone.md` in RadioFoundry | Description of the codeplug in a stock AnyTone radio. It gives no source for its tables | All clean roles | Comparison |
| `site/static/js/codeplug/stock_anytone.js` and `site/tests/stock_anytone.test.mjs` | Converter for a codeplug read from a stock AnyTone radio, and its test | All clean roles | Comparison |
| AnyTone parts of the web flasher and tools (`site/static/js/flasher/`, `tools/anytone_update.py`, `tools/rfoundry/`) and their tests | Code that talks to an AnyTone radio | All clean roles | Nothing |
| Branch `fix/anytone-converter-read-all` in RadioFoundry | Extends that converter. Not opened | All clean roles | Nothing |
| RadioFoundry's hardware pages, board files and bring-up branches for AnyTone radios | Hardware facts and firmware | All clean roles | Nothing |
| Working notes and earlier work sessions that mention AnyTone, kept outside this repository | Mostly about firmware and documentation | All clean roles | Nothing |
| A description of another maker's `.rdt` files | Same file extension. Not assumed to be related | Everyone here | Nothing |
| AesApp WebCPS | A proprietary program that reads AnyTone codeplugs | Everyone here | Nothing |
| Other programs that read AnyTone codeplugs, their source and descriptions | Not looked for | Everyone here | Nothing |

The exact list of files taken out of the copy that the reader's author gets is made and committed before that role starts. It is `anytone-rdt-d578uv-reader-removed.md`.

## Who has seen what

| Who | What they have seen |
|---|---|
| Whoever wrote the procedure | The first 25 lines of `docs/spec/codeplug-stock-anytone.md`, and search results with parts of working notes on AnyTone. No `.rdt` layout |
| A helper with the first question about licenses | The About page of WebCPS. It passed on the license, the list of supported radios, and that `.rdt` and CSV are supported |
| The coordinator | The material above by file name only, except: the lines about AnyTone in RadioFoundry's list of radios, names and variants in two board files, and titles of issues, pull requests and commits. Also AnyTone's download pages, and text from its release notes, change logs and manuals. No `.rdt` layout and no `.rdt` file. After the reader for RadioFoundry had been written, a search for names in RadioFoundry also printed about eight lines of `stock_anytone.js`, its test and `fakeanytone.js` on how a radio's codeplug marks Talk Around and Reverse, and how the converter treats them. Nothing of that was passed on |
| A helper who made the copy of RadioFoundry for the reader's author | RadioFoundry's converter for a stock AnyTone codeplug, its description and other AnyTone code, to find and remove them. Wrote only `anytone-rdt-d578uv-reader-export.py` and `anytone-rdt-d578uv-reader-removed.md`, which have names of files and line numbers |

None of them does a clean role.

## On the computer

`dmrconfig`, an open-source program for DMR radios, is installed on the computer that runs the container. It hasn't been opened for this work. The container must not contain it, and the test
that runs before each role must show that.

## Samples and files from users

None have been seen or used. No AnyTone radio is at hand, so nothing here is tested on one.
