# Windows PowerShell Automation for Astrophysics: Complete Pipeline, Telemetry & Batch Master Book

**Compiled Edition:** December 2026 | **Track:** Windows PowerShell (`PS-01` through `PS-12`) | **Target Workspace:** `F:\rdl` (`roman-carina-cutout-pipeline`)

---

## Table of Contents

1. **Chapter 1:** Environment Setup, Navigation & Object Filtering (`PS-01` – `PS-02`)
2. **Chapter 2:** Parameterized Sweeps, Error Trapping & Transcripts (`PS-03` – `PS-04`)
3. **Chapter 3:** Structured JSON/CSV Telemetry & Reusable Modules (`PS-05` – `PS-06`)
4. **Chapter 4:** Regex Log Extraction & Automated Health Gates (`PS-07` – `PS-08`)
5. **Chapter 5:** Parallel Background Jobs & `.psd1` Pre-Flight Validation (`PS-09` – `PS-10`)
6. **Chapter 6:** Windows Task Scheduler & Lunar Lucky-Imaging Batch Prep (`PS-11` – `PS-12`)
7. **Chapter 7:** Master Study Tracker Audit & Complete Run Log (`RUN-011` – `RUN-022`)

---

## Chapter 1: Environment Setup, Navigation & Object Filtering (`PS-01` – `PS-02`)

### 1.1 Overview: Why PowerShell in Astrophysics
In Windows-based astronomical workflows, PowerShell serves as the **orchestration and batch-automation wrapper**, while Python (`Astropy`, `Photutils`, `Astroquery`) and specialized CLI binaries (`FFmpeg`, `Siril CLI`) perform pixel arithmetic and catalog cross-matching.

* **Execution Policy & Profile Shortcut (`PS-01`):** Setting `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` allows local `.ps1` scripts to run without requiring digital signatures, while defining a `roman` function in `$PROFILE` navigates straight to `F:\rdl` and activates `roman-env`.
* **Object-Oriented Pipelines (`PS-02`):** Unlike traditional text-based shells, PowerShell passes live .NET `FileInfo` objects through pipes (`|`), enabling direct filtering by extension (`.asdf`, `.fits`), file size, and `Measure-Command` execution timing across parameter sweeps (`@(100, 150, 200)` px).

```powershell
# PS-01 & PS-02: Quick-launch profile helper and multi-size cutout sweep
function roman {
    Set-Location "F:\rdl"
    .\roman-env\Scripts\Activate.ps1
}

$Sizes = @(100, 150, 200)
foreach ($S in $Sizes) {
    $Elapsed = Measure-Command { python .\roman_pixel_pipeline2.py --size $S }
    Write-Host "Size ${S}px completed in $([math]::Round($Elapsed.TotalSeconds, 2))s"
}
```

> **Q&A Reference Log (Chapter 1)**
> * **Q:** Why use PowerShell alongside Python instead of running everything manually in Python?
> * **A:** PowerShell isolates OS-level orchestration—virtual environment activation, per-size folder archiving, exit-code trapping, and parallel background workers—so scientific Python scripts stay clean, portable, and focused on pixel math.

---

## Chapter 2: Parameterized Sweeps, Error Trapping & Transcripts (`PS-03` – `PS-04`)

### 2.1 Typed `param()` Blocks & Per-Size Archiving (`PS-03`)
Hard-coding cutout dimensions or archive paths makes parameter sweeps error-prone. Adding `[CmdletBinding()]` and `[ValidateRange(16, 2048)]` enforces input validation at the CLI boundary and copies outputs into timestamped subfolders (`size_100px`, `size_150px`, `size_200px`).

### 2.2 Fault Tolerance with `try / catch / finally` & `Start-Transcript` (`PS-04`)
Long astronomy reductions can fail due to missing input paths or transient network timeouts when querying NASA MAST. Wrapping execution in `try / catch / finally` and recording terminal output with `Start-Transcript` ensures partial CSV metrics and full console logs are always saved.

```powershell
[CmdletBinding()]
param(
    [ValidateRange(16, 2048)]
    [int[]]$Sizes = @(100, 150, 200),
    [string]$PipelineScript = ".\roman_pixel_pipeline2.py",
    [string]$ArchiveRoot = ".\sweep_archive"
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$Timestamp = Get-Date -Format "yyyyMMdd_HHmmss"
$RunSessionDir = Join-Path -Path $ArchiveRoot -ChildPath "sweep_$Timestamp"
New-Item -ItemType Directory -Path $RunSessionDir -Force | Out-Null
Start-Transcript -Path (Join-Path $RunSessionDir "sweep_transcript.log") -Force | Out-Null

try {
    if (-not (Test-Path -Path $PipelineScript)) {
        throw "Pipeline script not found at '$PipelineScript'."
    }
    foreach ($Size in $Sizes) {
        $Elapsed = Measure-Command { python $PipelineScript --size $Size }
        if ($LASTEXITCODE -ne 0) { throw "Python exited with code $LASTEXITCODE at ${Size}px." }
    }
}
catch {
    Write-Host "[ERROR CAPTURED] $($_.Exception.Message)" -ForegroundColor Red
}
finally {
    Stop-Transcript | Out-Null
}
```

