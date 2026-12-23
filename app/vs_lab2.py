"""🧪 AI 大腦分析：主程式這一端（V0.8.99）. 只用標準函式庫；算的事都在 AI 工人（vs_b2_lab.py），這裡管：測試資料夾、考題、👍👎、評分、每次的結果.

評分：準 65%＋速度 35%.
  準＝每個考題，前 12 名裡有幾個是對的。對的答案從哪來：子資料夾名字當考題 → 那個子資料夾裡的檔案；其他的 → 過半數做法都找到的；你按過 👍👎 就照你的改.
  速度＝最快的那種花的時間 ÷ 這種花的時間（不含載入模型）.
"""
import os, re, sys, json, time, threading
from pathlib import Path
import vs_brain2 as B

TOP = 12
L_ = sys.__dict__.setdefault('_vs_lab2', {'dl': {}, 'cnt': {}, 'lock': threading.RLock()})
PLAIN = {'dcim', 'camera', 'screenshots', 'sub', 'new folder', '新增資料夾', '新資料夾', '照片', '影片', '圖片', 'photo', 'photos', 'video', 'videos', 'image', 'images', 'pictures', 'temp', 'tmp', '測試', 'test', '其他', 'other'}


def ldir(E):
    d = Path(B.ddir(E)) / 'lab'; d.mkdir(parents=True, exist_ok=True); return d


def cfg(E): return dict(E.cfg.get('b2_lab') or {})


def _norm(p): return os.path.normcase(os.path.normpath(str(p or ''))).rstrip(os.sep)


def _load(f, dv):
    try: return json.loads(Path(f).read_text(encoding='utf-8'))
    except Exception: return dv


def _save(f, o):
    t = Path(str(f) + '.tmp'); t.write_text(json.dumps(o, ensure_ascii=False), encoding='utf-8'); os.replace(str(t), str(f))


# ------------------------------------------------------------------ 考題
def folder_qs(root):
    """子資料夾（兩層內）名字當考題：{考題: [資料夾]}；日期、編號、DCIM 這種看不出內容的不要."""
    Q = {}
    def go(d, k):
        try: S_ = sorted((e for e in os.scandir(d) if e.is_dir()), key=lambda e: e.name)
        except OSError: return
        for e in S_[:60]:
            if e.name.startswith(('.', '$')): continue
            n = re.sub(r'^\d+[\s._、-]+', '', e.name); n = ' '.join(re.sub(r'[_]+', ' ', n).split())
            if n.lower() not in PLAIN and len(n) <= 30 and not re.search(r'\d{4}', n) and (re.search(r'[\u4e00-\u9fff]', n) or re.search(r'[A-Za-z]{3}', n)): Q.setdefault(n, []).append(e.path)
            if k < 2: go(e.path, k + 1)
    if root and os.path.isdir(root): go(root, 1)
    return dict(list(Q.items())[:30])


def fqs(root):
    """folder_qs，10 秒內不重看硬碟（頁面每 2 秒問一次）."""
    C = L_['cnt'].get(root)
    if not C or time.time() - C[0] > 10: C = L_['cnt'][root] = (time.time(), folder_qs(root))
    return C[1]


def questions(E, root):
    """這個資料夾的考題：[{q, auto, on}]."""
    c = (cfg(E).get('qs') or {}).get(_norm(root)) or {}; off = set(c.get('off') or []); A = fqs(root); add = [q for q in (c.get('add') or []) if q not in A]
    return [{'q': q, 'auto': True, 'on': q not in off} for q in A] + [{'q': q, 'auto': False, 'on': True} for q in add]


def _qset(E, root, fn):
    c = cfg(E); Q = dict(c.get('qs') or {}); k = _norm(root); o = {'add': list((Q.get(k) or {}).get('add') or []), 'off': list((Q.get(k) or {}).get('off') or [])}
    fn(o); Q[k] = o; c['qs'] = Q; E.cfg.set('b2_lab', c)


def q_edit(E, d):
    root = cfg(E).get('dir') or ''
    if not root: return {'ok': False, 'message': '先選測試資料夾'}
    new = [' '.join(x.split())[:60] for x in re.split(r'[,，、\n]', str(d.get('add') or '')) if x.strip()]
    if len(questions(E, root)) + len(new) > 60: return {'ok': False, 'message': '考題最多 60 個'}

    def go(o):
        for q in new:
            if q in o['off']: o['off'].remove(q)
            elif q not in o['add']: o['add'].append(q)
        for q in ([d['del']] if d.get('del') else []):
            if q in o['add']: o['add'].remove(q)
        if d.get('tog'): o['off'].remove(d['tog']) if d['tog'] in o['off'] else o['off'].append(d['tog'])
    _qset(E, root, go); return {'ok': True}


