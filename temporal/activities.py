from temporalio import activity
from core.scraper import JobScraper
import asyncio

@activity.defn
async def scrape_linkedin_jobs(headless: bool = True, filters: dict = None) -> str:
    print(f"Activity: Starting Scraper (Headless: {headless}, Filters: {filters})")
    
    # We wrap the synchronous scraper in a thread because it uses sync Playwright
    # But wait, BrowserManager uses sync_playwright. 
    # Temporal activities are async. We can run sync blocking code in a thread.
    
    def run_sync_scraper():
        scraper = JobScraper()
        scraper.run(headless=headless, filters=filters)
        return f"Scraping completed. Matches found: {scraper.total_matches_so_far}"
    
    # run_in_executor to avoid blocking the asyncio loop
    loop = asyncio.get_running_loop()
    result = await loop.run_in_executor(None, run_sync_scraper)
    
    return result
