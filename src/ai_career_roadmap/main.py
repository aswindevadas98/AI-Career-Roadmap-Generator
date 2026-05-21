#!/usr/bin/env python
import os
import warnings

from ai_career_roadmap.crew import AiCareerRoadmap
from ai_career_roadmap.roadmap_engine import generate_plan

warnings.filterwarnings("ignore", category=SyntaxWarning, module="pysbd")


def run(job_role: str, current_skills: str, timeline: str, use_crewai: bool = False) -> str:
    """
    Generate a career roadmap and return it as Markdown.

    The local engine is the default so the project works without paid API
    access. Enable use_crewai=True to let the CrewAI agents refine the plan
    when OPENAI_API_KEY is available.
    """
    inputs = {
        "job_role": job_role,
        "current_skills": current_skills,
        "timeline": timeline,
    }

    local_plan = generate_plan(job_role, current_skills, timeline)

    if not use_crewai or not os.getenv("OPENAI_API_KEY"):
        return local_plan["markdown"]

    try:
        result = AiCareerRoadmap().crew().kickoff(inputs=inputs)
        return str(result)
    except Exception as error:
        return (
            f"{local_plan['markdown']}\n\n"
            "## CrewAI Note\n"
            f"- CrewAI refinement failed, so the local roadmap was used. Error: {error}"
        )


def run_structured(job_role: str, current_skills: str, timeline: str) -> dict:
    """Generate a structured roadmap for the Streamlit dashboard."""
    return generate_plan(job_role, current_skills, timeline)


def train():
    raise NotImplementedError("Training is not configured for this project.")


def replay():
    raise NotImplementedError("Replay is not configured for this project.")


def test():
    raise NotImplementedError("CrewAI test mode is not configured for this project.")


def run_with_trigger():
    return run(
        job_role="Data Scientist",
        current_skills="Python basics, Excel, basic SQL",
        timeline="6 months",
    )


if __name__ == "__main__":
    print("Starting AI Career Roadmap test run...")
    demo = run_with_trigger()
    print("\n\nFinal Result:\n")
    print(demo)
