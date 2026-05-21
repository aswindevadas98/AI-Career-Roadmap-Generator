from __future__ import annotations

import os
import re
from typing import Literal

from crewai import Agent
from dotenv import load_dotenv
from pydantic import BaseModel, Field, field_validator
import truststore

from ai_career_roadmap.roadmap_engine import parse_timeline_to_weeks


class SkillItem(BaseModel):
    name: str = Field(..., description="Skill name created by the AI for the requested role.")
    category: str = Field(..., description="Skill category, such as Programming, Legal Core, Design, or Career.")
    priority: Literal["High", "Medium", "Low", "Current skill"] = Field(..., description="Priority for learning.")
    resources: list[str] = Field(default_factory=list, description="Optional resource names.")


class ResourceItem(BaseModel):
    skill: str
    name: str
    type: str
    url: str


class WeeklyTask(BaseModel):
    id: str
    title: str
    skills: list[str]
    actions: list[str]
    deliverable: str
    resources: list[ResourceItem]


class WeeklyPlanItem(BaseModel):
    week: int
    focus: str
    tasks: list[WeeklyTask]


class QuizQuestion(BaseModel):
    question: str
    options: list[str]
    answer: int = Field(..., ge=0, le=3)

    @field_validator("options")
    @classmethod
    def require_four_options(cls, options: list[str]) -> list[str]:
        if len(options) != 4:
            raise ValueError("Each quiz question must have exactly four options.")
        return options


class QuizItem(BaseModel):
    task_id: str
    week: int
    title: str
    questions: list[QuizQuestion]


class RoadmapPlan(BaseModel):
    career_target: str
    timeline: str
    weeks: int
    required_skills: list[SkillItem]
    existing_skills: list[SkillItem]
    matched_required_skills: list[SkillItem]
    missing_skills: list[SkillItem]
    readiness_score: int = Field(..., ge=0, le=100)
    weekly_plan: list[WeeklyPlanItem]
    quizzes: list[QuizItem]


def generate_ai_plan(job_role: str, current_skills: str, timeline: str) -> dict:
    """Ask CrewAI to generate the full roadmap structure from the user's prompt."""
    load_dotenv()
    truststore.inject_into_ssl()

    if not os.getenv("OPENAI_API_KEY"):
        raise RuntimeError("OPENAI_API_KEY is required for AI-generated roadmaps.")

    expected_weeks = parse_timeline_to_weeks(timeline)
    agent = Agent(
        role="AI Career Roadmap Strategist",
        goal="Create personalized, current, role-specific career roadmaps from user prompts.",
        backstory=(
            "You are a career strategist, curriculum designer, and assessment writer. "
            "You infer the right market skills for any role from the user's goal instead "
            "of relying on a fixed list."
        ),
        llm=os.getenv("MODEL", "openai/gpt-4o-mini"),
        inject_date=True,
        verbose=False,
    )

    result = agent.kickoff(
        _build_prompt(job_role, current_skills, timeline, expected_weeks),
        response_format=RoadmapPlan,
    )
    if not result.pydantic:
        raise RuntimeError("The AI response did not match the roadmap structure. Please try again.")

    plan = result.pydantic.model_dump()
    return normalize_ai_plan(plan, job_role, timeline, expected_weeks)


def _build_prompt(job_role: str, current_skills: str, timeline: str, expected_weeks: int) -> str:
    return f"""
Create a personalized career roadmap using AI reasoning only from the user's prompt.

User inputs:
- Target career: {job_role}
- Current skills: {current_skills}
- Timeline: {timeline}

Requirements:
- Brainstorm the current market skills for this exact target career. Do not use a predefined or generic hardcoded role list.
- Return exactly {expected_weeks} weekly plan entries.
- Compare the user's stated current skills against the AI-generated market skill list.
- Create 1 focused task per week, with 1 to 2 skills per task.
- Put high priority missing skills earlier than medium and low priority skills.
- Suggest free online resources for each weekly task. Prefer official docs, freeCodeCamp, YouTube, university/open courseware, or free audit resources.
- Create one quiz per weekly task. Each quiz must have 3 multiple-choice questions, exactly 4 options per question, and answer must be the zero-based index of the correct option.
- Every task id must be stable and unique, using the format week-N-task-1.
- Quiz task_id values must exactly match weekly task ids.
- Be specific to the career, timeline, and current skills. Avoid placeholder wording.
"""


def normalize_ai_plan(plan: dict, job_role: str, timeline: str, expected_weeks: int) -> dict:
    plan["career_target"] = plan.get("career_target") or job_role
    plan["timeline"] = plan.get("timeline") or timeline
    plan["weeks"] = expected_weeks
    plan["weekly_plan"] = _normalize_weekly_plan(plan.get("weekly_plan", []), expected_weeks)
    plan["quizzes"] = _normalize_quizzes(plan.get("quizzes", []), plan["weekly_plan"])
    plan["markdown"] = render_structured_markdown(plan)
    return plan


