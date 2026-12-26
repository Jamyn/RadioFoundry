# Notes on the samples

Some values in `results.csv` can't be taken from its Exported column. This list comes from the CPS's windows and CSV files only. Nobody looked inside
a `.g77` file for it.

| Samples | What to know |
|---|---|
| E1-0029, E1-0030 | DMR IDs 1000000 and 10000000. The CPS's windows can't show an ID that is a whole number of millions, so the 00000001 in Exported isn't what was typed, and nothing shows what was saved. Use these two for neither number |
| E5-A-D-0370, E5-A-D-0371, E5-B-D-0370, E5-B-D-0371 | The same IDs typed in a VFO window. The CPS drops them when the cursor leaves the field. The blank in Exported is right |
| Every CSV sample of 1000000 and 10000000 | Good: the export shows the number that went in |
| VFO B's contact, every sample | The window always shows N/A when it is opened again, also when a contact was chosen. Exported doesn't tell what was saved |
| E5-B-F-0293 | APRS. Exported is blank, but the window was misread once: the second copy read APRS7, as entered, and saved the same file |
| D5, a comma in the name, Via1, Via2 or Comment text | The CPS exports these texts without quotes, so the columns after the comma are shifted in that row |

A row that an export leaves out was dropped by the CPS. The other rows keep their numbers.
