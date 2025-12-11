import time
import random
import os
from playwright.sync_api import sync_playwright, Playwright
from .config import AUTH_FILE, LinkedIn_URL

class BrowserManager:
    def __init__(self):
        self.browser = None
        self.context = None
        self.page = None
        self.playwright = None

    def start(self, headless=False):
        self.playwright = sync_playwright().start()
        self.browser = self.playwright.chromium.launch(headless=headless)
        
        if os.path.exists(AUTH_FILE):
            print(f"Loading session from {AUTH_FILE}")
            self.context = self.browser.new_context(storage_state=AUTH_FILE)
        else:
            print("No auth file found. Starting fresh session.")
            self.context = self.browser.new_context()
            
        self.page = self.context.new_page()

    def stop(self):
        if self.context:
            self.context.close()
        if self.browser:
            self.browser.close()
        if self.playwright:
            self.playwright.stop()

    def human_delay(self, min_seconds=1.5, max_seconds=3.5):
        time.sleep(random.uniform(min_seconds, max_seconds))

    def navigate_to_linkedin(self):
        self.page.goto(LinkedIn_URL)
        self.human_delay()

    def login(self, email, password):
        """Perform manual login and save state."""
        print("Navigating to login...")
        self.page.goto(LinkedIn_URL)
        self.human_delay()

        try:
             # Click sign in CTA if present
            signin_cta = self.page.locator("[data-test-id=\"home-hero-sign-in-cta\"]")
            if signin_cta.is_visible():
                signin_cta.click()
                self.human_delay()
            
            print("Entering credentials...")
            self.page.get_by_role("textbox", name="Email or phone").press_sequentially(email, delay=100)
            self.human_delay()
            self.page.get_by_role("textbox", name="Email or phone").press("Tab")
            
            self.page.get_by_role("textbox", name="Password").press_sequentially(password, delay=100)
            self.human_delay()
            
            self.page.get_by_role("button", name="Sign in", exact=True).click()
            print("Clicked Sign In. Waiting for navigation...")
            
            self.page.wait_for_url("**/feed/**", timeout=30000)
            print("Login successful.")
            
            # Save state
            self.context.storage_state(path=AUTH_FILE)
            print(f"Saved auth state to {AUTH_FILE}")
            
        except Exception as e:
            print(f"Login failed: {e}")
