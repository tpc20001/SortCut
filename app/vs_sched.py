"""🚦 效能調度中心：SortCut 這邊的接法（V0.9.13 起照「公版 v3」；中央在 1060 的 TikLive）.

跟中央講話的是公版客戶端 sched_client.py（TikLive 發的，三套軟體同一個檔，不要改它）；這個檔只負責：
- 把 SortCut 現在在做什麼整理成動作清單、把設定（網址、金鑰）交給公版客戶端
- 給 AI 大腦、跳舞、轉檔問的幾個小函式（gate、share、unload、cpu、resp、peer）：只看記憶體裡最近一次的回答，不會等網路
沒貼網址和金鑰＝不啟用；中央 20 秒沒回、或調度關著 → resp() 是 None＝照原本的方式跑（budget.json、握手，只當保底）.
V0.9.15：每個功能單獨聽中央的先停／放行／順位；舊的 Lv 和效能拉桿畫面都拿掉了（回報 ui 3）.
V0.9.23：每個功能多報在做什麼、多快、還剩多少（vs_spd.py）；這台自己的「🚦 效能調度」頁看得到一樣的.
隱私：回報只有數字、動作名稱、狀態. 金鑰和帶金鑰的網址只在這台記憶體和設定裡，不寫進 LOG、不傳給畫面以外的地方、不跟著硬碟走.
"""
import re
import sys
import time
import urllib.parse

import sched_client as SC
import vs_spd as SP

DEAD = 20.0
ACTS = (('dance', '跳舞分析', 'compute'), ('ai_brain', 'AI 大腦', 'compute'), ('cut', '剪片、合併', 'cpu'), ('xfer', '搬檔', 'cpu'), ('to480', '轉 480p', 'encode'), ('conv', '轉檔', 'encode'),
        ('slim', '影片瘦身', 'encode'), ('smooth', '精華轉順滑版', 'encode'), ('thumb', '預覽圖', 'cpu'), ('tidy', '整理（比對、檢查）', 'cpu'))      # id 定了就不要改（順位是認它的）；排的順序＝同順位時的先後
BGK = {'conv': 'conv', 'thumb': 'thumb', 'probe': 'thumb', 'cut': 'cut', 'slim': 'slim', 'enc': 'slim'}      # 後台的種類 → 中央的 id
TIDY = ('meta', 'hash', 'health', 'repair', 'ana'); DROP = 600.0                 # 先停超過 10 分鐘：顯示卡還出來
ACT2 = (('dance_b', '跳舞（第二張卡）', 'cpu'), ('brain_b', 'AI 大腦（第二張卡）', 'cpu'))     # V0.9.12 兩張卡：第二張上的工作跟中央管的那張卡無關 → 報成不佔顯示卡，有人要整張 3060 時照樣跑
MACH = ('1060', '3060', '4080')
S = sys.__dict__.setdefault('_vs_sched', {})                                    # 熱更新後還是同一份
for _k, _v in (('D', None), ('E', None), ('hold', {}), ('go', {}), ('eta', {}), ('me', ''), ('kick', 0.0), ('mode', ''), ('h0', {}), ('ramp', {}), ('st', {}), ('qc', {}), ('f0', {})): S.setdefault(_k, _v)
GEN = object()
S.setdefault('t0', time.time()); BOOT = 20.0; RAMP = 60.0                          # 剛開：最多等 20 秒，先問有沒有被按先停；放行後第一分鐘慢慢加
KB = {}
for _k, _v in list(BGK.items()) + [(x, 'tidy') for x in TIDY]: KB.setdefault(_v, []).append(_k)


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
    return '🚦 ' + (t or '調度中心：先讓別的軟體用') + ('（到效能調度按「繼續」就會接著做）' if '先停' in t else '（輪到時自己接著做）')


def _held(aid):
    """使用者按了「先停」：記下從什麼時候開始."""
    try: h = S['D'].held(aid)
    except Exception: h = False
    if h: S['h0'].setdefault(aid, time.time())
    elif S['h0'].pop(aid, None): S['ramp'][aid] = time.time()                    # 放行：第一分鐘慢慢加
    return h


