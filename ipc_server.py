"""
ipc_server.py
--------------
Local-only TCP socket server the lock screen uses to hear from the
USB helper program. Nothing here ever leaves 127.0.0.1 — the USB
helper connects to this machine's loopback interface only.

Protocol: newline-delimited JSON objects, one per line, sent from the
USB helper (client) to this server. Message types the helper sends:

    {"type": "progress", "count": <int>, "tape": "<string>"}
    {"type": "result", "success": <bool>, "message": "<string>"}

Every received message (plus synthetic "usb_connected" /
"usb_disconnected" events generated locally) is placed on a
thread-safe queue.Queue for the Tkinter main loop to poll and act on.
"""

import json
import queue
import socket
import threading

HOST = "127.0.0.1"
PORT = 51515


class IPCServer:
    def __init__(self, host=HOST, port=PORT):
        self.host = host
        self.port = port
        self.event_queue = queue.Queue()
        self._server_socket = None
        self._running = False

    def start(self):
        """Starts the accept loop on a background thread. Non-blocking."""
        self._running = True
        threading.Thread(target=self._accept_loop, daemon=True).start()

    def _accept_loop(self):
        self._server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self._server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            self._server_socket.bind((self.host, self.port))
        except OSError as e:
            self.event_queue.put({
                "type": "server_error",
                "message": f"Could not open local port {self.port}: {e}"
            })
            return
        try:
            self._server_socket.listen(1)
        except OSError as e:
            self.event_queue.put({
                "type": "server_error",
                "message": f"Could not listen on local port {self.port}: {e}"
            })
            return

        while self._running:
            try:
                conn, _addr = self._server_socket.accept()
            except OSError:
                break  # socket was closed by stop()
            self.event_queue.put({"type": "usb_connected"})
            threading.Thread(target=self._handle_client, args=(conn,), daemon=True).start()

    def _handle_client(self, conn):
        buffer = b""
        try:
            with conn:
                while True:
                    data = conn.recv(4096)
                    if not data:
                        break
                    buffer += data
                    while b"\n" in buffer:
                        line, buffer = buffer.split(b"\n", 1)
                        line = line.strip()
                        if not line:
                            continue
                        try:
                            msg = json.loads(line.decode("utf-8"))
                            self.event_queue.put(msg)
                        except json.JSONDecodeError:
                            continue
        finally:
            self.event_queue.put({"type": "usb_disconnected"})

    def stop(self):
        self._running = False
        if self._server_socket:
            try:
                self._server_socket.close()
            except OSError:
                pass
