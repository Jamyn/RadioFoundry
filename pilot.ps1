# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
# Tries every action the plan needs before the plan is locked. Its files are only hashed, never analysed.
param([string]$RunName='g77-pilot',[string]$Python='python',[switch]$FirstStart,[ValidateSet('settings','files','radio','channel','aprs','modes','append','edit','edit2','rename','limits','limits2','leak','leak2','last','vfo')][string]$Part='settings')
. "$PSScriptRoot\driver.ps1"
foreach($p in $Out,$CsvRoot){ if(Test-Path $p){ throw "already exists: $p" }; New-Item -ItemType Directory $p | Out-Null }
$script:Fails=0; $Utf8=New-Object System.Text.UTF8Encoding($false)
function Say($t){ $t; [IO.File]::AppendAllText("$Out\pilot.txt","$t`n",$Utf8) }
function Hash($n){ (Get-FileHash "$Out\$n").Hash }
function Same($a,$b){ if((Hash $a) -eq (Hash $b)){ 'same file' }else{ 'different file' } }
function Try-It($name,$do){ try{ & $do }catch{ $script:Fails++; Say "FAIL $name : $_"; [W]::Dialogs($CpsPid) | %{ Say "  open popup: '$($_.Text)' [$(Text $_)]"; try{ Press $_ 2 }catch{} }; try{ CloseForms }catch{} } }
function PowerList{ $f=OpenTreeItem 'Channels' '*Channel1*'; $l=[S]::Dump($f) | ?{ $_ -match "COMBOBOX 'Master' 11 choices" }; CloseForms; ($l -replace '^.*choices: ','') }
StartCps -First:$FirstStart; NewCodeplug; SaveG77 'blank.g77'
if($Part -eq 'radio'){ $i=0; foreach($t in $RadioTypes){ $i++; Try-It "radio type $t" {
  SetRadioType $t; Say "RADIO $t : selected"
  NewCodeplug; ReadRadioType; Say "  after New: $Radio"; $p=PowerList; if(-not $script:P0){ $script:P0=$p }; Say "  power choices the same as under the first type: $($p -eq $P0)"; NewCodeplug; SaveG77 "type$i.g77"; Say "  blank codeplug against the first one: $(Same 'blank.g77' "type$i.g77")" } }
  Try-It 'radio type after a restart' { StopCps; StartCps; Say "RADIO after a restart: $Radio" } }
$cases=@('Setting>Boot screen','Display mode',1,'Picture'),@('Setting>Boot screen','Line 1',1,'PILOT1'),@('Setting>Boot screen','Line 2',1,'PILOT2'),@('Setting>Boot screen','Power On Password Enable',1,'on'),@('Setting>Boot screen','Power On Password',1,'123456'),
 @('Setting>DMR ID and callsign','DMR ID',1,'1234567'),@('Setting>DMR ID and callsign','Callsign',1,'T3ST'),@('Setting>Band limits','VHF band limits [MHz]',1,'140'),@('Setting>Band limits','VHF band limits [MHz]',2,'150'),@('Setting>Band limits','UHF band limits [MHz]',1,'410'),@('Setting>Band limits','UHF band limits [MHz]',2,'450'),
 @('Setting>DTMF Settings','First Digit Delay [ms]',1,'600'),@('Setting>DTMF Settings','First Digit Duration [ms]',1,'200'),@('Setting>DTMF Settings','*# Duration [ms]',1,'200'),@('Setting>DTMF Settings','DTMF Tail [ms]',1,'600'),@('Setting>DTMF Settings','DTMF Rate',1,'7'),
 @('Setting>VFOs>VFO A','Bandwidth [KHz]',1,'12.5'),@('Setting>VFOs>VFO A','Offset Step',1,'25'),@('Setting>VFOs>VFO A','Vox',1,'on'),@('Setting>VFOs>VFO B','Color Code',1,'3'),@('Setting>VFOs>VFO B','Force DMO',1,'on'),
 @('channel','Power Level',1,'#5'),@('channel','Force DMO',1,'on'),@('channel','Latitude',1,'10.5'),@('channel','Longitude',1,'-20.25'),@('channel','Use location',1,'on'),@('channel','Mode',1,'FM Broadcast'),@('channel','Mode',1,'AM')