def _boot():
    """剛開程式、還沒跟中央講到話：先等一下（最多 20 秒；連不到就照跑）→ 才知道哪些被按了先停."""
    D = S.get('D')
    if D is None or D.r is not None or not D.ready() or D.fails >= 2 or time.time() - S['t0'] > BOOT: return ''
    return '🚦 剛開，先問效能調度有沒有按先停'


def free(aid):
    """V0.9.21 使用者在效能調度按了「繼續」：回按的時間（0＝沒有）. 不是 0 → 自己以前的暫停、別的軟體叫停的都不擋；保護（過熱、斷電、硬碟滿、1060 錄影）照舊."""
    try: return 0 if _mode(aid) == 'normal' else S['D'].forced(aid)
    except Exception: return 0


def _mode(aid):
    """V0.9.24 中央要是有寫 mode（hold 先停、normal 放行（照常）、force 強制繼續）就直接照它（FusionStitch V2.97.0 提的；現在的中央還沒有）."""
    return str((((S['D'].r or {}).get('actions') or {}).get(aid) or {}).get('mode') or '')


def forced(aid):
    """V0.9.24 是「強制繼續」（設定的時段也不管）、不是「放行（照常）」. 中央沒寫 mode → force 一直在、超過 75 秒才算（放行的大約一分鐘就收回）."""
    try:
        n = free(aid); m = _mode(aid); f = S['f0'].get(aid)
        return 0 if not n else n if m == 'force' or not m and f and f[0] == n and time.time() - f[1] > 75 else 0
    except Exception: return 0


def free_any():
    """有任何一個功能被按了「繼續」（而且不是在 1060）→ 舊的讓路（ResLink 握手、budget.json、gpu_share.json）整套不聽."""
    return S['me'] != '1060' and any(free(a[0]) for a in ACTS + ACT2)


def slow_n(aid, n):
    """放行後第一分鐘一個一個加，不要一次全開."""
    t = time.time() - S['ramp'].get(aid, 0); return n if t >= RAMP else min(n, 1 + int(t / 15))


def bgw(aid, work=False):
    """轉檔、CPU 類的（不用先問，中央只會叫它先停）：現在可以開新的一件嗎？'' ＝可以. work＝手上真的有工作在等（回報「在等」用）."""
    a = _a(aid); h = _held(aid); b = _boot()                                     # V0.9.21 「先停」不用等調度的總開關
    if not h and not b and (a is None or a.get('go') is not False): S['hold'].pop(aid, None); return ''
    if work: S['hold'][aid] = time.time()
    return b or _why(aid)


def kind(k):
    """後台總控制的那一種，現在有沒有被中央叫停."""
    return bgw(BGK[k]) if k in BGK else ''


def limit(aid):
    """V0.9.17 中央給的速度上限（MB/s；0＝沒限）：回答裡那個動作的 limit."""
    try: return max(0, min(5000, int((_a(aid) or {}).get('limit') or 0)))
    except (TypeError, ValueError): return 0


def _xfer(E):
    """🚛 穩定搬檔（V0.9.23 加上 🚚 搬硬碟、📤 複製到上傳）：在傳幾個、多快."""
    G = E.__dict__.get('_xferG'); X = sys.modules.get('vs_xfer'); J = E.cfg.get('disk_move') or {}; M = getattr(E, '_mv_st', None) or {}; C = getattr(E, '_cs', None) or {}
    L = [x for x in list((G or {}).get('live', {}).values()) if x.get('run') and not x.get('pause')] if X is not None else []
    mv = bool(M.get('run')) and J.get('state') == 'run' and not (getattr(E, 'bg_pause', None) or {}).get('move'); cp = bool(C.get('run')) and not getattr(E, '_cpause', False)
    if not L and not mv and not cp: return None
    v = (X.ev_state(E) or {}) if L else {}; n = sum(int(x.get('done_n') or 0) + int(x.get('skip') or 0) for x in L); t = sum(int(x.get('total_n') or 0) for x in L); r = float(v.get('rate') or 0)
    if mv: n += int(J.get('done_n') or 0); t += int(M.get('total_n') or 0); r += float(M.get('speed_now') or 0) / 1e6
    if cp: n += int(C.get('done') or 0); t += int(C.get('done') or 0) + 1 + len(getattr(E, '_cq', None) or ()); r += float(C.get('speed') or 0) / 1e6
    return {'p': 100.0 * min(n, t) / t if t else None, 'note': f'{min(n, t)}/{t} 個', 'now': r, 'cap': min([X._cap(x) for x in L if X._cap(x)] or [0]) if L else 0}


