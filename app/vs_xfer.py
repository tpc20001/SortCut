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
import os, sys, threading, time, collections, queue, shutil
import vs_gentle

CH = 4 * 1024 * 1024
SMALL = 8 * 1024 * 1024
SYNC_EVERY = 32 * 1024 * 1024
SAMPLE = 65536
SKIP_DIRS = {'$recycle.bin', 'system volume information', 'tiklive 工作暫存', 'tiklive 舊帳號暫存'}      # V0.9.23 TikLive 的暫存：不搬、也不算「目標已經有」（它看完會自己刪）
LIVE = ('resumed', 'run', 'pause', 'msg', 'done_b', 'done_n', 'skip', 'total_b', 'total_n', 'scan', 'cur', 'cur_sz', 'cur_b', 'lat', 'lim', 'note', 't0', 't1')


AFT = 600                                                                        # 重開後先等 10 分鐘（剛開機硬碟最忙）


def _G(E):
    """記憶體裡的狀態（每一筆的進度、排程執行緒）。熱更新：從舊引擎接手同一份，正在傳的不停、不變暫停."""
    G = E.__dict__.get('_xferG')
    if G is not None: return G
    P = getattr(E, 'prev', None); G = P.__dict__.get('_xferG') if P is not None else None
    if G is not None:                                                            # V0.6.84 熱更新：接手，傳送不斷
        if 'E' not in G:                                                         # 從 V0.6.83 接手：舊的排程繼續管它原本那幾筆，新的排程只管之後排的
            G['legacy_max'] = max([j['id'] for j in (E.cfg.get('xferq') or [])] + [0]); G['boss'] = None
        G.setdefault('est', {}); G.setdefault('dr', {}); G['E'] = E; E.__dict__['_xferG'] = G; _adopt(E, G); return G
    G = E.__dict__['_xferG'] = {'lock': threading.RLock(), 'live': {}, 'boss': None, 'est': {}, 'dr': {}, 'E': E}
    Q = list(E.cfg.get('xferq') or []); ch = False
    for j in Q:                                                                  # 真的重開：做到一半的變暫停
        if j.get('state') == 'run' and j.pop('up', None): j['state'] = 'pause'; j['msg'] = '暫停'; ch = True      # 關掉之前就是你按的暫停：照樣停著
        elif j.get('state') in ('run', 'wait'): j['state'] = 'wait'; j['aft'] = time.time() + AFT; j['msg'] = f'SortCut 剛重開：{AFT // 60} 分鐘後自己接著傳（按 ▶ 馬上接）'; ch = True      # V0.9.21 關機、睡醒、重開都自己接回去
    if ch: E.cfg.set('xferq', Q)
    for j in Q:
        if j.get('state') != 'done': _estimate(E, j)
    if any(j.get('aft') and j['state'] == 'wait' for j in Q): threading.Timer(2, lambda: _kick(E)).start()
    if any(w.get('on') for w in (E.cfg.get('xfer_watch') or [])): threading.Timer(5, lambda: _watch_kick(E)).start()   # V0.7.11 重開後接著監看
    return G


def _adopt(E, G):
    """V0.9.17 熱更新：正在傳的那幾筆不停、不重來（還是原本的執行緒在做），只把它每一小段會叫的「等一下、比對、調速」換成新版的 → 馬上聽新的限速."""
    try:
        T = {t.ident for t in threading.enumerate() if t.name.startswith('VsXfer') and t.name[6:].isdigit()}
        for i, f in list(sys._current_frames().items()):
            while i in T and f is not None:
                if f.f_code.co_name == '_run' and '_Pace' in f.f_globals and f.f_globals is not globals():
                    for k in ('_full', '_wait', '_yield'):
                        if k in f.f_globals: f.f_globals[k] = globals()[k]
                    break
                f = f.f_back
        for j in list(E.cfg.get('xferq') or []):
            L = G['live'].get(j.get('id'))
            if L is not None and L.get('run'): L.setdefault('cap_live', int(j.get('cap') or 0))
    except Exception: E.log.err('🚛 接手正在傳的')


def _disp():
    """🚦 效能調度給搬檔的：(被叫停的原因, 最快幾 MB/s；0＝沒限)."""
    now = time.time()
    if now - _DP[0] > 1:
        _DP[0] = now
        try: import vs_sched as C; _DP[1] = (C.bgw('xfer', True), C.limit('xfer'))
        except Exception: _DP[1] = ('', 0)
    return _DP[1]


_DP = [0.0, ('', 0)]


def _cap(L):
    """現在最快幾 MB/s（拉桿和效能調度取小的；0＝自動）."""
    return min([x for x in (int(L.get('cap_live') or 0), _disp()[1]) if x] or [0])


def _breath(L, n, dt):
    """讀了 n 位元組、花了 dt 秒 → 歇一下，硬碟不要一直 100%（不然整台電腦、SortCut 的畫面都會跟著卡）."""
    c = _cap(L); z = max(dt * 0.15, n / (c * 1e6) - dt) if c else dt * (0.5 if dt < 0.3 else 1.0)
    z += L.pop('_owe', 0)
    if z < 0.02: L['_owe'] = z; return                                           # 小檔：欠著，湊到 20 毫秒再一起歇（Windows 睡不了那麼短）
    e = time.time() + min(z, 5.0)
    while not L['stop'] and time.time() < e: time.sleep(min(0.2, max(0.001, e - time.time())))


def _rest(L, z):
    z += L.pop('_ow2', 0)
    if z < 0.02: L['_ow2'] = z
    else: time.sleep(min(z, 3.0))


def _CE(E):
    """寫設定用最新的引擎（熱更新後舊執行緒也寫到新的那份）."""
    G = E.__dict__.get('_xferG') or _G(E); return G.get('E') or E


def _reconcile(E, Q):
    """舊版的執行緒做完了、卻寫到舊引擎的設定（熱更新前的版本）：照它留下的結果補上."""
    G = _G(E); ch = False
    for j in Q:
        L = G['live'].get(j['id'])
        if j['state'] in ('wait', 'pause') and L is not None and L.get('run'): j['state'] = 'run'; ch = True
        elif j['state'] == 'run' and L is not None and not L.get('run') and L.get('t1'):
            m = str(L.get('msg') or ''); j['state'] = 'done' if m.startswith('✅') else 'stop' if m.startswith('⏹') else 'fail'; j['msg'] = m; ch = True
    return ch


def _Q(E): return list(_CE(E).cfg.get('xferq') or [])


def _saveQ(E, Q): _CE(E).cfg.set('xferq', Q)


def _draft(E): return dict(_CE(E).cfg.get('xfer') or {'src': [], 'dst': '', 'mode': 'copy', 'cap': 0})


def setup(E, src=None, dst=None, mode=None, cap=None, add=None, rm=None, junk=None, verify=None, conflict=None, ret=True):
    C = _draft(E); S = list(C.get('src') or [])
    if src is not None: S = [os.path.normpath(str(x)) for x in src if str(x).strip()]
    for x in (add or []):
        x = str(x).strip().strip('"')
        if not x: continue
        x = os.path.normpath(x); xn = _nc(x).rstrip(os.sep)
        if any(xn == _nc(y).rstrip(os.sep) or xn.startswith(_nc(y).rstrip(os.sep) + os.sep) for y in S): continue   # 已經包含在裡面了
        S = [y for y in S if not _nc(y).startswith(xn + os.sep)] + [x]                                                     # 新加的包含舊的：舊的拿掉
    for x in (rm or []):
        if x in S: S.remove(x)
    C['src'] = S
    G = _G(E); D = G.setdefault('dr', {})
    for x in S: _dscan(E, x)
    for x in [x for x in D if x not in S]: D.pop(x, None)
    if C.get('ex'): C['ex'] = {k: v for k, v in C['ex'].items() if k in S}
    if dst is not None: C['dst'] = os.path.normpath(str(dst).strip().strip('"')) if str(dst).strip() else ''
    if mode in ('copy', 'move', 'clear'): C['mode'] = 'copy' if mode == 'copy' else 'move'; C['clear'] = mode == 'clear'      # V0.9.16 clear＝🧹 清空來源：目標已經有一樣的就刪來源、沒有的才搬
    if junk is not None: C['junk'] = bool(junk)                                  # V0.7.02 跳過系統雜檔（預設關）
    if verify is not None: C['verify'] = bool(verify)                            # V0.7.05 複製完再抽查一次（預設關）
    if conflict in ('rename', 'newer'): C['conflict'] = conflict                 # V0.7.12 同名不同大小：另存 (2)（預設）／比較新的蓋過去
    if cap is not None:
        try:
            C['cap'] = max(0, min(5000, int(cap)))
            for L in list(G['live'].values()):                                   # V0.9.17 正在傳的也馬上照新的速度
                if L.get('run'): L['cap_live'] = C['cap']
        except Exception: pass
    _CE(E).cfg.set('xfer', C); return view(E) if ret else None


def routes(E): return list(_CE(E).cfg.get('xfer_routes') or [])


