"""Custom data structures used by the Hospital Emergency Triage System.

These are implemented from scratch (instead of only using built-in
containers) so that each structure can be explained and defended in a viva:

- LinkedList      -> a patient's medical history (visits added over time)
- Queue           -> normal (non-critical) patients, first come first served
- Stack           -> undo history of recent admissions
- HashTable       -> patient lookup by ID in (average) O(1) time
- PriorityQueue   -> emergency patients ordered by severity (binary heap)
"""

from __future__ import annotations

from typing import Any, Iterator, Optional


# ---------------------------------------------------------------------------
# Linked List
# ---------------------------------------------------------------------------
class _Node:
    __slots__ = ("value", "next")

    def __init__(self, value: Any) -> None:
        self.value = value
        self.next: Optional["_Node"] = None


class LinkedList:
    """Singly linked list. Appending a visit is O(1) with a tail pointer."""

    def __init__(self) -> None:
        self._head: Optional[_Node] = None
        self._tail: Optional[_Node] = None
        self._size = 0

    def append(self, value: Any) -> None:
        node = _Node(value)
        if self._tail is None:
            self._head = self._tail = node
        else:
            self._tail.next = node
            self._tail = node
        self._size += 1

    def __iter__(self) -> Iterator[Any]:
        current = self._head
        while current is not None:
            yield current.value
            current = current.next

    def __len__(self) -> int:
        return self._size

    def to_list(self) -> list:
        return list(self)


# ---------------------------------------------------------------------------
# Queue (FIFO), built on a linked list so dequeue is O(1)
# ---------------------------------------------------------------------------
class Queue:
    """First-in, first-out queue used for normal (non-critical) patients."""

    def __init__(self) -> None:
        self._front: Optional[_Node] = None
        self._rear: Optional[_Node] = None
        self._size = 0

    def enqueue(self, value: Any) -> None:
        node = _Node(value)
        if self._rear is None:
            self._front = self._rear = node
        else:
            self._rear.next = node
            self._rear = node
        self._size += 1

    def dequeue(self) -> Any:
        if self._front is None:
            raise IndexError("dequeue from an empty queue")
        value = self._front.value
        self._front = self._front.next
        if self._front is None:
            self._rear = None
        self._size -= 1
        return value

    def peek(self) -> Any:
        if self._front is None:
            raise IndexError("peek from an empty queue")
        return self._front.value

    def remove(self, value: Any) -> bool:
        """Remove the first occurrence of value. Returns True if removed."""
        previous = None
        current = self._front
        while current is not None:
            if current.value == value:
                if previous is None:
                    self._front = current.next
                else:
                    previous.next = current.next
                if current is self._rear:
                    self._rear = previous
                self._size -= 1
                return True
            previous, current = current, current.next
        return False

    def __iter__(self) -> Iterator[Any]:
        current = self._front
        while current is not None:
            yield current.value
            current = current.next

    def __len__(self) -> int:
        return self._size

    def is_empty(self) -> bool:
        return self._size == 0


# ---------------------------------------------------------------------------
# Stack (LIFO), used for undo
# ---------------------------------------------------------------------------
class Stack:
    """Last-in, first-out stack used to undo the most recent admission."""

    def __init__(self) -> None:
        self._items: list = []

    def push(self, value: Any) -> None:
        self._items.append(value)

    def pop(self) -> Any:
        if not self._items:
            raise IndexError("pop from an empty stack")
        return self._items.pop()

    def peek(self) -> Any:
        if not self._items:
            raise IndexError("peek from an empty stack")
        return self._items[-1]

    def __len__(self) -> int:
        return len(self._items)

    def is_empty(self) -> bool:
        return not self._items


