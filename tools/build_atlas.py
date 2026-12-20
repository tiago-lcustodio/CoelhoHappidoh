"""Exportação artística opcional: requer Inkscape apenas na máquina de criação."""
from pathlib import Path
import subprocess
import shutil

root = Path(__file__).resolve().parents[1]
inkscape = shutil.which("inkscape")
if not inkscape:
    raise SystemExit("Instale o Inkscape para exportar o SVG. O jogo usa o PNG já incluído.")
subprocess.run([inkscape, str(root/"art/atlas.svg"),
                "--export-type=png", f"--export-filename={root/'art/atlas.png'}",
                "--export-area-page", "--export-dpi=96"], check=True)
