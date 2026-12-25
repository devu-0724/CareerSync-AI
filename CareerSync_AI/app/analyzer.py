import re
from pathlib import Path

ROLE_SKILLS = {
    "Data Analyst": ["Excel", "SQL", "Python", "Power BI", "Statistics", "Data Visualization", "Pandas"],
    "Python Developer": ["Python", "OOP", "Flask", "Django", "SQL", "Git", "REST API"],
    "Web Developer": ["HTML", "CSS", "JavaScript", "Bootstrap", "Python", "SQL", "Git"],
    "Software Developer": ["Programming", "Data Structures", "OOP", "Java", "Python", "SQL", "Git"],
    "Data Scientist": ["Python", "Statistics", "Machine Learning", "Pandas", "NumPy", "SQL", "Data Visualization"]
}

ALIASES = {
    "excel": ["excel", "ms excel", "microsoft excel", "spreadsheet"],
    "sql": ["sql", "mysql", "sql server", "postgresql", "sqlite"],
    "python": ["python", "python3"],
    "power bi": ["power bi", "powerbi"],
    "statistics": ["statistics", "statistical analysis", "probability"],
    "data visualization": ["data visualization", "visualization", "matplotlib", "seaborn"],
    "pandas": ["pandas"],
    "numpy": ["numpy"],
    "machine learning": ["machine learning", "ml", "scikit-learn", "sklearn"],
    "oop": ["oop", "object oriented programming", "object-oriented"],
    "flask": ["flask"],
    "django": ["django"],
    "git": ["git", "github"],
    "rest api": ["rest api", "restful api", "api development"],
    "html": ["html", "html5"],
    "css": ["css", "css3"],
    "javascript": ["javascript", "js"],
    "bootstrap": ["bootstrap"],
    "programming": ["programming", "c++", "c#", "java", "coding"],
    "data structures": ["data structures", "dsa", "algorithms"],
    "java": ["java"],
}

def extract_skills(text):
    lower = re.sub(r"\s+", " ", text.lower())
    found = []
    for skill, terms in ALIASES.items():
        if any(re.search(r"(?<![a-z0-9])" + re.escape(term) + r"(?![a-z0-9])", lower) for term in terms):
            found.append(skill.title() if skill not in ("oop", "sql", "html", "css", "git", "rest api") else skill.upper() if skill in ("oop", "sql", "html", "css", "git") else "REST API")
    # normalize display labels
    mapping = {"Power Bi": "Power BI", "Data Visualization": "Data Visualization",
               "Machine Learning": "Machine Learning", "Rest API": "REST API",
               "Oop": "OOP", "Sql": "SQL", "Html": "HTML", "Css": "CSS", "Git": "Git"}
    return sorted(set(mapping.get(x, x) for x in found))

def analyze_resume(text, target_role):
    required = ROLE_SKILLS.get(target_role, ROLE_SKILLS["Data Analyst"])
    found = extract_skills(text)
    found_lower = {x.lower() for x in found}
    matched = [s for s in required if s.lower() in found_lower]
    missing = [s for s in required if s.lower() not in found_lower]
    score = round((len(matched) / len(required)) * 100) if required else 0
    return {"required": required, "found": found, "matched": matched, "missing": missing, "score": score}

def read_resume(path):
    suffix = Path(path).suffix.lower()
    if suffix == ".txt":
        return Path(path).read_text(encoding="utf-8", errors="ignore")
    if suffix == ".pdf":
        import pdfplumber
        pages = []
        with pdfplumber.open(path) as pdf:
            for page in pdf.pages:
                pages.append(page.extract_text() or "")
        return "\n".join(pages)
    if suffix == ".docx":
        from docx import Document
        doc = Document(path)
        return "\n".join(p.text for p in doc.paragraphs)
    raise ValueError("Unsupported resume format")
