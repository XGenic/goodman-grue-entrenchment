# Preprint Artifacts

- **`preprint.md`**: Full Markdown manuscript with embedded 300-DPI PNG figures (directly readable on GitHub).
- **`main.tex`**: arXiv-ready LaTeX manuscript referencing the vector PDF figures in `figures/`.
- **`generate_figures.py`**: Reproducible figure-generation script reading 100% of numbers directly from the 8 frozen `analysis.json` files (zero hardcoded results).
- **`figures/`**: All 6 publication-grade figures in both vector `.pdf` and 300-DPI `.png` formats.

## Regenerating Figures & Compiling PDF

```bash
# 1. Regenerate all 6 figures from frozen analysis.json files
.venv/bin/python paper/generate_figures.py

# 2. Compile LaTeX preprint (requires TeX Live / Overleaf / arXiv)
cd paper && pdflatex main.tex && pdflatex main.tex
```
