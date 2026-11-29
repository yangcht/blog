"""One-time, re-runnable import: WordPress dump + extracted files → Hugo site.

Usage: python -I run.py --work ~/personal_blog/work --site ~/personal_blog/site \
                        --drafts ~/personal_blog/drafts
"""
from __future__ import annotations

import argparse
import collections
import html as htmllib
import re
import shutil
import sys
import unicodedata
from pathlib import Path
from urllib.parse import unquote

import yaml

# Run with `python -I`; this folder holds only our own modules, never backup data.
sys.path.insert(0, str(Path(__file__).resolve().parent))

from albums import GALLERY_REF, build_albums  # noqa: E402
from common import decode_slug, wp_date, write_page
from wphtml import clean_comment, has_math, to_markdown
from wpdump import rows

P = "wqUL6GBl_"


def post_url(post: dict) -> str:
    slug = decode_slug(post["post_name"]) or post["ID"]
    return f"/{post['post_date'][:4]}/{post['post_date'][5:7]}/{slug}/"


def page_url(page: dict, pages_by_id: dict) -> str:
    parts, cur = [], page
    while cur is not None:
        parts.append(decode_slug(cur["post_name"]) or cur["ID"])
        cur = pages_by_id.get(cur["post_parent"]) if cur["post_parent"] not in ("0", None) else None
    return "/" + "/".join(reversed(parts)) + "/"


def term_name(name: str) -> str:
    # "/" would become a path separator in Hugo term URLs; the full-width slash looks the same.
    return htmllib.unescape(name).replace("/", "／").strip()


def term_dir(name: str) -> str:
    """Mimic Hugo's urlize for term keys (letters, digits, marks, ._~-#+@% kept; spaces → '-')."""
    out: list[str] = []
    for ch in name.strip():
        if ch.isspace():
            if not out or out[-1] != "-":
                out.append("-")
        elif unicodedata.category(ch)[0] in "LNM" or ch in "._~-#+@%":
            out.append(ch)
    return "".join(out).lower()


def comment_items(comments: list[dict]) -> dict[str, list[dict]]:
    """Approved comments per post id, with nothing private: no email, IP, agent or URL."""
    out: dict[str, list[dict]] = collections.defaultdict(list)
    for c in sorted(comments, key=lambda c: (c["comment_date"], int(c["comment_ID"]))):
        if c["comment_approved"] != "1" or (c["comment_type"] or "comment") != "comment":
            continue
        out[c["comment_post_ID"]].append({
            "id": int(c["comment_ID"]),
            "parent": int(c["comment_parent"] or 0),
            "author": htmllib.unescape(c["comment_author"] or "").strip() or "Anonymous",
            "date": wp_date(c["comment_date"], c["comment_date_gmt"]),
            "owner": (c["user_id"] or "0") != "0",
            "content": clean_comment(c["comment_content"] or ""),
        })
    return dict(out)


def post_terms(sql: str) -> dict[str, dict[str, list[tuple[str, str]]]]:
    terms = {t["term_id"]: t for t in rows(sql, P + "terms")}
    tax = {t["term_taxonomy_id"]: t for t in rows(sql, P + "term_taxonomy")}
    out: dict = collections.defaultdict(lambda: {"category": [], "post_tag": []})
    for rel in rows(sql, P + "term_relationships"):
        tt = tax.get(rel["term_taxonomy_id"])
        if tt and tt["taxonomy"] in ("category", "post_tag"):
            t = terms[tt["term_id"]]
            out[rel["object_id"]][tt["taxonomy"]].append((term_name(t["name"]), decode_slug(t["slug"])))
    return out


def _dates(item: dict) -> dict:
    return {
        "date": wp_date(item["post_date"], item.get("post_date_gmt")),
        "lastmod": wp_date(item["post_modified"], item.get("post_modified_gmt")),
    }


def _clean_previous(site: Path, drafts: Path) -> None:
    for sub in ("content/posts", "content/categories", "content/tags", "data/comments", "static/wp-content"):
        shutil.rmtree(site / sub, ignore_errors=True)
    for f in (site / "content").glob("*.md") if (site / "content").exists() else []:
        if "\nwp_id:" in f.read_text(encoding="utf-8"):
            f.unlink()
    for f in drafts.glob("*.md") if drafts.exists() else []:
        f.unlink()


