# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
# Takes the CPS through steps.json, which make_samples.py writes for one group of samples in PLAN.md.
param([Parameter(Mandatory)][string]$Group,[string]$RunName='g77-samples',[string]$Python='python',[switch]$FirstStart,[switch]$Smoke,[string]$Only='*')
. "$PSScriptRoot\driver.ps1"
$Held=$Group -in 'F','H6'     # held back: only names and hashes may reach the public log
foreach($p in $Out,$CsvRoot){ if(Test-Path $p){ throw "already exists: $p" }; New-Item -ItemType Directory $p | Out-Null }
$script:First=@{}; $script:Fails=0; $script:Rows=New-Object Collections.Generic.List[object]; $Watch=[Diagnostics.Stopwatch]::StartNew()
function Window($w,$tree){ if($tree){ OpenTreeItem $w[0] $w[1] }else{ OpenForm $w[0] } }
# with $file the codeplug is saved before the value is read back, because opening a window again can change it
function SetOne($w,$tree,$label,$nth,$v,$file){ $f=Window $w $tree; $h=FieldOf $f $label $nth; if(-not [S]::Enabled($h)){ CloseForms; return @('','not offered') }
  # '@first' is what the field held before its first value
  $key="$($w -join '>')|$label|$nth"; if($v -eq '@first'){ $v=$First[$key]; if($null -eq $v){ throw "no first value for $label" } }elseif(-not $First.ContainsKey($key)){ $t=[S]::Get($h); $First[$key]=if([S]::Kind($h) -eq 'COMBOBOX'){ "#$([S]::Index($h))" }elseif($t -eq [string][char]0x221E){ '0' }else{ $t } }
  try{ SetField $f $label $nth $v }catch{ if("$_" -notlike 'no choice*'){ throw }; CloseForms; return @('','not offered') }; CloseForms; if($file){ SaveG77 $file | Out-Null }; ReadOne $w $tree $label $nth $v }
function ReadOne($w,$tree,$label,$nth,$v){ if($label -eq 'Name' -and $tree -and $w[1] -notlike '@*'){ $w=@($w[0],$v) }; $f=Window $w $tree; $h=FieldOf $f $label $nth; $x=[S]::Get($h); $i=[S]::Index($h); CloseForms
  $r=if($v -like '#*'){ if($i -eq [int]$v.Substring(1)){ 'same' }else{ 'changed' } }elseif($x -ceq $v){ 'same' }elseif(($v -eq '0' -and $x -eq [string][char]0x221E) -or ($v -match '^-?[\d.]+$' -and $x -match '^-?[\d.]+$' -and [decimal]$v -eq [decimal]$x)){ 'reformatted' }else{ 'changed' }
  @($x,$r) }
function Row($file,$w,$row,$label,$nth,$v,$x,$r){ $Rows.Add([pscustomobject][ordered]@{ File=$file; Window=$w -join '>'; Row=$row; Field=$label+$(if($nth -gt 1){ " ($nth)" }); Entered=$v; Shown=$x; Result=$r }) }
# goes through the channel windows with Next; set: the mode for each channel, $null to leave it
function EachChannel($n,$do,$sample){ $f=OpenTreeItem 'Channels' '@1'; $map=1..$n; $total=0
  for($k=0;$k -lt 100 -and -not $total;$k++){ foreach($t in [S]::Tools((Wins)[0],'')){ if($t -match '^\s*\d+ / (\d+)'){ $total=[int]$Matches[1] } }; Start-Sleep -Milliseconds 30 }
  if($total -ne $n){ CloseForms; $script:Extra++; $x="$sample-names$Extra"; ExportCsv $x | Out-Null; $all=@(Import-Csv "$CsvRoot\$x\Channels.csv"); $map=@($all | ?{ $_.'Channel Name'.Trim() } | %{ [int]$_.'Channel Number' }); Public "$sample has $total channel windows for $n rows; $($map.Count) have a name"
    if($map.Count -ne $total){ throw "$total windows, but $($map.Count) channels with a name" }; $n=$total; $f=OpenTreeItem 'Channels' '@1' }
  for($i=1;$i -le $n;$i++){ for($k=0;;$k++){ $f=(Wins)[0]; if($f -and ([S]::Tools($f,'') | ?{ $_ -match "^\s*$i / $n\b" })){ break }; if($k -gt 100){ throw "channel window $i of $n didn't come up; the window shows '$([S]::Tools((Wins)[0],'') -join '|')'" }; Start-Sleep -Milliseconds 30 }
    & $do $f $map[$i-1]; if($i -lt $n){ if([W]::Dialogs($CpsPid).Count){ throw 'popup in a channel window' }; [void][S]::Tools($f,'Next') } }; CloseForms }
