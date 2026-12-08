"""
FlowMind - DSA Engine
=====================

FlowMind turns your lecture slides into study notes, tests you on them and
tracks your progress. Every data structure and algorithm it uses lives in
this file (plus one in the frontend), and each one powers something you can
see in the app:

    #  Name               Data structure / algorithm   Where you see it
    -  -----------------  ---------------------------  ------------------------------
    1  ActivityLog        Singly linked list           Progress -> "Recent activity"
    2  UndoStack          Stack (LIFO)                 Notes -> "Undo" after a delete
    3  InvertedIndex      Hash map (word -> notes)     Notes -> search box
    4  merge_sort         Merge sort (divide & conq.)  Notes -> "Sort by"
    5  revise_next        Min-heap (priority queue)    Progress -> "Revise next"
    6  Queue              Queue (FIFO)                 Test -> wrong answers come back
                          (frontend/src/lib/queue.ts)

No web or database code here, so you can read and test it on its own:

    python algorithms.py        (runs the self-test at the bottom)

Big-O cheat sheet:

    Linked list append ........ O(1)       (we keep a pointer to the tail)
    Stack push / pop .......... O(1)
    Inverted index build ...... O(W)       W = words in all notes
    Inverted index search ..... O(k x p)   k = search words, p = notes per word
    Merge sort ................ O(n log n) always, and stable
    Revise next (heap) ........ O(n + k log n)  for the k weakest of n notes
"""

import heapq
import re
from typing import Any, Callable


# =====================================================================
# DSA 1: SINGLY LINKED LIST  ->  recent activity
# =====================================================================
#
# Every time you make notes, take a test or delete a note, main.py appends
# an activity. Each activity is a NODE that points to the NEXT node:
#
#     head                                         tail
#      |                                            |
#      v                                            v
#   [Made notes #1] --> [Test on #1: 8/10] --> [Deleted #2] --> None
#
# Why keep a `tail` pointer? Without it, every append would have to walk
# from the head to the end first (O(n)). With it, we jump straight there: O(1).
#
# The list lives in memory, so it starts empty when the backend restarts.
# (Your notes and test scores are safe in the database.)


class ActivityNode:
    """One node: the activity + a pointer to the next node."""

    def __init__(self, data: dict):
        self.data = data
        self.next = None


class ActivityLog:
    """Singly linked list of activities, oldest first."""

    def __init__(self):
        self.head = None    # first (oldest) node
        self.tail = None    # last (newest) node
        self.length = 0

    def append(self, activity: dict):
        """Add at the END. O(1)."""
        node = ActivityNode(activity)
        if self.head is None:          # empty list: first node is also the last
            self.head = node
            self.tail = node
        else:                          # link the old last node to the new one
            self.tail.next = node
            self.tail = node
        self.length += 1

    def to_list(self) -> list[dict]:
        """Walk from head to tail. O(n)."""
        result = []
        current = self.head
        while current is not None:
            result.append(current.data)
            current = current.next     # follow the pointer
        return result

    def __len__(self):
        return self.length


# =====================================================================
# DSA 2: STACK (LIFO = Last In, First Out)  ->  undo a delete
# =====================================================================
#
# Like a pile of plates: you can only put a plate on top (push) or take the
# top plate (pop). When you delete a note, its full copy is PUSHED. "Undo"
# POPS the most recent one and puts it back. Delete A, then B: undo gives
# back B first, then A.
#
#     top --> [note B] --> [note A] --> None
#
# Built from linked nodes (no Python list). push and pop are O(1).
# MAX_SIZE keeps memory small: the oldest entries are dropped.


class StackNode:
    def __init__(self, value: Any, below=None):
        self.value = value
        self.below = below     # the node underneath


class UndoStack:
    MAX_SIZE = 20

    def __init__(self):
        self.top = None
        self.size = 0

    def push(self, value: Any):
        """Put on top. O(1)."""
        self.top = StackNode(value, self.top)
        self.size += 1
        if self.size > self.MAX_SIZE:
            self._drop_bottom()

    def pop(self) -> Any:
        """Take the top value off. O(1). Raises IndexError when empty."""
        if self.top is None:
            raise IndexError("Nothing to undo.")
        value = self.top.value
        self.top = self.top.below
        self.size -= 1
        return value

    def peek(self) -> Any:
        return self.top.value if self.top is not None else None

    def is_empty(self) -> bool:
        return self.top is None

    def _drop_bottom(self):
        """Forget the oldest entry (walks to the bottom, rare: only past MAX_SIZE)."""
        current = self.top
        while current.below is not None and current.below.below is not None:
            current = current.below
        current.below = None
        self.size -= 1

    def __len__(self):
        return self.size


