# AI Resume Analyzer

A full stack web app that compares a resume (PDF) with a job description and shows a match score, the skills you already have, and the skills you are missing.

## Features
- Upload a resume as a PDF and paste any job description
- Extracts text from the PDF and finds known technical skills
- Calculates a match score from skill overlap and TF-IDF cosine similarity (NLP)
- Shows matched skills in green and missing skills in red
- Gives improvement suggestions (AI-written when an API key is set, otherwise a simple rule-based tip)
- Saves each analysis in the database

## How the score works
Final score = 70% skill overlap + 30% text similarity.
Skill overlap compares the skills in the resume with the skills in the job description. Text similarity uses TF-IDF and cosine similarity from scikit-learn.

## Tech Stack
- Backend: Python, Django, Django REST Framework, pypdf, scikit-learn
- Frontend: React, Axios, Vite
- Database: SQLite

## How to run

**Backend**
```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install Django djangorestframework django-cors-headers pypdf scikit-learn
python manage.py migrate
python manage.py runserver
```

**Frontend** (in a second terminal)
```bash
cd frontend
npm install
npm run dev
```

Open the address shown in the terminal (for example http://localhost:5173).

## Optional: AI-written suggestions
Set an API key before starting the backend:
```bash
export ANTHROPIC_API_KEY=your_key_here
```

## API
- `POST /api/analyze/` - upload `resume` (PDF) and `job_description` (text)
- `GET /api/history/` - last 10 analyses
