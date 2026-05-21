from __future__ import annotations

import math
import re
from dataclasses import dataclass
from typing import Iterable
from urllib.parse import quote_plus


@dataclass(frozen=True)
class Skill:
    name: str
    category: str
    priority: str
    resources: tuple[str, ...]


CAREER_SKILLS: dict[str, list[Skill]] = {
    "data scientist": [
        Skill("Python", "Programming", "High", ("freeCodeCamp Python for Beginners", "Official Python Tutorial")),
        Skill("SQL", "Data", "High", ("SQLBolt", "Mode SQL Tutorial")),
        Skill("Statistics", "Math", "High", ("Khan Academy Statistics", "StatQuest Statistics")),
        Skill("Pandas", "Data", "High", ("Kaggle Pandas Course", "Corey Schafer Pandas")),
        Skill("Data Visualization", "Analytics", "Medium", ("Kaggle Data Visualization", "Matplotlib Official Tutorials")),
        Skill("Machine Learning", "AI", "High", ("Google Machine Learning Crash Course", "Kaggle Intro to Machine Learning")),
        Skill("Scikit-learn", "AI", "Medium", ("Scikit-learn User Guide", "Kaggle Intermediate Machine Learning")),
        Skill("Model Evaluation", "AI", "Medium", ("Google ML Crash Course: Evaluation", "StatQuest Model Evaluation")),
        Skill("Git and GitHub", "Tools", "Medium", ("GitHub Skills", "Atlassian Git Tutorials")),
        Skill("Portfolio Projects", "Career", "High", ("Kaggle Datasets", "freeCodeCamp Project Tutorials")),
    ],
    "ai engineer": [
        Skill("Python", "Programming", "High", ("freeCodeCamp Python for Beginners", "Official Python Tutorial")),
        Skill("Linear Algebra", "Math", "High", ("Khan Academy Linear Algebra", "3Blue1Brown Essence of Linear Algebra")),
        Skill("Machine Learning", "AI", "High", ("Google Machine Learning Crash Course", "Kaggle Intro to Machine Learning")),
        Skill("Deep Learning", "AI", "High", ("DeepLearning.AI Short Courses", "PyTorch Tutorials")),
        Skill("PyTorch or TensorFlow", "AI", "High", ("PyTorch Learn the Basics", "TensorFlow Core Tutorials")),
        Skill("LLM Fundamentals", "AI", "High", ("Hugging Face NLP Course", "OpenAI Cookbook")),
        Skill("Prompt Engineering", "AI", "Medium", ("OpenAI Prompt Engineering Guide", "DeepLearning.AI Prompt Engineering")),
        Skill("Vector Databases", "AI Systems", "Medium", ("Pinecone Learning Center", "Chroma Documentation")),
        Skill("FastAPI", "Backend", "Medium", ("FastAPI Tutorial", "freeCodeCamp FastAPI Course")),
        Skill("MLOps Basics", "Deployment", "Medium", ("Google MLOps Guide", "Made With ML MLOps")),
        Skill("Git and GitHub", "Tools", "Medium", ("GitHub Skills", "Atlassian Git Tutorials")),
        Skill("AI Portfolio Projects", "Career", "High", ("Hugging Face Spaces", "Kaggle Datasets")),
    ],
    "web developer": [
        Skill("HTML", "Frontend", "High", ("MDN HTML Guide", "freeCodeCamp Responsive Web Design")),
        Skill("CSS", "Frontend", "High", ("MDN CSS Guide", "Kevin Powell CSS")),
        Skill("JavaScript", "Frontend", "High", ("javascript.info", "freeCodeCamp JavaScript")),
        Skill("React", "Frontend", "High", ("React Official Learn", "Scrimba React")),
        Skill("Git and GitHub", "Tools", "Medium", ("GitHub Skills", "Atlassian Git Tutorials")),
        Skill("APIs", "Backend", "Medium", ("MDN Fetch API", "Postman API Beginner Course")),
        Skill("Node.js", "Backend", "Medium", ("Node.js Learn", "freeCodeCamp Node.js")),
        Skill("Database Basics", "Backend", "Medium", ("MongoDB University", "SQLBolt")),
        Skill("Testing Basics", "Quality", "Low", ("Jest Docs", "Testing Library Docs")),
        Skill("Portfolio Projects", "Career", "High", ("Frontend Mentor", "The Odin Project")),
    ],
    "lawyer": [
        Skill("Legal Research", "Legal Core", "High", ("Google Scholar Case Law", "Legal Information Institute")),
        Skill("Constitutional Law", "Legal Core", "High", ("NPTEL Constitutional Law", "Legal Information Institute")),
        Skill("Contract Law", "Legal Core", "High", ("Harvard Online Contract Law Resources", "OpenLearn Law Courses")),
        Skill("Criminal Law Basics", "Legal Core", "Medium", ("NPTEL Criminal Law", "OpenLearn Getting Started With Law")),
        Skill("Civil Procedure", "Legal Practice", "High", ("Legal Information Institute Civil Procedure", "Court Procedure Guides")),
        Skill("Legal Writing", "Communication", "High", ("Harvard Legal Writing Resources", "Georgetown Law Writing Center")),
        Skill("Case Briefing", "Legal Practice", "High", ("Law School Toolbox Case Briefing Guide", "Legal Research Tutorials")),
        Skill("Advocacy and Moot Court", "Practice Skill", "Medium", ("Moot Court Training Videos", "Trial Advocacy Tutorials")),
        Skill("Professional Ethics", "Legal Practice", "High", ("Bar Council Ethics Materials", "Legal Ethics Open Courseware")),
        Skill("Internship and Court Observation", "Career", "High", ("Local Court Websites", "Legal Aid Clinic Opportunities")),
    ],
    "doctor": [
        Skill("Human Anatomy", "Medical Core", "High", ("TeachMeAnatomy", "Khan Academy Human Anatomy")),
        Skill("Physiology", "Medical Core", "High", ("Khan Academy Health and Medicine", "Ninja Nerd Physiology")),
        Skill("Biochemistry Basics", "Medical Core", "Medium", ("Khan Academy Biochemistry", "AK Lectures Biochemistry")),
        Skill("Pathology", "Medical Core", "High", ("Pathoma Free Samples", "Osmosis Pathology Videos")),
        Skill("Pharmacology", "Medical Core", "High", ("Sketchy Medical Free Resources", "Khan Academy Pharmacology")),
        Skill("Clinical Reasoning", "Clinical Skill", "High", ("BMJ Clinical Reasoning Resources", "Geeky Medics Clinical Reasoning")),
        Skill("Patient Communication", "Clinical Skill", "High", ("Geeky Medics Communication Skills", "Coursera Patient Communication Free Audit")),
        Skill("Physical Examination", "Clinical Skill", "High", ("Geeky Medics Clinical Examination", "Stanford Medicine 25")),
        Skill("Medical Ethics", "Professional Skill", "Medium", ("AMA Ethics Learning Resources", "WHO Ethics Resources")),
        Skill("Exam and Residency Preparation", "Career", "Medium", ("AMBOSS Free Articles", "Osmosis Study Planning")),
    ],
    "default": [
        Skill("Role Fundamentals", "Foundation", "High", ("Google Career Certificates", "freeCodeCamp")),
        Skill("Core Technical Skill 1", "Technical", "High", ("Official Documentation", "freeCodeCamp")),
        Skill("Core Technical Skill 2", "Technical", "High", ("Kaggle Learn", "Coursera Free Audit")),
        Skill("Industry Tools", "Tools", "Medium", ("Official Tool Tutorials", "YouTube Beginner Playlists")),
        Skill("Project Building", "Career", "High", ("GitHub Skills", "Project-Based Learning GitHub")),
        Skill("Communication", "Soft Skill", "Medium", ("Google Technical Writing", "Harvard Communication Resources")),
        Skill("Interview Preparation", "Career", "Medium", ("Pramp", "InterviewBit")),
    ],
}