def ask(aid):
    """主要那張卡的 AI 要先問過；第二張卡的（dance_b、brain_b）只看有沒有被按先停."""
    return gate(aid) if aid in ('dance', 'ai_brain') else bgw(aid, True)


def gate(aid):
    """這個動作現在可以跑嗎：'' ＝可以；其他＝為什麼要等. 要開工、或跑到一半，都每秒問一次就好."""
    r = resp(); now = time.time(); h = _held(aid); b = _boot()
    if h or b: S['hold'][aid] = now; return b or _why(aid)
    if r is None: S['go'][aid] = now; S['hold'].pop(aid, None); return ''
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


def num(name): m = re.search(r'(?:RTX|GTX)\s*(\d{4})', str(name or ''), re.I); return m.group(1) if m else ''


def cards():
    """V0.9.27 一台兩張顯示卡：{'3060': 90, '1080': 20}＝使用者在效能調度給每張卡的 %（0＝不要用）；中央沒說就是空的."""
    r = resp(); c = r.get('cards') if r else None; return c if isinstance(c, dict) else {}


def card(gid):
    """這張卡可以用幾 %（沒說＝100）."""
    c = cards()
    if not c: return 100.0
    try: import vs_gpus; return max(0.0, min(100.0, float(c.get(num((vs_gpus.get(gid) or {}).get('name')), 100))))
    except (TypeError, ValueError): return 100.0


def share2(gid): v = card(gid); return None if v >= 100 else max(1.0, v)       # 第二張卡的 AI 可以用幾 %


def lab(): r = resp(); return bool(r and r.get('lab'))                            # 實驗室正在用主要那張


def unload(aid):
    """要把模型從顯示卡放掉嗎：中央說要、或「先停」超過 10 分鐘."""
    a = _a(aid); return bool(a and a.get('go') is False and a.get('unload')) or time.time() - S['h0'].get(aid, 9e18) > DROP


def cpu():
    """這套軟體在這台可以用幾 % 的 CPU；None＝中央沒在管."""
    r = resp()
    try: return max(1.0, min(100.0, float(r['cpu_share']))) if r and r.get('cpu_share') is not None else None
    except (TypeError, ValueError): return None


# ---------------------------------------------------------------- 回報
def _dual():
    try: import vs_dual as U; return U if U.active() else None
    except Exception: return None


def _tk():
    """V0.9.22 跳舞分析交給 TikLive 了（試算表「對接」TikLive V1.6.12）：dance、dance_b 不再回報；手上那支還沒看完的那幾分鐘照報."""
    try: import vs_dance as D; return bool(D.TK)
    except Exception: return False


def _doing(E):
    """現在在做什麼：{id: (有沒有工作, 進度, 說明)}；只看記憶體，不碰硬碟、不碰資料庫."""
    o = {}; D = sys.modules.get('vs_dance')
    if D is not None:
        try:
            J = D.S['job']; H = D.HS.get('sc') or {}; on = bool(D.HS.get('scs')); n = (D._LB.get('v') or {}).get('n')
            if J.get('run') and J.get('cur'): o['dance'] = (True, J.get('pct'), f'剩 {n} 支' if n and not D.TK else '')
            elif on: o['dance'] = (True, H.get('pct'), f"幫忙算 {H.get('n', 0)} 支")
            else:                                                                # V0.9.22 更新前那一份還在看的幾支：照樣報「在跑」，中央才會讓它看完（不報的話它會一直等中央點頭）
                L_ = D.oldies()
                if L_: o['dance'] = (True, sum(float(w.get('pct') or 0) for w in L_) / len(L_), '看完就停' if D.TK else '')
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


def _own(aid, W):
    """V0.9.23 AI 大腦在兩張卡上的時候，「還剩多少、多快」只報在一格（同一份工作不要算兩次）."""
    if aid not in ('ai_brain', 'brain_b'): return True
    if 'ai_brain' in W or 'brain_b' in W: return aid == ('ai_brain' if 'ai_brain' in W else 'brain_b')
    try: return (aid == 'brain_b') == bool(sys.modules['vs_brain2']._on2nd())
    except Exception: return aid == 'ai_brain'


