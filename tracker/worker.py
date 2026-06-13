import sys

from tracker.session import (
    tracking_loop
)

session_id = sys.argv[1]

tracking_loop(session_id)