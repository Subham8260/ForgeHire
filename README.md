# ⚒️ ForgeHire — AI Resume & Hiring Intelligence Platform

<div align="center">

![Python](https://img.shields.io/badge/Python-3.11+-blue?style=for-the-badge&logo=python)
![Streamlit](https://img.shields.io/badge/Streamlit-1.28+-red?style=for-the-badge&logo=streamlit)
![NLP](https://img.shields.io/badge/NLP-spaCy-green?style=for-the-badge)
![ML](https://img.shields.io/badge/ML-TF--IDF-orange?style=for-the-badge)
![Docker](https://img.shields.io/badge/Docker-Ready-blue?style=for-the-badge&logo=docker)
[![Live Demo](https://img.shields.io/badge/Live%20Demo-Streamlit-FF4B4B?logo=streamlit&style=for-the-badge)](https://forgehire-j5kgmmapsrd7xgztcerc7n.streamlit.app)

**One platform. Two modes. Candidates forge better resumes. HR hires smarter.**

🚀 **[Try it Live →](https://forgehire-j5kgmmapsrd7xgztcerc7n.streamlit.app)**

</div>

---

## 🎯 What is ForgeHire?

ForgeHire is a **dual-mode AI platform** that solves hiring from both sides:

- **👤 Candidates** get AI-powered resume analysis, ATS scoring, skill gap detection, learning roadmaps, interview prep, and cover letter generation
- **🏢 HR Teams** get bulk resume screening for 100–1000+ resumes with a proportional selection algorithm, ranked results, auto email templates, and CSV export

> Both modes use the **same NLP scoring engine** — so candidates optimize for exactly what recruiters see.

---

## 🖥️ Demo

| Candidate Mode | HR Mode |
|---|---|
| Upload resume + fill JD form | Upload 100s of resumes at once |
| Get ATS score, skill gap, roadmap | Get ranked shortlist automatically |
| Generate cover letter | Get auto email templates |

---

## ✨ Features

### 👤 Candidate Mode

| Feature | Description |
|---|---|
| 🎯 ATS Score | Real ATS simulation with penalty/bonus logic |
| 🧩 Skill Gap Analysis | Matched vs missing skills with visual chart |
| 🔑 Keyword Heatmap | Top JD keywords — exactly what ATS scans |
| 📋 Section Checker | 8-section resume completeness checker |
| 🗺️ Learning Roadmap | Week-by-week personalized study plan |
| 🎯 Interview Prep | Role-specific questions + GitHub projects |
| ✍️ Bullet Generator | AI-generated quantified resume bullets |
| 💼 Cover Letter | Auto-generated tailored cover letter |
| 📚 Resources | YouTube + Courses + LinkedIn per skill |
| ⚖️ Multi-Resume Battle | Compare 2–5 resumes head-to-head |

### 🏢 HR / Recruiter Mode

| Feature | Description |
|---|---|
| 📂 Bulk Upload | Upload unlimited resumes (PDF/DOCX/TXT) |
| ⚙️ Proportional Algo | Smart 10/15/75 selection formula |
| 🏆 Ranked Results | All candidates scored and ranked by AI |
| 📊 Analytics | Score distribution + skill gap report |
| 📧 Email Templates | Auto-generated emails for all 3 statuses |
| 📥 CSV Export | Download full results or selected only |

---

## 🧠 Proportional Selection Algorithm

The core HR engine uses a proportional formula that scales with any batch size:
```
Selected   = max(1, round(total × 0.10))   ← Top 10%
Waitlisted = max(1, round(total × 0.15))   ← Next 15%
Rejected   = remaining                      ← Rest 75%
```

| Total Resumes | ✅ Selected | ⏳ Waitlisted | ❌ Rejected |
|:---:|:---:|:---:|:---:|
| 10 | 1 | 1 | 8 |
| 100 | 10 | 15 | 75 |
| 200 | 20 | 30 | 150 |
| 500 | 50 | 75 | 375 |
| 1000 | 100 | 150 | 750 |

---

## 🤖 AI Scoring Engine

Composite score formula used for ranking:
```
Composite Score = ATS(50%) + JD Match(30%) + Section Quality(20%)
```

Built with:
- **TF-IDF Vectorization** — resume vs JD similarity
- **Skill Extraction** — 80+ technical skills with alias mapping
- **ATS Simulation** — keyword matching, length, role detection
- **NLP** — spaCy for grammar and format analysis

---

## 🚀 Quick Start

### 1. Clone the repo
```bash
git clone https://github.com/Subham8260/ForgeHire.git
cd ForgeHire
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Run the app
```bash
streamlit run app.py
```

Open in browser: `http://localhost:8501`

---

## 🐳 Docker Deployment
```bash
docker build -t forgehire .
docker run -p 8501:8501 forgehire
```

---

## ☁️ Deploy on AWS EC2
```bash
# On your EC2 instance (Free Tier)
git clone https://github.com/Subham8260/ForgeHire.git
cd ForgeHire
pip install -r requirements.txt
streamlit run app.py --server.port 8501 --server.address 0.0.0.0
```

Open port **8501** in EC2 Security Group — done!

---

## 📁 Project Structure
```
ForgeHire/
├── app.py                  ← Main app — both modes
├── analyzer.py             ← TF-IDF skill extraction & scoring
├── ats.py                  ← ATS score calculator
├── extractor.py            ← PDF / DOCX / TXT text extraction
├── recommender.py          ← Learning resource links
├── roadmap.py              ← Career roadmap generator
├── role_detector.py        ← Job role detection from JD
├── section_analyzer.py     ← Resume section scoring
├── feedback_generator.py   ← AI feedback summary
├── format_analyzer.py      ← Format & grammar analysis
├── ner_extractor.py        ← NLP named entity extraction
├── pdf_report.py           ← PDF ATS report generator
├── database.py             ← SQLite history store
├── resume_comparator.py    ← Multi-resume comparison
├── preprocess.py           ← Text cleaning utilities
├── Dockerfile              ← Docker container config
└── requirements.txt        ← Python dependencies
```

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Frontend | Streamlit |
| NLP | spaCy, NLTK |
| ML | Scikit-learn (TF-IDF, Cosine Similarity) |
| PDF Processing | pdfplumber, python-docx |
| Report Generation | ReportLab |
| Database | SQLite |
| Deployment | Streamlit Cloud (Live), Docker, AWS EC2 |

---

## 📝 Resume Line (for your CV)

> *"Built ForgeHire — a dual-mode AI platform combining NLP-powered resume intelligence for candidates and bulk HR screening engine with proportional selection algorithm; processes 1000+ resumes, deployed live on Streamlit Cloud"*

---

## 🤝 Contributing

Pull requests welcome! For major changes, open an issue first.

---

## 📄 License

MIT License — free to use and modify.

---

<div align="center">
Made with ❤️ for AI/ML job seekers and HR teams
</div>
