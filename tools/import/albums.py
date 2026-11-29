"""NextGEN galleries → Hugo page bundles under content/相册-photos/."""
from __future__ import annotations

import html as htmllib
import re
import shutil
from pathlib import Path

from PIL import Image, ImageOps

from common import decode_slug, wp_date, write_page
from wpdump import rows

PREFIX = "wqUL6GBl_"
LONG_EDGE = 2048
QUALITY = 82
GALLERY_REF = re.compile(r"""\[(?:nggallery\s+id|ngg\s[^\]]*?ids)=["']?(\d+)""")


def gallery_folder(path: str) -> str:
    return path.strip("/").rsplit("/", 1)[-1]


def ordered_photos(pictures: list[dict], gallery_id: str) -> list[dict]:
    keep = [p for p in pictures if p["galleryid"] == gallery_id and p["exclude"] != "1"]
    return sorted(keep, key=lambda p: (int(p["sortorder"] or 0), int(p["pid"])))


def web_image(src: Path, dest: Path) -> tuple[int, int]:
    """Re-encode as a web-sized JPEG: orientation applied, all metadata dropped."""
    with Image.open(src) as original:
        im = ImageOps.exif_transpose(original)
        if im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info):
            rgba = im.convert("RGBA")
            im = Image.new("RGB", rgba.size, (255, 255, 255))
            im.paste(rgba, mask=rgba.split()[3])
        else:
            im = im.convert("RGB")
        im.thumbnail((LONG_EDGE, LONG_EDGE), Image.LANCZOS)
        dest.parent.mkdir(parents=True, exist_ok=True)
        im.save(dest, "JPEG", quality=QUALITY, optimize=True, progressive=True)
        return im.size


def _caption(pic: dict) -> str:
    text = htmllib.unescape(pic.get("description") or "").strip()
    if text:
        return text
    alt = (pic.get("alttext") or "").strip()
    return "" if alt == Path(pic["filename"]).stem else alt


def build_albums(sql: str, work: Path, site: Path, warnings: list[str] | None = None) -> dict[str, str]:
    warnings = warnings if warnings is not None else []
    pages = [p for p in rows(sql, PREFIX + "posts") if p["post_type"] == "page" and p["post_status"] == "publish"]
    galleries = {g["gid"]: g for g in rows(sql, PREFIX + "ngg_gallery")}
    pictures = list(rows(sql, PREFIX + "ngg_pictures"))

    album_pages = []
    for page in pages:
        m = GALLERY_REF.search(page["post_content"] or "")
        if m and m.group(1) in galleries:
            album_pages.append((page, galleries[m.group(1)]))
    if not album_pages:
        return {}
    album_pages.sort(key=lambda pg: pg[0]["post_date"], reverse=True)

    by_id = {p["ID"]: p for p in pages}
    parent = by_id[album_pages[0][0]["post_parent"]]
    section = site / "content" / decode_slug(parent["post_name"])
    shutil.rmtree(section, ignore_errors=True)
    write_page(section / "_index.md", {
        "title": parent["post_title"],
        "date": wp_date(parent["post_date"], parent.get("post_date_gmt")),
        "wp_id": int(parent["ID"]),
        "layout": "albums",
    })

    mapping: dict[str, str] = {}
    for weight, (page, gallery) in enumerate(album_pages, start=1):
        slug = decode_slug(page["post_name"])
        mapping[gallery["gid"]] = slug
        folder = work / "gallery" / gallery_folder(gallery["path"])
        photos, cover, used = [], None, set()
        for pic in ordered_photos(pictures, gallery["gid"]):
            src = folder / pic["filename"]
            if not src.exists():
                warnings.append(f"album {slug}: missing photo {pic['filename']}")
                continue
            name = Path(pic["filename"]).stem + ".jpg"
            while name.lower() in used:
                name = Path(name).stem + "-1.jpg"
            used.add(name.lower())
            web_image(src, section / slug / name)
            photos.append({"file": name, "caption": _caption(pic)})
            if pic["pid"] == gallery["previewpic"]:
                cover = name
        write_page(section / slug / "index.md", {
            "title": re.sub(r"^[—–-]+\s*", "", page["post_title"]).strip(),
            "description": (gallery.get("galdesc") or "").strip(),
            "date": wp_date(page["post_date"], page.get("post_date_gmt")),
            "wp_id": int(page["ID"]),
            "layout": "album",
            "weight": weight,
            "cover": cover or (photos[0]["file"] if photos else ""),
            "photos": photos,
        })
    return mapping