function OpenCase($m){ if($m -eq 'channel'){ OpenTreeItem 'Channels' $(if($Part -eq 'vfo'){ '@1' }else{ '*Channel1*' }) }else{ OpenForm $m } }
if($Part -eq 'settings'){ NewCodeplug
foreach($c in $cases){ Try-It "$($c[0]) / $($c[1])" { $f=OpenCase $c[0]; $was=[S]::Get((FieldOf $f $c[1] $c[2])); SetField $f $c[1] $c[2] $c[3]; $set=[S]::Get((FieldOf $f $c[1] $c[2])); $f=OpenCase $c[0]; $kept=[S]::Get((FieldOf $f $c[1] $c[2]))
  $ok=$set -ne $was -and $kept -eq $set; if(-not $ok){ $script:Fails++ }; Say "$(if($ok){'ok  '}else{'FAIL'}) $($c[0]) / $($c[1]) ($($c[2])): was '$was', entered '$($c[3])', shows '$set', after reopening '$kept'" } }
Try-It 'open and save' { CloseForms; SaveG77 'set.g77'; NewCodeplug; OpenG77 'set.g77'; SaveG77 'set-again.g77'; Say "Open then Save: $(Same 'set.g77' 'set-again.g77')"
  $f=OpenForm 'Setting>DMR ID and callsign'; $v=[S]::Get((FieldOf $f 'DMR ID' 1)); CloseForms; if($v -ne '1234567'){ throw "DMR ID is '$v' after Open" }; Say 'ok   the DMR ID is kept after save, New and Open' } }
function Row($sub,$csv,$col,$val){ Import-Csv (Get-ChildItem "$CsvRoot\$sub" -Filter $csv | Select-Object -First 1).FullName | ?{ "$($_.$col)".Trim() -eq $val } | Select-Object -First 1 }
function Changes($title,$a,$b){ Say $title; foreach($p in $b.PSObject.Properties){ $o=if($a){ "$($a.($p.Name))".Trim() }else{ '' }; if($o -ne "$($p.Value)".Trim()){ Say "  $($p.Name): '$o' -> '$("$($p.Value)".Trim())'" } } }
if($Part -eq 'channel'){
Try-It 'channel window' { NewCodeplug; $f=OpenCase 'channel'; Say 'Fields of a channel''s own window:'; [S]::Dump($f) | %{ Say $_ }; CloseForms }
Try-It 'channel wording' { NewCodeplug; ExportCsv 'w0'; $a=Row 'w0' 'Channels.csv' 'Channel Name' 'Channel1'; $n=0
  foreach($c in @('Mode',1,'Analog'),@('Mode',1,'FM Broadcast'),@('Mode',1,'AM'),@('Latitude',1,'10.5'),@('Longitude',1,'-20.25'),@('Use location',1,'on'),@('TS1 Talker Alias Tx',1,'APRS & Text')){
    $n++; NewCodeplug; $f=OpenCase 'channel'; SetField $f $c[0] $c[1] $c[2]; CloseForms; ExportCsv "w$n"; Changes "Channels.csv after $($c[0]) = $($c[2]):" $a (Row "w$n" 'Channels.csv' 'Channel Name' 'Channel1') } }
}
if($Part -eq 'aprs'){
$aprs=@('Name',1,'PILOTA'),@('Tx SSID',1,'9'),@('Via1',1,'WIDE3'),@('Via1',2,'3'),@('Via2',1,'WIDE4'),@('Via2',2,'4'),@('Icon',1,'#2'),@('Icon',2,'#5'),@('Comment',1,'PILOT TEXT'),@('Position masking',1,'0.05 deg'),@('Use position',1,'on'),@('Latitude',1,'10.5'),@('Longitude',1,'-20.25'),@('Tx Freq [MHz]',1,'144.80000'),@('Transmit QSY',1,'on'),@('Beaconing Silently',1,'on'),@('Baud rate',1,'#2')
Try-It 'add an APRS configuration' { NewCodeplug; $f=OpenForm 'Setting>APRS Configuations'; [S]::Click([S]::Button($f,'Add')); Start-Sleep -Milliseconds 700; CloseForms; AddStep 'add an APRS configuration'; ExportCsv 'aprs0'; $script:Item='APRS1' }
foreach($c in $aprs){ Try-It "APRS / $($c[0]) ($($c[1]))" { $f=OpenTreeItem 'APRS' $Item; $was=[S]::Get((FieldOf $f $c[0] $c[1])); SetField $f $c[0] $c[1] $c[2]; $set=[S]::Get((FieldOf $f $c[0] $c[1])); CloseForms; if($c[0] -eq 'Name'){ $script:Item=$c[2] }
  $f=OpenTreeItem 'APRS' $Item; $kept=[S]::Get((FieldOf $f $c[0] $c[1])); $ok=$set -ne $was -and $kept -eq $set; if(-not $ok){ $script:Fails++ }; Say "$(if($ok){'ok  '}else{'FAIL'}) APRS / $($c[0]) ($($c[1])): was '$was', entered '$($c[2])', shows '$set', after reopening '$kept'"; CloseForms } }
Try-It 'APRS wording' { ExportCsv 'aprs1'; $r={ param($s) Import-Csv (Get-ChildItem "$CsvRoot\$s" -Filter 'APRS*.csv' | Select-Object -First 1).FullName | Select-Object -First 1 }; Changes 'APRS.csv after setting every field:' (& $r 'aprs0') (& $r 'aprs1')
  $f=OpenCase 'channel'; SetField $f 'APRS' 1 $Item; CloseForms; ExportCsv 'aprs2'; Changes "Channels.csv after APRS = ${Item}:" (Row 'aprs1' 'Channels.csv' 'Channel Name' 'Channel1') (Row 'aprs2' 'Channels.csv' 'Channel Name' 'Channel1') } }
