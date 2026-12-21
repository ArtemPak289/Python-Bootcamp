"""Self-written Stack data structure library (s21_stack)."""

from __future__ import annotations

from typing import Generic, Optional, TypeVar

T = TypeVar("T")


class _StackNode(Generic[T]):
    """Internal singly-linked list node for Stack."""

    __slots__ = ("value", "next_node")

    def __init__(
        self,
        value: T,
        next_node: Optional[_StackNode[T]] = None,
    ) -> None:
        self.value = value
        self.next_node = next_node


class Stack(Generic[T]):
    """LIFO stack implemented using a singly-linked list."""

    def __init__(self) -> None:
        self._head: Optional[_StackNode[T]] = None
        self._size: int = 0

    @classmethod
    def stack(cls) -> Stack[T]:
        """Create and return a new empty stack."""
        return cls()

    def push(self, value: T) -> None:
        """Push an element onto the top of the stack."""
        self._head = _StackNode(value, self._head)
        self._size += 1

    def pop(self) -> T:
        """Remove and return the top element of the stack."""
        if self._head is None:
            raise IndexError("pop from empty stack")
        value = self._head.value
        self._head = self._head.next_node
        self._size -= 1
        return value

    def top(self) -> T:
        """Return the top element of the stack without removing it."""
        if self._head is None:
            raise IndexError("top from empty stack")
        return self._head.value

    def is_empty(self) -> bool:
        """Return True if the stack contains no elements."""
        return self._size == 0

    def empty(self) -> bool:
        """Alias for is_empty()."""
        return self.is_empty()

    def size(self) -> int:
        """Return the number of elements in the stack."""
        return self._size

    def clear(self) -> None:
        """Remove all elements from the stack."""
        self._head = None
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
        return f"Stack(top->[{', '.join(items)}])"


def stack() -> Stack[object]:
    """Create and return a new empty Stack instance."""
    return Stack()
