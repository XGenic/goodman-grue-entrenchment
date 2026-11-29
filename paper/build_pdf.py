"""Build paper/PAPER.pdf from paper/PAPER.typ using Typst."""

from pathlib import Path
import typst

HERE = Path(__file__).resolve().parent
typst.compile(str(HERE / "PAPER.typ"), output=str(HERE / "PAPER.pdf"))
print(f"Built {HERE / 'PAPER.pdf'} ({(HERE / 'PAPER.pdf').stat().st_size:,} bytes)")
