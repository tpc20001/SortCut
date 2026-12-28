"""AI 大腦 2.0：主程式這一端（V0.8.66 起，排程第 1 步：骨架）.

只用標準函式庫。負責：開／關 2.0 的 AI 工人（vs_b2_worker.py，跑在 AI 元件的 Python 裡）、送要求、收事件。
跟 1.0（vs_ai.py）完全分開：資料在 Data/ai2，工人是另一個行程；只借 1.0 的「AI 元件 Python 在哪」。
重的事全部在背景執行緒，主程式畫面不會卡。
"""
import ctypes
import os, sys, json, time, threading, subprocess
from pathlib import Path

NO_WINDOW = 0x08000000 if os.name == 'nt' else 0
LOWPRI = 0x00004000 if os.name == 'nt' else 0
G = getattr(sys, '_vs_b2G', None)
if G is None:
    G = {'w': None, 'lock': threading.Lock(), 'ev': {}}; sys._vs_b2G = G        # 熱更新後還是同一份（工人不重開）
GEN = object(); G['gen'] = GEN                                                   # V0.8.96 這一份程式的記號：熱更新後會有新的一份 → 還在跑舊程式的那條「建索引」線要讓位，不然修好的東西用不到


def ddir(E):
    try:
        import vs_ai as A; d = Path(A.adir(E)).parent / 'ai2'
    except Exception: d = Path(getattr(E, 'data', '.')) / 'ai2'
    d.mkdir(parents=True, exist_ok=True); return d


def py_exe(E):
    try:
        import vs_ai as A; return A.py_exe(E)
    except Exception: return None


_SLOCK = threading.RLock()


class Worker:
    def __init__(self, E, py=None, extra=()):
        self.E = E; self.p = None; self.n = 0; self.wait = {}; self.lock = threading.Lock(); self.ready = threading.Event()
        self.info = {}; self.err = ''; self.py = py; self.extra = list(extra); self.t0 = 0

    def alive(self): return self.p is not None and self.p.poll() is None

    def start(self):
        if self.alive(): return True
        with _SLOCK:                                                            # V0.8.91 好幾個地方同時叫（手機頁每 2 秒問狀態＋工作）→ 以前會一次開好幾個工人，多的變孤兒一直留著吃記憶體
            if self.alive(): return True
            return self._start()

    def _start(self):
        E = self.E; py = self.py or py_exe(E)
        if not py: self.err = '還沒安裝 AI 元件（在 AI 大腦 2.0 下面的「⚙ AI 元件和模型」按安裝）'; return False
        d = ddir(E); self._kill_old(d)
        src = Path(__file__).with_name('vs_b2_worker.py')
        cmd = [py, '-I', str(src), '--data', str(d)] + self.extra + (['--cpu'] if getattr(E, 'cfg', None) and E.cfg.get('ai_cpu') else [])
        env = dict(os.environ, PYTHONIOENCODING='utf-8', PYTHONUTF8='1'); env.pop('PYTHONPATH', None); env.pop('PYTHONHOME', None)
        env['VS_APPDIR'] = str(Path(__file__).parent)
        env['VS_PPID'] = str(os.getpid())                                     # V0.8.91 工人看到主程式不在了會自己關                           # 工人要 import vs_ai_worker（借模型）
        self.gid = _card(E); G['gid'] = self.gid                                   # V0.9.12 兩張卡時用哪張（一張卡＝空的，環境跟以前一樣）
        if self.gid:
            import vs_dual; e2 = vs_dual.env(self.gid); env.update({k: e2[k] for k in ('CUDA_VISIBLE_DEVICES', 'CUDA_DEVICE_ORDER', 'VS_GPU_DML') if k in e2})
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


def _card(E):
    try: import vs_dual; return vs_dual.pick(E, 'b2')
    except Exception: return ''


def _cards(E):
    """V0.9.12 🎮 兩張卡（每秒叫一次，只看記憶體裡的數字）：換卡、太熱停一下、顯示卡真的是瓶頸時才請 3060 幫忙算. 回傳要停的原因."""
    w = G.get('w'); g = getattr(w, 'gid', '') if w else ''; want = _card(E)
    if not g and not want: _tell('card2', 'c2', None); return ''
    import vs_dual as U, vs_gpus
    if g != want:                                                                # 設定改了、那張卡休息了：請工人做完手上這支，換到另一張
        G['gchg'] = G.get('gchg') or time.time()
        if time.time() - G['gchg'] > 10 and w and w.alive() and time.time() - G.get('gst', 0) > 60:
            G['gst'] = time.time(); E.log.w(f"🎮 AI 大腦換到 {U.label(want) or '原本的顯示卡'}")
            for op in ('photos_stop', 'videos_stop'): threading.Thread(target=w.call, args=(op,), kwargs={'timeout': 10}, daemon=True).start()
        return ''
    G['gchg'] = 0; why = U.hold(E, g, 'b2'); m = U.main_(); s = G['ev'].get('photos' if (G['ev'].get('job') or {}).get('phase') == 'photos' else 'videos') or {}
    on = bool(m and g != m['id'] and not why and U.cfg(E).get('borrow') is not False and not U._resting(m['id']) and float(s.get('ef') or 0) >= 0.6)
    if on:
        import vs_sched; on = not vs_sched.gate('ai_brain')                      # 3060 歸調度中心管：它說先停就不借
    if on and not G.get('c2on'): on = U.free_main(E) and U.fits(m['id'], 'b2')     # 顯示卡是瓶頸、3060 真的閒著、記憶體夠 → 請它一起算
    elif on and U.S['oth'].get(m['id'], 0) >= 20: on = False; U.S['bh'].append(time.time())
    if G.get('c2on') and float(s.get('ef') or 0) < 0.4: on = False
    G['c2on'] = on; _tell('card2', 'c2', {'dml': str(m['dml']), 'name': m['short']} if on and m['dml'] is not None else None)
    for k, i, gid in (('gtok', not why, g), ('gtok2', on, m['id'] if m else '')):
        if i and not G.get(k): G[k] = vs_gpus.begin('b2', gid)
        elif not i and G.get(k): vs_gpus.end(G.pop(k))
    return why


def _cards_off():
    for k in ('gtok', 'gtok2'):
        if G.get(k): import vs_gpus; vs_gpus.end(G.pop(k))
    G['c2on'] = False


def src_mt():
    """V0.9.06 工人用到的三個檔，最新的那個時間（改到哪個都要換新的工人）."""
    try: return max(Path(__file__).with_name(x).stat().st_mtime for x in ('vs_b2_worker.py', 'vs_ai_worker.py', 'vs_b2_vec.py'))
    except OSError: return 0


def worker(E):
    """拿現在的工人；沒有就開一個（第一次會等它準備好）。工人程式改過（熱更新）而且沒在忙 → 換新的."""
    mt = src_mt()
    with G['lock']:
        w = G['w']
        busy = any((G['ev'].get(x) or {}).get('run') for x in ('scan', 'photos', 'videos', 'lab'))   # V0.8.89 以前看「整個工作」在不在跑 → 一直在跑就永遠換不到新的工人（熱更新的修正用不到）；改成只看工人手上有沒有在做
        if w and w.alive() and not busy and (G.get('mt') and G['mt'] != mt or getattr(w, 'gid', '') != _card(E)):
            old = w; G['w'] = None; threading.Thread(target=old.stop, daemon=True).start(); w = None
        if not w: w = G['w'] = Worker(E); G['mt'] = mt
    return w


def shutdown():
    """關程式：工人請它停，2 秒沒停就關掉（做好的都已經存了，下次打開接著做）."""
    G['stop'] = True; w = G.get('w'); p = getattr(w, 'p', None)
    if p is None or p.poll() is not None: return
    t = threading.Thread(target=w.stop, daemon=True); t.start(); t.join(2)
    if p.poll() is None: p.kill()


def stop_all():
    w = G.get('w')
    if w: w.stop()


def lab_run():
    """V0.8.99 🧪 AI 大腦分析正在跑嗎（跑的時候正式的建索引先等）."""
    w = G.get('w'); o = G['ev'].get('lab') or {}
    return bool(o.get('run') and w and w.alive())


def state(E):
    """畫面用（不會開工人）：工人在不在、上次的資訊、最近的事件."""
    w = G.get('w')
    return {'ok': True, 'alive': bool(w and w.alive()), 'info': (w.info if w else {}), 'ev': G['ev'], 'err': (w.err if w else '')}


# ------------------------------------------------------------------ 第 2 步：要做的資料夾（每個資料夾自己勾照片／影片）
def roots(E): return [dict(x) for x in (E.cfg.get('b2_roots') or []) if isinstance(x, dict) and x.get('path')]


def _save_roots(E, L): E.cfg.set('b2_roots', L); return {'ok': True, 'roots': L}


def root_add(E, path, photo=True, video=True):
    p = os.path.normpath(str(path or '').strip())
    if not p or not (os.path.isdir(p) or os.path.isfile(p)): return {'ok': False, 'message': f'找不到：{path}'}   # V0.8.85 單一個檔案也可以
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


