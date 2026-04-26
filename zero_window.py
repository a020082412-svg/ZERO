import tkinter as tk
from tkinter import font as tkfont

EXPRESSIONS = {
    "idle":          ("(˘w˘)", "#d8b4fe"),
    "thinking":      ("(ouo)", "#f0abfc"),
    "working":       ("(^v^)", "#818cf8"),
    "speaking":      ("(oWo)", "#e879f9"),
    "happy":         ("(^o^)", "#f472b6"),
    "levelup":       ("(*o*)", "#fbbf24"),
    "investigating": ("(uvu)", "#34d399"),
    "coding":        ("(>_<)", "#60a5fa"),
}

class ZeroWindow:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Zero")
        self.root.geometry("280x340+20+20")
        self.root.attributes("-topmost", True)
        self.root.configure(bg="#0f0f1a")
        self.root.resizable(False, False)

        title_font = tkfont.Font(family="Segoe UI", size=13, weight="bold")
        tk.Label(self.root, text="Zero",
            font=title_font, bg="#0f0f1a", fg="#d8b4fe").pack(pady=(14,0))

        self.level_label = tk.Label(self.root, text="Lv.1 | XP: 0",
            font=("Segoe UI", 9), bg="#0f0f1a", fg="#a78bfa")
        self.level_label.pack()

        self.face_font = tkfont.Font(family="Segoe UI", size=28)
        self.face_label = tk.Label(self.root, text="(˘w˘)",
            font=self.face_font, bg="#0f0f1a", fg="#d8b4fe")
        self.face_label.pack(pady=(18,6))

        self.status_label = tk.Label(self.root, text="En linea~",
            font=("Segoe UI", 10), bg="#0f0f1a", fg="#f0abfc", wraplength=240)
        self.status_label.pack(pady=(0,8))

        self.thought_var = tk.StringVar(value="")
        self.thought_label = tk.Label(self.root, textvariable=self.thought_var,
            font=("Segoe UI", 8), bg="#1a1a2e", fg="#c4b5fd",
            wraplength=250, justify="center", pady=6, padx=8)
        self.thought_label.pack(fill="x", padx=12)

        self.spec_label = tk.Label(self.root, text="",
            font=("Segoe UI", 8, "italic"), bg="#0f0f1a", fg="#818cf8")
        self.spec_label.pack(pady=(6,0))

        self.xp_canvas = tk.Canvas(self.root, width=240, height=12,
            bg="#0f0f1a", highlightthickness=0)
        self.xp_canvas.pack(pady=(8,14))
        self.xp_canvas.create_rectangle(0, 0, 240, 12, fill="#1e1b4b", outline="")
        self.xp_bar = self.xp_canvas.create_rectangle(0, 0, 0, 12, fill="#7c3aed", outline="")

    def set_expression(self, key):
        face, color = EXPRESSIONS.get(key, EXPRESSIONS["idle"])
        self.face_label.config(text=face, fg=color)

    def set_status(self, text):
        self.status_label.config(text=text)

    def set_thought(self, text):
        self.thought_var.set(text[:80])

    def set_speciality(self, text):
        self.spec_label.config(text=text)

    def update_stats(self, lv, xp_val):
        self.level_label.config(text=f"Lv.{lv} | XP: {xp_val}")
        bar_w = int((xp_val % 100) / 100 * 240)
        self.xp_canvas.coords(self.xp_bar, 0, 0, bar_w, 12)

    def run(self):
        self.root.mainloop()