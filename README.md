# MiniCompiler-PS02

A beginner-friendly mini compiler prototype for the Automata Hackathon (PS02).

## Requirements
- Python 3
- No third-party packages

## Run on Windows
Open this folder in VS Code. In the terminal run:

```powershell
py main.py
```

Paste your program, then type `END` on a separate line to compile it. If you enter no program, the built-in sample is compiled.

## Files
- `lexer.py` — tokenizes keywords, identifiers, numbers, strings, operators and symbols; reports invalid characters with line/column.
- `parser.py` — recursive-descent parser for declarations, assignments, expressions, print, if/else, while, for, functions, calls and return.
- `parse_tree.py` — formats the parser's AST as a readable tree.
- `main.py` — runs the compiler pipeline.
- `test_cases.txt` — sample valid and invalid programs.

## Supported language examples

```text
int total = 10;
if (total > 5) {
    print(total + 2);
}

function add(int a, int b) {
    return a + b;
}
```

## Team integration
Keep each module's public interface stable:
- `tokenize(source)` returns `(tokens, errors)`.
- `Parser(tokens).parse()` returns an AST or raises `ParseError`.
- `format_tree(ast)` returns a printable tree string.

This is a prototype for a hackathon demonstration, not a production compiler. It performs lexical and syntax analysis; it does not execute the input program or perform full semantic/type checking.
