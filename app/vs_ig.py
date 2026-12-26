"""V0.7.40 📥 IG 整理：把散在各顆硬碟的 IG 下載檔（YTDown、RPOSTY…）依帳號收進一個資料夾，再依年份分，檔名改成看得懂的日期時間.

目的地長這樣：  <目的地>\\<帳號>\\<年>\\2026-11-21 19.15.07 帳號 貼文代碼 06.jpg
- 認得的檔名：
  A YTDown：   帳號 貼文代碼 06.jpg          （貼文代碼＝64 進位的貼文編號）
  B RPOSTY：   帳號_20260504_p_貼文編號_2_媒體編號.jpg
  C 整理過的：  2026-11-21 19.15.07 帳號 貼文代碼 06.jpg（再掃一次不會重搬）
- 貼文編號 → 發文時間：(編號 >> 23) + 1314220021721 毫秒（IG 的編號前段就是時間）
- 東西不會不見：同一顆硬碟用改名（瞬間）；跨硬碟先複製、比對大小、再刪原檔。每一筆都寫進 <目的地>\\_IG整理紀錄\\*.csv，可以一鍵復原。
  目的地已經有一模一樣（同名同大小）→ 原檔搬到 <目的地>\\_重複\\，不刪；同名不同大小 → 檔名後面加 (2)。
只用 Python 內建模組（熱更新規則）.
"""
import csv
import json
import os
import re
import shutil
import vs_gentle
import string
import sys
import threading
from pathlib import Path
import time

A64 = string.ascii_uppercase + string.ascii_lowercase + string.digits + '-_'
EPOCH_MS = 1314220021721
IMG = {'.jpg', '.jpeg', '.png', '.webp', '.heic', '.heif', '.gif'}
VID = {'.mp4', '.mov', '.m4v', '.webm'}
EXTS = IMG | VID
LV = [('S', '家人朋友', '#ffc94d'), ('A', '保存', '#45d483'), ('B', '普通', '#2ec4b6'), ('E', '觀察', '#4dc9ff'), ('F', '不要了', '#ff4d6d')]
SKIP = {'windows', 'program files', 'program files (x86)', 'programdata', '$recycle.bin', 'system volume information', 'appdata', '$windows.~bt', '$windows.~ws', 'recovery', 'node_modules', '.git', 'tiklive 工作暫存', 'tiklive 舊帳號暫存'}
LOGD, DUPD = '_IG整理紀錄', '_重複'

R_A = re.compile(r'^([A-Za-z0-9._]{1,30}) ([A-Za-z0-9_-]{8,40}) (\d{1,3})(\.[A-Za-z0-9]+)$')
R_B = re.compile(r'^([A-Za-z0-9._]{1,30}?)_(\d{8})_([a-z]{1,3})_(\d{12,21})(?:_(\d{1,3}))?(?:_(\d{12,21}))?(\.[A-Za-z0-9]+)$')
R_C = re.compile(r'^(\d{4})-(\d{2})-(\d{2}) (\d{2})\.(\d{2})\.(\d{2}) ([A-Za-z0-9._]{1,30}) ([A-Za-z0-9_-]{8,40}) (\d{1,3})(?: \(\d+\))?(\.[A-Za-z0-9]+)$')

_L = sys.__dict__.setdefault('_sortcut_iglock', threading.Lock())   # V0.7.46 熱更新後還接得上正在跑的整理
JOB = sys.__dict__.setdefault('_sortcut_igjob', {'run': False, 'stage': '', 'msg': '', 'done': 0, 'total': 0, 'found': 0, 'cur': '', 'stop': False, 'plan': None, 'res': None, 't0': 0})
_CACHE = {'t': 0, 'dest': '', 'acc': None}


def code2id(c):
    n = 0
    for ch in c: n = n * 64 + A64.index(ch)
    return n


def id2code(n):
    s = ''
    n = int(n)
    while n: s = A64[n % 64] + s; n //= 64
    return s or 'A'


def id2ts(n):
    return ((int(n) >> 23) + EPOCH_MS) / 1000.0


