# Test builds for pull request 2302

Not official releases. For AnyTone AT-D578UV radios with the AT32 processor (AT_Ver) only, no voice codec inside.

- `test2`: RadioFoundry main 528249cb plus pull request 2302 at 12bd7f9d, shown as version 8ad7d24d. As `test1`, and FM voice stays clear after DTMF or a tone. Mic gain has no effect in FM on a WX4818N.
- `test1`: RadioFoundry main 528249cb plus pull request 2302, shown as version 8b14e439. FM transmit audio and Mic gain on radios whose first RF chip is a WX4818N.