# ------------------------------------------------------------------ 做法（這一版：每個下載好的模型一種；影片都用標準抽法）
def workflows(E):
    import vs_ai as A
    skip = set(cfg(E).get('skip') or []); cur = B.index_model(E); out = []
    for k, m in enumerate(A.MODELS, 1):
        out.append({'id': f'm{k}', 'name': m[1], 'model': m[0], 'mb': m[2], 'lang': m[3], 'note': m[5], 'wf': {}, 'have': A.have_model(E, m[0]), 'on': m[0] not in skip, 'cur': m[0] == cur, 'dl': dict(A._G(E)['dl'].get(m[0]) or {})})
    if 'fake' in (E.cfg.get('ai_models') or []): out.append({'id': 'fake', 'name': '測試模型', 'model': 'fake', 'mb': 0, 'lang': '-', 'note': '開發測試用', 'wf': {}, 'have': True, 'on': 'fake' not in skip, 'cur': cur == 'fake', 'dl': {}})
    return out


def dl_all(E):
    """還沒有的模型一個一個下載（不同時，免得網路塞滿）."""
    import vs_ai as A
    D = L_['dl']
    if D.get('run'): return {'ok': False, 'message': '已經在下載了'}
    if not A.installed(E): return {'ok': False, 'message': '先到 AI 大腦 2.0 最下面「⚙ AI 元件和模型」安裝 AI 元件'}
    Q = [m[0] for m in A.MODELS if not A.have_model(E, m[0]) and m[0] not in set(cfg(E).get('skip') or [])]
    if not Q: return {'ok': True, 'message': '勾的模型都下載好了'}
    D.update(run=True, stop=False, msg='')

    def go():
        bad = []
        try:
            for n in Q:
                if D.get('stop'): break
                A.download(E, n); time.sleep(0.5)
                while (A._G(E)['dl'].get(n) or {}).get('run'):
                    if D.get('stop'): A._G(E)['dl'][n]['cancel'] = True
                    time.sleep(1)
                if not A.have_model(E, n) and not D.get('stop'): bad.append(A.INFO[n][1])
            D['msg'] = '停了' if D.get('stop') else '都下載好了' if not bad else '沒下載成功：' + '、'.join(bad) + '（再按一次會重試）'
        except Exception as ex: D['msg'] = f'下載出錯：{ex}'[:150]
        finally: D['run'] = False
    threading.Thread(target=go, name='Lab2Dl', daemon=True).start()
    return {'ok': True, 'message': f'開始下載 {len(Q)} 個模型（一個一個來，共約 {sum(A.INFO[n][2] for n in Q) / 1000:.1f} GB）'}


# ------------------------------------------------------------------ 開跑／停
def _busy_txt():
    """開跑時這台還有誰在忙（速度會偏慢，要寫出來）."""
    try:
        import vs_dance as D
        L = []
        if D.S['job'].get('run') or D.HS.get('scs'): L.append('跳舞精華 AI')
        if D.PXJ: L.append('轉 480p')
        t = D.SBS.get('tl') or {}
        if t.get('want') and time.time() - float(t.get('t') or 0) <= 60: L.append('TikLive')
        return '、'.join(L)
    except Exception: return ''


