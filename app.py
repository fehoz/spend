"""spend - a plain expense log with categories and monthly totals."""
import csv
import datetime
import json
import os
import sys
import tkinter as tk
from tkinter import ttk, filedialog

NAME = "spend"
CATEGORIES = ["Food", "Rent", "Transport", "Bills", "Health", "Fun", "Other"]


def config_dir():
    base = os.environ.get("APPDATA") if sys.platform.startswith("win") else None
    base = base or os.path.join(os.path.expanduser("~"), ".config")
    path = os.path.join(base, NAME)
    os.makedirs(path, exist_ok=True)
    return path


def parse_amount(text):
    t = text.strip().replace(",", "")
    if not t:
        raise ValueError("Enter an amount.")
    try:
        cents = round(float(t) * 100)
    except ValueError:
        raise ValueError("Amount must be a number like 12.50.")
    if cents <= 0 or cents > 10 ** 10:
        raise ValueError("Amount must be positive and reasonable.")
    return cents


def parse_date(text):
    try:
        return datetime.datetime.strptime(text.strip(), "%Y-%m-%d").date().isoformat()
    except ValueError:
        raise ValueError("Date must look like 2026-12-17.")


def money(cents):
    return "{:,.2f}".format(cents / 100)


def month_totals(entries, month):
    """Return (total_cents, {category: cents}) for entries whose date starts with month."""
    by_cat = {}
    for e in entries:
        if e["date"].startswith(month):
            by_cat[e["category"]] = by_cat.get(e["category"], 0) + e["cents"]
    return sum(by_cat.values()), by_cat


