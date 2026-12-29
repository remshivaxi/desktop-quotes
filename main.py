"""
Desktop Quotes - a small floating quote card for your desktop.

Run:   python desktop_quotes.py
Needs: Python 3 (tkinter comes built in on Windows/Mac; on Linux you may
       need:  sudo apt install python3-tk)

Controls:
  - Drag with the left mouse button to move it
  - Click the quote (or press Space) for the next one
  - Right-click to open the menu (pin on top / close)
  - Press Escape to quit

Add your own quotes: create a file named quotes.txt next to this script,
one quote per line, in the form:   Quote text | Author
"""

import os
import random
import tkinter as tk

ROTATE_EVERY_SECONDS = 30
WIDTH = 420

BG = "#1e1f2b"
FG = "#f2f2f2"
ACCENT = "#8ab4f8"
MUTED = "#a0a3b5"

DEFAULT_QUOTES = [
    ("The only way to do great work is to love what you do.", "Steve Jobs"),
    ("It always seems impossible until it's done.", "Nelson Mandela"),
    ("Well begun is half done.", "Aristotle"),
    ("What we think, we become.", "Buddha"),
    ("You miss 100% of the shots you don't take.", "Wayne Gretzky"),
    ("The journey of a thousand miles begins with a single step.", "Lao Tzu"),
    ("Whether you think you can, or you think you can't, you're right.", "Henry Ford"),
    ("Dream, dream, dream. Dreams transform into thoughts and thoughts result in action.", "A. P. J. Abdul Kalam"),
    ("Be the change that you wish to see in the world.", "Mahatma Gandhi"),
    ("In the middle of difficulty lies opportunity.", "Albert Einstein"),
    ("Done is better than perfect.", "Sheryl Sandberg"),
    ("The best time to plant a tree was 20 years ago. The second best time is now.", "Chinese proverb"),
]


def load_quotes():
    quotes = list(DEFAULT_QUOTES)
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "quotes.txt")
    if os.path.exists(path):
        custom = []
        with open(path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                text, _, author = line.partition("|")
                custom.append((text.strip(), author.strip() or "Unknown"))
        if custom:
            quotes = custom + quotes
    return quotes


class QuoteWidget:
    def __init__(self):
        self.quotes = load_quotes()
        self.last = None
        self.after_id = None

        self.root = tk.Tk()
        self.pinned = tk.BooleanVar(master=self.root, value=True)
        self.root.title("Desktop Quotes")
        self.root.configure(bg=BG)
        self.root.overrideredirect(True)  # borderless
        self.root.attributes("-topmost", True)
        try:
            self.root.attributes("-alpha", 0.95)
        except tk.TclError:
            pass

        # Accent bar
        tk.Frame(self.root, bg=ACCENT, height=4).pack(fill="x")

        self.quote_label = tk.Label(
            self.root, text="", bg=BG, fg=FG, wraplength=WIDTH - 50,
            justify="left", font=("Georgia", 15, "italic"), padx=24, pady=18,
        )
        self.quote_label.pack(fill="x")

        self.author_label = tk.Label(
            self.root, text="", bg=BG, fg=MUTED, anchor="e",
            font=("Helvetica", 11), padx=24,
        )
        self.author_label.pack(fill="x", pady=(0, 16))

        # Right-click menu
        self.menu = tk.Menu(self.root, tearoff=0)
        self.menu.add_command(label="Next quote", command=self.next_quote)
        self.menu.add_checkbutton(label="Keep on top", variable=self.pinned,
                                  command=self.toggle_pin)
        self.menu.add_separator()
        self.menu.add_command(label="Close", command=self.root.destroy)

        for w in (self.root, self.quote_label, self.author_label):
            w.bind("<ButtonPress-1>", self.start_drag)
            w.bind("<B1-Motion>", self.do_drag)
            w.bind("<ButtonRelease-1>", self.end_drag)
            w.bind("<Button-2>", self.show_menu)
            w.bind("<Button-3>", self.show_menu)
        self.root.bind("<space>", lambda e: self.next_quote())
        self.root.bind("<Escape>", lambda e: self.root.destroy())

        self.place_bottom_right()
        self.next_quote()

    # --- behaviour -------------------------------------------------------
    def place_bottom_right(self):
        self.root.update_idletasks()
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        self.root.geometry(f"+{sw - WIDTH - 40}+{sh - 260}")

    def next_quote(self):
        choices = [q for q in self.quotes if q != self.last] or self.quotes
        self.last = random.choice(choices)
        text, author = self.last
        self.quote_label.config(text=f"\u201c{text}\u201d")
        self.author_label.config(text=f"\u2014 {author}")
        if self.after_id:
            self.root.after_cancel(self.after_id)
        self.after_id = self.root.after(ROTATE_EVERY_SECONDS * 1000, self.next_quote)

    def toggle_pin(self):
        self.root.attributes("-topmost", self.pinned.get())

    def show_menu(self, event):
        self.menu.tk_popup(event.x_root, event.y_root)

    # --- dragging (click without moving = next quote) ---------------------
    def start_drag(self, event):
        self._dx, self._dy = event.x, event.y
        self._moved = False

    def do_drag(self, event):
        self._moved = True
        x = self.root.winfo_x() + event.x - self._dx
        y = self.root.winfo_y() + event.y - self._dy
        self.root.geometry(f"+{x}+{y}")

    def end_drag(self, event):
        if not self._moved:
            self.next_quote()

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    QuoteWidget().run()
