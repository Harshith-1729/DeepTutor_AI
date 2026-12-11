# Contributing to DeepTutor.AI

Thank you for helping make DeepTutor.AI better! ❤️

## Getting Started

### 1. Fork & Clone

```bash
# Fork the repo on GitHub
# Then clone your fork
git clone https://github.com/YOUR_USERNAME/DeepTutor-AI.git
cd DeepTutor-AI
```

### 2. Set Up Development Environment

```bash
# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Install dev tools
pip install black flake8 pytest

# Start Ollama (in another terminal)
ollama serve
```

### 3. Create Feature Branch

```bash
git checkout -b feature/my-great-feature
# or
git checkout -b fix/bug-name
```

### 4. Make Changes & Test

```bash
# Test locally
python -m streamlit run app.py

# Format code
black .

# Lint
flake8 tutor/ app.py
```

### 5. Commit & Push

```bash
git add .
git commit -m "Add/fix: Clear description of changes"
git push origin feature/my-great-feature
```

### 6. Open Pull Request

1. Go to GitHub repo
2. Click "Compare & pull request"
3. Write clear description of changes
4. Submit!

---

## Code Style

- **Format:** Use `black` (auto-format all Python)
- **Lint:** Follow `flake8` (no unused imports, etc.)
- **Docstrings:** Add to all functions/classes
- **Comments:** Explain *why*, not *what*
- **Type hints:** Use Python 3.10+ type annotations

Example:
```python
def validate_topic_for_subject(subject: str, topic: str) -> tuple[bool, str]:
    """Check if a topic is within the subject area.
    
    Returns (is_valid, warning_message).
    """
    # ... implementation
```

---

## Testing

```bash
# Run tests
python -m pytest tests/

# Test specific file
python -m pytest tests/test_practice.py
```

---

## Areas to Contribute

### 🐛 Bug Fixes
- Found a bug? Open an issue with:
  - Steps to reproduce
  - Expected vs. actual behavior
  - Screenshots/logs if helpful

### 💡 Features
- Feature ideas? Start a **Discussion** first
- Get feedback before implementing
- Ensure it aligns with project goals

### 📚 Documentation
- Improve README.md, DEPLOYMENT.md, guides
- Fix typos or unclear explanations
- Add examples

### 🌍 Translations
- Translate teaching prompts to other languages
- Help teachers worldwide use DeepTutor

### 🔧 Performance
- Profile and optimize slow paths
- Reduce memory usage
- Speed up model inference

### ⭐ Spread the Word
- Star the repo
- Share with teachers/students
- Write blog posts or reviews

---

## Pull Request Guidelines

### Before Submitting

- [ ] Code follows style guide (run `black .`)
- [ ] No linting errors (run `flake8`)
- [ ] Changes tested locally
- [ ] Docstrings added/updated
- [ ] No breaking changes (or clearly documented)
- [ ] .gitignore prevents secrets in commits

### PR Title Format

```
[type]: Short description

Examples:
- feat: Add support for primary school levels
- fix: Correct sandbox module imports
- docs: Update deployment guide for Railway
- refactor: Simplify practice problem validation
```

### PR Description

```markdown
## What does this do?
Brief explanation of changes.

## Why is it needed?
Problem statement or feature request link.

## Testing
How to test the changes locally.

## Screenshots (if applicable)
UI changes, new features, etc.

## Related Issues
Closes #123
```

---

## Communication

- **Issues:** Bug reports, feature requests
- **Discussions:** Ask questions, share ideas
- **Email:** Include GitHub in your profile bio

Be respectful, inclusive, and assume good intent. 🤝

---

## Licensing

By contributing, you agree that your contribution may be included in this project and
distributed under the project's license. Copyright in the overall project remains with
Harisri unless explicitly agreed otherwise in writing.

---

## Credits

Thanks for contributing! We'll add you to the project README and recognize your work.

**Happy coding!** 🚀