class App:
    def __init__(self, root):
        self.root = root
        root.title("spend")
        self.path = os.path.join(config_dir(), "expenses.json")
        self.entries = self.load()
        today = datetime.date.today()
        self.date = tk.StringVar(value=today.isoformat())
        self.amount = tk.StringVar()
        self.cat = tk.StringVar(value=CATEGORIES[0])
        self.note = tk.StringVar()
        self.month = tk.StringVar(value=today.strftime("%Y-%m"))
        self.msg = tk.StringVar()
        self.summary = tk.StringVar()
        self.build()
        self.month.trace_add("write", lambda *_: self.refresh())
        self.refresh()

    def load(self):
        try:
            with open(self.path, encoding="utf-8") as f:
                data = json.load(f)
            return [e for e in data if isinstance(e, dict) and
                    isinstance(e.get("cents"), int) and isinstance(e.get("date"), str)
                    and isinstance(e.get("category"), str)]
        except (OSError, ValueError, TypeError):
            return []

    def save(self):
        try:
            with open(self.path, "w", encoding="utf-8") as f:
                json.dump(self.entries, f, indent=1)
        except OSError:
            self.msg.set("Could not save to " + self.path)

    def build(self):
        f = ttk.Frame(self.root, padding=10)
        f.pack(fill="both", expand=True)
        form = ttk.Frame(f)
        form.pack(fill="x")
        ttk.Label(form, text="Date").grid(row=0, column=0, sticky="w")
        ttk.Label(form, text="Amount").grid(row=0, column=1, sticky="w")
        ttk.Label(form, text="Category").grid(row=0, column=2, sticky="w")
        ttk.Label(form, text="Note").grid(row=0, column=3, sticky="w")
        ttk.Entry(form, textvariable=self.date, width=11).grid(row=1, column=0, padx=2)
        self.amount_entry = ttk.Entry(form, textvariable=self.amount, width=10)
        self.amount_entry.grid(row=1, column=1, padx=2)
        ttk.Combobox(form, textvariable=self.cat, values=CATEGORIES, width=11).grid(row=1, column=2, padx=2)
        note = ttk.Entry(form, textvariable=self.note, width=24)
        note.grid(row=1, column=3, padx=2, sticky="ew")
        form.columnconfigure(3, weight=1)
        ttk.Button(form, text="Add (Enter)", command=self.add).grid(row=1, column=4, padx=2)
        ttk.Label(f, textvariable=self.msg, foreground="#b00020").pack(anchor="w")
        mrow = ttk.Frame(f)
        mrow.pack(fill="x", pady=4)
        ttk.Label(mrow, text="Month (YYYY-MM):").pack(side="left")
        ttk.Entry(mrow, textvariable=self.month, width=9).pack(side="left", padx=4)
        ttk.Button(mrow, text="<", width=2, command=lambda: self.shift(-1)).pack(side="left")
        ttk.Button(mrow, text=">", width=2, command=lambda: self.shift(1)).pack(side="left")
        ttk.Label(mrow, textvariable=self.summary, font=("Helvetica", 12, "bold")).pack(side="right")
        cols = ("date", "category", "amount", "note")
        self.tree = ttk.Treeview(f, columns=cols, show="headings", height=12, selectmode="extended")
        for c, w in zip(cols, (90, 90, 80, 260)):
            self.tree.heading(c, text=c.capitalize())
            self.tree.column(c, width=w, anchor="e" if c == "amount" else "w")
        self.tree.pack(fill="both", expand=True)
        self.cats = tk.Label(f, justify="left", anchor="w", font=("Courier", 11))
        self.cats.pack(fill="x", pady=4)
        bot = ttk.Frame(f)
        bot.pack(fill="x")
        ttk.Button(bot, text="Delete selected (Del)", command=self.delete).pack(side="left")
        ttk.Button(bot, text="Export month CSV (Ctrl+E)", command=self.export).pack(side="left", padx=6)
        r = self.root
        r.bind("<Return>", lambda e: self.add())
        r.bind("<Delete>", lambda e: self.delete() if e.widget is self.tree else None)
        r.bind("<Control-e>", lambda e: self.export())
        r.bind("<Control-Left>", lambda e: self.shift(-1))
        r.bind("<Control-Right>", lambda e: self.shift(1))
        self.amount_entry.focus_set()

    def shift(self, step):
        try:
            y, m = map(int, self.month.get().split("-"))
            idx = y * 12 + (m - 1) + step
            self.month.set("%04d-%02d" % (idx // 12, idx % 12 + 1))
        except ValueError:
            self.month.set(datetime.date.today().strftime("%Y-%m"))

    def add(self):
        try:
            cents = parse_amount(self.amount.get())
            date = parse_date(self.date.get())
        except ValueError as exc:
            self.msg.set(str(exc))
            return
        cat = self.cat.get().strip() or "Other"
        self.entries.append({"date": date, "cents": cents, "category": cat[:30],
                             "note": self.note.get().strip()[:200]})
        self.save()
        self.amount.set("")
        self.note.set("")
        self.msg.set("")
        self.month.set(date[:7])
        self.refresh()
        self.amount_entry.focus_set()

    def visible(self):
        m = self.month.get().strip()
        rows = [(i, e) for i, e in enumerate(self.entries) if e["date"].startswith(m)]
        return sorted(rows, key=lambda p: p[1]["date"], reverse=True)

    def refresh(self):
        self.tree.delete(*self.tree.get_children())
        for i, e in self.visible():
            self.tree.insert("", "end", iid=str(i), values=(e["date"], e["category"],
                                                           money(e["cents"]), e.get("note", "")))
        total, by_cat = month_totals(self.entries, self.month.get().strip())
        self.summary.set("Total: " + money(total))
        lines = ["%-12s %12s" % (c, money(v)) for c, v in sorted(by_cat.items(), key=lambda p: -p[1])]
        self.cats.config(text="\n".join(lines) if lines else "No entries this month.")

    def delete(self):
        ids = sorted((int(i) for i in self.tree.selection()), reverse=True)
        for i in ids:
            del self.entries[i]
        if ids:
            self.save()
            self.refresh()

    def export(self):
        path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV", "*.csv")])
        if not path:
            return
        try:
            with open(path, "w", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                w.writerow(["date", "category", "amount", "note"])
                for _, e in reversed(self.visible()):
                    w.writerow([e["date"], e["category"], money(e["cents"]).replace(",", ""), e.get("note", "")])
            self.msg.set("")
        except OSError as exc:
            self.msg.set("Export failed: %s" % exc)


def main(_autoclose_ms=None):
    root = tk.Tk()
    App(root)
    if _autoclose_ms:
        root.after(_autoclose_ms, root.destroy)
    root.mainloop()


if __name__ == "__main__":
    main()
