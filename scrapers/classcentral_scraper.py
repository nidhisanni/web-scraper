from playwright.sync_api import Page
from utils.clean import norm_text, simple_skills_from_text, now_iso

BASE = "https://www.classcentral.com"

def search_url_for_topic(topic: str) -> str:
    # Example: https://www.classcentral.com/search?q=python
    return f"{BASE}/search?q={topic.replace(' ', '+')}"

def scrape_classcentral_from_search(page: Page, topic: str, max_items: int = 30):
    """
    Scrape course cards from a ClassCentral search results page.
    """
    # give the page some time to load results
    page.wait_for_timeout(5000)

    # each result card is inside a 'div' with data-name="course"
    cards = page.locator("li:has-text('Add to list')").element_handles()

    results = []
    seen_links = set()

    for i, card in enumerate(cards):
        if i >= max_items:
            break

        try:
            # title
            title_el = card.query_selector('h2, h3')
            title = norm_text(title_el.inner_text()) if title_el else ""

            # link
            link_el = card.query_selector('a')
            link = link_el.get_attribute("href") if link_el else ""
            if link and link.startswith("/"):
                link = BASE + link.split("?")[0]

            if not link or link in seen_links:
                continue
            seen_links.add(link)

            # rating (if available)
            rating_el = card.query_selector('[data-name="rating"]')
            rating = rating_el.inner_text().strip() if rating_el else ""

            # price text (often "Free", "Paid", etc.)
            price_el = card.query_selector('[data-name="price"]')
            price_text = price_el.inner_text().strip() if price_el else ""

            # provider or platform text
            provider_el = card.query_selector('[data-name="partner"]')
            provider = norm_text(provider_el.inner_text()) if provider_el else ""

            # small description / skills from the card text
            desc = card.inner_text()
            skills = simple_skills_from_text(desc)

            course = {
                "title": title,
                "platform": "classcentral",
                "provider": provider,
                "link": link,
                "price_text": price_text,
                "is_free": "free" in price_text.lower() if price_text else False,
                "rating": rating,
                "skills": skills,
                "topic": topic,
                "scraped_at": now_iso(),
            }

            results.append(course)

        except Exception:
            # skip any broken card
            continue

    return results
