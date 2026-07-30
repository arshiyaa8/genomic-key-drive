# create_shortcut.ps1
# Creates a "Gmail" shortcut on the Desktop that launches lock_screen.py
# with pythonw.exe (no console window), pointing at this folder.
#
# Run it by right-clicking this file -> "Run with PowerShell"
# (or: powershell -ExecutionPolicy Bypass -File create_shortcut.ps1)

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$TargetScript = Join-Path $ScriptDir "lock_screen.py"

$pythonw = (Get-Command pythonw.exe -ErrorAction SilentlyContinue).Source
if (-not $pythonw) {
    Write-Host "pythonw.exe was not found on PATH. Falling back to python.exe" -ForegroundColor Yellow
    $pythonw = (Get-Command python.exe -ErrorAction SilentlyContinue).Source
}
if (-not $pythonw) {
    Write-Host "Python was not found on PATH at all. Install Python first, then re-run this script." -ForegroundColor Red
    exit 1
}

$WshShell = New-Object -ComObject WScript.Shell
$ShortcutPath = Join-Path ([Environment]::GetFolderPath("Desktop")) "Gmail.lnk"
$Shortcut = $WshShell.CreateShortcut($ShortcutPath)
$Shortcut.TargetPath = $pythonw
$Shortcut.Arguments = '"' + $TargetScript + '"'
$Shortcut.WorkingDirectory = $ScriptDir
$Shortcut.IconLocation = "shell32.dll,13"
$Shortcut.Description = "Gmail (Genomic Authentication required)"
$Shortcut.Save()

Write-Host "Created desktop shortcut: $ShortcutPath" -ForegroundColor Green
Write-Host "Double-click it to launch the lock screen." -ForegroundColor Green