> **Q&A Reference Log (Chapter 2)**
> * **Q:** Why check `$LASTEXITCODE` explicitly inside a `try` block?
> * **A:** External executables like `python.exe` do not throw native PowerShell exceptions on non-zero exit codes; checking `if ($LASTEXITCODE -ne 0) { throw ... }` routes Python crashes cleanly into the `catch` handler.

---

## Chapter 3: Structured JSON/CSV Telemetry & Reusable Modules (`PS-05` – `PS-06`)

### 3.1 Three-Stage Pipeline Chaining & JSON Manifests (`PS-05`)
`Invoke-RomanFullPipeline.ps1` chains all three Python pipeline stages (`roman_pixel_pipeline2.py` -> `crossmatch.py` -> `finder_and_ir_check.py`) via array splatting (`@($Stage.Args)`), audits output `.csv` row counts using `Import-Csv` (verifying 47 total Roman sources and 7 Gaia-unseen candidates), and serializes run metadata via `ConvertTo-Json -Depth 4`.

### 3.2 Packaging Reusable Cmdlets in `RomanAstroTools.psm1` (`PS-06`)
Moving shared execution and catalog-auditing functions into a script module (`.psm1`) with `Export-ModuleMember` allows multiple orchestration scripts to share a single tested codebase via `Import-Module -Force`.

```powershell
# scripts/RomanAstroTools.psm1
function Get-RomanCatalogSummary {
    [CmdletBinding()]
    param([string]$OutputDir = ".\roman_pixel_586797_outputs")

    Get-ChildItem -Path $OutputDir -Filter "*.csv" | ForEach-Object {
        $Rows = @(Import-Csv -Path $_.FullName)
        [PSCustomObject]@{
            CatalogFile = $_.Name
            SourceCount = $Rows.Count
            LastUpdated = $_.LastWriteTime.ToString("yyyy-MM-dd HH:mm:ss")
        }
    }
}

Export-ModuleMember -Function Invoke-RomanStep, Get-RomanCatalogSummary
```

> **Q&A Reference Log (Chapter 3)**
> * **Q:** How do I inspect a generated JSON run manifest back inside PowerShell?
> * **A:** Run `Get-Content .\run_*_manifest.json -Raw | ConvertFrom-Json` to deserialize the file into a live object with dot-accessible properties such as `.TotalRuntimeS`, `.Parameters`, and `.Stages`.

---

## Chapter 4: Regex Log Extraction & Automated Health Gates (`PS-07` – `PS-08`)

### 4.1 Scanning Logs with `Select-String` & Named Capture Groups (`PS-07`)
`Select-String` acts as an object-oriented `grep`, returning `MatchInfo` objects with `.Filename`, `.LineNumber`, and `.Line`. Pairing regex alternation (`ERROR|Warning|Failed`) with named capture groups (`(?<Param>...)`) populates `$Matches` to extract numeric parameters directly from source files and logs.

### 4.2 End-to-End Automated Health Gate (`PS-08`)
`Invoke-RomanVerifiedRun.ps1` imports `RomanAstroTools.psm1`, executes all three stages, verifies non-empty CSV catalogs, and audits the session transcript for fatal tracebacks before issuing a `HEALTH CHECK: PASS` verdict.

```powershell
# PS-07 & PS-08: Automated transcript error gate and named regex extraction
$FatalHits = @(Select-String -Path $LogFile -Pattern "Traceback|CRITICAL|Execution failed|ERROR CAPTURED")
if ($FatalHits.Count -eq 0) {
    Write-Host "HEALTH CHECK: PASS" -ForegroundColor Green
}

Select-String -Path .\roman_pixel_pipeline2.py -Pattern "(?<Param>ra|dec|snr|size)\s*=\s*(?<Value>[-+]?\d*\.?\d+)"
```

> **Q&A Reference Log (Chapter 4)**
> * **Q:** Why did `NoResultsWarning` from `astroquery.mast` appear in the console even though `HEALTH CHECK: PASS` succeeded?
> * **A:** `NoResultsWarning` is a harmless non-fatal notice from a secondary MAST cone check while the script processed cached local `_coadd.asdf` mosaics; filtering specifically for `Traceback|CRITICAL|Execution failed` avoids false alarms.

