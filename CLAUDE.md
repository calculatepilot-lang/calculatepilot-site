# CalculatePilot site rules

## Guides / articles (mandatory)
Every page in `guides/` (except `guides/index.html`) MUST use the Stitch "Guide Article Template".
Never hand-write or paste a guide straight into `guides/`. To publish a new guide:
1. Write `tools/guides/src/<slug>.html` (plain source format, see `tools/guides/README.md`).
2. `python tools/guide_build.py <slug>` to generate `guides/<slug>.html`.
3. `python tools/guides/verify.py` and `python tools/guides/check.py` must pass BEFORE committing/publishing.
3a. `tools/guide_build.py` also guarantees the guide's Article + BreadcrumbList schema and adds it to `sitemap-guides.xml`. Every guide MUST have both: `check.py` (and the `Guides check` GitHub workflow) fail if a guide has no valid schema or is missing from `sitemap-guides.xml`. To fix an already-built guide: `python tools/guide_build.py --schema-only <slug>`.
3b. `python tools/guides/index_sync.py <slug>` adds the guide's image card to the right category in `guides/index.html`. Every guide MUST have a hero image and an image card; comparison articles ("X vs Y") go in the Comparisons category.
If `check.py` fails, do not publish; rebuild with the builder. Daily/automated agents that add guides must follow the same steps.

## Site footer (mandatory)
Every page uses the same footer (dark green design, `css/footer.css`). Never hand-edit or paste a footer into a page.
Markup lives in `tools/footer_build.py`; after adding a page or changing the footer run
`python tools/footer_build.py` (idempotent, rewrites every page; it also links `css/mobile-fix.css`, the phone layout fixes: nothing may scroll sideways on a phone, so put phone-only layout fixes there, not inline). `tools/guide_build.py` runs it for every guide it builds. The homepage footers are also cloned by `js/nav.js` at runtime, so they must come from the generator too. Bump `CSS_VER` when `css/footer.css` changes.

## English only (since Dec 2026)
The site is English-only. The ES/FR/DE folders were removed and `.htaccess` 301s every old `/es/`, `/fr/`, `/de/` URL to the same English page.
Do not add hreflang tags, language switchers or translated pages.

## Calculator to guide links
After publishing guides, run `python tools/related_guides_build.py` so each calculator links (in plain HTML, before `</main>`)
to up to 3 guides that cite it. `--check` reports pages that are out of date.