def route(E, a, name='', i=-1):
    """V0.7.03 ⭐ 常用路線：save＝把上面這一筆（要搬的、目標、方式）存起來；load＝放回上面；go＝放回上面直接排；del."""
    R = routes(E); C = _draft(E)
    if a == 'save':
        if not C.get('src') or not C.get('dst'): return {'ok': False, 'message': '上面要先有要搬的和目標'}
        nm = str(name or '').strip() or (os.path.basename(C['src'][0].rstrip('\\/')) + ' → ' + (os.path.basename(C['dst'].rstrip('\\/')) or C['dst']))
        R = [r for r in R if r.get('name') != nm][:19]; R.insert(0, {'name': nm, 'src': C['src'], 'dst': C['dst'], 'mode': 'clear' if C.get('clear') and C.get('mode') == 'move' else C.get('mode', 'copy'), 'junk': bool(C.get('junk'))})
        _CE(E).cfg.set('xfer_routes', R); return {'ok': True, 'message': f'⭐ 存好「{nm}」'}
    try: r = R[int(i)]
    except Exception: return {'ok': False, 'message': '找不到這條'}
    if a == 'del': R.pop(int(i)); _CE(E).cfg.set('xfer_routes', R); return {'ok': True, 'message': f'刪掉「{r["name"]}」'}
    if a in ('load', 'go'):
        miss = [x for x in r['src'] if not os.path.exists(x)]
        setup(E, src=[x for x in r['src'] if os.path.exists(x)], dst=r['dst'], mode=r.get('mode'), junk=r.get('junk'))
        if a == 'go':
            if miss and len(miss) == len(r['src']): return {'ok': False, 'message': '要搬的都找不到了（硬碟沒接？）'}
            if r.get('mode') == 'clear': return {'ok': True, 'message': '🧹 清空來源會刪檔：已經放回上面，看過再按「開始傳送」'}
            return enqueue(E)
        return {'ok': True, 'message': f'放回上面：{r["name"]}' + (f'（{len(miss)} 項找不到，先拿掉）' if miss else '')}
    return {'ok': False, 'message': '不認得'}


def _disk(p):
    """哪一顆硬碟（Windows：『G:』；其他：裝置編號）."""
    if os.name == 'nt': return (os.path.splitdrive(os.path.abspath(p))[0] or p[:2]).upper()
    q = p
    while q and not os.path.exists(q): q = os.path.dirname(q)
    try: return str(os.stat(q or '/').st_dev)
    except Exception: return '?'


def _nc(r): return os.path.normcase(os.path.normpath(r)) if r else ''


def _exd(rel, ex):
    """rel（相對路徑）自己或上層資料夾有沒有被取消勾選."""
    if not ex or not rel: return False
    r = _nc(rel)
    while r:
        if r in ex: return True
        r = os.path.dirname(r)
    return False


JUNK_N = {'thumbs.db', 'desktop.ini', '.ds_store', 'ehthumbs.db', 'ehthumbs_vista.db'}


def _junk(n):
    """V0.7.02 系統雜檔：Thumbs.db、desktop.ini、.DS_Store、~$ 開頭（Office 暫存）、.tmp."""
    n = n.lower(); return n in JUNK_N or n.startswith('~$') or n.endswith('.tmp') or n.startswith('._')


def _walk(top, ex=None, junk=False):
    """scandir 一層一層走（Windows 上大小跟著目錄一起來，不用每個檔再問一次）→ (路徑, 相對資料夾, 大小)；ex＝取消勾選的（相對路徑）；junk＝跳過系統雜檔."""
    ex = {_nc(x) for x in (ex or ())}; st = [(top, '')]
    while st:
        d, rel = st.pop()
        try: it = sorted(os.scandir(d), key=lambda e: e.name.lower())
        except OSError: continue
        sub = []
        for e in it:
            try:
                r_ = os.path.join(rel, e.name) if rel else e.name
                if ex and _nc(r_) in ex: continue
                if e.is_dir(follow_symlinks=False):
                    if e.name.lower() not in SKIP_DIRS: sub.append((e.path, r_))
                elif e.is_file(follow_symlinks=False) and not e.name.endswith(('.sortcut_part', '.sortcut_part.pos')) and not (junk and _junk(e.name)): yield e.path, rel, e.stat().st_size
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
            for _p, _r, z in _walk(s, (J.get('ex') or {}).get(s), J.get('junk')):
                n += 1; b += z; by[k] = by.get(k, 0) + z
                if n % 2000 == 0: G['est'][jid] = {'n': n, 'b': b, 'by': dict(by), 'scan': True}
        G['est'][jid] = {'n': n, 'b': b, 'by': by, 'scan': False}
    G['est'][jid] = {'n': 0, 'b': 0, 'by': {}, 'scan': True}
    threading.Thread(target=go, name=f'VsXferEst{jid}', daemon=True).start()


def _dscan(E, p):
    """拖進來就開始算：幾個檔、幾個資料夾、多大（邊算邊更新，不用等算完就能按開始）；每個資料夾的大小記下來給樹狀圖用."""
    G = _G(E); D = G.setdefault('dr', {})
    if p in D: return
    R = D[p] = {'n': 0, 'd': 0, 'b': 0, 'scan': True, 'by': {}, 'ok': True, 'isdir': True, 'agg': {'': [0, 0, 0]}}

    def go():
        try:
            R['ok'] = os.path.exists(p); R['isdir'] = os.path.isdir(p); k = _disk(p); A = R['agg']      # V0.9.17 問硬碟的都在背景做
            if os.path.isfile(p): R['n'] = 1; R['b'] = os.path.getsize(p); return
            st = [(p, '')]
            while st and p in D:
                d, rel = st.pop()
                try: it = os.scandir(d)
                except OSError: continue
                with it:
                    for e in it:
                        try:
                            if e.is_dir(follow_symlinks=False):
                                if e.name.lower() not in SKIP_DIRS:
                                    r_ = _nc(os.path.join(rel, e.name) if rel else e.name); st.append((e.path, r_)); R['d'] += 1; A.setdefault(r_, [0, 0, 0])
                                    q = rel
                                    while True:
                                        A.setdefault(q, [0, 0, 0])[2] += 1
                                        if not q: break
                                        q = os.path.dirname(q)
                            elif e.is_file(follow_symlinks=False):
                                z = e.stat().st_size; R['n'] += 1; R['b'] += z; q = rel
                                while True:
                                    a = A.setdefault(q, [0, 0, 0]); a[0] += 1; a[1] += z
                                    if not q: break
                                    q = os.path.dirname(q)
                        except OSError: pass
            R['by'] = {k: R['b']}
        except Exception: pass
        finally: R['scan'] = False
    threading.Thread(target=go, name='VsXferDraft', daemon=True).start()


def _active(E):
    """排在下面還沒做完的（傳送中、排隊、暫停）：[(來源 normcase, 取消勾選的, 第幾筆, 狀態)]."""
    out = []
    for j in _Q(E):
        if j['state'] in ('run', 'wait', 'pause', 'stop', 'fail'):
            for s in j['src']: out.append((_nc(s), {_nc(x) for x in ((j.get('ex') or {}).get(s) or [])}, j['id'], j['state'], s))
    return out


def _dup(a, act, root=None, myex=None):
    """這個路徑已經排在下面了嗎 → (第幾筆, 狀態)；'part'＝裡面有一部分排過（上面這一筆已經取消勾選的不算）."""
    a = _nc(a)
    for s, ex, jid, st, _o in act:
        if a == s or a.startswith(s.rstrip(os.sep) + os.sep):
            if not _exd(a[len(s):].lstrip(os.sep), ex): return {'job': jid, 'st': st}
    r = _nc(root).rstrip(os.sep) if root else ''
    for s, ex, jid, st, _o in act:
        if s.startswith(a.rstrip(os.sep) + os.sep):
            if r and myex and s.startswith(r + os.sep) and _exd(s[len(r) + 1:], myex): continue
            return {'job': jid, 'st': st, 'part': True}
    return None


def tree(E, src, rel='', fo=0):
    """🌳 上面這一筆的樹狀圖（像 TreeSize：大的在上面）；紅色＝下面已經排過（正在傳／排隊中）；ex＝取消勾選."""
    G = _G(E); C = _draft(E); R = (G.get('dr') or {}).get(src) or {}; A = R.get('agg') or {}
    ex = {_nc(x) for x in (C.get('ex') or {}).get(src, [])}; act = _active(E); base = os.path.join(src, rel) if rel else src; dirs = []; files = []
    try:
        for e in os.scandir(base):
            try:
                r_ = os.path.join(rel, e.name) if rel else e.name; nc = _nc(r_)
                if e.is_dir(follow_symlinks=False):
                    if e.name.lower() in SKIP_DIRS: continue
                    a = A.get(nc) or [0, 0, 0]; dirs.append({'n': e.name, 'rel': r_, 'cnt': a[0], 'b': a[1], 'nd': a[2], 'off': _exd(r_, ex), 'dup': _dup(e.path, act, src, ex)})
                elif e.is_file(follow_symlinks=False):
                    files.append({'n': e.name, 'rel': r_, 'b': e.stat().st_size, 'off': _exd(r_, ex), 'dup': _dup(e.path, act)})
            except OSError: pass
    except OSError as ex_: return {'ok': False, 'message': str(ex_)}
    dirs.sort(key=lambda x: -x['b']); files.sort(key=lambda x: -x['b'])
    a = A.get(_nc(rel)) or [0, 0, 0]
    fo = max(0, int(fo or 0)); mx = max([x['b'] for x in dirs] + [x['b'] for x in files[:1]] + [1])
    if fo: dirs = []                                                             # V0.6.85「…還有 N 個」點了：只給下一批檔案
    return {'ok': True, 'src': src, 'rel': rel, 'b': a[1], 'cnt': a[0], 'scan': R.get('scan', False), 'dirs': dirs, 'files': files[fo:fo + 400], 'fo': fo + 400,
            'more': max(0, len(files) - fo - 400), 'max': mx}


def toggle(E, src, rel, on):
    """樹狀圖的勾勾：取消勾選的就不傳."""
    C = _draft(E); X = dict(C.get('ex') or {}); L = [x for x in (X.get(src) or [])]; nc = _nc(rel)
    if on:
        L = [x for x in L if _nc(x) != nc and not _nc(x).startswith(nc + os.sep)]
        if _exd(rel, {_nc(x) for x in L}): return {'ok': False, 'message': '上層資料夾沒勾，先勾上層'}
    elif not _exd(rel, {_nc(x) for x in L}): L = [x for x in L if not _nc(x).startswith(nc + os.sep)] + [rel]
    X[src] = L; C['ex'] = X; _CE(E).cfg.set('xfer', C); return {'ok': True}