function Mode{ $f=OpenCase 'channel'; $m=[S]::Get((FieldOf $f 'Mode' 1)); CloseForms; $m }
function ModeInput($m){ $d="input-$($m -replace ' ','')"; Copy-Item "$CsvRoot\blank" "$CsvRoot\$d" -Recurse; $p="$CsvRoot\$d\Channels.csv"; $t=[IO.File]::ReadAllText($p); $u=$t.Replace(',Digital,',",$m,"); if($u -eq $t){ throw 'channel type not found in the CSV' }; [IO.File]::WriteAllText($p,$u,$Utf8); $d }
if($Part -eq 'modes'){
Try-It 'modes in the file' { foreach($m in 'Analog','FM Broadcast','AM'){ $n="mode-$($m -replace ' ','').g77"; NewCodeplug; $f=OpenCase 'channel'; SetField $f 'Mode' 1 $m; CloseForms; SaveG77 $n; NewCodeplug; OpenG77 $n; $k=Mode; if($k -ne $m){ $script:Fails++ }; Say "Mode $m, after save, New and Open: $k" }
  Say "Analog against FM Broadcast: $(Same 'mode-Analog.g77' 'mode-FMBroadcast.g77')"; Say "Analog against AM: $(Same 'mode-Analog.g77' 'mode-AM.g77')"; Say "FM Broadcast against AM: $(Same 'mode-FMBroadcast.g77' 'mode-AM.g77')" }
Try-It 'modes from a CSV' { NewCodeplug; ExportCsv 'blank'
  foreach($m in 'Analogue','FM Broadcast','AM'){ $d=ModeInput $m; NewCodeplug; ImportCsv $d; Say "Import with Channel Type '$m': the window shows $(Mode)" } } }
if($Part -eq 'append'){
Try-It 'append over a mode' { NewCodeplug; ExportCsv 'blank'; $d=ModeInput 'Analogue'
  foreach($m in 'FM Broadcast','AM'){ NewCodeplug; $f=OpenCase 'channel'; SetField $f 'Mode' 1 $m; CloseForms; AppendCsv $d; Say "Set to $m in the window, then Append of the same channel as 'Analogue': the window shows $(Mode)" } } }
