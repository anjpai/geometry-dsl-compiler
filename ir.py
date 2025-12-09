from ast_nodes import *
import itertools

class IRInstr:
    def __init__(self, op, args):
        self.op = op; self.args = args
    def __repr__(self): return f'{self.op} {self.args}'

class IRBuilder:
    def __init__(self):
        self.instructions = []
        self.tempcnt = 0

    def new_temp(self):
        self.tempcnt += 1; return f't{self.tempcnt}'

    def emit(self, op, args):
        self.instructions.append(IRInstr(op, args))

    def build(self, node):
        # program
        for s in node.statements:
            self.emit_stmt(s)
        return self.instructions

    def emit_stmt(self, s):
        from ast_nodes import Assign, ExprStmt, Function, ForLoop, IfStmt
        if isinstance(s, Assign):
            v = self.emit_expr(s.expr)
            self.emit('MOV', (s.target, v))
        elif isinstance(s, ExprStmt):
            self.emit_expr(s.expr)
        elif isinstance(s, Function):
            # For simplicity, functions are not lowered to IR fully; emit a label.
            self.emit('FUNC', (s.name,))
            for st in s.body: self.emit_stmt(st)
            self.emit('ENDFUNC', (s.name,))
        elif isinstance(s, ForLoop):
            # Very simplistic lowering: expect init is assign, cond is comparison, post is assign
            start = f'LBL{self.new_temp()}'; end = f'LBL{self.new_temp()}'
            self.emit_stmt(s.init)
            self.emit('LABEL', (start,))
            cond = self.emit_expr(s.cond)
            self.emit('JZ', (cond, end))
            for st in s.body: self.emit_stmt(st)
            self.emit_stmt(s.post)
            self.emit('JMP', (start,))
            self.emit('LABEL', (end,))
        elif isinstance(s, IfStmt):
            else_lbl = f'LBL{self.new_temp()}'; end_lbl = f'LBL{self.new_temp()}'
            cond = self.emit_expr(s.cond)
            self.emit('JZ', (cond, else_lbl))
            for st in s.then_body: self.emit_stmt(st)
            self.emit('JMP', (end_lbl,))
            self.emit('LABEL', (else_lbl,))
            if s.else_body:
                for st in s.else_body: self.emit_stmt(st)
            self.emit('LABEL', (end_lbl,))
        else:
            raise Exception('Unknown stmt '+str(type(s)))

    def emit_expr(self, e):
        from ast_nodes import Number, Var, BinaryOp, Call
        if isinstance(e, Number):
            t = self.new_temp(); self.emit('LOAD_CONST', (t, e.value)); return t
        if isinstance(e, Var):
            return e.name
        if isinstance(e, BinaryOp):
            l = self.emit_expr(e.left); r = self.emit_expr(e.right)
            t = self.new_temp(); self.emit('BINOP', (t, e.op, l, r)); return t
        if isinstance(e, Call):
            # call lowering: evaluate args and emit CALL with temp result
            args = [self.emit_expr(a) for a in e.args]
            t = self.new_temp()
            self.emit('CALL', (t, e.name, args))
            return t
        raise Exception('Unknown expr '+str(type(e)))

