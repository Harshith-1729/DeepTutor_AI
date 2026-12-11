# Maths & Science Tutor

An AI tutor for school and college mathematics and science. It runs entirely on a
local model via [Ollama](https://ollama.com) and looks things up on the web, so there
is no API key and no per-token cost. It teaches, resolves doubts, reads photographed
homework, and sets graded practice.

## Running It

Open two terminal windows.

### Terminal 1

```bash
git clone https://github.com/YOUR_USERNAME/DeepTutor_AI.git
cd DeepTutor_AI
python -m venv .venv
```

Activate the environment:

**macOS/Linux:**

```bash
source .venv/bin/activate
```

**Windows:**

```powershell
.venv\Scripts\Activate.ps1
```

Install dependencies and download the Ollama models:

```bash
pip install -r requirements.txt
ollama pull qwen2.5:7b
ollama pull qwen2.5vl:7b  # Optional: for photo uploads
```

Start Ollama:

```bash
ollama serve
```

Alternatively, start Ollama using the desktop application.

### Terminal 2

**macOS/Linux:**

```bash
cd /path/to/DeepTutor_AI
source .venv/bin/activate
streamlit run app.py
```

**Windows:**

```powershell
cd C:\path\to\DeepTutor_AI
.venv\Scripts\Activate.ps1
streamlit run app.py
```

Open `http://localhost:8501` in your browser.
| Variable | Default | Purpose |
| --- | --- | --- |
| `TUTOR_MODEL` | `qwen2.5:7b` | Main chat and practice model. Must support tool calling. |
| `TUTOR_VISION_MODEL` | `qwen2.5vl:7b` | Used only when a photo is attached. |
| `TUTOR_NUM_CTX` | `16384` | Context window. Lower it if you are short on RAM. |
| `OLLAMA_HOST` | `http://127.0.0.1:11434` | Where the Ollama server is listening. |
| `OLLAMA_TOKEN` | empty | Optional bearer token for an authenticated Ollama reverse proxy. |
| `DATABASE_URL` | `sqlite:///data/app.db` | SQLAlchemy database URL. Use PostgreSQL in hosted deployments. |

Accounts, conversations, and progress are isolated per signed-in user. For local
development, SQLite is used automatically. For production set `DATABASE_URL` to a
PostgreSQL URL such as `postgresql://user:password@host:5432/deeptutor`.

A bigger model is a straight quality upgrade if you have the RAM — try
`TUTOR_MODEL=qwen2.5:14b`. Any model without tool-calling support still works, but
loses the Python and web-search tools.

## What it does

**Tutor tab** — a chat with three teaching modes, chosen in the sidebar:

| Mode | Behaviour |
| --- | --- |
| Socratic | Guides with one question at a time; gives the answer only when asked outright or after two genuine attempts |
| Explain | Teaches the concept first, then applies it to the student's problem |
| Solve | A full worked solution with every step justified |

Attach a photo of a textbook page or handwritten working and the tutor reads it,
states the problem as it sees it, and names the first line that goes wrong rather
than restarting with its own solution.

**Conversation sessions.** The sidebar lets you create, rename, switch and delete
saved chat sessions. Each session keeps its own chat history and is persisted to
`data/sessions.json`.

**Web search.** A 7B model's recall of specific facts is far weaker than its
reasoning, so the tutor looks things up instead of trusting memory. `search_web`
queries DuckDuckGo (via `ddgs` — no API key, no account) and `fetch_page` reads a
result in full. The prompt requires a search before stating a physical constant, a
tabulated value, the precise statement of a named law, a syllabus-specific
convention, or anything the student attributes to their textbook. Toggle it off in
the sidebar to run fully offline.

**Reliable maths.** The model does not do arithmetic from memory. A `run_python`
tool executes SymPy/NumPy snippets, and the prompt requires a call before any
decimal approximation, final answer, symbolic manipulation, or check of a student's
result. Tool calls appear in the UI as collapsible panels showing the code and its
output.

**Practice tab** — generates problems on a topic at the chosen level, grades free-text
answers, and explains what went wrong. Grading accepts any mathematically equivalent
form: a local SymPy equivalence check runs first and its verdict is given to the
grader as evidence, not as the final word.

**Progress tab** — per-concept accuracy. A concept is marked weak below 60% accuracy
over at least two attempts, and "Target weak areas" biases new problem sets toward
those concepts.

## Layout

```
app.py              Streamlit UI: chat, practice, progress
tutor/
  client.py         Streaming chat loop against Ollama, with tool execution
  search.py         Web tools: DuckDuckGo search and plain-text page fetch
  prompts.py        System prompts (stable teaching core + per-session block)
  textfmt.py        LaTeX display fixes: delimiters, and JSON escape repair
  sandbox.py        Python tool: static checks, subprocess execution, equivalence
  _runner.py        Subprocess entry point for the sandbox
  practice.py       Problem generation and grading via structured outputs
  progress.py       Per-concept mastery tracking (data/progress.json)
  sessions.py       Conversation session persistence (data/sessions.json)
  config.py         Model, curriculum and limits
```

## Implementation notes

- **Cost**: none. Inference is local; the only network traffic is the search tool
  going out to DuckDuckGo and whatever page it fetches.
- **Capability probing**: local models vary in what they support. The client sends
  tools and thinking by default, and if the server rejects either, it disables that
  feature once and retries rather than failing every turn.
- **Structured outputs**: problem generation and grading pass a JSON Schema in
  Ollama's `format` parameter, which constrains decoding, so the app never parses
  JSON out of prose. A small model can still produce schema-valid nonsense, so the
  Pydantic validation error is surfaced to the student as "try again".
- **LaTeX** needs two repairs, both in `textfmt.py`. `normalize_latex` rewrites
  `\(...\)` and `\[...\]` as `$...$` and `$$...$$`, which is what Streamlit renders,
  leaving fenced and inline code untouched. `repair_latex_escapes` undoes JSON
  escape damage in structured output: a model writing `\text{kg}` into a JSON string
  should emit `\\text`, and when it does not, the parser turns `\t` into a tab and
  the command is lost. The same collision hits `\frac`, `\begin`, `\right` and
  `\boxed`. `\n` is deliberately left alone — a real newline followed by letters is
  far more common in prose than `\neq`.
- **Vision** is a separate model, since most small text models ignore images
  entirely. Photo uploads are blocked with a clear message if it is not installed.
- **Quality**: a 7B model is meaningfully weaker at multi-step reasoning than a
  frontier model. The Python tool and web search offset a lot of it — arithmetic and
  looked-up facts are as reliable as the tools — but expect weaker explanations on
  hard problems, and a larger local model if you have the RAM.

## Safety notes

`run_python` executes model-authored code. Before it runs, an AST scan rejects
imports outside a maths/data allowlist, the builtins `open`/`exec`/`eval`/`__import__`
and friends, and dunder attribute access; execution happens in a separate interpreter
with a 20-second timeout and truncated output.

This is a guard rail for a study tool you run yourself, **not a security boundary** —
it is a denylist on top of a normal interpreter, not a sandbox. Do not expose this
app to untrusted users without moving execution into a container or a proper sandbox
with no filesystem or network access.

Progress data is stored unencrypted at `data/progress.json`.