# ------------------------------------------------------------------ V0.9.08 🚫 排除資料夾：整顆 F 槽照樣看，裡面這幾個（程式、遊戲…）不看、不做、也找不到
def exs(E): return [str(x) for x in (E.cfg.get('b2_ex') or []) if x]


def _ex_push(E, L):
    E.cfg.set('b2_ex', L); G.pop('cdb', None); G.pop('tst', None)
    return worker(E).call('exclude', timeout=300, dirs=L)


def ex_add(E, paths):
    P = [os.path.normpath(str(p).strip()) for p in paths if str(p or '').strip()]
    if not P: return {'ok': False, 'message': '沒有選資料夾'}
    for p in P:
        for r in roots(E):
            if os.path.normcase(r['path']) == os.path.normcase(p): return {'ok': False, 'message': f'{p} 是你加進來要找的資料夾：不要的話按它旁邊的 ✕'}
    r = _ex_push(E, top_only(exs(E) + P))
    return dict(r, message=f"🚫 排除好了：{r.get('off', 0):,} 個檔不看了") if r.get('ok') else dict(r, ok=True, message='🚫 記下來了，下次建索引時就會跳過')


def ex_del(E, path):
    k = os.path.normcase(os.path.normpath(str(path or ''))); r = _ex_push(E, [x for x in exs(E) if os.path.normcase(os.path.normpath(x)) != k])
    return dict(r, ok=True, message=f"好了：{r.get('on', 0):,} 個檔回來了，按「建索引」會接著做還沒做的")


SYSD = ('steamapps', 'program files', 'program files (x86)', 'windows', 'appdata', 'node_modules', 'site-packages', '__pycache__', 'epic games', 'riot games', 'battle.net', 'unity', 'unrealengine', 'programdata', 'android sdk', '$recycle.bin', 'cache', 'caches', 'thumbnails', 'icons', 'textures', 'sprites', 'gamedata', 'minecraft', 'emoji', 'stickers')


def ex_sug(E):
    """V0.9.13 💡 看起來是程式、遊戲的資料夾（只是建議，不會自己排除）：名字像、或裡面一大半都是打不開的／很小的檔."""
    R = _qall(E, 'SELECT folder, COUNT(*), SUM(state=-1), SUM(size<8000) FROM files WHERE state IN (0,1,-1,4) GROUP BY folder LIMIT 300000') or []; X = [os.path.normcase(x).rstrip(os.sep) + os.sep for x in exs(E)]; rt = [x['path'].rstrip(os.sep) for x in roots(E)]; C = {}
    for f, n, b, z in R:
        if not f or any((os.path.normcase(f) + os.sep).startswith(x) for x in X): continue
        r = next((x for x in rt if os.path.normcase(f + os.sep).startswith(os.path.normcase(x + os.sep))), None)
        if r is None: continue
        P = [x for x in f[len(r):].replace('/', os.sep).split(os.sep) if x]; k = next((i for i, x in enumerate(P) if x.lower() in SYSD), None)
        if k is None and not (n >= 30 and ((b or 0) >= n * .6 or (z or 0) >= n * .9)): continue
        d = os.sep.join([r] + P[:k + 1]) if k is not None else f
        if os.path.normcase(d) == os.path.normcase(r): continue
        o = C.setdefault(d, {'p': d, 'n': 0, 'bad': 0, 'why': '名字像程式或遊戲的資料夾' if k is not None else '大多是打不開或很小的檔'}); o['n'] += n; o['bad'] += b or 0
    T = set(top_only(list(C))); L = sorted((o for o in C.values() if o['p'] in T), key=lambda o: -o['n'])[:12]; return {'ok': True, 'rows': L, 'message': '' if L else '沒看到像程式、遊戲的資料夾'}


def minpx_set(E, v):
    v = int(v or 0); v = v if v in (0, 64, 128, 256) else 0; E.cfg.set('b2_minpx', v); G.pop('cdb', None); G.pop('tst', None); w = G.get('w'); r = w.call('minpx', timeout=60, v=v, back=v == 0) if w and w.alive() else {}
    return {'ok': True, 'message': f'小於 {v} 點的圖不看（圖示、表情）；已經做好的不動' if v else '全部的圖都看' + (f"，之前跳過的 {r.get('n'):,} 張回到待做" if r.get('n') else '')}


def bad_dirs(E, lim=15):
    """壞檔最多的資料夾（照加進來的資料夾往下兩層分）：[{p, bad, n}]."""
    R = _qall(E, 'SELECT path FROM files WHERE state=-1 LIMIT 200000') or []; rt = sorted((x['path'].rstrip(os.sep) for x in roots(E)), key=len, reverse=True); C = {}
    for (p,) in R:
        d = os.path.dirname(p); b = next((x for x in rt if os.path.normcase(p).startswith(os.path.normcase(x + os.sep))), None)
        if b is None: continue
        rel = [x for x in d[len(b):].split(os.sep) if x][:2]
        if rel: k = os.sep.join([b] + rel); C[k] = C.get(k, 0) + 1
    out = []
    for p, n in sorted(C.items(), key=lambda x: -x[1])[:lim]:
        w, a = _rng_sql([p]); q = _qall(E, f'SELECT COUNT(*) FROM files WHERE state IN (0,1,-1) AND {w}', a); out.append({'p': p, 'bad': n, 'n': q[0][0] if q else n})
    return {'ok': True, 'rows': out}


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
    nc = lambda x: os.path.normcase(x.rstrip(os.sep) + os.sep)                  # V0.8.88 F 槽整顆加進來、裡面某個資料夾也在：裡面那個不用再掃一次
    L = [x for x in L if not any(y is not x and nc(x['path']).startswith(nc(y['path'])) and nc(x['path']) != nc(y['path']) and (y.get('photo') or not x.get('photo')) and (y.get('video') or not x.get('video')) for y in L)]
    p, v, sk = exts()
    return worker(E).call('scan', timeout=60, roots=L, pext=p, vext=v, skip=sk, ex=exs(E))


# ------------------------------------------------------------------ 第 3 步：照片（模型跟 1.0 共用同一份檔案，不重複下載）
def index_model(E):
    """V0.8.98 索引是用哪個模型做的（記在資料庫裡）；還沒記過回 ''. 不同模型算出來的東西不能混在一起，所以索引只認這一個."""
    try:
        r = _q1(E, "SELECT v FROM meta WHERE k='model'", ()); return str(r[0]) if r and r[0] else ''
    except Exception: return ''


def model_name(E):
    """2.0 現在用哪個模型：索引已經認定一個 → 就是它（它的檔案不見了就回 ''，不會偷偷換別的）；還沒做過 → 勾選的第一個有下載的."""
    try:
        import vs_ai; m = index_model(E)
        if m: return m if vs_ai.have_model(E, m) else ''
        L = [x for x in (E.cfg.get('ai_models') or []) if x != vs_ai.FACE[0] and vs_ai.have_model(E, x)]
        if not L: L = [x[0] for x in vs_ai.MODELS if vs_ai.have_model(E, x[0])]   # 沒勾、但有下載的：用清單上排最前面的
        return L[0] if L else ''
    except Exception: return ''


def model_switch(E, name):
    """換模型＝整個索引重做（不同模型的結果不能混）。先停下手上的，清掉算好的畫面特徵（縮圖留著），全部改回待做，再開始建."""
    import vs_ai
    name = str(name or '')
    if name not in vs_ai.INFO or name == vs_ai.FACE[0]: return {'ok': False, 'message': '不認得的模型'}
    if not vs_ai.have_model(E, name): return {'ok': False, 'message': '這個模型還沒下載'}
    if name == index_model(E): return {'ok': False, 'message': '索引本來就是用這個模型'}
    job_stop(E, '換模型'); w = worker(E); t_ = time.time()
    while time.time() - t_ < 180 and any((G['ev'].get(x) or {}).get('run') for x in ('scan', 'photos', 'videos')) and w.alive(): time.sleep(0.5)
    r = w.call('reset_model', timeout=600, name=name)
    if not r.get('ok'): return r
    E.cfg.set('ai_models', [name] + [m for m in (E.cfg.get('ai_models') or []) if m != name]); G.pop('cdb', None); G.pop('tst', None)
    j = job_get(E); job_start(E, j.get('only') or None, None)
    return {'ok': True, 'message': f"換成 {vs_ai.INFO[name][1]}：{r.get('n', 0):,} 個改回待做，開始重做索引"}


def photos(E, model=None, only=None, strict=False):
    m = model or model_name(E)
    if not m: return {'ok': False, 'message': '還沒有可用的模型（在 AI 大腦 2.0 下面的「⚙ AI 元件和模型」下載一個）'}
    import vs_ai
    return worker(E).call('photos', timeout=60, mdata=str(vs_ai.adir(E)), model=m, minpx=int(E.cfg.get('b2_minpx') or 0), ff=ffs(E)[0], strict=bool(strict), roots=[only] if only else [r['path'] for r in roots(E) if r.get('photo')])


# ------------------------------------------------------------------ 第 4 步：影片抽畫面（ffmpeg 用主程式找到的那一份）
def ffs(E):
    return str(getattr(E, 'ff', '') or 'ffmpeg'), str(getattr(E, 'ffprobe', '') or 'ffprobe')


