from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import re

SKILL_ALIASES = {
    # Programming Languages
    "python": "python",
    "java": "java",
    "c++": "c++",
    "c": "c",
    "r": "r",
    "golang": "golang",
    "kotlin": "kotlin",
    "swift": "swift",
    "typescript": "typescript",

    # Web
    "html": "html",
    "css": "css",
    "javascript": "javascript",
    "react": "react",
    "angular": "angular",
    "vue": "vue",
    "django": "django",
    "flask": "flask",
    "node": "node",
    "nodejs": "node",

    # AI / ML / Data
    "ml": "machine learning",
    "machine learning": "machine learning",
    "deep learning": "deep learning",
    "dl": "deep learning",
    "ai": "artificial intelligence",
    "artificial intelligence": "artificial intelligence",
    "nlp": "nlp",
    "natural language processing": "nlp",
    "llm": "llm",
    "large language model": "llm",
    "transformer": "transformer",
    "data science": "data science",
    "data analysis": "data analysis",
    "data analytics": "data analysis",
    "statistics": "statistics",
    "tensorflow": "tensorflow",
    "pytorch": "pytorch",
    "keras": "keras",
    "scikit": "scikit-learn",
    "scikit-learn": "scikit-learn",
    "pandas": "pandas",
    "numpy": "numpy",
    "matplotlib": "matplotlib",

    # Database
    "sql": "sql",
    "mysql": "mysql",
    "postgresql": "postgresql",
    "mongodb": "mongodb",
    "nosql": "nosql",
    "database": "database",
    "oracle": "oracle",

    # Cloud & DevOps
    "cloud": "cloud",
    "aws": "aws",
    "azure": "azure",
    "gcp": "gcp",
    "docker": "docker",
    "kubernetes": "kubernetes",
    "devops": "devops",
    "ci/cd": "ci/cd",
    "jenkins": "jenkins",
    "git": "git",
    "linux": "linux",

    # Tools & BI
    "excel": "excel",
    "power bi": "power bi",
    "tableau": "tableau",
    "spark": "spark",
    "hadoop": "hadoop",
    "etl": "etl",

    # Security
    "cyber security": "cyber security",
    "cybersecurity": "cyber security",
    "security": "security",
    "penetration": "penetration testing",
    "network": "networking",
}

def extract_skills(text):
    text = text.lower()
    found = set()
    for alias, canonical in SKILL_ALIASES.items():
        # use word boundary style check to avoid partial matches
        if re.search(r'\b' + re.escape(alias) + r'\b', text):
            found.add(canonical)
    return list(found)

def compute_score(resume_text, jd_text):
    vectorizer = TfidfVectorizer(stop_words="english")
    vectors = vectorizer.fit_transform([resume_text, jd_text])
    score = cosine_similarity(vectors[0:1], vectors[1:2])[0][0]
    return round(score * 100, 2)