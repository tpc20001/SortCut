"""🚛 穩定搬檔（V0.6.83，不准 import Qt；電腦版、手機共用）.

上面是「這一筆」：左邊要搬的檔案／資料夾（電腦版直接從檔案總管拖進來，只記路徑、不會先複製），右邊目標資料夾。
按「▶ 開始傳送」→ 這一筆排到下面的「傳送清單」，上面清空，可以再拉下一筆（正在傳的時候也可以一直加）。
排程：
- 用到同一顆硬碟的（來源或目標）一筆做完才做下一筆，不會好幾筆擠在同一顆硬碟上互卡；用不同硬碟的同時傳；
- 每一筆自己看硬碟有沒有塞住：每寫 32 MB 叫 Windows 真的寫進硬碟（fsync），量花多久；慢了就降速、順了慢慢加回去
  （檔案總管卡 100%、回應 10000 ms＝它先把東西全塞進記憶體快取，再一口氣灌硬碟）。
- 小檔很多：邊掃邊傳（不用先掃完）、目標資料夾一次讀完有哪些檔（不用每個檔問一次）、小檔一次讀寫完、不每個檔都 fsync；
  同一顆硬碟上的「搬移」直接改位置（不用複製，一瞬間）。
- 搬移＝先複製、確認大小一樣（大檔再抽查頭中尾）才刪來源；目標已有同名同大小的跳過（重來不用從頭）；同名不同大小另存「名字 (2)」。
- 「每顆硬碟」累計：待傳（還要從這顆讀走的）、待收（還要寫進這顆的）、忙碌 %、讀寫速度、已用 %、剩多少。
"""
import os, threading, time, collections, queue, shutil

CH = 4 * 1024 * 1024
SMALL = 8 * 1024 * 1024
SYNC_EVERY = 32 * 1024 * 1024
SAMPLE = 65536
SKIP_DIRS = {'$recycle.bin', 'system volume information'}
LIVE = ('run', 'pause', 'msg', 'done_b', 'done_n', 'skip', 'total_b', 'total_n', 'scan', 'cur', 'cur_sz', 'cur_b', 'lat', 'lim', 'note', 't0', 't1')


def _G(E):
    G = E.__dict__.get('_xferG')
    if G is None:
        G = E.__dict__['_xferG'] = {'lock': threading.RLock(), 'live': {}, 'boss': None, 'est': {}}
        Q = list(E.cfg.get('xferq') or []); ch = False
        for j in Q:                                                              # 重開：做到一半的變暫停
            if j.get('state') in ('run', 'wait'): j['state'] = 'pause'; j['msg'] = 'SortCut 重開過，按 ▶ 繼續'; ch = True
        if ch: E.cfg.set('xferq', Q)
        for j in Q:
            if j.get('state') != 'done': _estimate(E, j)
    return G


def _Q(E): return list(E.cfg.get('xferq') or [])


def _saveQ(E, Q): E.cfg.set('xferq', Q)


def _draft(E): return dict(E.cfg.get('xfer') or {'src': [], 'dst': '', 'mode': 'copy', 'cap': 0})


def setup(E, src=None, dst=None, mode=None, cap=None, add=None, rm=None):
    C = _draft(E); S = list(C.get('src') or [])
    if src is not None: S = [os.path.normpath(str(x)) for x in src if str(x).strip()]
    for x in (add or []):
        x = str(x).strip().strip('"')
        if not x: continue
        x = os.path.normpath(x)
        if x not in S: S.append(x)
    for x in (rm or []):
        if x in S: S.remove(x)
    C['src'] = S
    if dst is not None: C['dst'] = os.path.normpath(str(dst).strip().strip('"')) if str(dst).strip() else ''
    if mode in ('copy', 'move'): C['mode'] = mode
    if cap is not None:
        try: C['cap'] = max(0, min(5000, int(cap)))
        except Exception: pass
    E.cfg.set('xfer', C); return view(E)


def _disk(p):
    """哪一顆硬碟（Windows：『G:』；其他：裝置編號）."""
    if os.name == 'nt': return (os.path.splitdrive(os.path.abspath(p))[0] or p[:2]).upper()
    q = p
    while q and not os.path.exists(q): q = os.path.dirname(q)
    try: return str(os.stat(q or '/').st_dev)
    except Exception: return '?'