def start(E, rid=''):
    """rid 空＝整個重跑一次；有 rid＝那一次只補考新加的考題."""
    import vs_ai as A
    root = cfg(E).get('dir') or ''
    if B.lab_run() or L_.get('starting'): return {'ok': False, 'message': '分析已經在跑了'}
    if rid:
        if not re.fullmatch(r'[\d-]+', rid): return {'ok': False, 'message': '找不到這一次'}
        O = _load(ldir(E) / rid / 'run.json', None)
        if not O: return {'ok': False, 'message': '找不到這一次'}
        root = O['dir']; WF = [w for w in O['wfs'] if w.get('st') == 'done' and (w['model'] == 'fake' or A.have_model(E, w['model']))]
    else: WF = [w for w in workflows(E) if w['have'] and w['on']]
    if not root or not os.path.isdir(root): return {'ok': False, 'message': '先選測試資料夾' if not root else f'找不到 {root}（硬碟沒接上？）'}
    qs = [q['q'] for q in questions(E, root) if q['on']]
    if not WF: return {'ok': False, 'message': '沒有可以比的模型：先下載、再打勾'}
    if not qs: return {'ok': False, 'message': '先出考題：打幾個要找的字（例如 牛仔褲、海邊）'}
    rid2 = rid or time.strftime('%Y%m%d-%H%M%S'); pe, ve, sk = B.exts(); ff, fp = B.ffs(E); L_['starting'] = True; L_['err'] = ''
    import vs_dance
    busy = _busy_txt()
    try: vs_dance.brain_first(240)                                               # 測的時候跳舞先等（跑完兩分鐘內自己換回來）
    except Exception: pass

    def go():
        try:
            B._swap_stale(E); w = B.worker(E); B.G['cap'] = 0
            r = w.call('lab', timeout=120, **{'rid': rid2, 'what': 'exam' if rid else 'run', 'dir': root, 'out': str(ldir(E) / rid2), 'mdata': str(A.adir(E)), 'ff': ff, 'ffprobe': fp, 'pext': pe, 'vext': ve, 'skip': sk, 'qs': qs, 'keep': B.index_model(E), 'busy': busy,
                       'wfs': [{k: x[k] for k in ('id', 'name', 'model', 'wf')} for x in WF]})
            if not r.get('ok'): L_['err'] = r.get('message') or '開不起來'; return
            time.sleep(1)
            while B.lab_run():                                                   # 跑的時候告訴工人 FFmpeg 被壓到幾 %（平常是建索引那條線在做）
                if not B.job_get(E).get('on'): B._cap(E)
                time.sleep(2)
        except Exception as ex: L_['err'] = f'{type(ex).__name__}: {ex}'[:200]
        finally:
            L_['starting'] = False
            try: vs_dance.TURN.update(prio=False, until=0)                       # 跑完：跳舞馬上換回來
            except Exception: pass
    threading.Thread(target=go, name='Lab2', daemon=True).start()
    return {'ok': True, 'id': rid2, 'message': f'開始：{len(WF)} 種做法、{len(qs)} 個考題' + (f'（{busy}也在跑，速度會偏慢）' if busy else '')}


def stop(E):
    w = B.G.get('w')
    if w and w.alive() and B.lab_run(): threading.Thread(target=w.call, args=('lab_stop',), kwargs={'timeout': 10}, daemon=True).start(); return {'ok': True, 'message': '停下來中…'}
    return {'ok': True}


# ------------------------------------------------------------------ 評分
def marks(E, root): return (_load(ldir(E) / 'marks.json', {}).get(_norm(root)) or {})


def mark(E, rid, q, i, v):
    """👍（1）👎（-1）；再按一次＝拿掉（0）。記在資料夾上，下次重跑也算."""
    O = _load(ldir(E) / rid / 'run.json', None) if re.fullmatch(r'[\d-]+', str(rid)) else None
    if not O or not 0 <= int(i) < len(O['files']): return {'ok': False, 'message': '找不到'}
    with L_['lock']:
        f = ldir(E) / 'marks.json'; M = _load(f, {}); m = M.setdefault(_norm(O['dir']), {}).setdefault(str(q), {}); p = O['files'][int(i)]['p']
        if int(v): m[p] = 1 if int(v) > 0 else -1
        else: m.pop(p, None)
        _save(f, M)
    return {'ok': True}


def score(O, FQ, MK):
    """回 (每種做法的分數 {id: {...}}, 每個考題 {q: {src, n, hit:{id: 比例}}})。FQ＝子資料夾考題；MK＝你按的 👍👎."""
    F = O['files']; D = [w for w in O['wfs'] if w.get('st') == 'done']; T = O.get('tops') or {}; Qs = {}
    np_ = [_norm(f['p']) for f in F]
    dead = set.intersection(*[{x[0] for x in (w.get('bad') or [])} for w in D]) if D else set()   # 每種做法都讀不開的檔：不算在答案裡
    for q in O.get('qs') or []:
        W = [w['id'] for w in D if q in (T.get(w['id']) or {})]
        if not W: continue
        if FQ.get(q): pre = tuple(_norm(d) + os.sep for d in FQ[q]); R = {i for i, p in enumerate(np_) if p.startswith(pre)}; src = 'dir'
        elif len(W) >= 2:
            c = {}
            for w in W:
                for x in T[w][q]: c[x[0]] = c.get(x[0], 0) + 1
            R = {i for i, n in c.items() if n * 2 > len(W)}; src = 'most'
        else: R = set(); src = ''
        R -= dead
        m = MK.get(q) or {}
        if m:
            for i, f in enumerate(F):
                v = m.get(f['p'])
                if v == 1: R.add(i)
                elif v == -1: R.discard(i)
            src = 'you'
        Qs[q] = {'src': src, 'n': len(R), 'ok': sorted(i for i in R if any(x[0] == i for w in W for x in T[w][q])), 'hit': {w: round(sum(x[0] in R for x in T[w][q][:TOP]) / min(TOP, len(R)), 3) for w in W} if R else {}}
    fast = min((w['wall'] for w in D if w.get('wall')), default=0); S = {}
    for w in D:
        h = [x['hit'][w['id']] for x in Qs.values() if w['id'] in x['hit']]; acc = sum(h) / len(h) if h else None; spd = fast / w['wall'] if w.get('wall') else None
        S[w['id']] = {'acc': acc, 'spd': spd, 'nq': len(h), 'tot': 0.65 * acc + 0.35 * spd if acc is not None and spd is not None else None}
    return S, Qs


