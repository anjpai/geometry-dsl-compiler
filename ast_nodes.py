from dataclasses import dataclass
from typing import List, Optional

@dataclass
class Node: pass

@dataclass
class Program(Node):
    statements: List[Node]

@dataclass
class Number(Node):
    value: float

@dataclass
class Var(Node):
    name: str

@dataclass
class BinaryOp(Node):
    left: Node
    op: str
    right: Node

@dataclass
class Call(Node):
    name: str
    args: List[Node]

@dataclass
class Assign(Node):
    target: str
    expr: Node

@dataclass
class ExprStmt(Node):
    expr: Node

@dataclass
class Function(Node):
    name: str
    params: List[str]
    body: List[Node]

@dataclass
class ForLoop(Node):
    init: Node
    cond: Node
    post: Node
    body: List[Node]

@dataclass
class IfStmt(Node):
    cond: Node
    then_body: List[Node]
    else_body: Optional[List[Node]] = None
