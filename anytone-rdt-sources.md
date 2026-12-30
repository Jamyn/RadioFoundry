<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 The RadioFoundry Authors -->

# AnyTone `.rdt`, quick check of other radios and CPS versions: sources

This branch asks one thing: which other CPS write files that the frozen decoder for the D578UV reads. It holds the samples' tools, and no description of a format. What it shows is a map, not a proof.

**Installers:** the 15 in `anytone-rdt-cps.tsv`, by SHA-256, from the page of the maker or dealer named there. They run on GitHub's runners only, and are never published.

**Terms, looked up on 2026-12-30**

| Who | Found |
|---|---|
| AnyTone | No terms for the CPS on the pages, in the documents of the packages, in the D578UV installer or in the program (`anytone-rdt-d578uv-license.md`) |
| BridgeCom, Radioddity | The shop's general terms: "You agree not to reproduce, duplicate, copy, sell, resell or exploit any portion of the Service ... without express written permission by us". Nothing about software, downloads or reverse engineering. None on Radioddity's download page |
| BTECH | Website terms, updated on 2026-08-14: without written permission there is no right to "copy or modify materials, ... reverse engineer software, ... or transfer protected materials to another person or server", and downloads and software are named as protected. **So BTECH's CPS (DMR-6X2, DMR-6X2 PRO, DA-7X2) aren't used here** |

Each installer is first gone through page by page. If it or the program shows terms, that CPS is stopped there and listed.

**Documents:** AnyTone's public D578UV documents in `anytone-rdt-d578uv-sources.md`, and the manuals in the packages of the listed installers. Not `jsontocsv`, and no other program's code or description.

**Not used:** any other program that reads codeplugs, and the inside of the CPS.
