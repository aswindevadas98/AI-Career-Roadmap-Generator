from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task

@CrewBase
class AiCareerRoadmap():
    """AI Career Roadmap Crew"""

    agents_config = 'config/agents.yaml'
    tasks_config = 'config/tasks.yaml'

    @agent
    def market_skill_validator(self) -> Agent:
        return Agent(
            config=self.agents_config['market_skill_validator'],
            verbose=True
        )

    @agent
    def skill_gap_analyzer(self) -> Agent:
        return Agent(
            config=self.agents_config['skill_gap_analyzer'],
            verbose=True
        )

    @agent
    def roadmap_planner(self) -> Agent:
        return Agent(
            config=self.agents_config['roadmap_planner'],
            verbose=True
        )

    @agent
    def resource_hunter(self) -> Agent:
        return Agent(
            config=self.agents_config['resource_hunter'],
            verbose=True
        )

    @agent
    def quiz_master(self) -> Agent:
        return Agent(
            config=self.agents_config['quiz_master'],
            verbose=True
        )

    @task
    def validate_market_skills_task(self) -> Task:
        return Task(
            config=self.tasks_config['validate_market_skills_task'],
        )

    @task
    def analyze_skill_gap_task(self) -> Task:
        return Task(
            config=self.tasks_config['analyze_skill_gap_task'],
        )

    @task
    def create_roadmap_task(self) -> Task:
        return Task(
            config=self.tasks_config['create_roadmap_task'],
        )

    @task
    def find_resources_task(self) -> Task:
        return Task(
            config=self.tasks_config['find_resources_task'],
        )

    @task
    def generate_quizzes_task(self) -> Task:
        return Task(
            config=self.tasks_config['generate_quizzes_task'],
            output_file='roadmap_output.md'
        )

    @crew
    def crew(self) -> Crew:
        """Creates the AI Career Roadmap Crew"""
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True
        )