SKILL_ALIASES = {
    "js": "javascript",
    "javascript": "javascript",
    "py": "python",
    "python": "python",
    "github": "git and github",
    "git": "git and github",
    "ml": "machine learning",
    "machine learning": "machine learning",
    "dl": "deep learning",
    "deep learning": "deep learning",
    "excel": "excel",
    "sql": "sql",
    "reactjs": "react",
    "react": "react",
}

CAREER_ALIASES = {
    "advocate": "lawyer",
    "attorney": "lawyer",
    "legal advisor": "lawyer",
    "law": "lawyer",
    "lawyer": "lawyer",
    "doctor": "doctor",
    "medical doctor": "doctor",
    "physician": "doctor",
    "surgeon": "doctor",
    "mbbs": "doctor",
    "medicine": "doctor",
}


def generate_plan(career_target: str, current_skills: str, timeline: str) -> dict:
    target = career_target.strip() or "Target Career"
    weeks = parse_timeline_to_weeks(timeline)
    required_skills = pick_required_skills(target)
    entered_skills = parse_entered_skills(current_skills)
    user_skill_names = parse_current_skills(current_skills)

    existing, missing = split_skill_gap(required_skills, user_skill_names)
    readiness = round((len(existing) / max(len(required_skills), 1)) * 100)
    weekly_plan = build_weekly_plan(missing or required_skills, weeks, target)
    quizzes = [build_quiz(week["week"], task) for week in weekly_plan for task in week["tasks"]]

    return {
        "career_target": target,
        "timeline": timeline,
        "weeks": weeks,
        "required_skills": [skill_to_dict(skill) for skill in required_skills],
        "existing_skills": [entered_skill_to_dict(skill) for skill in entered_skills],
        "matched_required_skills": [skill_to_dict(skill) for skill in existing],
        "missing_skills": [skill_to_dict(skill) for skill in missing],
        "readiness_score": readiness,
        "weekly_plan": weekly_plan,
        "quizzes": quizzes,
        "markdown": render_markdown(target, timeline, weeks, required_skills, entered_skills, existing, missing, readiness, weekly_plan),
    }


