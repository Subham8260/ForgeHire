import streamlit as st
import re, os, math, csv, io
from datetime import datetime
from collections import Counter

st.set_page_config(
    page_title="ForgeHire — AI Resume & Hiring Intelligence",
    page_icon="⚒️",
    layout="wide",
    initial_sidebar_state="expanded"
)

from extractor import extract_text
from preprocess import clean_text
from analyzer import extract_skills, compute_score
from role_detector import detect_role
from ats import ats_score, ats_meter
from recommender import get_learning_and_linkedin
from format_analyzer import analyze_format
from feedback_generator import generate_feedback
from roadmap import generate_roadmap
from pdf_report import generate_pdf_report
from resume_comparator import compare_resumes
from section_analyzer import section_scores

# ── STYLES ────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&family=Outfit:wght@300;400;500;600;700;800&display=swap');
*{box-sizing:border-box;}
html,body,[class*="css"]{font-family:'Outfit',sans-serif!important;background-color:#080C14!important;color:#E8EDF5!important;}
::-webkit-scrollbar{width:5px;}::-webkit-scrollbar-track{background:#0D1420;}::-webkit-scrollbar-thumb{background:#C9A84C;border-radius:3px;}
#MainMenu,footer,header{visibility:hidden;}.stDeployButton{display:none;}
.stApp::before{content:'';position:fixed;top:0;left:0;right:0;height:3px;
  background:linear-gradient(90deg,#C9A84C,#F5D78E,#00C2A8,#7B68EE);z-index:9999;}
[data-testid="stSidebar"]{background:#0D1420!important;border-right:1px solid #1E2940!important;}
[data-testid="stSidebar"] *{color:#C8D0E0!important;}
.stButton>button{background:linear-gradient(135deg,#C9A84C,#F5D78E)!important;color:#080C14!important;
  font-family:'Outfit',sans-serif!important;font-weight:700!important;font-size:13px!important;
  border:none!important;border-radius:8px!important;padding:10px 24px!important;width:100%!important;}
.stButton>button:hover{transform:translateY(-1px);}
[data-testid="stFileUploader"]{border:1.5px dashed #2A3650!important;border-radius:10px!important;background:#0D1420!important;}
textarea,input[type="text"]{background:#0D1420!important;border:1px solid #1E2940!important;color:#E8EDF5!important;border-radius:8px!important;}
.stTabs [data-baseweb="tab-list"]{background:#0D1420!important;border-radius:10px!important;padding:4px!important;gap:4px!important;border-bottom:none!important;}
.stTabs [data-baseweb="tab"]{background:transparent!important;color:#6B7A99!important;border-radius:7px!important;font-weight:500!important;font-size:13px!important;padding:8px 16px!important;border:none!important;}
.stTabs [aria-selected="true"]{background:linear-gradient(135deg,#C9A84C22,#C9A84C11)!important;color:#F5D78E!important;border:1px solid #C9A84C44!important;}
[data-testid="stMetricValue"]{color:#F5D78E!important;font-size:26px!important;font-weight:700!important;}
[data-testid="stMetricLabel"]{color:#6B7A99!important;font-size:11px!important;}
hr{border-color:#1E2940!important;}
.streamlit-expanderHeader{background:#0D1420!important;border:1px solid #1E2940!important;border-radius:8px!important;color:#C9A84C!important;font-weight:600!important;}
</style>
""", unsafe_allow_html=True)


# ── SHARED HELPERS ────────────────────────────────────────────────────────────
def skill_badge(skill, color="#C9A84C"):
    return (f'<span style="display:inline-block;background:{color}22;color:{color};'
            f'border:1px solid {color}44;border-radius:6px;padding:3px 10px;'
            f'font-size:12px;font-weight:500;margin:3px;">{skill}</span>')

def score_color(s):
    if s >= 75: return "#00C2A8"
    elif s >= 50: return "#C9A84C"
    elif s >= 25: return "#ED8936"
    return "#E05C5C"

def progress_bar_html(label, value, mx=100, color="#C9A84C"):
    pct = min(value / mx * 100, 100)
    return f"""<div style="margin-bottom:8px;">
    <div style="display:flex;justify-content:space-between;margin-bottom:3px;">
        <span style="color:#C8D0E0;font-size:12px;">{label}</span>
        <span style="color:{color};font-size:12px;font-weight:700;">{value:.0f}</span>
    </div>
    <div style="background:#1E2940;border-radius:4px;height:5px;overflow:hidden;">
        <div style="background:{color};width:{pct:.1f}%;height:100%;border-radius:4px;"></div>
    </div></div>"""

def score_ring(score, label, size=110):
    color = score_color(score)
    dash = score / 100 * 283
    gap  = 283 - dash
    return f"""<div style="display:flex;flex-direction:column;align-items:center;gap:6px;">
    <svg width="{size}" height="{size}" viewBox="0 0 100 100">
      <circle cx="50" cy="50" r="45" fill="none" stroke="#1E2940" stroke-width="8"/>
      <circle cx="50" cy="50" r="45" fill="none" stroke="{color}" stroke-width="8"
        stroke-dasharray="{dash:.1f} {gap:.1f}" stroke-dashoffset="70.7" stroke-linecap="round"/>
      <text x="50" y="46" text-anchor="middle" fill="{color}"
        font-family="Outfit,sans-serif" font-size="18" font-weight="800">{score}%</text>
      <text x="50" y="60" text-anchor="middle" fill="#6B7A99"
        font-family="Outfit,sans-serif" font-size="8">{label}</text>
    </svg></div>"""

def status_pill(status):
    cfg = {"Selected":("#48BB78","✓ Selected"),"Waitlisted":("#C9A84C","⏳ Waitlisted"),"Rejected":("#E05C5C","✗ Rejected")}
    color, label = cfg.get(status, ("#6B7A99", status))
    return (f'<span style="background:{color}22;color:{color};border:1px solid {color}44;'
            f'border-radius:20px;padding:3px 12px;font-size:12px;font-weight:700;">{label}</span>')


# ── HR ALGO ───────────────────────────────────────────────────────────────────
def compute_selection_counts(total):
    n_sel  = max(1, round(total * 0.10))
    n_wait = max(1, round(total * 0.15))
    if n_sel + n_wait >= total:
        n_wait = max(0, total - n_sel)
    return n_sel, n_wait, total - n_sel - n_wait

def assign_status(candidates_sorted, n_sel, n_wait):
    for i, c in enumerate(candidates_sorted):
        c["status"] = "Selected" if i < n_sel else "Waitlisted" if i < n_sel + n_wait else "Rejected"
    return candidates_sorted

def score_resume_bulk(text, jd_text, jd_skills):
    skills   = set(extract_skills(text))
    matched  = skills & set(jd_skills)
    missing  = set(jd_skills) - skills
    sim      = compute_score(clean_text(text), clean_text(jd_text))
    role, _  = detect_role(jd_text, text)
    ats      = ats_score(sim, matched, missing, len(text.split()), role)
    sec      = section_scores(text)
    sec_tot  = sum(v["score"] for v in sec.values())
    composite = round(ats * 0.50 + sim * 0.30 + min(sec_tot / 1.3, 100) * 0.20, 2)
    return {"skills": skills, "matched": matched, "missing": missing,
            "sim": round(sim, 2), "ats": ats, "role": role,
            "sec_total": round(sec_tot, 1), "composite": composite, "words": len(text.split())}

def export_csv(candidates):
    out = io.StringIO()
    w = csv.writer(out)
    w.writerow(["Rank","Filename","Status","Composite","ATS Score","JD Match%","Skills Matched","Skills Missing","Words","Role"])
    for c in candidates:
        w.writerow([c["rank"],c["name"],c["status"],c["composite"],c["ats"],c["sim"],
                    len(c["matched"]),len(c["missing"]),c["words"],c["role"]])
    return out.getvalue()

def email_template(status, company, role, name="Candidate"):
    d = datetime.now().strftime("%B %d, %Y")
    if status == "Selected":
        return f"Subject: Interview Invitation — {role} at {company}\n\nDear {name},\n\nThank you for applying for the {role} position at {company}. We are pleased to invite you for an interview.\n\nOur team was impressed with your profile. We will reach out shortly with scheduling details.\n\nBest regards,\n{company} Hiring Team\n{d}"
    elif status == "Waitlisted":
        return f"Subject: Application Update — {role} at {company}\n\nDear {name},\n\nThank you for your interest in the {role} position at {company}.\n\nYour profile is strong, and we have placed you on our waitlist. We will be in touch if a position becomes available.\n\nBest regards,\n{company} Hiring Team\n{d}"
    else:
        return f"Subject: Application Status — {role} at {company}\n\nDear {name},\n\nThank you for applying for the {role} position at {company}.\n\nAfter careful review, we regret we will not be moving forward at this time. We appreciate your interest and encourage you to apply for future openings.\n\nThank you for applying.\n\nBest regards,\n{company} Hiring Team\n{d}"


# ── CANDIDATE MODE HELPERS ────────────────────────────────────────────────────
INTERVIEW_QS = {
    "machine learning":["Explain bias-variance tradeoff.","How does gradient descent work?","What is overfitting and how do you prevent it?"],
    "deep learning":["Explain backpropagation step by step.","What are vanishing gradients?","Compare CNN and RNN."],
    "python":["What are decorators in Python?","Explain GIL.","Difference between list, tuple, set?"],
    "nlp":["What is TF-IDF vs word embeddings?","Explain transformer architecture.","What is BERT vs GPT?"],
    "sql":["Difference between INNER and LEFT JOIN?","Explain window functions.","How to optimize a slow query?"],
    "data science":["How do you handle missing data?","What is feature engineering?","How to deal with class imbalance?"],
    "tensorflow":["Eager vs graph execution?","How to save/load a model?","Explain tf.GradientTape."],
    "pytorch":["Explain torch.autograd.","What is .detach() vs .no_grad()?","Custom loss function?"],
}

GITHUB_PROJECTS = {
    "machine learning":[("ML From Scratch","https://github.com/eriklindernoren/ML-From-Scratch"),("Made With ML","https://github.com/GokuMohandas/Made-With-ML")],
    "deep learning":[("fast.ai","https://github.com/fastai/fastbook")],
    "nlp":[("HuggingFace Transformers","https://github.com/huggingface/transformers"),("NLP Tutorial","https://github.com/graykode/nlp-tutorial")],
    "llm":[("LangChain","https://github.com/langchain-ai/langchain"),("LlamaIndex","https://github.com/run-llama/llama_index")],
    "data science":[("Kaggle","https://www.kaggle.com/notebooks")],
}

def generate_interview_questions(skills):
    qs = []
    for sk in skills:
        if sk.lower() in INTERVIEW_QS:
            for q in INTERVIEW_QS[sk.lower()][:2]:
                qs.append({"skill": sk, "question": q})
    qs += [{"skill":"General","question":"Describe your most impactful AI/ML project."},
           {"skill":"General","question":"How do you stay updated with AI research?"},
           {"skill":"General","question":"Explain a complex model to a non-technical stakeholder."}]
    return qs

def suggest_github(skills):
    res, seen = [], set()
    for sk in skills:
        if sk.lower() in GITHUB_PROJECTS and sk.lower() not in seen:
            seen.add(sk.lower())
            for name, url in GITHUB_PROJECTS[sk.lower()][:2]:
                res.append({"skill": sk, "name": name, "url": url})
    return res[:6]

def analyze_sections_detail(text):
    t = text.lower()
    return {
        "Contact Info":      {"found": any(k in t for k in ["email","phone","linkedin","@"]),        "color":"#7B68EE","tips":"Add email, phone, LinkedIn, GitHub."},
        "Summary":           {"found": any(k in t for k in ["summary","objective","about","profile"]),"color":"#00C2A8","tips":"Add a 2-3 line professional summary."},
        "Skills":            {"found": any(k in t for k in ["skill","technologies","python","ml"]),   "color":"#C9A84C","tips":"List technical skills clearly."},
        "Projects":          {"found": any(k in t for k in ["project","built","github","developed"]), "color":"#ED8936","tips":"Add 2-3 projects with tech stack and outcomes."},
        "Experience":        {"found": any(k in t for k in ["experience","internship","worked"]),     "color":"#E05C5C","tips":"Add internships or work experience."},
        "Education":         {"found": any(k in t for k in ["education","degree","bachelor","university"]),"color":"#48BB78","tips":"Include degree, institution, year, GPA."},
        "Certifications":    {"found": any(k in t for k in ["certif","coursera","udemy","google"]),   "color":"#F687B3","tips":"List relevant certifications."},
        "Achievements":      {"found": any(k in t for k in ["award","hackathon","rank","winner"]),    "color":"#9B72CF","tips":"Mention competitions or academic achievements."},
    }

def keyword_density(resume_text, jd_text):
    jd_words = re.findall(r'\b[a-zA-Z]{4,}\b', jd_text.lower())
    freq = Counter(jd_words)
    stops = {'with','that','this','have','from','they','will','been','your','more','also',
             'into','their','about','which','when','team','work','role','experience','skills',
             'using','ability','strong','good','must','required','position'}
    top = [(w,f) for w,f in freq.most_common(20) if w not in stops]
    rl = resume_text.lower()
    return [{"word":w,"jd_freq":f,"in_resume":bool(re.search(r'\b'+re.escape(w)+r'\b',rl))} for w,f in top]

BULLET_TMPL = {
    "AI Engineer":["Developed {skill} models achieving X% accuracy improvement over baseline","Engineered end-to-end ML pipeline using {skill} reducing inference time by X%"],
    "Machine Learning Engineer":["Built and optimized {skill} models trained on X+ data points","Deployed {skill} model to production serving X+ requests/day"],
    "Data Scientist":["Performed EDA using {skill} uncovering insights from X+ row dataset","Built predictive model with {skill} improving business metric by X%"],
    "Software Developer":["Developed {skill}-based microservice handling X+ concurrent users","Implemented REST API using {skill} with 99.9% uptime"],
}

def gen_bullets(role, skills):
    tmpl = BULLET_TMPL.get(role, BULLET_TMPL["Software Developer"])
    return [tmpl[i % len(tmpl)].format(skill=s.title()) for i, s in enumerate(skills[:4])]

def gen_cover_letter(role, matched, missing, company="[Company]"):
    ms = ", ".join([s.title() for s in matched[:4]]) if matched else "relevant technical skills"
    focus = matched[0].title() if matched else role
    return f"""Dear Hiring Manager at {company},

I am writing to express my strong interest in the {role} position. With hands-on experience in {ms}, I am confident in my ability to contribute meaningfully from day one.

I have consistently applied {focus} to solve real-world problems — building end-to-end solutions that demonstrate both technical depth and practical impact. I am currently deepening my expertise in {", ".join([s.title() for s in (missing[:2] if missing else [role])]) or role} to further align with the evolving demands of the field.

I would welcome the opportunity to discuss how my background can add value to your team.

Warm regards,
[Your Name] | [Email] | [LinkedIn] | [GitHub]"""


# ══════════════════════════════════════════════════════════════════════════════
# SIDEBAR
# ══════════════════════════════════════════════════════════════════════════════
st.sidebar.markdown("""
<div style="text-align:center;padding:18px 0 12px;">
    <div style="font-family:'Space Mono',monospace;font-size:15px;
        color:#C9A84C;letter-spacing:2px;font-weight:700;">FORGEHIRE</div>
    <div style="color:#3A4560;font-size:10px;margin-top:2px;">AI RESUME & HIRING INTELLIGENCE</div>
</div>
<hr style="border-color:#1E2940;margin:0 0 14px;"/>
""", unsafe_allow_html=True)

st.sidebar.markdown("**🔀 Select Your Mode**")
mode = st.sidebar.radio(
    "",
    ["👤 Candidate Mode", "🏢 HR / Recruiter Mode"],
    label_visibility="collapsed",
    key="main_mode"
)

st.sidebar.markdown("<hr/>", unsafe_allow_html=True)

if mode == "👤 Candidate Mode":
    st.sidebar.markdown("""
    <div style="font-size:11px;color:#6B7A99;line-height:2;">
    <div style="color:#C9A84C;font-weight:600;font-size:12px;margin-bottom:6px;">CANDIDATE TOOLS</div>
    <div>📄 Resume vs Job Description</div>
    <div>⚖️ Multi-Resume Battle (2–5)</div>
    </div>""", unsafe_allow_html=True)

    st.sidebar.markdown("<hr/>", unsafe_allow_html=True)
    candidate_sub = st.sidebar.radio(
        "",
        ["📄 Resume vs Job Description", "⚖️ Multi-Resume Battle (2–5)"],
        label_visibility="collapsed",
        key="candidate_sub"
    )
else:
    st.sidebar.markdown("""
    <div style="font-size:11px;color:#6B7A99;line-height:2;">
    <div style="color:#00C2A8;font-weight:600;font-size:12px;margin-bottom:6px;">HR TOOLS</div>
    <div>⚙️ Bulk Resume Screener</div>
    <div>📊 Proportional Selection Algo</div>
    <div>📧 Auto Email Templates</div>
    <div>📥 CSV Export</div>
    </div>
    <hr style="border-color:#1E2940;margin:10px 0;"/>
    <div style="font-size:11px;color:#3A4560;text-align:center;line-height:1.8;">
    <div style="color:#6B7A99;font-weight:600;margin-bottom:4px;">SELECTION ALGO</div>
    <div>Top 10% → Selected</div>
    <div>Next 15% → Waitlisted</div>
    <div>Rest → Rejected</div>
    </div>""", unsafe_allow_html=True)
    candidate_sub = None


# ══════════════════════════════════════════════════════════════════════════════
# HERO BANNER
# ══════════════════════════════════════════════════════════════════════════════
if mode == "👤 Candidate Mode":
    hero_color1, hero_color2 = "#C9A84C", "#00C2A8"
    hero_sub = "AI-Powered Resume Intelligence for Candidates"
    hero_tags = [("✦ ATS Simulation","#C9A84C"),("✦ Skill Gap Analysis","#00C2A8"),
                 ("✦ Career Roadmap","#7B68EE"),("✦ Cover Letter","#E05C5C")]
else:
    hero_color1, hero_color2 = "#00C2A8", "#7B68EE"
    hero_sub = "Bulk HR Resume Screening & Shortlisting Engine"
    hero_tags = [("✦ 100–1000 Resumes","#C9A84C"),("✦ Proportional Selection","#00C2A8"),
                 ("✦ Auto Email Templates","#7B68EE"),("✦ CSV Export","#48BB78")]

tags_html = "".join([
    f'<span style="background:{c}22;color:{c};border:1px solid {c}44;'
    f'border-radius:20px;padding:3px 12px;font-size:11px;font-weight:600;">{t}</span>'
    for t, c in hero_tags
])

st.markdown(f"""
<div style="text-align:center;padding:32px 20px 24px;">
    <div style="display:inline-block;background:linear-gradient(135deg,{hero_color1}22,{hero_color2}22);
        border:1px solid {hero_color1}44;border-radius:50%;padding:16px;margin-bottom:14px;">
        <span style="font-size:32px;">{'👤' if mode == '👤 Candidate Mode' else '🏢'}</span>
    </div>
    <h1 style="font-family:'Outfit',sans-serif;font-size:34px;font-weight:800;
        background:linear-gradient(135deg,#F5D78E,#C9A84C,{hero_color2});
        -webkit-background-clip:text;-webkit-text-fill-color:transparent;
        margin:0;letter-spacing:-1px;">ForgeHire</h1>
    <p style="color:#6B7A99;font-size:12px;margin-top:6px;letter-spacing:1.5px;
        font-family:'Space Mono',monospace;">{hero_sub.upper()}</p>
    <div style="display:flex;justify-content:center;gap:12px;margin-top:14px;flex-wrap:wrap;">
        {tags_html}
    </div>
</div>
<hr style="border-color:#1E2940;"/>
""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# CANDIDATE MODE
# ══════════════════════════════════════════════════════════════════════════════
if mode == "👤 Candidate Mode":

    # ── SUB MODE 1: RESUME vs JD ─────────────────────────────────────────────
    if candidate_sub == "📄 Resume vs Job Description":

        col_up, col_jd = st.columns([1, 1], gap="large")

        with col_up:
            st.markdown("""<div style="font-size:12px;color:#6B7A99;font-weight:600;
                letter-spacing:1.5px;text-transform:uppercase;margin-bottom:10px;">
                STEP 1 — UPLOAD RESUME</div>""", unsafe_allow_html=True)
            resume = st.file_uploader("", type=["pdf","docx","txt"],
                                      label_visibility="collapsed", key="cand_resume")
            if resume:
                st.markdown(f"""
                <div style="background:#001F0E;border:1px solid #00C2A844;border-radius:8px;
                    padding:10px 14px;margin-top:8px;display:flex;align-items:center;gap:10px;">
                    <span style="color:#00C2A8;font-size:18px;">✓</span>
                    <div>
                        <div style="color:#00C2A8;font-weight:600;font-size:13px;">{resume.name}</div>
                        <div style="color:#3A4560;font-size:11px;">{resume.size/1024:.1f} KB</div>
                    </div>
                </div>""", unsafe_allow_html=True)

        with col_jd:
            st.markdown("""<div style="font-size:12px;color:#6B7A99;font-weight:600;
                letter-spacing:1.5px;text-transform:uppercase;margin-bottom:10px;">
                STEP 2 — JOB DESCRIPTION</div>""", unsafe_allow_html=True)

            jd_mode = st.radio("", ["📋 Fill Step-by-Step Form","📄 Paste Full JD"],
                               horizontal=True, label_visibility="collapsed", key="jd_mode")

            if jd_mode == "📄 Paste Full JD":
                jd = st.text_area("", placeholder="Paste full JD here...",
                                  height=200, label_visibility="collapsed", key="jd_raw")
            else:
                st.markdown("""<div style="background:#0A0E1F;border:1px solid #7B68EE33;
                    border-radius:10px;padding:10px 14px;margin-bottom:10px;">
                    <div style="color:#7B68EE;font-size:12px;">
                        💡 Fill only what you know — ForgeHire matches accordingly.
                    </div></div>""", unsafe_allow_html=True)

                with st.expander("① Role & Company  ✦ required", expanded=True):
                    f_role    = st.text_input("Job Title / Role", placeholder="e.g. AI/ML Engineer Intern", key="f_role")
                    f_company = st.text_input("Company Name (optional)", placeholder="e.g. Google, TCS", key="f_company")
                    f_about   = st.text_area("About the Role", placeholder="e.g. Build ML models, NLP pipelines...", height=70, key="f_about")

                with st.expander("② Required Skills  ✦ most important", expanded=True):
                    f_req  = st.text_area("Required Skills", placeholder="e.g. Python, ML, TensorFlow, SQL, Git", height=70, key="f_req")
                    f_good = st.text_area("Good to Have", placeholder="e.g. Docker, AWS, LLMs, NLP", height=55, key="f_good")

                with st.expander("③ Responsibilities", expanded=False):
                    f_resp = st.text_area("Key Responsibilities", placeholder="- Train ML models\n- Perform EDA\n- Build REST APIs", height=90, key="f_resp")

                with st.expander("④ Qualifications", expanded=False):
                    f_qual = st.text_input("Education", placeholder="e.g. B.Tech CS, CGPA 7+", key="f_qual")
                    f_exp  = st.text_input("Experience Level", placeholder="e.g. Fresher, 0-1 year", key="f_exp")
                    f_xtra = st.text_area("Other Requirements", placeholder="e.g. Problem solving, open source", height=55, key="f_xtra")

                with st.expander("⑤ Perks (optional)", expanded=False):
                    f_perks = st.text_area("Perks / Stipend", placeholder="e.g. ₹25,000/month, LOR, PPO", height=55, key="f_perks")

                parts = []
                if f_role:    parts.append(f"Role: {f_role}")
                if f_company: parts.append(f"Company: {f_company}")
                if f_about:   parts.append(f"About:\n{f_about}")
                if f_req:     parts.append(f"Required Skills:\n{f_req}")
                if f_good:    parts.append(f"Good to Have:\n{f_good}")
                if f_resp:    parts.append(f"Responsibilities:\n{f_resp}")
                if f_qual:    parts.append(f"Qualifications: {f_qual}")
                if f_exp:     parts.append(f"Experience: {f_exp}")
                if f_xtra:    parts.append(f"Other:\n{f_xtra}")
                if f_perks:   parts.append(f"Perks: {f_perks}")
                jd = "\n\n".join(parts)

                if jd.strip():
                    with st.expander("👁 Preview JD"):
                        st.code(jd, language=None)

        # Analyze button
        st.markdown("<br/>", unsafe_allow_html=True)
        if not resume:
            st.markdown("""<div style="background:#0D1420;border:1px dashed #1E2940;border-radius:8px;
                padding:12px;text-align:center;color:#3A4560;font-size:13px;">
                ⬆ Upload resume first</div>""", unsafe_allow_html=True)
        elif not (jd and jd.strip()):
            st.markdown("""<div style="background:#0A0E1F;border:1px solid #7B68EE33;border-radius:8px;
                padding:12px;text-align:center;color:#7B68EE;font-size:13px;">
                ✏️ Fill Job Description (at least Role + Skills)</div>""", unsafe_allow_html=True)
        else:
            if st.button("🔍 Analyze My Resume", key="analyze_btn"):
                st.session_state["run_analysis"] = True

        if resume and jd and jd.strip() and st.session_state.get("run_analysis", False):
            with st.spinner("🧠 Analyzing with ForgeHire AI..."):
                resume_text  = extract_text(resume)
                resume_clean = clean_text(resume_text)
                jd_clean     = clean_text(jd)
                res_skills   = extract_skills(resume_text)
                jd_skills    = extract_skills(jd)
                matched      = sorted(set(res_skills) & set(jd_skills))
                missing      = sorted(set(jd_skills) - set(res_skills))
                similarity   = compute_score(resume_clean, jd_clean)
                primary_role, matched_roles = detect_role(jd, resume_text)
                ats          = ats_score(similarity, matched, missing, len(resume_text.split()), primary_role)
                fmt_issues   = analyze_format(resume_text)
                roadmap      = generate_roadmap(primary_role, missing)
                jd_resources = get_learning_and_linkedin(jd_skills)
                sec_detail   = analyze_sections_detail(resume_text)
                kw_dens      = keyword_density(resume_text, jd)
                interview_qs = generate_interview_questions(matched + missing)
                gh_projects  = suggest_github(jd_skills)
                bullets      = gen_bullets(primary_role, matched)
                cover        = gen_cover_letter(primary_role, matched, missing)
                sections_sc  = section_scores(resume_text)

            # Score header
            st.markdown("<br/>", unsafe_allow_html=True)
            st.markdown(f"""
            <div style="background:linear-gradient(135deg,#0D1420,#131D30);
                border:1px solid #1E2940;border-radius:16px;padding:22px;
                margin-bottom:20px;position:relative;overflow:hidden;">
                <div style="position:absolute;top:0;left:0;right:0;height:3px;
                    background:linear-gradient(90deg,#C9A84C,#00C2A8,#7B68EE);"></div>
                <div style="display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:20px;">
                    <div>
                        <div style="color:#6B7A99;font-size:11px;font-weight:600;
                            letter-spacing:2px;margin-bottom:4px;">DETECTED ROLE</div>
                        <div style="font-size:22px;font-weight:800;color:#F5D78E;">{primary_role}</div>
                        <div style="color:#3A4560;font-size:12px;margin-top:4px;">
                            {len(matched)} matched · {len(missing)} missing · {len(resume_text.split())} words
                        </div>
                    </div>
                    <div style="display:flex;gap:20px;">
                        {score_ring(similarity, "JD Match")}
                        {score_ring(ats, "ATS Score")}
                    </div>
                </div>
            </div>""", unsafe_allow_html=True)

            tabs = st.tabs(["📊 Overview","🧩 Skills","🔑 Keywords","📋 Sections",
                            "🗺️ Roadmap","🎯 Interview Prep","✍️ Resume Tips",
                            "💼 Cover Letter","📚 Resources"])

            # Tab 0: Overview
            with tabs[0]:
                st.markdown("<br/>", unsafe_allow_html=True)
                c1,c2,c3,c4 = st.columns(4)
                with c1: st.metric("JD Match", f"{similarity}%")
                with c2: st.metric("ATS Score", f"{ats}%")
                with c3: st.metric("Matched Skills", len(matched))
                with c4: st.metric("Missing Skills", len(missing))
                st.markdown("<br/>", unsafe_allow_html=True)
                st.markdown("""<div style="color:#6B7A99;font-size:11px;font-weight:600;
                    letter-spacing:1.5px;text-transform:uppercase;margin-bottom:12px;">
                    RESUME SECTION SCORES</div>""", unsafe_allow_html=True)
                sc1, sc2 = st.columns(2)
                items = list(sections_sc.items())
                for i, (sec, data) in enumerate(items):
                    col = sc1 if i % 2 == 0 else sc2
                    with col:
                        clr = "#00C2A8" if data["score"] >= 20 else "#C9A84C" if data["score"] >= 10 else "#E05C5C"
                        st.markdown(progress_bar_html(sec, data["score"], 30, clr), unsafe_allow_html=True)
                if fmt_issues:
                    st.markdown("<br/>", unsafe_allow_html=True)
                    for issue in fmt_issues:
                        st.markdown(f"""<div style="background:#1A1200;border:1px solid #C9A84C44;
                            border-radius:8px;padding:10px 14px;margin-bottom:6px;
                            display:flex;align-items:flex-start;gap:10px;">
                            <span style="color:#C9A84C;">⚠</span>
                            <span style="color:#C8D0E0;font-size:13px;">{issue}</span>
                            </div>""", unsafe_allow_html=True)
                fb = generate_feedback(similarity, missing, primary_role)
                st.markdown(f"""<div style="background:#0D1420;border:1px solid #C9A84C33;
                    border-radius:12px;padding:18px 20px;border-left:3px solid #C9A84C;margin-top:16px;">
                    <div style="color:#C9A84C;font-size:11px;font-weight:600;
                        letter-spacing:1.5px;margin-bottom:8px;">🧠 AI FEEDBACK</div>
                    <div style="color:#C8D0E0;font-size:13px;line-height:1.7;">{fb}</div>
                    </div>""", unsafe_allow_html=True)

            # Tab 1: Skills
            with tabs[1]:
                st.markdown("<br/>", unsafe_allow_html=True)
                cm, cmi = st.columns(2)
                with cm:
                    st.markdown(f"""<div style="background:#001F0E;border:1px solid #00C2A844;
                        border-radius:12px;padding:18px;margin-bottom:8px;">
                        <div style="color:#00C2A8;font-weight:700;font-size:14px;margin-bottom:10px;">
                            ✅ Matched Skills ({len(matched)})</div>
                        {"".join([skill_badge(s,"#00C2A8") for s in matched]) if matched else
                        '<span style="color:#3A4560;font-size:12px;">None detected</span>'}
                        </div>""", unsafe_allow_html=True)
                with cmi:
                    st.markdown(f"""<div style="background:#1A0505;border:1px solid #E05C5C44;
                        border-radius:12px;padding:18px;margin-bottom:8px;">
                        <div style="color:#E05C5C;font-weight:700;font-size:14px;margin-bottom:10px;">
                            ❌ Missing Skills ({len(missing)})</div>
                        {"".join([skill_badge(s,"#E05C5C") for s in missing]) if missing else
                        '<span style="color:#3A4560;font-size:12px;">No critical gaps! 🎉</span>'}
                        </div>""", unsafe_allow_html=True)
                if jd_skills:
                    total_sk = len(jd_skills)
                    match_pct = len(matched)/total_sk*100 if total_sk else 0
                    st.markdown(f"""<div style="background:#0D1420;border:1px solid #1E2940;
                        border-radius:12px;padding:18px;margin-top:10px;">
                        <div style="display:flex;align-items:center;gap:16px;margin-bottom:12px;">
                            <div style="flex:1;background:#1E2940;border-radius:8px;height:22px;overflow:hidden;">
                                <div style="background:linear-gradient(90deg,#00C2A8,#48BB78);
                                    width:{match_pct:.1f}%;height:100%;border-radius:8px;
                                    display:flex;align-items:center;padding-left:10px;">
                                    <span style="color:white;font-size:11px;font-weight:600;">
                                        {len(matched)} matched
                                    </span>
                                </div>
                            </div>
                            <span style="color:#C9A84C;font-weight:700;font-size:18px;">{match_pct:.0f}%</span>
                        </div>
                        <div style="display:flex;gap:16px;font-size:12px;">
                            <span style="color:#00C2A8;">● {len(matched)} Matched</span>
                            <span style="color:#E05C5C;">● {len(missing)} Missing</span>
                            <span style="color:#6B7A99;">Total JD Skills: {total_sk}</span>
                        </div></div>""", unsafe_allow_html=True)

            # Tab 2: Keywords
            with tabs[2]:
                st.markdown("<br/>", unsafe_allow_html=True)
                for kw in kw_dens[:15]:
                    present = kw["in_resume"]
                    clr = "#00C2A8" if present else "#E05C5C"
                    icon = "✓" if present else "✗"
                    st.markdown(f"""<div style="display:flex;align-items:center;gap:12px;
                        background:#0D1420;border:1px solid #1E2940;border-radius:8px;
                        padding:10px 14px;margin-bottom:6px;">
                        <span style="color:{clr};font-weight:700;font-size:14px;width:20px;">{icon}</span>
                        <span style="color:#C8D0E0;font-size:13px;font-weight:500;flex:1;">{kw['word']}</span>
                        <span style="color:#3A4560;font-size:11px;">freq: {kw['jd_freq']}</span>
                        <span style="background:{clr}22;color:{clr};border:1px solid {clr}44;
                            border-radius:4px;padding:2px 8px;font-size:11px;font-weight:600;">
                            {"In Resume" if present else "Missing"}</span>
                        </div>""", unsafe_allow_html=True)

            # Tab 3: Sections
            with tabs[3]:
                st.markdown("<br/>", unsafe_allow_html=True)
                for sec, data in sec_detail.items():
                    found = data["found"]; clr = data["color"]
                    st.markdown(f"""<div style="background:{clr}11;border:1px solid {clr}33;
                        border-radius:10px;padding:14px 16px;margin-bottom:8px;
                        display:flex;align-items:flex-start;gap:14px;">
                        <div style="background:{clr}22;border:1px solid {clr}44;border-radius:50%;
                            width:30px;height:30px;display:flex;align-items:center;justify-content:center;flex-shrink:0;">
                            <span style="color:{clr};font-weight:700;">{'✓' if found else '✗'}</span>
                        </div>
                        <div style="flex:1;">
                            <div style="color:{clr};font-weight:600;font-size:13px;margin-bottom:3px;">{sec}</div>
                            <div style="color:#6B7A99;font-size:12px;">
                                {'✅ Detected' if found else '⚠ ' + data['tips']}</div>
                        </div>
                        <span style="background:{clr}22;color:{clr};border-radius:20px;
                            padding:3px 10px;font-size:11px;font-weight:600;white-space:nowrap;">
                            {'Found' if found else 'Missing'}</span>
                        </div>""", unsafe_allow_html=True)
                found_cnt = sum(1 for v in sec_detail.values() if v["found"])
                completeness = int(found_cnt / len(sec_detail) * 100)
                clr = "#00C2A8" if completeness >= 75 else "#C9A84C" if completeness >= 50 else "#E05C5C"
                st.markdown(f"""<div style="background:#0D1420;border:1px solid #1E2940;
                    border-radius:12px;padding:16px;text-align:center;margin-top:12px;">
                    <div style="color:#6B7A99;font-size:11px;font-weight:600;
                        letter-spacing:1.5px;text-transform:uppercase;margin-bottom:6px;">
                        RESUME COMPLETENESS</div>
                    <div style="font-size:36px;font-weight:800;color:{clr};">{completeness}%</div>
                    <div style="color:#6B7A99;font-size:12px;">{found_cnt} of {len(sec_detail)} sections present</div>
                    </div>""", unsafe_allow_html=True)

            # Tab 4: Roadmap
            with tabs[4]:
                st.markdown("<br/>", unsafe_allow_html=True)
                st.markdown(f"""<div style="background:linear-gradient(135deg,#0D1420,#131D30);
                    border:1px solid #C9A84C33;border-radius:12px;padding:18px;margin-bottom:16px;">
                    <div style="color:#C9A84C;font-size:11px;font-weight:600;
                        letter-spacing:1.5px;text-transform:uppercase;margin-bottom:4px;">
                        PERSONALIZED LEARNING ROADMAP</div>
                    <div style="font-size:18px;font-weight:700;color:#F5D78E;">Path to {primary_role}</div>
                    </div>""", unsafe_allow_html=True)
                phase_colors = {"Phase 1":"#00C2A8","Phase 2":"#C9A84C","Phase 3":"#7B68EE"}
                cur_color = "#00C2A8"
                for step in roadmap:
                    is_phase = any(pk in step for pk in phase_colors)
                    if is_phase:
                        for pk, pv in phase_colors.items():
                            if pk in step: cur_color = pv; break
                        clean = step.replace("📘 ","").replace("🚀 ","").replace("🛠️ ","").strip()
                        st.markdown(f"""<div style="background:{cur_color}11;border:1px solid {cur_color}44;
                            border-radius:10px;padding:12px 16px;margin:14px 0 6px;">
                            <span style="color:{cur_color};font-weight:700;font-size:14px;">{clean}</span>
                            </div>""", unsafe_allow_html=True)
                    else:
                        wk = re.match(r'(Week \d+): (.+)', step)
                        wl, tp = (wk.group(1), wk.group(2)) if wk else ("", step)
                        st.markdown(f"""<div style="background:#0D1420;border:1px solid #1E2940;
                            border-radius:8px;padding:10px 16px;margin-bottom:6px;
                            display:flex;align-items:center;gap:14px;">
                            <span style="background:{cur_color}22;color:{cur_color};border-radius:6px;
                                padding:4px 8px;font-size:10px;font-weight:700;font-family:'Space Mono',monospace;
                                white-space:nowrap;">{wl}</span>
                            <span style="color:#C8D0E0;font-size:13px;">{tp}</span>
                            </div>""", unsafe_allow_html=True)

            # Tab 5: Interview Prep
            with tabs[5]:
                st.markdown("<br/>", unsafe_allow_html=True)
                q_by_skill = {}
                for item in interview_qs:
                    s = item["skill"]
                    q_by_skill.setdefault(s, []).append(item["question"])
                for skill, questions in q_by_skill.items():
                    with st.expander(f"  {skill.title()}  ({len(questions)} questions)"):
                        for i, q in enumerate(questions, 1):
                            st.markdown(f"""<div style="background:#0D1420;border:1px solid #1E2940;
                                border-radius:8px;padding:12px 16px;margin-bottom:8px;
                                display:flex;gap:12px;">
                                <span style="color:#7B68EE;font-weight:700;font-size:14px;
                                    font-family:'Space Mono',monospace;min-width:20px;">Q{i}</span>
                                <span style="color:#C8D0E0;font-size:13px;line-height:1.6;">{q}</span>
                                </div>""", unsafe_allow_html=True)
                st.markdown("<br/>", unsafe_allow_html=True)
                st.markdown("""<div style="color:#6B7A99;font-size:11px;font-weight:600;
                    letter-spacing:1.5px;text-transform:uppercase;margin-bottom:12px;">
                    RECOMMENDED GITHUB PROJECTS</div>""", unsafe_allow_html=True)
                if gh_projects:
                    gc1, gc2 = st.columns(2)
                    for i, proj in enumerate(gh_projects):
                        with (gc1 if i % 2 == 0 else gc2):
                            st.markdown(f"""<a href="{proj['url']}" target="_blank" style="text-decoration:none;">
                            <div style="background:#0D1420;border:1px solid #1E2940;border-radius:10px;
                                padding:14px 16px;margin-bottom:8px;">
                                <div style="color:#C9A84C;font-size:11px;font-weight:600;margin-bottom:4px;">
                                    {proj['skill'].title()}</div>
                                <div style="color:#E8EDF5;font-size:13px;font-weight:600;">⭐ {proj['name']}</div>
                                <div style="color:#3A4560;font-size:11px;margin-top:4px;">
                                    {proj['url'][:50]}...</div>
                            </div></a>""", unsafe_allow_html=True)

            # Tab 6: Resume Tips
            with tabs[6]:
                st.markdown("<br/>", unsafe_allow_html=True)
                st.markdown("""<div style="color:#6B7A99;font-size:11px;font-weight:600;
                    letter-spacing:1.5px;text-transform:uppercase;margin-bottom:12px;">
                    POWER BULLET POINTS</div>""", unsafe_allow_html=True)
                st.markdown("""<div style="background:#0A0E1F;border:1px solid #7B68EE33;
                    border-radius:10px;padding:12px 16px;margin-bottom:14px;">
                    <div style="color:#7B68EE;font-size:12px;">
                        💡 Replace X with real numbers. Quantified achievements get 40% more attention.
                    </div></div>""", unsafe_allow_html=True)
                for bp in bullets:
                    st.markdown(f"""<div style="background:#0D1420;border:1px solid #1E2940;
                        border-left:3px solid #C9A84C;border-radius:0 8px 8px 0;
                        padding:12px 16px;margin-bottom:8px;color:#C8D0E0;font-size:13px;line-height:1.6;">
                        • {bp}</div>""", unsafe_allow_html=True)
                st.markdown("<br/>", unsafe_allow_html=True)
                st.markdown("""<div style="color:#6B7A99;font-size:11px;font-weight:600;
                    letter-spacing:1.5px;text-transform:uppercase;margin-bottom:12px;">
                    INSIDER TIPS FOR AI/ML APPLICATIONS</div>""", unsafe_allow_html=True)
                tips = [
                    ("🏆 Projects > GPA","A well-documented ML project beats a 9.8 CGPA with no projects.","#C9A84C"),
                    ("📊 Quantify Everything","Don't say 'improved accuracy'. Say 'improved by 12% on 50K+ dataset'.","#00C2A8"),
                    ("🔑 ATS Keywords","Copy exact phrases from JD. ATS does exact string matching.","#7B68EE"),
                    ("📄 1 Page Rule","For internships, 1 page is ideal. Quality > quantity.","#E05C5C"),
                    ("🔗 Active Links","Ensure GitHub, LinkedIn, demo links are live.","#48BB78"),
                    ("✍️ Action Verbs","Start every bullet with: Built, Implemented, Trained, Deployed, Optimized.","#F687B3"),
                ]
                tc1, tc2 = st.columns(2)
                for i, (title, desc, clr) in enumerate(tips):
                    with (tc1 if i % 2 == 0 else tc2):
                        st.markdown(f"""<div style="background:#0D1420;border:1px solid {clr}33;
                            border-radius:10px;padding:14px 16px;margin-bottom:8px;">
                            <div style="color:{clr};font-weight:700;font-size:13px;margin-bottom:6px;">{title}</div>
                            <div style="color:#6B7A99;font-size:12px;line-height:1.6;">{desc}</div>
                            </div>""", unsafe_allow_html=True)

            # Tab 7: Cover Letter
            with tabs[7]:
                st.markdown("<br/>", unsafe_allow_html=True)
                company_inp = st.text_input("Company Name", placeholder="e.g. Google, Microsoft...", key="cl_company")
                final_cover = gen_cover_letter(primary_role, matched, missing, company_inp or "[Company]")
                st.markdown(f"""<div style="background:#0D1420;border:1px solid #1E2940;
                    border-radius:12px;padding:20px 24px;white-space:pre-wrap;
                    font-size:13px;color:#C8D0E0;line-height:1.8;border-left:3px solid #C9A84C;">
                    {final_cover}</div>""", unsafe_allow_html=True)
                st.text_area("Edit & Copy:", value=final_cover, height=260, key="cl_edit")

            # Tab 8: Resources
            with tabs[8]:
                st.markdown("<br/>", unsafe_allow_html=True)
                if jd_resources:
                    for item in jd_resources:
                        st.markdown(f"""<div style="background:#0D1420;border:1px solid #1E2940;
                            border-radius:12px;padding:16px 18px;margin-bottom:10px;">
                            <div style="color:#F5D78E;font-weight:700;font-size:14px;margin-bottom:10px;">
                                📚 {item['skill'].title()}</div>""", unsafe_allow_html=True)
                        rb1, rb2, rb3, _ = st.columns([1,1,1,1])
                        with rb1: st.link_button("▶ YouTube", url=item['youtube'], use_container_width=True)
                        with rb2: st.link_button("🎓 Course",  url=item['course'],  use_container_width=True)
                        with rb3: st.link_button("🔗 LinkedIn",url=item['linkedin'],use_container_width=True)
                        st.markdown("</div><div style='margin-bottom:4px;'></div>", unsafe_allow_html=True)

            # Download report
            st.markdown("<br/><hr/>", unsafe_allow_html=True)
            dl_col, _ = st.columns([1, 2])
            with dl_col:
                if st.button("📥 Download Full ATS Report (PDF)", key="pdf_dl"):
                    with st.spinner("Generating report..."):
                        fp = generate_pdf_report(primary_role, similarity, ats,
                                                  matched, missing, roadmap, jd_resources)
                    st.success(f"✅ Saved: {os.path.basename(fp)}")

    # ── SUB MODE 2: MULTI RESUME BATTLE ──────────────────────────────────────
    elif candidate_sub == "⚖️ Multi-Resume Battle (2–5)":
        st.markdown("<hr/>", unsafe_allow_html=True)
        st.markdown("""<div style="text-align:center;margin-bottom:20px;">
            <div style="color:#C9A84C;font-size:11px;font-weight:600;
                letter-spacing:2px;text-transform:uppercase;">RESUME ARENA</div>
            <div style="font-size:22px;font-weight:700;color:#E8EDF5;margin-top:4px;">
                Multi-Resume Battle ⚔️</div>
            <div style="color:#6B7A99;font-size:13px;margin-top:4px;">
                Upload 2–5 resumes — ranked by AI score</div>
            </div>""", unsafe_allow_html=True)

        with st.expander("🎯 Add Job Description for context (optional but recommended)"):
            compare_jd = st.text_area("", placeholder="Paste JD here for role-specific comparison...",
                                      height=80, label_visibility="collapsed", key="compare_jd")

        st.markdown("<br/>", unsafe_allow_html=True)
        st.markdown("""<div style="color:#6B7A99;font-size:11px;font-weight:600;
            letter-spacing:1.5px;text-transform:uppercase;margin-bottom:12px;">
            UPLOAD RESUMES (2–5)</div>""", unsafe_allow_html=True)

        CAND_COLORS = ["#00C2A8","#C9A84C","#7B68EE","#E05C5C","#48BB78"]
        CAND_LABELS = ["Candidate A","Candidate B","Candidate C","Candidate D","Candidate E"]
        up_cols = st.columns(5)
        cand_files = []
        for i in range(5):
            with up_cols[i]:
                clr = CAND_COLORS[i]
                st.markdown(f"""<div style="background:{clr}11;border:1px solid {clr}33;
                    border-radius:10px;padding:6px 10px;margin-bottom:6px;text-align:center;">
                    <div style="color:{clr};font-size:12px;font-weight:700;">
                        {CAND_LABELS[i]}</div></div>""", unsafe_allow_html=True)
                f = st.file_uploader("", type=["pdf","docx","txt"],
                                     key=f"cand_{i}", label_visibility="collapsed")
                cand_files.append(f)

        valid = [(i, f) for i, f in enumerate(cand_files) if f is not None]

        if len(valid) < 2:
            st.markdown("""<div style="background:#0D1420;border:1px dashed #1E2940;
                border-radius:10px;padding:20px;text-align:center;margin-top:16px;">
                <div style="color:#3A4560;font-size:13px;">
                    ⬆ Upload at least 2 resumes to compare</div></div>""", unsafe_allow_html=True)
        else:
            if st.button("⚔️ Compare All Resumes", type="primary",
                         use_container_width=True, key="compare_btn"):
                st.session_state["run_compare"] = True

        if len(valid) >= 2 and st.session_state.get("run_compare", False):
            with st.spinner(f"⚔️ Analyzing {len(valid)} resumes..."):
                candidates_c = []
                for orig_i, file in valid:
                    text = extract_text(file)
                    skills = set(extract_skills(text))
                    cjd = compare_jd if compare_jd and compare_jd.strip() else ""
                    if cjd:
                        jds_c = set(extract_skills(cjd))
                        matched_c = skills & jds_c
                        missing_c = jds_c - skills
                        sim_c = compute_score(clean_text(text), clean_text(cjd))
                        role_c, _ = detect_role(cjd, text)
                    else:
                        matched_c, missing_c, sim_c = skills, set(), 50.0
                        role_c, _ = detect_role("", text)
                    ats_c = ats_score(sim_c, matched_c, missing_c, len(text.split()), role_c)
                    sec_c = section_scores(text)
                    sec_tot_c = sum(v["score"] for v in sec_c.values())
                    candidates_c.append({
                        "label": CAND_LABELS[orig_i], "color": CAND_COLORS[orig_i],
                        "name": file.name, "skills": skills, "matched": matched_c,
                        "missing": missing_c, "sim": sim_c, "ats": ats_c,
                        "words": len(text.split()), "role": role_c,
                        "sec_total": sec_tot_c,
                    })
                candidates_c.sort(key=lambda x: x["ats"], reverse=True)
                for rank, c in enumerate(candidates_c): c["rank"] = rank + 1

            winner_c = candidates_c[0]
            st.markdown(f"""<div style="background:{winner_c['color']}15;
                border:2px solid {winner_c['color']}55;border-radius:16px;
                padding:20px;text-align:center;margin:20px 0;">
                <div style="color:{winner_c['color']};font-size:11px;font-weight:600;
                    letter-spacing:2px;margin-bottom:6px;">🏆 STRONGEST RESUME</div>
                <div style="font-size:24px;font-weight:800;color:{winner_c['color']};">
                    {winner_c['label']} — {winner_c['name']}</div>
                <div style="color:#6B7A99;font-size:13px;margin-top:6px;">
                    ATS: {winner_c['ats']}% · {len(winner_c['skills'])} skills · {winner_c['words']} words
                </div></div>""", unsafe_allow_html=True)

            ctabs = st.tabs(["🥇 Rankings","📊 Scorecard","🔥 Skill Heatmap","💡 Suggestions"])

            with ctabs[0]:
                st.markdown("<br/>", unsafe_allow_html=True)
                medals = ["🥇","🥈","🥉","4️⃣","5️⃣"]
                for c in candidates_c:
                    clr = c["color"]
                    st.markdown(f"""<div style="background:#0D1420;border:1px solid {clr}33;
                        border-left:3px solid {clr};border-radius:0 10px 10px 0;
                        padding:14px 18px;margin-bottom:8px;
                        display:flex;align-items:center;gap:16px;flex-wrap:wrap;">
                        <div style="font-size:24px;">{medals[c['rank']-1]}</div>
                        <div style="flex:1;min-width:140px;">
                            <div style="color:{clr};font-weight:700;font-size:14px;">{c['label']}</div>
                            <div style="color:#6B7A99;font-size:11px;">{c['name']} · {c['role']}</div>
                        </div>
                        <div style="text-align:center;min-width:64px;">
                            <div style="font-size:24px;font-weight:800;color:{clr};">{c['ats']}%</div>
                            <div style="color:#3A4560;font-size:10px;">ATS</div>
                        </div>
                        <div style="text-align:center;min-width:56px;">
                            <div style="font-size:18px;font-weight:700;color:#C9A84C;">
                                {len(c['skills'])}</div>
                            <div style="color:#3A4560;font-size:10px;">skills</div>
                        </div>
                        <div style="flex:2;min-width:120px;">
                            <div style="background:#1E2940;border-radius:3px;height:6px;overflow:hidden;">
                                <div style="background:{clr};width:{min(c['ats'],100)}%;
                                    height:100%;border-radius:3px;"></div>
                            </div>
                        </div></div>""", unsafe_allow_html=True)

            with ctabs[1]:
                st.markdown("<br/>", unsafe_allow_html=True)
                s_cols = st.columns(len(candidates_c))
                cats = [("ATS",lambda c:c["ats"],"#C9A84C"),
                        ("Skills",lambda c:min(len(c["skills"])*5,100),"#00C2A8"),
                        ("Length",lambda c:min(c["words"]/8,100),"#7B68EE"),
                        ("Sections",lambda c:min(c["sec_total"]/1.3,100),"#E05C5C"),
                        ("JD Match",lambda c:c["sim"],"#48BB78")]
                for col, c in zip(s_cols, candidates_c):
                    with col:
                        st.markdown(f"""<div style="background:#0D1420;border:1px solid {c['color']}33;
                            border-radius:12px;padding:14px;margin-bottom:4px;">
                            <div style="color:{c['color']};font-weight:700;font-size:13px;
                                margin-bottom:10px;text-align:center;">{c['label']}</div>""",
                            unsafe_allow_html=True)
                        for cat_name, fn, cc in cats:
                            val = round(fn(c), 1)
                            st.markdown(progress_bar_html(cat_name, val, 100, cc), unsafe_allow_html=True)
                        st.markdown("</div>", unsafe_allow_html=True)

            with ctabs[2]:
                st.markdown("<br/>", unsafe_allow_html=True)
                all_skills_set = set()
                for c in candidates_c: all_skills_set.update(c["skills"])
                all_skills_list = sorted(all_skills_set)
                if all_skills_list:
                    hdr = st.columns([2] + [1]*len(candidates_c))
                    with hdr[0]:
                        st.markdown("<div style='color:#6B7A99;font-size:11px;font-weight:600;padding:6px 0;'>SKILL</div>",
                                    unsafe_allow_html=True)
                    for j, c in enumerate(candidates_c):
                        with hdr[j+1]:
                            st.markdown(f"<div style='color:{c['color']};font-size:11px;font-weight:700;text-align:center;padding:6px 0;'>{c['label'].replace('Candidate ','')}</div>",
                                        unsafe_allow_html=True)
                    st.markdown("<div style='background:#1E2940;height:1px;margin-bottom:6px;'></div>", unsafe_allow_html=True)
                    for skill in all_skills_list:
                        presence = [skill in c["skills"] for c in candidates_c]
                        count = sum(presence)
                        row = st.columns([2] + [1]*len(candidates_c))
                        bar_c = "#00C2A8" if count==len(candidates_c) else "#C9A84C" if count>1 else "#E05C5C"
                        with row[0]:
                            st.markdown(f"""<div style="display:flex;align-items:center;gap:8px;padding:4px 0;">
                                <div style="background:{bar_c}22;border-left:3px solid {bar_c};
                                    padding:3px 8px;color:{bar_c};font-size:12px;">{skill.title()}</div>
                                <span style="color:#3A4560;font-size:10px;">{count}/{len(candidates_c)}</span>
                                </div>""", unsafe_allow_html=True)
                        for j, c in enumerate(candidates_c):
                            with row[j+1]:
                                has = skill in c["skills"]
                                clr = c["color"] if has else "#3A4560"
                                bg  = c["color"]+"22" if has else "#1A0505"
                                st.markdown(f"""<div style="text-align:center;background:{bg};
                                    border-radius:6px;padding:5px;margin:2px;
                                    color:{clr};font-weight:700;font-size:13px;">
                                    {'✓' if has else '✗'}</div>""", unsafe_allow_html=True)

            with ctabs[3]:
                st.markdown("<br/>", unsafe_allow_html=True)
                benchmark_skills = candidates_c[0]["skills"]
                for c in candidates_c:
                    unique = c["skills"] - benchmark_skills
                    missing_from_best = benchmark_skills - c["skills"]
                    sugg = []
                    if c["ats"] < 60: sugg.append(("🎯","ATS below 60% — add more role-specific keywords"))
                    if c["words"] < 250: sugg.append(("📝",f"Too short ({c['words']} words) — expand projects section"))
                    if c["words"] > 700: sugg.append(("✂️",f"Too long ({c['words']} words) — trim to 1 page"))
                    if missing_from_best and c["rank"] > 1:
                        top3 = list(missing_from_best)[:3]
                        sugg.append(("🔧",f"Add skills from top resume: {', '.join([s.title() for s in top3])}"))
                    if len(c["skills"]) < 6: sugg.append(("📚","Too few skills — list all frameworks and tools"))
                    if not sugg: sugg.append(("✅","Resume looks strong! Quantify achievements with numbers"))
                    with st.expander(f"{'🥇🥈🥉4️⃣5️⃣'[c['rank']-1]}  {c['label']} — {c['name']}  (ATS: {c['ats']}%)",
                                     expanded=(c["rank"]==1)):
                        st.markdown(f"""<div style="display:flex;gap:10px;flex-wrap:wrap;margin-bottom:12px;">
                            <span style="background:{c['color']}22;color:{c['color']};border:1px solid {c['color']}44;
                                border-radius:20px;padding:4px 12px;font-size:12px;font-weight:600;">
                                ATS: {c['ats']}%</span>
                            <span style="background:#C9A84C22;color:#C9A84C;border:1px solid #C9A84C44;
                                border-radius:20px;padding:4px 12px;font-size:12px;font-weight:600;">
                                Skills: {len(c['skills'])}</span>
                            <span style="background:#7B68EE22;color:#7B68EE;border:1px solid #7B68EE44;
                                border-radius:20px;padding:4px 12px;font-size:12px;font-weight:600;">
                                {c['words']} words</span>
                            </div>""", unsafe_allow_html=True)
                        for icon, tip in sugg:
                            st.markdown(f"""<div style="background:#0D1420;border:1px solid #1E2940;
                                border-left:3px solid {c['color']};border-radius:0 8px 8px 0;
                                padding:10px 14px;margin-bottom:6px;
                                display:flex;align-items:flex-start;gap:10px;">
                                <span style="font-size:15px;">{icon}</span>
                                <span style="color:#C8D0E0;font-size:13px;line-height:1.6;">{tip}</span>
                                </div>""", unsafe_allow_html=True)
                        if unique:
                            st.markdown(f"""<div style="background:#001F0E;border:1px solid #00C2A844;
                                border-radius:8px;padding:12px 14px;margin-top:8px;">
                                <div style="color:#00C2A8;font-size:12px;font-weight:600;margin-bottom:6px;">
                                    ✨ Unique Skills</div>
                                {"".join([skill_badge(s,"#00C2A8") for s in list(unique)[:6]])}
                                </div>""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# HR / RECRUITER MODE
# ══════════════════════════════════════════════════════════════════════════════
elif mode == "🏢 HR / Recruiter Mode":

    st.markdown("<hr/>", unsafe_allow_html=True)
    st.markdown("""<div style="font-size:12px;color:#6B7A99;font-weight:600;
        letter-spacing:1.5px;text-transform:uppercase;margin-bottom:12px;">
        STEP 1 — JOB DETAILS</div>""", unsafe_allow_html=True)

    jc1, jc2 = st.columns(2)
    with jc1:
        company_name = st.text_input("Company Name", placeholder="e.g. Google, TCS, Infosys", key="hr_company")
        job_role     = st.text_input("Job Role / Title", placeholder="e.g. AI/ML Engineer Intern", key="hr_role")
    with jc2:
        req_skills_inp = st.text_area("Required Skills (comma separated)",
                                      placeholder="e.g. Python, Machine Learning, TensorFlow, SQL, Git",
                                      height=100, key="hr_skills")
    jd_extra = st.text_area("Job Description (optional — for better matching)",
                             placeholder="Paste full JD for improved skill matching...",
                             height=80, key="hr_jd_extra")

    jd_text = ""
    if job_role:      jd_text += f"Role: {job_role}\n"
    if company_name:  jd_text += f"Company: {company_name}\n"
    if req_skills_inp: jd_text += f"Required Skills: {req_skills_inp}\n"
    if jd_extra:      jd_text += f"\n{jd_extra}"

    st.markdown("<hr style='border-color:#1E2940;margin:20px 0;'/>", unsafe_allow_html=True)
    st.markdown("""<div style="font-size:12px;color:#6B7A99;font-weight:600;
        letter-spacing:1.5px;text-transform:uppercase;margin-bottom:12px;">
        STEP 2 — BULK RESUME UPLOAD</div>""", unsafe_allow_html=True)

    uploaded_files = st.file_uploader("", type=["pdf","docx","txt"],
                                      accept_multiple_files=True,
                                      label_visibility="collapsed", key="hr_bulk")

    if uploaded_files:
        total = len(uploaded_files)
        n_sel, n_wait, n_rej = compute_selection_counts(total)
        st.markdown(f"""<div style="background:#0D1420;border:1px solid #1E2940;
            border-radius:12px;padding:16px 20px;margin-top:10px;">
            <div style="display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:12px;">
                <div>
                    <div style="color:#C9A84C;font-weight:700;font-size:16px;">{total} resumes uploaded</div>
                    <div style="color:#3A4560;font-size:12px;">Ready to screen</div>
                </div>
                <div style="display:flex;gap:20px;flex-wrap:wrap;">
                    <div style="text-align:center;">
                        <div style="font-size:22px;font-weight:800;color:#48BB78;">{n_sel}</div>
                        <div style="color:#6B7A99;font-size:10px;">will be Selected</div>
                    </div>
                    <div style="text-align:center;">
                        <div style="font-size:22px;font-weight:800;color:#C9A84C;">{n_wait}</div>
                        <div style="color:#6B7A99;font-size:10px;">will be Waitlisted</div>
                    </div>
                    <div style="text-align:center;">
                        <div style="font-size:22px;font-weight:800;color:#E05C5C;">{n_rej}</div>
                        <div style="color:#6B7A99;font-size:10px;">will be Rejected</div>
                    </div>
                </div>
            </div></div>""", unsafe_allow_html=True)

    st.markdown("<br/>", unsafe_allow_html=True)

    if not uploaded_files:
        st.markdown("""<div style="background:#0D1420;border:1px dashed #1E2940;
            border-radius:8px;padding:16px;text-align:center;color:#3A4560;font-size:13px;">
            📂 Upload resumes to begin bulk screening</div>""", unsafe_allow_html=True)
    elif not job_role:
        st.markdown("""<div style="background:#0A0E1F;border:1px solid #7B68EE33;
            border-radius:8px;padding:12px;text-align:center;color:#7B68EE;font-size:13px;">
            ✏️ Enter Job Role above to proceed</div>""", unsafe_allow_html=True)
    else:
        if st.button("⚙️  Screen All Resumes — Run AI Analysis", key="hr_screen_btn"):
            st.session_state["run_hr_screen"] = True

    if uploaded_files and job_role and st.session_state.get("run_hr_screen", False):
        jd_skills_hr = extract_skills(jd_text)
        if req_skills_inp:
            manual = [s.strip().lower() for s in req_skills_inp.split(",") if s.strip()]
            jd_skills_hr = list(set(jd_skills_hr + manual))

        total = len(uploaded_files)
        n_sel, n_wait, n_rej = compute_selection_counts(total)
        pb = st.progress(0, text="Starting...")
        hr_candidates = []

        for i, file in enumerate(uploaded_files):
            pb.progress((i+1)/total, text=f"Analyzing {i+1}/{total}: {file.name[:40]}...")
            try:
                text   = extract_text(file)
                scores = score_resume_bulk(text, jd_text, jd_skills_hr)
                hr_candidates.append({"name": file.name, "text": text, **scores})
            except Exception as e:
                hr_candidates.append({"name":file.name,"text":"","skills":set(),
                                       "matched":set(),"missing":set(),"sim":0,"ats":0,
                                       "role":"Unknown","sec_total":0,"composite":0,"words":0})
        pb.empty()

        hr_candidates.sort(key=lambda x: x["composite"], reverse=True)
        for rank, c in enumerate(hr_candidates): c["rank"] = rank + 1
        hr_candidates = assign_status(hr_candidates, n_sel, n_wait)

        st.session_state["hr_candidates"] = hr_candidates
        st.session_state["hr_jd_skills"]  = jd_skills_hr
        st.session_state["hr_n_sel"]      = n_sel
        st.session_state["hr_n_wait"]     = n_wait
        st.session_state["hr_n_rej"]      = n_rej
        st.session_state["hr_done"]       = True

    if st.session_state.get("hr_done") and "hr_candidates" in st.session_state:
        hr_candidates = st.session_state["hr_candidates"]
        n_sel  = st.session_state["hr_n_sel"]
        n_wait = st.session_state["hr_n_wait"]
        n_rej  = st.session_state["hr_n_rej"]
        total  = len(hr_candidates)

        st.markdown("<hr style='border-color:#1E2940;margin:24px 0;'/>", unsafe_allow_html=True)
        st.markdown(f"""<div style="background:linear-gradient(135deg,#0D1420,#131D30);
            border:1px solid #1E2940;border-radius:16px;padding:20px 24px;
            margin-bottom:20px;position:relative;overflow:hidden;">
            <div style="position:absolute;top:0;left:0;right:0;height:3px;
                background:linear-gradient(90deg,#48BB78,#C9A84C,#E05C5C);"></div>
            <div style="display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:16px;">
                <div>
                    <div style="color:#6B7A99;font-size:11px;font-weight:600;
                        letter-spacing:2px;margin-bottom:4px;">SCREENING COMPLETE</div>
                    <div style="font-size:20px;font-weight:800;color:#F5D78E;">
                        {total} resumes processed for {job_role}{' at ' + company_name if company_name else ''}</div>
                </div>
                <div style="display:flex;gap:20px;">
                    <div style="text-align:center;">
                        <div style="font-size:28px;font-weight:800;color:#48BB78;">{n_sel}</div>
                        <div style="color:#48BB78;font-size:11px;font-weight:600;">SELECTED</div>
                    </div>
                    <div style="text-align:center;">
                        <div style="font-size:28px;font-weight:800;color:#C9A84C;">{n_wait}</div>
                        <div style="color:#C9A84C;font-size:11px;font-weight:600;">WAITLISTED</div>
                    </div>
                    <div style="text-align:center;">
                        <div style="font-size:28px;font-weight:800;color:#E05C5C;">{n_rej}</div>
                        <div style="color:#E05C5C;font-size:11px;font-weight:600;">REJECTED</div>
                    </div>
                </div>
            </div></div>""", unsafe_allow_html=True)

        hr_tabs = st.tabs(["🏆 All Rankings","✅ Selected","⏳ Waitlisted",
                           "❌ Rejected","📊 Analytics","📧 Email Templates","📥 Export"])

        with hr_tabs[0]:
            st.markdown("<br/>", unsafe_allow_html=True)
            search_hr = st.text_input("🔍 Search by filename", placeholder="Type filename...", key="hr_search")
            filtered_hr = [c for c in hr_candidates if not search_hr or search_hr.lower() in c["name"].lower()]
            for c in filtered_hr:
                s_color = {"Selected":"#48BB78","Waitlisted":"#C9A84C","Rejected":"#E05C5C"}.get(c["status"],"#6B7A99")
                cc = score_color(c["composite"])
                st.markdown(f"""<div style="background:#0D1420;border:1px solid #1E2940;
                    border-left:3px solid {s_color};border-radius:0 10px 10px 0;
                    padding:14px 18px;margin-bottom:8px;
                    display:flex;align-items:center;gap:16px;flex-wrap:wrap;">
                    <div style="font-family:'Space Mono',monospace;color:#3A4560;font-size:12px;min-width:36px;">
                        #{c['rank']}</div>
                    <div style="flex:2;min-width:160px;">
                        <div style="color:#E8EDF5;font-weight:600;font-size:13px;">{c['name']}</div>
                        <div style="color:#3A4560;font-size:11px;">{c['role']} · {c['words']} words · {len(c['skills'])} skills</div>
                    </div>
                    <div style="text-align:center;min-width:64px;">
                        <div style="font-size:22px;font-weight:800;color:{cc};">{c['composite']}</div>
                        <div style="color:#3A4560;font-size:10px;">score</div>
                    </div>
                    <div style="text-align:center;min-width:56px;">
                        <div style="font-size:16px;font-weight:700;color:#7B68EE;">{c['ats']}%</div>
                        <div style="color:#3A4560;font-size:10px;">ATS</div>
                    </div>
                    <div style="text-align:center;min-width:56px;">
                        <div style="font-size:16px;font-weight:700;color:#00C2A8;">{len(c['matched'])}</div>
                        <div style="color:#3A4560;font-size:10px;">matched</div>
                    </div>
                    {status_pill(c['status'])}
                    <div style="flex:2;min-width:100px;">
                        <div style="background:#1E2940;border-radius:3px;height:6px;overflow:hidden;">
                            <div style="background:{cc};width:{min(c['composite'],100)}%;height:100%;border-radius:3px;"></div>
                        </div>
                    </div></div>""", unsafe_allow_html=True)

        with hr_tabs[1]:
            st.markdown("<br/>", unsafe_allow_html=True)
            selected_hr = [c for c in hr_candidates if c["status"] == "Selected"]
            st.markdown(f"""<div style="background:#001F0E;border:1px solid #48BB7844;
                border-radius:10px;padding:12px 18px;margin-bottom:16px;">
                <span style="color:#48BB78;font-weight:700;">✓ {len(selected_hr)} selected</span>
                <span style="color:#3A4560;font-size:12px;margin-left:10px;">
                    Top {round(len(selected_hr)/total*100)}% of {total} applicants</span>
                </div>""", unsafe_allow_html=True)
            for c in selected_hr:
                ms = "".join([skill_badge(s,"#48BB78") for s in list(c["matched"])[:6]])
                st.markdown(f"""<div style="background:#001F0E;border:1px solid #48BB7833;
                    border-radius:12px;padding:16px 18px;margin-bottom:10px;">
                    <div style="display:flex;justify-content:space-between;flex-wrap:wrap;gap:8px;margin-bottom:8px;">
                        <div>
                            <span style="color:#48BB78;font-weight:700;font-size:14px;">
                                #{c['rank']} {c['name']}</span>
                            <span style="color:#3A4560;font-size:11px;margin-left:8px;">{c['role']}</span>
                        </div>
                        <div style="display:flex;gap:12px;">
                            <span style="color:#C9A84C;font-weight:700;">{c['composite']} pts</span>
                            <span style="color:#00C2A8;">ATS: {c['ats']}%</span>
                        </div>
                    </div>
                    <div>{ms if ms else '<span style="color:#3A4560;font-size:12px;">No skills detected</span>'}</div>
                    </div>""", unsafe_allow_html=True)

        with hr_tabs[2]:
            st.markdown("<br/>", unsafe_allow_html=True)
            waitlisted_hr = [c for c in hr_candidates if c["status"] == "Waitlisted"]
            st.markdown(f"""<div style="background:#1A1200;border:1px solid #C9A84C44;
                border-radius:10px;padding:12px 18px;margin-bottom:16px;">
                <span style="color:#C9A84C;font-weight:700;">⏳ {len(waitlisted_hr)} waitlisted</span>
                <span style="color:#3A4560;font-size:12px;margin-left:10px;">
                    Will be contacted if selected candidates decline</span>
                </div>""", unsafe_allow_html=True)
            for c in waitlisted_hr:
                st.markdown(f"""<div style="background:#0D1420;border:1px solid #C9A84C33;
                    border-left:3px solid #C9A84C;border-radius:0 10px 10px 0;
                    padding:12px 18px;margin-bottom:8px;
                    display:flex;align-items:center;gap:16px;flex-wrap:wrap;">
                    <div style="color:#C9A84C;font-family:'Space Mono',monospace;font-size:12px;min-width:36px;">
                        #{c['rank']}</div>
                    <div style="flex:2;">
                        <div style="color:#E8EDF5;font-weight:600;font-size:13px;">{c['name']}</div>
                        <div style="color:#3A4560;font-size:11px;">{c['role']} · {len(c['matched'])} matched</div>
                    </div>
                    <div style="color:#C9A84C;font-weight:700;font-size:18px;">{c['composite']}</div>
                    <div style="color:#6B7A99;font-size:12px;">ATS: {c['ats']}%</div>
                    </div>""", unsafe_allow_html=True)

        with hr_tabs[3]:
            st.markdown("<br/>", unsafe_allow_html=True)
            rejected_hr = [c for c in hr_candidates if c["status"] == "Rejected"]
            st.markdown(f"""<div style="background:#1A0505;border:1px solid #E05C5C44;
                border-radius:10px;padding:12px 18px;margin-bottom:16px;">
                <span style="color:#E05C5C;font-weight:700;">✗ {len(rejected_hr)} rejected</span>
                <span style="color:#3A4560;font-size:12px;margin-left:10px;">
                    Auto rejection emails in Email tab</span>
                </div>""", unsafe_allow_html=True)
            for c in rejected_hr:
                st.markdown(f"""<div style="background:#0D1420;border:1px solid #E05C5C22;
                    border-left:3px solid #E05C5C44;border-radius:0 10px 10px 0;
                    padding:10px 18px;margin-bottom:6px;
                    display:flex;align-items:center;gap:16px;flex-wrap:wrap;">
                    <div style="color:#3A4560;font-family:'Space Mono',monospace;font-size:11px;min-width:36px;">
                        #{c['rank']}</div>
                    <div style="flex:2;">
                        <div style="color:#6B7A99;font-size:13px;">{c['name']}</div>
                        <div style="color:#3A4560;font-size:11px;">{len(c['matched'])} skills matched · {c['ats']}% ATS</div>
                    </div>
                    <div style="color:#E05C5C;font-size:16px;font-weight:700;">{c['composite']}</div>
                    </div>""", unsafe_allow_html=True)

        with hr_tabs[4]:
            st.markdown("<br/>", unsafe_allow_html=True)
            ranges = {"0–25":0,"26–50":0,"51–75":0,"76–100":0}
            for c in hr_candidates:
                s = c["composite"]
                if s<=25: ranges["0–25"]+=1
                elif s<=50: ranges["26–50"]+=1
                elif s<=75: ranges["51–75"]+=1
                else: ranges["76–100"]+=1
            bar_clrs = {"0–25":"#E05C5C","26–50":"#ED8936","51–75":"#C9A84C","76–100":"#00C2A8"}
            mx = max(ranges.values()) or 1
            st.markdown("""<div style="color:#6B7A99;font-size:11px;font-weight:600;
                letter-spacing:1.5px;text-transform:uppercase;margin-bottom:12px;">
                SCORE DISTRIBUTION</div>""", unsafe_allow_html=True)
            for label, count in ranges.items():
                pct = count/mx*100; clr = bar_clrs[label]
                st.markdown(f"""<div style="display:flex;align-items:center;gap:12px;margin-bottom:8px;">
                    <div style="width:70px;color:#6B7A99;font-size:12px;text-align:right;">{label}</div>
                    <div style="flex:1;background:#1E2940;border-radius:4px;height:22px;overflow:hidden;">
                        <div style="background:{clr};width:{pct:.1f}%;height:100%;border-radius:4px;
                            display:flex;align-items:center;padding-left:8px;">
                            <span style="color:white;font-size:11px;font-weight:600;">{count}</span>
                        </div>
                    </div></div>""", unsafe_allow_html=True)
            st.markdown("<br/>", unsafe_allow_html=True)
            all_missing_hr = Counter()
            for c in hr_candidates: all_missing_hr.update(c["missing"])
            if all_missing_hr:
                st.markdown("""<div style="color:#6B7A99;font-size:11px;font-weight:600;
                    letter-spacing:1.5px;text-transform:uppercase;margin-bottom:12px;">
                    MOST COMMON SKILL GAPS</div>""", unsafe_allow_html=True)
                for skill, count in all_missing_hr.most_common(10):
                    pct = count/total*100
                    st.markdown(f"""<div style="display:flex;align-items:center;gap:12px;margin-bottom:6px;">
                        <div style="width:120px;color:#C8D0E0;font-size:12px;">{skill.title()}</div>
                        <div style="flex:1;background:#1E2940;border-radius:3px;height:14px;overflow:hidden;">
                            <div style="background:#E05C5C;width:{min(pct,100):.1f}%;height:100%;border-radius:3px;"></div>
                        </div>
                        <div style="color:#E05C5C;font-size:12px;font-weight:600;min-width:80px;">
                            {count}/{total} ({pct:.0f}%)</div>
                        </div>""", unsafe_allow_html=True)
            avg_c = round(sum(c["composite"] for c in hr_candidates)/total,1)
            avg_a = round(sum(c["ats"] for c in hr_candidates)/total,1)
            avg_s = round(sum(len(c["skills"]) for c in hr_candidates)/total,1)
            st.markdown("<br/>", unsafe_allow_html=True)
            mc1,mc2,mc3 = st.columns(3)
            with mc1: st.metric("Avg Composite", f"{avg_c}")
            with mc2: st.metric("Avg ATS Score", f"{avg_a}%")
            with mc3: st.metric("Avg Skills", f"{avg_s}")

        with hr_tabs[5]:
            st.markdown("<br/>", unsafe_allow_html=True)

            # Status configs
            email_cfg = {
                "Selected": {
                    "color": "#48BB78", "icon": "✅",
                    "headline": "Congratulations! You are SELECTED",
                    "desc": "Interview invitation email — sent to shortlisted candidates",
                    "badge_bg": "#001F0E", "badge_border": "#48BB7844",
                },
                "Waitlisted": {
                    "color": "#C9A84C", "icon": "⏳",
                    "headline": "We will get back to you shortly",
                    "desc": "Waitlist hold email — candidate kept on standby",
                    "badge_bg": "#1A1200", "badge_border": "#C9A84C44",
                },
                "Rejected": {
                    "color": "#E05C5C", "icon": "❌",
                    "headline": "Thank you for applying — we cannot move further",
                    "desc": "Polite rejection email — professional closure",
                    "badge_bg": "#1A0505", "badge_border": "#E05C5C44",
                },
            }

            # Show all 3 side-by-side status indicators
            sel_cnt   = len([c for c in hr_candidates if c["status"] == "Selected"])
            wait_cnt  = len([c for c in hr_candidates if c["status"] == "Waitlisted"])
            rej_cnt   = len([c for c in hr_candidates if c["status"] == "Rejected"])

            ind1, ind2, ind3 = st.columns(3)
            for col, (status, cnt) in zip([ind1, ind2, ind3],
                [("Selected", sel_cnt), ("Waitlisted", wait_cnt), ("Rejected", rej_cnt)]):
                cfg = email_cfg[status]
                with col:
                    st.markdown(f"""
                    <div style="background:{cfg['badge_bg']};border:1px solid {cfg['badge_border']};
                        border-radius:10px;padding:12px 16px;text-align:center;margin-bottom:16px;">
                        <div style="font-size:22px;">{cfg['icon']}</div>
                        <div style="color:{cfg['color']};font-weight:700;font-size:14px;margin:4px 0;">
                            {status}</div>
                        <div style="color:{cfg['color']};font-size:20px;font-weight:800;">{cnt}</div>
                        <div style="color:#3A4560;font-size:10px;">candidates</div>
                    </div>""", unsafe_allow_html=True)

            st.markdown("<hr style='border-color:#1E2940;'/>", unsafe_allow_html=True)

            # Radio to pick which template to view — key includes status to force re-render
            email_status = st.radio(
                "📧 View email template for:",
                ["Selected", "Waitlisted", "Rejected"],
                horizontal=True,
                key="hr_email_radio"
            )

            cfg = email_cfg[email_status]
            email_group = [c for c in hr_candidates if c["status"] == email_status]

            # Status-specific header card
            st.markdown(f"""
            <div style="background:{cfg['badge_bg']};border:1px solid {cfg['badge_border']};
                border-left:4px solid {cfg['color']};border-radius:0 12px 12px 0;
                padding:14px 18px;margin-bottom:16px;">
                <div style="display:flex;align-items:center;gap:12px;">
                    <span style="font-size:24px;">{cfg['icon']}</span>
                    <div>
                        <div style="color:{cfg['color']};font-weight:700;font-size:15px;">
                            {cfg['headline']}
                        </div>
                        <div style="color:#6B7A99;font-size:12px;margin-top:2px;">
                            {cfg['desc']} · {len(email_group)} recipients
                        </div>
                    </div>
                </div>
            </div>""", unsafe_allow_html=True)

            if email_group:
                sample = email_group[0]
                cand_name = (sample["name"]
                             .replace(".pdf","").replace(".docx","").replace(".txt",""))
                tmpl = email_template(
                    email_status,
                    company_name or "Our Company",
                    job_role,
                    cand_name
                )
                # Dynamic key ensures textarea re-renders when status changes
                st.text_area(
                    f"Email template — {email_status} ({len(email_group)} candidates will receive this)",
                    value=tmpl,
                    height=280,
                    key=f"hr_email_preview_{email_status}"
                )
                st.caption(f"💡 '{cand_name}' is shown as a sample name. Customize before bulk sending.")
            else:
                st.markdown(f"""
                <div style="background:#0D1420;border:1px dashed #1E2940;border-radius:10px;
                    padding:20px;text-align:center;">
                    <div style="color:#3A4560;font-size:13px;">
                        No {email_status.lower()} candidates in this batch.
                    </div>
                </div>""", unsafe_allow_html=True)

        with hr_tabs[6]:
            st.markdown("<br/>", unsafe_allow_html=True)
            csv_data = export_csv(hr_candidates)
            st.download_button("📥 Download Full Results (CSV)", data=csv_data,
                               file_name=f"ForgeHire_{job_role.replace(' ','_')}_{datetime.now().strftime('%Y%m%d_%H%M')}.csv",
                               mime="text/csv", use_container_width=True, key="hr_csv")
            st.markdown("<br/>", unsafe_allow_html=True)
            sel_csv = export_csv([c for c in hr_candidates if c["status"]=="Selected"])
            st.download_button("✅ Download Selected Only (CSV)", data=sel_csv,
                               file_name=f"ForgeHire_Selected_{datetime.now().strftime('%Y%m%d_%H%M')}.csv",
                               mime="text/csv", use_container_width=True, key="hr_sel_csv")
            st.markdown(f"""<br/><div style="background:#0D1420;border:1px solid #1E2940;
                border-radius:12px;padding:18px 20px;">
                <div style="color:#C9A84C;font-size:11px;font-weight:600;
                    letter-spacing:1.5px;text-transform:uppercase;margin-bottom:12px;">
                    SCREENING SUMMARY</div>
                <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;font-size:13px;">
                    <div style="color:#6B7A99;">Total processed:</div>
                    <div style="color:#E8EDF5;font-weight:600;">{total}</div>
                    <div style="color:#6B7A99;">Role:</div>
                    <div style="color:#E8EDF5;font-weight:600;">{job_role}</div>
                    <div style="color:#6B7A99;">Company:</div>
                    <div style="color:#E8EDF5;font-weight:600;">{company_name or 'Not specified'}</div>
                    <div style="color:#6B7A99;">Selected (10%):</div>
                    <div style="color:#48BB78;font-weight:700;">{n_sel}</div>
                    <div style="color:#6B7A99;">Waitlisted (15%):</div>
                    <div style="color:#C9A84C;font-weight:700;">{n_wait}</div>
                    <div style="color:#6B7A99;">Rejected (75%):</div>
                    <div style="color:#E05C5C;font-weight:700;">{n_rej}</div>
                    <div style="color:#6B7A99;">Date:</div>
                    <div style="color:#7B68EE;font-weight:600;">{datetime.now().strftime('%d %b %Y, %H:%M')}</div>
                </div></div>""", unsafe_allow_html=True)


# ── FOOTER ────────────────────────────────────────────────────────────────────
st.markdown("<br/><br/>", unsafe_allow_html=True)
st.markdown("""
<div style="text-align:center;border-top:1px solid #1E2940;padding:20px 0;">
    <span style="font-family:'Space Mono',monospace;font-size:10px;color:#3A4560;letter-spacing:2px;">
        FORGEHIRE  ·  AI RESUME & HIRING INTELLIGENCE  ·  CANDIDATE + HR PLATFORM
    </span>
</div>""", unsafe_allow_html=True)
