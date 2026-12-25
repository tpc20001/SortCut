"""🚦 效能調度中心：SortCut 這邊的接法（V0.9.13 起照「公版 v3」；中央在 1060 的 TikLive）.

跟中央講話的是公版客戶端 sched_client.py（TikLive 發的，三套軟體同一個檔，不要改它）；這個檔只負責：
- 把 SortCut 現在在做什麼整理成動作清單、把設定（網址、金鑰）交給公版客戶端
- 給 AI 大腦、跳舞、轉檔問的幾個小函式（gate、share、unload、cpu、resp、peer）：只看記憶體裡最近一次的回答，不會等網路
沒貼網址和金鑰＝不啟用；中央 20 秒沒回、或調度關著 → resp() 是 None＝照原本的方式跑（budget.json、握手，只當保底）.
V0.9.15：每個功能單獨聽中央的先停／放行／順位；舊的 Lv 和效能拉桿畫面都拿掉了（回報 ui 3）.
隱私：回報只有數字、動作名稱、狀態. 金鑰和帶金鑰的網址只在這台記憶體和設定裡，不寫進 LOG、不傳給畫面以外的地方、不跟著硬碟走.
"""
import re
import sys
import time
import urllib.parse

import sched_client as SC

DEAD = 20.0
ACTS = (('dance', '跳舞分析', 'compute'), ('ai_brain', 'AI 大腦', 'compute'), ('cut', '剪片／合併', 'cpu'), ('xfer', '搬檔', 'cpu'), ('to480', '轉 480p', 'encode'), ('conv', '轉檔', 'encode'),
        ('slim', '影片瘦身', 'encode'), ('smooth', '精華轉順滑版', 'encode'), ('thumb', '預覽圖', 'cpu'), ('tidy', '整理（比對、檢查）', 'cpu'))      # id 定了就不要改（順位是認它的）；排的順序＝同順位時的先後
BGK = {'conv': 'conv', 'thumb': 'thumb', 'probe': 'thumb', 'cut': 'cut', 'slim': 'slim', 'enc': 'slim'}      # 後台的種類 → 中央的 id
TIDY = ('meta', 'hash', 'health', 'repair', 'ana'); DROP = 600.0                 # 先停超過 10 分鐘：顯示卡還出來
ACT2 = (('dance_b', '跳舞（第二張卡）', 'cpu'), ('brain_b', 'AI 大腦（第二張卡）', 'cpu'))     # V0.9.12 兩張卡：第二張上的工作跟中央管的那張卡無關 → 報成不佔顯示卡，有人要整張 3060 時照樣跑
MACH = ('1060', '3060', '4080')
S = sys.__dict__.setdefault('_vs_sched', {})                                    # 熱更新後還是同一份
for _k, _v in (('D', None), ('E', None), ('hold', {}), ('go', {}), ('eta', {}), ('me', ''), ('kick', 0.0), ('mode', ''), ('h0', {})): S.setdefault(_k, _v)
GEN = object()


# ---------------------------------------------------------------- 設定
def urls(E):
    """中央網址（可以填好幾個，照順序試）；https 的 9060 後面自動補一個 http 9061 備用."""
    out = []
    for x in re.split(r'[\s,，、;；]+', str(E.cfg.get('sched_url') or '')):
        if not x: continue
        try: u = urllib.parse.urlsplit(x if '://' in x else 'https://' + x)
        except ValueError: continue
        if u.scheme not in ('http', 'https') or not u.hostname: continue
        try: pt = u.port
        except ValueError: continue
        h = f'[{u.hostname}]' if ':' in u.hostname else u.hostname; b = f'{u.scheme}://{h}' + (f':{pt}' if pt else '')
        if b not in out: out.append(b)
        if u.scheme == 'https' and pt == 9060 and f'http://{h}:9061' not in out: out.append(f'http://{h}:9061')
    return out[:6]


def _key(E): return str(E.cfg.get('sched_secret') or '')


def ready(E): return bool(_key(E) and urls(E)) and E.cfg.get('sched_on') is not False


