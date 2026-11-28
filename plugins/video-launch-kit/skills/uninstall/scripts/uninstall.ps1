# Video Launch Kit uninstall helper (Windows). Nothing is deleted permanently: items go to the Recycle Bin.
#   uninstall.ps1 list            show what the kit put on this PC, with sizes (changes nothing)
#   uninstall.ps1 trash PATH...   move these paths to the Recycle Bin (refuses anything that isn't safe to remove)
#   uninstall.ps1 trash-work      move your kit work to the Recycle Bin: everything in Documents\Video Launch and the
#                                 profile's finished/trackers/blog/drafts folders, but never the raw-video folder
# Run: powershell -NoProfile -ExecutionPolicy Bypass -File uninstall.ps1 list
param([Parameter(Position = 0)][string]$Command, [Parameter(Position = 1, ValueFromRemainingArguments = $true)][string[]]$Paths)
$ErrorActionPreference = "Stop"

$Docs    = [Environment]::GetFolderPath("MyDocuments")
$Work    = Join-Path $Docs "Video Launch"
$Profile_ = Join-Path $Work "launch-profile.md"
$KitDir  = Join-Path $env:LOCALAPPDATA "Video Launch"
$HfHome  = if ($env:HF_HOME) { $env:HF_HOME } else { Join-Path $env:USERPROFILE ".cache\huggingface" }
$HfHub   = Join-Path $HfHome "hub"
$CfgDir  = if ($env:CLAUDE_CONFIG_DIR) { $env:CLAUDE_CONFIG_DIR } else { Join-Path $env:USERPROFILE ".claude" }
$PCache  = Join-Path $CfgDir "plugins\cache\video-launch-kit-marketplace"

