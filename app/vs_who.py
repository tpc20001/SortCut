"""📟 誰在用 CPU／GPU（V0.8.97）.

每一件大工作一張卡：它現在真的用了整台電腦幾 % 的 CPU、顯示卡幾 %（沒在用就是 0）。
做法：把這邊開出去的程式（AI 工人、FFmpeg、tlm_ai…）照「是哪一件事開的」分組，量每一組的 CPU 時間和顯示卡用量
（Windows 的效能計數器，跟工作管理員同一個來源；量的程式借 vs_yield._Win）。
只有有人在看這一頁的時候才量（2 秒一次；30 秒沒人看自己停）→ 平常完全不佔資源、不碰畫面的執行緒。只用標準函式庫。
"""
import os, sys, time, threading

REG = sys.__dict__.setdefault('_vs_whoR', {})                                    # {pid: (哪一件, 登記時間)}：開程式的地方自己登記（熱更新後還是同一份）
ST = sys.__dict__.setdefault('_vs_whoS', {'want': 0.0, 'data': None, 'hist': {}, 'th': None})
GEN = object(); ST['gen'] = GEN                                                  # 熱更新後舊的那條量測線自己結束
EVERY = 2.0; KEEP = 30.0; HIST = 60                                              # 2 秒量一次；30 秒沒人看就停；留最近 60 次（2 分鐘）

# 固定順序（卡片位置不會跳來跳去）：(代號, 名字, 一句話說明)
CARDS = (('b2', '🧠 AI 大腦 2.0', 'AI 工人＋它抽畫面用的 FFmpeg'),
         ('dance', '💃 跳舞精華 AI（這台自己算）', 'tlm_ai 看影片找跳舞'),
         ('px', '🔵 轉 480p 給幫手', '把大影片轉小，給幫手電腦拿'),
         ('conv', '🎞 轉檔（MP4／H265／JPG）', 'SortCut 的轉檔'),
         ('smooth', '✨ 精華轉順滑版', '剪好的精華轉成好拖的版本'),
         ('thumb', '🖼 預覽圖', '影片的預覽圖'),
         ('main', '🖥 SortCut 主程式', '畫面、手機網頁、掃描檔案，加上沒列在上面的小工作'),
         ('tk', '🟣 TikLive（這台上的）', 'TikLive 和它的 AI（tlm_…）'),
         ('other', '⬜ 其他程式', '不是 SortCut、也不是 TikLive 的（瀏覽器、遊戲、ComfyUI…）'))
KEYS = tuple(c[0] for c in CARDS)
TK = ('tiklivemonitor.exe', 'tiklive.exe', 'tiklivemonitor_gui.exe')


def reg(kind, pid):
    """開了一個外面的程式：記下它算哪一件事（它底下再開的也算同一件）."""
    try:
        if len(REG) > 400:
            for k in sorted(REG, key=lambda x: REG[x][1])[:200]: REG.pop(k, None)
        REG[int(pid)] = (str(kind), time.time())
    except Exception: pass


class _Lin:
    """不是 Windows（測試用）：只量得到 CPU，量不到顯示卡."""
    def __init__(self): self.prev = {}; self.ncpu = os.cpu_count() or 1; self.hz = os.sysconf('SC_CLK_TCK') if hasattr(os, 'sysconf') else 100

    def procs(self):
        out = []
        for n in os.listdir('/proc'):
            if not n.isdigit(): continue
            try:
                s = open(f'/proc/{n}/stat', encoding='utf-8', errors='replace').read(); a = s.rindex(')'); f = s[a + 2:].split()
                out.append((int(n), int(f[1]), s[s.index('(') + 1:a].lower()))
            except Exception: pass
        return out

    def cpu_of(self, pids, now):
        tot = 0.0
        for pid in pids:
            try:
                s = open(f'/proc/{pid}/stat', encoding='utf-8', errors='replace').read(); f = s[s.rindex(')') + 2:].split(); t = (int(f[11]) + int(f[12])) / self.hz; cr = f[19]
            except Exception: continue
            p = self.prev.get(pid); self.prev[pid] = (now, t, cr)
            if p and p[2] == cr and now > p[0]: tot += max(0.0, (t - p[1]) / (now - p[0]) / self.ncpu * 100.0)
        return min(100.0, tot)

    def prune(self, alive):
        for pid in [p for p in self.prev if p not in alive]: self.prev.pop(pid, None)

    def gpu(self, groups): return None


def _meter():
    if os.name != 'nt': return _Lin()
    import vs_yield
    return vs_yield._Win()


