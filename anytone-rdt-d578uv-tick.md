# When the window Channel shows the tick of Talk Around(Simplex)

The question: the export has `On` for a channel, but in some pictures of its window, opened again after saving, the box isn't ticked. When does that happen?

## Answer

Two things take the tick away in the window. Neither is the distance between the two frequencies.

1. **A frequency field was left.** If the receive and the transmit frequency are different, the tick goes away as soon as the focus leaves Receive Frequency, Transmit Frequency or Correct Frequency[Hz], by Tab or by mouse, although nothing was changed in the field. 0.0125 MHz apart is enough. If the two frequencies are the same, the tick stays.
2. **Reverse is `On`.** Then the box isn't ticked from the first picture on, with the same frequency too, although the export has `On`.

In the first picture of a window, before any key or click, the box was ticked whenever the export had `On` and Reverse was `Off`.

The four pictures with the missing tick are the first case. The script that compares fields had pressed Tab twice before it took them: from Channel Name to Receive Frequency, and on to Transmit Frequency.

**OK saves what the window shows then, not what the codeplug had.** Details are under "What OK does".

## What was made

All samples are open samples. Hashes are in `anytone-rdt-d578uv-hashes-tick-main.tsv`, `-second.tsv` and `-control.tsv`, looks in `anytone-rdt-d578uv-tick-looks.tsv`.

| Sample | What it is | Builds |
|---|---|---|
| tick-01-a, -b, -c, -d | `random-13`, `wanted-08-alias`, `fresh-random-14` and `fresh-random-20`, made again from their own steps. Each has the same SHA-256 as the older file, with every build | all three |
| tick-01-…-ok | saved after three Tabs and OK | all three |
| tick-01-…-ok-at-once | saved after OK without any key before it (added) | all three |
| tick-01-…-ok-after-1 | saved after one Tab and OK (added) | all three |
| tick-02 | 104 channels: four channel types, twelve distances, both ways, and three with `Off` for each type. The import took all of them | all three; other builds first round only |
| tick-03 | six channels whose box was set in the window | main |
| tick-04 | 32 channels: distances from 5 to 344 MHz, the ends of both bands, VHF alone (added) | main |
| tick-05 | seven ways through the window, or only waiting, for seven channels (added) | main |
| tick-06 | 38 channels: tones, other settings one at a time, and 0.0125 and 1 MHz apart (added) | main |
| tick-07 | 33 channels: Reverse, and settings that tick-06 doesn't have; and three more files after OK, as in number 1 (added) | all three |

"Added" means that nobody asked for it. These samples were made to prove the first explanations wrong, and two of them did.

Every sample was made on two runners in opposite order, with the same SHA-256. The three builds made the same files. The table of looks has 2608 lines. Every look is there from both runners, and they never differ.

## The table of looks

One line for each look. `runner` is `forward` or `backward`, the order in which the samples were made. `number` counts within a sample.

- `look`: `look` is one of the looks that were asked for. `look before saving` is the one right after OK in number 3. `another way` belongs to tick-05. `fields set by the steps` and `compared by the script` are windows that the script opened by itself.
- `channel_type`, `receive`, `transmit`, `apart` (transmit less receive, in MHz) and `entered` are what the steps gave. They are empty where a step only edits a channel and gives no frequency.
- `other_settings`: what is different in tick-06 and tick-07. It is empty for the other samples, also where they have such settings.
- `export`: Talk Around(Simplex) in the export of that file. `as_entered`: whether the type and the frequencies in the export are those of the steps.
- `looks_before_since_start`, `looks_before_in_all`: how often the window of this channel was open before, since the CPS was started and since the sample was begun. `channel_before`, `window_before`: the last window of a channel and the last window of any kind since the start.
- `first`, `half_a_second_later`, `after_tab_1` to `after_tab_3`: what the box shows. The first two are without any key or click. `focus_…`: the field with the focus, told by the picture.
- `own_look`, `own_look_after`, `own_look_focus`: the same for looks that aren't in that pattern, with what was done before.
- `closed_with`: `nothing` is without OK.

The box was never greyed out, and no picture was unreadable. Forty boxes drawn at random were compared with the pictures by eye: all were read correctly.

## What is seen

**The four samples.** Each channel shows the same in every look: ticked, half a second later ticked, after one Tab ticked, after two Tabs not ticked, after three not ticked. It makes no difference whether it is the first window after a start, the fifth look in a row, or comes after another channel.