def best(S):
    g = lambda k: max((x for x in S if S[x][k] is not None), key=lambda x: S[x][k], default='')
    return {'acc': g('acc'), 'spd': g('spd'), 'tot': g('tot')}


def runs(E, root):
    out = []; d = ldir(E); C = L_.setdefault('rc', {})
    for r in sorted((x.name for x in d.iterdir() if x.is_dir()), reverse=True)[:60]:
        f = d / r / 'run.json'
        try: mt = f.stat().st_mtime
        except OSError: continue
        if (C.get(r) or (0,))[0] != mt:
            O = _load(f, None)
            if not O: continue
            C[r] = (mt, {'id': r, 't': O['t'], 'dir': O['dir'], 'nw': sum(w.get('st') == 'done' for w in O['wfs']), 'end': O.get('end') or ''})
        if _norm(C[r][1]['dir']) == _norm(root): out.append(C[r][1])
    return out


def result(E, rid):
    if not re.fullmatch(r'[\d-]+', str(rid)): return {'ok': False, 'message': '找不到這一次'}
    O = _load(ldir(E) / rid / 'run.json', None)
    if not O: return {'ok': False, 'message': '找不到這一次'}
    MK = marks(E, O['dir']); S, Q = score(O, fqs(O['dir']), MK); use = {x[0] for t in O['tops'].values() for L in t.values() for x in L}
    F = O['files']; W = [dict(w, bad=len(w.get('bad') or []), bad1=[[F[i]['p'], e] for i, e in (w.get('bad') or [])[:5]], sc=S.get(w['id'])) for w in O['wfs']]
    ix = {f['p']: i for i, f in enumerate(F)}
    return {'ok': True, 'id': rid, 't': O['t'], 't1': O.get('t1'), 'dir': O['dir'], 'end': O.get('end') or '', 'why': O.get('why') or '', 'busy': O.get('busy') or '', 'warm': O.get('warm', True), 'np': sum(f['k'] == 'p' for f in F), 'nv': sum(f['k'] == 'v' for f in F),
            'all_p': O.get('all_p'), 'all_v': O.get('all_v'), 'wfs': W, 'tops': O['tops'], 'qs': [dict(Q[q], q=q) for q in O['qs'] if q in Q], 'best': best(S), 'files': {i: [F[i]['p'], F[i]['k']] for i in use},
            'marks': {q: {ix[p]: v for p, v in m.items() if p in ix} for q, m in MK.items()}}


def state(E):
    import vs_ai as A
    c = cfg(E); root = c.get('dir') or ''; o = {'ok': True, 'dir': root, 'inst': A.installed(E), 'wfs': workflows(E), 'dl': dict(L_['dl']), 'run': B.lab_run() or bool(L_.get('starting')), 'ev': dict(B.G['ev'].get('lab') or {}), 'err': L_.get('err') or '', 'there': bool(root and os.path.isdir(root))}
    if o['run'] and not B.lab_run(): o['ev'] = {'msg': '準備中…（正在換 AI 工人）'}
    o['qs'] = questions(E, root) if o['there'] else []; o['runs'] = runs(E, root) if root else []
    if o['there']: r = B.count(E, [root]); o['cnt'] = {k: r.get(k) for k in ('p', 'v', 'z', 'more')}
    return o


def post(E, d):
    a = d.get('a')
    if a == 'dir':
        p = os.path.normpath(str(d.get('p') or '').strip())
        if not os.path.isdir(p): return {'ok': False, 'message': f'找不到：{p}'}
        c = cfg(E); c['dir'] = p; E.cfg.set('b2_lab', c); return {'ok': True}
    if a == 'q': return q_edit(E, d)
    if a == 'wf':
        c = cfg(E); s = set(c.get('skip') or []); m = str(d.get('m') or ''); s.discard(m) if m in s else s.add(m); c['skip'] = sorted(s); E.cfg.set('b2_lab', c); return {'ok': True}
    if a == 'dl': return dl_all(E)
    if a == 'dl_stop': L_['dl']['stop'] = True; return {'ok': True, 'message': '停止下載中…'}
    if a == 'start': return start(E, str(d.get('id') or ''))
    if a == 'stop': return stop(E)
    if a == 'mark': return mark(E, d.get('id'), d.get('q'), d.get('i') or 0, d.get('v') or 0)
    return {'ok': False, 'message': f'沒有這個功能：{a}'}