def setup(E, d):
    """設定頁存：網址、金鑰（空白＝不改）、開關."""
    if d.get('url') is not None:
        old = E.cfg.get('sched_url'); E.cfg.set('sched_url', str(d['url']).strip()[:400])
        if str(d['url']).strip() and not urls(E): E.cfg.set('sched_url', old or ''); return {'ok': False, 'message': '網址看不懂，要像 https://…:9060/ 這樣'}
    k = re.sub(r'\s+', '', str(d.get('key') or ''))
    if k:
        if not re.fullmatch(r'[0-9a-f]{32,64}', k): return {'ok': False, 'message': '金鑰看起來不對（要從調度 App 按「🔑」複製整串）'}
        E.cfg.set('sched_secret', k)
    if d.get('on') is not None: E.cfg.set('sched_on', bool(d['on']))
    if d.get('forget'): E.cfg.set('sched_secret', '')
    if d.get('me') in ('',) + MACH: E.cfg.set('sched_me', d['me']); S['me'] = ''
    start(E, force=True)
    if not ready(E): return {'ok': True, 'message': '存好了（網址和金鑰都有才會開始連）'}
    return {'ok': True, 'message': '存好了，正在連中央…'}


def me(E):
    """我是哪一台：使用者指定 → 顯示卡名稱（只認 1060／3060／4080：插了第二張卡也不會認錯）→ 電腦名稱."""
    v = str(E.cfg.get('sched_me') or '')
    if v: return v
    if S['me']: return S['me']
    n = ''
    try:
        g = str(((getattr(getattr(E, 'perf', None), 'gpu', None) or {}).get('name')) or '')
        n = next((x for x in re.findall(r'\d{4}', g) if x in MACH), '')
        if not n: import vs_gpus; n = vs_gpus.machine()                          # V0.9.11 主要那張看不出來：看另一張
    except Exception: pass
    if not n:
        import socket
        n = {'DESKTOP-797CHJD': '1060', 'THE_TOWER_3060': '3060', 'LAPTOP-ACTDRP6N': '4080'}.get(socket.gethostname().upper(), '')
    if n: S['me'] = n
    return n or 'PC'


# ---------------------------------------------------------------- 給其他地方問的（只看記憶體，馬上回）
def resp():
    """中央最近一次的回答；沒設定、超過 20 秒沒連上、或調度關著（只看）→ None＝照原本的方式跑."""
    D = S.get('D')
    try: return D.r if D is not None and D.mode() == 'central' and isinstance(D.r, dict) else None
    except Exception: return None


def _a(aid):
    r = resp(); a = r.get('actions') if r else None; a = a.get(aid) if isinstance(a, dict) else None
    return a if isinstance(a, dict) else None


def peer(app):
    """同一台的另一套（例如 TikLive）也接上中央了 → 不要再用舊的「一人一半」."""
    r = resp(); return bool(r and isinstance(r.get('peers'), list) and app in r['peers'])


def managing(): return resp() is not None


def _why(aid):
    try: t = S['D'].reason(aid)
    except Exception: t = ''
    return '🚦 ' + (t or '調度中心：先讓別的軟體用') + ('（到效能調度按「放行」就會接著做）' if '先停' in t else '（輪到時自己接著做）')


def _held(aid):
    """使用者按了「先停」：記下從什麼時候開始."""
    try: h = S['D'].held(aid)
    except Exception: h = False
    if h: S['h0'].setdefault(aid, time.time())
    else: S['h0'].pop(aid, None)
    return h


def bgw(aid, work=False):
    """轉檔、CPU 類的（不用先問，中央只會叫它先停）：現在可以開新的一件嗎？'' ＝可以. work＝手上真的有工作在等（回報「在等」用）."""
    a = _a(aid)
    if a is None or a.get('go') is not False: S['h0'].pop(aid, None); S['hold'].pop(aid, None); return ''
    _held(aid)
    if work: S['hold'][aid] = time.time()
    return _why(aid)


def kind(k):
    """後台總控制的那一種，現在有沒有被中央叫停."""
    return bgw(BGK[k]) if k in BGK else ''


def limit(aid):
    """V0.9.17 中央給的速度上限（MB/s；0＝沒限）：回答裡那個動作的 limit."""
    try: return max(0, min(5000, int((_a(aid) or {}).get('limit') or 0)))
    except (TypeError, ValueError): return 0


def _xfer(E):
    """🚛 穩定搬檔：在傳幾個、多快."""
    G = E.__dict__.get('_xferG'); X = sys.modules.get('vs_xfer')
    L = [x for x in list((G or {}).get('live', {}).values()) if x.get('run') and not x.get('pause')]
    if not L or X is None: return None
    v = X.ev_state(E) or {}; n = sum(int(x.get('done_n') or 0) + int(x.get('skip') or 0) for x in L); t = sum(int(x.get('total_n') or 0) for x in L)
    return {'p': 100.0 * n / t if t else None, 'note': f'{n}/{t} 個', 'now': float(v.get('rate') or 0), 'cap': min([X._cap(x) for x in L if X._cap(x)] or [0])}


