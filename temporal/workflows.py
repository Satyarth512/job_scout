from datetime import timedelta
from temporalio import workflow

with workflow.unsafe.imports_passed_through():
    from temporal.activities import scrape_linkedin_jobs

@workflow.defn
class ScraperWorkflow:
    @workflow.run
    async def run(self, headless: bool = True, filters: dict = None) -> str:
        workflow.logger.info(f"Scraper workflow started with filters: {filters}")
        
        result = await workflow.execute_activity(
            scrape_linkedin_jobs,
            args=[headless, filters],
            start_to_close_timeout=timedelta(minutes=30)
        )
        
        return result