def groups(E, P, me=None):
    """[(pid, 上一層 pid, 程式名)] → {代號: set(pid)}。沒登記的子程式算在「主程式」；不在 SortCut 底下、名字是 tiklive*／tlm_* 的算 TikLive."""
    me = me or os.getpid(); kids = {}; nm = {}
    for pid, pp, n in P: kids.setdefault(pp, []).append(pid); nm[pid] = n
    root = {}; now = time.time()
    try: items = list(REG.items())
    except RuntimeError: items = []                                              # 別條線剛好在登記：這次先不看，下次就有
    for pid, v in items:
        if pid in nm: root[pid] = v[0]
        elif now - v[1] > 20: REG.pop(pid, None)                                # 已經結束的拿掉（剛登記、還沒看到的先留著）
    try:
        w = (getattr(sys, '_vs_b2G', None) or {}).get('w')
        if w is not None and w.p is not None and w.p.poll() is None: root[w.p.pid] = 'b2'
    except Exception: pass
    for attr, k in (('cv_active', 'conv'), ('th_active', 'thumb')):
        try:
            for J in list((getattr(E, attr, None) or {}).values()):
                p = J.get('proc'); pid = getattr(getattr(p, 'p', None), 'pid', None) or getattr(p, 'pid', None)
                if pid: root[int(pid)] = k
        except Exception: pass
    G = {k: set() for k in KEYS}; G['main'].add(me); seen = {me}
    st = [(c, 'main') for c in kids.get(me, [])]
    while st:
        pid, k = st.pop()
        if pid in seen: continue
        seen.add(pid); k = root.get(pid) or ('dance' if nm.get(pid, '').startswith('tlm_ai') else k)
        if k not in G: k = 'main'
        G[k].add(pid); st += [(c, k) for c in kids.get(pid, [])]
    for pid, pp, n in P:
        if pid in seen or not (n in TK or n.startswith(('tiklive', 'tlm_'))): continue
        st = [pid]
        while st:
            x = st.pop()
            if x in seen: continue
            seen.add(x); G['tk'].add(x); st += kids.get(x, [])
    return G


class _Rest:
    """「其他所有程式」：量顯示卡時放在最後一組，前面幾組都不是的就算這裡."""
    def __contains__(self, pid): return True


def _sample(E, W):
    now = time.time(); P = W.procs(); G = groups(E, P); G.pop('other', None)
    cpu = {k: round(W.cpu_of(S, now), 1) for k, S in G.items()}
    alive = set()
    for S in G.values(): alive |= S
    W.prune(alive)
    Pf = getattr(E, 'perf', None); pg = (getattr(Pf, 'gpu', None) or {}) if Pf is not None else {}
    GG = dict(G); GG['other'] = _Rest()
    try: g = W.gpu(GG)
    except Exception: g = None
    tot = {'cpu': round(float(getattr(Pf, 'cpu', 0) or 0), 1) if Pf is not None else None, 'ram': round(float(getattr(Pf, 'ram', 0) or 0)) if Pf is not None else None,
           'gpu': pg.get('util'), 'enc': pg.get('enc'), 'dec': pg.get('dec'), 'vram': round(pg['mem']) if pg.get('mem') is not None else None, 'vram_t': round(pg['mem_t']) if pg.get('mem_t') else None,
           'temp': pg.get('temp'), 'gname': pg.get('name', ''), 'has_gpu': bool(g) or bool(pg)}
    if g:
        for k in ('gpu', 'enc', 'dec'):
            if tot.get(k) is None: tot[k] = round(float(g.get(k) or 0), 1)
    if tot['cpu'] is None: tot['cpu'] = round(min(100.0, sum(cpu.values())), 1)
    vb = (g or {}).get('vram_b') or {}; C = {}
    for k in list(G) + ['other']:
        C[k] = {'cpu': cpu.get(k, 0.0), 'gpu': round(float((g or {}).get(f'gpu_{k}') or 0), 1), 'enc': round(float((g or {}).get(f'enc_{k}') or 0), 1), 'dec': round(float((g or {}).get(f'dec_{k}') or 0), 1),
                'vram': round(vb.get(k, 0) / 1048576), 'n': len(G[k]) if k in G else 0}
    C['other']['cpu'] = round(max(0.0, (tot['cpu'] or 0) - sum(c['cpu'] for k, c in C.items() if k != 'other')), 1)   # 其他程式的 CPU＝整台的減掉認得的
    by = (g or {}).get('by'); G2 = getattr(Pf, 'gpus', None) or []
    if G2: tot['gpus'] = [{k: u.get(k) for k in ('short', 'util', 'enc', 'dec', 'mem', 'mem_t', 'temp', 'disp')} for u in G2]
    if by:                                                                       # V0.9.12 兩張卡：每一格寫用哪張、各用多少；格子上的數字＝兩張裡比較大的
        nm = {u['id']: u['short'] for u in G2}
        for k, c in C.items():
            L = [{'g': nm.get(gid, '?'), **{x: d.get(f'{x}_{k}', 0) for x in ('gpu', 'enc', 'dec')}, 'vram': round(d.get('vram_' + k, 0) / 1048576)} for gid, d in by.items()]
            for x in ('gpu', 'enc', 'dec'): c[x] = max([c[x]] + [d[x] for d in L])
            c['by'] = [d for d in L if max(d['gpu'], d['enc'], d['dec']) >= 1 or d['vram'] >= 100]
    H = ST['hist']
    for k, c in C.items():
        h = H.setdefault(k, {'cpu': [], 'gpu': []})
        h['cpu'].append(c['cpu']); h['gpu'].append(max(c['gpu'], c['enc'], c['dec']))
        del h['cpu'][:-HIST]; del h['gpu'][:-HIST]
    ST['data'] = {'t': now, 'tot': tot, 'cards': C}


