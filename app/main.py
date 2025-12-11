import os
import pandas as pd
from fastapi import FastAPI, Request
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse

# Import config and LLM service properly
from core.config import CSV_FILE, SKILLS_GAP_CSV
from core.llm_service import LLMService
from core.db import db_manager, JobMatch, SkillsGap

app = FastAPI(title="AI Job Scout")

# Resolve paths relative to this file
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(BASE_DIR, "static")
TEMPLATES_DIR = os.path.join(BASE_DIR, "templates")

# Mount static files
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

# Templates
templates = Jinja2Templates(directory=TEMPLATES_DIR)

def get_job_matches():
    """Fetch jobs from Postgres DB"""
    try:
        session = db_manager.get_session()
        matches = session.query(JobMatch).order_by(JobMatch.timestamp.desc()).all()
        
        jobs = []
        for m in matches:
            jobs.append({
                "company": m.company,
                "role": m.role,
                "score": int(m.score) if m.score else 0,
                "suitable": str(m.suitable),
                "is_remote": str(m.is_remote),
                "is_ai_company": str(m.is_ai_company),
                "link": m.link,
                "timestamp": str(m.timestamp),
                "reason": m.reason,
                "cold_message": m.cold_message
            })
        session.close()
        return jobs
    except Exception as e:
        print(f"Error reading DB: {e}")
        return []

@app.put("/api/jobs/{job_id}/status")
async def update_job_status(job_id: int, status_update: dict):
    try:
        session = db_manager.get_session()
        job = session.query(JobMatch).filter(JobMatch.id == job_id).first()
        if not job:
            session.close()
            return {"error": "Job not found"}
        
        job.status = status_update.get("status", "NEW")
        session.commit()
        session.close()
        return {"success": True}
    except Exception as e:
        return {"error": str(e)}

@app.get("/api/skills-analysis")
async def analyze_skills():
    try:
        session = db_manager.get_session()
        
        # 1. Fetch Skills Gaps for LLM Analysis
        gaps = session.query(SkillsGap).all()
        missing_list = [g.missing_skills for g in gaps if g.missing_skills]
        
        # 2. Calculate Job Metrics
        # Count all jobs (matches + gaps/skips if we recorded them as matches, but primarily matches)
        total_matches = session.query(JobMatch).count()
        ai_matches = session.query(JobMatch).filter(JobMatch.is_ai_company == True).count()
        non_ai_matches = total_matches - ai_matches
        
        session.close()
        
        stats = {
            "total_jobs": total_matches,
            "ai_jobs": ai_matches,
            "non_ai_jobs": non_ai_matches
        }
        
        if not missing_list:
             return {"error": "No skills gap data collected yet in DB.", "stats": stats}
        
        # LLM Analysis
        result = LLMService.analyze_skills_gap(missing_list)
        
        # Merge stats into result
        result["stats"] = stats
        return result
    except Exception as e:
        return {"error": str(e)}

@app.get("/analysis", response_class=HTMLResponse)
async def analysis_page(request: Request):
    return templates.TemplateResponse("analysis.html", {"request": request})

@app.get("/board", response_class=HTMLResponse)
async def read_board(request: Request):
    session = db_manager.get_session()
    matches = session.query(JobMatch).order_by(JobMatch.timestamp.desc()).all()
    session.close()

    # Calculate Stats for the board header
    total = len(matches)
    ai_count = sum(1 for m in matches if m.is_ai_company)
    remote_count = sum(1 for m in matches if m.is_remote)
    
    stats = {"total": total, "ai": ai_count, "remote": remote_count}
    
    # Organize jobs by status
    columns = {
        "NEW": [],
        "APPLIED": [],
        "INTERVIEW": [],
        "OFFER": [],
        "REJECTED": []
    }
    
    for m in matches:
        status = m.status if m.status else "NEW"
        if status not in columns:
            status = "NEW"
        
        columns[status].append({
            "id": m.id,
            "company": m.company,
            "role": m.role,
            "score": int(m.score) if m.score else 0,
            "suitable": str(m.suitable),
            "is_remote": str(m.is_remote),
            "is_ai_company": str(m.is_ai_company),
            "link": m.link,
            "timestamp": str(m.timestamp),
            "reason": m.reason,
            "cold_message": m.cold_message,
            "status": status
        })

    return templates.TemplateResponse("board.html", {
        "request": request,
        "columns": columns,
        "stats": stats
    })
    
@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    return await read_board(request)

@app.post("/api/jobs/{job_id}/tailor")
async def tailor_resume_endpoint(job_id: int):
    try:
        session = db_manager.get_session()
        job = session.query(JobMatch).filter(JobMatch.id == job_id).first()
        if not job:
            session.close()
            return {"error": "Job not found"}
        
        # Read Resume Text
        resume_text = ""
        try:
            from pypdf import PdfReader
            reader = PdfReader(os.path.join(BASE_DIR, "../data/resume.pdf"))
            for page in reader.pages:
                resume_text += page.extract_text()
        except Exception as e:
            print(f"Error reading PDF: {e}")
            session.close()
            return {"error": f"Could not read resume.pdf: {e}"}

        # Call LLM
        tailored_content = LLMService.tailor_resume(
            resume_text=resume_text,
            job_role=job.role,
            company=job.company,
            match_reason=job.reason
        )
        
        session.close()
        return {"content": tailored_content}
    except Exception as e:
        return {"error": str(e)}

