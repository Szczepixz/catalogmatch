# Run without elevation. All network and firewall commands below are in-memory doubles.
$ErrorActionPreference = 'Stop'
$identity = [Security.Principal.WindowsIdentity]::GetCurrent()
if ([Security.Principal.WindowsPrincipal]::new($identity).IsInRole('Administrator')) {
    throw 'Do not run the synthetic firewall tests as administrator'
}
$helper = Join-Path (Split-Path -Parent $PSScriptRoot) 'comparison_firewall.ps1'
$rules = @{}
$removed = [Collections.Generic.List[string]]::new()
function New-NetFirewallRule {
    param($Name, $DisplayName, $Program, $Direction, $Action, $Profile, $RemoteAddress)
    if ($case -eq 'partial' -and $rules.Count -eq 1) { throw 'Synthetic add failure' }
    $rules[$Name] = [pscustomobject]@{
        Program = $Program
        Direction = $Direction
        Action = $Action
        Profile = $Profile
        RemoteAddress = $RemoteAddress
        Enabled = 'True'
    }
}
function Get-NetFirewallProfile {
    param($PolicyStore)
    foreach ($n in 1..3) { [pscustomobject]@{ Enabled = 'True' } }
}
function Get-NetFirewallRule {
    param($Name, $PolicyStore)
    $rules[$Name]
}
function Get-NetFirewallApplicationFilter {
    process { $_ }
}
function Get-NetFirewallAddressFilter {
    process {
        if ($case -eq 'altered') { [pscustomobject]@{ RemoteAddress = @('::') } }
        else { $_ }
    }
}
function Get-NetTCPConnection {
    param($State)
    if ($case -eq 'occupied') {
        [pscustomobject]@{ LocalPort = 18846; OwningProcess = 17; LocalAddress = '127.0.0.1' }
    }
}
function Remove-NetFirewallRule {
    param($Name)
    $removed.Add($Name)
    $rules.Remove($Name)
}
foreach ($case in 'complete', 'partial', 'altered', 'occupied') {
    $id = [guid]::NewGuid()
    $common = @{ Id = $id; Server = 'fake-server.exe'; Client = 'fake-client.exe' }
    $ready = [Threading.EventWaitHandle]::new($false, 'ManualReset', "Local\CatalogMatch-$id-ready")
    $stop = [Threading.EventWaitHandle]::new($true, 'ManualReset', "Local\CatalogMatch-$id-stop")
    $removed.Clear()
    $failure = $null
    try { & $helper @common -Action Guard -LauncherId $PID }
    catch { $failure = $_.Exception.Message }
    $signaled = $ready.WaitOne(0)
    $ready.Dispose()
    $stop.Dispose()
    if ($case -eq 'complete' -and ($failure -or !$signaled)) { throw "Guard failed $failure" }
    if ($case -ne 'complete' -and (!$failure -or $signaled)) { throw 'Guard failed open' }
    $count = if ($case -eq 'partial') { 1 } elseif ($case -eq 'occupied') { 0 } else { 2 }
    if ($rules.Count -or $removed.Count -ne $count) { throw "Cleanup failed $case" }
    Write-Output "Passed $case"
}