def quick(E):
    """每 3 分鐘量一次（vs_daily 叫）：每一件這 3 分鐘平均用多少 CPU、這一刻用多少顯示卡 → 最近 1 小時誰用最多."""
    W = ST.get('qw')
    if W is None or ST.get('qg') is not GEN: W = ST['qw'] = _meter(); ST['qg'] = GEN
    now = time.time(); P = W.procs(); G = groups(E, P); G.pop('other', None); cpu = {k: W.cpu_of(S, now) for k, S in G.items()}
    try: g = W.gpu(G) or {}
    except Exception: g = {}
    by = {}
    if g.get('by'):                                                              # V0.9.12 分卡記
        n_ = {u['id']: u['short'] for u in getattr(getattr(E, 'perf', None), 'gpus', None) or []}
        for gid, d in g['by'].items(): by[n_.get(gid, '?')] = {k: max(float(d.get(f'{x}_{k}') or 0) for x in ('gpu', 'enc', 'dec')) for k in G}
    H = ST.setdefault('hour', []); H.append((now, {k: (round(cpu[k], 1), round(max([float(g.get(f'{x}_{k}') or 0) for x in ('gpu', 'enc', 'dec')] + [b.get(k, 0) for b in by.values()]), 1)) for k in G}, by)); H[:] = [x for x in H if now - x[0] <= 3700]


def hour():
    H = ST.get('hour') or []
    if len(H) < 3: return None
    f = lambda i: sorted(((round(sum(x[1].get(k, (0, 0))[i] for x in H) / len(H), 1), k) for k in KEYS if k != 'other'), reverse=True)[:4]
    gs = sorted({n for x in H for n in (x[2] if len(x) > 2 else {})}); per = []
    for n in gs:
        L = [x[2].get(n) or {} for x in H if len(x) > 2 and x[2]]; per.append([n, [[k, v] for v, k in sorted(((round(sum(d.get(k, 0) for d in L) / max(1, len(L)), 1), k) for k in KEYS if k != 'other'), reverse=True)[:3] if v >= 0.5]])
    return {'per': per, 'min': round((H[-1][0] - H[0][0]) / 60) + 3, 'cpu': [[k, v] for v, k in f(0) if v >= 0.5], 'gpu': [[k, v] for v, k in f(1) if v >= 0.5]}


def helpers():
    """幫手電腦（4080）現在用多少（它回報的）."""
    try:
        import vs_dance as D; o = []
        for k, v in sorted(D.HL.items()):
            if time.time() - v.get('seen', 0) >= 90: continue
            s = v.get('sys') or {}; o.append({'name': D.lab(k), 'cpu': s.get('cpu'), 'gpu': s.get('gpu'), 'enc': s.get('enc'), 'dec': s.get('dec'), 'ram': s.get('ram'), 'vram': s.get('vram'), 'x': (v.get('spd') or {}).get('x'), 'n': v.get('n')})
        return o
    except Exception: return []


