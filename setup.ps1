[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)][string]$Workspace,
    [switch]$Apply,
    [switch]$Upgrade,
    [switch]$MergeAgents,
    [switch]$InstallDependencies,
    [switch]$InstallMissingRuntime,
    [switch]$RequireNode,
    [switch]$RequireGit,
    [int]$ControlPort = 7979
)
$ErrorActionPreference = 'Stop'
$kit = $PSScriptRoot
if (($InstallDependencies -or $InstallMissingRuntime) -and -not $Apply) { throw 'Install switches require -Apply and prior user consent.' }
function Refresh-ProcessPath {
    $paths = @($env:Path, [Environment]::GetEnvironmentVariable('Path','Machine'), [Environment]::GetEnvironmentVariable('Path','User'))
    $env:Path = ($paths | Where-Object { $_ }) -join ';'
}
function Find-Python {
    $candidates = @()
    $launcher = Get-Command py.exe -ErrorAction SilentlyContinue
    if ($launcher) {
        $found = & $launcher.Source -3 -c 'import sys; print(sys.executable)' 2>$null
        if ($LASTEXITCODE -eq 0 -and $found) { $candidates += @($found) }
    }
    $cmd = Get-Command python.exe -All -ErrorAction SilentlyContinue
    foreach ($c in @($cmd)) { if ($c -and $c.Source -notmatch '\\WindowsApps\\') { $candidates += $c.Source } }
    if ($env:LOCALAPPDATA) {
        $dir = Join-Path $env:LOCALAPPDATA 'Programs/Python'
        if (Test-Path -LiteralPath $dir) { $candidates += @(Get-ChildItem -LiteralPath $dir -Directory | ForEach-Object { Join-Path $_.FullName 'python.exe' }) }
    }
    foreach ($p in ($candidates | Select-Object -Unique)) {
        if ($p -and (Test-Path -LiteralPath $p -PathType Leaf)) {
            & $p -c 'import sys; sys.exit(0 if sys.version_info >= (3,11) else 1)' 2>$null | Out-Null
            if ($LASTEXITCODE -eq 0) { return $p }
        }
    }
    return $null
}
function Install-Runtime([string]$Id) {
    $winget = Get-Command winget.exe -ErrorAction SilentlyContinue
    if (-not $winget) { throw "WinGet not available. Agent must verify official installer for $Id and obtain consent." }
    & $winget.Source show --id $Id --exact --source winget
    if ($LASTEXITCODE -ne 0) { throw "Package discovery failed: $Id" }
    # Intentionally do not auto-accept license terms, bypass security or force upgrades.
    & $winget.Source install --id $Id --exact --source winget
    if ($LASTEXITCODE -ne 0) { throw "Installation did not complete: $Id. Inspect output and resume." }
    Refresh-ProcessPath
}
$python = Find-Python
$missing = @()
if (-not $python) { $missing += 'Python.Python.3.12' }
if ($RequireGit -and -not (Get-Command git.exe -ErrorAction SilentlyContinue)) { $missing += 'Git.Git' }
if ($RequireNode -and ((-not (Get-Command node.exe -ErrorAction SilentlyContinue)) -or (-not (Get-Command npm.cmd -ErrorAction SilentlyContinue)))) { $missing += 'OpenJS.NodeJS.LTS' }
Write-Output "Workspace: $Workspace"
Write-Output "Usable Python: $python"
Write-Output "Missing selected runtimes: $($missing -join ', ')"
if ($missing.Count -gt 0) {
    if (-not $Apply) { Write-Output 'Dry run: no runtimes installed. Agent should request consent, then rerun with -Apply -InstallMissingRuntime.'; return }
    if (-not $InstallMissingRuntime) { throw 'Missing required runtimes. Obtain consent before installing.' }
    foreach ($id in $missing) { Install-Runtime $id }
    $python = Find-Python
}
if (-not $python) { throw 'No usable Python >=3.11 after discovery. Check installation and refreshed PATH.' }
if ($RequireGit) { & git.exe --version; if ($LASTEXITCODE -ne 0) { throw 'Git verification failed.' } }
if ($RequireNode) {
    & node.exe --version; if ($LASTEXITCODE -ne 0) { throw 'Node verification failed.' }
    & npm.cmd --version; if ($LASTEXITCODE -ne 0) { throw 'npm verification failed.' }
}
& $python --version
$argsList = @((Join-Path $kit 'bootstrap.py'), $Workspace)
if ($Apply) { $argsList += '--apply' }
if ($Upgrade) { $argsList += '--upgrade' }
if ($MergeAgents) { $argsList += '--merge-agents' }
& $python @argsList
if ($LASTEXITCODE -ne 0) { throw 'Bootstrap blocked. Review the plan and resolve conflicts.' }
if (-not $Apply) { return }
$root = (Resolve-Path -LiteralPath $Workspace).Path
$venv = Join-Path $root '.venv'
$venvPython = Join-Path $venv 'Scripts/python.exe'
if ($InstallDependencies) {
    if (-not (Test-Path -LiteralPath $venvPython -PathType Leaf)) {
        if (Test-Path -LiteralPath $venv) { throw 'Existing .venv is not a recognized Windows Python environment. Review before changing.' }
        & $python -m venv $venv
        if ($LASTEXITCODE -ne 0) { throw 'venv creation failed.' }
    }
    & $venvPython -c 'import sys; sys.exit(0 if sys.version_info >= (3,11) and sys.prefix != sys.base_prefix else 1)'
    if ($LASTEXITCODE -ne 0) { throw 'Existing .venv is incompatible. Obtain consent before replacing it.' }
    & $venvPython -m pip install -r (Join-Path $root 'tools/reportstudio/requirements.txt')
    if ($LASTEXITCODE -ne 0) { throw 'Dependency installation failed.' }
    & $venvPython -c 'import jsonschema, fitz, PIL; print("Required Python imports OK")'
    if ($LASTEXITCODE -ne 0) { throw 'Python import verification failed.' }
}
$runtime = if (Test-Path -LiteralPath $venvPython) { $venvPython } else { $python }
& $runtime (Join-Path $root 'tools/reportstudio/scripts/workspace.py') --workspace $root doctor --port $ControlPort
if ($LASTEXITCODE -ne 0) { throw 'Doctor failed. Check Python dependencies.' }
Write-Output 'Bootstrap complete, not environment-ready yet. Continue README phases D/E: actual MCP, skill discovery and smoke tests. No production started.'
