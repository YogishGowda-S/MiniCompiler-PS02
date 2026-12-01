"""Run the MiniCompiler from the terminal."""
from lexer import tokenize
from parser import Parser, ParseError
from parse_tree import format_tree

SAMPLE = """\
int total = 10;
int count = 2;
if (total > count) {
    print(total + count * 3);
    while (count < 5) {
        count = count + 1;
    }
}
function add(int x, int y) {
    return x + y;
}
"""

def main():
    print("=== MINI COMPILER: PS02 ===")
    print("Paste source code. Enter a line containing only END to compile.")
    lines = []
    while True:
        try:
            line = input()
        except EOFError:
            break
        if line.strip() == "END":
            break
        lines.append(line)
    source = "\n".join(lines) if lines else SAMPLE
    tokens, lexical_errors = tokenize(source)

    print("\n--- TOKENS ---")
    for token in tokens:
        if token.type != "EOF":
            print(f"{token.type:<12} {token.value:<15} line {token.line}")

    if lexical_errors:
        print("\n--- LEXICAL ERRORS ---")
        for error in lexical_errors:
            print(error)
        print("\nCompilation stopped because lexical errors were found.")
        return

    print("\n--- SYNTAX ANALYSIS ---")
    try:
        ast = Parser(tokens).parse()
        print("Syntax: VALID")
        print("\n--- PARSE TREE ---")
        print(format_tree(ast))
    except ParseError as error:
        print("Syntax: INVALID")
        print(error)

if __name__ == "__main__":
    main()
