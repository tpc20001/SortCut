"""🚦 效能調度中心的客戶端（V0.9.10；規格：專案文件「效能調度中心規格（跨軟體）」v2，中央在 1060 的 TikLive）.

每 5 秒把「這台的 SortCut 在做什麼」報給中央，中央回「可不可以跑、可以用多少」. 只有調度 App 能改設定，這裡只能看.
- 沒貼中央網址和金鑰＝不啟用，一切照原本的方式（budget.json、讓路等級）.
- 中央 20 秒沒回、或使用者把調度關著 → resp() 回 None → 各處照原本的方式跑. 絕不因為中央壞了就停擺.
- 開工：先報「在等」→ 中央點頭 → 才開始；被叫停：停在安全的地方，回報「在等」.
隱私：回報只有數字、動作名稱、狀態；不放檔名、路徑、帳號. 金鑰只存在這台的設定，不寫進 LOG、不傳給畫面、不跟著硬碟走.
只有一條背景線在連網路；其他地方（畫面、跳舞、AI 大腦）只看記憶體裡最近一次的回答，不會等網路.
"""
import json
import os
import re
import sys
import threading
import time
import urllib.parse
import urllib.request

DEAD = 20.0
ACTS = (('ai_brain', 'AI 大腦', 'compute'), ('dance', '跳舞分析', 'compute'), ('to480', '轉 480p', 'encode'), ('smooth', '精華轉順滑版', 'encode'),
        ('conv', '轉檔', 'encode'), ('cut', '剪片／合併', 'cpu'), ('thumb', '預覽圖', 'cpu'))      # id 定了就不要改（順位是認它的）
ACT2 = (('dance_b', '跳舞（第二張卡）', 'cpu'), ('brain_b', 'AI 大腦（第二張卡）', 'cpu'))     # V0.9.12 兩張卡：第二張上的工作跟中央管的那張卡無關 → 報成不佔顯示卡，有人要整張 3060 時照樣跑
MACH = ('1060', '3060', '4080')
S = sys.__dict__.setdefault('_vs_sched', {})                                    # 熱更新後還是同一份
for _k, _v in (('r', None), ('ok', 0.0), ('url', ''), ('fails', 0), ('why', ''), ('sent', {}), ('hold', {}), ('go', {}), ('eta', {}), ('st', None), ('st_t', 0.0), ('want', 0.0), ('me', ''), ('ev', None), ('kick', 0.0)): S.setdefault(_k, _v)
if S['ev'] is None: S['ev'] = threading.Event()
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
        if not re.fullmatch(r'[0-9A-Za-z_\-]{16,128}', k): return {'ok': False, 'message': '金鑰看起來不對（要從調度 App 按「🔑」複製整串）'}
        E.cfg.set('sched_secret', k)
    if d.get('on') is not None: E.cfg.set('sched_on', bool(d['on']))
    if d.get('forget'): E.cfg.set('sched_secret', ''); S['r'] = None; S['ok'] = 0.0
    if d.get('me') in ('',) + MACH: E.cfg.set('sched_me', d['me']); S['me'] = ''
    S.update(url='', fails=0, why='', ok=0.0, r=None, st=None); start(E); S['ev'].set()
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
    """中央最近一次的回答；超過 20 秒沒連上、或調度關著（只看）→ None＝照原本的方式跑."""
    r = S.get('r')
    if not r or not r.get('enabled') or time.time() - float(S.get('ok') or 0) > DEAD: return None
    return r


def _a(aid):
    r = resp(); a = (r.get('actions') or {}).get(aid) if r else None
    return a if isinstance(a, dict) else None


def peer(app):
    """同一台的另一套（例如 TikLive）也接上中央了 → 不要再用舊的「一人一半」."""
    r = resp(); return bool(r and app in (r.get('peers') or []))


def gate(aid):
    """這個動作現在可以跑嗎：'' ＝可以；其他＝為什麼要等. 要開工、或跑到一半，都每秒問一次就好."""
    r = resp(); now = time.time()
    if r is None: S['go'][aid] = now; S['hold'].pop(aid, None); return ''
    a = _a(aid); why = ''; ask = False
    if a is None or S['sent'].get(aid) not in ('wait', 'run'):
        why = '🚦 先問一下調度中心'; ask = now - S['kick'] > 1
    elif a.get('go') is False: why = '🚦 調度中心：先讓別的軟體用顯示卡（它做完會自己接著跑）'
    if why:
        S['hold'][aid] = now
        if ask: S['kick'] = now; S['ev'].set()                                   # 不等 5 秒，馬上去問（要先記下「在等」再叫）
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
    a = _a(aid); return bool(a and a.get('unload') and a.get('go') is False)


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
    for aid, k in (('conv', 'conv'), ('cut', 'cut'), ('thumb', 'thumb')):
        try:
            n = int(E.bg_running(k) or 0)
            if n: o[aid] = (True, None, f'同時 {n} 件' if n > 1 else '')
        except Exception: pass
    return o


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