def vtest(E, path):
    ff, fp = ffs(E); return worker(E).call('vtest', timeout=900, path=str(path), ff=ff, ffprobe=fp)


# ------------------------------------------------------------------ 第 5 步：影片
def wf_get(E):
    """V0.9.01 🧪 分析頁鎖定的抽畫面做法 {name, wf}；沒鎖＝標準."""
    w = E.cfg.get('b2_wf'); return dict(w) if isinstance(w, dict) else {}


def _wf2(E):
    w = dict(wf_get(E).get('wf') or {})
    if _card(E) and 'hw' not in w: w['hw'] = 1                                   # V0.9.12 有第二張卡：解影片也交給它，CPU 輕很多（不行工人會自己退回 CPU）
    return w


def videos(E, model=None, only=None, strict=False):
    m = model or model_name(E)
    if not m: return {'ok': False, 'message': '還沒有可用的模型（在 AI 大腦 2.0 下面的「⚙ AI 元件和模型」下載一個）'}
    import vs_ai; ff, fp = ffs(E)
    return worker(E).call('videos', timeout=60, mdata=str(vs_ai.adir(E)), model=m, ff=ff, ffprobe=fp, strict=bool(strict), wf=_wf2(E), roots=[only] if only else [r['path'] for r in roots(E) if r.get('video')])


# ------------------------------------------------------------------ 第 6 步：工作（掃描 → 照片 → 影片），存在 cfg b2_job，關掉再開會接著做
DOG = 600                                                                        # 10 分鐘沒進度 → 重開工人、那支先記一次失敗
BACK = (60, 120, 300, 600, 900)                                                  # V0.8.96 一段出錯：等 1、2、5、10、15 分鐘再試（不會再當成「做完了」）
YMAX = 600                                                                       # 讓路給跳舞最多連續等 15 分鐘；還沒換回來就換大腦做 15 分鐘（不會一直等下去）


def job_get(E): return dict(E.cfg.get('b2_job') or {})


def job_start(E, only=None, model=None):
    j = {'on': True, 'only': only or '', 'model': model or '', 't': time.time(), 'phase': 'scan'}
    E.cfg.set('b2_job', j); G['stop'] = False
    t = G.get('jt')
    if t and t.is_alive():
        if G.get('jgen') is not GEN:                                             # 那條線還在跑熱更新前的舊程式：請它收工，這一版接手
            _takeover(E, t); return {'ok': True, 'job': j, 'message': '好，重新看有哪些檔案（做好的不會重做）'}
        G['rejob'] = True; _jev(run=True, phase='scan', state='run', msg='有新加的資料夾：先停下手上這支，重新看有哪些檔案…')   # V0.8.88 正在做的時候又按建索引（例如剛加了 F 槽）：停下手上這段，從「看有哪些檔案」重新開始（做好的不會重做）
        return {'ok': True, 'job': j, 'message': '好，重新看有哪些檔案（做好的不會重做）'}
    boot(E); return {'ok': True, 'job': j}


def job_stop(E, by=''):
    j = job_get(E); j['on'] = False; j['stop_t'] = time.time(); j['stop_by'] = str(by or '你按了停'); E.cfg.set('b2_job', j); G['stop'] = True
    w = G.get('w')
    if w and w.alive():
        for op in ('scan_stop', 'photos_stop', 'videos_stop'): threading.Thread(target=w.call, args=(op,), kwargs={'timeout': 10}, daemon=True).start()
    return {'ok': True}


def pause(E, why=''):
    """讓路（例如跳舞要用顯示卡）：why 空＝繼續."""
    G['paused'] = str(why or '')
    w = G.get('w')
    if w and w.alive(): return w.call('pause', timeout=10, why=G['paused'] or G.get('yld', ''))
    return {'ok': True}


def _start_job(E):
    G['gen'] = GEN                                                               # 這一份程式接手（熱更新失敗退回舊版時，舊的也能把工作接回來）
    G['stop'] = False; G['jt'] = threading.Thread(target=_job_run, args=(E,), name='B2Job', daemon=True); G['jt'].start(); return True


def _takeover(E, t):
    """V0.8.96 熱更新之後，「建索引」那條線還在跑舊程式（修好的東西它用不到）→ 請它收工、工人換新的，再由這一版接著做（做好的不會重做）."""
    k = G.get('tko')
    if k and k.is_alive(): return

    def go():
        old = 'jgen' not in G                                                    # 0.8.95 以前的不會自己讓位，只能用「停」的旗子請它走
        if old: G['stop'] = True
        w = G.get('w')
        if w and w.alive():
            for op in ('scan_stop', 'photos_stop', 'videos_stop'):
                try: w.call(op, timeout=10)
                except Exception: pass
        t.join(240)
        if t.is_alive(): return                                                  # 還沒走：3 分鐘後 boot 會再來一次
        t_ = time.time()
        while time.time() - t_ < 120 and any((G['ev'].get(x) or {}).get('run') for x in ('scan', 'photos', 'videos')) and G.get('w') and G['w'].alive(): time.sleep(0.5)
        G['stop'] = False
        if job_get(E).get('on') and G.get('gen') is GEN:
            x = G.get('jt')
            if not (x and x.is_alive()): _start_job(E)
    G['tko'] = threading.Thread(target=go, name='B2Takeover', daemon=True); G['tko'].start()


def _fix896(E):
    """V0.8.96 一次性：以前的版本在還有待做的時候就說「全部做完了」→ 這種的自己接著做（你自己按停的不動）."""
    try:
        if E.cfg.get('b2_fix896'): return
        j = job_get(E)
        if not j.get('on') and j.get('phase') == 'done':
            c = counts_db(E)
            if c is None: return                                                 # 資料庫還沒開過：下次再看
            if c.get('todo', 0) > 0:
                j.update(on=True, phase='scan', t=time.time(), auto='896'); E.cfg.set('b2_job', j)
                try: E.log.w(f"🧠 AI 大腦 2.0：上次還有 {c['todo']:,} 個沒做就被當成做完了 → 自己接著做")
                except Exception: pass
        E.cfg.set('b2_fix896', 1)
    except Exception: pass


def boot(E):
    """開程式／每幾分鐘叫一次：job 沒做完、也沒有人在跑 → 接著做（不會重複開）."""
    if os.name == 'nt' and time.time() - G.get('reap_t', 0) >= 600:
        try: threading.Thread(target=reap, args=(E,), daemon=True).start()   # V0.8.91 順便清掉留在背景的舊工人（10 分鐘最多一次）
        except Exception: pass
    try:
        import vs_ai; vs_ai.retire(E)                                         # V0.8.98 AI 大腦 1.0 拿掉了：它還在背景跑的（每天自動建索引、它的工人）停掉；做過就不再做
    except Exception: pass
    _fix896(E)
    if auto_due(E): j_ = job_get(E); j_.update(on=True, phase='scan', only='', t=time.time(), auto='day'); E.cfg.set('b2_job', j_)
    if not job_get(E).get('on'): return False
    t = G.get('jt')
    if t and t.is_alive():
        if G.get('jgen') is not GEN: _takeover(E, t)
        return False
    k = G.get('tko')
    if k and k.is_alive(): return False
    return _start_job(E)


def _jev(**kw):
    o = dict(G['ev'].get('job') or {}); o.update(kw, ev='job', _t=time.time()); G['ev']['job'] = o; return o


def _phase_end(o):
    """這一段是怎麼結束的：done／stopped／error（舊的工人沒有 end，看它寫的字）."""
    e = o.get('end')
    if e in ('done', 'stopped', 'error'): return e
    m = str(o.get('msg') or '')
    if '出錯' in m[:8]: return 'error'
    if m.startswith('停了'): return 'stopped'
    return 'done'


def ff_cap():
    """這邊開的 FFmpeg 現在被壓到整台 CPU 的幾 %（🛟 主程式優先、🤝 讓路、🌡 控溫）；沒被壓回 None."""
    try:
        import vs_yield; Y = vs_yield.get(); v = (getattr(Y, 'th', None) or {}).get('set') if Y is not None else None
        return float(v) if v is not None else None
    except Exception: return None


def _dogx(c):
    return 1.0 if not c or c >= 100 else max(1.0, min(30.0, 100.0 / max(1.0, c)))


def _cap(E):
    """FFmpeg 被壓的時候告訴工人：抽畫面本來就會慢，等久一點、不要當成壞檔."""
    c = ff_cap()
    if c == G.get('cap', 0): return
    G['cap'] = c; w = G.get('w')
    if w and w.alive(): threading.Thread(target=w.call, args=('cap',), kwargs={'timeout': 10, 'cap': c}, daemon=True).start()


