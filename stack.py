"""Stack ADT reused from the earlier postfix-evaluation project.

A simple array-based (Python list) LIFO stack. If you already have your own
stack.py from the previous module, you can drop it in here instead, as long as
it provides push, pop, top, is_empty and __len__.
"""


class Empty(Exception):
    """Raised when accessing an element from an empty stack."""
    pass


class ArrayStack:
    """LIFO stack implemented with a Python list."""

    def __init__(self):
        self._data = []

    def __len__(self):
        return len(self._data)

    def is_empty(self):
        return len(self._data) == 0

    def push(self, e):
        self._data.append(e)

    def top(self):
        if self.is_empty():
            raise Empty("Stack is empty")
        return self._data[-1]

    def pop(self):
        if self.is_empty():
            raise Empty("Stack is empty")
        return self._data.pop()