def ask(aid):
    """主要那張卡的 AI 要先問過；第二張卡的（dance_b、brain_b）只看有沒有被按先停."""
    return gate(aid) if aid in ('dance', 'ai_brain') else bgw(aid, True)


def gate(aid):
    """這個動作現在可以跑嗎：'' ＝可以；其他＝為什麼要等. 要開工、或跑到一半，都每秒問一次就好."""
    r = resp(); now = time.time()
    if r is None: S['go'][aid] = now; S['hold'].pop(aid, None); S['h0'].pop(aid, None); return ''
    _held(aid)
    a = _a(aid); why = ''; ask = False
    if a is None or S['D'].acked.get(aid) not in ('wait', 'run'):
        why = '🚦 先問一下調度中心'; ask = now - S['kick'] > 1
    elif a.get('go') is False: why = _why(aid)
    if why:
        S['hold'][aid] = now
        if ask: S['kick'] = now; S['D'].poke()                                   # 不等 5 秒，馬上去問（要先記下「在等」再叫）
    else: S['go'][aid] = now; S['hold'].pop(aid, None)
    return why


def finishing(aid, sec):
    """快做完了、讓它做完：告訴中央還要幾秒."""
    S['go'][aid] = time.time(); S['eta'][aid] = (time.time(), max(1.0, float(sec)))


def share(aid):
    """可以用這張顯示卡幾 %；None＝中央沒在管."""
    a = _a(aid)
    if a is None: return None
    try: return max(1.0, min(100.0, float(a.get('share') if a.get('share') is not None else 100)))
    except (TypeError, ValueError): return None


def unload(aid):
    """要把模型從顯示卡放掉嗎：中央說要、或「先停」超過 10 分鐘."""
    a = _a(aid); return bool(a and a.get('go') is False and (a.get('unload') or time.time() - S['h0'].get(aid, 9e18) > DROP))


def cpu():
    """這套軟體在這台可以用幾 % 的 CPU；None＝中央沒在管."""
    r = resp()
    try: return max(5.0, min(100.0, float(r['cpu_share']))) if r and r.get('cpu_share') is not None else None
    except (TypeError, ValueError): return None


# ---------------------------------------------------------------- 回報
def _dual():
    try: import vs_dual as U; return U if U.active() else None
    except Exception: return None


def _doing(E):
    """現在在做什麼：{id: (有沒有工作, 進度, 說明)}；只看記憶體，不碰硬碟、不碰資料庫."""
    o = {}; D = sys.modules.get('vs_dance')
    if D is not None:
        try:
            J = D.S['job']; H = D.HS.get('sc') or {}; on = bool(D.HS.get('scs')); n = (D._LB.get('v') or {}).get('n')
            if J.get('run') and J.get('cur'): o['dance'] = (True, J.get('pct'), f'剩 {n} 支' if n else '')
            elif on: o['dance'] = (True, H.get('pct'), f"幫忙算 {H.get('n', 0)} 支")
        except Exception: pass
        try:
            L = list(D.PXJ.values())
            if L: o['to480'] = (True, sum(float(x.get('pct') or 0) for x in L) / len(L), f'同時 {len(L)} 支')
        except Exception: pass
        try:
            if D.SMQ.get('run'): a, b = int(D.SMQ.get('done') or 0), int(D.SMQ.get('left') or 0); o['smooth'] = (True, 100.0 * a / max(1, a + b), f'剩 {b} 支')
        except Exception: pass
    try:
        G = getattr(sys, '_vs_b2G', None) or {}; j = (G.get('ev') or {}).get('job') or {}; lb = (G.get('ev') or {}).get('lab') or {}
        if j.get('run') and j.get('phase') in ('photos', 'videos') and j.get('state') != 'retry':
            d, l_ = int(j.get('done') or 0), int(j.get('left') or 0); o['ai_brain'] = (True, 100.0 * d / (d + l_) if d + l_ else None, f'剩 {l_}')
        elif lb.get('run') and G.get('w') is not None and G['w'].alive(): o['ai_brain'] = (True, None, '分析')
    except Exception: pass
    U = _dual()
    if U:
        try:
            m = U.main_()['id']; J2 = [w for w in list((D.S.get('jw') or {}).values()) if isinstance(w, dict) and w.get('cur')] if D is not None else []
            if J2 and 'dance' in o:
                x = o.pop('dance'); a = [w for w in J2 if w.get('_gid') in ('', None, m)]; b = [w for w in J2 if w not in a]
                if a: o['dance'] = x
                if b: o['dance_b'] = (True, sum(float(w.get('pct') or 0) for w in b) / len(b), f'同時 {len(b)} 支')
            if 'ai_brain' in o and (G.get('gid') or m) != m:
                o['brain_b'] = o['ai_brain']
                if not G.get('c2on'): o.pop('ai_brain')
        except Exception: pass
    try:
        x = _xfer(E)
        if x: o['xfer'] = (True, x['p'], x['note'])
    except Exception: pass
    F = getattr(sys.modules.get('fc_app'), 'ENG', None)
    if F is not None:
        try:
            s = getattr(getattr(F, 'slim', None), 'st', None) or {}
            if s.get('run') and str(s.get('cur') or '')[:1] not in ('⏳', '🌙'): a, b = int(s.get('n') or 0), int(s.get('total') or 0); o['slim'] = (True, None, f'第 {a}/{b} 部')
            n = sum(int(F.bg_running(k) or 0) for k in TIDY)
            if n: o['tidy'] = (True, None, f'同時 {n} 件' if n > 1 else '')
        except Exception: pass
    for aid, k in (('conv', 'conv'), ('cut', 'cut'), ('thumb', 'thumb')):
        try:
            n = int(E.bg_running(k) or 0)
            if n: o[aid] = (True, None, f'同時 {n} 件' if n > 1 else '')
        except Exception: pass
    return o