function Table($sub,$csv,$col){ (Import-Csv (Get-ChildItem "$CsvRoot\$sub" -Filter $csv | Select-Object -First 1).FullName | %{ "$($_.$col)".Trim() }) -join ', ' }
function Want($title,$got,$want){ $ok=$got -eq $want; if(-not $ok){ $script:Fails++ }; Say "$(if($ok){'ok  '}else{'FAIL'}) ${title}: $got$(if(-not $ok){" (expected $want)"})" }
# an edited codeplug against a fresh import of its own export
function AgainstFresh($n){ SaveG77 "$n.g77"; ExportCsv $n; NewCodeplug; ImportCsv $n; SaveG77 "$n-fresh.g77"; Say "$n against a fresh import of its own export: $(Same "$n.g77" "$n-fresh.g77")" }
if($Part -eq 'edit'){
Try-It 'control' { NewCodeplug; ExportCsv 'base'; NewCodeplug; ImportCsv 'base'; AgainstFresh 'unedited' }
Try-It 'edited' { NewCodeplug; ImportCsv 'base'; $f=OpenForm 'Setting>Contact>Digital Contacts'; PickRow $f 0; PressButton $f 'Delete Selected'; CloseForms; AgainstFresh 'imported-then-edited' }
Try-It 'channels' { NewCodeplug; $f=OpenForm 'Setting>Channels'; 1..3 | %{ PressButton $f 'Add' }; PickRow $f 1; PressButton $f 'Delete selected rows'; CloseForms; ExportCsv 'ch1'; Want 'delete the second of four channels' (Table 'ch1' 'Channels.csv' 'Channel Name') 'Channel1, Channel3, Channel4'
  $f=OpenForm 'Setting>Channels'; PressButton $f 'Add'; CloseForms; ExportCsv 'ch2'; Say "Add after deleting: numbers $(Table 'ch2' 'Channels.csv' 'Channel Number'), names $(Table 'ch2' 'Channels.csv' 'Channel Name')"
  $f=OpenTreeItem 'Channels' '*Channel1*'; SetField $f 'Name' 1 'Ch'; CloseForms; AgainstFresh 'ch3'; Want 'a shorter channel name' (Table 'ch3' 'Channels.csv' 'Channel Name').Split(',')[0] 'Ch' }
Try-It 'first channel' { NewCodeplug; $f=OpenForm 'Setting>Channels'; PressButton $f 'Add'; PickRow $f 0; [S]::Click([S]::Button($f,'Delete selected rows')); Start-Sleep -Milliseconds 700; if($d=[W]::Dialogs($CpsPid) | Select-Object -First 1){ Say "Deleting the first channel: message [$(Text $d)]"; AfterMessages }; CloseForms; ExportCsv 'ch4'; Say "Deleting the first channel leaves: $(Table 'ch4' 'Channels.csv' 'Channel Name')" }
Try-It 'contact in use' { NewCodeplug; $f=OpenForm 'Setting>Contact>Digital Contacts'; PickRow $f 0; PressButton $f 'Delete Selected'; CloseForms; ExportCsv 'co1'; Say "Deleting a contact that is in a TG list: contacts $(Table 'co1' 'Contacts.csv' 'Contact Name'); first TG list starts with $((Import-Csv "$CsvRoot\co1\TG_Lists.csv" | Select-Object -First 1).Contact1)"; AgainstFresh 'co2' } }
if($Part -eq 'edit2'){
Try-It 'TG list' { NewCodeplug; $f=OpenForm 'Setting>TG Lists'; PickItem $f 2 1; PressButton $f 'Up'; PickItem $f 2 2; PressButton $f 'Delete'; SetField $f 'Name' 1 'TGL'; CloseForms; ExportCsv 'tg1'; $t=Import-Csv "$CsvRoot\tg1\TG_Lists.csv" | Select-Object -First 1; Want 'move and remove a member, and rename' "$($t.'TG List Name'.Trim()): $($t.Contact1), $($t.Contact2), $($t.Contact3), $($t.Contact4)" 'TGL: TG 91 TS1, TG 9, OpenGD77 TG, ' }
Try-It 'zones' { NewCodeplug; $f=OpenForm 'Setting>Zone>Zone List'; $f=PressTool $f 'Add'; $f=PressTool $f 'Add'; $f=OpenForm 'Setting>Zone>Zone Basic'; PickItem $f 1 2; PressButton $f 'Up'; CloseForms; ExportCsv 'zo1'; Say "Zones after moving the third up: $(Table 'zo1' 'Zones.csv' 'Zone Name')"
  $f=OpenTreeItem 'Zones' 'Zone2'; SetField $f 'Name' 1 'Z'; $f=PressTool $f 'Delete'; CloseForms; ExportCsv 'zo2'; Say "Zones after deleting Zone2: $(Table 'zo2' 'Zones.csv' 'Zone Name')"; AgainstFresh 'zo3' }
Try-It 'APRS' { NewCodeplug; $f=OpenForm 'Setting>APRS Configuations'; [S]::Click([S]::Button($f,'Add')); NoPopup 'Add'; $f=OpenForm 'Setting>APRS Configuations'; [S]::Click([S]::Button($f,'Add')); NoPopup 'Add'; AddStep 'add two APRS configurations'; $f=OpenForm 'Setting>APRS Configuations'; PickRow $f 0; PressButton $f 'Delete'; CloseForms; ExportCsv 'ap1'; Want 'delete the first of two APRS configurations' (Table 'ap1' 'APRS*.csv' 'APRS config Name') 'APRS2' }
if($env:GITHUB_ACTIONS){ Try-It 'delete a TG list' { NewCodeplug; ExportCsv 'td0'; TreeMenu 'TG Lists' 'Brandmeister' 'Delete'; ExportCsv 'td1'; Want 'delete the first of two TG lists' (Table 'td1' 'TG_Lists.csv' 'TG List Name') 'DMR MARC'
  Say "The channel that used it: '$(Table 'td0' 'Channels.csv' 'TG List')' before, '$(Table 'td1' 'Channels.csv' 'TG List')' after" } } }