def _sane(ts): return 1.30e9 < ts < time.time() + 86400 * 2


def parse(name):
    """檔名 → {u 帳號, code 貼文代碼, i 第幾張, ts 發文時間, ext, fmt}；不是 IG 的檔名 → None."""
    ext = os.path.splitext(name)[1].lower()
    if ext not in EXTS: return None
    m = R_C.match(name)
    if m:
        try: ts = time.mktime((int(m.group(1)), int(m.group(2)), int(m.group(3)), int(m.group(4)), int(m.group(5)), int(m.group(6)), 0, 0, -1))
        except Exception: return None
        return {'u': m.group(7), 'code': m.group(8), 'i': int(m.group(9)), 'ts': ts, 'ext': ext, 'fmt': 'C'}
    m = R_B.match(name)
    if m:
        pid = int(m.group(4)); ts = id2ts(pid)
        if not _sane(ts):
            try: ts = time.mktime(time.strptime(m.group(2), '%Y%m%d'))
            except Exception: return None
        return {'u': m.group(1), 'code': id2code(pid), 'i': int(m.group(5) or 1), 'ts': ts, 'ext': ext, 'fmt': 'B'}
    m = R_A.match(name)
    if m:
        try: ts = id2ts(code2id(m.group(2)))
        except Exception: return None
        if not _sane(ts): return None
        return {'u': m.group(1), 'code': m.group(2), 'i': int(m.group(3)), 'ts': ts, 'ext': ext, 'fmt': 'A'}
    return None


# ---------------------------------------------------------------- V0.7.45 手機螢幕錄影、螢幕截圖（跟 IG 一起收，各一個資料夾、分年份）
SCR = {'rec': '螢幕錄影', 'shot': '螢幕截圖'}
R_REC = re.compile(r'screen[\s_.-]*rec|rec(?:ord)?[\s_.-]*screen|screenrecord|recorder|rpreplay|screen[\s_.-]*capture|螢幕錄|屏幕录|录屏|錄屏|螢幕錄製|屏幕錄', re.I)
R_SHOT = re.compile(r'screen[\s_.-]*shot|screenshot|螢幕截圖|螢幕擷取|屏幕截图|截圖|截图|截屏', re.I)
R_DT = re.compile(r'(20\d{2})[-_.]?(0[1-9]|1[0-2])[-_.]?(0[1-9]|[12]\d|3[01])(?:[\s_T-]*(?:at[\s_]*)?([01]\d|2[0-3])[.:_-]?([0-5]\d)[.:_-]?([0-5]\d))?')
R_OURS = re.compile(r'^(\d{4})-(\d{2})-(\d{2}) (\d{2})\.(\d{2})\.(\d{2}) ')


def parse_screen(name, mt=0):
    """螢幕錄影（影片）／螢幕截圖（圖片）→ {u 資料夾名, ts, nn 新檔名, scr}；時間：檔名裡的日期時間 → iPhone RPReplay 的秒數 → 檔案時間."""
    ext = os.path.splitext(name)[1].lower()
    if ext in VID and R_REC.search(name): k = 'rec'
    elif ext in IMG and R_SHOT.search(name): k = 'shot'
    else: return None
    m = R_OURS.match(name); ts = None
    if m:
        try: ts = time.mktime(tuple(int(x) for x in m.groups()) + (0, 0, -1))
        except Exception: ts = None
        if ts: return {'u': SCR[k], 'code': name.lower(), 'i': 0, 'ts': ts, 'ext': ext, 'fmt': 'S', 'scr': k, 'nn': name}
    m = R_DT.search(name)
    if m:
        try: ts = time.mktime((int(m.group(1)), int(m.group(2)), int(m.group(3)), int(m.group(4) or 12), int(m.group(5) or 0), int(m.group(6) or 0), 0, 0, -1))
        except Exception: ts = None
    if not ts:
        m = re.search(r'(1[4-9]\d{8})', name)                                  # iPhone：RPReplay_Final1699171234
        if m and _sane(int(m.group(1))): ts = float(m.group(1))
    ts = ts or mt or time.time()
    return {'u': SCR[k], 'code': name.lower(), 'i': 0, 'ts': ts, 'ext': ext, 'fmt': 'S', 'scr': k, 'nn': time.strftime('%Y-%m-%d %H.%M.%S ', time.localtime(ts)) + name}