def _queued(E, aid):
    """被叫停的時候才問：後面真的還有工作在排嗎（在回報的那條背景線上，不是畫面）."""
    try:
        if aid == 'cut': return bool(E.cut_q)
        if aid == 'conv': return E.db.one('SELECT 1 FROM files WHERE cv_state=1 AND missing=0 LIMIT 1') is not None
        if aid == 'thumb': return E.db.one('SELECT 1 FROM files WHERE th_state=0 AND probed=1 AND has_v=1 AND missing=0 AND length(arch)=0 LIMIT 1') is not None
        if aid == 'tidy': return bool((E.fc_bg() or {}).get('hold'))
    except Exception: pass
    return False


def _state(aid, busy, now):
    """跑／等／沒事：最近 4 秒有拿到「可以」＝在跑；問了被擋＝在等."""
    h = now - S['hold'].get(aid, 0) < 15; g = now - S['go'].get(aid, 0) < 4
    if h and not g: return 'wait'
    return 'run' if busy else 'idle'


def _sys(E):
    o = {}; P = getattr(E, 'perf', None); Y = None
    try: import vs_yield; Y = vs_yield.get()
    except Exception: pass
    try:
        for k, v in (('cpu', getattr(P, 'cpu', None)), ('ram', getattr(P, 'ram', None))):
            if v is not None: o[k] = round(float(v))
        g = getattr(P, 'gpu', None) or {}
        if g.get('util') is not None: o['gpu'] = round(float(g['util']))
        if g.get('mem_t'): o['vram'] = [round(float(g['mem']) / 1024, 1), round(float(g['mem_t']) / 1024, 1)]
    except Exception: pass
    s = getattr(Y, 'sample', None) or {}
    try: o['disk'] = [{'n': str(k)[:1], 'busy': round(float(v))} for k, v in sorted((s.get('disk') or {}).items())][:12]
    except Exception: pass
    use = {k: round(float(s[k + '_vs']), 1) for k in ('cpu', 'gpu') if s.get(k + '_vs') is not None}
    return o, use


def actions(E):
    """公版客戶端每次回報前來拿：這套「所有」的動作，沒在跑的報 idle."""
    now = time.time(); W = _doing(E); acts = []
    for aid, lab, kind in ACTS + (ACT2 if _dual() else ()):
        b, p, note = W.get(aid) or (False, None, ''); st = _state(aid, b, now)
        if st == 'idle' and bgw(aid) and _queued(E, aid): st = 'wait'
        a = {'id': aid, 'label': lab, 'kind': kind, 'state': st}
        if p is not None and b: a['prog'] = round(max(0.0, min(100.0, float(p))))
        if note and b: a['note'] = note[:24]
        if aid == 'xfer':                                                         # V0.9.17 可以調速度的功能：現在幾 MB/s、上限多少（0＝自動）
            try: x_ = _xfer(E) or {}; a['limit'] = {'unit': 'MB/s', 'now': round(x_.get('now') or 0, 1), 'cap': int(x_.get('cap') or 0), 'set': [0, 10, 25, 50, 100, 200]}
            except Exception: pass
        e = S['eta'].get(aid)
        if e and now - e[0] < 6 and st == 'run': a['eta_s'] = round(e[1])
        acts.append(a)
    _tell(E); return acts


