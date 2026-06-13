import argparse
import json
import os
import signal
import subprocess
import time
from datetime import datetime
from pathlib import Path

from tracker.analyzer import BATCH_SIZE, analyze_screenshot_batch
from tracker.assessment import MENTOR_PROMPT, build_assessment_packet
from tracker.database import create_session, end_session, get_latest_session, init_db
from tracker.report import generate_report
from tracker.session import CAPTURE_INTERVAL_SECONDS


DATA_DIR = Path("data")
ACTIVE_FILE = DATA_DIR / "active_session.json"

RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"
GREEN = "\033[32m"
YELLOW = "\033[33m"
BLUE = "\033[34m"
CYAN = "\033[36m"
RED = "\033[31m"


def line(text: str = ""):
    print(text)


def color(text: str, code: str) -> str:
    return f"{code}{text}{RESET}"


def panel(title: str, rows: list[str]):
    width = 72
    border = color("+" + "-" * (width - 2) + "+", BLUE)
    line()
    line(border)
    line(color(f"| {title.ljust(width - 4)} |", BOLD + CYAN))
    line(border)

    for row in rows:
        line(f"  {row}")

    line(border)


def copy_to_clipboard(text: str) -> bool:
    try:
        subprocess.run(
            ["pbcopy"],
            input=text,
            text=True,
            check=True
        )
        return True
    except (FileNotFoundError, subprocess.CalledProcessError):
        return False


def active_session() -> dict | None:
    if not ACTIVE_FILE.exists():
        return None

    return json.loads(ACTIVE_FILE.read_text())


def start(name: str | None = None):
    DATA_DIR.mkdir(exist_ok=True)
    (DATA_DIR / "logs").mkdir(exist_ok=True)
    init_db()

    if ACTIVE_FILE.exists():
        panel("Study Tracker", [color("Session already running. Use `stop` first.", YELLOW)])
        return

    session_name = name or datetime.now().strftime("Study Session %Y-%m-%d %H:%M")
    session_id = create_session(session_name)
    log_path = DATA_DIR / "logs" / f"{session_id}.log"

    with open(log_path, "a") as log_file:
        process = subprocess.Popen(
            [
                os.sys.executable,
                "-m",
                "tracker.worker",
                session_id
            ],
            stdout=log_file,
            stderr=log_file,
            start_new_session=True
        )

    ACTIVE_FILE.write_text(
        json.dumps(
            {
                "session_id": session_id,
                "pid": process.pid,
                "name": session_name,
                "log_path": str(log_path)
            },
            indent=2
        )
    )

    panel(
        "Study Tracker Started",
        [
            f"{color('Session', GREEN)}: {session_name}",
            f"{color('ID', GREEN)}: {session_id}",
            f"{color('Mode', GREEN)}: silent screenshot capture every {CAPTURE_INTERVAL_SECONDS} seconds",
            f"{color('AI', GREEN)}: every {BATCH_SIZE} screenshots -> data/context.md"
        ]
    )


def stop():
    data = active_session()

    if not data:
        panel("Study Tracker", [color("No active session.", YELLOW)])
        return

    session_id = data["session_id"]
    pid = data["pid"]

    try:
        os.kill(pid, signal.SIGTERM)
    except ProcessLookupError:
        pass

    time.sleep(0.5)

    analyzed = 0

    try:
        analyzed = analyze_screenshot_batch(session_id, force=True)
    except Exception as exc:
        line()
        line(color(f"Final screenshot analysis failed: {exc}", RED))

    end_session(session_id)
    ACTIVE_FILE.unlink(missing_ok=True)

    packet_path = build_assessment_packet(session_id)
    copied = copy_to_clipboard(MENTOR_PROMPT)

    rows = [
        f"{color('Session', GREEN)}: {data.get('name', session_id)}",
        f"{color('Package', GREEN)}: {packet_path}",
        (
            f"{color('Final AI pass', GREEN)}: compressed {analyzed} leftover screenshots"
            if analyzed
            else f"{color('Final AI pass', DIM)}: no leftover screenshots"
        ),
        (
            f"{color('Clipboard', GREEN)}: mentor prompt copied"
            if copied
            else f"{color('Clipboard', YELLOW)}: could not copy prompt"
        )
    ]

    panel("Study Tracker Stopped", rows)


def report():
    data = active_session()

    if data:
        session_id = data["session_id"]
    else:
        latest = get_latest_session()

        if not latest:
            panel("Study Tracker", [color("No sessions found.", YELLOW)])
            return

        session_id = latest["id"]

    generate_report(session_id)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Passive study tracker"
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    start_parser = subparsers.add_parser("start", help="Start a study session")
    start_parser.add_argument("name", nargs="?", help="Optional session name")

    subparsers.add_parser("stop", help="Stop the active study session")
    subparsers.add_parser("report", help="Show the active or latest session report")

    return parser.parse_args()


def main():
    args = parse_args()

    if args.command == "start":
        start(args.name)
    elif args.command == "stop":
        stop()
    elif args.command == "report":
        report()


if __name__ == "__main__":
    main()
