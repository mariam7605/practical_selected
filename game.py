import tkinter as tk
from tkinter import messagebox

#  PLAYFAIR (classic Matrix 5x5, I = J)

ALPHA = "ABCDEFGHIKLMNOPQRSTUVWXYZ" 


def clean(text):
    """Keep letters only, upper-case, merge J into I."""
    return "".join("I" if c == "J" else c for c in text.upper() if "A" <= c <= "Z")


def build_square(key):
    seen = []
    for c in clean(key) + ALPHA:
        if c not in seen:
            seen.append(c)
    grid = [seen[i * 5:(i + 1) * 5] for i in range(5)]
    pos = {ch: (r, c) for r, row in enumerate(grid) for c, ch in enumerate(row)}
    return grid, pos


def make_pairs(text):
    """Split into digraphs; double letters / odd end get a filler (X, or Q after X)."""
    t, pairs, i = clean(text), [], 0
    while i < len(t):
        a = t[i]
        if i + 1 < len(t) and t[i + 1] != a:
            pairs.append(a + t[i + 1])
            i += 2
        else:
            pairs.append(a + ("X" if a != "X" else "Q"))
            i += 1
    return pairs


def _shift(pair, grid, pos, step):
    (r1, c1), (r2, c2) = pos[pair[0]], pos[pair[1]]
    if r1 == r2:                                   # same row
        return grid[r1][(c1 + step) % 5] + grid[r2][(c2 + step) % 5]
    if c1 == c2:                                   # same column
        return grid[(r1 + step) % 5][c1] + grid[(r2 + step) % 5][c2]
    return grid[r1][c2] + grid[r2][c1]             # rectangle


def encrypt(text, key):
    grid, pos = build_square(key)
    return [_shift(p, grid, pos, 1) for p in make_pairs(text)]


def decrypt(cipher_letters, key):
    grid, pos = build_square(key)
    c = clean(cipher_letters)
    if len(c) % 2:
        c = c[:-1]
    return "".join(_shift(c[i:i + 2], grid, pos, -1) for i in range(0, len(c), 2))



#  LEVELS
LEVEL_DATA = [
    {
        "key": "MONARCHY", "key_given": True, "stars": 1,
        "story": "Mission 1 - Warm-up. Headquarters gave you the key. "
                 "Build the 5x5 square and decrypt the intercepted message.",
        "plain": "NEXT KEY IS CAIRO",
        "hints": ["Rows are read left to right. Decrypting: same row -> take the letter on the LEFT, "
                  "same column -> the letter ABOVE.",
                  "Different row and column? Swap the columns to get the other corners of the rectangle."],
    },
    {
        "key": "CAIRO", "key_given": False, "stars": 1,
        "story": "Mission 2 - No key this time. You must remember what the last message told you.",
        "plain": "NEXT KEY IS THE RIVER OF EGYPT",
        "hints": ["The key was inside the previous decrypted message.",
                  "It is the capital of Egypt."],
    },
    {
        "key": "NILE", "key_given": False, "stars": 2,
        "story": "Mission 3 - The key is a riddle now. Solve it, then decrypt.",
        "plain": "NEXT KEY IS A TOMB IN GIZA",
        "hints": ["Re-read the last message: it describes a river.",
                  "The river flows through Egypt. Four letters."],
    },
    {
        "key": "PYRAMID", "key_given": False, "stars": 2,
        "story": "Mission 4 - Another riddle. Careful: a longer key changes the whole square.",
        "plain": "NEXT KEY IS THE LION GUARDIAN",
        "hints": ["The last message talks about a tomb in Giza.",
                  "Pharaohs were buried inside giant stone ones. Seven letters."],
    },
    {
        "key": "SPHINX", "key_given": False, "stars": 3,
        "story": "Final Mission - Decrypt the last message to capture the flag.",
        "plain": "YOU ARE A TRUE AGENT",
        "hints": ["A creature with a lion's body and a human head, guarding Giza.",
                  "Six letters, starts with S."],
    },
]
FLAG = "CTF{PLAYFAIR_MASTER}"