function Full($p) { [System.IO.Path]::GetFullPath(($p -replace '^~', $env:USERPROFILE) -replace '/', '\').TrimEnd('\') }

function Key($name) {
  if (-not (Test-Path -LiteralPath $Profile_)) { return "" }
  $line = Select-String -LiteralPath $Profile_ -Pattern ("^- " + $name + ":") | Select-Object -First 1
  if (-not $line) { return "" }
  $v = ($line.Line -replace ("^- " + $name + ":\s*"), "") -replace '\s*\(.*$', ''
  if ($v.Trim() -eq "") { return "" }
  return (Full $v.Trim())
}

function Size($p) {
  try {
    $item = Get-Item -LiteralPath $p -Force
    $bytes = if ($item.PSIsContainer) { (Get-ChildItem -LiteralPath $p -Recurse -Force -File -ErrorAction SilentlyContinue | Measure-Object Length -Sum).Sum } else { $item.Length }
    if (-not $bytes) { $bytes = 0 }
    if ($bytes -ge 1GB) { "{0:N1}G" -f ($bytes / 1GB) } elseif ($bytes -ge 1MB) { "{0:N0}M" -f ($bytes / 1MB) } else { "{0:N0}K" -f ($bytes / 1KB) }
  } catch { "?" }
}

function Show($label, $p) { if ($p -and (Test-Path -LiteralPath $p)) { Write-Output ("  {0,-22} {1,-7} {2}" -f $label, (Size $p), $p) } }

# Never remove the user folder, standard folders, a drive root, or the root of OneDrive; only things inside them.
function IsSafe($r) {
  $user = Full $env:USERPROFILE
  $protected = @($user, (Full $Docs), (Full ([Environment]::GetFolderPath("Desktop"))), (Join-Path $user "Downloads"),
                 (Join-Path $user "AppData"), (Full $env:LOCALAPPDATA), (Full $env:APPDATA))
  foreach ($od in @($env:OneDrive, $env:OneDriveCommercial, $env:OneDriveConsumer)) { if ($od) { $protected += (Full $od) } }
  foreach ($p in $protected) { if ($r -ieq $p) { return $false } }
  if ($r -match '^[A-Za-z]:$') { return $false }
  $underUser = $r.StartsWith($user + "\", [StringComparison]::OrdinalIgnoreCase)
  $underDocs = $r.StartsWith((Full $Docs) + "\", [StringComparison]::OrdinalIgnoreCase)
  return ($underUser -or $underDocs)
}

function ToRecycleBin($p) {
  Add-Type -AssemblyName Microsoft.VisualBasic
  $fs = [Microsoft.VisualBasic.FileIO.FileSystem]
  if ((Get-Item -LiteralPath $p -Force).PSIsContainer) {
    $fs::DeleteDirectory($p, [Microsoft.VisualBasic.FileIO.UIOption]::OnlyErrorDialogs, [Microsoft.VisualBasic.FileIO.RecycleOption]::SendToRecycleBin)
  } else {
    $fs::DeleteFile($p, [Microsoft.VisualBasic.FileIO.UIOption]::OnlyErrorDialogs, [Microsoft.VisualBasic.FileIO.RecycleOption]::SendToRecycleBin)
  }
}

# Sets $script:rc instead of returning it: a PowerShell function's printed lines would mix into a return value.
function TrashAll($list) {
  $script:rc = 0
  foreach ($p in $list) {
    if (-not (Test-Path -LiteralPath $p)) { Write-Output "not found (skipped): $p"; continue }
    $r = Full $p
    if (-not (IsSafe $r)) { Write-Output "REFUSED (not safe to remove): $p"; $script:rc = 1; continue }
    try { ToRecycleBin $r; Write-Output "moved to Recycle Bin: $p" } catch { Write-Output "FAILED: $p ($($_.Exception.Message))"; $script:rc = 1 }
  }
}

switch ($Command) {
  "list" {
    Write-Output "KIT FILES (safe to remove)"
    Show "python environment" $KitDir
    if (Test-Path -LiteralPath $HfHub) { Get-ChildItem -LiteralPath $HfHub -Directory -Filter "models--Systran--faster-whisper-*" | ForEach-Object { Show "speech model (shared)" $_.FullName } }
    Write-Output "YOUR WORK (kept unless you choose to remove it)"
    Show "workspace" $Work
    foreach ($k in @("finished_folder", "trackers_folder", "blog_folder", "drafts_folder", "leads_file")) {
      $p = Key $k
      if ($p -and -not $p.StartsWith($Work + "\", [StringComparison]::OrdinalIgnoreCase)) { Show $k $p }
    }
    Write-Output "KEPT (never removed by the kit)"
    $raw = Key "raw_folder"; if ($raw) { Show "raw videos" $raw }
    $ff = Get-Command ffmpeg -ErrorAction SilentlyContinue; if ($ff) { Write-Output ("  {0,-22} {1}" -f "ffmpeg", $ff.Source) }
    Write-Output "PLUGIN"
    Show "plugin cache" $PCache
    $out = $null
    try { $out = (& claude plugin list 2>$null | Select-String -Context 0, 3 "video-launch-kit@") } catch { }
    if ($out) { $out | ForEach-Object { Write-Output ("  " + $_.Line); $_.Context.PostContext | ForEach-Object { Write-Output ("  " + $_) } } }
    else { Write-Output "  not found through the claude command (if it was uploaded, it's in Customize > Plugins)" }
  }
  "trash" { TrashAll $Paths; exit $script:rc }
  "trash-work" {
    $raw = Key "raw_folder"; $items = @()
    if (Test-Path -LiteralPath $Work) {
      Get-ChildItem -LiteralPath $Work -Force | ForEach-Object {
        $f = Full $_.FullName
        if ($raw -and (($raw -ieq $f) -or $raw.StartsWith($f + "\", [StringComparison]::OrdinalIgnoreCase))) { Write-Output "kept (raw videos): $f" }
        else { $items += $f }
      }
    }
    foreach ($k in @("finished_folder", "trackers_folder", "blog_folder", "drafts_folder")) {
      $p = Key $k
      if ($p -and -not $p.StartsWith($Work + "\", [StringComparison]::OrdinalIgnoreCase) -and (Test-Path -LiteralPath $p)) { $items += $p }
    }
    if ($items.Count -eq 0) { Write-Output "nothing to remove"; exit 0 }
    TrashAll $items; exit $script:rc
  }
  default { Get-Content -LiteralPath $PSCommandPath -TotalCount 5 | ForEach-Object { $_ -replace '^# ?', '' }; exit 2 }
}
