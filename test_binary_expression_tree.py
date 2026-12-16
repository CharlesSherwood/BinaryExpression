"""Unit tests for BinaryExpressionTree."""

import unittest

from binary_expression_tree import BinaryExpressionTree


class TestBinaryExpressionTree(unittest.TestCase):

    # --- valid expressions -------------------------------------------
    def test_basic_addition(self):
        t = BinaryExpressionTree("2 3 +")
        self.assertEqual(t.to_infix(), "(2 + 3)")
        self.assertAlmostEqual(t.evaluate(), 5.0)

    def test_worked_example(self):
        t = BinaryExpressionTree("5 3 8 * +")
        self.assertEqual(t.to_infix(), "(5 + (3 * 8))")
        self.assertEqual(t.to_postfix(), "5 3 8 * +")
        self.assertAlmostEqual(t.evaluate(), 29.0)

    def test_nested_mixed_operators(self):
        t = BinaryExpressionTree("4 5 + 2 7 - *")
        self.assertEqual(t.to_infix(), "((4 + 5) * (2 - 7))")
        self.assertAlmostEqual(t.evaluate(), -45.0)

    def test_noncommutative_division_then_subtraction(self):
        t = BinaryExpressionTree("8 2 / 3 -")
        self.assertEqual(t.to_infix(), "((8 / 2) - 3)")
        self.assertAlmostEqual(t.evaluate(), 1.0)   # not 8 / (2 - 3) = -8

    def test_noncommutative_subtraction_order(self):
        self.assertAlmostEqual(BinaryExpressionTree("10 4 -").evaluate(), 6.0)
        self.assertAlmostEqual(BinaryExpressionTree("4 10 -").evaluate(), -6.0)

    def test_decimal_and_negative_operands(self):
        t = BinaryExpressionTree("-2.5 4 *")
        self.assertEqual(t.to_infix(), "(-2.5 * 4)")
        self.assertAlmostEqual(t.evaluate(), -10.0)
        self.assertAlmostEqual(BinaryExpressionTree("0.1 0.2 +").evaluate(), 0.3)

    def test_postfix_matches_input_tokens(self):
        for expr in ["5 3 8 * +", "8 2 / 3 -", "1 2 3 + 4 * 5 - /",
                     "  7   2   -  "]:
            t = BinaryExpressionTree(expr)
            self.assertEqual(t.to_postfix().split(), expr.split())

    def test_single_operand(self):
        t = BinaryExpressionTree("42")
        self.assertEqual(t.to_infix(), "42")
        self.assertAlmostEqual(t.evaluate(), 42.0)

    # --- positional interface and traversals -------------------------
    def test_positional_navigation(self):
        t = BinaryExpressionTree("8 2 /")
        r = t.root()
        self.assertEqual(r.element(), "/")
        self.assertEqual(t.left(r).element(), "8")
        self.assertEqual(t.right(r).element(), "2")
        self.assertEqual(t.parent(t.left(r)), r)
        self.assertIsNone(t.parent(r))
        self.assertEqual(len(t), 3)

    def test_traversals(self):
        t = BinaryExpressionTree("5 3 8 * +")
        self.assertEqual([p.element() for p in t.preorder()],
                         ["+", "5", "*", "3", "8"])
        # raw inorder has no parentheses
        self.assertEqual([p.element() for p in t.inorder()],
                         ["5", "+", "3", "*", "8"])
        self.assertEqual([p.element() for p in t.postorder()],
                         ["5", "3", "8", "*", "+"])

    def test_attach_empties_source_trees(self):
        a = BinaryExpressionTree("1")
        b = BinaryExpressionTree("2")
        parent = BinaryExpressionTree()
        parent._add_root("+")
        parent.attach_subtrees(a, b)
        self.assertEqual(len(parent), 3)
        self.assertTrue(a.is_empty())
        self.assertTrue(b.is_empty())
        self.assertAlmostEqual(parent.evaluate(), 3.0)

    def test_attach_same_tree_twice_rejected(self):
        a = BinaryExpressionTree("1")
        parent = BinaryExpressionTree()
        parent._add_root("+")
        with self.assertRaises(ValueError):
            parent.attach_subtrees(a, a)

    # --- invalid input -----------------------------------------------
    def test_too_few_operands(self):
        with self.assertRaises(ValueError):
            BinaryExpressionTree("5 +")
        with self.assertRaises(ValueError):
            BinaryExpressionTree("+")

    def test_extra_operands(self):
        with self.assertRaises(ValueError):
            BinaryExpressionTree("1 2 3 +")

    def test_empty_input(self):
        with self.assertRaises(ValueError):
            BinaryExpressionTree("")
        with self.assertRaises(ValueError):
            BinaryExpressionTree("   ")

    def test_unsupported_tokens(self):
        for expr in ["2 x +", "2 3 ^", "2 3 %", "nan 1 +", "inf 1 +"]:
            with self.assertRaises(ValueError):
                BinaryExpressionTree(expr)

    def test_division_by_zero(self):
        t = BinaryExpressionTree("5 0 /")
        with self.assertRaises(ZeroDivisionError):
            t.evaluate()
        with self.assertRaises(ZeroDivisionError):
            BinaryExpressionTree("1 2 2 - /").evaluate()


if __name__ == "__main__":
    unittest.main()