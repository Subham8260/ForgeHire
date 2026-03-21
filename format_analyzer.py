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

def analyze_format(text):
    issues = []
    text_lower = text.lower()
    if "experience" not in text_lower and "project" not in text_lower:
        issues.append("Add an Experience or Projects section.")
    doc = nlp(text)
    verbs = sum(1 for t in doc if t.pos_ == "VERB")
    nouns = sum(1 for t in doc if t.pos_ == "NOUN")
    if verbs < 8:
        issues.append("Use more action verbs like developed, implemented.")
    if nouns < 20:
        issues.append("Resume lacks descriptive technical content.")
    if len(text.split()) < 200:
        issues.append("Resume is too short. Expand skills and projects.")
    return issues