function Do-Step($s,$sample){ $a=@($s | Select-Object -Skip 1)
  switch($s[0]){
    'new'{ NewCodeplug } 'restart'{ StopCps; StartCps } 'radio'{ if($Radio -ne $a[0]){ SetRadioType $a[0] } }
    'import'{ ImportCsv "in-$($a[0])" } 'importout'{ ImportCsv $a[0] } 'append'{ AppendCsv "in-$($a[0])" } 'export'{ ExportCsv $a[0] }
    'save'{ SaveG77 "$($a[0]).g77" } 'open'{ OpenG77 "$($a[0]).g77" }
    'same'{ $same=(Get-FileHash "$Out\$($a[0]).g77").Hash -eq (Get-FileHash "$Out\$($a[1]).g77").Hash; Public "$(if($same){'same'}else{'DIFFERENT'}): $($a[0]) and $($a[1])"; Row $a[1] @('file') '' 'same file as' 1 $a[0] '' $(if($same){'same'}else{'changed'}) }
    'touch'{ [void](OpenForm $a[0]); CloseForms } 'touchtree'{ [void](OpenTreeItem $a[0] $a[1]); CloseForms }
    'fill'{ foreach($x in $a[1]){ $r=SetOne @($a[0]) $false $x[0] $x[1] $x[2]; Row $sample @($a[0]) '' $x[0] $x[1] $x[2] $r[0] $r[1] } }
    'tree'{ $n=$a[1]; foreach($x in $a[2]){ $r=SetOne @($a[0],$n) $true $x[0] $x[1] $x[2]; Row $sample @($a[0],$n) '' $x[0] $x[1] $x[2] $r[0] $r[1]; if($x[0] -eq 'Name' -and $n -notlike '@*'){ $n=$x[2] } } }
    'set'{ $r=SetOne @($a[0]) $false $a[1] $a[2] $a[3] "$($a[4]).g77"; Row $a[4] @($a[0]) '' $a[1] $a[2] $a[3] $r[0] $r[1]; if($r[1] -eq 'not offered'){ SaveG77 "$($a[4]).g77" } }
    'settree'{ $w=@($a[0],$a[1]); $r=SetOne $w $true $a[2] $a[3] $a[4] "$($a[5]).g77"; Row $a[5] $w '' $a[2] $a[3] $a[4] $r[0] $r[1]; if($r[1] -eq 'not offered'){ SaveG77 "$($a[5]).g77" } }
    'readback'{ $r=ReadOne @($a[0]) $false $a[1] $a[2] $a[3]; Row "$sample after Open" @($a[0]) '' $a[1] $a[2] $a[3] $r[0] $r[1] }
    'readbacktree'{ $r=ReadOne @($a[0],$a[1]) $true $a[2] $a[3] $a[4]; Row "$sample after Open" @($a[0],$a[1]) '' $a[2] $a[3] $a[4] $r[0] $r[1] }
    'modes'{ $m=$a[0]; EachChannel $m.Count { param($f,$i) $v=$m[$i-1]; if($v){ if(-not [S]::Choose((FieldOf $f 'Mode'),$v)){ throw "no mode $v" }; Start-Sleep -Milliseconds 30 } } $sample; AddStep "channel windows with Next: Mode = $(($m | %{ if($_){$_}else{'-'} } | Group-Object | %{ "$($_.Name) x$($_.Count)" }) -join ', ')"; $script:LastModes=$m }
    'readmodes'{ EachChannel $a[1] { param($f,$i) $x=[S]::Get((FieldOf $f 'Mode')); $v=$LastModes[$i-1]; if($v){ Row $sample @('Channel window') "$i" 'Mode' 1 $v $x $(if($x -eq $v){'same'}else{'changed'}) } } $sample }
    'button'{ $f=OpenForm $a[0]; PressButton $f $a[1]; CloseForms } 'rowbutton'{ $f=OpenForm $a[0]; PickRow $f $a[1]; PressButton $f $a[2]; CloseForms }
    'itembutton'{ $f=OpenForm $a[0]; PickItem $f $a[1] $a[2]; PressButton $f $a[3]; CloseForms } 'treeitembutton'{ $f=OpenTreeItem $a[0] $a[1]; PickItem $f $a[2] $a[3]; PressButton $f $a[4]; CloseForms }
    'toolon'{ $f=OpenTreeItem $a[0] $a[1]; [void](PressTool $f $a[2]); CloseForms } 'treemenu'{ TreeMenu $a[0] $a[1] $a[2]; CloseForms }
    default{ throw "unknown step $($s[0])" } } }
