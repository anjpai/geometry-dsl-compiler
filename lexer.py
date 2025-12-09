import re
from collections import namedtuple

Token = namedtuple('Token', ['type', 'value', 'line', 'col'])

TOKEN_SPEC = [
    ('NUMBER',   r'\d+(?:\.\d+)?'),
    ('ID',       r'[A-Za-z_]\w*'),
    ('OP',       r'\+|\-|\*|\/|==|!=|<=|>=|<|>|='),
    ('LPAREN',   r'\('),
    ('RPAREN',   r'\)'),
    ('LBRACE',   r'\{'),
    ('RBRACE',   r'\}'),
    ('COMMA',    r','),
    ('SEMICOLON',r';'),
    ('NEWLINE',  r'\n'),
    ('SKIP',     r'[ \t]+'),
    ('COMMENT',  r'#[^\n]*'),
]

MASTER = re.compile('|'.join('(?P<%s>%s)' % pair for pair in TOKEN_SPEC))

KEYWORDS = {'for','if','function','return','while'}

def tokenize(code):
    line = 1; col = 1; pos = 0
    mo = MASTER.match(code, pos)
    while mo:
        kind = mo.lastgroup; val = mo.group()
        if kind == 'NEWLINE':
            line += 1; col = 1; pos = mo.end(); mo = MASTER.match(code, pos); continue
        if kind == 'SKIP' or kind == 'COMMENT':
            pos = mo.end(); col += len(val); mo = MASTER.match(code, pos); continue
        if kind == 'ID' and val in KEYWORDS:
            kind = val.upper()
        yield Token(kind, val, line, col)
        pos = mo.end(); col += len(val); mo = MASTER.match(code, pos)
    yield Token('EOF','',line,col)

