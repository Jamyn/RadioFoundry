# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
# What does the CPS show for APRS configurations that RadioFoundry's editor wrote? Not part of the plan's evidence.
param([string]$Records,[string]$NewRecords,[string]$RunName='g77-aprs-form',[switch]$FirstStart)
. "$PSScriptRoot\driver.ps1"
foreach($p in $Out,$CsvRoot){ if(Test-Path $p){ throw "already exists: $p" }; New-Item -ItemType Directory $p | Out-Null }
$script:Fails=0; $Utf8=New-Object System.Text.UTF8Encoding($false)
function Say($t){ Write-Host $t; [IO.File]::AppendAllText("$Out\aprs-form.txt","$t`n",$Utf8) }
function Show($title,$sub){ Say "== $title : APRS.csv"; Get-Content "$CsvRoot\$sub\APRS.csv" | %{ Say "  $_" }
  for($i=1;$i -le 4;$i++){ try{ $f=OpenTreeItem 'APRS' "@$i"; $v=foreach($c in @('Name',1),@('Icon',1),@('Icon',2),@('Latitude',1),@('Longitude',1),@('Tx Freq [MHz]',1)){ "$($c[0]) '$([S]::Get((FieldOf $f $c[0] $c[1])))'" }; Say "  window $i : $($v -join ', ')" }
    catch{ Say "  window $i : $_"; [W]::Dialogs($CpsPid) | %{ Say "    popup: '$($_.Text)' [$(Text $_)]"; try{ Press $_ 2 }catch{} } }; try{ CloseForms }catch{} } }
try{
  StartCps -First:$FirstStart | Out-Null; NewCodeplug | Out-Null; ExportCsv 'blank' | Out-Null
  Copy-Item "$CsvRoot\blank" "$CsvRoot\in-aprs" -Recurse; $h=@(Get-Content "$CsvRoot\blank\APRS.csv")[0]
  $rows=(Get-Content "$PSScriptRoot\aprs_form.json" -Raw | ConvertFrom-Json) | %{ $a=($_.path1+'-0').Split('-'); $b=($_.path2+'-0').Split('-')
    @($_.name,$_.ssid,$a[0],$a[1],$b[0],$b[1],$_.table,$_.icon,$_.comment,0,'True',$_.lat,$_.lon,$_.mhz,'False',0,'') -join ',' }
  [IO.File]::WriteAllText("$CsvRoot\in-aprs\APRS.csv",((@($h)+@($rows)) -join "`r`n")+"`r`n",$Utf8)
  Get-Content "$CsvRoot\in-aprs\APRS.csv" | %{ Say "  in  $_" }
  ImportCsv 'in-aprs' | %{ Say "  import: $_" }; SaveG77 'cps.g77' | Out-Null
  OpenG77 'cps.g77' | Out-Null; ExportCsv 'cps' | Out-Null; Show 'written by the CPS' 'cps'
  & node "$PSScriptRoot\aprs_form.mjs" $Records "$Out\cps.g77" "$Out\rf.g77" | %{ Say $_ }; if($LASTEXITCODE){ throw 'aprs_form.mjs failed' }
  OpenG77 'rf.g77' | Out-Null; ExportCsv 'rf' | Out-Null; Show 'the same, written by RadioFoundry' 'rf'
  SaveG77 'rf-saved.g77' | Out-Null; Say '== RadioFoundry''s file, saved again by the CPS'; & node "$PSScriptRoot\aprs_form.mjs" dump "$Out\rf-saved.g77" | %{ Say $_ }
  if($NewRecords){ & node "$PSScriptRoot\aprs_form.mjs" $NewRecords "$Out\cps.g77" "$Out\new.g77" | %{ Say $_ }; if($LASTEXITCODE){ throw 'aprs_form.mjs failed' }
    OpenG77 'new.g77' | Out-Null; ExportCsv 'new' | Out-Null; Show 'the same, written by the new RadioFoundry' 'new' }
  StopCps | Out-Null
}catch{ $script:Fails++; Say "FAIL: $_"; [W]::Dialogs($CpsPid) | %{ Say "  popup: '$($_.Text)' [$(Text $_)]" } }
finally{ if($CpsProc -and -not $CpsProc.HasExited){ $CpsProc.Kill() } }
[Environment]::Exit([int]($Fails -gt 0))