def parse_timeline_to_weeks(timeline: str) -> int:
    text = (timeline or "").lower()
    number_match = re.search(r"(\d+)", text)
    amount = int(number_match.group(1)) if number_match else 3

    if "year" in text:
        return max(4, amount * 52)
    if "month" in text:
        return max(4, amount * 4)
    if "week" in text:
        return max(1, amount)
    return max(4, amount * 4)


def pick_required_skills(target: str) -> list[Skill]:
    normalized = target.lower().strip()
    for alias, career_key in CAREER_ALIASES.items():
        if alias in normalized:
            return CAREER_SKILLS[career_key]

    for key, skills in CAREER_SKILLS.items():
        if key != "default" and (key in normalized or normalized in key):
            return skills
    return personalize_default_skills(target)


def personalize_default_skills(target: str) -> list[Skill]:
    readable_target = target.strip() or "the target role"
    skills = CAREER_SKILLS["default"]
    return [
        Skill(
            name=skill.name.replace("Role", readable_target.title()).replace("Core Technical", readable_target.title()),
            category=skill.category,
            priority=skill.priority,
            resources=skill.resources,
        )
        for skill in skills
    ]


def parse_current_skills(current_skills: str) -> set[str]:
    raw_tokens = re.split(r"[,;\n|]+", current_skills.lower())
    cleaned = {normalize_skill(token) for token in raw_tokens if token.strip()}
    return {skill for skill in cleaned if skill}


def parse_entered_skills(current_skills: str) -> list[str]:
    raw_tokens = re.split(r"[,;\n|]+", current_skills)
    cleaned = []
    seen = set()
    for token in raw_tokens:
        skill = re.sub(r"\s+", " ", token.strip())
        normalized = normalize_skill(skill)
        if skill and normalized not in seen:
            cleaned.append(skill)
            seen.add(normalized)
    return cleaned


def normalize_skill(skill: str) -> str:
    text = re.sub(r"[^a-z0-9+#.\s-]", " ", skill.lower()).strip()
    text = re.sub(r"\s+", " ", text)
    return SKILL_ALIASES.get(text, text)