def _walk(top):
    """scandir 一層一層走（Windows 上大小跟著目錄一起來，不用每個檔再問一次）→ (路徑, 相對資料夾, 大小)."""
    st = [(top, '')]
    while st:
        d, rel = st.pop()
        try: it = sorted(os.scandir(d), key=lambda e: e.name.lower())
        except OSError: continue
        sub = []
        for e in it:
            try:
                if e.is_dir(follow_symlinks=False):
                    if e.name.lower() not in SKIP_DIRS: sub.append((e.path, os.path.join(rel, e.name) if rel else e.name))
                elif e.is_file(follow_symlinks=False) and not e.name.endswith('.sortcut_part'): yield e.path, rel, e.stat().st_size
            except OSError: pass
        st.extend(reversed(sub))


def _estimate(E, J):
    """排進來就先在背景算大小（「每顆硬碟待傳／待收」和整體百分比用）."""
    G = E.__dict__['_xferG']; jid = J['id']

    def go():
        n = b = 0; by = {}
        for s in J['src']:
            k = _disk(s)
            if os.path.isfile(s):
                try: z = os.path.getsize(s)
                except OSError: continue
                n += 1; b += z; by[k] = by.get(k, 0) + z; continue
            for _p, _r, z in _walk(s):
                n += 1; b += z; by[k] = by.get(k, 0) + z
                if n % 2000 == 0: G['est'][jid] = {'n': n, 'b': b, 'by': dict(by), 'scan': True}
        G['est'][jid] = {'n': n, 'b': b, 'by': by, 'scan': False}
    G['est'][jid] = {'n': 0, 'b': 0, 'by': {}, 'scan': True}
    threading.Thread(target=go, name=f'VsXferEst{jid}', daemon=True).start()


def enqueue(E):
    """▶ 開始傳送：上面這一筆排進清單，上面清空."""
    G = _G(E); C = _draft(E)
    if not C.get('src'): return {'ok': False, 'message': '左邊先加要搬的檔案或資料夾'}
    if not C.get('dst'): return {'ok': False, 'message': '右邊先選目標資料夾'}
    dn = os.path.normcase(os.path.normpath(C['dst']))
    for s in C['src']:
        sn = os.path.normcase(os.path.normpath(s)).rstrip('\\/')
        if dn == sn or dn.startswith(sn + os.sep): return {'ok': False, 'message': f'目標不能在要搬的資料夾裡面：{s}'}
        if not os.path.exists(s): return {'ok': False, 'message': f'找不到：{s}'}
    with G['lock']:
        Q = _Q(E); jid = max([j['id'] for j in Q] + [0]) + 1
        sd = sorted({_disk(s) for s in C['src']}); dd = _disk(C['dst'])
        J = {'id': jid, 'src': C['src'], 'dst': C['dst'], 'mode': C['mode'], 'cap': int(C.get('cap') or 0), 'sd': sd, 'dd': dd,
             'disks': sorted(set(sd) | {dd}), 'state': 'wait', 't': time.time(), 'msg': '排隊中'}
        Q.append(J); _saveQ(E, Q); C['src'] = []; E.cfg.set('xfer', C)
    _estimate(E, J)
    E.log.w(f"🚛 穩定搬檔：第 {jid} 筆排進去（{'搬移' if J['mode'] == 'move' else '複製'} {len(J['src'])} 項 → {J['dst']}；硬碟 {','.join(J['disks'])}）")
    _kick(E); return {'ok': True, 'message': f'第 {jid} 筆排進傳送清單'}


def ctl(E, jid, a):
    """一筆：pause／resume／stop／remove／up；clear_done 清掉做完的."""
    G = _G(E); jid = int(jid or 0)
    with G['lock']:
        Q = _Q(E)
        if a == 'clear_done':
            for j in Q:
                if j['state'] == 'done': G['live'].pop(j['id'], None); G['est'].pop(j['id'], None)
            _saveQ(E, [j for j in Q if j['state'] != 'done']); return {'ok': True, 'message': '清掉做完的'}
        J = next((j for j in Q if j['id'] == jid), None); L = G['live'].get(jid)
        if J is None: return {'ok': False, 'message': '找不到這一筆'}
        run = bool(L and L.get('run'))
        if a == 'pause':
            if run: L['pause'] = True
            elif J['state'] == 'wait': J['state'] = 'pause'; J['msg'] = '暫停'
            msg = '暫停'
        elif a == 'resume':
            if run: L['pause'] = False
            elif J['state'] in ('pause', 'stop', 'fail'): J['state'] = 'wait'; J['msg'] = '排隊中'
            msg = '繼續'
        elif a == 'stop':
            if run: L['stop'] = True; L['pause'] = False
            elif J['state'] in ('wait', 'pause'): J['state'] = 'stop'; J['msg'] = '停了'
            msg = '停止'
        elif a == 'remove':
            if run: return {'ok': False, 'message': '正在傳，先停止再拿掉'}
            Q = [j for j in Q if j['id'] != jid]; G['live'].pop(jid, None); G['est'].pop(jid, None); msg = '拿掉了'
        elif a == 'up':
            i = Q.index(J)
            if i: Q[i - 1], Q[i] = Q[i], Q[i - 1]
            msg = '往前排'
        else: return {'ok': False, 'message': '不認得'}
        _saveQ(E, Q)
    _kick(E); return {'ok': True, 'message': msg}


