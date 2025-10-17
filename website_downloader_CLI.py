import os
import re
import time
from urllib.parse import urljoin, urlparse, urlunparse
import requests
from bs4 import BeautifulSoup

# Prompt user for start URL and local folder
START_URL = input("Enter start URL (e.g. https://expert-themes.com/html/constrc/index-1.html): ").strip()
if not START_URL:
    print("No URL entered. Exiting.")
    raise SystemExit(1)

LOCAL_FOLDER = input("Enter local folder to save files (default: downloaded_site): ").strip() or "downloaded_site"
MAX_PAGES = input("Max pages to crawl (default 1000, empty for 1000): ").strip()
try:
    MAX_PAGES = int(MAX_PAGES) if MAX_PAGES else 1000
except:
    MAX_PAGES = 1000

# normalize start url
if not START_URL.startswith(("http://", "https://")):
    START_URL = "http://" + START_URL

parsed_start = urlparse(START_URL)
BASE_ROOT = f"{parsed_start.scheme}://{parsed_start.netloc}"  # same-origin constraint
# optional subtree limit: if user provided path and wants to only crawl that subtree uncomment:
# BASE_PREFIX = START_URL.rsplit('/', 1)[0] + '/'
BASE_PREFIX = None  # keep None to crawl entire domain; set to a prefix string to limit to subtree

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36",
    "Referer": START_URL,
}

ASSET_EXTS = (".css", ".js", ".png", ".jpg", ".jpeg", ".svg", ".woff", ".woff2", ".ttf", ".map", ".json", ".ico", ".gif", ".bmp", ".webp")

os.makedirs(LOCAL_FOLDER, exist_ok=True)
session = requests.Session()
session.headers.update(HEADERS)

def norm_url(u):
    return u.split("#")[0].rstrip()

def is_allowed(u):
    # allow same origin and optional subtree prefix
    try:
        p = urlparse(u)
        if not p.scheme:
            return False
        root = f"{p.scheme}://{p.netloc}"
        if root != BASE_ROOT:
            return False
        if BASE_PREFIX and not u.startswith(BASE_PREFIX):
            return False
        return True
    except:
        return False

def make_outpath_for_url(full_url):
    p = urlparse(full_url)
    path = p.path
    if not path or path.endswith("/"):
        rel = os.path.join(*[seg for seg in path.split("/") if seg])  # remove leading slash
        if rel:
            out_rel = os.path.join(rel, "index.html")
        else:
            out_rel = "index.html"
    else:
        out_rel = path.lstrip("/")
    if p.query:
        # avoid characters in filenames introduced by query strings
        out_rel = out_rel + ("__" + re.sub(r'[^0-9A-Za-z_.-]', '_', p.query))
    out = os.path.join(LOCAL_FOLDER, out_rel)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    return out

# patterns for scanning downloaded text files for further references
RE_URL = re.compile(r'url\(\s*([\'"]?)(?!data:)([^\'")]+)\1\s*\)', re.IGNORECASE)
RE_IMPORT = re.compile(r'@import\s+(?:url\()?["\']?([^"\'\)]+)["\']?\)?', re.IGNORECASE)
RE_SRC_HREF = re.compile(r'(?:src|href)\s*=\s*["\']([^"\']+)["\']', re.IGNORECASE)
RE_JS_IMPORT = re.compile(r'(?:import\(|fetch\(|\bnew\s+Image\(\)\.src\s*=)\s*[\'"]([^\'"]+)[\'"]', re.IGNORECASE)
RE_GENERIC = re.compile(r'["\']((?:\.\./|/)?[^"\']+\.(?:css|js|png|jpg|jpeg|svg|woff2?|ttf|map|json|ico|gif|bmp|webp))["\']', re.IGNORECASE)

def scan_text_file_for_refs(source_url, local_path):
    refs = set()
    try:
        lower = local_path.lower()
        if not lower.endswith((".css", ".js", ".html", ".svg", ".json")):
            return refs
        with open(local_path, "r", encoding="utf-8", errors="ignore") as fh:
            text = fh.read()
        for m in RE_URL.findall(text):
            refs.add(m[1])
        for m in RE_IMPORT.findall(text):
            refs.add(m)
        for m in RE_SRC_HREF.findall(text):
            refs.add(m[0])
        for m in RE_JS_IMPORT.findall(text):
            refs.add(m[0])
        for m in RE_GENERIC.findall(text):
            refs.add(m[0])
    except Exception:
        pass

    resolved = set()
    for r in refs:
        r = r.strip()
        if not r or r.startswith(("data:", "mailto:", "javascript:")):
            continue
        full = urljoin(source_url, r)
        full = norm_url(full)
        if is_allowed(full):
            resolved.add(full)
    return resolved

