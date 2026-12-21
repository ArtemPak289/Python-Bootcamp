"""Unit tests for s21_stack and s21_queue libraries."""

import pytest

from s21_queue import Queue, queue
from s21_stack import Stack, stack


class TestStack:
    """Tests for the self-written Stack data structure."""

    def test_empty_stack_creation(self) -> None:
        s1: Stack[int] = Stack()
        s2: Stack[int] = Stack.stack()
        s3 = stack()

        for s in (s1, s2, s3):
            assert isinstance(s, Stack)
            assert s.is_empty()
            assert s.empty()
            assert s.size() == 0
            assert len(s) == 0
            assert not bool(s)
            assert repr(s) == "Stack(top->[])"

    def test_push_top_pop_lifo_order(self) -> None:
        s: Stack[int] = Stack.stack()
        s.push(10)
        assert s.top() == 10
        assert len(s) == 1
        assert bool(s)

        s.push(20)
        s.push(30)
        assert s.top() == 30
        assert s.size() == 3
        assert repr(s) == "Stack(top->[30, 20, 10])"

        assert s.pop() == 30
        assert s.top() == 20
        assert s.pop() == 20
        assert s.pop() == 10
        assert s.is_empty()

    def test_falsy_values(self) -> None:
        s: Stack[object] = Stack.stack()
        for val in (0, False, "", None):
            s.push(val)
        assert s.size() == 4
        assert s.pop() is None
        assert s.pop() == ""
        assert s.pop() is False
        assert s.pop() == 0
        assert s.is_empty()

    def test_empty_errors(self) -> None:
        s: Stack[int] = Stack.stack()
        with pytest.raises(IndexError):
            s.pop()
        with pytest.raises(IndexError):
            s.top()

    def test_clear_and_reuse(self) -> None:
        s: Stack[int] = Stack.stack()
        for i in range(10):
            s.push(i)
        s.clear()
        assert s.is_empty()
        assert s.size() == 0
        s.push(99)
        assert s.top() == 99
        assert s.pop() == 99

    def test_large_volume(self) -> None:
        s: Stack[int] = Stack.stack()
        count = 1000
        for i in range(count):
            s.push(i)
        assert s.size() == count
        for i in range(count - 1, -1, -1):
            assert s.pop() == i
        assert s.is_empty()


class TestQueue:
    """Tests for the self-written Queue data structure."""

    def test_empty_queue_creation(self) -> None:
        q1: Queue[int] = Queue()
        q2: Queue[int] = Queue.queue()
        q3 = queue()

        for q in (q1, q2, q3):
            assert isinstance(q, Queue)
            assert q.is_empty()
            assert q.empty()
            assert q.size() == 0
            assert len(q) == 0
            assert not bool(q)
            assert repr(q) == "Queue(front->[])"

    def test_push_front_back_pop_fifo_order(self) -> None:
        q: Queue[int] = Queue.queue()
        q.push(1)
        assert q.front() == 1
        assert q.back() == 1
        assert len(q) == 1
        assert bool(q)

        q.push(2)
        q.push(3)
        assert q.front() == 1
        assert q.back() == 3
        assert q.size() == 3
        assert repr(q) == "Queue(front->[1, 2, 3])"

        assert q.pop() == 1
        assert q.front() == 2
        assert q.back() == 3
        assert q.pop() == 2
        assert q.front() == 3
        assert q.back() == 3
        assert q.pop() == 3
        assert q.is_empty()

    def test_reuse_after_emptying(self) -> None:
        q: Queue[str] = Queue.queue()
        q.push("a")
        assert q.pop() == "a"
        assert q.is_empty()

        q.push("b")
        q.push("c")
        assert q.front() == "b"
        assert q.back() == "c"
        assert q.pop() == "b"
        assert q.pop() == "c"
        assert q.is_empty()

    def test_falsy_values(self) -> None:
        q: Queue[object] = Queue.queue()
        for val in (0, False, "", None):
            q.push(val)
        assert q.front() == 0
        assert q.back() is None
        assert q.pop() == 0
        assert q.pop() is False
        assert q.pop() == ""
        assert q.pop() is None
        assert q.is_empty()

    def test_empty_errors(self) -> None:
        q: Queue[int] = Queue.queue()
        with pytest.raises(IndexError):
            q.pop()
        with pytest.raises(IndexError):
            q.front()
        with pytest.raises(IndexError):
            q.back()

    def test_clear_and_reuse(self) -> None:
        q: Queue[int] = Queue.queue()
        for i in range(10):
            q.push(i)
        q.clear()
        assert q.is_empty()
        q.push(42)
        assert q.front() == 42
        assert q.back() == 42

    def test_large_volume(self) -> None:
        q: Queue[int] = Queue.queue()
        count = 1000
        for i in range(count):
            q.push(i)
        assert q.front() == 0
        assert q.back() == count - 1
        for i in range(count):
            assert q.pop() == i
        assert q.is_empty()
