# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
# Tries every action the plan needs before the plan is locked. Its files are only hashed, never analysed.
param([string]$RunName='g77-pilot',[string]$Python='python',[switch]$FirstStart,[ValidateSet('settings','files','radio')][string]$Part='settings')
. "$PSScriptRoot\driver.ps1"; . "$PSScriptRoot\windows.ps1"
foreach($p in $Out,$CsvRoot){ if(Test-Path $p){ throw "already exists: $p" }; New-Item -ItemType Directory $p | Out-Null }
$script:Fails=0; $Utf8=New-Object System.Text.UTF8Encoding($false)
function Say($t){ $t; [IO.File]::AppendAllText("$Out\pilot.txt","$t`n",$Utf8) }
function Hash($n){ (Get-FileHash "$Out\$n").Hash }
function Same($a,$b){ if((Hash $a) -eq (Hash $b)){ 'same file' }else{ 'different file' } }
function Try-It($name,$do){ try{ & $do }catch{ $script:Fails++; Say "FAIL $name : $_"; [W]::Dialogs($CpsPid) | %{ Say "  open popup: '$($_.Text)' [$(Text $_)]"; try{ Press $_ 2 }catch{} }; try{ CloseForms }catch{} } }
function PowerList{ $f=OpenTreeItem 'Channels' '*Channel1*'; $l=[S]::Dump($f) | ?{ $_ -match "COMBOBOX 'Master' 11 choices" }; CloseForms; ($l -replace '^.*choices: ','') }
StartCps -First:$FirstStart; NewCodeplug; SaveG77 'blank.g77'
if($Part -eq 'radio'){ $i=0; foreach($t in $RadioTypes){ $i++; Try-It "radio type $t" {
  SetRadioType $t; Say "RADIO $t : power choices $(PowerList)"
  NewCodeplug; Say "  after New: power choices $(PowerList)"; NewCodeplug; SaveG77 "type$i.g77"; Say "  blank codeplug against the first one: $(Same 'blank.g77' "type$i.g77")" } }
  Try-It 'radio type after a restart' { StopCps; StartCps; $script:Radio='kept from before the restart'; NewCodeplug; Say "RADIO after a restart: power choices $(PowerList)" } }
$cases=@('Setting>Boot screen','Display mode',1,'Picture'),@('Setting>Boot screen','Line 1',1,'PILOT1'),@('Setting>Boot screen','Line 2',1,'PILOT2'),@('Setting>Boot screen','Power On Password Enable',1,'on'),@('Setting>Boot screen','Power On Password',1,'123456'),
 @('Setting>DMR ID and callsign','DMR ID',1,'1234567'),@('Setting>DMR ID and callsign','Callsign',1,'T3ST'),@('Setting>Band limits','VHF band limits [MHz]',1,'140'),@('Setting>Band limits','VHF band limits [MHz]',2,'150'),@('Setting>Band limits','UHF band limits [MHz]',1,'410'),@('Setting>Band limits','UHF band limits [MHz]',2,'450'),
 @('Setting>DTMF Settings','First Digit Delay [ms]',1,'600'),@('Setting>DTMF Settings','First Digit Duration [ms]',1,'200'),@('Setting>DTMF Settings','*# Duration [ms]',1,'200'),@('Setting>DTMF Settings','DTMF Tail [ms]',1,'600'),@('Setting>DTMF Settings','DTMF Rate',1,'7'),
 @('Setting>VFOs>VFO A','Bandwidth [KHz]',1,'12.5'),@('Setting>VFOs>VFO A','Offset Step',1,'25'),@('Setting>VFOs>VFO A','Vox',1,'on'),@('Setting>VFOs>VFO B','Color Code',1,'3'),@('Setting>VFOs>VFO B','Force DMO',1,'on'),
 @('channel','Power Level',1,'#5'),@('channel','Force DMO',1,'on'),@('channel','Latitude',1,'10.5'),@('channel','Longitude',1,'-20.25'),@('channel','Use location',1,'on'),@('channel','Mode',1,'FM Broadcast'),@('channel','Mode',1,'AM')
function OpenCase($m){ if($m -eq 'channel'){ OpenTreeItem 'Channels' '*Channel1*' }else{ OpenForm $m } }
if($Part -eq 'settings'){ NewCodeplug
foreach($c in $cases){ Try-It "$($c[0]) / $($c[1])" { $f=OpenCase $c[0]; $was=[S]::Get((FieldOf $f $c[1] $c[2])); SetField $f $c[1] $c[2] $c[3]; $set=[S]::Get((FieldOf $f $c[1] $c[2])); $f=OpenCase $c[0]; $kept=[S]::Get((FieldOf $f $c[1] $c[2]))
  $ok=$set -ne $was -and $kept -eq $set; if(-not $ok){ $script:Fails++ }; Say "$(if($ok){'ok  '}else{'FAIL'}) $($c[0]) / $($c[1]) ($($c[2])): was '$was', entered '$($c[3])', shows '$set', after reopening '$kept'" } }
Try-It 'open and save' { CloseForms; SaveG77 'set.g77'; NewCodeplug; OpenG77 'set.g77'; SaveG77 'set-again.g77'; Say "Open then Save: $(Same 'set.g77' 'set-again.g77')"
  $f=OpenForm 'Setting>DMR ID and callsign'; $v=[S]::Get((FieldOf $f 'DMR ID' 1)); CloseForms; if($v -ne '1234567'){ throw "DMR ID is '$v' after Open" }; Say 'ok   the DMR ID is kept after save, New and Open' } }
if($Part -eq 'files'){
Try-It 'only opening a window' { foreach($m in 'Setting>Channels','Setting>VFOs>VFO A','Setting>VFOs>VFO B','channel'){ $n='opened-'+($m -replace '[^A-Za-z]','')+'.g77'; NewCodeplug; [void](OpenCase $m); CloseForms; SaveG77 $n | Out-Null; Say "Only opening $m, against a blank codeplug: $(Same 'blank.g77' $n)" } }
Try-It 'append' { NewCodeplug; ExportCsv 'blank'; & $Python -I "$PSScriptRoot\make_csv.py" "$CsvRoot\blank" "$CsvRoot\input1" pilot "$Out\manifest.csv"; if($LASTEXITCODE){ throw 'make_csv.py failed' }
  AppendCsv 'input1'; ExportCsv 'appended'; $n=@(Import-Csv "$CsvRoot\appended\Channels.csv").Count; if($n -ne 56){ $script:Fails++ }; Say "Append of 55 channels to 1: $n channels"; SaveG77 'appended.g77' } }
Try-It 'stop' { CloseForms; StopCps }; if(-not $CpsProc.HasExited){ $CpsProc.Kill() }
& $Python -I "$PSScriptRoot\check_provenance.py" "$Out\provenance.csv" "$Out" "$CsvRoot"; if($LASTEXITCODE){ $script:Fails++ }
Say "$(if($Fails){"FAIL: $Fails problems"}else{"PASS: $Part"})"
if($env:GITHUB_ACTIONS){ New-Item -ItemType Directory "$PSScriptRoot\pilot-out" | Out-Null; Copy-Item "$Out\pilot.txt","$Out\provenance.csv","$Out\run.log" "$PSScriptRoot\pilot-out" }
[Environment]::Exit([int]($Fails -gt 0))
