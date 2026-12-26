# Departures from the locked plan

Written before the samples they affect were made. None of them comes from looking inside a `.g77` file.

| Section 5 | What changed | Why |
|---|---|---|
| C4 | "0 contacts" and "0 TG lists" are made by deleting them in the CPS, besides the import of an empty list. 0 zones can't be made | Importing a CSV with only a header leaves the default contacts, TG lists and zone in place |
| E2 | The password's own series runs with its switch on | The CPS doesn't offer the password while the switch is off |
| B12, FM Broadcast and AM | The channel without a name isn't there to set a mode on | The CPS leaves it out: 126 windows and 126 exported channels for 127 rows |
