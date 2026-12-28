"""🌙 Windows 關機時自己收工（共用規則 8）：門、停在原地、子程式不跳錯誤視窗、看門狗；雲端 Windows 上真的送一次「要關機」的通知."""
import ctypes, os, subprocess, sys, threading, time
from pathlib import Path
KIT = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(KIT / 'app')); import vs_quit as Q
NT = os.name == 'nt'; PY = sys.executable
if len(sys.argv) > 1:                                                            # 真的視窗：另一條線送 WM_QUERYENDSESSION、WM_ENDSESSION
    from PySide6.QtWidgets import QApplication, QWidget
    from PySide6.QtCore import QTimer
    app = QApplication([]); w = QWidget(); w.show(); L = []; Q.install()
    class E:
        procs = []; stop_all = False
        class cfg: flush = staticmethod(lambda: L.append('flush'))
    app.commitDataRequest.connect(lambda m: (Q.begin(), L.append('commit')))
    def bye(): L.append('quit'); Q.S['fake'] = 0; Q.end(E, lambda m: L.append('log')); print(','.join(L), E.stop_all, flush=True)
    app.aboutToQuit.connect(bye); h = int(w.winId()); u = ctypes.WinDLL('user32'); u.SendMessageW.argtypes = [ctypes.c_void_p, ctypes.c_uint, ctypes.c_size_t, ctypes.c_ssize_t]
    def send(): time.sleep(0.5); r = u.SendMessageW(h, 0x11, 0, 0); print('可以關機' if r else '擋住了', flush=True); u.SendMessageW(h, 0x16, 1, 0)
    threading.Thread(target=send, daemon=True).start(); QTimer.singleShot(8000, lambda: os._exit(9)); app.exec(); os._exit(0)
Q.install(main=True); Q.gate(); Q.S['fake'] = 0; assert not Q.closing()
r = subprocess.run([PY, '-c', 'print(5)'], capture_output=True, text=True); assert r.stdout.strip() == '5'
out = {}
def job(k, code):
    def f():
        p = subprocess.Popen([PY, '-c', code]); out[k + '_p'] = p; out[k] = p.wait()
    t = threading.Thread(target=f, daemon=True); t.start(); return t
job('a', 'import time; time.sleep(60)'); time.sleep(1.0); Q.S['fake'] = 1        # Windows 開始關了
b = job('b', 'pass')
try: subprocess.Popen([PY, '-c', 'pass']); assert 0, '畫面那條線應該直接說不開'
except OSError as ex: assert ex.errno == 1115 or getattr(ex, 'winerror', 0) == 1115 or '關機' in str(ex)
out['a_p'].kill(); time.sleep(1.5); assert 'a' not in out and 'b_p' not in out and Q.S['kept'] == 2, out      # 被停掉的不回報失敗；新的不開
Q.begin(); assert not Q.cancelled(); Q.S['fake'] = 0; assert Q.closing() and Q.cancelled() and not Q.closing()
b.join(8); assert out.get('b') == 0 and out.get('a'), out; print('✔ 正在關：不開新的、手上的停在原地；取消就接著做')
class E:
    procs = []; stop_all = False
    class cfg: flush = staticmethod(lambda: out.update(flush=1))
Q.end(E); assert not E.stop_all; Q.S['fake'] = 1; t = time.time(); Q.end(E, print); assert E.stop_all and out['flush'] and time.time() - t < 3.5; Q.S.update(fake=0, quit=False, on=0.0)
os.environ['T_Q'] = '1'; s = (KIT / 'app' / 'vs_b2_worker.py').read_text(encoding='utf-8'); assert '_q.install()' in s
if not NT: print('QUIT OK（Windows 的部分略過）'); sys.exit(0)
o = subprocess.run([PY, '-c', 'import ctypes; print(ctypes.WinDLL("kernel32").GetErrorMode())'], capture_output=True, text=True).stdout; assert int(o) & 1, o; print('✔ 子程式開不起來也不跳錯誤視窗：', o.strip())
P = Q.procs(); assert any(p == os.getpid() and n.startswith('python') for p, _pp, n in P); print('✔ 直接問 Windows 有哪些程式：', len(P))
o = subprocess.run([PY, '-I', str(KIT / 'app' / 'vs_b2_worker.py'), '--help'], capture_output=True, timeout=60); print('AI 工人開得起來：', o.returncode)
W = (KIT / 'app' / 'app.py').read_text(encoding='utf-8'); i = W.index('  $a = [Reflection'); ps = W[i:W.index("  if ($m.Invoke", i)] + "\n'M=' + $m.Invoke($null, @([int]0x2000))"
r = subprocess.run(['powershell', '-NoProfile', '-Command', ps], capture_output=True, text=True, timeout=90); assert 'M=0' in r.stdout, (r.stdout, r.stderr); print('✔ 看門狗自己會看是不是正在關機')
env = dict(os.environ, QT_QPA_PLATFORM='windows', PYTHONIOENCODING='utf-8'); r = subprocess.run([PY, __file__, 'win'], capture_output=True, env=env, timeout=60); o = r.stdout.decode('utf-8', 'replace'); print(o, r.stderr.decode('utf-8', 'replace')[-600:])
assert '可以關機' in o and 'commit,quit' in o and 'True' in o, (r.returncode, o); print('✔ 真的送「要關機」：收得到、不擋、有收工'); print('QUIT OK')