def _wait(E, ev, t0):
    """等某一段做完（事件 run=False 而且是這次開始之後的）→ 回它怎麼結束的；看門狗：10 分鐘沒任何進度 → 回 'dog'."""
    while True:
        if G.get('gen') is not GEN: return 'old'
        if G.get('stop'): return 'stop'
        if G.get('rejob'): return 'rejob'
        o = G['ev'].get(ev) or {}; b = G['ev'].get('beat') or {}
        if o.get('_t', 0) >= t0 and not o.get('run'): return _phase_end(o)
        w = G.get('w')
        if not (w and w.alive()): return 'dead'
        last = max(o.get('_t', 0), b.get('_t', 0), t0)
        _yield(E); _cap(E)
        if G.get('paused') or G.get('yld') or lab_run(): G['ev']['beat'] = {'_t': time.time()}  # 讓路中不算卡住
        elif time.time() - last > max(DOG, 270 * _dogx(G.get('cap'))): return 'dog'
        o_ = dict(o); _jev(run=True, phase=ev, state='run', msg=o_.get('msg', ''), cur=o_.get('cur', ''), done=o_.get('done', 0), left=o_.get('left', 0), per_hour=o_.get('per_hour', 0), x=o_.get('x', 0), eta=o_.get('eta', 0), rem_sec=o_.get('rem_sec', 0), done_sec=o_.get('done_sec', 0), est_n=o_.get('est_n', 0), dev=o_.get('dev', ''), t0=o_.get('t0', 0), slow=o_.get('slow', ''), off=o_.get('off') or [])
        time.sleep(1)


def _tell(op, k, v):
    """V0.9.10 有變才告訴工人（背景送，不等）."""
    w = G.get('w'); key = (id(w), v); old = G.get('_t_' + k)
    if old == key or (not v and (old is None or old[0] != id(w))): return        # 一樣的、或新工人本來就是預設值：不用說
    G['_t_' + k] = key
    if w and w.alive(): threading.Thread(target=w.call, args=(op,), kwargs={'timeout': 10, 'v': v}, daemon=True).start()


def _on2nd():
    """V0.9.12 AI 大腦現在在第二張卡（調度中心管的是主要那張，不用停）."""
    try: import vs_dual as U; g = G.get('gid') or ''; return bool(g and U.active() and g != U.main_()['id'])
    except Exception: return False


def _yield(E):
    """V0.8.75 跟 💃 跳舞精華輪流用顯示卡（規則跟 1.0 一樣，看 vs_dance.brain_should_pause）；只在做照片／影片時讓。
    V0.8.96：最多連續等 15 分鐘。跳舞那邊一支看很久（或卡住）一直沒換回來 → 換大腦做 15 分鐘，再換回去（以前會一直等下去）."""
    why = ''
    try:
        if (G['ev'].get('job') or {}).get('phase') in ('photos', 'videos'):
            import vs_dance; why = vs_dance.brain_should_pause() or ''
            if why:
                t0 = G.get('yld_t0') or time.time(); G['yld_t0'] = t0
                if time.time() - t0 > YMAX: vs_dance.TURN.update(who='ai', until=time.time() + YMAX); G['yld_t0'] = 0; why = ''
            else: G['yld_t0'] = 0
        if (G['ev'].get('job') or {}).get('phase') in ('photos', 'videos'):
            why = _cards(E) or why
            import vs_sched; s_ = _on2nd(); a_ = 'brain_b' if s_ else 'ai_brain'; w2 = vs_sched.ask(a_); why = w2 or why             # V0.9.10 🚦 調度中心說先停
            _tell('duty', 'duty', vs_sched.share2(G.get('gid') or '') if s_ else vs_sched.share(a_)); _tell('unload', 'unl', bool(w2) and vs_sched.unload(a_))
    except Exception: why = ''
    if why == G.get('yld', ''): return
    G['yld'] = why; eff = G.get('paused') or why
    w = G.get('w')
    if w and w.alive(): threading.Thread(target=w.call, args=('pause',), kwargs={'timeout': 10, 'why': eff}, daemon=True).start()


def _restart(E, why, cur='', soft=False):
    w = G.get('w')
    if w:
        try: w.p.kill()
        except Exception: pass
    G['w'] = None; time.sleep(1)
    if cur: worker(E).call('bump', timeout=60, path=cur, why=why, soft=soft)


def _sleep(E, sec, why, n=1):
    """出錯後等一下再試：畫面寫清楚原因和還要等多久。回 'ok'／'stop'／'rejob'／'old'."""
    until = time.time() + sec
    _jev(run=True, state='retry', until=until, why=str(why)[:200], tries=n, msg=f'⚠ {str(why)[:160]}（{_dur(sec)}後自己再試）')
    while time.time() < until:
        if G.get('gen') is not GEN: return 'old'
        if G.get('stop') or not job_get(E).get('on'): return 'stop'
        if G.get('rejob'): return 'rejob'
        time.sleep(1)
    return 'ok'


def _dur(sec):
    sec = int(max(0, sec))
    return f'{sec} 秒' if sec < 90 else f'{round(sec / 60)} 分鐘' if sec < 5400 else f'{sec / 3600:.1f} 小時'


def _rejob(E):
    """V0.8.88 重新從掃描開始（新的資料夾才會被看到）."""
    G['rejob'] = False; w = G.get('w')
    if w and w.alive():
        for op in ('scan_stop', 'photos_stop', 'videos_stop'): w.call(op, timeout=10)
        t_ = time.time()
        while time.time() - t_ < 120 and any((G['ev'].get(x) or {}).get('run') for x in ('scan', 'photos', 'videos')): time.sleep(0.5)
    j = job_get(E); j['phase'] = 'scan'; E.cfg.set('b2_job', j)


def _swap_stale(E):
    """工人程式改過（熱更新）、它手上還有一段在跑舊程式 → 請它停下手上這支（做好的不會重做），接下來 worker() 就會換成新的."""
    mt = src_mt()
    if not mt: return
    w = G.get('w'); busy = lambda: any((G['ev'].get(x) or {}).get('run') for x in ('scan', 'photos', 'videos'))
    if not (w and w.alive()) or not G.get('mt') or G['mt'] == mt or not busy(): return
    for op in ('scan_stop', 'photos_stop', 'videos_stop'):
        try: w.call(op, timeout=10)
        except Exception: pass
    t_ = time.time()
    while time.time() - t_ < 120 and busy() and w.alive(): time.sleep(0.5)


def _sc_wait(E):
    """V0.9.10 🚦 開始做照片／影片（要載入模型）之前先問調度中心；沒接中央時馬上過. 回 False＝被停掉了."""
    try: import vs_sched
    except Exception: return True
    while True:
        g_ = _card(E); s_ = False
        if g_: import vs_dual; s_ = g_ != (vs_dual.main_() or {}).get('id')
        w = vs_sched.ask('brain_b' if s_ else 'ai_brain')
        if not w: return True
        if G.get('stop') or G.get('gen') is not GEN or not job_get(E).get('on'): return False
        _jev(run=True, state='run', msg=w); time.sleep(1)


def _job_run(E):
    """V0.8.96 重寫收尾：一段出錯不再當成做完（等一下自己再試）；全部跑完會再確認「勾的資料夾裡真的沒有待做了」，還有就再跑一輪."""
    fails = 0; errs = 0; zero = 0; passes = 0; G['jgen'] = GEN
    try:
        _swap_stale(E)
        while not G.get('stop') and G.get('gen') is GEN:
            j = job_get(E)
            if not j.get('on'): break
            ph = j.get('phase') or 'scan'
            if ph == 'done': break
            t_ = time.time()                                                     # V0.8.89 上一段還在收尾（例如剛按停）：等它停好再開下一段，也讓熱更新後能換新的工人
            while time.time() - t_ < 60 and any((G['ev'].get(x) or {}).get('run') for x in ('scan', 'photos', 'videos')) and G.get('w') and G['w'].alive(): time.sleep(0.5)
            _jev(run=True, phase=ph, state='run', why='', until=0, msg={'scan': '看有哪些檔案', 'photos': '做照片', 'videos': '做影片'}.get(ph, ph))
            if ph != 'scan' and not _sc_wait(E): break
            t0 = time.time(); strict = zero >= 5                                  # 連 5 次都卡在同一個地方、一個都沒做成：這次不管了，失敗就算那個檔案的（一定會往下走）
            if ph == 'scan': r = scan(E, j.get('only') or None)
            elif ph == 'photos': r = photos(E, None, j.get('only') or None, strict)
            else: r = videos(E, None, j.get('only') or None, strict)
            G['yld'] = None; G['cap'] = 0                                          # 新的一段：讓路、限速狀態重新送一次
            if G.get('paused'): worker(E).call('pause', timeout=10, why=G['paused'])
            if not r.get('ok'):
                if 'already' in str(r) or '已經在' in str(r.get('message', '')): pass        # 已經在跑：等它
                else:
                    fails += 1; k = _sleep(E, BACK[min(fails - 1, len(BACK) - 1)], r.get('message') or '開不起來', fails)
                    if k == 'rejob': _rejob(E)
                    if k in ('stop', 'old'): break
                    continue
            k = _wait(E, ph, t0)
            if k in ('stop', 'old'): break
            if k == 'rejob': _rejob(E); continue
            if k in ('dog', 'dead'):
                cur = (G['ev'].get(ph) or {}).get('cur', '') if ph != 'scan' else ''
                _jev(run=True, state='run', msg=('很久沒有進度' if k == 'dog' else 'AI 工人關掉了') + '：重開' + (f'，先跳過 {os.path.basename(cur)}' if cur and k == 'dog' else ''))
                _restart(E, '卡住太久' if k == 'dog' else 'AI 工人在做這支時關掉', cur, soft=True); continue
            o = dict(G['ev'].get(ph) or {})
            if k == 'stopped':                                                   # 工人說「停了」但不是我們叫停的（例如換新工人）：這一段重來
                if G.get('stop') or not job_get(E).get('on'): break
                time.sleep(2); continue
            if k == 'error':
                errs += 1; zero = zero + 1 if not int(o.get('done') or 0) else 0
                k2 = _sleep(E, BACK[min(errs - 1, len(BACK) - 1)], o.get('why') or o.get('msg') or '出錯', errs)
                if k2 == 'rejob': _rejob(E)
                if k2 in ('stop', 'old'): break
                continue
            fails = errs = zero = 0
            j = job_get(E)
            if not j.get('on'): break
            nxt = {'scan': 'photos', 'photos': 'videos'}.get(ph, 'done')
            if nxt == 'done' and passes < 3:                                     # 真的都做完了嗎？勾的資料夾裡還有待做 → 再跑一輪（最多 3 輪）
                G.pop('tst', None); G.pop('cdb', None); n = todo_stat(E)
                if n and n.get('in_p', 0) + n.get('in_v', 0) > 0: passes += 1; nxt = 'photos'
            j['phase'] = nxt; E.cfg.set('b2_job', j)
        if G.get('gen') is not GEN: return                                       # 新的一份程式接手：狀態不動
        _cards_off(); j = job_get(E)
        if j.get('phase') == 'done':
            j['on'] = False; j['end_t'] = time.time(); E.cfg.set('b2_job', j); G.pop('tst', None); G.pop('cdb', None); n = todo_stat(E) or {}
            left = n.get('in_p', 0) + n.get('in_v', 0)
            _jev(run=False, phase='done', state='done', msg='全部做完了' if not left else f'這一輪做完了，還有 {left:,} 個沒做成（再按一次「建索引」會接著做）')
        else: _jev(run=False, state='stopped', msg='停了')
    except Exception as ex:
        _jev(run=False, state='error', msg=f'工作出錯：{type(ex).__name__}: {ex}'[:200])
        try: E.log.err('AI 大腦 2.0 工作')
        except Exception: pass


