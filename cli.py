import argparse, sys, os
from parser import Parser
from semantic import SemanticAnalyzer
from ir import IRBuilder
from optimizer import optimize
from codegen import generate_python

def compile_source(src):
    p = Parser(src)
    ast = p.parse()
    sem = SemanticAnalyzer(ast)
    try:
        sem.analyze()
    except Exception as e:
        print('Semantic error:', e); return None, None
    irb = IRBuilder()
    ir = irb.build(ast)
    ir_opt = optimize(ir)
    py = generate_python(ir_opt)
    return py, ir_opt

def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='cmd')
    run = sub.add_parser('run')
    run.add_argument('file')
    run.add_argument('--out', default='output.png')
    comp = sub.add_parser('compile')
    comp.add_argument('file')
    comp.add_argument('--out', default='compiled.py')
    args = ap.parse_args()
    if args.cmd == 'run':
        src = open(args.file).read()
        py, ir = compile_source(src)
        if py is None: sys.exit(1)
        # write a temp compiled file and execute it in subprocess
        open('compiled_run.py','w').write(py)
        # set output name in runtime by editing last line if possible
        py = py.replace('rt.render("output.png")', f'rt.render("{args.out}")')
        open('compiled_run.py','w').write(py)
        os.system(f'python compiled_run.py')
    elif args.cmd == 'compile':
        src = open(args.file).read()
        py, ir = compile_source(src)
        if py is None: sys.exit(1)
        open(args.out,'w').write(py)
        print('Wrote', args.out)
    else:
        ap.print_help()

if __name__=='__main__':
    main()

