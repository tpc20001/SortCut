"""🔁 兩邊比對（V0.6.77，不准 import Qt；電腦版、手機共用）.

左邊＝一包舊資料（例如百度網盘整包下載下來的資料夾），右邊＝現在的硬碟（例如 O:\\）。
看左邊每個檔「右邊是不是已經有了」：
  ✅ same   右邊有同名、同大小的檔
  🗑 gone   右邊沒有，但 SortCut／整理以前看過同名同大小的（已經刪掉的）
  ❓ only   只有左邊有
只比「檔名＋大小」（使用者：最快、七成以上對得上就確定）；內容像不像以後再說。
刪左邊時：✅ 每個檔順手抽查頭中尾各 64 KB 跟右邊那個一樣才刪（保險、很快）；🗑 沒有東西可以比，要另外勾才刪。
只讀右邊、絕不動右邊。
"""
import json, os, threading, time

CHUNK = 65536
SKIP_DIRS = {'$recycle.bin', 'system volume information', 'recycler', 'msocache', '$windows.~bt', '$windows.~ws', 'config.msi'}
KINDS = ('same', 'gone', 'conv', 'dir', 'only', 'diff')                     # V0.6.93 diff＝名字大小一樣、抽查內容不一樣
import re as _re
_VS = _re.compile(r'_V\d*S$', _re.I)


def _stem(n):
    """檔名去掉副檔名、SortCut 轉檔加的 _VS／_V2S（轉成 H.265 MP4 後大小、副檔名都會變）."""
    return _VS.sub('', os.path.splitext(n)[0]).strip().lower()


def _dirs(rel):
    P = [x.lower() for x in rel.split(os.sep)[:-1]]
    return ('/'.join(P[-2:]) if len(P) >= 2 else ''), (P[-1] if P else '')


def _job(E):
    return E.__dict__.setdefault('_bdc', {'run': False, 'stage': '', 'msg': '', 'n': 0, 'gen': 0, 'del': None})


def _path(E):
    return os.path.join(str(E.data), 'bdcmp.json')


def load_res(E):
    J = _job(E)
    if J.get('res') is None:
        try: J['res'] = json.load(open(_path(E), encoding='utf-8'))
        except Exception: J['res'] = None
    return J.get('res')


def _walk(root, J, gen, label):
    """(相對路徑, 大小, 修改時間)；跳過系統資料夾."""
    out = []; stack = ['']; last = 0
    while stack:
        if J['gen'] != gen: return None
        rel_d = stack.pop()
        try: it = list(os.scandir(os.path.join(root, rel_d) if rel_d else root))
        except Exception: continue
        for e in it:
            rel = os.path.join(rel_d, e.name) if rel_d else e.name
            try:
                if e.is_dir(follow_symlinks=False):
                    if e.name.lower() not in SKIP_DIRS: stack.append(rel)
                    continue
                if not e.is_file(follow_symlinks=False): continue
                st = e.stat(follow_symlinks=False); out.append((rel, st.st_size, st.st_mtime))
            except Exception: continue
        if time.time() - last > 0.5: last = time.time(); J['n'] = len(out); J['msg'] = f'讀{label}：{len(out):,} 個檔…'
    return out


def _history(E):
    """以前看過的（名字小寫, 大小）：SortCut 的影片紀錄（含不見了的）、操作紀錄、整理的紀錄."""
    H = set()
    try:
        for n, s in E.db.q('SELECT name, size FROM files WHERE size>0'): H.add((str(n).lower(), int(s)))
    except Exception: pass
    try:
        for n, s in E.db.q('SELECT name, size FROM oplog WHERE size>0'): H.add((str(n).lower(), int(s)))
    except Exception: pass
    try:
        import sys
        F = sys.modules.get('fc_app'); FE = getattr(F, 'ENG', None) if F else None
        if FE is not None:
            for p, s in FE.db.q('SELECT path, size FROM files WHERE size>0'): H.add((os.path.basename(str(p)).lower(), int(s)))
    except Exception: pass
    return H


def _fix(p):
    p = os.path.normpath(str(p or '').strip())
    if os.name == 'nt' and len(p) == 2 and p[1] == ':': p += '\\'
    return p


def start(E, left, right):
    """V0.7.27 右邊可以好幾顆（用 ; 分開）：只要任何一顆有，就算有."""
    left = _fix(left); RS = [_fix(x) for x in str(right or '').split(';') if x.strip()]
    if not os.path.isdir(left) or not RS or not all(os.path.isdir(x) for x in RS): return {'ok': False, 'message': '左邊、右邊都要選存在的資料夾'}
    nl = os.path.normcase(left).rstrip('\\/')
    for x in RS:
        nr = os.path.normcase(x).rstrip('\\/')
        if nl == nr or nl.startswith(nr + os.sep) or nr.startswith(nl + os.sep): return {'ok': False, 'message': '左邊和右邊不能是同一個，也不能一個包住另一個'}
    right = ';'.join(RS)
    J = _job(E)
    if J['run']: return {'ok': False, 'message': '已經在比了'}
    J.update(run=True, stage='walk', msg='開始…', n=0, gen=J['gen'] + 1, left=left, right=right, t0=time.time())
    threading.Thread(target=_run, args=(E, left, right, J['gen']), name='VsBdCmp', daemon=True).start()
    E.log.w(f'🔁 兩邊比對：開始 左={left} 右={right}')
    return {'ok': True, 'message': '開始比對（只讀，不會動任何檔）'}


