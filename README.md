# AI Job Scout 🕵️‍♂️

**AI Job Scout** is an intelligent, automated job application tracking and scraping system. It leverages **Temporal.io** for robust workflow management, **Playwright** for scraping LinkedIn, and **LLMs (Large Language Models)** to evaluate job suitability against your resume.

## 🚀 Features

-   **Automated Scraping**: Periodically scrapes LinkedIn for jobs matching your criteria.
-   **Smart Filtering**:
    -   **Pre-Filter**: Exclude specific companies (e.g., Service-based) and non-relevant titles.
    -   **AI Analysis**: Users LLMs to score job descriptions against your resume.
-   **Dashboard UI**: A Kanban-style board to track jobs (New, Applied, Interview, Offer).
-   **Resume Tailoring**: AI-powered resume rewriting for specific job descriptions.
-   **Cold Message Generation**: Auto-drafts personalized outreach messages to hiring managers.
-   **Dynamic Configuration**: Manage excludes and keywords directly from the UI.
-   **Robust Architecture**: Built with FastAPI, Temporal, PostgreSQL, and ClickHouse.

## 🛠️ Tech Stack

-   **Backend**: Python, FastAPI
-   **Orchestration**: Temporal.io
-   **Scraping**: Playwright
-   **Database**: PostgreSQL (App Data), ClickHouse (Logs)
-   **LLM Integration**: LiteLLM (Supports OpenAI, Groq, Anthropic, etc.)
-   **Frontend**: HTML5, Vanilla JS, CSS (Kanban Board)

## 📋 Prerequisites

-   Docker & Docker Compose
-   Python 3.10+
-   LinkedIn Account (for scraping)

## ⚡ Quick Start

### 1. Clone the Repository
```bash
git clone https://github.com/your-repo/job_scout.git
cd job_scout
```

### 2. Environment Setup
Create a `.env` file from the example:
```bash
cp .env.example .env
```
Edit `.env` to add your LLM API Key (e.g., OpenAI, Groq).

### 3. Install Dependencies
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
playwright install
```

### 4. Authenticate LinkedIn
To allow the scraper to access LinkedIn, you need to generate a session cookie file:
```bash
python scripts/login.py
```
Follow the prompts to log in. This saves `auth.json` to the `data/` directory.

### 5. Start Services
Run the entire stack (Database, Temporal, UI, Worker) using Make:
```bash
make start
```
This will:
- Start Docker containers (Postgres, Temporal, ClickHouse).
- Start the Temporal Worker (background process).
- Start the UI Dashboard.

### 6. Access Dashboard
Open **[http://localhost:8000](http://localhost:8000)** in your browser.

## 🎮 Usage

1.  **Upload Resume** (Optional): Use the "Start Scraper" modal to upload your latest PDF resume.
2.  **Configure Filters**: Click "Start Scraper" and set:
    -   **Excluded Companies**: Companies you want to avoid (e.g., "TCS, Infosys").
    -   **Allowed Titles**: Specific roles you want (e.g., "Backend Engineer").
3.  **Run Scraper**: Click "Start Scraper". The process runs in the background via Temporal.
4.  **Review Jobs**:
    -   **View**: Click a card to see the AI's reasoning and missing skills.
    -   **Move**: Drag and drop cards to update status (e.g., to "Applied").
    -   **Cold Msg**: Click "Msg" to copy a generated cold message.

## 📂 Project Structure

```
job_scout/
├── app/                 # FastAPI Backend & UI Templates
├── core/                # Core Logic (Scraper, LLM, Database)
├── data/                # Local data storage (Resume, Auth, SQLite/JSON if used)
├── scripts/             # Utility scripts (Login, Verify)
├── temporal/            # Temporal Workflows & Activities
├── docker-compose.yml   # Infrastructure setup
├── Makefile             # Command shortcuts
└── requirements.txt     # Python Dependencies
```

## 🤝 Contributing

Contributions are welcome! Please follow these steps:
1.  Fork the repository.
2.  Create a feature branch (`git checkout -b feature/AmazingFeature`).
3.  Commit your changes (`git commit -m 'Add some AmazingFeature'`).
4.  Push to the branch (`git push origin feature/AmazingFeature`).
5.  Open a Pull Request.

## 📄 License

Distributed under the MIT License. See `LICENSE` for more information.

*** Test***

