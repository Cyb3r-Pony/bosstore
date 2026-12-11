# Босстор / Bosstore – catalog website

Static, dependency-free catalog site for БОССТОР ООД (Пловдив). No build step, no cookies, no third-party requests.
Open `index.html` or serve the folder with any static host.

- `*.html` – home, 6 category pages, delivery, privacy policy · `produkti/` – 205 product pages + WebP images
- `assets/` – shared CSS/JS, self-hosted Inter font (OFL), brand logos
- `_tools/` – generator for the catalog/product pages (`python3 _tools/gen_site.py`) and checks (`check_links.py`, `audit.py`); source data in `_tools/data/` (scraped from bosstore.bg)
- Requires `beautifulsoup4` and `Pillow` to regenerate. `index.html` and the legal pages are edited by hand/generator as noted in `gen_site.py`.