if($Part -eq 'rename'){
Try-It 'rename a contact' { NewCodeplug; $c='Contacts>Digital Contacts'; $f=OpenTreeItem $c 'TG 9'; Say 'Fields of a contact''s own window:'; [S]::Dump($f) | %{ Say $_ }; SetField $f 'Name' 1 'T'; CloseForms; ExportCsv 'rn1'
  Want 'a shorter contact name' (Table 'rn1' 'Contacts.csv' 'Contact Name').Split(',')[0] 'T'; Want 'its name in the TG list' (Import-Csv "$CsvRoot\rn1\TG_Lists.csv" | Select-Object -First 1).Contact1 'T'
  $f=OpenTreeItem $c 'T'; SetField $f 'Call ID' 1 '1234567'; SetField $f 'Repeater Slot' 1 'TS 2'; CloseForms; $f=OpenTreeItem $c 'Parrot 9990'; SetField $f 'Call Type' 1 'All Call'; $id=[S]::Get((FieldOf $f 'Call ID')); CloseForms; SaveG77 'rn2.g77'; NewCodeplug; OpenG77 'rn2.g77'; ExportCsv 'rn2'
  $t=@(Import-Csv "$CsvRoot\rn2\Contacts.csv"); Want 'every field after save, New and Open' "$($t[0].'Contact Name'.Trim()), $($t[0].ID.Trim()), $($t[0].'ID Type'), $($t[0].'TS Override')" 'T, 1234567, Group, 2'; Say "All Call: the window shows ID '$id', the CSV has $($t[1].'Contact Name'.Trim()), $($t[1].ID.Trim()), $($t[1].'ID Type')" }
Try-It 'only opening a contact' { NewCodeplug; [void](OpenTreeItem 'Contacts>Digital Contacts' 'TG 9'); CloseForms; SaveG77 'opened-contact.g77'; Say "Only opening a contact, against a blank codeplug: $(Same 'blank.g77' 'opened-contact.g77')" } }
$lists=if($Part -eq 'limits'){ 'contacts','tglists','zones','dtmf' }elseif($Part -eq 'limits2'){ 'aprs','channels','tgmembers','zonemembers' }else{ @() }
if($lists){ NewCodeplug; ExportCsv 'blank' }
foreach($k in $lists){ Try-It "overfull $k" { & $Python -I "$PSScriptRoot\make_overfull.py" "$CsvRoot\blank" "$CsvRoot\input-$k" $k; if($LASTEXITCODE){ throw 'make_overfull.py failed' }
  if($CpsProc.HasExited){ StartCps }; NewCodeplug; Menu 'File>CSV>Import CSV'; $d=WaitDialog; Press $d 1; $d=WaitDialog; PickFolder $d "input-$k"; $script:Steps+="import input-$k"; $script:Inputs+="input-$k $(FolderHash "$CsvRoot\input-$k")"
  $seen=@(); $w=60; while($m=WaitDialog $w){ $t=(Text $m) -replace [regex]::Escape($env:USERPROFILE),'~'; $b=@([W]::Kids($m.H) | ?{ $_.Class -eq 'Button' }); $seen+="[$t] ($($b.Text -join ', '))"; if($seen.Count -gt 5){ $CpsProc.Kill(); throw "more than 5 messages; the first: $($seen[0..2] -join ' ')" }; Press $m $b[-1].Id | Out-Null; $w=3 }
  $CpsProc.Refresh(); if($CpsProc.HasExited){ throw 'the CPS exited during the import' }; if(-not $CpsProc.Responding){ throw 'the CPS stopped responding' }
  $x="limit-$k"; ExportCsv $x; SaveG77 "$x.g77"
  $file=@{contacts='Contacts';tglists='TG_Lists';zones='Zones';dtmf='DTMF';aprs='APRS';channels='Channels';tgmembers='TG_Lists';zonemembers='Zones'}[$k]
  $in=@(Import-Csv "$CsvRoot\input-$k\$file.csv"); $o=@(Import-Csv "$CsvRoot\$x\$file.csv"); if($k -like '*members'){ $in=@($in[0].PSObject.Properties | Select-Object -Skip 1 | %{ $_.Value } | ?{ $_ }); $o=@($o[0].PSObject.Properties | Select-Object -Skip 1 | %{ $_.Value } | ?{ $_ }) }else{ $c=@($in[0].PSObject.Properties)[$(if($k -eq 'channels'){1}else{0})].Name; $in=@($in | %{ $_.$c.Trim() }); $o=@($o | %{ $_.$c.Trim() }) }
  Say "LIMIT ${k}: gave $($in.Count), kept $($o.Count), the first $($o.Count) in order: $(($in[0..([Math]::Max($o.Count-1,0))] -join '|') -eq ($o -join '|')); first '$($o[0])', last '$($o[-1])'"; $seen | Select-Object -Unique | %{ Say "  message: $_" } } }