def only(E, src, rel):
    """V0.6.85 右鍵「只勾這個」：同一層的其他都取消勾選."""
    C = _draft(E); X = dict(C.get('ex') or {}); par = os.path.dirname(rel); pn = _nc(par)
    L = [x for x in (X.get(src) or []) if not (_nc(os.path.dirname(x)) == pn or _nc(x) == _nc(rel) or _nc(x).startswith(_nc(rel) + os.sep))]
    try:
        for e in os.scandir(os.path.join(src, par) if par else src):
            r_ = os.path.join(par, e.name) if par else e.name
            if _nc(r_) != _nc(rel) and e.name.lower() not in SKIP_DIRS: L.append(r_)
    except OSError as ex_: return {'ok': False, 'message': str(ex_)}
    X[src] = L; C['ex'] = X; _CE(E).cfg.set('xfer', C); return {'ok': True, 'message': '只勾這個'}


def check_all(E, src):
    """V0.6.85 右鍵「全部勾回來」."""
    C = _draft(E); X = dict(C.get('ex') or {}); X.pop(src, None); C['ex'] = X; _CE(E).cfg.set('xfer', C); return {'ok': True, 'message': '全部勾回來了'}


def dedup(E):
    """🚫 取消紅色：下面已經排過（正在傳／排隊中）的，上面這一筆就不要再傳一次."""
    C = _draft(E); act = _active(E); S = list(C.get('src') or []); X = dict(C.get('ex') or {}); n = 0
    for s in list(S):
        d = _dup(s, act)
        if d and not d.get('part'): S.remove(s); X.pop(s, None); n += 1; continue
        sn = _nc(s).rstrip(os.sep)
        for a, ex, jid, st, orig in act:
            if a.startswith(sn + os.sep):
                rel = os.path.normpath(orig)[len(os.path.normpath(s).rstrip('\\/')) + 1:]             # 照原本的大小寫
                if not _exd(rel, {_nc(x) for x in X.get(s, [])}): X.setdefault(s, []).append(rel); n += 1
    C['src'] = S; C['ex'] = X; _CE(E).cfg.set('xfer', C)
    return {'ok': True, 'message': f'取消了 {n} 項重複的（下面已經排過）' if n else '沒有重複的'}


def _exsum(E, src, ex):
    """取消勾選的有多大（從樹狀圖記下的資料夾大小算，不用再讀硬碟）."""
    R = ((_G(E).get('dr') or {}).get(src) or {}); A = R.get('agg') or {}; n = b = 0
    for x in ex or []:
        if _exd(os.path.dirname(x), {_nc(y) for y in ex if y != x}): continue
        a = A.get(_nc(x))
        if a: n += a[0]; b += a[1]
        else:
            try: b += os.path.getsize(os.path.join(src, x)); n += 1
            except OSError: pass
    return n, b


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
             'disks': sorted(set(sd) | {dd}), 'state': 'wait', 't': time.time(), 'msg': '排隊中', 'junk': bool(C.get('junk')), 'verify': bool(C.get('verify')), 'conflict': C.get('conflict') or 'rename'}
        if C.get('clear') and C['mode'] == 'move': J.update(clear=True, conflict='rename', junk=False)
        X = {k: v for k, v in (C.get('ex') or {}).items() if k in C['src'] and v}
        if X: J['ex'] = X
        Q.append(J); _saveQ(E, Q); C['src'] = []; C['ex'] = {}; _CE(E).cfg.set('xfer', C); _rmcsv(E, jid)
    DR = G.get('dr') or {}
    if all(x in DR and not DR[x]['scan'] for x in J['src']):                  # 上面已經算好了：不用再算一次
        by = {}; n = b = 0
        for x in J['src']:
            en, eb = _exsum(E, x, X.get(x)); n += DR[x]['n'] - en; b += DR[x]['b'] - eb; by[_disk(x)] = by.get(_disk(x), 0) + DR[x]['b'] - eb
        G['est'][jid] = {'n': n, 'b': b, 'by': by, 'scan': False}
    else: _estimate(E, J)
    for x in J['src']: DR.pop(x, None)
    E.log.w(f"🚛 穩定搬檔：第 {jid} 筆排進去（{'🧹 清空來源' if J.get('clear') else '搬移' if J['mode'] == 'move' else '複製'} {len(J['src'])} 項 → {J['dst']}；硬碟 {','.join(J['disks'])}）")
    _kick(E); return {'ok': True, 'message': f'第 {jid} 筆排進傳送清單'}


def _clean_parts(E, J):
    """V0.7.12 🧹 拿掉沒做完的那筆：它在目標寫到一半的 .sortcut_part（＋.pos）一起清掉（只看這一筆的目標資料夾）."""
    n = b = 0
    tops = [os.path.join(J['dst'], os.path.basename(s.rstrip('\\/')) or s[:1]) for s in (J.get('src') or [])[:50]] if not J.get('pairs') else sorted({os.path.dirname(x[1]) for x in J['pairs'][:5000]})
    for t in tops:
        if os.path.isfile(t + '.sortcut_part'): tops.append(os.path.dirname(t))
        if not os.path.isdir(t): continue
        for dp, _dn, fn in os.walk(t):
            for f in fn:
                if f.endswith(('.sortcut_part', '.sortcut_part.pos')):
                    try: b += os.path.getsize(os.path.join(dp, f)); os.remove(os.path.join(dp, f)); n += 1
                    except OSError: pass
            if t == os.path.dirname(t) or t in (J['dst'],): break                 # 目標最外層只看那一層（不掃整顆硬碟）
    if n: E.log.w(f'🧹 穩定搬檔第 {J["id"]} 筆拿掉了：清掉寫到一半的暫存檔 {n} 個（{b / 1e9:.2f} GB）')


def _add_job(E, srcs, dst, mode='copy', junk=False, note=''):
    """排一筆（不經過上面的草稿；資料夾監看用）."""
    G = _G(E)
    with G['lock']:
        Q = _Q(E); jid = max([j['id'] for j in Q] + [0]) + 1; sd = sorted({_disk(x) for x in srcs}); dd = _disk(dst)
        J = {'id': jid, 'src': list(srcs), 'dst': dst, 'mode': mode, 'cap': 0, 'sd': sd, 'dd': dd, 'disks': sorted(set(sd) | {dd}), 'state': 'wait', 't': time.time(),
             'msg': '排隊中', 'junk': bool(junk), 'note': note}
        Q.append(J); _saveQ(E, Q); _rmcsv(E, jid)
    _estimate(E, J); E.log.w(f"🚛 第 {jid} 筆：{note}（{len(srcs)} 項 → {dst}）"); _kick(E); return jid


def watches(E): return list(_CE(E).cfg.get('xfer_watch') or [])


def watch_set(E, a, src='', dst='', mode='copy', junk=False, i=-1):
    """V0.7.11 👀 資料夾監看：src 裡面有新的檔案／資料夾（放好超過 2 分鐘沒再變）就自動排進來搬到 dst（預設沒有任何監看）."""
    W = watches(E)
    if a == 'add':
        src = os.path.normpath(str(src or '').strip().strip('"')); dst = os.path.normpath(str(dst or '').strip().strip('"'))
        if not os.path.isdir(src) or not dst or dst == '.': return {'ok': False, 'message': '監看的資料夾、目標都要選'}
        sn, dn = _nc(src).rstrip(os.sep), _nc(dst).rstrip(os.sep)
        if dn == sn or dn.startswith(sn + os.sep) or sn.startswith(dn + os.sep): return {'ok': False, 'message': '監看的資料夾和目標不能互相包住'}
        seen = []
        try: seen = [e.name for e in os.scandir(src)]                             # 現在已經在裡面的不算新的
        except OSError: pass
        W.append({'src': src, 'dst': dst, 'mode': mode if mode in ('copy', 'move') else 'copy', 'junk': bool(junk), 'on': True, 'seen': seen[-5000:], 'n': 0})
        _CE(E).cfg.set('xfer_watch', W); _watch_kick(E); return {'ok': True, 'message': f'👀 開始監看 {src}（現在裡面的 {len(seen)} 項不算，之後新放進去的才搬）'}
    try: w = W[int(i)]
    except Exception: return {'ok': False, 'message': '找不到這個監看'}
    if a == 'del': W.pop(int(i)); _CE(E).cfg.set('xfer_watch', W); return {'ok': True, 'message': '不監看了'}
    if a == 'toggle': w['on'] = not w.get('on'); _CE(E).cfg.set('xfer_watch', W); _watch_kick(E); return {'ok': True, 'message': ('▶ 監看中' if w['on'] else '⏸ 暫停監看')}
    return {'ok': False, 'message': '不認得'}


GEN = object()


def _watch_kick(E):
    G = _G(E)
    with G['lock']:
        t = G.get('watch_t')
        if t is None or not t.is_alive() or G.get('wgen') is not GEN:
            G['wgen'] = GEN; G['watch_t'] = threading.Thread(target=_watch_loop, args=(E,), name='VsXferWatch', daemon=True); G['watch_t'].start()


