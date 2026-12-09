"""
Matching Engine V3.3 - cross-line evidence-aware resume/job matching.

Place this file in /content/resume_model_v4/modules/.
Requires the sibling skills_extractor.py created by the V2 notebook cell.
"""
import re
import json
from pathlib import Path

SKILL_ALIASES = {
    "Python": [
        "python",
        "python programming"
    ],
    "Java": [
        "java",
        "java programming"
    ],
    "PHP": [
        "php"
    ],
    "JavaScript": [
        "javascript",
        "js"
    ],
    "C++": [
        "c++"
    ],
    "C": [
        "c programming"
    ],
    "Kotlin": [
        "kotlin"
    ],
    "TypeScript": [
        "typescript"
    ],
    "HTML": [
        "html",
        "html5"
    ],
    "CSS": [
        "css",
        "css3"
    ],
    "React": [
        "react",
        "react.js",
        "reactjs"
    ],
    "Node.js": [
        "node.js",
        "nodejs",
        "node js"
    ],
    "Express.js": [
        "express.js",
        "expressjs",
        "express js"
    ],
    "Django": [
        "django"
    ],
    "Flask": [
        "flask"
    ],
    "Spring Boot": [
        "spring boot",
        "springboot"
    ],
    "Angular": [
        "angular"
    ],
    "Android": [
        "android"
    ],
    "Android Development": [
        "android development",
        "android app development",
        "android application development"
    ],
    "Android Studio": [
        "android studio"
    ],
    "XML": [
        "xml"
    ],
    "Flutter": [
        "flutter"
    ],
    "Firebase": [
        "firebase"
    ],
    "MySQL": [
        "mysql",
        "mysql database"
    ],
    "SQL": [
        "sql",
        "sql queries",
        "structured query language"
    ],
    "PostgreSQL": [
        "postgresql",
        "postgres"
    ],
    "MongoDB": [
        "mongodb",
        "mongo db"
    ],
    "SQLite": [
        "sqlite"
    ],
    "Redis": [
        "redis"
    ],
    "Database Design": [
        "database design",
        "database schema"
    ],
    "Machine Learning": [
        "machine learning",
        "ml"
    ],
    "Deep Learning": [
        "deep learning"
    ],
    "Artificial Intelligence": [
        "artificial intelligence",
        "ai"
    ],
    "TensorFlow": [
        "tensorflow"
    ],
    "PyTorch": [
        "pytorch"
    ],
    "Scikit-learn": [
        "scikit-learn",
        "sklearn"
    ],
    "Pandas": [
        "pandas"
    ],
    "NumPy": [
        "numpy"
    ],
    "Data Analysis": [
        "data analysis",
        "data analytics"
    ],
    "REST API": [
        "rest api",
        "rest apis",
        "restful api",
        "restful apis",
        "rest api development"
    ],
    "REST API Integration": [
        "rest api integration",
        "integrating rest apis",
        "integration of rest apis"
    ],
    "API Integration": [
        "api integration",
        "integrating apis",
        "integration of apis"
    ],
    "Debugging": [
        "debugging",
        "debug",
        "debugging skills"
    ],
    "Room Database": [
        "room database",
        "android room",
        "room persistence library"
    ],
    "MVVM Architecture": [
        "mvvm",
        "mvvm architecture",
        "model view viewmodel"
    ],
    "Retrofit": [
        "retrofit",
        "retrofit library"
    ],
    "Jetpack Compose": [
        "jetpack compose",
        "compose ui"
    ],
    "Play Store Deployment": [
        "play store deployment",
        "published on play store",
        "published to play store",
        "google play deployment",
        "deployed to play store"
    ],
    "Backend Development": [
        "backend development",
        "backend developer",
        "backend applications",
        "backend application",
        "backend systems",
        "server-side development",
        "server side development",
        "server-side programming",
        "php mysql backend",
        "backend"
    ],
    "API Development": [
        "api development",
        "developing apis"
    ],
    "JSON": [
        "json",
        "json data"
    ],
    "GraphQL": [
        "graphql"
    ],
    "Microservices": [
        "microservices",
        "microservice architecture"
    ],
    "Authentication": [
        "authentication",
        "user authentication"
    ],
    "JWT": [
        "jwt",
        "json web token",
        "json web tokens"
    ],
    "API Security": [
        "api security",
        "secure api development"
    ],
    "OOP": [
        "object oriented programming",
        "object-oriented programming",
        "oop"
    ],
    "Data Structures and Algorithms": [
        "data structures and algorithms",
        "data structures",
        "algorithms",
        "dsa"
    ],
    "Git": [
        "git",
        "git version control"
    ],
    "GitHub": [
        "github"
    ],
    "GitLab": [
        "gitlab"
    ],
    "AWS": [
        "aws",
        "amazon web services"
    ],
    "Google Cloud": [
        "google cloud",
        "gcp"
    ],
    "Microsoft Azure": [
        "microsoft azure",
        "azure"
    ],
    "Docker": [
        "docker"
    ],
    "Kubernetes": [
        "kubernetes",
        "k8s"
    ],
    "CI/CD": [
        "ci/cd",
        "continuous integration",
        "continuous deployment"
    ],
    "Linux": [
        "linux"
    ],
    "Postman": [
        "postman",
        "postman api testing"
    ],
    "XAMPP": [
        "xampp"
    ],
    "Figma": [
        "figma"
    ],
    "Power BI": [
        "power bi"
    ],
    "Excel": [
        "excel",
        "microsoft excel"
    ],
    "Communication": [
        "communication",
        "communication skills",
        "verbal communication",
        "written communication"
    ],
    "Teamwork": [
        "teamwork",
        "team work",
        "team player",
        "working in a team"
    ],
    "Collaboration": [
        "collaboration",
        "collaborative work",
        "cross-functional collaboration"
    ],
    "Problem Solving": [
        "problem solving",
        "problem-solving"
    ],
    "Time Management": [
        "time management",
        "time-management"
    ],
    "Leadership": [
        "leadership",
        "team leadership"
    ],
    "Analytical Thinking": [
        "analytical thinking",
        "analytical skills"
    ],
    "Adaptability": [
        "adaptability",
        "adaptable"
    ],
    "Project Management": [
        "project management"
    ],
    "Creativity": [
        "creativity",
        "creative thinking"
    ]
}
SOFT_SKILLS = set([
    "Adaptability",
    "Analytical Thinking",
    "Collaboration",
    "Communication",
    "Creativity",
    "Leadership",
    "Problem Solving",
    "Project Management",
    "Teamwork",
    "Time Management"
])
SECTION_WEIGHTS = {"required": 70, "preferred": 20, "soft": 10}

