import io
import tarfile

from PIL import Image

from extract import extract

ROOT = "eagle/homedir/public_html/wp-content"


def _jpeg_bytes():
    buf = io.BytesIO()
    Image.new("RGB", (8, 6), (200, 30, 30)).save(buf, "JPEG")
    return buf.getvalue()


def _add(tar, name, data=b"", kind=tarfile.REGTYPE, target=""):
    info = tarfile.TarInfo(name)
    info.type = kind
    if kind == tarfile.SYMTYPE:
        info.linkname = target
        tar.addfile(info)
    else:
        info.size = len(data)
        tar.addfile(info, io.BytesIO(data))


def _make_tar(path):
    jpg = _jpeg_bytes()
    with tarfile.open(path, "w:gz") as tar:
        _add(tar, "eagle/mysql/eagle_wpeagle.sql", b"-- dump\n")
        _add(tar, "eagle/homedir/eagle/mysql/eagle_wpeagle.sql", b"-- old nested dump\n")
        _add(tar, f"{ROOT}/uploads/2012/05/good.jpg", jpg)
        _add(tar, f"{ROOT}/uploads/2012/05/doc.pdf", b"%PDF-1.4\n%fake\n")
        _add(tar, f"{ROOT}/uploads/2012/05/notes.txt", "笔记 notes\n".encode())
        _add(tar, f"{ROOT}/uploads/2016/09/key.asc", b"-----BEGIN PGP PUBLIC KEY BLOCK-----\n\nabc\n-----END PGP PUBLIC KEY BLOCK-----\n")
        _add(tar, f"{ROOT}/uploads/2016/09/other.asc", b"not a key")
        _add(tar, f"{ROOT}/uploads/2012/05/evil.php", b"<?php system($_GET[1]);")
        _add(tar, f"{ROOT}/uploads/2012/05/fake.png", b"<?php echo 1; ?>")
        _add(tar, f"{ROOT}/uploads/2012/05/link.jpg", kind=tarfile.SYMTYPE, target="/etc/passwd")
        _add(tar, f"{ROOT}/uploads/2015/07/pasirgrab/x.txt", b"stolen")
        _add(tar, f"{ROOT}/uploads/shareaholic/x.png", jpg)
        _add(tar, f"{ROOT}/gallery/tokyo/p.jpg", jpg)
        _add(tar, f"{ROOT}/gallery/tokyo/p.jpg_backup", jpg)
        _add(tar, f"{ROOT}/gallery/tokyo/thumbs/thumbs_p.jpg", jpg)
        _add(tar, f"eagle/homedir/eagle/homedir/public_html/wp-content/uploads/2012/05/old.jpg", jpg)


def _files(root):
    return sorted(str(p.relative_to(root)) for p in root.rglob("*") if p.is_file() or p.is_symlink())


def test_extract_filters(tmp_path):
    tarball = tmp_path / "backup.tar.gz"
    _make_tar(tarball)
    work = tmp_path / "work"

    counts = extract(tarball, work)

    assert _files(work) == [
        "db.sql",
        "gallery/tokyo/p.jpg",
        "uploads/2012/05/doc.pdf",
        "uploads/2012/05/good.jpg",
        "uploads/2012/05/notes.txt",
        "uploads/2016/09/key.asc",
    ]
    assert (work / "db.sql").read_bytes() == b"-- dump\n"
    assert counts["sql"] == 1
    assert counts["uploads"] == 4
    assert counts["gallery"] == 1
    assert sum(counts["skipped"].values()) == 10
    assert counts["skipped"]["not-regular-file"] == 1
    assert counts["skipped"]["content-check-failed"] == 2
