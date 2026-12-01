from lexer import tokenize
from parser import Parser
from parse_tree import format_tree
from interpreter import Interpreter, RuntimeErrorInProgram


def main():

    print("=" * 60)
    print("             MINI COMPILER - PS02")
    print("       LEXICAL AND SYNTAX ANALYSIS")
    print("=" * 60)

    print("\nEnter your program below.")
    print("Type END on a new line to compile and execute.")
    print("-" * 60)

    source_lines = []

    while True:
        try:
            line = input()
        except EOFError:
            break

        if line.strip() == "END":
            break

        source_lines.append(line)

    source_code = "\n".join(source_lines)

    if not source_code.strip():
        print("\nNo source code entered.")
        return

    # PHASE 1: LEXICAL ANALYSIS

    print("\n========== 1. LEXICAL ANALYSIS ==========")

    tokens, errors = tokenize(source_code)

    for token in tokens:
        if token.type != "EOF":
            print(token)

    if errors:
        print("\nLexical Errors:")

        for error in errors:
            print(error)

        print("\nCompilation stopped due to lexical errors.")
        return

    print("\nLexical Analysis: SUCCESS")

    # PHASE 2: SYNTAX ANALYSIS

    print("\n========== 2. SYNTAX ANALYSIS ==========")

    try:
        parser = Parser(tokens)
        ast = parser.parse()

        print("Syntax: VALID")

    except Exception as error:
        print("Syntax: INVALID")
        print("Syntax Error:", error)
        print("\nCompilation stopped.")
        return

    # PHASE 3: PARSE TREE

    print("\n========== 3. PARSE TREE ==========")

    print(format_tree(ast))

    # PHASE 4: PROGRAM EXECUTION

    print("\n========== 4. PROGRAM EXECUTION ==========")

    try:
        interpreter = Interpreter()

        program_output = interpreter.run(ast)

        print("\n------------- PROGRAM OUTPUT -------------")

        if program_output:
            for result in program_output:
                print(result)
        else:
            print("(No output generated)")

        print("------------------------------------------")
        print("\nExecution: SUCCESS")

    except RuntimeErrorInProgram as error:
        print("\nRuntime Error:", error)
        print("Execution: FAILED")

    except Exception as error:
        print("\nUnexpected Error:", error)
        print("Execution: FAILED")


if __name__ == "__main__":
    main()