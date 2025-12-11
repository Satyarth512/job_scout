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

@app.get("/api/skills-analysis")
async def analyze_skills():
    try:
        session = db_manager.get_session()
        gaps = session.query(SkillsGap).all()
        # Collect all missing skills strings and join them
        missing_list = [g.missing_skills for g in gaps if g.missing_skills]
        session.close()
        
        if not missing_list:
             return {"error": "No skills gap data collected yet in DB."}
        
        # If list is small, analysis won't be great but still works
        result = LLMService.analyze_skills_gap(missing_list)
        return result
    except Exception as e:
        return {"error": str(e)}

@app.get("/api/skills-analysis")
async def analyze_skills():
    if not os.path.exists(SKILLS_GAP_CSV):
        return {"error": "No skills gap data collected yet. Scraper needs to find some non-matching jobs first."}
    
    try:
        df = pd.read_csv(SKILLS_GAP_CSV)
        # Collect all missing skills strings and join them
        missing_list = df["missing_skills"].dropna().tolist()
        
        # If list is small, analysis won't be great but still works
        result = LLMService.analyze_skills_gap(missing_list)
        return result
    except Exception as e:
        return {"error": str(e)}

@app.get("/analysis", response_class=HTMLResponse)
async def analysis_page(request: Request):
    return templates.TemplateResponse("analysis.html", {"request": request})

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    jobs = get_job_matches()
    
    total_jobs = len(jobs)
    ai_jobs = sum(1 for j in jobs if str(j.get('is_ai_company')).lower() == 'true')
    remote_jobs = sum(1 for j in jobs if str(j.get('is_remote')).lower() == 'true')
    
    return templates.TemplateResponse("index.html", {
        "request": request,
        "jobs": jobs,
        "stats": {
            "total": total_jobs,
            "ai": ai_jobs,
            "remote": remote_jobs
        }
    })

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
