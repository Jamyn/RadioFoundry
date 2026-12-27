# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
# Shows the installer's pages up to its license, then cancels. It never accepts and never installs: it stops at a license, folder or install
# page, and at any page it doesn't know. The window text goes to the output folder only, not to the log.
# -Test checks the decisions and starts nothing. The rest runs on GitHub only.
param([string]$Installer,[string]$Out,[switch]$Test)
$ErrorActionPreference='Stop'
function Clean($t){ (("$t" -replace '&','') -replace '[<>]','').Trim() }
function Decide($items){      # items: Class, Text, Enabled of every visible window and control
    $all=($items | ForEach-Object { Clean $_.Text }) -join "`n"
    $buttons=@($items | Where-Object { $_.Class -match 'button' } | ForEach-Object { Clean $_.Text })
    if($buttons -match '\b(accept|agree)\b|\u63A5\u53D7|\u540C\u610F' -or $all -match 'licen[sc]e agreement|\u8BB8\u53EF\u534F\u8BAE'){ return 'license' }
    if($buttons -match '^(install|start|unzip|extract|finish|\u5B89\u88C5|\u5B8C\u6210)'){ return 'stop-install' }
    if($all -match 'destination|ready to install|(select|choose)[^\n]*(folder|directory|location|components|setup type)|\u5B89\u88C5\u4F4D\u7F6E|\u76EE\u6807'){ return 'stop-folder' }
    if(@($items | Where-Object { $_.Class -match 'button' -and $_.Enabled -and (Clean $_.Text) -match '^(next|\u4E0B\u4E00\u6B65)' }).Count){ return 'next' }
    if(($items.Class -match 'combobox') -and ($buttons -match '^(ok|\u786E\u5B9A)$')){ return 'ok' }
    'wait'
}
function Leave($w){      # which button of one window leaves the installer, or nothing. "Yes" can also mean "I accept", so the window must ask about leaving
    if((Decide $w) -eq 'license'){ return '^(cancel|no|\u53D6\u6D88|\u5426)$' }
    $all=($w | ForEach-Object { Clean $_.Text }) -join "`n"
    if($all -match '\b(cancel|exit|quit|abort)\b[^\n]*\?|not complete|interrupted|\u9000\u51FA|\u53D6\u6D88.*\uFF1F'){ return '^(yes|exit setup|finish|\u662F)$' }
    '^(cancel|\u53D6\u6D88)$'
}
if($Test){
    function I($c,$t,$e=$true){ [pscustomobject]@{Class=$c;Text=$t;Enabled=$e} }
    $cases=@(
        @('next',@((I 'TNewStaticText' 'Welcome. This will install it on your computer.'),(I 'TNewButton' '&Next >'),(I 'TNewButton' 'Cancel'))),
        @('license',@((I 'Static' 'Please read the following.'),(I 'Button' 'I &accept the terms' ),(I 'Button' '&Next >' $false))),
        @('license',@((I 'Static' 'License Agreement'),(I 'Button' '&Next >'))),
        @('license',@((I 'Button' 'I &Agree'),(I 'Button' 'Cancel'))),
        @('stop-folder',@((I 'Static' 'Select Destination Location'),(I 'Button' '&Next >'))),
        @('stop-folder',@((I 'Static' 'Choose the setup type'),(I 'Button' '&Next >'))),
        @('stop-install',@((I 'Static' 'Ready'),(I 'Button' '&Install'),(I 'Button' '&Next >'))),
        @('ok',@((I 'Static' 'Select the language'),(I 'TNewComboBox' 'English'),(I 'TNewButton' 'OK'))),
        @('wait',@((I 'Static' 'Preparing setup'),(I 'Button' 'Cancel'))),
        @('wait',@((I 'Static' 'Something is missing. Continue?'),(I 'Button' '&Yes'),(I 'Button' '&No'))),
        @('wait',@((I 'Button' '&Next >' $false),(I 'Button' 'Cancel'))))
    $bad=0; foreach($c in $cases){ $got=Decide $c[1]; if($got -ne $c[0]){ $bad++; "FAIL wanted $($c[0]), got $got" } }
    $leave=@(
        @('no',@((I 'Static' 'License Agreement. Do you accept?'),(I 'Button' '&Yes'),(I 'Button' '&No'))),
        @('cancel',@((I 'Static' 'License Agreement'),(I 'Button' 'I accept'),(I 'Button' 'Cancel'))),
        @('yes',@((I 'Static' 'Are you sure you want to cancel the installation?'),(I 'Button' '&Yes'),(I 'Button' '&No'))),
        @('yes',@((I 'Static' 'Setup is not complete. Exit Setup?'),(I 'Button' '&Yes'),(I 'Button' '&No'))),
        @('',@((I 'Static' 'Install the driver now?'),(I 'Button' '&Yes'),(I 'Button' '&No'))),
        @('cancel',@((I 'Static' 'Select Destination Location'),(I 'Button' '&Next >'),(I 'Button' 'Cancel'))))
    foreach($c in $leave){ $l=Leave $c[1]; $got=(@($c[1] | Where-Object { $_.Class -match 'button' } | ForEach-Object { Clean $_.Text } | Where-Object { $_ -match $l }) -join ',').ToLower(); if($got -ne $c[0]){ $bad++; "FAIL wanted '$($c[0])', got '$got'" } }
    $sum=$cases.Count+$leave.Count; "$($sum-$bad) of $sum decisions right"; exit [int]($bad -ne 0)
}
if($env:GITHUB_ACTIONS -ne 'true'){ throw 'This runs on GitHub only.' }
Add-Type -AssemblyName System.Windows.Forms,System.Drawing
Add-Type @'
using System; using System.Collections.Generic; using System.Runtime.InteropServices; using System.Text;
public static class W {
  delegate bool P(IntPtr h, IntPtr l);
  [DllImport("user32.dll")] static extern bool EnumWindows(P p, IntPtr l);
  [DllImport("user32.dll")] static extern bool EnumChildWindows(IntPtr w, P p, IntPtr l);
  [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);
  [DllImport("user32.dll")] public static extern bool IsWindowEnabled(IntPtr h);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] static extern int GetClassName(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] static extern IntPtr SendMessageTimeout(IntPtr h, uint m, IntPtr w, StringBuilder l, uint f, uint t, out IntPtr r);
  [DllImport("user32.dll")] static extern IntPtr SendMessageTimeout(IntPtr h, uint m, IntPtr w, IntPtr l, uint f, uint t, out IntPtr r);
  [DllImport("user32.dll")] public static extern bool PostMessage(IntPtr h, uint m, IntPtr w, IntPtr l);
  public static List<IntPtr> Top(){ var a=new List<IntPtr>(); EnumWindows((h,l)=>{ if(IsWindowVisible(h)) a.Add(h); return true; }, IntPtr.Zero); return a; }
  public static List<IntPtr> Kids(IntPtr w){ var a=new List<IntPtr>(); EnumChildWindows(w,(h,l)=>{ if(IsWindowVisible(h)) a.Add(h); return true; }, IntPtr.Zero); return a; }
  public static string Class(IntPtr h){ var s=new StringBuilder(256); GetClassName(h,s,256); return s.ToString(); }
  public static string Text(IntPtr h){ IntPtr r; if(SendMessageTimeout(h,0x0E,IntPtr.Zero,IntPtr.Zero,2,2000,out r)==IntPtr.Zero) return ""; int n=(int)r+1;
    var s=new StringBuilder(n); SendMessageTimeout(h,0x0D,(IntPtr)n,s,2,5000,out r); return s.ToString(); }
}
'@
New-Item -ItemType Directory -Force $Out | Out-Null
$before=@([W]::Top()); $script:n=0
function Items { foreach($w in [W]::Top()){ if($before -contains $w){ continue }; foreach($h in @($w)+@([W]::Kids($w))){ [pscustomobject]@{H=$h;Window=$w;Class=[W]::Class($h);Text=[W]::Text($h);Enabled=[W]::IsWindowEnabled($h)} } } }
function Shot($name){ $b=[Windows.Forms.SystemInformation]::VirtualScreen; $p=New-Object Drawing.Bitmap $b.Width,$b.Height; $g=[Drawing.Graphics]::FromImage($p)
    $g.CopyFromScreen($b.Location,[Drawing.Point]::Empty,$b.Size); $p.Save("$Out\$name.png"); $g.Dispose(); $p.Dispose() }
