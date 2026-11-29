# Preprint Artifacts

- **`PAPER.typ`**: Typst source of the manuscript and the single source of truth for its text.
- **`PAPER.pdf`**: Compiled preprint, built from `PAPER.typ` by `build_pdf.py`. The build uses only fonts embedded in Typst (Libertinus Serif, DejaVu Sans Mono), so it renders identically on any machine.
- **`PAPER.md`**: Markdown version for reading on GitHub (300-DPI PNG figures), generated from `PAPER.typ` by `sync_md_tex.py`.
- **`main.tex`**: arXiv-ready LaTeX version (vector PDF figures), generated from `PAPER.typ` by `sync_md_tex.py`.
- **`generate_figures.py`**: Figure pipeline. Every plotted value is read from the frozen `analysis.json` files (no hardcoded results). Figures are drawn at their printed width, so the font sizes in the script are the sizes readers see.
- **`figures/`**: The 7 figures as vector `.pdf` (used by `PAPER.typ` and `main.tex`) and 300-DPI `.png` (used by `PAPER.md`). File numbers match figure numbers in the paper.

## Rebuilding

```bash
pip install typst matplotlib numpy
python paper/generate_figures.py   # figures/*.pdf and figures/*.png
python paper/build_pdf.py          # PAPER.pdf
python paper/sync_md_tex.py        # PAPER.md and main.tex, after any edit to PAPER.typ
```
