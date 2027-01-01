# Build a Windows NSIS installer. Run after setup.ps1.
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root
node scripts\ensure-electron.js
npm run dist:win
Write-Host "Installer written to $Root\release"
