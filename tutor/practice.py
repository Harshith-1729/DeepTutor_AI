"""Problem generation and grading for practice."""

import json
import re
from dataclasses import dataclass
from typing import Tuple, List
import ollama

from tutor.config import CURRICULUM, MODEL
from tutor.prompts import practice_prompt, grading_prompt
from tutor.sandbox import check_answer_equivalence


DIFFICULTIES = ["easy", "medium", "hard", "challenging"]


TEST_PREP_TOPIC_ALIASES = {
    "SAT": {
        # generic / broad SAT practice terms
        "realistic", "realistic sat", "realistic sat test", "full sat", "full",
        "general", "general practice", "mixed", "comprehensive", "practice",
        "sat practice", "sat test", "sat prep", "sat question", "sat questions",
        "reading", "writing", "math",
        # specific skill aliases
        "verb tense", "verb tenses", "tenses",
        "subject verb agreement", "pronoun clarity",
        "modifier", "modifier placement",
        "parallel structure", "parallelism",
        "punctuation", "sentence boundaries",
        "comma splice", "run on sentence", "fragments",
        "reading inference", "main idea", "word choice",
        "evidence", "data interpretation", "linear equations",
        "quadratic", "systems of equations", "ratios", "percentages",
    },
    "TOEFL": {
        "realistic", "full", "general", "practice", "mixed", "comprehensive",
        "verb tense", "verb tenses", "grammar",
        "essay structure", "integrated writing", "academic vocabulary",
        "reading", "listening", "speaking", "writing",
    },
    "IELTS": {
        "realistic", "full", "general", "practice", "mixed", "comprehensive",
        "verb tense", "verb tenses", "grammar",
        "task 1", "task 2", "essay structure", "band descriptors",
        "reading", "listening", "speaking", "writing",
    },
}


def _normalize_topic(text: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]+", " ", text.lower())).strip()


@dataclass
class Problem:
    """A practice problem."""
    question: str
    concept: str
    difficulty: str
    hint: str
    answer: str
    solution: str
    choices: list[str] | None = None
    answer_key: str | None = None


@dataclass
class Grade:
    """Grading result for a student answer."""
    correct: bool
    feedback: str
    misconception: str | None


def _extract_choice_label(value: str | None) -> str | None:
    if not value:
        return None
    match = re.match(r"^\s*([A-Da-d])(?:[\).:\-\s].*)?$", value.strip())
    if match:
        return match.group(1).upper()
    return None


def _coerce_choices(raw_choices) -> list[str]:
    if not isinstance(raw_choices, list):
        return []

    normalized: list[str] = []
    for i, item in enumerate(raw_choices[:4]):
        letter = chr(ord("A") + i)
        if isinstance(item, dict):
            text = str(item.get("text", "")).strip()
            label = str(item.get("label", letter)).strip()
            prefix = _extract_choice_label(label) or letter
            if text:
                normalized.append(f"{prefix}. {text}")
        else:
            text = str(item).strip()
            if not text:
                continue
            if _extract_choice_label(text):
                normalized.append(text)
            else:
                normalized.append(f"{letter}. {text}")
    return normalized


def _extract_inline_choices(question: str) -> list[str]:
    choices: list[str] = []
    for line in (question or "").splitlines():
        match = re.match(r"^\s*([A-Da-d])[\).:\-\s]+(.+)$", line.strip())
        if match:
            choices.append(f"{match.group(1).upper()}. {match.group(2).strip()}")
    return choices[:4]


def _build_placeholder_choices(answer_text: str) -> tuple[list[str], str]:
    answer_text = (answer_text or "").strip() or "The best revision"
    return (
        [
            f"A. {answer_text}",
            "B. A choice with a common grammar mistake",
            "C. A choice with awkward or unclear phrasing",
            "D. A choice that changes meaning or tone",
        ],
        "A",
    )


def _generate_sat_choices_with_model(
    client: ollama.Client,
    question: str,
    answer_text: str,
    concept: str,
) -> tuple[list[str], str | None]:
    prompt = f"""Convert this SAT item into 4-option multiple choice.

Question:
{question}

Correct answer text:
{answer_text}

Concept:
{concept}

Return strict JSON with keys:
- choices: array of exactly 4 strings labeled A-D (e.g., \"A. ...\")
- answer_key: one of A, B, C, D

Rules:
- Exactly one correct option
- Wrong options must be plausible SAT distractors
- Keep meaning/style aligned with SAT Reading & Writing
"""

    response = client.generate(
        model=MODEL,
        prompt=prompt,
        format="json",
        stream=False,
    )
    raw = json.loads(response.get("response", "{}"))
    choices = _coerce_choices(raw.get("choices", raw.get("options", [])))
    key = str(raw.get("answer_key", "")).strip() or None
    key = _extract_choice_label(key) or key
    return choices, key


