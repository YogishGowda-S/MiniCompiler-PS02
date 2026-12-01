"""Readable parse-tree printer for the AST."""
def _label(node):
    if not isinstance(node, dict):
        return str(node)
    kind = node.get("type", "Node")
    if kind == "Declaration":
        return f"Declaration ({node['data_type']} {node['name']})"
    if kind in ("Identifier", "Literal"):
        return f"{kind} ({node.get('name', node.get('value'))})"
    if kind in ("BinaryOp", "UnaryOp"):
        return f"{kind} ({node['operator']})"
    if kind in ("Function", "Call"):
        return f"{kind} ({node['name']})"
    if kind == "Assignment":
        return f"Assignment ({node['name']})"
    return kind

def _children(node):
    if not isinstance(node, dict):
        return []
    result = []
    for key, value in node.items():
        if key == "type":
            continue
        if isinstance(value, dict):
            result.append(value)
        elif isinstance(value, list):
            result.extend(x for x in value if isinstance(x, dict))
    return result

def format_tree(ast):
    lines = []
    def visit(node, prefix="", last=True, root=False):
        label = _label(node)
        lines.append(label if root else prefix + ("└── " if last else "├── ") + label)
        kids = _children(node)
        for i, child in enumerate(kids):
            visit(child, prefix + ("" if root else ("    " if last else "│   ")), i == len(kids)-1)
    visit(ast, root=True)
    return "\n".join(lines)
