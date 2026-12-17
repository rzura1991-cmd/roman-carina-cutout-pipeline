<#
.SYNOPSIS
    Automated 4-pass AASTeX v6.3.1 + BibTeX compilation script with pre-flight checks.
.EXAMPLE
    .\build_aas_paper.ps1 -TexFile "gum31_roman_aas.tex" -CleanAux
#>
[CmdletBinding()]
param(
    [Parameter(Position = 0)]
    [string]$TexFile = "gum31_roman_aas.tex",

    [switch]$CleanAux
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

# Resolve paths and base name
if (-not (Test-Path -LiteralPath $TexFile)) {
    Write-Error "Target LaTeX file not found: '$TexFile'"
    exit 1
}

$ResolvedTex = (Resolve-Path -LiteralPath $TexFile).Path
$WorkDir     = Split-Path -Path $ResolvedTex -Parent
$BaseName    = [System.IO.Path]::GetFileNameWithoutExtension($ResolvedTex)
$BibFile     = Join-Path $WorkDir "references.bib"

Push-Location $WorkDir
try {
    Write-Host "=== AASTeX v6.3.1 Pre-Flight Diagnostics ===" -ForegroundColor Cyan

    # 1. Verify pdflatex and bibtex exist in PATH
    foreach ($cmd in @("pdflatex", "bibtex", "kpsewhich")) {
        if (-not (Get-Command $cmd -ErrorAction SilentlyContinue)) {
            Write-Error "Missing required TeX binary '$cmd' in system PATH. Install MiKTeX or TeX Live first."
            exit 1
        }
    }

    # 2. Check for aastex631.cls and aasjournal.bst (local or TeX tree)
    foreach ($asset in @("aastex631.cls", "aasjournal.bst")) {
        $localExists = Test-Path (Join-Path $WorkDir $asset)

        $prevEap = $ErrorActionPreference
        $ErrorActionPreference = "Continue"
        $texTreePath = (& kpsewhich $asset 2>$null)
        $kpseExit = $LASTEXITCODE
        $ErrorActionPreference = $prevEap

        if (-not $localExists -and ($kpseExit -ne 0 -or [string]::IsNullOrWhiteSpace($texTreePath))) {
            Write-Error "Missing '$asset'. Run 'miktex packages install aastex' or install 'aastex' in MiKTeX Console."
            exit 1
        }
        Write-Host "[OK] Found $asset" -ForegroundColor Green
    }



    # 3. Check if manuscript uses external \bibliography{references}
    $texContent = Get-Content -LiteralPath $ResolvedTex -Raw
    $usesBibtex = $texContent -match '\\bibliography\{'

    if ($usesBibtex) {
        if (-not (Test-Path -LiteralPath $BibFile)) {
            Write-Error "Manuscript calls \bibliography{}, but '$BibFile' is missing."
            exit 1
        }
        Write-Host "[OK] Found references.bib" -ForegroundColor Green
    }
    else {
        Write-Host "[INFO] Inline \begin{thebibliography} detected; skipping BibTeX pass." -ForegroundColor Yellow
    }

    # 4. Execute compilation passes
    Write-Host "`n=== Pass 1/4: Initial pdflatex ===" -ForegroundColor Cyan
    & pdflatex -interaction=nonstopmode -halt-on-error "$BaseName.tex" | Out-Null
    if ($LASTEXITCODE -ne 0) { throw "Pass 1 pdflatex failed. Inspect '$BaseName.log'." }

    if ($usesBibtex) {
        Write-Host "=== Pass 2/4: BibTeX bibliography resolution ===" -ForegroundColor Cyan
        $bibOut = & bibtex "$BaseName" 2>&1
        if ($LASTEXITCODE -ne 0) {
            $bibOut | ForEach-Object { Write-Host $_ -ForegroundColor Red }
            throw "BibTeX failed. Check '$BaseName.blg' for syntax or missing keys."
        }
    }

    Write-Host "=== Pass 3/4: pdflatex (integrating citations) ===" -ForegroundColor Cyan
    & pdflatex -interaction=nonstopmode -halt-on-error "$BaseName.tex" | Out-Null
    if ($LASTEXITCODE -ne 0) { throw "Pass 3 pdflatex failed. Inspect '$BaseName.log'." }

    Write-Host "=== Pass 4/4: Final pdflatex (resolving cross-references) ===" -ForegroundColor Cyan
    & pdflatex -interaction=nonstopmode -halt-on-error "$BaseName.tex" | Out-Null
    if ($LASTEXITCODE -ne 0) { throw "Pass 4 pdflatex failed. Inspect '$BaseName.log'." }

    # 5. Scan log for unresolved citations or references
    $logText = Get-Content -LiteralPath "$BaseName.log" -Raw
    $warnings = [regex]::Matches($logText, "LaTeX Warning: (Citation|Reference) .+ undefined")
    if ($warnings.Count -gt 0) {
        Write-Warning "PDF compiled, but $($warnings.Count) unresolved citation/reference warning(s) remain:"
        $warnings | ForEach-Object { Write-Warning $_.Value }
    }
    else {
        Write-Host "`n[SUCCESS] Clean build complete: $BaseName.pdf" -ForegroundColor Green
    }

    # 6. Optional cleanup of intermediate build files (preserves .bbl for arXiv)
    if ($CleanAux) {
        $auxExts = @(".aux", ".log", ".blg", ".out", ".toc", ".lof", ".lot", ".fls", ".fdb_latexmk")
        foreach ($ext in $auxExts) {
            $target = Join-Path $WorkDir "$BaseName$ext"
            if (Test-Path $target) { Remove-Item -LiteralPath $target -Force }
        }
        Write-Host "[CLEAN] Removed temporary auxiliary files (kept .pdf and .bbl)." -ForegroundColor DarkGray
    }
}
catch {
    Write-Error $_.Exception.Message
    exit 1
}
finally {
    Pop-Location
}
