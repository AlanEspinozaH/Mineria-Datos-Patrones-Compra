import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from retail.source import acquire

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Descargar o verificar el libro original de UCI")
    parser.add_argument("--archive", type=Path, help="ZIP de UCI ya descargado")
    print(acquire(parser.parse_args().archive))