def _normalize_weekly_plan(weekly_plan: list[dict], expected_weeks: int) -> list[dict]:
    normalized = weekly_plan[:expected_weeks]
    while len(normalized) < expected_weeks:
        next_week = len(normalized) + 1
        normalized.append(
            {
                "week": next_week,
                "focus": f"Week {next_week} career practice",
                "tasks": [],
            }
        )

    for index, week in enumerate(normalized, start=1):
        week["week"] = index
        tasks = week.get("tasks") or []
        if not tasks:
            tasks = [
                {
                    "id": f"week-{index}-task-1",
                    "title": f"Complete the Week {index} learning task",
                    "skills": [week.get("focus", f"Week {index} focus")],
                    "actions": ["Study the resource, practice the concept, and document what you learned."],
                    "deliverable": "A short portfolio note or mini project showing the week's learning.",
                    "resources": [],
                }
            ]
        tasks = tasks[:1]
        for task_number, task in enumerate(tasks, start=1):
            task["id"] = f"week-{index}-task-{task_number}"
            task["skills"] = task.get("skills") or [week.get("focus", f"Week {index} focus")]
            task["actions"] = task.get("actions") or ["Practice the week's focus and write a short summary."]
            task["resources"] = task.get("resources") or []
        week["tasks"] = tasks

    return normalized


def _normalize_quizzes(quizzes: list[dict], weekly_plan: list[dict]) -> list[dict]:
    quizzes_by_task = {quiz.get("task_id"): quiz for quiz in quizzes}
    normalized = []
    for week in weekly_plan:
        for task in week["tasks"]:
            quiz = quizzes_by_task.get(task["id"]) or _fallback_quiz(week["week"], task)
            quiz["task_id"] = task["id"]
            quiz["week"] = week["week"]
            fallback_questions = _fallback_quiz(week["week"], task)["questions"]
            quiz["questions"] = (quiz.get("questions", []) + fallback_questions)[:3]
            normalized.append(quiz)
    return normalized


def _fallback_quiz(week: int, task: dict) -> dict:
    skill = (task.get("skills") or [re.sub(r"\s+", " ", task.get("title", "this topic"))])[0]
    return {
        "task_id": task["id"],
        "week": week,
        "title": f"Quiz: {skill}",
        "questions": [
            {
                "question": f"What is the best evidence that you practiced {skill} this week?",
                "options": [
                    "A small deliverable that applies the skill",
                    "Only reading about the topic",
                    "Skipping practice until later",
                    "Copying an unrelated finished project",
                ],
                "answer": 0,
            },
            {
                "question": f"How should you use feedback while learning {skill}?",
                "options": [
                    "Revise the deliverable and improve the weak parts",
                    "Ignore it until the end of the roadmap",
                    "Delete the project and start unrelated work",
                    "Only collect more links without practicing",
                ],
                "answer": 0,
            },
            {
                "question": f"What should you do before moving past {skill}?",
                "options": [
                    "Explain the concept and show a working example",
                    "Skip the quiz and mark the task complete",
                    "Memorize resource titles only",
                    "Change the career goal immediately",
                ],
                "answer": 0,
            },
        ],
    }


def render_structured_markdown(plan: dict) -> str:
    lines = [
        f"# Personalized Career Roadmap: {plan['career_target']}",
        "",
        f"**Timeline:** {plan['timeline']} ({plan['weeks']} weeks)",
        f"**Readiness Score:** {plan['readiness_score']} out of 100",
        "",
        "## Market Skill Analysis",
    ]

    for skill in plan["required_skills"]:
        lines.append(f"- **{skill['name']}** ({skill['priority']} priority, {skill['category']})")

    lines.extend(["", "## Skills You Already Have"])
    lines.extend([f"- {skill['name']}" for skill in plan["existing_skills"]] or ["- No skills entered yet."])

    lines.extend(["", "## Current Skills That Match This Role"])
    lines.extend([f"- {skill['name']}" for skill in plan["matched_required_skills"]] or ["- No direct matches found yet."])

    lines.extend(["", "## Missing Skills"])
    lines.extend([f"- **{skill['name']}** - {skill['priority']} priority" for skill in plan["missing_skills"]] or ["- No major gaps found. Focus on projects and interview practice."])

    lines.extend(["", "## Weekly Learning Plan"])
    for week in plan["weekly_plan"]:
        lines.append(f"### Week {week['week']}: {week['focus']}")
        for task in week["tasks"]:
            lines.append(f"- Task: {task['title']}")
            lines.append(f"- Deliverable: {task['deliverable']}")
            for resource in task["resources"]:
                lines.append(f"- Resource: {resource['skill']} - [{resource['name']}]({resource['url']}) ({resource['type']})")

    lines.extend(["", "## AI-Generated Quizzes"])
    for quiz in plan["quizzes"]:
        lines.append(f"### {quiz['title']}")
        for index, question in enumerate(quiz["questions"], start=1):
            lines.append(f"{index}. {question['question']}")
            for option_index, option in enumerate(question["options"]):
                marker = " (correct)" if option_index == question["answer"] else ""
                lines.append(f"   - {option}{marker}")

    lines.extend(
        [
            "",
            "## Progress Tracking Instructions",
            "- Mark weekly tasks complete only after finishing the deliverable.",
            "- Take the quiz after each task to confirm understanding.",
            "- Overall completion percentage is completed weekly tasks divided by total weekly tasks.",
        ]
    )
    return "\n".join(lines)
