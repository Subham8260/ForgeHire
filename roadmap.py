ROLE_BASED_ROADMAP = {
    "AI Engineer": [
        "AI & Artificial Intelligence fundamentals",
        "Python for AI + NumPy & Pandas",
        "Machine Learning basics",
        "Deep Learning with Neural Networks",
        "Natural Language Processing (NLP)",
        "Transformers & Attention Models",
        "Large Language Models (LLMs)",
        "AI mini project",
        "Model optimization & deployment basics"
    ],

    "Machine Learning Engineer": [
        "Python programming for ML",
        "Data preprocessing & EDA",
        "Supervised learning algorithms",
        "Unsupervised learning techniques",
        "Model evaluation & hyperparameter tuning",
        "ML frameworks (Scikit-learn, TensorFlow, PyTorch)",
        "End-to-end ML project",
        "Basic model deployment"
    ],

    "Data Scientist": [
        "Python & statistics fundamentals",
        "Data cleaning & feature engineering",
        "Exploratory Data Analysis (EDA)",
        "Machine Learning algorithms",
        "Data visualization & storytelling",
        "Model evaluation",
        "Case-study based projects",
        "Business insights & reporting"
    ],

    "Data Engineer": [
        "SQL & database fundamentals",
        "Python for data engineering",
        "ETL pipelines & data ingestion",
        "Big data concepts",
        "Apache Spark basics",
        "Data warehousing",
        "Cloud data services",
        "End-to-end data pipeline project"
    ],

    "Data Analyst": [
        "Excel & SQL fundamentals",
        "Data cleaning with Pandas",
        "Exploratory data analysis",
        "Data visualization principles",
        "Dashboard tools (Power BI / Tableau)",
        "Business analytics case studies",
        "Reporting & insights presentation"
    ],

    "Frontend Developer": [
        "HTML fundamentals",
        "CSS styling & layouts",
        "JavaScript basics",
        "Frontend frameworks (React / Angular / Vue)",
        "Responsive web design",
        "API integration",
        "Frontend mini project",
        "Performance optimization"
    ],

    "Backend Developer": [
        "Backend programming fundamentals",
        "APIs & REST architecture",
        "Backend frameworks (Django / Flask / Node)",
        "Authentication & authorization",
        "Database management (SQL / NoSQL)",
        "Server-side optimization",
        "Backend project",
        "Deployment & scaling basics"
    ],

    "Full Stack Developer": [
        "Frontend fundamentals",
        "Backend fundamentals",
        "REST APIs & databases",
        "Frontend frameworks (React)",
        "Backend frameworks (Node / Django)",
        "Full stack project",
        "Testing & debugging",
        "Deployment (Cloud / VPS)"
    ],

    "Cloud Engineer": [
        "Cloud computing fundamentals",
        "AWS / Azure / GCP services",
        "Linux & networking basics",
        "Virtual machines & storage",
        "Containerization (Docker)",
        "Cloud security basics",
        "Cloud deployment project"
    ],

    "DevOps Engineer": [
        "Linux & system administration",
        "Version control (Git)",
        "CI/CD pipelines",
        "Docker & containerization",
        "Kubernetes & orchestration",
        "Infrastructure as Code (IaC)",
        "Monitoring & logging",
        "DevOps automation project"
    ],

    "Cyber Security Analyst": [
        "Cyber security fundamentals",
        "Networking & protocols",
        "System & network security",
        "Vulnerability assessment",
        "Penetration testing basics",
        "Security tools & frameworks",
        "Incident response",
        "Security case study project"
    ],

    "Software Developer": [
        "Programming fundamentals",
        "Data structures & algorithms",
        "Object-oriented programming",
        "Software development lifecycle",
        "System design basics",
        "Version control (Git)",
        "Mini software project",
        "Interview preparation"
    ]
}


def generate_roadmap(role, missing_skills):
    """
    Generate a structured, role-based and personalized learning roadmap.
    """

    roadmap = []
    week = 1

    core_plan = ROLE_BASED_ROADMAP.get(
        role,
        ROLE_BASED_ROADMAP["Software Developer"]
    )

    roadmap.append("📘 Phase 1: Foundation")
    for topic in core_plan[:2]:
        roadmap.append(f"Week {week}: {topic}")
        week += 1

    roadmap.append("🚀 Phase 2: Core Role Skills")
    for topic in core_plan[2:]:
        roadmap.append(f"Week {week}: {topic}")
        week += 1

    if missing_skills:
        roadmap.append("🛠️ Phase 3: Skill Gap Improvement")
        for skill in sorted(missing_skills):
            roadmap.append(f"Week {week}: Strengthen missing skill → {skill}")
            week += 1

    return roadmap
