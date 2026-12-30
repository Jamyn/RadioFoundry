# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
# Fetches the package of one CPS in anytone-rdt-cps.tsv and takes out its installer. The installer must have the listed SHA-256; another package around it is only noted.
param([Parameter(Mandatory)][string]$Key,[Parameter(Mandatory)][string]$Work)
$ErrorActionPreference='Stop'
if($env:GITHUB_ACTIONS -ne 'true'){ throw 'This runs on GitHub only.' }
$c=@(Import-Csv "$PSScriptRoot\anytone-rdt-cps.tsv" -Delimiter "`t" | Where-Object { $_.key -eq $Key }); if($c.Count -ne 1){ throw "listed $($c.Count) times: $Key" }; $c=$c[0]
New-Item -ItemType Directory -Force $Work | Out-Null; $zip="$Work\package.zip"; $exe="$Work\$($c.installer)"
curl.exe -sSL --fail --retry 6 --retry-all-errors --retry-delay 5 -m 300 -o $zip $c.package_url; if($LASTEXITCODE){ throw 'the package could not be fetched' }
"package: $(if((Get-FileHash $zip).Hash -eq $c.package_sha256){'the listed one'}else{'another one than listed'})"
Add-Type -AssemblyName System.IO.Compression.FileSystem; $z=[IO.Compression.ZipFile]::OpenRead($zip)
$e=@($z.Entries | Where-Object { $_.Name -eq $c.installer }); if($e.Count -ne 1){ throw "installer found $($e.Count) times" }
[IO.Compression.ZipFileExtensions]::ExtractToFile($e[0],$exe); $z.Dispose(); Remove-Item $zip
if((Get-FileHash $exe).Hash -ne $c.installer_sha256){ Remove-Item $exe; throw 'another installer' }; 'installer: the listed one'
