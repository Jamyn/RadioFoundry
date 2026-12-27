# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
# The OpenGD77 CPS opens the example, exports it to CSV and saves it again. Prints the CSV files, and every byte the CPS changed.
param([string]$RunName='g77-example',[switch]$FirstStart)
. "$PSScriptRoot\..\driver.ps1"
foreach($p in $Out,$CsvRoot){ if(Test-Path $p){ throw "already exists: $p" }; New-Item -ItemType Directory $p | Out-Null }
$script:Fails=0
try{
  Copy-Item "$PSScriptRoot\example.g77" "$Out\example.g77"
  StartCps -First:$FirstStart | Out-Null; OpenG77 'example.g77' | %{ Write-Host "open: $_" }; ExportCsv 'example' | Out-Null
  Get-ChildItem "$CsvRoot\example" -Filter *.csv | Sort-Object Name | %{ Write-Host "== $($_.Name)"; Get-Content $_.FullName | %{ Write-Host "  $_" } }
  SaveG77 'saved.g77' | Out-Null
  $a=[IO.File]::ReadAllBytes("$Out\example.g77"); $b=[IO.File]::ReadAllBytes("$Out\saved.g77"); Write-Host "== saved.g77: $($b.Length) bytes, SHA-256 $((Get-FileHash "$Out\saved.g77").Hash)"
  $i=0; $n=0; while($i -lt $a.Length){ if($a[$i] -eq $b[$i]){ $i++; continue }; $s=$i; while($i -lt $a.Length -and $a[$i] -ne $b[$i]){ $i++; $n++ }
    $e=[Math]::Min($i,$s+32); Write-Host ("  {0}: {1} -> {2}{3}" -f $s,(($a[$s..($e-1)]|%{ $_.ToString('x2') }) -join ' '),(($b[$s..($e-1)]|%{ $_.ToString('x2') }) -join ' '),$(if($i -gt $e){ " ... $($i-$s) bytes" })) }
  Write-Host "== $n bytes differ"
  StopCps | Out-Null
}catch{ $script:Fails++; Write-Host "FAIL: $_"; [W]::Dialogs($CpsPid) | %{ Write-Host "  popup: '$($_.Text)' [$(Text $_)]" } }
finally{ if($CpsProc -and -not $CpsProc.HasExited){ $CpsProc.Kill() } }
[Environment]::Exit([int]($Fails -gt 0))
