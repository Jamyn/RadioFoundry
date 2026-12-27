# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
# Puts a folder into one tar and encrypts it with the public certificate.
param([Parameter(Mandatory)][string]$From,[Parameter(Mandatory)][string]$To)
$ErrorActionPreference='Stop'
if(-not (Test-Path $From)){ 'nothing to encrypt'; exit 0 }
New-Item -ItemType Directory -Force (Split-Path $To) | Out-Null; $tar="$env:RUNNER_TEMP\$([guid]::NewGuid()).tar"
tar.exe -cf $tar -C (Split-Path $From) (Split-Path $From -Leaf); if($LASTEXITCODE){ throw 'tar' }
& 'C:\Program Files\Git\usr\bin\openssl.exe' cms -encrypt -binary -aes-256-cbc -outform DER -in $tar -out $To "$PSScriptRoot\anytone-rdt-d578uv-cert.pem"; if($LASTEXITCODE){ throw 'openssl' }
Remove-Item $tar; "$((Get-FileHash $To).Hash.ToLower())  $To"