function Public($t){ if($Held -and $t -notmatch '^(done|FAIL sample|PASS|FAIL:|results|provenance|same|DIFFERENT|group)'){ return }; Write-Host "$([int]$Watch.Elapsed.TotalSeconds) s $t" }
function Start-Fresh([switch]$First){ StartCps -First:$First | Out-Null; if($Radio -ne $RadioTypes[1]){ SetRadioType $RadioTypes[1] | Out-Null } }
try{
  Start-Fresh -First:$FirstStart; NewCodeplug | Out-Null; ExportCsv 'blank' | Out-Null
  $o=& $Python -I "$PSScriptRoot\make_samples.py" "$CsvRoot\blank" $CsvRoot $Group $(if($Smoke){'smoke'}); if($LASTEXITCODE){ throw 'make_samples.py failed' }; Public "group $o"
  foreach($f in 'steps.json','manifest.csv'){ Public "$f sha256 $((Get-FileHash "$CsvRoot\$f").Hash)" }
  $plan=Get-Content "$CsvRoot\steps.json" -Raw -Encoding UTF8 | ConvertFrom-Json
  foreach($s in $plan){ if($s.sample -notlike $Only){ continue }
    $from=0; $First.Clear(); try{ foreach($st in $s.steps){ $from++; Do-Step $st $s.sample | Out-Null }; Public "done $($s.sample)" }
    catch{ $script:Fails++; Log "FAILED $($s.sample) step ${from}: $_" | Out-Null; Public "FAIL sample $($s.sample) step $from$(if(-not $Held){" ($(($s.steps[$from-1] | ConvertTo-Json -Compress -Depth 5) -replace '^(.{150}).*','$1')): $_"})"
      if(-not $Held){ [W]::Dialogs($CpsPid) | %{ Public "  open popup: '$($_.Text)' [$(Text $_)]" } }
      if($env:GITHUB_ACTIONS -and -not $Held){ Add-Type -AssemblyName System.Windows.Forms,System.Drawing; $b=[System.Windows.Forms.SystemInformation]::VirtualScreen; $i=New-Object System.Drawing.Bitmap($b.Width,$b.Height); [System.Drawing.Graphics]::FromImage($i).CopyFromScreen($b.Location,[System.Drawing.Point]::Empty,$b.Size); $i.Save("$Out\fail-$($s.sample).png") }
      if(-not $CpsProc.HasExited){ $CpsProc.Kill() }; if($Fails -ge 6){ throw 'too many failures' }; Start-Fresh } }
  StopCps | Out-Null
}catch{ $script:Fails++; Log "FAILED: $_" | Out-Null; Public "FAIL: $(if($Held){'stopped early'}else{$_})" }
if($CpsProc -and -not $CpsProc.HasExited){ $CpsProc.Kill() }
$Rows | Export-Csv "$Out\windows.csv" -NoTypeInformation -Encoding UTF8
$r=& $Python "$PSScriptRoot\compare_samples.py" $CsvRoot "$Out\windows.csv" "$Out\results.csv" $(if($Held){'quiet'}); if($LASTEXITCODE){ $script:Fails++ }; $r | %{ Public $_ }
$r=& $Python -I "$PSScriptRoot\check_provenance.py" "$Out\provenance.csv" $Out $CsvRoot; if($LASTEXITCODE){ $script:Fails++ }; $r | Select-Object -First 10 | %{ Public $_ }
Import-Csv "$Out\provenance.csv" | Select-Object File,SHA-256 | Export-Csv "$Out\hashes.csv" -NoTypeInformation -Encoding UTF8; Copy-Item "$CsvRoot\manifest.csv","$CsvRoot\steps.json" $Out
Public "$(if($Fails){"FAIL: $Fails problems"}else{'PASS'}), $(@(Get-ChildItem $Out -Filter *.g77).Count) .g77 files"
[Environment]::Exit([int]($Fails -gt 0))