# Scores are transparent evidence credits, not probabilities:
# Demonstrated=1.00, Listed=0.60, Mentioned=0.30,
# Needs verification=0.25, Missing=0.00.
EVIDENCE_CREDITS = {
    "DEMONSTRATED": 1.00,
    "LISTED": 0.60,
    "MENTIONED": 0.30,
    "NEEDS VERIFICATION": 0.25,
    "MISSING": 0.00,
}

def _norm(value):
    value = str(value).lower().replace("&", " and ")
    value = re.sub(r"[\u2010-\u2015]", "-", value)
    value = re.sub(r"\s+", " ", value)
    return value.strip()

def _contains_phrase(text, phrase):
    text, phrase = _norm(text), _norm(phrase)
    pattern = r"(?<![a-z0-9+#.])" + re.escape(phrase) + r"(?![a-z0-9+#.])"
    return bool(re.search(pattern, text))

def _aliases_for(skill):
    return list(dict.fromkeys([skill] + SKILL_ALIASES.get(skill, [])))

def extract_canonical_skills(text):
    found = []
    for canonical, aliases in SKILL_ALIASES.items():
        if any(_contains_phrase(text, term) for term in [canonical] + aliases):
            found.append(canonical)

    # Avoid counting a specific compound skill twice as its broader parent.
    if "Android Development" in found and "Android" in found:
        found.remove("Android")
    if "REST API Integration" in found and "REST API" in found:
        found.remove("REST API")

    return sorted(set(found))


