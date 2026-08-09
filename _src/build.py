"""Build the static site for Ramehar Singh Memorial Educational Trust.

Reads all content from _src/content.json, renders the Jinja2 templates in
_src/templates/ and writes the finished site into the repository root.

Usage:  python _src/build.py
"""

import json
import shutil
import sys
from datetime import date
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined

SRC = Path(__file__).resolve().parent
ROOT = SRC.parent

PAGE_KEYS = ["index", "about", "activities", "contact", "legal"]

# Fields that must never be silently blank. Blank values render as a visible
# "[TO BE UPDATED]" marker (or a labelled "to be updated" slot on legal.html)
# and are reported at the end of the build.
REQUIRED_PATHS = [
    ("trust.legal_name",), ("trust.mission",), ("trust.founding_note",),
    ("registration.number",), ("registration.date",), ("registration.authority",),
    ("registration.s12a",), ("registration.s80g",), ("registration.darpan_id",),
    ("address",), ("contact.email",), ("contact.phone",),
    ("trustees",), ("objectives",), ("activities",),
]


def lookup(content: dict, dotted: str):
    value = content
    for part in dotted.split("."):
        value = value.get(part, "") if isinstance(value, dict) else ""
    return value


def find_unfilled(content: dict) -> list[str]:
    unfilled = []
    for (dotted,) in REQUIRED_PATHS:
        value = lookup(content, dotted)
        if value in ("", [], None):
            unfilled.append(dotted)
    if not content.get("registration", {}).get("pan"):
        unfilled.append("registration.pan (optional — section omitted)")
    return unfilled


def main() -> int:
    content = json.loads((SRC / "content.json").read_text(encoding="utf-8"))

    env = Environment(
        loader=FileSystemLoader(SRC / "templates"),
        undefined=StrictUndefined,
        autoescape=True,
        trim_blocks=True,
        lstrip_blocks=True,
    )

    written = []

    # Render the five pages.
    for key in PAGE_KEYS:
        page = dict(content["pages"][key])
        page["key"] = key
        page["url"] = "" if key == "index" else f"{key}.html"
        html = env.get_template(f"{key}.html").render(page=page, **content)
        out = ROOT / f"{key}.html"
        out.write_text(html + "\n", encoding="utf-8", newline="\n")
        written.append(out.name)

    base_url = content["site"]["base_url"].rstrip("/")
    today = date.today().isoformat()

    # sitemap.xml
    urls = "\n".join(
        f"  <url>\n    <loc>{base_url}/{'' if key == 'index' else key + '.html'}</loc>\n"
        f"    <lastmod>{today}</lastmod>\n  </url>"
        for key in PAGE_KEYS
    )
    sitemap = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{urls}\n</urlset>\n"
    )
    (ROOT / "sitemap.xml").write_text(sitemap, encoding="utf-8", newline="\n")
    written.append("sitemap.xml")

    # robots.txt
    robots = f"User-agent: *\nAllow: /\n\nSitemap: {base_url}/sitemap.xml\n"
    (ROOT / "robots.txt").write_text(robots, encoding="utf-8", newline="\n")
    written.append("robots.txt")

    # Static assets and .nojekyll
    for asset in ("styles.css", "favicon.svg", "background.jpg"):
        shutil.copyfile(SRC / "static" / asset, ROOT / asset)
        written.append(asset)
    (ROOT / ".nojekyll").write_text("", encoding="utf-8")
    written.append(".nojekyll")

    print("Built:", ", ".join(written))

    unfilled = find_unfilled(content)
    if unfilled:
        print("\nUnfilled fields (rendered as visible 'to be updated' markers):")
        for field in unfilled:
            print(f"  - {field}")
    else:
        print("\nAll content fields are filled.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