# ------------------------------------------------------------------ 第 7 步：搜尋
def search(E, q, kind='', folder=None, lim=200, model=None, **kw):
    m = model or model_name(E)
    if not m: return {'ok': False, 'message': '還沒有可用的模型'}
    import vs_ai
    return worker(E).call('search', timeout=180, q=str(q), kind=kind if kind in ('p', 'v') else '', roots=[folder] if folder else [], lim=int(lim), mdata=str(vs_ai.adir(E)), model=m, **{k: v for k, v in kw.items() if v})


# ------------------------------------------------------------------ 第 8 步：列表、子資料夾
def listing(E, folder='', kind='', off=0, lim=100, direct=False, sort='new', st=None, t0=0, t1=0):
    r = worker(E).call('list', timeout=60, folder=str(folder or ''), kind=kind, off=int(off), lim=int(lim), direct=bool(direct), sort=sort, st=st, t0=t0, t1=t1)
    for x in r.get('items') or []:
        if x.get('state') == -1: x['why'] = _why(x.get('err'))
    return r


def gone_clear(E):
    """「不見了」的從索引清掉（使用者按了才清）."""
    r = worker(E).call('gone_clear', timeout=600)
    G.pop('cdb', None); G.pop('tst', None); return dict(r, message=f"從索引清掉 {r.get('n', 0):,} 個") if r.get('ok') else r


def auto_due(E):
    """V0.9.02 每天自動看有沒有新檔（預設關）：每天早上 4 點以後一次；上次是你自己按停的就不碰."""
    if not E.cfg.get('b2_auto') or not roots(E): return False
    j = job_get(E); d = time.strftime('%Y%m%d')
    if j.get('on') or j.get('phase') != 'done' or time.localtime().tm_hour < 4 or E.cfg.get('b2_auto_d') == d: return False
    E.cfg.set('b2_auto_d', d); return True


def dirs(E, folder=''):
    """folder 空＝列出設定的資料夾（每個各自的數字）."""
    if folder: return worker(E).call('dirs', timeout=60, folder=str(folder))
    w = worker(E); out = []
    for r in roots(E):
        d = w.call('dirs', timeout=60, folder=r['path'])
        if not d.get('ok'): return d
        h = d['here']; n = dict(name=r['path'], path=r['path'], p=h['p'], v=h['v'], done=h['done'], n=h['n'], photo=r.get('photo'), video=r.get('video'))
        for x in d['dirs']:
            for k in ('p', 'v', 'done', 'n'): n[k] += x[k]
        out.append(n)
    return {'ok': True, 'folder': '', 'here': None, 'dirs': out}


# ------------------------------------------------------------------ 第 9 步：給網頁用（縮圖、路徑直接唯讀開資料庫，不經過工人 → 很快、工人忙也不卡）
def _ro(E):
    import sqlite3
    c = G.get('ro')
    if c is None:
        f = ddir(E) / 'brain2.sqlite3'
        if not f.exists(): return None
        c = sqlite3.connect(f'file:{f.as_posix()}?mode=ro', uri=True, timeout=10, check_same_thread=False); G['ro'] = c
    return c


def _q1(E, sql, a):
    c = _ro(E)
    if c is None: return None
    with G.setdefault('rlock', threading.Lock()):
        try: return c.execute(sql, a).fetchone()
        except Exception: G['ro'] = None; return None


def thumb(E, fid):
    r = _q1(E, 'SELECT jpg FROM thumbs WHERE file_id=?', (int(fid),)); return bytes(r[0]) if r and r[0] else None


def file_of(E, fid):
    """(路徑, 種類)；只給 2.0 索引裡有的檔案."""
    r = _q1(E, 'SELECT path, kind FROM files WHERE id=?', (int(fid),)); return (r[0], r[1]) if r else ('', '')


def frame_at(E, fid, t):
    """影片某一秒的畫面（現場用 ffmpeg 抽，留最近 200 張）."""
    p, k = file_of(E, fid)
    if not p or k != 'v' or not os.path.isfile(p): return None
    key = (int(fid), round(float(t), 1)); C = G.setdefault('frc', {})
    if key in C: return C[key]
    ff, _ = ffs(E)
    try:
        r = subprocess.run([ff, '-hide_banner', '-loglevel', 'error', '-nostdin', '-ss', f'{max(0.0, float(t)):.2f}', '-i', p, '-frames:v', '1', '-vf', 'scale=640:-2', '-f', 'image2', '-c:v', 'mjpeg', '-q:v', '4', '-'],
                           capture_output=True, timeout=30, creationflags=NO_WINDOW | LOWPRI, stdin=subprocess.DEVNULL)
        b = r.stdout if r.stdout[:2] == b'\xff\xd8' else None
    except Exception: b = None
    if b:
        if len(C) > 200: C.clear()
        C[key] = b
    return b


def _qall(E, sql, a=()):
    c = _ro(E)
    if c is None: return None
    with G.setdefault('rlock', threading.Lock()):
        try: return c.execute(sql, a).fetchall()
        except Exception: G['ro'] = None; return None


def speed(E):
    """最近 7 天每天的速度：[[日期, 照片數, 每小時幾張, 影片數, 倍速]]（工人記在 ai2/speed.json）."""
    try: o = json.loads((ddir(E) / 'speed.json').read_text(encoding='utf-8'))
    except Exception: return []
    out = []
    for d in sorted(o)[-7:]:
        p, v = o[d].get('p') or [0, 0, 0], o[d].get('v') or [0, 0, 0]
        out.append([f'{d[4:6]}/{d[6:]}', p[0], int(p[0] / p[2] * 3600) if p[2] > 0 else 0, v[0], round(v[1] / v[2], 1) if v[2] > 0 else 0])
    return out


def counts_db(E):
    """V0.8.96 直接唯讀看資料庫（不用問工人 → 工人在忙也馬上有數字，手機頁不會等）：照片／影片各有幾個、做好、待做、壞檔。5 秒內不重查."""
    C = G.get('cdb')
    if C and time.time() - C[0] < 5: return C[1]
    R = _qall(E, 'SELECT kind, state, COUNT(*) FROM files GROUP BY kind, state')
    if R is None: return None
    d = {'files': 0, 'done': 0, 'todo': 0, 'bad': 0, 'gone': 0, 'photos': 0, 'videos': 0}
    for k in ('p', 'v'):
        for x in ('todo', 'done', 'bad'): d[f'{x}_{k}'] = 0
    nm = {0: 'todo', 1: 'done', -1: 'bad', 2: 'gone'}
    for k, st_, n in R:
        x = nm.get(st_)
        if not x or k not in ('p', 'v'): continue
        d['files'] += n; d[x] += n; d['photos' if k == 'p' else 'videos'] += n
        if x != 'gone': d[f'{x}_{k}'] += n
    r = _qall(E, 'SELECT COUNT(*) FROM files WHERE state=0 AND tries>0'); d['retry'] = r[0][0] if r else 0
    G['cdb'] = (time.time(), d); return d