---

## Chapter 5: Parallel Background Jobs & `.psd1` Pre-Flight Validation (`PS-09` – `PS-10`)

### 5.1 Concurrent Worker Processes (`PS-09`)
In Windows PowerShell 5.1, `Start-Job`, `Wait-Job`, `Receive-Job`, and `Remove-Job` launch independent background worker processes so multi-size sweeps or independent archive queries run concurrently (~2s total vs. ~6s sequentially in benchmark tests).

### 5.2 Declarative Configuration (`.psd1`) & Pre-Flight Checks (`PS-10`)
Storing target coordinates (`RA = 158.7438`, `Dec = -58.6254`), SNR thresholds, and required Python packages in `scripts/roman_config.psd1` loaded via `Import-PowerShellDataFile` separates configuration from executable code. `Test-RomanEnvironment.ps1` verifies `roman-env\Scripts\python.exe`, tests library imports, and checks free disk space via `Get-PSDrive`.

```powershell
# scripts/roman_config.psd1 & Test-RomanEnvironment.ps1
$Config = Import-PowerShellDataFile -Path "$PSScriptRoot\roman_config.psd1"
foreach ($Pkg in $Config.RequiredPackages) {
    & $Config.RequiredPython -c "import $Pkg" 2>$null
    if ($LASTEXITCODE -ne 0) { throw "Missing required Python package: $Pkg" }
}
$FreeGB = [math]::Round((Get-PSDrive -Name ($PWD.Drive.Name)).Free / 1GB, 2)
```

> **Q&A Reference Log (Chapter 5)**
> * **Q:** Why use `Import-PowerShellDataFile` on a `.psd1` file instead of dot-sourcing a `.ps1` config file?
> * **A:** `Import-PowerShellDataFile` parses static data structures (hashtables, arrays, strings, numbers) without executing arbitrary commands, preventing accidental script execution.

---

## Chapter 6: Windows Task Scheduler & Lunar Lucky-Imaging Batch Prep (`PS-11` – `PS-12`)

### 6.1 Unattended Scheduled Tasks (`PS-11`)
`New-ScheduledTaskAction`, `New-ScheduledTaskTrigger`, `Register-ScheduledTask`, and `Start-ScheduledTask` register background Windows tasks using `-NoProfile -ExecutionPolicy Bypass` and `-WorkingDirectory "F:\rdl"`. Checking `Get-ScheduledTaskInfo` confirms `LastTaskResult = 0`.

### 6.2 Lunar Lucky-Imaging Frame Sorter & Siril CLI Generator (`PS-12`)
`scripts/Invoke-LunarBatchPrep.ps1` groups raw lunar captures (`.MP4`, `.MOV`, `.SER`, `.AVI`, `.FIT`, `.PNG`, `.JPG`) via `Group-Object`, organizes them into typed session folders (`MP4_Videos`, `FITS_Frames`, `SER_Videos`), exports `lunar_session_manifest.csv`, and writes a headless **Siril CLI (`.ssf`)** script (`convert`, `register -2pass`, `stack -filter-fwhm=25%`).

| Capture Setup | File Format | Pre-Processing / Stacking Workflow |
| :--- | :--- | :--- |
| **Binoculars / Telescope + Smartphone** | `.MP4` / `.MOV` / `.PNG` | Reduce exposure (low ISO, fast shutter); extract sharp frames via PIPP/FFmpeg -> Siril |
| **Telescope + Planetary Camera** | `.SER` / `.AVI` | Direct quality sorting (`-KeepPercent 25`) and stacking in Siril (`siril-cli.exe -s`) |
| **Smart Telescope (Unistellar / Seestar)** | `.FIT` / `.TIFF` | Automated subfolder organization and FITS sequence registration |

> **Q&A Reference Log (Chapter 6)**
> * **Q:** Do lunar captures need to sit inside `F:\rdl\scripts` alongside `Invoke-LunarBatchPrep.ps1`?
> * **A:** No—keep the script in your Git repository (`F:\rdl\scripts`) and pass any external capture folder path to `-CaptureDir` (using `-CopyOnly` to keep untouched originals).

---

## Chapter 7: Master Study Tracker Audit & Complete Run Log (`RUN-011` – `RUN-022`)

### 7.1 PowerShell Curriculum Completion Summary (`PS-01` – `PS-12`)

