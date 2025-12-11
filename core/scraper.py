from datetime import datetime
from pypdf import PdfReader
import os

from .browser import BrowserManager
from .llm_service import LLMService
from .storage import StorageManager
from .config import RESUME_FILE, SEARCH_KEYWORDS, MAX_JOBS_PER_KEYWORD, MIN_SUITABILITY_SCORE, TARGET_MATCH_COUNT

class JobScraper:
    def __init__(self):
        self.browser_manager = BrowserManager()
        self.total_matches_so_far = 0
    
    def read_resume(self):
        if not os.path.exists(RESUME_FILE):
            print(f"Resume not found at {RESUME_FILE}")
            return None
        try:
            reader = PdfReader(RESUME_FILE)
            text = ""
            for page in reader.pages:
                text += page.extract_text() + "\n"
            return text.strip()
        except Exception as e:
            print(f"Error reading PDF: {e}")
            return None

    def run(self):
        print(f"Starting Job Scout Scraper... Target: {TARGET_MATCH_COUNT} Matches.")
        
        resume_text = self.read_resume()
        if not resume_text:
            print("Cannot proceed without resume.")
            return

        print("Generating smart search keywords via LLM...")
        search_keywords = LLMService.suggest_search_keywords(resume_text)
        print(f"LLM Suggested Keywords: {search_keywords}")

        self.browser_manager.start(headless=False)
        page = self.browser_manager.page
        
        try:
            for keyword in search_keywords:
                if self.total_matches_so_far >= TARGET_MATCH_COUNT:
                    print(f"Target of {TARGET_MATCH_COUNT} matches reached! Stopping scraper.")
                    break

                print(f"\n=== Searching for: {keyword} ===")
                total_processed = 0
                current_start_offset = 0
                
                while total_processed < MAX_JOBS_PER_KEYWORD:
                    if self.total_matches_so_far >= TARGET_MATCH_COUNT:
                        break

                    print(f"  Loading Jobs (Offset: {current_start_offset})...")
                    
                    # Remote Filter = f_WT=2
                    encoded_keyword = keyword.replace(" ", "%20")
                    # Added f_TPR=r86400 to filter for "Past 24 Hours"
                    url = f"https://www.linkedin.com/jobs/search/?f_TPR=r86400&f_WT=2&keywords={encoded_keyword}&origin=JOB_SEARCH_PAGE_SEARCH_BUTTON&refresh=true&start={current_start_offset}"
                    
                    # Retry logic for navigation
                    for attempt in range(3):
                        try:
                            page.goto(url, timeout=60000)
                            break
                        except Exception as e:
                            print(f"  Connection error (attempt {attempt+1}): {e}")
                            self.browser_manager.human_delay(5, 10)
                            if attempt == 2:
                                print("  Skipping this batch due to persistent network errors.")
                                break
                    
                    self.browser_manager.human_delay(3, 5)
                    
                    # Scroll logic
                    print("  Scrolling to load items...")
                    last_count = 0
                    retries = 0
                    while retries < 2:
                        cards = page.locator(".job-card-container").all()
                        count = len(cards)
                        if count == last_count:
                            retries += 1
                        else:
                            retries = 0
                        last_count = count
                        page.mouse.wheel(0, 3000)
                        self.browser_manager.human_delay(1, 2)
                        
                        # Trigger lazy load
                        if cards:
                            try: cards[-1].scroll_into_view_if_needed()
                            except: pass

                    job_cards = page.locator(".job-card-container").all()
                    print(f"  Found {len(job_cards)} jobs on this page.")
                    
                    if len(job_cards) == 0:
                        print("  No more jobs found.")
                        break

                    for card in job_cards:
                        if self.total_matches_so_far >= TARGET_MATCH_COUNT:
                            break
                        if total_processed >= MAX_JOBS_PER_KEYWORD:
                            break
                        
                        try:
                            card.scroll_into_view_if_needed()
                            card.click()
                            self.browser_manager.human_delay(1.5, 3)
                            
                            # Extract Data
                            current_url = page.url
                            # If url is generic search, try to find the specific link
                            if "view" not in current_url:
                                try:
                                    link_el = card.locator("a.job-card-container__link").first
                                    if link_el.count():
                                        href = link_el.get_attribute("href")
                                        if href:
                                            current_url = f"https://www.linkedin.com{href}" if href.startswith("/") else href
                                except Exception as e:
                                    print(f"    -> Warning: Could not extract specific link: {e}")

                            # Fallback extraction for title/company using multiple selectors
                            title = "Unknown"
                            t_loc = page.locator(".job-details-jobs-unified-top-card__job-title h1")
                            if t_loc.count(): title = t_loc.inner_text()
                            else:
                                t_loc_alt = page.locator("#main h1").first
                                if t_loc_alt.count(): title = t_loc_alt.inner_text()
                            
                            company = "Unknown"
                            c_loc = page.locator(".job-details-jobs-unified-top-card__company-name")
                            if c_loc.count(): company = c_loc.inner_text()
                            
                            desc_loc = page.locator("#job-details")
                            desc = desc_loc.inner_text() if desc_loc.count() else ""
                            
                            # Extract Hiring Manager
                            hiring_manager = "Hiring Manager"
                            try:
                                # Try common selectors for hiring person
                                hirer_el = page.locator(".hirer-card__hirer-information a").first
                                if hirer_el.count():
                                    text = hirer_el.inner_text().strip()
                                    # Text might contain "firstname lastname\nTitle", we just want the name
                                    if text:
                                        hiring_manager = text.split("\n")[0]
                                elif page.locator(".jobs-poster__name").count():
                                     hiring_manager = page.locator(".jobs-poster__name").first.inner_text().strip()
                            except Exception:
                                pass # Keep default

                            print(f"[{total_processed+1}] Checking: {title} at {company} (Hirer: {hiring_manager})")
                            
                            # Analyze with LLM
                            res = LLMService.get_job_judgment(desc, resume_text, company, hiring_manager)
                            score = res.get('score', 0)
                            is_ai = res.get('is_ai_company', False)
                            is_remote_val = res.get('is_remote', False)
                            missing_skills = res.get('missing_skills', [])
                            
                            # Save criterias
                            is_match = False
                            if score >= MIN_SUITABILITY_SCORE:
                                # High score is good enough, AI company is a bonus
                                is_match = True
                                self.total_matches_so_far += 1
                                print(f"    -> MATCH #{self.total_matches_so_far} ({score})! AI: {is_ai}")
                            else:
                                print(f"    -> Skip ({score}). AI: {is_ai}")
                                # Save gap analysis for jobs that were close or relevant but low score
                                if score > 30: # Only track gaps for semi-relevant roles
                                     StorageManager.save_skills_gap({
                                        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                                        "role": title,
                                        "company": company,
                                        "score": score,
                                        "missing_skills": ", ".join(missing_skills),
                                        "link": current_url
                                     })

                            if is_match:
                                StorageManager.save_match({
                                    "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                                    "role": title,
                                    "company": company,
                                    "score": score,
                                    "suitable": True,
                                    "is_remote": is_remote_val,
                                    "is_ai_company": is_ai,
                                    "link": current_url,
                                    "reason": res.get('reason', 'No reason provided'),
                                    "cold_message": res.get('cold_message', '')
                                })
                                
                        except Exception as e:
                            print(f"    -> Error checking job: {e}")
                        
                        total_processed += 1
                        
                    current_start_offset += 25
                    self.browser_manager.human_delay(2, 4)

        finally:
            self.browser_manager.stop()
