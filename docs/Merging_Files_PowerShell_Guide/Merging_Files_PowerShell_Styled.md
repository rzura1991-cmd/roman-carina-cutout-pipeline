<div align="center">

# 🔀 Merging Markdown Files in PowerShell
### *Clean Concatenation, Spacing Control, Dividers & UTF-8 Encoding Reference*

[![PowerShell](https://img.shields.io/badge/PowerShell-5.1_%7C_7%2B-5391FE?logo=powershell&logoColor=white)](https://learn.microsoft.com/powershell/)
[![Format](https://img.shields.io/badge/Format-Markdown_(.md)-000000?logo=markdown&logoColor=white)](https://docs.github.com/get-started/writing-on-github)
[![Encoding](https://img.shields.io/badge/Encoding-UTF--8-2EA44F)](#4-enforce-utf-8-encoding-prevents-character-corruption)

</div>

---

## 📋 Quick Reference Summary

| Goal | PowerShell One-Liner | When to Use |
| :--- | :--- | :--- |
| **Basic Merge** | `Get-Content file1.md, file2.md, file3.md \| Set-Content combined.md` | Files already end with blank lines and use standard ASCII text. |
| **Preserve Blank Lines** | `(Get-Content file1.md, file2.md, file3.md -Raw) -join "\`r\`n\`r\`n" \| Set-Content combined.md` | Prevents headings or lists from colliding across file boundaries. |
| **Add Horizontal Dividers** | `(Get-Content file1.md, file2.md, file3.md -Raw) -join "\`r\`n\`r\`n---\`r\`n\`r\`n" \| Set-Content combined.md` | Visually separates chapters, notes, or exported chat sessions. |
| **Safe UTF-8 Output** | `Get-Content file1.md, file2.md, file3.md -Encoding UTF8 \| Set-Content combined.md -Encoding UTF8` | Essential on **Windows PowerShell 5.1** to preserve emojis, math symbols, and accents. |

---

## 🛠️ Step-by-Step PowerShell Recipes

### 1. Standard Concatenation
Pipe **`Get-Content`** directly into **`Set-Content`** to combine multiple Markdown files in exact order:

```powershell
Get-Content file1.md, file2.md, file3.md | Set-Content combined.md
```

---

### 2. Preserve Spacing Between Files
> [!NOTE]
> If a file does not end with an empty newline, the last line of `file1.md` will touch the first line of `file2.md`—which can break Markdown `# Headings`, tables, or bullet lists.

Use `-Raw` with `-join` to guarantee a clean blank line between every merged file:

```powershell
(Get-Content file1.md, file2.md, file3.md -Raw) -join "`r`n`r`n" | Set-Content combined.md
```

---

### 3. Insert Horizontal Rules (`---`) Between Sections
Separate each source file with a horizontal divider (`---`) surrounded by blank lines:

```powershell
(Get-Content file1.md, file2.md, file3.md -Raw) -join "`r`n`r`n---`r`n`r`n" | Set-Content combined.md
```

---

### 4. Enforce UTF-8 Encoding *(Prevents Character Corruption)*
> [!IMPORTANT]
> On **Windows PowerShell 5.1**, `Set-Content` defaults to ANSI / Windows-1252 encoding, which corrupts special characters, accented letters, mathematical symbols, and emojis. Always pass `-Encoding UTF8` on both cmdlets:

```powershell
Get-Content file1.md, file2.md, file3.md -Encoding UTF8 | Set-Content combined.md -Encoding UTF8
```

---

### 5. All-in-One Production Command *(Spacing + Dividers + UTF-8)*
Combine `-Raw`, blank-line dividers, and explicit UTF-8 encoding in a single command—ideal for merging exported notebook sessions:

```powershell
(Get-Content session_1.md, session_2.md, session_3.md -Raw -Encoding UTF8) -join "`r`n`r`n---`r`n`r`n" |
    Set-Content combined_sessions.md -Encoding UTF8
```

---

## 🔗 Reference Links & Further Reading

* [Microsoft Learn — `Merge-MarkdownHelp` (`platyPS`)](https://learn.microsoft.com/en-us/powershell/module/platyps/merge-markdownhelp) — Official PowerShell cmdlet for merging Markdown help files with YAML metadata.
* [Reddit `r/PKMS` — Merging `.md` Documents with PowerShell](https://www.reddit.com/r/PKMS/) — Community discussion on wildcard concatenation (`Get-Content *.md | Set-Content combined.md`).
* [YouTube — Concatenate Files Using PowerShell](https://www.youtube.com/) — Video walkthrough on joining text and CSV files via `Get-Content`.
