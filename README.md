# Expression Compiler

[![Tests](https://github.com/Ykpern/expression-compiler/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/expression-compiler/actions/workflows/tests.yml)

A tiny compiler is a clear demonstration of the path from source text to an executable representation. The project keeps the language deliberately narrow so unsupported constructs can be rejected without evaluating arbitrary Python.

## How it works

The compiler traverses supported expression AST nodes and emits stack instructions. The executor applies arithmetic to operands with a defined error path. A separate constant folder recursively evaluates approved integer operations and counts how many runtime operations could be removed.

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

## Getting started

**Requirements:** Python 3.12 (CI version). The repository has no third-party package installation step.

```sh
git clone https://github.com/Ykpern/expression-compiler.git
cd expression-compiler
```

Run the complete example without starting a server:

```sh
python report_cli.py --input examples/scenario.json --output report.json
```

For the interactive workbench, start the local service:

```sh
python server.py --port 8000
```

Visit <http://127.0.0.1:8000>. The page loads a sample scenario, lets you edit its JSON, sends it to the local workflow and displays the returned report. Use the export feature to save a JSON result.

## Input and sample results

`expressions` contains arithmetic expressions; syntax such as arbitrary calls is not supported.

| Field | Shape in the fixture |
| --- | --- |
| `expressions` | array (4 items; string) |

The shipped input in `examples/scenario.json` is reproduced below.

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

### What to look for in the report

The values below come from an actual local run of the shipped fixture. Arrays and long objects are summarized where necessary; the full command output contains every field. Timings, random IDs or platform-dependent measurements can vary.

| Result field | Meaning | Sample result |
| --- | --- | --- |
| `compiled` | Successfully compiled expressions | `2` |
| `rejected` | Rejected expressions | `2` |
| `engineering_analysis.eliminated_ops` | Operations removed by constant folding | `3` |

The `engineering_analysis` section comes from `constant_optimizer.py`. It uses the assumptions described in the implementation notes above.

### Experiment

Try nested arithmetic, floor division by zero and an unsupported call; inspect the compile and optimization outcomes.

## Repository map

| File or directory | Responsibility |
| --- | --- |
| [`bytecode_compiler.py`](bytecode_compiler.py) | Compile and execute stack code. |
| [`expression_suite.py`](expression_suite.py) | Parse the current scenario and assemble the primary and independent reports. |
| [`constant_optimizer.py`](constant_optimizer.py) | Fold supported constants. |
| [`examples/scenario.json`](examples/scenario.json) | Reproducible input used by the report and tests. |
| `report_cli.py` | Offline JSON entry point, validation and optional atomic report output. |
| `server.py` | Loopback HTTP API and static workbench assets. |
| `client.py` | Local HTTP client with JSON responses and structured errors. |
| `batch_runner.py` / `examples/batch.json` | Bounded concurrent execution and its runnable input. |
| `dashboard/` | HTML, CSS and JavaScript for the scenario editor and report view. |
| `test_*` | Standalone core tests plus scenario, analysis and integration verification. |
| `.github/workflows/tests.yml` | CI commands for the repository. |

## Local API and batch execution

The service listens on loopback; it is for development rather than public deployment. While the server is running, the Python client can execute the same scenario through HTTP:

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
```

| Method | Endpoint | Behavior |
| --- | --- | --- |
| `GET` | `/api/info` | Project title and request-size metadata. |
| `GET` | `/api/scenario` | Complete sample scenario. |
| `POST` | `/api/run` | Accept one JSON scenario and return its report. |
| `POST` | `/api/batch` | Accept `{ "items": [...], "workers": 2 }` and return ordered per-scenario results. |

Example of an equivalent request in PowerShell (with the server running):

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

Run several scenarios locally without HTTP:

```sh
python batch_runner.py examples/batch.json --workers 2
```

Each batch entry includes a unique ID and a scenario object. The batch runner accepts up to sixteen scenarios and four workers, preserves input order, isolates invalid entries and includes a SHA-256 fingerprint of each successful input. No report is written unless an output path is explicitly requested.

## Tests

The scenario and `constant_optimizer.py` tests check sample-specific behavior, the merged report and preservation of the input. Server and client tests make real loopback HTTP requests; the batch tests cover bounded execution, order and failure isolation.

A regression check from [`test_constant_optimizer.py`](test_constant_optimizer.py) pins the following sample expectations (excerpt):

```python
self.assertEqual(report['expressions'][0]['constant'], 20)
self.assertIn('error', report['expressions'][2])
```

Run the same standalone test scripts configured in GitHub Actions:

```sh
python test_bytecode_compiler.py
python test_expression_suite.py
python test_server.py
python test_constant_optimizer.py
python test_client.py
python test_batch_runner.py
```

## Scope and trade-offs

Only a small expression subset is implemented. There are no variables, general function calls, types, or arbitrary source execution.
