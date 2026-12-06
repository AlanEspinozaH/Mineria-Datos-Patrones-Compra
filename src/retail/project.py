import hashlib
import json
import platform
import subprocess
import sys
import tomllib
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / "config" / "experiment.toml"


def settings():
    with CONFIG.open("rb") as stream:
        return tomllib.load(stream)


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def record_run(stage, mode, inputs):
    """Registrar entradas efectivas antes de generar tablas o figuras."""
    if mode not in {"synthetic", "uci"}:
        raise ValueError("Origen de datos desconocido")
    git = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT,
                         capture_output=True, text=True)
    run = ROOT / "results" / mode / uuid4().hex
    record = dict(stage=stage, origin=mode, utc=datetime.now(timezone.utc).isoformat(),
                  python=sys.version, platform=platform.platform(), config=settings(),
                  config_sha256=digest(CONFIG), commit=git.stdout.strip() or None,
                  inputs={str(p.relative_to(ROOT)): digest(p) for p in inputs})
    versions = subprocess.check_output([sys.executable, "-m", "pip", "freeze"], text=True)
    run.mkdir(parents=True)
    (run / "environment.txt").write_text(versions, encoding="utf-8")
    (run / "manifest.json").write_text(json.dumps(record, indent=2), encoding="utf-8")
    return run
