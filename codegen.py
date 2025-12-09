# Robust code generator: avoids referencing undefined temp variables
from ir import IRInstr

def generate_python(ir):
    lines = []
    lines.append('from runtime import Runtime')
    lines.append('rt = Runtime()')

    defined = set()   # temps/vars that we've emitted definitions for

    def ensure_name(name):
        """Return a safe expression referencing name or a fallback if undefined."""
        if name is None:
            return "None"
        # numeric literals or Python identifiers that are not temps are ok
        if isinstance(name, (int, float)):
            return repr(name)
        if isinstance(name, str):
            if name.startswith('t') or name.isidentifier():
                # if we've already defined it, return as-is; otherwise fallback to 0/None
                if name in defined:
                    return name
                # If it's a temp that wasn't defined, return 0 (falsey) to keep control-flow safe
                return "0"
        return repr(name)

    for instr in ir:
        op = instr.op
        args = instr.args

        if op == 'LOAD_CONST':
            t, val = args
            lines.append(f"{t} = {repr(val)}")
            defined.add(t)

        elif op == 'BINOP':
            t, bop, l, r = args
            le = ensure_name(l)
            re = ensure_name(r)
            if bop == '+': lines.append(f"{t} = {le} + {re}")
            elif bop == '-': lines.append(f"{t} = {le} - {re}")
            elif bop == '*': lines.append(f"{t} = {le} * {re}")
            elif bop == '/': lines.append(f"{t} = {le} / {re}")
            elif bop == '==': lines.append(f"{t} = 1.0 if {le} == {re} else 0.0")
            elif bop == '!=': lines.append(f"{t} = 1.0 if {le} != {re} else 0.0")
            elif bop == '<': lines.append(f"{t} = 1.0 if {le} < {re} else 0.0")
            elif bop == '>': lines.append(f"{t} = 1.0 if {le} > {re} else 0.0")
            elif bop == '<=': lines.append(f"{t} = 1.0 if {le} <= {re} else 0.0")
            elif bop == '>=': lines.append(f"{t} = 1.0 if {le} >= {re} else 0.0")
            else: lines.append(f"# unsupported op {bop}")
            defined.add(t)

        elif op == 'CALL':
            t, name, carg = args
            # evaluate args into safe expressions
            safe_args = [ensure_name(a) for a in carg]
            if name in ('square','circle','rectangle'):
                if name == 'square':
                    lines.append(f"{t} = rt.create_square({', '.join(safe_args)})")
                elif name == 'circle':
                    lines.append(f"{t} = rt.create_circle({', '.join(safe_args)})")
                elif name == 'rectangle':
                    lines.append(f"{t} = rt.create_rectangle({', '.join(safe_args)})")
                defined.add(t)
            elif name in ('move','resize','rotate'):
                # runtime mutating calls — call them, and set temp to None
                lines.append(f"rt.{name}({', '.join(safe_args)})")
                lines.append(f"{t} = None")
                defined.add(t)
            else:
                # fallback for user-defined functions: call but don't expect return
                # emit a safe call (no lowering)
                lines.append(f"# call {name} not lowered to runtime (placeholder)")
                lines.append(f"{t} = None")
                defined.add(t)

        elif op == 'MOV':
            dst, src = args
            se = ensure_name(src)
            lines.append(f"{dst} = {se}")
            defined.add(dst)

        elif op == 'FUNC':
            fname = args[0]
            lines.append(f"# function {fname} start  (not fully lowered)")

        elif op == 'ENDFUNC':
            fname = args[0]
            lines.append(f"# function {fname} end")

        elif op == 'LABEL':
            lines.append(f"# label {args[0]}")

        elif op == 'JZ':
            cond, lbl = args
            cexpr = ensure_name(cond)
            # safe conditional: if cond is truthy go to then-block; here we emit a placeholder comment
            # We avoid naked 'goto' in Python; the codegen currently cannot lower labels to structured code.
            lines.append(f"if not {cexpr}: pass  # jz to {lbl} (lowering placeholder)")

        elif op == 'JMP':
            lines.append(f"# jmp {args[0]}")

        else:
            lines.append(f"# unhandled IR: {op} {args}")

    lines.append('rt.render("output.png")')
    return '\n'.join(lines)