@app.post("/api/jobs/{job_id}/research")
async def research_company_endpoint(job_id: int):
    try:
        session = db_manager.get_session()
        job = session.query(JobMatch).filter(JobMatch.id == job_id).first()
        if not job:
            session.close()
            return {"error": "Job not found"}
        
        # 1. Check Cache
        if job.research_info:
            session.close()
            return {"content": job.research_info}
            
        from core.researcher import CompanyResearcher
        
        # 2. Gather raw data (Cache Miss)
        raw_data = await CompanyResearcher.search_and_gather(job.company)
        
        # 3. Summarize
        summary = LLMService.generate_research_summary(job.company, raw_data)
        
        # 4. Save to DB
        job.research_info = summary
        session.commit()
        
        session.close()
        return {"content": summary}
    except Exception as e:
        return {"error": str(e)}



# Redefining properly 
from fastapi import UploadFile, File

@app.post("/api/upload-resume")
async def upload_resume(resume: UploadFile = File(...)):
    try:
        if not resume.filename.endswith(".pdf"):
            return {"error": "Only PDF files are allowed."}
            
        from core.config import RESUME_FILE
        content = await resume.read()
        
        # Ensure dir exists
        os.makedirs(os.path.dirname(RESUME_FILE), exist_ok=True)
        
        with open(RESUME_FILE, "wb") as f:
            f.write(content)
            
        return {"status": "success", "message": "Resume updated successfully."}
    except Exception as e:
        return {"error": str(e)}

SETTINGS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../data/settings.json")

@app.get("/api/settings")
async def get_settings():
    import json
    try:
        if os.path.exists(SETTINGS_FILE):
            with open(SETTINGS_FILE, "r") as f:
                return json.load(f)
        return {}
    except Exception as e:
        return {"error": str(e)}

@app.post("/api/settings")
async def save_settings(request: Request):
    import json
    try:
        data = await request.json()
        os.makedirs(os.path.dirname(SETTINGS_FILE), exist_ok=True)
        with open(SETTINGS_FILE, "w") as f:
            json.dump(data, f, indent=2)
        return {"status": "success"}
    except Exception as e:
        return {"error": str(e)}

@app.post("/api/trigger-scrape")
async def trigger_scrape_endpoint(request: Request):
    """
    Manually triggers the Temporal Workflow to scrape jobs instantly.
    Accepts JSON body: { "excluded_companies": "...", "allowed_titles": "...", "excluded_keywords": "..." }
    """
    try:
        from temporalio.client import Client
        from temporal.workflows import ScraperWorkflow
        import uuid
        
        data = await request.json()
        filters = {
            "excluded_companies": data.get("excluded_companies", ""),
            "allowed_titles": data.get("allowed_titles", ""),
            "excluded_keywords": data.get("excluded_keywords", "")
        }
        
        client = await Client.connect("localhost:7233")
        
        run_id = str(uuid.uuid4())
        handle = await client.start_workflow(
            ScraperWorkflow.run,
            args=[True, filters], # headless=True, filters
            id=f"manual-scrape-{run_id}",
            task_queue="job-scout-queue",
        )
        
        return {"status": "started", "workflow_id": handle.id, "run_id": handle.result_run_id}
    except Exception as e:
        print(f"Trigger scrape error: {e}")
        # Fallback if temporal is not reachable or fails
        return {"error": str(e)}

@app.get("/logs", response_class=HTMLResponse)
async def logs_page(request: Request):
    return templates.TemplateResponse("logs.html", {"request": request})

@app.get("/api/clickhouse/logs")
async def get_clickhouse_logs():
    try:
        from core.logger import logger
        client = logger.get_client()
        if not client:
             return []
        
        # Query last 100 logs
        result = client.query("SELECT timestamp, level, source, message FROM job_scout_logs ORDER BY timestamp DESC LIMIT 100")
        
        logs = []
        for row in result.result_rows:
            logs.append({
                "timestamp": row[0].isoformat(),
                "level": row[1],
                "source": row[2],
                "message": row[3]
            })
        return logs
    except Exception as e:
        print(f"Error fetching logs: {e}")
        return []

@app.post("/api/stop-scrape")
async def stop_scrape_endpoint():
    try:
        from temporalio.client import Client
        client = await Client.connect("localhost:7233")
        
        # List open workflows (this is a simplified approach, ideally query by type)
        async for workflow in client.list_workflows('ExecutionStatus="Running"'):
            handle = client.get_workflow_handle(workflow.id, run_id=workflow.run_id)
            await handle.terminate(reason="User stopped from Dashboard")
            
        # FORCE KILL: Kill any lingering Headless Chrome processes on the host
        # This ensures the local scraper stops immediately even if the Python thread hangs
        import subprocess
        try:
            subprocess.run(["pkill", "-f", "headless_shell"], check=False)
            subprocess.run(["pkill", "-f", "chrome"], check=False)
        except Exception:
            pass
            
        return {"status": "stopped", "message": "Termination signal sent to Workflow & Browser processes killed."}
    except Exception as e:
        return {"status": "error", "message": str(e)}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
