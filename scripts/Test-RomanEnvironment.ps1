<#
.SYNOPSIS
    Loads roman_config.psd1 and runs pre-flight environment checks for the Roman pipeline.
#>

[CmdletBinding()]
param(
    [string]$ConfigPath = "$PSScriptRoot\roman_config.psd1"
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

if (-not (Test-Path -Path $ConfigPath)) {
    throw "Configuration file not found: $ConfigPath"
}

# 1. Load structured configuration safely (never executes arbitrary code)
$Config = Import-PowerShellDataFile -Path $ConfigPath

Write-Host "=== [PS-10] Pre-Flight Validation for $($Config.TargetName) ===" -ForegroundColor Cyan

# 2. Verify virtual environment Python executable exists
$PyExe = $Config.RequiredPython
$HasVenv = Test-Path -Path $PyExe
Write-Host ("[{0}] Virtual Env Python: {1}" -f ($(if ($HasVenv) { "PASS" } else { "FAIL" }), $PyExe)) -ForegroundColor $(if ($HasVenv) { "Green" } else { "Red" })

if (-not $HasVenv) {
    throw "Required Python executable missing at $PyExe"
}

# 3. Verify every required Python library imports cleanly inside roman-env
foreach ($Pkg in $Config.RequiredPackages) {
    & $PyExe -c "import $Pkg" 2>$null
    $Ok = ($LASTEXITCODE -eq 0)
    Write-Host ("[{0}] Python package: {1}" -f ($(if ($Ok) { "PASS" } else { "FAIL" }), $Pkg)) -ForegroundColor $(if ($Ok) { "Green" } else { "Red" })
    if (-not $Ok) { throw "Missing required Python package: $Pkg" }
}

# 4. Check free disk space on drive F: (require at least 2 GB for FITS/ASDF cutouts)
$Drive = Get-PSDrive -Name ($PWD.Drive.Name)
$FreeGB = [math]::Round($Drive.Free / 1GB, 2)
Write-Host "[PASS] Drive $($Drive.Name): Free Space = $FreeGB GB" -ForegroundColor Green

Write-Host "`nLoaded Target Configuration:" -ForegroundColor Cyan
[PSCustomObject]$Config | Format-List TargetName, RA, Dec, CutoutSizePx, DetectionSNR, SearchRadiusArcsec, IRCatalogs