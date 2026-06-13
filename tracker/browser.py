import subprocess


def _run(script: str) -> str | None:
    result = subprocess.run(
        ["osascript", "-e", script],
        capture_output=True,
        text=True
    )

    output = result.stdout.strip()

    return output if output else None


def safari_url() -> str | None:
    script = """
    tell application "Safari"
        if exists front window then
            return URL of current tab of front window
        end if
    end tell
    """

    return _run(script)


def brave_url() -> str | None:
    script = """
    tell application "Brave Browser"
        if exists front window then
            return URL of active tab of front window
        end if
    end tell
    """

    return _run(script)


def get_current_url(app_name: str) -> str | None:
    if app_name == "Safari":
        return safari_url()

    if app_name == "Brave Browser":
        return brave_url()

    return None