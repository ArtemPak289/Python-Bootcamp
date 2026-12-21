"""Self-written Queue data structure library (s21_queue)."""

from __future__ import annotations

from typing import Generic, Optional, TypeVar

T = TypeVar("T")


class _QueueNode(Generic[T]):
    """Internal singly-linked list node for Queue."""

    __slots__ = ("value", "next_node")

    def __init__(
        self,
        value: T,
        next_node: Optional[_QueueNode[T]] = None,
    ) -> None:
        self.value = value
        self.next_node = next_node


class Queue(Generic[T]):
    """FIFO queue implemented using a singly-linked list."""

    def __init__(self) -> None:
        self._head: Optional[_QueueNode[T]] = None
        self._tail: Optional[_QueueNode[T]] = None
        self._size: int = 0

    @classmethod
    def queue(cls) -> Queue[T]:
        """Create and return a new empty queue."""
        return cls()

    def push(self, value: T) -> None:
        """Append an element to the back of the queue."""
        new_node = _QueueNode(value)
        if self._tail is None:
            self._head = new_node
            self._tail = new_node
        else:
            self._tail.next_node = new_node
            self._tail = new_node
        self._size += 1

    def pop(self) -> T:
        """Remove and return the first element of the queue."""
        if self._head is None:
            raise IndexError("pop from empty queue")
        value = self._head.value
        self._head = self._head.next_node
        if self._head is None:
            self._tail = None
        self._size -= 1
        return value

    def front(self) -> T:
        """Return the first element of the queue without removing it."""
        if self._head is None:
            raise IndexError("front from empty queue")
        return self._head.value

    def back(self) -> T:
        """Return the last element of the queue without removing it."""
        if self._tail is None:
            raise IndexError("back from empty queue")
        return self._tail.value

    def is_empty(self) -> bool:
        """Return True if the queue contains no elements."""
        return self._size == 0

    def empty(self) -> bool:
        """Alias for is_empty()."""
        return self.is_empty()

    def size(self) -> int:
        """Return the number of elements in the queue."""
        return self._size

    def clear(self) -> None:
        """Remove all elements from the queue."""
        self._head = None
        self._tail = None
        self._size = 0

    def __len__(self) -> int:
        return self._size

    def __bool__(self) -> bool:
        return self._size > 0

    def __repr__(self) -> str:
        items = []
        current = self._head
        while current is not None:
            items.append(repr(current.value))
            current = current.next_node
        return f"Queue(front->[{', '.join(items)}])"


def queue() -> Queue[object]:
    """Create and return a new empty Queue instance."""
    return Queue()
