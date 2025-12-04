# Presentations — FinanceTools

This folder contains slide-source files (Markdown) for team demos. They are written in a format compatible with Pandoc slide conversion (PowerPoint).

Requirements

- Pandoc (https://pandoc.org) to convert Markdown to PPTX
- Optional: a PowerPoint viewer or Office to open the resulting .pptx files

Convert all slides to PPTX (PowerShell):

```powershell
cd docs\presentations
.\generate_ppts.ps1
```

Each `.md` file begins with a Title block and uses `---` to separate slides.
