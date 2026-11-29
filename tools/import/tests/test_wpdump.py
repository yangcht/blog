from wpdump import columns, rows

DUMP = r"""
CREATE TABLE `wp_posts` (
  `ID` bigint(20) unsigned NOT NULL AUTO_INCREMENT,
  `post_title` text NOT NULL,
  `post_parent` bigint(20) DEFAULT NULL,
  PRIMARY KEY (`ID`),
  KEY `post_parent` (`post_parent`)
) ENGINE=InnoDB;
INSERT INTO `wp_posts` (`ID`, `post_title`, `post_parent`) VALUES (1,'a\r\nb\'c\\d\0',NULL),(2,'x),(y;',7);
INSERT INTO `wp_posts` (`ID`, `post_title`, `post_parent`) VALUES (3,'第三 \"quoted\" \Z',0);
CREATE TABLE `wp_postsmeta` (`x` int);
INSERT INTO `wp_postsmeta` VALUES (99);
"""


def test_columns_from_create_table():
    assert columns(DUMP, "wp_posts") == ["ID", "post_title", "post_parent"]


def test_escapes():
    first = next(rows(DUMP, "wp_posts"))
    assert first["post_title"] == "a\r\nb'c\\d\x00"


def test_null_and_numbers():
    first = next(rows(DUMP, "wp_posts"))
    assert first["ID"] == "1"
    assert first["post_parent"] is None


def test_value_containing_paren_comma_semicolon():
    second = list(rows(DUMP, "wp_posts"))[1]
    assert second == {"ID": "2", "post_title": "x),(y;", "post_parent": "7"}


def test_multiple_inserts():
    all_rows = list(rows(DUMP, "wp_posts"))
    assert [r["ID"] for r in all_rows] == ["1", "2", "3"]
    assert all_rows[2]["post_title"] == '第三 "quoted" \x1a'


def test_table_name_is_exact():
    assert list(rows(DUMP, "wp_postsmeta")) == [{"x": "99"}]
