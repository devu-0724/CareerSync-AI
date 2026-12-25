# CareerSync AI – Advanced Placement Readiness & Career Guidance Platform

Flask + SQLite academic project. This version extends the original project and preserves its student accounts, resume upload, keyword skill analysis, faculty view, placement view and CSV export.

## Working modules
- Student registration/login and role-based dashboards.
- PDF, DOCX and TXT resume parsing (maximum 5 MB).
- Resume skill extraction and transparent role-specific skill coverage score.
- Job-role recommendations across Data Analyst, Python Developer, Web Developer, Software Developer and Data Scientist.
- Python, SQL and Aptitude MCQ assessments with automatic marking, answer explanations and saved attempt history.
- Personalized skill-gap roadmap with completion tracking.
- Faculty dashboard with student resume analysis and assessment activity.
- Placement dashboard with readiness records, training-priority skill gap summary and CSV export.
- SQLite database persists student accounts, analyses, assessment attempts and roadmap progress.

## Setup on Windows
1. Extract the ZIP and open the `CareerSync_AI` folder in VS Code.
2. Open Terminal in that folder.
3. Run one command at a time:
   ```powershell
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   python run.py
   ```
4. Open `http://127.0.0.1:5000` in your browser. Keep Terminal running.

## Demo accounts
| Role | Email | Password |
|---|---|---|
| Student | student@careersync.demo | Student@123 |
| Faculty | faculty@careersync.demo | Faculty@123 |
| Placement | placement@careersync.demo | Placement@123 |

You can register additional student accounts from the home page.

## How to demonstrate
1. Log in as a student and upload a text-based resume.
2. Open the analysis report and explain matched and missing skills.
3. Open Career Match to compare all five job roles.
4. Take Python, SQL or Aptitude MCQ assessment and review the result.
5. Open the learning roadmap and mark a learning task complete.
6. Log out, sign in as Faculty and show student reports and assessment activity.
7. Log out, sign in as Placement Cell and show institution summary, skill-gap priorities and CSV export.

## Readiness calculation and limitations
The resume analyzer uses a transparent local keyword/alias matching method. Role coverage is `(matched required skills / total required skills) × 100`. Job role recommendations use the same detected-skill coverage. MCQ assessments are rule-based and automatically graded. This prototype does not contain a trained machine-learning model, semantic embedding model, live job-board integration or real company recruitment system. Readiness and role match are indicators for learning, not job-selection predictions. Do not claim otherwise in a viva.

## Notes
- Scanned image-only PDFs may not yield text; use text-based PDF, DOCX or TXT.
- Use dummy resumes for classroom demos and avoid uploading sensitive personal documents.
- Flask's development server is intended for local academic demonstration only.
- Existing SQLite database files from the previous version can remain; new assessment and roadmap tables are created automatically on startup.
