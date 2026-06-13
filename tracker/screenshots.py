import subprocess
from pathlib import Path
from datetime import datetime


SCREENSHOT_DIR = Path("screenshots")


def capture(session_id: str) -> str:
    session_dir = SCREENSHOT_DIR / session_id
    session_dir.mkdir(parents=True, exist_ok=True)

    filename = datetime.now().strftime("%Y%m%d_%H%M%S.png")

    path = session_dir / filename

    subprocess.run(
        ["screencapture", "-x", str(path)],
        check=True
    )

    return str(path)
