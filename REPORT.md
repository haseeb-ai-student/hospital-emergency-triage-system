# Smart Hospital Emergency Triage System

**Course:** Data Structures
**Program:** BS Artificial Intelligence (3rd Semester)
**Student Name:** ____________________
**Roll Number:** ____________________
**Submitted to:** ____________________

---

## Abstract

In a hospital emergency department, patients arrive in random order, but
treatment must be given in order of medical urgency. This project,
the Smart Hospital Emergency Triage System, automates that decision.
When a patient is admitted, the system calculates a severity score from
the patient's vital signs using a rule-based model. Critical patients are
placed in a Priority Queue so that the most severe case is always treated
first, while stable patients wait in a normal first-come, first-served
Queue. A Hash Table provides instant patient lookup by ID, a Linked List
stores each patient's medical history, and a Stack supports undoing a
wrong admission. All data structures are implemented from scratch in
Python, and the system is verified with 12 unit tests.

## 1. Introduction

### 1.1 Problem statement

Emergency departments face a scheduling problem: arrival order and
medical urgency are unrelated. A patient with mild fever may arrive
before a patient with chest pain. Treating strictly in arrival order can
delay life-saving treatment, while deciding the order manually is slow
and error-prone under pressure.

### 1.2 Objectives

1. Automatically calculate a severity score for every patient.
2. Treat the most critical patient first, regardless of arrival order.
3. Keep stable patients in a fair first-come, first-served order.
4. Search any patient record instantly by ID.
5. Maintain a complete visit history for every patient.
6. Allow undoing an incorrect admission.

### 1.3 Scope

The system has three interfaces sharing the same logic: a browser
version (`index.html`) that runs live on GitHub Pages with no
installation, a Python Tkinter graphical interface (admission form,
colour-coded emergency and normal queues, search and history panel),
and a command-line menu. The Python version stores all data permanently
in a SQLite database file (`data/hospital.db`), so patients, queues and
history survive closing the program; the browser version stores data in
the browser's localStorage. It covers patient admission, severity scoring, queue
management, searching, history viewing, undo, and statistics. It is a
decision-support prototype, not a medical device; the scoring rules are
simplified for educational purposes.

## 2. Literature / Background

Triage is the process of sorting patients by urgency. Real systems such
as the Emergency Severity Index (ESI) classify patients into priority
levels using vital signs and symptoms. Computer science provides a
natural tool for this: the priority queue, in which elements are removed
in order of priority rather than arrival. A binary heap implements a
priority queue efficiently, giving O(log n) insertion and removal. Hash
tables are the standard structure for key-based lookup, and linked lists
suit records that grow over time, such as medical histories.

## 3. System Design

### 3.1 Architecture

The project is divided into three modules:

- `data_structures.py` - custom implementations of LinkedList, Queue,
  Stack, HashTable and PriorityQueue.
- `triage_system.py` - the `Patient` record, the severity scoring model,
  and the `TriageSystem` class that combines the structures.
- `main.py` - the command-line menu and an automatic demo mode.
- `app.py` - the Tkinter graphical user interface.
- `index.html` - the browser version, hosted live on GitHub Pages:
  https://haseeb-ai-student.github.io/hospital-emergency-triage-system/
- `storage.py` - the SQLite storage layer. Two tables are used:
  `patients` (vitals, severity, category, status, admission order) and
  `history` (one row per history entry, linked by patient ID). On
  startup the queues are rebuilt from the database in admission order,
  so the emergency heap and normal queue are restored exactly.

### 3.2 Severity scoring model

The score ranges from 0 to 100 and is the sum of points for abnormal
vitals:

| Factor | Condition | Points |
|---|---|---|
| Oxygen (SpO2) | below 85% / below 90% / below 95% | 45 / 35 / 15 |
| Heart rate | above 130 or below 40 | 30 |
| Heart rate | above 110 or below 50 | 20 |
| Heart rate | above 100 or below 60 | 10 |
| Pain level | 0-10 scale | pain x 2 (max 20) |
| Unconscious | yes | 35 |
| Age | below 5 or above 70 | 5 |

Categories: **Critical** (80+), **Emergency** (60-79), **Urgent**
(35-59), **Stable** (below 35). Patients scoring 60 or above enter the
emergency Priority Queue; the rest enter the normal Queue.

This rule-based model is deliberately explainable: every point can be
justified. In a BSAI context it is the baseline that a future
machine-learning model (trained on real patient data) would replace.

### 3.3 Data structure selection

