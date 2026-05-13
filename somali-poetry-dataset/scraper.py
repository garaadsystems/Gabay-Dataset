import requests
from bs4 import BeautifulSoup
import time
import logging
from tqdm import tqdm
from urllib.parse import urljoin, urlparse

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

BASE_URL = "https://www.doollo.com"

POETS = [
    ("Cabdullaahi Dhoodaan",  "/mainpage/boggasuugaanta/dhoodaan/dhoodaan.htm"),
    ("Sayid Maxamed",          "/mainpage/sayidmaxamed/sayidmaxamed.htm"),
    ("Qamaan Bulxan",          "/mainpage/boggasuugaanta/qamaan/qamaan.htm"),
    ("Raage Ugaas",            "/mainpage/boggasuugaanta/raage/raage.htm"),
    ("Singub",                 "/mainpage/boggasuugaanta/singub/singub.htm"),
    ("M.C. Beenaleey",         "/mainpage/boggasuugaanta/beenaleey/beenaleey.htm"),
    ("M.C. Dage",              "/mainpage/boggasuugaanta/dage/dage.htm"),
    ("Kaadheeri",              "/mainpage/boggasuugaanta/kaadheeri/kaadheeri.htm"),
    ("Xuseen Cabdi Xalane",    "/mainpage/boggasuugaanta/xalane/geeskaafrika.htm"),
    ("Buraale Cali Seexde",    "/mainpage/boggasuugaanta/Buraale/buraalecaliseexde.htm"),
    ("Cilmi Raage",            "/mainpage/boggasuugaanta/Cilmi%20Raage/cilmiraage.htm"),
    ("Maxamed Bulxan",         "/mainpage/boggasuugaanta/Maxamed%20Bulxan/mbulxan.htm"),
    ("Af-Durdur",              "/mainpage/boggasuugaanta/afdurdur/afdurdur.htm"),
    ("Mahdi Jaamac Burgal",    "/mainpage/boggasuugaanta/burgal/hakutaamin.htm"),
    ("Xuseen Dhiqle",          "/mainpage/boggasuugaanta/Xuseen/dhiqle.htm"),
]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; SomaliPoetryResearch/1.0)",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "so,en;q=0.5",
}

FAILED_PAGES = []


def fetch(url, retries=2):
    for attempt in range(retries + 1):
        try:
            resp = requests.get(url, headers=HEADERS, timeout=15)
            resp.raise_for_status()
            # doollo.com uses windows-1252 or iso-8859-1
            resp.encoding = resp.apparent_encoding or "windows-1252"
            return resp.text
        except Exception as exc:
            if attempt == retries:
                logging.warning(f"Failed to fetch {url}: {exc}")
                FAILED_PAGES.append(url)
                return None
            time.sleep(1)


def get_poem_links(index_url, poet_name):
    html = fetch(index_url)
    if not html:
        return []

    soup = BeautifulSoup(html, "html.parser")
    base_dir = index_url.rsplit("/", 1)[0] + "/"
    links = []

    for a in soup.find_all("a", href=True):
        href = a["href"].strip()
        # Only follow relative .htm links that aren't the index page itself
        if (
            href.lower().endswith(".htm")
            and not href.startswith("http")
            and href not in ("", "#")
        ):
            full_url = urljoin(base_dir, href)
            # Skip if it resolves back to the index itself
            if full_url != index_url:
                links.append((a.get_text(strip=True), full_url))

    seen = set()
    unique = []
    for title, url in links:
        if url not in seen:
            seen.add(url)
            unique.append((title, url))

    return unique


def extract_best_text_block(soup):
    candidates = []

    for tag in soup.find_all(["p", "td", "div", "font"]):
        text = tag.get_text(separator="\n")
        lines = [l.strip() for l in text.splitlines() if l.strip()]
        if len(lines) >= 3:
            candidates.append((len(lines), "\n".join(lines)))

    if not candidates:
        return ""

    candidates.sort(key=lambda x: x[0], reverse=True)
    return candidates[0][1]


def scrape_poem_page(url, hint_title, poet_name):
    html = fetch(url)
    if not html:
        return None

    soup = BeautifulSoup(html, "html.parser")

    # Title — prefer <title> tag or first heading, fall back to link text
    title = ""
    for tag in ["h1", "h2", "h3", "title"]:
        el = soup.find(tag)
        if el:
            title = el.get_text(strip=True)
            break
    if not title:
        title = hint_title

    # Remove nav/header/footer noise before extracting text
    for noise in soup.find_all(["script", "style", "nav", "header", "footer"]):
        noise.decompose()

    text = extract_best_text_block(soup)
    if not text or len(text) < 30:
        return None

    return {
        "title": title,
        "poet_name": poet_name,
        "text": text,
        "source_url": url,
        "notes": "",
    }


def scrape_all():
    all_poems = []
    poet_counts = {}

    total_links = []
    for poet_name, index_path in POETS:
        index_url = BASE_URL + index_path
        links = get_poem_links(index_url, poet_name)
        total_links.append((poet_name, index_url, links))
        time.sleep(1)

    flat_work = [(poet, link_title, link_url)
                 for poet, _, links in total_links
                 for link_title, link_url in links]

    for poet_name, _index_url, links in total_links:
        count = len(links)
        logging.info(f"  {poet_name}: {count} poem link(s) found")

    print(f"\nTotal poem pages to scrape: {len(flat_work)}")

    for poet_name, link_title, poem_url in tqdm(flat_work, desc="Scraping poems"):
        poem = scrape_poem_page(poem_url, link_title, poet_name)
        if poem:
            all_poems.append(poem)
            poet_counts[poet_name] = poet_counts.get(poet_name, 0) + 1
        time.sleep(1)

    print(f"\nScraping complete.")
    if FAILED_PAGES:
        print(f"  Failed pages ({len(FAILED_PAGES)}): see logs above")

    return all_poems, poet_counts
