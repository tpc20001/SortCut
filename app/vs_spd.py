"""📊 每個功能在做什麼、多快、還剩多少（V0.9.23；試算表「共用規則」第 6 條）. 效能調度的回報、SortCut 自己的「🚦 效能調度」頁都用這一份.

每次回報先叫一次 tick()（只看記憶體），再一個功能一個功能問 more()：
- 速度＝量「實際走了多少」：now 最近兩分鐘、avg 最近 24 小時（讓別人先用而停著的時間也算；你自己按停的不算）
- 帳本 Data/sched_speed.json：每個功能每小時做了幾件、幾秒的影片、多少 bytes、花了幾秒. 只有數字，重開也接得上
- 還剩多少：要查資料庫的都丟給另一條慢慢查的線（回報不等它），用自己的唯讀連線；至少一分鐘才查一次，查得越久就隔越久
只放數字和種類，不放檔名、路徑、帳號.

規則 6 要的：speed、cur、work、left_s、about. 這裡多給的（TikLive 不認得就當沒看到）：
- work 每一行多 x（這一種多快）、u（單位）、s（還要幾秒）
- speed 多 old（最近一天沒做過：以前大約多快）
- all＝整批做到哪 {p: %, n: 做完幾件, of: 全部幾件, w: 只算哪一種（AI 大腦）}；got＝近一天的成果（一句）
- 跟 ComfyRemote V0.4.93 同名同意思的：still＝手上這件幾分鐘沒動靜、bad＝最近 24 小時失敗幾件、ask＝要你自己動手才會好的事（40 字內）
"""
import collections
import json
import os
import re
import sqlite3
import sys
import threading
import time

S = sys.__dict__.setdefault('_vs_spd', {})                                      # 熱更新後還是同一份
for _k, _v in (('led', None), ('cum', {}), ('ring', {}), ('seen', {}), ('c', {}), ('q', {}), ('bt', {}), ('t', 0.0), ('sv', 0.0), ('err', {})): S.setdefault(_k, _v)
S.setdefault('lk', threading.RLock())
WIN = 120.0; KEEP = 60.0; HR = 3600

ABOUT = {'dance': '這批已經交給 TikLive。手上這支看完就停。', 'dance_b': '這批已經交給 TikLive。手上這支看完就停。',
         'ai_brain': '看你勾的資料夾裡的照片和影片。看過的之後打字就找得到。先照片再影片。', 'brain_b': 'AI 大腦在第二張顯示卡上做的那一份。',
         'cut': '把你在 SortCut 選的段落剪下來、接起來。你按了才會做。', 'xfer': '你排的搬檔、複製、搬硬碟。慢慢搬、忙就停。對過一樣才刪來源。',
         'to480': '幫手電腦要看大影片的時候先轉小一份。跳舞交給 TikLive 之後沒在用。', 'conv': '你在 SortCut 按「加入轉檔」排的舊影片。轉成 H.265 省空間。不想轉就到轉檔頁取消。',
         'slim': '你在「影片瘦身」勾的大檔。重新壓小、比對過畫質才換掉原檔。', 'smooth': '把剪好的跳舞精華轉成拖拉比較順的版本。你打開了才會做。',
         'thumb': '幫每部影片做一格一格的預覽圖。分級、挑段落的時候看的。', 'tidy': '讀拍攝資訊、檢查檔案有沒有壞、找重複的。不會自己刪檔。'}


# ---------------------------------------------------------------- 帳本：每個功能、每小時 [幾件, 幾秒的影片, 花了幾秒, bytes]
def _file(E): return os.path.join(str(E.data), 'sched_speed.json')


