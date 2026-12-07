# FounderReach AI

FounderReach AI is a startup discovery and personalized founder outreach platform designed to help job seekers find relevant startups in India and connect with their founders.

The goal is to make startup discovery, profile-based matching and personalized professional outreach easier through one platform.

## Live Application

**Frontend:** https://founderreach-ai-nine.vercel.app/

**Backend API:** https://founderreach-ai-jary.onrender.com/

**API Documentation:** https://founderreach-ai-jary.onrender.com/docs

## Features

- **Startup Discovery:** Explore startups and search by company name, industry and description.
- **Founder Information:** Browse founder profiles and available company information.
- **Professional Profile:** Create and manage a profile with education, skills, projects and career goals.
- **AI-Based Matching:** Find relevant startup and founder opportunities based on profile information.
- **Email Studio:** Generate, edit, copy and save personalized outreach email drafts.
- **Outreach Tracking:** Manage saved drafts and track outreach statuses, including follow-ups.
- **Responsive Design:** Access the application through desktop, tablet and mobile devices.

## Tech Stack

**Frontend**
- React.js
- Vite
- JavaScript
- CSS
- Axios
- Lucide React

**Backend**
- Python
- FastAPI
- SQLAlchemy

**Database and Data**
- SQLite
- CSV startup dataset

**Matching**
- Scikit-learn
- TF-IDF
- Cosine Similarity

**Deployment and Version Control**
- Vercel (Frontend)
- Render (Backend)
- Git and GitHub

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
│   │   └── seed_startups.py
│   └── requirements.txt
├── data/
│   └── startups.csv
├── frontend/
│   ├── src/
│   ├── package.json
│   └── vite.config.js
└── .gitignore
```

## Local Setup

### Prerequisites

- Python 3.10 or later
- Node.js and npm
- Git

### 1. Clone the repository

```bash
git clone https://github.com/uniqueasmita/founderreach-ai.git
cd founderreach-ai
```

### 2. Set up the backend

```bash
cd backend
python -m venv venv
```

Activate the virtual environment on Windows:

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

The backend will be available at:

`http://localhost:8000`

API documentation:

`http://localhost:8000/docs`

### 3. Set up the frontend

Open a separate terminal:

```bash
cd frontend
npm install
npm run dev
```

Open the local frontend URL displayed in your terminal.

## Dataset

The project includes a structured startup dataset in:

`data/startups.csv`

The dataset contains startup and associated founder information used by the application.

The current prototype includes 50 startup records and 50 founder records.

## Notes and Limitations

- The current dataset is a prototype dataset and is not automatically synchronized with external sources.
- Founder email discovery and verification are not integrated into the current version.
- Email generation uses the application's existing generation logic rather than a paid external AI API.
- The application prepares email drafts; users remain responsible for reviewing and sending them.
- The local SQLite database is excluded from the Git repository.
- The hosted demo uses the database configuration available on the backend deployment. Free hosting storage may not provide permanent persistence.
- Keep credentials and environment variables private.

## Future Improvements

- Expand and regularly update the startup database.
- Integrate verified founder contact discovery.
- Improve profile-based matching.
- Add more context-aware email personalization.
- Introduce follow-up reminders and enhanced outreach analytics.
- Improve scalability and persistent database infrastructure.

## Repository

https://github.com/uniqueasmita/founderreach-ai