def _kick(E):
    G = _G(E)
    with G['lock']:
        if G['boss'] is None or not G['boss'].is_alive():
            G['boss'] = threading.Thread(target=_boss, args=(E,), name='VsXferBoss', daemon=True); G['boss'].start()


def _boss(E):
    """排程：照順序看，用到的硬碟都沒被前面的佔著就開始（同一顆硬碟一次一筆，不同硬碟同時）."""
    G = _G(E); idle = 0
    while idle < 30:
        try:
            with G['lock']:
                Q = _Q(E); busy = set(); started = False
                for j in Q:
                    if j['state'] == 'run': busy |= set(j.get('disks') or [])
                for j in Q:
                    if j['state'] != 'wait': continue
                    if busy & set(j.get('disks') or []): busy |= set(j.get('disks') or []); continue   # 前面排的先用：後面的不能插隊用同一顆
                    j['state'] = 'run'; j['msg'] = '開始'; busy |= set(j.get('disks') or []); started = True
                    L = G['live'][j['id']] = {'run': True, 'pause': False, 'stop': False, 'msg': '開始掃…', 'done_b': 0, 'done_n': 0, 'skip': 0, 'fail': [],
                                              'total_b': 0, 'total_n': 0, 'scan': True, 'cur': '', 'lat': 0, 'lim': 0, 't0': time.time(), 'hist': collections.deque(maxlen=80)}
                    threading.Thread(target=_run, args=(E, dict(j), L), name=f"VsXfer{j['id']}", daemon=True).start()
                if started: _saveQ(E, Q)
                anyrun = any(j['state'] in ('run', 'wait') for j in Q)
            idle = 0 if anyrun else idle + 1
        except Exception: E.log.err('🚛 排程')
        time.sleep(1.0)


def _set_state(E, jid, state, msg):
    G = _G(E)
    with G['lock']:
        Q = _Q(E)
        for j in Q:
            if j['id'] == jid: j['state'] = state; j['msg'] = msg; j['t_end'] = time.time()
        _saveQ(E, Q)
    _kick(E)


def _wait(L):
    while L['pause'] and not L['stop']: time.sleep(0.2)
    return not L['stop']


