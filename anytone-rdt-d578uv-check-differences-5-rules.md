<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 The RadioFoundry Authors -->

# AnyTone AT-D578UV `.rdt`: the wrong values of the third set, and the rules of the check

This belongs to `anytone-rdt-d578uv-check-differences-5.md`, which says for every wrong value what the CPS shows and who is right. That text is for the author of the format. This one is about the rules of the check and isn't for them. The cases have the same numbers.

The result of the third set stays "not passed", with the numbers of its reports.

## Cases 1, 2 and 4: was "unknown" allowed there?

The reports say: "the layout does not name it, or nothing shows that its condition is met". The layout does name the condition: the line of the other list doesn't exist. The second half needs a word:

- The rules of the check accept this condition only if the name that was imported or chosen isn't in the exported list any more. Here it is still in the list, on another line. So the check refused it, as its rules say.
- The rules also said that the condition for a hot key "can be met only by an imported list". Case 1 disproves that as a statement about the CPS, and the sentence is corrected in `anytone-rdt-d578uv-check-rules.md`. Nothing more is accepted because of it.
- The export does show the condition in another way: the cell is empty, and every exported contact (channel) has a name, so the key (zone) names a line that isn't there. The check uses this very argument for B Channel.

It was asked whether that should be accepted (`QUESTIONS.md`, number 17). The answer: no, neither for the third set nor in the next check. An "unknown" of this kind stays a wrong value. The CPS shows one and the same thing in all these places, so a format that gives the value needs no exception.

In case 4 no picture shows the window of the zone. The box A Channel is expected as the cell of the export, as in all other zones; that is a rule that pictures of open samples show.

## Case 5: `_` in APRS Map Icon

By the third plan these two values are wrong, and they stay wrong, also with a corrected format: "Each value is compared with its own source: a cell of an export with the export, a field of a window with the first picture of that window." For this field the first picture is the judge, and it shows an empty box. The cell of the export, `_`, is compared by itself, and the decoder has it right.

What was found is that the picture can't show this text. In the sets from before the third plan nobody noticed, because there the text that the record copied out of the window counted too. In the third set the picture alone counts.

A rule for that would be a new one. It is a proposal for the next plan, number 1 in `anytone-rdt-d578uv-proposals-4.md`. `expect.py` has it behind `--proposal underscore`, off unless the word is given.

## The value without a source in `main`

`third-edited-05`, list Receive Group Call List, line 2, the members. The group had one member. After the edit of the contacts that member isn't on its line any more, and the export of the group has an empty name and `-1` as its ID.

- Why none of the four reasons fits: the export has columns for the members, and the reasons are for fields without one.
- A mistake in `expect.py` is behind it. It cut the cells into members and found none among the names and one among the IDs. It took that for a name with `|` in it, and gave only the number of members.
- What gives it a source: the export itself. In all other groups of all exports every member that isn't there any more is an empty name and `-1`: 144 cells, no exception. With a single member the two cells are just that.
- With this reading the value has a source, and so a value could pass that didn't by the frozen files. So this too is behind a word of its own, `--proposal missing-member`, and is number 2 of the proposals.
