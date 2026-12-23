import os
import sys, re, subprocess
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'app'))
import vs_webpage as W
P = W.PAGE if isinstance(W.PAGE, str) else W.PAGE.decode('utf-8')
S = re.findall(r'<script[^>]*>(.*?)</script>', P, flags=re.S)
ok = True
for i, s in enumerate(S):
    if not s.strip(): continue
    f = f'/tmp/b2t/page{i}.js'; open(f, 'w', encoding='utf-8').write(s)
    r = subprocess.run(['node', '--check', f], capture_output=True, text=True)
    print(i, len(s), 'OK' if r.returncode == 0 else r.stderr[:1500]); ok = ok and r.returncode == 0
sys.exit(0 if ok else 1)
