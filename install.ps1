# Bitsy installeren
#   powershell -ExecutionPolicy Bypass -File install.ps1 [-Autostart] [-NoClaude] [-NoShortcuts] [-InstallDir <map>]
#
#   -Autostart     Bitsy start mee als je Windows opstart
#   -NoClaude      geen Claude Code-meldingen koppelen
#   -NoShortcuts   geen snelkoppeling in het Startmenu
#   -InstallDir    andere map dan %USERPROFILE%\Bitsy

param(
    [switch]$Autostart,
    [switch]$NoClaude,
    [switch]$NoShortcuts,
    [string]$InstallDir = (Join-Path $env:USERPROFILE "Bitsy")
)

$ErrorActionPreference = "Stop"
$src = Split-Path -Parent $MyInvocation.MyCommand.Path

Write-Host ""
Write-Host "  Bitsy installeren..." -ForegroundColor DarkYellow

# 1. Python zoeken
$python = $null
foreach ($name in @("python", "py")) {
    $cmd = Get-Command $name -ErrorAction SilentlyContinue
    if ($cmd -and $cmd.Source -notlike "*WindowsApps*") { $python = $cmd.Source; break }
}
if (-not $python) {
    Write-Host "  Python niet gevonden. Installeer Python 3 van https://www.python.org/downloads/" -ForegroundColor Red
    Write-Host "  (vink 'Add python.exe to PATH' aan) en start dit script opnieuw."
    exit 1
}
& $python -c "import tkinter" 2>$null
if ($LASTEXITCODE -ne 0) {
    Write-Host "  Python heeft geen tkinter. Installeer Python opnieuw met 'tcl/tk and IDLE' aangevinkt." -ForegroundColor Red
    exit 1
}
$pythonw = Join-Path (Split-Path $python) "pythonw.exe"
if (-not (Test-Path $pythonw)) { $pythonw = $python }

# 2. Oude Bitsy stoppen
Get-CimInstance Win32_Process -Filter "Name like 'python%'" |
    Where-Object { $_.CommandLine -like "*bitsy.pyw*" } |
    ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }

# 3. Bestanden kopieren
New-Item -ItemType Directory -Force -Path $InstallDir | Out-Null
foreach ($f in @("bitsy.pyw", "notify.py", "claude_hooks.py", "uninstall.ps1", "uninstall.bat", "README.md", "LICENSE")) {
    $p = Join-Path $src $f
    if (Test-Path $p) { Copy-Item $p $InstallDir -Force }
}
Write-Host "  Bestanden staan in $InstallDir"

# 4. Claude Code-meldingen via Bitsy
if (-not $NoClaude) {
    & $python (Join-Path $InstallDir "claude_hooks.py") install (Join-Path $InstallDir "notify.py") $python
}

# 5. Snelkoppelingen
$shell = New-Object -ComObject WScript.Shell
function New-BitsyShortcut($dir) {
    if (-not $dir) { return }
    $path = Join-Path $dir "Bitsy.lnk"
    $lnk = $shell.CreateShortcut($path)
    $lnk.TargetPath = $pythonw
    $lnk.Arguments = '"' + (Join-Path $InstallDir "bitsy.pyw") + '"'
    $lnk.WorkingDirectory = $InstallDir
    $lnk.Description = "Bitsy, je pixelpet"
    $lnk.Save()
}
if (-not $NoShortcuts) {
    New-BitsyShortcut ([Environment]::GetFolderPath("Programs"))
    Write-Host "  Snelkoppeling 'Bitsy' staat in het Startmenu"
}
if ($Autostart) {
    New-BitsyShortcut ([Environment]::GetFolderPath("Startup"))
    Write-Host "  Bitsy start nu mee met Windows"
}

# 6. Starten
Start-Process -FilePath $pythonw -ArgumentList ('"' + (Join-Path $InstallDir "bitsy.pyw") + '"') -WorkingDirectory $InstallDir
Write-Host ""
Write-Host "  Klaar! Bitsy valt zo met zijn parachute op je scherm." -ForegroundColor Green
Write-Host "  Klik kort op hem voor commando's. Ctrl+Alt+P laat hem weggaan en terugkomen."
Write-Host ""
