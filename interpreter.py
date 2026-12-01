import ast


class RuntimeErrorInProgram(Exception):
    pass


class ReturnSignal(Exception):
    def __init__(self, value):
        self.value = value


class Environment:
    def __init__(self, parent=None):
        self.values = {}
        self.parent = parent

    def declare(self, name, value):
        if name in self.values:
            raise RuntimeErrorInProgram(
                f"Variable '{name}' is already declared."
            )
        self.values[name] = value

    def get(self, name):
        if name in self.values:
            return self.values[name]

        if self.parent:
            return self.parent.get(name)

        raise RuntimeErrorInProgram(
            f"Variable '{name}' is not declared."
        )

    def assign(self, name, value):
        if name in self.values:
            self.values[name] = value
            return

        if self.parent:
            self.parent.assign(name, value)
            return

        raise RuntimeErrorInProgram(
            f"Variable '{name}' is not declared."
        )


class Interpreter:

    def __init__(self):
        self.global_env = Environment()
        self.functions = {}
        self.output = []
        self.loop_limit = 10000

    def run(self, ast_node):
        self.output = []

        statements = ast_node["children"]

        # Register all functions first.
        for statement in statements:
            if statement["type"] == "Function":
                name = statement["name"]

                if name in self.functions:
                    raise RuntimeErrorInProgram(
                        f"Function '{name}' is already declared."
                    )

                self.functions[name] = statement

        # Execute normal statements.
        for statement in statements:
            if statement["type"] != "Function":
                self.execute_statement(
                    statement, self.global_env
                )

        return self.output

    def execute_statement(self, node, env):

        kind = node["type"]

        # Variable declaration
        if kind == "Declaration":
            value = None

            if node["value"] is not None:
                value = self.evaluate(node["value"], env)

            env.declare(node["name"], value)

        # Variable assignment
        elif kind == "Assignment":
            value = self.evaluate(node["value"], env)
            env.assign(node["name"], value)

        # Print statement
        elif kind == "Print":
            value = self.evaluate(node["value"], env)
            self.output.append(str(value))

        # Block
        elif kind == "Block":
            block_env = Environment(env)

            for statement in node["children"]:
                self.execute_statement(statement, block_env)

        # If / Else
        elif kind == "If":
            condition = self.evaluate(node["condition"], env)

            if condition:
                self.execute_statement(node["then"], env)

            elif node["else"] is not None:
                self.execute_statement(node["else"], env)

        # While loop
        elif kind == "While":
            count = 0

            while self.evaluate(node["condition"], env):

                count += 1

                if count > self.loop_limit:
                    raise RuntimeErrorInProgram(
                        "Loop limit exceeded."
                    )

                self.execute_statement(node["body"], env)

        # For loop
        elif kind == "For":
            loop_env = Environment(env)

            if node["init"] is not None:
                self.execute_statement(
                    node["init"], loop_env
                )

            count = 0

            while (
                node["condition"] is None
                or self.evaluate(node["condition"], loop_env)
            ):

                count += 1

                if count > self.loop_limit:
                    raise RuntimeErrorInProgram(
                        "Loop limit exceeded."
                    )

                self.execute_statement(
                    node["body"], loop_env
                )

                if node["update"] is not None:
                    self.execute_statement(
                        node["update"], loop_env
                    )

        # Function declaration
        elif kind == "Function":
            pass

        # Return statement
        elif kind == "Return":
            value = None

            if node["value"] is not None:
                value = self.evaluate(node["value"], env)

            raise ReturnSignal(value)

        # Function call as a statement
        elif kind == "Call":
            arguments = [
                self.evaluate(arg, env)
                for arg in node["args"]
            ]

            self.call_function(
                node["name"], arguments
            )

        else:
            raise RuntimeErrorInProgram(
                f"Unsupported statement: {kind}"
            )

    def evaluate(self, node, env):

        if node is None:
            return None

        kind = node["type"]

        # Literal values
        if kind == "Literal":
            value = node["value"]

            if value == "true":
                return True

            if value == "false":
                return False

            if isinstance(value, str):
                if value.startswith('"') and value.endswith('"'):
                    return ast.literal_eval(value)

                if value.replace(".", "", 1).isdigit():
                    if "." in value:
                        return float(value)
                    return int(value)

            return value

        # Variable
        if kind == "Identifier":
            return env.get(node["name"])

        # Unary operations
        if kind == "UnaryOp":
            value = self.evaluate(node["operand"], env)
            operator = node["operator"]

            if operator == "-":
                return -value

            if operator == "!":
                return not value

        # Binary operations
        if kind == "BinaryOp":

            operator = node["operator"]

            left = self.evaluate(node["left"], env)

            if operator == "&&":
                return bool(left) and bool(
                    self.evaluate(node["right"], env)
                )

            if operator == "||":
                return bool(left) or bool(
                    self.evaluate(node["right"], env)
                )

            right = self.evaluate(node["right"], env)

            operations = {
                "+": lambda: left + right,
                "-": lambda: left - right,
                "*": lambda: left * right,
                "/": lambda: left / right,
                "%": lambda: left % right,
                "==": lambda: left == right,
                "!=": lambda: left != right,
                "<": lambda: left < right,
                ">": lambda: left > right,
                "<=": lambda: left <= right,
                ">=": lambda: left >= right
            }

            if operator not in operations:
                raise RuntimeErrorInProgram(
                    f"Unknown operator: {operator}"
                )

            try:
                return operations[operator]()

            except ZeroDivisionError:
                raise RuntimeErrorInProgram(
                    "Division by zero."
                )

            except TypeError as error:
                raise RuntimeErrorInProgram(str(error))

        # Function call inside an expression
        if kind == "Call":
            arguments = [
                self.evaluate(arg, env)
                for arg in node["args"]
            ]

            return self.call_function(
                node["name"], arguments
            )

        raise RuntimeErrorInProgram(
            f"Unsupported expression: {kind}"
        )

    def call_function(self, name, arguments):

        if name not in self.functions:
            raise RuntimeErrorInProgram(
                f"Function '{name}' is not defined."
            )

        function = self.functions[name]
        parameters = function["params"]

        if len(arguments) != len(parameters):
            raise RuntimeErrorInProgram(
                f"Function '{name}' expects "
                f"{len(parameters)} arguments, "
                f"but received {len(arguments)}."
            )

        local_env = Environment(self.global_env)

        for parameter, argument in zip(parameters, arguments):
            local_env.declare(
                parameter["name"], argument
            )

        try:
            self.execute_statement(
                function["body"], local_env
            )

        except ReturnSignal as result:
            return result.value

        return None