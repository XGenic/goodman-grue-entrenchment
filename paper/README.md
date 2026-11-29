# Preprint Artifacts

- **`PAPER.typ`**: Typst source of the manuscript and the single source of truth for its text.
- **`PAPER.pdf`**: Compiled preprint, built from `PAPER.typ` by `build_pdf.py`. The build uses only fonts embedded in Typst (Libertinus Serif, DejaVu Sans Mono), so it renders identically on any machine.
- **`PAPER.md`**: Markdown version for reading on GitHub (300-DPI PNG figures), generated from `PAPER.typ` by `sync_md_tex.py`.
- **`main.tex`**: arXiv-ready LaTeX version (vector PDF figures), generated from `PAPER.typ` by `sync_md_tex.py`.
- **`compute_cell_cis.py`** → **`cell_cis.json`**: Recomputes 95% CIs for every plotted cell from the raw response archives. It replays each study offline on a temporary copy of the repository, confirms the replay reproduces every `analysis.json` byte for byte, checks each recomputed cell rate against it, and writes domain-bootstrap (two-ticket cells) or Wilson (binary cells) intervals, plus the Appendix A sensitivity check for bootstrap intervals that collapse to a point at 0% or 100%.
- **`generate_figures.py`**: Figure pipeline. Every plotted value is read from the frozen `analysis.json` files and every error bar from `cell_cis.json` (no hardcoded results). Figures are drawn at their printed width, so the font sizes in the script are the sizes readers see.
- **`figures/`**: The 7 figures as vector `.pdf` (used by `PAPER.typ` and `main.tex`) and 300-DPI `.png` (used by `PAPER.md`). File numbers match figure numbers in the paper.

## Rebuilding

```bash
pip install typst matplotlib numpy
python paper/compute_cell_cis.py   # cell_cis.json (about 15 s; reads the archives, never writes them)
python paper/generate_figures.py   # figures/*.pdf and figures/*.png
python paper/build_pdf.py          # PAPER.pdf
python paper/sync_md_tex.py        # PAPER.md and main.tex, after any edit to PAPER.typ
```
