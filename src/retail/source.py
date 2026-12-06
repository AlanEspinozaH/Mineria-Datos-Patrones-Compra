import json
import os
import shutil
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile

from openpyxl import load_workbook

from .project import ROOT, digest, settings


def verify(path, spec):
    if digest(path) != spec["sha256"]:
        raise ValueError("SHA-256 distinto al original fijado en config/experiment.toml")
    book = load_workbook(path, read_only=True)
    try:
        sheet = book[spec["sheet"]]
        if list(next(sheet.values)) != spec["columns"] or sheet.max_row != spec["rows"] + 1:
            raise ValueError("Estructura del libro inesperada")
    finally:
        book.close()


def acquire(archive=None, raw=None):
    spec = settings()["dataset"]
    raw = raw or ROOT / "data/raw"
    raw.mkdir(parents=True, exist_ok=True)
    target = raw / spec["member"]
    with tempfile.TemporaryDirectory(dir=raw) as work:
        temp = Path(work)
        archive_hash = None
        method = "verified_existing"
        if not target.exists():
            if archive is None:
                archive = temp / "source.zip"
                with urlopen(spec["url"], timeout=90) as source, archive.open("wb") as out:
                    shutil.copyfileobj(source, out)
                method = "official_download"
            else:
                method = "provided_zip"
            archive_hash = digest(archive)
            candidate = temp / spec["member"]
            with ZipFile(archive) as bundle, bundle.open(spec["member"]) as src:
                with candidate.open("wb") as out:
                    shutil.copyfileobj(src, out)
            verify(candidate, spec)
            try:
                os.link(candidate, target)
            except FileExistsError:
                pass
        verify(target, spec)
        receipt = dict(method=method, verified_utc=datetime.now(timezone.utc).isoformat(),
                       doi=spec["doi"], source_url=spec["url"], member=spec["member"],
                       sha256=digest(target), zip_sha256=archive_hash, bytes=target.stat().st_size)
        candidate = temp / "source.json"
        candidate.write_text(json.dumps(receipt, indent=2), encoding="utf-8")
        try:
            os.link(candidate, raw / "source.json")
        except FileExistsError:
            pass
    return target
