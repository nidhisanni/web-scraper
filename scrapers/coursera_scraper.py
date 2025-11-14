# scrapers/coursera_scraper.py
from playwright.sync_api import Page
from utils.clean import norm_text, parse_price, simple_skills_from_text, now_iso

BASE = "https://www.coursera.org"

def search_url_for_topic(topic):
    return f"https://www.coursera.org/search?query={topic.replace(' ', '%20')}"

def scrape_coursera_from_search(page: Page, topic: str, max_items=30):
    # Wait for cards
    page.wait_for_selector('a[data-e2e="search-result"]', timeout=8000)
    anchors = page.query_selector_all('a[data-e2e="search-result"]')
    results = []
    for i, a in enumerate(anchors):
        if i >= max_items: break
        try:
            title = norm_text(a.query_selector('h2') .inner_text()) if a.query_selector('h2') else norm_text(a.inner_text())
            link = a.get_attribute("href")
            if link and link.startswith("/"):
                link = BASE + link.split("?")[0]
            # rating (some pages)
            rating = ""
            try:
                rating_el = a.query_selector('span.ratings-text')
                rating = rating_el.inner_text().strip() if rating_el else ""
            except:
                rating = ""
            # price: many coursera courses are free-to-audit or paid via partner; keep empty
            price = ""
            desc = a.inner_text()
            skills = simple_skills_from_text(desc)
            course = {
                "title": title,
                "platform": "coursera",
                "link": link,
                "price_text": price,
                "is_free": False,
                "rating": rating,
                "skills": skills,
                "topic": topic,
                "scraped_at": now_iso()
            }
            results.append(course)
        except Exception:
            continue
    return results
