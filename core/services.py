import re
from pathlib import Path

from sklearn.ensemble import RandomForestClassifier

SKILL_VOCABULARY = {
    'Python': ['python', 'pandas', 'numpy', 'scikit-learn', 'django'],
    'JavaScript': ['javascript', 'typescript', 'react', 'node.js', 'node'],
    'SQL': ['sql', 'postgresql', 'mysql', 'sqlite'],
    'Data Analysis': ['data analysis', 'data visualization', 'tableau', 'power bi'],
    'Machine Learning': ['machine learning', 'tensorflow', 'pytorch', 'scikit-learn'],
    'Cloud': ['aws', 'azure', 'gcp', 'docker', 'kubernetes'],
    'Project Management': ['project management', 'agile', 'scrum', 'jira'],
    'Communication': ['communication', 'presentation', 'stakeholder'],
}
CAREER_REQUIREMENTS = {
    'Data Scientist': {'skills': {'Python', 'SQL', 'Data Analysis', 'Machine Learning'}, 'courses': ['Advanced SQL', 'Machine Learning Foundations', 'Data Storytelling']},
    'Backend Developer': {'skills': {'Python', 'SQL', 'Cloud'}, 'courses': ['Django REST APIs', 'Database Design', 'Cloud Deployment']},
    'Frontend Developer': {'skills': {'JavaScript', 'Communication'}, 'courses': ['React in Practice', 'Accessible UI Engineering', 'TypeScript']},
    'Product Manager': {'skills': {'Project Management', 'Communication', 'Data Analysis'}, 'courses': ['Product Discovery', 'Agile Delivery', 'Product Analytics']},
}
SKILL_NAMES = list(SKILL_VOCABULARY)
APTITUDE_QUESTIONS = [
    {'id': 'logic', 'category': 'Logic', 'prompt': 'What comes next: 2, 4, 8, 16, ...?', 'options': [('32', True), ('24', False), ('30', False), ('64', False)]},
    {'id': 'communication', 'category': 'Communication', 'prompt': 'Which response is best when a project requirement is unclear?', 'options': [('Ask focused clarifying questions', True), ('Guess and continue', False), ('Wait silently', False), ('Escalate immediately', False)]},
    {'id': 'data', 'category': 'Data thinking', 'prompt': 'Which measure is least affected by an extreme outlier?', 'options': [('Median', True), ('Mean', False), ('Range', False), ('Variance', False)]},
    {'id': 'technical', 'category': 'Technical thinking', 'prompt': 'What does version control primarily help a team do?', 'options': [('Track and collaborate on code changes', True), ('Design logos', False), ('Host video calls', False), ('Compress images', False)]},
    {'id': 'problem_solving', 'category': 'Problem solving', 'prompt': 'What is the best first step when a program suddenly fails?', 'options': [('Reproduce and isolate the failure', True), ('Delete the project', False), ('Change everything', False), ('Ignore the error', False)]},
]


def score_aptitude(answers):
    category_scores = {}
    correct = 0
    for question in APTITUDE_QUESTIONS:
        category = question['category']
        is_correct = any(value == answers.get(question['id']) and correct_answer for value, correct_answer in question['options'])
        category_scores[category] = 100 if is_correct else 0
        correct += int(is_correct)
    return correct * 20, category_scores


def predict_career(skills):
    training_rows = []
    training_labels = []
    for career, details in CAREER_REQUIREMENTS.items():
        required = details['skills']
        for variation in (required, required - {next(iter(required))}):
            training_rows.append([int(skill in variation) for skill in SKILL_NAMES])
            training_labels.append(career)
    model = RandomForestClassifier(n_estimators=40, random_state=42)
    model.fit(training_rows, training_labels)
    features = [[int(skill in set(skills)) for skill in SKILL_NAMES]]
    return model.predict(features)[0]


def career_matches(skills):
    training_rows = []
    training_labels = []
    for career, details in CAREER_REQUIREMENTS.items():
        required = details['skills']
        for variation in (required, required - {next(iter(required))}):
            training_rows.append([int(skill in variation) for skill in SKILL_NAMES])
            training_labels.append(career)
    model = RandomForestClassifier(n_estimators=40, random_state=42)
    model.fit(training_rows, training_labels)
    features = [[int(skill in set(skills)) for skill in SKILL_NAMES]]
    probabilities = model.predict_proba(features)[0]
    return sorted(
        [{'career': career, 'match': round(probability * 100)} for career, probability in zip(model.classes_, probabilities)],
        key=lambda item: item['match'], reverse=True,
    )


def extract_text(uploaded_file):
    suffix = Path(uploaded_file.name).suffix.lower()
    if suffix == '.pdf':
        try:
            import pdfplumber
            with pdfplumber.open(uploaded_file) as pdf:
                return '\n'.join(page.extract_text() or '' for page in pdf.pages)
        except Exception:
            return ''
    try:
        return uploaded_file.read().decode('utf-8', errors='ignore')
    except (AttributeError, UnicodeDecodeError):
        return ''


def analyze_resume(text, target_role=''):
    normalized = text.lower()
    skills = sorted(name for name, aliases in SKILL_VOCABULARY.items() if any(re.search(r'(?<![a-z])' + re.escape(alias) + r'(?![a-z])', normalized) for alias in aliases))
    target = target_role.strip()
    if target not in CAREER_REQUIREMENTS:
        target = predict_career(skills)
    requirements = CAREER_REQUIREMENTS[target]
    gaps = sorted(requirements['skills'] - set(skills))
    keyword_points = min(35, len(skills) * 7)
    section_points = sum(bool(re.search(pattern, normalized)) for pattern in ['experience', 'education', 'project', 'summary', 'skill']) * 8
    length_points = 15 if 300 <= len(text.split()) <= 1200 else 7 if text.strip() else 0
    score = min(100, keyword_points + section_points + length_points)
    match = round((len(requirements['skills'] & set(skills)) / len(requirements['skills'])) * 100) if requirements['skills'] else 0
    return {'skills': skills, 'ats_score': score, 'predicted_career': target, 'career_match': match, 'skill_gaps': gaps, 'learning_recommendations': requirements['courses']}


def job_recommendations(resume):
    return [
        {'role': resume.predicted_career or 'Junior Analyst', 'company': 'Northstar Labs', 'match': min(98, resume.career_match + 8), 'location': 'Remote'},
        {'role': 'Associate ' + (resume.predicted_career or 'Specialist'), 'company': 'Harbor & Co.', 'match': min(94, resume.career_match + 3), 'location': 'New York / Hybrid'},
        {'role': 'Graduate ' + (resume.predicted_career or 'Analyst'), 'company': 'Lumen Systems', 'match': max(55, resume.career_match - 4), 'location': 'Remote'},
    ]
