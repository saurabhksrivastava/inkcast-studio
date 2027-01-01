# InkCast Studio one-time setup for Windows
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root

Write-Host "InkCast Studio setup" -ForegroundColor Cyan

function Require-Cmd($name, $hint) {
  if (-not (Get-Command $name -ErrorAction SilentlyContinue)) {
    throw "$name was not found. $hint"
  }
}

function Refresh-Path {
  $machine = [System.Environment]::GetEnvironmentVariable("Path", "Machine")
  $user = [System.Environment]::GetEnvironmentVariable("Path", "User")
  $env:Path = "$machine;$user;$Root\vendor\ffmpeg;$Root\vendor\espeak;$env:Path"
}

function Find-Tool($names) {
  foreach ($name in $names) {
    $cmd = Get-Command $name -ErrorAction SilentlyContinue
    if ($cmd) { return $cmd.Source }
  }
  foreach ($folder in @("$Root\vendor\ffmpeg", "$Root\vendor\espeak", "$Root\vendor\espeak-ng")) {
    if (-not (Test-Path $folder)) { continue }
    foreach ($name in $names) {
      $hit = Get-ChildItem -Path $folder -Recurse -Filter $name -ErrorAction SilentlyContinue | Select-Object -First 1
      if ($hit) { return $hit.FullName }
    }
  }
  return $null
}

function Install-Winget($id) {
  if (-not (Get-Command winget -ErrorAction SilentlyContinue)) { return $false }
  Write-Host "Trying winget install $id"
  winget install -e --id $id --accept-package-agreements --accept-source-agreements --disable-interactivity | Out-Host
  Refresh-Path
  return $true
}

function Install-FFmpeg {
  if (Find-Tool @("ffmpeg.exe", "ffmpeg")) { return }
  Write-Host "FFmpeg is missing. Installing it now." -ForegroundColor Yellow
  Install-Winget "Gyan.FFmpeg" | Out-Null
  Install-Winget "FFmpeg.FFmpeg" | Out-Null
  if (Find-Tool @("ffmpeg.exe", "ffmpeg")) { return }

  $zip = Join-Path $env:TEMP "inkcast-ffmpeg.zip"
  $url = "https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip"
  Write-Host "Downloading portable FFmpeg from $url"
  Invoke-WebRequest -Uri $url -OutFile $zip
  $dest = Join-Path $Root "vendor\ffmpeg"
  if (Test-Path $dest) { Remove-Item $dest -Recurse -Force }
  New-Item -ItemType Directory -Path $dest | Out-Null
  Expand-Archive -Path $zip -DestinationPath $dest -Force
  Refresh-Path
  if (-not (Find-Tool @("ffmpeg.exe", "ffmpeg"))) {
    throw "FFmpeg could not be installed automatically."
  }
}

function Install-Espeak {
  if (Find-Tool @("espeak-ng.exe", "espeak-ng", "espeak.exe")) { return }
  Write-Host "eSpeak NG is missing. Installing it now." -ForegroundColor Yellow
  Install-Winget "eSpeak-NG.eSpeak-NG" | Out-Null
  if (Find-Tool @("espeak-ng.exe", "espeak-ng", "espeak.exe")) { return }

  $msi = Join-Path $env:TEMP "espeak-ng-X64.msi"
  $url = "https://github.com/espeak-ng/espeak-ng/releases/download/1.51/espeak-ng-X64.msi"
  Write-Host "Downloading eSpeak NG from $url"
  Invoke-WebRequest -Uri $url -OutFile $msi
  $dest = Join-Path $Root "vendor\espeak"
  New-Item -ItemType Directory -Path $dest -Force | Out-Null
  Start-Process msiexec.exe -Wait -ArgumentList "/a `"$msi`" /qn TARGETDIR=`"$dest`""
  Refresh-Path
  if (-not (Find-Tool @("espeak-ng.exe", "espeak-ng", "espeak.exe"))) {
    Write-Host "eSpeak NG could not be extracted. Kokoro and Piper can still run, but the non-neural fallback is unavailable." -ForegroundColor Yellow
  }
}

function Install-NodePackages {
  Write-Host "Installing Node packages"
  npm install --ignore-scripts=false
  if ($LASTEXITCODE -ne 0) {
    Write-Host "npm install failed. Retrying with scripts ignored, then repairing Electron." -ForegroundColor Yellow
    npm install --ignore-scripts
  }
  node scripts\ensure-electron.js
  if ($LASTEXITCODE -ne 0) {
    throw "Electron failed to install correctly. The setup script could not download the Electron binary."
  }
}

Require-Cmd python "Install Python 3.10+ from https://www.python.org/downloads/ and enable Add to PATH."
Require-Cmd node "Install Node.js 20+ from https://nodejs.org/"
Require-Cmd npm "Install Node.js 20+ from https://nodejs.org/"

Refresh-Path
Install-FFmpeg
Install-Espeak

if (-not (Test-Path ".venv")) {
  python -m venv .venv
}
& .\.venv\Scripts\python.exe -m pip install --upgrade pip
& .\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt

if (-not (Test-Path "assets\characters\lila\preview.png")) {
  & .\.venv\Scripts\python.exe scripts\generate_assets.py
}

Install-NodePackages
npm run build

$env:INKCAST_ROOT = $Root
$env:PYTHONPATH = Join-Path $Root "backend"
& .\.venv\Scripts\python.exe -m studio setup

Write-Host "Setup complete. Run launch.bat to start InkCast Studio." -ForegroundColor Green