def _left(E, aid):
    """V0.9.21 還有幾件在等（被先停也要數；在回報的那條背景線上，最多一分鐘問一次資料庫）；None＝不知道."""
    if aid in ('dance', 'dance_b') and _tk(): return 0                           # V0.9.22 交給 TikLive：後面沒有要看的了
    if aid == 'smooth': c_ = SP._c(E, 'smooth', SP._q_smooth); return c_[0] if c_ else None      # V0.9.23 每一支都要看檔案在不在：後面那條線慢慢看
    c = S['qc'].get(aid)
    if c and time.time() - c[0] < (60 if aid in ('conv', 'thumb', 'dance') else 4): return c[1]
    n = None; D = sys.modules.get('vs_dance')
    try:
        q1 = lambda w: int(E.db.one(f'SELECT COUNT(*) FROM (SELECT 1 FROM files WHERE {w} LIMIT 100000)')[0])
        if aid == 'conv': n = q1('cv_state=1 AND missing=0' + __import__('vs_cvq').sql(E))
        elif aid == 'thumb': n = q1('th_state=0 AND probed=1 AND has_v=1 AND missing=0 AND length(arch)=0')
        elif aid == 'cut': n = len(E.cut_q)
        elif aid == 'xfer':
            X = E.__dict__.get('_xferG'); Q = (E.cfg.get('xferq') or []) if X is not None else []
            n = sum(1 for j in Q if j.get('state') in ('wait', 'run', 'pause')) + len(getattr(E, '_cq', None) or []) + (1 if (E.cfg.get('disk_move') or {}).get('state') == 'run' else 0)
        elif aid == 'slim':
            s = getattr(getattr(getattr(sys.modules.get('fc_app'), 'ENG', None), 'slim', None), 'st', None) or {}
            if s.get('run'): n = max(0, int(s.get('total') or 0) - int(s.get('n') or 0))
        elif aid in ('ai_brain', 'brain_b'):
            G = getattr(sys, '_vs_b2G', None) or {}; j = (G.get('ev') or {}).get('job') or {}
            if j.get('left') is not None and (E.cfg.get('b2_job') or {}).get('phase') != 'done': n = int(j.get('left') or 0)
        elif D is not None and aid in ('dance', 'dance_b'):
            h = D._hcfg(E); c_ = D._cfg(E)
            if h.get('on'): n = int(D.HS.get('wait') or 0) + len(D.HS.get('scs') or ())
            elif c_.get('src') and (c_.get('auto') or D.S['job'].get('run')): n = (D.left_brief(E) or {}).get('n')
    except Exception: n = None
    S['qc'][aid] = (time.time(), n); return n


def _clean(t):
    """給中央看的一行字：不能有檔名、路徑、網址."""
    t = re.sub(r'https?://\S+|[A-Za-z]:\\\S*|\S+\.(?:mp4|mkv|mov|avi|ts|jpg|png|exe|json)\b', '…', str(t or ''), flags=re.I)
    return re.sub(r'^[^\w「（]+', '', t).strip()[:40]


