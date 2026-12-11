"""DeepMath.AI — AI-powered tutoring for Math, Science, and more.

Run with:  streamlit run app.py
"""

from __future__ import annotations

import ollama
import streamlit as st

from tutor import practice, progress, sessions
from tutor.auth import authenticate, create_user
from tutor.client import (
    TutorError,
    TurnCallbacks,
    get_client,
    installed_models,
    run_turn,
    user_message,
)
from tutor.config import LEVELS, MODEL, MODES, TEST_PREP_MODES, OLLAMA_HOST, SUBJECTS, VISION_MODEL
from tutor.practice import DIFFICULTIES, validate_topic_for_subject
from tutor.prompts import system_prompt, is_test_prep
from tutor.textfmt import normalize_latex

SUPPORTED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/gif", "image/webp"}

# Errors worth showing the student rather than a traceback.
LLM_ERRORS = (ollama.ResponseError, ollama.RequestError, TutorError, RuntimeError)

st.set_page_config(page_title="DeepMath.AI", page_icon="⚡", layout="centered")


# --- Streaming renderer ------------------------------------------------------


class StreamRenderer:
    """Renders one assistant turn as it streams, interleaving text and tool calls."""

    def __init__(self, container, show_thinking: bool):
        self.container = container
        self.show_thinking = show_thinking
        self.segments: list[str] = []
        self.buffer: list[str] = []
        self.placeholder = container.empty()
        self.status = None
        self.thinking_placeholder = None
        self.thinking_buffer: list[str] = []

    # -- callbacks --
    def on_thinking(self, chunk: str) -> None:
        if not self.show_thinking:
            return
        if self.thinking_placeholder is None:
            self.placeholder.empty()
            expander = self.container.expander("Reasoning", expanded=False)
            self.thinking_placeholder = expander.empty()
            self.placeholder = self.container.empty()
        self.thinking_buffer.append(chunk)
        self.thinking_placeholder.markdown("".join(self.thinking_buffer))

    def on_text(self, chunk: str) -> None:
        self.buffer.append(chunk)
        # Normalise the whole buffer, not the chunk: a delimiter can straddle
        # two chunks, and the buffer is re-rendered in full on every token.
        self.placeholder.markdown(normalize_latex("".join(self.buffer)))

    def on_tool_start(self, label: str, detail: str) -> None:
        self._flush()
        self.status = self.container.status(label, expanded=False)
        if detail:
            self.status.code(detail, language="python")

    def on_tool_end(self, ok: bool, output: str) -> None:
        if self.status is not None:
            self.status.code(output[:2000], language="text")
            self.status.update(
                label="Done" if ok else "That step failed",
                state="complete" if ok else "error",
            )
            self.status = None
        self.placeholder = self.container.empty()

    # -- helpers --
    def _flush(self) -> None:
        if self.buffer:
            self.segments.append("".join(self.buffer))
            self.buffer = []

    def callbacks(self) -> TurnCallbacks:
        return TurnCallbacks(
            on_text=self.on_text,
            on_thinking=self.on_thinking,
            on_tool_start=self.on_tool_start,
            on_tool_end=self.on_tool_end,
        )

    def final_text(self) -> str:
        self._flush()
        joined = "\n\n".join(segment for segment in self.segments if segment.strip())
        return normalize_latex(joined)


# --- Session state -----------------------------------------------------------


def init_state() -> None:
    st.session_state.setdefault("messages", [])
    st.session_state.setdefault("display", [])
    st.session_state.setdefault("problems", [])
    st.session_state.setdefault("grades", {})
    st.session_state.setdefault("uploader_key", 0)
    st.session_state.setdefault("current_session_id", None)
    st.session_state.setdefault("sessions_initialized", False)

    if not st.session_state.sessions_initialized:
        session_id = sessions.ensure_store(st.session_state.user_id)
        st.session_state.current_session_id = session_id
        load_session_into_state(session_id, st.session_state.user_id)
        st.session_state.sessions_initialized = True


def reset_chat() -> None:
    st.session_state.messages = []
    st.session_state.display = []
    persist_active_session()


def load_session_into_state(session_id: str, user_id: int) -> None:
    messages, display = sessions.load_session(session_id, user_id)
    st.session_state.messages = messages
    st.session_state.display = display
    st.session_state.problems = []
    st.session_state.grades = {}
    st.session_state.current_session_id = session_id