def _led(E):
    if S['led'] is None:
        o = {}
        try:
            with open(_file(E), encoding='utf-8') as h: o = json.load(h)
        except Exception: pass
        now = int(time.time() // HR); L = {}
        for k, d in (o.get('led') or {}).items():
            if isinstance(d, dict): L[str(k)] = {int(h): [float(x) for x in v][:4] for h, v in d.items() if str(h).isdigit() and now - 24 <= int(h) <= now and isinstance(v, list) and len(v) >= 4}
        S['led'] = L; S['bt'] = {str(k): float(v) for k, v in (o.get('bt') or {}).items() if isinstance(v, (int, float))}; S['sv'] = time.time()
    return S['led']


def save(E, force=False):
    now = time.time()
    if S['led'] is None or (not force and now - S['sv'] < 300): return
    S['sv'] = now; h0 = int(now // HR) - 24
    try:
        for d in list(S['led'].values()):
            for h in [h for h in list(d) if h < h0]: d.pop(h, None)
        f = _file(E); t = f + '.tmp'; o = {'v': 1, 'led': {k: {str(a): [round(x, 1) for x in b] for a, b in list(d.items())} for k, d in list(S['led'].items()) if d}, 'bt': dict(S['bt'])}      # 後面那條線也會加數字：先抄一份
        with open(t, 'w', encoding='utf-8') as h: json.dump(o, h)
        os.replace(t, f)
    except Exception: pass


def _hr(k): return S['led'].setdefault(k, {}).setdefault(int(time.time() // HR), [0.0, 0.0, 0.0, 0.0])


def add(k, n=0, sec=0.0, b=0):
    """做了多少：n 件、sec 秒的影片、b bytes."""
    if not (n or sec or b): return
    c = S['cum'].setdefault(k, [0.0, 0.0, 0.0]); r = _hr(k)
    for i, v in ((0, n), (1, sec), (2, b)): c[i] += max(0.0, float(v))
    r[0] += max(0, n); r[1] += max(0.0, sec); r[3] += max(0, b)


def day(k):
    """最近 24 小時：(幾件, 幾秒的影片, 花了幾秒, bytes)."""
    h0 = int(time.time() // HR) - 23; o = [0.0] * 4
    for h, v in list((S['led'] or {}).get(k, {}).items()):
        if h >= h0:
            for i in range(4): o[i] += v[i]
    return o


def now_(k, j, win=WIN):
    """最近 win 秒每秒走多少（j：0 件、1 影片秒數、2 bytes）；剛開始不到 20 秒 → None."""
    R = S['ring'].get(k)
    if not R or len(R) < 2: return None
    b = R[-1]; a = next((x for x in R if x[0] >= b[0] - win), b); dt = b[0] - a[0]
    if dt < 20 or time.time() - b[0] > 60: return None
    return max(0.0, (b[1 + j] - a[1 + j]) / dt)


def avg(k, j, least=300.0):
    """最近 24 小時平均每秒走多少；做不到 least 秒的還不準 → None."""
    d = day(k); a = d[(0, 1, 3)[j]]; return a / d[2] if d[2] >= least and a > 0 else None


def rate(k, j, win=WIN):
    """估「還要多久」用的：做過半小時以上用平均，不然用現在的."""
    a = avg(k, j, 1800.0); return a or now_(k, j, win) or avg(k, j, 60.0)


def _flow(k, items, fin=False):
    """手上正在做的 {誰: (做了幾秒, 全部幾秒)} → 記進帳本；fin＝不見的是做完了（剩下的也算）."""
    P = S['seen'].get('f:' + k); C = {i: v[0] for i, v in items.items()}; T = {i: v[1] for i, v in items.items()}; d = 0.0
    if P is not None:
        for i, v in C.items(): d += max(0.0, v - P[0].get(i, 0.0))
        if fin: d += sum(max(0.0, P[1].get(i, 0.0) - v) for i, v in P[0].items() if i not in C)
    S['seen']['f:' + k] = (C, T); return d


def _since(k, L):
    """清單裡比上次看的時候新的（每一筆第一格是時間）."""
    t = S['seen'].get('t:' + k); m = max([x[0] for x in L] + [t or 0.0]); S['seen']['t:' + k] = m or time.time()
    return [x for x in L if x[0] > t] if t is not None else []


# ---------------------------------------------------------------- 慢慢查（回報不等它）
def _c(E, k, f, keep=KEEP, tag=None):
    """要查資料庫、看硬碟的：先給上次的，過期了叫後面那條線去查. tag 變了＝以前那份不算."""
    now = time.time(); c = S['c'].get(k); ok = c is not None and c[2] == tag
    if (not ok or now >= c[0]) and k not in S['q']:
        with S['lk']:
            S['q'][k] = (E, f, keep, tag); t = S.get('th')
            if t is None or not t.is_alive(): S['th'] = threading.Thread(target=_work, name='VsSpd', daemon=True); S['th'].start()
    return c[1] if ok else None


def _fresh(k):
    """情況變了（例如照片做完換影片）：先用舊的數字，馬上叫後面去查新的."""
    c = S['c'].get(k)
    if c: S['c'][k] = (0.0, c[1], c[2])


def _low():
    try: import core; return core.bg_io()
    except Exception: import contextlib; return contextlib.nullcontext()


def _work():
    with _low():
        while True:
            with S['lk']:
                if not S['q']: S['th'] = None; return
                k, (E, f, keep, tag) = next(iter(S['q'].items()))
            t = time.perf_counter(); c = S['c'].get(k); v = c[1] if c and c[2] == tag else None
            try: v = f(E)
            except Exception: _err(E, k)
            S['c'][k] = (time.time() + max(keep, min(1800.0, (time.perf_counter() - t) * 100)), v, tag)
            with S['lk']: S['q'].pop(k, None)
            time.sleep(0.05)


def _err(E, k):
    """同一個地方出錯，一小時寫一次 LOG 就好."""
    if time.time() - S['err'].get(k, 0) < 3600: return
    S['err'][k] = time.time()
    try: E.log.err(f'📊 速度和剩多少（{k}）')
    except Exception: pass


def _db(E, sql, a=()):
    d = E.db; return (d._rcon().execute(sql, a).fetchall() if hasattr(d, '_rcon') else d.q(sql, a))


# ---------------------------------------------------------------- 量：每次回報看一次現在做到哪
def _cv(E):
    """正在轉的每一部：(轉到第幾秒, 全長, 大小, 副檔名, 在做什麼)."""
    o = {}
    for i, J in list((getattr(E, 'cv_active', None) or {}).items()):
        d = float(J.get('dur') or 0); ph = J.get('phase'); p = float(getattr(J.get('proc'), 'out_us', 0) or 0) / 1e6 if ph == 'enc' else d if ph in ('finish', 'post', 'check') else 0.0
        o[int(i)] = (min(p, d) if d else p, d, int(J.get('size') or 0), str(J.get('ext') or ''), {'enc': '', 'finish': '收尾', 'post': '收尾', 'check': '抽查畫質'}.get(ph, '找設定'), float(J.get('pct') or 0))
    return o


def _m_conv(E):
    N = _since('conv', list(getattr(E, 'cv_done_log', None) or [])); s = _flow('conv', _cv(E), bool(N))
    add('conv', len(N), s, sum(x[2] or 0 for x in N))


def _b2(): return getattr(sys, '_vs_b2G', None) or {}


def _bjob():
    j = (_b2().get('ev') or {}).get('job') or {}
    return j if j.get('run') and j.get('phase') in ('photos', 'videos') and j.get('state') != 'retry' else {}


def _m_brain(E):
    j = _bjob()
    if not j: S['seen'].pop('b2', None); return
    k = 'ai_brain:' + j['phase'][0]; c = (k, j.get('t0'), int(j.get('done') or 0), float(j.get('done_sec') or 0)); p = S['seen'].get('b2'); S['seen']['b2'] = c
    if p and p[0] == k: add(k, c[2] - p[2] if p[1] == c[1] and c[2] >= p[2] else c[2], c[3] - p[3] if k[-1] == 'v' and p[3] and 0 < c[3] - p[3] < 5e5 else 0)


def _m_thumb(E):
    N = _since('thumb', list(getattr(E, 'th_done_log', None) or [])); add('thumb', len(N), sum(float(x[1] or 0) for x in N))


def _xl(E):
    G = E.__dict__.get('_xferG') or {}
    return {i: L for i, L in list((G.get('live') or {}).items()) if L.get('run')}


def _m_xfer(E):
    """真的寫過去的 bytes（目標已經有、跳過的不算）：🚛 穩定搬檔＋🚚 搬硬碟＋📤 複製到上傳."""
    A = {}; n = 0
    for i, L in _xl(E).items(): A[('x', i, 'rb' in L)] = (float(L.get('rb', L.get('done_b')) or 0), 0); A[('n', i)] = (float(L.get('done_n') or 0), 0)
    M = getattr(E, '_mv_st', None) or {}; J = E.cfg.get('disk_move') or {}; C = getattr(E, '_cs', None) or {}
    if M.get('run'): A[('m', 'rb' in M)] = (float(M.get('rb', J.get('done_b')) or 0), 0); A[('n', 'm')] = (float(J.get('done_n') or 0), 0)
    if C.get('run'): A[('c',)] = (float(getattr(E, '_cp_rb', 0) or 0), 0); A[('n', 'c')] = (float(C.get('done') or 0), 0)
    B = {k: v for k, v in A.items() if k[0] != 'n'}; n = _flow('xfer:n', {k: v for k, v in A.items() if k[0] == 'n'}); add('xfer', round(n), 0, _flow('xfer', B))
    F = {('b', i): (float(len(L.get('fail') or ())), 0) for i, L in _xl(E).items()}; F.update({('b', 'c'): (float(C.get('fail') or 0), 0)} if C else {}); add('xfer:bad', round(_flow('xfer:b', F)))


def _m_cut(E):
    j = getattr(E, 'cut_cur', None); it = {}
    if j: t = sum(b - a for a, b in j.get('segs') or ()); it[j.get('t_start') or id(j)] = (t * float((j.get('task') or {}).get('pct') or 0) / 100, t)
    N = _since('cut', [(x['t_end'], x) for x in list(getattr(E, 'cut_hist', None) or []) if x.get('t_end')]); add('cut', sum(1 for x in N if x[1].get('state') != 'fail'), _flow('cut', it, bool(N)))


def _slim(): return getattr(getattr(getattr(sys.modules.get('fc_app'), 'ENG', None), 'slim', None), 'st', None) or {}


def _m_slim(E):
    s = _slim(); it = {}
    if s.get('run') and s.get('dur') and '找最省' not in str(s.get('phase') or ''): it[s.get('n')] = (float(s['dur']) * float(s.get('pct') or 0) / 100, float(s['dur']))
    d = sum(int(s.get(k) or 0) for k in ('ok', 'keep', 'bad')) if s else 0; p = S['seen'].get('slim', d); S['seen']['slim'] = d
    add('slim', d - p if d >= p else d, _flow('slim', it, d > p)); add('slim:bad', _flow('slim:b', {'b': (float(s.get('bad') or 0), 0)} if s else {}))


def _m_smooth(E):
    D = sys.modules.get('vs_dance'); d = int((getattr(D, 'SMQ', None) or {}).get('done') or 0); p = S['seen'].get('smooth', d); S['seen']['smooth'] = d; add('smooth', d - p if d >= p else d)


TIDY = (('meta', '讀拍攝資訊'), ('health', '檢查有沒有壞'), ('hash', '比對重複'), ('repair', '修復'))


def _m_tidy(E):
    R = getattr(getattr(sys.modules.get('fc_app'), 'ENG', None), 'fc_run', None) or {}; c = {k: int((R.get(k) or [0])[0] or 0) for k, _n in TIDY}; p = S['seen'].get('tidy') or c; S['seen']['tidy'] = c
    add('tidy', sum(v - p.get(k, 0) if v >= p.get(k, 0) else v for k, v in c.items()))


METER = (_m_conv, _m_brain, _m_thumb, _m_xfer, _m_cut, _m_slim, _m_smooth, _m_tidy)


def key(aid):
    if aid in ('ai_brain', 'brain_b'): j = _bjob(); return 'ai_brain:' + (j['phase'][0] if j else 'p')
    return aid


def tick(E, busy=()):
    """每次回報叫一次. busy＝上一次回報時手上有事的（在跑、或讓別人先用而在等；你自己按停的不算）."""
    now = time.time(); dt = now - S['t']; S['t'] = now; _led(E)
    for f in METER:
        try: f(E)
        except Exception: _err(E, f.__name__)
    K = {key(a) for a in busy}
    if 0 < dt <= 60:                                                            # 電腦睡著的那一段不算
        for k in K: _hr(k)[2] += dt
    for k in K | set(S['cum']):
        c = S['cum'].get(k) or [0.0, 0.0, 0.0]; R = S['ring'].setdefault(k, collections.deque(maxlen=400))
        if k not in K and R and tuple(R[-1][1:]) == tuple(c): continue            # 沒在做、也沒有變：不用記
        if not R or now - R[-1][0] >= 4: R.append((now, *c))
    save(E)


# ---------------------------------------------------------------- 還剩多少（後面那條線慢慢查）
def _row(w, n=0, z=0, sec=0.0, x=None, u='', s=None):
    r = {'what': w}
    if n: r['n'] = int(n)
    if z: r['gb'] = round(z / 1e9, 2 if z < 1e10 else 1)
    if sec: r['h'] = round(sec / 3600, 2 if sec < 36000 else 1)
    if x and u: r['x'] = round(x, 2 if x < 10 else 1); r['u'] = u
    if s: r['s'] = round(s)
    return r


def _fmt(x):
    x = re.sub(r'[^0-9A-Za-z]', '', str(x or '')).upper()[:5]; return f'{x} 影片' if x else '影片'


def _bt(k, left):
    """這一批從什麼時候開始的（後面有東西在排的時候才算；排完了就重來）. 記在帳本，重開也接得上."""
    if left: return S['bt'].setdefault(k, time.time())
    S['bt'].pop(k, None); return 0.0


def _all(n, left, a, b):
    """整批做到哪：n 件做完、left 件還沒，照長度（或大小）a／(a＋b) 算 %."""
    of = int(n + left); return {'p': round(min(100.0, 100.0 * a / (a + b)), 1) if a + b > 0 else 0.0, 'n': int(n), 'of': of} if of > 0 else None


def _q_conv(E):
    now = time.time(); off = set(); G = {}; o = {'off': 0, 'act': tuple(sorted(getattr(E, 'cv_active', None) or ()))}
    try: off = {str(r) for r in E.cfg.get('roots') or [] if E.root_offline(str(r))}
    except Exception: pass
    for x, rd, rt, n, z, d in _db(E, 'SELECT lower(ext), cv_redo>0, root, COUNT(*), COALESCE(SUM(size),0), COALESCE(SUM(dur),0) FROM files WHERE cv_state=1 AND missing=0 GROUP BY 1, 2, 3'):
        if str(rt) in off: o['off'] += n; continue
        g = G.setdefault('重轉的影片' if rd else _fmt(x), [0, 0, 0.0]); g[0] += n; g[1] += z; g[2] += d
    L = sorted(([k] + v for k, v in G.items()), key=lambda r: -r[2])
    if len(L) > 5: r = L[4:]; L = L[:4] + [['其他影片', sum(x[1] for x in r), sum(x[2] for x in r), sum(x[3] for x in r)]]
    o['rows'] = L; o['n'] = sum(x[1] for x in L); o['sec'] = sum(x[3] for x in L)
    d = _db(E, 'SELECT COUNT(*), COALESCE(SUM(dur),0), COALESCE(SUM(CASE WHEN cv_state=3 AND cv_osz>cv_nsz AND cv_nsz>0 THEN cv_osz-cv_nsz ELSE 0 END),0) FROM files WHERE cv_state IN (3,6) AND cv_t>=?', (now - 86400,))[0]
    o['day'] = (int(d[0]), float(d[1]), int(d[2])); b = int(_db(E, 'SELECT COUNT(*) FROM files WHERE cv_state=4 AND missing=0')[0][0]); p = S['seen'].get('cvbad', b); S['seen']['cvbad'] = b; add('conv:bad', max(0, b - p))      # 失敗的資料庫沒記時間：看比上次多幾部
    t = _bt('conv', o['n'] + len(getattr(E, 'cv_active', None) or ()))
    if t: d = _db(E, 'SELECT COUNT(*), COALESCE(SUM(dur),0) FROM files WHERE cv_state IN (3,6) AND cv_t>=?', (t,))[0]; o['bt'] = (int(d[0]), float(d[1]))
    try: o['eta'] = float((E.conv_eta() or {}).get('eta') or 0)
    except Exception: o['eta'] = 0
    R = _db(E, 'SELECT cv_t, dur FROM files WHERE cv_state IN (3,6) AND cv_t>0 AND dur>0 ORDER BY cv_t DESC LIMIT 200'); G = [(a[1], a[0] - b[0]) for a, b in zip(R, R[1:]) if 0 < a[0] - b[0] <= max(900.0, a[1])]      # 以前一部接一部轉的時候多快（最近一天沒轉過，才用得到）
    o['old'] = sum(x[0] for x in G) / sum(x[1] for x in G) if len(G) >= 3 and sum(x[1] for x in G) > 600 else 0; return o


def _f_conv(E, run):
    A = _cv(E); act = tuple(sorted(A)); f = {}; sd = sum(v[1] for v in A.values()); inh = sum(v[0] for v in A.values())
    if S['seen'].get('cvact') != act: S['seen']['cvact'] = act; _fresh('conv')      # 換了一部：排著的馬上重數
    o = _c(E, 'conv', _q_conv) or {}
    if A:
        L = list(A.values()); f['prog'] = sum(v[5] * v[1] for v in L) / sd if sd else sum(v[5] for v in L) / len(L)
        f['cur'] = _row((_fmt(L[0][3]) + (' ' + L[0][4] if L[0][4] else '')) if len(L) == 1 else '影片', len(L), sum(v[2] for v in L), sd)
    if o:
        f['work'] = [_row(w, n, z, d) for w, n, z, d in o['rows']]; f['q'] = o['n']; bt = o.get('bt') or (0, 0.0)
        if o['act'] == act: S['seen']['cvall'] = _all(bt[0], o['n'] + len(A), bt[1] + inh, o['sec'] + sd - inh)
        f['all'] = S['seen'].get('cvall') if o['n'] or A else None               # 剛換一部、還沒重數：先用剛剛的
        r = rate('conv', 1) or o['old']; left = o['sec'] + sd - inh
        if left > 0 and (r or o['eta'] > 0): f['left_s'] = left / r if r else o['eta']      # 照實際量到的；都還沒轉過才用轉檔頁那個「多抓一點」的
        if o['day'][2] > 5e7: f['got'] = '省下 ' + _gb(o['day'][2])
        f['bad'] = day('conv:bad')[0]
        if o['off']: f['work'].append(_row('硬碟沒接上的', o['off']))
    n = now_('conv', 1); f['speed'] = {'now': n if n is not None else _cvx(E), 'avg': avg('conv', 1), 'unit': '倍速', 'n': o['day'][0] if o else None, 'h': o['day'][1] / 3600 if o else None}
    if o.get('old') and not f['speed']['avg']: f['speed']['old'] = o['old']
    if run and A and all(v[4] for v in A.values()): f['speed'].pop('now')           # 手上的都在找設定、收尾：影片沒有在前進，不要寫 0
    return f


def _cvx(E):
    """剛開始還量不出來：先用 FFmpeg 自己說的."""
    v = 0.0
    for J in list((getattr(E, 'cv_active', None) or {}).values()):
        try: v += float(str(J.get('speed') or '0').rstrip('x') or 0)
        except ValueError: pass
    return v or None


def _gb(z): return f'{z / 1e12:.1f} TB' if z >= 1e12 else f'{z / 1e9:.0f} GB' if z >= 1e10 else f'{z / 1e9:.1f} GB'


def _h1(s): return f'{s / 3600:.0f}' if s >= 36000 else f'{s / 3600:.1f}'


def _q_brain(E):
    """AI 大腦：勾的資料夾裡，照片和影片各剩幾個、多大、多長（影片還沒看過不知道多長 → 照看過的「每 MB 幾秒」估）."""
    B = sys.modules.get('vs_brain2'); f = B.ddir(E) / 'brain2.sqlite3' if B else None
    if f is None or not f.exists() or not B.job_get(E): return None
    now = time.time(); o = {'off': 0, 'day': {}}; c = sqlite3.connect(f'file:{f.as_posix()}?mode=ro', uri=True, timeout=5)
    try:
        R = dict(zip('pv', B._job_roots(E))); live = {}
        for p in {x for L in R.values() for x in L}:
            try: live[p] = os.path.exists(p)
            except OSError: live[p] = False
        for k, L in R.items():
            t = {0: [0, 0], 1: [0, 0]}; L = sorted(set(L))
            for up in (True, False):
                g = [p for p in L if live[p] == up]
                for i in range(0, len(g), 100):
                    w, a = B._rng_sql(g[i:i + 100])
                    for st, n, z in c.execute(f"SELECT state, COUNT(*), COALESCE(SUM(size),0) FROM files WHERE state IN {'(0,1)' if up else '(0)'} AND kind=? AND {w} GROUP BY state", (k, *a)):
                        if up: t[st][0] += n; t[st][1] += z
                        else: o['off'] += n
            o[k] = t
        s, z = c.execute("SELECT COALESCE(SUM(dur),0), COALESCE(SUM(size),0) FROM files WHERE state=1 AND kind='v' AND dur>0").fetchone(); o['r'] = s / z if s > 0 and z > 0 else 8 / 5e6
        for k, n, s in c.execute('SELECT kind, COUNT(*), COALESCE(SUM(dur),0) FROM files WHERE state=1 AND t>=? GROUP BY kind', (now - 86400,)): o['day'][k] = (n, s)
        o['bad'] = c.execute('SELECT COUNT(*) FROM files WHERE state=-1 AND t>=?', (now - 86400,)).fetchone()[0]
    finally: c.close()
    try:                                                                         # 工人自己記的每天速度：剛更新、帳本還是空的時候先用它
        with open(str(B.ddir(E) / 'speed.json'), encoding='utf-8') as h: J = json.load(h)
        for k in 'pv': L = [J[d].get(k) or [0, 0, 0] for d in sorted(J)[-7:]]; a, b = sum(x[1] for x in L), sum(x[2] for x in L); o['h' + k] = a / b if b > 60 and a > 0 else None
    except Exception: pass
    return o


def _b2size(E):
    B = sys.modules.get('vs_brain2'); c = sqlite3.connect(f"file:{(B.ddir(E) / 'brain2.sqlite3').as_posix()}?mode=ro", uri=True, timeout=5)
    try: r = c.execute('SELECT size FROM files WHERE path=?', (str(_bjob().get('cur') or ''),)).fetchone(); return int(r[0] or 0) if r else 0
    finally: c.close()


def _f_brain(E, run):
    jc = E.cfg.get('b2_job') or {}; ph = (jc.get('phase'), jc.get('on'), jc.get('only'))
    if S['seen'].get('bph') != ph: S['seen']['bph'] = ph; _fresh('brain')
    o = _c(E, 'brain', _q_brain) or {}; j = _bjob(); f = {}; k = j['phase'][0] if j else ''; W = []; left = 0.0; ok = True
    n0 = now_('ai_brain:' + k, 1 if k == 'v' else 0, 600.0 if k == 'v' else WIN) if k else None      # 現在多快：剛開始還量不出來，先用工人自己說的
    if n0 is None and j: n0 = (float(j.get('x') or 0) if k == 'v' else float(j.get('per_hour') or 0) / 3600) or None
    if o and jc.get('phase') != 'done':
        for t, w, u in (('p', '照片', '張/秒'), ('v', '影片', '倍速')):
            n, z = o[t][0]; m = 1 if t == 'v' else 0; r = rate('ai_brain:' + t, m, 600.0 if m else WIN) or (n0 if t == k else None) or o.get('h' + t)
            if not n: continue
            a = z * o['r'] if m else n; W.append(_row(w, n, z, a if m else 0, r, u, a / r if r else None)); left += a / r if r else 0; ok = ok and bool(r)
        if W and ok: f['left_s'] = left
        f['work'] = W; f['q'] = sum(r['n'] for r in W)
    if o:
        t = k or ('p' if o['p'][0][0] else 'v'); a, b = o[t][1], o[t][0]; m = 1 if t == 'v' else 0
        if a[0] + b[0]: f['all'] = dict(_all(a[0], b[0], a[m], b[m]), w='影片' if m else '照片')
        d = o['day']; G = [f"照片 {d['p'][0]} 張" if d.get('p') else '', f"影片 {_h1(d['v'][1])} 小時" if d.get('v') and d['v'][1] >= 360 else '']; f['got'] = '看了' + '、'.join(x for x in G if x) if any(G) else ''
        f['bad'] = o.get('bad')
        if o['off'] and jc.get('phase') != 'done': f.setdefault('work', []).append(_row('硬碟沒接上的', o['off']))
        if run and k and f.get('all'): f['prog'] = f['all']['p']
    if k == 'v' and j.get('cur'):
        z = _c(E, 'b2cur', _b2size, 600.0, j['cur']) or 0
        if z: f['cur'] = _row('影片', 0, z, z * o['r'] if o.get('r') else 0)
    t = k or ('v' if o and not o['p'][0][0] and o['v'][0][0] else 'p'); m = 1 if t == 'v' else 0; K = 'ai_brain:' + t; d = (o.get('day') or {}).get(t) or (None, 0)
    f['speed'] = {'now': n0, 'avg': avg(K, m), 'unit': '倍速' if m else '張/秒', 'n': d[0], 'h': (d[1] or 0) / 3600 if m and d[0] else None}
    if k: f['note'] = {'p': '看照片', 'v': '看影片'}[k]
    return f


def _q_copy(E):
    """📤 排著要複製到上傳資料夾的有多大."""
    I = [int(x) for x in list(getattr(E, '_cq', None) or []) if not isinstance(x, str)][:3000]; z = 0
    for i in range(0, len(I), 500): z += int(_db(E, f"SELECT COALESCE(SUM(size),0) FROM files WHERE id IN ({','.join(str(x) for x in I[i:i + 500])})")[0][0])
    return z


def _f_xfer(E, run):
    G = E.__dict__.get('_xferG') or {}; W = {}; cn = cz = 0; tot = dn = 0; tn = nn = hd = 0; scan = False
    for j in (E.cfg.get('xferq') or []) if G else []:
        L = (G.get('live') or {}).get(j.get('id')) or {}; e = (G.get('est') or {}).get(j.get('id')) or {}
        if j.get('state') == 'wait' and str(j.get('msg') or '').startswith('等硬碟'): hd += 1
        if j.get('state') not in ('wait', 'run', 'pause'): continue
        tb = max(L.get('total_b') or 0, e.get('b') or 0); t = max(L.get('total_n') or 0, e.get('n') or 0); d = min(tb, L.get('done_b') or 0); n = min(t, int(L.get('done_n') or 0) + int(L.get('skip') or 0))
        scan = scan or (bool(e.get('scan')) and bool(L.get('scan', True))); tot += tb; dn += d; tn += t; nn += n; c = max(0, int(L.get('cur_sz') or 0) - int(L.get('cur_b') or 0)) if L.get('run') and L.get('cur') else 0
        if L.get('run') and L.get('cur') and L.get('cur_sz') and not L.get('pause'): cn += 1; cz += int(L['cur_sz'])
        r = W.setdefault('清空來源的檔' if j.get('clear') else '要搬的檔' if j.get('mode') == 'move' else '要複製的檔', [0, 0]); r[0] += max(0, t - n - (1 if c else 0)); r[1] += max(0, tb - d - c)
    J = E.cfg.get('disk_move') or {}; M = getattr(E, '_mv_st', None) or {}
    if J.get('state') in ('run', 'pause'):
        tb, t, d, n = int(M.get('total_b') or 0), int(M.get('total_n') or 0), int(J.get('done_b') or 0), int(J.get('done_n') or 0); W['搬硬碟的檔'] = [max(0, t - n), max(0, tb - d)]; tot += tb; dn += min(tb, d); tn += t; nn += min(t, n); scan = scan or not tb
    q = len(getattr(E, '_cq', None) or ()); C = getattr(E, '_cs', None) or {}
    if q: W['要放去上傳的'] = [q, _c(E, 'copy', _q_copy, KEEP, q) or 0]
    if C.get('run') and C.get('sz'): cn += 1; cz += int(C['sz'])
    f = {'work': [_row(w, n, z) for w, (n, z) in W.items() if n or z], 'bad': day('xfer:bad')[0]}; er = str(C.get('err') or '')
    if hd: f['ask'] = f'接上硬碟 有 {hd} 筆搬檔在等它'
    elif q and '沒接上' in er: f['ask'] = f'接上放上傳資料夾的硬碟 有 {q} 個在等'
    elif q and '空間不夠' in er: f['ask'] = '放上傳資料夾的硬碟滿了 清一點空間再按繼續'
    if cn: f['cur'] = _row('檔案', cn, cz)
    left = max(0, tot - dn) + (W.get('要放去上傳的') or (0, 0))[1] + (max(0, int(C.get('sz') or 0) - int(C.get('b') or 0)) if C.get('run') else 0); n = now_('xfer', 2); r = n if n and n > 3e5 else rate('xfer', 2)
    if left and r and not scan: f['left_s'] = left / r
    if tot and not scan: f['all'] = _all(nn, tn - nn, dn, tot - dn); f['prog'] = f['all']['p'] if run and f['all'] else None
    d = day('xfer'); a = avg('xfer', 2); f['speed'] = {'now': n / 1e6 if n is not None else None, 'avg': a / 1e6 if a else None, 'unit': 'MB/s', 'n': d[0] or None}
    if d[3] > 5e7: f['got'] = '搬了 ' + _gb(d[3])
    return f


def _f_cut(E, run):
    j = getattr(E, 'cut_cur', None); g = lambda x: sum(b - a for a, b in x.get('segs') or ()); L = list(getattr(E, 'cut_q', None) or ()); d = day('cut'); f = {}
    if j: f['cur'] = _row('影片', 1, 0, g(j)); f['prog'] = float((j.get('task') or {}).get('pct') or 0)
    f['work'] = [_row('要剪的影片', len(L), 0, sum(g(x) for x in L))] if L else []
    f['speed'] = {'now': now_('cut', 1), 'avg': avg('cut', 1, 30.0), 'unit': '倍速', 'n': d[0] or None, 'h': d[1] / 3600 or None}; t = time.time() - 86400; f['bad'] = sum(1 for x in list(getattr(E, 'cut_hist', None) or ()) if x.get('state') == 'fail' and (x.get('t_end') or 0) > t)
    return f


def _q_thumb(E): return tuple(_db(E, 'SELECT COUNT(*), COALESCE(SUM(size),0), COALESCE(SUM(dur),0) FROM files WHERE th_state=0 AND probed=1 AND has_v=1 AND missing=0 AND length(arch)=0')[0])


def _f_thumb(E, run):
    A = list((getattr(E, 'th_active', None) or {}).values()); o = _c(E, 'thumb', _q_thumb); d = day('thumb'); r = rate('thumb', 1, 300.0)
    f = {'speed': {'now': now_('thumb', 1, 300.0), 'avg': avg('thumb', 1), 'unit': '倍速', 'n': d[0] or None, 'h': d[1] / 3600 or None}}
    if A: f['prog'] = sum(float(J.get('pct') or 0) for J in A) / len(A); f['cur'] = _row('影片', len(A))
    if o and o[0]:
        f['work'] = [_row('影片', *o)]
        if r: f['left_s'] = o[2] / r
    return f


def _q_slim(E):
    s = _slim(); F = sys.modules['fc_app'].ENG; I = [int(x) for x in (s.get('ids') or [])[int(s.get('n') or 0):]]; r = [0, 0, 0.0]
    for i in range(0, len(I), 500):
        x = _db(F, f"SELECT COUNT(*), COALESCE(SUM(size),0), COALESCE(SUM(dur),0) FROM files WHERE state='' AND id IN ({','.join(str(y) for y in I[i:i + 500])})")[0]
        for k in range(3): r[k] += x[k]
    return r


def _q_slimday(E):
    try: r = _db(sys.modules['fc_app'].ENG, 'SELECT COUNT(*), COALESCE(SUM(osz-nsz),0) FROM slim_done WHERE undone=0 AND t>=?', (time.time() - 86400,))[0]; return int(r[0]), int(r[1])
    except Exception: return 0, 0                                                 # 沒用過瘦身：還沒有這張表


def _f_slim(E, run):
    s = _slim(); f = {}; d = day('slim')
    if sys.modules.get('fc_app') is None: return {}
    if s.get('run'):
        ph = str(s.get('phase') or ''); f['cur'] = _row('影片' + (' 找設定' if '找最省' in ph else ' 抽查畫質' if '抽查' in ph else ''), 1, int(s.get('sz') or 0), float(s.get('dur') or 0)); f['prog'] = float(s.get('pct') or 0)
        n, t = int(s.get('n') or 0), int(s.get('total') or 0); o = _c(E, 'slim', _q_slim, 600.0, n) if s.get('ids') else None; r = rate('slim', 1)
        if t > n: f['work'] = [_row('大檔影片', (o or (t - n,))[0], *(o[1:] if o else ()))]
        if t: f['all'] = {'p': round(100.0 * max(0, n - 1) / t, 1), 'n': max(0, n - 1), 'of': t}
        if o and r: f['left_s'] = (o[2] + float(s.get('dur') or 0) * (1 - float(s.get('pct') or 0) / 100)) / r
    f['bad'] = day('slim:bad')[0]; f['speed'] = {'now': now_('slim', 1), 'avg': avg('slim', 1), 'unit': '倍速', 'n': d[0] or None, 'h': d[1] / 3600 or None}; o = _c(E, 'slimday', _q_slimday, 300.0) or (0, 0)
    if o[1] > 5e7: f['got'] = '省下 ' + _gb(o[1])
    return f


def _q_smooth(E):
    D = sys.modules.get('vs_dance')
    if D is None or not D._cfg(E).get('smooth'): return None
    L = D.smooth_left(E); return len(L), sum(int(r.get('oz') or 0) for r in L), sum(float(r.get('dl') or 0) for r in L)


def _f_smooth(E, run):
    o = _c(E, 'smooth', _q_smooth); d = day('smooth'); f = {'speed': {'unit': '倍速', 'n': d[0] or None}}
    if o is not None: f['q'] = o[0]; f['work'] = [_row('精華影片', *o)] if o[0] else []
    return f


def _q_tidy(E):
    F = sys.modules['fc_app'].ENG; o = {}
    for k, ix, w in (('meta', 'ix_todo_meta', "meta=0 AND kind IN ('photo','video')"), ('health', 'ix_todo_health', "health='' AND kind IN ('photo','video')"), ('repair', 'ix_todo_rep', 'rep=1')):
        try: r = _db(F, f"SELECT COUNT(*), COALESCE(SUM(size),0) FROM files INDEXED BY {ix} WHERE state='' AND {w}")[0]; o[k] = (int(r[0]), int(r[1]))
        except sqlite3.Error: pass
    v = (getattr(F, 'fc_cache', None) or {}).get('v') or {}; h = int(v.get('hash_total') or 0) - int(v.get('hash_done') or 0)
    if h > 0: o['hash'] = (h, 0)
    return o


def _f_tidy(E, run):
    if getattr(sys.modules.get('fc_app'), 'ENG', None) is None: return {}
    o = _c(E, 'tidy', _q_tidy, 120.0) or {}; d = day('tidy'); r = rate('tidy', 0, 300.0); W = [_row(w, *o[k]) for k, w in TIDY if (o.get(k) or (0,))[0]]
    f = {'work': W, 'speed': {'now': now_('tidy', 0, 300.0), 'avg': avg('tidy', 0), 'unit': '件/秒', 'n': d[0] or None}}
    if run and W and r: f['left_s'] = sum(x['n'] for x in W) / r
    return f


FIELD = {'conv': _f_conv, 'ai_brain': _f_brain, 'xfer': _f_xfer, 'cut': _f_cut, 'thumb': _f_thumb, 'slim': _f_slim, 'smooth': _f_smooth, 'tidy': _f_tidy}


def _num(v):
    """數字才送；0 以下、不是數字的不送."""
    if isinstance(v, bool) or not isinstance(v, (int, float)) or v != v or v < 0 or v > 1e9: return None
    return round(float(v), 2 if v < 10 else 1)


STILL = 15                                                                       # 手上這件幾分鐘沒動靜才說（分鐘）


def _still(E, aid, st, f):
    """說在跑、可是手上這件幾分鐘沒動靜了. 看不出有沒有在動的（整理、順滑版…）不判斷."""
    M = S['seen'].setdefault('mv', {})
    if st != 'run' or aid not in ('conv', 'ai_brain', 'brain_b', 'xfer', 'thumb', 'cut', 'slim'): M.pop(aid, None); return 0
    x = [str(J.get('enc') or '') for J in list((getattr(E, 'cv_active', None) or {}).values())] if aid == 'conv' else (_b2().get('ev') or {}).get('beat') if 'brain' in aid else _slim().get('phase') if aid == 'slim' else ''
    g = (tuple(S['cum'].get(key(aid)) or ()), f.get('prog'), f.get('q'), str(x)); now = time.time(); o = M.get(aid)
    if o is None or o[0] != g: M[aid] = (g, now); return 0
    return int((now - o[1]) / 60)


def more(E, aid, st, owner=True):
    """這個功能要多帶的欄位；沒有的不放（規則 6：「沒有的就不要送，不要亂填」）. owner＝False：同一份工作另一張卡已經報了，這裡只留說明."""
    f = {}; o = {}
    try:
        g = FIELD.get('ai_brain' if aid == 'brain_b' else aid)
        if g and owner: f = g(E, st == 'run') or {}
    except Exception: _err(E, aid)
    if ABOUT.get(aid): o['about'] = ABOUT[aid][:60]
    s = f.get('speed') or {}; s = {'now': _num(s.get('now')) if st == 'run' else None, 'avg': _num(s.get('avg')), 'n': _num(s.get('n')), 'h': _num(s.get('h')), 'old': _num(s.get('old')), 'unit': s.get('unit') or '倍速'}
    s = {k: (int(v) if k == 'n' else v) for k, v in s.items() if v is not None and (v or k == 'now')}
    if len(s) > 1: o['speed'] = s
    if st != 'idle' and len(f.get('cur') or ()) > 1: o['cur'] = f['cur']
    W = [r for r in f.get('work') or [] if len(r) > 1][:6]
    if W: o['work'] = W
    if f.get('left_s') and 0 < f['left_s'] < 1e8 and (W or st == 'run'): o['left_s'] = round(f['left_s'])
    if f.get('all') and (W or st == 'run'): o['all'] = f['all']
    if f.get('got'): o['got'] = str(f['got'])[:24]
    if f.get('bad'): o['bad'] = int(f['bad'])
    if f.get('ask'): o['ask'] = str(f['ask'])[:40]
    m = _still(E, aid, st, f)
    if m >= STILL: o['still'] = m
    if f.get('q') is not None: o['q'] = int(f['q'])
    if f.get('prog') is not None and st == 'run': o['prog'] = f['prog']
    if f.get('note') and st == 'run': o['note'] = f['note']
    return o