# =====================================================================
# DSA 3: INVERTED INDEX (HASH MAP)  ->  search your notes
# =====================================================================
#
# Searching the slow way means reading every note for every search. An
# INVERTED INDEX reads them ONCE and remembers, for every word, which notes
# contain it and how often. Search engines work this way.
#
#     index = {                               (a Python dict = hash map)
#         "stack":     {3: 4, 7: 1},          word -> {note id: times it appears}
#         "recursion": {3: 2},
#     }
#
# Searching "stack recursion":
#   1. look up each word: O(1) on average     stack -> {3, 7}   recursion -> {3}
#   2. keep notes that contain EVERY word (set intersection)    -> {3}
#   3. score = how often the words appear (4 + 2 = 6), best first

STOP_WORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "in", "is",
    "it", "of", "on", "or", "that", "the", "this", "to", "was", "with",
}


class InvertedIndex:
    """word -> {note id: count}."""

    def __init__(self):
        self.index: dict[str, dict[int, int]] = {}

    @staticmethod
    def words(text: str) -> list[str]:
        """Lowercase words and numbers, without very common words like "the"."""
        return [w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP_WORDS and len(w) > 1]

    def add(self, note_id: int, text: str):
        """Index every word of one note. O(words in the note)."""
        for word in self.words(text):
            postings = self.index.setdefault(word, {})
            postings[note_id] = postings.get(note_id, 0) + 1

    def search(self, query: str) -> list[tuple[int, int]]:
        """Notes containing ALL query words, as (note id, score), best first."""
        query_words = list(dict.fromkeys(self.words(query)))
        if not query_words:
            return []

        # Start from the rarest word: the smallest set to intersect.
        postings = sorted((self.index.get(w, {}) for w in query_words), key=len)
        matches = set(postings[0])
        for other in postings[1:]:
            matches &= set(other)
            if not matches:
                return []

        scored = [(note_id, sum(p[note_id] for p in postings)) for note_id in matches]
        scored.sort(key=lambda item: (-item[1], item[0]))
        return scored

    def __len__(self):
        return len(self.index)


# =====================================================================
# DSA 4: MERGE SORT  ->  "Sort by" on the Notes tab
# =====================================================================
#
# Divide and conquer:
#   1. DIVIDE:  split the list in two halves
#   2. CONQUER: sort each half (by calling merge_sort again: recursion)
#   3. COMBINE: merge the two sorted halves into one sorted list
#
#     [5, 2, 8, 1]
#     [5, 2]   [8, 1]          divide
#     [5][2]   [8][1]          divide until single items (already sorted)
#     [2, 5]   [1, 8]          merge pairs
#     [1, 2, 5, 8]             merge halves
#
# Merging two sorted lists: compare the front items, take the smaller one,
# repeat. Time O(n log n) in every case; extra memory O(n).
# It is STABLE: equal items keep their original order, so notes with the
# same course stay newest-first.


def merge_sort(items: list, key: Callable[[Any], Any], reverse: bool = False) -> list:
    """Return a NEW sorted list. `key` picks what to compare (e.g. the title)."""
    if len(items) <= 1:
        return list(items)                      # 0 or 1 item: already sorted

    middle = len(items) // 2
    left = merge_sort(items[:middle], key, reverse)     # sort each half
    right = merge_sort(items[middle:], key, reverse)
    return _merge(left, right, key, reverse)


def _merge(left: list, right: list, key: Callable[[Any], Any], reverse: bool) -> list:
    """Merge two sorted lists into one sorted list. O(len(left) + len(right))."""
    merged = []
    i = j = 0
    while i < len(left) and j < len(right):
        a, b = key(left[i]), key(right[j])
        # Take from the left on a tie: that keeps the sort stable.
        take_left = a >= b if reverse else a <= b
        if take_left:
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1
    merged.extend(left[i:])                     # one side may have items left
    merged.extend(right[j:])
    return merged


