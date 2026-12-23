# Windows PowerShell 5.1. Only Guard makes changes, limited to two temporary rules.
[CmdletBinding()]
param(
    [Parameter(Mandatory)][ValidateSet('Guard', 'Inspect')][string]$Action,
    [Parameter(Mandatory)][guid]$Id,
    [Parameter(Mandatory)][string]$Server,
    [Parameter(Mandatory)][string]$Client,
    [int]$LauncherId,
    [int]$ServerId
)
$ErrorActionPreference = 'Stop'
$programs = @($Server, $Client)
$names = @("CatalogMatch-$Id-server", "CatalogMatch-$Id-client")
$outside = @('0.0.0.0-126.255.255.255', '128.0.0.0-255.255.255.255',
             '::', '::2-ffff:ffff:ffff:ffff:ffff:ffff:ffff:ffff')

function Assert-ComparisonBlocks {
    $profiles = @(Get-NetFirewallProfile -PolicyStore ActiveStore)
    if ($profiles.Count -ne 3 -or ($profiles | Where-Object { $_.Enabled -ne 'True' })) {
        throw 'Firewall profile disabled or unavailable'
    }
    foreach ($i in 0,1) {
        $rule = Get-NetFirewallRule -Name $names[$i] -PolicyStore ActiveStore
        $app = $rule | Get-NetFirewallApplicationFilter
        $filter = $rule | Get-NetFirewallAddressFilter
        if ($rule.Enabled -ne 'True' -or $rule.Direction -ne 'Outbound' -or
            $rule.Action -ne 'Block' -or $rule.Profile -ne 'Any' -or
            $app.Program -ne $programs[$i] -or
            (Compare-Object $outside $filter.RemoteAddress)) {
            throw 'Unexpected outbound policy'
        }
    }
}

if ($Action -eq 'Inspect') {
    Assert-ComparisonBlocks
    $listeners = @(Get-NetTCPConnection -State Listen | Where-Object LocalPort -eq 18846)
    if ($listeners.Count -ne 1 -or $listeners[0].OwningProcess -ne $ServerId -or
        $listeners[0].LocalAddress -ne '127.0.0.1') {
        throw 'Unexpected listener'
    }
    exit 0
}

$launcher = Get-Process -Id $LauncherId
$ready = [Threading.EventWaitHandle]::OpenExisting("Local\CatalogMatch-$Id-ready")
$stop = [Threading.EventWaitHandle]::OpenExisting("Local\CatalogMatch-$Id-stop")
$created = @()
try {
    if (Get-NetTCPConnection -State Listen | Where-Object LocalPort -eq 18846) {
        throw 'Comparison port already in use'
    }
    foreach ($i in 0,1) {
        New-NetFirewallRule -Name $names[$i] -DisplayName $names[$i] -Program $programs[$i] -Direction Outbound -Action Block -Profile Any -RemoteAddress $outside | Out-Null
        $created += $names[$i]
    }
    Assert-ComparisonBlocks
    [void]$ready.Set()
    while (!$stop.WaitOne(500) -and !$launcher.HasExited) {}
} finally {
    $failed = $false
    foreach ($name in $created) {
        try {
            Remove-NetFirewallRule -Name $name
            if (Get-NetFirewallRule -Name $name -PolicyStore ActiveStore -ErrorAction SilentlyContinue) {
                $failed = $true
            }
        } catch { $failed = $true }
    }
    if ($failed) { throw "Verify cleanup of CatalogMatch-$Id rules" }
}