def new_name(P):
    if P.get('scr'): return P['nn']
    return time.strftime('%Y-%m-%d %H.%M.%S', time.localtime(P['ts'])) + f" {P['u']} {P['code']} {P['i']:02d}" + ('.jpg' if P['ext'] == '.jpeg' else P['ext'])


def target(dest, P):
    return os.path.join(dest, P['u'], time.strftime('%Y', time.localtime(P['ts'])), new_name(P))


# ---------------------------------------------------------------- 設定
def _cfg(E):
    c = dict(E.cfg.get('ig') or {})
    c.setdefault('kinds', ['ig', 'rec', 'shot']); c.setdefault('skip_done', True); c.setdefault('dest', ''); c.setdefault('roots', []); c.setdefault('lv', {}); c.setdefault('lvname', {}); c.setdefault('cover', {})
    return c


def _save(E, c): E.cfg.set('ig', c)


def levels(E):
    nm = _cfg(E)['lvname']
    return [{'k': k, 'name': nm.get(k) or n, 'color': col} for k, n, col in LV]


def drives(E):
    out = []
    if os.name == 'nt':
        for X in 'CDEFGHIJKLMNOPQRSTUVWXYZ':
            r = X + ':\\'
            if not os.path.exists(r): continue
            try: du = shutil.disk_usage(r)
            except Exception: continue
            lb = ''
            try: lb = E.vol_label(r) or ''
            except Exception: pass
            out.append({'p': r, 'label': lb, 'free': du.free, 'total': du.total, 'note': '只掃使用者資料夾（下載、圖片、桌面、文件、影片）' if X == 'C' else ''})
    else:
        for r in [os.path.expanduser('~')] + [os.path.join('/mnt', x) for x in (os.listdir('/mnt') if os.path.isdir('/mnt') else [])]:
            if os.path.isdir(r): out.append({'p': r, 'label': '', 'free': 0, 'total': 0, 'note': ''})
    return out


def subdirs(E, path=''):
    """V0.7.42 手機選資料夾：空的＝列出每顆硬碟；不然列出這一層的子資料夾."""
    if not path: return {'ok': True, 'path': '', 'up': None, 'dirs': [{'p': d['p'], 'n': d['p'] + (' ' + d['label'] if d['label'] else '')} for d in drives(E)]}
    path = os.path.abspath(path)
    if not os.path.isdir(path): return {'ok': False, 'message': '這個資料夾不在'}
    L = []
    try:
        for e in os.scandir(path):
            try:
                if e.is_dir(follow_symlinks=False) and not e.name.startswith(('$', '.')) and e.name.lower() not in SKIP: L.append({'p': e.path, 'n': e.name})
            except Exception: pass
    except Exception as ex: return {'ok': False, 'message': str(ex)}
    L.sort(key=lambda x: x['n'].lower()); up = os.path.dirname(path)
    return {'ok': True, 'path': path, 'up': '' if up == path else up, 'dirs': L[:2000]}


def mkdir(E, path, name):
    name = (name or '').strip()
    if not name or any(c in name for c in '\\/:*?"<>|'): return {'ok': False, 'message': '資料夾名稱不能有 \\ / : * ? " < > |'}
    p = os.path.join(path, name)
    try: os.makedirs(p, exist_ok=True); return {'ok': True, 'path': p}
    except Exception as ex: return {'ok': False, 'message': str(ex)}


def setup(E, dest=None, roots=None, kinds=None, skip_done=None):
    c = _cfg(E)
    if skip_done is not None: c['skip_done'] = bool(skip_done)
    if kinds is not None: c['kinds'] = [k for k in kinds if k in ('ig', 'rec', 'shot')] or ['ig']
    if dest is not None:
        dest = (dest or '').strip().strip('"')
        if dest and not os.path.isabs(dest): return {'ok': False, 'message': '目的地要寫完整路徑，例如 N:\\IG'}
        c['dest'] = dest
    if roots is not None: c['roots'] = [r for r in roots if r]
    _save(E, c); _CACHE['t'] = 0
    return {'ok': True}


