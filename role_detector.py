ROLE_EXPECTATIONS = {
    "AI Engineer": ["ai", "artificial intelligence", "nlp", "deep learning", "llm", "transformer"],
    "Machine Learning Engineer": ["machine learning", "ml", "model", "scikit", "tensorflow", "pytorch"],
    "Data Scientist": ["data science", "statistics", "python", "ml", "analysis"],
    "Data Engineer": ["data engineer", "etl", "pipeline", "big data", "sql", "spark"],
    "Data Analyst": ["data analysis", "excel", "dashboard", "power bi", "tableau", "sql"],
    "Frontend Developer": ["html", "css", "javascript", "react", "angular", "vue"],
    "Backend Developer": ["backend", "api", "django", "flask", "node", "java", "sql"],
    "Full Stack Developer": ["full stack", "frontend", "backend", "react", "node", "django"],
    "Cloud Engineer": ["cloud", "aws", "azure", "gcp", "devops"],
    "DevOps Engineer": ["devops", "ci/cd", "docker", "kubernetes", "jenkins"],
    "Cyber Security Analyst": ["cyber security", "security", "network", "penetration", "vulnerability"],
    "Software Developer": ["software", "developer", "programming", "coding"]
}

def detect_role(jd_text, resume_text, top_k=3):
    """
    Detects primary and secondary job roles based on JD and resume content.
    Returns:
      - primary_role (str)
      - matched_roles (list of tuples: (role, score))
    """

    jd_text = jd_text.lower()
    resume_text = resume_text.lower()

    scores = {}

    for role, keywords in ROLE_EXPECTATIONS.items():
        score = 0
        for kw in keywords:
            if kw in jd_text:
                score += 3 
            if kw in resume_text:
                score += 1
        if score > 0:
            scores[role] = score

    if not scores:
        return "Software Developer", []

    sorted_roles = sorted(scores.items(), key=lambda x: x[1], reverse=True)

    primary_role = sorted_roles[0][0]
    matched_roles = sorted_roles[:top_k]

    return primary_role, matched_roles

