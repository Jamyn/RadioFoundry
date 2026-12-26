# Departures from the locked plan

Written before the samples they affect were made. None of them comes from looking inside a `.g77` file.

| Section 5 | What changed | Why |
|---|---|---|
| C4 | "0 contacts" and "0 TG lists" are made by deleting them in the CPS, besides the import of an empty list. 0 zones can't be made | Importing a CSV with only a header leaves the default contacts, TG lists and zone in place |
| E2 | The password's own series runs with its switch on | The CPS doesn't offer the password while the switch is off |
| B12, FM Broadcast and AM | The channel without a name isn't there to set a mode on | The CPS leaves it out: 126 windows and 126 exported channels for 127 rows |
| E5 | The VFO's contact is also tested around number 256 | A pilot showed high contact numbers coming back wrong in the VFO window. Whether the file or only the window is wrong is being tested |
| B4, E5 | After typing a DMR ID in a window, the script clicks in another field | The CPS doesn't keep the ID otherwise, and saves the same file as before |
| E | The codeplug is saved before a value is read back from its window, not after | Opening a window again can change the codeplug, so the check could have altered the sample |
