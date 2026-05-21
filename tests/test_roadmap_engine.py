import unittest

from ai_career_roadmap.roadmap_engine import (
    completion_percentage,
    generate_plan,
    journey_completed,
    parse_current_skills,
    parse_timeline_to_weeks,
    week_unlocked,
)


class RoadmapEngineTest(unittest.TestCase):
    def test_timeline_parser_supports_common_inputs(self):
        self.assertEqual(parse_timeline_to_weeks("1 month"), 4)
        self.assertEqual(parse_timeline_to_weeks("3 months"), 12)
        self.assertEqual(parse_timeline_to_weeks("6 weeks"), 6)
        self.assertEqual(parse_timeline_to_weeks("1 year"), 52)

    def test_skill_aliases_are_normalized(self):
        skills = parse_current_skills("Py, ML, GitHub")
        self.assertIn("python", skills)
        self.assertIn("machine learning", skills)
        self.assertIn("git and github", skills)

    def test_generate_plan_contains_required_sections(self):
        plan = generate_plan("Data Scientist", "Python, SQL", "1 month")
        self.assertEqual(plan["career_target"], "Data Scientist")
        self.assertEqual(plan["weeks"], 4)
        self.assertGreater(plan["readiness_score"], 0)
        self.assertEqual(len(plan["weekly_plan"]), 4)
        self.assertEqual(len(plan["quizzes"]), 4)
        self.assertIn("Missing Skills", plan["markdown"])
        self.assertIn("Weekly Learning Plan", plan["markdown"])

    def test_weekly_tasks_include_dynamic_resource_urls(self):
        plan = generate_plan("Data Scientist", "Python, SQL", "1 month")
        resources = plan["weekly_plan"][0]["tasks"][0]["resources"]
        resource_types = {resource["type"] for resource in resources}

        self.assertIn("Video", resource_types)
        self.assertIn("Documentation", resource_types)
        self.assertIn("Practice", resource_types)
        self.assertTrue(all(resource["url"].startswith("https://") for resource in resources))

    def test_long_plan_rotates_skills_instead_of_repeating_one(self):
        plan = generate_plan("Data Scientist", "Python, SQL", "6 months")
        focuses = [week["focus"] for week in plan["weekly_plan"][8:12]]
        self.assertGreater(len(set(focuses)), 1)

    def test_lawyer_uses_legal_skills(self):
        plan = generate_plan("Lawyer", "communication, writing", "3 months")
        required = {skill["name"] for skill in plan["required_skills"]}
        self.assertIn("Legal Research", required)
        self.assertIn("Contract Law", required)
        self.assertNotIn("Python", required)

    def test_user_entered_skills_are_shown_without_hardcoding(self):
        plan = generate_plan("Lawyer", "time management, negotiation", "3 months")
        existing = {skill["name"] for skill in plan["existing_skills"]}
        self.assertIn("time management", existing)
        self.assertIn("negotiation", existing)

        required = {skill["name"] for skill in plan["required_skills"]}
        self.assertNotIn("Time Management", required)
        self.assertNotIn("Negotiation", required)

    def test_doctor_alias_uses_medical_skills(self):
        plan = generate_plan("Medical Doctor", "biology, communication", "3 months")
        required = {skill["name"] for skill in plan["required_skills"]}
        self.assertIn("Human Anatomy", required)
        self.assertIn("Clinical Reasoning", required)
        self.assertNotIn("Python", required)

    def test_completion_percentage_uses_unique_completed_tasks(self):
        self.assertEqual(completion_percentage(["a", "a", "b"], 4), 50)
        self.assertEqual(completion_percentage([], 0), 0)

    def test_journey_completed_requires_all_tasks_and_passing_quizzes(self):
        task_ids = ["task-1", "task-2"]
        quiz_ids = ["task-1", "task-2"]

        self.assertFalse(journey_completed(task_ids, quiz_ids, ["task-1"], {"task-1": 100, "task-2": 100}))
        self.assertFalse(journey_completed(task_ids, quiz_ids, task_ids, {"task-1": 100}))
        self.assertFalse(journey_completed(task_ids, quiz_ids, task_ids, {"task-1": 100, "task-2": 74}))
        self.assertTrue(journey_completed(task_ids, quiz_ids, task_ids, {"task-1": 100, "task-2": 75}))

    def test_week_unlock_requires_previous_task_and_passing_quiz(self):
        plan = generate_plan("Data Scientist", "Python", "1 month")
        weekly_plan = plan["weekly_plan"]
        first_task_id = weekly_plan[0]["tasks"][0]["id"]

        self.assertTrue(week_unlocked(weekly_plan, 1, [], {}))
        self.assertFalse(week_unlocked(weekly_plan, 2, [], {}))
        self.assertFalse(week_unlocked(weekly_plan, 2, [first_task_id], {first_task_id: 74}))
        self.assertTrue(week_unlocked(weekly_plan, 2, [first_task_id], {first_task_id: 75}))


if __name__ == "__main__":
    unittest.main()
