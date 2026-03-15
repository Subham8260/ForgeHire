from analyzer import extract_skills, compute_score
from preprocess import clean_text
from ats import ats_score

def compare_resumes(text1: str, text2: str):
    """
    Compare two resumes using real TF-IDF similarity, skill extraction and ATS scoring.
    """

    skills1 = set(extract_skills(text1))
    skills2 = set(extract_skills(text2))

    # Compute REAL similarity between the two resumes (not hardcoded)
    clean1 = clean_text(text1)
    clean2 = clean_text(text2)
    real_similarity = compute_score(clean1, clean2)

    ats_1 = ats_score(
        real_similarity,
        skills1,
        set(),
        len(text1.split()),
        "General"
    )

    ats_2 = ats_score(
        real_similarity,
        skills2,
        set(),
        len(text2.split()),
        "General"
    )

    # Determine winner based on ATS score, with skill count as tiebreaker
    if ats_1 > ats_2:
        winner = "Resume 1"
    elif ats_2 > ats_1:
        winner = "Resume 2"
    else:
        winner = "Resume 1" if len(skills1) >= len(skills2) else "Resume 2"

    return {
        "resume_1": {
            "ats_score": ats_1,
            "skills": sorted(list(skills1))
        },
        "resume_2": {
            "ats_score": ats_2,
            "skills": sorted(list(skills2))
        },
        "common_skills": sorted(list(skills1 & skills2)),
        "resume_1_unique": sorted(list(skills1 - skills2)),
        "resume_2_unique": sorted(list(skills2 - skills1)),
        "similarity_between_resumes": real_similarity,
        "winner": winner
    }