| Module ID | Topic / Deliverable | Script / Implementation | Logged Hrs | Status |
| :--- | :--- | :--- | :---: | :---: |
| **PS-01** | Terminal Navigation & Policy | `$PROFILE` `roman` shortcut & `RemoteSigned` | 1.0 | Completed |
| **PS-02** | Object Pipeline & Sweeps | `foreach ($S in @(100,150,200))` + `Measure-Command` | 1.5 | Completed |
| **PS-03** | Typed `param()` Blocks & Archiving | `scripts/Invoke-RomanSweep.ps1` | 1.5 | Completed |
| **PS-04** | Error Handling & Transcripts | `try/catch/finally` + `Start-Transcript` | 1.5 | Completed |
| **PS-05** | 3-Stage Chaining & JSON/CSV | `scripts/Invoke-RomanFullPipeline.ps1` | 1.5 | Completed |
| **PS-06** | Reusable Modules (`.psm1`) | `scripts/RomanAstroTools.psm1` | 1.5 | Completed |
| **PS-07** | Regex Log Extraction | `Select-String` + `(?<Param>...)` `$Matches` | 1.5 | Completed |
| **PS-08** | Verified E2E Health Gate | `scripts/Invoke-RomanVerifiedRun.ps1` | 1.5 | Completed |
| **PS-09** | Parallel Background Jobs | `Start-Job` / `Wait-Job` / `Receive-Job` | 1.5 | Completed |
| **PS-10** | `.psd1` Config & Pre-Flight | `roman_config.psd1` & `Test-RomanEnvironment.ps1` | 1.5 | Completed |
| **PS-11** | Windows Task Scheduler | `Register-ScheduledTask` (`LastTaskResult = 0`) | 1.5 | Completed |
| **PS-12** | Lunar Sorting & Siril CLI | `scripts/Invoke-LunarBatchPrep.ps1` | 1.5 | Completed |

### 7.2 Practice Runs Log (`RUN-011` through `RUN-022`)

| Run ID | Date | Module | Script / Command Executed | Runtime (s) | Outcome | Key Verified Metrics |
| :--- | :--- | :---: | :--- | :---: | :---: | :--- |
| **RUN-011** | 2026-12-11 | `PS-01` | `$PROFILE` (`Get-ExecutionPolicy -List`) | 2.0 | Pass | `CurrentUser=RemoteSigned`; `roman` quick-launch active |
| **RUN-012** | 2026-12-11 | `PS-02` | `roman_pixel_pipeline2.py` (`100/150/200`) | 747.6 | Pass | 100px: 10 src; 150px: 24 src; 200px: 47 src |
| **RUN-013** | 2026-12-12 | `PS-03` | `scripts/Invoke-RomanSweep.ps1` | 413.06 | Pass | Archived per-size outputs + `sweep_summary.csv` |
| **RUN-014** | 2026-12-12 | `PS-04` | `scripts/Invoke-RomanSweep.ps1` (error test) | 1.5 | Pass | Caught missing script; saved CSV & transcript |
| **RUN-015** | 2026-12-12 | `PS-05` | `scripts/Invoke-RomanFullPipeline.ps1` | 422.44 | Pass | 47 total & 7 Gaia-unseen rows; JSON manifest saved |
| **RUN-016** | 2026-12-16 | `PS-06` | `scripts/RomanAstroTools.psm1` | 1.0 | Pass | Exported `Invoke-RomanStep` & `Get-RomanCatalogSummary` |
| **RUN-017** | 2026-12-16 | `PS-07` | `Select-String` log & parameter scan | 1.0 | Pass | Scanned `.log` transcripts & extracted `$Matches` |
| **RUN-018** | 2026-12-16 | `PS-08` | `scripts/Invoke-RomanVerifiedRun.ps1` | 751.15 | Pass | `HEALTH CHECK: PASS` across all 3 stages & logs |
| **RUN-019** | 2026-12-16 | `PS-09` | `Start-Job` / `Wait-Job` / `Receive-Job` | 2.0 | Pass | 3 concurrent worker PIDs finished in ~2s vs 6s |
| **RUN-020** | 2026-12-16 | `PS-10` | `scripts/Test-RomanEnvironment.ps1` | 2.5 | Pass | Verified `roman-env`, 5 packages & free drive space |
| **RUN-021** | 2026-12-16 | `PS-11` | `Register-ScheduledTask` (`PreFlightCheck`) | 4.0 | Pass | `LastTaskResult = 0`; wrote `scheduled_preflight.log` |
| **RUN-022** | 2026-12-16 | `PS-12` | `scripts/Invoke-LunarBatchPrep.ps1` | 1.2 | Pass | Sorted FITS/SER/MP4 captures; generated `.ssf` & CSV |
