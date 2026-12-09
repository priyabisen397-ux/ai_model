
import re

SKILL_ALIASES = {'Python': ['python', 'python programming'], 'Java': ['java', 'java programming'], 'PHP': ['php'], 'JavaScript': ['javascript', 'js'], 'C++': ['c++'], 'C': ['c programming'], 'Kotlin': ['kotlin'], 'TypeScript': ['typescript'], 'HTML': ['html', 'html5'], 'CSS': ['css', 'css3'], 'React': ['react', 'react.js', 'reactjs'], 'Node.js': ['node.js', 'nodejs', 'node js'], 'Express.js': ['express.js', 'expressjs', 'express js'], 'Django': ['django'], 'Flask': ['flask'], 'Spring Boot': ['spring boot', 'springboot'], 'Angular': ['angular'], 'Android': ['android', 'android development'], 'Android Studio': ['android studio'], 'XML': ['xml'], 'Flutter': ['flutter'], 'Firebase': ['firebase'], 'MySQL': ['mysql', 'mysql database'], 'SQL': ['sql', 'sql queries', 'structured query language'], 'PostgreSQL': ['postgresql', 'postgres'], 'MongoDB': ['mongodb', 'mongo db'], 'SQLite': ['sqlite'], 'Redis': ['redis'], 'Database Design': ['database design', 'database schema'], 'Machine Learning': ['machine learning', 'ml'], 'Deep Learning': ['deep learning'], 'Artificial Intelligence': ['artificial intelligence', 'ai'], 'TensorFlow': ['tensorflow'], 'PyTorch': ['pytorch'], 'Scikit-learn': ['scikit-learn', 'sklearn'], 'Pandas': ['pandas'], 'NumPy': ['numpy'], 'Data Analysis': ['data analysis', 'data analytics'], 'REST API': ['rest api', 'rest apis', 'restful api', 'restful apis', 'rest api development', 'rest api integration', 'api integration'], 'Backend Development': ['backend development', 'backend developer', 'backend applications', 'backend application', 'backend systems', 'server-side development', 'server side development', 'server-side programming', 'php mysql backend', 'backend'], 'API Development': ['api development', 'developing apis'], 'JSON': ['json', 'json data'], 'GraphQL': ['graphql'], 'Microservices': ['microservices', 'microservice architecture'], 'Authentication': ['authentication', 'user authentication'], 'JWT': ['jwt', 'json web token', 'json web tokens'], 'API Security': ['api security', 'secure api development'], 'OOP': ['object oriented programming', 'object-oriented programming', 'oop'], 'Data Structures and Algorithms': ['data structures and algorithms', 'data structures', 'algorithms', 'dsa'], 'Git': ['git', 'git version control'], 'GitHub': ['github'], 'GitLab': ['gitlab'], 'AWS': ['aws', 'amazon web services'], 'Google Cloud': ['google cloud', 'gcp'], 'Microsoft Azure': ['microsoft azure', 'azure'], 'Docker': ['docker'], 'Kubernetes': ['kubernetes', 'k8s'], 'CI/CD': ['ci/cd', 'continuous integration', 'continuous deployment'], 'Linux': ['linux'], 'Postman': ['postman', 'postman api testing'], 'XAMPP': ['xampp'], 'Figma': ['figma'], 'Power BI': ['power bi'], 'Excel': ['excel', 'microsoft excel'], 'Communication': ['communication', 'communication skills', 'verbal communication', 'written communication'], 'Teamwork': ['teamwork', 'team work', 'team player', 'working in a team'], 'Collaboration': ['collaboration', 'collaborative work', 'cross-functional collaboration'], 'Problem Solving': ['problem solving', 'problem-solving', 'troubleshooting', 'debugging'], 'Time Management': ['time management', 'time-management'], 'Leadership': ['leadership', 'team leadership'], 'Analytical Thinking': ['analytical thinking', 'analytical skills'], 'Adaptability': ['adaptability', 'adaptable'], 'Project Management': ['project management'], 'Creativity': ['creativity', 'creative thinking']}

SOFT_SKILLS = set(['Adaptability', 'Analytical Thinking', 'Collaboration', 'Communication', 'Creativity', 'Leadership', 'Problem Solving', 'Project Management', 'Teamwork', 'Time Management'])

