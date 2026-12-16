# Binary Expression Tree

Builds a linked binary expression tree from a postfix expression (for example
`5 3 8 * +`), then prints the fully parenthesized infix form, regenerates the
postfix form, and evaluates the tree recursively. A stack of partial trees
is used to combine subtrees in postfix order.

Supports integer and decimal operands (including negatives) and the binary
operators `+ - * /`.

## Files

| File | Purpose |
|------|---------|
| `binary_expression_tree.py` | `BinaryExpressionTree` class (positional linked tree, postfix builder, `evaluate`, `to_infix`, `to_postfix`, traversals) |
| `stack.py` | Stack ADT reused from the earlier postfix project |
| `main.py` | Driver that runs several valid and invalid expressions |
| `test_binary_expression_tree.py` | `unittest` test suite |

## Requirements

Python 3.8 or newer. No third-party packages.

## Run the program

```
python main.py
```

## Run the unit tests

```
python -m unittest -v
```

## Example

```
Postfix input : '5 3 8 * +'
Infix         : (5 + (3 * 8))
Postfix output: 5 3 8 * +
Result        : 29.0
```

## Errors

* `ValueError`: empty input, unsupported token, too few operands, extra operands
* `ZeroDivisionError`: division by zero during `evaluate()`
