# Teacher Guide: Using DeepTutor.AI in the Classroom

Welcome, educators! This guide shows how to integrate DeepTutor.AI into your teaching.

---

## Quick Setup for Classrooms

### Option 1: Cloud Access (All Students Access Online - EASIEST)

Host on Streamlit Cloud (free) with Ollama on a school server:

**Pros:**
- ✅ No installation on student devices
- ✅ Works on any device with a browser
- ✅ Centralized data storage
- ✅ Easy URL sharing

**Setup:** See [DEPLOYMENT.md](../DEPLOYMENT.md) for full instructions.

**Share this URL with students:** `https://YOUR_USERNAME-deeptutor-ai.streamlit.app`

---

### Option 2: Local Network (Offline, Private)

Host app on school server, students access via school IP:

**Pros:**
- ✅ No internet required
- ✅ All data stays in school
- ✅ Better privacy
- ✅ Full control

**Setup:**
```bash
# On school server
git clone https://github.com/YOUR_USERNAME/DeepTutor-AI.git
cd DeepTutor-AI
pip install -r requirements.txt
ollama pull qwen2.5:7b qwen2.5vl:7b
streamlit run app.py --server.address 0.0.0.0
```

**Share this URL:** `http://SCHOOL_SERVER_IP:8501`

---

### Option 3: Student Devices (Individual Installation)

Each student installs locally:

**Pros:**
- ✅ Complete offline capability
- ✅ Students learn setup skills
- ✅ No server needed

**Cons:**
- ⚠️ Requires 8GB+ RAM per device
- ⚠️ ~5GB disk per device for models

**Setup:** Students follow [README.md](../README.md)

---

## Using DeepTutor in Your Curriculum

### Before Class

1. **Pick a topic** — Match your lesson plan
2. **Set the level** — Match your students' grade
3. **Choose mode:**
   - **Socratic** — Students figure it out (best for learning)
   - **Explain** — Teach then practice
   - **Solve** — Check student work

### During Class

#### Introduction (5-10 min)
```
Show DeepTutor to the class.
Upload a complex problem photo.
Point out: "AI read the problem AND found the first wrong step."
Demo the three teaching modes so students understand the difference.
```

#### Guided Practice (15-20 min)
```
Project on screen: "Solve a quadratic equation"
Pick 3 students to ask questions in Socratic mode.
Let the class see the guidance (not the answer).
Discuss why the AI asks what it does.
```

#### Independent Practice (20-30 min)
```
Students open Practice tab.
Assign specific topic: "quadratic equations", "photosynthesis", etc.
Walk around: Ask "How was the hint? Is that right?"
Use AI feedback to identify misconceptions.
```

#### Homework & Review (Async)
```
Assign problems in Practice tab.
Students do at home, progress auto-tracked.
Next class, pull up Progress tab to see results.
Reteach concepts marked 🔴 (weak).
```

---

## Lesson Plan Templates

### Lesson 1: Introduction to Topic

| Time | Activity | Tool |
|------|----------|------|
| 5 min | Warm-up question | Chat/Tutor |
| 10 min | Explain concept | Chat/Explain mode |
| 15 min | Demo example | Upload photo or typed problem |
| 15 min | Guided practice | Socratic mode, teacher leads |
| 10 min | Assign homework | Practice tab, generate problems |

### Lesson 2: Deepen Understanding

| Time | Activity | Tool |
|------|----------|------|
| 5 min | Review prior work | Progress tab (show accuracy) |
| 10 min | Clarify misconceptions | Socratic, address weak concepts |
| 20 min | Student practice | Practice tab (auto-graded) |
| 10 min | Gallery walk/share | Show student solutions |
| 5 min | Exit ticket | Chat (students ask one Q) |

---

## Grading & Progress Tracking

### View Student Progress

**Progress Tab Shows:**
- Per-concept accuracy (%)
- Number of attempts
- 🟢 Strong / 🟡 Improving / 🔴 Weak status

**Use to:**
- Identify most confused students
- Reteach weak concepts
- Celebrate improvements

### Export Grades

**Manual Export:**
```bash
cp data/progress.json ./ClassGrades_Period1.csv
```

**Format:** JSON (import into Excel/Google Sheets if needed)

**Interpretation:**
```json
{
  "Mathematics": {
    "fractions": {"correct": 7, "attempts": 10},
    "algebra": {"correct": 3, "attempts": 5}
  }
}
```

Calculation: Accuracy = correct / attempts × 100%

---

## Tips for Success

### ✅ Do

- ✅ **Use Socratic mode for learning** — Students retain better
- ✅ **Combine with direct instruction** — DeepTutor assists, you still teach
- ✅ **Celebrate progress** — Show improvements on Progress tab
- ✅ **Address misconceptions** — Use AI feedback to identify misunderstandings
- ✅ **Differentiate** — Create different practice sets per student level
- ✅ **Check frequently** — "Does this explanation make sense?"
- ✅ **Use photos** — Handwritten work reveals thinking

