"""Graphical user interface (Tkinter) for the Triage System.

Run:  python app.py

Tkinter ships with Python, so no extra installation is needed.
Patient data is stored permanently in data/hospital.db (SQLite);
closing and reopening the app keeps every patient, queue and history.
On the very first run, six sample patients are loaded automatically.
"""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk

from storage import Storage
from triage_system import Patient, TriageSystem, load_sample_patients

# Colour palette
TEAL = "#0f766e"
TEAL_DARK = "#115e59"
RED = "#dc2626"
AMBER = "#d97706"
GREEN = "#16a34a"
BG = "#f1f5f9"
CARD = "#ffffff"
TEXT = "#0f172a"
MUTED = "#64748b"

CATEGORY_COLOURS = {
    "Critical": RED,
    "Emergency": "#ea580c",
    "Urgent": AMBER,
    "Stable": GREEN,
}


class TriageApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Smart Hospital Emergency Triage System")
        self.geometry("1180x780")
        self.minsize(1020, 640)
        self.configure(bg=BG)

        self.storage = Storage()
        first_run = self.storage.is_empty()
        self.system = TriageSystem(storage=self.storage)
        if first_run:
            load_sample_patients(self.system)

        self._build_styles()
        self._build_header()
        self._build_body()
        self.refresh()

    # ------------------------------------------------------------------
    def _build_styles(self) -> None:
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("Card.TFrame", background=CARD)
        style.configure("TLabel", background=CARD, foreground=TEXT,
                        font=("Segoe UI", 10))
        style.configure("Muted.TLabel", background=CARD, foreground=MUTED,
                        font=("Segoe UI", 9))
        style.configure("Title.TLabel", background=TEAL_DARK, foreground="white",
                        font=("Segoe UI", 18, "bold"))
        style.configure("Subtitle.TLabel", background=TEAL_DARK,
                        foreground="#ccfbf1", font=("Segoe UI", 10))
        style.configure("Stats.TLabel", background=TEAL_DARK, foreground="white",
                        font=("Segoe UI", 11, "bold"))
        style.configure("Section.TLabel", background=CARD, foreground=TEAL_DARK,
                        font=("Segoe UI", 12, "bold"))
        style.configure("TButton", font=("Segoe UI", 10, "bold"), padding=7)
        style.configure("Accent.TButton", background=TEAL, foreground="white")
        style.map("Accent.TButton", background=[("active", TEAL_DARK)])
        style.configure("Danger.TButton", background=RED, foreground="white")
        style.map("Danger.TButton", background=[("active", "#b91c1c")])
        style.configure("Treeview", font=("Segoe UI", 10), rowheight=28)
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"),
                        background=TEAL, foreground="white")

    def _build_header(self) -> None:
        header = tk.Frame(self, bg=TEAL_DARK)
        header.pack(fill="x")
        left = tk.Frame(header, bg=TEAL_DARK)
        left.pack(side="left", padx=18, pady=12)
        ttk.Label(left, text="🏥  Smart Hospital Emergency Triage System",
                  style="Title.TLabel").pack(anchor="w")
        ttk.Label(left, text="Most critical patient first — decided by severity, "
                             "not arrival order",
                  style="Subtitle.TLabel").pack(anchor="w")
        self.stats_label = ttk.Label(header, text="", style="Stats.TLabel")
        self.stats_label.pack(side="right", padx=18)

    def _build_body(self) -> None:
        body = tk.Frame(self, bg=BG)
        body.pack(fill="both", expand=True, padx=14, pady=14)
        body.columnconfigure(0, weight=0)
        body.columnconfigure(1, weight=1)
        body.rowconfigure(0, weight=1)

        self._build_form(body)
        self._build_queues(body)

    # ------------------------------------------------------------------
    def _build_form(self, parent) -> None:
        form = ttk.Frame(parent, style="Card.TFrame", padding=16)
        form.grid(row=0, column=0, sticky="ns", padx=(0, 14))
        ttk.Label(form, text="Admit a Patient", style="Section.TLabel").pack(
            anchor="w", pady=(0, 10))

        self.fields: dict[str, tk.Entry] = {}
        for label, key in [
            ("Patient ID", "patient_id"),
            ("Name", "name"),
            ("Age", "age"),
            ("Complaint", "complaint"),
            ("Heart rate (bpm)", "heart_rate"),
            ("Oxygen SpO2 (%)", "oxygen"),
        ]:
            ttk.Label(form, text=label).pack(anchor="w", pady=(6, 2))
            entry = ttk.Entry(form, width=30, font=("Segoe UI", 11))
            entry.pack(fill="x")
            self.fields[key] = entry

        ttk.Label(form, text="Pain level (0-10)").pack(anchor="w", pady=(10, 2))
        self.pain = tk.IntVar(value=5)
        pain_row = tk.Frame(form, bg=CARD)
        pain_row.pack(fill="x")
        ttk.Scale(pain_row, from_=0, to=10, variable=self.pain,
                  command=lambda _v: self.pain_label.config(
                      text=str(self.pain.get()))).pack(side="left", fill="x",
                                                        expand=True)
        self.pain_label = ttk.Label(pain_row, text="5",
                                    font=("Segoe UI", 12, "bold"))
        self.pain_label.pack(side="left", padx=8)

        self.conscious = tk.BooleanVar(value=True)
        ttk.Checkbutton(form, text="Patient is conscious",
                        variable=self.conscious).pack(anchor="w", pady=10)

        ttk.Button(form, text="➕  Admit Patient", style="Accent.TButton",
                   command=self.admit).pack(fill="x", pady=(6, 4))
        ttk.Label(form, text="Severity is calculated automatically\n"
                             "from the vitals you enter.",
                  style="Muted.TLabel").pack(anchor="w", pady=(4, 0))

        # Search box
        ttk.Label(form, text="Search / History", style="Section.TLabel").pack(
            anchor="w", pady=(14, 6))
        search_row = tk.Frame(form, bg=CARD)
        search_row.pack(fill="x")
        self.search_entry = ttk.Entry(search_row, width=16,
                                      font=("Segoe UI", 11))
        self.search_entry.pack(side="left", fill="x", expand=True)
        ttk.Button(search_row, text="Search",
                   command=self.search).pack(side="left", padx=(6, 0))
        self.history_box = tk.Text(form, width=34, height=6, wrap="word",
                                   font=("Segoe UI", 9), bg="#f8fafc",
                                   relief="solid", borderwidth=1)
        self.history_box.pack(fill="x", pady=(8, 0))

    # ------------------------------------------------------------------
    def _build_queues(self, parent) -> None:
        right = tk.Frame(parent, bg=BG)
        right.grid(row=0, column=1, sticky="nsew")
        right.rowconfigure(1, weight=1)
        right.rowconfigure(3, weight=1)
        right.columnconfigure(0, weight=1)

        ttk.Label(right, text="🚨  Emergency Queue — most critical first",
                  background=BG, foreground=RED,
                  font=("Segoe UI", 12, "bold")).grid(row=0, column=0,
                                                      sticky="w", pady=(0, 6))
        self.emergency_tree = self._make_tree(right)
        self.emergency_tree.grid(row=1, column=0, sticky="nsew")

        ttk.Label(right, text="🟢  Normal Queue — first come, first served",
                  background=BG, foreground=TEAL_DARK,
                  font=("Segoe UI", 12, "bold")).grid(row=2, column=0,
                                                      sticky="w", pady=(14, 6))
        self.normal_tree = self._make_tree(right)
        self.normal_tree.grid(row=3, column=0, sticky="nsew")

        buttons = tk.Frame(right, bg=BG)
        buttons.grid(row=4, column=0, sticky="ew", pady=(14, 0))
        ttk.Button(buttons, text="🩺  Treat Next Patient",
                   style="Danger.TButton", command=self.treat_next).pack(
            side="left")
        ttk.Button(buttons, text="↩  Undo Last Admission",
                   command=self.undo).pack(side="left", padx=10)
        ttk.Label(buttons, text="Data is saved automatically in data/hospital.db",
                  background=BG, foreground=MUTED,
                  font=("Segoe UI", 9)).pack(side="right")

    def _make_tree(self, parent) -> ttk.Treeview:
        columns = ("id", "name", "complaint", "vitals", "severity", "category")
        tree = ttk.Treeview(parent, columns=columns, show="headings", height=6)
        headings = {
            "id": ("ID", 70), "name": ("Name", 150),
            "complaint": ("Complaint", 200), "vitals": ("HR / SpO2 / Pain", 140),
            "severity": ("Severity", 80), "category": ("Category", 100),
        }
        for column, (title, width) in headings.items():
            tree.heading(column, text=title)
            tree.column(column, width=width, anchor="center" if column in
                        ("id", "vitals", "severity", "category") else "w")
        for category, colour in CATEGORY_COLOURS.items():
            tree.tag_configure(category, foreground=colour,
                               font=("Segoe UI", 10, "bold"))
        return tree

    # ------------------------------------------------------------------
    def refresh(self) -> None:
        for tree, patients in [
            (self.emergency_tree, self.system.waiting_emergency()),
            (self.normal_tree, self.system.waiting_normal()),
        ]:
            tree.delete(*tree.get_children())
            for p in patients:
                tree.insert("", "end", tags=(p.category,), values=(
                    p.patient_id, p.name, p.complaint,
                    f"{p.heart_rate} / {p.oxygen_level}% / {p.pain_level}",
                    p.severity_score, p.category,
                ))

        stats = self.system.statistics()
        self.stats_label.config(
            text=f"🚨 Emergency: {stats['waiting_emergency']}    "
                 f"🟢 Waiting: {stats['waiting_normal']}    "
                 f"✅ Treated: {stats['treated']}"
        )
        # Suggest the next free patient ID in the form.
        entry = self.fields["patient_id"]
        entry.delete(0, "end")
        entry.insert(0, self.system.next_patient_id())

    def _read_int(self, key: str, label: str, low: int, high: int) -> int:
        value = int(self.fields[key].get().strip())
        if not low <= value <= high:
            raise ValueError(f"{label} must be between {low} and {high}.")
        return value

    def admit(self) -> None:
        try:
            patient = Patient(
                patient_id=self.fields["patient_id"].get().strip(),
                name=self.fields["name"].get().strip(),
                age=self._read_int("age", "Age", 0, 120),
                complaint=self.fields["complaint"].get().strip(),
                heart_rate=self._read_int("heart_rate", "Heart rate", 20, 220),
                oxygen_level=self._read_int("oxygen", "Oxygen", 50, 100),
                pain_level=self.pain.get(),
                conscious=self.conscious.get(),
            )
            if not patient.patient_id or not patient.name or not patient.complaint:
                raise ValueError("Patient ID, name and complaint are required.")
            self.system.admit(patient)
        except ValueError as error:
            messagebox.showerror("Cannot admit patient", str(error))
            return

        queue = "EMERGENCY" if patient.severity_score >= 60 else "normal"
        messagebox.showinfo(
            "Patient admitted",
            f"{patient.name} admitted with severity {patient.severity_score} "
            f"({patient.category}).\nPlaced in the {queue} queue.",
        )
        for key in ("name", "age", "complaint", "heart_rate", "oxygen"):
            self.fields[key].delete(0, "end")
        self.refresh()

    def treat_next(self) -> None:
        patient = self.system.treat_next()
        if patient is None:
            messagebox.showinfo("No patients", "No patients are waiting.")
            return
        messagebox.showinfo(
            "Now treating",
            f"{patient.name} ({patient.patient_id})\n"
            f"{patient.complaint} — severity {patient.severity_score} "
            f"({patient.category})",
        )
        self.refresh()

    def undo(self) -> None:
        patient = self.system.undo_last_admission()
        if patient is None:
            messagebox.showinfo("Undo", "Nothing to undo.")
            return
        messagebox.showinfo(
            "Admission removed",
            f"Removed {patient.name} ({patient.patient_id}).",
        )
        self.refresh()

    def search(self) -> None:
        patient_id = self.search_entry.get().strip()
        patient = self.system.search(patient_id)
        self.history_box.delete("1.0", "end")
        if patient is None:
            self.history_box.insert("end", f"No patient found with ID {patient_id}.")
            return
        self.history_box.insert(
            "end",
            f"{patient.name}, age {patient.age}\n"
            f"{patient.complaint}\n"
            f"Severity {patient.severity_score} ({patient.category})\n\n"
            "History:\n" + "\n".join(f"• {entry}" for entry in patient.history),
        )


if __name__ == "__main__":
    app = TriageApp()
    app.mainloop()
