# Geometry DSL Compiler (Course Project)
This project implements a small **domain-specific language (DSL)** and a compiler for geometric shapes inspired by the paper: "Efficient Compiler Design for a Geometric Shape Domain-Specific Language" (Priya Gupta et al.). fileciteturn0file0

## What is included
- A lexer, parser (recursive-descent), AST, semantic checker, simple IR, optimizer (constant folding, common subexpression elimination, dead-code elimination, loop unrolling), and code generator that emits Python runtime calls.
- A tiny runtime (`runtime.py`) that stores shapes and can render them with matplotlib.
- CLI `cli.py` to compile and run DSL programs and generate PNG output.
- Example DSL programs in `examples/` (benchmarks and demos).
- A zipped package you can run locally.

## Requirements
- Python 3.8+
- pip packages: matplotlib (for drawing)

Install deps:
```bash
pip install matplotlib
```

## Quick run
```bash
# unzip if needed, or run inside the folder
python cli.py run examples/bench1.dsl --out output.png
# Or compile to python
python cli.py compile examples/bench1.dsl --out compiled.py
python compiled.py  # runs produced python program
```

## Files
- `lexer.py` – splits source into tokens.
- `parser.py` – produces AST from tokens.
- `ast.py` – AST node classes.
- `semantic.py` – simple semantic checks and symbol table.
- `ir.py` – produces IR from AST.
- `optimizer.py` – applies constant folding, CSE, DCE, loop unrolling.
- `codegen.py` – generates Python code that uses runtime API.
- `runtime.py` – runtime library for shapes and drawing.
- `cli.py` – command-line interface to compile and run.

## About correctness and project suitability
This implementation focuses on clarity and includes core compiler phases and optimizations described in the paper. It is designed to be educational and suitable for a compiler design class project: you can extend it with new shapes, advanced optimizations, or a backend that targets another language.
