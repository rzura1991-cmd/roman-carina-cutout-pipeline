<#
.SYNOPSIS
    Executes the full 3-stage Roman pipeline using RomanAstroTools.psm1 and runs automated log/catalog health checks.
#>

[CmdletBinding()]
param(
    [int]$CutoutSize = 200,
    [double]$Snr = 2.6,
    [double]$Radius = 3.0,
    [string]$Catalogs = "GLIMPSE,AllWISE",
    [string]$OutputDir = ".\roman_pixel_586797_outputs"
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

# 1. Import reusable module from PS-06
Import-Module "$PSScriptRoot\RomanAstroTools.psm1" -Force

$LogFile = ".\verified_run_$(Get-Date -Format 'yyyyMMdd_HHmmss').log"
Start-Transcript -Path $LogFile -Force | Out-Null

$HealthPassed = $true
$FailureReasons = [System.Collections.Generic.List[string]]::new()

try {
    Write-Host "=== [PS-08] Starting Verified End-to-End Roman Pipeline ===" -ForegroundColor Cyan

    # 2. Chain all 3 stages using exported module function Invoke-RomanStep
    $Step1 = Invoke-RomanStep -ScriptPath ".\roman_pixel_pipeline2.py" -Arguments @("--size", $CutoutSize, "--snr", $Snr)
    $Step2 = Invoke-RomanStep -ScriptPath ".\crossmatch.py"
    $Step3 = Invoke-RomanStep -ScriptPath ".\finder_and_ir_check.py" -Arguments @("--radius", $Radius, "--catalogs", $Catalogs)

    @($Step1, $Step2, $Step3) | Format-Table -AutoSize

    # 3. Catalog Health Check (verify non-empty CSV outputs)
    $CatalogsAudit = @(Get-RomanCatalogSummary -OutputDir $OutputDir)
    $CatalogsAudit | Format-Table -AutoSize

    if ($CatalogsAudit.Count -eq 0 -or ($CatalogsAudit | Where-Object { $_.SourceCount -eq 0 })) {
        $HealthPassed = $false
        $FailureReasons.Add("One or more output CSV catalogs are missing or contain 0 rows.")
    }
}
catch {
    $HealthPassed = $false
    $FailureReasons.Add($_.Exception.Message)
}
finally {
    Stop-Transcript | Out-Null

    # 4. Automated Log Health Check using Select-String from PS-07 (ignore harmless library warnings)
    $FatalHits = @(Select-String -Path $LogFile -Pattern "Traceback|CRITICAL|Execution failed|ERROR CAPTURED")
    if ($FatalHits.Count -gt 0) {
        $HealthPassed = $false
        $FailureReasons.Add("Detected $($FatalHits.Count) fatal error line(s) in $LogFile.")
    }

    Write-Host "`n=== [PS-08] Automated Health Gate Verdict ===" -ForegroundColor Cyan
    if ($HealthPassed) {
        Write-Host "HEALTH CHECK: PASS (All 3 stages, CSV catalogs & transcript clean)" -ForegroundColor Green
    } else {
        Write-Host "HEALTH CHECK: FAIL" -ForegroundColor Red
        $FailureReasons | ForEach-Object { Write-Host " - $_" -ForegroundColor Red }
    }
}