def set_level(E, u, k):
    c = _cfg(E)
    if k: c['lv'][u] = k
    else: c['lv'].pop(u, None)
    _save(E, c); return {'ok': True}


def set_level_name(E, k, name):
    c = _cfg(E); c['lvname'][k] = (name or '').strip()[:12]; _save(E, c); return {'ok': True}


def set_cover(E, u, rel):
    c = _cfg(E); c['cover'][u] = rel; _save(E, c); _CACHE['t'] = 0; return {'ok': True}


# ---------------------------------------------------------------- 掃描 → 計畫
def _roots_of(r):
    if os.name == 'nt' and len(r) <= 3 and r[:1].upper() == 'C':
        h = os.path.expanduser('~')
        return [os.path.join(h, x) for x in ('Downloads', 'Pictures', 'Desktop', 'Documents', 'Videos', 'OneDrive')] if os.path.isdir(h) else []
    return [r]


class _WCache:
    """V0.7.57 掃描清單記起來（Data\\ig_walk.sqlite3）：資料夾的修改時間沒變（裡面沒有新增／刪除／改名）就直接用上次讀到的清單，不用再去硬碟讀一次.
    只記照片、影片的檔名＋大小＋時間；共用給下一次掃描（IG、螢幕錄影、截圖都一樣）."""
    def __init__(self, E):
        import sqlite3
        self.db = sqlite3.connect(str(Path(E.data) / 'ig_walk.sqlite3'), timeout=30, check_same_thread=False)
        self.db.execute('CREATE TABLE IF NOT EXISTS w(p TEXT PRIMARY KEY, mt REAL, d TEXT)'); self.pend = []; self.hit = self.miss = 0

    def get(self, d, mt):
        r = self.db.execute('SELECT mt, d FROM w WHERE p=?', (d,)).fetchone()
        if r and abs(r[0] - mt) < 1e-6:
            self.hit += 1; return json.loads(r[1])
        self.miss += 1; return None

    def put(self, d, mt, v):
        self.pend.append((d, mt, json.dumps(v, ensure_ascii=False)))
        if len(self.pend) >= 300: self.flush()

    def flush(self):
        if self.pend:
            with self.db: self.db.executemany('INSERT OR REPLACE INTO w(p, mt, d) VALUES(?,?,?)', self.pend)
            self.pend = []

    def close(self):
        try: self.flush(); self.db.close()
        except Exception: pass


def _walk(top, dest_n, J, WC=None):
    st = [top]
    while st:
        if J['stop']: return
        d = st.pop()
        V = None
        try: mt = os.stat(d).st_mtime
        except Exception: continue
        if WC is not None: V = WC.get(d, mt)
        if V is None:                                                             # 沒記過或資料夾變了：真的去讀
            try: it = list(os.scandir(d))
            except Exception: continue
            V = {'d': [], 'f': [], 'n': 0}
            for e in it:
                try:
                    if e.is_dir(follow_symlinks=False): V['d'].append(e.name)
                    elif e.is_file(follow_symlinks=False):
                        V['n'] += 1
                        if os.path.splitext(e.name)[1].lower() in EXTS:
                            sx = e.stat(); V['f'].append([e.name, sx.st_size, sx.st_mtime])
                except Exception: continue
            if WC is not None: WC.put(d, mt, V)
        for n in V['d']:
            if n.lower() in SKIP or n.startswith('$') or n in (LOGD, DUPD): continue
            p = os.path.join(d, n)
            if os.path.normcase(os.path.abspath(p)) == dest_n: continue
            st.append(p)
        J['done'] += V['n']
        for n, z, fm in V['f']:
            P = parse(n) if J.get('ig', True) else None
            if not P and J.get('scr'):
                P = parse_screen(n, fm)
                if P and P['scr'] not in J['scr']: P = None
            if P:
                P['src'] = os.path.join(d, n); P['size'] = z
                yield P
        J['cur'] = d


