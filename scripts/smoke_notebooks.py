"""Comprobar celdas en procesos aislados; --jupyter prueba además el transporte de kernel."""
import argparse
import os
from pathlib import Path
import subprocess
import sys

import nbformat
from nbclient import NotebookClient

root = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument("--jupyter", action="store_true", help="Ejecutar mediante kernel Jupyter")
args = parser.parse_args()
os.environ["RETAIL_MODE"] = "synthetic"
for path in sorted((root / "notebooks").glob("*.ipynb")):
    notebook = nbformat.read(path, as_version=4)
    nbformat.validate(notebook)
    if args.jupyter:
        NotebookClient(notebook, kernel_name="python3", timeout=120,
                       resources={"metadata": {"path": str(root)}}).execute()
    else:
        cells = [c.source for c in notebook.cells if c.cell_type == "code"]
        subprocess.run([sys.executable, "-"], input="\n\n".join(cells),
                       text=True, cwd=root, check=True, encoding="utf-8")
    print("OK", path.name, flush=True)
