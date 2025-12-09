from lexer import tokenize, Token
from ast_nodes import *
from collections import deque

class ParserError(Exception): pass

class Parser:
    def __init__(self, code):
        self.tokens = deque(tokenize(code))
        self.tok = None
        self.next()

    def next(self):
        self.tok = self.tokens.popleft()

    def accept(self, ttype):
        if self.tok.type == ttype:
            val = self.tok.value
            self.next()
            return val
        return None

    def expect(self, ttype):
        if self.tok.type != ttype:
            raise ParserError(f'Expected {ttype} but got {self.tok.type} at {self.tok.line}:{self.tok.col}')
        return self.accept(ttype)

    def parse(self):
        stmts = []
        while self.tok.type != 'EOF':
            if self.tok.type == 'FUNCTION':
                stmts.append(self.parse_function())
            else:
                stmts.append(self.parse_statement())
        return Program(stmts)

    def parse_function(self):
        self.expect('FUNCTION')
        name = self.expect('ID')
        self.expect('LPAREN'); params = []
        if self.tok.type != 'RPAREN':
            params.append(self.expect('ID'))
            while self.accept('COMMA'):
                params.append(self.expect('ID'))
        self.expect('RPAREN')
        self.expect('LBRACE')
        body = []
        while self.tok.type != 'RBRACE':
            body.append(self.parse_statement())
        self.expect('RBRACE')
        return Function(name, params, body)

    def parse_statement(self):
        # assignment or expression or control
        if self.tok.type == 'ID' and len(self.tokens)>0 and self.tokens[0].type == 'OP' and self.tokens[0].value == '=':
            target = self.expect('ID')
            self.expect('OP')  # =
            expr = self.parse_expr()
            # optional newline or semicolon
            if self.tok.type == 'SEMICOLON': self.next()
            return Assign(target, expr)
        if self.tok.type == 'FOR' or (self.tok.type == 'ID' and self.tok.value == 'for'):
            return self.parse_for()
        if self.tok.type == 'IF':
            return self.parse_if()
        # expression statement (call)
        expr = self.parse_expr()
        if self.tok.type == 'SEMICOLON': self.next()
        return ExprStmt(expr)

    def parse_for(self):
        # Accept either keyword FOR or identifier 'for'
        if self.tok.type == 'FOR':
            self.expect('FOR')
        elif self.tok.type == 'ID' and self.tok.value == 'for':
            self.expect('ID')
        else:
            raise ParserError('Expected for')
        self.expect('LPAREN')
        init = None
        # allow empty init (e.g., for (; cond; post) )
        if self.tok.type != 'SEMICOLON':
            init = self.parse_statement()
        else:
            # consume empty init semicolon
            self.next()
        # parse condition
        if self.tok.type != 'SEMICOLON':
            cond = self.parse_expr()
        else:
            cond = Number(1)  # default true
        self.expect('SEMICOLON')
        # post expression (can be empty)
        if self.tok.type != 'RPAREN':
            post = self.parse_statement()
        else:
            post = None
        self.expect('RPAREN')
        self.expect('LBRACE')
        body = []
        while self.tok.type != 'RBRACE':
            body.append(self.parse_statement())
        self.expect('RBRACE')
        # If init or post were None, provide dummies
        if init is None:
            init = ExprStmt(Number(0))
        if post is None:
            post = ExprStmt(Number(0))
        return ForLoop(init, cond, post, body)

    def parse_if(self):
        self.expect('IF')
        self.expect('LPAREN')
        cond = self.parse_expr()
        self.expect('RPAREN')
        self.expect('LBRACE')
        then_body = []
        while self.tok.type != 'RBRACE':
            then_body.append(self.parse_statement())
        self.expect('RBRACE')
        return IfStmt(cond, then_body)

    def parse_expr(self):
        # entry point for expressions: include comparisons
        return self.parse_comparison()

    def parse_comparison(self):
        # handle relational and equality operators: <, >, <=, >=, ==, !=
        node = self.parse_term()
        while self.tok.type == 'OP' and self.tok.value in ('==','!=','<','>','<=','>='):
            op = self.tok.value; self.next()
            right = self.parse_term()
            node = BinaryOp(node, op, right)
        return node

    def parse_term(self):
        node = self.parse_factor()
        while self.tok.type == 'OP' and self.tok.value in ('+','-'):
            op = self.tok.value; self.next()
            right = self.parse_factor()
            node = BinaryOp(node, op, right)
        return node

    def parse_factor(self):
        node = self.parse_unary()
        while self.tok.type == 'OP' and self.tok.value in ('*','/'):
            op = self.tok.value; self.next()
            right = self.parse_unary()
            node = BinaryOp(node, op, right)
        return node

    def parse_unary(self):
        if self.tok.type == 'OP' and self.tok.value == '-':
            self.next()
            node = self.parse_primary()
            return BinaryOp(Number(0), '-', node)
        return self.parse_primary()

    def parse_primary(self):
        if self.tok.type == 'NUMBER':
            val = float(self.tok.value); self.next(); return Number(val)
        if self.tok.type == 'ID':
            name = self.tok.value; self.next()
            if self.tok.type == 'LPAREN':
                self.next(); args = []
                if self.tok.type != 'RPAREN':
                    args.append(self.parse_expr())
                    while self.accept('COMMA'):
                        args.append(self.parse_expr())
                self.expect('RPAREN')
                return Call(name, args)
            return Var(name)
        if self.tok.type == 'LPAREN':
            self.next(); node = self.parse_expr(); self.expect('RPAREN'); return node
        raise ParserError(f'Unexpected token {self.tok}')
