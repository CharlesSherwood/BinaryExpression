"""Binary expression tree built from a postfix expression.

The tree uses a linked, positional representation (based on the
LinkedBinaryTree from lecture). Clients navigate with root(), left(p),
right(p), parent(p) and p.element(); node objects are never exposed.

Error handling
--------------
ValueError is raised for:
    * empty input (or input containing only whitespace)
    * unsupported tokens (anything that is not a number or + - * /)
    * too few operands (an operator appears with fewer than two subtrees)
    * extra operands (more than one tree is left after the last token)
ZeroDivisionError is raised by evaluate() when a division by zero occurs.

Subtree ownership
-----------------
attach_subtrees() moves the nodes of two existing trees beneath a new root.
It does not copy nodes. After attaching, both source trees are emptied
(root set to None, size set to 0), so the nodes belong only to the new tree
and cannot be reached or attached again through the old trees. Attaching a
tree to itself, attaching the same tree twice, or attaching to a root that
already has children is rejected.
"""

import re

from stack import ArrayStack

OPERATORS = {"+", "-", "*", "/"}

# Integers or decimals with an optional sign, e.g. 5, -3, 2.5, -.75, 4.
# float() alone would also accept "nan", "inf", "1e5", which we do not allow.
_NUMBER = re.compile(r"^[+-]?(\d+(\.\d*)?|\.\d+)$")


def is_number(token):
    return bool(_NUMBER.match(token))


class BinaryExpressionTree:
    """Linked positional binary tree that stores an arithmetic expression."""

    # ------------------------------------------------------------------
    # Nested node and position classes
    # ------------------------------------------------------------------
    class _Node:
        __slots__ = "_element", "_parent", "_left", "_right"

        def __init__(self, element, parent=None, left=None, right=None):
            self._element = element
            self._parent = parent
            self._left = left
            self._right = right
