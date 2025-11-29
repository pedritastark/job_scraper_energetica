from typing import List
from playwright.sync_api import sync_playwright
from .base_scraper import BaseScraper
from ..models import JobOffer

class ComputrabajoScraper(BaseScraper):
    def search_jobs(self, query: str, location: str) -> List[JobOffer]:
        results = []
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=self.headless)
            page = browser.new_page()
            
            # Computrabajo URL structure: https://co.computrabajo.com/trabajo-de-[query]-en-[location]
            # Need to handle spaces in query/location
            q_slug = query.replace(" ", "-")
            l_slug = location.replace(" ", "-")
            search_url = f"https://co.computrabajo.com/trabajo-de-{q_slug}-en-{l_slug}"
            
            print(f"Navigating to {search_url}")
            page.goto(search_url)
            
            try:
                # Wait for results
                page.wait_for_selector("#offers_box", timeout=10000)
            except:
                print("No results found or timeout on Computrabajo.")
                return []

            # Extract data
            # Computrabajo uses article.box_offer
            offers = page.query_selector_all("article.box_offer")
            for offer in offers[:10]:
                try:
                    title_el = offer.query_selector("h2.fs18 a")
                    company_el = offer.query_selector("p.fs16.fc_base.mt5 a") or offer.query_selector("p.fs16.fc_base.mt5")
                    
                    title = title_el.inner_text().strip() if title_el else "N/A"
                    company = company_el.inner_text().strip() if company_el else "Confidencial"
                    link = "https://co.computrabajo.com" + title_el.get_attribute("href") if title_el else ""
                    
                    results.append(JobOffer(
                        title=title,
                        company=company,
                        location=location,
                        url=link,
                        source="Computrabajo"
                    ))
                except Exception as e:
                    print(f"Error parsing Computrabajo offer: {e}")
            
            browser.close()
        return results
