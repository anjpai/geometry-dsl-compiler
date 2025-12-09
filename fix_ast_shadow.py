# fix_ast_shadow.py
import os, shutil

project_dir = os.path.abspath(os.curdir)
orig = os.path.join(project_dir, "ast.py")
bak = os.path.join(project_dir, "ast.py.bak")
new = os.path.join(project_dir, "ast_nodes.py")

if not os.path.exists(orig):
    print("No ast.py found in", project_dir)
    raise SystemExit(1)

# 1) backup original
if not os.path.exists(bak):
    shutil.copy2(orig, bak)
    print("Backed up ast.py -> ast.py.bak")
else:
    print("Backup ast.py.bak already exists")

# 2) rename file
if not os.path.exists(new):
    os.rename(orig, new)
    print("Renamed ast.py -> ast_nodes.py")
else:
    print("ast_nodes.py already exists; not overwriting")

# 3) replace imports in all .py files except ast_nodes.py and this script
for root, dirs, files in os.walk(project_dir):
    for fname in files:
        if not fname.endswith(".py"):
            continue
        if fname in ("fix_ast_shadow.py", "ast_nodes.py"):
            continue
        fpath = os.path.join(root, fname)
        with open(fpath, "r", encoding="utf-8") as f:
            src = f.read()
        new_src = src.replace("from ast import", "from ast_nodes import")
        # in case some files used "import ast" referring to stdlib, we will NOT replace that global import
        if new_src != src:
            with open(fpath, "w", encoding="utf-8") as f:
                f.write(new_src)
            print("Patched imports in", os.path.relpath(fpath, project_dir))

print("Done. Please run your program again.")
