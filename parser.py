"""Recursive-descent syntax analyzer. Produces a simple AST."""
class ParseError(Exception):
    pass

class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def current(self):
        return self.tokens[self.pos]

    def check(self, value=None, typ=None):
        t = self.current()
        return (value is None or t.value == value) and (typ is None or t.type == typ)

    def advance(self):
        t = self.current()
        if t.type != "EOF":
            self.pos += 1
        return t

    def expect(self, value=None, typ=None):
        if not self.check(value, typ):
            t = self.current()
            wanted = value if value is not None else typ
            raise ParseError(f"Syntax error at line {t.line}: expected {wanted}, got {t.value or 'end of input'!r}")
        return self.advance()

    def parse(self):
        statements = []
        while not self.check(typ="EOF"):
            statements.append(self.statement())
        return {"type": "Program", "children": statements}

    def statement(self):
        if self.check(typ="KEYWORD") and self.current().value in ("int", "float", "string", "bool"):
            return self.declaration()
        if self.check("function"):
            return self.function()
        if self.check("if"):
            return self.if_statement()
        if self.check("while"):
            return self.while_statement()
        if self.check("for"):
            return self.for_statement()
        if self.check("return"):
            self.advance()
            value = None if self.check(";") else self.expression()
            self.expect(";")
            return {"type": "Return", "value": value}
        if self.check("print"):
            self.advance()
            self.expect("(")
            value = self.expression()
            self.expect(")")
            self.expect(";")
            return {"type": "Print", "value": value}
        if self.check("{"):
            return self.block()
        if self.check(typ="IDENTIFIER"):
            name = self.advance().value
            if self.check("="):
                self.advance()
                value = self.expression()
                self.expect(";")
                return {"type": "Assignment", "name": name, "value": value}
            if self.check("("):
                args = self.arguments()
                self.expect(";")
                return {"type": "Call", "name": name, "args": args}
            t = self.current()
            raise ParseError(f"Syntax error at line {t.line}: expected assignment or function call")
        t = self.current()
        raise ParseError(f"Syntax error at line {t.line}: unexpected token {t.value!r}")

    def declaration(self):
        dtype = self.advance().value
        name = self.expect(typ="IDENTIFIER").value
        value = None
        if self.check("="):
            self.advance()
            value = self.expression()
        self.expect(";")
        return {"type": "Declaration", "data_type": dtype, "name": name, "value": value}

    def function(self):
        self.expect("function")
        name = self.expect(typ="IDENTIFIER").value
        self.expect("(")
        params = []
        if not self.check(")"):
            while True:
                dtype = self.expect(typ="KEYWORD").value
                pname = self.expect(typ="IDENTIFIER").value
                params.append({"type": dtype, "name": pname})
                if not self.check(","):
                    break
                self.advance()
        self.expect(")")
        body = self.block()
        return {"type": "Function", "name": name, "params": params, "body": body}

    def if_statement(self):
        self.expect("if")
        self.expect("(")
        condition = self.expression()
        self.expect(")")
        then = self.block()
        otherwise = None
        if self.check("else"):
            self.advance()
            otherwise = self.block()
        return {"type": "If", "condition": condition, "then": then, "else": otherwise}

    def while_statement(self):
        self.expect("while")
        self.expect("(")
        condition = self.expression()
        self.expect(")")
        return {"type": "While", "condition": condition, "body": self.block()}

    def for_statement(self):
        self.expect("for")
        self.expect("(")
        init = None
        if not self.check(";"):
            if self.check(typ="KEYWORD"):
                init = self.declaration()
            else:
                name = self.expect(typ="IDENTIFIER").value
                self.expect("=")
                init = {"type": "Assignment", "name": name, "value": self.expression()}
                self.expect(";")
        else:
            self.expect(";")
        condition = None if self.check(";") else self.expression()
        self.expect(";")
        update = None
        if not self.check(")"):
            name = self.expect(typ="IDENTIFIER").value
            if self.check("="):
                self.advance()
                update = {"type": "Assignment", "name": name, "value": self.expression()}
            else:
                raise ParseError(f"Syntax error at line {self.current().line}: expected '=' in for update")
        self.expect(")")
        return {"type": "For", "init": init, "condition": condition, "update": update, "body": self.block()}

    def block(self):
        self.expect("{")
        items = []
        while not self.check("}") and not self.check(typ="EOF"):
            items.append(self.statement())
        self.expect("}")
        return {"type": "Block", "children": items}

    def arguments(self):
        self.expect("(")
        args = []
        if not self.check(")"):
            while True:
                args.append(self.expression())
                if not self.check(","):
                    break
                self.advance()
        self.expect(")")
        return args

    # Precedence: ||, &&, equality, comparison, +/-, */, unary, primary
    def expression(self):
        return self.binary(0)

    PRECEDENCE = {"||": 1, "&&": 2, "==": 3, "!=": 3,
                  "<": 4, ">": 4, "<=": 4, ">=": 4,
                  "+": 5, "-": 5, "*": 6, "/": 6, "%": 6}

    def binary(self, min_prec):
        left = self.unary()
        while self.current().value in self.PRECEDENCE and self.PRECEDENCE[self.current().value] >= min_prec:
            op = self.advance().value
            prec = self.PRECEDENCE[op]
            right = self.binary(prec + 1)
            left = {"type": "BinaryOp", "operator": op, "left": left, "right": right}
        return left

    def unary(self):
        if self.current().value in ("!", "-"):
            op = self.advance().value
            return {"type": "UnaryOp", "operator": op, "operand": self.unary()}
        return self.primary()

    def primary(self):
        t = self.current()
        if t.type in ("NUMBER", "STRING"):
            self.advance()
            return {"type": "Literal", "value": t.value}
        if t.value in ("true", "false"):
            self.advance()
            return {"type": "Literal", "value": t.value}
        if t.type == "IDENTIFIER":
            name = self.advance().value
            if self.check("("):
                return {"type": "Call", "name": name, "args": self.arguments()}
            return {"type": "Identifier", "name": name}
        if self.check("("):
            self.advance()
            expr = self.expression()
            self.expect(")")
            return expr
        raise ParseError(f"Syntax error at line {t.line}: expected expression, got {t.value or 'end of input'!r}")
