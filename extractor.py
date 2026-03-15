import pdfplumber
import docx

def extract_from_pdf(file):
    text = ""
    with pdfplumber.open(file) as pdf:
        for page in pdf.pages:
            text += (page.extract_text() or "") + "\n"
    return text

def extract_from_docx(file):
    doc = docx.Document(file)
    return "\n".join(p.text for p in doc.paragraphs)

def extract_text(file):
    if file.name.endswith(".pdf"):
        return extract_from_pdf(file)
    elif file.name.endswith(".docx"):
        return extract_from_docx(file)
    else:
        return file.read().decode("utf-8")