def _run(E, left, right, gen):
    J = _job(E)
    try:
        L = _walk(left, J, gen, '左邊')
        if L is None: return
        J['nl'] = len(L)
        RS = right.split(';')
        if len(RS) == 1:
            R = _walk(right, J, gen, '右邊')
            if R is None: return
        else:                                                                   # 好幾顆：對到的位置記完整路徑
            R = []
            for k, rt in enumerate(RS):
                X = _walk(rt, J, gen, f'右邊 {k + 1}／{len(RS)}')
                if X is None: return
                R += [(os.path.join(rt, rel), sz, mt) for rel, sz, mt in X]
        J['msg'] = '比對中…'; J['stage'] = 'match'
        by_ns = {}
        for rel, sz, _mt in R: by_ns.setdefault((os.path.basename(rel).lower(), sz), rel)
        H = _history(E); rows = []
        S2, S1, D2, D1 = {}, {}, {}, {}                                              # V0.6.79 轉過檔（大小、副檔名變了）：用「資料夾（最後兩層）＋檔名（去掉副檔名、_VS）」對
        for rel, _sz, _mt in R:
            d2, d1 = _dirs(rel); st = _stem(os.path.basename(rel))
            if d2: S2.setdefault((d2, st), rel); D2.setdefault(d2, os.path.dirname(rel))
            if d1: S1.setdefault((d1, st), rel); D1.setdefault(d1, os.path.dirname(rel))
        for rel, sz, mt in sorted(L, key=lambda x: x[0].lower()):
            nm = os.path.basename(rel).lower(); m = by_ns.get((nm, sz)); k = 'same'
            if m is None:
                if (nm, sz) in H: k = 'gone'
                else:
                    d2, d1 = _dirs(rel); st = _stem(nm)
                    m = (S2.get((d2, st)) if d2 else None) or (S1.get((d1, st)) if not d2 and d1 else None)
                    if m: k = 'conv'
                    else:
                        m = D2.get(d2) if d2 else D1.get(d1) if d1 else None; k = 'dir' if m else 'only'
            rows.append([rel, sz, k, m or ''])
        res = {'left': left, 'right': right.split(';')[0], 'rights': right, 't': time.time(), 'sec': round(time.time() - J['t0']), 'nl': len(L), 'nr': len(R), 'rows': rows}; _summ(res)
        if J['gen'] != gen: return
        tmp = _path(E) + '.tmp'
        with open(tmp, 'w', encoding='utf-8') as f: json.dump(res, f, ensure_ascii=False)
        os.replace(tmp, _path(E)); J['res'] = res; _keep(E, res)
        J['msg'] = f"比完了：同名同大小 {res['pct_b']}%（容量）；連以前刪掉、轉過檔的算數量 {res['pct_n_c']}%（{time.time() - J['t0']:.0f} 秒）"
        E.log.w(f"🔁 兩邊比對：左 {len(L):,} 個、右 {len(R):,} 個；同名同大小 {res['tot']['same'][0]:,}、以前刪過 {res['tot']['gone'][0]:,}、轉過檔 {res['tot']['conv'][0]:,}、右邊有資料夾 {res['tot']['dir'][0]:,}、只有左邊 {res['tot']['only'][0]:,}；容量 {res['pct_b']}%")
    except Exception as ex:
        J['msg'] = f'比對失敗：{ex}'; E.log.err('🔁 兩邊比對')
    finally:
        if J['gen'] == gen: J['run'] = False; J['stage'] = ''


def _summ(res):
    """總表、比例、每個最外層資料夾（刪完重算）."""
    tot = {k: [0, 0] for k in KINDS}; top = {}
    for rel, sz, k, _m in res['rows']:
        tot[k][0] += 1; tot[k][1] += sz
        t_ = rel.split(os.sep)[0] if os.sep in rel else '（最外層的檔）'
        d = top.setdefault(t_, {k_: [0, 0] for k_ in KINDS}); d[k][0] += 1; d[k][1] += sz
    n = len(res['rows']) or 1; b = sum(v[1] for v in tot.values()) or 1
    res.update(tot=tot, nl=len(res['rows']), pct_n=round(100 * tot['same'][0] / n, 1), pct_b=round(100 * tot['same'][1] / b, 1),
               pct_n_g=round(100 * (tot['same'][0] + tot['gone'][0]) / n, 1), pct_b_g=round(100 * (tot['same'][1] + tot['gone'][1]) / b, 1),
               pct_n_c=round(100 * (tot['same'][0] + tot['gone'][0] + tot['conv'][0]) / n, 1), pct_n_d=round(100 * (tot['same'][0] + tot['gone'][0] + tot['conv'][0] + tot['dir'][0]) / n, 1),
               top=sorted(([k_, v] for k_, v in top.items()), key=lambda x: -sum(y[1] for y in x[1].values())))