def _dest_n(dest): return os.path.normcase(os.path.abspath(dest))


def scan(E):
    c = _cfg(E)
    if not c['dest']: return {'ok': False, 'message': '先選目的地資料夾'}
    if not c['roots']: return {'ok': False, 'message': '先勾要掃哪幾顆硬碟／資料夾'}
    with _L:
        if JOB['run']: return {'ok': False, 'message': '正在跑'}
        JOB.update(run=True, stage='scan', msg='掃描中…', done=0, total=0, found=0, cur='', stop=False, plan=None, res=None, t0=time.time())
    threading.Thread(target=_scan_bg, args=(E, c), daemon=True).start()
    return {'ok': True}


def _scan_bg(E, c):
    J = JOB; dest = c['dest']; dn = _dest_n(dest)
    J['ig'] = 'ig' in c['kinds']; J['scr'] = [k for k in ('rec', 'shot') if k in c['kinds']]
    try:
        L = []
        tops = [t for r in c['roots'] for t in _roots_of(r)]
        if not c.get('skip_done', True): tops.append(dest)                 # V0.7.56 預設不掃已經分類好的（目的地）；取消「排除已分類」才再掃一次
        seen = set()
        try: WC = _WCache(E)
        except Exception: WC = None
        for t in tops:
            for P in _walk(t, dn if os.path.normcase(os.path.abspath(t)) != dn else '\0', J, WC):
                k = os.path.normcase(os.path.abspath(P['src']))
                if k in seen: continue
                seen.add(k); L.append(P); J['found'] = len(L)
            if J['stop']: break
        if WC is not None:
            J['cache'] = f'記住的資料夾 {WC.hit:,} 個、這次重讀 {WC.miss:,} 個'; WC.close()
        J['plan'] = _plan(dest, L); J['plan']['cache'] = J.get('cache', '')
        J['msg'] = '已停止' if J['stop'] else '掃完了'
    except Exception as ex:
        J['msg'] = f'掃描失敗：{ex}'
    finally:
        J['run'] = False; J['stage'] = 'plan'


def _plan(dest, L):
    """每個檔要去哪：同一張（帳號＋貼文代碼＋第幾張）而且大小一模一樣，才算重複（V0.7.44；搬的時候還會再比內容）；大小不同就兩個都留."""
    best = {}
    for P in L:
        k = (P['u'].lower(), P['code'], P['i'], P['ext'] in VID, P['size'])
        P['dst'] = target(dest, P)
        P['same'] = os.path.normcase(os.path.abspath(P['src'])) == os.path.normcase(os.path.abspath(P['dst']))
        o = best.get(k)
        if o is None or (P['same'] and not o['same']) or (P['size'] > o['size'] and not o['same']): best[k] = P
    keep = set(id(P) for P in best.values())
    mv, dup, stay = [], [], 0
    for P in L:
        if id(P) in keep:
            if P['same']: stay += 1
            else: mv.append(P)
        else: dup.append(P)
    acc = {}
    for P in L:
        if id(P) not in keep: continue
        a = acc.setdefault(P['u'], {'u': P['u'], 'img': 0, 'vid': 0, 'b': 0, 'years': {}})
        a['vid' if P['ext'] in VID else 'img'] += 1; a['b'] += P['size']
        y = time.strftime('%Y', time.localtime(P['ts'])); a['years'][y] = a['years'].get(y, 0) + 1
    srcd = {}
    for P in mv + dup:
        dk = os.path.splitdrive(P['src'])[0].upper() or os.path.dirname(P['src'])[:12]
        srcd[dk] = srcd.get(dk, 0) + 1
    kb = {id(P): best[(P['u'].lower(), P['code'], P['i'], P['ext'] in VID, P['size'])] for P in dup}
    kd = {i: o['dst'] for i, o in kb.items()}
    return {'mv': [[P['src'], P['dst'], P['size']] for P in mv], 'dup': [[P['src'], os.path.join(dest, DUPD, P['u'], os.path.basename(P['src'])), P['size'], kd[id(P)], kb[id(P)]['src']] for P in dup],
            'stay': stay, 'acc': sorted(acc.values(), key=lambda a: -(a['img'] + a['vid'])), 'srcd': srcd,
            'n': len(L), 'b_mv': sum(P['size'] for P in mv), 'b_dup': sum(P['size'] for P in dup)}


