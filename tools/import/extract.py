"""Extract only what the blog needs from the cPanel backup, nothing else.

The old site was compromised in 2015, so this never uses ``extractall``,
never follows links and only writes regular files whose path matches an
allow-list and whose bytes really are an image, a PDF or plain text.

Usage: python -I extract.py <backup.tar.gz> <work-dir>
"""
from __future__ import annotations

import collections
import io
import re
import shutil
import sys
import tarfile
from pathlib import Path

from PIL import Image

WP = "eagle/homedir/public_html/wp-content"
SQL_MEMBER = "eagle/mysql/eagle_wpeagle.sql"
UPLOAD_RE = re.compile(rf"^{WP}/uploads/(\d{{4}})/(\d{{2}})/([^/]+)$")
GALLERY_RE = re.compile(rf"^{WP}/gallery/([^/]+)/([^/]+)$")
IMAGE_EXT = {"jpg", "jpeg", "png", "gif", "webp"}
UPLOAD_EXT = IMAGE_EXT | {"pdf", "txt", "asc"}
GALLERY_EXT = {"jpg", "jpeg", "png"}


def _ext(name: str) -> str:
    return name.rsplit(".", 1)[-1].lower() if "." in name else ""


def _content_ok(ext: str, data: bytes) -> bool:
    if ext in IMAGE_EXT:
        try:
            with Image.open(io.BytesIO(data)) as im:
                im.verify()
            return True
        except Exception:
            return False
    if ext == "pdf":
        return data.startswith(b"%PDF-")
    if ext == "asc":
        return data.lstrip().startswith(b"-----BEGIN PGP PUBLIC KEY BLOCK-----")
    if ext == "txt":
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError:
            return False
        return "<?php" not in text and "<script" not in text.lower()
    return False


def _destination(name: str) -> tuple[str, str] | None:
    """Return (kind, relative destination) for an allow-listed path, else None."""
    if name == SQL_MEMBER:
        return "sql", "db.sql"
    m = UPLOAD_RE.match(name)
    if m and _ext(m.group(3)) in UPLOAD_EXT:
        return "uploads", f"uploads/{m.group(1)}/{m.group(2)}/{m.group(3)}"
    m = GALLERY_RE.match(name)
    if m and _ext(m.group(2)) in GALLERY_EXT:
        return "gallery", f"gallery/{m.group(1)}/{m.group(2)}"
    return None


def extract(tarball: Path, work: Path) -> dict:
    counts: dict = {"sql": 0, "uploads": 0, "gallery": 0, "skipped": collections.Counter()}
    work.mkdir(parents=True, exist_ok=True)
    with tarfile.open(tarball, "r:gz") as tar:
        for member in tar:
            if member.isdir():
                continue
            if not member.isreg():
                counts["skipped"]["not-regular-file"] += 1
                continue
            dest = _destination(member.name)
            if dest is None:
                counts["skipped"]["not-allow-listed"] += 1
                continue
            kind, rel = dest
            fh = tar.extractfile(member)
            data = fh.read() if fh else b""
            if kind != "sql" and not _content_ok(_ext(rel), data):
                counts["skipped"]["content-check-failed"] += 1
                continue
            out = work / rel
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_bytes(data)
            counts[kind] += 1
    counts["skipped"] = dict(counts["skipped"])
    return counts


if __name__ == "__main__":
    tarball, work = Path(sys.argv[1]), Path(sys.argv[2])
    for sub in ("uploads", "gallery"):
        shutil.rmtree(work / sub, ignore_errors=True)
    print(extract(tarball, work))
