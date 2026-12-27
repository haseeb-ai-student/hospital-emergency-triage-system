# Smart Hospital Emergency Triage System

A Data Structures project that solves a real-life problem: in a hospital
emergency department, the most critical patient must be treated first,
not simply the patient who arrived first.

## How it works

1. When a patient is admitted, a **rule-based severity score (0-100)** is
   calculated from their vitals: oxygen level, heart rate, pain level,
   consciousness and age.
2. Patients with severity **60 or above** enter a **Priority Queue**
   (binary heap), so the most critical patient is always treated first.
3. Stable patients enter a normal **Queue** (first come, first served).
4. Every patient is stored in a **Hash Table** for instant lookup by ID.
5. Each patient's visit history is kept in a **Linked List**.
6. A **Stack** remembers recent admissions, so a wrong entry can be undone.

All data structures are implemented from scratch in `data_structures.py`.

## Data structures used

| Structure | Where it is used | Key operation complexity |
|---|---|---|
| Priority Queue (binary heap) | Emergency patients by severity | insert / extract-min: O(log n) |
| Queue (linked list) | Stable patients in arrival order | enqueue / dequeue: O(1) |
| Hash Table (separate chaining) | Patient lookup by ID | average O(1) |
| Linked List | Patient medical history | append: O(1) |
| Stack | Undo last admission | push / pop: O(1) |
| Sorting | Waiting patients by severity | O(n log n) |

## Live Demo (runs in the browser)

**https://haseeb-ai-student.github.io/hospital-emergency-triage-system/**

The browser version (`index.html`) needs no installation — open the link
and it runs. It uses the same severity rules and queues as the Python
version, and saves data in the browser's localStorage.

## Project documents

- 📄 [Project Report (Word)](Project_Report.docx)
- 📄 [Project Report (PDF)](Project_Report.pdf)
- 📄 [Project Report (Markdown)](docs/REPORT.md)
- 🎓 [Viva Questions & Answers](docs/VIVA_QA.md)

## Run it

```bash
python app.py           # graphical interface (recommended)
python main.py          # interactive menu in the terminal
python main.py --demo   # automatic demonstration
python -m unittest discover tests   # run the 12 unit tests
```

## Where is the data stored?

All patients, queues and history are stored permanently in a **SQLite
database file: `data/hospital.db`** inside the project folder. SQLite is
built into Python, so no database server is needed. Closing and reopening
the app reloads every patient exactly where they were. Copying the
`hospital.db` file is a complete backup; deleting it resets the system
(six sample patients load again on the next first run).

No external libraries are required; only Python 3.10+.

## Project structure

```
hospital-emergency-triage-system/
├── index.html           # browser version (GitHub Pages live demo)
├── Project_Report.docx  # project report (Word)
├── Project_Report.pdf   # project report (PDF)
├── app.py               # graphical user interface (Tkinter)
├── main.py              # command-line menu and demo
├── storage.py           # SQLite storage layer (data/hospital.db)
├── triage_system.py     # Patient, severity scoring, TriageSystem logic
├── data_structures.py   # LinkedList, Queue, Stack, HashTable, PriorityQueue
├── tests/
│   └── test_triage_system.py
├── docs/
│   ├── REPORT.md        # full project report
│   └── VIVA_QA.md       # viva questions and answers
└── README.md
```

## Sample output (demo)

Six patients arrive in order P101 to P106, but treatment order is decided
by severity: the unconscious head-injury patient (severity 80, Critical)
is treated first, then breathing difficulty (74), then chest pain (73),
and finally the stable patients in arrival order.

## Future work

- Replace the rule-based severity score with a trained ML model (BSAI).
- Add doctor/bed allocation using a graph of hospital departments.
