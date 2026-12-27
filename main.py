"""Command-line interface for the Smart Hospital Emergency Triage System.

Run:  python main.py          (interactive menu, sample patients loaded)
      python main.py --demo   (non-interactive demonstration)
"""

from __future__ import annotations

import sys

from storage import Storage
from triage_system import Patient, TriageSystem, load_sample_patients


def print_waiting(system: TriageSystem) -> None:
    print("\n--- Emergency queue (most critical first) ---")
    emergency = system.waiting_emergency()
    if not emergency:
        print("  (empty)")
    for i, patient in enumerate(emergency, 1):
        print(f"  {i}. {patient.summary()}")

    print("\n--- Normal queue (first come, first served) ---")
    normal = system.waiting_normal()
    if not normal:
        print("  (empty)")
    for i, patient in enumerate(normal, 1):
        print(f"  {i}. {patient.summary()}")


def demo() -> None:
    system = TriageSystem()
    load_sample_patients(system)

    print("=" * 70)
    print("SMART HOSPITAL EMERGENCY TRIAGE SYSTEM - DEMO")
    print("=" * 70)
    print("\nSix patients arrived in this order: P101, P102, P103, P104, P105, P106")
    print("But treatment order is decided by severity, not arrival:")
    print_waiting(system)

    print("\n--- Treating patients one by one ---")
    while True:
        patient = system.treat_next()
        if patient is None:
            break
        print(f"  Treating {patient.name} ({patient.category}, "
              f"severity {patient.severity_score})")

    print("\nAll patients treated. Statistics:", system.statistics())


def ask_int(prompt: str, low: int, high: int) -> int:
    while True:
        try:
            value = int(input(prompt))
            if low <= value <= high:
                return value
            print(f"  Please enter a value between {low} and {high}.")
        except ValueError:
            print("  Please enter a whole number.")


def admit_from_input(system: TriageSystem) -> None:
    print("\n--- Admit a new patient ---")
    patient_id = input("Patient ID (e.g. P107): ").strip()
    name = input("Name: ").strip()
    age = ask_int("Age: ", 0, 120)
    complaint = input("Complaint: ").strip()
    heart_rate = ask_int("Heart rate (bpm): ", 20, 220)
    oxygen = ask_int("Oxygen level SpO2 (%): ", 50, 100)
    pain = ask_int("Pain level (0-10): ", 0, 10)
    conscious = input("Conscious? (y/n): ").strip().lower() != "n"

    try:
        patient = system.admit(Patient(
            patient_id, name, age, complaint, heart_rate, oxygen, pain,
            conscious=conscious,
        ))
    except ValueError as error:
        print("  Error:", error)
        return
    print(f"  Admitted: {patient.summary()}")
    queue = "EMERGENCY" if patient.severity_score >= 60 else "normal"
    print(f"  Placed in the {queue} queue.")


def menu() -> None:
    storage = Storage()
    first_run = storage.is_empty()
    system = TriageSystem(storage=storage)
    if first_run:
        load_sample_patients(system)
    print("Smart Hospital Emergency Triage System")
    print("(data is saved in data/hospital.db and reloads on startup)")

    while True:
        print("\n1. Admit a patient")
        print("2. View waiting queues")
        print("3. Treat next patient")
        print("4. Search patient by ID")
        print("5. View patient history")
        print("6. Undo last admission")
        print("7. Statistics")
        print("0. Exit")
        choice = input("Choose an option: ").strip()

        if choice == "1":
            admit_from_input(system)
        elif choice == "2":
            print_waiting(system)
        elif choice == "3":
            patient = system.treat_next()
            print(f"\n  Now treating: {patient.summary()}" if patient
                  else "\n  No patients are waiting.")
        elif choice == "4":
            patient = system.search(input("Patient ID: ").strip())
            print(f"\n  {patient.summary()}" if patient
                  else "\n  Patient not found.")
        elif choice == "5":
            patient = system.search(input("Patient ID: ").strip())
            if patient:
                print(f"\n  History of {patient.name}:")
                for visit in patient.history:
                    print(f"   - {visit}")
            else:
                print("\n  Patient not found.")
        elif choice == "6":
            patient = system.undo_last_admission()
            print(f"\n  Removed admission of {patient.name} ({patient.patient_id})."
                  if patient else "\n  Nothing to undo.")
        elif choice == "7":
            print("\n ", system.statistics())
        elif choice == "0":
            print("Goodbye.")
            break
        else:
            print("  Invalid option, try again.")


if __name__ == "__main__":
    if "--demo" in sys.argv:
        demo()
    else:
        menu()
