# Website Downloader

A lightweight site crawler and asset downloader written in Python.  
It crawls pages from a given start URL (same origin), saves HTML pages and referenced assets (CSS, JS, images, fonts, etc.), and follows references inside downloaded text assets (CSS/JS/HTML/SVG) to discover and fetch additional resources.

## Features
- Crawl a site (same origin) starting from a user-provided URL
- Save HTML pages and assets to a local folder while preserving relative paths
- Scan downloaded CSS/JS/HTML for references (url(), @import, src/href, dynamic imports) and fetch linked assets recursively
- Polite crawling with configurable max pages and small delays
- Retries on transient failures; reports successes and failures
- Handles query strings by sanitizing filenames

## Requirements
- Python 3.8+
- Python packages:
  - requests
  - beautifulsoup4
  - lxml (recommended)

Example `requirements.txt`:
```
requests>=2.31.0
beautifulsoup4>=4.12.2
lxml>=4.9.3
```

## Installation (Windows)
1. Create and activate a venv:
   - PowerShell:
     ```powershell
     python -m venv .venv
     .\.venv\Scripts\Activate.ps1
     ```
   - CMD:
     ```cmd
     python -m venv .venv
     .\.venv\Scripts\activate.bat
     ```
2. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```

## Usage
1. Place `website_downloader.py` (or `ext.py`) in a folder.
2. Run:
   ```powershell
   python website_downloader.py
   ```
3. Enter the start URL when prompted (e.g. `https://expert-themes.com/html/constrc/index-1.html`), choose a local folder and max pages to crawl.
4. Wait until the script finishes. Press Enter to exit when prompted.

Downloaded files are stored under the chosen local folder preserving subfolders where possible.

## Notes & Limitations
- The crawler only downloads same-origin resources by default. To restrict further, set `BASE_PREFIX` in the script.
- Some servers block automated requests (403). If many downloads fail, try:
  - Using a browser to download the files manually
  - Running the Playwright-based approach (simulates a real browser)
  - Adding cookies or auth if the site requires them
- The scanner is heuristic and may miss resources generated dynamically by JavaScript; Playwright is recommended for sites that require JS execution.

## Troubleshooting
- 403 Forbidden: server blocks directory listing or automated requests. Try using Playwright or download via a real browser.
- `lxml` install errors on Windows: update pip and install Microsoft Visual C++ build tools or omit `lxml` (BeautifulSoup will fallback to built-in parser).
- Large sites: increase `MAX_PAGES` cautiously and respect site's robots.txt and terms.

## Credits
- Developed for and credited to: Ngenge Etienne (Etech)
- Script author: Ngenge Etienne (Etech)

## License
Use responsibly. No warranty. Respect target site terms of use and robots.txt.

```// filepath: c:\Users\Etech\Desktop\mimsandgroup\README.md
# Website Downloader

A lightweight site crawler and asset downloader written in Python.  
It crawls pages from a given start URL (same origin), saves HTML pages and referenced assets (CSS, JS, images, fonts, etc.), and follows references inside downloaded text assets (CSS/JS/HTML/SVG) to discover and fetch additional resources.

## Features
- Crawl a site (same origin) starting from a user-provided URL
- Save HTML pages and assets to a local folder while preserving relative paths
- Scan downloaded CSS/JS/HTML for references (url(), @import, src/href, dynamic imports) and fetch linked assets recursively
- Polite crawling with configurable max pages and small delays
- Retries on transient failures; reports successes and failures
- Handles query strings by sanitizing filenames

## Requirements
- Python 3.8+
- Python packages:
  - requests
  - beautifulsoup4
  - lxml (recommended)

Example `requirements.txt`:
```
requests>=2.31.0
beautifulsoup4>=4.12.2
lxml>=4.9.3
```

## Installation (Windows)
1. Create and activate a venv:
   - PowerShell:
     ```powershell
     python -m venv .venv
     .\.venv\Scripts\Activate.ps1
     ```
   - CMD:
     ```cmd
     python -m venv .venv
     .\.venv\Scripts\activate.bat
     ```
2. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```

## Usage
1. Place `website_downloader.py` (or `ext.py`) in a folder.
2. Run:
   ```powershell
   python website_downloader.py
   ```
3. Enter the start URL when prompted (e.g. `https://expert-themes.com/html/constrc/index-1.html`), choose a local folder and max pages to crawl.
4. Wait until the script finishes. Press Enter to exit when prompted.

Downloaded files are stored under the chosen local folder preserving subfolders where possible.

## Notes & Limitations
- The crawler only downloads same-origin resources by default. To restrict further, set `BASE_PREFIX` in the script.
- Some servers block automated requests (403). If many downloads fail, try:
  - Using a browser to download the files manually
  - Running the Playwright-based approach (simulates a real browser)
  - Adding cookies or auth if the site requires them
- The scanner is heuristic and may miss resources generated dynamically by JavaScript; Playwright is recommended for sites that require JS execution.

## Troubleshooting
- 403 Forbidden: server blocks directory listing or automated requests. Try using Playwright or download via a real browser.
- `lxml` install errors on Windows: update pip and install Microsoft Visual C++ build tools or omit `lxml` (BeautifulSoup will fallback to built-in parser).
- Large sites: increase `MAX_PAGES` cautiously and respect site's robots.txt and terms.

## Credits
- Developed for and credited to: Ngenge Etienne (Etech)
- Script author: Ngenge Etienne (Etech)

## License
Use responsibly. No warranty. Respect target site terms of use and robots.txt.
