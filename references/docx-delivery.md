# Optional Built-in Standard Formatted Word (`.docx`) Delivery Guide

Load triggers: Step 0 Q5 is `2) Add Built-in Standard Formatted Word (.docx)`. Load ONLY in Step 5 after Step 3/4 text revision and freeze (never load or invoke `.docx` scripts when Step 0 Q5 is `1) Markdown / text only`).

Goal: convert the frozen `<original-name>.reviewed.md` deliverable into a clean, print-ready formal `<original-name>.reviewed.docx` using built-in standard typography — **without red official-letterhead mastheads, red seals, or archive colophons (`无红头、无印章、无版记`)** — backed by automated XML structural verification (`scripts/audit_docx.py`) and visual page inspection when viewer tools exist.

## 1. Execution Ordering & Honesty Contract

1. **Freeze prose BEFORE formatting**: complete Step 1–4 revision and blind review strictly on the Markdown text first. Never feed unreviewed drafts straight into `.docx` formatting, because blind review tests standalone prose comprehension rather than page layout.
2. **Preserve both artifacts**: save `<original-name>.reviewed.md` alongside `<original-name>.reviewed.docx` so future edits keep a diffable plain-text source of truth.
3. **Never install packages silently**: run preflight (`export_docx.py --check-env`) before attempting export. If required third-party packages (`python-docx`, `lxml`) are absent from the active Python interpreter and no ready virtual environment is available, ask permission or show the install command instead of mutating global system Python unasked; if unavailable, deliver `<original-name>.reviewed.md` cleanly and mark `.docx` export as blocked by environment dependencies in the Step 5 checklist.

## 2. Built-in Typography Profiles (No Red Masthead)

`scripts/export_docx.py` automatically selects a typography profile from the document language (`--profile auto`), or accepts `--profile zh-standard` / `--profile en-standard`:

1. **`zh-standard` (CJK Formal Plain-Body Specification — GB/T 9704-2012 Body Subset)**:
   - **Page & Printable Area**: A4 (`210 mm × 297 mm`), margins `top 37 mm / left 28 mm / bottom 35 mm / right 26 mm` (printable width `156 mm` = `8844 dxa`), header `15 mm`, footer `25 mm`.
   - **Title (`#`)**: `方正小标宋简体` + `Times New Roman`, `22pt` (二号), bold, black `#000000`, centered, `6pt` before / `28pt` after, `keepNext`.
   - **Body Prose**: `仿宋` + `Times New Roman`, `16pt` (三号), black `#000000`, `2-char` (`32pt`) first-line XML indent (leading manual spaces stripped), `28pt` line spacing (`atLeast` whenever inline OMML math appears so tall fractions/subscripts never clip), justified.
   - **Headings (`##` / `###` / `####`)**: `黑体` `16pt` (`##`) / `楷体` `16pt` (`###`) / `仿宋` bold `16pt` (`####`), `keepNext` + `keepLines` so no heading orphans at page bottoms.
   - **Tables & Captions**: centered (`tbl_ind=0`), `tblLayout="fixed"`, exact `8844 dxa` proportional column widths (`#F2F2F2` gray header + `黑体` bold `10.5pt`, data rows `#FFFFFF` + `仿宋` `10.5pt` or `9pt` for dense `>=6`-column tables, `tblHeader` row-0 repeat, `cantSplit` on every row, crisp `#000000` outer/inner rules); table title `表 X-Y` centered above with `keepNext`.
   - **Math, Code, Callouts, Figures & Footer**: hybrid math (simple scalars/units/ranges/Greek inequalities -> crisp native runs with Unicode + real superscript/subscript; complex expressions/display equations -> Cambria Math native OMML `<m:oMath>` / `<m:oMathPara>` when `latex2mathml` + `mathml2omml.xsl` exist, otherwise clean Unicode fallback); code/Mermaid blocks monospace with subtle `#F7F8FA` fill; callouts/bridges left-bordered slate blockquotes; embedded figures centered, `keepNext` before caption, bounded `<= 154 mm` wide × `<= 188 mm` tall; centered footer `— {PAGE} —` in `宋体` `14pt`. Zero red horizontal rules, agency red headers, seals, or archive back-matter.
2. **`en-standard` (English Academic & Engineering Formal Layout)**:
   - A4 (`210 mm × 297 mm`), balanced `25.4 mm` (`1 in`, `1440 dxa`) margins (printable width `159.2 mm` = `9026 dxa`), `Times New Roman` `18pt` centered bold title, `12pt` justified/left prose at `18pt` (`1.5×`) line spacing with `6pt` paragraph spacing and `0` first-line indent, proportional fixed `9026 dxa` formal black tables, centered `Times New Roman` `10.5pt` `— {PAGE} —` footer.

## 3. Step-by-Step Preflight, Export & Dual Audit Workflow

Run commands from the directory holding `scripts/` (or point explicitly to the installed skill's `scripts/` directory):

1. **Preflight Environment Check (Read-Only)**:
   ```bash
   python3 scripts/export_docx.py --check-env
   ```
   Verify whether the active Python environment provides `docx` (`python-docx`) and `lxml` (required for export), `latex2mathml` + `mathml2omml.xsl` (required for native OMML equations; passes `DOCX_MATHML_XSL` or `--xsl <path>` if stored outside default Microsoft Office paths, or degrades cleanly to Unicode fallback), `PIL` (`Pillow` for aspect-ratio height clamping on images), and visual preview binaries (`soffice` + `pdftoppm`, or macOS `qlmanage`). If a dedicated project venv holds those packages, invoke that Python binary directly.

2. **Export + Automated XML Audit + Visual Preview**:
   ```bash
   python3 scripts/export_docx.py \
     -i "<dir>/<name>.reviewed.md" \
     -o "<dir>/<name>.reviewed.docx" \
     --preview-dir "<tmp_or_preview_dir>"
   ```
   Optional flags:
   - `--toc`: inserts a Word Table of Contents field block immediately below `# Title`.
   - `--profile zh-standard|en-standard`: overrides automatic language profile selection.
   - `--no-omml`: forces clean Unicode/superscript/subscript math instead of Word `<m:oMath>`.

   `export_docx.py` automatically runs `scripts/audit_docx.py --strict-margins` right after saving and returns non-zero exit status if XML invariants fail (margins, empty `<m:oMath>`, exact spacing on `<m:oMath>`, heading/figure/caption `keepNext`, `2+` consecutive blank spacer lines, manual space indents, `tblLayout="fixed"`, table widths, `tblHeader`/`cantSplit`, raw LaTeX leaks, caption ordering, or missing `PAGE` footer). Note that `scripts/audit_docx.py` uses pure Python stdlib and can also audit any existing `.docx` standalone with zero external dependencies.

3. **Honest Visual Inspection**:
   - **Full multi-page visual inspection (`libreoffice` + `pdftoppm`)**: open and inspect all rendered page PNGs for clipped tables, awkward orphan wraps, math overflow, or broken figure proportions; fix and re-export on any defect.
   - **First-page thumbnail only (`qlmanage -t` on macOS without LibreOffice)**: inspect the rendered first-page PNG for cover title alignment, margins, body font/indent rhythm, and first-page table borders. **Always state honestly in the Step 5 checklist that `qlmanage` verifies Page 1 static layout only and omits Word `<m:oMath>` XML equations, dynamic `PAGE` numbers, and Page 2+ pagination**, leaving multi-page visual layout and OMML display to final check in Microsoft Word / LibreOffice / WPS.
   - Clean up temporary preview directories (`--preview-dir`) before final handoff unless the user asked to retain preview images.
