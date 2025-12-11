import sys
import os

# Add project root to path so we can import 'core'
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.scraper import JobScraper

if __name__ == "__main__":
    scraper = JobScraper()
    scraper.run()