def _same(a, b, sz):
    try:
        with open(a, 'rb') as fa, open(b, 'rb') as fb:
            for pos in sorted({0, max(0, sz // 2 - SAMPLE // 2), max(0, sz - SAMPLE)}):
                fa.seek(pos); fb.seek(pos)
                if fa.read(SAMPLE) != fb.read(SAMPLE): return False
        return True
    except Exception: return False


class _Dst:
    """目標資料夾：每個資料夾只讀一次有哪些檔（大小），建過的資料夾記住 → 小檔很多也不用每個檔都去問硬碟."""

    def __init__(self): self.c = {}

    def ls(self, d):
        m = self.c.get(d)
        if m is None:
            m = {}
            try:
                for e in os.scandir(d):
                    try:
                        if e.is_file(follow_symlinks=False): m[os.path.normcase(e.name)] = e.stat().st_size
                    except OSError: pass
            except OSError: pass
            if len(self.c) > 4000: self.c.clear()
            self.c[d] = m
        return m

    def size(self, p): return self.ls(os.path.dirname(p)).get(os.path.normcase(os.path.basename(p)))

    def mk(self, d):
        if d not in self.c: os.makedirs(d, exist_ok=True); self.ls(d)

    def add(self, p, sz): self.ls(os.path.dirname(p))[os.path.normcase(os.path.basename(p))] = sz

    def free(self, p):
        if self.size(p) is None: return p
        b, e = os.path.splitext(p); k = 2
        while self.size(f'{b} ({k}){e}') is not None: k += 1
        return f'{b} ({k}){e}'


class _Pace:
    """自動調速：每 32 MB 量一次「真的寫進硬碟」花多久；超過 1.2 秒＝塞住 → 砍一半；低於 0.4 秒 → 加 15%（設了上限就不超過）."""

    def __init__(self, L, cap):
        self.L = L; self.cap = cap * 1e6 if cap else 0; self.lim = self.cap; self.t0 = time.time(); self.b = 0; self.since = 0

    def sync_took(self, dt):
        L = self.L; L['lat'] = round(dt * 1000)
        if dt > 1.2:
            cur = max(5e6, self.b / max(0.2, time.time() - self.t0))
            self.lim = max(5e6, min(self.lim or cur, cur) * 0.5); L['note'] = f'硬碟塞住了（寫進去花 {dt:.1f} 秒）→ 降速'
        elif dt < 0.4 and self.lim:
            self.lim *= 1.15
            if self.cap: self.lim = min(self.lim, self.cap)
            elif self.lim > 2e9: self.lim = 0
            if dt < 0.25: L['note'] = ''
        L['lim'] = round(self.lim / 1e6, 1) if self.lim else 0

    def wrote(self, n):
        self.b += n; self.since += n
        if not self.lim: return
        el = time.time() - self.t0; need = self.b / self.lim
        if need > el: time.sleep(min(2.0, need - el))
        if el > 5: self.t0 = time.time() - 1; self.b = self.lim

    def due(self): return self.since >= SYNC_EVERY

    def sync(self, fo):
        fo.flush(); t1 = time.time(); os.fsync(fo.fileno()); self.sync_took(time.time() - t1); self.since = 0


def _copy(src, dst, sz, L, pace):
    part = dst + '.sortcut_part'
    with open(src, 'rb') as fi, open(part, 'wb') as fo:
        if sz <= SMALL:                                                          # 小檔：一次讀寫完；累積到 32 MB 才 fsync 一次
            buf = fi.read(); fo.write(buf); n = len(buf); L['done_b'] += n; L['cur_b'] = n; pace.wrote(n)
            if pace.due(): pace.sync(fo)
        else:
            while True:
                if not _wait(L): raise InterruptedError
                t_ = time.time(); buf = fi.read(CH)
                if not buf: break
                if time.time() - t_ > 2: L['note'] = f'來源讀很慢（{time.time() - t_:.1f} 秒）'
                fo.write(buf); n = len(buf); L['done_b'] += n; L['cur_b'] = L.get('cur_b', 0) + n; pace.wrote(n)
                L['hist'].append((time.time(), L['done_b']))
                if pace.due(): pace.sync(fo)
            pace.sync(fo)
    st = os.stat(src)
    try: os.utime(part, (st.st_atime, st.st_mtime))
    except Exception: pass
    os.replace(part, dst)


def _run(E, J, L):
    jid = J['id']; mode = J['mode']; final = ('fail', '出錯'); D = _Dst(); dirs = set()
    same_disk = mode == 'move' and all(_disk(s) == _disk(J['dst']) for s in J['src'])
    try:
        pace = _Pace(L, int(J.get('cap') or 0)); Qf = queue.Queue(maxsize=20000); todo = []
        for s in J['src']:                                                       # 同一顆硬碟上搬移整個資料夾：直接改位置
            t = os.path.join(J['dst'], os.path.basename(s.rstrip('\\/')) or s[:1])
            if same_disk and not os.path.exists(t):
                try:
                    os.makedirs(J['dst'], exist_ok=True); es = _G(E)['est'].get(jid) or {}
                    os.rename(s, t); L['done_n'] += 1; L['msg'] = f'同一顆硬碟：直接改位置 {os.path.basename(t)}'
                    if not es.get('scan') and len(J['src']) == 1: L['done_b'] = L['total_b'] = es.get('b') or 0
                    continue
                except OSError: pass
            todo.append(s)

        def scan():
            try:
                for s in todo:
                    if L['stop']: break
                    if os.path.isfile(s):
                        try: z = os.path.getsize(s)
                        except OSError: continue
                        L['total_n'] += 1; L['total_b'] += z; Qf.put((s, os.path.join(J['dst'], os.path.basename(s)), z)); continue
                    base = os.path.basename(s.rstrip('\\/')) or s[:1]
                    for p, rel, z in _walk(s):
                        if L['stop']: break
                        L['total_n'] += 1; L['total_b'] += z; Qf.put((p, os.path.join(J['dst'], base, rel, os.path.basename(p)), z))
            finally: L['scan'] = False; Qf.put(None)
        th = threading.Thread(target=scan, name=f'VsXferScan{jid}', daemon=True); th.start()
        last_h = 0; L['msg'] = '傳送中'
        while True:
            it = Qf.get()
            if it is None: break
            if not _wait(L): break
            src, dst, sz = it; L['cur'] = src; L['cur_sz'] = sz; L['cur_b'] = 0
            now = time.time()
            if now - last_h > 0.5: L['hist'].append((now, L['done_b'])); last_h = now
            try:
                D.mk(os.path.dirname(dst)); have = D.size(dst)
                if same_disk and have is None:
                    os.rename(src, dst); D.add(dst, sz); L['done_n'] += 1; L['done_b'] += sz; dirs.add(os.path.dirname(src)); continue
                if have == sz:
                    if mode == 'move':
                        if sz <= SMALL or _same(src, dst, sz): os.remove(src); dirs.add(os.path.dirname(src)); L['skip'] += 1; L['done_b'] += sz; continue
                        dst = D.free(dst)
                    else: L['skip'] += 1; L['done_b'] += sz; continue
                elif have is not None: dst = D.free(dst)
                _copy(src, dst, sz, L, pace); D.add(dst, sz); L['done_n'] += 1
                if mode == 'move':
                    if os.path.getsize(dst) == sz and (sz <= SMALL or _same(src, dst, sz)): os.remove(src); dirs.add(os.path.dirname(src))
                    else: L['fail'].append([src, '複製完對不上，來源留著'])
            except InterruptedError:
                try: os.remove(dst + '.sortcut_part')
                except Exception: pass
                break
            except Exception as ex:
                L['fail'].append([src, str(ex)[:200]]); E.log.w(f'🚛 搬不了 {src}：{ex}')
                try: os.remove(dst + '.sortcut_part')
                except Exception: pass
        stopped = L['stop']; L['stop'] = True                                    # 讓掃描也停
        while True:                                                              # 把掃描卡住的 put 放掉
            try: Qf.get_nowait()
            except queue.Empty:
                if not th.is_alive(): break
                time.sleep(0.05)
        if mode == 'move':
            tops = [os.path.normcase(os.path.normpath(x)) for x in todo if os.path.isdir(x)]
            for d in sorted(dirs, key=len, reverse=True):
                p = d
                while any(os.path.normcase(p) == t or os.path.normcase(p).startswith(t + os.sep) for t in tops):
                    try: os.rmdir(p)
                    except OSError: break
                    if os.path.normcase(p) in tops: break
                    p = os.path.dirname(p)
        el = time.time() - L['t0']
        msg = (('⏹ 停了：' if stopped else '✅ 好了：') + f"{L['done_n']:,} 個檔、{L['done_b'] / 1e9:.2f} GB、{el / 60:.1f} 分鐘"
               + (f"、平均 {L['done_b'] / max(1, el) / 1e6:.0f} MB/s" if el > 1 else '') + (f"；跳過 {L['skip']:,}（目標已經有）" if L['skip'] else '') + (f"；失敗 {len(L['fail'])}" if L['fail'] else ''))
        final = ('stop' if stopped else 'fail' if L['fail'] else 'done', msg); E.log.w(f'🚛 第 {jid} 筆：' + msg)
    except Exception as ex:
        final = ('fail', f'出錯：{ex}'); E.log.err('🚛 穩定搬檔')
    finally:
        L['stop'] = True; L['run'] = False; L['pause'] = False; L['cur'] = ''; L['msg'] = final[1]; L['t1'] = time.time(); L['scan'] = False
        _set_state(E, jid, *final)


def _sample():
    """Windows 計數器（SortCut 本來就每 2 秒在量）：{'G:': 忙碌%}、{'G:': (讀, 寫 B/s)}."""
    try:
        import vs_yield
        y = vs_yield.get(); s = (y.sample or {}) if y is not None else {}
        return s.get('disk') or {}, s.get('disk_rw') or {}
    except Exception: return {}, {}


def view(E):
    G = _G(E); C = _draft(E); now = time.time()
    out = {'ok': True, 'draft': {'src': C.get('src', []), 'dst': C.get('dst', ''), 'mode': C.get('mode', 'copy'), 'cap': C.get('cap', 0)}, 'jobs': [], 'disks': []}
    Q = _Q(E); DK = {}; path = {}
    nd = lambda X: DK.setdefault(X, {'X': X, 'send': 0, 'recv': 0, 'n_job': 0, 'run': 0, 'r_rate': 0.0, 'w_rate': 0.0})
    for j in Q:
        L = G['live'].get(j['id']) or {}; v = dict(j); es = G['est'].get(j['id']) or {}
        for k in LIVE:
            if k in L: v[k] = L[k]
        if j['state'] == 'run' and L.get('msg') and L.get('run'): v['msg'] = L['msg']
        v['fail'] = (L.get('fail') or [])[-30:]; v['nfail'] = len(L.get('fail') or [])
        tb = max(L.get('total_b') or 0, es.get('b') or 0); tn = max(L.get('total_n') or 0, es.get('n') or 0)
        v['total_b'] = tb; v['total_n'] = tn; v['est_scan'] = bool(es.get('scan')) and bool(L.get('scan', True))
        done = L.get('done_b') or 0
        if j['state'] == 'done': done = max(done, tb)
        v['done_b'] = done; v['pct'] = round(min(100.0, done * 100.0 / tb), 1) if tb else (100.0 if j['state'] == 'done' else 0.0)
        run = j['state'] == 'run' and L.get('run') and not L.get('pause')
        if run:
            H = [h for h in list(L.get('hist') or []) if now - h[0] < 20] + [(now, done)]
            if len(H) > 1 and H[-1][0] - H[0][0] > 1:
                r = (H[-1][1] - H[0][1]) / (H[-1][0] - H[0][0]); v['rate'] = round(r / 1e6, 1)
                v['eta'] = round((tb - done) / r) if r > 1e5 and not v['est_scan'] else None
        if L.get('t0'): v['el'] = round((L.get('t1') or now) - L['t0'])
        if j['state'] == 'run' and L.get('pause'): v['state'] = 'pause'
        if j['state'] == 'wait':
            ahead = set()
            for k in Q:
                if k['id'] == j['id']: break
                if k['state'] in ('run', 'wait'): ahead |= set(k.get('disks') or [])
            hit = ahead & set(j.get('disks') or [])
            v['msg'] = f"等 {','.join(sorted(hit))} 那顆硬碟（前面那筆做完就開始）" if hit else '排隊中'
        out['jobs'].append(v)
        sd = j.get('sd') or sorted({_disk(s) for s in j['src']}); dd = j.get('dd') or _disk(j['dst'])
        for s in j['src']: path.setdefault(_disk(s), s)
        path.setdefault(dd, j['dst'])
        if j['state'] == 'done': continue                                        # 每顆硬碟累計：待傳／待收
        left = max(0, tb - done); frac = left / tb if tb else 1.0; by = es.get('by') or {}
        for X in sd:
            R = nd(X); R['send'] += round(by.get(X, 0) * frac) if by else left // max(1, len(sd)); R['n_job'] += 1
            if run: R['run'] += 1; R['r_rate'] += v.get('rate') or 0
        R = nd(dd)
        if not (j['mode'] == 'move' and set(sd) == {dd}): R['recv'] += left
        if dd not in sd:
            R['n_job'] += 1
            if run: R['run'] += 1
        if run: R['w_rate'] += v.get('rate') or 0
    bz, rw = _sample()
    for X, R in sorted(DK.items()):
        R['busy'] = round(float(bz[X])) if X in bz else None
        if X in rw: R['rd'] = round(rw[X][0] / 1e6, 1); R['wr'] = round(rw[X][1] / 1e6, 1)
        p = path.get(X, '')
        while p and not os.path.exists(p): p = os.path.dirname(p)
        try: u = shutil.disk_usage(p); R['free'] = u.free; R['size'] = u.total; R['used_pct'] = round(100.0 * (u.total - u.free) / max(1, u.total))
        except Exception: pass
        R['name'] = X if len(X) <= 3 else (os.path.dirname(path.get(X, '')) or X)
        R['short'] = R.get('free') is not None and R['recv'] > R['free']
        out['disks'].append(R)
    return out
