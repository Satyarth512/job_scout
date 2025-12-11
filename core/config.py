import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# API Configuration
LLM_API_KEY = os.getenv("LLM_API_KEY")
LLM_API_BASE = os.getenv("LLM_API_BASE")
LLM_MODEL = os.getenv("LLM_MODEL")

# Paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
AUTH_FILE = os.path.join(DATA_DIR, "auth.json")
RESUME_FILE = os.path.join(DATA_DIR, "resume.pdf")
CSV_FILE = os.path.join(DATA_DIR, "job_matches.csv")

# Search Settings
SEARCH_KEYWORDS = ["Backend Engineer", "SDE 2", "Software Development Engineer II", "Python Developer"]
MAX_JOBS_PER_KEYWORD = 100 # Increased to ensure we find enough matches
TARGET_MATCH_COUNT = 100    # Stop once we have this many suitable jobs saved
MIN_SUITABILITY_SCORE = 70
LinkedIn_URL = "https://www.linkedin.com"
SKILLS_GAP_CSV = os.path.join(DATA_DIR, "skills_gap_analysis.csv")