HIST_MAX = 20


def _hdir(E): return os.path.join(str(E.data), 'bdcmp_hist')


def _keep(E, res):
    """V0.6.92 每次比完留一份報告（最多 20 份，舊的刪掉）."""
    try:
        d = _hdir(E); os.makedirs(d, exist_ok=True); p = os.path.join(d, f"{int(res['t'])}.json")
        with open(p + '.tmp', 'w', encoding='utf-8') as f: json.dump(res, f, ensure_ascii=False)
        os.replace(p + '.tmp', p)
        F = sorted(x for x in os.listdir(d) if x.endswith('.json'))
        for x in F[:-HIST_MAX]: os.remove(os.path.join(d, x))
        _RP.clear()
    except Exception: E.log.err('🔁 留報告')


_RP = {}


def reports(E):
    """之前的報告（新的在上面）：時間、兩邊、百分比."""
    d = _hdir(E); out = []
    try: F = sorted((x for x in os.listdir(d) if x.endswith('.json')), reverse=True)
    except Exception: F = []
    for x in F:
        r = _RP.get(x)
        if r is None:
            try:
                R = json.load(open(os.path.join(d, x), encoding='utf-8'))
                if 'pct_n_c' not in R: _summ(R)
                r = _RP[x] = {'id': x[:-5], 't': R.get('t'), 'left': R.get('left'), 'right': R.get('right'), 'nl': R.get('nl'), 'nr': R.get('nr'),
                              'pct_b': R.get('pct_b'), 'pct_n': R.get('pct_n'), 'pct_n_c': R.get('pct_n_c'), 'tot': R.get('tot')}
            except Exception: continue
        out.append(r)
    return out


def prev_of(E, R):
    """同樣兩邊、上一次的報告（比這次多對上幾 %）."""
    if not R: return None
    for r in reports(E):
        if r['left'] == R.get('left') and r['right'] == R.get('right') and (r['t'] or 0) < (R.get('t') or 0) - 1: return r
    return None


def open_report(E, rid):
    """看之前的某一份：變成現在的結果（樹狀圖、清單都用它）."""
    J = _job(E)
    if J.get('run'): return {'ok': False, 'message': '正在比對，先等它比完'}
    p = os.path.join(_hdir(E), f'{int(rid)}.json')
    try: R = json.load(open(p, encoding='utf-8'))
    except Exception as ex: return {'ok': False, 'message': f'讀不到這份：{ex}'}
    if 'pct_n_c' not in R: _summ(R)
    with open(_path(E) + '.tmp', 'w', encoding='utf-8') as f: json.dump(R, f, ensure_ascii=False)
    os.replace(_path(E) + '.tmp', _path(E)); J['res'] = R
    return {'ok': True, 'message': '打開 ' + time.strftime('%m/%d %H:%M', time.localtime(R.get('t') or 0)) + ' 的報告'}


def verify(E):
    """V0.6.93 🔬 抽查內容：「✅ 右邊有」的每個檔，頭中尾各 64 KB 跟右邊比；不一樣的改成「⚠ 內容不一樣」（不會被刪）."""
    J = _job(E); R = load_res(E)
    if not R: return {'ok': False, 'message': '先比對一次'}
    if J['run'] or (J.get('del') or {}).get('run'): return {'ok': False, 'message': '正在比對／刪除，等它做完'}
    J.update(run=True, stage='verify', msg='抽查內容…', gen=J['gen'] + 1, t0=time.time()); gen = J['gen']

    def go():
        try:
            rows = [r for r in R['rows'] if r[2] == 'same' and r[3]]; ok = bad = 0; okb = 0; n = len(rows); t_ = time.time()
            for i, r in enumerate(rows):
                if J['gen'] != gen: return
                a = os.path.join(R['left'], r[0]); b = os.path.join(R['right'], r[3])
                if _same(a, b, r[1]): ok += 1; okb += r[1]
                elif os.path.isfile(a) and os.path.isfile(b): r[2] = 'diff'; bad += 1
                if time.time() - t_ > 0.5: t_ = time.time(); J['msg'] = f'🔬 抽查內容 {i + 1:,}／{n:,}：一樣 {ok:,}、不一樣 {bad:,}'
            tb = sum(r[1] for r in R['rows']) or 1
            R['vf'] = {'t': time.time(), 'ok': ok, 'okb': okb, 'bad': bad, 'n': n, 'pct_b': round(100 * okb / tb, 1)}; _summ(R)
            with open(_path(E) + '.tmp', 'w', encoding='utf-8') as f: json.dump(R, f, ensure_ascii=False)
            os.replace(_path(E) + '.tmp', _path(E)); _keep(E, R)
            J['msg'] = f"🔬 抽查完了：{ok:,} 個內容一樣（容量 {R['vf']['pct_b']}%）" + (f"、⚠ {bad:,} 個名字大小一樣但內容不一樣（不會被刪）" if bad else '') + f"（{time.time() - J['t0']:.0f} 秒）"
            E.log.w('🔁 兩邊比對 ' + J['msg'])
        except Exception as ex: J['msg'] = f'抽查失敗：{ex}'; E.log.err('🔁 抽查內容')
        finally:
            if J['gen'] == gen: J['run'] = False; J['stage'] = ''
    threading.Thread(target=go, name='VsBdVerify', daemon=True).start()
    return {'ok': True, 'message': '開始抽查內容（頭中尾各 64 KB，只讀）'}