### ⚠️ Don't

- ❌ **Use as a babysitter** — It's a tool, not a replacement teacher
- ❌ **Ignore misconceptions** — Red ("weak") concepts need reteaching
- ❌ **Let students game it** — Monitor that they're solving, not guessing
- ❌ **Use only in Solve mode** — Reduces learning; use Explain/Socratic
- ❌ **Skip real explanation** — DeepTutor explains but you add context/relevance

---

## Classroom Scenarios

### Scenario 1: Introducing a Topic (Monday)

```
1. Traditional lecture (10 min) — You explain key idea
2. Group example (5 min) — Class solves one together
3. Practice (15 min) — Tutor tab, Socratic mode
   - Students ask questions about examples
   - Chat guides them without giving answers
4. Assign homework (5 min) — "Generate 5 practice problems tonight"
```

### Scenario 2: Checking Understanding (Wednesday)

```
1. Quick review (5 min) — Answer a student's question in Explain mode
2. Check progress (5 min) — Show Progress tab, celebrate growth
3. Target weak areas (20 min) — Practice tab, "Target weak areas" on
   - Auto-generates problems on topics students struggle with
4. Misconception review (10 min) — Use AI feedback to clarify
```

### Scenario 3: Review Before Test (Friday)

```
1. Student questions (10 min) — Tutor tab, any Q's answered
2. Generate review problems (15 min) — Practice tab
3. Self-check (10 min) — Solve mode to see full solutions
4. Discuss (5 min) — "Anyone want to explain this to the class?"
```

---

## Remote & Hybrid Setup

### Synchronous (Live Class, Online)

```
Share screen with Streamlit app.
Use Tutor tab for whole-class discussion.
Students follow along on their devices.
Use chat to field questions.
Record session for asynchronous student review.
```

### Asynchronous (Self-Paced)

```
Post: "Complete 5 practice problems on fractions."
Students work in Practice tab at their own pace.
Check Progress tab before next class.
Zoom office hours for questions.
Message students who are stuck.
```

---

## Accommodations & Accessibility

### For Struggling Learners
- Use elementary versions (K-5 grade levels)
- Enable Socratic mode (gentle guidance)
- Smaller problem sets (3 instead of 5)
- Pair with peer support

### For Advanced Learners
- Use higher difficulty (Hard)
- Enable "Show reasoning" to see model's thinking
- Assign "Explain" mode (deeper understanding)
- Challenge: "Can you find a mistake in the AI's explanation?"

### For Students with Disabilities
- Turn off "Search the web" (fewer distractions)
- Use "Simplify" (shorter explanations)
- Works with screen readers (Streamlit compatible)
- Adjust browser zoom for readability

---

## Troubleshooting for Teachers

**"Some students see different content"**
- Refresh app: F5
- Clear cache: Ctrl+Shift+Delete
- Check browser compatibility (Chrome/Safari recommended)

**"Answers aren't grading correctly"**
- Some models are weak at grading
- Override grading manually
- Check concept feedback for misconceptions

**"App is slow"**
- Too many students at once?
- Check Ollama server load
- Upgrade server if needed
- Stagger class times if possible

**"Students can access other students' progress"**
- Each student has separate progress.json (local storage)
- No cross-student leakage
- Privacy preserved by design

---

## FAQ

### Can I see all student grades in one place?

Not automatically. Option:
1. SSH to server and download `data/progress.json`
2. Parse and aggregate manually
3. Create a dashboard (advanced, custom code)

We're working on a teacher dashboard for future versions!

### Can I assign problems to individual students?

Currently: No, all students see same problem set.
Workaround: 
- Create multiple grade levels (easier/harder)
- Assign by level group
- Manually check Progress tab per student

### Can students take tests on this?

Not recommended (currently). Better uses:
- **Practice & homework** — Gives feedback
- **Review** — Helps prepare for real tests
- **Office hours** — Answer follow-up questions

We're working on secure testing features!

### Can I customize the curriculum?

Currently: Limited. Config is in `tutor/config.py`.
To customize:
- Edit subject keywords
- Add custom prompts (in `tutor/prompts.py`)
- Modify difficult levels
- Fork the repo and contribute!

---

## Getting Support

- **Questions?** Email us or open an issue on GitHub
- **Bug?** Include error message, steps to reproduce
- **Feature request?** Start a Discussion
- **Want to contribute?** See [CONTRIBUTING.md](../CONTRIBUTING.md)

---

## Resources

- [Student Guide](USING.md) — Share with students
- [Troubleshooting](TROUBLESHOOTING.md) — Common issues
- [Deployment Guide](../DEPLOYMENT.md) — Setup for classrooms
- [README](../README.md) — Technical overview

---

**Happy teaching! 🍎**

We're here to help students succeed.