def _block(E, aid):
    """V0.9.21 有工作在等、卻沒在跑：被誰（什麼）停著. 只報自己這邊的原因（中央自己叫停的它知道）；沒有就空的."""
    if _held(aid): return ''
    try:
        F = getattr(sys.modules.get('fc_app'), 'ENG', None) if aid in ('tidy', 'slim') else None
        for k in KB.get(aid, ()):
            e = F if aid == 'tidy' else E
            if e is None: continue
            if (getattr(e, 'bg_pause', None) or {}).get(k):
                w = ((e.cfg.get('bg_pw') or {}).get(k) or ['', 0])
                return _clean('在 SortCut 按了暫停' + (time.strftime('（%m/%d %H:%M）', time.localtime(w[1])) if w[1] else ''))
            if k in (getattr(e, 'bg_auto', None) or {}): return _clean(e.bg_auto[k])
        if aid in KB and E.boot_left() > 0: return f'剛開程式，{int(E.boot_left())} 秒後開始'
        if aid in ('conv', 'thumb'):
            w = E.bg_sched_hold(aid)
            if w: return _clean(w)
        if aid in ('conv', 'thumb', 'cut', 'slim'):
            import vs_yield; y = vs_yield.get(); w = y.hold(aid) if y is not None else ''
            if w and '🚦' not in w: return _clean(w)
        if aid == 'xfer':
            if (getattr(E, 'bg_pause', None) or {}).get('move') and (E.cfg.get('disk_move') or {}).get('state') == 'run' or getattr(E, '_cpause', False): return '在 SortCut 按了暫停'
            X = E.__dict__.get('_xferG') or {}; L = [x for x in list(X.get('live', {}).values()) if x.get('run')]
            if L and all(x.get('pause') for x in L): return '在 SortCut 按了暫停'
            if not L:
                Q = [j for j in (E.cfg.get('xferq') or []) if j.get('state') in ('wait', 'pause')]
                if Q and all(j['state'] == 'pause' for j in Q): return '在 SortCut 按了暫停'
                if Q: return _clean(next((j.get('msg') for j in Q if j['state'] == 'wait'), ''))
        if aid in ('ai_brain', 'brain_b'):
            G = getattr(sys, '_vs_b2G', None) or {}; j = E.cfg.get('b2_job') or {}
            if G.get('paused'): return '在 SortCut 按了暫停'
            if j and not j.get('on') and j.get('phase') != 'done': return '在 SortCut 按了停止'
            if G.get('yld') and '🚦' not in str(G['yld']): return _clean(G['yld'])
        if aid in ('dance', 'dance_b'):
            D = sys.modules.get('vs_dance')
            if D is not None:
                if D.TURN.get('wait'): return '輪到 AI 大腦用顯示卡'
                if E.boot_left() > 0 and not D.S['job'].get('run'): return f'剛開程式，{int(E.boot_left())} 秒後開始'
                W = [str(w.get('why') or w.get('msg') or '') for w in list((D.S.get('jw') or {}).values()) if isinstance(w, dict)]
                w = next((x for x in W if '熱' in x or '還給' in x or '閒下來' in x or '記憶體不夠' in x), '')
                if w and not any(isinstance(x, dict) and x.get('cur') and not x.get('paused') for x in list((D.S.get('jw') or {}).values())): return _clean(w)
    except Exception: pass
    return ''


def _for(E, aid):
    """在幫哪一台做（自己的不報）."""
    D = sys.modules.get('vs_dance')
    try:
        if D is None: return ''
        w = lambda n: next((m for k, m in (('797CHJD', '1060'), ('3060', '3060'), ('ACTDRP6N', '4080'), ('4080', '4080')) if k in str(n).upper()), '')
        if aid == 'dance' and D.HS.get('scs') and not D.S['job'].get('cur'): return w(urllib.parse.urlparse(D._hcfg(E).get('master') or '').hostname) or '3060'
        if aid == 'to480': return next((x for x in (w(D.lab(k)) or w(k) for k, v in list(D.HL.items()) if time.time() - v.get('seen', 0) < 600) if x), '')
    except Exception: pass
    return ''


def _undo(E, aid):
    """V0.9.21 使用者在效能調度按了「繼續」：SortCut 自己以前的暫停、舊的讓路通通解開（每按一次做一次）. 保護用的不動. 整理成表在 PAUSES."""
    did = []
    def t(name, fn):
        try:
            if fn(): did.append(name)
        except Exception: E.log.err('🚦 解開暫停')
    D = sys.modules.get('vs_dance'); B = sys.modules.get('vs_brain2'); X = sys.modules.get('vs_xfer'); F = getattr(sys.modules.get('fc_app'), 'ENG', None); e = F if aid == 'tidy' else E
    def bg(e, k): on = k in e.bg_pause or k in e.bg_auto; (e.bg_set_pause(k, False, '效能調度按了繼續') if on else None); return on
    if e is not None:
        for k in KB.get(aid, ()):
            if k in getattr(e, 'bg_pause', {}) or k in getattr(e, 'bg_auto', {}): t('暫停', lambda: bg(e, k))
    if hasattr(E, 'boot_left') and E.boot_left() > 0: E.boot_go = True; did.append('剛開程式的等待')
    S['ramp'][aid] = time.time()
    if aid == 'xfer':
        if 'move' in getattr(E, 'bg_pause', {}): t('搬硬碟的暫停', lambda: bg(E, 'move'))
        if getattr(E, '_cq', None): t('複製的暫停', lambda: (E.copy_ctl('resume'), E.copy_kick()))
        if X is not None and any(j.get('state') in ('pause', 'wait', 'run') for j in (E.cfg.get('xferq') or [])): t('搬檔的暫停', lambda: X.ctl(E, 0, 'resume_all'))
    if aid in ('ai_brain', 'brain_b') and B is not None:
        G = B.G; j = dict(E.cfg.get('b2_job') or {})
        if G.get('paused'): t('AI 大腦的暫停', lambda: B.pause(E, ''))
        if j and not j.get('on') and j.get('phase') not in ('done', None) and time.time() - float(j.get('stop_t') or 0) < 7 * 86400: t('AI 大腦的停止', lambda: B.job_start(E, j.get('only') or None, j.get('model') or None))
    if D is not None and aid in ('dance', 'dance_b', 'ai_brain', 'brain_b'):
        if D.TURN.get('prio') or D.TURN.get('wait'): D.TURN.update(who='dance' if 'dance' in aid else 'ai', until=0, prio=False); did.append('輪流')
        if 'dance' in aid: t('', lambda: (D.kick(E), 0)[1])
    if D is not None and aid == 'smooth': D.SMQ['stop'] = False; t('', lambda: (D.smooth_kick(E), 0)[1])
    S['qc'].pop(aid, None); did = [x for x in dict.fromkeys(did) if x]
    E.log.w(f"🚦 {dict((a[0], a[1]) for a in ACTS + ACT2).get(aid, aid)}：你在效能調度按了「繼續」" + (f"，解開了 {'、'.join(did)}" if did else ''))


