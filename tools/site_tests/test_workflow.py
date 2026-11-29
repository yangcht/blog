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