def to_xfer_plan(E, kinds=('only',)):
    """V0.6.94 左邊這幾類的檔 → 右邊同樣的相對位置；回傳要傳多少、右邊剩多少."""
    import shutil
    R = load_res(E)
    if not R: return {'ok': False, 'message': '先比對一次'}
    K_ = set(kinds) & {'only', 'dir', 'diff'} or {'only'}
    P = []; b = 0
    for rel, sz, k, _m in R['rows']:
        if k not in K_: continue
        a = os.path.join(R['left'], rel); t = os.path.join(R['right'], rel)
        if k == 'diff': t = os.path.splitext(t)[0] + '（左邊的）' + os.path.splitext(t)[1]   # 內容不一樣：另存，不蓋掉右邊的
        P.append([a, t]); b += sz
    try: fr = shutil.disk_usage(R['right']).free
    except Exception: fr = None
    return {'ok': True, 'pairs': P, 'n': len(P), 'b': b, 'free': fr, 'short': fr is not None and b > fr, 'right': R['right']}


def to_xfer(E, kinds=('only',), mode='copy'):
    """排進 🚛 穩定搬檔（一個檔一個檔放到右邊同樣的位置；右邊已經有同名同大小的會跳過）."""
    p = to_xfer_plan(E, kinds)
    if not p.get('ok'): return p
    if not p['n']: return {'ok': False, 'message': '沒有要傳的'}
    if p['short']: return {'ok': False, 'message': f"右邊剩 {p['free'] / 1e9:.1f} GB，放不下 {p['b'] / 1e9:.1f} GB"}
    import vs_xfer as XF
    return XF.enqueue_pairs(E, p['pairs'], mode, p['right'], '🔁 兩邊比對「只有左邊有」→ 右邊')


VEXT = ('.mp4', '.mkv', '.avi', '.mov', '.wmv', '.flv', '.ts', '.m4v', '.webm', '.rmvb', '.3gp', '.mts', '.m2ts', '.mpg', '.mpeg')


def dur_check(E):
    """V0.7.09 ⏱ 「🔄 轉過檔」的影片：兩邊都讀影片長度（ffprobe），差 2 秒內＝同一部（只讀，不改分類）."""
    J = _job(E); R = load_res(E)
    if not R: return {'ok': False, 'message': '先比對一次'}
    if J['run'] or (J.get('del') or {}).get('run'): return {'ok': False, 'message': '正在比對／刪除，等它做完'}
    fp = getattr(E, 'ffprobe', '') or ''
    if not fp: return {'ok': False, 'message': '找不到 ffprobe，讀不了影片長度'}
    rows = [r for r in R['rows'] if r[2] == 'conv' and r[3] and r[0].lower().endswith(VEXT)]
    if not rows: return {'ok': False, 'message': '沒有「🔄 轉過檔」的影片'}
    J.update(run=True, stage='dur', msg='讀影片長度…', gen=J['gen'] + 1, t0=time.time()); gen = J['gen']

    def go():
        import core
        ok = bad = un = 0; okb = 0; B = []; t_ = time.time()
        try:
            for i, r in enumerate(rows):
                if J['gen'] != gen: return
                a = core.probe(fp, os.path.join(R['left'], r[0])); b = core.probe(fp, os.path.join(R['right'], r[3]))
                if not (a.get('ok') and b.get('ok') and a.get('dur') and b.get('dur')): un += 1
                elif abs(a['dur'] - b['dur']) <= 2.0: ok += 1; okb += r[1]
                else: bad += 1; B.append([r[0], round(a['dur'], 1), round(b['dur'], 1)])
                if time.time() - t_ > 0.5: t_ = time.time(); J['msg'] = f'⏱ 讀影片長度 {i + 1:,}／{len(rows):,}：一樣 {ok:,}、不一樣 {bad:,}、讀不到 {un:,}'
            R['dur'] = {'t': time.time(), 'n': len(rows), 'ok': ok, 'okb': okb, 'bad': bad, 'un': un, 'badl': B[:200]}
            with open(_path(E) + '.tmp', 'w', encoding='utf-8') as f: json.dump(R, f, ensure_ascii=False)
            os.replace(_path(E) + '.tmp', _path(E)); _keep(E, R)
            J['msg'] = f"⏱ 轉過檔的 {len(rows):,} 部：長度一樣 {ok:,} 部" + (f"、⚠ 不一樣 {bad:,} 部" if bad else '') + (f"、讀不到 {un:,} 部" if un else '') + f"（{time.time() - J['t0']:.0f} 秒）"
            E.log.w('🔁 兩邊比對 ' + J['msg'])
        except Exception as ex: J['msg'] = f'讀影片長度失敗：{ex}'; E.log.err('🔁 讀影片長度')
        finally:
            if J['gen'] == gen: J['run'] = False; J['stage'] = ''
    threading.Thread(target=go, name='VsBdDur', daemon=True).start()
    return {'ok': True, 'message': f'開始讀 {len(rows):,} 部「轉過檔」影片的長度（只讀）'}


