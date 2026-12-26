"""Safe AST constant folding and operation-count comparison."""

import ast
import operator

OPERATORS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
             ast.FloorDiv: operator.floordiv, ast.Mod: operator.mod}
def fold(node):
    if isinstance(node, ast.Constant) and type(node.value) is int:
        return node.value, 0
    if not isinstance(node, ast.BinOp) or type(node.op) not in OPERATORS:
        raise ValueError("Unsupported expression")
    left, lc = fold(node.left)
    right, rc = fold(node.right)
    if abs(left) > 10**12 or abs(right) > 10**12:
        raise ValueError("Magnitude exceeds limit")
    return OPERATORS[type(node.op)](left, right), lc + rc + 1

def analyze(data):
    results = []
    for expression in data["expressions"]:
        try:
            tree = ast.parse(expression, mode="eval")
            value, operations = fold(tree.body)
            results.append({"expression": expression, "constant": value,
                            "original_operations": operations, "optimized_operations": 0})
        except (ValueError, SyntaxError, ZeroDivisionError) as exc:
            results.append({"expression": expression, "error": type(exc).__name__})
    return {"expressions": results, "eliminated_ops": sum(x.get("original_operations", 0) for x in results)}