| Requirement | Structure | Reason |
|---|---|---|
| Most critical first | Priority Queue (binary heap) | Always extracts the highest severity in O(log n) |
| Fair waiting line | Queue | FIFO matches first-come, first-served |
| Search by patient ID | Hash Table | Average O(1) lookup instead of O(n) scan |
| Growing visit history | Linked List | O(1) append, no fixed size |
| Undo last admission | Stack | LIFO naturally reverses the latest action |

## 4. Implementation

### 4.1 Priority Queue (binary heap)

Entries are stored as `(priority, sequence, patient)` in an array-based
binary min-heap. Because a higher severity must be extracted first, the
stored priority is `100 - severity`. The increasing sequence number
keeps the order stable: among equally severe patients, whoever arrived
first is treated first. Insertion bubbles the new element up;
extraction moves the last element to the root and bubbles it down.
Both operations are O(log n); peeking at the most critical patient
is O(1).

### 4.2 Queue

The normal queue is a linked list with front and rear pointers, so both
enqueue and dequeue are O(1). (Using a Python list and `pop(0)` would
make dequeue O(n) because every element shifts.)

### 4.3 Hash Table

Patient IDs are hashed into 64 buckets. Collisions are resolved by
separate chaining: each bucket holds a small list of key-value pairs.
Average search, insert and delete are O(1); the worst case is O(n) if
many IDs collide into one bucket.

### 4.4 Linked List and Stack

Each patient's history is a singly linked list with head and tail
pointers, giving O(1) append of a new visit. Admissions are pushed onto
a stack; undo pops the most recent admission and removes that patient
from whichever queue and from the hash table.

## 5. Testing

Twelve unit tests (`tests/test_triage_system.py`) verify:

- Priority queue ordering, including equal-priority stability
- Queue FIFO and stack LIFO behaviour
- Hash table insert, search, delete
- Linked list ordering
- A critical patient is treated before earlier stable patients
- Normal patients keep arrival order
- Duplicate patient IDs are rejected
- Undo removes the last admission
- Data survives a restart: patients, queue order, treated status and
  history are reloaded from the SQLite database
- Severity scoring gives a healthy patient a low score and an
  unconscious critical patient the maximum score

All 12 tests pass (`python -m unittest discover tests`).

## 6. Results / Demo

Six sample patients arrive in the order P101-P106. The system treats
them in this order:

1. Usman Tariq - head injury, unconscious - severity 80 (Critical)
2. Maryam Bibi - breathing difficulty - severity 74 (Emergency)
3. Fatima Noor - chest pain - severity 73 (Emergency)
4. Ahmed Raza - mild fever - severity 6 (Stable)
5. Ali Hassan - sprained ankle - severity 8 (Stable)
6. Ayesha Khan - stomach ache - severity 10 (Stable)

The unconscious patient arrived fifth but was treated first, which is
exactly the real-life behaviour the system was designed for.

## 7. Complexity Analysis

| Operation | Structure | Time complexity |
|---|---|---|
| Admit emergency patient | Priority Queue insert | O(log n) |
| Admit stable patient | Queue enqueue | O(1) |
| Treat next patient | Heap extract-min / dequeue | O(log n) / O(1) |
| Search by ID | Hash Table | O(1) average, O(n) worst |
| Add history visit | Linked List append | O(1) |
| Undo admission | Stack pop + removals | O(n) worst case |
| List by severity | Sorting | O(n log n) |

Space complexity is O(n) for n registered patients.

## 8. Limitations

- The severity rules are simplified and not clinically validated.
- The database is a single local file; there is no multi-user or
  network access, so two computers cannot share live data.

## 9. Future Work

- Train an ML model on patient data to predict severity (BSAI direction).
- Add doctor and bed allocation, modelling hospital departments as a
  graph and referrals as edges.
- Connect the browser version to a shared cloud database so multiple
  hospital desks can share live data.

## 10. Conclusion

The Smart Hospital Emergency Triage System shows how classic data
structures solve a real problem: a priority queue guarantees the most
critical patient is treated first, a queue keeps stable patients in a
fair order, a hash table makes records instantly searchable, a linked
list preserves history, and a stack makes mistakes reversible. Choosing
the right structure for each requirement is what makes the system both
correct and efficient.

## References

1. Cormen, T. H., Leiserson, C. E., Rivest, R. L., & Stein, C.
   *Introduction to Algorithms*, MIT Press. (Heaps, hash tables, queues.)
2. Emergency Nurses Association. *Emergency Severity Index (ESI)
   Implementation Handbook*. (Triage categories and vital-sign criteria.)
3. Python Software Foundation. *Python 3 Documentation*.
   https://docs.python.org/3/
