# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
# Installs the CPS on a GitHub runner, starts it without a radio, and looks: screenshots, window texts, the menu, and Help > About.
# It stops at anything that looks like a license. It opens, saves and exports no codeplug, and uses no other menu item.
# -Test checks the decisions and starts nothing. Window text goes to the output folder only, not to the log.
param([string]$Installer,[string]$Out,[ValidateSet('pages','silent')][string]$How='pages',[switch]$Test)
$ErrorActionPreference='Stop'
function Decide($items){      # what to do on an installer page: terms (stop), a button to press, or wait
    $all=($items | ForEach-Object { Clean $_.Text }) -join "`n"
    $b=@($items | Where-Object { $_.Class -match 'button' } | ForEach-Object { Clean $_.Text })
    if($b -match '\b(accept|agree)\b|\u63A5\u53D7|\u540C\u610F' -or $all -match 'licen[sc]e|\u8BB8\u53EF|copyright|all rights reserved|disclaimer'){ return 'terms' }
    $on=@($items | Where-Object { $_.Class -match 'button' -and $_.Enabled } | ForEach-Object { Clean $_.Text })
    foreach($t in 'Finish','Install','Next'){ if($on -match "^$t$"){ return $t } }
    if(($items.Class -match 'combobox') -and ($on -match '^OK$')){ return 'OK' }
    'wait'
}
if($Test){
    function Clean($t){ (("$t" -replace '&','') -replace '[<>]','').Trim() }
    function I($c,$t,$e=$true){ [pscustomobject]@{Class=$c;Text=$t;Enabled=$e} }
    $cases=@(
        @('OK',@((I 'TNewStaticText' 'Select the language'),(I 'TNewComboBox' 'English'),(I 'TNewButton' 'OK'))),
        @('Next',@((I 'TNewStaticText' 'Select Destination Location'),(I 'TNewButton' '&Next >'),(I 'TNewButton' 'Cancel'))),
        @('Install',@((I 'TNewStaticText' 'Ready to Install'),(I 'TNewButton' '< &Back'),(I 'TNewButton' '&Install'))),
        @('Finish',@((I 'TNewStaticText' 'Completing the Setup'),(I 'TNewButton' '&Finish'))),
        @('terms',@((I 'TNewStaticText' 'License Agreement'),(I 'TNewButton' '&Next >'))),
        @('terms',@((I 'TRichEditViewer' 'Copyright. All rights reserved.'),(I 'TNewButton' '&Next >'))),
        @('wait',@((I 'TNewStaticText' 'Installing'),(I 'TNewButton' '&Next >' $false),(I 'TNewButton' 'Cancel'))),
        @('wait',@((I 'Static' 'Install this driver?'),(I 'Button' '&Yes'),(I 'Button' '&No'))))
    $bad=0; foreach($c in $cases){ $got=Decide $c[1]; if($got -ne $c[0]){ $bad++; "FAIL wanted $($c[0]), got $got" } }
    "$($cases.Count-$bad) of $($cases.Count) decisions right"; exit [int]($bad -ne 0)
}
if($env:GITHUB_ACTIONS -ne 'true'){ throw 'This runs on GitHub only.' }
New-Item -ItemType Directory -Force $Out | Out-Null; $script:n=0
. "$PSScriptRoot\anytone-rdt-d578uv-windows.ps1"
$before=@([W]::Top())
if(Test-Path 'C:\Anytone'){ throw 'C:\Anytone is there already' }      # Get-ChildItem -Recurse on a missing folder would search the whole drive
$p=if($How -eq 'silent'){ Start-Process $Installer -PassThru -ArgumentList '/VERYSILENT','/SUPPRESSMSGBOXES','/NORESTART','/SP-',('/LOG="'+$Out+'\setup.log"') } else { Start-Process $Installer -PassThru }
$last=''; $quiet=[DateTime]::Now; $end='timeout'; $limit=[DateTime]::Now.AddMinutes(4)
while([DateTime]::Now -lt $limit){
    Start-Sleep -Milliseconds 500; $i=@(Items); $sig=Signature $i
    if($p.HasExited -and -not $i.Count){ $end="exit code $($p.ExitCode)"; break }
    if($sig -ne $last){ $last=$sig; $quiet=[DateTime]::Now; continue }
    $still=([DateTime]::Now-$quiet).TotalSeconds; if($still -lt 1.5 -or -not $i.Count){ continue }
    $d=Decide $i
    if($d -eq 'wait'){ if($still -gt 40){ Keep $i 'unknown'; $end='unknown page'; break }; continue }
    Keep $i $d; if($d -eq 'terms'){ $end='terms'; break }
    if($d -eq 'Finish'){ foreach($c in $i){ if($c.Class -match 'checklist'){ 'the last page offers to start something' } } }
    [void](Press $i "^$d$"); $last=''
}
"installer: $end"
if($end -notmatch '^exit code'){ exit 0 }
$menu=@(@("$env:ProgramData\Microsoft\Windows\Start Menu","$env:APPDATA\Microsoft\Windows\Start Menu","$env:PUBLIC\Desktop","$env:USERPROFILE\Desktop") | Where-Object { Test-Path $_ })
if(-not (Test-Path 'C:\Anytone')){ 'nothing in C:\Anytone'; exit 0 }
$sh=New-Object -ComObject WScript.Shell
$links=@(Get-ChildItem $menu -Recurse -Filter *.lnk -ErrorAction SilentlyContinue | ForEach-Object { $l=$sh.CreateShortcut($_.FullName); [pscustomobject]@{Link=$_.FullName;Target=$l.TargetPath;Dir=$l.WorkingDirectory} } | Where-Object { $_.Target -like 'C:\Anytone\*' })
$links | Format-List | Out-String -Width 300 | Set-Content -Encoding UTF8 "$Out\links.txt"
Get-ChildItem 'C:\Anytone' -Recurse -File | ForEach-Object { "$($_.Length)`t$($_.FullName)" } | Set-Content -Encoding UTF8 "$Out\installed.txt"
$prog=@($links | Where-Object { $_.Target -like '*.exe' -and $_.Target -notmatch 'unins' } | Sort-Object Target -Unique); "programs with a shortcut: $($prog.Count)"
if(-not $prog.Count){ exit 0 }
$exe=$prog[0].Target; "program SHA-256: $((Get-FileHash $exe).Hash.ToLower())"
foreach($w in [W]::Top()){ if($before -notcontains $w){ $id=[uint32]0; [void][W]::GetWindowThreadProcessId($w,[ref]$id); 'a window was already open after the installer' } }
$q=Start-Process $exe -WorkingDirectory (Split-Path $exe) -PassThru
foreach($s in 4,8){ Start-Sleep $s; Keep @(Items) "started-$s" }
"program running: $(-not $q.HasExited)$(if($q.HasExited){", exit code $($q.ExitCode)"})"
$items=@(Items); "windows: $(@($items.Window | Sort-Object -Unique).Count), controls: $($items.Count)"
Add-Type -AssemblyName UIAutomationClient,UIAutomationTypes
$lines=New-Object Collections.Generic.List[string]; $walk=[Windows.Automation.TreeWalker]::ControlViewWalker
function Tree($e,$d){ if($d -gt 7 -or $lines.Count -gt 1500){ return }; $c=$e.Current; $lines.Add(('  '*$d)+$c.ControlType.ProgrammaticName+' | '+$c.Name+' | '+$c.ClassName+' | '+$c.AutomationId); $k=$walk.GetFirstChild($e); while($k){ Tree $k ($d+1); $k=$walk.GetNextSibling($k) } }
$menus=@()
foreach($w in @($items.Window | Sort-Object -Unique)){ try { Tree ([Windows.Automation.AutomationElement]::FromHandle($w)) 0 } catch { $lines.Add('tree failed') }; foreach($m in [W]::Menu($w)){ $menus+=[pscustomobject]@{W=$w;Id=$m.Split("`t")[0];Text=$m.Split("`t")[1]} } }
$lines | Set-Content -Encoding UTF8 "$Out\tree.txt"; $menus | ForEach-Object { "$($_.Id)`t$($_.Text)" } | Set-Content -Encoding UTF8 "$Out\menu.txt"
"lines in the window tree: $($lines.Count), menu items: $($menus.Count)"
$about=@($menus | Where-Object { $_.Id -ne 'sub' -and (Clean $_.Text) -match '/[^/]*about[^/]*$' })[0]
if($about){ [void][W]::PostMessage($about.W,0x111,[IntPtr][int]$about.Id,[IntPtr]::Zero); Start-Sleep 3; Keep @(Items) 'about' } else { 'no About item in a standard menu' }
if(-not $q.HasExited){ $q.Kill() }
