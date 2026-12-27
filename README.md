# .g77 sample generator (test)

Drives the OpenGD77 CPS through its windows to make `.g77` files from **File > New** and made-up CSVs. It never opens, decompiles or
inspects the program itself. The files stay on the runner; the log lists the SHA-256 of every input and output.
`results.csv` lists every value we entered next to what the CPS exported.

`powershell -File generate.ps1` runs it on a PC with the CPS installed. It takes over the screen, so it only starts with `CPS_ON_THIS_PC=yes`
in the environment. `samples.ps1` changes the radio type, which the CPS remembers, and runs only on GitHub.
Add `-FirstStart` if the CPS has never been started there: the script then accepts its "at your own risk" notice for you.

[PLAN.md](PLAN.md) says how the samples will be used to work out the format.
What came out: [layout/layout.md](layout/layout.md), and what was learned after it was frozen: [LATER.md](LATER.md).
