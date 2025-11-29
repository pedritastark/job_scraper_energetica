import time
from typing import List
from playwright.sync_api import sync_playwright
from .base_scraper import BaseScraper
from ..models import JobOffer

class LinkedinScraper(BaseScraper):
    def search_jobs(self, query: str, location: str) -> List[JobOffer]:
        results = []
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=self.headless)
            page = browser.new_page()
            
            # LinkedIn Guest Job Search URL
            # https://www.linkedin.com/jobs/search?keywords=...&location=...
            q_encoded = query.replace(" ", "%20")
            l_encoded = location.replace(" ", "%20")
            search_url = f"https://www.linkedin.com/jobs/search?keywords={q_encoded}&location={l_encoded}&position=1&pageNum=0"
            
            print(f"Navigating to {search_url}")
            page.goto(search_url)
            
            try:
                # Wait for the job list to load
                page.wait_for_selector(".jobs-search__results-list", timeout=10000)
                
                # Scroll a bit to trigger lazy loading if needed
                page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                time.sleep(2) 
            except:
                print("No results found or timeout on LinkedIn.")
                return []

            # Extract data
            # Selectors for guest view (subject to change)
            # List items: li
            # Title: h3.base-search-card__title
            # Company: h4.base-search-card__subtitle
            # Location: span.job-search-card__location
            # Link: a.base-card__full-link
            
            job_cards = page.query_selector_all("li")
            
            for card in job_cards[:15]: # Limit to 15
                try:
                    title_el = card.query_selector(".base-search-card__title")
                    company_el = card.query_selector(".base-search-card__subtitle")
                    location_el = card.query_selector(".job-search-card__location")
                    link_el = card.query_selector("a.base-card__full-link")
                    
                    if not title_el or not link_el:
                        continue
                        
                    title = title_el.inner_text().strip()
                    company = company_el.inner_text().strip() if company_el else "Confidencial"
                    loc = location_el.inner_text().strip() if location_el else location
                    link = link_el.get_attribute("href")
                    
                    # Clean up link (remove tracking params)
                    if "?" in link:
                        link = link.split("?")[0]

                    # Try to find salary if visible in card metadata
                    salary = "Not specified"
                    try:
                        # Sometimes appears in .job-search-card__salary-info
                        salary_el = card.query_selector(".job-search-card__salary-info")
                        if salary_el:
                            salary = salary_el.inner_text().strip()
                    except:
                        pass

                    results.append(JobOffer(
                        title=title,
                        company=company,
                        location=loc,
                        url=link,
                        source="LinkedIn",
                        salary=salary
                    ))
                except Exception as e:
                    # Some list items might not be job cards (e.g. ads)
                    continue
            
            browser.close()
        return results
