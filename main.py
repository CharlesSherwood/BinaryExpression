"""Driver for the BinaryExpressionTree project."""

from binary_expression_tree import BinaryExpressionTree

EXPRESSIONS = [
    "5 3 8 * +",          # worked example -> 29.0
    "8 2 / 3 -",          # operand order -> (8 / 2) - 3 = 1.0
    "2 3 +",              # basic addition
    "4 5 + 2 7 - *",      # nested mixed operators
    "-2.5 4 *",           # negative decimal operand
    "10 3 /",             # non-integer result
    "1 2 3 + 4 * 5 - /",  # deeper nesting
    "5 0 /",              # division by zero
    "5 +",                # too few operands
    "1 2 3 +",            # extra operands
    "2 x +",              # unsupported token
    "",                   # empty input
]


def run(expr):
    print(f"Postfix input : {expr!r}")
    try:
        tree = BinaryExpressionTree(expr)
        print(f"Infix         : {tree.to_infix()}")
        print(f"Postfix output: {tree.to_postfix()}")
        print(f"Result        : {tree.evaluate()}")
    except (ValueError, ZeroDivisionError) as err:
        print(f"Error         : {type(err).__name__}: {err}")
    print("-" * 50)


def main():
    for expr in EXPRESSIONS:
        run(expr)


if __name__ == "__main__":
    main()