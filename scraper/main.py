import argparse
import pandas as pd
from typing import List
from scraper.scrapers import ElEmpleoScraper, ComputrabajoScraper, LinkedinScraper
from scraper.models import JobOffer
from scraper.analysis import RelevanceScorer, ExperienceFilter, IrrelevantRoleFilter

def main():
    parser = argparse.ArgumentParser(description="Job Scraper for Energy Systems Engineering")
    parser.add_argument("--keywords", type=str, default="Sistemas Energéticos,Energías Renovables,Eficiencia Energética,Mercados de Energía,Sistemas de Potencia,Energy Systems,Renewable Energy,Energy Markets", help="Comma separated keywords")
    parser.add_argument("--location", type=str, default="Bogota", help="Location to search")
    parser.add_argument("--headless", action="store_true", help="Run in headless mode")
    
    args = parser.parse_args()
    
    keywords = [k.strip() for k in args.keywords.split(",")]
    location = args.location
    
    all_offers: List[JobOffer] = []
    
    # Initialize scrapers and analysis
    scrapers = [
        ElEmpleoScraper(headless=args.headless),
        ComputrabajoScraper(headless=args.headless),
        LinkedinScraper(headless=args.headless)
    ]
    
    relevance_scorer = RelevanceScorer()
    experience_filter = ExperienceFilter()
    irrelevant_filter = IrrelevantRoleFilter()
    
    print(f"Starting scrape for keywords: {keywords} in {location}")
    
    for scraper in scrapers:
        for keyword in keywords:
            print(f"Scraping {scraper.__class__.__name__} for '{keyword}'...")
            try:
                offers = scraper.search_jobs(keyword, location)
                print(f"Found {len(offers)} raw offers.")
                
                for offer in offers:
                    # Calculate relevance
                    offer.relevance_score = relevance_scorer.score(offer.description)
                    
                    # Filter by experience (optional: we can just flag them, but user asked to filter)
                    # Let's keep them but maybe add a flag, or filter strict?
                    # User said "filtres lso trabajos", implying removal.
                    if not experience_filter.filter(offer):
                        print(f"  Skipping '{offer.title}' due to experience > 6 months")
                        continue
                        
                    if not irrelevant_filter.filter(offer):
                        print(f"  Skipping '{offer.title}' due to irrelevant role keywords")
                        continue            
                    
                    all_offers.append(offer)
                        
            except Exception as e:
                print(f"Error scraping {scraper.__class__.__name__}: {e}")
                
    # Save results
    if all_offers:
        # Sort by relevance
        all_offers.sort(key=lambda x: x.relevance_score, reverse=True)
        
        df = pd.DataFrame([o.to_dict() for o in all_offers])
        print("\n--- Results (Top 5 by Relevance) ---")
        print(df[["title", "company", "relevance_score"]].head())
        
        filename = "jobs.csv"
        df.to_csv(filename, index=False)
        print(f"\nSaved {len(all_offers)} offers to {filename}")
    else:
        print("No offers found.")

if __name__ == "__main__":
    main()
