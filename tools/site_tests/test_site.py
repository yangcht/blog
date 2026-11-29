"""Build the real site under a sub-path and check what readers get.

Run: ~/personal_blog/.venv/bin/python -m pytest -q tools/site_tests
"""
import re
import subprocess
from pathlib import Path

import pytest
import yaml
from bs4 import BeautifulSoup

SITE = Path(__file__).resolve().parents[2]
BASE = "/blog/"


@pytest.fixture(scope="session")
def built(tmp_path_factory):
    out = tmp_path_factory.mktemp("public")
    proc = subprocess.run(
        ["hugo", "--gc", "--minify", "--quiet", "-s", str(SITE), "-d", str(out),
         "--baseURL", "https://example.org" + BASE, "--cacheDir", str(SITE.parent / ".hugo-cache")],
        capture_output=True, text=True)
    return out, proc


def page(built, path):
    out, _ = built
    return BeautifulSoup((out / path.strip("/") / "index.html").read_text(encoding="utf-8"), "html.parser")


def front_matter(path):
    return yaml.safe_load(path.read_text(encoding="utf-8").split("---")[1])


def test_build_is_clean(built):
    _, proc = built
    assert proc.returncode == 0, proc.stderr
    assert "WARN" not in proc.stdout + proc.stderr
    assert "ERROR" not in proc.stdout + proc.stderr


def test_home_lists_four_newest_posts(built):
    posts = sorted((front_matter(p) for p in (SITE / "content/posts").glob("*.md")),
                   key=lambda fm: fm["date"], reverse=True)
    soup = page(built, "/")
    titles = [a.get_text(strip=True) for a in soup.select("article.post-summary h2 a")]
    assert titles == [fm["title"] for fm in posts[:4]]
    assert soup.select_one("nav.pagination a[rel=next]")


def test_old_urls_exist(built):
    for path in ("2012/05/the-frourier-transform-of-a-sinc-function", "2014/03/寻找时间旅行者",
                 "about-2", "留言薄-your-message", "category/未分类", "tag/cold-dust"):
        assert page(built, path).select_one("main"), path


def test_math_page_loads_mathjax(built):
    soup = page(built, "2012/05/the-frourier-transform-of-a-sinc-function")
    assert any("mathjax" in (s.get("src") or "") for s in soup.find_all("script"))
    blocks = [d.get_text() for d in soup.select(".math-display")]
    assert any(b.strip().startswith("\\begin{equation}\\label{eq:1}") for b in blocks)
    assert any("\\(\\omega < 1\\)" in s.get_text() for s in soup.select(".math-inline"))
    plain = page(built, "about-2")
    assert not any("mathjax" in (s.get("src") or "") for s in plain.find_all("script"))


def test_code_is_highlighted(built):
    out, _ = built
    soups = (BeautifulSoup(p.read_text(encoding="utf-8"), "html.parser") for p in out.rglob("index.html"))
    code = next(c for soup in soups for c in soup.select("code.language-bash"))
    assert "chroma" in code.find_parent("pre")["class"]


def test_comments_threaded_and_private(built):
    soup = page(built, "留言薄-your-message")
    assert len(soup.select(".comment")) == 28
    assert soup.select(".comment .comment")
    text = soup.get_text()
    assert not re.search(r"[\w.+-]+@[\w-]+\.[\w.]+", text)
    assert "Comments are closed" in text


def test_internal_links_carry_base_path(built):
    out, _ = built
    bad = []
    for f in out.rglob("*.html"):
        soup = BeautifulSoup(f.read_text(encoding="utf-8"), "html.parser")
        for tag in soup.find_all(["a", "img", "link", "script", "source"]):
            for attr in ("href", "src"):
                v = tag.get(attr)
                if v and v.startswith("/") and not v.startswith("//") and not v.startswith(BASE):
                    bad.append((str(f.relative_to(out)), v))
    assert bad == []
    img = page(built, "2014/03/寻找时间旅行者").select_one('img[src*="wp-content/uploads/2014/03"]')
    assert img["src"].startswith(BASE + "wp-content/")


def test_category_page_keeps_old_address(built):
    soup = page(built, "category/未分类")
    assert "Astronomy" in soup.select_one("h1").get_text()
    assert len(soup.select("main li a")) == 52


def test_archive_lists_every_post(built):
    soup = page(built, "浏览存档-archive-2")
    assert len(soup.select("main .archive li a")) == 143


def test_menu_has_albums_and_old_entries(built):
    nav = page(built, "/").select_one("nav#site-menu")
    labels = [a.get_text(strip=True) for a in nav.select("a")]
    for label in ("Home", "推", "About", "Albums", "脸", "Archive", "Categories", "Comments", "Search", "RSS"):
        assert label in labels
    assert len(nav.select(".submenu a")) == 13


def test_rss_has_only_posts(built):
    out, _ = built
    rss = (out / "index.xml").read_text(encoding="utf-8")
    links = re.findall(r"<link>([^<]+)</link>", rss)[1:]
    assert links and all(re.search(r"/blog/\d{4}/\d{2}/", l) for l in links)
