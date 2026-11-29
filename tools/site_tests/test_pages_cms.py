"""The Pages CMS config must match how this Hugo site stores content."""
from pathlib import Path

import yaml

SITE = Path(__file__).resolve().parents[2]


def cfg():
    return yaml.safe_load((SITE / ".pages.yml").read_text(encoding="utf-8"))


def collection(name):
    return next(c for c in cfg()["content"] if c["name"] == name)


def fields(c):
    return {f["name"]: f for f in c["fields"]}


def test_unknown_front_matter_is_kept():
    # wp_id (comments), url (old address), cover/photos (albums) are not in every form.
    assert cfg()["settings"]["content"]["merge"] is True


def test_media_goes_to_static_images():
    media = cfg()["media"]
    assert media == {"input": "static/images", "output": "/images"}
    assert (SITE / "static/images").is_dir()


def test_every_collection_path_exists():
    for c in cfg()["content"]:
        assert (SITE / c["path"]).is_dir(), c["path"]


def test_post_dates_include_seconds_for_hugo():
    date = fields(collection("posts"))["date"]
    assert date["type"] == "date" and date["options"]["time"] is True
    assert date["options"]["format"] == "yyyy-MM-dd'T'HH:mm:ss"


def test_new_post_filenames_do_not_depend_on_title():
    assert "{primary}" not in collection("posts")["filename"]
    assert collection("posts")["filename"].endswith(".md")


def test_post_fields_are_hugo_front_matter():
    names = set(fields(collection("posts")))
    assert names == {"title", "date", "slug", "draft", "categories", "tags", "summary", "math", "body"}


def test_math_and_shortcodes_are_preserved_in_the_editor():
    for name in ("posts", "pages"):
        preserve = fields(collection(name))["body"]["options"]["preserve"]
        starts = {p["start"] for p in preserve}
        assert {"$$", "$", "{{<", "{{%"} <= starts


def test_albums_and_pages_cannot_be_created_or_deleted():
    for name in ("albums", "pages"):
        assert collection(name)["operations"] is False


def test_album_photo_files_are_read_only():
    photos = fields(collection("albums"))["photos"]
    sub = {f["name"]: f for f in photos["fields"]}
    assert sub["file"].get("readonly") is True
    assert sub["caption"]["type"] == "string"
