def section_scores(resume_text):
    """
    Analyze resume sections and assign weighted scores
    based on keyword presence and frequency.
    """

    text = resume_text.lower()

    sections = {
        "Skills": {
            "keywords": ["skill", "skills", "technologies", "tools", "programming"],
            "max_score": 30
        },
        "Projects": {
            "keywords": ["project", "projects", "capstone", "mini project"],
            "max_score": 25
        },
        "Experience": {
            "keywords": ["experience", "internship", "work experience", "employment"],
            "max_score": 30
        },
        "Education": {
            "keywords": ["education", "degree", "bachelor", "master", "university"],
            "max_score": 15
        }
    }

    scores = {}

    for section, config in sections.items():
        keywords = config["keywords"]
        max_score = config["max_score"]

        count = sum(text.count(k) for k in keywords)

        if count == 0:
            score = 5  
            confidence = "Low"
        elif count == 1:
            score = int(max_score * 0.6)
            confidence = "Medium"
        else:
            score = max_score
            confidence = "High"

        scores[section] = {
            "score": score,
            "confidence": confidence
        }

    return scores