def _watch_loop(E):
    """每分鐘看一次；新的東西 2 分鐘內沒再變（下載完了）才排."""
    G = _G(E); pend = {}
    while G.get('wgen') is GEN:                                                  # V0.9.06 熱更新後舊的這條自己結束
        try:
            W = watches(E); on = [w for w in W if w.get('on')]
            if not on: return
            ch = False
            for w in on:
                if not os.path.isdir(w['src']): continue
                seen = set(w.get('seen') or []); now = time.time(); ready = []
                for e in os.scandir(w['src']):
                    if e.name in seen or e.name.lower() in SKIP_DIRS or e.name.endswith(('.sortcut_part', '.sortcut_part.pos', '.crdownload', '.part', '.tmp', '.download')) or (w.get('junk') and _junk(e.name)): continue
                    try:
                        st = e.stat(); sig = (st.st_size, st.st_mtime) if e.is_file() else sum(1 for _ in os.scandir(e.path))
                    except OSError: continue
                    k = (w['src'], e.name); p_ = pend.get(k)
                    if p_ is None or p_[0] != sig: pend[k] = (sig, now); continue
                    if now - p_[1] >= float(G.get('watch_quiet') or 120): ready.append(e.path); seen.add(e.name); pend.pop(k, None)
                if ready:
                    _add_job(E, ready, w['dst'], w.get('mode', 'copy'), w.get('junk'), f"👀 監看 {os.path.basename(w['src'].rstrip(os.sep)) or w['src']} 自動排進來")
                    w['seen'] = list(seen)[-5000:]; w['n'] = int(w.get('n') or 0) + len(ready); w['last'] = now; ch = True
            if ch:
                W2 = watches(E)
                for w in on:
                    for x in W2:
                        if x['src'] == w['src'] and x['dst'] == w['dst']: x.update(seen=w['seen'], n=w['n'], last=w.get('last'))
                _CE(E).cfg.set('xfer_watch', W2)
        except Exception: E.log.err('🚛 資料夾監看')
        time.sleep(float(G.get('watch_every') or 60))


def ctl(E, jid, a):
    """一筆：pause／resume／stop／remove／up；clear_done 清掉做完的."""
    G = _G(E); jid = int(jid or 0)
    with G['lock']:
        Q = _Q(E)
        if a in ('pause_all', 'resume_all'):                                     # V0.7.02 全部暫停／全部繼續
            n = 0
            for j in Q:
                L_ = G['live'].get(j['id'])
                if a == 'pause_all':
                    if L_ and L_.get('run') and not L_.get('pause'): L_['pause'] = True; j['up'] = 1; n += 1
                    elif j['state'] == 'wait': j['state'] = 'pause'; j['msg'] = '暫停'; j.pop('aft', None); n += 1
                else:
                    if L_ and L_.get('run') and L_.get('pause'): L_['pause'] = False; j.pop('up', None); n += 1
                    elif j['state'] == 'wait' and j.pop('aft', None): j['msg'] = '排隊中'; n += 1
                    elif j['state'] == 'pause': j['state'] = 'wait'; j['msg'] = '排隊中'; n += 1
            _saveQ(E, Q)
            if a == 'resume_all': _kick(E)
            return {'ok': True, 'message': ('⏸ 全部暫停' if a == 'pause_all' else '▶ 全部繼續') + f'（{n} 筆）'}
        if a == 'clear_done':
            for j in Q:
                if j['state'] == 'done': G['live'].pop(j['id'], None); G['est'].pop(j['id'], None); _rmcsv(E, j['id'])
            _saveQ(E, [j for j in Q if j['state'] != 'done']); return {'ok': True, 'message': '清掉做完的'}
        J = next((j for j in Q if j['id'] == jid), None); L = G['live'].get(jid)
        if J is None: return {'ok': False, 'message': '找不到這一筆'}
        run = bool(L and L.get('run'))
        if a == 'pause':
            if run: L['pause'] = True; J['up'] = 1
            elif J['state'] == 'wait': J['state'] = 'pause'; J['msg'] = '暫停'; J.pop('aft', None)
            msg = '暫停'
        elif a == 'resume':
            if run: L['pause'] = False; J.pop('up', None)
            elif J.pop('aft', None) and J['state'] == 'wait': J['msg'] = '排隊中'
            elif J['state'] in ('pause', 'stop', 'fail'): J['state'] = 'wait'; J['msg'] = '排隊中'
            msg = '繼續'
        elif a == 'stop':
            if run: L['stop'] = True; L['pause'] = False
            elif J['state'] in ('wait', 'pause'): J['state'] = 'stop'; J['msg'] = '停了'
            msg = '停止'
        elif a == 'remove':
            if run: return {'ok': False, 'message': '正在傳，先停止再拿掉'}
            Q = [j for j in Q if j['id'] != jid]; G['live'].pop(jid, None); G['est'].pop(jid, None); msg = '拿掉了'; _rmcsv(E, jid)
            if J['state'] in ('stop', 'fail', 'pause'): threading.Thread(target=_clean_parts, args=(E, J), name='VsXferClean', daemon=True).start()   # V0.7.12
        elif a == 'up':
            i = Q.index(J)
            if i: Q[i - 1], Q[i] = Q[i], Q[i - 1]
            msg = '往前排'
        elif a == 'down':                                                        # V0.6.87
            i = Q.index(J)
            if i < len(Q) - 1: Q[i + 1], Q[i] = Q[i], Q[i + 1]
            msg = '往後排'
        elif a == 'top':
            Q.remove(J); Q.insert(0, J); msg = '排到最前面'
        else: return {'ok': False, 'message': '不認得'}
        _saveQ(E, Q)
    _kick(E); return {'ok': True, 'message': msg}


def reorder(E, ids):
    """V0.6.87 拖曳排順序：照 ids 的順序，沒列到的照原本順序接在後面."""
    G = _G(E)
    with G['lock']:
        Q = _Q(E); M = {j['id']: j for j in Q}; out = []
        for i in ids or []:
            try: i = int(i)
            except Exception: continue
            if i in M and M[i] not in out: out.append(M[i])
        out += [j for j in Q if j not in out]; _saveQ(E, out)
    _kick(E); return {'ok': True, 'message': '順序改好了'}


def _kick(E):
    G = _G(E)
    with G['lock']:
        if G['boss'] is None or not G['boss'].is_alive():
            G['boss'] = threading.Thread(target=_boss, args=(E,), name='VsXferBoss', daemon=True); G['boss'].start()


def _nodrv(j, ask=True):
    """這一筆用到、現在沒接上的磁碟機代號（只有 Windows 路徑才看）."""
    L = sorted({os.path.splitdrive(str(p))[0] for p in list(j.get('src') or [])[:50] + [j.get('dst') or '']} - {''})
    return [d for d in L if not ask or not os.path.exists(d + '\\')]


def _boss(E):
    """排程：照順序看，用到的硬碟都沒被前面的佔著就開始（同一顆硬碟一次一筆，不同硬碟同時）."""
    G = _G(E); idle = 0
    while idle < 30:
        try:
            _others(E)                                                           # 問硬碟的先做完再鎖：畫面按暫停時不用等
            nod = {d for j in _Q(E) if j.get('aft') and j['aft'] <= time.time() for d in _nodrv(j)}      # 重開後自己接的：硬碟還沒接上就再等
            with G['lock']:
                Q = _Q(E); busy = set(); started = _reconcile(E, Q)
                for j in Q:
                    if j['state'] == 'run': busy |= set(j.get('disks') or [])
                for j in Q:
                    if j['state'] != 'wait': continue
                    if j.get('aft'):
                        if j['aft'] > time.time(): continue
                        x_ = [d for d in _nodrv(j, ask=False) if d in nod]
                        if x_:
                            m_ = f"等硬碟 {'、'.join(x_)} 接上"; started = started or j.get('msg') != m_; j['msg'] = m_; continue
                        j.pop('aft')
                    if j['id'] <= G.get('legacy_max', 0): busy |= set(j.get('disks') or []); continue   # 舊版排程管的
                    if busy & set(j.get('disks') or []): busy |= set(j.get('disks') or []); continue   # 前面排的先用：後面的不能插隊用同一顆
                    okS, whyS = _in_sched(E)
                    if not okS:
                        started = started or j.get('msg') != whyS; j['msg'] = whyS; continue
                    hv, _lt = _clash(E, j.get('disks'))
                    if hv:                                                       # V0.6.90 別的搬檔在用同一顆
                        m_ = f"等 {'、'.join(sorted(set(hv)))} 做完"; started = started or j.get('msg') != m_; j['msg'] = m_; busy |= set(j.get('disks') or []); continue
                    j['state'] = 'run'; j['msg'] = '開始'; busy |= set(j.get('disks') or []); started = True
                    L = G['live'][j['id']] = {'run': True, 'pause': False, 'stop': False, 'msg': '開始掃…', 'done_b': 0, 'done_n': 0, 'skip': 0, 'fail': [],
                                              'total_b': 0, 'total_n': 0, 'scan': True, 'cur': '', 'lat': 0, 'lim': 0, 't0': time.time(), 'hist': collections.deque(maxlen=80), 'cap_live': int(j.get('cap') or 0), 'rb': 0}
                    threading.Thread(target=_run, args=(E, dict(j), L), name=f"VsXfer{j['id']}", daemon=True).start()
                if started: _saveQ(E, Q); G['had_run'] = G.get('had_run') or any(j['state'] == 'run' for j in Q)
                anyrun = any(j['state'] in ('run', 'wait') for j in Q)
            if not anyrun and G.get('had_run'):                                  # V0.6.89 清單全部做完：通知（＋做完後睡眠／關機）
                G['had_run'] = False; nf = sum(1 for j in Q if j['state'] == 'fail'); nd = sum(1 for j in Q if j['state'] == 'done')
                _event(E, 'all', f'🚛 穩定搬檔全部做完了：{nd} 筆好了' + (f'、⚠ {nf} 筆有失敗' if nf else ''))
                _after(E)
            idle = 0 if anyrun else idle + 1
        except Exception: E.log.err('🚛 排程')
        time.sleep(1.0)


def _event(E, kind, msg):
    """V0.6.89 通知：電腦右下角＋手機（api_state 的 xfer.seq 變了就跳）."""
    G = _G(E); G['ev_seq'] = G.get('ev_seq', 0) + 1; G['ev'] = {'seq': G['ev_seq'], 'kind': kind, 'msg': msg, 't': time.time()}
    try: E.log.w(msg)
    except Exception: pass


