"""Configuration for DeepTutor.AI."""

import os
from typing import Dict

# Model configuration
MODEL = os.getenv("TUTOR_MODEL", "qwen2.5:7b")
VISION_MODEL = os.getenv("TUTOR_VISION_MODEL", "qwen2.5vl:7b")
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://127.0.0.1:11434")
OLLAMA_TOKEN = os.getenv("OLLAMA_TOKEN", "")
MAX_TOKENS = int(os.getenv("TUTOR_NUM_CTX", "16384"))

# Teaching modes
MODES: Dict[str, str] = {
    "Socratic": "Guides with one question at a time; gives the answer only when asked outright or after two genuine attempts",
    "Explain": "Teaches the concept first, then applies it to the student's problem",
    "Solve": "A full worked solution with every step justified",
}

# Test prep specific teaching modes
TEST_PREP_MODES: Dict[str, str] = {
    "Test Strategy": "Teach test-specific strategies, question patterns, and time management techniques",
    "Concept Builder": "Build mastery on specific content gaps relevant to the test",
    "Full Practice": "Simulate realistic test conditions with timed practice and scoring",
    "Explain": "Teach concepts with focus on how they appear on the test",
}

# Subject areas
SUBJECTS = [
    "Mathematics",
    "Physics",
    "Chemistry",
    "Biology",
    "Computer Science",
    "Engineering",
    "SAT",
    "TOEFL",
    "IELTS",
]

# Grade levels
LEVELS = [
    "K-1",
    "2-3",
    "4-5",
    "6-8",
    "9-10",
    "11-12",
    "College",
    "Test Prep",
]

# Curriculum by subject
CURRICULUM = {
    "Mathematics": [
        "Arithmetic",
        "Algebra",
        "Geometry",
        "Trigonometry",
        "Calculus",
        "Linear Algebra",
        "Discrete Math",
        "Number Theory",
    ],
    "Physics": [
        "Mechanics",
        "Thermodynamics",
        "Waves and Sound",
        "Optics",
        "Electricity and Magnetism",
        "Modern Physics",
        "Quantum Mechanics",
        "Relativity",
    ],
    "Chemistry": [
        "Atomic Structure",
        "Bonding",
        "Reactions",
        "Stoichiometry",
        "Thermochemistry",
        "Equilibrium",
        "Acids and Bases",
        "Redox Reactions",
        "Organic Chemistry",
    ],
    "Biology": [
        "Cell Biology",
        "Genetics",
        "Evolution",
        "Ecology",
        "Physiology",
        "Microbiology",
        "Molecular Biology",
    ],
    "Computer Science": [
        "Programming Fundamentals",
        "Data Structures",
        "Algorithms",
        "Databases",
        "Web Development",
        "Machine Learning",
        "Networks",
    ],
    "Engineering": [
        "Circuit Analysis",
        "Mechanics of Materials",
        "Fluid Mechanics",
        "Control Systems",
        "Signal Processing",
    ],
    "SAT": [
        "Reading and Writing",
        "Math",
        "Reading Comprehension",
        "Grammar and Usage",
        "Verb Tenses",
        "Subject-Verb Agreement",
        "Pronoun Clarity",
        "Modifier Placement",
        "Parallel Structure",
        "Sentence Boundaries",
        "Punctuation",
        "Word Choice",
        "Standard English Conventions",
        "Heart of Algebra",
        "Problem Solving and Data Analysis",
        "Passport to Advanced Math",
        "Additional Topics in Math",
    ],
    "TOEFL": [
        "Reading",
        "Listening",
        "Speaking",
        "Writing",
        "Integrated Skills",
        "Vocabulary",
        "Grammar",
        "Pronunciation",
        "Fluency",
        "Coherence and Cohesion",
    ],
    "IELTS": [
        "Reading",
        "Listening",
        "Speaking",
        "Writing",
        "Task 1 Writing",
        "Task 2 Writing",
        "Vocabulary",
        "Grammar",
        "Pronunciation",
        "Common Question Types",
    ],
}

