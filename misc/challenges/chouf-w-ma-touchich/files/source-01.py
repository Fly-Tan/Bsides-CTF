import ast

class Neuter(ast.NodeTransformer):
    def visit(self, node):
        if isinstance(node, ast.Call):
            return self.zap_call(node)
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            return self.zap_import(node)
        return self.generic_visit(node)

    def zap_call(self, node):
        self.generic_visit(node)
        return ast.copy_location(
            ast.Call(func=ast.Name(id="stub_call", ctx=ast.Load()),
                     args=[], keywords=[]),
            node,
        )

    def zap_import(self, node):
        self.generic_visit(node)
        return ast.copy_location(
            ast.Expr(value=ast.Call(
                func=ast.Name(id="stub_import", ctx=ast.Load()),
                args=[], keywords=[])),
            node,
        )

...
env = {"__builtins__": {}, "stub_call": stub_call, "stub_import": stub_import}
exec(compile(tree, "<payload>", "exec"), env)