def stop(E):
    J = _job(E); J['gen'] += 1; J['run'] = False; J['stage'] = ''; J['msg'] = '停了'
    D = J.get('del')
    if D: D['stop'] = True
    return {'ok': True, 'message': '停了'}


def view(E, kind='', top='', off=0, lim=200, q=''):
    """畫面要的：進度、總表、每個最外層資料夾的比例、清單（一頁一頁）."""
    J = _job(E); R = load_res(E)
    out = {'ok': True, 'run': J['run'], 'stage': J['stage'], 'msg': J['msg'], 'n': J.get('n', 0), 'del': {k: v for k, v in (J.get('del') or {}).items() if k != 'stop'} or None}
    if not R:
        try: out['nrep'] = len(reports(E))
        except Exception: pass
        return out
    if 'pct_n_c' not in R or 'conv' not in R.get('tot', {}): _summ(R)
    out.update({k: R.get(k) for k in ('left', 'right', 'rights', 't', 'sec', 'nl', 'nr', 'tot', 'pct_n', 'pct_b', 'pct_n_g', 'pct_b_g', 'pct_n_c', 'pct_n_d', 'vf', 'dur')}); out['top'] = R['top'][:300]
    try: out['prev'] = prev_of(E, R); out['nrep'] = len(reports(E)); out['weekly'] = weekly(E)
    except Exception: pass
    rows = R['rows']
    if kind in KINDS: rows = [r for r in rows if r[2] == kind]
    if top: rows = [r for r in rows if (r[0].split(os.sep)[0] if os.sep in r[0] else '（最外層的檔）') == top]
    if q: q_ = q.lower(); rows = [r for r in rows if q_ in r[0].lower()]
    out['count'] = len(rows); out['rows'] = rows[int(off):int(off) + max(1, min(1000, int(lim)))]
    return out


def tree(E, d='', kinds=('same', 'gone', 'only')):
    """V0.6.78 樹狀圖：d 這一層底下的子資料夾（各類幾個、多大，只算勾的那幾類）和這層的檔."""
    R = load_res(E)
    if not R: return {'ok': False, 'message': '先比對'}
    K_ = set(k for k in kinds if k in KINDS) or set(KINDS); d = str(d or '').strip('\\/').replace('/', os.sep); pre = d + os.sep if d else ''
    D = {}; F = []
    for rel, sz, k, m in R['rows']:
        if k not in K_ or (pre and not rel.startswith(pre)): continue
        rest = rel[len(pre):]
        if os.sep in rest:
            x = D.setdefault(rest.split(os.sep, 1)[0], {k_: [0, 0] for k_ in KINDS}); x[k][0] += 1; x[k][1] += sz
        else: F.append([rest, sz, k, m, rel])
    dirs = [{'name': n, 'rel': pre + n, 'tot': v, 'n': sum(a[0] for a in v.values()), 'b': sum(a[1] for a in v.values())} for n, v in D.items()]
    dirs.sort(key=lambda x: -x['b'])                                           # 像 TreeSize：大的在上面
    return {'ok': True, 'dir': d, 'left': R['left'], 'dirs': dirs, 'files': sorted(F, key=lambda x: -x[1])[:3000], 'nfiles': len(F)}


def csv_text(E, kinds=KINDS):
    """V0.6.78 匯出清單（Excel 打得開：UTF-8 BOM）."""
    import csv, io
    R = load_res(E)
    if not R: return ''
    K_ = set(kinds) or set(KINDS); f = io.StringIO(); w = csv.writer(f); L_ = {'same': '右邊有', 'gone': '以前刪掉的', 'conv': '轉過檔（同資料夾同檔名）', 'dir': '右邊有這個資料夾', 'only': '只有左邊有', 'diff': '名字大小一樣、內容不一樣'}
    w.writerow(['類別', '左邊的檔', '大小(bytes)', '右邊對到的檔', '左邊資料夾', '右邊硬碟'])
    for rel, sz, k, m in R['rows']:
        if k in K_: w.writerow([L_[k], rel, sz, m, R['left'], R['right']])
    return '\ufeff' + f.getvalue()