# what the last channel numbers do to the APRS list
if($Part -eq 'last'){ NewCodeplug; ExportCsv 'blank'; & $Python -I "$PSScriptRoot\make_overfull.py" "$CsvRoot\blank" "$CsvRoot\input-channels" channels; if($LASTEXITCODE){ throw 'make_overfull.py failed' }
  foreach($s in @('1-1022',1,1022),@('1-1023',1,1023),@('1-1024',1,1024),@('only 1023',1023,1023),@('only 1024',1024,1024)){ Try-It "channels $($s[0])" { $d="input-$($s[0] -replace ' ','')"; Copy-Item "$CsvRoot\blank" "$CsvRoot\$d" -Recurse; $l=[IO.File]::ReadAllLines("$CsvRoot\input-channels\Channels.csv"); [IO.File]::WriteAllLines("$CsvRoot\$d\Channels.csv",[string[]](@($l[0])+$l[$s[1]..$s[2]]),$Utf8)
    NewCodeplug; ImportCsv $d; $x="out-$d"; ExportCsv $x; Say "Channels $($s[0]): export has $(@(Import-Csv "$CsvRoot\$x\Channels.csv").Count) channels and $(@(Import-Csv "$CsvRoot\$x\APRS.csv").Count) APRS configurations; $((Get-ChildItem "$CsvRoot\blank" | ?{ $_.Name -ne 'Channels.csv' -and (Get-FileHash $_.FullName).Hash -ne (Get-FileHash "$CsvRoot\$x\$($_.Name)").Hash } | %{ "$($_.Name) changed" }) -join ', ')" } } }
