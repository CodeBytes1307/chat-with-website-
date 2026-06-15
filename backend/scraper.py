# imports
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import time


BASE_URL = "https://docs.python.org/3/"
MAX_PAGES = 10


# functions
def is_valid_url(url, base_domain):
    parsed = urlparse(url)
    return parsed.netloc == base_domain or parsed.netloc == ""

def scrape_page(url):
    """Visit one page and extract its clean text"""
    try:
        response = requests.get(url, timeout=10)
        if response.status_code != 200:
            return None

        soup = BeautifulSoup(response.text, "html.parser")

        # Remove noise — navbars, footers, scripts, styles
        for tag in soup(["script", "style", "nav", "footer", "header"]):
            tag.decompose()

        # Get the main text
        text = soup.get_text(separator=" ", strip=True)

        return {
            "url": url,
            "content": text
        }

    except Exception as e:
        print(f"Failed to scrape {url}: {e}")
        return None

def get_links(url, base_domain):
    """Extract all internal links from a page"""
    try:
        response = requests.get(url, timeout=10)
        soup = BeautifulSoup(response.text, "html.parser")
        links = []

        for a_tag in soup.find_all("a", href=True):
            full_url = urljoin(url, a_tag["href"])
            # Remove fragments like #section
            full_url = full_url.split("#")[0]
            if is_valid_url(full_url, base_domain) and full_url.startswith("http"):
                links.append(full_url)

        return list(set(links))  # remove duplicates

    except Exception as e:
        print(f"Failed to get links from {url}: {e}")
        return []
    
def scrape_website(base_url=BASE_URL, max_pages=MAX_PAGES):
    """Main function — crawls the site and collects pages"""
    base_domain = urlparse(base_url).netloc
    visited = set()
    to_visit = [base_url]
    scraped_data = []

    print(f"Starting scrape of: {base_url}")

    while to_visit and len(scraped_data) < max_pages:
        url = to_visit.pop(0)

        if url in visited:
            continue

        print(f"Scraping ({len(scraped_data)+1}/{max_pages}): {url}")
        visited.add(url)

        page_data = scrape_page(url)
        if page_data and len(page_data["content"]) > 200:  # skip near-empty pages
            scraped_data.append(page_data)
            # Add new links to the queue
            new_links = get_links(url, base_domain)
            to_visit.extend(new_links)

        time.sleep(0.5)  # be polite, don't hammer the server

    print(f"\n✅ Done! Scraped {len(scraped_data)} pages.")
    return scraped_data


# Test it
if __name__ == "__main__":
    data = scrape_website()
    for page in data:
        print(f"\nURL: {page['url']}")
        print(f"Content preview: {page['content'][:200]}")
