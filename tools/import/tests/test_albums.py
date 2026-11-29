import yaml
from PIL import Image

from albums import build_albums, gallery_folder, ordered_photos, web_image

SQL = r"""
INSERT INTO `wqUL6GBl_posts` (`ID`, `post_date`, `post_date_gmt`, `post_content`, `post_title`, `post_status`, `post_name`, `post_parent`, `post_type`, `menu_order`) VALUES (10,'2011-01-01 00:00:00','2011-01-01 03:00:00','<h6>links</h6>','My Albums','publish','%e7%9b%b8%e5%86%8c-photos',0,'page',0),(11,'2012-02-02 00:00:00','2012-02-02 03:00:00','[nggallery id=2]','德令哈 @Delingha','publish','delingha-page',10,'page',0),(12,'2018-03-03 00:00:00','2018-03-03 03:00:00','[ngg src=\"galleries\" ids=\"24\" display=\"basic_thumbnail\"]','— 在东京 @Tokyo','publish','%e5%9c%a8%e4%b8%9c%e4%ba%ac-tokyo',10,'page',0);
INSERT INTO `wqUL6GBl_ngg_gallery` (`gid`, `name`, `slug`, `path`, `title`, `galdesc`, `pageid`, `previewpic`, `author`, `extras_post_id`) VALUES (2,'delingha','delingha','wp-content/gallery/delingha','Delingha','海子的德令哈',0,0,1,0),(24,'tokyo','tokyo','wp-content/gallery/tokyo/','Tokyo','',0,8,1,0);
INSERT INTO `wqUL6GBl_ngg_pictures` (`pid`, `galleryid`, `filename`, `description`, `alttext`, `exclude`, `sortorder`) VALUES (7,24,'b.png','second &amp; last','b',0,0),(8,24,'a.jpg','',' alt a ',0,0),(9,24,'gone.jpg','hidden','',1,0),(3,2,'d.jpg','草原','d',0,0);
"""


def _jpeg(path, size=(40, 30)):
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.new("RGB", size, (10, 120, 200)).save(path, "JPEG")


def test_gallery_folder_normalised():
    assert gallery_folder("/wp-content/gallery/madrid-1") == "madrid-1"
    assert gallery_folder("wp-content/gallery/tokyo/") == "tokyo"


def test_photo_order_and_exclude():
    pics = [
        {"pid": "9", "galleryid": "1", "exclude": "0", "sortorder": "2"},
        {"pid": "5", "galleryid": "1", "exclude": "0", "sortorder": "0"},
        {"pid": "3", "galleryid": "1", "exclude": "1", "sortorder": "0"},
        {"pid": "4", "galleryid": "1", "exclude": "0", "sortorder": "0"},
        {"pid": "1", "galleryid": "2", "exclude": "0", "sortorder": "0"},
    ]
    assert [p["pid"] for p in ordered_photos(pics, "1")] == ["4", "5", "9"]


def test_resize_and_strip_exif(tmp_path):
    src = tmp_path / "big.jpg"
    exif = Image.Exif()
    exif[0x0112] = 6  # orientation: rotate 90° CW to display
    exif[0x8825] = {2: (59.0, 20.0, 0.0)}  # GPS latitude
    Image.new("RGB", (4000, 3000), (50, 60, 70)).save(src, "JPEG", exif=exif)

    dest = tmp_path / "out.jpg"
    assert web_image(src, dest) == (1536, 2048)
    with Image.open(dest) as im:
        assert im.size == (1536, 2048)
        assert im.format == "JPEG"
        assert len(im.getexif()) == 0


def test_png_rgba_to_jpeg(tmp_path):
    src = tmp_path / "t.png"
    im = Image.new("RGBA", (10, 10), (0, 0, 0, 0))
    im.putpixel((0, 0), (255, 0, 0, 255))
    im.save(src)
    dest = tmp_path / "t.jpg"
    web_image(src, dest)
    with Image.open(dest) as out:
        assert out.mode == "RGB"
        r, g, b = out.getpixel((9, 9))
        assert min(r, g, b) > 240


def test_build_albums(tmp_path):
    work, site = tmp_path / "work", tmp_path / "site"
    _jpeg(work / "gallery/tokyo/a.jpg")
    Image.new("RGBA", (30, 40), (0, 0, 0, 0)).save((work / "gallery/tokyo/b.png"))
    _jpeg(work / "gallery/delingha/d.jpg")

    mapping = build_albums(SQL, work, site)

    assert mapping == {"24": "在东京-tokyo", "2": "delingha-page"}
    section = site / "content/相册-photos"
    index = yaml.safe_load((section / "_index.md").read_text().split("---")[1])
    assert index["title"] == "My Albums"
    assert index["layout"] == "albums"
    fm = yaml.safe_load((section / "在东京-tokyo/index.md").read_text().split("---")[1])
    assert fm["title"] == "在东京 @Tokyo"
    assert fm["layout"] == "album"
    assert fm["wp_id"] == 12
    assert fm["cover"] == "a.jpg"
    assert fm["photos"] == [{"file": "b.jpg", "caption": "second & last"}, {"file": "a.jpg", "caption": "alt a"}]
    assert fm["weight"] == 1
    assert (section / "在东京-tokyo/b.jpg").exists()
    assert not (section / "在东京-tokyo/gone.jpg").exists()
    delingha = yaml.safe_load((section / "delingha-page/index.md").read_text().split("---")[1])
    assert delingha["weight"] == 2
    assert delingha["description"] == "海子的德令哈"
    assert delingha["cover"] == "d.jpg"
