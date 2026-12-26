# .g77 sample generator (test)

Drives the OpenGD77 CPS through its windows to make `.g77` files from **File > New** and made-up CSVs. It never opens, decompiles or
inspects the program itself. The files stay on the runner; the log lists the SHA-256 of every input and output.
`results.csv` lists every value we entered next to what the CPS exported.

`powershell -File generate.ps1` runs it on a PC with the CPS installed.
Add `-FirstStart` if the CPS has never been started there: the script then accepts its "at your own risk" notice for you.

[PLAN.md](PLAN.md) says how the samples will be used to work out the format.
