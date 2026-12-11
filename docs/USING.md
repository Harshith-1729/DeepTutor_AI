# How to Use DeepTutor.AI

Welcome! This guide walks you through all features of DeepTutor.AI.

---

## Getting Started (First Time)

### 1. Open the App
- **Local:** http://localhost:8501
- **Cloud:** https://YOUR_USERNAME-deeptutor-ai.streamlit.app

### 2. Configure Your Session (Sidebar)

**Select your grade level:**
- Grade K-1, 2-3, 4-5 (elementary)
- Grade 6-8, 9-10, 11-12 (middle/high school)
- Undergraduate year 1-2, 3+ (college)

**Pick a subject:**
- Mathematics
- Reading & Language Arts
- Science
- Social Studies
- Physics, Chemistry, Biology, Computer Science

**Choose teaching mode:**
- 🤔 **Socratic** — I ask guiding questions (you figure it out)
- 📖 **Explain** — I teach the concept first, then we solve together
- ✍️ **Solve** — I show complete step-by-step solutions

**Optional: Toggle features**
- ✅ **Search the web** — I look up facts (slower, more accurate)
- ✅ **Show reasoning** — See my thinking process

---

## The Tutor Tab (Main Chat)

### Ask Questions
Type any question about your topic:
- "How do I solve quadratic equations?"
- "What's photosynthesis?"
- "Why does adding water to acid make heat?"
- "Can you explain fractions?"

💡 **Tip:** Be specific. Instead of "help me with math," say "I don't understand how to simplify $\frac{12}{18}$"

### Upload Photos
Click **📷 Attach a photo of a problem or your working**

You can upload:
- 📷 Photos of textbook problems
- 📝 Handwritten solutions
- 📊 Diagrams or graphs
- 📄 Screenshots

I'll:
1. Tell you what I see
2. Point out where it goes wrong (if applicable)
3. Guide you to fix it

**Supported formats:** PNG, JPG, GIF, WebP (max 50MB)

### Features Explained

**Web Search:** When enabled, I:
- Look up constants, formulas, definitions
- Use DuckDuckGo (no account needed)
- Cite sources for facts
- Work fully offline if disabled

**Reliable Math:** I use Python + SymPy to:
- Solve equations exactly
- Simplify expressions
- Check your answers
- You see the code and results

**Response Types:**
- 📚 **Text explanations** — Written step-by-step
- 🧮 **Calculations** — Show math work with code
- 💭 **Reasoning** (if "Show reasoning" is on) — Expanded thinking

---

## The Practice Tab

### Generate Custom Problems

**1. Enter a topic**
Examples:
- Math: "multiplication", "fractions", "area of shapes"
- Science: "photosynthesis", "weather", "planets"
- Reading: "phonics", "rhyming words", "story comprehension"

**2. Adjust settings**
- **How many:** 1-10 problems (default: 5)
- **Difficulty:** Easy, Medium, Hard, Mixed (default: Mixed)
- **Target weak areas:** Focuses on concepts you get wrong frequently

**3. Click "✨ Generate problems"**

### Solving Problems

Each problem shows:
- **Question** — The problem to solve
- **Hint** (click to reveal) — First step without the answer
- **Your answer** — Type your solution
- **Check** — Submit for grading
- **Solution** (click if you want) — Full worked solution

### Getting Feedback

**If correct:** ✅ Green message explaining what you did right

**If incorrect:** ❌ Red message showing:
- What went wrong
- Why it's wrong
- The sticking point (misconception)

**Always:** You can see the full solution if you click "Solution"

---

## The Progress Tab

### Track Your Learning

See accuracy for each concept in your subject:

| Concept | Accuracy | Status |
|---------|----------|--------|
| Addition | 90% | 🟢 Strong |
| Fractions | 50% | 🔴 Weak (needs work) |
| Multiplication | 70% | 🟡 Improving |

**Status meanings:**
- 🟢 **Strong** — 80%+ correct
- 🟡 **Improving** — 60-80% correct
- 🔴 **Weak** — Below 60%
- ⚪ **Not tried yet** — Less than 2 attempts

### Use Progress to Learn

1. **Find weak areas** — Concepts marked 🔴
2. **Generate problems** — In Practice tab, enable "Target weak areas"
3. **Practice & improve** — Do problems on weak concepts
4. **Watch progress grow** — Check Progress tab again

### Reset Progress

Click **🔄 Reset progress** to start tracking over.
(This erases all recorded scores for this subject)

---

## Tips & Tricks

### For Faster, Better Help

✅ **Be specific**
- ❌ "I don't understand algebra"
- ✅ "How do I solve $x + 5 = 12$?"

✅ **Show your work**
- ❌ "Is my answer right?"
- ✅ "I did 20 ÷ 4 = 6. Is that correct?"

✅ **Use Socratic mode to learn**
- Socratic = I ask questions (makes you think)
- Solve = I give the answer (use to check work)

### Turn Off Features If Stuck

Sometimes simpler is better:
- Turn off "Search the web" if it's slow
- Turn off "Show reasoning" if it's confusing
- Use Solve mode if Socratic is frustrating

### Mobile vs Desktop

- **Desktop:** Best experience (bigger screen)
- **Tablet:** Works well
- **Phone:** Buttons are small, but functional

---

## What DeepTutor Can & Can't Do

### ✅ Great At
- Step-by-step guidance
- Checking your work
- Explaining concepts
- Simple to medium problems
- Practice with feedback
- Reading help

### ⚠️ So-So At
- Very hard/advanced problems (small models struggle)
- Long essays (better for structured answers)
- Image questions (depends on photo quality)

### ❌ Can't Do
- Grade essays or open-ended writing
- Access the internet (unless "Search web" is on)
- Remember previous conversations (fresh start each session)
- Provide therapy or medical advice

---

## Keyboard Shortcuts

- **Send message:** Enter (or Cmd+Enter on Mac)
- **Refresh page:** F5 or Cmd+R
- **Clear chat:** Click 🔄 New conversation button

---

## Data & Privacy

✅ **Your data is safe:**
- All progress stored locally (on your device)
- Not uploaded to cloud servers
- Not shared with anyone
- No ads or tracking
- Encrypted when you close the app

✅ **Photo analysis:**
- Photos not saved
- Not used to train models
- Analyzed locally, then deleted

---

## Troubleshooting

**App won't start?** See [TROUBLESHOOTING.md](../docs/TROUBLESHOOTING.md)

**Can't upload photos?** Need to install vision model:
```bash
ollama pull qwen2.5vl:7b
```

**Chat not responding?** Refresh the browser or restart the app

---

## Next Steps

- 📚 **For Teachers:** See [TEACHER_GUIDE.md](TEACHER_GUIDE.md)
- 🔧 **For Developers:** See [CONTRIBUTING.md](../CONTRIBUTING.md)
- 📖 **For Deployment:** See [DEPLOYMENT.md](../DEPLOYMENT.md)

---

**Happy learning! 🚀**

Questions? Open an issue on GitHub or ask in Discussions.

