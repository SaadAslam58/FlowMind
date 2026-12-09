/**
 * DSA 6: QUEUE (First In, First Out)  -  used by the Test tab
 * ===========================================================
 *
 * The test is a queue of questions. You always answer the question at the FRONT.
 * Answer it wrong and it is ENQUEUED again at the BACK, so you get a second try
 * after the other questions, like a flashcard you put at the bottom of the pile.
 *
 *     front -> [Q1] [Q2] [Q3] <- back
 *     Q1 wrong:  dequeue Q1, enqueue Q1 again
 *     front -> [Q2] [Q3] [Q1] <- back
 *
 * Built as a linked list with a head (front) and a tail (back) pointer, so both
 * enqueue and dequeue are O(1). (array.shift() would be O(n): every item moves.)
 */

type QueueNode<T> = { value: T; next: QueueNode<T> | null };

export class Queue<T> {
  private head: QueueNode<T> | null = null; // front: the next item out
  private tail: QueueNode<T> | null = null; // back: where new items go
  private count = 0;

  /** Add at the back. O(1) */
  enqueue(value: T): void {
    const node: QueueNode<T> = { value, next: null };
    if (this.tail) this.tail.next = node;
    else this.head = node; // queue was empty: the new node is also the front
    this.tail = node;
    this.count++;
  }

  /** Remove from the front. O(1). Returns undefined when empty. */
  dequeue(): T | undefined {
    if (!this.head) return undefined;
    const value = this.head.value;
    this.head = this.head.next;
    if (!this.head) this.tail = null; // queue is empty now
    this.count--;
    return value;
  }

  /** Look at the front without removing it. O(1) */
  peek(): T | undefined {
    return this.head?.value;
  }

  get size(): number {
    return this.count;
  }

  isEmpty(): boolean {
    return this.count === 0;
  }

  /** A copy of the queue, front first (React state must not be changed in place). */
  clone(): Queue<T> {
    const copy = new Queue<T>();
    for (let node = this.head; node; node = node.next) copy.enqueue(node.value);
    return copy;
  }
}
