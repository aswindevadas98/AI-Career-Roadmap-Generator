#!/usr/bin/env python
import warnings

from ai_career_roadmap.ai_generator import generate_ai_plan
from ai_career_roadmap.roadmap_engine import generate_plan

warnings.filterwarnings("ignore", category=SyntaxWarning, module="pysbd")


def run(job_role: str, current_skills: str, timeline: str, use_crewai: bool = True) -> str:
    """
    Generate a career roadmap and return it as Markdown.

    The AI generator is the default. The local engine remains available as an
    offline fallback for tests and demos when CrewAI cannot be used.
    """
    if use_crewai:
        try:
            return generate_ai_plan(job_role, current_skills, timeline)["markdown"]
        except Exception as error:
            local_plan = generate_plan(job_role, current_skills, timeline)
            return (
                f"{local_plan['markdown']}\n\n"
                "## AI Generation Note\n"
                f"- AI generation failed, so the offline fallback was used. Error: {error}"
            )

    return generate_plan(job_role, current_skills, timeline)["markdown"]


def run_structured(job_role: str, current_skills: str, timeline: str, use_ai: bool = True) -> dict:
    """Generate a structured roadmap for the Streamlit dashboard."""
    if use_ai:
        return generate_ai_plan(job_role, current_skills, timeline)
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
