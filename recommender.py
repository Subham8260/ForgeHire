DEFAULT_RESOURCES = {
    "youtube": "https://www.youtube.com/results?search_query=",
    "course": "https://www.udemy.com/courses/search/?q="
}

DEFAULT_LINKEDIN_SEARCH = "https://www.linkedin.com/search/results/people/?keywords="

SKILL_RESOURCES = {
    "python": {
        "youtube": "https://www.youtube.com/watch?v=bPrmA1SEN2k",
        "course": "https://www.udemy.com/course/complete-python-bootcamp/"
    },
    "java": {
        "youtube": "https://www.youtube.com/watch?v=eIrMbAQSU34",
        "course": "https://www.udemy.com/course/java-the-complete-java-developer-course/"
    },
    "c++": {
        "youtube": "https://www.youtube.com/watch?v=vLnPwxZdW4Y",
        "course": "https://www.udemy.com/course/beginning-c-plus-plus-programming/"
    },
    "javascript": {
        "youtube": "https://www.youtube.com/watch?v=PkZNo7MFNFg",
        "course": "https://www.udemy.com/course/the-complete-javascript-course/"
    },

    "ai": {
        "youtube": "https://www.youtube.com/watch?v=ad79nYk2keg",
        "course": "https://www.udemy.com/course/artificial-intelligence-az/"
    },
    "artificial intelligence": {
        "youtube": "https://www.youtube.com/watch?v=ad79nYk2keg",
        "course": "https://www.udemy.com/course/artificial-intelligence-az/"
    },
    "machine learning": {
        "youtube": "https://www.youtube.com/watch?v=2dH_qjc9mFg",
        "course": "https://www.udemy.com/course/complete-machine-learning-and-data-science-zero-to-mastery/"
    },
    "deep learning": {
        "youtube": "https://www.youtube.com/watch?v=VyWAvY2CF9c",
        "course": "https://www.coursera.org/learn/neural-networks-deep-learning"
    },
    "nlp": {
        "youtube": "https://www.youtube.com/watch?v=zlUpTlaxAKI",
        "course": "https://www.udemy.com/course/natural-language-processing-with-deep-learning-in-python/"
    },
    "llm": {
        "youtube": "https://www.youtube.com/watch?v=PeMlggyqz0Y",
        "course": "https://www.deeplearning.ai/short-courses/large-language-models/"
    },
    "transformer": {
        "youtube": "https://www.youtube.com/watch?v=TQQlZhbC5ps",
        "course": "https://www.coursera.org/learn/attention-models-in-nlp"
    },

    "data science": {
        "youtube": "https://www.youtube.com/watch?v=X3paOmcrTjQ",
        "course": "https://www.udemy.com/course/the-data-science-course-complete-data-science-bootcamp/"
    },
    "data analysis": {
        "youtube": "https://www.youtube.com/watch?v=VaSjiJMrq24",
        "course": "https://www.udemy.com/course/the-data-analyst-course-complete-data-analyst-bootcamp/"
    },
    "sql": {
        "youtube": "https://www.youtube.com/watch?v=323H_mOOWQ4",
        "course": "https://www.udemy.com/course/the-complete-sql-bootcamp/"
    },
    "excel": {
        "youtube": "https://www.youtube.com/watch?v=Vl0H-qTclOg",
        "course": "https://www.udemy.com/course/microsoft-excel-advanced-excel-formulas-functions/"
    },
    "power bi": {
        "youtube": "https://www.youtube.com/watch?v=AGrl-H87pRU",
        "course": "https://www.udemy.com/course/microsoft-power-bi-up-running-with-power-bi-desktop/"
    },
    "tableau": {
        "youtube": "https://www.youtube.com/watch?v=TPMlZxRRaBQ",
        "course": "https://www.udemy.com/course/tableau-accelerate-your-career/"
    },

    "react": {
        "youtube": "https://www.youtube.com/watch?v=bMknfKXIFA8",
        "course": "https://www.udemy.com/course/react-the-complete-guide-incl-redux/"
    },
    "django": {
        "youtube": "https://www.youtube.com/watch?v=F5mRW0jo-U4",
        "course": "https://www.udemy.com/course/python-and-django-full-stack-web-developer-bootcamp/"
    },
    "flask": {
        "youtube": "https://www.youtube.com/watch?v=Z1RJmh_OqeA",
        "course": "https://www.udemy.com/course/rest-api-flask-and-python/"
    },

    "cloud": {
        "youtube": "https://www.youtube.com/watch?v=dmGybCohHsw",
        "course": "https://www.udemy.com/course/cloud-computing-on-aws-ultimate-beginners-course-2022/"
    },
    "aws": {
        "youtube": "https://www.youtube.com/watch?v=ulprqHHWlng",
        "course": "https://www.udemy.com/course/aws-certified-solutions-architect-associate/"
    },
    "azure": {
        "youtube": "https://www.youtube.com/watch?v=NKEFWyqJ5XA",
        "course": "https://www.udemy.com/course/70532-azure/"
    },
    "docker": {
        "youtube": "https://www.youtube.com/watch?v=3c-iBn73dDE",
        "course": "https://www.udemy.com/course/docker-and-kubernetes-the-complete-guide/"
    },
    "kubernetes": {
        "youtube": "https://www.youtube.com/watch?v=X48VuDVv0do",
        "course": "https://www.udemy.com/course/learn-kubernetes/"
    },
    "devops": {
        "youtube": "https://www.youtube.com/watch?v=9pZ2xmsSDdo",
        "course": "https://www.udemy.com/course/devops-ci-cd-with-jenkins/"
    },

    "cyber security": {
        "youtube": "https://www.youtube.com/watch?v=inWWhr5tnEA",
        "course": "https://www.udemy.com/course/the-complete-cyber-security-course/"
    }
}

def get_learning_and_linkedin(jd_skills):
    """
    Generate learning resources for MULTIPLE skills extracted from Job Description.
    Each skill gets its own YouTube, course, and LinkedIn link.
    """

    results = []
    seen = set()

    for skill in jd_skills:

        normalized = skill.strip().lower()
        if normalized in seen:
            continue
        seen.add(normalized)

        if normalized in SKILL_RESOURCES:
            youtube = SKILL_RESOURCES[normalized]["youtube"]
            course = SKILL_RESOURCES[normalized]["course"]
            resource_type = "curated"
        else:
            youtube = DEFAULT_RESOURCES["youtube"] + normalized.replace(" ", "+")
            course = DEFAULT_RESOURCES["course"] + normalized.replace(" ", "+")
            resource_type = "search"

        results.append({
            "skill": skill,  
            "youtube": youtube,
            "course": course,
            "linkedin": DEFAULT_LINKEDIN_SEARCH + normalized.replace(" ", "%20"),
            "type": resource_type
        })

    return results
