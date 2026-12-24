"""🔁 雲端 Windows（V0.9.07）：外殼跳「已更新至…」時，小幫手 5 秒後要自己按掉它（真的跳一個同名的視窗測）."""
import os, re, subprocess, sys, tempfile, time
from pathlib import Path
s = (Path(__file__).resolve().parent.parent / 'app' / 'app.py').read_text(encoding='utf-8'); i = s.index("CLOSEBOX_PS1 = r'''") + len("CLOSEBOX_PS1 = r'''"); ps = s[i:s.index("'''", i)]
if os.name != 'nt': print('BOX 略過（不是 Windows）'); sys.exit(0)
f = Path(tempfile.mkdtemp()) / 'vs_closebox.ps1'; f.write_text(ps, encoding='utf-8-sig')
mk = lambda t: subprocess.Popen([sys.executable, '-c', f"import ctypes; ctypes.windll.user32.MessageBoxW(None, 'test', {t!r}, 0x40)"])
a = mk('VideoSift'); b = mk('別的程式'); t = time.time()
c = subprocess.Popen(['powershell', '-NoProfile', '-NonInteractive', '-ExecutionPolicy', 'Bypass', '-File', str(f), '-pname', Path(sys.executable).stem, '-secs', '40'])
try:
    a.wait(40); print(f'自己按掉了：{time.time() - t:.1f} 秒', flush=True); assert b.poll() is None, '別的程式的視窗也被關了'; print('BOX OK', flush=True)
finally:
    for x in (a, b, c):
        if x.poll() is None: x.kill()
