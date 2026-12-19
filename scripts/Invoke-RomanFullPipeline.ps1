<#
.SYNOPSIS
    Chains all three Roman Carina pipeline stages sequentially and exports CSV + JSON telemetry.
.EXAMPLE
    .\scripts\Invoke-RomanFullPipeline.ps1 -CutoutSize 200 -Snr 2.6 -Radius 3.0
#>

[CmdletBinding()]
param(
    [ValidateRange(16, 2048)]
    [int]$CutoutSize = 200,
    [double]$Snr = 2.6,
    [double]$Radius = 3.0,
    [string]$Catalogs = "GLIMPSE,AllWISE",
    [string]$OutputDir = ".\roman_pixel_586797_outputs"
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$RunId = "run_$(Get-Date -Format 'yyyyMMdd_HHmmss')"
$StageMetrics = [System.Collections.Generic.List[PSCustomObject]]::new()

# Define the 3-stage pipeline sequence
$Stages = @(
    @{ Name = "1_Photometry";   Script = ".\roman_pixel_pipeline2.py"; Args = @("--size", $CutoutSize, "--snr", $Snr) },
    @{ Name = "2_GaiaMatch";    Script = ".\crossmatch.py";            Args = @() },
    @{ Name = "3_IR_Finder";    Script = ".\finder_and_ir_check.py";   Args = @("--radius", $Radius, "--catalogs", $Catalogs) }
)

Write-Host "=== [PS-05] Starting 3-Stage Roman Carina Pipeline ($RunId) ===" -ForegroundColor Cyan

foreach ($Stage in $Stages) {
    if (-not (Test-Path -Path $Stage.Script)) {
        throw "Missing pipeline stage script: $($Stage.Script)"
    }

    Write-Host "`n[$($Stage.Name)] Executing $($Stage.Script) $($Stage.Args -join ' ') ..." -ForegroundColor Yellow

    $Timer = Measure-Command {
        python $Stage.Script @($Stage.Args)
    }

    if ($LASTEXITCODE -ne 0) {
        throw "Stage '$($Stage.Name)' failed with exit code $LASTEXITCODE."
    }

    $StageMetrics.Add([PSCustomObject]@{
        Stage       = $Stage.Name
        Script      = $Stage.Script
        Arguments   = ($Stage.Args -join " ")
        DurationSec = [math]::Round($Timer.TotalSeconds, 2)
        ExitCode    = $LASTEXITCODE
    })
}

# Inspect generated CSV catalogs using Import-Csv
$CsvFiles = if (Test-Path $OutputDir) { Get-ChildItem -Path $OutputDir -Filter "*.csv" } else { @() }
$CatalogSummary = foreach ($Csv in $CsvFiles) {
    $Rows = @(Import-Csv -Path $Csv.FullName)
    [PSCustomObject]@{
        FileName = $Csv.Name
        RowCount = $Rows.Count
    }
}

# Build structured JSON manifest via ConvertTo-Json
$Manifest = [PSCustomObject]@{
    RunId          = $RunId
    TimestampUTC   = (Get-Date).ToUniversalTime().ToString("o")
    Parameters     = @{ CutoutSize = $CutoutSize; SNR = $Snr; SearchRadiusArcsec = $Radius; Catalogs = $Catalogs }
    TotalRuntimeS  = [math]::Round(($StageMetrics | Measure-Object -Property DurationSec -Sum).Sum, 2)
    Stages         = $StageMetrics
    OutputCatalogs = $CatalogSummary
}

$ManifestPath = ".\${RunId}_manifest.json"
$Manifest | ConvertTo-Json -Depth 4 | Set-Content -Path $ManifestPath -Encoding UTF8

Write-Host "`n=== All 3 Stages Completed Successfully ===" -ForegroundColor Green
$StageMetrics | Format-Table -AutoSize
if ($CatalogSummary) {
    Write-Host "Detected CSV Catalog Row Counts:" -ForegroundColor Cyan
    $CatalogSummary | Format-Table -AutoSize
}
Write-Host "JSON Run Manifest saved to: $ManifestPath" -ForegroundColor Cyan