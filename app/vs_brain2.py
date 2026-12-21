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
        if not py: self.err = '還沒安裝 AI 元件（在 AI 大腦 1.0 先裝一次）'; return False
        d = ddir(E); self._kill_old(d)
        src = Path(__file__).with_name('vs_b2_worker.py')
        cmd = [py, '-I', str(src), '--data', str(d)] + self.extra + (['--cpu'] if getattr(E, 'cfg', None) and E.cfg.get('ai_cpu') else [])
        env = dict(os.environ, PYTHONIOENCODING='utf-8', PYTHONUTF8='1'); env.pop('PYTHONPATH', None); env.pop('PYTHONHOME', None)
        env['VS_APPDIR'] = str(Path(__file__).parent)
        env['VS_PPID'] = str(os.getpid())                                     # V0.8.91 工人看到主程式不在了會自己關                           # 工人要 import vs_ai_worker（借模型）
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
        busy = any((G['ev'].get(x) or {}).get('run') for x in ('scan', 'photos', 'videos'))   # V0.8.89 以前看「整個工作」在不在跑 → 一直在跑就永遠換不到新的工人（熱更新的修正用不到）；改成只看工人手上有沒有在做
        if w and w.alive() and G.get('mt') and G['mt'] != mt and not busy:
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


# ------------------------------------------------------------------ 第 6 步：工作（掃描 → 照片 → 影片），存在 cfg b2_job，關掉再開會接著做
DOG = 600                                                                        # 10 分鐘沒進度 → 重開工人、跳過那支


def job_get(E): return dict(E.cfg.get('b2_job') or {})


def job_start(E, only=None, model=None):
    j = {'on': True, 'only': only or '', 'model': model or '', 't': time.time(), 'phase': 'scan'}
    E.cfg.set('b2_job', j); G['stop'] = False
    t = G.get('jt')
    if t and t.is_alive():                                                       # V0.8.88 正在做的時候又按建索引（例如剛加了 F 槽）：停下手上這段，從「看有哪些檔案」重新開始（做好的不會重做）
        G['rejob'] = True; _jev(run=True, phase='scan', msg='有新加的資料夾：先停下手上這支，重新看有哪些檔案…')
        return {'ok': True, 'job': j, 'message': '好，重新看有哪些檔案（做好的不會重做）'}
    boot(E); return {'ok': True, 'job': j}


def job_stop(E):
    j = job_get(E); j['on'] = False; E.cfg.set('b2_job', j); G['stop'] = True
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


def boot(E):
    """開程式／每幾分鐘叫一次：job 沒做完、也沒有人在跑 → 接著做（不會重複開）."""
    try: threading.Thread(target=reap, args=(E,), daemon=True).start()       # V0.8.91 順便清掉留在背景的舊工人
    except Exception: pass
    if not job_get(E).get('on'): return False
    t = G.get('jt')
    if t and t.is_alive(): return False
    G['stop'] = False; G['jt'] = threading.Thread(target=_job_run, args=(E,), name='B2Job', daemon=True); G['jt'].start(); return True


def _jev(**kw):
    o = dict(G['ev'].get('job') or {}); o.update(kw, ev='job', _t=time.time()); G['ev']['job'] = o; return o


def _wait(E, ev, t0):
    """等某一段做完（事件 run=False 而且是這次開始之後的）；看門狗：10 分鐘沒任何進度 → 回 'dog'."""
    while True:
        if G.get('stop'): return 'stop'
        if G.get('rejob'): return 'rejob'
        o = G['ev'].get(ev) or {}; b = G['ev'].get('beat') or {}
        if o.get('_t', 0) >= t0 and not o.get('run'): return 'done'
        w = G.get('w')
        if not (w and w.alive()): return 'dead'
        last = max(o.get('_t', 0), b.get('_t', 0), t0)
        _yield(E)
        if G.get('paused') or G.get('yld'): G['ev']['beat'] = {'_t': time.time()}  # 讓路中不算卡住
        elif time.time() - last > DOG: return 'dog'
        o_ = dict(o); _jev(run=True, phase=ev, msg=o_.get('msg', ''), cur=o_.get('cur', ''), done=o_.get('done', 0), left=o_.get('left', 0), per_hour=o_.get('per_hour', 0), x=o_.get('x', 0), eta=o_.get('eta', 0), rem_sec=o_.get('rem_sec', 0), done_sec=o_.get('done_sec', 0), est_n=o_.get('est_n', 0))
        time.sleep(1)


