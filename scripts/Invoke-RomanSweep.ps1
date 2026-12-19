<#
.SYNOPSIS
    Runs a fault-tolerant cutout size sweep on roman_pixel_pipeline2.py with transcript logging.
#>

[CmdletBinding()]
param(
    [ValidateRange(16, 2048)]
    [int[]]$Sizes = @(100, 150, 200),
    [string]$PipelineScript = ".\roman_pixel_pipeline2.py",
    [string]$SourceOutputDir = ".\sample_outputs",
    [string]$ArchiveRoot = ".\sweep_archive"
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$Timestamp = Get-Date -Format "yyyyMMdd_HHmmss"
$RunSessionDir = Join-Path -Path $ArchiveRoot -ChildPath "sweep_$Timestamp"
New-Item -ItemType Directory -Path $RunSessionDir -Force | Out-Null

# 1. Start automatic console transcript logging
$TranscriptPath = Join-Path -Path $RunSessionDir -ChildPath "sweep_transcript.log"
Start-Transcript -Path $TranscriptPath -Force | Out-Null

$Summary = [System.Collections.Generic.List[PSCustomObject]]::new()

try {
    if (-not (Test-Path -Path $PipelineScript)) {
        throw "Pipeline script not found at '$PipelineScript'."
    }

    Write-Host "=== [PS-04] Starting Fault-Tolerant Cutout Sweep ($($Sizes -join ', ') px) ===" -ForegroundColor Cyan

    foreach ($Size in $Sizes) {
        Write-Host "`nRunning pipeline with --size $Size ..." -ForegroundColor Yellow

        $Elapsed = Measure-Command {
            python $PipelineScript --size $Size
        }

        if ($LASTEXITCODE -ne 0) {
            throw "Python exited with non-zero code $LASTEXITCODE at size ${Size}px."
        }

        $SizeArchiveDir = Join-Path -Path $RunSessionDir -ChildPath "size_${Size}px"
        New-Item -ItemType Directory -Path $SizeArchiveDir -Force | Out-Null

        $CopiedCount = 0
        if (Test-Path -Path $SourceOutputDir) {
            Get-ChildItem -Path $SourceOutputDir -File | ForEach-Object {
                Copy-Item -Path $_.FullName -Destination $SizeArchiveDir -Force
                $CopiedCount++
            }
        }

        $Summary.Add([PSCustomObject]@{
            CutoutSizePx = $Size
            DurationSec  = [math]::Round($Elapsed.TotalSeconds, 2)
            FilesSaved   = $CopiedCount
            Status       = "Success"
        })
    }
}
catch {
    Write-Host "`n[ERROR CAPTURED] $($_.Exception.Message)" -ForegroundColor Red
    $Summary.Add([PSCustomObject]@{
        CutoutSizePx = if (Test-Path variable:Size) { $Size } else { 0 }
        DurationSec  = 0
        FilesSaved   = 0
        Status       = "Failed: $($_.Exception.Message)"
    })
}
finally {
    # 2. Always export partial/full CSV and close transcript even if an error occurred
    if ($Summary.Count -gt 0) {
        $CsvPath = Join-Path -Path $RunSessionDir -ChildPath "sweep_summary.csv"
        $Summary | Export-Csv -Path $CsvPath -NoTypeInformation -Encoding UTF8
        $Summary | Format-Table -AutoSize
    }
    Stop-Transcript | Out-Null
    Write-Host "Transcript saved to: $TranscriptPath" -ForegroundColor Cyan
}