from ir import IRInstr, IRBuilder
import math

def constant_folding(ir):
    new = []
    consts = {}
    for instr in ir:
        if instr.op == 'LOAD_CONST':
            consts[instr.args[0]] = instr.args[1]
            new.append(instr)
        elif instr.op == 'BINOP':
            t, op, l, r = instr.args
            if l in consts and r in consts:
                lv = consts[l]; rv = consts[r]
                if op == '+': val = lv + rv
                elif op == '-': val = lv - rv
                elif op == '*': val = lv * rv
                elif op == '/': val = lv / rv if rv!=0 else float('inf')
                elif op == '==': val = 1.0 if lv==rv else 0.0
                else: val = None
                if val is not None:
                    new.append(IRInstr('LOAD_CONST',(t,val)))
                    consts[t] = val
                    continue
            new.append(instr)
        else:
            new.append(instr)
    return new

def remove_dead_code(ir):
    # Very naive: remove MOVE to temps never used later.
    used = set()
    for instr in ir:
        for a in instr.args:
            if isinstance(a,str) and a.startswith('t'): used.add(a)
            if isinstance(a, (list,tuple)):
                for x in a:
                    if isinstance(x,str) and x.startswith('t'): used.add(x)
    out = []
    for instr in ir:
        if instr.op == 'LOAD_CONST' and instr.args[0] not in used:
            continue
        out.append(instr)
    return out

def common_subexpr_elim(ir):
    # super-simple: if two BINOPs have same op and args produce same result temps, reuse
    seen = {}
    out=[]
    for instr in ir:
        if instr.op == 'BINOP':
            key = ('BINOP', instr.args[1], instr.args[2], instr.args[3])
            if key in seen:
                out.append(IRInstr('MOV',(instr.args[0], seen[key])))
                continue
            seen[key]=instr.args[0]
        out.append(instr)
    return out

def loop_unroll(ir, max_unroll=4):
    # Very limited: detect pattern LABEL, ... JZ cond,end ... JMP,start LABEL,end and try unroll small constant-count loops.
    # For simplicity this pass is a no-op in general; real unrolling would require loop trip count analysis.
    return ir

def optimize(ir):
    ir2 = constant_folding(ir)
    ir2 = common_subexpr_elim(ir2)
    ir2 = remove_dead_code(ir2)
    ir2 = loop_unroll(ir2)
    return ir2