def dup_list(E, off=0, lim=60):
    """V0.7.44 看重複：每一組＝留下的那個（左）和要放進 _重複 的（右）."""
    p = JOB.get('plan')
    if not p: return {'ok': False, 'message': '先掃描'}
    D = p['dup']; out = []
    for i in range(off, min(len(D), off + lim)):
        r = D[i]; keep = r[4] if len(r) > 4 else ''
        try: kz = os.path.getsize(keep) if keep else 0
        except Exception: kz = 0
        out.append({'i': i, 'dup': r[0], 'keep': keep, 'z': r[2], 'kz': kz, 'v': os.path.splitext(r[0])[1].lower() in VID})
    return {'ok': True, 'n': len(D), 'rows': out}


def dup_file(E, i, which):
    p = JOB.get('plan')
    try: r = p['dup'][int(i)]
    except Exception: return None
    f = r[0] if which == 'dup' else (r[4] if len(r) > 4 else '')
    return f if f and os.path.isfile(f) else None


def plan_view(E, top=400):
    p = JOB.get('plan')
    if not p: return {'ok': True, 'plan': None}
    return {'ok': True, 'plan': {k: v for k, v in p.items() if k not in ('mv', 'dup')} | {'n_mv': len(p['mv']), 'n_dup': len(p['dup']), 'acc': p['acc'][:top], 'n_acc': len(p['acc']),
                                                                                       'sample': [[a, b] for a, b, _z in p['mv'][:8]], 'dsample': [[x[0], x[3]] for x in p['dup'][:8]]}}


# ---------------------------------------------------------------- 搬
def run(E):
    c = _cfg(E); p = JOB.get('plan')
    if not p or not (p['mv'] or p['dup']): return {'ok': False, 'message': '沒有要搬的（先按「掃描」）'}
    with _L:
        if JOB['run']: return {'ok': False, 'message': '正在跑'}
        JOB.update(run=True, stage='move', msg='整理中…', done=0, total=len(p['mv']) + len(p['dup']), stop=False, res=None, t0=time.time())
    threading.Thread(target=_move_bg, args=(E, c['dest'], p), daemon=True).start()
    return {'ok': True}


def _uniq(p):
    if not os.path.exists(p): return p
    b, e = os.path.splitext(p); n = 2
    while os.path.exists(f'{b} ({n}){e}'): n += 1
    return f'{b} ({n}){e}'


def _mv1(a, b):
    """搬一個檔，回傳實際的目的地；東西不會不見：跨硬碟先複製、比大小，對了才刪原檔."""
    os.makedirs(os.path.dirname(b), exist_ok=True)
    if os.path.exists(b):
        if os.path.getsize(b) == os.path.getsize(a) and os.path.normcase(os.path.abspath(a)) != os.path.normcase(os.path.abspath(b)):
            return None                                                     # 一模一樣已經在那裡 → 呼叫端改丟 _重複
        b = _uniq(b)
    try:
        os.rename(a, b); return b
    except OSError:
        pass
    tmp = b + '.igpart'
    vs_gentle.copy2(a, tmp)                                                      # V0.9.21 🐢 慢慢複製
    if os.path.getsize(tmp) != os.path.getsize(a):
        try: os.remove(tmp)
        except Exception: pass
        raise IOError('複製後大小不對')
    os.replace(tmp, b); os.remove(a)
    return b


def _same_bytes(a, b, n=1 << 16):
    """前後各 64KB 一樣、大小一樣 → 當作同一個檔."""
    try:
        if os.path.getsize(a) != os.path.getsize(b): return False
        with open(a, 'rb') as f, open(b, 'rb') as g:
            if f.read(n) != g.read(n): return False
            z = os.path.getsize(a)
            if z > 2 * n:
                f.seek(-n, 2); g.seek(-n, 2)
                if f.read(n) != g.read(n): return False
        return True
    except Exception: return False


