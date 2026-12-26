import ast

def compile_expr(source):
    tree = ast.parse(source, mode='eval')
    code = []

    def visit(node):
        if isinstance(node, ast.Constant) and type(node.value) is int:
            code.append(('PUSH', node.value))
        elif isinstance(node, ast.BinOp) and type(node.op) in {ast.Add, ast.Sub, ast.Mult, ast.FloorDiv}:
            visit(node.left)
            visit(node.right)
            code.append(({ast.Add: 'ADD', ast.Sub: 'SUB', ast.Mult: 'MUL', ast.FloorDiv: 'DIV'}[type(node.op)], None))
        else:
            raise ValueError('Unsupported expression')
    visit(tree.body)
    return code

def execute(code):
    stack = []
    for op, value in code:
        if op == 'PUSH':
            stack.append(value)
            continue
        b = stack.pop()
        a = stack.pop()
        stack.append(a + b if op == 'ADD' else a - b if op == 'SUB' else a * b if op == 'MUL' else a // b)
    if len(stack) != 1:
        raise ValueError('Invalid program')
    return stack[0]
if __name__ == '__main__':
    import sys
    code = compile_expr(sys.argv[1] if len(sys.argv) > 1 else '(3+4)*5')
    print(code)
    print(execute(code))
