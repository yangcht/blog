import yaml

from common import wp_date
from run import comment_items, page_url, post_url, run, term_dir

P = "wqUL6GBl_"
SQL = rf"""
INSERT INTO `{P}posts` (`ID`, `post_author`, `post_date`, `post_date_gmt`, `post_content`, `post_title`, `post_excerpt`, `post_status`, `post_name`, `post_modified`, `post_modified_gmt`, `post_parent`, `post_type`) VALUES
(1,1,'2011-01-01 02:00:00','2010-12-31 23:00:00','Hello\r\n\r\n$$x^2$$','Hi &amp; bye','','publish','%e4%bd%a0%e5%a5%bd','2011-01-02 00:00:00','2011-01-01 21:00:00',0,'post'),
(2,1,'2014-04-17 10:00:00','2014-04-17 08:00:00','secret thoughts','Draft one','','draft','','2014-04-17 10:00:00','2014-04-17 08:00:00',0,'post'),
(3,1,'2012-01-01 00:00:00','2012-01-01 00:00:00','About text','About Me','','publish','about-2','2012-01-01 00:00:00','2012-01-01 00:00:00',0,'page'),
(4,1,'2012-01-01 00:00:00','2012-01-01 00:00:00','[wp_sitemap_page only="post"]','Blog Archive','','publish','%e6%b5%8f%e8%a7%88%e5%ad%98%e6%a1%a3-archive-2','2012-01-01 00:00:00','2012-01-01 00:00:00',0,'page'),
(5,1,'2012-01-01 00:00:00','2012-01-01 00:00:00','x','Rev','','inherit','1-revision-v1','2012-01-01 00:00:00','2012-01-01 00:00:00',1,'revision');
INSERT INTO `{P}comments` (`comment_ID`, `comment_post_ID`, `comment_author`, `comment_author_email`, `comment_author_url`, `comment_author_IP`, `comment_date`, `comment_date_gmt`, `comment_content`, `comment_karma`, `comment_approved`, `comment_agent`, `comment_type`, `comment_parent`, `user_id`) VALUES
(10,1,'Reader','reader@example.com','http://spam.example','203.0.113.9','2011-01-03 10:00:00','2011-01-03 07:00:00','Nice post',0,'1','Mozilla/5.0','',0,0),
(11,1,'starwave','owner@example.com','','198.51.100.1','2011-01-03 11:00:00','2011-01-03 08:00:00','Thanks!',0,'1','Mozilla/5.0','',10,1),
(12,1,'Bot','bot@example.com','','192.0.2.1','2011-01-04 10:00:00','2011-01-04 07:00:00','buy now',0,'spam','x','',0,0);
INSERT INTO `{P}terms` (`term_id`, `name`, `slug`, `term_group`) VALUES (7,'Astronomy','%e6%9c%aa%e5%88%86%e7%b1%bb',0),(8,'Submm/mm','submmmm',0),(9,'E&amp;F','ef',0);
INSERT INTO `{P}term_taxonomy` (`term_taxonomy_id`, `term_id`, `taxonomy`, `description`, `parent`, `count`) VALUES (70,7,'category','',0,1),(80,8,'post_tag','',0,1),(90,9,'post_tag','',0,1);
INSERT INTO `{P}term_relationships` (`object_id`, `term_taxonomy_id`, `term_order`) VALUES (1,70,0),(1,80,0),(1,90,0);
INSERT INTO `{P}ngg_gallery` (`gid`, `path`) VALUES (99,'x');
INSERT INTO `{P}ngg_pictures` (`pid`, `galleryid`) VALUES (1,99);
"""


def test_post_url_uses_local_date():
    post = {"ID": "5", "post_date": "2011-01-01 02:00:00", "post_name": "hello"}
    assert post_url(post) == "/2011/01/hello/"


def test_page_url_decodes_chinese():
    pages = {
        "1": {"ID": "1", "post_name": "%e7%9b%b8%e5%86%8c-photos", "post_parent": "0"},
        "2": {"ID": "2", "post_name": "%e5%9c%a8%e4%b8%9c%e4%ba%ac-tokyo", "post_parent": "1"},
    }
    assert page_url(pages["2"], pages) == "/相册-photos/在东京-tokyo/"


def test_date_offset():
    assert wp_date("2011-01-01 02:00:00", "2010-12-31 23:00:00") == "2011-01-01T02:00:00+03:00"
    assert wp_date("2011-01-01 02:00:00", "0000-00-00 00:00:00") == "2011-01-01T02:00:00"


def test_term_dir_matches_hugo_urlize():
    assert term_dir("Astronomy") == "astronomy"
    assert term_dir("E&F") == "ef"
    assert term_dir("Large Scale") == "large-scale"
    assert term_dir("诗歌") == "诗歌"


def test_comment_privacy():
    from wpdump import rows

    items = comment_items(list(rows(SQL, P + "comments")))
    assert list(items) == ["1"]
    first, reply = items["1"]
    assert set(first) == {"id", "parent", "author", "date", "owner", "content"}
    assert first["author"] == "Reader" and first["owner"] is False
    assert reply["parent"] == 10 and reply["owner"] is True
    dumped = yaml.safe_dump(items, allow_unicode=True)
    for secret in ("example.com", "203.0.113.9", "Mozilla", "spam.example", "buy now"):
        assert secret not in dumped


def test_run_writes_site_and_keeps_drafts_out(tmp_path):
    site, drafts, work = tmp_path / "site", tmp_path / "drafts", tmp_path / "work"
    (work / "uploads/2012/05").mkdir(parents=True)
    (work / "uploads/2012/05/a.txt").write_text("hi")

    report = run(SQL, work, site, drafts)

    post = (site / "content/posts/2011-01-你好.md").read_text()
    fm = yaml.safe_load(post.split("---")[1])
    assert fm["title"] == "Hi & bye"
    assert fm["slug"] == "你好"
    assert fm["url"] == "/2011/01/你好/"
    assert fm["date"] == "2011-01-01T02:00:00+03:00"
    assert fm["wp_id"] == 1 and fm["math"] is True
    assert fm["categories"] == ["Astronomy"] and fm["tags"] == ["E&F", "Submm／mm"]
    assert "$$\nx^2\n$$" in post
    assert yaml.safe_load((site / "content/categories/astronomy/_index.md").read_text().split("---")[1]) == {
        "title": "Astronomy", "slug": "未分类"}
    archive = yaml.safe_load((site / "content/浏览存档-archive-2.md").read_text().split("---")[1])
    assert archive["layout"] == "archive"
    assert (site / "data/comments/1.yaml").exists()
    assert (site / "static/wp-content/uploads/2012/05/a.txt").read_text() == "hi"
    assert not any("secret" in p.read_text() for p in (site / "content").rglob("*.md"))
    assert "secret thoughts" in next(drafts.glob("*.md")).read_text()
    old = (site / "tools/import/old-urls.txt").read_text().split()
    assert "/2011/01/你好/" in old and "/about-2/" in old and "/category/未分类/" in old
    assert report["posts"] == 1 and report["pages"] == 2 and report["comments"] == 2 and report["drafts"] == 1
