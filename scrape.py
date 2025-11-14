# scrape.py
import sys
import time
from playwright.sync_api import sync_playwright
from utils.db import upsert_courses
from scrapers.udemy_scraper import search_url_for_topic as udemy_search_url, scrape_udemy_from_search
from scrapers.coursera_scraper import search_url_for_topic as coursera_search_url, scrape_coursera_from_search


def is_url(s):
    return s.startswith("http://") or s.startswith("https://")


def detect_platform_from_url(url):
    if "udemy.com" in url:
        return "udemy"
    if "coursera.org" in url:
        return "coursera"
    return None


def run_scrape(query, max_items_per_site=30, headless=True):

    all_courses = []

    with sync_playwright() as p:

        # ⭐ Use real Chrome channel for best compatibility
        try:
            browser = p.chromium.launch(channel="chrome", headless=headless)
        except:
            browser = p.chromium.launch(headless=headless)

        page = browser.new_page()

        # ⭐ Set real browser user-agent
        page.set_extra_http_headers({
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36"
        })

        # ********************************************************************************
        # URL-based scrape
        # ********************************************************************************
        if is_url(query):
            platform = detect_platform_from_url(query)

            page.goto(query, timeout=60000, wait_until="domcontentloaded")
            page.wait_for_timeout(5000)   # Wait for JS cards to load

            if platform == "udemy":
                courses = scrape_udemy_from_search(page, topic=query, max_items=max_items_per_site)
                all_courses.extend(courses)

            elif platform == "coursera":
                courses = scrape_coursera_from_search(page, topic=query, max_items=max_items_per_site)
                all_courses.extend(courses)

            else:
                print("Unknown URL platform. Supported: Udemy / Coursera.")

        # ********************************************************************************
        # TOPIC-based scrape (search both Udemy & Coursera)
        # ********************************************************************************
        else:
            topic = query

            # ------- UDEMY --------
            try:
                u_url = udemy_search_url(topic)

                print(f"\n[+] Searching Udemy for: {topic}")
                page.goto(u_url, timeout=60000, wait_until="domcontentloaded")
                page.wait_for_timeout(5000)

                udemy_courses = scrape_udemy_from_search(page, topic=topic, max_items=max_items_per_site)
                print(f"[Udemy] Found: {len(udemy_courses)}")
                all_courses.extend(udemy_courses)

            except Exception as e:
                print("[Udemy] Error:", e)

            time.sleep(2)

            # ------- COURSERA --------
            try:
                c_url = coursera_search_url(topic)

                print(f"\n[+] Searching Coursera for: {topic}")
                page.goto(c_url, timeout=60000, wait_until="domcontentloaded")
                page.wait_for_timeout(5000)

                coursera_courses = scrape_coursera_from_search(page, topic=topic, max_items=max_items_per_site)
                print(f"[Coursera] Found: {len(coursera_courses)}")
                all_courses.extend(coursera_courses)

            except Exception as e:
                print("[Coursera] Error:", e)

        browser.close()

    # ⭐ Insert everything into Mongo
    result = upsert_courses(all_courses)
    print("\n----------------------------------------")
    print(f"Total scraped: {len(all_courses)}")
    print("MongoDB upsert result:", result)
    print("----------------------------------------")

    return all_courses, result


# Main
if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python scrape.py \"python\"")
        print("  python scrape.py \"https://www.udemy.com/...\"")
        sys.exit(1)

    q = sys.argv[1]
    max_items = int(sys.argv[2]) if len(sys.argv) >= 3 else 30
    headless = False if (len(sys.argv) >= 4 and sys.argv[3].lower() == "false") else True

    run_scrape(q, max_items_per_site=max_items, headless=headless)
