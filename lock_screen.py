"""
lock_screen.py
----------------
Entry point for the desktop side of the Genomic USB Lock Screen. This
is what the Gmail desktop shortcut actually launches.

It shows a full-screen authentication gate and listens on a local
socket (see ipc_server.py) for a USB helper program to connect and
report its DNA verification progress/result. On success it opens
Gmail in the default browser and closes itself.

This does NOT touch Windows security or Gmail's own authentication —
it only decides whether to hand the user the Gmail link.
"""

import queue
import tkinter as tk
import webbrowser

from ipc_server import IPCServer
from ui import LockScreenUI

GMAIL_URL = "https://mail.google.com"
POLL_MS = 60


class LockScreenApp:
    def __init__(self, root):
        self.root = root
        self.ui = LockScreenUI(root)
        self.server = IPCServer()
        self.server.start()
        self._unlocking = False
        self.root.after(POLL_MS, self._poll_events)

    def _poll_events(self):
        try:
            while True:
                event = self.server.event_queue.get_nowait()
                self._handle_event(event)
        except queue.Empty:
            pass
        if not self._unlocking:
            self.root.after(POLL_MS, self._poll_events)

    def _handle_event(self, event):
        etype = event.get("type")

        if etype == "usb_connected":
            self.ui.set_usb_connected(True)
            self.ui.set_status("DNA key detected — authenticating...")

        elif etype == "usb_disconnected":
            self.ui.set_usb_connected(False)

        elif etype == "progress":
            count = event.get("count", 0)
            tape = event.get("tape", "")
            elapsed = event.get("elapsed")
            time_limit = event.get("time_limit")
            self.ui.set_status("Authenticating...")
            self.ui.set_progress(count, tape, elapsed, time_limit)

        elif etype == "result":
            if event.get("success"):
                self._unlocking = True
                self.ui.show_success(event.get("message", ""), self._unlock)
            else:
                self.ui.show_error(event.get("message", "Verification failed."))

        elif etype == "server_error":
            self.ui.show_error(event.get("message", "Local server error."))

    def _unlock(self):
        webbrowser.open(GMAIL_URL)
        self.server.stop()
        self.root.destroy()


def main():
    root = tk.Tk()
    LockScreenApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()