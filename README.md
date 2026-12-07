# FounderReach AI

An AI-powered startup discovery and personalized founder outreach platform focused on helping job seekers discover relevant startups in India.

## Features

- Startup discovery and browsing
- Founder and startup information
- Matching based on user profiles and preferences
- Personalized outreach email assistance
- Startup dataset integration

## Tech Stack

**Frontend:** React.js, Vite, JavaScript, CSS

**Backend:** Python, FastAPI

**Data:** CSV startup dataset and backend database

## Project Structure

```text
founderreach-ai/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── database.py
│   │   ├── models/
│   │   └── routers/
│   ├── scripts/
│   └── requirements.txt
├── data/
│   └── startups.csv
├── frontend/
│   ├── src/
│   └── package.json
└── .gitignore
```

## Local Setup

### 1. Clone the repository

```bash
git clone https://github.com/uniqueasmita/founderreach-ai.git
cd founderreach-ai
```

### 2. Backend setup

```bash
cd backend
python -m venv venv
```

Activate the environment on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Start the backend:

```bash
uvicorn app.main:app --reload
```

### 3. Frontend setup

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Open the local frontend URL shown in the terminal.

## Dataset

The project includes a startup dataset in `data/startups.csv`.

## Notes

- Keep credentials and environment variables private.
- The local database is excluded from the Git repository.
- Do not send real outreach emails to founders during the assignment.

## Repository

https://github.com/uniqueasmita/founderreach-ai
