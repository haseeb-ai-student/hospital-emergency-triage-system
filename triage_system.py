"""Core logic of the Smart Hospital Emergency Triage System.

Real-life problem
-----------------
In a hospital emergency department, patients do not arrive in order of how
sick they are. A patient with chest pain who arrives last may need treatment
before a patient with a mild fever who arrived first. This system decides
the treatment order automatically:

1. A rule-based severity score is calculated from the patient's vitals.
2. Critical patients go into a Priority Queue (most severe first).
3. Stable patients go into a normal Queue (first come, first served).
4. Every patient is stored in a Hash Table for instant lookup by ID.
5. Each patient's visit history is kept in a Linked List.
6. A Stack remembers recent admissions so a wrong entry can be undone.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime

from data_structures import HashTable, LinkedList, PriorityQueue, Queue, Stack

# Patients at or above this severity score are treated as emergencies.
EMERGENCY_THRESHOLD = 60


@dataclass
class Patient:
    patient_id: str
    name: str
    age: int
    complaint: str
    heart_rate: int          # beats per minute
    oxygen_level: int        # SpO2 percentage
    pain_level: int          # 0 (none) to 10 (worst)
    conscious: bool = True
    severity_score: int = 0
    category: str = "Stable"
    arrival_time: str = field(
        default_factory=lambda: datetime.now().strftime("%H:%M:%S")
    )
    history: LinkedList = field(default_factory=LinkedList)

    def summary(self) -> str:
        return (
            f"[{self.patient_id}] {self.name}, age {self.age} | "
            f"{self.complaint} | HR {self.heart_rate}, SpO2 {self.oxygen_level}%, "
            f"pain {self.pain_level}/10 | severity {self.severity_score} "
            f"({self.category}) | arrived {self.arrival_time}"
        )


def calculate_severity(patient: Patient) -> int:
    """Rule-based severity score from 0 (stable) to 100 (most critical).

    This is a simple, explainable scoring model: every abnormal vital sign
    adds points. It is the "AI touch" of the project - a decision rule that
    can later be replaced by a trained machine-learning model.
    """
    score = 0

    # Oxygen level: lower is more dangerous.
    if patient.oxygen_level < 85:
        score += 45
    elif patient.oxygen_level < 90:
        score += 35
    elif patient.oxygen_level < 95:
        score += 15

    # Heart rate: very high or very low is dangerous.
    if patient.heart_rate > 130 or patient.heart_rate < 40:
        score += 30
    elif patient.heart_rate > 110 or patient.heart_rate < 50:
        score += 20
    elif patient.heart_rate > 100 or patient.heart_rate < 60:
        score += 10

    # Pain and consciousness.
    score += patient.pain_level * 2          # up to 20 points
    if not patient.conscious:
        score += 35

    # Very young and very old patients are more vulnerable.
    if patient.age < 5 or patient.age > 70:
        score += 5

    return min(score, 100)


def categorise(score: int) -> str:
    if score >= 80:
        return "Critical"
    if score >= EMERGENCY_THRESHOLD:
        return "Emergency"
    if score >= 35:
        return "Urgent"
    return "Stable"


class TriageSystem:
    def __init__(self, storage=None) -> None:
        """storage: optional Storage object. When given, every change is
        saved to the SQLite database and existing patients are loaded back
        on startup, so data survives closing the program."""
        self.emergency_queue = PriorityQueue()   # severity order
        self.normal_queue = Queue()              # arrival order
        self.patients = HashTable()              # id -> Patient
        self.undo_stack = Stack()                # recent admissions
        self._treated: list[Patient] = []
        self.storage = storage
        self._admission_counter = 0
        if self.storage is not None:
            self._load_from_storage()

    def _load_from_storage(self) -> None:
        for record in self.storage.load_all():
            patient = Patient(
                record["patient_id"], record["name"], record["age"],
                record["complaint"], record["heart_rate"],
                record["oxygen_level"], record["pain_level"],
                conscious=bool(record["conscious"]),
            )
            patient.severity_score = record["severity_score"]
            patient.category = record["category"]
            patient.arrival_time = record["arrival_time"]
            for entry in record["history"]:
                patient.history.append(entry)

            self.patients.put(patient.patient_id, patient)
            self._admission_counter = max(
                self._admission_counter, record["admission_order"]
            )
            if record["status"] == "treated":
                self._treated.append(patient)
            elif patient.severity_score >= EMERGENCY_THRESHOLD:
                self.emergency_queue.insert(
                    100 - patient.severity_score, patient
                )
            else:
                self.normal_queue.enqueue(patient)
            self.undo_stack.push(patient.patient_id)

    # ------------------------------------------------------------------
    def admit(self, patient: Patient) -> Patient:
        if patient.patient_id in self.patients:
            raise ValueError(f"Patient ID {patient.patient_id} already exists")

        patient.severity_score = calculate_severity(patient)
        patient.category = categorise(patient.severity_score)
        patient.history.append(
            f"Admitted at {patient.arrival_time} - {patient.complaint} "
            f"(severity {patient.severity_score}, {patient.category})"
        )

        self.patients.put(patient.patient_id, patient)
        if patient.severity_score >= EMERGENCY_THRESHOLD:
            # Higher severity must come out first, so invert the score:
            # the heap is a min-heap and extracts the smallest priority.
            self.emergency_queue.insert(100 - patient.severity_score, patient)
        else:
            self.normal_queue.enqueue(patient)

        self.undo_stack.push(patient.patient_id)
        self._admission_counter += 1
        if self.storage is not None:
            self.storage.save_patient(patient, self._admission_counter)
        return patient

    # ------------------------------------------------------------------
    def treat_next(self) -> Patient | None:
        """Treat the most urgent waiting patient, if any."""
        if not self.emergency_queue.is_empty():
            patient = self.emergency_queue.extract_min()
        elif not self.normal_queue.is_empty():
            patient = self.normal_queue.dequeue()
        else:
            return None

        patient.history.append(
            f"Treated at {datetime.now().strftime('%H:%M:%S')}"
        )
        self._treated.append(patient)
        if self.storage is not None:
            self.storage.update_status(patient, "treated")
        return patient

    # ------------------------------------------------------------------
    def search(self, patient_id: str) -> Patient | None:
        return self.patients.get(patient_id)

    def undo_last_admission(self) -> Patient | None:
        """Remove the most recently admitted patient (wrong-entry fix)."""
        while not self.undo_stack.is_empty():
            patient_id = self.undo_stack.pop()
            patient = self.patients.get(patient_id)
            if patient is None or patient in self._treated:
                continue
            self.emergency_queue.remove(patient)
            self.normal_queue.remove(patient)
            self.patients.remove(patient_id)
            if self.storage is not None:
                self.storage.delete_patient(patient_id)
            return patient
        return None

    # ------------------------------------------------------------------
    def waiting_emergency(self) -> list[Patient]:
        return self.emergency_queue.sorted_items()

    def waiting_normal(self) -> list[Patient]:
        return list(self.normal_queue)

    def sorted_by_severity(self) -> list[Patient]:
        """All waiting patients sorted by severity (descending)."""
        waiting = self.waiting_emergency() + self.waiting_normal()
        return sorted(waiting, key=lambda p: p.severity_score, reverse=True)

    def next_patient_id(self) -> str:
        """Suggest the next free ID like P107 (used by the GUI form)."""
        numbers = [
            int(p.patient_id[1:])
            for p in self.patients.values()
            if p.patient_id[1:].isdigit()
        ]
        return f"P{(max(numbers) + 1) if numbers else 101}"

    def statistics(self) -> dict:
        return {
            "waiting_emergency": len(self.emergency_queue),
            "waiting_normal": len(self.normal_queue),
            "total_registered": len(self.patients),
            "treated": len(self._treated),
        }


def load_sample_patients(system: TriageSystem) -> None:
    """Sample data so the demo shows the priority logic immediately."""
    samples = [
        Patient("P101", "Ahmed Raza", 45, "Mild fever", 92, 98, 3),
        Patient("P102", "Fatima Noor", 62, "Chest pain", 128, 89, 9),
        Patient("P103", "Ali Hassan", 30, "Sprained ankle", 80, 99, 4),
        Patient("P104", "Maryam Bibi", 78, "Breathing difficulty", 118, 86, 7),
        Patient("P105", "Usman Tariq", 25, "Head injury, unconscious", 55, 88, 0,
                conscious=False),
        Patient("P106", "Ayesha Khan", 19, "Stomach ache", 88, 97, 5),
    ]
    for patient in samples:
        system.admit(patient)
