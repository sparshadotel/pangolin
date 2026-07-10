#!/usr/bin/env python3
"""Localize every remote image the site references.

Scans the Nunjucks views, the CSS, and the CMS seed content for remote image
URLs, downloads each one into web/static/img/, and rewrites the references to
the local /static/img/... path. Idempotent: already-localized references are
left alone, existing downloads are kept.

Usage:
    python3 web/scripts/localize-images.py            # inventory + download + rewrite
    python3 web/scripts/localize-images.py --dry-run  # inventory only
"""

import json
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import urlparse, parse_qs

ROOT = Path(__file__).resolve().parents[2]
VIEWS = ROOT / "web" / "views"
CSS = ROOT / "web" / "static" / "css"
DATA = ROOT / "cms" / "data"
IMG_DIR = ROOT / "web" / "static" / "img"

# Remote URLs that are images: Unsplash CDN, or anything with an image extension.
URL_RE = re.compile(
    r"https?://(?:images\.unsplash\.com|pangolinjourneys\.com)[^\s\"'()<>]+"
)
IMG_EXT_RE = re.compile(r"\.(?:png|jpe?g|webp|gif|svg|ico)(?:$|\?)", re.I)


def is_image_url(url: str) -> bool:
    if "images.unsplash.com" in url:
        return True
    return bool(IMG_EXT_RE.search(urlparse(url).path + "?"))


def local_name(url: str) -> str:
    """Stable, readable local filename for a remote image URL."""
    parsed = urlparse(url)
    if parsed.netloc == "images.unsplash.com":
        photo_id = parsed.path.strip("/").replace("/", "-")  # e.g. photo-15331...
        q = parse_qs(parsed.query)
        parts = [photo_id]
        if "w" in q:
            parts.append(f"w{q['w'][0]}")
        if "h" in q:
            parts.append(f"h{q['h'][0]}")
        return "-".join(parts) + ".jpg"  # Unsplash serves JPEG by default
    # Brand site: keep the original basename.
    return Path(parsed.path).name


def collect() -> dict:
    """Return {url: local_filename} for every remote image referenced."""
    urls = set()
    for f in [*VIEWS.glob("*.html"), *CSS.glob("*.css"), *DATA.glob("*.json")]:
        for url in URL_RE.findall(f.read_text(encoding="utf-8")):
            url = url.rstrip("\\").rstrip(",")
            if is_image_url(url):
                urls.add(url)

    mapping, taken = {}, {}
    for url in sorted(urls):
        name = local_name(url)
        # Same basename from a different URL -> disambiguate.
        n, stem, suffix = 1, Path(name).stem, Path(name).suffix
        while name in taken and taken[name] != url:
            n += 1
            name = f"{stem}-{n}{suffix}"
        taken[name] = url
        mapping[url] = name
    return mapping


def download(mapping: dict) -> list:
    IMG_DIR.mkdir(parents=True, exist_ok=True)
    failures = []
    for url, name in mapping.items():
        dest = IMG_DIR / name
        if dest.exists() and dest.stat().st_size > 0:
            continue
        r = subprocess.run(
            ["curl", "-gsSfL", "--retry", "3", "-o", str(dest), url],
            capture_output=True, text=True,
        )
        if r.returncode != 0 or not dest.exists() or dest.stat().st_size == 0:
            failures.append((url, r.stderr.strip()))
            dest.unlink(missing_ok=True)
    return failures


def rewrite(mapping: dict) -> int:
    changed = 0
    for f in [*VIEWS.glob("*.html"), *CSS.glob("*.css"), *DATA.glob("*.json")]:
        text = original = f.read_text(encoding="utf-8")
        # Longest URLs first so URL-prefix pairs don't clobber each other.
        for url in sorted(mapping, key=len, reverse=True):
            replacement = f"/static/img/{mapping[url]}"
            text = text.replace(url, replacement)
            if f.suffix == ".json":  # JSON-escaped variant (& etc.)
                text = text.replace(json.dumps(url)[1:-1], replacement)
        if text != original:
            f.write_text(text, encoding="utf-8")
            changed += 1
    return changed


def main() -> None:
    mapping = collect()
    print(f"{len(mapping)} remote image URLs referenced")
    if "--dry-run" in sys.argv:
        for url, name in mapping.items():
            print(f"  {name:60s} <- {url[:90]}")
        return

    failures = download(mapping)
    if failures:
        print(f"FAILED downloads ({len(failures)}):")
        for url, err in failures:
            print(f"  {url}\n    {err}")
        sys.exit(1)

    changed = rewrite(mapping)
    total_mb = sum(f.stat().st_size for f in IMG_DIR.iterdir()) / 1e6
    print(f"downloaded to {IMG_DIR} ({total_mb:.1f} MB total), rewrote {changed} files")


if __name__ == "__main__":
    main()
