# Test Prep Support - Quick Start Guide

## What's New

Your DeepTutor.AI now supports **standardized test preparation** for:
- **SAT** (Reading & Writing, Math)
- **TOEFL** (Test of English as a Foreign Language)
- **IELTS** (International English Language Testing System)

## Quick Start

### 1. Launch the app
```bash
streamlit run app.py
```

### 2. Select a test prep subject
In the sidebar, choose **SAT**, **TOEFL**, or **IELTS** from the Subject dropdown.

### 3. Choose your teaching mode

When you select a test prep subject, you get special test-focused modes:

| Mode | Best For | Example |
|------|----------|---------|
| **Test Strategy** | Learning test-specific techniques | "How do I approach SAT grid-in questions?" |
| **Concept Builder** | Building mastery on weak areas | "I struggle with TOEFL listening—help me improve" |
| **Full Practice** | Realistic test simulation | "Give me 5 SAT reading questions like the real test" |
| **Explain** | Understanding concepts for the test | "Explain grammar rules tested on TOEFL" |

### 4. Start with what you need

**New to the test?** → Start with **Test Strategy**
**Have knowledge gaps?** → Choose **Concept Builder**
**Ready to practice?** → Pick **Full Practice**

## Features Unique to Test Prep

**Test-Format Practice** - Questions match actual test format and difficulty
**Score-Focused Feedback** - Tips on HOW to improve your score, not just explanations
**Strategy Coaching** - Learn time management and question prioritization
**Concept Gaps** - Identifies which skills you need to work on most
**Common Mistakes** - Learn why test-takers pick wrong answers
**Progress Tracking** - See accuracy by skill area over time

## Tips for Success

1. **Choose the right mode first** - "Test Strategy" teaches you the test format
2. **Build concepts before practicing** - Use "Concept Builder" to strengthen weak areas
3. **Practice realistically** - "Full Practice" simulates actual test conditions
4. **Upload photos** - Show the tutor real practice materials for feedback
5. **Track your weak areas** - Check the Progress tab to see which concepts need work
6. **Do timed practice** - Pressure test yourself to build speed and accuracy

## Full Documentation

For detailed information, see:
- `docs/TEST_PREP_GUIDE.md` - Complete guide to all features
- `TESTPREP_IMPLEMENTATION.md` - Technical details of the implementation

## How It Works (Behind the Scenes)

When you select a test prep subject:
- System automatically uses test-specific prompts
- Practice problems are generated in authentic test format
- Feedback includes test strategy tips, not just concepts
- Progress tracking focuses on test-relevant skills
- Web search is disabled (focuses on test knowledge, not external lookups)

## FAQ

**Q: Can I switch between test prep subjects?**
A: Yes! Use the Subject dropdown anytime to switch. Your progress for that subject is saved.

**Q: Do I need different model settings for test prep?**
A: No, the same Ollama model works fine. Test prep prompts are optimized automatically.

**Q: Can I use practice problems from real tests?**
A: Upload photos of real test prep materials and the tutor will analyze your approach!

**Q: How does scoring/grading work?**
A: Practice answers are graded based on test correctness AND test-taking strategy.

**Q: What if English isn't my first language using SAT?**
A: SAT is English-focused anyway. TOEFL is specifically designed for non-native speakers.

## What's Different from Regular Academic Tutoring

| Feature | Academic | Test Prep |
|---------|----------|-----------|
| Goal | Understand concepts | Maximize test score |
| Feedback | "Here's why..." | "Here's why... + Here's the test strategy" |
| Practice | Various problem types | Realistic test format |
| Grading | Conceptual correctness | Test score focused |
| Strategy | N/A | Time management, question prioritization |
| Common errors | Content gaps | Test-taking traps |

## To get started

```bash
streamlit run app.py
# Select SAT, TOEFL, or IELTS
# Choose your teaching mode
# Start learning!
```

---

**Need help?** See the detailed guide: `docs/TEST_PREP_GUIDE.md`
**For technical details?** See: `TESTPREP_IMPLEMENTATION.md`

