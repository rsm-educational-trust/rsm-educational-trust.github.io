# Ramehar Singh Memorial Educational Trust — website

Official website of the Trust, served by GitHub Pages from the root of the
`main` branch at <https://rsm-educational-trust.github.io/>.

The HTML at the repository root is **generated** — do not edit it by hand.

## How to update the site

1. Edit the content in [`_src/content.json`](_src/content.json). Every trust
   fact (registration details, address, trustees, objectives, activities)
   lives there; the templates contain no facts.
2. Rebuild the site (requires Python 3 with `jinja2` installed):

   ```
   python _src/build.py
   ```

3. Commit and push:

   ```
   git add -A
   git commit -m "Update site content"
   git push
   ```

GitHub Pages publishes the new version automatically within a minute or two.

## Layout

- `_src/content.json` — all site content and trust facts
- `_src/templates/` — Jinja2 templates (one base layout + one per page)
- `_src/static/` — stylesheet and favicon sources, copied verbatim on build
- `_src/build.py` — renders everything into the repository root
- Repo root — the served site: `index.html`, `about.html`, `activities.html`,
  `contact.html`, `legal.html`, `styles.css`, `favicon.svg`, `sitemap.xml`,
  `robots.txt`, `.nojekyll`

Blank fields in `content.json` render as visible "[TO BE UPDATED]" markers
(or labelled "to be updated" slots on the legal page) and are listed in the
build output — fill them in `content.json` and rebuild.
