"""AI 大腦 2.0：主程式這一端（V0.8.66 起，排程第 1 步：骨架）.

只用標準函式庫。負責：開／關 2.0 的 AI 工人（vs_b2_worker.py，跑在 AI 元件的 Python 裡）、送要求、收事件。
跟 1.0（vs_ai.py）完全分開：資料在 Data/ai2，工人是另一個行程；只借 1.0 的「AI 元件 Python 在哪」。
重的事全部在背景執行緒，主程式畫面不會卡。
"""
import os, sys, json, time, threading, subprocess
from pathlib import Path

NO_WINDOW = 0x08000000 if os.name == 'nt' else 0
LOWPRI = 0x00004000 if os.name == 'nt' else 0
G = getattr(sys, '_vs_b2G', None)
if G is None:
    G = {'w': None, 'lock': threading.Lock(), 'ev': {}}; sys._vs_b2G = G        # 熱更新後還是同一份（工人不重開）


def ddir(E):
    try:
        import vs_ai as A; d = Path(A.adir(E)).parent / 'ai2'
    except Exception: d = Path(getattr(E, 'data', '.')) / 'ai2'
    d.mkdir(parents=True, exist_ok=True); return d


def py_exe(E):
    try:
        import vs_ai as A; return A.py_exe(E)
    except Exception: return None


class Worker:
    def __init__(self, E, py=None, extra=()):
        self.E = E; self.p = None; self.n = 0; self.wait = {}; self.lock = threading.Lock(); self.ready = threading.Event()
        self.info = {}; self.err = ''; self.py = py; self.extra = list(extra); self.t0 = 0

    def alive(self): return self.p is not None and self.p.poll() is None

    def start(self):
        if self.alive(): return True
        E = self.E; py = self.py or py_exe(E)
        if not py: self.err = '還沒安裝 AI 元件（在 AI 大腦 1.0 先裝一次）'; return False
        d = ddir(E); self._kill_old(d)
        src = Path(__file__).with_name('vs_b2_worker.py')
        cmd = [py, '-I', str(src), '--data', str(d)] + self.extra + (['--cpu'] if getattr(E, 'cfg', None) and E.cfg.get('ai_cpu') else [])
        env = dict(os.environ, PYTHONIOENCODING='utf-8', PYTHONUTF8='1'); env.pop('PYTHONPATH', None); env.pop('PYTHONHOME', None)
        env['VS_APPDIR'] = str(Path(__file__).parent)                           # 工人要 import vs_ai_worker（借模型）
        self.ready.clear(); self.err = ''; self.t0 = time.time()
        logf = open(d / 'worker.log', 'a', encoding='utf-8', errors='replace')
        self.p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=logf, text=True, encoding='utf-8', errors='replace', env=env, creationflags=NO_WINDOW | LOWPRI, bufsize=1)
        try: (d / 'worker.pid').write_text(str(self.p.pid))
        except Exception: pass
        threading.Thread(target=self._read, args=(self.p,), name='B2Read', daemon=True).start()
        if not self.ready.wait(120): self.err = self.err or 'AI 大腦 2.0 工人沒有回應（看 Data\\ai2\\worker.log）'; return False
        return not self.err

    def _kill_old(self, d):
        """上次沒關乾淨的 2.0 工人（程式被強制關掉時會留著）→ 先關掉，不然資料庫被鎖住."""
        try:
            pid = int((d / 'worker.pid').read_text().strip() or 0)
            if not pid or os.name != 'nt': return
            r = subprocess.run(['tasklist', '/FI', f'PID eq {pid}', '/FO', 'CSV', '/NH'], capture_output=True, timeout=15, creationflags=NO_WINDOW, stdin=subprocess.DEVNULL)
            if f'"{pid}"' in r.stdout.decode('mbcs', 'ignore').lower() and 'python' in r.stdout.decode('mbcs', 'ignore').lower():
                subprocess.run(['taskkill', '/F', '/T', '/PID', str(pid)], capture_output=True, timeout=15, creationflags=NO_WINDOW, stdin=subprocess.DEVNULL); time.sleep(2)
        except Exception: pass

    def _read(self, p):
        for line in p.stdout:
            try: o = json.loads(line)
            except Exception: continue
            ev = o.get('ev')
            if ev == 'ready': self.info = o; self.ready.set()
            elif ev == 'fatal': self.err = o.get('message') or '工人出錯'; self.ready.set()
            elif ev: o['_t'] = time.time(); G['ev'][ev] = o
            elif o.get('id') in self.wait: w = self.wait[o['id']]; w[1] = o; w[0].set()
        if not self.ready.is_set(): self.err = self.err or 'AI 大腦 2.0 工人一開就關了（看 Data\\ai2\\worker.log）'; self.ready.set()
        for w in list(self.wait.values()): w[1] = w[1] or {'ok': False, 'message': 'AI 大腦 2.0 工人關掉了'}; w[0].set()

    def call(self, op, timeout=60, **kw):
        if not self.start(): return {'ok': False, 'message': self.err}
        with self.lock:
            self.n += 1; i = self.n; w = self.wait[i] = [threading.Event(), None]
            try: self.p.stdin.write(json.dumps(dict(kw, op=op, id=i), ensure_ascii=False) + '\n'); self.p.stdin.flush()
            except Exception as ex: self.wait.pop(i, None); return {'ok': False, 'message': f'送不出去：{ex}'}
        w[0].wait(timeout); self.wait.pop(i, None)
        return w[1] or {'ok': False, 'message': f'等了 {timeout} 秒沒回'}

    def stop(self):
        if self.alive():
            try: self.p.stdin.write('{"op":"quit"}\n'); self.p.stdin.flush(); self.p.wait(25)
            except Exception:
                try: self.p.kill()
                except Exception: pass