def report(E):
    now = time.time(); W = _doing(E); acts = []; sent = {}
    for aid, lab, kind in ACTS + (ACT2 if _dual() else ()):
        b, p, note = W.get(aid) or (False, None, ''); st = _state(aid, b, now) if kind == 'compute' else ('run' if b else 'idle'); sent[aid] = st
        a = {'id': aid, 'label': lab, 'kind': kind, 'state': st}
        if p is not None and b: a['prog'] = round(max(0.0, min(100.0, float(p))))
        if note and b: a['note'] = note[:24]
        e = S['eta'].get(aid)
        if e and now - e[0] < 6 and st == 'run': a['eta_s'] = round(e[1])
        acts.append(a)
    y, use = _sys(E); o = {'v': 2, 'from': me(E), 'app': 'SortCut', 'ver': 'V' + str(S.get('ver') or ''), 'sys': y, 'use': use, 'actions': acts}
    try:
        import app_handshake; i = app_handshake.idle_seconds()
        if i is not None: o['idle_s'] = round(i)
    except Exception: pass
    return o, sent


class _NoRedir(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k): return None                            # 不跟著轉址走：金鑰只給使用者填的那個網址


def _http(url, k='', obj=None, timeout=4):
    h = {'User-Agent': 'SortCut'}
    if k: h['X-Sched-Key'] = k
    if obj is not None: h['Content-Type'] = 'application/json'
    rq = urllib.request.Request(url, data=json.dumps(obj).encode('utf-8') if obj is not None else None, headers=h)
    with urllib.request.build_opener(urllib.request.ProxyHandler({}), _NoRedir()).open(rq, timeout=timeout) as r: d = json.loads(r.read(300000).decode('utf-8'))
    if not isinstance(d, dict): raise ValueError('回的不是預期的格式')
    return d


def _say(ex):
    c = getattr(ex, 'code', None)
    if c == 401: return '金鑰不對（到調度 App 按「🔑」再複製一次）'
    if c: return f'中央回了錯誤 {c}'
    if isinstance(ex, ValueError): return '中央回的內容看不懂'
    return '連不到中央（1060 的 TikLive 沒開、或這台的 Tailscale 沒連）'


def _clean(r):
    """中央的回答只留認得的、型別對的（怪東西進不來）."""
    num = lambda v: v if isinstance(v, (int, float)) and not isinstance(v, bool) and v == v else None
    b = r.get('boost') if isinstance(r.get('boost'), dict) else None
    return {'enabled': r.get('enabled') is True, 'next_s': num(r.get('next_s')), 'cpu_share': num(r.get('cpu_share')), 'reserve_now': num(r.get('reserve_now')),
            'actions': {str(k): {'go': v.get('go') is not False, 'share': num(v.get('share')), 'unload': v.get('unload') is True} for k, v in r['actions'].items() if isinstance(v, dict)},
            'boost': {'app': str(b.get('app') or '')[:24], 'until': num(b.get('until')) or 0} if b and b.get('app') else None, 'peers': [str(x) for x in r['peers']] if isinstance(r.get('peers'), list) else []}


def step(E):
    """回報一次；回下次幾秒後再報."""
    rep, sent = report(E); k = _key(E); us = urls(E); g = S.get('url')
    if g in us: us = [g] if S['fails'] < 3 else [g] + [u for u in us if u != g]
    for u in us:
        try:
            r = _http(u + '/api/sched/report', k, rep)
            if not r.get('ok') or not isinstance(r.get('actions'), dict): S['why'] = str(r.get('message') or '中央回的內容看不懂')[:80]; continue
            r = _clean(r); new = not S['ok'] or time.time() - S['ok'] > DEAD; was = bool((S.get('r') or {}).get('enabled'))
            S.update(sent=sent, r=r, ok=time.time(), url=u, fails=0, why='')
            if new or was != bool(r.get('enabled')): E.log.w(f"🚦 調度中心：連上了（這台是 {rep['from']}，{'照中央給的份量跑' if r.get('enabled') else '調度關著，只看、照原本的方式跑'}）")
            try: return max(1.0, min(30.0, float(r.get('next_s') or 5)))
            except (TypeError, ValueError): return 5.0
        except Exception as ex: S['why'] = _say(ex)
    S['fails'] += 1
    if S['fails'] == 4: E.log.w(f"🚦 調度中心：{S['why']} → 先照原本的方式跑，會一直重試")
    return 5.0 if S['fails'] < 6 else 30.0