def html_report(E):
    """V0.7.15 📄 一頁 HTML 報告（手機也看得懂、可以傳給別人）：總表、每個最外層資料夾、「只有左邊有」的清單（最多 5000 個）."""
    R = load_res(E)
    if not R: return ''
    if 'pct_n_c' not in R: _summ(R)
    esc = lambda x: str(x).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')   # 舊 EXE 沒有 html 模組
    fb = lambda b: f'{b / 1e12:.2f} TB' if b >= 1e12 else f'{b / 1e9:.1f} GB' if b >= 1e9 else f'{b / 1e6:.1f} MB' if b >= 1e6 else f'{b / 1e3:.0f} KB'
    K = [('same', '✅ 右邊有（同名同大小）', '#2ecc71'), ('gone', '🗑 以前刪掉的', '#f0ad4e'), ('conv', '🔄 轉過檔', '#2f9bff'), ('dir', '📁 右邊有資料夾', '#a66cff'), ('only', '❓ 只有左邊有', '#e5484d'), ('diff', '⚠ 內容不一樣', '#ff3fa4')]
    t = R['tot']; tb = sum(v[1] for v in t.values()) or 1
    bar = lambda v, a: ''.join(f'<i style="width:{100 * (v.get(k, [0, 0])[1]) / (a or 1):.2f}%;background:{c}"></i>' for k, _n, c in K)
    H = [f"""<!doctype html><html lang="zh-Hant"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>兩邊比對報告</title>
<style>body{{font:15px system-ui,sans-serif;background:#111418;color:#e6edf6;margin:0;padding:16px;max-width:980px;margin:auto}}h1{{font-size:20px}}.big{{font-size:40px;font-weight:800}}.bar{{display:flex;height:12px;border-radius:6px;overflow:hidden;background:#2a3340}}.bar i{{display:block}}
table{{width:100%;border-collapse:collapse;font-size:13px}}td,th{{padding:4px 6px;border-bottom:1px solid #2a3340;text-align:left;vertical-align:top}}td.n{{text-align:right;white-space:nowrap}}.mu{{color:#8a96a8;font-size:12px}}.k{{display:inline-block;width:10px;height:10px;border-radius:2px;margin-right:4px}}</style>
<h1>🔁 兩邊比對報告</h1><div class="mu">{esc(time.strftime('%Y-%m-%d %H:%M', time.localtime(R.get('t') or 0)))}・左（舊資料包）{esc(R['left'])} ⇄ 右（硬碟）{esc(R['right'])}・左邊 {R['nl']:,} 個檔、右邊 {R.get('nr', 0):,} 個檔</div>
<p><span class="big" style="color:{'#2ecc71' if R['pct_b'] >= 70 else '#f0ad4e'}">{R['pct_b']}%</span> 的容量右邊已經有（同名同大小）<br><span class="mu">數量 {R['pct_n']}%；連以前刪掉的 {R['pct_n_g']}%；再加轉過檔 {R.get('pct_n_c')}%；再加有資料夾 {R.get('pct_n_d')}%</span></p>
<div class="bar">{bar(t, tb)}</div><table style="margin-top:8px">"""]
    H += [f'<tr><td><span class="k" style="background:{c}"></span>{n}</td><td class="n">{t.get(k, [0, 0])[0]:,} 個</td><td class="n">{fb(t.get(k, [0, 0])[1])}</td></tr>' for k, n, c in K if t.get(k, [0, 0])[0]]
    H.append('</table>')
    if R.get('vf'): H.append(f"<p>🔬 抽查內容：{R['vf']['ok']:,} 個一樣（容量 {R['vf']['pct_b']}%）" + (f"、⚠ {R['vf']['bad']:,} 個不一樣" if R['vf']['bad'] else '') + '</p>')
    if R.get('dur'): H.append(f"<p>⏱ 轉過檔的 {R['dur']['n']:,} 部：長度一樣 {R['dur']['ok']:,}" + (f"、⚠ 不一樣 {R['dur']['bad']:,}" if R['dur']['bad'] else '') + '</p>')
    H.append('<h2 style="font-size:16px">📁 每個最外層資料夾（大的在上面）</h2><table><tr><th>資料夾</th><th></th><th class="n">大小</th><th class="n">右邊有</th></tr>')
    for nm, v in R['top'][:300]:
        a = sum(x[1] for x in v.values()); H.append(f'<tr><td>{esc(nm)}</td><td style="width:30%"><div class="bar">{bar(v, a)}</div></td><td class="n">{fb(a)}</td><td class="n">{100 * v.get("same", [0, 0])[1] / (a or 1):.0f}%</td></tr>')
    H.append('</table>')
    O = [r for r in R['rows'] if r[2] == 'only']
    if O:
        H.append(f'<h2 style="font-size:16px">❓ 只有左邊有（{len(O):,} 個' + ('，只列最大的 5000 個' if len(O) > 5000 else '') + '）</h2><table>')
        H += [f'<tr><td>{esc(r[0])}</td><td class="n">{fb(r[1])}</td></tr>' for r in sorted(O, key=lambda x: -x[1])[:5000]]
        H.append('</table>')
    H.append('<p class="mu">SortCut 兩邊比對：只比檔名＋大小（不讀內容）；右邊只讀、沒有動過。</p></html>')
    return '\n'.join(H)


