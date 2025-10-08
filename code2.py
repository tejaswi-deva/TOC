import ast

class StackCodeGenerator(ast.NodeVisitor):
    def __init__(self):
        self.instructions = []

    def visit_BinOp(self, node):
        # Generate code for left operand
        self.visit(node.left)
        # Generate code for right operand
        self.visit(node.right)

        # Generate operator
        if isinstance(node.op, ast.Add):
            self.instructions.append("ADD")
        elif isinstance(node.op, ast.Sub):
            self.instructions.append("SUB")
        elif isinstance(node.op, ast.Mult):
            self.instructions.append("MUL")
        elif isinstance(node.op, ast.Div):
            self.instructions.append("DIV")

    def visit_Name(self, node):
        self.instructions.append(f"PUSH {node.id}")

    def visit_Constant(self, node):
        self.instructions.append(f"PUSH {node.value}")

def generate_stack_code(expr: str):
    tree = ast.parse(expr, mode='eval')
    generator = StackCodeGenerator()
    generator.visit(tree.body)
    return generator.instructions


# Example usage
expr = "(a+b)*c"
code = generate_stack_code(expr)

print("Input Expression:", expr)
print("Generated Assembly:")
print("\n".join(code))