LEVELS = []
for _d in LEVEL_DATA:
    _pairs = encrypt(_d["plain"], _d["key"])
    LEVELS.append({**_d,
                   "pairs": _pairs,
                   "answers": {clean(_d["plain"]), decrypt("".join(_pairs), _d["key"])}})

#  GUI
BG, PANEL, ACCENT = "#0f172a", "#1e293b", "#22d3ee"
TEXT, MUTED = "#e2e8f0", "#94a3b8"
GOOD, BAD, WARN = "#4ade80", "#f87171", "#fbbf24"
MONO = ("Consolas", 14, "bold")


class Game(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Playfair CTF")
        self.configure(bg=BG)
        self.geometry("920x640")
        self.minsize(860, 600)
        self.start_game()

    def btn(self, parent, text, cmd, color=ACCENT, fg="#0f172a"):
        return tk.Button(parent, text=text, command=cmd, bg=color, fg=fg, relief="flat",
                         font=("Segoe UI", 10, "bold"), padx=12, pady=6, cursor="hand2",
                         activebackground=color)

    def clear(self):
        for w in self.winfo_children():
            w.destroy()

    def start_game(self):
        self.idx, self.score = 0, 0
        self.build_ui()
        self.load_level()

    def build_ui(self):
        self.clear()
        head = tk.Frame(self, bg=PANEL)
        head.pack(fill="x")
        tk.Label(head, text="PLAYFAIR CTF", bg=PANEL, fg=ACCENT,
                 font=("Segoe UI", 18, "bold")).pack(side="left", padx=16, pady=10)
        self.score_lbl = tk.Label(head, bg=PANEL, fg=WARN, font=("Segoe UI", 13, "bold"))
        self.score_lbl.pack(side="right", padx=16)
        self.level_lbl = tk.Label(head, bg=PANEL, fg=TEXT, font=("Segoe UI", 12))
        self.level_lbl.pack(side="right", padx=16)
        self.btn(head, "Rules", self.show_rules, color="#334155", fg=TEXT).pack(side="right", padx=6)

        body = tk.Frame(self, bg=BG)
        body.pack(fill="both", expand=True, padx=18, pady=12)
        left = tk.Frame(body, bg=BG)
        left.pack(side="left", fill="both", expand=True)
        right = tk.Frame(body, bg=BG)
        right.pack(side="left", padx=(18, 0), anchor="n")

        self.story_lbl = tk.Label(left, bg=BG, fg=MUTED, font=("Segoe UI", 11),
                                  wraplength=520, justify="left", anchor="w")
        self.story_lbl.pack(fill="x")

        card = tk.Frame(left, bg=PANEL)
        card.pack(fill="x", pady=10)
        tk.Label(card, text="INTERCEPTED CIPHERTEXT", bg=PANEL, fg=MUTED,
                 font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=12, pady=(10, 0))
        self.cipher_lbl = tk.Label(card, bg=PANEL, fg=ACCENT, font=("Consolas", 18, "bold"),
                                   wraplength=500, justify="left", anchor="w")
        self.cipher_lbl.pack(fill="x", padx=12, pady=(2, 12))

        krow = tk.Frame(left, bg=BG)
        krow.pack(fill="x")
        tk.Label(krow, text="Key:", bg=BG, fg=TEXT, font=("Segoe UI", 11, "bold")).pack(side="left")
        self.key_var = tk.StringVar()
        self.key_entry = tk.Entry(krow, textvariable=self.key_var, font=MONO, width=14,
                                  bg=PANEL, fg=TEXT, insertbackground=TEXT, relief="flat")
        self.key_entry.pack(side="left", padx=8, ipady=4)
        self.key_entry.bind("<Return>", lambda e: self.build_matrix())
        self.btn(krow, "Build square", self.build_matrix).pack(side="left")

        tk.Label(left, text="Your decrypted message:", bg=BG, fg=TEXT,
                 font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(16, 4))
        self.answer_var = tk.StringVar()
        self.answer_entry = tk.Entry(left, textvariable=self.answer_var, font=MONO,
                                     bg=PANEL, fg=TEXT, insertbackground=TEXT, relief="flat")
        self.answer_entry.pack(fill="x", ipady=6)
        self.answer_entry.bind("<Return>", lambda e: self.submit())

        row = tk.Frame(left, bg=BG)
        row.pack(fill="x", pady=12)
        self.submit_btn = self.btn(row, "Submit", self.submit, color=GOOD)
        self.submit_btn.pack(side="left", padx=(0, 8))
        self.btn(row, "Hint (-30)", self.hint, color=WARN).pack(side="left", padx=(0, 8))
        self.btn(row, "Auto-decrypt with my key (-40)", self.auto_decrypt,
                 color="#334155", fg=TEXT).pack(side="left")
        self.next_btn = self.btn(row, "Next level  >", self.next_level, color=ACCENT)

        self.feedback_lbl = tk.Label(left, bg=BG, fg=TEXT, font=("Segoe UI", 11),
                                     wraplength=520, justify="left", anchor="w")
        self.feedback_lbl.pack(fill="x", pady=4)
        self.hint_lbl = tk.Label(left, bg=BG, fg=WARN, font=("Segoe UI", 10, "italic"),
                                 wraplength=520, justify="left", anchor="w")
        self.hint_lbl.pack(fill="x")

        tk.Label(right, text="KEY SQUARE (5x5, I = J)", bg=BG, fg=MUTED,
                 font=("Segoe UI", 9, "bold")).pack()
        self.matrix_frame = tk.Frame(right, bg=BG)
        self.matrix_frame.pack(pady=6)

    def load_level(self):
        L = LEVELS[self.idx]
        self.penalty, self.hint_i, self.done, self.built_key = 0, 0, False, None
        self.level_lbl.config(text=f"Level {self.idx + 1}/{len(LEVELS)}   "
                                   f"{'★' * L['stars']}{'☆' * (3 - L['stars'])}")
        self.score_lbl.config(text=f"Score: {self.score}")
        self.story_lbl.config(text=L["story"])
        self.cipher_lbl.config(text=" ".join(L["pairs"]))
        self.answer_var.set("")
        self.set_feedback("", TEXT)
        self.hint_lbl.config(text="")
        self.next_btn.pack_forget()
        self.submit_btn.config(state="normal")
        self.key_entry.config(state="normal")
        if L["key_given"]:
            self.key_var.set(L["key"])
            self.key_entry.config(state="readonly")
            self.build_matrix()
        else:
            self.key_var.set("")
            self.draw_matrix(None)
            self.set_feedback("Find the key from the previous message, type it, and build the square.", MUTED)
        self.answer_entry.focus_set()

    def set_feedback(self, text, color):
        self.feedback_lbl.config(text=text, fg=color)

    def draw_matrix(self, key):
        for w in self.matrix_frame.winfo_children():
            w.destroy()
        if key is None:
            tk.Label(self.matrix_frame, text="(no square yet)\nenter the key first", bg=BG,
                     fg=MUTED, font=("Segoe UI", 10)).pack(pady=40, padx=30)
            return
        grid, _ = build_square(key)
        in_key = set(clean(key))
        for r, row in enumerate(grid):
            for c, ch in enumerate(row):
                hot = ch in in_key
                tk.Label(self.matrix_frame, text=ch, width=3, height=1, font=("Consolas", 16, "bold"),
                         bg=ACCENT if hot else PANEL, fg="#0f172a" if hot else TEXT,
                         relief="flat").grid(row=r, column=c, padx=2, pady=2)

    def build_matrix(self):
        key = clean(self.key_var.get())
        if not key:
            self.set_feedback("Type a key (letters only) first.", BAD)
            return
        self.built_key = key
        self.draw_matrix(key)

    def hint(self):
        if self.done:
            return
        hints = LEVELS[self.idx]["hints"]
        if self.hint_i >= len(hints):
            self.hint_lbl.config(text=self.hint_lbl.cget("text") + "\nNo more hints for this level.")
            return
        self.penalty += 30
        text = self.hint_lbl.cget("text")
        self.hint_lbl.config(text=(text + "\n" if text else "") + f"Hint {self.hint_i + 1}: {hints[self.hint_i]}")
        self.hint_i += 1

    def auto_decrypt(self):
        if self.done:
            return
        if not self.built_key:
            self.set_feedback("Build the key square first, then I can decrypt with it.", BAD)
            return
        self.penalty += 40
        result = decrypt("".join(LEVELS[self.idx]["pairs"]), self.built_key)
        self.set_feedback(f"Decrypting with key '{self.built_key}' gives:  {result}\n"
                          "(If this is gibberish, your key is wrong. Fillers X may appear inside.)", WARN)

    def submit(self):
        if self.done:
            return
        ans = clean(self.answer_var.get())
        if not ans:
            return
        L = LEVELS[self.idx]
        if not self.built_key:
            self.set_feedback("You must enter the KEY and press 'Build square' first, "
                              "then submit your answer.", BAD)
            return
        if ans in L["answers"] and self.built_key != clean(L["key"]):
            self.penalty += 20
            self.set_feedback("The key square you built is not the key of this level, so the "
                              "answer is not accepted (-20). Re-check the key and build again.", BAD)
            return
        if ans in L["answers"]:
            gained = max(10, 100 - self.penalty)
            self.score += gained
            self.done = True
            self.score_lbl.config(text=f"Score: {self.score}")
            self.set_feedback(f"✔ Correct!  +{gained} points\nMessage: {L['plain']}", GOOD)
            self.submit_btn.config(state="disabled")
            if self.idx == len(LEVELS) - 1:
                self.next_btn.config(text="Capture the flag!")
            self.next_btn.pack(side="left", padx=(8, 0))
        else:
            self.penalty += 20
            self.set_feedback("✘ Not quite. Check your square and the rules (-20 points).", BAD)

    def next_level(self):
        if self.idx == len(LEVELS) - 1:
            self.show_win()
        else:
            self.idx += 1
            self.load_level()

    def show_win(self):
        self.clear()
        box = tk.Frame(self, bg=BG)
        box.place(relx=0.5, rely=0.5, anchor="center")
        tk.Label(box, text="MISSION COMPLETE", bg=BG, fg=GOOD, font=("Segoe UI", 28, "bold")).pack()
        tk.Label(box, text="You captured the flag:", bg=BG, fg=MUTED, font=("Segoe UI", 12)).pack(pady=(18, 4))
        tk.Label(box, text=FLAG, bg=PANEL, fg=ACCENT, font=("Consolas", 22, "bold"),
                 padx=20, pady=10).pack()
        top = len(LEVELS) * 100
        rank = ("Cryptanalyst" if self.score >= top * 0.85 else
                "Field Agent" if self.score >= top * 0.5 else "Rookie")
        tk.Label(box, text=f"Final score: {self.score} / {top}     Rank: {rank}", bg=BG, fg=WARN,
                 font=("Segoe UI", 14, "bold")).pack(pady=18)
        self.btn(box, "Play again", self.start_game).pack()

    def show_rules(self):
        messagebox.showinfo(
            "Playfair rules (decryption)",
            "1. Build the 5x5 square: key letters first (no repeats), then the rest of the "
            "alphabet. I and J share one cell.\n\n"
            "2. Split the ciphertext into pairs, then for each pair:\n"
            "   - Same row    -> take the letter to the LEFT of each\n"
            "   - Same column -> take the letter ABOVE each\n"
            "   - Otherwise   -> swap columns (rectangle corners)\n\n"
            "3. The plaintext may contain filler X letters (inserted between double letters "
            "or at the end). Typing the message with or without them is accepted.\n\n"
            "Spaces and case do not matter in your answer.")


if __name__ == "__main__":
    Game().mainloop()