# does New clear everything that was there before?
$leak=if($Part -eq 'leak'){ 'aprs','dtmf','contacts' }elseif($Part -eq 'leak2'){ 'tglists','zones','channels' }else{ @() }
if($leak){ NewCodeplug; ExportCsv 'blank'; NewCodeplug; ImportCsv 'blank'; SaveG77 'blank-imported.g77' }
foreach($k in $leak){ Try-It "leak $k" { & $Python -I "$PSScriptRoot\make_overfull.py" "$CsvRoot\blank" "$CsvRoot\input-$k" $k; if($LASTEXITCODE){ throw 'make_overfull.py failed' }
  NewCodeplug; ImportCsv "input-$k"; NewCodeplug; SaveG77 "$k-new.g77"; ExportCsv "$k-new"; $file=@{contacts='Contacts';tglists='TG_Lists';zones='Zones';dtmf='DTMF';aprs='APRS';channels='Channels'}[$k]
  Say "LEAK $k, then New: against a blank codeplug: $(Same 'blank.g77' "$k-new.g77"); rows $(@(Import-Csv "$CsvRoot\$k-new\$file.csv").Count), blank has $(@(Import-Csv "$CsvRoot\blank\$file.csv").Count)"
  NewCodeplug; ImportCsv "input-$k"; NewCodeplug; ImportCsv 'blank'; SaveG77 "$k-new-import.g77"; ExportCsv "$k-ni"; Say "  then New and an import of the blank CSVs: against the same import in a fresh CPS: $(Same 'blank-imported.g77' "$k-new-import.g77"); rows $(@(Import-Csv "$CsvRoot\$k-ni\$file.csv").Count)"
  if($k -eq 'channels'){ NewCodeplug; ImportCsv 'input-channels'; SaveG77 'full.g77'; NewCodeplug; OpenG77 'full.g77'; ExportCsv 'full'; Say "1024 channels after save, New and Open: $(@(Import-Csv "$CsvRoot\full\Channels.csv").Count), last number $((Import-Csv "$CsvRoot\full\Channels.csv" | Select-Object -Last 1).'Channel Number')" } } }
if($Part -eq 'files'){
Try-It 'only opening a window' { foreach($m in 'Setting>Channels','Setting>VFOs>VFO A','Setting>VFOs>VFO B','channel','Setting>Contact>Digital Contacts','Setting>TG Lists','Setting>Zone>Zone Basic','Setting>Zone>Zone List','Setting>APRS Configuations'){ $n='opened-'+($m -replace '[^A-Za-z]','')+'.g77'; NewCodeplug; [void](OpenCase $m); CloseForms; SaveG77 $n | Out-Null; Say "Only opening $m, against a blank codeplug: $(Same 'blank.g77' $n)" } }
Try-It 'append' { NewCodeplug; ExportCsv 'blank'; & $Python -I "$PSScriptRoot\make_csv.py" "$CsvRoot\blank" "$CsvRoot\input1" pilot "$Out\manifest.csv"; if($LASTEXITCODE){ throw 'make_csv.py failed' }
  AppendCsv 'input1'; ExportCsv 'appended'; $n=@(Import-Csv "$CsvRoot\appended\Channels.csv").Count; if($n -ne 56){ $script:Fails++ }; Say "Append of 55 channels to 1: $n channels"; SaveG77 'appended.g77' } }
