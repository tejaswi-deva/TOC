import ast

class Optimizer(ast.NodeTransformer):
    def visit_BinOp(self, node):
        # Recursively optimize child nodes
        self.generic_visit(node)

        # Constant folding (e.g., 2 * 8 -> 16)
        if isinstance(node.left, ast.Constant) and isinstance(node.right, ast.Constant):
            return ast.Constant(eval(compile(ast.Expression(node), '', 'eval')))

        # Strength reduction rules
        if isinstance(node.op, ast.Mult):
            # x * 1 -> x
            if isinstance(node.right, ast.Constant) and node.right.value == 1:
                return node.left
            if isinstance(node.left, ast.Constant) and node.left.value == 1:
                return node.right
            # x * 0 -> 0
            if (isinstance(node.right, ast.Constant) and node.right.value == 0) or \
               (isinstance(node.left, ast.Constant) and node.left.value == 0):
                return ast.Constant(0)

        if isinstance(node.op, ast.Add):
            # x + 0 -> x
            if isinstance(node.right, ast.Constant) and node.right.value == 0:
                return node.left
            if isinstance(node.left, ast.Constant) and node.left.value == 0:
                return node.right

        return node

def optimize_code(code):
    tree = ast.parse(code)

    # Apply transformations
    optimizer = Optimizer()
    optimized_tree = optimizer.visit(tree)
    ast.fix_missing_locations(optimized_tree)

    # Dead code elimination (simple: remove unused assignments)
    assigned = {}
    used = set()

    for node in optimized_tree.body:
        if isinstance(node, ast.Assign):
            var = node.targets[0].id
            assigned[var] = node
            # Check usage in later nodes
            for n in optimized_tree.body:
                if isinstance(n, ast.Assign) and var in ast.dump(n.value):
                    used.add(var)

    # Keep only used variables
    new_body = []
    for node in optimized_tree.body:
        if isinstance(node, ast.Assign):
            var = node.targets[0].id
            if var in used or any(var in ast.dump(n) for n in optimized_tree.body):
                new_body.append(node)
        else:
            new_body.append(node)

    optimized_tree.body = new_body

    # Generate back source code
    return ast.unparse(optimized_tree)


# Example usage
code = """
x = 2 * 8
y = x * 1
z = y + 0
"""

print("Original Code:\n", code)
optimized = optimize_code(code)
print("Optimized Code:\n", optimized)
