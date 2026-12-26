"""Compile a batch of arithmetic programs, calculate peak VM stack depth, detect unsupported programs and report results independently."""
from bytecode_compiler import compile_expr, execute

def base_run(data):
    reports = []
    for source in data['expressions']:
        try:
            code = compile_expr(source)
            depth = peak = 0
            for op, _ in code:
                depth += 1 if op == 'PUSH' else -1
                peak = max(peak, depth)
            value = execute(code)
            reports.append({'expression': source, 'value': value, 'instructions': len(code), 'stack_peak': peak})
        except (ValueError, SyntaxError, ZeroDivisionError, IndexError) as exc:
            reports.append({'expression': source, 'error': type(exc).__name__})
    return {'programs': reports, 'compiled': sum(('value' in r for r in reports)), 'rejected': sum(('error' in r for r in reports))}


from constant_optimizer import analyze as engineering_analysis

def run(data):
    """Execute core and independent engineering analyses on a shared scenario."""
    report = base_run(data)
    return {**report, "engineering_analysis": engineering_analysis(data)}