def classify_job_description(job_description):
    sections = {
        "required": [],
        "preferred": [],
        "soft": []
    }

    text = str(job_description or "")
    text = text.replace("\r\n", "\n").replace("\r", "\n")

    # Remove Markdown heading markers without removing heading text.
    text = re.sub(r"(?m)^\s*#{1,6}\s*", "", text)

    # Recognize section headings in both multiline and single-line JDs.
    heading_pattern = re.compile(
        r"(?i)(?<![a-z0-9])"
        r"(required(?:\s+technical)?\s+skills?|"
        r"mandatory\s+skills?|"
        r"essential\s+skills?|"
        r"must\s+have(?:\s+skills?)?|"
        r"preferred(?:\s+technical)?\s+skills?|"
        r"good\s+to\s+have(?:\s+skills?)?|"
        r"nice\s+to\s+have(?:\s+skills?)?|"
        r"desirable\s+skills?|"
        r"soft\s+skills?|"
        r"personal\s+skills?|"
        r"interpersonal\s+skills?|"
        r"key\s+responsibilities|"
        r"responsibilities|"
        r"job\s+overview|"
        r"education(?:\s+and\s+experience)?|"
        r"qualifications|"
        r"about\s+the\s+role)"
        r"\s*[:\-]?\s*"
    )

    matches = list(heading_pattern.finditer(text))

    for i, match in enumerate(matches):
        heading = re.sub(
            r"\s+", " ", match.group(1).lower()
        ).strip()

        content_end = (
            matches[i + 1].start()
            if i + 1 < len(matches)
            else len(text)
        )

        content = text[match.end():content_end].strip()

        if heading.startswith((
            "required", "mandatory", "essential", "must have"
        )):
            category = "required"

        elif heading.startswith((
            "preferred", "good to have",
            "nice to have", "desirable"
        )):
            category = "preferred"

        elif heading.startswith((
            "soft", "personal", "interpersonal"
        )):
            category = "soft"

        else:
            # Responsibilities, education, qualifications,
            # and job overview are not skill categories.
            category = None

        if category and content:
            sections[category].append(content)

    return sections



def _resume_lines(resume_text):
    heading_map = {
        "professional summary": "summary",
        "summary": "summary",
        "profile": "summary",
        "technical skills": "skills",
        "skills": "skills",
        "technical expertise": "skills",
        "professional experience": "experience",
        "work experience": "experience",
        "experience": "experience",
        "employment history": "experience",
        "projects": "projects",
        "personal projects": "projects",
        "education": "education",
    }
    current = "other"
    result = []
    for raw in resume_text.splitlines():
        line = raw.strip()
        if not line:
            continue
        clean = re.sub(r"^[#*•\-\s]+", "", line).strip().lower().rstrip(":")
        if clean in heading_map:
            current = heading_map[clean]
            continue
        result.append({"text": line, "section": current})
    return result

# A practical action verb in the same line as the skill is required
# before experience/project evidence is labelled DEMONSTRATED.
_ACTION = re.compile(
    r"\b(built|developed|created|implemented|integrated|designed|"
    r"deployed|maintained|tested|used|programmed|engineered|"
    r"managed|configured|automated|trained|analyzed|analysed)\b",
    re.IGNORECASE
)

