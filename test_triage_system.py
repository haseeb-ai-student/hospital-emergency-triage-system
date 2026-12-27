"""Unit tests. Run from the project root:  python -m pytest
(or without pytest:  python -m unittest discover tests)"""

import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from data_structures import HashTable, LinkedList, PriorityQueue, Queue, Stack
from storage import Storage
from triage_system import Patient, TriageSystem, calculate_severity


class TestDataStructures(unittest.TestCase):
    def test_priority_queue_orders_by_priority_then_arrival(self):
        pq = PriorityQueue()
        pq.insert(50, "medium")
        pq.insert(10, "critical")
        pq.insert(10, "critical-2")   # same priority: first in, first out
        pq.insert(90, "stable")
        self.assertEqual(
            [pq.extract_min() for _ in range(4)],
            ["critical", "critical-2", "medium", "stable"],
        )

    def test_queue_is_fifo(self):
        queue = Queue()
        for item in ["a", "b", "c"]:
            queue.enqueue(item)
        self.assertEqual([queue.dequeue() for _ in range(3)], ["a", "b", "c"])

    def test_stack_is_lifo(self):
        stack = Stack()
        stack.push(1)
        stack.push(2)
        self.assertEqual(stack.pop(), 2)
        self.assertEqual(stack.pop(), 1)

    def test_hash_table_put_get_remove(self):
        table = HashTable()
        table.put("P1", "Ahmed")
        table.put("P2", "Fatima")
        self.assertEqual(table.get("P1"), "Ahmed")
        self.assertIn("P2", table)
        self.assertTrue(table.remove("P1"))
        self.assertIsNone(table.get("P1"))

    def test_linked_list_keeps_order(self):
        history = LinkedList()
        history.append("visit 1")
        history.append("visit 2")
        self.assertEqual(history.to_list(), ["visit 1", "visit 2"])


class TestTriageSystem(unittest.TestCase):
    def setUp(self):
        self.system = TriageSystem()
        self.system.admit(Patient("P1", "Stable Sam", 30, "Mild fever", 85, 98, 2))
        self.system.admit(Patient("P2", "Critical Cora", 60, "Chest pain", 135, 84, 10))
        self.system.admit(Patient("P3", "Normal Ned", 40, "Sprain", 80, 99, 3))

    def test_critical_patient_is_treated_first(self):
        self.assertEqual(self.system.treat_next().patient_id, "P2")

    def test_normal_patients_keep_arrival_order(self):
        self.system.treat_next()  # critical patient
        self.assertEqual(self.system.treat_next().patient_id, "P1")
        self.assertEqual(self.system.treat_next().patient_id, "P3")
        self.assertIsNone(self.system.treat_next())

    def test_search_by_id(self):
        self.assertEqual(self.system.search("P3").name, "Normal Ned")
        self.assertIsNone(self.system.search("P99"))

    def test_duplicate_id_is_rejected(self):
        with self.assertRaises(ValueError):
            self.system.admit(Patient("P1", "Copy", 20, "Fever", 80, 99, 1))

    def test_undo_removes_last_admission(self):
        removed = self.system.undo_last_admission()
        self.assertEqual(removed.patient_id, "P3")
        self.assertIsNone(self.system.search("P3"))

    def test_severity_score_rewards_danger_signs(self):
        healthy = Patient("X1", "Healthy", 25, "Checkup", 72, 99, 0)
        critical = Patient("X2", "Critical", 25, "Collapse", 140, 80, 10,
                           conscious=False)
        self.assertLess(calculate_severity(healthy), 35)
        self.assertEqual(calculate_severity(critical), 100)


class TestPersistence(unittest.TestCase):
    def test_data_survives_restart(self):
        import tempfile

        with tempfile.TemporaryDirectory() as folder:
            db_path = os.path.join(folder, "hospital.db")

            system = TriageSystem(storage=Storage(db_path))
            system.admit(Patient("P1", "Stable Sam", 30, "Mild fever", 85, 98, 2))
            system.admit(Patient("P2", "Critical Cora", 60, "Chest pain",
                                 135, 84, 10))
            system.treat_next()  # treats the critical patient

            # Simulate closing and reopening the program.
            reopened = TriageSystem(storage=Storage(db_path))
            self.assertEqual(
                [p.patient_id for p in reopened.waiting_normal()], ["P1"]
            )
            self.assertEqual(reopened.statistics()["treated"], 1)
            self.assertEqual(reopened.search("P2").name, "Critical Cora")
            self.assertGreaterEqual(len(reopened.search("P2").history), 2)


if __name__ == "__main__":
    unittest.main()
