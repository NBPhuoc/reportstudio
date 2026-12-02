param([string]$InstallDir='D:\art\DesignCraft', [int]$Port=7979)
$ErrorActionPreference='Continue'
Write-Output 'READ-ONLY PROBE: process and port checks, not MCP verification.'
Get-ChildItem -LiteralPath $InstallDir -Filter *.exe -ErrorAction SilentlyContinue | Select-Object Name,FullName
Get-Process '*designcraft*' -ErrorAction SilentlyContinue | Select-Object Id,ProcessName,Path
Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue | Select-Object LocalAddress,LocalPort,OwningProcess
Test-NetConnection -ComputerName 127.0.0.1 -Port $Port -WarningAction SilentlyContinue | Select-Object ComputerName,RemotePort,TcpTestSucceeded
Get-Command python,py,codex -ErrorAction SilentlyContinue | Select-Object Name,Source