def _tell(E):
    """連上、斷線、調度打開關掉：變了才寫一行 LOG."""
    D = S.get('D'); m = D.mode() if D is not None else 'off'
    if m == S['mode']: return
    old = S['mode']; S['mode'] = m
    t = {'central': '照中央給的份量跑', 'view': '連著，調度關著（只看、照原本的方式跑）', 'fallback': f"{D.why or '連不到中央'} → 先照原本的方式跑，會一直重試" if D is not None else '', 'off': '沒設定'}[m]
    if old or m != 'fallback': E.log.w(f'🚦 效能調度（這台是 {me(E)}）：{t}')


def _idle():
    try: import app_handshake; return app_handshake.idle_seconds()
    except Exception: return None


class _D(SC.Dispatch):
    """公版客戶端一字不改；回報多帶一欄 use（規格 14.3）：整套連子程式用了整台的幾 % CPU、顯示卡."""
    def report(self):
        d = super().report()
        try:
            import vs_yield; y = vs_yield.get(); u = _sys(S['E'])[1]
            if u and y is not None and time.time() - float(getattr(y, 't', 0) or 0) < 15: d['use'] = u
        except Exception: pass
        return d


def start(E, ver=None, force=False):
    """開程式、熱更新、存設定時叫；設定沒變、已經在跑就不動；沒設定就不開線."""
    if ver: S['ver'] = str(ver).lstrip('Vv')
    D = S.get('D'); sig = (tuple(urls(E)), hash(_key(E)), me(E), ready(E)); S['E'] = E
    if D is not None and not force and S.get('gen') is GEN and S.get('sig') == sig: return
    if not ready(E):
        if D is not None: D.stop(); S['D'] = None
        S.update(sig=sig, gen=GEN, mode=''); return
    N = _D(app='SortCut', ver='V' + str(S.get('ver') or ''), urls=urls(E), key=_key(E), actions=lambda: actions(S['E']), machine=me(E), sys_fn=lambda: _sys(S['E'])[0], idle_fn=_idle, old_ui_removed=True)
    if D is not None:
        if S.get('sig') == sig: N.r, N.ok_t, N.url, N.acked, N.peers, N.safe = D.r, D.ok_t, D.url, D.acked, D.peers, D.safe      # 熱更新：接著用剛才的回答，中間不會斷
        D.stop()
    S.update(D=N, sig=sig, gen=GEN); N.start(); N.poke()


# ---------------------------------------------------------------- 畫面（三台電腦的全貌一律開中央的公版畫面，這裡不自己畫）
def btn():
    """🚦 按鈕：{mode, tip, dot, url, icon}；網址當場算，不存."""
    D = S.get('D')
    if D is None: return {'mode': 'off', 'tip': SC.BTN['tip']['off'], 'dot': SC.BTN['dot']['off'], 'url': '', 'icon': SC.BTN['icon']}
    return D.btn()


def test(E):
    """設定頁的「測試」：每個網址通不通（不用金鑰）."""
    D = S.get('D') or SC.Dispatch('SortCut', '', [], '', list, machine='x', idle_fn=None); L = [[u, D.ping(u)] for u in urls(E)]
    return {'ok': True, 'tests': L, 'message': '還沒填網址' if not L else '✔ 連得到中央' if any(x[1] for x in L) else '✖ 都連不到：1060 的 TikLive 要 V1.5.57 以上、這台的 Tailscale 要連著'}


def view(E):
    D = S.get('D'); b = btn(); r = (D.r if D is not None and D.linked() and isinstance(D.r, dict) else None) or {}; A = r.get('actions') if isinstance(r.get('actions'), dict) else {}; lab = {a[0]: a[1] for a in ACTS + ACT2}
    g = lambda i, k: (A.get(i) if isinstance(A.get(i), dict) else {}).get(k)
    return {'ok': True, 'on': ready(E), 'sw': E.cfg.get('sched_on') is not False, 'url': str(E.cfg.get('sched_url') or ''), 'has_key': bool(_key(E)), 'me': me(E), 'me_set': str(E.cfg.get('sched_me') or ''), 'mode': b['mode'], 'tip': b['tip'], 'dot': b['dot'], 'open': b['url'],
            'cpu_share': r.get('cpu_share'), 'reserve': r.get('reserve_now'), 'def': 'http://127.0.0.1:9061' if me(E) == '1060' else 'https://desktop-797chjd.tail7f02d7.ts.net:9060',
            'mine': [{'id': i, 'label': lab.get(i, i), 'state': s, 'go': g(i, 'go'), 'share': g(i, 'share'), 'tier': g(i, 'tier') if b['mode'] == 'central' else None, 'why': g(i, 'why') if b['mode'] == 'central' else ''} for i, s in list((D.mine if D is not None else {}).items())]}
