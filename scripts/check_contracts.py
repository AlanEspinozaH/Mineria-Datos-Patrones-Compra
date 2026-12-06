import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from retail.contracts import validate_bundle
from retail.project import ROOT

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["synthetic", "uci"], default="synthetic")
    mode = parser.parse_args().mode
    folder = ROOT / ("data/processed" if mode == "uci" else "tests/fixtures/synthetic")
    print(f"{mode}: {validate_bundle(folder)} canastas verificadas")
