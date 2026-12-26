# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
# Makes .g77 samples from File > New and made-up CSVs, twice, restarting the CPS in between.
param([string]$RunName='g77-gen',[string]$Python='python',[switch]$FirstStart)
. "$PSScriptRoot\driver.ps1"
foreach($p in $Out,$CsvRoot){ if(Test-Path $p){ throw "already exists: $p" }; New-Item -ItemType Directory $p | Out-Null }
$code=1
try{
  Log "CPS exe sha256 $((Get-FileHash 'C:\Program Files (x86)\OpenGD77CPS\OpenGD77CPS.exe').Hash)"
  StartCps -First:$FirstStart; NewCodeplug; SaveG77 'blank-1.g77'; SaveG77 'blank-2.g77'; ExportCsv 'blank'
  & $Python -I "$PSScriptRoot\make_csv.py" "$CsvRoot\blank" "$CsvRoot\input1" dev-1 "$Out\manifest.csv"; if($LASTEXITCODE){ throw 'make_csv.py failed' }
  Log "manifest sha256 $((Get-FileHash "$Out\manifest.csv").Hash)"
  Get-ChildItem "$CsvRoot\input1" | %{ Log "input $($_.Name) sha256 $((Get-FileHash $_.FullName).Hash)" }
  foreach($r in 1,2){ if($r -eq 2){ StopCps; StartCps }; NewCodeplug; ImportCsv 'input1'; SaveG77 "input1-run$r.g77"; ExportCsv "output1-run$r" }
  StopCps
  foreach($p in @("$Out\blank-1.g77","$Out\blank-2.g77"),@("$Out\input1-run1.g77","$Out\input1-run2.g77"),@("$CsvRoot\output1-run1\Channels.csv","$CsvRoot\output1-run2\Channels.csv")){
    if((Get-FileHash $p[0]).Hash -ne (Get-FileHash $p[1]).Hash){ throw "not repeatable: $($p -join ' and ')" } }
  & $Python -I "$PSScriptRoot\compare.py" "$Out\manifest.csv" "$CsvRoot\input1" "$CsvRoot\output1-run1" "$Out\results.csv"; if($LASTEXITCODE){ throw 'compare.py failed' }
  & $Python -I "$PSScriptRoot\check_provenance.py" "$Out\provenance.csv" "$Out" "$CsvRoot"; if($LASTEXITCODE){ throw 'the provenance record is incomplete' }
  Log "results sha256 $((Get-FileHash "$Out\results.csv").Hash)"
  if($env:GITHUB_ACTIONS){ Copy-Item "$Out\manifest.csv","$Out\results.csv","$Out\provenance.csv" $PSScriptRoot }
  Log 'PASS: both runs gave identical files'; $code=0
}catch{
  Log "FAIL: $_"
  if($CpsPid){ [W]::Dialogs($CpsPid) | %{ Log "open dialog: '$($_.Text)' [$(Text $_)]" } }
  if($env:GITHUB_ACTIONS){ Add-Type -AssemblyName System.Windows.Forms,System.Drawing; $b=[System.Windows.Forms.SystemInformation]::VirtualScreen
    $i=New-Object System.Drawing.Bitmap($b.Width,$b.Height); [System.Drawing.Graphics]::FromImage($i).CopyFromScreen($b.Location,[System.Drawing.Point]::Empty,$b.Size); $i.Save("$PSScriptRoot\failure.png") }
}
[Environment]::Exit($code)