# 所有「會停別人」「會被停」的地方（給改程式的人看；每一種都要能被「繼續」解開，保護除外）
PAUSES = (('後台暫停／電腦忙自動讓路', 'conv thumb cut slim tidy', '_undo'), ('設定的時段', 'conv thumb xfer', '強制繼續才不擋；放行（照常）照時段'), ('剛開程式等 2 分鐘', '全部', '_undo'),
          ('跳舞和 AI 大腦輪流、插隊', 'dance ai_brain', '_undo；被先停的那個不佔位子'), ('ResLink 握手、budget.json、gpu_share.json', '全部', 'free_any() → 不聽'), ('借來的卡還人', 'dance_b brain_b', 'free() → 不擋'),
          ('AI 大腦暫停／停止', 'ai_brain', '_undo'), ('搬檔、搬硬碟、複製到上傳的暫停', 'xfer', '_undo'), ('整理讓 SortCut 先用硬碟', 'tidy', 'free() → 不擋'),
          ('【保護】過熱、斷電警報、硬碟滿、顯示記憶體不夠、OBS 錄影、1060 錄影、主程式卡住', '全部', '照舊，會寫是哪一種'))


def _after(E, D):
    """每次跟中央講完話：「繼續」有沒有又被按一次（記在設定裡，重開也記得）；誰停了、什麼時候接回來寫一行 LOG."""
    if not D.linked(): return
    F = dict(E.cfg.get('sched_force') or {}); now = time.time(); L = dict((a[0], a[1]) for a in ACTS + ACT2); ch = []
    for aid in L:
        n = D.forced(aid)
        if not n: S['f0'].pop(aid, None)
        elif (S['f0'].get(aid) or (0,))[0] != n: S['f0'][aid] = (n, now)          # 這一次的 force 從什麼時候開始看到
        if n > int(F.get(aid) or 0): F[aid] = n; ch.append(aid)
    if ch:
        E.cfg.set('sched_force', F)
        for aid in ch:
            if now - F[aid] < 86400: _undo(E, aid)                               # 很久以前按的（剛更新到這版）：記下來就好
        D.poke()
    for aid in L:
        try: h = D.held(aid); w = h and '在效能調度按了「先停」' or (D.mine.get(aid) == 'wait' and (S.get('blk') or {}).get(aid) or D.reason(aid) if D.mine.get(aid) == 'wait' else '')
        except Exception: continue                                               # 中央回了看不懂的東西：這一輪不記
        o = S['st'].get(aid)
        if w and o is None: S['st'][aid] = [now, w, False]
        elif w and o[2] is False and (h or now - o[0] > 30): o[2] = True; E.log.w(f'🚦 {L[aid]} 停在這裡：{w}')
        elif not w and o is not None:
            S['st'].pop(aid)
            if o[2]: E.log.w(f'🚦 {L[aid]} 繼續了（停了 {(now - o[0]) / 60:.0f} 分鐘：{o[1]}）')


