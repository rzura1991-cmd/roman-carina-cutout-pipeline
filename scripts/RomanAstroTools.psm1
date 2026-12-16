<#
.SYNOPSIS
    Reusable PowerShell module for executing and auditing the Roman Carina Cutout Pipeline.
#>

function Invoke-RomanStep {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)]
        [string]$ScriptPath,

        [Parameter(Mandatory = $false)]
        [string[]]$Arguments = @()
    )

    if (-not (Test-Path -Path $ScriptPath)) {
        throw "Script not found: $ScriptPath"
    }

    Write-Host "[RomanAstroTools] Running $ScriptPath $($Arguments -join ' ') ..." -ForegroundColor Yellow

    $Timer = Measure-Command {
        python $ScriptPath @Arguments
    }

    if ($LASTEXITCODE -ne 0) {
        throw "Execution failed ($LASTEXITCODE) on $ScriptPath"
    }

    [PSCustomObject]@{
        Script      = Split-Path -Path $ScriptPath -Leaf
        DurationSec = [math]::Round($Timer.TotalSeconds, 2)
        Status      = "OK"
    }
}

function Get-RomanCatalogSummary {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $false)]
        [string]$OutputDir = ".\roman_pixel_586797_outputs"
    )

    if (-not (Test-Path -Path $OutputDir)) {
        Write-Warning "Output directory not found: $OutputDir"
        return @()
    }

    Get-ChildItem -Path $OutputDir -Filter "*.csv" | ForEach-Object {
        $Rows = @(Import-Csv -Path $_.FullName)
        [PSCustomObject]@{
            CatalogFile = $_.Name
            SourceCount = $Rows.Count
            LastUpdated = $_.LastWriteTime.ToString("yyyy-MM-dd HH:mm:ss")
        }
    }
}

# Explicitly expose only public functions to callers
Export-ModuleMember -Function Invoke-RomanStep, Get-RomanCatalogSummary