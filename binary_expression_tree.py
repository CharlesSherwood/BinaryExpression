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

    class Position:
        """An abstraction of the location of a single element."""

        def __init__(self, container, node):
            self._container = container
            self._node = node

        def element(self):
            return self._node._element

        def __eq__(self, other):
            return type(other) is type(self) and other._node is self._node

        def __ne__(self, other):
            return not (self == other)

    # ------------------------------------------------------------------
    # Position helpers
    # ------------------------------------------------------------------
    def _validate(self, p):
        """Return the node at position p, or raise if p is invalid."""
        if not isinstance(p, self.Position):
            raise TypeError("p must be a proper Position type")
        if p._container is not self:
            raise ValueError("p does not belong to this tree")
        if p._node._parent is p._node:  # convention for a deprecated node
            raise ValueError("p is no longer valid")
        return p._node

    def _make_position(self, node):
        return self.Position(self, node) if node is not None else None

    # ------------------------------------------------------------------
    # Constructor
    # ------------------------------------------------------------------
    def __init__(self, postfix=None):
        """Create an empty tree, or build one from a postfix string."""
        self._root = None
        self._size = 0
        if postfix is not None:
            self._build_from_postfix(postfix)

    # ------------------------------------------------------------------
    # Public accessors (positional interface)
    # ------------------------------------------------------------------
    def __len__(self):
        return self._size

    def is_empty(self):
        return self._size == 0

    def root(self):
        return self._make_position(self._root)

    def parent(self, p):
        return self._make_position(self._validate(p)._parent)

    def left(self, p):
        return self._make_position(self._validate(p)._left)

    def right(self, p):
        return self._make_position(self._validate(p)._right)

    def children(self, p):
        if self.left(p) is not None:
            yield self.left(p)
        if self.right(p) is not None:
            yield self.right(p)

    def num_children(self, p):
        node = self._validate(p)
        return (node._left is not None) + (node._right is not None)

    def is_root(self, p):
        return self.root() == p

    def is_leaf(self, p):
        return self.num_children(p) == 0

    # ------------------------------------------------------------------
    # Update methods (kept non-public; only used while building)
    # ------------------------------------------------------------------
    def _add_root(self, e):
        if self._root is not None:
            raise ValueError("Root exists")
        self._size = 1
        self._root = self._Node(e)
        return self._make_position(self._root)

    def attach_subtrees(self, left_tree, right_tree):
        """Attach left_tree and right_tree as the children of this tree's root.

        The root must exist and have no children. Nodes are moved, not
        copied; both source trees are left empty afterwards so no node can
        belong to two trees.
        """
        if self._root is None:
            raise ValueError("Cannot attach subtrees to an empty tree")
        if self._root._left is not None or self._root._right is not None:
            raise ValueError("Root already has children")
        for t in (left_tree, right_tree):
            if not isinstance(t, BinaryExpressionTree):
                raise TypeError("Subtrees must be BinaryExpressionTree objects")
            if t is self:
                raise ValueError("A tree cannot be attached to itself")
        if left_tree is right_tree:
            raise ValueError("The same tree cannot be both children")

        self._size += len(left_tree) + len(right_tree)
        if not left_tree.is_empty():
            left_tree._root._parent = self._root
            self._root._left = left_tree._root
        if not right_tree.is_empty():
            right_tree._root._parent = self._root
            self._root._right = right_tree._root

        # Empty the source trees so they no longer own these nodes.
        left_tree._root, left_tree._size = None, 0
        right_tree._root, right_tree._size = None, 0

    # ------------------------------------------------------------------
    # Postfix construction
    # ------------------------------------------------------------------
    def _build_from_postfix(self, postfix):
        if not isinstance(postfix, str):
            raise ValueError("Postfix expression must be a string")
        tokens = postfix.split()
        if not tokens:
            raise ValueError("Empty expression")

        stack = ArrayStack()
        for token in tokens:
            if is_number(token):
                leaf = BinaryExpressionTree()
                leaf._add_root(token)
                stack.push(leaf)
            elif token in OPERATORS:
                if len(stack) < 2:
                    raise ValueError(
                        f"Too few operands for operator '{token}'")
                right = stack.pop()   # first popped -> RIGHT child
                left = stack.pop()    # second popped -> LEFT child
                combined = BinaryExpressionTree()
                combined._add_root(token)
                combined.attach_subtrees(left, right)
                stack.push(combined)
            else:
                raise ValueError(f"Unsupported token '{token}'")

        if len(stack) != 1:
            raise ValueError(
                f"Too many operands: {len(stack)} values left without operators")

        result = stack.pop()
        # Take over the finished tree's nodes; rebind positions to self.
        self._root, self._size = result._root, result._size
        result._root, result._size = None, 0

    # ------------------------------------------------------------------
    # Traversals (generators of positions)
    # ------------------------------------------------------------------
    def preorder(self):
        if not self.is_empty():
            yield from self._subtree_preorder(self.root())

    def _subtree_preorder(self, p):
        yield p
        for c in self.children(p):
            yield from self._subtree_preorder(c)

    def inorder(self):
        """Inorder traversal. Note: raw inorder does NOT add parentheses,
        so its token sequence can be ambiguous; use to_infix() instead."""
        if not self.is_empty():
            yield from self._subtree_inorder(self.root())

    def _subtree_inorder(self, p):
        if self.left(p) is not None:
            yield from self._subtree_inorder(self.left(p))
        yield p
        if self.right(p) is not None:
            yield from self._subtree_inorder(self.right(p))

    def postorder(self):
        if not self.is_empty():
            yield from self._subtree_postorder(self.root())

    def _subtree_postorder(self, p):
        for c in self.children(p):
            yield from self._subtree_postorder(c)
        yield p

    def positions(self):
        return self.preorder()

    def __iter__(self):
        for p in self.positions():
            yield p.element()

    # ------------------------------------------------------------------
    # Recursive expression operations
    # ------------------------------------------------------------------
    def evaluate(self):
        """Return the numeric value of the expression as a float."""
        if self.is_empty():
            raise ValueError("Cannot evaluate an empty tree")
        return self._evaluate(self.root())

    def _evaluate(self, p):
        if self.is_leaf(p):
            return float(p.element())
        op = p.element()
        a = self._evaluate(self.left(p))
        b = self._evaluate(self.right(p))
        if op == "+":
            return a + b
        if op == "-":
            return a - b
        if op == "*":
            return a * b
        if op == "/":
            if b == 0:
                raise ZeroDivisionError("Division by zero")
            return a / b
        raise ValueError(f"Unsupported operator '{op}'")

    def to_infix(self):
        """Return a fully parenthesized infix string."""
        if self.is_empty():
            return ""
        return self._infix(self.root())

    def _infix(self, p):
        if self.is_leaf(p):
            return p.element()
        return ("(" + self._infix(self.left(p)) + " " + p.element() + " "
                + self._infix(self.right(p)) + ")")

    def to_postfix(self):
        """Return space-separated tokens in postorder (left, right, root)."""
        return " ".join(p.element() for p in self.postorder())

    def to_prefix(self):
        """Return space-separated tokens in preorder (root, left, right)."""
        return " ".join(p.element() for p in self.preorder())

    def __str__(self):
        return self.to_infix()
