"""Build the real site under a sub-path and check what readers get.

Run: ~/personal_blog/.venv/bin/python -m pytest -q tools/site_tests
"""
import re
import subprocess
from pathlib import Path
from urllib.parse import unquote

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


def test_home_features_link_to_existing_albums_and_posts(built):
    home = page(built, "/")
    assert home.select_one(".masthead h1").get_text() == "Rhapsody of the Universe"
    assert not home.select(".masthead img")
    albums = {a["href"] for a in page(built, "相册-photos").select(".album-card-link")}
    featured = {a["href"] for a in home.select(".album-card-link")}
    assert len(featured) == 3 and featured <= albums
    assert len(home.select(".album-card-link img")) == 3
    for thumb in home.select(".post-thumb"):
        assert thumb["href"] == thumb.find_parent("article").select_one("h2 a")["href"]
    older = page(built, "page/2")
    assert not older.select(".masthead, .album-card")
    assert older.select_one(".post-summary")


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


def test_archive_links_to_each_year(built):
    archive = page(built, "浏览存档-archive-2")
    links = archive.select("#years a")
    assert links
    assert [a["href"] for a in links] == ["#" + s["id"] for s in archive.select(".archive-year")]
    for link in links:
        assert link["href"] == "#year-" + link.get_text(strip=True)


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


# ── Albums (Task 7) ──────────────────────────────────────────────

def test_albums_index_shows_all_albums(built):
    soup = page(built, "相册-photos")
    cards = soup.select(".album-card")
    assert len(cards) == 13
    for card in cards:
        img = card.select_one("img")
        assert unquote(img["src"]).startswith(BASE + "相册-photos/") and img.get("alt")
        assert img.get("width") and img.get("height")
        assert card.select_one(".album-card-title").get_text(strip=True)
        assert re.search(r"\d+ 张照片", card.get_text())
    assert cards[0].select_one(".album-card-title").get_text(strip=True) == "在东京 @Tokyo"
    assert "160" in soup.select_one(".page-header").get_text()


def test_album_page_grid_and_captions(built):
    soup = page(built, "相册-photos/paris")
    items = soup.select(".album-grid .photo")
    assert len(items) == 40
    link = items[0].select_one("a.photo-link")
    assert unquote(link["href"]).startswith(BASE + "相册-photos/paris/") and link["href"].endswith(".jpg")
    img = link.select_one("img")
    assert img["loading"] == "eager" and img["width"] and img["height"]
    assert items[10].select_one("img")["loading"] == "lazy"
    assert img["src"].endswith(".webp")
    captions = [f.get_text(strip=True) for f in soup.select(".album-grid .photo figcaption")]
    assert len(captions) == 40 and all(captions)
    assert link["data-caption"] == captions[0]
    assert any("lightbox" in (s.get("src") or "") for s in soup.find_all("script"))


def test_album_without_captions_has_no_empty_captions(built):
    soup = page(built, "相册-photos/在冰岛-iceland")
    assert len(soup.select(".album-grid .photo")) == 21
    assert soup.select(".album-grid figcaption") == []


def test_every_album_photo_is_shown(built):
    out, _ = built
    total = sum(len(page(built, f"相册-photos/{d.name}").select(".album-grid .photo"))
                for d in (SITE / "content/相册-photos").iterdir() if d.is_dir())
    assert total == 160


def test_lightbox_only_on_albums(built):
    soup = page(built, "about-2")
    assert not any("lightbox" in (s.get("src") or "") for s in soup.find_all("script"))