def ev_state(E):
    """給 api_state／電腦狀態列：最近一則通知、在傳幾筆（還沒用過穩定搬檔就是 None，不去讀設定）."""
    G = E.__dict__.get('_xferG')
    if G is None: return None
    R = [L for L in G['live'].values() if L.get('run')]; now = time.time(); left = rate = 0
    for L in R:                                                                  # V0.6.97 工具卡片：在傳幾筆、還要多久
        left += max(0, (L.get('total_b') or 0) - (L.get('done_b') or 0)); H = [h for h in list(L.get('hist') or []) if now - h[0] < 20]
        if len(H) > 1 and H[-1][0] - H[0][0] > 1 and not L.get('pause'): rate += (H[-1][1] - H[0][1]) / (H[-1][0] - H[0][0])
    return {'seq': G.get('ev_seq', 0), 'msg': (G.get('ev') or {}).get('msg', ''), 'kind': (G.get('ev') or {}).get('kind', ''), 'run': len(R),
            'left': left, 'rate': round(rate / 1e6, 1), 'eta': round(left / rate) if rate > 1e5 else None}


AFTER = {'': '不動', 'sleep': '😴 睡眠', 'off': '⏻ 關機'}


def _after(E):
    """做完後：睡眠／關機（預設不動；關機前 60 秒，可以在命令列打 shutdown /a 取消）."""
    a = _CE(E).cfg.get('xfer_after') or ''
    if a not in ('sleep', 'off') or os.name != 'nt': return
    _CE(E).cfg.set('xfer_after', '')                                             # 只做一次（下次要再選）
    import subprocess
    try:
        if a == 'off':
            subprocess.Popen(['shutdown', '/s', '/t', '60', '/c', 'SortCut 穩定搬檔全部做完了，60 秒後關機（要取消：shutdown /a）'], creationflags=0x08000000)
            _event(E, 'after', '⏻ 穩定搬檔做完了：60 秒後關機')
        else:
            _event(E, 'after', '😴 穩定搬檔做完了：10 秒後睡眠')
            threading.Timer(10, lambda: subprocess.Popen(['rundll32.exe', 'powrprof.dll,SetSuspendState', '0,1,0'], creationflags=0x08000000)).start()
    except Exception as ex: E.log.w(f'🚛 做完後{AFTER.get(a)}沒成功：{ex}')


def set_after(E, a):
    a = a if a in AFTER else ''; _CE(E).cfg.set('xfer_after', a); return {'ok': True, 'message': f'全部做完後：{AFTER[a]}'}


def _set_state(E, jid, state, msg, res=None):
    G = _G(E)
    with G['lock']:
        Q = _Q(E)
        for j in Q:
            if j['id'] == jid:
                j['state'] = state; j['msg'] = msg; j['t_end'] = time.time()
                if res is not None:
                    j['res'] = res
                    try:                                                         # V0.7.16 每天搬了多少（每週回顧用，留 60 天）
                        H = dict(_CE(E).cfg.get('xfer_hist') or {}); d = time.strftime('%Y-%m-%d'); x = H.get(d) or [0, 0]
                        H[d] = [x[0] + int(res.get('done_b') or 0), x[1] + int(res.get('done_n') or 0)]
                        _CE(E).cfg.set('xfer_hist', {k: H[k] for k in sorted(H)[-60:]})
                    except Exception: pass
        _saveQ(E, Q)
    _kick(E)


def _wait(L):
    while not L['stop']:
        w = '' if L['pause'] else _disp()[0]                                      # V0.9.17 在效能調度按了「先停」：停在原地，放行自己接著傳
        if w: L['note'] = w; L['disp'] = True
        elif L.pop('disp', None): L['note'] = ''
        if not w and not L['pause']: break
        L['hist'].clear(); time.sleep(0.2)
    return not L['stop']


HEAVY = ('🚚', '📤')                                                              # 搬硬碟、多步搬、複製到上傳：同一顆就先等
_OT = {'t': 0, 'v': {}}


def _others(E):
    """V0.6.90 別的功能現在在用哪幾顆硬碟 → {'G': ['🔁 轉檔', …]}（3 秒快取；不含穩定搬檔自己）."""
    if time.time() - _OT['t'] < 3 and _OT.get('e') == id(E): return _OT['v']
    D = {}
    try:
        for r in (E.drive_busy() if hasattr(E, 'drive_busy') else []):
            b = [x for x in r.get('busy') or [] if not x.startswith('🚛')]
            if b: D[str(r['d'])[:1].upper()] = b
    except Exception: pass
    _OT['t'] = time.time(); _OT['e'] = id(E); _OT['v'] = D; return D


def _clash(E, disks):
    """(要等的, 要放慢的)：同一顆硬碟上別的搬檔在跑＝等；預覽圖／轉檔／初剪在讀＝放慢."""
    D = _others(E); hv = []; lt = []
    for X in disks or []:
        for w in D.get(str(X)[:1].upper(), []):
            (hv if w.startswith(HEAVY) else lt).append(f'{str(X)[:1]}: {w}')
    return hv, lt


SCHED = {'': '全天', '22-8': '晚上 22:00～早上 8:00', '0-7': '半夜 0:00～7:00', '9-18': '白天 9:00～18:00'}


def _in_sched(E):
    """V0.7.03 🕑 只在這個時段傳（''＝全天）→ (現在可以傳嗎, 說明)."""
    k = _CE(E).cfg.get('xfer_sched') or ''
    if k not in SCHED or not k: return True, ''
    a, b = (int(x) for x in k.split('-')); h = time.localtime().tm_hour
    ok = (a <= h < b) if a < b else (h >= a or h < b)
    return ok, '' if ok else f'🕑 時段外：{SCHED[k]} 才傳'


def set_sched(E, k):
    k = k if k in SCHED else ''; _CE(E).cfg.set('xfer_sched', k); _kick(E); return {'ok': True, 'message': f'🕑 穩定搬檔：{SCHED[k]}'}


def _busy(J):
    """別的程式把電腦用滿了嗎（扣掉 SortCut 自己用的 CPU）；硬碟自己在搬也會忙，不算——那個看寫進去要多久（_Pace）."""
    try: c = vs_gentle.load(J.get('disks') or (), own=False)[0]
    except Exception: c = None
    return f'電腦很忙（別的程式 CPU {c:.0f}%）' if c is not None and c >= 85 else ''


def _yield(E, J, L, pace):
    """每 3 秒看一次：別的搬檔用同一顆 → 等它；預覽圖／轉檔在讀 → 最多 40 MB/s."""
    c = _cap(L) * 1e6                                                            # V0.9.17 傳到一半也能改速度
    if c != pace.cap: pace.cap = c; pace.lim = c if c and (not pace.lim or pace.lim > c) else pace.lim if c else 0; pace.t0 = time.time(); pace.b = 0
    if time.time() - L.get('_ck', 0) < 3: return True
    L['_ck'] = time.time()
    t0 = time.time(); w = _busy(J)
    while w and not L['stop'] and time.time() - t0 < 60: L['note'] = f'⏳ {w}，先停一下'; L['hist'].clear(); time.sleep(2.5); w = _busy(J)      # V0.9.21 🐢 忙就停（最多一分鐘，之後慢慢做）
    if L.get('note', '').startswith('⏳'): L['note'] = ''
    L['_bz'] = bool(w)
    ok, why = _in_sched(E)
    while not ok and not L['stop']:                                              # 時段外：手上這個檔做完就停，時段到了自動接著
        L['note'] = why; L['hist'].clear(); time.sleep(10); ok, why = _in_sched(E)
    if L.get('note', '').startswith('🕑'): L['note'] = ''
    hv, lt = _clash(E, J.get('disks'))
    while hv and not L['stop']:
        L['note'] = f"等 {'、'.join(sorted(set(hv)))} 做完（同一顆硬碟一次一個搬）"; time.sleep(5); _OT['t'] = 0; hv, lt = _clash(E, J.get('disks'))
        L['hist'].clear()
    if L.get('note', '').startswith('等 '): L['note'] = ''
    pace.ext = 10e6 if L['_bz'] or vs_gentle._disp()[1] else 40e6 if lt else 0       # 還是很忙、或在 1060（要錄影）：最多 10 MB/s
    if lt: L['note'] = f"{'、'.join(sorted(set(lt))[:2])} 也在用這顆 → 最多 40 MB/s"
    elif L.get('note', '').endswith('最多 40 MB/s'): L['note'] = ''
    return not L['stop']


