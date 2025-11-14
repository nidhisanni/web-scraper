# scrapers/udemy_scraper.py
from playwright.sync_api import Page
from utils.clean import norm_text, parse_price, simple_skills_from_text, now_iso

BASE = "https://www.udemy.com"

def search_url_for_topic(topic):
    return f"https://www.udemy.com/courses/search/?q={topic.replace(' ', '%20')}"

def scrape_udemy_from_search(page: Page, topic: str, max_items=30):
    """
    Given a Playwright page already navigated to Udemy search results,
    returns a list of course dicts.
    """
    # If topic is a URL, caller should have already navigated.
    # Wait for card container (selector may change; fallback provided)
    try:
        page.wait_for_selector('div.udlite-focus-visible-target', timeout=8000)
    except:
        # fallback: wait for any anchor that looks like course link
        page.wait_for_selector('a[href*="/course/"]', timeout=8000)

    cards = page.query_selector_all('a[href*="/course/"]')
    results = []
    for i, a in enumerate(cards):
        if i >= max_items: break
        try:
            title = norm_text(a.query_selector('div.udlite-focus-visible-target').inner_text()) if a.query_selector('div.udlite-focus-visible-target') else norm_text(a.inner_text())
            link = a.get_attribute("href")
            if link and link.startswith("/"):
                link = BASE + link.split("?")[0]
            # try to find price & rating within card (best-effort)
            price = ""
            try:
                price_el = a.query_selector('div.price-text')
                if price_el: price = price_el.inner_text().strip()
            except:
                price = ""
            # rating often not inside anchor; try sibling
            rating = ""
            try:
                parent = a.evaluate_handle("el => el.closest('div')")
                rating_el = parent.as_element().query_selector("span[data-purpose='rating-number']")
                if rating_el: rating = rating_el.inner_text().strip()
            except:
                rating = ""
            desc = a.inner_text()
            skills = simple_skills_from_text(desc)
            course = {
                "title": title,
                "platform": "udemy",
                "link": link,
                "price_text": parse_price(price)["price_text"],
                "is_free": parse_price(price)["is_free"],
                "rating": rating,
                "skills": skills,
                "topic": topic,
                "scraped_at": now_iso()
            }
            results.append(course)
        except Exception:
            continue
    return results