_CONTEXT_RULES = {
    "Android Development": [
        r"\b(developed|built|created|implemented)\b.{0,100}\bandroid\b.{0,50}\b(app|application)\b",
        r"\bandroid\b.{0,60}\b(app|application)\b.{0,40}\b(developed|built|created)\b",
    ],
    "REST API Integration": [
        r"\b(integrated|implemented|developed|built)\b.{0,100}\brest\s*apis?\b",
        r"\brest\s*api\s+integration\b",
    ],
    "API Integration": [
        r"\b(integrated|implemented)\b.{0,80}\bapis?\b",
    ],
    "Debugging": [
        r"\b(debugged|debugging|debug)\b.{0,60}\b(app|application|code|software|program)\b",
        r"\b(app|application|code|software|program)\b.{0,60}\b(debugged|debugging|debug)\b",
    ],
    "Play Store Deployment": [
        r"\b(published|deployed|released)\b.{0,120}\b(play\s*store|google\s*play)\b",
        r"\b(play\s*store|google\s*play)\b.{0,80}\b(published|deployed|released)\b",
    ],
    "Backend Development": [
        r"\b(built|developed|implemented|created)\b.{0,70}\bbackend\b",
        r"\bphp\s*/\s*mysql\s+backend\b",
        r"\bbackend\b.{0,50}\b(rest api|mysql|php)\b",
    ],
    "API Development": [
        r"\b(developed|built|created|implemented)\b.{0,140}\brest\s*apis?\b",
        r"\b(developed|built|created|implemented)\b.{0,140}\bbackend\b.{0,80}\brest\s*apis?\b",
        r"\brest\s*api\s+development\b",
    ],
    "Communication": [
        r"\bmentored students\b",
        r"\bgathered client requirements\b",
        r"\bcommunicated with clients\b",
    ],
    "Teamwork": [
        r"\bcoordinated project delivery\b",
        r"\bled the .*team\b",
        r"\bworked with .*team\b",
        r"\bcollaborated with\b",
    ],
    "Collaboration": [
        r"\bcoordinated project delivery\b",
        r"\bcollaborated with\b",
        r"\bworked with .*team\b",
    ],
    "Problem Solving": [
        r"\btroubleshoot(?:ed|ing)?\b",
        r"\bresolved .*issues\b",
    ],
    "Leadership": [
        r"\bled the .*team\b",
        r"\bteam lead\b",
        r"\bmanaged .*team\b",
    ],
    "Time Management": [
        r"\bmanaged project timelines\b",
        r"\bdelivered .*deadlines\b",
    ],
    "Analytical Thinking": [
        r"\banalyzed .*data\b",
        r"\banalysed .*data\b",
        r"\banalytical thinking\b",
    ],
}

def _direct_evidence(skill, lines):
    matches = []
    for item in lines:
        line = item["text"]
        if any(_contains_phrase(line, alias) for alias in _aliases_for(skill)):
            matches.append(item)
    return matches

def _context_windows(lines, max_lines=3):
    """Join nearby resume lines within the same section to catch wrapped sentences."""
    windows = []
    for i, item in enumerate(lines):
        for size in range(2, max_lines + 1):
            group = lines[i:i + size]
            if len(group) != size:
                continue
            if len({x["section"] for x in group}) != 1:
                continue
            windows.append({
                "text": " ".join(x["text"] for x in group),
                "section": item["section"],
            })
    return windows


def _contextual_evidence(skill, lines):
    patterns = _CONTEXT_RULES.get(skill, [])
    candidates = list(lines) + _context_windows(lines)
    for item in candidates:
        for pattern in patterns:
            if re.search(pattern, item["text"], re.IGNORECASE):
                return item
    return None


_VERIFICATION_CONTEXT_RULES = {
    "Debugging": [r"\bdebugging support\b", r"\bprovided debugging assistance\b"],
    "Problem Solving": [r"\bdebugging support\b", r"\bprovided debugging assistance\b"],
}


def _verification_context(skill, lines):
    patterns = _VERIFICATION_CONTEXT_RULES.get(skill, [])
    for item in list(lines) + _context_windows(lines):
        for pattern in patterns:
            if re.search(pattern, item["text"], re.IGNORECASE):
                return item
    return None

