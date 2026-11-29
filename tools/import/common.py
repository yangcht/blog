"""Helpers shared by the import scripts."""
from __future__ import annotations

from datetime import datetime
from pathlib import Path
from urllib.parse import unquote

import yaml


def decode_slug(post_name: str) -> str:
    """WordPress stores non-ASCII slugs percent-encoded; Hugo wants the text."""
    return unquote(post_name or "").strip()


def wp_date(local: str, gmt: str | None) -> str:
    """'2011-01-01 02:00:00' + GMT '2010-12-31 23:00:00' → '2011-01-01T02:00:00+03:00'."""
    t_local = datetime.strptime(local, "%Y-%m-%d %H:%M:%S")
    if not gmt or gmt.startswith("0000"):
        return t_local.strftime("%Y-%m-%dT%H:%M:%S")
    minutes = round((t_local - datetime.strptime(gmt, "%Y-%m-%d %H:%M:%S")).total_seconds() / 60)
    sign = "+" if minutes >= 0 else "-"
    hh, mm = divmod(abs(minutes), 60)
    return f"{t_local:%Y-%m-%dT%H:%M:%S}{sign}{hh:02d}:{mm:02d}"


def write_page(path: Path, front_matter: dict, body: str = "") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fm = yaml.safe_dump(front_matter, allow_unicode=True, sort_keys=False, width=10_000)
    path.write_text(f"---\n{fm}---\n" + (f"\n{body.strip()}\n" if body.strip() else ""), encoding="utf-8")
