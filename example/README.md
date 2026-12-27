# Example codeplug

[example.g77](example.g77) is a small codeplug to try the Codeplug Editor's `.g77` import with. Every name, ID and position in it is made up.

1. [make.mjs](make.mjs) writes a codeplug byte by byte from our description of the format (`docs/spec/codeplug-g77.md`).
2. The OpenGD77 CPS opens it on GitHub's computers, exports it to CSV and saves it as `example.g77` ([check.ps1](check.ps1), [the run](https://github.com/Jamyn/RadioFoundry/actions/runs/52057535684)). The run's log has the CSV files and every byte the CPS changed.

It has FM and DMR channels with tones, power levels and options, talkgroups, private and all calls, TG lists, zones, DTMF contacts, three APRS configurations, a callsign, a DMR ID and boot text.
The editor leaves out one channel on purpose: AM on 145 MHz, which RadioFoundry doesn't receive.
