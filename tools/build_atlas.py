"""Exportação artística opcional: requer Inkscape apenas na máquina de criação."""
from pathlib import Path
import subprocess
import shutil

root = Path(__file__).resolve().parents[1]
inkscape = shutil.which("inkscape")
if not inkscape:
    raise SystemExit("Instale o Inkscape para exportar o SVG. O jogo usa o PNG já incluído.")
for stem in ("atlas", "aurenval", "oleakia", "vigia"):
    subprocess.run([inkscape, str(root/f"art/{stem}.svg"),
                    "--export-type=png", f"--export-filename={root/f'art/{stem}.png'}",
                    "--export-area-page", "--export-dpi=96"], check=True)
