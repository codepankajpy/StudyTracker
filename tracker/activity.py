import subprocess


def run_applescript(script: str) -> str:
    result = subprocess.run(
        ["osascript", "-e", script],
        capture_output=True,
        text=True
    )

    return result.stdout.strip()


def get_active_app() -> str:
    script = """
    tell application "System Events"
        name of first application process whose frontmost is true
    end tell
    """

    return run_applescript(script)


def get_window_title() -> str:
    script = """
    tell application "System Events"
        tell (first application process whose frontmost is true)
            try
                name of front window
            end try
        end tell
    end tell
    """

    return run_applescript(script)