def _queued(E, aid):
    """被叫停的時候才問：後面真的還有工作在排嗎（在回報的那條背景線上，不是畫面）."""
    try:
        if aid not in ('tidy',): return bool(_left(E, aid))
        if aid == 'tidy': return bool((E.fc_bg() or {}).get('hold'))
    except Exception: pass
    return False


def _live(E):
    """現在在跑的 FFmpeg：[(哪個功能, 哪張卡, pid, 停／接著跑的函式, 轉檔那一筆)]."""
    import vs_gentle as VG; L = []; e = E; seen = set(); raw = lambda p: (lambda on: VG._halt(p.pid, on))
    CJ = {id(J.get('proc')): J for J in list((getattr(E, 'cv_active', None) or {}).values()) if J.get('proc') is not None}
    while e is not None and id(e) not in seen:                                   # 熱更新前那一份還在做的也算
        seen.add(id(e))
        for p in list(getattr(e, 'procs', None) or ()):
            if hasattr(p, 'freeze') and p.p is not None and p.p.poll() is None: L.append((getattr(p, 'aid', '') or (p.kind if p.kind in ('conv', 'thumb') else 'conv'), p.gid, p.p.pid, p.freeze, CJ.get(id(p))))
        e = getattr(e, 'prev', None)
    F = getattr(sys.modules.get('fc_app'), 'ENG', None); D = sys.modules.get('vs_dance')
    for aid, p in (('slim', (getattr(getattr(F, 'slim', None), 'st', None) or {}).get('pr')), ('smooth', getattr(D, 'SMQ', {}).get('pr'))):
        if p is not None and p.poll() is None: L.append((aid, '', p.pid, raw(p), None))
    return L


def _freeze(E, off=False):
    """V0.9.27 中央說「馬上停」（now＝1：1060 忙、實驗室要整張卡、那張卡調成 0%）→ 手上的 FFmpeg 停在原地；說可以了就從同一格接著轉. 每次跟中央講完話做一次；連不到中央 → 接著跑."""
    Z = S.setdefault('fz', {}); U = None if off else _dual(); now = time.time(); al = set()
    for aid, gid, pid, f, J in _live(E):
        al.add(pid); a = None if off else _a(aid); w = bool(a and a.get('go') is False and a.get('now')) or bool(U and gid and U.off(gid))
        if w: S['hold'][aid] = now
        if w and pid not in Z and f(True):
            Z[pid] = aid; E.log.w(f'🚦 {_lab(aid)}：先停在原地（{(a or {}).get("why") or "這張顯示卡先讓別人用"}）')
            if J is not None: J['enc0'] = J.get('enc'); J['enc'] = '⏸ 先停在原地：' + str((a or {}).get('why') or '顯示卡先讓別人用'); J['speed'] = ''; J['left'] = None
        elif not w and pid in Z and f(False):
            Z.pop(pid); E.log.w(f'🚦 {_lab(aid)}：接著做')
            if J is not None and 'enc0' in J: J['enc'] = J.pop('enc0')
    for pid in [p for p in Z if p not in al]: Z.pop(pid, None)