def split_skill_gap(required_skills: Iterable[Skill], user_skills: set[str]) -> tuple[list[Skill], list[Skill]]:
    existing: list[Skill] = []
    missing: list[Skill] = []
    for skill in required_skills:
        normalized_required = normalize_skill(skill.name)
        matched = normalized_required in user_skills or any(
            normalized_required in user_skill or user_skill in normalized_required
            for user_skill in user_skills
            if len(user_skill) > 2
        )
        if matched:
            existing.append(skill)
        else:
            missing.append(skill)
    return existing, missing


def build_weekly_plan(skills: list[Skill], weeks: int, target: str) -> list[dict]:
    ordered_skills = sorted(skills, key=lambda item: priority_rank(item.priority))
    chunks = distribute_skills(ordered_skills, weeks)
    plan = []

    for index, week_skills in enumerate(chunks, start=1):
        focus = ", ".join(skill.name for skill in week_skills)
        task = {
            "id": f"week-{index}-task-1",
            "title": f"Learn and practice {focus}",
            "skills": [skill.name for skill in week_skills],
            "actions": [
                f"Study the fundamentals of {focus}.",
                "Take notes in your own words and create a small cheat sheet.",
                "Build one mini exercise that proves you can use the concept.",
            ],
            "deliverable": build_deliverable(index, week_skills, target),
            "resources": [
                resource
                for skill in week_skills
                for resource in topic_resource_links(skill)
            ],
        }
        plan.append({"week": index, "focus": focus, "tasks": [task]})

    return plan


def distribute_skills(skills: list[Skill], weeks: int) -> list[list[Skill]]:
    if not skills:
        return []

    weeks = max(1, weeks)
    chunks: list[list[Skill]] = [[] for _ in range(weeks)]

    if weeks > len(skills):
        for index in range(weeks):
            chunks[index].append(skills[index % len(skills)])
        return chunks

    for index, skill in enumerate(skills):
        chunks[index % weeks].append(skill)

    return chunks


def priority_rank(priority: str) -> int:
    return {"High": 0, "Medium": 1, "Low": 2}.get(priority, 3)


def build_deliverable(week: int, skills: list[Skill], target: str) -> str:
    skill_text = " and ".join(skill.name for skill in skills)
    if week % 4 == 0:
        return f"Publish a portfolio checkpoint that applies {skill_text} to a {target} problem."
    return f"Complete a small hands-on exercise using {skill_text}."


def topic_resource_links(skill: Skill) -> list[dict]:
    topic = skill.name
    encoded_topic = quote_plus(topic)
    encoded_beginner_topic = quote_plus(f"{topic} beginner tutorial")
    encoded_docs_topic = quote_plus(f"{topic} documentation guide")
    encoded_practice_topic = quote_plus(f"{topic} practice exercises")

    return [
        {
            "skill": topic,
            "name": f"YouTube: {topic} beginner tutorial",
            "type": "Video",
            "url": f"https://www.youtube.com/results?search_query={encoded_beginner_topic}",
        },
        {
            "skill": topic,
            "name": f"Documentation/Guide: {topic}",
            "type": "Documentation",
            "url": f"https://www.google.com/search?q={encoded_docs_topic}",
        },
        {
            "skill": topic,
            "name": f"Practice: {topic} exercises",
            "type": "Practice",
            "url": f"https://www.google.com/search?q={encoded_practice_topic}",
        },
        {
            "skill": topic,
            "name": skill.resources[0],
            "type": "Recommended free resource",
            "url": f"https://www.google.com/search?q={quote_plus(skill.resources[0] + ' ' + topic)}",
        },
    ]


def build_quiz(week: int, task: dict) -> dict:
    primary_skill = task["skills"][0]
    return {
        "task_id": task["id"],
        "week": week,
        "title": f"Quiz: {primary_skill}",
        "questions": [
            {
                "question": f"What is the main reason to learn {primary_skill} for this career path?",
                "options": [
                    f"It helps solve real {primary_skill}-related job tasks.",
                    "It only improves typing speed.",
                    "It replaces the need for projects.",
                    "It is useful only after getting hired.",
                ],
                "answer": 0,
            },
            {
                "question": "Which habit best validates progress after a learning task?",
                "options": [
                    "Watching the same video again without practice.",
                    "Building a small example and explaining what it does.",
                    "Skipping notes and moving to the next topic.",
                    "Waiting until the end of the roadmap to practice.",
                ],
                "answer": 1,
            },
            {
                "question": f"What should you add to your portfolio after practicing {primary_skill}?",
                "options": [
                    "A short project, notebook, demo, or written explanation.",
                    "Only a list of videos watched.",
                    "A private note with no evidence.",
                    "A copy of someone else's completed solution.",
                ],
                "answer": 0,
            },
        ],
    }