def file_path(E, rel):
    """左邊這個檔的完整路徑（一定要在比對結果裡、在左邊資料夾裡面）."""
    R = load_res(E)
    if not R: return None
    rel = str(rel or '').replace('/', os.sep).strip(os.sep)
    J = _job(E); S_ = J.get('_rels')
    if S_ is None or J.get('_rels_t') != R.get('t') or len(S_) != len(R['rows']): S_ = J['_rels'] = set(r[0] for r in R['rows']); J['_rels_t'] = R.get('t')
    if rel not in S_: return None
    p = os.path.normpath(os.path.join(R['left'], rel)); root = os.path.normcase(os.path.normpath(R['left']))
    return p if os.path.normcase(p).startswith(root) and os.path.isfile(p) else None


def open_file(E, rel, how='open'):
    """在這台電腦上打開（用預設程式）或在檔案總管裡選起來."""
    p = file_path(E, rel)
    if not p: return {'ok': False, 'message': '找不到這個檔（可能已經刪了或搬走了）'}
    try:
        if os.name != 'nt': return {'ok': False, 'message': '只有 Windows 可以'}
        if how == 'reveal':
            import subprocess; subprocess.Popen(['explorer', '/select,', p])
        else: os.startfile(p)                                                     # noqa
        return {'ok': True, 'message': '已在電腦上打開' if how != 'reveal' else '已在檔案總管選起來'}
    except Exception as ex: return {'ok': False, 'message': f'打不開：{ex}'}


