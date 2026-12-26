# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
# Public: hashes, and for samples that aren't held back the tables too. Everything else leaves the runner only encrypted, from copy 2.
param([string]$Group,[int]$Copy,[string]$RunName='g77-samples')
$ErrorActionPreference='Stop'; $o="$env:USERPROFILE\$RunName-files"; $c="$env:USERPROFILE\$RunName"; $held=$Group -in 'F','H6'
New-Item -ItemType Directory public,encrypted | Out-Null
$tables='hashes.csv','provenance.csv','manifest.csv','results.csv','windows.csv','steps.json','run.log'
foreach($f in $(if($held){ 'hashes.csv' }else{ $tables })){ if(Test-Path "$o\$f"){ Copy-Item "$o\$f" public } }
if(-not $held){ Copy-Item "$o\fail-*.png" public }
if($Copy -eq 2){ New-Item -ItemType Directory bundle | Out-Null; Copy-Item "$o\*" bundle -Recurse; Copy-Item $c bundle\csv -Recurse
  Add-Type -AssemblyName System.IO.Compression.FileSystem; [IO.Compression.ZipFile]::CreateFromDirectory("$pwd\bundle","$pwd\$Group.zip")
  & "$env:ProgramFiles\Git\usr\bin\openssl.exe" cms -encrypt -binary -aes-256-cbc -outform DER -in "$Group.zip" -out "encrypted\$Group.zip.cms" samples-cert.pem; if($LASTEXITCODE){ throw 'encryption failed' }
  "encrypted $Group, $((Get-Item "encrypted\$Group.zip.cms").Length) bytes" }
