$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root
$env:INKCAST_ROOT = $Root
$env:PYTHONPATH = Join-Path $Root "backend"
$env:Path = "$Root\vendor\ffmpeg;$Root\vendor\espeak;$env:Path"
if (-not (Test-Path "node_modules\electron\dist\electron.exe") -and -not (Test-Path "node_modules\electron\dist\electron")) {
  node scripts\ensure-electron.js
}
if (-not (Test-Path "dist\index.html")) {
  npm run build
}
npx electron .