def _yield(E):
    """V0.8.75 跟 💃 跳舞精華輪流用顯示卡（規則跟 1.0 一樣，看 vs_dance.brain_should_pause）；只在做照片／影片時讓."""
    why = ''
    try:
        if (G['ev'].get('job') or {}).get('phase') in ('photos', 'videos'):
            import vs_dance; why = vs_dance.brain_should_pause() or ''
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


def _job_run(E):
    fails = 0
    try:
        while not G.get('stop'):
            j = job_get(E)
            if not j.get('on'): break
            ph = j.get('phase') or 'scan'
            if ph == 'done': break
            t_ = time.time()                                                     # V0.8.89 上一段還在收尾（例如剛按停）：等它停好再開下一段，也讓熱更新後能換新的工人
            while time.time() - t_ < 60 and any((G['ev'].get(x) or {}).get('run') for x in ('scan', 'photos', 'videos')) and G.get('w') and G['w'].alive(): time.sleep(0.5)
            _jev(run=True, phase=ph, msg={'scan': '看有哪些檔案', 'photos': '做照片', 'videos': '做影片'}.get(ph, ph))
            t0 = time.time()
            if ph == 'scan': r = scan(E, j.get('only') or None)
            elif ph == 'photos': r = photos(E, j.get('model') or None, j.get('only') or None)
            else: r = videos(E, j.get('model') or None, j.get('only') or None)
            G['yld'] = None                                                      # 新的一段：讓路狀態重新送一次
            if G.get('paused'): worker(E).call('pause', timeout=10, why=G['paused'])
            if not r.get('ok'):
                if 'already' in str(r) or '已經在' in str(r.get('message', '')): pass        # 已經在跑：等它
                else:
                    fails += 1; _jev(run=True, msg=f"{r.get('message')}（等一下再試）")
                    if fails >= 3: _jev(run=False, msg=f"停了：{r.get('message')}"); return
                    time.sleep(30); continue
            k = _wait(E, ph, t0)
            if k == 'stop': break
            if k == 'rejob':                                                     # V0.8.88 重新從掃描開始（新的資料夾才會被看到）
                G['rejob'] = False; w = G.get('w')
                if w and w.alive():
                    for op in ('scan_stop', 'photos_stop', 'videos_stop'): w.call(op, timeout=10)
                    t_ = time.time()
                    while time.time() - t_ < 120 and any((G['ev'].get(x) or {}).get('run') for x in ('scan', 'photos', 'videos')): time.sleep(0.5)
                j = job_get(E); j['phase'] = 'scan'; E.cfg.set('b2_job', j); continue
            if k in ('dog', 'dead'):
                cur = (G['ev'].get(ph) or {}).get('cur', '') if ph != 'scan' else ''
                _jev(run=True, msg=('10 分鐘沒有進度' if k == 'dog' else 'AI 工人關掉了') + '：重開' + (f'，跳過 {os.path.basename(cur)}' if cur and k == 'dog' else ''))
                _restart(E, '卡住超過 10 分鐘' if k == 'dog' else 'AI 工人在做這支時關掉', cur, soft=(k != 'dog')); continue
            fails = 0
            j = job_get(E)
            if not j.get('on'): break
            j['phase'] = {'scan': 'photos', 'photos': 'videos'}.get(ph, 'done'); E.cfg.set('b2_job', j)
        j = job_get(E)
        if j.get('phase') == 'done': j['on'] = False; E.cfg.set('b2_job', j); _jev(run=False, phase='done', msg='全部做完了')
        else: _jev(run=False, msg='停了')
    except Exception as ex:
        _jev(run=False, msg=f'工作出錯：{type(ex).__name__}: {ex}'[:200])


# ------------------------------------------------------------------ 第 7 步：搜尋
def search(E, q, kind='', folder=None, lim=200, model=None):
    m = model or job_get(E).get('model') or model_name(E)
    if not m: return {'ok': False, 'message': '還沒有可用的模型'}
    import vs_ai
    return worker(E).call('search', timeout=180, q=str(q), kind=kind if kind in ('p', 'v') else '', roots=[folder] if folder else [], lim=int(lim), mdata=str(vs_ai.adir(E)), model=m)


# ------------------------------------------------------------------ 第 8 步：列表、子資料夾
def listing(E, folder='', kind='', off=0, lim=100, direct=False, sort='new'):
    return worker(E).call('list', timeout=60, folder=str(folder or ''), kind=kind, off=int(off), lim=int(lim), direct=bool(direct), sort=sort)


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


