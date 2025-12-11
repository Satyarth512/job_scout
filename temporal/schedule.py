import asyncio
from temporalio.client import Client, Schedule, ScheduleActionStartWorkflow, ScheduleSpec, ScheduleIntervalSpec, ScheduleState
from temporal.workflows import ScraperWorkflow
from datetime import timedelta

async def main():
    client = await Client.connect("localhost:7233")
    
    # Schedule: Run every 6 hours
    # or specifically at 9am: ScheduleSpec(calendars=[ScheduleCalendarSpec(hour=9)])
    # For demo: every 6 hours
    
    schedule_id = "job-scout-daily-scrape"
    
    try:
        # Check if exists, delete if so (to update)
        handle = client.get_schedule_handle(schedule_id)
        await handle.delete()
        print(f"Existing schedule '{schedule_id}' deleted.")
    except Exception:
        pass

    await client.create_schedule(
        schedule_id,
        Schedule(
            action=ScheduleActionStartWorkflow(
                ScraperWorkflow.run,
                True, # headless=True
                id="scraper-workflow-run",
                task_queue="job-scout-queue",
            ),
            spec=ScheduleSpec(
                intervals=[ScheduleIntervalSpec(every=timedelta(hours=6))]
            ),
            state=ScheduleState(note="Active"), # Fixed: Use ScheduleState
        ),
    )
    
    print(f"Schedule '{schedule_id}' created. Will run every 6 hours.")
    
    # Trigger one run immediately for testing
    print("Triggering immediate run...")
    handle = client.get_schedule_handle(schedule_id)
    await handle.trigger()

if __name__ == "__main__":
    asyncio.run(main())
