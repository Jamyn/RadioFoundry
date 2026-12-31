<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 The RadioFoundry Authors -->

# Radio tone analyzer

A web page that turns a recording of radio beeps into a list of frequencies and lengths. The recording is a file or comes
from the microphone, up to 10 seconds. Download
[index.html](index.html) and open it in a browser on Windows, macOS or Linux. There is nothing to install.

- **Full version**: every note in each step, including notes played at the same time.
- **One note per step**: a close version for radios that play one note at a time, cut to the limits of the radio.
- **Compare**: a spectrogram of the original above one of the recreated sound, with playback of both.
- **Export**: a WAV file of each version and a post for Discord, Reddit, a forum or plain text.

The recording is analyzed in the browser. It isn't uploaded, and nothing is stored after the page is closed. The page's content security policy blocks its network
requests.

The page works best on clean recordings of steady tones. Hold the microphone close to the radio in a quiet
room. Noise, strong echo, a voice or a sliding pitch lowers the match shown
beside a step, and the values can be corrected by hand.

To run the tests: `node --test tools/tone-analyzer/analyze.test.mjs`
