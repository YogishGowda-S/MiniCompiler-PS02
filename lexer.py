"""Lexical analyzer for the MiniCompiler language."""
import re
from dataclasses import dataclass

KEYWORDS = {"int", "float", "string", "bool", "if", "else", "while",
            "for", "function", "return", "print", "true", "false"}
TOKEN_SPEC = [
    ("COMMENT",   r"//[^\n]*"),
    ("NUMBER",    r"\d+(?:\.\d+)?"),
    ("STRING",    r'"(?:\\.|[^"\\])*"'),
    ("IDENTIFIER",r"[A-Za-z_][A-Za-z0-9_]*"),
    ("OPERATOR",  r"==|!=|<=|>=|&&|\|\||[+\-*/%=<>!]"),
    ("SYMBOL",    r"[(){};,]"),
    ("NEWLINE",   r"\n"),
    ("SKIP",      r"[ \t\r]+"),
    ("MISMATCH",  r"."),
]
MASTER = re.compile("|".join(f"(?P<{name}>{pattern})" for name, pattern in TOKEN_SPEC))

@dataclass
class Token:
    type: str
    value: str
    line: int
    column: int

    def __repr__(self):
        return f"Token({self.type}, {self.value!r}, line={self.line})"

def tokenize(source):
    tokens, errors = [], []
    line = column = 1
    for match in MASTER.finditer(source):
        kind, value = match.lastgroup, match.group()
        if kind == "NEWLINE":
            line += 1
            column = 1
            continue
        if kind in ("SKIP", "COMMENT"):
            column += len(value)
            continue
        if kind == "MISMATCH":
            errors.append(f"Lexical error at line {line}, column {column}: unexpected character {value!r}")
            column += len(value)
            continue
        if kind == "IDENTIFIER" and value in KEYWORDS:
            kind = "KEYWORD"
        elif kind == "NUMBER":
            kind = "NUMBER"
        tokens.append(Token(kind, value, line, column))
        column += len(value)
    tokens.append(Token("EOF", "", line, column))
    return tokens, errors
