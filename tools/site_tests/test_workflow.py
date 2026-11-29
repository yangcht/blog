"""The deploy workflow must build with the same Hugo the site is developed with."""
import re
import subprocess
from pathlib import Path

import yaml

SITE = Path(__file__).resolve().parents[2]


def workflow():
    return yaml.safe_load((SITE / ".github/workflows/deploy.yml").read_text(encoding="utf-8"))


def steps():
    return workflow()["jobs"]["build"]["steps"]


def test_hugo_version_matches_local():
    local = re.search(r"v(\d+\.\d+\.\d+)", subprocess.run(["hugo", "version"], capture_output=True, text=True).stdout).group(1)
    assert workflow()["jobs"]["build"]["env"]["HUGO_VERSION"] == local


def test_builds_with_the_pages_base_url():
    build = next(s for s in steps() if s.get("name") == "Build")
    assert '--baseURL "${{ steps.pages.outputs.base_url }}/"' in build["run"]
    assert "--minify" in build["run"]


def test_search_index_is_built_after_hugo():
    names = [s.get("name") for s in steps()]
    assert names.index("Search index") == names.index("Build") + 1
    search = steps()[names.index("Search index")]
    assert "pagefind@1.5.2" in search["run"] and "--site public" in search["run"]


def test_deploys_on_push_to_main_with_pages_permissions():
    wf = workflow()
    on = wf[True] if True in wf else wf["on"]  # PyYAML reads the bare key `on` as True
    assert on["push"]["branches"] == ["main"]
    assert wf["permissions"] == {"contents": "read", "pages": "write", "id-token": "write"}
    assert any("deploy-pages" in s.get("uses", "") for s in wf["jobs"]["deploy"]["steps"])


def test_every_site_file_is_committed():
    # The owner's global gitignore ignores e.g. "comments" and "*.txt"; nothing the build reads may be left out.
    out = subprocess.run(
        ["git", "ls-files", "--others", "--ignored", "--exclude-standard", "--",
         "content", "data", "static", "themes", "layouts", "assets", "hugo.toml", ".pages.yml", ".github", "tools"],
        cwd=SITE, capture_output=True, text=True, check=True).stdout.split("\n")
    missing = [f for f in out if f and not f.endswith((".DS_Store", ".pyc")) and "/.pytest_cache/" not in f
               and not f.startswith(".pytest_cache") and "__pycache__" not in f]
    assert missing == []