def _same(a, b, sz):
    try:
        with open(a, 'rb') as fa, open(b, 'rb') as fb:
            if sz <= SMALL: return fa.read() == fb.read()                       # V0.9.16 小檔（照片）整個比：同名同大小但內容不同的，不可以當成一樣就刪來源
            for pos in sorted({0, max(0, sz // 2 - SAMPLE // 2), max(0, sz - SAMPLE)}):
                fa.seek(pos); fb.seek(pos)
                if fa.read(SAMPLE) != fb.read(SAMPLE): return False
        return True
    except Exception: return False


def _rm(p):
    """刪來源：唯讀的先拿掉唯讀再刪."""
    try: os.remove(p)
    except PermissionError: os.chmod(p, 0o666); os.remove(p)


NOIX = SKIP_DIRS | {'_filecompare_待確認', '_filecompare_轉檔後隔離區', '_to_delete'}      # 隔離區裡的不算「目標已經有」：那些之後可能會被刪掉


class _Has:
    """V0.9.16 🧹 清空來源：目標整個資料夾（含子資料夾）本來就有哪些檔，照大小記。放在哪、叫什麼名字都認得；要整個內容一模一樣才算有."""

    def __init__(self, dst, L, skip=()):
        self.m = {}; self.n = 0; st = [dst]; bad = {_nc(x) for x in skip}
        while st and not L['stop']:
            d = st.pop()
            try: it = list(os.scandir(d))
            except OSError: continue
            for e in it:
                try:
                    if e.is_dir(follow_symlinks=False):
                        if e.name.lower() not in NOIX and _nc(e.path) not in bad: st.append(e.path)
                    elif e.is_file(follow_symlinks=False) and not e.name.endswith(('.sortcut_part', '.sortcut_part.pos')) and _nc(e.path) not in bad:
                        self.m.setdefault(e.stat().st_size, []).append(e.path); self.n += 1
                        if self.n % 2000 == 0: L['msg'] = f'🧹 先看目標有哪些檔：{self.n:,} 個'
                        if self.n % 200 == 0: time.sleep(0.004)                   # 讓畫面先
                except OSError: pass

    def find(self, src, sz, dst, L):
        """目標裡跟 src 內容一模一樣的那個檔；沒有回 ''."""
        if not sz: return ''                                                      # 空檔沒有內容可以比：照一般搬
        bn = os.path.basename(src).lower(); nd = _nc(dst)
        for p in sorted(self.m.get(sz) or [], key=lambda p: (_nc(p) != nd, os.path.basename(p).lower() != bn)):
            if _full(src, p, L): return p
        return ''


def _full(a, b, L):
    """兩個檔從頭到尾一模一樣嗎（其實是同一個檔、或讀不到 → 不算）."""
    try:
        if os.path.samefile(a, b) or os.path.getsize(a) != os.path.getsize(b): return False
        with open(a, 'rb') as fa, open(b, 'rb') as fb:
            while True:
                if not _wait(L): raise InterruptedError
                t_ = time.time(); x = fa.read(CH); y = fb.read(CH); _breath(L, len(x), time.time() - t_)
                if x != y: return False
                if len(x) < CH: return True
    except OSError as ex:
        if isinstance(ex, InterruptedError): raise
        return False


def _followed(a, b):
    """影片有分級、預覽圖的：紀錄跟到目標那一個."""
    try:
        f = getattr(sys.modules.get('fc_fcore'), 'MOVED', {}).get('fn')
        if f: f(str(a), str(b))
    except Exception: pass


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
                        else: m[os.path.normcase(e.name)] = -1                     # V0.6.88 同名的是資料夾：另存「(2)」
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
        self.L = L; self.cap = cap * 1e6 if cap else 0; self.lim = self.cap; self.t0 = time.time(); self.b = 0; self.since = 0; self.ext = 0
        self.slow_n = 0; self.lat_max = 0; self._lg = 0

    def sync_took(self, dt):
        L = self.L; L['lat'] = round(dt * 1000); self.lat_max = max(self.lat_max, dt)
        if dt > 1.2:
            self.slow_n += 1
            cur = max(5e6, self.b / max(0.2, time.time() - self.t0))
            self.lim = max(5e6, min(self.lim or cur, cur) * 0.5); L['note'] = f'硬碟塞住了（寫進去花 {dt:.1f} 秒）→ 降速'
        elif dt < 0.4 and self.lim:
            self.lim *= 1.15
            if self.cap: self.lim = min(self.lim, self.cap)
            elif self.lim > 2e9: self.lim = 0
            if dt < 0.25: L['note'] = ''
        L['lim'] = round(self.lim / 1e6, 1) if self.lim else 0

    def wrote(self, n):
        self.b += n; self.since += n; lim = min([x for x in (self.lim, self.ext) if x] or [0])
        if not lim: return
        el = time.time() - self.t0; need = self.b / lim
        if need > el: time.sleep(min(2.0, need - el))
        if el > 5: self.t0 = time.time() - 1; self.b = lim

    def due(self): return self.since >= SYNC_EVERY

    def sync(self, fo):
        fo.flush(); t1 = time.time(); os.fsync(fo.fileno()); self.sync_took(time.time() - t1); self.since = 0


def _spd(L):
    """V0.7.04 📈 速度歷史：每 5 秒記一點（MB/s、寫進硬碟延遲 ms），最多 1 小時；超過就兩點併一點（整段都看得到）."""
    now = time.time(); t0 = L.get('_st')
    if t0 is None: L['_st'] = now; L['_sb'] = L.get('done_b', 0); return
    if now - t0 < 5: return
    S = L.setdefault('spd', []); S.append([round(now), round((L.get('done_b', 0) - L['_sb']) / (now - t0) / 1e6, 1), int(L.get('lat') or 0), 1 if L.get('note', '').startswith('硬碟塞住') else 0])
    if len(S) > 720: L['spd'] = [[S[i][0], round((S[i][1] + S[i + 1][1]) / 2, 1), max(S[i][2], S[i + 1][2]), max(S[i][3], S[i + 1][3])] for i in range(0, len(S) - 1, 2)]
    L['_st'] = now; L['_sb'] = L.get('done_b', 0)


def _thin(S, n):
    if len(S) <= n: return S
    k = len(S) / n; return [S[int(i * k)] for i in range(n)]


def _resume_at(src, part, sz):
    """V0.7.10 大檔續傳：上次寫到哪（每次真的寫進硬碟就記一次位置）；位置前 64 KB 跟來源一樣才接著寫，不然從頭."""
    try:
        pos = int(open(part + '.pos', encoding='ascii').read().strip() or 0)
        if not (0 < pos < sz) or os.path.getsize(part) < pos: return 0
        with open(src, 'rb') as a, open(part, 'rb') as b:
            k = max(0, pos - SAMPLE); a.seek(k); b.seek(k)
            if a.read(pos - k) != b.read(pos - k): return 0
        return pos
    except Exception: return 0


def _copy(src, dst, sz, L, pace):
    part = dst + '.sortcut_part'
    if sz <= SMALL:                                                              # 小檔：一次讀寫完；累積到 32 MB 才 fsync 一次
        with open(src, 'rb') as fi, open(part, 'wb') as fo:
            t_ = time.time(); buf = fi.read(); fo.write(buf); _cap(L) or _rest(L, (time.time() - t_) * 0.25); n = len(buf); L['done_b'] += n; L['rb'] = L.get('rb', 0) + n; L['cur_b'] = n; pace.wrote(n)      # V0.9.23 rb＝真的寫過去的（跳過的不算），算速度用
            if pace.due(): pace.sync(fo)
    else:
        pos = _resume_at(src, part, sz) if os.path.exists(part) else 0
        if pos: L['done_b'] += pos; L['cur_b'] = pos; L['note'] = f'接著上次的 {pos / 1e9:.1f} GB 繼續寫'; L['resumed'] = L.get('resumed', 0) + pos
        with open(src, 'rb') as fi, open(part, 'r+b' if pos else 'wb') as fo:
            if pos: fi.seek(pos); fo.seek(pos); fo.truncate()

            def ck():
                pace.sync(fo)
                try:
                    with open(part + '.pos', 'w', encoding='ascii') as f_: f_.write(str(fo.tell()))
                except Exception: pass
            while True:
                if not _wait(L): raise InterruptedError
                t_ = time.time(); buf = fi.read(CH)
                if not buf: break
                if time.time() - t_ > 2: L['note'] = f'來源讀很慢（{time.time() - t_:.1f} 秒）'
                fo.write(buf); n = len(buf); L['done_b'] += n; L['rb'] = L.get('rb', 0) + n; L['cur_b'] = L.get('cur_b', 0) + n; dt_ = time.time() - t_; pace.wrote(n)
                if not _cap(L): _rest(L, dt_ * 0.25)                              # V0.9.21 🐢 沒設上限也不衝到 100%
                L['hist'].append((time.time(), L['done_b'])); _spd(L)
                if pace.due(): ck()
            pace.sync(fo)
        try: os.remove(part + '.pos')
        except Exception: pass
    st = os.stat(src)
    try: os.utime(part, (st.st_atime, st.st_mtime))
    except Exception: pass
    os.replace(part, dst)


def _rmcsv(E, jid):
    try: os.remove(_csv_path(E, jid))
    except Exception: pass


def _csv_path(E, jid): return os.path.join(str(E.data), 'xfer', f'{int(jid)}.csv')


class _Rec:
    """V0.6.88 每一筆的明細：Data/xfer/<第幾筆>.csv（結果、來源、目標、大小、原因），Excel 打得開."""

    def __init__(self, E, jid):
        self.f = None; self.n = 0
        try:
            p = _csv_path(E, jid); os.makedirs(os.path.dirname(p), exist_ok=True); new = not os.path.exists(p)
            self.f = open(p, 'a', encoding='utf-8-sig' if new else 'utf-8', newline='')
            if new: self.f.write('結果,來源,目標,大小,原因\r\n')
        except Exception: self.f = None

    def w(self, kind, src, dst='', sz=0, why=''):
        if self.f is None: return
        q = lambda x: '"' + str(x).replace('"', '""') + '"'
        try:
            self.f.write(f'{kind},{q(src)},{q(dst)},{sz},{q(why)}\r\n'); self.n += 1
            if self.n % 500 == 0: self.f.flush()
        except Exception: pass

    def close(self):
        try:
            if self.f: self.f.close()
        except Exception: pass


def enqueue_pairs(E, P, mode='copy', dst='', note=''):
    """V0.6.94 一對一對排（兩邊比對「只有左邊有」→ 右邊對應的位置）：P=[[來源檔, 目標檔], …]."""
    G = _G(E); P = [[a, b] for a, b in P if os.path.isfile(a)]
    if not P: return {'ok': False, 'message': '沒有要傳的檔'}
    with G['lock']:
        Q = _Q(E); nid = max([j['id'] for j in Q] + [0]) + 1
        sd = sorted({_disk(a) for a, _b in P}); dd = _disk(dst or P[0][1])
        N = {'id': nid, 'src': [a for a, _b in P], 'pairs': P, 'dst': dst or os.path.dirname(P[0][1]), 'mode': mode if mode in ('copy', 'move') else 'copy', 'cap': 0,
             'sd': sd, 'dd': dd, 'disks': sorted(set(sd) | {dd}), 'state': 'wait', 't': time.time(), 'msg': '排隊中', 'note': note}
        Q.append(N); _saveQ(E, Q); _rmcsv(E, nid)
        by = {}
        for a, _b in P:
            try: z = os.path.getsize(a)
            except OSError: z = 0
            by[_disk(a)] = by.get(_disk(a), 0) + z
        G['est'][nid] = {'n': len(P), 'b': sum(by.values()), 'by': by, 'scan': False}
    E.log.w(f'🚛 第 {nid} 筆：{note or "一對一對"} {len(P):,} 個檔'); _kick(E)
    return {'ok': True, 'message': f'{len(P):,} 個檔排成穩定搬檔第 {nid} 筆', 'id': nid}


def retry(E, jid):
    """V0.6.88 只重試失敗的：用同一個目標、同樣方式排一筆新的（只有那幾個檔）."""
    G = _G(E); jid = int(jid)
    with G['lock']:
        Q = _Q(E); J = next((j for j in Q if j['id'] == jid), None)
        if J is None: return {'ok': False, 'message': '找不到這一筆'}
        L = G['live'].get(jid) or {}; F = L.get('fail') or (J.get('res') or {}).get('fail') or []
        P = [[f[0], f[2]] for f in F if len(f) > 2 and f[2] and os.path.isfile(f[0])]
        if not P: return {'ok': False, 'message': '沒有可以重試的（原檔不在了，或是舊版記的沒有目標路徑）'}
        nid = max([j['id'] for j in Q] + [0]) + 1
        N = {'id': nid, 'src': [], 'pairs': P, 'dst': J['dst'], 'mode': J['mode'], 'cap': J.get('cap', 0),
             'sd': J.get('sd'), 'dd': J.get('dd'), 'disks': J.get('disks'), 'state': 'wait', 't': time.time(), 'msg': '排隊中', 'retry_of': jid}
        if J.get('clear'): N['clear'] = True
        N['src'] = [p[0] for p in P]; Q.append(N); _saveQ(E, Q); _rmcsv(E, nid)
        by = {}
        for a, _b in P:
            try: z = os.path.getsize(a)
            except OSError: z = 0
            by[_disk(a)] = by.get(_disk(a), 0) + z
        G['est'][nid] = {'n': len(P), 'b': sum(by.values()), 'by': by, 'scan': False}
    E.log.w(f'🚛 第 {jid} 筆失敗的 {len(P)} 個檔重試 → 第 {nid} 筆'); _kick(E)
    return {'ok': True, 'message': f'失敗的 {len(P)} 個檔排成第 {nid} 筆'}


def _run(E, J, L):
    jid = J['id']; mode = J['mode']; final = ('fail', '出錯'); D = _Dst(); dirs = set(); RC = _Rec(E, jid); L.setdefault('ren', []); VF = []
    same_disk = mode == 'move' and all(_disk(s) == _disk(J['dst']) for s in J['src'])
    clr = bool(J.get('clear')); has = None; ndup = 0; bdup = 0
    def base_(s):                                                                # 🧹 選的目標就是同名的那個資料夾（E:\\照片 → N:\\照片）：直接併進去，不要多一層
        b = os.path.basename(s.rstrip('\\/')) or s[:1]
        return '' if clr and os.path.isdir(s) and os.path.basename(J['dst'].rstrip('\\/')).lower() == b.lower() else b
    try:
        pace = _Pace(L, int(J.get('cap') or 0)); Qf = queue.Queue(maxsize=20000); todo = []
        if clr: L['msg'] = '🧹 先看目標有哪些檔…'; has = _Has(J['dst'], L, J['src'])
        for s in ([] if J.get('pairs') else J['src']):                           # 同一顆硬碟上搬移整個資料夾：直接改位置
            t = os.path.join(J['dst'], os.path.basename(s.rstrip('\\/')) or s[:1])
            if same_disk and not clr and not os.path.exists(t) and not (J.get('ex') or {}).get(s) and not J.get('junk'):   # V0.7.02 有取消勾選／跳過雜檔：不能整包改位置
                try:
                    os.makedirs(J['dst'], exist_ok=True); es = _G(E)['est'].get(jid) or {}
                    os.rename(s, t); L['done_n'] += 1; L['msg'] = f'同一顆硬碟：直接改位置 {os.path.basename(t)}'; RC.w('直接改位置', s, t)
                    if not es.get('scan') and len(J['src']) == 1: L['done_b'] = L['total_b'] = es.get('b') or 0
                    continue
                except OSError: pass
            todo.append(s)

        def scan():
            try:
                for a, b in (J.get('pairs') or []):                              # V0.6.88 只重試失敗的：一對一對給
                    if L['stop']: break
                    try: z = os.path.getsize(a)
                    except OSError: continue
                    L['total_n'] += 1; L['total_b'] += z; Qf.put((a, b, z))
                for s in todo:
                    if L['stop']: break
                    if os.path.isfile(s):
                        try: z = os.path.getsize(s)
                        except OSError: continue
                        L['total_n'] += 1; L['total_b'] += z; Qf.put((s, os.path.join(J['dst'], os.path.basename(s)), z)); continue
                    base = base_(s)
                    for p, rel, z in _walk(s, (J.get('ex') or {}).get(s), J.get('junk')):
                        if L['stop']: break
                        L['total_n'] += 1; L['total_b'] += z; Qf.put((p, os.path.join(J['dst'], base, rel, os.path.basename(p)), z))
            finally: L['scan'] = False; Qf.put(None)
        th = threading.Thread(target=scan, name=f'VsXferScan{jid}', daemon=True); th.start()
        last_h = 0; L['msg'] = '傳送中'
        while True:
            it = Qf.get()
            if it is None: break
            if not _wait(L) or not _yield(E, J, L, pace): break
            src, dst, sz = it; L['cur'] = src; L['cur_sz'] = sz; L['cur_b'] = 0
            now = time.time()
            if now - last_h > 0.5: L['hist'].append((now, L['done_b'])); last_h = now; _spd(L)
            try:
                if clr:
                    p_ = has.find(src, sz, dst, L)
                    if p_: _rm(src); _followed(src, p_); dirs.add(os.path.dirname(src)); ndup += 1; bdup += sz; L['skip'] += 1; L['done_b'] += sz; RC.w('目標已經有', src, p_, sz, '內容一模一樣，刪了來源'); continue
                D.mk(os.path.dirname(dst)); have = D.size(dst)
                if same_disk and have is None:
                    os.rename(src, dst); D.add(dst, sz); L['done_n'] += 1; L['done_b'] += sz; dirs.add(os.path.dirname(src)); RC.w('直接改位置', src, dst, sz)
                    if clr: _followed(src, dst)
                    continue
                d0 = dst
                if have == sz:
                    if mode == 'move':
                        if _same(src, dst, sz): _rm(src); dirs.add(os.path.dirname(src)); L['skip'] += 1; L['done_b'] += sz; RC.w('跳過', src, dst, sz, '目標已經有一樣的（刪了來源）'); continue
                        dst = D.free(dst)
                    else: L['skip'] += 1; L['done_b'] += sz; RC.w('跳過', src, dst, sz, '目標已經有同名同大小'); continue
                elif have is not None and have >= 0 and J.get('conflict') == 'newer':            # V0.7.12 同名不同大小：來源比較新才蓋過去，不然跳過
                    try: newer = os.path.getmtime(src) > os.path.getmtime(dst) + 2
                    except OSError: newer = False
                    if not newer: L['skip'] += 1; L['done_b'] += sz; RC.w('跳過', src, dst, sz, '目標的比較新（同名不同大小）'); continue
                    RC.w('蓋過去', src, dst, sz, '來源比較新')
                elif have is not None: dst = D.free(dst)
                _copy(src, dst, sz, L, pace); D.add(dst, sz); L['done_n'] += 1
                if dst != d0:
                    RC.w('改名', src, dst, sz, f'目標已經有不一樣的 {os.path.basename(d0)}')
                    if len(L['ren']) < 300: L['ren'].append([src, dst])
                    L['nren'] = L.get('nren', 0) + 1
                if mode == 'move':
                    if os.path.getsize(dst) == sz and (sz <= SMALL or _same(src, dst, sz)):
                        _rm(src); dirs.add(os.path.dirname(src)); dst == d0 and RC.w('搬好', src, dst, sz)
                        if clr: _followed(src, dst)
                    else: L['fail'].append([src, '複製完對不上，來源留著', dst]); RC.w('失敗', src, dst, sz, '複製完對不上，來源留著')
                elif dst == d0: RC.w('複製好', src, dst, sz)
                if J.get('verify') and mode == 'copy' and len(VF) < 500000: VF.append((src, dst, sz))
            except InterruptedError:                                             # V0.7.10 停止：大檔寫到一半的留著，下次按繼續從那裡接
                if sz <= SMALL:
                    try: os.remove(dst + '.sortcut_part')
                    except Exception: pass
                break
            except Exception as ex:
                L['fail'].append([src, str(ex)[:200], dst]); E.log.w(f'🚛 搬不了 {src}：{ex}'); RC.w('失敗', src, dst, sz, str(ex)[:200])
                for x_ in ('.sortcut_part', '.sortcut_part.pos'):
                    try: os.remove(dst + x_)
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
        vmsg = ''
        if clr:
            left = sum(1 for x in todo for _p in (_walk(x) if os.path.isdir(x) else [x] if os.path.exists(x) else []))
            vmsg = f"；🧹 目標已經有的 {ndup:,} 個刪了來源（空出 {bdup / 1e9:.2f} GB）、搬過去 {L['done_n']:,} 個；" + ('來源清空了' if not left else f'來源還剩 {left:,} 個檔')
        if VF and not stopped:                                                   # V0.7.05 ✔ 複製完再抽查一次（頭中尾各 64 KB）
            bad = 0; t_ = time.time()
            for i, (a, b, z) in enumerate(VF):
                tv_ = time.time()
                if not (os.path.isfile(b) and os.path.getsize(b) == z and (z <= SAMPLE * 3 and open(a, 'rb').read() == open(b, 'rb').read() or z > SAMPLE * 3 and _same(a, b, z))):
                    bad += 1; L['fail'].append([a, '抽查：目標的內容跟來源不一樣', b]); RC.w('抽查不一樣', a, b, z)
                _breath(L, min(z, SAMPLE * 3), time.time() - tv_)
                if time.time() - t_ > 0.5: t_ = time.time(); L['msg'] = f'✔ 抽查中 {i + 1:,}／{len(VF):,}'; L['note'] = ''
            vmsg = f"；✔ 抽查 {len(VF):,} 個" + (f"、⚠ {bad} 個不一樣" if bad else '都一樣')
        el = time.time() - L['t0']
        msg = (('⏹ 停了：' if stopped else '⚠ 做完了（有失敗）：' if L['fail'] else '✅ 好了：') + f"{L['done_n']:,} 個檔、{L['done_b'] / 1e9:.2f} GB、{el / 60:.1f} 分鐘"
               + (f"、平均 {L['done_b'] / max(1, el) / 1e6:.0f} MB/s" if el > 1 else '') + (f"；跳過 {L['skip']:,}（目標已經有）" if L['skip'] and not clr else '') + (f"；失敗 {len(L['fail'])}" if L['fail'] else '') + vmsg)
        final = ('stop' if stopped else 'fail' if L['fail'] else 'done', msg)
        E.log.w(f'🚛 第 {jid} 筆：' + msg + f"（硬碟塞住降速 {pace.slow_n} 次、寫進去最久 {pace.lat_max:.1f} 秒、最後限速 {L.get('lim') or '不限'}；{','.join(J.get('disks') or [])}）")
    except Exception as ex:
        final = ('fail', f'出錯：{ex}'); E.log.err('🚛 穩定搬檔')
    finally:
        if final[0] == 'fail': _event(E, 'fail', f'⚠ 穩定搬檔第 {jid} 筆有失敗：{final[1]}')
        RC.close(); L['stop'] = True; L['run'] = False; L['pause'] = False; L['cur'] = ''; L['msg'] = final[1]; L['t1'] = time.time(); L['scan'] = False
        _set_state(E, jid, *final, res={'skip': L.get('skip', 0), 'nren': L.get('nren', 0), 'ren': L.get('ren', [])[:50], 'fail': (L.get('fail') or [])[:200],
                                        'done_n': L.get('done_n', 0), 'done_b': L.get('done_b', 0), 'total_b': L.get('total_b', 0), 'total_n': L.get('total_n', 0), 'el': round(time.time() - L['t0']), 'spd': _thin(L.get('spd') or [], 240)})


def _sample():
    """Windows 計數器（SortCut 本來就每 2 秒在量）：{'G:': 忙碌%}、{'G:': (讀, 寫 B/s)}."""
    try:
        import vs_yield
        y = vs_yield.get(); s = (y.sample or {}) if y is not None else {}
        if y is not None and time.time() - float(getattr(y, 't', 0) or 0) > 15: return {}, {}   # V0.6.86 量測停了（太舊）不拿來用
        return s.get('disk') or {}, s.get('disk_rw') or {}
    except Exception: return {}, {}


_LB = {}


def _label(E, X, p):
    """V0.6.86 硬碟卷標（例如「4TB 資料」），1 分鐘快取."""
    c = _LB.get(X)
    if c and time.time() - c[0] < 60: return c[1]
    try: lb = type(E).vol_label(p) if hasattr(type(E), 'vol_label') else ''
    except Exception: lb = ''
    _LB[X] = (time.time(), lb or ''); return lb or ''


def view_fast(E, wait=0.0):
    """V0.9.17 給電腦版畫面用：問硬碟的在背景做，畫面只拿上一次的（硬碟 100% 時，問一句剩多少空間都可能要好幾秒）. wait＝最多等幾秒拿新的."""
    G = _G(E); V = G.setdefault('vf', {'busy': False, 'again': False, 'r': None, 'ev': threading.Event(), 'lk': threading.Lock()})

    def go():
        while True:
            V['again'] = False
            try: V['r'] = view(E)
            except Exception: E.log.err('🚛 搬檔狀態')
            with V['lk']:
                if not V['again']: V['busy'] = False; V['ev'].set(); return
    with V['lk']:
        V['ev'].clear(); V['again'] = V['busy']
        if not V['busy']: V['busy'] = True; threading.Thread(target=go, name='VsXferView', daemon=True).start()
    if wait: V['ev'].wait(wait)
    return V['r']


def view(E):
    G = _G(E); C = _draft(E); now = time.time()
    out = {'ok': True, 'draft': {'src': C.get('src', []), 'dst': C.get('dst', ''), 'mode': C.get('mode', 'copy'), 'clear': bool(C.get('clear')), 'cap': C.get('cap', 0), 'junk': bool(C.get('junk')), 'verify': bool(C.get('verify')), 'conflict': C.get('conflict') or 'rename'}, 'jobs': [], 'disks': [],
           'after': _CE(E).cfg.get('xfer_after') or '', 'win': os.name == 'nt', 'sched': _CE(E).cfg.get('xfer_sched') or '', 'watch': [{'src': w['src'], 'dst': w['dst'], 'mode': w.get('mode'), 'on': bool(w.get('on')), 'n': w.get('n', 0), 'last': w.get('last')} for w in watches(E)], 'routes': [{'name': r['name'], 'n': len(r['src']), 'dst': r['dst'], 'mode': r.get('mode')} for r in routes(E)]}
    DR = G.setdefault('dr', {}); it = []; act = _active(E)
    for x in C.get('src', []):
        if x not in DR: _dscan(E, x)
        R = DR.get(x) or {}; exl = (C.get('ex') or {}).get(x) or []; en, eb = _exsum(E, x, exl) if exl else (0, 0)
        it.append({'p': x, 'n': R.get('n', 0) - en, 'd': R.get('d', 0), 'b': R.get('b', 0) - eb, 'off_n': en, 'off_b': eb, 'nex': len(exl), 'scan': R.get('scan', True),
                   'ok': R.get('ok', True), 'isdir': R.get('isdir', True), 'dup': _dup(x, act, x, {_nc(y) for y in exl})})
    sm = {'n': sum(i['n'] for i in it), 'd': sum(i['d'] for i in it), 'b': sum(i['b'] for i in it), 'scan': any(i['scan'] for i in it), 'ndup': sum(1 for i in it if i['dup'])}
    if C.get('dst'):
        p = C['dst']
        while p and not os.path.exists(p): p = os.path.dirname(p)
        try: u = shutil.disk_usage(p); sm['free'] = u.free; sm['short'] = sm['b'] > u.free and not (C.get('mode') == 'move' and all(_disk(i['p']) == _disk(C['dst']) for i in it))
        except Exception: pass
    out['draft']['items'] = it; out['draft']['sum'] = sm
    Q = _Q(E); DK = {}; path = {}
    nd = lambda X: DK.setdefault(X, {'X': X, 'send': 0, 'recv': 0, 'n_job': 0, 'run': 0, 'r_rate': 0.0, 'w_rate': 0.0})
    for j in Q:
        L = G['live'].get(j['id']) or {}; v = dict(j); es = G['est'].get(j['id']) or {}
        for k in LIVE:
            if k in L: v[k] = L[k]
        if j['state'] == 'run' and L.get('msg') and L.get('run'): v['msg'] = L['msg']
        RS = j.get('res') or {}; FL = L.get('fail') or RS.get('fail') or []
        v['fail'] = FL[-30:]; v['nfail'] = len(FL); v['nren'] = L.get('nren', RS.get('nren', 0)); v['ren'] = (L.get('ren') or RS.get('ren') or [])[:30]
        v.pop('res', None); v.pop('pairs', None); v['nsrc'] = len(j['src']); v['src'] = j['src'][:5]   # V0.6.94 一對一對的可能上萬個
        if not L and RS:
            for k in ('skip', 'done_n', 'done_b', 'total_b', 'total_n', 'el'): v[k] = RS.get(k, 0)
        v['csv'] = os.path.exists(_csv_path(E, j['id'])); v['spd'] = _thin(L.get('spd') or RS.get('spd') or [], 240)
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
                if k['state'] in ('run', 'wait') and not k.get('aft'): ahead |= set(k.get('disks') or [])
            hit = ahead & set(j.get('disks') or []) if not j.get('aft') else ()
            v['msg'] = f"等 {','.join(sorted(hit))} 那顆硬碟（前面那筆做完就開始）" if hit else (j.get('msg') if str(j.get('msg') or '').startswith(('等 ', '🕑', 'SortCut 剛')) else '排隊中')
        out['jobs'].append(v)
        sd = j.get('sd') or sorted({_disk(s) for s in j['src'][:50]}); dd = j.get('dd') or _disk(j['dst'])
        for s in j['src'][:5]: path.setdefault(_disk(s), s)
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
        R['name'] = X if len(X) <= 3 else (os.path.dirname(path.get(X, '')) or X); R['label'] = _label(E, X, p)
        if R['busy'] is None and R.get('rd') is None: R['own'] = True                                   # 量不到 Windows 計數器：只用自己傳的速度
        R['short'] = R.get('free') is not None and R['recv'] > R['free']
        out['disks'].append(R)
    return out