function Keep($items,$what){ $script:n++; $f='{0:00}-{1}' -f $script:n,$what; Shot $f; $items | ForEach-Object { "[$($_.Class)] enabled=$($_.Enabled)`r`n$($_.Text)`r`n" } | Set-Content -Encoding UTF8 "$Out\$f.txt"; "page $($script:n): $what" }
function Press($items,$pattern){ $b=@($items | Where-Object { $_.Class -match 'button' -and $_.Enabled -and (Clean $_.Text) -match $pattern })[0]; if($b){ [void][W]::PostMessage($b.H,0xF5,[IntPtr]::Zero,[IntPtr]::Zero); $true } else { $false } }
function State { $k='HKLM:\Software\Microsoft\Windows\CurrentVersion\Uninstall','HKLM:\Software\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall','HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall'
    @($k | Where-Object { Test-Path $_ } | ForEach-Object { Get-ChildItem $_ | ForEach-Object Name }) + @('C:\',$env:ProgramFiles,${env:ProgramFiles(x86)} | ForEach-Object { Get-ChildItem $_ -Force | ForEach-Object FullName }) | Sort-Object -Unique }
$state=State; $end='stop-unknown'; $pids=@(Get-Process | ForEach-Object Id)
$p=Start-Process $Installer -PassThru
$last=''; $quiet=[DateTime]::Now
for($t=0;$t -lt 600;$t++){
    Start-Sleep -Milliseconds 500; $i=@(Items); $sig=($i | ForEach-Object { "$($_.Class)|$($_.Text)|$($_.Enabled)" }) -join "`n"
    if(-not $i.Count -or $sig -ne $last){ $last=$sig; $quiet=[DateTime]::Now; if($i.Count -or -not $p.HasExited){ continue } }
    $still=([DateTime]::Now-$quiet).TotalSeconds
    if($still -lt 2){ continue }                         # the page must be the same for two seconds
    if(-not $i.Count){ if($still -gt 60){ $end='no-window'; break }; continue }
    $d=Decide $i
    if($d -eq 'wait'){ if($still -gt 60){ Keep $i 'stop-unknown'; break }; continue }
    Keep $i $d
    if($d -eq 'next'){ [void](Press $i '^(next|\u4E0B\u4E00\u6B65)'); $last='' } elseif($d -eq 'ok'){ [void](Press $i '^(ok|\u786E\u5B9A)$'); $last='' } else { $end=$d; break }
    if($script:n -ge 12){ $end='too-many-pages'; break }
}
"end: $end"
for($t=0;$t -lt 12;$t++){ $i=@(Items); if(-not $i.Count){ break }
    foreach($g in ($i | Group-Object Window)){ [void](Press $g.Group (Leave $g.Group)) }; Start-Sleep 2 }
"windows left after cancel: $(@(Items).Count)"
Get-Process | Where-Object { $pids -notcontains $_.Id -and $_.Path -and ($_.Path -eq $Installer -or $_.Path -like "$env:TEMP*") } | Stop-Process -Force -ErrorAction SilentlyContinue
$new=@(State | Where-Object { $state -notcontains $_ }); $new | Set-Content -Encoding UTF8 "$Out\new-on-disk.txt"
"new programs or top folders: $($new.Count)"
