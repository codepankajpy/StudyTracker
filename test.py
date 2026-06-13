from tracker.database import (
    init_db,
    create_session,
    insert_event,
    end_session
)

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

init_db()

session_id = create_session("test v1")

app = get_active_app()
title = get_window_title()
url = get_current_url(app)

screenshot = capture(session_id)

insert_event(
    session_id,
    app,
    title,
    url,
    screenshot
)

end_session(session_id)

print("Session:", session_id)
print("App:", app)
print("Title:", title)
print("URL:", url)
print("Screenshot:", screenshot)
print("Done")