def _move_bg(E, dest, p):
    J = JOB; ok = dup = bad = 0; errs = []
    os.makedirs(os.path.join(dest, LOGD), exist_ok=True)
    logp = os.path.join(dest, LOGD, time.strftime('%Y%m%d_%H%M%S') + '.csv')
    try:
        with open(logp, 'w', newline='', encoding='utf-8-sig') as f:
            w = csv.writer(f); w.writerow(['原本的位置', '搬到哪', '大小', '類型'])
            for kind, L in (('整理', p['mv']), ('重複', p['dup'])):
                for row in L:
                    a, b, z = row[0], row[1], row[2]
                    if kind == '重複' and len(row) > 3 and not _same_bytes(a, row[3]): b = row[3]; kind_c = '整理'   # 內容其實不一樣 → 當一般的檔，兩個都留（加 (2)）
                    else: kind_c = kind
                    if J['stop']: break
                    J['cur'] = os.path.basename(a)
                    try:
                        if not os.path.isfile(a): continue
                        r = _mv1(a, b)
                        if r is None:                                       # 目的地已經有一樣的 → 丟 _重複
                            kind_ = '重複'; r = _mv1(a, os.path.join(dest, DUPD, os.path.basename(os.path.dirname(os.path.dirname(b))), os.path.basename(a))) or _uniq(a)
                        else: kind_ = kind_c
                        if r and r != a:
                            w.writerow([a, r, z, kind_]); f.flush()
                            if kind_ == '重複': dup += 1
                            else: ok += 1
                    except Exception as ex:
                        bad += 1
                        if len(errs) < 30: errs.append(f'{os.path.basename(a)}：{ex}')
                    J['done'] += 1
        J['res'] = {'ok': ok, 'dup': dup, 'bad': bad, 'errs': errs, 'log': logp, 'sec': round(time.time() - J['t0'])}
        J['msg'] = f'✔ 整理好 {ok:,} 個' + (f'、重複 {dup:,} 個放進 {DUPD}' if dup else '') + (f'、{bad} 個失敗' if bad else '')
        try: E.log.w(f'📥 IG 整理：{J["msg"]}（紀錄 {logp}）')
        except Exception: pass
    except Exception as ex:
        J['msg'] = f'整理失敗：{ex}'
    finally:
        J['plan'] = None; J['run'] = False; J['stage'] = 'done'; _CACHE['t'] = 0


def undo(E):
    """把最近一次的整理全部搬回原本的位置."""
    c = _cfg(E); d = os.path.join(c['dest'] or '', LOGD)
    L = sorted([x for x in os.listdir(d) if x.endswith('.csv')]) if c['dest'] and os.path.isdir(d) else []
    if not L: return {'ok': False, 'message': '沒有可以復原的紀錄'}
    with _L:
        if JOB['run']: return {'ok': False, 'message': '正在跑'}
        JOB.update(run=True, stage='undo', msg='復原中…', done=0, total=0, stop=False, t0=time.time())
    threading.Thread(target=_undo_bg, args=(E, os.path.join(d, L[-1])), daemon=True).start()
    return {'ok': True}


def _undo_bg(E, logp):
    J = JOB; ok = bad = 0
    try:
        with open(logp, newline='', encoding='utf-8-sig') as f: R = list(csv.reader(f))[1:]
        J['total'] = len(R)
        for row in reversed(R):
            a, b = row[0], row[1]
            try:
                if os.path.isfile(b) and not os.path.exists(a): _mv1(b, a); ok += 1
            except Exception: bad += 1
            J['done'] += 1
        os.replace(logp, logp[:-4] + '_已復原.txt')
        J['msg'] = f'↩ 搬回去 {ok:,} 個' + (f'、{bad} 個失敗' if bad else '')
    except Exception as ex:
        J['msg'] = f'復原失敗：{ex}'
    finally:
        J['run'] = False; J['stage'] = 'done'; _CACHE['t'] = 0


def stop(E):
    JOB['stop'] = True; return {'ok': True}


