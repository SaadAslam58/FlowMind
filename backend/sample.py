"""A ready-made note and test ("Try a sample" button), so FlowMind can be explored and demoed without an
OpenAI key. It has exactly the shape the AI produces (see ai/jobs.py)."""

SAMPLE_COURSE = "DSA"
SAMPLE_SOURCE = "Sample: Lecture 5 - Stacks and Queues.pptx"

SAMPLE_NOTES = {
    "title": "Stacks and Queues",
    "summary": (
        "Stacks and queues are simple linear data structures that control the ORDER in which items leave. "
        "A stack removes the newest item first (LIFO), a queue removes the oldest item first (FIFO). "
        "Both give O(1) insert and remove, and they appear everywhere: undo buttons, function calls, "
        "printers and breadth-first search."
    ),
    "sections": [
        {
            "heading": "Stack: Last In, First Out",
            "points": [
                "A stack only lets you work at one end, called the top.",
                "push(x) puts x on top; pop() removes and returns the top item; peek() looks without removing.",
                "All three operations are O(1).",
                "Popping an empty stack is an error called underflow.",
            ],
        },
        {
            "heading": "Where stacks are used",
            "points": [
                "Undo in editors: the last change is undone first.",
                "The call stack: each function call is pushed, and popped when it returns (this is how recursion works).",
                "Checking balanced brackets: push every '(', pop on every ')'.",
            ],
        },
        {
            "heading": "Queue: First In, First Out",
            "points": [
                "A queue adds at the back (enqueue) and removes from the front (dequeue).",
                "Both operations are O(1) with a linked list or a circular array.",
                "A plain Python list is a poor queue: list.pop(0) is O(n) because every item shifts.",
            ],
        },
        {
            "heading": "Where queues are used",
            "points": [
                "Printer jobs and task schedulers serve requests in arrival order.",
                "Breadth-first search (BFS) visits graph nodes level by level using a queue.",
                "A priority queue (usually a heap) serves the most important item first instead of the oldest.",
            ],
        },
    ],
    "key_terms": [
        {"term": "LIFO", "definition": "Last In, First Out: the newest item leaves first (stack)."},
        {"term": "FIFO", "definition": "First In, First Out: the oldest item leaves first (queue)."},
        {"term": "Top", "definition": "The only end of a stack where items are added and removed."},
        {"term": "Enqueue / Dequeue", "definition": "Add at the back of a queue / remove from its front."},
        {"term": "Underflow", "definition": "Trying to remove an item from an empty stack or queue."},
    ],
    "exam_tips": [
        "Be ready to trace a sequence of push/pop or enqueue/dequeue operations and give the final contents.",
        "Know why list.pop(0) makes a slow queue and how a linked list or circular array fixes it.",
        "Explain how recursion uses the call stack.",
    ],
}

SAMPLE_QUIZ = {
    "questions": [
        {
            "question": "Which order does a stack follow?",
            "options": ["FIFO", "LIFO", "Sorted order", "Random order"],
            "answer": 1,
            "explanation": "A stack removes the newest item first: Last In, First Out.",
        },
        {
            "question": "You push 1, 2, 3 onto an empty stack, then pop once. What is on top now?",
            "options": ["1", "2", "3", "The stack is empty"],
            "answer": 1,
            "explanation": "Pop removes 3 (the last pushed), so 2 is now on top.",
        },
        {
            "question": "Where does a queue remove items from?",
            "options": ["The back", "The middle", "The front", "The top"],
            "answer": 2,
            "explanation": "Dequeue removes from the front, where the oldest item waits.",
        },
        {
            "question": "Why is list.pop(0) a poor way to dequeue in Python?",
            "options": [
                "It removes the wrong item",
                "It is O(n) because every other item shifts left",
                "It only works on stacks",
                "It sorts the list first",
            ],
            "answer": 1,
            "explanation": "Removing the first element shifts all the others, which takes O(n) time.",
        },
        {
            "question": "Which feature is a natural use of a stack?",
            "options": ["A printer queue", "The undo button", "Breadth-first search", "A ticket line"],
            "answer": 1,
            "explanation": "Undo reverses the most recent change first, which is LIFO.",
        },
        {
            "question": "Breadth-first search (BFS) uses which data structure to visit nodes level by level?",
            "options": ["Stack", "Queue", "Binary search tree", "Hash map"],
            "answer": 1,
            "explanation": "BFS enqueues neighbours and visits them in arrival order, level by level.",
        },
        {
            "question": "What is it called when you pop from an empty stack?",
            "options": ["Overflow", "Underflow", "Collision", "Recursion"],
            "answer": 1,
            "explanation": "Removing from an empty stack or queue is underflow.",
        },
        {
            "question": "What is the time complexity of push and pop on a stack?",
            "options": ["O(1)", "O(log n)", "O(n)", "O(n log n)"],
            "answer": 0,
            "explanation": "Both work only at the top, so they take constant time.",
        },
    ]
}

SAMPLE_SOURCE_TEXT = (
    "Slide 1: Stacks and Queues. Slide 2: Stack = LIFO, push, pop, peek, all O(1). "
    "Slide 3: uses: undo, call stack, bracket matching. Slide 4: Queue = FIFO, enqueue at back, dequeue at front. "
    "Slide 5: list.pop(0) is O(n); use a linked list or circular array. Slide 6: uses: printers, schedulers, BFS; "
    "priority queue uses a heap."
)
