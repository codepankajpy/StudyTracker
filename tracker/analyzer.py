import subprocess
from pathlib import Path
from datetime import datetime


SHORTCUT_NAME = "Study Screenshot Analyzer"
CONTEXT_PATH = Path("data/context.md")
BATCH_SIZE = 10


def analyze_folder(folder: str) -> str:

    result = subprocess.run(
        [
            "shortcuts",
            "run",
            SHORTCUT_NAME,
            "--input-path",
            folder
        ],
        capture_output=True,
        text=True
    )

    if result.returncode != 0:
        raise RuntimeError(result.stderr)

    return result.stdout.strip()


def append_context(session_id: str, text: str):

    Path("data").mkdir(exist_ok=True)

    with open(CONTEXT_PATH, "a") as f:
        f.write("\n\n---\n")
        f.write(f"Session: {session_id}\n")
        f.write(f"Captured: {datetime.now().isoformat(timespec='seconds')}\n\n")
        f.write(text)
        f.write("\n")


def screenshot_paths(folder: str) -> list[Path]:
    path = Path(folder)

    if not path.exists():
        return []

    return sorted(path.glob("*.png"))


def delete_screenshots(paths: list[Path]):
    for path in paths:
        try:
            path.unlink()
        except FileNotFoundError:
            pass


def analyze_screenshot_batch(session_id: str, force: bool = False) -> int:
    folder = Path("screenshots") / session_id
    paths = screenshot_paths(str(folder))

    if not paths:
        return 0

    if len(paths) < BATCH_SIZE and not force:
        return 0

    result = analyze_folder(str(folder))

    if result:
        append_context(session_id, result)

    delete_screenshots(paths)

    return len(paths)