def worker(E):
    """拿現在的工人；沒有就開一個（第一次會等它準備好）。工人程式改過（熱更新）而且沒在忙 → 換新的."""
    src = Path(__file__).with_name('vs_b2_worker.py')
    try: mt = src.stat().st_mtime
    except OSError: mt = 0
    with G['lock']:
        w = G['w']
        if w and w.alive() and G.get('mt') and G['mt'] != mt and not (G['ev'].get('job') or {}).get('run'):
            old = w; G['w'] = None; threading.Thread(target=old.stop, daemon=True).start(); w = None
        if not w: w = G['w'] = Worker(E); G['mt'] = mt
    return w


def stop_all():
    w = G.get('w')
    if w: w.stop()


def state(E):
    """畫面用（不會開工人）：工人在不在、上次的資訊、最近的事件."""
    w = G.get('w')
    return {'ok': True, 'alive': bool(w and w.alive()), 'info': (w.info if w else {}), 'ev': G['ev'], 'err': (w.err if w else '')}


# ------------------------------------------------------------------ 第 2 步：要做的資料夾（每個資料夾自己勾照片／影片）
def roots(E): return [dict(x) for x in (E.cfg.get('b2_roots') or []) if isinstance(x, dict) and x.get('path')]


def _save_roots(E, L): E.cfg.set('b2_roots', L); return {'ok': True, 'roots': L}


def root_add(E, path, photo=True, video=True):
    p = os.path.normpath(str(path or '').strip())
    if not p or not os.path.isdir(p): return {'ok': False, 'message': f'找不到這個資料夾：{path}'}
    L = roots(E)
    for x in L:
        if os.path.normcase(x['path']) == os.path.normcase(p):                   # 重複加：只改勾選
            x['photo'] = x.get('photo') or bool(photo); x['video'] = x.get('video') or bool(video); return _save_roots(E, L)
    L.append({'path': p, 'photo': bool(photo), 'video': bool(video)}); return _save_roots(E, L)


def root_set(E, path, **kw):
    L = roots(E)
    for x in L:
        if os.path.normcase(x['path']) == os.path.normcase(os.path.normpath(str(path))):
            for k in ('photo', 'video'):
                if kw.get(k) is not None: x[k] = bool(kw[k])
    return _save_roots(E, L)


def root_del(E, path):
    """只是不再做這個資料夾（已經做好的資料留著，之後加回來不用重做）."""
    return _save_roots(E, [x for x in roots(E) if os.path.normcase(x['path']) != os.path.normcase(os.path.normpath(str(path)))])


def exts():
    try:
        import core; v = sorted(core.VIDEO_EXT)
    except Exception: v = ['.mp4', '.mov', '.mkv', '.avi', '.flv', '.ts', '.m4v', '.webm', '.wmv']
    p = ['.jpg', '.jpeg', '.png', '.webp', '.bmp', '.gif', '.tif', '.tiff', '.jfif', '.heic', '.heif', '.cr2', '.cr3', '.nef', '.arw', '.dng', '.raf', '.orf', '.rw2', '.pef', '.srw']
    try:
        import core; sk = sorted(core.SKIP_DIRS)
    except Exception: sk = ['$recycle.bin', 'system volume information', '_冗餘檔案']
    return p, v, sk


def scan(E, only=None):
    """背景掃描（立刻回來）；only＝只掃這個資料夾（可以是某個 root 底下的子資料夾）."""
    L = roots(E)
    if only:
        o = os.path.normpath(str(only)); L = [dict(x, path=o) for x in L if os.path.normcase(o + os.sep).startswith(os.path.normcase(x['path'].rstrip(os.sep) + os.sep)) or os.path.normcase(o) == os.path.normcase(x['path'])][:1]
    if not L: return {'ok': False, 'message': '還沒有要做的資料夾'}
    p, v, sk = exts()
    return worker(E).call('scan', timeout=60, roots=L, pext=p, vext=v, skip=sk)


# ------------------------------------------------------------------ 第 3 步：照片（模型跟 1.0 共用同一份檔案，不重複下載）
def model_name(E):
    try:
        import vs_ai; L = [m for m in (E.cfg.get('ai_models') or []) if m != vs_ai.FACE[0] and vs_ai.have_model(E, m)]
        return L[0] if L else ''
    except Exception: return ''


def photos(E, model=None, only=None):
    m = model or model_name(E)
    if not m: return {'ok': False, 'message': '還沒有可用的模型（先到 AI 大腦 1.0 的模型那裡下載一個）'}
    import vs_ai
    return worker(E).call('photos', timeout=60, mdata=str(vs_ai.adir(E)), model=m, roots=[only] if only else [r['path'] for r in roots(E) if r.get('photo')])


# ------------------------------------------------------------------ 第 4 步：影片抽畫面（ffmpeg 用主程式找到的那一份）
def ffs(E):
    return str(getattr(E, 'ff', '') or 'ffmpeg'), str(getattr(E, 'ffprobe', '') or 'ffprobe')


def vtest(E, path):
    ff, fp = ffs(E); return worker(E).call('vtest', timeout=900, path=str(path), ff=ff, ffprobe=fp)


# ------------------------------------------------------------------ 第 5 步：影片
def videos(E, model=None, only=None):
    m = model or model_name(E)
    if not m: return {'ok': False, 'message': '還沒有可用的模型（先到 AI 大腦 1.0 的模型那裡下載一個）'}
    import vs_ai; ff, fp = ffs(E)
    return worker(E).call('videos', timeout=60, mdata=str(vs_ai.adir(E)), model=m, ff=ff, ffprobe=fp, roots=[only] if only else [r['path'] for r in roots(E) if r.get('video')])