def download_to_path(full_url, attempts=2):
    outpath = make_outpath_for_url(full_url)
    for attempt in range(1, attempts + 1):
        try:
            with session.get(full_url, stream=True, timeout=30, allow_redirects=True) as r:
                r.raise_for_status()
                # write bytes for all types
                with open(outpath, "wb") as f:
                    for chunk in r.iter_content(8192):
                        if chunk:
                            f.write(chunk)
            return outpath, None
        except Exception as e:
            last_err = e
            print(f"  attempt {attempt} failed for {full_url}: {e}")
            time.sleep(1)
    return None, str(last_err)

# Crawl loop: visit pages, save HTML, collect asset/page links
seen_pages = set()
to_visit = [START_URL]
found_resources = set()  # all discovered resource URLs (html + assets)
downloaded = {}  # url->local_path

print("Starting crawl. This will download pages and assets under the same domain.")
pages_crawled = 0
while to_visit and pages_crawled < MAX_PAGES:
    url = to_visit.pop(0)
    url = norm_url(url)
    if url in seen_pages:
        continue
    if not is_allowed(url):
        continue
    try:
        print("Fetching page:", url)
        r = session.get(url, timeout=20)
        r.raise_for_status()
    except Exception as e:
        print("  failed to fetch page:", e)
        seen_pages.add(url)
        continue

    # save HTML page
    out_html_path = make_outpath_for_url(url)
    try:
        with open(out_html_path, "wb") as fh:
            fh.write(r.content)
        downloaded[url] = out_html_path
    except Exception as e:
        print("  failed saving HTML:", e)

    seen_pages.add(url)
    pages_crawled += 1

    # parse and collect links/resources
    soup = BeautifulSoup(r.text, "lxml")
    for tag in soup.find_all(True):
        ref = tag.get("href") or tag.get("src")
        if not ref:
            continue
        full = urljoin(url, ref)
        full = norm_url(full)
        if not is_allowed(full):
            continue
        path_lower = urlparse(full).path.lower()
        if path_lower.endswith(".html") or path_lower.endswith("/") or (not os.path.splitext(path_lower)[1] and full.endswith("/")):
            # queue pages to visit
            if full not in seen_pages and full not in to_visit:
                to_visit.append(full)
            found_resources.add(full)
        elif "/assets/" in path_lower or path_lower.endswith(ASSET_EXTS) or os.path.splitext(path_lower)[1]:
            # immediate resource (assets, images, fonts, scripts)
            found_resources.add(full)
        else:
            # treat unknown links that are same-origin as pages
            if full not in seen_pages and full not in to_visit:
                to_visit.append(full)
                found_resources.add(full)

    # also capture <link rel=stylesheet> explicitly
    for link in soup.find_all("link", href=True):
        full = urljoin(url, link["href"])
        full = norm_url(full)
        if is_allowed(full):
            found_resources.add(full)

    time.sleep(0.3)

print(f"Crawl complete. Pages crawled: {pages_crawled}. Resources found: {len(found_resources)}")

# Iteratively download resources and scan them for more references
to_process = set(found_resources)
while to_process:
    url = to_process.pop()
    if url in downloaded:
        continue
    if not is_allowed(url):
        continue
    print("Downloading resource:", url)
    out, err = download_to_path(url, attempts=2)
    if out:
        downloaded[url] = out
        # scan downloaded file for extra refs
        new_refs = scan_text_file_for_refs(url, out)
        added = 0
        for nr in new_refs:
            if nr not in downloaded and nr not in to_process:
                to_process.add(nr)
                added += 1
        if added:
            print(f"  discovered {added} new resources from {url}")
    else:
        print("  failed to download:", url, err)
    time.sleep(0.15)

print()
print(f"Completed. Downloaded {len(downloaded)} resources (including HTML pages).")
print("Files saved to:", os.path.abspath(LOCAL_FOLDER))
if len(downloaded) == 0:
    print("No files downloaded. The host may block automated requests (403) or disallow crawling.")
input("Press Enter to exit...")