def run(sql: str, work: Path, site: Path, drafts: Path) -> dict:
    warnings: list[str] = []
    _clean_previous(site, drafts)
    everything = list(rows(sql, P + "posts"))
    published = [p for p in everything if p["post_status"] == "publish" and p["post_type"] in ("post", "page")]
    pages = {p["ID"]: p for p in published if p["post_type"] == "page"}
    album_ids = {i for i, p in pages.items() if GALLERY_REF.search(p["post_content"] or "")}
    album_section_ids = {pages[i]["post_parent"] for i in album_ids}

    albums = build_albums(sql, work, site, warnings)
    terms = post_terms(sql)
    comments = comment_items(list(rows(sql, P + "comments")))
    old_urls: set[str] = set()
    report = collections.Counter()
    used_terms: dict[str, dict[str, str]] = {"category": {}, "post_tag": {}}
    written_ids: set[str] = set()

    def body_of(item: dict) -> str:
        md, warns = to_markdown(item["post_content"] or "", albums)
        warnings.extend(f"{item['post_title']!r}: {w}" for w in warns)
        return md

    for post in (p for p in published if p["post_type"] == "post"):
        slug = decode_slug(post["post_name"]) or post["ID"]
        # `url` freezes the old WordPress address, so editing the date later never moves the post.
        fm = {"title": htmllib.unescape(post["post_title"]).strip(), **_dates(post), "slug": slug,
              "url": post_url(post)}
        for tax, key in (("category", "categories"), ("post_tag", "tags")):
            names = sorted({name for name, _ in terms.get(post["ID"], {}).get(tax, [])})
            for name, tslug in terms.get(post["ID"], {}).get(tax, []):
                used_terms[tax][name] = tslug
            if names:
                fm[key] = names
        if (post.get("post_excerpt") or "").strip():
            fm["summary"] = htmllib.unescape(post["post_excerpt"]).strip()
        fm["wp_id"] = int(post["ID"])
        if has_math(post["post_content"] or ""):
            fm["math"] = True
        name = f"{post['post_date'][:4]}-{post['post_date'][5:7]}-{slug}.md"
        target = site / "content/posts" / name
        if target.exists():
            target = target.with_name(f"{target.stem}-{post['ID']}.md")
        write_page(target, fm, body_of(post))
        old_urls.add(post_url(post))
        written_ids.add(post["ID"])
        report["posts"] += 1

    for page in pages.values():
        if page["ID"] in album_ids or page["ID"] in album_section_ids:
            continue
        if page["post_parent"] not in ("0", None):
            warnings.append(f"page {page['post_title']!r} has a parent; written at top level")
        content = page["post_content"] or ""
        fm = {"title": htmllib.unescape(page["post_title"]).strip(), **_dates(page), "wp_id": int(page["ID"])}
        body = ""
        if "[wp_sitemap_page" in content:
            fm["layout"] = "archive"
        elif re.search(r"\[categories[\s\]]", content):
            fm["layout"] = "categories"
        else:
            body = body_of(page)
        write_page(site / "content" / f"{decode_slug(page['post_name'])}.md", fm, body)
        old_urls.add(page_url(page, pages))
        written_ids.add(page["ID"])
        report["pages"] += 1

    for i in album_ids | album_section_ids:
        old_urls.add(page_url(pages[i], pages))
        written_ids.add(i)
    report["albums"] = len(albums)

    for tax, section, prefix in (("category", "categories", "category"), ("post_tag", "tags", "tag")):
        for name, tslug in sorted(used_terms[tax].items()):
            write_page(site / "content" / section / term_dir(name) / "_index.md", {"title": name, "slug": tslug})
            old_urls.add(f"/{prefix}/{tslug}/")
            report[section] += 1

    for post_id, items in sorted(comments.items(), key=lambda kv: int(kv[0])):
        if post_id not in written_ids:
            continue
        path = site / "data/comments" / f"{post_id}.yaml"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(yaml.safe_dump(items, allow_unicode=True, sort_keys=False, width=10_000), encoding="utf-8")
        report["comments"] += len(items)

    drafts.mkdir(parents=True, exist_ok=True)
    for d in (p for p in everything if p["post_type"] == "post" and p["post_status"] in ("draft", "pending")):
        slug = decode_slug(d["post_name"]) or d["ID"]
        fm = {"title": htmllib.unescape(d["post_title"]).strip(), **_dates(d), "status": d["post_status"]}
        write_page(drafts / f"{d['post_date'][:10]}-{slug}.md", fm, body_of(d))
        report["drafts"] += 1

    if (work / "uploads").exists():
        shutil.copytree(work / "uploads", site / "static/wp-content/uploads")
        report["uploads"] = sum(1 for f in (site / "static/wp-content/uploads").rglob("*") if f.is_file())
    for md in (site / "content").rglob("*.md"):
        text = md.read_text(encoding="utf-8")
        for ref in re.findall(r"/wp-content/uploads/[^\s)\"'<>]+", text):
            if not (site / "static" / unquote(ref).lstrip("/")).exists():
                warnings.append(f"{md.relative_to(site)}: missing upload {ref}")
        for ref in re.findall(r"!\[[^\]]*\]\((https?://[^)\s]+)", text):
            warnings.append(f"{md.relative_to(site)}: external image {ref}")

    urls_file = site / "tools/import/old-urls.txt"
    urls_file.parent.mkdir(parents=True, exist_ok=True)
    urls_file.write_text("\n".join(sorted(old_urls)) + "\n", encoding="utf-8")
    report = dict(report)
    report["warnings"] = warnings
    return report


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", type=Path, required=True)
    ap.add_argument("--site", type=Path, required=True)
    ap.add_argument("--drafts", type=Path, required=True)
    args = ap.parse_args()
    sql = (args.work / "db.sql").read_text(encoding="utf-8", errors="surrogateescape")
    report = run(sql, args.work, args.site, args.drafts)
    lines = [f"{k}: {v}" for k, v in report.items() if k != "warnings"]
    lines += [f"WARNING {w}" for w in report["warnings"]]
    (args.work / "import-report.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
