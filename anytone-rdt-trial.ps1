# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
# Installs one CPS page by page on a GitHub runner, starts it without a radio, and looks: pictures, window texts, the menu, and Help > About.
# It stops at anything that looks like terms. It opens, saves and exports no codeplug, and uses no other menu item.
# Window text goes to the output folder only. The log and result.txt get one line of findings, without text from the program.
# -Test checks the decisions and starts nothing.
param([string]$Key,[string]$Installer,[string]$Out,[string]$Public,[switch]$Test)
$ErrorActionPreference='Stop'
$TERMS='licen[sc]e (agreement|terms)|end.user|\beula\b|terms (of|and) |reverse.engineer|decompil|disassembl|prohibit|\b(accept|agree)\b|\u8BB8\u53EF|\u63A5\u53D7|\u540C\u610F'
function Decide($items){      # what to do on an installer page: terms (stop), a button to press, or wait
    $all=($items | ForEach-Object { Clean $_.Text }) -join "`n"
    if($all -match $TERMS -or $all -match 'licen[sc]e|copyright|all rights reserved|disclaimer'){ return 'terms' }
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
        @('terms',@((I 'TNewRadioButton' 'I &accept the agreement'),(I 'TNewButton' '&Next >'))),
        @('terms',@((I 'TRichEditViewer' 'Copyright. All rights reserved.'),(I 'TNewButton' '&Next >'))),
        @('terms',@((I 'TRichEditViewer' 'You may not reverse engineer this.'),(I 'TNewButton' '&Next >'))),
        @('wait',@((I 'TNewStaticText' 'Installing'),(I 'TNewButton' '&Next >' $false),(I 'TNewButton' 'Cancel'))),
        @('wait',@((I 'Static' 'Install this driver?'),(I 'Button' '&Yes'),(I 'Button' '&No'))))
    $bad=0; foreach($c in $cases){ $got=Decide $c[1]; if($got -ne $c[0]){ $bad++; "FAIL wanted $($c[0]), got $got" } }
    "$($cases.Count-$bad) of $($cases.Count) decisions right"; exit [int]($bad -ne 0)
}
if($env:GITHUB_ACTIONS -ne 'true'){ throw 'This runs on GitHub only.' }
New-Item -ItemType Directory -Force $Out,$Public | Out-Null; $script:n=0
$r=[ordered]@{key=$Key;installer='';installed='no';folder='';started='no';terms='none seen';menu=0;about='no';copyright='no'}
function Result { $l=($r.GetEnumerator() | ForEach-Object { "$($_.Key)=$($_.Value)" }) -join "`t"; "RESULT`t$l"; [IO.File]::WriteAllText("$Public\result-$Key.txt",$l+"`n") }
. "$PSScriptRoot\anytone-rdt-d578uv-windows.ps1"
$menus=@(@("$env:ProgramData\Microsoft\Windows\Start Menu","$env:APPDATA\Microsoft\Windows\Start Menu","$env:PUBLIC\Desktop","$env:USERPROFILE\Desktop") | Where-Object { Test-Path $_ })
$sh=New-Object -ComObject WScript.Shell
function Links { @(Get-ChildItem $menus -Recurse -Filter *.lnk -ErrorAction SilentlyContinue | ForEach-Object { $l=$sh.CreateShortcut($_.FullName); [pscustomobject]@{Link=$_.FullName;Target=$l.TargetPath;Dir=$l.WorkingDirectory} }) }
function Terms($items,$where){ $all=($items | ForEach-Object { Clean $_.Text }) -join "`n"; if($all -match 'copyright'){ $r.copyright='yes' }; if($all -match $TERMS -or $all -match 'licen[sc]e'){ $r.terms="$where"; $true } else { $false } }
try {
    $old=@(Links | ForEach-Object Link); $before=@([W]::Top()); $p=Start-Process $Installer -PassThru
    $last=''; $quiet=[DateTime]::Now; $end='timeout'; $limit=[DateTime]::Now.AddMinutes(5)
    while([DateTime]::Now -lt $limit){
        Start-Sleep -Milliseconds 500; $i=@(Items); $sig=Signature $i
        if($p.HasExited -and ($end -eq 'finished' -or -not $i.Count)){ $end="exit code $($p.ExitCode)"; break }
        if($sig -ne $last){ $last=$sig; $quiet=[DateTime]::Now; continue }
        $still=([DateTime]::Now-$quiet).TotalSeconds; if($still -lt 1.5 -or -not $i.Count){ continue }
        $d=Decide $i
        if($d -eq 'wait'){ if($still -gt 40){ Keep $i 'unknown'; $end='unknown page'; break }; continue }
        Keep $i $d; if($d -eq 'terms'){ [void](Terms $i 'installer'); if($r.terms -eq 'none seen'){ $r.terms='installer, notice only' }; $end='terms'; break }
        [void](Press $i "^$d$"); $last=''; if($d -eq 'Finish'){ $end='finished' }
    }
    $r.installer=$end
    if($end -ne 'exit code 0'){ return }
    $new=@(Links | Where-Object { $old -notcontains $_.Link }); $new | Format-List | Out-String -Width 300 | Set-Content -Encoding UTF8 "$Out\links.txt"
    $prog=@($new | Where-Object { $_.Target -like '*.exe' -and $_.Target -notmatch 'unins' } | Sort-Object Target -Unique); "programs with a new shortcut: $($prog.Count)"
    if($prog.Count -ne 1){ $r.installed="$($prog.Count) programs"; if(-not $prog.Count){ return } } else { $r.installed='yes' }
    $exe=$prog[0].Target; $dir=Split-Path $exe; $r.folder=$dir; "program SHA-256: $((Get-FileHash $exe).Hash.ToLower())"
    Get-ChildItem $dir -Recurse -File | ForEach-Object { "$((Get-FileHash $_.FullName).Hash.ToLower())`t$($_.Length)`t$($_.FullName)" } | Set-Content -Encoding UTF8 "$Out\installed.txt"
    Get-Process | Where-Object { $_.Path -eq $exe } | ForEach-Object { 'the installer had started the program: ended'; $_.Kill(); Start-Sleep 2 }
    $q=Start-Process $exe -WorkingDirectory $dir -PassThru
    foreach($s in 4,8){ Start-Sleep $s; Keep @(Items) "started-$s" }
    if($q.HasExited){ $r.started="ended with $($q.ExitCode)"; return }
    $items=@(Items); $r.started="$(@($items.Window | Sort-Object -Unique).Count) windows"; [void](Terms $items 'first start')
    Add-Type -AssemblyName UIAutomationClient,UIAutomationTypes
    $lines=New-Object Collections.Generic.List[string]; $walk=[Windows.Automation.TreeWalker]::ControlViewWalker
    function Tree($e,$d){ if($d -gt 7 -or $lines.Count -gt 1500){ return }; $c=$e.Current; $lines.Add(('  '*$d)+$c.ControlType.ProgrammaticName+' | '+$c.Name+' | '+$c.ClassName+' | '+$c.AutomationId); $k=$walk.GetFirstChild($e); while($k){ Tree $k ($d+1); $k=$walk.GetNextSibling($k) } }
    $m=@()
    foreach($w in @($items.Window | Sort-Object -Unique)){ try { Tree ([Windows.Automation.AutomationElement]::FromHandle($w)) 0 } catch { $lines.Add('tree failed') }; foreach($x in [W]::Menu($w)){ $m+=[pscustomobject]@{W=$w;Id=$x.Split("`t")[0];Text=$x.Split("`t")[1]} } }
    $lines | Set-Content -Encoding UTF8 "$Out\tree.txt"; $m | ForEach-Object { "$($_.Id)`t$($_.Text)" } | Set-Content -Encoding UTF8 "$Out\menu.txt"; $r.menu=$m.Count
    $about=@($m | Where-Object { $_.Id -ne 'sub' -and (Clean $_.Text) -match '/[^/]*about[^/]*$' })[0]
    if($about){ [void][W]::PostMessage($about.W,0x111,[IntPtr][int]$about.Id,[IntPtr]::Zero); Start-Sleep 3; $a=@(Items); Keep $a 'about'; $r.about="$(@($a.Window | Sort-Object -Unique).Count) windows"; if($r.terms -eq 'none seen'){ [void](Terms $a 'about') } }
    if(-not $q.HasExited){ $q.Kill() }
} finally { Result }