def squeeze():
    """這邊的 FFmpeg 現在被壓到幾 %、是誰壓的."""
    try:
        import vs_brain2, vs_mainfirst as MF; c = vs_brain2.ff_cap()
        if c is None or c >= 100: return None
        R = MF._reg(); mf = float(R.get('until') or 0) > time.time()
        return {'cap': round(c), 'why': '🛟 主程式優先：' + str(R.get('why') or '畫面或手機剛剛卡了一下') if mf else '🤝 讓路給別的程式／🌡 控溫'}
    except Exception: return None


def _loop(E):
    try: W = _meter()
    except Exception as ex: ST['err'] = f'量不到：{type(ex).__name__}: {ex}'[:160]; return
    ST['err'] = ''
    while ST.get('gen') is GEN and time.time() - ST.get('want', 0) < KEEP:
        t0 = time.time()
        try: _sample(E, W)
        except Exception as ex: ST['err'] = f'{type(ex).__name__}: {ex}'[:160]
        time.sleep(max(0.2, EVERY - (time.time() - t0)))
    if ST.get('gen') is GEN: ST['hist'] = {}; ST['data'] = None                   # 沒人看了：下次從頭量（不留舊的數字騙人）


def _dur(sec):
    sec = int(max(0, sec)); return f'{sec} 秒' if sec < 90 else f'{round(sec / 60)} 分鐘' if sec < 5400 else f'{sec / 3600:.1f} 小時'


def _left(E, kind):
    """轉檔、預覽圖排隊還有幾個（30 秒查一次）."""
    C = ST.get('left')
    if not C or time.time() - C[0] > 30:
        try: C = ST['left'] = (time.time(), {k: max(0, int(v[1]) - int(v[0])) for k, v in E.bg_progress().items()})
        except Exception: C = ST['left'] = (time.time(), {})
    return C[1].get(kind, 0)


def _texts(E):
    """每一張卡的白話狀態：{代號: {'job': 有沒有工作要做, 'text': 一句話, 'sub': 補充}}。每一項自己 try，壞一項不影響別的."""
    T = {k: {'job': False, 'text': '', 'sub': ''} for k in KEYS}
    try:                                                                         # 🧠 AI 大腦 2.0
        import vs_brain2 as B
        j = B.job_get(E); ev = (B.G['ev'].get('job') or {}); t = B.G.get('jt'); alive = bool(t and t.is_alive()); n = B.counts_db(E) or {}
        yl = B.G.get('paused') or B.G.get('yld') or ''
        if j.get('on') and alive:
            T['b2']['job'] = True
            if ev.get('state') == 'retry': T['b2']['text'] = f"出錯了，{_dur((ev.get('until') or 0) - time.time())}後自己再試"; T['b2']['sub'] = str(ev.get('why') or '')[:90]
            elif yl and ev.get('phase') in ('photos', 'videos'): T['b2']['text'] = '在等：' + str(yl)[:60]
            else: T['b2']['text'] = '正在' + {'scan': '看有哪些檔案', 'photos': '做照片', 'videos': '做影片'}.get(ev.get('phase'), '做'); T['b2']['sub'] = str(ev.get('msg') or '')[:110]
        elif j.get('on'): T['b2']['job'] = True; T['b2']['text'] = '準備接著做'
        elif n.get('todo'): T['b2']['text'] = f"沒在建索引（還有 {n['todo']:,} 個待做，要做就到 AI 大腦 2.0 按「建索引」）"
        else: T['b2']['text'] = '沒在建索引' + (f"（{n.get('done', 0):,} 個都做好了）" if n.get('files') else '')
    except Exception: pass
    try:                                                                         # 💃 跳舞、🔵 480p、✨ 順滑版
        import vs_dance as D
        J = D.S['job']; HS = D.HS; c = D._cfg(E)
        if J.get('run'):
            T['dance']['job'] = True; n = int(J.get('n') or 0)
            T['dance']['text'] = ('在等 AI 大腦（輪流用顯示卡）' if D.TURN.get('wait') else '喘口氣中（照分到的份量）' if J.get('paused') else f'正在看 {n} 支' if n else '準備看下一支') + (f"・{round(J.get('pct') or 0)}%" if n else '')
            T['dance']['sub'] = str(J.get('cur') or '')[:90]
        elif HS.get('run'):
            sc = HS.get('sc') or {}; T['dance']['job'] = True
            T['dance']['text'] = (f"幫主電腦算：正在看 {sc.get('n', 0)} 支・{round(sc.get('pct') or 0)}%" if sc.get('on') else '幫主電腦算：在等影片傳過來'); T['dance']['sub'] = str(HS.get('cur') or '')[:90]
        else:
            T['dance']['text'] = '這台沒在算' + ('（設定成只給幫手電腦算）' if c.get('local') is False else '')
            hl = [f"{D.lab(k)} ⚡{(v.get('spd') or {}).get('x')}×" for k, v in sorted(D.HL.items()) if time.time() - v.get('seen', 0) < 90 and (v.get('spd') or {}).get('x')]
            if hl: T['dance']['sub'] = '幫手在算：' + '、'.join(hl)
        if D.PXJ:
            T['px']['job'] = True; T['px']['text'] = f"正在轉 {len(D.PXJ)} 支・平均 {round(sum(x.get('pct', 0) for x in D.PXJ.values()) / len(D.PXJ))}%"; T['px']['sub'] = f'轉好等幫手拿：{len(D.PX)} 支'
        else: T['px']['text'] = '沒在轉' + (f'（轉好等幫手拿：{len(D.PX)} 支）' if D.PX else '')
        if D.SMQ.get('run'): T['smooth']['job'] = True; T['smooth']['text'] = str(D.SMQ.get('msg') or '轉檔中')[:90]
        else: T['smooth']['text'] = '沒在轉'
    except Exception: pass
    for attr, k, w, kind in (('cv_active', 'conv', '轉', 'conv'), ('th_active', 'thumb', '做', 'thumb')):   # 🎞 轉檔、🖼 預覽圖
        try:
            A = dict(getattr(E, attr, None) or {}); pz = bool((getattr(E, 'bg_pause', None) or {}).get(kind)); held = str((getattr(E, 'bg_auto', None) or {}).get(kind) or '')
            if A:
                T[k]['job'] = True; T[k]['text'] = f'正在{w} {len(A)} 個'; T[k]['sub'] = '、'.join(str(v.get('name') or '') for v in list(A.values())[:3])[:90]; P_ = _left(E, k); T[k]['text'] += f'・排隊還有 {P_:,} 個' if P_ else ''
            else:
                P_ = _left(E, k); T[k]['sub'] = f'排隊還有 {P_:,} 個' if P_ else ''
                T[k]['text'] = ('暫停中（你按的）' if pz else f'先讓路：{held[:50]}' if held else f'沒在{w}')
        except Exception: pass
    try:
        import vs_brain2 as B
        mb = B.main_mb(); T['main']['text'] = '一直開著' + (f'・記憶體 {mb / 1024:.1f} GB' if mb else '')
    except Exception: T['main']['text'] = '一直開著'
    try:                                                                         # 🟣 TikLive
        import vs_dance as D
        tl = D.SBS.get('tl') or {}
        if tl.get('want') and time.time() - float(tl.get('t') or 0) <= 60: T['tk']['job'] = True; T['tk']['text'] = '在忙：' + ('、'.join(tl.get('kinds') or []) or '有工作')
    except Exception: pass
    return T