def status(E):
    st = state(E); st['job'] = job_get(E); st['roots'] = roots(E); st['model'] = job_get(E).get('model') or model_name(E)
    w = G.get('w')
    if w and w.alive():                                                          # 工人開著：拿最新的數字（很快；開程式後還沒開工人就用上次的）
        i = w.call('info', timeout=5)
        if i.get('ok'): w.info = i; st['info'] = i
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


def pthumb(E, p):
    """任一個影片／圖片的小縮圖（ffmpeg 切一張，存在 ai2/pth，下次直接給）；最多同時 2 個，不搶程式."""
    import hashlib
    pe, ve, _ = exts(); x = os.path.splitext(p)[1].lower()
    if x not in pe and x not in ve: return None
    try: st = os.stat(p)
    except OSError: return None
    d = ddir(E) / 'pth'; d.mkdir(parents=True, exist_ok=True)
    f = d / (hashlib.sha1(f'{os.path.normcase(p)}|{st.st_size}|{int(st.st_mtime)}'.encode('utf-8', 'replace')).hexdigest()[:20] + '.jpg')
    if f.is_file(): return f.read_bytes()
    sem = G.setdefault('pth_sem', threading.Semaphore(2)); ff, fp_ = ffs(E)
    with sem:
        if f.is_file(): return f.read_bytes()
        cmd = [ff, '-hide_banner', '-loglevel', 'error', '-nostdin']
        if x in ve: cmd += ['-ss', '3']
        cmd += ['-i', p, '-frames:v', '1', '-vf', "scale='min(320,iw)':-2", '-f', 'image2', '-c:v', 'mjpeg', '-q:v', '5', '-']
        try:
            r = subprocess.run(cmd, capture_output=True, timeout=30, creationflags=NO_WINDOW | LOWPRI, stdin=subprocess.DEVNULL); b = r.stdout
            if x in ve and b[:2] != b'\xff\xd8':                                 # 很短的片（不到 3 秒）：從頭切
                cmd2 = [c for c in cmd if c not in ('-ss', '3')]; b = subprocess.run(cmd2, capture_output=True, timeout=30, creationflags=NO_WINDOW | LOWPRI, stdin=subprocess.DEVNULL).stdout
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
    try:
        w = G.get('w')
        if w and w.alive(): keep.add(w.p.pid)
        import vs_ai; w1 = vs_ai._G(E).get('w')
        if w1 is not None and getattr(w1, 'p', None) is not None and w1.p.poll() is None: keep.add(w1.p.pid)
    except Exception: pass
    ps = "Get-CimInstance Win32_Process -Filter \"Name like 'python%'\" | Where-Object { $_.CommandLine -match 'vs_b2_worker\\.py|vs_ai_worker\\.py' } | ForEach-Object { \"$($_.ProcessId) $([int]($_.WorkingSetSize/1MB))\" }"
    try:
        r = subprocess.run(['powershell', '-NoProfile', '-NonInteractive', '-Command', ps], capture_output=True, timeout=40, creationflags=NO_WINDOW, stdin=subprocess.DEVNULL)
        L = [x.split() for x in r.stdout.decode('utf-8', 'ignore').splitlines() if x.strip()]
    except Exception: return 0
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


def main_mb():
    """主程式自己用了多少記憶體（MB）."""
    if os.name != 'nt': return 0
    try:
        import ctypes
        from ctypes import wintypes

        class PMC(ctypes.Structure):
            _fields_ = [('cb', wintypes.DWORD), ('PageFaultCount', wintypes.DWORD), ('PeakWorkingSetSize', ctypes.c_size_t), ('WorkingSetSize', ctypes.c_size_t),
                        ('QuotaPeakPagedPoolUsage', ctypes.c_size_t), ('QuotaPagedPoolUsage', ctypes.c_size_t), ('QuotaPeakNonPagedPoolUsage', ctypes.c_size_t),
                        ('QuotaNonPagedPoolUsage', ctypes.c_size_t), ('PagefileUsage', ctypes.c_size_t), ('PeakPagefileUsage', ctypes.c_size_t)]
        c = PMC(); c.cb = ctypes.sizeof(PMC)
        ctypes.windll.psapi.GetProcessMemoryInfo(ctypes.windll.kernel32.GetCurrentProcess(), ctypes.byref(c), c.cb)
        return int(c.WorkingSetSize / 2 ** 20)
    except Exception: return 0
