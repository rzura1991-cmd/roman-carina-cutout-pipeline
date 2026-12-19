# Production AASTeX v7.0.1, BibTeX, PowerShell, CI/CD & Zenodo Line-by-Line Walkthrough

**Target Manuscript:** `gum31_roman_aas.tex` & `references.bib`  
**Author ORCID:** `0009-0007-8806-8710`  
**Zenodo DOI:** `10.5281/zenodo.25319472`

---

## 1. Production AASTeX v7.0.1 (`gum31_roman_aas.tex`)

### Document Class & Preamble Setup
* `\documentclass[twocolumn]{aastex701}` — Initializes the official **AASTeX v7.0.1** journal class in two-column publication mode. Automatically loads `natbib`, `graphicx`, `amsmath`, and `hyperref`.
* `\usepackage{amssymb}` & `\usepackage{listings}` — Adds extended math symbols and syntax-highlighted code blocks for the Appendix.
* `\newcommand{\um}{\,\mu\mathrm{m}}` — Shorthand macro typesetting a thin space plus upright micrometers.
* `\lstset{...}` — Configures monospace `\scriptsize` font, `breaklines=true`, single gray border, and syntax coloring so long commands wrap cleanly inside narrow columns.
* `\shorttitle{...}` & `\shortauthors{Zura}` — Sets alternating running page headers (short title on even pages, surname on odd pages).

### Title Block, Release Badges, ORCID Author & Abstract
* `\reportnum{Release v1.0.1}` & `\reportnum{DOI: 10.5281/zenodo.25319472}` — Stacks flush-right metadata badges at the top-right of page 1 above the title.
* `\author[0009-0007-8806-8710]{Raul Zura}` — Renders the clickable green ORCID icon beside the author's name.
* `\email{pipeline@example.org}` — Mandatory in **AASTeX v7.0.1**; must appear immediately after `\author` (unlike v6.3.1).
* `\affiliation{...}` — Formats institutional and GitHub archive lines (`aastex701` builds the title header automatically without `\maketitle`).
* `\begin{abstract}...\end{abstract}` & `\keywords{...}` — Typesets the single-column abstract and registers Unified Astronomy Thesaurus (UAT) terms with numeric IDs separated by `---`.

### Sections, Equations, Figures & Two-Column Tables
* `\section{...} \label{sec:intro}` — Creates numbered sections with cross-reference anchors (`Section~\ref{sec:intro}`).
* `\ion{H}{2}` & `\citep[WFI;][]{Spergel2015,Akeson2019}` — Formats ionized hydrogen with small-caps Roman numerals and prepends contextual text inside parenthetical citations.
* `\begin{equation}...\end{equation}` — Numbered AB-magnitude equation (`m_AB = -2.5 log10(F_nu / 1 Jy) + 8.90`).
* `\begin{figure*}[t]` & `\IfFileExists{...}{...}{...}` — Full-width two-column figure with a fallback placeholder box if PNG assets are absent.
* `\begin{table*}[t]` + `\begin{tabular}{ccccccrrl}` — Standard two-column table using `\hline\hline` and `\nodata` (avoids `aastex701`'s strict `deluxetable*` alignment quirks).
* `\begin{acknowledgments}`, `\facilities{...}`, `\software{...}` — Dedicated AAS funding/archive environment (plural spelling required in v7.0.1) and NASA ADS facility/package indexing macros.
* `\bibliography{references}` & `\bibliographystyle{aasjournalv7}` — Connects to `references.bib` and formats citations via `aasjournalv7.bst`.

---

## 2. NASA ADS BibTeX (`references.bib`)

* `@ARTICLE{Key, ...}` & `@MISC{Key, ...}` — Entry types (`@MISC` is standard for versioned Zenodo software releases like Photutils).
* `{Surname}, Initials.` & `and others` — Protects multi-word surnames and triggers *et al.* truncation in `aasjournalv7.bst`.
* `{{Gaia Collaboration}}` — Double curly braces prevent BibTeX from splitting group names into "Collaboration, G.".
* `title = "{...}"` — Preserves uppercase acronyms (`WFIRST-AFTA`, `Gaia`, `GLIMPSE`, `WISE`, `Astropy`).
* `journal = {\aap}` / `\apj` / `\aj` / `\pasp` — Official AAS journal abbreviation macros defined by `aastex701`.
* `doi = {10.1051/...}` & `adsurl = {...}` — Bare DOI string (rendered via `\dodoi{...}`) and 19-character NASA ADS Bibcode.

---

## 3. PowerShell Build & `-EmbedBbl` arXiv Packager (`build_aas_paper.ps1`)

* `param([string]$TexFile, [switch]$EmbedBbl, [switch]$CleanAux)` — Declares CLI switches (`-EmbedBbl` triggers standalone arXiv bundling).
* `Invoke-NativeSafe` — Temporarily sets `$ErrorActionPreference = "Continue"` around native executables (`kpsewhich`, `pdflatex`, `bibtex`) so MiKTeX `stderr` notices do not abort the script when `$LASTEXITCODE -eq 0`.
* **4-Pass Compilation:** `pdflatex` (Pass 1) → `bibtex` (Pass 2) → `pdflatex` (Pass 3) → `pdflatex` (Pass 4).
* `[regex]::Replace(..., [MatchEvaluator]{...})` — Inlines `.bbl` safely without interpreting `$` in math/DOIs as regex backreferences, writes UTF-8 **without BOM** (`UTF8Encoding($false)`), and zips `*_arxiv.tex` + `sample_outputs/*.png` into `*_arxiv_bundle.zip`.

---

## 4. GitHub Actions CI/CD (`.github/workflows/build-latex.yml` & `.github/release.yml`)

* `on: push: branches: [ main ] tags: [ 'v*' ]` — Verifies PDF builds on `main` pushes and publishes full releases on `v*` tags.
* `permissions: contents: write` — Grants `GITHUB_TOKEN` permission to create releases and attach binary assets.
* `post_compile` inside `xu-cheng/latex-action@v3` — Runs `bibtex "$BASE"` and copies `${BASE}.bbl` to `${BASE}.bbl.saved` inside the TeX container before `latexmk` cleanup deletes auxiliary files.
* `softprops/action-gh-release@v2` (`generate_release_notes: true`) — Uses `.github/release.yml` category labels to generate release notes and attaches `gum31_roman_aas.pdf` and `gum31_roman_aas_arxiv_bundle.zip`.

---

## 5. Zenodo DOI & ORCID Schema Rules (`CITATION.cff` & `.zenodo.json`)

| File | ORCID Format Rule | Key Metadata Purpose |
| :--- | :--- | :--- |
| **`gum31_roman_aas.tex`** | `\author[0009-0007-8806-8710]{Raul Zura}` | Renders green ORCID badge in the compiled PDF |
| **`CITATION.cff`** | `orcid: "https://orcid.org"` | Powers GitHub "Cite this repository" & Zenodo author/DOI (`10.5281/zenodo.25319472`) |
| **`.zenodo.json`** | `"orcid": "0009-0007-8806-8710"` *(16-digit ID only)* | Supplies Zenodo keywords, `upload_type: "software"`, and related identifiers |