# =====================================================================
# DSA 5: MIN-HEAP (PRIORITY QUEUE)  ->  "Revise next"
# =====================================================================
#
# Which notes should you revise first? The ones you know LEAST. Each note
# gets a priority:
#
#     never tested                     -> 0     (most urgent: no idea yet)
#     tested                           -> best score in percent (0..100)
#
# A MIN-HEAP always keeps the SMALLEST priority at the top, so popping k
# times gives the k weakest notes. Ties: the note tested longest ago first.
#
#     heapify (build the heap) ... O(n)
#     pop the top k times ........ O(k log n)
#
# Example: Recursion 40%, Stacks 90%, Graphs (never tested)
#     heap top -> Graphs (0), then Recursion (40), then Stacks (90)


def revise_next(notes: list[dict[str, Any]], k: int = 3) -> list[dict[str, Any]]:
    """
    The k notes to revise first. Each note dict needs: id, best_score (percent
    or None) and last_tested (ISO date string or None).
    """
    heap = []
    for note in notes:
        score = note.get("best_score")
        priority = 0 if score is None else score
        last = note.get("last_tested") or ""          # "" sorts first = longest ago
        heap.append((priority, last, note["id"], note))
    heapq.heapify(heap)                               # O(n)

    result = []
    while heap and len(result) < k:
        _, _, _, note = heapq.heappop(heap)           # smallest priority first
        result.append(note)
    return result


# =====================================================================
# DSA SELF-TEST   (run:  python algorithms.py)
# =====================================================================

if __name__ == "__main__":
    print("FLOWMIND DSA ENGINE TEST")
    print("=" * 40)

    print("\n1. Linked list (activity):")
    log = ActivityLog()
    log.append({"action": "Made notes", "note_id": 1})
    log.append({"action": "Took a test", "note_id": 1})
    print(log.to_list(), "| length:", len(log))
    assert len(log) == 2 and log.to_list()[0]["action"] == "Made notes"

    print("\n2. Stack (undo delete):")
    undo = UndoStack()
    undo.push({"id": 1, "title": "Arrays"})
    undo.push({"id": 2, "title": "Stacks"})
    first_back = undo.pop()
    print("undo gives back:", first_back["title"], "| still on stack:", len(undo))
    assert first_back["id"] == 2 and len(undo) == 1
    for n in range(30):
        undo.push({"id": n})
    assert len(undo) == UndoStack.MAX_SIZE

    print("\n3. Inverted index (search):")
    index = InvertedIndex()
    index.add(1, "A stack is LIFO. Push and pop happen at the top of the stack.")
    index.add(2, "A queue is FIFO: enqueue at the back, dequeue at the front.")
    index.add(3, "Recursion uses the call stack.")
    hits = index.search("stack LIFO")
    print("search 'stack LIFO':", hits)
    assert [note_id for note_id, _ in hits] == [1]
    assert [note_id for note_id, _ in index.search("stack")] == [1, 3]
    assert index.search("the") == []

    print("\n4. Merge sort:")
    numbers = merge_sort([5, 2, 8, 1, 9, 3], key=lambda x: x)
    print(numbers)
    assert numbers == [1, 2, 3, 5, 8, 9]
    people = [("Ali", 2), ("Sara", 1), ("Bilal", 2), ("Zain", 1)]
    by_number = merge_sort(people, key=lambda p: p[1])
    print("stable:", by_number)
    assert by_number == [("Sara", 1), ("Zain", 1), ("Ali", 2), ("Bilal", 2)]
    assert merge_sort([3, 1, 2], key=lambda x: x, reverse=True) == [3, 2, 1]

    print("\n5. Min-heap (revise next):")
    notes = [
        {"id": 1, "title": "Stacks", "best_score": 90, "last_tested": "2026-12-01"},
        {"id": 2, "title": "Recursion", "best_score": 40, "last_tested": "2026-12-03"},
        {"id": 3, "title": "Graphs", "best_score": None, "last_tested": None},
        {"id": 4, "title": "Queues", "best_score": 40, "last_tested": "2026-11-20"},
    ]
    order = [n["title"] for n in revise_next(notes, k=3)]
    print(order)
    assert order == ["Graphs", "Queues", "Recursion"]

    print("\nALL DSA SELF-TESTS PASSED!")
