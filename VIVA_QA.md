# Viva Questions and Answers

Smart Hospital Emergency Triage System - Data Structures project.
Read these until you can explain each answer in your own words.

## Project basics

**Q1. What real-life problem does your project solve?**
In an emergency department, patients arrive in random order, but the most
critical patient must be treated first. My system scores every patient's
severity from their vitals and automatically decides the treatment order.

**Q2. Why is this a data structures project?**
Because every feature is built on a specific structure: a priority queue
for emergency order, a queue for stable patients, a hash table for ID
lookup, a linked list for history, and a stack for undo. All of them are
implemented from scratch.

**Q3. Where is the AI in a BSAI student's project?**
The severity score is a rule-based decision model: abnormal vitals add
points. It is explainable, and it is the baseline that a trained ML model
would replace in future work.

## Priority Queue / Heap

**Q4. Why a priority queue and not a normal queue for emergency patients?**
A normal queue is FIFO - it treats whoever arrived first. Emergency care
needs highest-severity-first, which is exactly what a priority queue does.

**Q5. How is your priority queue implemented?**
As a binary min-heap stored in an array. Each entry is
`(priority, sequence, patient)`. Since higher severity must come out
first, priority is stored as `100 - severity`. The sequence number makes
equal-severity patients come out in arrival order.

**Q6. What are the complexities?**
Insert O(log n), extract-min O(log n), peek O(1). Building the order by
sorting on every admission would cost O(n log n) each time, so the heap
is much more efficient.

**Q7. How do insert and extract work in a heap?**
Insert appends at the end and bubbles up, swapping with the parent while
the child is smaller. Extract removes the root, moves the last element to
the root, and bubbles it down to restore the heap property.

**Q8. Why not use Python's built-in `heapq`?**
`heapq` would work, but implementing the heap myself demonstrates the
data structure, which is the point of the course project.

## Queue

**Q9. Why a linked-list queue instead of a Python list?**
With a list, `pop(0)` shifts every remaining element, so dequeue is
O(n). A linked list with front and rear pointers makes both enqueue and
dequeue O(1).

**Q10. Queue vs priority queue - one-line difference?**
Queue removes in arrival order (FIFO); priority queue removes in
priority order.

## Hash Table

**Q11. Why a hash table for patient records?**
Searching a list by ID is O(n). A hash table gives average O(1) lookup,
which matters when a hospital has thousands of records.

**Q12. How do you handle collisions?**
Separate chaining: each bucket holds a small list of key-value pairs.
If two IDs hash to the same bucket, both are stored in that bucket's
list and searched linearly within the bucket.

**Q13. Worst case of a hash table?**
O(n), if all keys collide into one bucket and it degenerates into a
linked list. A good hash function and enough buckets keep this rare.

## Linked List and Stack

**Q14. Why a linked list for medical history?**
History only grows, one visit at a time, and we never need random
access to the middle. A linked list with a tail pointer appends in
O(1) and has no fixed size.

**Q15. Why a stack for undo?**
Undo must reverse the most recent action first - that is LIFO, which is
exactly stack behaviour. Each admission pushes the patient ID; undo
pops it and removes the patient from their queue and the hash table.

## Scoring and design

**Q16. How is severity calculated?**
Points for abnormal oxygen, heart rate, pain, unconsciousness and age,
capped at 100. For example, oxygen below 90% adds 35, unconsciousness
adds 35, pain adds up to 20. Score 60+ goes to the emergency queue.

**Q17. What if two patients have the same severity?**
The one who arrived first is treated first, because the heap entry
includes an increasing sequence number as a tie-breaker.

**Q18. What happens with a duplicate patient ID?**
Admission is rejected with an error, because the hash table already
contains that ID. IDs must be unique, like real hospital MR numbers.

**Q19. What is the overall space complexity?**
O(n) for n patients - each patient is stored once in the hash table and
referenced from one queue.

## Limitations and future work

**Q20. What are the limitations?**
The scoring rules are simplified and not clinically validated, data is
in memory only, and there is no GUI.

**Q21. How would you improve it?**
Train an ML model for severity prediction, store records in a database,
add doctor/bed allocation with a graph of departments, and build a GUI.

## UI and data storage

**Q22. Where is the data stored?**
In a SQLite database file, `data/hospital.db`, inside the project
folder. SQLite is built into Python, so no database server is needed.
There are two tables: `patients` and `history`.

**Q23. What happens when the program is closed and reopened?**
On startup the system loads every patient from the database in admission
order and rebuilds the emergency priority queue, the normal queue, the
hash table and the treated list, so everything continues exactly where
it left off.

**Q24. Why SQLite and not a text/JSON file?**
SQLite gives structured tables, safe updates and fast queries, and it is
still just one file that is easy to copy as a backup. A JSON file would
need the whole file rewritten on every change.

**Q25. Which library is the GUI built with, and why?**
Tkinter, because it ships with Python - the project runs anywhere with
zero installation. The GUI has an admission form, colour-coded emergency
and normal queues, treat/undo buttons, and a search/history panel.

## Demo tip

Open the GUI with `python app.py` (or run `python main.py --demo`) and point out: "Usman arrived fifth but was
treated first because he was unconscious with severity 80 - that is the
priority queue working." Then admit a new critical patient live from the
menu and show them jumping to the front of the emergency queue.
