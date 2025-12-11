import asyncio
from temporalio.client import Client
from temporalio.worker import Worker
from temporal.activities import scrape_linkedin_jobs
from temporal.workflows import ScraperWorkflow

async def main():
    print("Starting Temporal Worker for JobScout...")
    
    # Connect to local Temporal server
    client = await Client.connect("localhost:7233")
    
    worker = Worker(
        client,
        task_queue="job-scout-queue",
        workflows=[ScraperWorkflow],
        activities=[scrape_linkedin_jobs]
    )
    
    print("Worker started. Waiting for tasks...")
    await worker.run()

if __name__ == "__main__":
    asyncio.run(main())
