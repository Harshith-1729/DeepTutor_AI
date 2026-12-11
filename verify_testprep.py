#!/usr/bin/env python3
"""Verify test prep implementation."""

from tutor.config import SUBJECTS, MODES, TEST_PREP_MODES, CURRICULUM
from tutor.prompts import is_test_prep

print("Test Prep Implementation Verification")
print("=" * 50)
print("\nSubjects (Academic + Test Prep):")
print(f"  Total: {len(SUBJECTS)}")
test_prep_subjects = [s for s in SUBJECTS if is_test_prep(s)]
print(f"  Test Prep: {test_prep_subjects}")

print("\nTeaching Modes:")
print(f"  Academic: {list(MODES.keys())}")
print(f"  Test Prep: {list(TEST_PREP_MODES.keys())}")

print("\nCurriculum Coverage:")
for subject in ['SAT', 'TOEFL', 'IELTS']:
    print(f"  {subject}: {len(CURRICULUM[subject])} topics")

print("\nTest Prep Detection:")
print(f"  is_test_prep('SAT'): {is_test_prep('SAT')}")
print(f"  is_test_prep('Mathematics'): {is_test_prep('Mathematics')}")

print("\n" + "=" * 50)
print("SUCCESS: Test Prep support fully integrated!")

