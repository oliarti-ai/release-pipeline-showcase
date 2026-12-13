import json

import pytest

from app.build import ROOT, build, load_releases, render_html

SAMPLE = {
    "project": "Release Pipeline Showcase",
    "releases": [
        {"version": "0.2.0", "date": "2026-12-20", "issues": ["RPS-1", "RPS-2"]},
        {"version": "0.1.0", "date": "2026-12-13", "issues": []},
    ],
}


def test_html_contains_versions_and_issue_keys():
    page = render_html(SAMPLE)
    assert "v0.2.0" in page
    assert "v0.1.0" in page
    assert "RPS-1" in page
    assert "RPS-2" in page


def test_html_escapes_project_name():
    page = render_html({"project": "<script>", "releases": []})
    assert "<script>" not in page
    assert "&lt;script&gt;" in page


def test_build_writes_index_html(tmp_path):
    src = tmp_path / "releases.json"
    src.write_text(json.dumps(SAMPLE), encoding="utf-8")
    target = build(src, tmp_path / "site")
    assert target.name == "index.html"
    assert "RPS-2" in target.read_text(encoding="utf-8")


def test_invalid_issue_key_is_rejected(tmp_path):
    bad = {"releases": [{"version": "1.0.0", "date": "2026-12-13", "issues": ["rps 1"]}]}
    src = tmp_path / "releases.json"
    src.write_text(json.dumps(bad), encoding="utf-8")
    with pytest.raises(ValueError):
        load_releases(src)


def test_repository_releases_file_builds(tmp_path):
    target = build(ROOT / "releases.json", tmp_path)
    assert target.exists()
