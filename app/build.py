"""Generate the static "Release Status" page from releases.json.

Usage:
    python -m app.build [--src releases.json] [--out site]
"""

from __future__ import annotations

import argparse
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ISSUE_KEY_RE = re.compile(r"^[A-Z][A-Z0-9]+-\d+$")


def load_releases(path: Path) -> dict:
    """Read and validate the releases file."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    for release in data.get("releases", []):
        for field in ("version", "date", "issues"):
            if field not in release:
                raise ValueError(f"Release is missing '{field}': {release}")
        for key in release["issues"]:
            if not ISSUE_KEY_RE.match(key):
                raise ValueError(f"Invalid issue key '{key}' in {release['version']}")
    return data


def render_release(release: dict) -> str:
    version = html.escape(release["version"])
    date = html.escape(release["date"])
    if release["issues"]:
        items = "\n".join(
            f'        <li class="issue">{html.escape(key)}</li>' for key in release["issues"]
        )
        issues = f"      <ul>\n{items}\n      </ul>"
    else:
        issues = '      <p class="empty">No issues yet.</p>'
    return (
        f'    <section class="release" id="v{version}">\n'
        f"      <h2>v{version} <small>{date}</small></h2>\n"
        f"{issues}\n"
        f"    </section>"
    )


def render_html(data: dict) -> str:
    """Return the full HTML page for the given releases data."""
    project = html.escape(data.get("project", "Release Status"))
    releases = "\n".join(render_release(r) for r in data.get("releases", []))
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{project} - Release Status</title>
  <style>
    body {{ font-family: system-ui, sans-serif; max-width: 720px; margin: 2rem auto; padding: 0 1rem; }}
    .release {{ border-bottom: 1px solid #ddd; padding: 0.5rem 0; }}
    small {{ color: #666; font-weight: normal; }}
    .empty {{ color: #888; }}
  </style>
</head>
<body>
  <h1>{project}</h1>
  <main>
{releases}
  </main>
</body>
</html>
"""


def build(src: Path, out_dir: Path) -> Path:
    """Build site/index.html from the releases file and return its path."""
    data = load_releases(src)
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / "index.html"
    target.write_text(render_html(data), encoding="utf-8")
    return target


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--src", type=Path, default=ROOT / "releases.json")
    parser.add_argument("--out", type=Path, default=ROOT / "site")
    args = parser.parse_args(argv)
    target = build(args.src, args.out)
    print(f"Built {target}")


if __name__ == "__main__":
    main()
