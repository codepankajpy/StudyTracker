import time

from tracker.activity import (
    get_active_app,
    get_window_title
)

from tracker.browser import (
    get_current_url
)

from tracker.screenshots import (
    capture
)

from tracker.database import (
    insert_event
)

from tracker.analyzer import (
    BATCH_SIZE,
    analyze_screenshot_batch,
    screenshot_paths
)


CAPTURE_INTERVAL_SECONDS = 15


def tracking_loop(session_id: str):

    last_app = None
    last_title = None
    last_url = None

    while True:

        try:

            app = get_active_app()

            title = get_window_title()

            url = get_current_url(app)

            changed = (
                app != last_app
                or title != last_title
                or url != last_url
            )

            screenshot = capture(
                session_id
            )

            insert_event(
                session_id=session_id,
                app_name=app,
                window_title=title,
                browser_url=url,
                screenshot_path=screenshot
            )

            status = "changed" if changed else "same"

            print(
                f"[{session_id}] TRACKED | {status} | {app} | {title}",
                flush=True
            )

            if changed:
                print(
                    f"[{session_id}] STATE | app/title/url changed",
                    flush=True
                )

                last_app = app
                last_title = title
                last_url = url

            pending = len(screenshot_paths(f"screenshots/{session_id}"))

            if pending >= BATCH_SIZE:
                print(
                    f"[{session_id}] ANALYZING | sending {pending} screenshots to Shortcut",
                    flush=True
                )

            processed = analyze_screenshot_batch(session_id)

            if processed:
                print(
                    f"[{session_id}] ANALYZED | {processed} screenshots compressed into context.md",
                    flush=True
                )
            else:
                print(
                    f"[{session_id}] WAITING | AI analysis runs every {BATCH_SIZE} screenshots",
                    flush=True
                )

        except Exception as e:

            print(
                f"[{session_id}] ERROR | {e}",
                flush=True
            )

        time.sleep(CAPTURE_INTERVAL_SECONDS)