def view(E):
    """給網頁：整台的數字＋每張卡（CPU、顯示卡、編碼、解碼、顯卡記憶體、最近 2 分鐘、白話狀態）。叫一次＝「有人在看」，量測線會開著."""
    ST['want'] = time.time(); th = ST.get('th')
    if not (th and th.is_alive()) or ST.get('tgen') is not GEN:
        ST['gen'] = GEN; ST['tgen'] = GEN; ST['th'] = threading.Thread(target=_loop, args=(E,), name='VsWho', daemon=True); ST['th'].start()
    D = ST.get('data'); T = _texts(E); cards = []
    for k, name, what in CARDS:
        c = dict((D or {}).get('cards', {}).get(k) or {'cpu': 0, 'gpu': 0, 'enc': 0, 'dec': 0, 'vram': 0, 'n': 0}); t = T.get(k) or {}
        use = c['cpu'] >= 1 or max(c['gpu'], c['enc'], c['dec']) >= 1
        if k == 'tk' and not t.get('text'): t['text'] = '有開著' if c.get('n') else '這台沒開 TikLive'
        if k == 'other': t['text'] = ''
        c.update(k=k, name=name, what=what, text=t.get('text', ''), sub=t.get('sub', ''), state='use' if use else ('wait' if t.get('job') else 'idle'), hist=ST['hist'].get(k) or {'cpu': [], 'gpu': []})
        cards.append(c)
    return {'ok': True, 'ready': D is not None, 'win': os.name == 'nt', 'err': ST.get('err', ''), 'every': EVERY, 'tot': (D or {}).get('tot') or {}, 'cards': cards, 'sq': squeeze(), 'help': helpers(), 'hour': hour(), 't': time.time()}
