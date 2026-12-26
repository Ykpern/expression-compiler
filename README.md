# Expression Compiler

A tiny compiler is a clear demonstration of the path from source text to an executable representation. The project keeps the language deliberately narrow so unsupported constructs can be rejected without evaluating arbitrary Python.

[![Tests](https://github.com/Ykpern/expression-compiler/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/expression-compiler/actions/workflows/tests.yml)

## Quick start

**Runtime:** Python 3.12; no external Python packages required.

```sh
git clone https://github.com/Ykpern/expression-compiler.git
cd expression-compiler
python report_cli.py --input examples/scenario.json --output report.json
```

The report prints UTF-8 JSON; `--output` also saves it.

## From expression to stack operations

The fixture accepts `(2+3)*4` and `20//4`, rejects division by zero and the unsupported call `print(1)`, and removes three operations in its folding analysis. This makes unsupported syntax and arithmetic errors visible.

`expressions` contains arithmetic expressions; syntax such as arbitrary calls is not supported.

Input from [`examples/scenario.json`](examples/scenario.json):

```json
{
  "expressions": [
    "(2+3)*4",
    "20//4",
    "9//0",
    "print(1)"
  ]
}
```

- Successfully compiled expressions: `2` (`compiled`)
- Rejected expressions: `2` (`rejected`)
- Operations removed by constant folding: `3` (`engineering_analysis.eliminated_ops`)

## Where constant folding belongs

The compiler traverses supported expression AST nodes and emits stack instructions. The executor applies arithmetic to operands with a defined error path. A separate constant folder recursively evaluates approved integer operations and counts how many runtime operations could be removed.

Evaluate only supported arithmetic nodes, not arbitrary source strings. The optimization pass reasons about constant subtrees; the stack executor remains responsible for applying instructions and detecting arithmetic errors.

### Constant-folding arithmetic

The optimizer accepts only supported integer expressions; invalid syntax, unsupported operators and arithmetic errors are recorded instead of evaluated as arbitrary code.

```mermaid
flowchart TD
    A["Arithmetic expression"] --> B["Parse expression AST"]
    B -->|Parse succeeds| C{"Node is integer constant?"}
    B -->|Syntax error| X["Record rejected expression"]
    C -->|Yes| D["Return constant and zero operations"]
    C -->|No| E{"Supported binary operator?"}
    E -->|No| X
    E -->|Yes| F["Recursively fold left and right operands"]
    F --> G{"Magnitude and arithmetic valid?"}
    G -->|No| X
    G -->|Yes| H["Apply operator and accumulate operation count"]
    D --> I["Store constant-folding result"]
    H --> I
    I --> J["Sum eliminated runtime operations"]
    X --> J
```

### Source paths

- [`bytecode_compiler.py`](bytecode_compiler.py) — Compile and execute stack code. Code: `compile_expr`, `execute`.
- [`expression_suite.py`](expression_suite.py) — Programs and eliminated operations (scenario orchestration). Code: `base_run`, `run`.
- [`constant_optimizer.py`](constant_optimizer.py) — Fold supported constants. Code: `fold`, `analyze`.

## Try another case

Try nested arithmetic, floor division by zero and an unsupported call; inspect the compile and optimization outcomes.

## Check the implementation

Commands in [GitHub Actions](.github/workflows/tests.yml):

```sh
python test_bytecode_compiler.py
python test_expression_suite.py
python test_server.py
python test_constant_optimizer.py
python test_client.py
python test_batch_runner.py
```

[`test_constant_optimizer.py`](test_constant_optimizer.py) checks the sample invariants, including:

```python
self.assertEqual(report['expressions'][0]['constant'], 20)
self.assertIn('error', report['expressions'][2])
```

## Known limitations

Only a small expression subset is implemented. There are no variables, general function calls, types, or arbitrary source execution.

<details>
<summary>HTTP and batch tools — optional local interfaces</summary>

[`server.py`](server.py) and [`dashboard/`](dashboard/) provide the local editor:

```sh
python server.py --port 8000
```

Open <http://127.0.0.1:8000>; edit, run and export JSON.

In another terminal, run the [client](client.py) or [batch runner](batch_runner.py):

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
python batch_runner.py examples/batch.json --workers 2
```

- Read: `GET /api/info`, `GET /api/scenario`
- Execute: `POST /api/run`, `POST /api/batch` (body: `{"items": [...], "workers": 2}`). POST request bodies are limited to 256 KiB, with a five-second socket read timeout.
- Batch: ID + scenario per entry; 16 items, 4 workers maximum. Ordered results, isolated failures, successful-input SHA-256 fingerprints.

Raw HTTP request in PowerShell:

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

These interfaces bind to loopback for local experimentation.

</details>
