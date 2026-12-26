from bytecode_compiler import compile_expr, execute
assert execute(compile_expr('(3+4)*5')) == 35
assert execute(compile_expr('20//3-2')) == 4
try:
    compile_expr('print(1)')
except ValueError:
    pass
else:
    raise AssertionError('Unexpected grammar')
print('Compiler tests passed')
