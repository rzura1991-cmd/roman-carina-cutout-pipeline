# Nancy Grace Roman Space Telescope: Pipeline Automation, Git Workflows, CI/CD & Master Study Guide (Volume II)

> **Compiled Edition:** December 2026 | **Repository:** `rzura1991-cmd/roman-carina-cutout-pipeline` | **Target Field:** Carina Nebula / Gum 31 (Pixel #586797)

---

## Table of Contents

1. [Chapter 1: PowerShell Learning Roadmap, Course Tracks & Astrophysics Dual-Pipeline Design](#chapter-1-powershell-learning-roadmap-course-tracks--astrophysics-dual-pipeline-design)
2. [Chapter 2: Scientific LaTeX Compilation, MiKTeX Troubleshooting & AASTeX Reporting](#chapter-2-scientific-latex-compilation-miktex-troubleshooting--aastex-reporting)
3. [Chapter 3: Git Architecture, VS Code Graphs, Branching & Merge Conflict Recovery](#chapter-3-git-architecture-vs-code-graphs-branching--merge-conflict-recovery)
4. [Chapter 4: Pipeline CLI Arguments (`--size`), `pytest` & GitHub Actions CI/CD](#chapter-4-pipeline-cli-arguments---size-pytest--github-actions-cicd)
5. [Chapter 5: Repository Publishing, Dynamic Shields.io Badges, `CITATION.cff` & Releases](#chapter-5-repository-publishing-dynamic-shieldsio-badges-citationcff--releases)
6. [Chapter 6: Master Study Tracker (v4) Architecture & Milestone Audit Log](#chapter-6-master-study-tracker-v4-architecture--milestone-audit-log)
7. [Chapter 7: Windows PowerShell Automation (PS-01–PS-02), Parameter Sweeps & File Merging](#chapter-7-windows-powershell-automation-ps-01ps-02-parameter-sweeps--file-merging)

---

## Chapter 1: PowerShell Learning Roadmap, Course Tracks & Astrophysics Dual-Pipeline Design

### 1.1 Evaluating Paid & Free PowerShell Training Tracks

Reaching proficiency in Windows PowerShell requires progressing through three distinct stages: interactive shell fundamentals, structured scripting, and reusable toolmaking. No standalone industry certification exam (such as Microsoft AZ-800/AZ-104 or GIAC GCWN) tests PowerShell for scientific imaging; enterprise IT exams focus on Active Directory and cloud administration rather than astrophysics.

| Platform / Track | Scope & Duration | Cost & Structure | Astrophysics Workflow Fit |
| :--- | :--- | :--- | :--- |
| **Pluralsight** (3-Stage Path) | ~72 hrs across ~30 courses & 13 hands-on labs (~3.5–4 mos at 5 hrs/wk) | ~$30–$49/mo Core Tech (~$120–$196 total) | Deepest coverage of modules, VS Code debugging, and Pester testing; taught by Microsoft MVPs. |
| **Coursera** (Pearson 3-Course) | ~20–25 hrs across 3 courses (~4 weeks at 5 hrs/wk); 4.5★ avg rating | ~$49–$59/mo (~$49–$59 total if finished in 30 days) | Faster, lower-cost entry into practical scripting, loops, error handling, and verifiable completion certificates. |
| **Targeted Free Path** *(Recommended)* | ~10–15 hrs self-paced (John Savill Master Class + Learn Astropy + GitHub Skills) | $0 (Free browser & local exercises) | Optimal for astronomy: skips enterprise IT admin topics and pairs core PowerShell wrappers with Python/Astropy. |

### 1.2 Unified Windows PowerShell + Python Dual-Pipeline Architecture

In astronomical data reduction on Windows, PowerShell acts as the **orchestration and batch-automation wrapper**, while Python (`Astropy`, `Photutils`, `OpenCV`) and specialized CLI binaries (`FFmpeg`, `Siril CLI`) perform the numerical pixel math:

* **Pipeline A — Deep-Sky Survey FITS/ASDF Automation:** PowerShell scans raw download folders (`Get-ChildItem`), verifies non-zero file sizes, invokes `roman-env\Scripts\python.exe` with CLI arguments (`--size`, `--snr`), logs timestamps, and archives outputs.
* **Pipeline B — Lunar & Planetary Lucky-Imaging Automation:** PowerShell batch-renames smartphone or telescope capture videos by timestamp, converts `.mp4`/`.mov` clips to uncompressed `.ser` sequences via `ffmpeg.exe`, and triggers `siril-cli.exe` or Python deconvolution scripts.

```powershell
# Example PowerShell Orchestrator (Run-SurveyPipeline.ps1)
$PythonExe = "C:\AstroWorkflow\envs\astro-env\Scripts\python.exe"
$Script    = "C:\AstroWorkflow\scripts\analyze_cutout.py"
$InputDir  = "C:\AstroWorkflow\survey_data\01_raw_downloads"
$OutputDir = "C:\AstroWorkflow\survey_data\02_aligned_stacks"
$LogFile   = "C:\AstroWorkflow\survey_data\pipeline_run.log"

Get-ChildItem -Path $InputDir -Include *.fits, *.asdf -Recurse | ForEach-Object {
    $Timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    Add-Content -Path $LogFile -Value "[$Timestamp] Processing $($_.Name)"
    & $PythonExe $Script --input $_.FullName --output $OutputDir --snr 5.0
}
```

### Q&A Reference Log (Chapter 1)

* **Q:** *Are third-party IT certification exams (AZ-800, AZ-104, GCWN) useful for astrophysics image processing?*
  * **A:** No. Those exams test Active Directory, cloud infrastructure, and cybersecurity. For astrophysics, skip IT exams, learn core PowerShell loops/file cmdlets, pair them with Python (`Astropy`), and showcase working pipelines on GitHub.
* **Q:** *What language are `.ps1` scripts written in, and how does it differ from Python?*
  * **A:** `.ps1` files are written in the PowerShell scripting language built on Microsoft's `.NET` runtime. Unlike bash (which passes plain text) or Python (which processes NumPy arrays and Astropy tables), PowerShell passes live `.NET` objects (such as `FileInfo`) through pipes (`|`) using predictable `Verb-Noun` cmdlets.

---

## Chapter 2: Scientific LaTeX Compilation, MiKTeX Troubleshooting & AASTeX Reporting

### 2.1 Multi-Format Scientific Reporting Architecture

To make the Carina Nebula / Gum 31 (Pixel #586797) findings accessible both on GitHub and in academic preprint format, three synchronized documentation formats were generated and committed to the repository root:

* **`gum31_roman_report.tex`:** Two-column astrophysics preprint source formatted with `amsmath` (AB magnitude equations), `siunitx` (`\SI{2.13}{\micro\meter}`), `booktabs` photometry/astrometry tables, and `\IfFileExists{sample_outputs/...}` auto-detecting figure blocks.
* **`gum31_roman_report.pdf`:** Compiled 5-page PDF (~1.28 MB) embedding 300-DPI multi-observatory composite and Gaia-unseen finder PNGs alongside scaled full-width `table*` catalogs.
* **`gum31_roman_report.md` & `references.bib`:** GitHub-rendered Markdown report paired with official NASA ADS BibTeX entries for Roman WFI, Gaia DR3, Astropy, and Photutils.

### 2.2 Resolving Windows MiKTeX & LaTeX Layout Issues

1. **CLI Flag & Working Directory Alignment:** Always compile from the repository root (`F:\rdl`) rather than `sample_outputs\` so relative image paths resolve, and pass `-interaction=nonstopmode` (not `-interactive`).
2. **MiKTeX Package Database Synchronization:** When MiKTeX blocks on-the-fly installation of `microtype.sty` due to an uninitialized update check, synchronize the local package database or comment out optional packages before running two compilation passes.
3. **Wide Table Margin Scaling:** Multi-column astrometric and photometric `table*` blocks exceeding the 7-inch text width will clip past the right margin unless wrapped in `\resizebox{\textwidth}{!}{...}` with `\footnotesize` and `\setlength{\tabcolsep}{4pt}`.
4. **Windows PDF File Locks:** Close open PDF tabs (e.g., in WPS PDF or Edge) before recompiling; otherwise `pdflatex` fails with `! I can't write on file 'gum31_roman_report.pdf'`.

```powershell
# 1. Synchronize MiKTeX database & enable automatic package installation
cd F:\rdl
miktex packages update-package-database
initexmf --set-config-value [MPM]AutoInstall=1

# 2. Compile twice so Table 1-2, Figure 1-2, and Equation 1 cross-references resolve
pdflatex -interaction=nonstopmode gum31_roman_report.tex
pdflatex -interaction=nonstopmode gum31_roman_report.tex
```

### Q&A Reference Log (Chapter 2)

* **Q:** *Why must `pdflatex` be executed twice when compiling `gum31_roman_report.tex`?*
  * **A:** The first pass writes figure, table, and equation numbering metadata into auxiliary (`.aux`) files; the second pass reads those labels back so `\ref` commands render exact numbers instead of `??` placeholders.
* **Q:** *How do I prevent wide 9-column Gaia DR3 and infrared source tables from clipping off the right page margin?*
  * **A:** Wrap the tabular environment inside `\resizebox{\textwidth}{!}{...}` alongside `\footnotesize` and reduced column padding (`\setlength{\tabcolsep}{4pt}`) so LaTeX scales the table cleanly to the exact page text width.

---

## Chapter 3: Git Architecture, VS Code Graphs, Branching & Merge Conflict Recovery

### 3.1 The Three-Zone Git Model & Diff Diagnostics

Every local Git repository manages files across three distinct zones: the **Working Directory** (live files on disk), the **Staging Area** (changes queued via `git add`), and **Repository History** (permanent snapshots saved via `git commit`).

| Command | Zones Compared / Action | Expected Behavior & Practical Use |
| :--- | :--- | :--- |
| `git diff <file>` | Working Directory vs. Staging Area | Outputs nothing immediately after `git add` because both zones match; shows only un-staged edits. |
| `git diff --staged <file>` | Staging Area vs. Last Commit | Displays red (`-`) and green (`+`) lines queued for the next commit; opens in `less` pager (`Space` to scroll, `q` to quit). |
| `git restore --staged <file>` | Unstages file back to Working Directory | Removes an accidentally staged file from `git status` without deleting it from disk. |
| `git rm -r --cached <dir>` | Removes tracked folder from Git index | Deletes misplaced subfolders (such as `Updates/`) from GitHub while keeping local files intact. |
| `git stash push / pop` | Temporarily shelves uncommitted edits | Saves work-in-progress edits so you can switch branches cleanly, then restores them later. |

### 3.2 Detached HEAD, VS Code Graph & Merge Conflict Resolution

* **Recovering from Detached HEAD:** Checking out a specific commit hash (e.g., `d842fa6`) detaches `HEAD` from branch tips, hiding newer commits in the VS Code Source Control Graph. Running `git checkout main` and clicking Refresh (`↻`) restores the full commit history.
* **Merging Feature Branches:** Always check out the *destination* branch first (`git checkout main`) before merging a feature branch (`git merge add-level-counter`), then clean up with `git branch -d <branch>` and `git fetch --prune`.
* **Resolving Merge Conflicts (`<<<<<<<` / `>>>>>>>`):** When overlapping edits collide on `README.md`, Git pauses with `CONFLICT (content)` and writes conflict markers into the local file. Remove the `<<<<<<< HEAD`, `=======`, and `>>>>>>>` markers, keep the desired combined content, and run `git add README.md` followed by `git commit` (or restore a known clean commit via `git checkout <hash> -- README.md`).

```powershell
# Safe Feature-Branch -> Pull Request -> Sync Workflow
cd F:\rdl
git checkout main
git pull origin main
git checkout -b feat/configurable-cutout-size

# After editing, testing, and merging the Pull Request on GitHub:
git checkout main
git pull origin main
git branch -d feat/configurable-cutout-size
git fetch --prune
```

### Q&A Reference Log (Chapter 3)

* **Q:** *Why did `git diff src/index.html` produce blank output right after running `git add src/index.html`?*
  * **A:** By default, `git diff` compares the Working Directory against the Staging Area. Because `git add` copied the edits into the Staging Area, both zones became identical; `git diff --staged` is required to compare the Staging Area against the last commit.
* **Q:** *How do I verify that zero merge conflicts or temporary practice branches remain?*
  * **A:** Run `git status` to confirm `On branch main` with no `Unmerged paths` (`UU`) section, and run `git branch -a` to confirm temporary branches (such as `test/conflict-a` and `test/conflict-b`) are deleted.

---

## Chapter 4: Pipeline CLI Arguments (`--size`), `pytest` & GitHub Actions CI/CD

### 4.1 Adding Configurable Cutout Dimensions via `argparse`

To support multi-scale background and photometry tests without manually editing source code, `roman_pixel_pipeline2.py` was refactored on branch `feat/configurable-cutout-size` to accept an optional `--size` command-line flag. Placing the parser immediately after the `CONFIG` dictionary and using `CONFIG.get("cutout_size_px", 200)` with `parse_known_args()` avoids `NameError`, `KeyError`, and `pytest` CLI flag collisions.

```python
# Placed immediately after CONFIG = { ... } in roman_pixel_pipeline2.py
import argparse

parser = argparse.ArgumentParser(description="Roman Carina Cutout Pipeline")
parser.add_argument(
    "--size",
    type=int,
    default=CONFIG.get("cutout_size_px", 200),
    help="Cutout width/height in pixels (default: 200)",
)
args, _ = parser.parse_known_args()
CONFIG["cutout_size_px"] = args.size
```

### 4.2 Automated Unit Testing with `pytest` & GitHub Actions

* **Virtual Environment Isolation:** Running bare `pytest` on Windows can invoke a global Anaconda installation lacking `photutils`. Always execute `python -m pytest test_mock_roman_pipeline.py -v` inside `(roman-env)` and ensure test functions start with `def test_...():` so `pytest` discovers them.
* **GitHub Actions CI Workflow (`.github/workflows/test.yml`):** Automatically spins up `ubuntu-latest` with Python 3.12 on every push and Pull Request to `main`, caches `pip` dependencies from `requirements.txt`, and runs `pytest test_mock_roman_pipeline.py -v`.

```yaml
# .github/workflows/test.yml
name: Roman Pipeline Unit Tests

on:
  push:
    branches: [ main ]
  pull_request:
    branches: [ main ]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - name: Check out repository
        uses: actions/checkout@v4
      - name: Set up Python 3.12
        uses: actions/setup-python@v5
        with:
          python-version: '3.12'
          cache: 'pip'
      - name: Install dependencies
        run: |
          python -m pip install --upgrade pip
          pip install -r requirements.txt pytest
      - name: Run mock Roman pipeline tests
        run: |
          pytest test_mock_roman_pipeline.py -v
```

### Q&A Reference Log (Chapter 4)

* **Q:** *Why did `pytest` report `collected 0 items` on `test_mock_roman_pipeline.py`?*
  * **A:** `pytest` only collects functions whose names begin with `test_`. Wrapping the mock execution check inside `def test_mock_roman_pipeline_custom_size():` allowed `python -m pytest -v` to discover and verify custom `--size 100` runs.

---

## Chapter 5: Repository Publishing, Dynamic Shields.io Badges, `CITATION.cff` & Releases

### 5.1 Six-Badge Front-Page Header & Hygiene Rules

The root `README.md` of `rzura1991-cmd/roman-carina-cutout-pipeline` combines six live Shields.io and GitHub Actions status badges (Python 3.10+, Roman Pipeline Unit Tests passing, Release v1.0.0, Astropy Powered, Archive MAST | Roman L3, and Cross-Match Gaia DR3 | IRSA) above side-by-side 300-DPI PNG previews. Meanwhile, `.gitignore` excludes local virtual environments (`roman-env/`), large telescope mosaics (`*.asdf`, `*.fits`), pipeline output folders (`roman_pixel_586797_outputs/`), local notes, and LaTeX auxiliary logs (`*.aux`, `*.log`, `*.out`).

### 5.2 Academic Citation Metadata (`CITATION.cff`) & Semantic Tagging

Adding a valid CFF 1.2.0 `CITATION.cff` file and annotated Git tag (`v1.0.0`) activates GitHub's native **"Cite this repository"** sidebar widget, generating ready-to-paste APA and BibTeX software citations without placeholder ORCID schema warnings.

```powershell
# Commit CITATION.cff, tag v1.0.0, and push tags to publish the official release
git add CITATION.cff
git commit -m "docs: add CITATION.cff for v1.0.0 release"
git tag -a v1.0.0 -m "Initial public release: Roman Carina Cutout Pipeline"
git push origin main --tags
```

> **Generated APA Citation:** Zura, R. (2026). *Roman Carina Cutout Pipeline* (Version 1.0.0) [Computer software]. `https://github.com/rzura1991-cmd/roman-carina-cutout-pipeline`

### Q&A Reference Log (Chapter 5)

* **Q:** *How do I publish an official GitHub Release and display a dynamic version badge in `README.md`?*
  * **A:** Push an annotated tag (`git tag -a v1.0.0`), open **Releases -> Create a new release** on GitHub, select `v1.0.0`, keep *Set as the latest release* checked, and link the dynamic Shields.io endpoint (`img.shields.io/github/v/release/rzura1991-cmd/roman-carina-cutout-pipeline`) in `README.md`.

---

## Chapter 6: Master Study Tracker (v4) Architecture & Milestone Audit Log

### 6.1 Workbook Structure & Automated KPI Formulas

The **Astrophysics Image Processing & Scientific Workflow Master Study Tracker (v4)** consolidates **52 modules (88.0 estimated hours)** across four tracks—PowerShell (`PS-01`–`PS-12`), Python & Astropy (`PY-01`–`PY-16`), Git & GitHub (`GH-01`–`GH-14`), and LaTeX Scientific Writing (`LX-01`–`LX-10`)—using live `COUNTIF`, `COUNTIFS`, and `SUMIF` rollups across four tabs:

* **Sheet 1 — Study Tracker:** Tracks Module ID, Track, Topic, Core Commands, Astrophysics Use Case, Estimated vs. Logged Hours, Status dropdown, Verification Milestone, and Deliverable Notes.
* **Sheet 2 — Dashboard & Schedule:** Aggregates completion percentages and logged hours by track alongside a 5-week build roadmap.
* **Sheet 3 — Technical Checklist (`CHK-01`–`CHK-13`):** Audits critical scientific and engineering safeguards (FITS 1-based vs. Python 0-based indexing, `MJy/sr` to AB mag conversion, DQ bitmasks, GWCS conversion, flux-conserving reprojection, relative paths, and conflict-free merges).
* **Sheet 4 — Practice Runs Log (`RUN-001`–`RUN-012+`):** Records script/document executions, CLI flags, runtime in seconds, pass/fail outcomes, key metrics, and Git commit hashes.

### 6.2 Verified Milestone & Execution Log Summary

| Run / Ref | Script / Deliverable | Parameters / Workflow | Verified Result & Commit |
| :--- | :--- | :--- | :--- |
| **RUN-006** (`GH-08`) | `.github/workflows/test.yml` | `pytest test_mock_roman_pipeline.py -v` | All unit tests passed on Ubuntu / Python 3.12; green CI badge live on `main` (`d3cffb2`). |
| **RUN-007** (`LX-06`) | `gum31_roman_report.tex` | `pdflatex -interaction=nonstopmode` (2 passes) | 5-page PDF compiled with 2 scaled `booktabs` tables & 2 embedded 300-DPI PNGs (`1248fff`). |
| **RUN-008** (`GH-11`) | `roman_pixel_pipeline2.py` & test | `--size 100` on `feat/configurable-cutout-size` | `1 passed` in `pytest` (175.0 s); PR #3 reviewed and merged cleanly to `main` (`09fa553`). |
| **RUN-009** (`GH-14`) | `CITATION.cff` & `README.md` | `git tag -a v1.0.0` + Shields.io Release badge | APA & BibTeX citation widget active; `v1.0.0` release published with 6 header badges. |
| **RUN-010** (`GH-12/13`) | `README.md` | `git stash push/pop`, `git restore`, conflict merge | Stash and `test/conflict-a` vs. `test/conflict-b` conflict resolved; Git track 100% (14/14). |
| **RUN-011** (`PS-01`) | `$PROFILE` | `Get-ExecutionPolicy -List`; `Get-ChildItem` | PowerShell 5.1 + `RemoteSigned` verified; object filtering & `roman` shortcut active. |
| **RUN-012** (`PS-02`) | `roman_pixel_pipeline2.py` | `foreach ($S in @(100,150,200)) { --size $S }` | 100px: 10 src (344.0s); 150px: 24 src (57.4s); 200px: 47 src (346.2s) in 747.6s total. |

---

## Chapter 7: Windows PowerShell Automation (PS-01–PS-02), Parameter Sweeps & File Merging

### 7.1 Environment Configuration, Object Pipelines & `$PROFILE` Shortcuts (PS-01)

Windows PowerShell 5.1 (Build 26100) configured with `Set-ExecutionPolicy RemoteSigned -Scope CurrentUser` permits local automation scripts while blocking untrusted downloads. Adding a `roman` startup function to `$PROFILE` enables single-word navigation and virtual environment activation from any terminal.

```powershell
# 1. Inspect project files sorted by size via .NET FileInfo objects
Get-ChildItem -File | Where-Object { $_.Extension -in ".py", ".tex", ".pdf" } |
    Sort-Object Length -Descending |
    Format-Table Name, @{Name="Size_KB";Expression={[math]::Round($_.Length / 1KB, 1)}}, LastWriteTime

# 2. Create $PROFILE shortcut ('roman') and dot-source it into the active session
if (!(Test-Path -Path $PROFILE)) { New-Item -ItemType File -Path $PROFILE -Force }
Add-Content -Path $PROFILE -Value "`nfunction roman { Set-Location F:\rdl; .\roman-env\Scripts\Activate.ps1 }"
. $PROFILE
```

### 7.2 Multi-Scale Cutout Parameter Sweep & Merging Markdown Sessions (PS-02)

Using PowerShell arrays (`@(100, 150, 200)`), `foreach` loops, and `Measure-Command` automates multi-scale photometry experiments across Gum 31 (scaling from 10 sources at 100×100 px to 24 sources at 150×150 px and 47 sources at 200×200 px). Similarly, PowerShell's `Get-Content` and `Set-Content` cmdlets merge exported Markdown notebook sessions cleanly with UTF-8 encoding.

```powershell
# 1. Automated multi-scale cutout parameter sweep with wall-clock timing
$Sizes = @(100, 150, 200)
foreach ($S in $Sizes) {
    Write-Host "`n[$(Get-Date -Format 'HH:mm:ss')] Running Roman cutout pipeline at ${S}x${S} px..." -ForegroundColor Yellow
    $Elapsed = Measure-Command {
        python roman_pixel_pipeline2.py --size $S | Out-Host
    }
    Write-Host "Completed ${S}x${S} px in $([math]::Round($Elapsed.TotalSeconds, 1)) seconds." -ForegroundColor Green
}

# 2. Merge three exported Markdown session files with blank-line spacing and UTF-8 encoding
(Get-Content file1.md, file2.md, file3.md -Raw -Encoding UTF8) -join "`r`n`r`n" |
    Set-Content combined_sessions.md -Encoding UTF8
```

### Q&A Reference Log (Chapter 7)

* **Q:** *Why use `-Raw` with `-join "\`r\`n\`r\`n"` and `-Encoding UTF8` when merging Markdown files in PowerShell 5.1?*
  * **A:** Without `-Raw` and a blank-line separator, the last line of one file touches the first heading of the next file, breaking Markdown rendering. Specifying `-Encoding UTF8` prevents Windows PowerShell 5.1 from defaulting to ANSI/Windows-1252 and corrupting mathematical symbols or emojis.
* **Q:** *How did source detections in Gum 31 scale across the 100, 150, and 200-pixel cutout sweep?*
  * **A:** Detections scaled nearly linearly with cutout area—from 10 sources (100×100 px) to 24 sources (150×150 px) and 47 sources (200×200 px)—while leaving `roman_pixel_586797_outputs/` populated with the full 200×200 px catalog at the end of the loop.
