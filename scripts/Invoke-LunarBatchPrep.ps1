<#
.SYNOPSIS
    Sorts raw lunar captures (.MP4, .MOV, .SER, .AVI, .FIT, .PNG, .JPG), builds a Siril CLI (.ssf) script, and logs telemetry.
#>

[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [string]$CaptureDir,
    [string]$Target = "Lunar_Mosaic",
    [ValidateRange(5, 100)]
    [int]$KeepPercent = 25,
    [switch]$CopyOnly,
    [string]$SirilCliPath = "siril-cli.exe"
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

if (-not (Test-Path -Path $CaptureDir)) {
    throw "Capture directory not found: $CaptureDir"
}

$SessionStamp = Get-Date -Format "yyyyMMdd_HHmmss"
$SessionRoot = Join-Path -Path $CaptureDir -ChildPath "${Target}_${SessionStamp}"
New-Item -ItemType Directory -Path $SessionRoot -Force | Out-Null

Write-Host "=== [PS-12] Preparing Lunar Lucky-Imaging Session: $Target ===" -ForegroundColor Cyan

# Includes smartphone .MP4 / .MOV videos alongside .SER, .AVI, .FIT, and still frames
$ExtensionMap = @{
    ".mp4"  = "MP4_Videos"
    ".mov"  = "MOV_Videos"
    ".ser"  = "SER_Videos"
    ".avi"  = "AVI_Videos"
    ".fit"  = "FITS_Frames"
    ".fits" = "FITS_Frames"
    ".png"  = "PNG_Stills"
    ".jpg"  = "JPG_Stills"
    ".jpeg" = "JPG_Stills"
}

$RawFiles = @(Get-ChildItem -Path $CaptureDir -File | Where-Object { $ExtensionMap.ContainsKey($_.Extension.ToLower()) })
$Manifest = [System.Collections.Generic.List[PSCustomObject]]::new()

foreach ($Group in ($RawFiles | Group-Object { $_.Extension.ToLower() })) {
    $FolderLabel = $ExtensionMap[$Group.Name]
    $DestDir = Join-Path -Path $SessionRoot -ChildPath $FolderLabel
    New-Item -ItemType Directory -Path $DestDir -Force | Out-Null

    $TotalBytes = 0
    foreach ($File in $Group.Group) {
        if ($CopyOnly) {
            Copy-Item -Path $File.FullName -Destination $DestDir -Force
        } else {
            Move-Item -Path $File.FullName -Destination $DestDir -Force
        }
        $TotalBytes += $File.Length
    }

    $Manifest.Add([PSCustomObject]@{
        Target      = $Target
        Format      = $Group.Name.TrimStart('.').ToUpper()
        Folder      = $FolderLabel
        FrameCount  = $Group.Count
        TotalSizeMB = [math]::Round($TotalBytes / 1MB, 3)
    })
}

# Generate a headless Siril CLI (.ssf) processing script for FITS_Frames
$SsfContent = @"
requires 1.2.0
setext fit
cd FITS_Frames
convert lunar_seq -out=../process
cd ../process
register lunar_seq -2pass
seqapplyreg lunar_seq
stack r_lunar_seq rej 3 3 -norm=addscale -filter-fwhm=${KeepPercent}% -out=../${Target}_stacked
cd ..
close
"@

$SsfPath = Join-Path -Path $SessionRoot -ChildPath "process_${Target}.ssf"
[System.IO.File]::WriteAllText($SsfPath, $SsfContent, (New-Object System.Text.UTF8Encoding $false))

$CsvPath = Join-Path -Path $SessionRoot -ChildPath "lunar_session_manifest.csv"
$Manifest | Export-Csv -Path $CsvPath -NoTypeInformation -Encoding UTF8

$Manifest | Format-Table -AutoSize
Write-Host "Generated Siril batch script: $SsfPath" -ForegroundColor Green
Write-Host "Saved session manifest CSV:   $CsvPath" -ForegroundColor Green

if (Get-Command $SirilCliPath -ErrorAction SilentlyContinue) {
    Write-Host "Siril CLI detected—executing headless stack..." -ForegroundColor Yellow
    & $SirilCliPath -d $SessionRoot -s $SsfPath
} else {
    Write-Host "Note: $SirilCliPath not in PATH (dry-run organization and .ssf generation complete)." -ForegroundColor DarkYellow
}