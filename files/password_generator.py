import tkinter as tk
from tkinter import ttk, messagebox
import string
import secrets
import math

try:
    import pyperclip
    CLIPBOARD_AVAILABLE = True
except ImportError:
    CLIPBOARD_AVAILABLE = False


class PasswordGenerator:
    def __init__(self, root):
        self.root = root
        self.root.title("Advanced Password Generator")
        self.root.geometry("620x780")
        self.root.resizable(False, False)

        self.UPPERCASE = string.ascii_uppercase
        self.LOWERCASE = string.ascii_lowercase
        self.DIGITS = string.digits
        self.SYMBOLS = "!@#$%^&*()-_=+[]{}|;:,.<>?"
        self.AMBIGUOUS = "O0Il1|`'\""

        self.length_var = tk.IntVar(value=16)
        self.use_upper = tk.BooleanVar(value=True)
        self.use_lower = tk.BooleanVar(value=True)
        self.use_digits = tk.BooleanVar(value=True)
        self.use_symbols = tk.BooleanVar(value=True)
        self.no_ambiguous = tk.BooleanVar(value=False)
        self.guarantee_each = tk.BooleanVar(value=True)
        self.exclude_var = tk.StringVar()
        self.password_var = tk.StringVar()

        self.setup_ui()
        self.generate_password()

    # ------------------------------------------------------------------ UI --

    def setup_ui(self):
        tk.Label(
            self.root,
            text="Password Generator",
            font=("Helvetica", 20, "bold"),
        ).pack(pady=15)

        main = ttk.Frame(self.root, padding="15")
        main.pack(fill=tk.BOTH, expand=True)

        # --- length ---
        lf = ttk.LabelFrame(main, text="Password Length", padding="10")
        lf.pack(fill=tk.X, pady=8)

        self.length_label = tk.Label(lf, text="16", width=3, font=("Helvetica", 12, "bold"))
        self.length_label.pack(side=tk.RIGHT)

        ttk.Scale(
            lf,
            from_=6, to=64,
            variable=self.length_var,
            orient=tk.HORIZONTAL,
            command=self._on_length_change,
        ).pack(fill=tk.X, side=tk.LEFT, expand=True)

        # --- character sets ---
        cf = ttk.LabelFrame(main, text="Character Sets", padding="10")
        cf.pack(fill=tk.X, pady=8)

        sets = [
            ("Uppercase  (A–Z)", self.use_upper),
            ("Lowercase  (a–z)", self.use_lower),
            ("Numbers    (0–9)", self.use_digits),
            ("Symbols  (!@#…)", self.use_symbols),
        ]
        for i, (label, var) in enumerate(sets):
            ttk.Checkbutton(cf, text=label, variable=var).grid(
                row=i // 2, column=i % 2, sticky=tk.W, padx=10, pady=3
            )

        # --- options ---
        of = ttk.LabelFrame(main, text="Options", padding="10")
        of.pack(fill=tk.X, pady=8)

        ttk.Checkbutton(of, text="Exclude ambiguous characters  (O, 0, l, 1, |…)", variable=self.no_ambiguous).pack(anchor=tk.W)
        ttk.Checkbutton(of, text="Guarantee at least one character from each selected set", variable=self.guarantee_each).pack(anchor=tk.W)

        # --- exclude ---
        ef = ttk.LabelFrame(main, text="Exclude Specific Characters", padding="10")
        ef.pack(fill=tk.X, pady=8)

        ttk.Entry(ef, textvariable=self.exclude_var, font=("Courier", 12)).pack(fill=tk.X)

        # --- output ---
        pf = ttk.LabelFrame(main, text="Generated Password", padding="10")
        pf.pack(fill=tk.X, pady=8)

        self.pw_entry = ttk.Entry(
            pf,
            textvariable=self.password_var,
            font=("Courier", 14),
            state="readonly",
        )
        self.pw_entry.pack(fill=tk.X, pady=(0, 6))

        # strength bar
        self.strength_canvas = tk.Canvas(pf, height=12, bg="#e0e0e0", highlightthickness=0)
        self.strength_canvas.pack(fill=tk.X, pady=(0, 4))

        self.strength_label = tk.Label(pf, text="", font=("Helvetica", 10))
        self.strength_label.pack()

        self.entropy_label = tk.Label(pf, text="", font=("Helvetica", 9), fg="gray")
        self.entropy_label.pack()

        # --- buttons ---
        bf = ttk.Frame(main)
        bf.pack(fill=tk.X, pady=12)

        ttk.Button(bf, text="Generate", command=self.generate_password).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=4)
        ttk.Button(bf, text="Copy to Clipboard", command=self.copy_password).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=4)
        ttk.Button(bf, text="Batch (5)", command=self.batch_generate).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=4)

        # --- batch ---
        self.batch_frame = ttk.LabelFrame(main, text="Batch Passwords", padding="10")
        self.batch_frame.pack(fill=tk.X, pady=8)
        self.batch_frame.pack_forget()

    # ----------------------------------------------------------- generation --

    def _build_pool(self):
        banned = set(self.exclude_var.get())
        if self.no_ambiguous.get():
            banned.update(self.AMBIGUOUS)

        sets = []
        if self.use_upper.get():   sets.append(self.UPPERCASE)
        if self.use_lower.get():   sets.append(self.LOWERCASE)
        if self.use_digits.get():  sets.append(self.DIGITS)
        if self.use_symbols.get(): sets.append(self.SYMBOLS)

        filtered_sets = [''.join(c for c in s if c not in banned) for s in sets]
        pool = ''.join(filtered_sets)
        return pool, filtered_sets

    def _make_password(self):
        length = self.length_var.get()
        pool, filtered_sets = self._build_pool()

        if not pool:
            messagebox.showwarning("No characters", "Please select at least one character set.")
            return ""

        chars = []
        if self.guarantee_each.get():
            for s in filtered_sets:
                if s:
                    chars.append(secrets.choice(s))

        while len(chars) < length:
            chars.append(secrets.choice(pool))

        # secure shuffle
        for i in range(len(chars) - 1, 0, -1):
            j = secrets.randbelow(i + 1)
            chars[i], chars[j] = chars[j], chars[i]

        return ''.join(chars[:length])

    def generate_password(self):
        pw = self._make_password()
        if pw:
            self.password_var.set(pw)
            self._update_strength(pw)

    def _update_strength(self, pw):
        pool, _ = self._build_pool()
        pool_size = len(pool)
        if not pool_size or not pw:
            return

        bits = len(pw) * math.log2(pool_size)

        if bits < 28:
            label, color, pct = "Very Weak",   "#e53935", 10
        elif bits < 36:
            label, color, pct = "Weak",         "#fb8c00", 28
        elif bits < 60:
            label, color, pct = "Fair",          "#fdd835", 50
        elif bits < 80:
            label, color, pct = "Strong",        "#7cb342", 72
        elif bits < 100:
            label, color, pct = "Very Strong",   "#43a047", 88
        else:
            label, color, pct = "Excellent",     "#2e7d32", 100

        w = self.strength_canvas.winfo_width() or 400
        self.strength_canvas.delete("all")
        self.strength_canvas.create_rectangle(0, 0, int(w * pct / 100), 12, fill=color, outline="")
        self.strength_label.config(text=label, fg=color)
        self.entropy_label.config(text=f"Entropy: {bits:.1f} bits  |  Pool: {pool_size} chars")

    # ------------------------------------------------------- clipboard/batch --

    def copy_password(self):
        pw = self.password_var.get()
        if not pw:
            return
        if CLIPBOARD_AVAILABLE:
            pyperclip.copy(pw)
            messagebox.showinfo("Copied", "Password copied to clipboard!")
        else:
            self.root.clipboard_clear()
            self.root.clipboard_append(pw)
            messagebox.showinfo("Copied", "Password copied to clipboard!\n(Tip: install pyperclip for better clipboard support)")

    def batch_generate(self):
        for w in self.batch_frame.winfo_children():
            w.destroy()

        passwords = [self._make_password() for _ in range(5)]
        if not any(passwords):
            return

        self.batch_frame.pack(fill=tk.X, pady=8)

        for pw in passwords:
            row = ttk.Frame(self.batch_frame)
            row.pack(fill=tk.X, pady=2)

            var = tk.StringVar(value=pw)
            ttk.Entry(row, textvariable=var, font=("Courier", 11), state="readonly").pack(side=tk.LEFT, fill=tk.X, expand=True)

            def _copy(p=pw):
                if CLIPBOARD_AVAILABLE:
                    pyperclip.copy(p)
                else:
                    self.root.clipboard_clear()
                    self.root.clipboard_append(p)

            ttk.Button(row, text="Copy", command=_copy).pack(side=tk.LEFT, padx=4)

    def _on_length_change(self, val):
        v = int(float(val))
        self.length_var.set(v)
        self.length_label.config(text=str(v))
        pw = self._make_password()
        if pw:
            self.password_var.set(pw)
            self._update_strength(pw)


# ------------------------------------------------------------------ main --

if __name__ == "__main__":
    root = tk.Tk()
    app = PasswordGenerator(root)
    root.mainloop()
