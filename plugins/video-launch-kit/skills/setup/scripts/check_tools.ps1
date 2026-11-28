# Video Launch Kit: report which tools are installed (Windows). Changes nothing. Mac uses check_tools.sh.
# Run: powershell -NoProfile -ExecutionPolicy Bypass -File check_tools.ps1
$ErrorActionPreference = "SilentlyContinue"
function Ok($m)   { Write-Output ("  OK       " + $m) }
function Miss($m, $fix) { Write-Output ("  MISSING  " + $m + "  ->  " + $fix) }

# Documents may be redirected into OneDrive
$Docs = [Environment]::GetFolderPath("MyDocuments")
$Work = Join-Path $Docs "Video Launch"
# Kept out of Documents, which OneDrive may sync and lock
$Venv = Join-Path $env:LOCALAPPDATA "Video Launch\venv"
$VPy  = Join-Path $Venv "Scripts\python.exe"

# Pick up tools installed since this window opened (winget updates PATH for new windows only)
$env:Path = [Environment]::GetEnvironmentVariable("Path", "Machine") + ";" + [Environment]::GetEnvironmentVariable("Path", "User") + ";" + $env:Path

Write-Output "Video Launch Kit tool check"
$os = (Get-CimInstance Win32_OperatingSystem)
Write-Output ("Windows: " + $os.Caption + " " + $os.Version + " on " + $env:PROCESSOR_ARCHITECTURE)
Write-Output ("Documents folder: " + $Docs)

if (Get-Command winget) { Ok "winget" } else { Miss "winget" "install 'App Installer' from the Microsoft Store" }

if (Get-Command ffmpeg) {
  $v = ((& ffmpeg -version | Select-Object -First 1) -split " ")[2]
  Ok ("ffmpeg (" + $v + ")")
  if (-not (Get-Command ffprobe)) { Miss "ffprobe" "winget install --id Gyan.FFmpeg -e -s winget" }
  $fl = (& ffmpeg -hide_banner -filters 2>$null) -join "`n"
  if ($fl -match " subtitles ") { Ok "ffmpeg captions filter" } else { Miss "ffmpeg captions filter" "winget install --id Gyan.FFmpeg -e -s winget (the full build)" }
  if ($fl -match " zscale ") { Ok "ffmpeg HDR filter" } else { Miss "ffmpeg HDR filter (iPhone HDR colors)" "winget install --id Gyan.FFmpeg -e -s winget (the full build)" }
} else { Miss "ffmpeg" "winget install --id Gyan.FFmpeg -e -s winget, then quit and reopen the Claude app" }

# The 'python' that ships with Windows can be a Microsoft Store placeholder, so actually run it
$pyv = $null
if (Get-Command py) { $pyv = (& py -3 -c "import sys; print(sys.version.split()[0])" 2>$null) }
if (-not $pyv -and (Get-Command python)) { $pyv = (& python -c "import sys; print(sys.version.split()[0])" 2>$null) }
if ($pyv) { Ok ("python (" + $pyv + ")") } else { Miss "python" "winget install --id Python.Python.3.12 -e -s winget --scope user, then quit and reopen the Claude app" }

# The leading & makes the fix pasteable in PowerShell
$pip = "& `"$VPy`" -m pip install pillow faster-whisper tzdata"
if (Test-Path $VPy) {
  Ok ("kit Python environment (" + $VPy + ")")
  foreach ($pkg in @("PIL", "faster_whisper", "tzdata")) {
    & $VPy -c "import $pkg" 2>$null
    if ($LASTEXITCODE -eq 0) { Ok ("python package " + $pkg) } else { Miss ("python package " + $pkg) $pip }
  }
} else {
  Miss "kit Python environment" ("py -3 -m venv `"$Venv`" (or: python -m venv `"$Venv`")  then  " + $pip)
}

if (Test-Path (Join-Path $Work "launch-profile.md")) { Ok "profile" } else { Miss "profile" "say: set up video launch" }