def _same(a, b, sz):
    """頭、中、尾各 64 KB 一樣＝同一個檔（大小已經一樣）."""
    try:
        with open(a, 'rb') as fa, open(b, 'rb') as fb:
            for pos in sorted({0, max(0, sz // 2 - CHUNK // 2), max(0, sz - CHUNK)}):
                fa.seek(pos); fb.seek(pos)
                if fa.read(CHUNK) != fb.read(CHUNK): return False
        return True
    except Exception: return False


def delete(E, kinds=('same',), top=''):
    """刪左邊：✅ 抽查內容跟右邊一樣才刪；🗑 要另外勾（沒有東西可以比）。永久刪（為了空出空間）、刪完清空資料夾."""
    J = _job(E); R = load_res(E)
    if J['run'] or (J.get('del') or {}).get('run'): return {'ok': False, 'message': '正在跑，等一下'}
    if not R: return {'ok': False, 'message': '先比對'}
    kinds = [k for k in kinds if k in ('same', 'gone', 'conv')]
    if not kinds: return {'ok': False, 'message': '沒有選要刪哪些'}
    rows = [r for r in R['rows'] if r[2] in kinds and (not top or (r[0].split(os.sep)[0] if os.sep in r[0] else '（最外層的檔）') == top)]
    if not rows: return {'ok': False, 'message': '沒有符合的檔'}
    D = J['del'] = {'run': True, 'total': len(rows), 'done': 0, 'ok': 0, 'ok_b': 0, 'skip': 0, 'fail': 0, 'msg': '開始刪…', 'stop': False}
    threading.Thread(target=_del_run, args=(E, R, rows, D), name='VsBdDel', daemon=True).start()
    E.log.w(f"🔁 兩邊比對：開始刪左邊 {len(rows):,} 個（{','.join(kinds)}{'，只有 ' + top if top else ''}）")
    return {'ok': True, 'message': f'開始刪 {len(rows):,} 個（✅ 每個順手抽查頭中尾跟右邊一樣才刪）'}


def _del_run(E, R, rows, D):
    left, right = R['left'], R['right']; dirs = set(); gone = set(); last = 0
    try:
        for rel, sz, k, m in rows:
            if D['stop']: D['msg'] = '停了'; break
            a = os.path.join(left, rel)
            try:
                if not os.path.isfile(a) or os.path.getsize(a) != sz: D['skip'] += 1; continue
                if k == 'same':
                    b = os.path.join(right, m)
                    if not (os.path.isfile(b) and os.path.getsize(b) == sz and _same(a, b, sz)): D['skip'] += 1; continue
                os.remove(a); D['ok'] += 1; D['ok_b'] += sz; dirs.add(os.path.dirname(a)); gone.add(rel)
                try: E.oplog('bdcmp_del', src=a, size=sz, detail=f'兩邊比對：{k}' + (f'（右邊 {m}）' if m else ''))
                except Exception: pass
            except Exception as ex:
                D['fail'] += 1; E.log.w(f'🔁 刪不掉 {a}：{ex}')
            finally:
                D['done'] += 1
                if time.time() - last > 0.5: last = time.time(); D['msg'] = f"刪了 {D['ok']:,} 個（{D['ok_b'] / 1e9:.1f} GB）、跳過 {D['skip']:,}"
        root_n = os.path.normcase(os.path.normpath(left))
        for d in sorted(dirs, key=len, reverse=True):                                  # 刪完變空的資料夾一路往上清（不刪左邊最外層本身）
            p = d
            while os.path.normcase(os.path.normpath(p)) != root_n and os.path.normcase(p).startswith(root_n):
                try: os.rmdir(p)
                except OSError: break
                p = os.path.dirname(p)
        R['rows'] = [r for r in R['rows'] if r[0] not in gone]
        _summ(R)
        try:
            tmp = _path(E) + '.tmp'
            with open(tmp, 'w', encoding='utf-8') as f: json.dump(R, f, ensure_ascii=False)
            os.replace(tmp, _path(E))
        except Exception: pass
        D['msg'] = f"刪好了：{D['ok']:,} 個、空出 {D['ok_b'] / 1e9:.1f} GB；跳過 {D['skip']:,} 個（內容對不上或檔案變了，留著）" + (f"、失敗 {D['fail']:,}" if D['fail'] else '')
        E.log.w('🔁 兩邊比對：' + D['msg'])
    except Exception as ex:
        D['msg'] = f'刪到一半出錯：{ex}'; E.log.err('🔁 兩邊比對刪檔')
    finally:
        D['run'] = False


# ------------------------------------------------------------------ V0.7.27 每週自動比一次（預設關），結果有變才通知
def weekly(E):
    W = E.cfg.get('bdcmp_weekly') or {}
    return {'on': bool(W.get('on')), 'left': W.get('left') or '', 'right': W.get('right') or '', 'last': W.get('last') or 0}


def weekly_set(E, on):
    J = _job(E); R = load_res(E) or {}
    left = J.get('left') or R.get('left') or ''; right = J.get('right') or R.get('rights') or R.get('right') or ''
    if on and not (left and right): return {'ok': False, 'message': '先比一次（選好左右兩邊），才知道每週要比哪兩邊'}
    W = dict(E.cfg.get('bdcmp_weekly') or {}); W.update(on=bool(on), left=left, right=right); W.setdefault('last', time.time())
    E.cfg.set('bdcmp_weekly', W); start_weekly(E)
    return {'ok': True, 'message': (f'📅 每週自動比一次：{left} ↔ {right}（結果有變才通知）' if on else '每週自動比：關')}


def start_weekly(E):
    G = E.__dict__.setdefault('_bdcW', {})
    G['E'] = E
    if G.get('t') and G['t'].is_alive(): return

    def loop():
        while True:
            time.sleep(1800); e = G.get('E')
            try:
                if e is None or getattr(e, 'alive', lambda: True)() is False: return
                W = e.cfg.get('bdcmp_weekly') or {}
                if not W.get('on') or time.time() - float(W.get('last') or 0) < 7 * 86400 or _job(e)['run']: continue
                if not (os.path.isdir(W.get('left') or '') and os.path.isdir(W.get('right') or '')): continue
                try:
                    D_ = e.drive_busy() or {}                                     # 這兩顆硬碟有別的在讀寫：晚點再比
                    if any(str(k)[:1].upper() in (W['left'][:1].upper(), W['right'][:1].upper()) for k in D_): continue
                except Exception: pass
                W = dict(W); W['last'] = time.time(); e.cfg.set('bdcmp_weekly', W)
                before = (prev_of(e, {'left': W['left'], 'right': W['right'], 't': time.time() + 10}) or {}).get('pct_b')
                if not start(e, W['left'], W['right']).get('ok'): continue
                while _job(e)['run']: time.sleep(10)
                R = load_res(e) or {}; now = R.get('pct_b')
                if now is not None and before is not None and abs(now - before) >= 0.1:
                    try:
                        import vs_xfer; vs_xfer._event(e, 'bdcmp', f'🔁 每週比對：{os.path.basename(W["left"].rstrip(chr(92) + "/")) or W["left"]} 對上 {before}% → {now}%')
                    except Exception: pass
                e.log.w(f'🔁 每週自動比對：{before}% → {now}%')
            except Exception:
                try: e.log.err('🔁 每週自動比對')
                except Exception: pass
    G['t'] = threading.Thread(target=loop, name='BdWeekly', daemon=True); G['t'].start()
