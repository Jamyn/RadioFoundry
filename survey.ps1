# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
# Lists every settings window of the CPS: fields, choices, limits, defaults and table columns.
param([string]$RunName='g77-survey',[switch]$FirstStart,[switch]$AllRadioTypes)
. "$PSScriptRoot\driver.ps1"
if(Test-Path $Out){ throw "already exists: $Out" }; New-Item -ItemType Directory $Out | Out-Null
. "$PSScriptRoot\windows.ps1"
Add-Type -AssemblyName System.Windows.Forms,System.Drawing
$Utf8=New-Object System.Text.UTF8Encoding($false); $shot=0
function Say($t){ foreach($l in $t){ $l; [IO.File]::AppendAllText("$Out\survey.txt","$l`n",$Utf8) } }
function Shot($name){ if(-not $env:GITHUB_ACTIONS){ return }; $script:shot++; $b=[System.Windows.Forms.SystemInformation]::VirtualScreen; $i=New-Object System.Drawing.Bitmap($b.Width,$b.Height)
  [System.Drawing.Graphics]::FromImage($i).CopyFromScreen($b.Location,[System.Drawing.Point]::Empty,$b.Size); $i.Save("$Out\$('{0:d2}' -f $script:shot)-$($name -replace '[^A-Za-z0-9]+','-').png"); $i.Dispose() }
function TreeRoot{ $h=[W]::Kids($CpsProc.MainWindowHandle) | ?{ $_.Class -like '*SysTreeView32*' } | Select-Object -First 1; if($h){ $r=[Tree]::Root($h.H); "$([Tree]::Name($h.H,$r)): $(([Tree]::Kids($h.H,$r) | %{ [Tree]::Name($h.H,$_) }) -join ', ')" } }
$code=1
try{
  StartCps -First:$FirstStart
  Say "Radio type at start: $(TreeRoot)"
  $types=if($AllRadioTypes){ $RadioTypes }else{ @('') }
  foreach($type in $types){
    if($type){ SetRadioType $type; $CpsProc.Refresh() }
    NewCodeplug
    Say '',"######## Radio type: $(if($type){$type}else{'unchanged'})","Tree: $(TreeRoot)"
    foreach($m in $SettingMenus){
      Menu $m; $f=@(); for($n=0;$n -lt 30 -and -not $f.Count;$n++){ Start-Sleep -Milliseconds 100; $f=@([S]::Forms($CpsProc.MainWindowHandle)) }; Start-Sleep -Milliseconds 300
      Say '',"== $m"
      if($d=[W]::Dialogs($CpsPid) | Select-Object -First 1){ throw "popup in ${m}: [$(Text $d)]" }
      if(-not $f.Count){ Say '  no window opened'; continue }
      Say "Window '$([S]::Text($f[0]))'"; Say ([S]::Dump($f[0])); Shot "$($RadioTypes.IndexOf($type)) $m"
      if($m -eq 'Setting>APRS Configuations'){ [S]::Click([S]::Button($f[0],'Add')); Start-Sleep -Milliseconds 700; Say '-- after Add'; foreach($g in [S]::Forms($CpsProc.MainWindowHandle)){ Say "Window '$([S]::Text($g))'"; Say ([S]::Dump($g)) }; Shot "$($RadioTypes.IndexOf($type)) APRS after Add" }
      foreach($g in [S]::Forms($CpsProc.MainWindowHandle)){ [S]::Close($g) }
      for($n=0;$n -lt 30 -and @([S]::Forms($CpsProc.MainWindowHandle)).Count;$n++){ Start-Sleep -Milliseconds 100 }
      if($d=[W]::Dialogs($CpsPid) | Select-Object -First 1){ throw "popup closing ${m}: [$(Text $d)]" }
    } }
  StopCps; Log 'PASS: survey complete'; $code=0
}catch{ Log "FAIL: $_ at line $($_.InvocationInfo.ScriptLineNumber)"; Shot 'failure'; [W]::Dialogs($CpsPid) | %{ Log "open dialog: '$($_.Text)' [$(Text $_)]" } }
if($env:GITHUB_ACTIONS){ Copy-Item $Out "$PSScriptRoot\survey-out" -Recurse }
[Environment]::Exit($code)
