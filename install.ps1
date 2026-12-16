# Install Bitsy
#   powershell -ExecutionPolicy Bypass -File install.ps1 [-Autostart] [-NoClaude] [-NoShortcuts] [-InstallDir <folder>]
#
#   -Autostart     start Bitsy together with Windows
#   -NoClaude      do not connect Claude Code notifications
#   -NoShortcuts   no shortcut in the Start menu
#   -InstallDir    folder other than %USERPROFILE%\Bitsy

param(
    [switch]$Autostart,
    [switch]$NoClaude,
    [switch]$NoShortcuts,
    [string]$InstallDir = (Join-Path $env:USERPROFILE "Bitsy")
)

$ErrorActionPreference = "Stop"
$src = Split-Path -Parent $MyInvocation.MyCommand.Path

Write-Host ""
Write-Host "  Installing Bitsy..." -ForegroundColor DarkYellow

# 1. Find Python
$python = $null
foreach ($name in @("python", "py")) {
    $cmd = Get-Command $name -ErrorAction SilentlyContinue
    if ($cmd -and $cmd.Source -notlike "*WindowsApps*") { $python = $cmd.Source; break }
}
if (-not $python) {
    Write-Host "  Python not found. Install Python 3 from https://www.python.org/downloads/" -ForegroundColor Red
    Write-Host "  (tick 'Add python.exe to PATH') and run this script again."
    exit 1
}
& $python -c "import tkinter" 2>$null
if ($LASTEXITCODE -ne 0) {
    Write-Host "  Python has no tkinter. Reinstall Python with 'tcl/tk and IDLE' ticked." -ForegroundColor Red
    exit 1
}
$pythonw = Join-Path (Split-Path $python) "pythonw.exe"
if (-not (Test-Path $pythonw)) { $pythonw = $python }

# 2. Stop the old Bitsy
Get-CimInstance Win32_Process -Filter "Name like 'python%'" |
    Where-Object { $_.CommandLine -like "*bitsy.pyw*" } |
    ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }

# 3. Copy files
New-Item -ItemType Directory -Force -Path $InstallDir | Out-Null
foreach ($f in @("bitsy.pyw", "snip.py", "translations.py", "notify.py", "claude_hooks.py", "uninstall.ps1", "uninstall.bat", "README.md", "LICENSE")) {
    $p = Join-Path $src $f
    if (Test-Path $p) { Copy-Item $p $InstallDir -Force }
}
Write-Host "  Files are in $InstallDir"

# 4. Claude Code notifications through Bitsy
if (-not $NoClaude) {
    & $python (Join-Path $InstallDir "claude_hooks.py") install (Join-Path $InstallDir "notify.py") $python
}

# 5. Shortcuts
$shell = New-Object -ComObject WScript.Shell
function New-BitsyShortcut($dir) {
    if (-not $dir) { return }
    $path = Join-Path $dir "Bitsy.lnk"
    $lnk = $shell.CreateShortcut($path)
    $lnk.TargetPath = $pythonw
    $lnk.Arguments = '"' + (Join-Path $InstallDir "bitsy.pyw") + '"'
    $lnk.WorkingDirectory = $InstallDir
    $lnk.Description = "Bitsy, your pixel pet"
    $lnk.Save()
}
if (-not $NoShortcuts) {
    New-BitsyShortcut ([Environment]::GetFolderPath("Programs"))
    Write-Host "  Shortcut 'Bitsy' added to the Start menu"
}
if ($Autostart) {
    New-BitsyShortcut ([Environment]::GetFolderPath("Startup"))
    Write-Host "  Bitsy now starts with Windows"
}

# 6. Start
Start-Process -FilePath $pythonw -ArgumentList ('"' + (Join-Path $InstallDir "bitsy.pyw") + '"') -WorkingDirectory $InstallDir
Write-Host ""
Write-Host "  Done! Bitsy will parachute onto your screen in a moment." -ForegroundColor Green
Write-Host "  Click him for commands. Ctrl+Alt+P sends him away and brings him back."
Write-Host ""
