# Barony Modded Expansion, a mod for Barony 5.0.2.
# Makes a separate copy of your own Barony, then adds the mod to that copy.
# Your original game, its saves and its settings are only read, never changed.
param([string]$Game, [string]$Dest, [switch]$Yes)
$ErrorActionPreference = "Stop"
function Stop-Here([string]$why) { Write-Host ""; Write-Host $why -ForegroundColor Red; exit 1 }
function Confirm-Step([string]$question, [bool]$default) {
  if ($Yes) { return $default }
  $a = Read-Host ($question + $(if ($default) { " [Y/n]" } else { " [y/N]" }))
  if ($a -eq "") { return $default }
  return $a -match "^y"
}
function Test-Game([string]$dir) { $dir -and (Test-Path -LiteralPath "$dir\barony.exe") -and (Test-Path -LiteralPath "$dir\items\items.json") }

$marker = "sanctifier_thanaturge.txt"
$files = Join-Path $PSScriptRoot "files"
Write-Host "Barony Modded Expansion - Barony 5.0.2" -ForegroundColor Yellow
if (-not (Test-Path -LiteralPath "$files\barony.exe")) { Stop-Here ("The mod's files are missing. Extract the whole zip, then run Install.bat again.") }

# 1. find the game
if (-not $Game) {
  $places = @()
  if ($PSScriptRoot -match "^(.*\\steamapps)\\") { $places += Join-Path $Matches[1] "common\Barony" }
  $places += Split-Path (Split-Path $PSScriptRoot)
  foreach ($key in "HKCU:\Software\Valve\Steam", "HKLM:\SOFTWARE\WOW6432Node\Valve\Steam") {
    $p = Get-ItemProperty $key -ErrorAction SilentlyContinue
    foreach ($steam in $p.SteamPath, $p.InstallPath) {
      if (-not $steam) { continue }
      $places += "$steam\steamapps\common\Barony"
      $vdf = "$steam\steamapps\libraryfolders.vdf"
      if (Test-Path -LiteralPath $vdf) {
        foreach ($m in [regex]::Matches([IO.File]::ReadAllText($vdf), '"path"\s+"([^"]+)"')) { $places += $m.Groups[1].Value.Replace("\\", "\") + "\steamapps\common\Barony" }
      }
    }
  }
  $Game = $places | Where-Object { Test-Game $_ } | Select-Object -First 1
  # the player always confirms the folder in a window; the one found is already selected
  if (-not $Yes) {
    Add-Type -AssemblyName System.Windows.Forms
    $box = New-Object System.Windows.Forms.FolderBrowserDialog
    $box.Description = "Choose your Barony folder (the one that holds barony.exe), then click OK"
    $box.ShowNewFolderButton = $false
    if ($Game) { $box.SelectedPath = (Get-Item -LiteralPath $Game).FullName }
    if ($box.ShowDialog() -ne "OK") { Stop-Here ("Nothing was installed.") }
    $Game = $box.SelectedPath
  }
}
if (-not (Test-Game $Game)) { Stop-Here ("Barony was not found in this folder: $Game") }
$Game = (Get-Item -LiteralPath $Game).FullName.TrimEnd("\")
if (Test-Path -LiteralPath "$Game\$marker") { Stop-Here ("This folder is already the modded copy. Choose your original game.") }
Write-Host (("Your game: ") + $Game)
# a game outside Steam (GOG, Epic) needs the exe built without Steamworks
$noSteam = "$Game\" -notmatch "\\steamapps\\"
if ($noSteam) {
  if (-not (Test-Path -LiteralPath "$PSScriptRoot\nosteam\barony.exe")) { Stop-Here ("This package only works with the Steam version of Barony.") }
  Write-Host ("Not a Steam folder: installing the version without Steam (experimental, no Steam lobbies).") -ForegroundColor Yellow
}

# 2. same version as the mod?
$other = @()
foreach ($line in Get-Content -LiteralPath "$PSScriptRoot\barony_5.0.2.sha256") {
  $hash, $name = $line -split "  ", 2
  if ($name -and (-not (Test-Path -LiteralPath "$Game\$name") -or (Get-FileHash -LiteralPath "$Game\$name" -Algorithm SHA256).Hash -ne $hash)) { $other += $name }
}
if ($other) {
  Write-Host ("Warning: this game is not an unmodified Barony 5.0.2. These files differ:") -ForegroundColor Yellow
  $other | ForEach-Object { Write-Host "  $_" }
  if (-not (Confirm-Step ("The mod may not work. Continue anyway?") $false)) { Stop-Here ("Nothing was installed.") }
}

# 3. where to put the copy
if (-not $Dest) {
  $Dest = Join-Path (Split-Path $Game) "Barony Sanctifier and Thanaturge"
  if (-not $Yes) {
    Write-Host (("The modded copy goes to: ") + $Dest)
    $a = (Read-Host ("Press Enter to accept, or type another folder")).Trim('" ')
    if ($a) { $Dest = $a }
  }
}
$Dest = [IO.Path]::GetFullPath($Dest).TrimEnd("\")
if ("$Dest\".StartsWith("$Game\", "OrdinalIgnoreCase") -or "$Game\".StartsWith("$Dest\", "OrdinalIgnoreCase")) { Stop-Here ("The copy cannot be inside your original game, or contain it.") }
$update = Test-Path -LiteralPath "$Dest\$marker"
if (-not $update -and (Test-Path -LiteralPath $Dest) -and (Get-ChildItem -LiteralPath $Dest -Force | Select-Object -First 1)) { Stop-Here ("This folder already contains something else: $Dest") }
if (-not $update) {
  $need = (Get-ChildItem -LiteralPath $Game -Recurse -File | Measure-Object Length -Sum).Sum
  $free = (New-Object IO.DriveInfo ([IO.Path]::GetPathRoot($Dest))).AvailableFreeSpace
  if ($free -lt $need * 1.1) { Stop-Here (("Not enough free space. Needed: {0:N1} GB") -f ($need * 1.1 / 1GB)) }
}

# 4. copy the game, without its saves and settings, then add the mod
Write-Host $(if ($update) { "Updating the modded copy. Its saves are kept..." } else { "Copying the game, this can take a minute or two..." })
$skipDirs = "config", "savegames", "scores", "logfiles", "crashlogs", "mods", "workshop_cache" | ForEach-Object { "$Game\$_" }
$skipFiles = "barony.exe", "editor.exe", "EOSSDK-Win64-Shipping.dll", "steam_appid.txt", "steam_autocloud.vdf", "log.txt" | ForEach-Object { "$Game\$_" }
try { [void](New-Item -ItemType Directory -Force $Dest); [IO.File]::WriteAllText("$Dest\$marker", "Barony Modded Expansion, for Barony 5.0.2`r`n") }
catch { Stop-Here ("Windows does not allow writing here: $Dest`nRun Install.bat again and type another folder.") }
robocopy $Game $Dest /E /R:1 /W:1 /MT:4 /NFL /NDL /NJH /NJS /NP /XD $skipDirs /XF $skipFiles | Out-Null
if ($LASTEXITCODE -ge 8) { Stop-Here ("The copy failed (robocopy code $LASTEXITCODE).") }
robocopy $files $Dest /E /R:1 /W:1 /IS /IT /NFL /NDL /NJH /NJS /NP | Out-Null
if ($LASTEXITCODE -ge 8) { Stop-Here ("Adding the mod failed. Close the modded game, then try again.") }
foreach ($d in "config", "savegames", "scores", "logfiles", "crashlogs", "mods") { [void](New-Item -ItemType Directory -Force "$Dest\$d") }

if ($noSteam) {
  Copy-Item -LiteralPath "$PSScriptRoot\nosteam\barony.exe" -Destination "$Dest\barony.exe" -Force
  Remove-Item -LiteralPath "$Dest\steam_appid.txt", "$Dest\steam_api64.dll" -ErrorAction SilentlyContinue
}

# 5. check every file of the mod
$bad = @(Get-ChildItem -LiteralPath $files -Recurse -File | Where-Object { -not ($noSteam -and ("barony.exe", "steam_appid.txt", "steam_api64.dll" -contains $_.Name)) } | Where-Object { $t = $Dest + $_.FullName.Substring($files.Length); -not (Test-Path -LiteralPath $t) -or (Get-FileHash -LiteralPath $t).Hash -ne (Get-FileHash -LiteralPath $_.FullName).Hash })
if ($bad) { Stop-Here (("Some files were not copied correctly: ") + ($bad.Name -join ", ")) }

Write-Host ""
Write-Host ("Done! Start the modded game with:") -ForegroundColor Green
Write-Host "  $Dest\barony.exe"
if (-not $Yes -and (Confirm-Step ("Create a shortcut on the desktop?") $true)) {
  $desk = [Environment]::GetFolderPath("Desktop"); $shell = New-Object -ComObject WScript.Shell
  $old = Join-Path $desk "Barony - Sanctifier and Thanaturge.lnk"  # the shortcut of the older versions, if it is ours
  if ((Test-Path -LiteralPath $old) -and $shell.CreateShortcut($old).TargetPath -eq "$Dest\barony.exe") { Remove-Item -LiteralPath $old }
  $link = $shell.CreateShortcut((Join-Path $desk "Barony Modded Expansion.lnk"))
  $link.TargetPath = "$Dest\barony.exe"; $link.WorkingDirectory = $Dest; $link.Save()
}
exit 0
