# backend/services/article_extractor.py

from newspaper import Article
from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
import requests
import random
import time
import asyncio
import nodriver as uc
import warnings
import logging
# ✅ Suppress nodriver cleanup warnings
warnings.filterwarnings("ignore")
logging.getLogger("nodriver").setLevel(logging.CRITICAL)
logging.getLogger("websockets").setLevel(logging.CRITICAL)


SCRAPER_API_KEY = "02f98cc0f6225b51d9692b6219a0eb93"


# ============================================
# LAYER 1: newspaper3k
# ============================================
def try_newspaper(url: str):
    try:
        article = Article(url)
        article.download()
        article.parse()
        if len(article.text) > 200:
            print("✅ newspaper3k worked")
            return article.text
    except Exception as e:
        print(f"❌ newspaper3k failed: {e}")
    return None


# ============================================
# LAYER 2: requests + BeautifulSoup
# ============================================
def try_requests(url: str):
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "en-IN,en;q=0.9",
            "Referer": "https://www.google.co.in/",
        }
        response = requests.get(url, headers=headers, timeout=15)

        if response.status_code != 200:
            print(f"❌ requests got status {response.status_code}")
            return None

        soup = BeautifulSoup(response.text, "html.parser")
        for tag in soup(["script", "style", "nav", "footer", "header", "aside"]):
            tag.decompose()

        article = soup.find("article")
        if article:
            text = article.get_text(separator=" ").strip()
            if len(text) > 200:
                print("✅ requests+BS4 worked via <article>")
                return text

        paragraphs = soup.find_all("p")
        text = " ".join([p.get_text() for p in paragraphs]).strip()
        if len(text) > 200:
            print("✅ requests+BS4 worked via <p> tags")
            return text

    except Exception as e:
        print(f"❌ requests failed: {e}")
    return None


# ============================================
# LAYER 3: Playwright (real browser)
# ============================================
def try_playwright(url: str):
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(
                headless=True,
                args=[
                    "--no-sandbox",
                    "--disable-blink-features=AutomationControlled",
                ]
            )
            context = browser.new_context(
                user_agent=random.choice([
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
                    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36",
                    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
                ]),
                viewport={"width": random.randint(1200, 1920), "height": random.randint(700, 900)},
                locale="en-IN",
                extra_http_headers={
                    "Accept-Language": "en-IN,en;q=0.9",
                    "Referer": "https://www.google.co.in/",
                }
            )

            page = context.new_page()
            page.add_init_script("""
                Object.defineProperty(navigator, 'webdriver', { get: () => undefined });
                window.chrome = { runtime: {} };
            """)

            time.sleep(random.uniform(1.5, 3.5))
            page.goto(url, wait_until="networkidle", timeout=15000)  # ✅ fixed 30000
            time.sleep(random.uniform(1, 2))

            html = page.content()
            browser.close()

        soup = BeautifulSoup(html, "html.parser")
        for tag in soup(["script", "style", "nav", "footer", "header", "aside"]):
            tag.decompose()

        article = soup.find("article")
        if article:
            text = article.get_text(separator=" ").strip()
            if len(text) > 200:
                print("✅ Playwright worked via <article>")
                return text

        for cls in ["article-body", "story-body", "content-body", "article__body", "entry-content"]:
            div = soup.find("div", class_=lambda c: c and cls in " ".join(c))
            if div:
                text = div.get_text(separator=" ").strip()
                if len(text) > 200:
                    print(f"✅ Playwright worked via div.{cls}")
                    return text

        paragraphs = soup.find_all("p")
        text = " ".join([p.get_text() for p in paragraphs]).strip()
        if len(text) > 200:
            print("✅ Playwright worked via <p> tags")
            return text

    except Exception as e:
        print(f"❌ Playwright failed: {e}")
    return None


# ============================================
# LAYER 4: ScraperAPI (final safety net)
# ============================================
def try_scraper_api(url: str):
    try:
        proxy_url = f"http://api.scraperapi.com?api_key={SCRAPER_API_KEY}&url={url}&render=true"
        response = requests.get(proxy_url, timeout=60)

        if response.status_code != 200:
            print(f"❌ ScraperAPI got status {response.status_code}")
            return None

        soup = BeautifulSoup(response.text, "html.parser")
        for tag in soup(["script", "style", "nav", "footer", "header", "aside"]):
            tag.decompose()

        article = soup.find("article")
        if article:
            text = article.get_text(separator=" ").strip()
            if len(text) > 200:
                print("✅ ScraperAPI worked via <article>")
                return text

        paragraphs = soup.find_all("p")
        text = " ".join([p.get_text() for p in paragraphs]).strip()
        if len(text) > 200:
            print("✅ ScraperAPI worked via <p> tags")
            return text

    except Exception as e:
        print(f"❌ ScraperAPI failed: {e}")
    return None


# ============================================
# LAYER 5: nodriver (real Chrome — beats Cloudflare)
# ============================================
# ============================================
# LAYER 5: nodriver (real Chrome)
# ============================================
def try_nodriver(url: str):
    try:
        async def _fetch():
            browser = None
            try:
                browser = await uc.start()
                page = await browser.get(url)
                await asyncio.sleep(5)
                content = await page.get_content()
                return content
            finally:
                if browser:
                    try:
                        await browser.stop()          # ✅ properly await stop
                        await asyncio.sleep(1)        # ✅ give tasks time to finish
                    except Exception:
                        pass

        # ✅ Use new event loop each time
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            html = loop.run_until_complete(_fetch())
        finally:
            # ✅ Cancel all pending tasks before closing
            pending = asyncio.all_tasks(loop)
            for task in pending:
                task.cancel()
            if pending:
                loop.run_until_complete(asyncio.gather(*pending, return_exceptions=True))
            loop.close()

        if not html:
            return None

        soup = BeautifulSoup(html, "html.parser")
        for tag in soup(["script", "style", "nav", "footer", "header", "aside"]):
            tag.decompose()

        paragraphs = soup.find_all("p")
        text = " ".join([p.get_text() for p in paragraphs]).strip()
        if len(text) > 200:
            print("✅ nodriver worked")
            return text

    except Exception as e:
        print(f"❌ nodriver failed: {e}")
    return None
# ============================================
# MAIN FUNCTION — tries all 5 layers
# ============================================
def extract_article_text(url: str):
    print(f"\n--- NEW REQUEST ---\nURL: {url}")

    return (
        try_newspaper(url) or
        try_requests(url) or
        try_playwright(url) or
        try_scraper_api(url) or
        try_nodriver(url) or
        None
    )