def render_markdown(
    target: str,
    timeline: str,
    weeks: int,
    required_skills: list[Skill],
    entered_skills: list[str],
    matched_required_skills: list[Skill],
    missing: list[Skill],
    readiness: int,
    weekly_plan: list[dict],
) -> str:
    lines = [
        f"# Personalized Career Roadmap: {target}",
        "",
        f"**Timeline:** {timeline} ({weeks} weeks)",
        f"**Readiness Score:** {readiness} out of 100",
        "",
        "## Market Skill Analysis",
    ]

    for skill in required_skills:
        lines.append(f"- **{skill.name}** ({skill.priority} priority, {skill.category})")

    lines.extend(["", "## Skills You Already Have"])
    lines.extend([f"- {skill}" for skill in entered_skills] or ["- No skills entered yet."])

    lines.extend(["", "## Current Skills That Match This Role"])
    lines.extend([f"- {skill.name}" for skill in matched_required_skills] or ["- No direct matches found yet."])

    lines.extend(["", "## Missing Skills"])
    lines.extend([f"- **{skill.name}** - {skill.priority} priority" for skill in missing] or ["- No major gaps found. Focus on projects and interview practice."])

    lines.extend(["", "## Weekly Learning Plan"])
    for week in weekly_plan:
        lines.append(f"### Week {week['week']}: {week['focus']}")
        for task in week["tasks"]:
            lines.append(f"- Task: {task['title']}")
            lines.append(f"- Deliverable: {task['deliverable']}")
            for resource in task["resources"]:
                lines.append(f"- Resource: {resource['skill']} - [{resource['name']}]({resource['url']}) ({resource['type']})")

    lines.extend(
        [
            "",
            "## Progress Validation",
            "- Mark weekly tasks complete only after finishing the deliverable.",
            "- Take the quiz after each task to confirm understanding.",
            "- Add every completed deliverable to a portfolio folder or GitHub repository.",
        ]
    )
    return "\n".join(lines)


def skill_to_dict(skill: Skill) -> dict:
    return {
        "name": skill.name,
        "category": skill.category,
        "priority": skill.priority,
        "resources": list(skill.resources),
    }


def entered_skill_to_dict(skill: str) -> dict:
    return {
        "name": skill,
        "category": "User entered",
        "priority": "Current skill",
        "resources": [],
    }


def completion_percentage(completed_task_ids: Iterable[str], total_tasks: int) -> int:
    if total_tasks <= 0:
        return 0
    return math.floor((len(set(completed_task_ids)) / total_tasks) * 100)


def journey_completed(
    task_ids: Iterable[str],
    quiz_task_ids: Iterable[str],
    completed_task_ids: Iterable[str],
    quiz_scores: dict[str, int],
    passing_score: int = 75,
) -> bool:
    required_tasks = set(task_ids)
    required_quizzes = set(quiz_task_ids)
    completed_tasks = set(completed_task_ids)
    passed_quizzes = {
        quiz_id
        for quiz_id, score in quiz_scores.items()
        if score >= passing_score
    }

    return (
        bool(required_tasks)
        and bool(required_quizzes)
        and required_tasks.issubset(completed_tasks)
        and required_quizzes.issubset(passed_quizzes)
    )


def week_unlocked(
    weekly_plan: list[dict],
    week_number: int,
    completed_task_ids: Iterable[str],
    quiz_scores: dict[str, int],
    passing_score: int = 75,
) -> bool:
    if week_number <= 1:
        return True

    completed_tasks = set(completed_task_ids)
    for week in weekly_plan:
        if week["week"] >= week_number:
            continue

        for task in week["tasks"]:
            task_id = task["id"]
            if task_id not in completed_tasks:
                return False
            if quiz_scores.get(task_id, 0) < passing_score:
                return False

    return True