def _rng_sql(L):
    sep = os.sep; c = []; a = []
    for p in L:
        p = os.path.normpath(p).rstrip(sep); c.append('(path = ? OR (path >= ? AND path < ?))'); a += [p, p + sep, p + chr(ord(sep) + 1)]
    return '(' + ' OR '.join(c) + ')', a


def _job_roots(E):
    """這次工作要做的範圍：(照片的資料夾, 影片的資料夾)."""
    o = job_get(E).get('only'); R = roots(E)
    if o: return [o], [o]
    return [r['path'] for r in R if r.get('photo')], [r['path'] for r in R if r.get('video')]


def todo_stat(E):
    """待做的在哪裡：勾的資料夾裡（會做）、硬碟沒接上的（先跳過）、不在勾的資料夾裡（不會做）；壞檔最常見的原因。10 秒內不重查."""
    rp, rv = _job_roots(E); key = (tuple(rp), tuple(rv)); C = G.get('tst')
    if C and C[0] == key and time.time() - C[1] < 10: return C[2]
    c = counts_db(E)
    if c is None: return None
    d = dict(c); off = []
    for k, L in (('p', rp), ('v', rv)):
        live = []; dead = []
        for p in L:
            try: ok = os.path.exists(p)
            except OSError: ok = False
            (live if ok else dead).append(p)
        off += dead; a = b = 0
        for grp, tag in ((live, 'in'), (dead, 'off')):
            for i in range(0, len(grp), 100):
                w, arg = _rng_sql(grp[i:i + 100]); r = _qall(E, f'SELECT COUNT(*) FROM files WHERE kind=? AND state=0 AND {w}', (k, *arg))
                if r is None: return None
                if tag == 'in': a += r[0][0]
                else: b += r[0][0]
        d['in_' + k] = a; d['off_' + k] = b; d['out_' + k] = max(0, c.get('todo_' + k, 0) - a - b)
    d['off'] = sorted(set(off))[:5]; E_ = {}
    if c.get('bad'):
        for er, n in _qall(E, 'SELECT substr(err, 1, 80), COUNT(*) FROM files WHERE state=-1 GROUP BY 1 ORDER BY 2 DESC LIMIT 2000') or []:
            t = _why(er); E_[t] = E_.get(t, 0) + n
    d['errs'] = sorted(E_.items(), key=lambda x: -x[1])[:3]
    G['tst'] = (key, time.time(), d); return d


WHY = (('秒沒有新畫面', '等太久都沒有畫面（硬碟太忙或被限速）'), ('卡住', '卡住太久'), ('工人在做這支時關掉', 'AI 工人做到一半關掉'), ('模型算不動', '模型算不動（顯示卡出錯？）'),
       ('moov atom', '影片沒錄完（檔案不完整）'), ('Invalid data', '檔案壞了（裡面不是影片）'), ('抽不到畫面', '抽不到畫面（檔案壞了、太短或不是影片）'),
       ('UnidentifiedImage', '圖片打不開（壞了或不是圖片）'), ('cannot identify image', '圖片打不開（壞了或不是圖片）'), ('truncated', '圖片不完整'), ('DecompressionBomb', '圖片太大'),
       ('Permission', '沒有權限讀（不是壞檔）'), ('WinError 5]', '沒有權限讀（不是壞檔）'), ('WinError 32]', '別的程式正在用（之後再試）'), ('being used by another', '別的程式正在用（之後再試）'), ('Unsupported', '這種格式不支援（不是壞檔）'), ('unsupported', '這種格式不支援（不是壞檔）'), ('Decoder', '這種格式不支援（不是壞檔）'), ('not implemented', '這種格式不支援（不是壞檔）'), ('MemoryError', '記憶體不夠'), ('No such file', '檔案不見了'))


def _why(er):
    """壞檔的原因講成白話（同一種的才能加在一起數）."""
    s_ = str(er or '')
    for k, v in WHY:
        if k in s_: return v
    import re
    t = re.sub(r"0x[0-9a-fA-F]+|'[^']*'|\"[^\"]*\"|[A-Za-z]:\\\S+|/\S+|\[[^\]]*\]", '', s_)
    return ' '.join(t.split())[:50] or '沒寫原因'


def retry_bad(E):
    """壞檔再試一次（以前因為硬碟太忙、被限速、顯示卡出錯被記成壞檔的可以救回來）；然後接著建索引."""
    r = worker(E).call('retry_bad', timeout=120)
    if not r.get('ok'): return r
    G.pop('cdb', None); G.pop('tst', None)
    if r.get('n'): j = job_get(E); job_start(E, j.get('only') or None, j.get('model') or None)
    return {'ok': True, 'n': r.get('n', 0), 'message': f"{r.get('n', 0):,} 個壞檔改回待做，開始再試一次" if r.get('n') else '沒有壞檔'}


def diag(E, st):
    """V0.8.96 白話說明：現在在做什麼、待做的為什麼沒在做。回 {state, head, lines:[[種類, 字]]}（種類 ok／warn／info）."""
    j = st.get('job') or {}; ev = (st.get('ev') or {}).get('job') or {}; n = st.get('n') or {}; L = []
    t = G.get('jt'); alive = bool(t and t.is_alive()); ph = (ev.get('phase') if alive else '') or j.get('phase') or ''
    tin = n.get('in_p', 0) + n.get('in_v', 0); tout = n.get('out_p', 0) + n.get('out_v', 0); toff = n.get('off_p', 0) + n.get('off_v', 0)
    yl = G.get('paused') or ('🧪 AI 大腦分析正在跑，跑完會自己接著做' if lab_run() else '') or G.get('yld') or ''; cap = ff_cap()
    if not st.get('model'):
        im = st.get('imodel') or ''
        state, head = 'nomodel', (f'⚠ 索引是用 {im} 做的，可是這個模型的檔案不見了 → 在下面「⚙ AI 元件和模型」重新下載它（或換別的模型整個重做）' if im else '⚠ 還沒有可以用的模型 → 在下面「⚙ AI 元件和模型」下載一個，才能建索引')
    elif j.get('on') and alive:
        if ev.get('state') == 'retry':
            state, head = 'retry', f"⚠ 剛剛出錯，{_dur((ev.get('until') or 0) - time.time())}後自己再試（第 {int(ev.get('tries') or 1)} 次）：{ev.get('why') or ''}"
        elif yl and ph in ('photos', 'videos'):
            w = time.time() - (G.get('yld_t0') or time.time())
            state, head = 'yield', f'⏸ 先等一下：{yl}' + (f'。已經等 {_dur(w)}，最多等 15 分鐘就換大腦做' if G.get('yld') and not lab_run() else '')
        else: state, head = 'run', '🟢 正在' + {'scan': '看有哪些檔案', 'photos': '做照片', 'videos': '做影片'}.get(ph, '做')
    elif j.get('on'): state, head = 'boot', '⏳ 準備接著做（最慢 3 分鐘內自己開始）'
    elif tin > 0:
        by = ''
        if j.get('stop_t') and j.get('phase') != 'done': by = f"（{time.strftime('%m/%d %H:%M', time.localtime(j['stop_t']))} {j.get('stop_by') or '按了停'}）"
        state, head = 'idle', f'⏹ 現在沒在做{by}，還有 {tin:,} 個沒做 → 按「▶ 建索引」會接著做（做好的不會重做）'
    elif n.get('files'): state, head = ('done', '✔ 勾的資料夾都做完了') if not toff else ('idle', '⏹ 現在沒在做')
    else: state, head = 'empty', '還沒建過索引：先選資料夾，再按「▶ 建索引」'
    dev = str(ev.get('dev') or '')
    if state == 'run' and ph in ('photos', 'videos') and dev: L.append(['warn' if dev.startswith('CPU（') else 'info', ('⚠ ' if dev.startswith('CPU（') else '') + '現在用 ' + dev + '在算'])
    if state in ('run', 'yield') and ph in ('photos', 'videos') and ev.get('t0'): L.append(['info', f"⏱ 這一輪已經跑了 {_dur(time.time() - ev['t0'])}" + (f"・最慢的是 {ev['slow']}（硬碟忙，或那邊的影片比較難解）" if ev.get('slow') else '')])
    if wf_get(E).get('wf') and ph == 'videos' and state in ('run', 'yield'): L.append(['info', f"影片用「{wf_get(E).get('name')}」的抽法（🧪 AI 大腦分析選的）"])
    if cap is not None and cap < 60 and state in ('run', 'yield', 'retry') and ph == 'videos':
        mf = False
        try: mf = float(getattr(sys, '_vs_mf', {}).get('until') or 0) > time.time()
        except Exception: pass
        L.append(['warn', f"🐢 這台的 FFmpeg 現在被壓到 {cap:g}%（{'🛟 主程式優先：畫面或手機剛剛卡了一下' if mf else '🤝 讓路／🌡 控溫'}）→ 影片會做得很慢，這是正常的，不會被當成壞檔"])
    if toff: L.append(['warn', f"🔌 找不到 {'、'.join(n.get('off') or [])}（硬碟沒接上？）→ 裡面 {toff:,} 個先跳過；" + ('接上之後會自己接著做' if j.get('on') else '接上再按「建索引」')])
    if tout: L.append(['info', f'📂 待做裡有 {tout:,} 個不在現在勾的資料夾（或種類）裡 → 這些不會做；要做就把那個資料夾勾回來'])
    if n.get('retry') and state != 'idle': L.append(['info', f"🔁 {n['retry']:,} 個剛剛失敗過一次，這一輪最後會再試一次"])
    if n.get('bad'):
        er = '；'.join(f'{a_}（{b_:,}）' for a_, b_ in (n.get('errs') or []))
        L.append(['warn', f"⚠ 壞檔 {n['bad']:,} 個（照片 {n.get('bad_p', 0):,}、影片 {n.get('bad_v', 0):,}）" + (f'：{er}' if er else '')])
    return {'state': state, 'head': head, 'lines': L, 'cap': cap}


