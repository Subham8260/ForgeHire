# ⚒️ ForgeHire — AI Resume & Hiring Intelligence

> One platform. Two modes. Candidates forge better resumes. HR hires smarter.

## Two Modes

### 👤 Candidate Mode
- Resume vs Job Description (9 analysis tabs)
- Step-by-step JD form OR paste full JD
- ATS score, skill gap, keyword heatmap
- Section completeness checker
- Personalized learning roadmap
- Interview prep questions
- Power bullet point generator
- AI cover letter generator
- Learning resources (YouTube, Courses, LinkedIn)
- Multi-Resume Battle (2–5 resumes)

### 🏢 HR / Recruiter Mode
- Bulk upload (unlimited resumes)
- Proportional selection algorithm:
  - Top 10% → Selected
  - Next 15% → Waitlisted
  - Rest → Rejected
- Ranked results with composite AI score
- Analytics: score distribution + skill gap report
- Auto email templates (Selected / Waitlisted / Rejected)
- CSV export (full + selected only)

## Setup
```bash
pip install -r requirements.txt
python -m spacy download en_core_web_sm
streamlit run app.py
```

## Resume Line
> "Built ForgeHire — a dual-mode AI platform combining resume intelligence for
> candidates and bulk HR screening engine; NLP-powered with TF-IDF matching,
> proportional selection algorithm, and automated email generation"
