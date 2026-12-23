"""很簡單的「用了沒定義的名字」檢查（沒有 pyflakes 可以裝）：python3 undef.py 檔案…"""
import ast, sys, builtins
def check(path):
    src = open(path, encoding='utf-8').read(); T = ast.parse(src); B = set(dir(builtins)) | {'__file__', '__name__', '__doc__'}
    mod = set()
    for n in ast.walk(T):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)): mod.add(n.name)
        elif isinstance(n, ast.Import):
            for a in n.names: mod.add((a.asname or a.name).split('.')[0])
        elif isinstance(n, ast.ImportFrom):
            for a in n.names: mod.add(a.asname or a.name)
        elif isinstance(n, ast.Name) and isinstance(n.ctx, (ast.Store, ast.Del)): mod.add(n.id)
        elif isinstance(n, ast.arg): mod.add(n.arg)
        elif isinstance(n, ast.ExceptHandler) and n.name: mod.add(n.name)
        elif isinstance(n, (ast.Global, ast.Nonlocal)): mod.update(n.names)
    bad = {}
    for n in ast.walk(T):
        if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load) and n.id not in mod and n.id not in B: bad.setdefault(n.id, []).append(n.lineno)
    return bad
ok = True
for p in sys.argv[1:]:
    b = check(p)
    if b: ok = False; print(p, {k: v[:5] for k, v in b.items()})
print('UNDEF OK' if ok else 'UNDEF 有問題')