def state(E):
    c = _cfg(E)
    J = {k: JOB[k] for k in ('run', 'stage', 'msg', 'done', 'total', 'found', 'cur', 'res')}
    d = os.path.join(c['dest'], LOGD) if c['dest'] else ''
    J['can_undo'] = bool(d and os.path.isdir(d) and any(x.endswith('.csv') for x in os.listdir(d)))
    return {'ok': True, 'dest': c['dest'], 'roots': c['roots'], 'kinds': c['kinds'], 'skip_done': c['skip_done'], 'job': J, 'levels': levels(E), 'has_plan': bool(JOB.get('plan'))}


# ---------------------------------------------------------------- 瀏覽（小卡、年份、檔案）
def accounts(E, force=False):
    c = _cfg(E); dest = c['dest']
    if not dest or not os.path.isdir(dest): return {'ok': True, 'rows': [], 'levels': levels(E)}
    if not force and _CACHE['acc'] is not None and _CACHE['dest'] == dest and time.time() - _CACHE['t'] < 120: rows = _CACHE['acc']
    else:
        rows = []
        for e in os.scandir(dest):
            if not e.is_dir() or e.name in (LOGD, DUPD): continue
            a = {'u': e.name, 'img': 0, 'vid': 0, 'b': 0, 'years': {}, 't0': 0, 't1': 0, 'cover': ''}
            for y in os.scandir(e.path):
                if not y.is_dir(): continue
                for f in os.scandir(y.path):
                    x = os.path.splitext(f.name)[1].lower()
                    if x not in EXTS or not f.is_file(): continue
                    try: z = f.stat().st_size
                    except Exception: z = 0
                    a['vid' if x in VID else 'img'] += 1; a['b'] += z; a['years'][y.name] = a['years'].get(y.name, 0) + 1
                    if x in IMG and x not in ('.heic', '.heif') and (not a['cover'] or (hash(f.name) & 15) == 0): a['cover'] = e.name + '/' + y.name + '/' + f.name
            if a['img'] + a['vid']: rows.append(a)
        _CACHE.update(t=time.time(), dest=dest, acc=rows)
    lv = c['lv']; cov = c['cover']
    out = [dict(a, g=lv.get(a['u'], ''), cover=cov.get(a['u']) or a['cover']) for a in rows]
    return {'ok': True, 'rows': out, 'levels': levels(E), 'dest': dest}


def files(E, u):
    c = _cfg(E); d = os.path.join(c['dest'], u)
    if not c['dest'] or not os.path.isdir(d) or '..' in u or '/' in u or '\\' in u: return {'ok': False, 'message': '找不到'}
    L = []
    for y in os.scandir(d):
        if not y.is_dir(): continue
        for f in os.scandir(y.path):
            x = os.path.splitext(f.name)[1].lower()
            if x not in EXTS: continue
            P = parse(f.name) or parse_screen(f.name) or {}
            try: z = f.stat().st_size
            except Exception: z = 0
            L.append({'r': u + '/' + y.name + '/' + f.name, 'n': f.name, 'y': y.name, 'v': x in VID, 'z': z, 'ts': P.get('ts') or 0, 'code': P.get('code', '')})
    L.sort(key=lambda r: (-int(r['y']) if r['y'].isdigit() else 0, -r['ts'], r['n']))
    return {'ok': True, 'u': u, 'rows': L, 'g': c['lv'].get(u, '')}


def file_path(E, rel):
    c = _cfg(E)
    if not c['dest'] or not rel: return None
    p = os.path.abspath(os.path.join(c['dest'], *rel.replace('\\', '/').split('/')))
    if not os.path.normcase(p).startswith(os.path.normcase(os.path.abspath(c['dest'])) + os.sep) or not os.path.isfile(p): return None
    return p


def open_folder(E, u=''):
    c = _cfg(E); p = os.path.join(c['dest'], u) if u else c['dest']
    if not p or not os.path.isdir(p): return {'ok': False, 'message': '資料夾不在'}
    try:
        if os.name == 'nt': os.startfile(p)
        return {'ok': True}
    except Exception as ex: return {'ok': False, 'message': str(ex)}
