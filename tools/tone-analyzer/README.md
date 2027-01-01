<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 The RadioFoundry Authors -->

# Radio tone analyzer

A web page that turns a recording of radio beeps into a list of frequencies and lengths, or a list you write into a
recording. A recording is a file or comes from the microphone, up to 10 seconds. Download
[index.html](index.html) and open it in a browser on Windows, macOS or Linux. There is nothing to install.

- **For your radio**: one note per step, for radios that play one note at a time, cut to the limits of the radio. The page
  says what it changed.
- **Compare**: a picture of the original above one of the recreated sound, with playback of both. The
  number of a step in the list below plays that bit of the original, then the recreated one.
- **All notes**: every note in each step, including notes played at the same time. Change the steps in a table or as
  text, such as `410 + 900 Hz, 200 ms`, or paste a post that someone shared.
- **Share**: a post for Discord, Reddit, a forum or plain text, and a link that opens the page with the same steps. On
  phones, a button opens the phone's share menu. Both versions can be saved as a WAV file, and the steps as a text file to
  open and edit later.

The recording is analyzed in the browser. It isn't uploaded, and nothing is stored after the page is closed. The page's
content security policy blocks its network requests. A link holds the name and the steps after its `#`, which browsers
don't send to the server. It doesn't hold the recording.

The example tones were written for this page.

The page works best on clean recordings of steady tones. Hold the microphone close to the radio in a quiet
room. Noise, strong echo, a voice or a sliding pitch lowers the match shown beside a step, and the values can be
corrected by hand.

To run the tests: `node --test tools/tone-analyzer/analyze.test.mjs`