# which values the VFO window keeps, and whether typing needs the field to be left first
if($Part -eq 'vfo'){ Try-It 'vfo values' { NewCodeplug; ExportCsv 'blank'; & $Python -I "$PSScriptRoot\make_samples.py" "$CsvRoot\blank" "$CsvRoot\in-all" E5-A-D smoke; if($LASTEXITCODE){ throw 'make_samples.py failed' }
  Copy-Item "$CsvRoot\in-all\in-E5-A-D" "$CsvRoot\input-vfo" -Recurse; ImportCsv 'input-vfo'; $vfo='Setting>VFOs>VFO A'
  $f=OpenForm $vfo; SetField $f 'Mode' 1 'Digital'; CloseForms; SaveG77 'v0.g77'; $script:n=0
  function LeaveIt($f,$h,$how){ if($how -eq 'enter'){ [W]::Post($h,0x100,13); [W]::Post($h,0x102,13); [W]::Post($h,0x101,13) }elseif($how -eq 'leave'){ $o=FieldOf $f 'TOT [s]' 1; foreach($x in $o){ [W]::PostL($x,0x201,[IntPtr]1,0x50005); [W]::PostL($x,0x202,[IntPtr]0,0x50005) } }; Start-Sleep -Milliseconds 400 }
  function One($m,$label,$v,$how){ $script:n++; $f=OpenCase $m; $h=FieldOf $f $label 1; if($how -eq 'leave'){ [W]::PostL($h,0x201,[IntPtr]1,0x50005); [W]::PostL($h,0x202,[IntPtr]0,0x50005); Start-Sleep -Milliseconds 200 }
    SetField $f $label 1 $v | Out-Null; $typed=[S]::Get($h); LeaveIt $f $h $how; $after=[S]::Get($h); CloseForms; SaveG77 "v$n-a.g77" | Out-Null; $f=OpenCase $m; $x=[S]::Get((FieldOf $f $label 1)); CloseForms; SaveG77 "v$n-b.g77" | Out-Null
    OpenG77 "v$n-a.g77" | Out-Null; $f=OpenCase $m; $y=[S]::Get((FieldOf $f $label 1)); CloseForms; Say "$m / $label = ${v}: typed '$typed', reopened '$x', from the first file '$y'; first file against the start: $(Same 'v0.g77' "v$n-a.g77"); saved again after reopening: $(Same "v$n-a.g77" "v$n-b.g77")"; OpenG77 'v0.g77' | Out-Null }
  $f=OpenForm $vfo; $d=[S]::Dump($f); CloseForms; $d | ?{ $_ -match 'COMBOBOX' } | %{ Say "  $($_.Substring(0,[Math]::Min(160,$_.Length)))" }; Say "timeout label: $(($d -match 'TOT|imeout') -join ' | ')"
  foreach($m in $vfo,'channel'){ foreach($v in '#3','#256','#257','#258','#500','#1024','#1025'){ Try-It "contact $v" { One $m 'Contact' $v 'plain' } } }
  foreach($v in '1','1234567','16777215','99999999',''){ foreach($m in $vfo,'channel'){ Try-It "ID $v" { One $m 'Override master DMR ID' $v 'plain' } } } } }
Try-It 'stop' { CloseForms; StopCps }; if(-not $CpsProc.HasExited){ $CpsProc.Kill() }
& $Python -I "$PSScriptRoot\check_provenance.py" "$Out\provenance.csv" "$Out" "$CsvRoot"; if($LASTEXITCODE){ $script:Fails++ }
Say "$(if($Fails){"FAIL: $Fails problems"}else{"PASS: $Part"})"
if($env:GITHUB_ACTIONS){ New-Item -ItemType Directory "$PSScriptRoot\pilot-out" | Out-Null; Copy-Item "$Out\*.png" "$PSScriptRoot\pilot-out"; Copy-Item "$Out\pilot.txt","$Out\provenance.csv","$Out\run.log" "$PSScriptRoot\pilot-out" }
[Environment]::Exit([int]($Fails -gt 0))
