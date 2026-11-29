# Preprint Artifacts

- **`PAPER.pdf`**: Compiled publication-ready preprint PDF (built directly from `PAPER.typ` via `build_pdf.py`).
- **`PAPER.md`**: Full Markdown manuscript with embedded 300-DPI PNG figures (readable directly on GitHub).
- **`main.tex`**: Optional arXiv-ready LaTeX source referencing the vector PDF figures in `figures/`.
- **`generate_figures.py`**: Reproducible figure pipeline reading 100% of data directly from the 9 frozen `analysis.json` files (zero hardcoded results).
- **`figures/`**: All 7 publication-grade figures in both vector `.pdf` and 300-DPI `.png` formats.

## Rebuilding Figures & PDF

```bash
.venv/bin/python paper/generate_figures.py
.venv/bin/python paper/build_pdf.py
```
