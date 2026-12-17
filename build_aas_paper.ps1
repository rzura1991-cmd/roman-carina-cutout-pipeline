<#
.SYNOPSIS
    Automated 4-pass AASTeX v6.3.1 + BibTeX compilation script with pre-flight checks
    and optional arXiv standalone .bbl embedding + ZIP packaging.
.EXAMPLE
    .\build_aas_paper.ps1 -TexFile "gum31_roman_aas.tex" -EmbedBbl -CleanAux
#>
[CmdletBinding()]
param(
    [Parameter(Position = 0)]
    [string]$TexFile = "gum31_roman_aas.tex",

    [switch]$EmbedBbl,

    [switch]$CleanAux
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

function Invoke-NativeSafe {
    param(
        [Parameter(Mandatory = $true)][string]$Command,
        [string[]]$Arguments = @()
    )
    $prevEap = $ErrorActionPreference
    $ErrorActionPreference = "Continue"
    try {
        $output = & $Command @Arguments 2>&1
        $exitCode = $LASTEXITCODE
    }
    finally {
        $ErrorActionPreference = $prevEap
    }
    return [PSCustomObject]@{
        Output   = $output
        ExitCode = $exitCode
    }
}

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

    # 1. Verify pdflatex, bibtex, and kpsewhich exist in PATH
    foreach ($cmd in @("pdflatex", "bibtex", "kpsewhich")) {
        if (-not (Get-Command $cmd -ErrorAction SilentlyContinue)) {
            Write-Error "Missing required TeX binary '$cmd' in system PATH. Install MiKTeX or TeX Live first."
            exit 1
        }
    }

    # 2. Check for aastex701.cls and aasjournalv7.bst (local or TeX tree)
    foreach ($asset in @("aastex701.cls", "aasjournalv7.bst")) {
        $localExists = Test-Path (Join-Path $WorkDir $asset)
        $kpseRes = Invoke-NativeSafe -Command "kpsewhich" -Arguments @($asset)
        $validPath = ($kpseRes.Output | Where-Object { $_ -is [string] -and $_ -notmatch 'major issue:' }) -join ""

        if (-not $localExists -and ($kpseRes.ExitCode -ne 0 -or [string]::IsNullOrWhiteSpace($validPath))) {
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

    # 4. Execute standard 4-pass compilation
    Write-Host "`n=== Pass 1/4: Initial pdflatex ===" -ForegroundColor Cyan
    $p1 = Invoke-NativeSafe -Command "pdflatex" -Arguments @("-interaction=nonstopmode", "-halt-on-error", "$BaseName.tex")
    if ($p1.ExitCode -ne 0) { throw "Pass 1 pdflatex failed. Inspect '$BaseName.log'." }

    if ($usesBibtex) {
        Write-Host "=== Pass 2/4: BibTeX bibliography resolution ===" -ForegroundColor Cyan
        $bibRes = Invoke-NativeSafe -Command "bibtex" -Arguments @($BaseName)
        if ($bibRes.ExitCode -ne 0) {
            $bibRes.Output | ForEach-Object { Write-Host $_ -ForegroundColor Red }
            throw "BibTeX failed. Check '$BaseName.blg' for syntax or missing keys."
        }
    }

    Write-Host "=== Pass 3/4: pdflatex (integrating citations) ===" -ForegroundColor Cyan
    $p3 = Invoke-NativeSafe -Command "pdflatex" -Arguments @("-interaction=nonstopmode", "-halt-on-error", "$BaseName.tex")
    if ($p3.ExitCode -ne 0) { throw "Pass 3 pdflatex failed. Inspect '$BaseName.log'." }

    Write-Host "=== Pass 4/4: Final pdflatex (resolving cross-references) ===" -ForegroundColor Cyan
    $p4 = Invoke-NativeSafe -Command "pdflatex" -Arguments @("-interaction=nonstopmode", "-halt-on-error", "$BaseName.tex")
    if ($p4.ExitCode -ne 0) { throw "Pass 4 pdflatex failed. Inspect '$BaseName.log'." }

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

    # 6. Optional arXiv standalone .bbl embedding + ZIP submission bundle
    if ($EmbedBbl) {
        Write-Host "`n=== Generating Self-Contained arXiv Submission Bundle ===" -ForegroundColor Cyan
        $bblPath = Join-Path $WorkDir "$BaseName.bbl"
        if (-not (Test-Path -LiteralPath $bblPath)) {
            throw "Cannot embed .bbl: '$bblPath' was not generated."
        }

        $bblText = Get-Content -LiteralPath $bblPath -Raw
        $arxivBase = "${BaseName}_arxiv"
        $arxivTex  = Join-Path $WorkDir "$arxivBase.tex"

        $pattern = '(?s)\\bibliography\{[^}]+\}\s*(?:\\bibliographystyle\{[^}]+\})?|\\bibliographystyle\{[^}]+\}\s*\\bibliography\{[^}]+\}'
        $standaloneTex = [regex]::Replace(
            $texContent,
            $pattern,
            [System.Text.RegularExpressions.MatchEvaluator]{ param($m) $bblText.TrimEnd() }
        )

        $utf8NoBom = New-Object System.Text.UTF8Encoding($false)
        [System.IO.File]::WriteAllText($arxivTex, $standaloneTex, $utf8NoBom)
        Write-Host "[OK] Created standalone $arxivBase.tex" -ForegroundColor Green

        $a1 = Invoke-NativeSafe -Command "pdflatex" -Arguments @("-interaction=nonstopmode", "-halt-on-error", "$arxivBase.tex")
        $a2 = Invoke-NativeSafe -Command "pdflatex" -Arguments @("-interaction=nonstopmode", "-halt-on-error", "$arxivBase.tex")
        if ($a1.ExitCode -ne 0 -or $a2.ExitCode -ne 0) {
            throw "Standalone $arxivBase.tex failed compilation. Check '$arxivBase.log'."
        }
        Write-Host "[OK] Verified standalone compilation: $arxivBase.pdf" -ForegroundColor Green

        $zipPath = Join-Path $WorkDir "${arxivBase}_bundle.zip"
        if (Test-Path -LiteralPath $zipPath) { Remove-Item -LiteralPath $zipPath -Force }

        $stageDir = Join-Path $WorkDir "_arxiv_stage_tmp"
        if (Test-Path -LiteralPath $stageDir) { Remove-Item -LiteralPath $stageDir -Recurse -Force }
        New-Item -ItemType Directory -Path $stageDir | Out-Null

        Copy-Item -LiteralPath $arxivTex -Destination $stageDir

        $figDir = Join-Path $WorkDir "sample_outputs"
        if (Test-Path -LiteralPath $figDir) {
            $destFigDir = Join-Path $stageDir "sample_outputs"
            New-Item -ItemType Directory -Path $destFigDir | Out-Null
            Get-ChildItem -Path $figDir -Include *.png,*.jpg,*.pdf,*.eps -Recurse | Copy-Item -Destination $destFigDir
        }

        Compress-Archive -Path "$stageDir\*" -DestinationPath $zipPath -CompressionLevel Optimal
        Remove-Item -LiteralPath $stageDir -Recurse -Force
        Write-Host "[SUCCESS] Packaged arXiv submission archive: ${arxivBase}_bundle.zip" -ForegroundColor Green
    }

    # 7. Optional cleanup of intermediate build files
    if ($CleanAux) {
        $auxExts = @(".aux", ".log", ".blg", ".out", ".toc", ".lof", ".lot", ".fls", ".fdb_latexmk")
        $targets = @($BaseName)
        if ($EmbedBbl) { $targets += "${BaseName}_arxiv" }

        foreach ($t in $targets) {
            foreach ($ext in $auxExts) {
                $targetFile = Join-Path $WorkDir "$t$ext"
                if (Test-Path -LiteralPath $targetFile) { Remove-Item -LiteralPath $targetFile -Force }
            }
        }
        Write-Host "[CLEAN] Removed temporary auxiliary files." -ForegroundColor DarkGray
    }
}
catch {
    Write-Error $_.Exception.Message
    exit 1
}
finally {
    Pop-Location
}
