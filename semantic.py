from ast_nodes import *
class SemanticError(Exception): pass

class SemanticAnalyzer:
    def __init__(self, ast):
        self.ast = ast
        self.symbols = {}  # simple var -> type ('shape' or 'number')

    def analyze(self):
        for s in self.ast.statements:
            self.visit(s)

    def visit(self, node):
        name = type(node).__name__
        return getattr(self, 'visit_' + name)(node)

    def visit_Program(self, node):
        for s in node.statements: self.visit(s)

    def visit_Number(self, node): return 'number'
    def visit_Var(self, node):
        if node.name not in self.symbols:
            raise SemanticError(f'Undefined variable {node.name}')
        return self.symbols[node.name]

    def visit_BinaryOp(self, node):
        lt = self.visit(node.left); rt = self.visit(node.right)
        if lt!='number' or rt!='number':
            raise SemanticError('Binary ops only on numbers')
        return 'number'

    def visit_Call(self, node):
        # Calls: square, circle, rectangle -> create shape (shape)
        if node.name in ('square','circle','rectangle'):
            # args must be numbers
            for a in node.args:
                if self.visit(a)!='number':
                    raise SemanticError('Shape args must be numeric')
            return 'shape'
        # runtime operations like move, resize, rotate expect shape first arg then numbers
        if node.name in ('move','resize','rotate'):
            if len(node.args) < 2:
                raise SemanticError(f'{node.name} requires arguments')
            t = self.visit(node.args[0])
            if t!='shape':
                raise SemanticError(f'{node.name} first arg must be shape')
            for a in node.args[1:]:
                if self.visit(a)!='number':
                    raise SemanticError(f'{node.name} numeric args expected')
            return 'void'
        # user functions - assume exist
        return 'number'

    def visit_Assign(self, node):
        t = self.visit(node.expr)
        self.symbols[node.target] = t
        return t

    def visit_ExprStmt(self, node):
        return self.visit(node.expr)

    def visit_Function(self, node):
        # add function name as symbol (callable)
        self.symbols[node.name] = 'function'
        # create local scope for function body (not fully nested for simplicity)
        saved = dict(self.symbols)
        for p in node.params: self.symbols[p]='number'
        for s in node.body: self.visit(s)
        self.symbols = saved

    def visit_ForLoop(self, node):
        # init, cond, post are statements/exprs
        self.visit(node.init)
        self.visit(node.cond)
        self.visit(node.post)
        for s in node.body: self.visit(s)

    def visit_IfStmt(self, node):
        self.visit(node.cond)
        for s in node.then_body: self.visit(s)

