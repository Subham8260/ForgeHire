import spacy
import subprocess
import sys

def _load_model():
    try:
        return spacy.load("en_core_web_sm")
    except OSError:
        subprocess.run(
            [sys.executable, "-m", "spacy", "download", "en_core_web_sm"],
            check=True
        )
        return spacy.load("en_core_web_sm")

nlp = _load_model()

def extract_dynamic_skills(text):
    doc = nlp(text.lower())
    skills = set()
    for token in doc:
        if token.pos_ == "PROPN" and len(token.text) > 2:
            skills.add(token.text)
    return list(skills)