def status(E):
    """V0.8.96 不再每次都去問工人（工人在忙時這裡會卡好幾秒，還會害「🛟 主程式優先」以為程式卡住、把 FFmpeg 壓到 5%）：數字直接唯讀看資料庫."""
    st = state(E); st['job'] = job_get(E); st['roots'] = roots(E); st['ex'] = exs(E); st['minpx'] = int(E.cfg.get('b2_minpx') or 0); st['model'] = model_name(E); st['imodel'] = index_model(E); st['auto'] = bool(E.cfg.get('b2_auto')); st['speed'] = speed(E)
    n = todo_stat(E)
    if n is not None:
        st['n'] = n; st['info'] = dict(st.get('info') or {}, **{k: n[k] for k in ('files', 'done', 'todo', 'bad', 'gone', 'photos', 'videos')})
    try: st['diag'] = diag(E, st)
    except Exception as ex: st['diag'] = {'state': '', 'head': '', 'lines': [], 'err': str(ex)[:120]}
    if st['job'].get('on'):
        t = G.get('jt')
        if not (t and t.is_alive()): boot(E)                                     # 有人在看、工作該跑卻沒在跑：馬上接著做（不用等 3 分鐘）
    return st


# ------------------------------------------------------------------ V0.8.83 選資料夾（可複選）：勾的這些裡面有幾張照片、幾支影片（外層、裡層都勾只算一次）
def top_only(paths):
    """去掉「上一層也有勾」的（外層已經包含它）."""
    P = sorted({os.path.normpath(str(x)) for x in paths if x}, key=lambda x: (len(x), x)); out = []
    for p in P:
        if not any(os.path.normcase(p).startswith(os.path.normcase(q.rstrip(os.sep) + os.sep)) for q in out): out.append(p)
    return out


# V0.8.84 資料夾裡幾支影片、幾張圖片、加起來多大：背景慢慢數（不影響程式），記在硬碟上，3 天內不重數；要看的那層排最前面
DSZ_DAYS = 3


def _dsz(E):
    D = G.get('dsz')
    if D is None:
        D = {}
        try: D = json.loads((ddir(E) / 'dirsize.json').read_text(encoding='utf-8'))
        except Exception: D = {}
        G['dsz'] = D; G['dszq'] = []; G['dsz_dirty'] = 0
    return D


def _dsz_save(E, force=False):
    if not G.get('dsz_dirty') or (not force and time.time() - G.get('dsz_st', 0) < 20): return
    try:
        f = ddir(E) / 'dirsize.json'; tmp = f.with_suffix('.tmp'); tmp.write_text(json.dumps(G['dsz'], ensure_ascii=False), encoding='utf-8'); os.replace(tmp, f)
        G['dsz_dirty'] = 0; G['dsz_st'] = time.time()
    except Exception: pass


def _dsz_walk(E, root, pe, ve, sk):
    """數一整棵（每一層都記：外層＝自己＋所有子資料夾）。很慢很慢地數：每看一個資料夾休息一下."""
    D = _dsz(E); loc = {}; kids = {}; order = []; st = [root]
    while st:
        d = st.pop(); order.append(d); a = b = z = 0; ks = []
        try:
            with os.scandir(d) as it:
                for e in it:
                    n = e.name
                    try:
                        if e.is_dir(follow_symlinks=False):
                            if not n.startswith(('.', '$')) and n.lower() not in sk: ks.append(e.path); st.append(e.path)
                            continue
                    except OSError: continue
                    x = os.path.splitext(n)[1].lower()
                    if x in pe or x in ve:
                        if x in pe: a += 1
                        else: b += 1
                        try: z += e.stat(follow_symlinks=False).st_size                 # Windows 上 scandir 已經帶大小
                        except OSError: pass
        except OSError: pass
        loc[d] = (a, b, z); kids[d] = ks
        time.sleep(0.004)                                                        # 慢慢來：不要搶硬碟、不要卡程式
        if G.get('dsz_stop'): return False
    now = time.time(); tot = {}
    for d in reversed(order):                                                   # 由裡往外加總
        a, b, z = loc[d]
        for k in kids[d]:
            t_ = tot.get(k)
            if t_: a += t_[0]; b += t_[1]; z += t_[2]
        tot[d] = (a, b, z); D[os.path.normcase(d)] = [a, b, z, now]
    G['dsz_dirty'] = 1; _dsz_save(E); return True


def _dsz_bg(E):
    pe, ve, sk = exts(); pe = set(pe); ve = set(ve); sk = set(sk)
    try:
        while not G.get('dsz_stop'):
            Q = G['dszq']
            if not Q: break
            p = Q.pop(0); c = _dsz(E).get(os.path.normcase(p))
            if c and time.time() - c[3] < DSZ_DAYS * 86400: continue
            _dsz_walk(E, p, pe, ve, sk)
    finally: _dsz_save(E, True)


def _dsz_want(E, paths, front=True):
    D = _dsz(E); out = {}; pend = []; now = time.time()
    for p in paths:
        c = D.get(os.path.normcase(p))
        if c: out[p] = {'p': c[0], 'v': c[1], 'z': c[2], 'old': now - c[3] >= DSZ_DAYS * 86400}
        if not c or now - c[3] >= DSZ_DAYS * 86400: pend.append(p)
    if pend:
        Q = G['dszq']
        for p in reversed(pend):
            if p in Q: Q.remove(p)
            if front: Q.insert(0, p)
            else: Q.append(p)
        t = G.get('dszt')
        if not (t and t.is_alive()): G['dsz_stop'] = False; G['dszt'] = threading.Thread(target=_dsz_bg, args=(E,), name='B2DirSize', daemon=True); G['dszt'].start()
    return out, [p for p in pend if p not in out]


def count(E, paths, budget=0):
    """勾的這些加起來（外層、裡層都勾只算一次；單一檔案直接算）；還沒數好的回 pending（畫面寫「計算中…」，等一下再問）."""
    T = top_only(paths); Fs = [p for p in T if os.path.isfile(p)]; got, pend = _dsz_want(E, [p for p in T if p not in Fs])
    np_ = sum(x['p'] for x in got.values()); nv = sum(x['v'] for x in got.values()); nz = sum(x['z'] for x in got.values())
    pe, ve, _ = exts()
    for f in Fs:
        x = os.path.splitext(f)[1].lower()
        try: z = os.path.getsize(f)
        except OSError: continue
        if x in pe: np_ += 1; nz += z
        elif x in ve: nv += 1; nz += z
    return {'ok': True, 'p': np_, 'v': nv, 'z': nz, 'more': bool(pend), 'pending': len(pend), 'n': len(T)}


def counts(E, paths):
    """選資料夾時每一個資料夾各自（立刻回；還沒數的排進背景，pending 列出來）."""
    P = [os.path.normpath(str(x)) for x in paths if x][:500]; got, pend = _dsz_want(E, P)
    return {'ok': True, 'items': got, 'pending': pend}


# ------------------------------------------------------------------ V0.8.85 選資料夾像檔案總管：這一層的影片／圖片（縮圖、排序、勾選）
def ls(E, folder, lim=5000):
    """這一層（不含子資料夾）的影片、圖片：名稱、大小、日期；zip 之類不列."""
    pe, ve, _ = exts(); pe = set(pe); ve = set(ve); F = []; np_ = nv = nz = 0
    try:
        with os.scandir(folder) as it:
            for e in it:
                try:
                    if not e.is_file(follow_symlinks=False): continue
                    x = os.path.splitext(e.name)[1].lower()
                    if x not in pe and x not in ve: continue
                    st = e.stat(follow_symlinks=False); k = 'p' if x in pe else 'v'
                    if k == 'p': np_ += 1
                    else: nv += 1
                    nz += st.st_size
                    if len(F) < lim: F.append({'p': e.path, 'n': e.name, 'k': k, 'z': st.st_size, 't': int(st.st_mtime)})
                except OSError: continue
    except OSError as ex: return {'ok': False, 'message': f'讀不到：{ex}'}
    return {'ok': True, 'files': F, 'p': np_, 'v': nv, 'z': nz, 'more': (np_ + nv) > len(F)}