def _lab(aid): return next((a[1] for a in ACTS + ACT2 if a[0] == aid), aid)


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
    now = time.time(); W = _doing(E); acts = []; tk = _tk(); bz = set()
    try: SP.tick(E, S.get('bz') or ())                                           # V0.9.23 先量一次走了多少
    except Exception: SP._err(E, 'tick')
    U2 = _dual()
    for aid, lab, kind in ACTS + (ACT2 if U2 else ()):
        if tk and aid in ('dance', 'dance_b') and aid not in W: continue
        b, p, note = W.get(aid) or (False, None, ''); st = _state(aid, b, now); own = _own(aid, W)
        q = _left(E, aid) if own else None; bl = ''
        if st == 'idle' and own and _queued(E, aid):
            if bgw(aid): st = 'wait'
            else:                                                                 # V0.9.21 不是中央停的：自己這邊的原因；要用顯示卡算的不報「在等」（免得別人白白讓它）
                bl = _block(E, aid); st = 'wait' if bl and kind != 'compute' else st
        elif st != 'idle' and b and aid in ('xfer', 'dance', 'dance_b', 'ai_brain', 'brain_b'): bl = _block(E, aid)
        if kind == 'encode' and U2:                                              # V0.9.27 這件是在第二張卡上轉的：主要那張讓給別人時照跑
            try: g_ = U2.pick(E, aid) if aid in ('conv', 'smooth') else ''; kind = 'cpu' if g_ and g_ != U2.main_()['id'] and not U2.off(g_) else kind
            except Exception: pass
        a = {'id': aid, 'label': lab, 'kind': kind, 'state': st}
        if q is not None: a['q'] = max(0, int(q))
        if bl: a['block'] = bl
        S.setdefault('blk', {})[aid] = bl; f_ = _for(E, aid) if st != 'idle' else ''
        if f_ and f_ != S['me']: a['for'] = f_
        if p is not None and b: a['prog'] = round(max(0.0, min(100.0, float(p))))
        if note and b: a['note'] = note[:24]
        if st != 'idle' and not _held(aid) and '按了' not in bl and '時段外' not in bl: bz.add(aid)      # 手上有事（讓別人先用也算時間；你自己按停的、你設的時段外不算）
        try: x = SP.more(E, aid, st, own)
        except Exception: x = {}
        if x.get('prog') is not None: a['prog'] = round(max(0.0, min(100.0, float(x['prog']))))
        for k in ('q', 'note', 'about', 'speed', 'cur', 'work', 'left_s', 'all', 'got', 'still', 'bad', 'ask'):
            if x.get(k) is not None: a[k] = x[k]
        if aid == 'xfer':                                                         # V0.9.17 可以調速度的功能：現在幾 MB/s、上限多少（0＝自動）
            try: x_ = _xfer(E) or {}; a['limit'] = {'unit': 'MB/s', 'now': round(x_.get('now') or 0, 1), 'cap': int(x_.get('cap') or 0), 'set': [0, 10, 25, 50, 100, 200]}
            except Exception: pass
        e = S['eta'].get(aid)
        if e and now - e[0] < 6 and st == 'run': a['eta_s'] = round(e[1])
        acts.append(a)
    S['bz'] = bz; S['acts'] = (now, acts); _tell(E); return acts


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
    def step(self):
        nx = super().step()
        try: _after(S['E'], self)
        except Exception: S['E'].log.err('🚦 效能調度')
        if S.get('D') is self:
            try:
                if cards() and not S.get('two'): S['two'] = 1; import vs_dual; vs_dual._pin(S['E'])
                _freeze(S['E'])
            except Exception: S['E'].log.err('🚦 先停在原地')
        return nx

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
        if D is not None:
            D.stop(); S['D'] = None
            try: _freeze(E, True)                                                # 不接調度了：停著的都放開
            except Exception: pass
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
    g = lambda i, k: (A.get(i) if isinstance(A.get(i), dict) else {}).get(k); ta, L = S.get('acts') or (0, []); cen = b['mode'] == 'central'
    acts = [dict({k: v for k, v in a.items() if k != 'limit'}, go=g(a['id'], 'go'), hold=bool(g(a['id'], 'hold')), share=g(a['id'], 'share') if cen else None, tier=g(a['id'], 'tier') if cen else None, why=(g(a['id'], 'why') or '') if cen else '') for a in L] if time.time() - ta < 90 and D is not None else []
    return {'ok': True, 'acts': acts, 'on': ready(E), 'sw': E.cfg.get('sched_on') is not False, 'url': str(E.cfg.get('sched_url') or ''), 'has_key': bool(_key(E)), 'me': me(E), 'me_set': str(E.cfg.get('sched_me') or ''), 'mode': b['mode'], 'tip': b['tip'], 'dot': b['dot'], 'open': b['url'],
            'cpu_share': r.get('cpu_share'), 'reserve': r.get('reserve_now'), 'def': 'http://127.0.0.1:9061' if me(E) == '1060' else 'https://desktop-797chjd.tail7f02d7.ts.net:9060',
            'mine': [{'id': i, 'label': lab.get(i, i), 'state': s, 'go': g(i, 'go'), 'share': g(i, 'share'), 'tier': g(i, 'tier') if b['mode'] == 'central' else None, 'why': g(i, 'why') if b['mode'] == 'central' else ''} for i, s in list((D.mine if D is not None else {}).items())]}