def _loop(E, gen):
    while S.get('gen') is gen:
        t = 5.0
        try:
            if ready(E):
                t = step(E)
                if time.time() - S['want'] < 20 and S['url'] and S['ok']:        # 有人在看「效能調度」才去拿三台的全貌
                    try: S['st'] = _http(S['url'] + '/api/sched/state', _key(E)); S['st_t'] = time.time()
                    except Exception: pass
        except Exception as ex: S['why'] = f'回報出錯（{type(ex).__name__}）'
        S['ev'].wait(t); S['ev'].clear()


def start(E, ver=None):
    """開程式、熱更新、存設定時叫；已經在跑就不重開；沒設定就不開線."""
    if ver: S['ver'] = str(ver).lstrip('Vv')
    t = S.get('th'); al = t is not None and t.is_alive()
    if al and S.get('thg') is GEN and S.get('E') is E: return
    if not al and not ready(E): return
    S['E'] = E; S['thg'] = GEN; S['gen'] = g = object(); S['ev'].set()          # 舊的那條（舊版程式、舊的引擎）看到 gen 換了就自己結束
    S['th'] = threading.Thread(target=_loop, args=(E, g), name='VsSched', daemon=True); S['th'].start()


# ---------------------------------------------------------------- 只能看的畫面
def view(E):
    now = time.time(); S['want'] = now; ok = now - float(S.get('ok') or 0) < DEAD; r = (S.get('r') or {}) if ok else {}; us = urls(E); st = S.get('st') if now - S['st_t'] < 60 else None
    if ready(E) and (st is None or now - S['st_t'] > 5) and now - S['kick'] > 3: S['kick'] = now; S['ev'].set()
    lab = {a[0]: a[1] for a in ACTS + ACT2}; app = next((u for u in us if u.startswith('https')), us[0] if us else '')
    return {'ok': True, 'on': ready(E), 'sw': E.cfg.get('sched_on') is not False, 'url': str(E.cfg.get('sched_url') or ''), 'has_key': bool(_key(E)), 'me': me(E), 'me_set': str(E.cfg.get('sched_me') or ''),
            'linked': ok, 'why': '' if ok else (S.get('why') or ('正在連…' if ready(E) else '還沒設定')), 'enabled': bool(r.get('enabled')) if ok else None, 'cpu_share': r.get('cpu_share'), 'reserve': r.get('reserve_now'),
            'boost': r.get('boost'), 'peers': r.get('peers') or [], 'app': app + '/' if app else '',
            'mine': [{'id': i, 'label': lab.get(i, i), 'state': s, **{k: ((r.get('actions') or {}).get(i) or {}).get(k) for k in ('go', 'share')}} for i, s in S['sent'].items()], 'central': _slim(st)}


def _slim(st):
    """中央給的三台全貌 → 只留畫面要的（怪東西進不來）."""
    if not isinstance(st, dict) or not isinstance(st.get('machines'), dict): return None
    M = []
    for m, x in st['machines'].items():
        if not isinstance(x, dict): continue
        y = x.get('sys') if isinstance(x.get('sys'), dict) else {}; dk = [d.get('busy') for d in (y.get('disk') or []) if isinstance(d, dict) and isinstance(d.get('busy'), (int, float))]
        A = [{'app': str(a.get('app'))[:24], 'from': str(a.get('from'))[:16], 'on': bool(a.get('on')),
              'acts': [{k: c.get(k) for k in ('label', 'state', 'prog', 'note', 'share', 'why', 'kind')} for c in (a.get('actions') or []) if isinstance(c, dict) and c.get('state') in ('run', 'wait')]} for a in (x.get('apps') or []) if isinstance(a, dict)]
        M.append({'m': str(m)[:16], 'active': bool(x.get('active')), 'idle_s': x.get('idle_s'), 'reserve': x.get('reserve_now'), 'cpu': y.get('cpu'), 'gpu': y.get('gpu'), 'ram': y.get('ram'), 'vram': y.get('vram'), 'disk': max(dk) if dk else None, 'apps': A})
    return {'enabled': bool(st.get('enabled')), 'M': M}
