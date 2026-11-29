import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from verify import broken_links, missing_old_urls, privacy_findings  # noqa: E402


def _write(root, rel, text=""):
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def test_missing_old_urls(tmp_path):
    _write(tmp_path, "2012/05/x/index.html")
    _write(tmp_path, "相册-photos/在冰岛-iceland/index.html")
    urls = ["/2012/05/x/", "/相册-photos/在冰岛-iceland/", "/gone/"]
    assert missing_old_urls(tmp_path, urls) == ["/gone/"]


def test_broken_links_resolve_against_base_path(tmp_path):
    _write(tmp_path, "a/index.html",
           '<a href="/blog/b/">ok</a> <img src="/blog/%E5%9B%BE.png"> <a href="/blog/missing/">bad</a>'
           ' <a href="https://example.org/x">external</a> <a href="ftp://ftp.example.org/f.tar.gz">ftp</a> <a href="#top">anchor</a> <a href="../b/?q=1#c">rel</a>')
    _write(tmp_path, "b/index.html")
    _write(tmp_path, "图.png")
    assert broken_links(tmp_path, "/blog/") == [("a/index.html", "/blog/missing/")]


def test_privacy_findings(tmp_path):
    _write(tmp_path, "content/posts/a.md", "write to me: owner@example.com")
    _write(tmp_path, "data/comments/1.yaml", "author: x\ncontent: from 203.0.113.9\n")
    _write(tmp_path, "data/comments/2.yaml", "content: see http://198.51.100.7/astrowiki/IRAF\n")
    _write(tmp_path, "static/evil.php", "<?php")
    (tmp_path / "static/link.jpg").symlink_to("/etc/passwd")
    found = privacy_findings(tmp_path, allowed_emails={"owner@example.com"})
    assert found == ["IPv4 address in data/comments/1.yaml", "PHP file static/evil.php", "symlink static/link.jpg"]
