# AI Career Platform

An academic prototype for resume analysis, career direction, skill-gap discovery, job recommendations, and application tracking.

## Current Features

- User registration, login, logout, and protected pages
- Profile editing with LinkedIn and GitHub URLs
- PDF/text resume upload and local text extraction
- Rule-based skill extraction with normalized skill names
- Explainable project-defined ATS score from 0-100
- Reproducible scikit-learn Random Forest career prediction baseline
- Career match percentage, missing skills, and learning queue
- Demo job recommendations with search and save-to-tracker
- Application status, interview date, notes, edit, and delete
- Dashboard metrics and application pipeline chart
- Django admin support for profiles, resumes, and applications

## Technology

Python, Django, SQLite for local development, scikit-learn, pdfplumber, HTML, CSS, and vanilla JavaScript-ready templates. `mysqlclient` remains available for a future MySQL deployment.

## Run on Windows

```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
venv\Scripts\python.exe manage.py migrate
venv\Scripts\python.exe manage.py runserver 8001
```

Open http://127.0.0.1:8001/.

Create an administrator with:

```powershell
venv\Scripts\python.exe manage.py createsuperuser
```

Admin is available at http://127.0.0.1:8001/admin/.

## Main Routes

- `/register/` and `/login/`: account access
- `/`: user dashboard
- `/profile/`: profile and social links
- `/resume/upload/`: upload and analyze a resume
- `/jobs/`: search and save demo job recommendations
- `/applications/`: track applications and interviews
- `/admin/`: administrator interface

## Prototype Boundaries

Career prediction is an explainable local baseline trained from the small in-code career requirements set. It is not a claim of production model accuracy. Job records are clearly demo recommendations and are not scraped or presented as live listings. Resume scoring is project-defined and is not an official ATS score.

## Architecture Roadmap

The current `core` app is intentionally compact for the first working milestone. The next academic hardening phase should split it into `accounts`, `resume_analyzer`, `career_prediction`, `job_recommendation`, `applications`, and `dashboard`, then add normalized `Skill`, `Career`, `Job`, and `LearningResource` tables, seeded demo data, REST endpoints, Chart.js visualizations, and Django tests.

## Verification

```powershell
venv\Scripts\python.exe manage.py check
venv\Scripts\python.exe manage.py test
```
