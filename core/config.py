import os

# API Configuration
MINIMAX_API_KEY = "eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9.eyJHcm91cE5hbWUiOiJEaXdha2FyIFBhdGVsIiwiVXNlck5hbWUiOiJEaXdha2FyIFBhdGVsIiwiQWNjb3VudCI6IiIsIlN1YmplY3RJRCI6IjE5ODYyOTA2MDIwNjAyOTI1ODAiLCJQaG9uZSI6IiIsIkdyb3VwSUQiOiIxOTg2MjkwNjAyMDU2MDk0MTgwIiwiUGFnZU5hbWUiOiIiLCJNYWlsIjoic2F0eWFwYXRlbGRpd2FrYXJAZ21haWwuY29tIiwiQ3JlYXRlVGltZSI6IjIwMjUtMTItMTEgMDE6MzU6MzAiLCJUb2tlblR5cGUiOjEsImlzcyI6Im1pbmltYXgifQ.E2uZnzJ7OaN0mp2Q0usSGw_bYK0ZhTPGqbNcoWoh7RYFnZoeIih5wi7u53xS0zKWeDPPxv_d2dEh-PV-mogolF4ckl-8iK13FJdwyvLmIRe3mGs35VNK3ioOv0875fXTGzKPrDf5-eX0G2SEF9mMBIFlHprlyPOCI0pp0Lji2ob8Cnxl9OhMOVW-XUkHq5tpKNuHsXHRimhP4vZvRI4IlniE-bbTa-cTSqI34WaQM5Bq12DOkcaEdd2OnTZ_idE3uCqM-IiYWYll-4oMhlzBVaFnmWP5AtM1p-PPxXU1MX70gCWVItTQ81FpCKe82nk04eVP3TXZkBvA8_9fzwad0w"
MINIMAX_API_BASE = "https://api.minimax.io/anthropic"
MINIMAX_MODEL = "MiniMax-M2"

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
