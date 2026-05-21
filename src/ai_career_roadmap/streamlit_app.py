from __future__ import annotations

import os
import sys

import streamlit as st

PASSING_QUIZ_SCORE = 75

try:
    from ai_career_roadmap.main import run_structured
    from ai_career_roadmap.roadmap_engine import completion_percentage, journey_completed, week_unlocked
except ModuleNotFoundError:
    package_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    if package_root not in sys.path:
        sys.path.insert(0, package_root)
    from ai_career_roadmap.main import run_structured
    from ai_career_roadmap.roadmap_engine import completion_percentage, journey_completed, week_unlocked


st.set_page_config(page_title="AI Career Roadmap Generator", page_icon="career", layout="wide")


def apply_theme() -> None:
    st.markdown(
        """
        <style>
        .stApp {
            background:
                radial-gradient(circle at top left, rgba(20, 184, 166, 0.12), transparent 32rem),
                linear-gradient(180deg, #f8fafc 0%, #eef5f3 100%);
        }

        .block-container {
            max-width: 1180px;
            padding-top: 3rem;
            padding-bottom: 4rem;
        }

        [data-testid="stSidebar"] {
            background: linear-gradient(180deg, #0f172a 0%, #1e293b 100%);
            border-right: 1px solid rgba(148, 163, 184, 0.25);
        }

        [data-testid="stSidebar"] * {
            color: #f8fafc !important;
        }

        [data-testid="stSidebar"] input,
        [data-testid="stSidebar"] textarea,
        [data-testid="stSidebar"] select,
        [data-testid="stSidebar"] [data-baseweb="select"] * {
            color: #0f172a !important;
        }

        [data-testid="stSidebar"] [data-testid="stForm"] {
            background: rgba(255, 255, 255, 0.08);
            border: 1px solid rgba(255, 255, 255, 0.14);
            border-radius: 8px;
            padding: 1rem;
        }

        .hero {
            text-align: center;
            padding: 2.2rem 1rem 2rem;
            animation: heroRise 700ms ease-out both;
        }

        .hero h1 {
            font-size: clamp(3rem, 7vw, 5.4rem);
            margin: 0;
            letter-spacing: 0;
            line-height: 1;
            color: transparent;
            background: linear-gradient(90deg, #0f172a, #0f766e, #0891b2, #0f172a);
            background-size: 240% auto;
            -webkit-background-clip: text;
            background-clip: text;
            animation: titleSheen 7s ease-in-out infinite;
        }

        .hero p {
            color: #475569;
            font-size: 1.05rem;
            margin: 1rem auto 0;
            max-width: 760px;
            animation: softFade 900ms ease-out 180ms both;
        }

        .hero-line {
            width: min(360px, 58vw);
            height: 4px;
            border-radius: 999px;
            margin: 1.35rem auto 0;
            background: linear-gradient(90deg, transparent, #14b8a6, #0891b2, transparent);
            animation: lineGlow 2.8s ease-in-out infinite;
        }

        .metric-grid {
            display: grid;
            grid-template-columns: repeat(4, minmax(0, 1fr));
            gap: 1rem;
            margin: 1.4rem 0 1.1rem;
        }

        .metric-card {
            background: rgba(255, 255, 255, 0.92);
            border: 1px solid rgba(148, 163, 184, 0.32);
            border-radius: 8px;
            padding: 1.05rem 1rem;
            box-shadow: 0 10px 30px rgba(15, 23, 42, 0.06);
            transition: transform 180ms ease, box-shadow 180ms ease, border-color 180ms ease;
            position: relative;
            overflow: hidden;
        }

        .metric-card::before {
            content: "";
            position: absolute;
            inset: 0;
            opacity: 0.14;
            pointer-events: none;
        }

        .metric-card:hover {
            transform: translateY(-3px);
            border-color: rgba(20, 184, 166, 0.45);
            box-shadow: 0 16px 38px rgba(15, 23, 42, 0.11);
        }

        .metric-card > * {
            position: relative;
            z-index: 1;
        }

        .metric-target {
            border-color: rgba(99, 102, 241, 0.42);
        }

        .metric-target::before {
            background: linear-gradient(135deg, #6366f1, #14b8a6);
        }

        .metric-timeline {
            border-color: rgba(8, 145, 178, 0.42);
        }

        .metric-timeline::before {
            background: linear-gradient(135deg, #0891b2, #22c55e);
        }

        .metric-low {
            border-color: rgba(239, 68, 68, 0.45);
        }

        .metric-low::before {
            background: linear-gradient(135deg, #ef4444, #f97316);
        }

        .metric-mid {
            border-color: rgba(245, 158, 11, 0.5);
        }

        .metric-mid::before {
            background: linear-gradient(135deg, #f59e0b, #eab308);
        }

        .metric-high {
            border-color: rgba(34, 197, 94, 0.48);
        }

        .metric-high::before {
            background: linear-gradient(135deg, #22c55e, #14b8a6);
        }

        .metric-complete {
            border-color: rgba(16, 185, 129, 0.56);
        }

        .metric-complete::before {
            background: linear-gradient(135deg, #10b981, #0ea5e9);
        }

        .metric-label {
            color: #64748b;
            font-size: 0.78rem;
            font-weight: 700;
            text-transform: uppercase;
        }

        .metric-value {
            color: #0f172a;
            font-size: 1.8rem;
            font-weight: 800;
            margin-top: 0.35rem;
            line-height: 1.1;
        }

        .metric-status {
            display: inline-flex;
            margin-top: 0.75rem;
            padding: 0.25rem 0.55rem;
            border-radius: 999px;
            background: rgba(255, 255, 255, 0.7);
            color: #334155;
            font-size: 0.76rem;
            font-weight: 800;
            border: 1px solid rgba(148, 163, 184, 0.3);
        }

        .empty-state {
            background: rgba(255, 255, 255, 0.82);
            border: 1px solid rgba(203, 213, 225, 0.85);
            border-radius: 8px;
            padding: 1.4rem;
            color: #075985;
            box-shadow: 0 18px 48px rgba(15, 23, 42, 0.08);
            backdrop-filter: blur(10px);
            animation: softFade 600ms ease-out both;
        }

        .section-note {
            background: #eff6ff;
            border: 1px solid #bfdbfe;
            border-radius: 8px;
            padding: 0.9rem 1rem;
            color: #1e3a8a;
        }

        .task-panel {
            border-left: 4px solid #14b8a6;
            background: #f8fafc;
            padding: 1rem;
            border-radius: 8px;
            margin: 0.8rem 0 1rem;
            animation: softFade 420ms ease-out both;
        }

        .quiz-panel {
            border-left: 4px solid #f59e0b;
            background: #fff7ed;
            padding: 1rem;
            border-radius: 8px;
            margin-top: 1rem;
            animation: softFade 420ms ease-out both;
        }

        .stTabs [data-baseweb="tab-list"] {
            gap: 0.35rem;
            border-bottom: 1px solid #cbd5e1;
        }

        .stTabs [data-baseweb="tab"] {
            border-radius: 8px 8px 0 0;
            padding: 0.65rem 1rem;
            font-weight: 700;
        }

        .stButton button,
        [data-testid="stFormSubmitButton"] button,
        .stDownloadButton button {
            border-radius: 8px;
            border: 1px solid #0f766e;
            background: linear-gradient(135deg, #0f766e, #0891b2);
            color: white !important;
            font-weight: 750;
            transition: transform 160ms ease, box-shadow 160ms ease, filter 160ms ease;
            box-shadow: 0 10px 24px rgba(8, 145, 178, 0.22);
        }

        .stButton button:hover,
        [data-testid="stFormSubmitButton"] button:hover,
        .stDownloadButton button:hover {
            transform: translateY(-1px);
            filter: brightness(1.04);
            box-shadow: 0 14px 30px rgba(8, 145, 178, 0.3);
        }

        .stButton button p,
        [data-testid="stFormSubmitButton"] button p,
        .stDownloadButton button p {
            color: white !important;
        }

        [data-testid="stSidebar"] .stButton button {
            width: 100%;
            background: rgba(255, 255, 255, 0.1);
            border: 1px solid rgba(255, 255, 255, 0.26);
        }

        [data-testid="stCheckbox"] input[type="checkbox"] {
            accent-color: #16a34a !important;
        }

        [data-testid="stCheckbox"] label:has(input:checked) [data-baseweb="checkbox"],
        [data-testid="stCheckbox"] label:has(input:checked) [role="checkbox"],
        [data-testid="stCheckbox"] [data-baseweb="checkbox"] div[aria-checked="true"] {
            background-color: #16a34a !important;
            border-color: #16a34a !important;
        }

        [data-testid="stCheckbox"] label:has(input:checked) svg,
        [data-testid="stCheckbox"] [data-baseweb="checkbox"] div[aria-checked="true"] svg {
            color: white !important;
            fill: white !important;
        }

        [data-testid="stRadio"] input[type="radio"] {
            appearance: none;
            width: 14px;
            height: 14px;
            border: 1.6px solid #cbd5e1;
            border-radius: 50%;
            background: white;
            display: inline-grid;
            place-content: center;
        }

        [data-testid="stRadio"] input[type="radio"]:checked {
            border: 4px solid #16a34a !important;
            background: white !important;
        }

        [data-testid="stRadio"] input[type="radio"]:focus {
            outline: 2px solid rgba(22, 163, 74, 0.28);
            outline-offset: 2px;
        }

        [data-testid="stRadio"] label:hover input[type="radio"] {
            border-color: #16a34a;
        }

        @media (max-width: 900px) {
            .metric-grid {
                grid-template-columns: repeat(2, minmax(0, 1fr));
            }
        }

        @media (max-width: 560px) {
            .metric-grid {
                grid-template-columns: 1fr;
            }
        }

        @keyframes heroRise {
            from {
                opacity: 0;
                transform: translateY(14px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }

        @keyframes softFade {
            from {
                opacity: 0;
                transform: translateY(8px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }

        @keyframes titleSheen {
            0%, 100% {
                background-position: 0% center;
            }
            50% {
                background-position: 100% center;
            }
        }

        @keyframes lineGlow {
            0%, 100% {
                opacity: 0.55;
                transform: scaleX(0.92);
            }
            50% {
                opacity: 1;
                transform: scaleX(1);
            }
        }

        @media (prefers-reduced-motion: reduce) {
            .hero,
            .hero h1,
            .hero p,
            .hero-line,
            .empty-state,
            .task-panel,
            .quiz-panel {
                animation: none !important;
            }

            .metric-card,
            .stButton button,
            [data-testid="stFormSubmitButton"] button,
            .stDownloadButton button {
                transition: none !important;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def reset_generated_state() -> None:
    st.session_state.plan = None
    st.session_state.completed_tasks = set()
    st.session_state.completed_resources = set()
    st.session_state.quiz_scores = {}
    st.session_state.career_target = ""
    st.session_state.current_skills = ""
    st.session_state.timeline = "1 month"


def initialize_state() -> None:
    if "plan" not in st.session_state:
        st.session_state.plan = None
    if "completed_tasks" not in st.session_state:
        st.session_state.completed_tasks = set()
    if "completed_resources" not in st.session_state:
        st.session_state.completed_resources = set()
    if "quiz_scores" not in st.session_state:
        st.session_state.quiz_scores = {}
    if "career_target" not in st.session_state:
        st.session_state.career_target = ""
    if "current_skills" not in st.session_state:
        st.session_state.current_skills = ""
    if "timeline" not in st.session_state:
        st.session_state.timeline = "1 month"


def render_skill_table(title: str, skills: list[dict]) -> None:
    st.subheader(title)
    if not skills:
        st.markdown('<div class="section-note">No skills in this section yet.</div>', unsafe_allow_html=True)
        return

    st.dataframe(
        [
            {
                "Skill": skill["name"],
                "Category": skill["category"],
                "Priority": skill["priority"],
            }
            for skill in skills
        ],
        hide_index=True,
        use_container_width=True,
    )


def render_weekly_plan(plan: dict) -> None:
    st.subheader("Weekly Learning Plan")
    st.caption(f"Each next week unlocks after the current week task is complete and the quiz score is at least {PASSING_QUIZ_SCORE}%.")
    quizzes_by_task_id = {quiz["task_id"]: quiz for quiz in plan["quizzes"]}

    for week in plan["weekly_plan"]:
        unlocked = week_unlocked(
            plan["weekly_plan"],
            week["week"],
            st.session_state.completed_tasks,
            st.session_state.quiz_scores,
            passing_score=PASSING_QUIZ_SCORE,
        )
        if not unlocked:
            st.markdown(
                f"""
                <div class="section-note">
                    <strong>Week {week['week']} locked.</strong>
                    Complete the previous week task and pass its quiz with at least {PASSING_QUIZ_SCORE}% to continue.
                </div>
                """,
                unsafe_allow_html=True,
            )
            continue

        with st.expander(f"Week {week['week']}: {week['focus']}", expanded=week["week"] == 1):
            for task in week["tasks"]:
                resource_ids = [
                    f"{task['id']}-resource-{resource_index}"
                    for resource_index, _ in enumerate(task["resources"], start=1)
                ]
                resources_completed = all(
                    st.session_state.get(
                        f"resource-check-{resource_id}",
                        resource_id in st.session_state.completed_resources,
                    )
                    for resource_id in resource_ids
                )
                if not resources_completed:
                    st.session_state.completed_tasks.discard(task["id"])

                completed = task["id"] in st.session_state.completed_tasks
                status = "Completed" if completed else "Not completed"
                st.markdown(
                    f"""
                    <div class="task-panel">
                        <strong>{task['title']}</strong><br>
                        <span style="color: #64748b;">Status: {status}</span><br><br>
                        <strong>Deliverable:</strong> {task['deliverable']}
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                st.markdown("**Actions**")
                for action in task["actions"]:
                    st.markdown(f"- {action}")
                st.markdown("**Free resources**")
                for resource_index, resource in enumerate(task["resources"], start=1):
                    resource_id = f"{task['id']}-resource-{resource_index}"
                    resource_done = resource_id in st.session_state.completed_resources
                    resource_checked = st.checkbox(
                        f"{resource['skill']}: [{resource['name']}]({resource['url']}) ({resource['type']})",
                        value=resource_done,
                        key=f"resource-check-{resource_id}",
                    )
                    if resource_checked:
                        st.session_state.completed_resources.add(resource_id)
                    else:
                        st.session_state.completed_resources.discard(resource_id)

                resources_completed = set(resource_ids).issubset(st.session_state.completed_resources)
                if not resources_completed:
                    st.session_state.completed_tasks.discard(task["id"])
                    st.caption("Complete all free resources above to enable task completion.")

                button_label = "Reopen task" if completed else "Mark complete"
                if st.button(button_label, key=f"toggle-{task['id']}", disabled=not resources_completed):
                    if completed:
                        st.session_state.completed_tasks.discard(task["id"])
                    else:
                        st.session_state.completed_tasks.add(task["id"])
                    st.rerun()

                quiz = quizzes_by_task_id.get(task["id"])
                if quiz:
                    render_task_quiz(quiz)


def render_task_quiz(quiz: dict) -> None:
    st.markdown(
        f"""
        <div class="quiz-panel">
            <strong>{quiz['title']}</strong><br>
            <span style="color: #9a3412;">Passing score: {PASSING_QUIZ_SCORE}%</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
    with st.form(f"quiz-form-{quiz['task_id']}"):
        answers = []
        for index, question in enumerate(quiz["questions"], start=1):
            answer = st.radio(
                f"{index}. {question['question']}",
                question["options"],
                key=f"{quiz['task_id']}-{index}",
            )
            answers.append(question["options"].index(answer))

        submitted = st.form_submit_button("Submit Quiz")
        if submitted:
            correct = sum(
                answer == question["answer"]
                for answer, question in zip(answers, quiz["questions"])
            )
            score = round((correct / len(quiz["questions"])) * 100)
            st.session_state.quiz_scores[quiz["task_id"]] = score

    if quiz["task_id"] in st.session_state.quiz_scores:
        score = st.session_state.quiz_scores[quiz["task_id"]]
        st.metric("Latest quiz score", f"{score}%")
        if score >= PASSING_QUIZ_SCORE:
            st.success("Quiz passed. This week can unlock the next week once the task is marked complete.")
        else:
            st.warning("Quiz not passed yet. Refer to the task resources and try again.")


def render_completion_celebration(plan: dict, all_tasks: list[dict]) -> None:
    all_task_ids = {task["id"] for task in all_tasks}
    all_quiz_ids = {quiz["task_id"] for quiz in plan["quizzes"]}
    if journey_completed(
        all_task_ids,
        all_quiz_ids,
        st.session_state.completed_tasks,
        st.session_state.quiz_scores,
        passing_score=PASSING_QUIZ_SCORE,
    ):
        st.balloons()
        st.markdown(
            """
            <div style="
                margin: 24px 0;
                padding: 28px;
                border-radius: 12px;
                background: linear-gradient(135deg, #16a34a, #0891b2);
                color: white;
                text-align: center;
                font-size: 42px;
                font-weight: 800;
                line-height: 1.2;
            ">
                Course Completed
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.success("Great work. You completed every task and submitted every quiz.")


def render_metric_cards(plan: dict, completion: int) -> None:
    def percentage_class(value: int) -> str:
        if value >= 100:
            return "metric-complete"
        if value >= 70:
            return "metric-high"
        if value >= 40:
            return "metric-mid"
        return "metric-low"

    def percentage_label(value: int) -> str:
        if value >= 100:
            return "Complete"
        if value >= 70:
            return "Strong"
        if value >= 40:
            return "In progress"
        return "Needs focus"

    readiness = plan["readiness_score"]
    readiness_class = percentage_class(readiness)
    completion_class = percentage_class(completion)

    st.markdown(
        f"""
        <div class="metric-grid">
            <div class="metric-card metric-target">
                <div class="metric-label">Target Role</div>
                <div class="metric-value">{plan["career_target"]}</div>
                <div class="metric-status">Career goal</div>
            </div>
            <div class="metric-card metric-timeline">
                <div class="metric-label">Timeline</div>
                <div class="metric-value">{plan["weeks"]} weeks</div>
                <div class="metric-status">Learning plan</div>
            </div>
            <div class="metric-card {readiness_class}">
                <div class="metric-label">Readiness</div>
                <div class="metric-value">{readiness}%</div>
                <div class="metric-status">{percentage_label(readiness)}</div>
            </div>
            <div class="metric-card {completion_class}">
                <div class="metric-label">Completion</div>
                <div class="metric-value">{completion}%</div>
                <div class="metric-status">{percentage_label(completion)}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


initialize_state()
apply_theme()

st.markdown(
    """
    <div class="hero">
        <h1>Goal2Career</h1>
        <p>
            Personalized skill gap analysis, weekly planning, quizzes, and progress tracking.
        </p>
        <div class="hero-line"></div>
    </div>
    """,
    unsafe_allow_html=True,
)

# dark_mode = st.sidebar.toggle("Dark mode")

# if dark_mode:
#     st.markdown("""
#         <style>
#         .stApp {
#             background-color: #111827;
#             color: #f9fafb;
#         }

#         [data-testid="stSidebar"] {
#             background-color: #1f2937;
#         }

#         h1, h2, h3, p, label, span {
#             color: #f9fafb !important;
#         }
#         </style>
#     """, unsafe_allow_html=True)

with st.sidebar:
    st.header("Learner Input")
    with st.form("roadmap-form"):
        career_target = st.text_input(
            "Career target",
            placeholder="Data Scientist, AI Engineer, Web Developer",
            key="career_target",
        )
        current_skills = st.text_area(
            "Current skills",
            placeholder="Python basics, Excel, SQL, communication",
            height=130,
            key="current_skills",
        )
        timeline = st.selectbox(
            "Learning timeline",
            ["1 month", "3 months", "6 months", "1 year"],
            key="timeline",
        )
        submitted = st.form_submit_button("Generate Roadmap", use_container_width=True)

    st.button("Start Over", use_container_width=True, on_click=reset_generated_state)

if submitted:
    if not career_target.strip() or not current_skills.strip():
        st.warning("Please enter both a career target and your current skills.")
    else:
        try:
            with st.spinner("Asking AI to brainstorm your personalized roadmap..."):
                st.session_state.plan = run_structured(career_target, current_skills, timeline, use_ai=True)
                st.session_state.completed_tasks = set()
                st.session_state.completed_resources = set()
                st.session_state.quiz_scores = {}
            st.success("AI-generated roadmap ready.")
        except Exception as error:
            st.session_state.plan = None
            st.error(f"AI generation failed: {error}")

if not st.session_state.plan:
    st.markdown(
        """
        <div class="empty-state">
            Enter your career goal in the sidebar to generate a personalized roadmap.
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.stop()

plan = st.session_state.plan
all_tasks = [task for week in plan["weekly_plan"] for task in week["tasks"]]
completion = completion_percentage(st.session_state.completed_tasks, len(all_tasks))

render_metric_cards(plan, completion)
st.progress(completion / 100)
render_completion_celebration(plan, all_tasks)

tab_overview, tab_plan, tab_export = st.tabs(["Skill Analysis", "Weekly Plan", "Export"])

with tab_overview:
    left, right = st.columns(2)
    with left:
        render_skill_table("Skills You Already Have", plan["existing_skills"])
        render_skill_table("Current Skills Matching This Role", plan["matched_required_skills"])
    with right:
        render_skill_table("Missing Skills", plan["missing_skills"])
    render_skill_table("Market Skills For This Role", plan["required_skills"])

with tab_plan:
    render_weekly_plan(plan)

with tab_export:
    st.subheader("Roadmap Markdown")
    st.download_button(
        "Download Roadmap",
        data=plan["markdown"],
        file_name="career_roadmap.md",
        mime="text/markdown",
        use_container_width=True,
    )
    st.markdown(plan["markdown"])