**Distance and channel type (tick-02, -04, -06).** Every channel with `On`, two different frequencies, no tones and Reverse `Off` shows that same pattern, with each type and with either frequency as the higher one. Every channel with `On` and the same frequency twice keeps the tick through all Tabs. Channels with `Off` never have it.

**Ways through the window (tick-05).** With two different frequencies:

| What was done | The box |
|---|---|
| three seconds without a key | ticked |
| click into Receive Frequency, or into Transmit Frequency | ticked |
| click into Receive, Transmit or Correct Frequency, then into Channel Name | not ticked |
| two Tabs, click into Channel Name, three seconds | not ticked: it doesn't come back |

With the same frequency twice the box stays ticked in all of them.

**Why other channels with frequencies far apart keep the tick (tick-06).** If an analog channel, or one of the two mixed types, has a tone (`CTCSS/DCS Decode` or `Encode`), the window opens with the focus on that tone. The next Tabs go to Auto Scan and other fields. No frequency field is left, and the tick stays. A digital channel opens with the focus on Channel Name even if it has tones.

**Reverse (tick-06, tick-07).** With Reverse and Talk Around(Simplex) both `On` in the export, the box isn't ticked in any picture: four channel types, the same frequency and 48 MHz apart both ways. The window shows Reverse ticked. In a digital channel that box is greyed out, and the tick of Talk Around(Simplex) is missing all the same.

**Set by hand (tick-03).** The CPS takes the tick with two different frequencies, also 260 MHz apart, and saves it as `On`. When looked at again, at once or after saving and opening, these channels are like those from the import.

## What OK does

| Sample | Before OK | Export before | Export after |
|---|---|---|---|
| tick-01-a to -d | nothing | `On` | `On` |
| tick-01-a to -d | one Tab: the focus is in Receive Frequency, the box still ticked | `On` | `Off` |
| tick-01-a to -d | three Tabs | `On` | `Off` |
| tick-07, channel 2, Reverse `On` | nothing, one Tab or three Tabs | `On` | `Off` |

No other cell of any exported list changed. After OK without a key, a, c and d are the same file as before. b isn't, but it is the same file that the CPS writes when it opens b and saves it without any window. So that change isn't from OK.

Closing the window without OK changes nothing: the codeplugs of tick-02, -04, -06 and -07 were saved again after all looks, and each was the same file as before.

## What follows

- A picture without the tick doesn't show that the codeplug has `Off`. For the value in the file the export counts.
- A picture taken before any key or click agrees with the export, unless Reverse is `On`.
- Someone who opens a channel with two different frequencies, passes through a frequency field and presses OK changes Talk Around(Simplex) to `Off` without being told.
- The two rules together agree with all 11,750 readings of the box that can test them. The tests check this against the table.

## What doesn't follow

- Why the CPS does this isn't known. It may be on purpose or not.
- It isn't known what the radio does with such a channel. There was none.
- Fields other than the three frequency fields were only left on the way: Channel Name, the two tones, Auto Scan, Send Talker Alias, Analog APRS Report Freq. The tick stayed. Leaving the remaining fields wasn't tried by itself.
- Settings were changed one at a time, with one or two channel types each. Two of them together may do something else, and so may settings that the import doesn't have.
- The four pictures themselves weren't looked at for this. Pictures of `random-13` and `wanted-08-alias` from earlier tries were: they show the focus in Transmit Frequency. And the same steps and the same files give the same missing tick after the same two Tabs in all four samples. For any other old picture there is a simple check: where the tick is missing although the export has `On`, either Reverse is `On`, or the focus is in Transmit Frequency or has moved further on.

## Explanations that were wrong

- "It depends on the distance." 5 MHz and 0.0125 MHz do the same as 344 MHz.
- "It goes away when Receive Frequency is left." Leaving either of the other two frequency fields does it as well.
- "The frequency fields are the only cause." This left 12 of 9820 pictures unexplained, all of one channel with Reverse `On`. tick-07 was made because of them.

## Runs

- 52656162844: tick-01-b, -03, -04 and -05. The other samples failed there because of two mistakes in the script. Looks of tick-02 from this run by the second and the control build, on one runner only, aren't in the table; they were made again.
- 52670542522: tick-01-a, -c and -d, tick-02, tick-06.
- 52681189570: tick-07.

The tables as each run signed them are in `anytone-rdt-d578uv-signed-tables/`. The first run's table of looks doesn't have the column `other_settings` yet.