def persist_active_session() -> None:
    session_id = st.session_state.get("current_session_id")
    if not session_id:
        return
    sessions.save_session(session_id, st.session_state.messages, st.session_state.display, st.session_state.user_id)


@st.cache_resource(show_spinner=False)
def cached_client() -> ollama.Client:
    return get_client()


@st.cache_data(ttl=60, show_spinner=False)
def cached_model_names() -> list[str]:
    return installed_models(cached_client())


# --- Sidebar -----------------------------------------------------------------


def render_sidebar() -> dict:
    with st.sidebar:
        st.caption(st.session_state.user_email)
        if st.button("Sign out", width="stretch"):
            st.session_state.user_id = None
            st.session_state.user_email = None
            st.session_state.sessions_initialized = False
            st.rerun()

        # Branded sidebar header
        st.markdown(
            """
            <div style="background: linear-gradient(135deg, #0066cc 0%, #0052a3 100%); padding: 15px; border-radius: 8px; text-align: center; margin-bottom: 20px;">
                <p style="color: white; margin: 0; font-weight: bold; font-size: 16px;">⚡ DeepMath.AI</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.subheader("Conversations")
        session_rows = sessions.list_sessions(st.session_state.user_id)
        session_ids = [row["id"] for row in session_rows]
        session_labels = {row["id"]: row["name"] for row in session_rows}

        current_id = st.session_state.current_session_id
        if current_id not in session_ids:
            current_id = sessions.ensure_store(st.session_state.user_id)
            load_session_into_state(current_id, st.session_state.user_id)

        selected_session = st.selectbox(
            "Session",
            options=session_ids,
            index=session_ids.index(current_id) if session_ids else 0,
            format_func=lambda sid: session_labels.get(sid, sid),
        )
        if selected_session != st.session_state.current_session_id:
            load_session_into_state(selected_session, st.session_state.user_id)
            st.rerun()

        rename_value = st.text_input(
            "Session name",
            value=session_labels.get(st.session_state.current_session_id, ""),
            key="session_name_input",
        )
        rename_col, new_col, delete_col = st.columns(3)
        if rename_col.button("Rename", width="stretch"):
            sessions.rename_session(st.session_state.current_session_id, rename_value, st.session_state.user_id)
            st.rerun()
        if new_col.button("New", width="stretch"):
            new_id = sessions.create_session(st.session_state.user_id)
            load_session_into_state(new_id, st.session_state.user_id)
            st.rerun()
        if delete_col.button("Delete", width="stretch"):
            next_id = sessions.delete_session(st.session_state.current_session_id, st.session_state.user_id)
            load_session_into_state(next_id, st.session_state.user_id)
            st.rerun()

        st.divider()
        st.subheader("Configure your session")
        subject = st.selectbox("Subject", SUBJECTS, key="subject")
        
        # Show test prep badge if applicable
        if is_test_prep(subject):
            st.markdown(
                f"""
                <div style="background: #fff3cd; padding: 10px; border-radius: 6px; border-left: 4px solid #ffc107; margin-bottom: 15px;">
                    <p style="margin: 0; color: #856404; font-size: 13px;"><strong>📋 {subject} Test Prep Mode</strong><br/>Focus on test strategy and authentic practice</p>
                </div>
                """,
                unsafe_allow_html=True,
            )
        
        # Show appropriate levels based on subject
        if is_test_prep(subject):
            level = st.selectbox("Level", [LEVELS[-1]], key="level")  # Test Prep only
        else:
            level = st.selectbox("Level", LEVELS, index=2, key="level")
        
        # Show subject-appropriate teaching modes
        if is_test_prep(subject):
            available_modes = TEST_PREP_MODES
        else:
            available_modes = MODES
        
        mode = st.radio(
            "Teaching mode",
            list(available_modes),
            key="mode",
            help="\n\n".join(f"**{name}** — {desc}" for name, desc in available_modes.items()),
        )

        use_search = st.toggle(
            "Search the web",
            value=not is_test_prep(subject),  # Disabled by default for test prep to avoid external info
            help="Lets the tutor look up constants, definitions and textbook "
            "conventions on DuckDuckGo instead of relying on memory. Slower, "
            "but much more reliable on facts.",
        )

        with st.expander("Advanced"):
            show_thinking = st.checkbox(
                "Show reasoning",
                value=False,
                help="Shows the model's reasoning, if it produces any. In Socratic "
                "mode this can give away the answer you are being guided toward.",
            )
            models = cached_model_names()
            st.caption(f"Model: `{MODEL}`")
            if models and MODEL not in models:
                st.warning(
                    f"`{MODEL}` is not installed. Run `ollama pull {MODEL}`, or set "
                    "`TUTOR_MODEL` to one of: " + ", ".join(f"`{name}`" for name in models)
                )
            st.caption(f"Runs locally on Ollama at `{OLLAMA_HOST}` — no API cost.")

        if st.button("🔄 New conversation", width="stretch"):
            reset_chat()
            st.rerun()

        weak = progress.weak_concepts(subject, st.session_state.user_id)
        if weak:
            st.divider()
            st.subheader("Needs work")
            for row in weak:
                st.caption(f"{row.concept} — {row.correct}/{row.attempts} correct")

    return {
        "subject": subject,
        "level": level,
        "mode": mode,
        "use_search": use_search,
        "show_thinking": show_thinking,
    }


# --- Tutor tab ---------------------------------------------------------------


def render_history() -> None:
    for item in st.session_state.display:
        with st.chat_message(item["role"]):
            if item.get("image"):
                st.image(item["image"], width=280)
            if item.get("text"):
                st.markdown(normalize_latex(item["text"]))


def render_tutor_tab(settings: dict) -> None:
    if not st.session_state.display:
        # Check if test prep subject
        if is_test_prep(settings["subject"]):
            # Test prep welcome message
            st.markdown(
                f"""
                <div style="background: linear-gradient(135deg, #e8f5e9 0%, #f1f8e9 100%); padding: 20px; border-radius: 8px; border-left: 4px solid #4caf50;">
                    <h4 style="margin-top: 0; color: #2e7d32;">🎯 {settings['subject']} Test Prep Session</h4>
                    <p style="margin: 10px 0;">Master test-specific strategies and build confidence for test day.</p>
                    <p style="margin: 10px 0;"><strong>Mode:</strong> {settings['mode']}</p>
                    <p style="margin: 0; font-size: 13px; color: #558b2f;">💡 Ask about question types, test strategy, or specific concepts. Upload a photo to analyze tricky problems.</p>
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            # Check if primary school
            is_primary = any(grade in settings["level"] for grade in ["K-1", "2-3", "4-5"])

            if is_primary:
                # Fun, simple message for kids
                st.markdown(
                    f"""
                    <div style="background: linear-gradient(135deg, #fff4e6 0%, #ffe8cc 100%); padding: 20px; border-radius: 8px; border-left: 4px solid #ff9800;">
                        <h4 style="margin-top: 0; color: #e65100;">🎉 Let's Learn Together!</h4>
                        <p style="margin: 10px 0;">You can ask me anything! Tell me about a problem, and I'll help you understand it.</p>
                        <p style="margin: 10px 0;"><strong>📚 Mode:</strong> {settings['mode']} mode</p>
                        <p style="margin: 0; font-size: 13px; color: #bf360c;">💡 Remember: It's okay to make mistakes. That's how we learn!</p>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            else:
                # Regular message for older students
                st.markdown(
                    f"""
                    <div style="background: linear-gradient(135deg, #f0f4f8 0%, #f9fbfd 100%); padding: 20px; border-radius: 8px; border-left: 4px solid #0066cc;">
                        <h4 style="margin-top: 0; color: #0066cc;">👋 Welcome to DeepTutor.AI</h4>
                        <p style="margin: 10px 0;">Ask a question, paste a problem, or upload a photo of your homework.</p>
                        <p style="margin: 10px 0 0 0;"><strong>Current mode:</strong> <code>{settings['mode']}</code> — {MODES[settings['mode']]}</p>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

    render_history()

    with st.expander("📷 Attach a photo of a problem or your working"):
        uploaded = st.file_uploader(
            "Image",
            type=["png", "jpg", "jpeg", "gif", "webp"],
            key=f"upload_{st.session_state.uploader_key}",
            label_visibility="collapsed",
        )

    prompt = st.chat_input("Ask about a problem or a concept…")
    if not prompt:
        return

    image_bytes = None
    if uploaded is not None:
        if uploaded.type not in SUPPORTED_IMAGE_TYPES:
            st.error(f"Unsupported image type: {uploaded.type}")
            return
        if VISION_MODEL not in cached_model_names():
            st.error(
                f"Reading a photo needs a vision model. Run `ollama pull {VISION_MODEL}`, "
                "or set `TUTOR_VISION_MODEL` to one you have installed."
            )
            return
        image_bytes = uploaded.getvalue()

    # Remember where this turn starts, so a failure can roll the whole turn back.
    turn_start = len(st.session_state.messages)
    st.session_state.messages.append(user_message(prompt, image_bytes))
    st.session_state.display.append({"role": "user", "text": prompt, "image": image_bytes})
    persist_active_session()

    with st.chat_message("user"):
        if image_bytes:
            st.image(image_bytes, width=280)
        st.markdown(prompt)

    with st.chat_message("assistant"):
        container = st.container()
        renderer = StreamRenderer(container, settings["show_thinking"])
        try:
            with st.spinner("Thinking…"):
                result = run_turn(
                    cached_client(),
                    system=system_prompt(
                        settings["subject"], settings["level"], settings["mode"]
                    ),
                    messages=st.session_state.messages,
                    use_search=settings["use_search"],
                    show_thinking=settings["show_thinking"],
                    callbacks=renderer.callbacks(),
                )
        except LLM_ERRORS as exc:
            container.error(f"The local model call failed: {exc}")
            # Drop the partial turn so the next question starts from clean history.
            del st.session_state.messages[turn_start:]
            st.session_state.display.pop()
            persist_active_session()
            return

        text = renderer.final_text() or result.text
        st.session_state.display.append({"role": "assistant", "text": text, "image": None})
        persist_active_session()

    # Clear the uploader so the next question does not resend the same photo.
    if uploaded is not None:
        st.session_state.uploader_key += 1
        st.rerun()


# --- Practice tab ------------------------------------------------------------


def render_practice_tab(settings: dict) -> None:
    is_primary = any(grade in settings["level"] for grade in ["K-1", "2-3", "4-5"])
    is_test_prep_subject = is_test_prep(settings["subject"])
    
    if is_test_prep_subject:
        st.markdown(
            f"""
            <div style="margin-bottom: 20px;">
                <h3 style="margin: 0; color: #333;">📋 {settings['subject']} Practice</h3>
                <p style="margin: 5px 0 0 0; color: #666; font-size: 14px;">Generate realistic test questions and track your progress</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    elif is_primary:
        st.markdown(
            """
            <div style="margin-bottom: 20px;">
                <h3 style="margin: 0; color: #333;">🎯 Practice & Play</h3>
                <p style="margin: 5px 0 0 0; color: #666; font-size: 14px;">Pick a topic and solve some fun problems!</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            """
            <div style="margin-bottom: 20px;">
                <h3 style="margin: 0; color: #333;">📝 Practice Problems</h3>
                <p style="margin: 5px 0 0 0; color: #666; font-size: 14px;">Generate custom problems and track your progress</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with st.form("generate_problems"):
        # Show appropriate placeholder based on subject type
        if is_test_prep_subject:
            subject_word = settings['subject']
            placeholder_text = f"e.g. {subject_word} Reading strategies, Verb tenses, Math problem solving"
        elif is_primary:
            placeholder_text = "e.g. addition, counting, shapes, animals"
        else:
            placeholder_text = "e.g. quadratic equations, Newton's second law, redox reactions"
        
        topic = st.text_input(
            "Topic" if not is_test_prep_subject else f"{settings['subject']} Topic",
            placeholder=placeholder_text,
        )
        columns = st.columns(3)
        count = columns[0].number_input("How many", min_value=1, max_value=10, value=5)
        difficulty = columns[1].selectbox("Difficulty", DIFFICULTIES, index=3)
        focus_weak = columns[2].checkbox("Target weak areas", value=True)
        submitted = st.form_submit_button("✨ Generate problems", width="stretch")

    if submitted:
        if not topic.strip():
            st.error("Enter a topic first.")
        else:
            # Validate that the topic is within the selected subject area
            is_valid, validation_msg = validate_topic_for_subject(settings["subject"], topic.strip())

            if not is_valid:
                st.markdown(validation_msg)
                st.info(
                    f"💡 **Tip**: Stay focused on {settings['subject']} topics. This makes problems "
                    "better targeted to your learning goals."
                )
            else:
                try:
                    with st.spinner("Writing problems…"):
                        st.session_state.problems = practice.generate_problems(
                            cached_client(),
                            subject=settings["subject"],
                            level=settings["level"],
                            topic=topic.strip(),
                            count=int(count),
                            difficulty=difficulty,
                            target_weak_areas=focus_weak,
                        )
                    st.session_state.grades = {}
                except LLM_ERRORS as exc:
                    st.error(f"Could not generate problems: {exc}")

    if not st.session_state.problems:
        return

    st.divider()
    for index, problem in enumerate(st.session_state.problems):
        render_problem(index, problem, settings)


def render_problem(index: int, problem: practice.Problem, settings: dict) -> None:
    grade = st.session_state.grades.get(index)
    solved = grade is not None and grade.correct
    format_label = "Multiple choice" if problem.choices else "Free response"
    format_color = "#0066cc" if problem.choices else "#2e7d32"

    with st.container(border=True):
        header = f"**Problem {index + 1}** · {problem.concept} · _{problem.difficulty}_"
        st.markdown(f"{header}{'  ✅' if solved else ''}")
        st.markdown(
            f"<span style='display:inline-block;padding:0.2rem 0.55rem;border-radius:999px;background:{format_color};color:white;font-size:0.78rem;font-weight:600;'>"
            f"{format_label}</span>",
            unsafe_allow_html=True,
        )
        st.markdown(normalize_latex(problem.question))

        with st.expander("Hint"):
            st.markdown(normalize_latex(problem.hint))

        if problem.choices:
            answer = st.radio(
                "Choose an option",
                options=problem.choices,
                key=f"answer_mcq_{index}",
                index=None,
                disabled=solved,
            ) or ""
        else:
            answer = st.text_input(
                "Your answer",
                key=f"answer_{index}",
                placeholder="Type your final answer",
                disabled=solved,
            )

        columns = st.columns([1, 1, 4])
        check = columns[0].button("Check", key=f"check_{index}", disabled=solved)
        show_solution = columns[1].toggle("Solution", key=f"solution_{index}")

        if check:
            if not answer.strip():
                st.warning("Choose an option first." if problem.choices else "Enter an answer first.")
            else:
                try:
                    with st.spinner("Checking…"):
                        grade = practice.grade_answer(
                            cached_client(),
                            problem=problem,
                            student_answer=answer.strip(),
                            subject=settings["subject"],
                            level=settings["level"],
                        )
                    st.session_state.grades[index] = grade
                    # Always track against the problem's concept: attributing wrong
                    # answers to the misconception instead would split one skill
                    # across rows, so no concept could ever register as weak.
                    progress.record(settings["subject"], problem.concept, grade.correct, st.session_state.user_id)
                    st.rerun()
                except LLM_ERRORS as exc:
                    st.error(f"Could not grade that: {exc}")

        if grade is not None:
            if grade.correct:
                st.success(normalize_latex(grade.feedback))
            else:
                st.error(normalize_latex(grade.feedback))
                if grade.misconception:
                    st.caption(f"Sticking point: {grade.misconception}")

        if show_solution:
            if problem.answer_key:
                st.markdown(f"**Correct option:** {problem.answer_key}")
            st.markdown(normalize_latex(f"**Answer:** {problem.answer}"))
            st.markdown(normalize_latex(problem.solution))


# --- Progress tab ------------------------------------------------------------


VERDICT_LABELS = {
    "strong": "🟢 strong",
    "improving": "🟡 improving",
    "weak": "🔴 weak",
    "unproven": "⚪ not enough attempts",
}


def render_progress_tab(settings: dict) -> None:
    st.markdown(
        """
        <div style="margin-bottom: 20px;">
            <h3 style="margin: 0; color: #333;">📊 Your Progress</h3>
            <p style="margin: 5px 0 0 0; color: #666; font-size: 14px;">Track your learning journey across concepts</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    rows = progress.stats(settings["subject"], st.session_state.user_id)

    if not rows:
        st.markdown(
            """
            <div style="background: #f0f4f8; padding: 20px; border-radius: 8px; text-align: center; border-left: 4px solid #0066cc;">
                <p style="margin: 0; color: #666;">Nothing tracked yet for this subject. Answer some problems in the <strong>Practice</strong> tab and your per-concept accuracy will build up here.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        return

    total_attempts = sum(row.attempts for row in rows)
    total_correct = sum(row.correct for row in rows)
    columns = st.columns(3)
    columns[0].metric("Questions answered", total_attempts)
    columns[1].metric("Correct", total_correct)
    columns[2].metric(
        "Overall accuracy",
        f"{(total_correct / total_attempts) * 100:.0f}%" if total_attempts else "—",
    )

    st.divider()
    st.dataframe(
        [
            {
                "Concept": row.concept,
                "Accuracy": row.accuracy,
                "Attempts": row.attempts,
                "Status": VERDICT_LABELS[row.verdict],
            }
            for row in rows
        ],
        column_config={
            "Accuracy": st.column_config.ProgressColumn(
                "Accuracy", min_value=0.0, max_value=1.0, format="%.0f%%"
            )
        },
        hide_index=True,
        width="stretch",
    )

    if st.button(f"🔄 Reset progress for {settings['subject']}"):
        progress.reset(settings["subject"], st.session_state.user_id)
        st.rerun()


# --- Main --------------------------------------------------------------------


def render_auth() -> bool:
    st.set_page_config(page_title="DeepTutor.AI", page_icon="⚡", layout="centered")
    st.title("DeepTutor.AI")
    st.caption("Sign in to save your conversations and progress.")

    login_tab, signup_tab = st.tabs(["Sign in", "Create account"])
    with login_tab:
        with st.form("login_form"):
            email = st.text_input("Email")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Sign in", width="stretch", type="primary")
        if submitted:
            ok, message, user_id = authenticate(email, password)
            if not ok:
                st.error(message)
            else:
                st.session_state.user_id = user_id
                st.session_state.user_email = email.strip().lower()
                st.rerun()

    with signup_tab:
        with st.form("signup_form"):
            email = st.text_input("Email", key="signup_email")
            password = st.text_input("Password", type="password", key="signup_password")
            confirm = st.text_input("Confirm password", type="password")
            submitted = st.form_submit_button("Create account", width="stretch")
        if submitted:
            if password != confirm:
                st.error("Passwords do not match.")
            else:
                ok, message, user_id = create_user(email, password)
                if not ok:
                    st.error(message)
                else:
                    st.session_state.user_id = user_id
                    st.session_state.user_email = email.strip().lower()
                    st.rerun()
    return False


def main() -> None:
    st.session_state.setdefault("user_id", None)
    st.session_state.setdefault("user_email", None)
    if st.session_state.user_id is None:
        render_auth()
        st.stop()

    init_state()

    # Custom header with branding
    st.markdown(
        """
        <div style="text-align: center; margin-bottom: 20px;">
            <h1 style="margin: 0; color: #0066cc;">⚡ DeepTutor.AI</h1>
            <p style="margin: 5px 0 0 0; color: #666; font-size: 14px;">AI-powered tutoring for Math, Science & more</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    try:
        cached_client()
    except Exception as exc:  # noqa: BLE001 - surface any connection problem to the user
        st.error(
            f"Could not reach Ollama at `{OLLAMA_HOST}`. Start it with `ollama serve` "
            f"(or open the Ollama app), then pull a model with `ollama pull {MODEL}`."
            f"\n\nDetails: {exc}"
        )
        return

    settings = render_sidebar()

    # Check if this is a primary school kid (K-5)
    is_primary = any(grade in settings["level"] for grade in ["K-1", "2-3", "4-5"])

    # Show special welcome for young learners
    if is_primary:
        st.markdown(
            """
            <div style="background: linear-gradient(135deg, #fff4e6 0%, #ffe8cc 100%); padding: 15px; border-radius: 8px; border-left: 4px solid #ff9800; margin-bottom: 20px;">
                <h3 style="margin: 0 0 10px 0; color: #e65100;">👋 Hello, young learner!</h3>
                <p style="margin: 0; color: #bf360c;">Welcome to DeepTutor.AI! I'm here to help you learn and have fun. Ask me questions, and I'll explain things in a way that makes sense. Let's learn together!</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    tutor_tab, practice_tab, progress_tab = st.tabs(["Tutor", "Practice", "Progress"])

    with tutor_tab:
        render_tutor_tab(settings)
    with practice_tab:
        render_practice_tab(settings)
    with progress_tab:
        render_progress_tab(settings)


if __name__ == "__main__":
    main()
