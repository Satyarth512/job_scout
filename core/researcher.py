from playwright.async_api import async_playwright
import asyncio

class CompanyResearcher:
    @staticmethod
    async def search_and_gather(company_name: str):
        """
        Uses Playwright to search for recent news and info about the company.
        """
        search_query = f"{company_name} company funding news engineering culture tech stack"
        url = f"https://duckduckgo.com/?q={search_query.replace(' ', '+')}&t=h_&ia=web"
        
        results_text = ""
        
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            page = await browser.new_page()
            
            try:
                await page.goto(url, timeout=10000)
                await page.wait_for_load_state("domcontentloaded")
                
                # Extract search result snippets (specific to DDG structure)
                # Usually results are in 'article' or specific classes, but getting body text is a safe fallback for LLM
                # targeted selector for DDG results: .react-results--main
                
                # Let's try to get specific snippet elements to avoid garbage
                snippets = await page.locator(".result__body").all_inner_texts()
                
                if not snippets:
                     # Fallback for different DDG layout
                     snippets = await page.locator(".result__snippet").all_inner_texts()

                if not snippets:
                    # Ultimate fallback: just get some body text
                    content = await page.inner_text("body")
                    results_text = content[:4000] # Limit char count
                else:
                    results_text = "\n".join(snippets[:8]) # Top 8 results
                    
            except Exception as e:
                print(f"Research error: {e}")
                results_text = f"Could not fetch live data. Error: {str(e)}"
            finally:
                await browser.close()
                
        return results_text