TECHNICAL_CATEGORIES = {'Programming Languages': ['Python', 'Java', 'PHP', 'JavaScript', 'C++', 'C', 'Kotlin', 'TypeScript'], 'Web Development': ['HTML', 'CSS', 'React', 'Node.js', 'Express.js', 'Django', 'Flask', 'Spring Boot', 'Angular'], 'Mobile Development': ['Android', 'Android Studio', 'XML', 'Flutter', 'Firebase'], 'Database': ['MySQL', 'SQL', 'PostgreSQL', 'MongoDB', 'SQLite', 'Redis', 'Database Design'], 'AI and Data': ['Machine Learning', 'Deep Learning', 'Artificial Intelligence', 'TensorFlow', 'PyTorch', 'Scikit-learn', 'Pandas', 'NumPy', 'Data Analysis'], 'Backend and API': ['REST API', 'Backend Development', 'API Development', 'JSON', 'GraphQL', 'Microservices', 'Authentication', 'JWT', 'API Security', 'OOP', 'Data Structures and Algorithms'], 'Cloud and DevOps': ['Git', 'GitHub', 'GitLab', 'AWS', 'Google Cloud', 'Microsoft Azure', 'Docker', 'Kubernetes', 'CI/CD', 'Linux'], 'Tools': ['Postman', 'XAMPP', 'Figma', 'Power BI', 'Excel']}

def normalize_text(text):
    text = str(text).lower().replace("&", " and ")
    text = re.sub(r"\\s+", " ", text)
    return text.strip()

def contains_phrase(text, phrase):
    pattern = r"(?<![a-z0-9+#.])" + re.escape(phrase.lower()) + r"(?![a-z0-9+#.])"
    return bool(re.search(pattern, text))

def extract_skills(text):
    normalized = normalize_text(text)
    found = []

    for canonical, aliases in SKILL_ALIASES.items():
        terms = sorted(set([canonical] + aliases), key=len, reverse=True)
        if any(contains_phrase(normalized, term) for term in terms):
            found.append(canonical)

    categories = {}
    for category, skills in TECHNICAL_CATEGORIES.items():
        matches = [s for s in skills if s in found]
        if matches:
            categories[category] = matches

    soft = [s for s in found if s in SOFT_SKILLS]
    if soft:
        categories["Soft Skills"] = soft

    return {
        "categories": categories,
        "all_skills": sorted(set(found)),
        "total_skills": len(set(found))
    }

def classify_job_description(job_description):
    sections = {"required": [], "preferred": [], "soft": []}
    current_section = None

    for line in job_description.splitlines():
        cleaned = line.strip().lower()
        cleaned = re.sub(r"^[#*•\\-\\d. ]+", "", cleaned).strip()

        if not cleaned:
            continue

        if any(x in cleaned for x in [
            "required technical skills", "required skills",
            "must have skills", "essential skills"
        ]):
            current_section = "required"
            continue

        if any(x in cleaned for x in [
            "preferred technical skills", "preferred skills",
            "good to have skills", "desirable skills"
        ]):
            current_section = "preferred"
            continue

        if any(x in cleaned for x in [
            "soft skills", "personal skills", "interpersonal skills"
        ]):
            current_section = "soft"
            continue

        if cleaned.startswith((
            "responsibilities", "key responsibilities",
            "job overview", "education", "qualifications"
        )):
            current_section = None
            continue

        if current_section:
            sections[current_section].append(line)

    return sections

def compare_resume_with_job(resume_text, job_description):
    resume = set(extract_skills(resume_text)["all_skills"])
    sections = classify_job_description(job_description)
    section_weights = {"required": 70, "preferred": 20, "soft": 10}

    section_results = {}
    active_weights = {}

    for section, lines in sections.items():
        skills = set(extract_skills("\\n".join(lines))["all_skills"])
        matched = sorted(resume & skills)
        missing = sorted(skills - resume)
        coverage = len(matched) / len(skills) * 100 if skills else None

        section_results[section] = {
            "required_skills": sorted(skills),
            "matched_skills": matched,
            "missing_skills": missing,
            "coverage": round(coverage, 2) if coverage is not None else None
        }

        if skills:
            active_weights[section] = section_weights[section]

    total_weight = sum(active_weights.values())
    score = sum(
        section_results[s]["coverage"] * w / total_weight
        for s, w in active_weights.items()
    ) if total_weight else 0.0

    all_job = set()
    all_matched = set()
    all_missing = set()

    for result in section_results.values():
        all_job.update(result["required_skills"])
        all_matched.update(result["matched_skills"])
        all_missing.update(result["missing_skills"])

    return {
        "match_percentage": round(score, 2),
        "section_results": section_results,
        "matched_skills": sorted(all_matched),
        "missing_skills": sorted(all_missing),
        "additional_skills": sorted(resume - all_job),
        "resume_skills": sorted(resume),
        "job_required_skills": sorted(all_job),
        "total_matched": len(all_matched),
        "total_missing": len(all_missing),
        "weighting": active_weights
    }
