from typing import List
import time
from playwright.sync_api import sync_playwright
from .base_scraper import BaseScraper
from ..models import JobOffer

class ElEmpleoScraper(BaseScraper):
    def search_jobs(self, query: str, location: str) -> List[JobOffer]:
        results = []
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=self.headless)
            page = browser.new_page()
            
            base_url = "https://www.elempleo.com/co/ofertas-empleo"
            search_url = f"{base_url}/{location}?trabajo={query}"
            
            print(f"Navigating to {search_url}")
            page.goto(search_url)
            
            try:
                page.wait_for_selector(".js-offer-title", timeout=10000)
            except:
                print("No results found or timeout.")
                return []

            # Extract basic info first to avoid stale elements
            basic_offers = []
            offer_elements = page.query_selector_all(".result-item")
            for offer in offer_elements[:10]: # Limit to 10
                try:
                    title_el = offer.query_selector(".js-offer-title")
                    company_el = offer.query_selector(".info-company-name")
                    
                    if title_el:
                        link = "https://www.elempleo.com" + title_el.get_attribute("href")
                        title = title_el.inner_text().strip()
                        company = company_el.inner_text().strip() if company_el else "Confidencial"
                        basic_offers.append({"title": title, "company": company, "url": link})
                except:
                    continue

            # Visit each offer to get description
            for offer_data in basic_offers:
                try:
                    print(f"  Visiting {offer_data['url']}...")
                    page.goto(offer_data['url'])
                    # Description is usually in .description-block or similar
                    # ElEmpleo structure varies, try generic selector
                    description = ""
                    try:
                        # Wait for description
                        page.wait_for_selector(".description-block", timeout=5000)
                        desc_el = page.query_selector(".description-block")
                        if desc_el:
                            description = desc_el.inner_text().strip()
                    except:
                        pass

                    # Extract Salary
                    salary = "Not specified"
                    try:
                        # ElEmpleo often has salary in a span with class 'info-salary' or similar in the list view, 
                        # but let's check the detail page too.
                        # In detail page: .salary-block or .js-salary
                        salary_el = page.query_selector(".salary-block") or page.query_selector(".js-salary")
                        if salary_el:
                            salary = salary_el.inner_text().strip()
                    except:
                        pass
                    
                    results.append(JobOffer(
                        title=offer_data['title'],
                        company=offer_data['company'],
                        location=location,
                        url=offer_data['url'],
                        source="El Empleo",
                        description=description,
                        salary=salary
                    ))
                    time.sleep(1) # Be nice
                except Exception as e:
                    print(f"Error visiting offer: {e}")

            browser.close()
        return results
