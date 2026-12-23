# Run from a non-elevated Windows PowerShell session. Check never starts the server.
[CmdletBinding()]
param(
    [ValidateSet('Check', 'Warmup', 'Measure')][string]$Mode = 'Check',
    [Parameter(Mandatory)][ValidateSet('4b', '27b')][string]$Tag,
    [Parameter(Mandatory)][string]$Freeze,
    [Parameter(Mandatory)][string]$Runtime,
    [Parameter(Mandatory)][string]$Model,
    [string]$Output,
    [switch]$AllowTemporaryFirewall
)
$ErrorActionPreference = 'Stop'
$runner = Join-Path $PSScriptRoot 'model_comparison_run.py'
$python = & py.exe -3.12 -c 'import sys; print(sys.executable)'
if ($LASTEXITCODE -ne 0) { throw 'Python 3.12 required' }
$runtimePath = (Get-Item -LiteralPath $Runtime).FullName
$server = Join-Path $runtimePath 'llama-server.exe'
$inputs = @('--tag', $Tag, '--freeze', (Get-Item -LiteralPath $Freeze).FullName,
            '--runtime', $runtimePath, '--model', (Get-Item -LiteralPath $Model).FullName)
if ($Mode -eq 'Check') {
    & $python -s -S $runner @inputs
    exit $LASTEXITCODE
}

if (!$AllowTemporaryFirewall -or !$Output -or (Test-Path -LiteralPath $Output)) {
    throw 'Live modes require -AllowTemporaryFirewall and a new private -Output directory'
}
$principal = [Security.Principal.WindowsPrincipal]::new([Security.Principal.WindowsIdentity]::GetCurrent())
if ($principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    throw 'Run this launcher without elevation'
}
$id = [guid]::NewGuid()
$ready = [Threading.EventWaitHandle]::new($false, 'ManualReset', "Local\CatalogMatch-$id-ready")
$stop = [Threading.EventWaitHandle]::new($false, 'ManualReset', "Local\CatalogMatch-$id-stop")
$helper = Join-Path $PSScriptRoot 'comparison_firewall.ps1'
$work = Join-Path ([IO.Path]::GetTempPath()) "CatalogMatch-$id"
$client = Join-Path $work "cm-client-$id.exe"
$homeDir = Split-Path -Parent $python
$oldPath = $env:PATH
$oldHome = $env:PYTHONHOME
$oldModules = $env:PYTHONPATH
$guard = $null
[void](New-Item -ItemType Directory -Path $work)
try {
    [IO.File]::Copy($python, $client, $false)
    $guardArgs = @('-NoProfile', '-NonInteractive', '-File', ('"' + $helper + '"'),
                   '-Action', 'Guard', '-Id', $id, '-LauncherId', $PID,
                   '-Server', ('"' + $server + '"'), '-Client', ('"' + $client + '"'))
    Write-Output "Temporary rule ID $id"
    $shell = "$env:SystemRoot\System32\WindowsPowerShell\v1.0\powershell.exe"
    $guard = Start-Process -FilePath $shell -ArgumentList $guardArgs -Verb RunAs -WindowStyle Hidden -PassThru
    $deadline = [DateTime]::UtcNow.AddSeconds(60)
    while (!$ready.WaitOne(250)) {
        if ($guard.HasExited -or [DateTime]::UtcNow -gt $deadline) {
            throw 'Temporary firewall rules unavailable'
        }
    }
    $env:PYTHONHOME = $homeDir
    $env:PYTHONPATH = $null
    $env:PATH = "$homeDir;$homeDir\DLLs;$oldPath"
    & $client -s -S $runner @inputs --mode $Mode --output $Output --guard-id $id
    if ($LASTEXITCODE -ne 0) { throw 'Comparison stopped. Check private run artifacts.' }
} finally {
    $env:PATH = $oldPath
    $env:PYTHONHOME = $oldHome
    $env:PYTHONPATH = $oldModules
    [void]$stop.Set()
    $ready.Dispose()
    $stop.Dispose()
    $cleanupFailed = $guard -and (!$guard.WaitForExit(30000) -or $guard.ExitCode -ne 0)
    if (Test-Path -LiteralPath $client) { Remove-Item -LiteralPath $client }
    [IO.Directory]::Delete($work, $false)
    if ($cleanupFailed) {
        throw "Firewall cleanup unconfirmed. Inspect CatalogMatch-$id rules."
    }
}
