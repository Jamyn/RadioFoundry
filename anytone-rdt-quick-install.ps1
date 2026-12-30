# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
# Installs one listed CPS without questions and writes down where it went, and the files by name, size and hash.
param([Parameter(Mandatory)][string]$Key,[Parameter(Mandatory)][string]$Work,[Parameter(Mandatory)][string]$Out)
$ErrorActionPreference='Stop'
if($env:GITHUB_ACTIONS -ne 'true'){ throw 'This runs on GitHub only.' }
New-Item -ItemType Directory -Force $Out | Out-Null
$first=''
if($Key -eq 'd578uv-122'){       # it stops with error 339 alone; another version of the same CPS is put there first
    & "$PSScriptRoot\anytone-rdt-d578uv-fetch.ps1" -Build main -Work "$Work\first" -Out "$Work\first-out" | Out-Null
    $first='D578UV 1.21, build main of anytone-rdt-d578uv-fetch.ps1'; 'another D578UV version was installed first'
}
$sh=New-Object -ComObject WScript.Shell
function Programs { $menu=@(@("$env:ProgramData\Microsoft\Windows\Start Menu","$env:APPDATA\Microsoft\Windows\Start Menu","$env:PUBLIC\Desktop","$env:USERPROFILE\Desktop") | Where-Object { Test-Path $_ })
    @(Get-ChildItem $menu -Recurse -Filter *.lnk -ErrorAction SilentlyContinue | ForEach-Object { $sh.CreateShortcut($_.FullName).TargetPath } | Where-Object { $_ -like '*.exe' -and $_ -notmatch 'unins' } | Sort-Object -Unique) }
$old=Programs
& "$PSScriptRoot\anytone-rdt-fetch.ps1" -Key $Key -Work "$Work\get"
$exe=(Get-ChildItem "$Work\get\*.exe").FullName
$p=Start-Process $exe -PassThru -Wait -ArgumentList '/VERYSILENT','/SUPPRESSMSGBOXES','/NORESTART','/SP-'
"installer: exit code $($p.ExitCode)"; if($p.ExitCode -ne 0){ throw 'not installed' }
$prog=@(Programs | Where-Object { $old -notcontains $_ }); if($prog.Count -ne 1){ throw "programs with a new shortcut: $($prog.Count)" }
$cps=$prog[0]; $dir=Split-Path $cps
Get-Process | Where-Object { $_.Path -eq $cps } | ForEach-Object { $_.Kill(); Start-Sleep 2 }
Get-ChildItem $dir -Recurse -File | ForEach-Object { "$((Get-FileHash $_.FullName).Hash.ToLower())`t$($_.Length)`t$($_.FullName.Substring($dir.Length+1))" } | Set-Content -Encoding UTF8 "$Out\installed.txt"
$os=Get-CimInstance Win32_OperatingSystem; $k=Get-ItemProperty 'HKLM:\SYSTEM\CurrentControlSet\Control\Nls\CodePage'
$machine=[ordered]@{ key=$Key; installer=(Get-FileHash $exe).Hash.ToLower(); installed_first=$first; program=$cps; program_sha256=(Get-FileHash $cps).Hash.ToLower(); windows="$($os.Caption) $($os.Version)"
    image="$env:ImageOS $env:ImageVersion"; ansi_code_page=$k.ACP; oem_code_page=$k.OEMCP; culture=(Get-Culture).Name; run=$env:GITHUB_RUN_ID; commit=$env:GITHUB_SHA } | ConvertTo-Json
[IO.File]::WriteAllText("$Out\machine.json",$machine); 'installed'
