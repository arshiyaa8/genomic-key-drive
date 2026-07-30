"""
ui.py
------
The visual side of the lock screen: full-screen black/neon-green/cyan
interface. This module only draws things and exposes update methods —
it has no knowledge of sockets or DNA files, so it can be tested or
restyled independently of the IPC/auth logic in lock_screen.py.
"""

import tkinter as tk

BG = "#000000"
GREEN = "#39ff6a"
GREEN_DIM = "#1e6b39"
CYAN = "#22d3ee"
RED = "#ff4757"
GREY = "#4a5560"
WHITE = "#e8fff2"

MONO = "Consolas"
MIN_BASES = 7_000_000


class LockScreenUI:
    def __init__(self, root):
        self.root = root
        root.title("Genomic Authentication")
        root.configure(bg=BG)
        root.attributes("-fullscreen", True)
        # Deliberately NOT setting -topmost: that would also trap system
        # dialogs (like the Windows Firewall "allow access?" prompt) behind
        # this window with no way to reach them. Esc is bound so this
        # never traps someone either way — it's a demo gate, not a real
        # lockout mechanism.
        root.bind("<Escape>", lambda e: root.destroy())

        self._build_widgets()

    # ---------- layout ----------

    def _build_widgets(self):
        outer = tk.Frame(self.root, bg=BG)
        outer.pack(expand=True, fill="both")

        tk.Label(outer, text="GENOMIC AUTHENTICATION REQUIRED", fg=GREEN, bg=BG,
                 font=(MONO, 22, "bold")).pack(pady=(90, 6))

        self.status_line = tk.Label(outer, text="Waiting for DNA Key...", fg=CYAN, bg=BG,
                                     font=(MONO, 13))
        self.status_line.pack(pady=(0, 4))

        self.usb_line = tk.Label(outer, text="USB Status: Not Connected", fg=GREY, bg=BG,
                                  font=(MONO, 11))
        self.usb_line.pack(pady=(0, 40))

        # scrolling ATCG tape, rendered on a canvas so we control the glow
        self.tape_canvas = tk.Canvas(outer, width=760, height=50, bg=BG, highlightthickness=0)
        self.tape_canvas.pack(pady=(0, 30))
        self._tape_text_id = self.tape_canvas.create_text(
            380, 25, text="", fill=GREEN_DIM, font=(MONO, 20), anchor="center"
        )

        # stats row
        stats = tk.Frame(outer, bg=BG)
        stats.pack(pady=(0, 20))
        self.count_val = self._stat(stats, "VALID BASES", "0", 0)
        self._stat(stats, "REQUIRED", f"{MIN_BASES:,}", 1)
        self.pct_val = self._stat(stats, "PROGRESS", "0%", 2)
        self.time_val = self._stat(stats, "TIME", "--", 3)

        # progress bar
        bar_bg = tk.Frame(outer, bg="#111820", width=700, height=10)
        bar_bg.pack(pady=(0, 10))
        bar_bg.pack_propagate(False)
        self.bar_fill = tk.Frame(bar_bg, bg=CYAN, width=0, height=10)
        self.bar_fill.place(x=0, y=0)
        self._bar_max_width = 700

        self.auth_status = tk.Label(outer, text="", fg=WHITE, bg=BG, font=(MONO, 14, "bold"))
        self.auth_status.pack(pady=(20, 0))

        self.detail_line = tk.Label(outer, text="", fg=GREY, bg=BG, font=(MONO, 10))
        self.detail_line.pack(pady=(6, 0))

        tk.Label(outer, text="Press Esc to exit", fg=GREY, bg=BG,
                 font=(MONO, 9)).pack(side="bottom", pady=24)

        # success overlay (hidden until unlock)
        self.success_canvas = tk.Canvas(self.root, bg=BG, highlightthickness=0)

    def _stat(self, parent, label, value, col):
        frame = tk.Frame(parent, bg=BG)
        frame.grid(row=0, column=col, padx=36)
        tk.Label(frame, text=label, fg=GREY, bg=BG, font=(MONO, 9)).pack()
        val = tk.Label(frame, text=value, fg=WHITE, bg=BG, font=(MONO, 16, "bold"))
        val.pack()
        return val

    # ---------- update hooks called by lock_screen.py ----------

    def set_usb_connected(self, connected):
        if connected:
            self.usb_line.config(text="USB Status: Connected", fg=CYAN)
        else:
            self.usb_line.config(text="USB Status: Not Connected", fg=GREY)

    def set_status(self, text):
        self.status_line.config(text=text)

    def set_progress(self, count, tape, elapsed=None, time_limit=None):
        self.count_val.config(text=f"{count:,}")
        pct = min(100, int((count / MIN_BASES) * 100))
        self.pct_val.config(text=f"{pct}%")
        self.bar_fill.config(width=int(self._bar_max_width * pct / 100), bg=CYAN)
        if tape:
            self.tape_canvas.itemconfig(self._tape_text_id, text=tape, fill=GREEN)

        if elapsed is not None and time_limit:
            remaining = max(0.0, time_limit - elapsed)
            color = CYAN if remaining > time_limit * 0.3 else RED
            self.time_val.config(text=f"{remaining:0.1f}s", fg=color)

    def show_error(self, message):
        self.auth_status.config(text="AUTHENTICATION FAILED", fg=RED)
        self.detail_line.config(text=message, fg=RED)
        self.bar_fill.config(bg=RED)
        self.status_line.config(text="Waiting for DNA Key...")

    def show_success(self, message, on_finished):
        self.auth_status.config(text="DNA VERIFIED", fg=GREEN)
        self.detail_line.config(text=message, fg=GREEN)
        self.bar_fill.config(bg=GREEN)
        self._play_success_animation(on_finished)

    # ---------- animation ----------

    def _play_success_animation(self, on_finished):
        self.success_canvas.place(x=0, y=0, relwidth=1, relheight=1)
        self.root.update_idletasks()
        cx = self.root.winfo_screenwidth() // 2
        cy = self.root.winfo_screenheight() // 2
        circle = self.success_canvas.create_oval(cx, cy, cx, cy, outline=GREEN, width=3)
        check = self.success_canvas.create_text(cx, cy, text="", fill=GREEN, font=(MONO, 48, "bold"))
        countdown_text = self.success_canvas.create_text(
            cx, cy + 90, text="", fill=CYAN, font=(MONO, 13), anchor="center"
        )

        radii = list(range(0, 140, 8))

        def grow(i=0):
            if i < len(radii):
                r = radii[i]
                self.success_canvas.coords(circle, cx - r, cy - r, cx + r, cy + r)
                if i > len(radii) // 2:
                    self.success_canvas.itemconfig(check, text="\u2713")
                self.root.after(15, grow, i + 1)
            else:
                self._countdown_to_unlock(countdown_text, 2, on_finished)

        grow()

    def _countdown_to_unlock(self, text_id, seconds_left, on_finished):
        if seconds_left <= 0:
            self.success_canvas.itemconfig(text_id, text="Opening Gmail...")
            self.root.after(300, on_finished)
            return
        self.success_canvas.itemconfig(text_id, text=f"Opening Gmail in {seconds_left}...")
        self.root.after(1000, self._countdown_to_unlock, text_id, seconds_left - 1, on_finished)