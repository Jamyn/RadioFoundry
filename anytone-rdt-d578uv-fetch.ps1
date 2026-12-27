# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
# Fetches one of the three listed packages, checks its SHA-256 and that of the installer, installs it without questions, and lists the installed files by name, size and hash.
param([Parameter(Mandatory)][ValidateSet('main','second','control')][string]$Build,[Parameter(Mandatory)][string]$Work,[Parameter(Mandatory)][string]$Out)
$ErrorActionPreference='Stop'
if($env:GITHUB_ACTIONS -ne 'true'){ throw 'This runs on GitHub only.' }
$builds=@{
    main=@('https://img.yfisher.com/tos/video-website/1519/file_01753152256796.zip','cfaa3f9bf617159ee4f04431b9b28299a4f14afe765d7cfdd5798f04aac04d92','D578UV_Setup_1.21.exe','f460e047b293711f1491aa8970c0d6c9143b53a00e223f04eb59228f417f2154')
    second=@('https://img001.video2b.com/1519/file_01706691909539.zip','679e78bbad29f617469891e822ea7716ffbcdcc07e0f00dc8984e1d5619779e0','D578UV_Setup_1.20.exe','c3c9bc6814ab72a646af907c4d56a026ed359716aba01210a3fd55c4a3108d70')
    control=@('https://img001.video2b.com/1519/file_01723015346787.zip','a0e4a6fe282bf87d9a0b169e9798fea0431b39ac22c17252f68945cf6cfc3fb3','D578UV_Setup_1.21.exe','7602fe26c4733e86f4b12d1e34ab55f32dbbd58fd3b381b55ae1f5a38a82949e')
}
$url,$zipHash,$name,$exeHash=$builds[$Build]
New-Item -ItemType Directory -Force $Work,$Out | Out-Null
$zip="$Work\package.zip"; $exe="$Work\$name"
curl.exe -sSL --fail --retry 8 --retry-all-errors --retry-delay 5 -m 300 -o $zip $url; if($LASTEXITCODE){ throw 'the package could not be fetched' }
if((Get-FileHash $zip).Hash -ne $zipHash){ throw 'another package' }
Add-Type -AssemblyName System.IO.Compression.FileSystem; $z=[IO.Compression.ZipFile]::OpenRead($zip)
$e=@($z.Entries | Where-Object { $_.Name -eq $name }); if($e.Count -ne 1){ throw "installer found $($e.Count) times" }
[IO.Compression.ZipFileExtensions]::ExtractToFile($e[0],$exe); $z.Dispose(); Remove-Item $zip
if((Get-FileHash $exe).Hash -ne $exeHash){ throw 'another installer' }
'package and installer are the listed ones'
if(Test-Path 'C:\Anytone'){ throw 'C:\Anytone is there already' }
$p=Start-Process $exe -PassThru -Wait -ArgumentList '/VERYSILENT','/SUPPRESSMSGBOXES','/NORESTART','/SP-'
"installer: exit code $($p.ExitCode)"; if($p.ExitCode -ne 0){ throw 'not installed' }
$sh=New-Object -ComObject WScript.Shell
$menu=@(@("$env:ProgramData\Microsoft\Windows\Start Menu","$env:APPDATA\Microsoft\Windows\Start Menu","$env:PUBLIC\Desktop","$env:USERPROFILE\Desktop") | Where-Object { Test-Path $_ })
$prog=@(Get-ChildItem $menu -Recurse -Filter *.lnk -ErrorAction SilentlyContinue | ForEach-Object { $sh.CreateShortcut($_.FullName).TargetPath } | Where-Object { $_ -like 'C:\Anytone\*.exe' -and $_ -notmatch 'unins' } | Sort-Object -Unique)
if($prog.Count -ne 1){ throw "programs with a shortcut: $($prog.Count)" }
$cps=$prog[0]
Get-ChildItem 'C:\Anytone' -Recurse -File | ForEach-Object { "$((Get-FileHash $_.FullName).Hash.ToLower())`t$($_.Length)`t$($_.FullName.Substring(11))" } | Set-Content -Encoding UTF8 "$Out\installed.txt"
$os=Get-CimInstance Win32_OperatingSystem; $k=Get-ItemProperty 'HKLM:\SYSTEM\CurrentControlSet\Control\Nls\CodePage'
[ordered]@{ build=$Build; installer=$exeHash; package=$zipHash; program=$cps; program_sha256=(Get-FileHash $cps).Hash.ToLower(); windows="$($os.Caption) $($os.Version)"
    image="$env:ImageOS $env:ImageVersion"; ansi_code_page=$k.ACP; oem_code_page=$k.OEMCP; system_locale=(Get-WinSystemLocale).Name; culture=(Get-Culture).Name; ui_culture=(Get-UICulture).Name; time_zone=(Get-TimeZone).Id
} | ConvertTo-Json | ForEach-Object { [IO.File]::WriteAllText("$Out\machine.json",$_) }
Get-Content "$Out\machine.json"
