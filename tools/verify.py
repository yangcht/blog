"""Check a built site (and the repository) before it goes live.

Usage:
  python tools/verify.py --public public --base /blog/ --old-urls tools/import/old-urls.txt --repo .
Exit code 1 if anything is wrong.
"""
from __future__ import annotations

import argparse
import posixpath
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

from bs4 import BeautifulSoup

EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}")
IPV4 = re.compile(r"(?<!://)\b(?:\d{1,3}\.){3}\d{1,3}\b")  # an IP inside a URL is a link, not a visitor
SKIP_SCHEMES = ("http:", "https:", "ftp:", "mailto:", "data:", "javascript:", "tel:")


def _target(public: Path, path: str) -> bool:
    p = public / unquote(path).lstrip("/")
    return (p / "index.html").is_file() if path.endswith("/") or p.is_dir() else p.is_file()


def missing_old_urls(public: Path, urls: list[str]) -> list[str]:
    return [u for u in urls if not (public / unquote(u).strip("/") / "index.html").is_file()]


def broken_links(public: Path, base: str) -> list[tuple[str, str]]:
    bad = set()
    for html in public.rglob("*.html"):
        rel = html.relative_to(public).as_posix()
        page_dir = "/" + posixpath.dirname(rel)
        soup = BeautifulSoup(html.read_text(encoding="utf-8"), "html.parser")
        for tag in soup.find_all(["a", "img", "link", "script", "source"]):
            for attr in ("href", "src"):
                url = tag.get(attr)
                if not url or url.startswith(("#", "//")) or url.lower().startswith(SKIP_SCHEMES):
                    continue
                path = urlsplit(url).path
                if not path:
                    continue
                if path.startswith(base):
                    site_path = "/" + path[len(base):]
                elif path.startswith("/"):
                    bad.add((rel, url))
                    continue
                else:
                    site_path = posixpath.normpath(posixpath.join(page_dir, path)) + ("/" if path.endswith("/") else "")
                if not _target(public, site_path):
                    bad.add((rel, url))
    return sorted(bad)


def privacy_findings(repo: Path, allowed_emails: set[str]) -> list[str]:
    found = []
    for p in repo.rglob("*"):
        rel = p.relative_to(repo).as_posix()
        if rel.startswith((".git/", "public/", "resources/", ".superpowers/")):
            continue
        if p.is_symlink():
            found.append(f"symlink {rel}")
            continue
        if p.suffix.lower() in (".php", ".phtml", ".php5"):
            found.append(f"PHP file {rel}")
        if p.is_file() and rel.startswith(("content/", "data/")) and p.suffix in (".md", ".yaml", ".yml"):
            text = p.read_text(encoding="utf-8")
            for email in sorted(set(EMAIL.findall(text)) - allowed_emails):
                found.append(f"email {email} in {rel}")
            if rel.startswith("data/") and IPV4.search(text):
                found.append(f"IPv4 address in {rel}")
    return sorted(found)


def counts(public: Path, albums_dir: str = "相册-photos") -> dict[str, int]:
    posts = [p for p in public.glob("*/*/*/index.html")
             if re.fullmatch(r"\d{4}/\d{2}/[^/]+/index\.html", p.relative_to(public).as_posix())]
    album_pages = list((public / albums_dir).glob("*/index.html"))
    photos = sum(len(BeautifulSoup(p.read_text(encoding="utf-8"), "html.parser").select(".album-grid .photo"))
                 for p in album_pages)
    comments = 0
    for p in public.rglob("index.html"):
        if "/page/" in p.as_posix():
            continue
        comments += len(BeautifulSoup(p.read_text(encoding="utf-8"), "html.parser").select("li.comment"))
    return {"posts": len(posts), "albums": len(album_pages), "photos": photos, "comments": comments}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--public", type=Path, required=True)
    ap.add_argument("--base", default="/")
    ap.add_argument("--old-urls", type=Path, required=True)
    ap.add_argument("--repo", type=Path, default=Path("."))
    ap.add_argument("--allow-email", action="append", default=[])
    ap.add_argument("--expect", default="posts=143,albums=13,photos=160,comments=267")
    args = ap.parse_args()

    problems = []
    urls = args.old_urls.read_text(encoding="utf-8").split()
    missing = missing_old_urls(args.public, urls)
    problems += [f"old URL missing: {u}" for u in missing]
    problems += [f"broken link in {f}: {u}" for f, u in broken_links(args.public, args.base)]
    problems += privacy_findings(args.repo, set(args.allow_email))
    got = counts(args.public)
    for item in args.expect.split(","):
        key, value = item.split("=")
        if got[key] != int(value):
            problems.append(f"count {key}: expected {value}, got {got[key]}")

    print(f"old URLs checked: {len(urls)}, missing: {len(missing)}")
    print("counts:", got)
    for p in problems:
        print("PROBLEM", p)
    print("OK" if not problems else f"{len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
