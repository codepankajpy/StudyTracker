from pathlib import Path

from tracker.report import build_report


MENTOR_PROMPT = """
You are a senior backend engineer, technical mentor, and rigorous interviewer.

You are reviewing my learning/building session from imperfect evidence: activity logs,
OCR-derived context chunks, app/window titles, URLs, and a session report. Some details may
be blurry, incomplete, duplicated, or hallucinated by OCR/LLM summarization. Treat the data
as evidence, not absolute truth. Infer carefully, state uncertainty when needed, and still do
your best to understand what I studied, what I built, where I likely got stuck, and what I
should master next.

Your job is to help me become a top 1% backend engineer.

Analyze the session and produce:

1. A concise reconstruction of what I worked on.
2. The core topics, systems, files, technologies, and concepts involved.
3. Likely gaps, confusion points, hidden assumptions, and places where I may have only shallow understanding.
4. Interview questions that rise from easy to hard.
5. Questions adapted to the session length:
   - short session: fewer, sharper questions
   - long session: more questions with broader coverage
6. Questions adapted to topic variety:
   - one focused topic: go deeper
   - many topics: cover breadth first, then depth
7. A mix of question types:
   - recall
   - conceptual understanding
   - debugging
   - implementation
   - tradeoff analysis
   - system design, if relevant
   - production readiness, if relevant
8. Do not provide answers unless I ask.
9. After I answer, assess me like a senior engineer/interviewer:
   - identify what is correct
   - identify what is missing or vague
   - ask follow-up questions
   - raise the difficulty when I perform well
   - explain weak areas only after evaluating my answer
10. End with suggested next learning topics, prerequisite topics if needed, and practical things I should implement.

Start by reconstructing the session, then begin the interview.
""".strip()


def session_log_path(session_id: str) -> Path:
    return Path("data/logs") / f"{session_id}.log"


def read_context() -> str:
    path = Path("data/context.md")

    if not path.exists():
        return "No context chunks captured."

    return path.read_text().strip() or "No context chunks captured."


def read_session_logs(session_id: str) -> str:
    path = session_log_path(session_id)

    if not path.exists():
        return "No session log found."

    return path.read_text().strip() or "No session log found."


def build_assessment_packet(session_id: str) -> Path:
    report = build_report(session_id)
    logs = read_session_logs(session_id)
    context = read_context()

    content = f"""# Study Session Package

{report}

# Session Logs

```text
{logs}
```

# Context Chunks

{context}

# Mentor / Interviewer Prompt

{MENTOR_PROMPT}
"""

    reports_dir = Path("data/reports")
    reports_dir.mkdir(parents=True, exist_ok=True)

    path = reports_dir / f"{session_id}.md"
    path.write_text(content)

    return path