# ---------------------------------------------------------------------------
# Hash Table with separate chaining, used for patient lookup by ID
# ---------------------------------------------------------------------------
class HashTable:
    """Hash table mapping patient ID -> patient record.

    Collisions are handled with separate chaining (each bucket holds a
    small list). Average search/insert/delete time is O(1); the worst case
    is O(n) if many keys collide into the same bucket.
    """

    def __init__(self, capacity: int = 64) -> None:
        self._capacity = capacity
        self._buckets: list[list[tuple[Any, Any]]] = [[] for _ in range(capacity)]
        self._size = 0

    def _index(self, key: Any) -> int:
        return hash(key) % self._capacity

    def put(self, key: Any, value: Any) -> None:
        bucket = self._buckets[self._index(key)]
        for i, (existing_key, _) in enumerate(bucket):
            if existing_key == key:
                bucket[i] = (key, value)
                return
        bucket.append((key, value))
        self._size += 1

    def get(self, key: Any, default: Any = None) -> Any:
        for existing_key, value in self._buckets[self._index(key)]:
            if existing_key == key:
                return value
        return default

    def remove(self, key: Any) -> bool:
        bucket = self._buckets[self._index(key)]
        for i, (existing_key, _) in enumerate(bucket):
            if existing_key == key:
                del bucket[i]
                self._size -= 1
                return True
        return False

    def __contains__(self, key: Any) -> bool:
        return self.get(key) is not None

    def __len__(self) -> int:
        return self._size

    def values(self) -> list:
        return [value for bucket in self._buckets for _, value in bucket]


# ---------------------------------------------------------------------------
# Priority Queue implemented as a binary min-heap
# ---------------------------------------------------------------------------
class PriorityQueue:
    """Min-heap priority queue.

    Each entry is stored as (priority, sequence, value). A smaller priority
    number means "more urgent", so the most critical patient is always at
    the top. The increasing sequence number keeps the order stable: among
    patients with equal priority, whoever arrived first is treated first.

    insert: O(log n)   extract-min: O(log n)   peek: O(1)
    """

    def __init__(self) -> None:
        self._heap: list[tuple[float, int, Any]] = []
        self._sequence = 0

    def insert(self, priority: float, value: Any) -> None:
        self._heap.append((priority, self._sequence, value))
        self._sequence += 1
        self._bubble_up(len(self._heap) - 1)

    def extract_min(self) -> Any:
        if not self._heap:
            raise IndexError("extract_min from an empty priority queue")
        top = self._heap[0][2]
        last = self._heap.pop()
        if self._heap:
            self._heap[0] = last
            self._bubble_down(0)
        return top

    def peek(self) -> Any:
        if not self._heap:
            raise IndexError("peek from an empty priority queue")
        return self._heap[0][2]

    def remove(self, value: Any) -> bool:
        """Remove a value wherever it sits in the heap (used by undo)."""
        for i, (_, _, item) in enumerate(self._heap):
            if item == value:
                last = self._heap.pop()
                if i < len(self._heap):
                    self._heap[i] = last
                    self._bubble_up(i)
                    self._bubble_down(i)
                return True
        return False

    def sorted_items(self) -> list:
        """All values in the order they would be treated (for display)."""
        return [value for _, _, value in sorted(self._heap)]

    def _bubble_up(self, index: int) -> None:
        while index > 0:
            parent = (index - 1) // 2
            if self._heap[index][:2] < self._heap[parent][:2]:
                self._heap[index], self._heap[parent] = (
                    self._heap[parent],
                    self._heap[index],
                )
                index = parent
            else:
                break

    def _bubble_down(self, index: int) -> None:
        size = len(self._heap)
        while True:
            smallest = index
            left, right = 2 * index + 1, 2 * index + 2
            if left < size and self._heap[left][:2] < self._heap[smallest][:2]:
                smallest = left
            if right < size and self._heap[right][:2] < self._heap[smallest][:2]:
                smallest = right
            if smallest == index:
                break
            self._heap[index], self._heap[smallest] = (
                self._heap[smallest],
                self._heap[index],
            )
            index = smallest

    def __len__(self) -> int:
        return len(self._heap)

    def is_empty(self) -> bool:
        return not self._heap
