from collections import Counter
from pathlib import Path

from tracker.analyzer import BATCH_SIZE
from tracker.database import get_db

RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"
GREEN = "\033[32m"
BLUE = "\033[34m"
CYAN = "\033[36m"
YELLOW = "\033[33m"


def color(text: str, code: str) -> str:
    return f"{code}{text}{RESET}"


def session_data(session_id):
    conn = get_db()

    session = conn.execute(
        """
        SELECT *
        FROM sessions
        WHERE id = ?
        """,
        (session_id,)
    ).fetchone()

    events = conn.execute(
        """
        SELECT *
        FROM events
        WHERE session_id = ?
        ORDER BY timestamp
        """,
        (session_id,)
    ).fetchall()

    conn.close()

    return session, events


def build_report(session_id) -> str:

    session, events = session_data(session_id)

    if not session:
        return "No session found."

    apps = Counter()

    urls = set()

    lines = []

    lines.append("# Session Report")

    lines.append("")
    lines.append(f"Session: {session['name']}")
    lines.append(f"Session ID: {session['id']}")
    lines.append(f"Started: {session['started_at']}")
    lines.append(f"Ended: {session['ended_at'] or 'Still running'}")

    lines.append("")
    lines.append("## Timeline")

    for row in events:

        apps[row["app_name"]] += 1

        if row["browser_url"]:
            urls.add(row["browser_url"])

        lines.append(
            f"{row['timestamp']} | "
            f"{row['app_name']} | "
            f"{row['window_title']}"
        )

    lines.append("")
    lines.append("## Apps Used")

    for app, count in apps.items():
        lines.append(f"- {app}: {count}")

    lines.append("")
    lines.append("## Visited URLs")

    for url in sorted(urls):
        lines.append(f"- {url}")

    lines.append("")
    lines.append(f"Events: {len(events)}")

    return "\n".join(lines)


def context_chunk_count(session_id: str) -> int:
    path = Path("data/context.md")

    if not path.exists():
        return 0

    return path.read_text().count(f"Session: {session_id}")


def pending_screenshot_count(session_id: str) -> int:
    folder = Path("screenshots") / session_id

    if not folder.exists():
        return 0

    return len(list(folder.glob("*.png")))


def generate_report(session_id):
    session, events = session_data(session_id)

    if not session:
        print(color("No session found.", YELLOW))
        return

    apps = Counter()
    urls = set()

    for row in events:
        apps[row["app_name"]] += 1

        if row["browser_url"]:
            urls.add(row["browser_url"])

    print()
    print(color("Study Session Report", BOLD + CYAN))
    print(color("-" * 72, BLUE))
    rows = [
        ("Session", session["name"]),
        ("ID", session["id"]),
        ("Started", session["started_at"]),
        ("Ended", session["ended_at"] or "Still running"),
        ("Events", len(events)),
        ("Context chunks", context_chunk_count(session_id)),
        ("Pending screenshots", f"{pending_screenshot_count(session_id)} / {BATCH_SIZE}"),
    ]

    for label, value in rows:
        print(f"{color(label + ':', GREEN)} {value}")

    print()
    print(color("Apps Used", BOLD + CYAN))
    print(color("-" * 72, BLUE))

    if apps:
        for app, count in apps.most_common():
            print(f"{app:<28} {count}")
    else:
        print(color("No app activity recorded yet.", DIM))

    print()
    print(color("Recent Timeline", BOLD + CYAN))
    print(color("-" * 72, BLUE))

    recent_events = events[-12:]

    if recent_events:
        for row in recent_events:
            title = row["window_title"] or ""
            if len(title) > 44:
                title = title[:41] + "..."

            print(
                f"{row['timestamp']:<27} "
                f"{(row['app_name'] or ''):<16} "
                f"{title}"
            )
    else:
        print(color("No timeline entries yet.", DIM))

    print()
    print(color("Visited URLs", BOLD + CYAN))
    print(color("-" * 72, BLUE))

    if urls:
        for url in sorted(urls):
            print(url)
    else:
        print(color("No browser URLs recorded yet.", DIM))

    print()