def pth_trim(E, mx=300 << 20):
    """V0.9.06 小縮圖最多留 300 MB：超過就從最舊的刪到剩八成（下次要看會再切一張）."""
    L = []
    try:
        for x in os.scandir(ddir(E) / 'pth'): s = x.stat(); L.append((s.st_mtime, s.st_size, x.path))
    except OSError: return 0
    z = sum(x[1] for x in L); n = 0
    if z <= mx: return 0
    for _t, s, p in sorted(L):
        if z <= mx * 0.8: break
        try: os.remove(p); z -= s; n += 1
        except OSError: pass
    E.log.w(f'🧠 小縮圖太多：刪掉最舊的 {n} 張'); return n


def pthumb(E, p, t=None):
    """任一個影片／圖片的小縮圖（ffmpeg 切一張，存在 ai2/pth，下次直接給）；最多同時 2 個，不搶程式."""
    import hashlib
    pe, ve, _ = exts(); x = os.path.splitext(p)[1].lower()
    if x not in pe and x not in ve: return None
    try: st = os.stat(p)
    except OSError: return None
    d = ddir(E) / 'pth'; d.mkdir(parents=True, exist_ok=True)
    tk = f'|{t:.1f}' if t else ''
    f = d / (hashlib.sha1(f'{os.path.normcase(p)}|{st.st_size}|{int(st.st_mtime)}{tk}'.encode('utf-8', 'replace')).hexdigest()[:20] + '.jpg')
    if f.is_file(): return f.read_bytes()
    sem = G.setdefault('pth_sem', threading.Semaphore(2)); ff, fp_ = ffs(E)
    with sem:
        if f.is_file(): return f.read_bytes()
        cmd = [ff, '-hide_banner', '-loglevel', 'error', '-nostdin']
        ss = f'{t:.1f}' if t else '3'                                            # V0.8.99 t＝找到的那一秒（分析頁看的是那個畫面）
        if x in ve: cmd += ['-ss', ss]
        cmd += ['-i', p, '-frames:v', '1', '-vf', "scale='min(320,iw)':-2", '-f', 'image2', '-c:v', 'mjpeg', '-q:v', '5', '-']
        try:
            r = subprocess.run(cmd, capture_output=True, timeout=30, creationflags=NO_WINDOW | LOWPRI, stdin=subprocess.DEVNULL); b = r.stdout
            if x in ve and b[:2] != b'\xff\xd8':                                 # 很短的片（不到 3 秒）：從頭切
                cmd2 = [c for c in cmd if c not in ('-ss', ss)]; b = subprocess.run(cmd2, capture_output=True, timeout=30, creationflags=NO_WINDOW | LOWPRI, stdin=subprocess.DEVNULL).stdout
        except Exception: return None
        if b[:2] != b'\xff\xd8': return None
        try: f.write_bytes(b)
        except Exception: pass
        return b


# ------------------------------------------------------------------ V0.8.87 結果格子照原比例排：從縮圖的 JPEG 檔頭讀寬高（不用解圖）
def jpeg_wh(b):
    i = 2; n = len(b)
    while i + 9 < n:
        if b[i] != 0xFF: i += 1; continue
        m = b[i + 1]
        if m in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
            return (b[i + 7] << 8) | b[i + 8], (b[i + 5] << 8) | b[i + 6]
        if m in (0xD8, 0x01) or 0xD0 <= m <= 0xD7: i += 2; continue
        i += 2 + ((b[i + 2] << 8) | b[i + 3])
    return None


def add_ar(E, r):
    """搜尋／列表的結果每個加 ar（寬÷高）；還沒做好的不加（畫面當正方形）."""
    try:
        It = (r or {}).get('items') or []; ids = [int(x['id']) for x in It if x.get('id') is not None]
        if not ids: return r
        c = _ro(E)
        if c is None: return r
        A = {}
        with G.setdefault('rlock', threading.Lock()):
            for k in range(0, len(ids), 500):
                g = ids[k:k + 500]
                for fid, b in c.execute('SELECT file_id, substr(jpg, 1, 8192) FROM thumbs WHERE file_id IN (%s)' % ','.join('?' * len(g)), g).fetchall():
                    wh = jpeg_wh(bytes(b or b''))
                    if wh and wh[0] and wh[1]: A[fid] = round(wh[0] / wh[1], 3)
        for x in It:
            a = A.get(x.get('id'))
            if a: x['ar'] = max(0.2, min(5.0, a))
    except Exception: G['ro'] = None
    return r


# ------------------------------------------------------------------ V0.8.91 清掉留在背景的 AI 工人（以前同時開好幾個、熱更新換掉沒收好 → 一直留著吃記憶體）
def reap(E, force=False):
    """找出所有 vs_b2_worker.py／vs_ai_worker.py 的 Python，不是現在在用的就關掉。10 分鐘最多查一次（用 PowerShell 查，大約 1 秒）."""
    if os.name != 'nt' or (not force and time.time() - G.get('reap_t', 0) < 600): return 0
    G['reap_t'] = time.time(); keep = set()
    ps = "Get-CimInstance Win32_Process -Filter \"Name like 'python%'\" | Where-Object { $_.CommandLine -match 'vs_b2_worker\\.py|vs_ai_worker\\.py' } | ForEach-Object { \"$($_.ProcessId) $([int]($_.WorkingSetSize/1MB))\" }"
    try:                                                                         # V0.9.26 除了現在在用的，沒有別的 Python 開著：不用開 PowerShell 查
        import vs_quit, vs_ai; K = {getattr(getattr(w_, 'p', None), 'pid', 0) for w_ in (G.get('w'), vs_ai._G(E).get('w'))} - {0, None}; L_ = vs_quit.procs()
        if L_ is not None and not force and not any(n_.startswith('python') and p_ not in K and pp_ not in K and p_ != os.getpid() for p_, pp_, n_ in L_): G['mem'] = {'t': time.time(), 'ai_n': len(K), 'ai_mb': (G.get('mem') or {}).get('ai_mb') or 0, 'main_mb': main_mb()}; return 0
    except Exception: pass
    try:
        r = subprocess.run(['powershell', '-NoProfile', '-NonInteractive', '-Command', ps], capture_output=True, timeout=40, creationflags=NO_WINDOW, stdin=subprocess.DEVNULL)
        L = [x.split() for x in r.stdout.decode('utf-8', 'ignore').splitlines() if x.strip()]
    except Exception: return 0
    try:                                                                         # V0.8.96 列完才看「現在在用的是誰」（以前先記、再花 1～40 秒列，中間剛開的新工人會被當成沒人要的關掉）
        with _SLOCK:
            w = G.get('w')
            if w is not None and w.p is not None and w.p.poll() is None: keep.add(w.p.pid)
        import vs_ai; w1 = vs_ai._G(E).get('w')
        if w1 is not None and getattr(w1, 'p', None) is not None and w1.p.poll() is None: keep.add(w1.p.pid)
    except Exception: pass
    n = mb = 0; km = 0
    for it in L:
        try: pid = int(it[0]); m = int(it[1]) if len(it) > 1 else 0
        except ValueError: continue
        if pid in keep or pid == os.getpid(): km += m; continue
        try: subprocess.run(['taskkill', '/F', '/PID', str(pid)], capture_output=True, timeout=15, creationflags=NO_WINDOW, stdin=subprocess.DEVNULL); n += 1; mb += m
        except Exception: pass
    G['mem'] = {'t': time.time(), 'ai_n': len(keep), 'ai_mb': km, 'main_mb': main_mb()}
    if n:
        G['reaped'] = G.get('reaped', 0) + n
        try: E.log.w(f'🧹 關掉留在背景的 AI 工人 {n} 個（大約 {mb:,} MB）')
        except Exception: pass
    return n


class _PMC(ctypes.Structure):                                                   # 型別只建一次
    _fields_ = [('cb', ctypes.c_uint32), ('PageFaultCount', ctypes.c_uint32), ('PeakWorkingSetSize', ctypes.c_size_t), ('WorkingSetSize', ctypes.c_size_t),
                ('QuotaPeakPagedPoolUsage', ctypes.c_size_t), ('QuotaPagedPoolUsage', ctypes.c_size_t), ('QuotaPeakNonPagedPoolUsage', ctypes.c_size_t),
                ('QuotaNonPagedPoolUsage', ctypes.c_size_t), ('PagefileUsage', ctypes.c_size_t), ('PeakPagefileUsage', ctypes.c_size_t)]


def main_mb():
    """主程式自己用了多少記憶體（MB）."""
    if os.name != 'nt': return 0
    try:
        k = ctypes.WinDLL('kernel32'); k.GetCurrentProcess.restype = ctypes.c_void_p; f = k.K32GetProcessMemoryInfo; f.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_uint32]; f.restype = ctypes.c_int
        c = _PMC(); c.cb = ctypes.sizeof(_PMC); return int(c.WorkingSetSize / 2 ** 20) if f(k.GetCurrentProcess(), ctypes.addressof(c), c.cb) else 0
    except Exception: return 0