def evaluate_skill(skill, lines):
    direct = _direct_evidence(skill, lines)

    # First, seek concrete practical evidence in experience/projects.
    practical = [
        x for x in direct
        if x["section"] in ("experience", "projects")
        and _ACTION.search(x["text"])
    ]
    if practical:
        return {
            "skill": skill, "status": "DEMONSTRATED",
            "evidence": practical[0]["text"], "source": practical[0]["section"],
            "reason": "Skill appears in a practical action statement."
        }

    # Ambiguous support statements should not be promoted to proven ability.
    verification = _verification_context(skill, lines)
    if verification:
        return {
            "skill": skill, "status": "NEEDS VERIFICATION",
            "evidence": verification["text"], "source": verification["section"],
            "reason": "The resume describes support or indirect exposure, not enough to confirm independent proficiency."
        }

    # Contextual evidence for concrete technical work can demonstrate a skill.
    contextual = _contextual_evidence(skill, lines)
    if contextual:
        if skill in SOFT_SKILLS:
            status = "NEEDS VERIFICATION"
            reason = "Related behavior appears, but the soft skill needs human verification."
        else:
            status = "DEMONSTRATED"
            reason = "A concrete development or delivery activity supports this skill."
        return {
            "skill": skill, "status": status,
            "evidence": contextual["text"], "source": contextual["section"],
            "reason": reason
        }

    # Explicit skills-section mentions are LISTED, not proof of practical use.
    listed = [x for x in direct if x["section"] == "skills"]
    if listed:
        return {
            "skill": skill, "status": "LISTED",
            "evidence": listed[0]["text"], "source": "skills",
            "reason": "Explicitly present in the resume skills section."
        }

    if direct:
        return {
            "skill": skill, "status": "MENTIONED",
            "evidence": direct[0]["text"], "source": direct[0]["section"],
            "reason": "Mentioned, but practical evidence was not found."
        }

    return {
        "skill": skill, "status": "MISSING",
        "evidence": None, "source": None,
        "reason": "No supporting phrase or contextual evidence was found."
    }

def analyze_resume(resume_text, job_description):
    lines = _resume_lines(resume_text)
    jd_sections = classify_job_description(job_description)
    report = {}
    active_weights = {}

    for section, jd_lines in jd_sections.items():
        job_skills = extract_canonical_skills("\n".join(jd_lines))
        if not job_skills:
            continue

        evaluations = [evaluate_skill(skill, lines) for skill in job_skills]
        earned = sum(EVIDENCE_CREDITS[x["status"]] for x in evaluations)
        coverage = earned / len(evaluations) * 100

        report[section] = {
            "coverage": round(coverage, 2),
            "total": len(evaluations),
            "demonstrated": sum(x["status"] == "DEMONSTRATED" for x in evaluations),
            "listed": sum(x["status"] == "LISTED" for x in evaluations),
            "mentioned": sum(x["status"] == "MENTIONED" for x in evaluations),
            "needs_verification": sum(x["status"] == "NEEDS VERIFICATION" for x in evaluations),
            "missing": sum(x["status"] == "MISSING" for x in evaluations),
            "skills": evaluations,
        }
        active_weights[section] = SECTION_WEIGHTS[section]

    total_weight = sum(active_weights.values())
    overall = (
        sum(report[s]["coverage"] * active_weights[s] / total_weight
            for s in active_weights)
        if total_weight else 0.0
    )

    all_job_skills = set()
    for data in report.values():
        all_job_skills.update(x["skill"] for x in data["skills"])
    resume_skills = set(extract_canonical_skills(resume_text))

    # Avoid listing a broad parent technology as an additional skill when
    # the JD already asks for its more specific development skill.
    additional_skills = resume_skills - all_job_skills
    parent_child_coverage = {
        "Android": {"Android Development"},
        "REST API": {"REST API Integration"},
    }
    for parent, children in parent_child_coverage.items():
        if children & all_job_skills:
            additional_skills.discard(parent)

    return {
        "overall_match": round(overall, 2),
        "score_note": (
            "Evidence score, not a hiring probability. Nearby wrapped lines are checked for evidence; broad parent skills are not repeated as additional when a specific JD skill covers them. Credits: "
            "Demonstrated=1.00, Listed=0.60, Mentioned=0.30, "
            "Needs verification=0.25, Missing=0.00."
        ),
        "sections": report,
        "weights": active_weights,
        "matched_skills": sorted(
            x["skill"] for data in report.values() for x in data["skills"]
            if x["status"] in ("DEMONSTRATED", "LISTED")
        ),
        "missing_skills": sorted(
            x["skill"] for data in report.values() for x in data["skills"]
            if x["status"] == "MISSING"
        ),
        "needs_verification": sorted(
            x["skill"] for data in report.values() for x in data["skills"]
            if x["status"] == "NEEDS VERIFICATION"
        ),
        "additional_skills": sorted(additional_skills),
        "resume_skills": sorted(resume_skills),
        "job_skills": sorted(all_job_skills),
    }

def save_report(result, output_path):
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(result, indent=4, ensure_ascii=False),
        encoding="utf-8"
    )
    return str(output_path)