def validate_topic_for_subject(subject: str, topic: str) -> Tuple[bool, str]:
    """Validate that a topic is within the subject area."""
    if subject not in CURRICULUM:
        return False, f"Unknown subject: {subject}"

    topic_norm = _normalize_topic(topic)

    # If the subject name itself appears in the topic, always accept it
    # e.g. "realistic SAT test" → passes for SAT
    if _normalize_topic(subject) in topic_norm:
        return True, ""

    curriculum_topics = [_normalize_topic(c) for c in CURRICULUM[subject]]

    # If topic contains any curriculum keyword, consider it valid
    for curriculum_topic in curriculum_topics:
        if curriculum_topic in topic_norm or topic_norm in curriculum_topic:
            return True, ""

    # Accept common test-prep subtopics (exact alias match)
    aliases = TEST_PREP_TOPIC_ALIASES.get(subject, set())
    if topic_norm in aliases:
        return True, ""

    # Accept partial alias match — any alias word contained in the topic
    for alias in aliases:
        if alias in topic_norm:
            return True, ""

    # Fuzzy token overlap
    topic_tokens = {t for t in topic_norm.split() if len(t) > 2}
    for curriculum_topic in curriculum_topics:
        curriculum_tokens = {t for t in curriculum_topic.split() if len(t) > 2}
        if topic_tokens and topic_tokens.intersection(curriculum_tokens):
            return True, ""

    # Otherwise, suggest staying in the subject
    topics_str = ", ".join(CURRICULUM[subject])
    return False, (
        f"⚠️ **Topic might be outside {subject}**\n\n"
        f"Topics usually covered: {topics_str}\n\n"
    )


def generate_problems(
    client: ollama.Client,
    subject: str,
    level: str,
    topic: str,
    count: int = 5,
    difficulty: str = "medium",
    target_weak_areas: bool = False,
) -> List[Problem]:
    """Generate practice problems.

    Args:
        client: Ollama client
        subject: Subject area
        level: Grade level
        topic: Topic to generate problems on
        count: Number of problems to generate
        difficulty: Difficulty level
        target_weak_areas: Whether to focus on weak areas

    Returns:
        List of Problem objects
    """
    problems = []
    last_error: Exception | None = None

    for i in range(count):
        prompt = practice_prompt(subject, level, topic)

        try:
            response = client.generate(
                model=MODEL,
                prompt=prompt,
                format="json",
                stream=False,
            )

            # Parse the JSON response
            response_text = response.get("response", "")
            problem_data = json.loads(response_text)
            choices = _coerce_choices(
                problem_data.get("choices", problem_data.get("options", []))
            )
            answer_key = str(problem_data.get("answer_key", "")).strip() or None
            answer_key = _extract_choice_label(answer_key) or answer_key

            # SAT should render as MCQ. If choices are missing, recover via parsing,
            # a focused model pass, and finally deterministic placeholder options.
            if subject == "SAT" and not choices:
                choices = _extract_inline_choices(problem_data.get("question", ""))

            if subject == "SAT" and not choices:
                try:
                    choices, generated_key = _generate_sat_choices_with_model(
                        client,
                        problem_data.get("question", ""),
                        problem_data.get("answer", ""),
                        problem_data.get("concept", topic),
                    )
                    if generated_key:
                        answer_key = generated_key
                except Exception:
                    choices = []

            if subject == "SAT" and not choices:
                choices, fallback_key = _build_placeholder_choices(problem_data.get("answer", ""))
                answer_key = answer_key or fallback_key

            problem = Problem(
                question=problem_data.get("question", ""),
                concept=problem_data.get("concept", topic),
                difficulty=problem_data.get("difficulty", difficulty),
                hint=problem_data.get("hint", ""),
                answer=problem_data.get("answer", ""),
                solution=problem_data.get("solution", ""),
                choices=choices or None,
                answer_key=answer_key,
            )

            problems.append(problem)
        except Exception as e:
            last_error = e
            print(f"Error generating problem {i+1}: {e}")
            continue

    if not problems:
        raise RuntimeError(
            f"Could not generate any problems. Last error: {last_error}"
        )

    return problems


def grade_answer(
    client: ollama.Client,
    problem: Problem,
    student_answer: str,
    subject: str,
    level: str,
) -> Grade:
    """Grade a student's answer.

    Args:
        client: Ollama client
        problem: The problem that was answered
        student_answer: The student's answer
        subject: Subject area
        level: Grade level

    Returns:
        Grade object with feedback
    """
    from tutor.sandbox import check_answer_equivalence

    # Short-circuit for multiple choice if we have an explicit answer key.
    if problem.choices and problem.answer_key:
        student_label = _extract_choice_label(student_answer)
        answer_key_label = _extract_choice_label(problem.answer_key)
        if student_label and answer_key_label and student_label == answer_key_label:
            return Grade(
                correct=True,
                feedback="✅ Correct! Nice choice.",
                misconception=None,
            )

    # First, try mathematical equivalence check
    try:
        is_equivalent = check_answer_equivalence(student_answer, problem.answer)
        if is_equivalent:
            return Grade(
                correct=True,
                feedback="✅ Correct! Well done.",
                misconception=None,
            )
    except Exception:
        pass

    # Fall back to LLM grading
    prompt = grading_prompt(subject, level, problem.question, student_answer, problem.answer)

    try:
        response = client.generate(
            model=MODEL,
            prompt=prompt,
            format="json",
            stream=False,
        )

        response_text = response.get("response", "")
        grade_data = json.loads(response_text)

        return Grade(
            correct=grade_data.get("correct", False),
            feedback=grade_data.get("feedback", ""),
            misconception=grade_data.get("misconception"),
        )
    except Exception as e:
        return Grade(
            correct=False,
            feedback=f"Could not grade answer: {e}",
            misconception=None,
        )

