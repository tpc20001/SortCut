"""🖼 JPG 圖片快速分類（V0.6.71，不准 import Qt；電腦版、手機共用）.

流程：最上面選資料夾（先選硬碟，一層一層往下）→「開始篩選」→ 這個資料夾（含所有子資料夾）裡的圖片排成一排
→ 中間一張大圖、左右各兩張越來越淡（Cover Flow）→ 按右邊分類（或數字鍵）只「記下來」、馬上跳下一張
→ 告一段落按「▶ 開始移動」才一次搬進各分類的資料夾（跟 MP4 影片快速分類同一套分類、同一套搬檔、可以在隔離區復原）。
圖片不用先做預覽：瀏覽器／Qt 看得懂的格式（JPG、PNG、GIF、WEBP、BMP）小於 4 MB 直接給原檔；太大的、HEIC、TIFF 用 FFmpeg 縮成 1600 寬（快取）。
"""
import os, string, threading, time

import fc_fcore as fcore

IMG = {'.jpg', '.jpeg', '.png', '.gif', '.webp', '.bmp', '.heic', '.heif', '.tif', '.tiff', '.jfif'}
NATIVE = {'.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.jfif': 'image/jpeg', '.png': 'image/png', '.gif': 'image/gif', '.webp': 'image/webp', '.bmp': 'image/bmp'}
RAW_MAX = 4_000_000                                                             # 原檔小於這個直接給（不用等縮圖）
SKIP = {'$recycle.bin', 'system volume information', 'recycler', '$windows.~bt', 'windows', 'program files', 'program files (x86)', 'programdata', 'appdata', 'tiklive 工作暫存', 'tiklive 舊帳號暫存'}


def drives():
    """這台電腦有哪些硬碟（Windows：C:\\、D:\\…）."""
    if os.name != 'nt': return ['/']
    return [f'{L}:\\' for L in string.ascii_uppercase if os.path.exists(f'{L}:\\')]


def dirs(path=''):
    """下拉選單用：這一層有哪些子資料夾（空白＝列硬碟）."""
    path = str(path or '').strip()
    if not path: return {'ok': True, 'path': '', 'up': '', 'dirs': [{'n': d, 'p': d} for d in drives()], 'drive': True}
    p = os.path.normpath(path)
    if os.name == 'nt' and len(p) == 2 and p[1] == ':': p += '\\'
    if not os.path.isdir(fcore.lp(p)): return {'ok': False, 'message': f'找不到資料夾 {p}（硬碟沒接上？）'}
    D = []
    try:
        with os.scandir(fcore.lp(p)) as it:
            for e in it:
                try:
                    if e.is_dir(follow_symlinks=False) and not e.name.startswith('.') and e.name.lower() not in SKIP: D.append(e.name)
                except OSError: pass
    except OSError as ex: return {'ok': False, 'message': f'讀不到 {p}：{ex}'}
    up = os.path.dirname(p.rstrip('\\/')) if os.path.dirname(p.rstrip('\\/')) != p.rstrip('\\/') else ''
    if (os.name == 'nt' and len(p) <= 3) or p in ('/', ''): up = ''
    return {'ok': True, 'path': p, 'up': up, 'dirs': [{'n': n, 'p': os.path.join(p, n)} for n in sorted(D, key=str.lower)[:3000]]}


def _job(E):
    return E.__dict__.setdefault('_jpg_job', {'run': False, 'folder': '', 'n': 0, 'ids': [], 'msg': '', 't': 0, 'gen': 0})


def load(E, folder, flt='todo', order='path', kind='photo'):
    """開始篩選：背景把這個資料夾（含子資料夾）的圖片登記進整理的資料庫，再排出清單（還沒分類的）."""
    folder = os.path.normpath(str(folder or '').strip())
    if not folder or not os.path.isdir(fcore.lp(folder)): return {'ok': False, 'message': '先選一個資料夾'}
    J = _job(E)
    if J['run'] and J['folder'] == folder: return {'ok': True, 'message': '已經在讀了'}
    J.update(run=True, folder=folder, n=0, ids=[], msg='讀資料夾…', t=time.time(), gen=J['gen'] + 1, flt=flt, order=order, kind=kind)
    threading.Thread(target=_load_job, args=(E, folder, flt, order, J['gen'], kind), name='FcJpgLoad', daemon=True).start()
    E.log.w(f'{"🎞 MP4" if kind == "video" else "🖼 JPG"} 開始篩選 {folder}')
    return {'ok': True, 'message': f'讀 {folder} 的{"影片" if kind == "video" else "圖片"}…'}


def _load_job(E, folder, flt, order, gen, kind='photo'):
    J = _job(E); B = []; n = 0; t_ = time.time()
    try:
        root = next((r for r in E.fc_list('roots') if fcore.under(folder, r)), folder)       # 在「要整理的資料夾」裡：跟著它（之後全部重新掃描不會打架）
        for p, size, mt, ext in fcore.walk(folder):
            if J['gen'] != gen: return
            k_ = fcore.kind_of(ext) if kind == 'video' else ('photo' if str(ext).lower() in IMG else '')
            if k_ != kind or not size: continue
            B.append((p, root, size, mt, ext.lower(), kind, t_)); n += 1
            if len(B) >= 2000: E.db.xm(E.UPSERT, B); B = []; J['n'] = n; J['msg'] = f'找到 {n:,} 張…'
        if B: E.db.xm(E.UPSERT, B)
        J['n'] = n; J['msg'] = '排清單…'
        ids = list_ids(E, folder, flt, order) if kind == 'photo' else []                   # 🎞 MP4：只登記，清單照原本影片分類的規則排（要先做 16 格）
        if J['gen'] != gen: return
        J['ids'] = list(ids); J['msg'] = (f'{len(ids):,} 張' + ('還沒分類' if flt == 'todo' else '')) if kind == 'photo' else f'{n:,} 部影片'
        E.log.w(f'{kind}：{folder} 有 {n:,} 個，{len(ids):,} 個要分（{time.time() - t_:.1f} 秒）')
        try: E.fc_kick()
        except Exception: pass
    except Exception as ex:
        J['msg'] = f'讀不了：{ex}'; E.log.err('🖼 JPG 篩選')
    finally:
        if J['gen'] == gen: J['run'] = False


def load_paths(E, paths, label='🧠 AI 找到的'):
    """V0.7.26 AI 找照片「送去 JPG 快速分類」：不是整個資料夾，就是這幾張（照給的順序）."""
    P = [os.path.normpath(p) for p in paths if p and os.path.isfile(fcore.lp(p))][:20000]
    if not P: return {'ok': False, 'message': '照片都找不到了'}
    try: folder = os.path.commonpath(P)
    except ValueError: folder = os.path.dirname(P[0])
    if os.path.isfile(fcore.lp(folder)): folder = os.path.dirname(folder)
    J = _job(E); t_ = time.time()
    J.update(run=True, folder=folder, n=0, ids=[], msg='讀選的照片…', t=t_, gen=J['gen'] + 1, flt='list', order='list', kind='photo', label=label); gen = J['gen']

    def job():
        try:
            roots = E.fc_list('roots'); B = []
            for p in P:
                try: st = os.stat(fcore.lp(p))
                except OSError: continue
                root = next((r for r in roots if fcore.under(p, r)), os.path.dirname(p))
                B.append((p, root, st.st_size, st.st_mtime, os.path.splitext(p)[1].lower(), 'photo', t_))
            for i in range(0, len(B), 2000): E.db.xm(E.UPSERT, B[i:i + 2000])
            idx = {}
            for i in range(0, len(P), 900):
                c = P[i:i + 900]; idx.update({r[1]: int(r[0]) for r in E.db.q(f"SELECT id, path FROM files WHERE path IN ({','.join('?' * len(c))})", c)})
            if J['gen'] != gen: return
            J['ids'] = [idx[p] for p in P if p in idx]; J['n'] = len(J['ids']); J['msg'] = f"{label} {len(J['ids']):,} 張"
            E.log.w(f"🖼 JPG：{label} {len(J['ids']):,} 張")
        except Exception as ex: J['msg'] = f'讀不了：{ex}'; E.log.err('🖼 JPG 送來的照片')
        finally:
            if J['gen'] == gen: J['run'] = False
    threading.Thread(target=job, name='FcJpgPaths', daemon=True).start()
    return {'ok': True, 'message': f'{len(P):,} 張送去 JPG 快速分類'}


def list_ids(E, folder, flt='todo', order='path'):
    """這個資料夾（含子資料夾）裡的圖片；不跳過重複的、半壞的（你要每一張都看到）."""
    W = {'todo': 't.fid IS NULL', 'all': '1', 'wait': 't.moved=0'}.get(flt, 't.fid IS NULL')
    fo = fcore.like_esc(os.path.normpath(folder).rstrip('\\/'))
    O = {'path': 'f.path', 'taken': 'COALESCE(f.taken, f.mtime), f.path', 'size': 'f.size DESC, f.path'}.get(order, 'f.path')
    ext = ','.join("'%s'" % e for e in sorted(IMG))
    R = E.db.q(f"SELECT f.id FROM files f LEFT JOIN vc_tag t ON t.fid=f.id WHERE f.kind='photo' AND f.state='' AND f.size>0 AND LOWER(f.ext) IN ({ext}) "
               f"AND (f.path LIKE ? ESCAPE '^' OR f.path LIKE ? ESCAPE '^') AND {W} ORDER BY {O}", (fo + '\\%', fo + '/%'))
    return [int(r[0]) for r in R]


def state(E, with_ids=False):
    J = _job(E); out = {'ok': True, 'run': J['run'], 'folder': J['folder'], 'n': J['n'], 'msg': J['msg'], 'count': len(J['ids']), 'gen': J['gen'], 'kind': J.get('kind', 'photo')}
    if with_ids: out['ids'] = J['ids']
    return out


def items(E, ids):
    """一批圖片的名字、大小、目前分到哪類（回上一張時要看得到你選了什麼）."""
    ids = [int(x) for x in ids][:400]
    if not ids: return {}
    q = ','.join('?' * len(ids))
    T = {r[0]: (r[1], r[2]) for r in E.db.q(f'SELECT fid, cat, moved FROM vc_tag WHERE fid IN ({q})', ids)}
    out = {}
    for r in E.db.q(f'SELECT id, path, size, w, h, taken, mtime FROM files WHERE id IN ({q})', ids):
        c, mv = T.get(r[0], (0, 0))
        out[int(r[0])] = {'id': r[0], 'name': os.path.basename(r[1]), 'dir': os.path.dirname(r[1]), 'size': r[2] or 0, 'w': r[3] or 0, 'h': r[4] or 0, 't': r[5] or r[6] or 0, 'cat': c or 0, 'moved': mv or 0}
    return out


def img_path(E, fid, w=1600):
    """給畫面看的圖：(路徑, MIME)。瀏覽器看得懂的小檔直接原檔；其他用 FFmpeg 縮好的（快取）."""
    f = E.fc_file(int(fid))
    if not f or not f.get('path'): return None, ''
    ext = os.path.splitext(f['path'])[1].lower(); w = max(320, min(1600, int(w or 1600)))
    if ext in NATIVE and (f.get('size') or 0) <= RAW_MAX and os.path.isfile(fcore.lp(f['path'])): return fcore.lp(f['path']), NATIVE[ext]
    p = E.fc_thumb(int(fid), w)
    if p: return p, 'image/jpeg'
    if ext in NATIVE and os.path.isfile(fcore.lp(f['path'])): return fcore.lp(f['path']), NATIVE[ext]   # 縮不了（沒有 FFmpeg）：大檔也直接給
    return None, ''


def pending(E, folder=''):
    """分好、還沒搬的圖片（這個資料夾裡的；空白＝全部）."""
    R = E.db.q("SELECT t.fid, f.path FROM vc_tag t JOIN files f ON f.id=t.fid WHERE t.moved=0 AND f.kind='photo' AND f.state=''")
    return [int(r[0]) for r in R if not folder or fcore.under(r[1], folder)]


def stats(E, folder=''):
    """V0.6.96 📊 這個資料夾：幾張、每類分了幾張（還沒搬／已搬）、還剩幾張沒分."""
    C = {c['id']: c for c in E.vc.cats()}; tot = 0; un = 0; by = {}
    for r in E.db.q("SELECT f.id, f.path, f.size, t.cat, t.moved FROM files f LEFT JOIN vc_tag t ON t.fid=f.id WHERE f.kind='photo' AND f.state=''"):
        if folder and not fcore.under(r[1], folder): continue
        tot += 1
        if r[3] is None or r[3] not in C: un += 1; continue
        x = by.setdefault(r[3], [0, 0, 0]); x[1 if r[4] else 0] += 1; x[2] += r[2] or 0
    cats = [{'id': k, 'name': C[k]['name'], 'color': C[k].get('color') or '', 'pend': v[0], 'moved': v[1], 'b': v[2]} for k, v in by.items()]
    cats.sort(key=lambda x: [c['id'] for c in E.vc.cats()].index(x['id']) if x['id'] in C else 999)
    return {'ok': True, 'tot': tot, 'left': un, 'done': tot - un, 'cats': cats}


def preview(E, folder=''):
    """V0.6.96 ▶ 開始移動前：會搬到哪些資料夾、各幾張、多大."""
    ids = set(pending(E, folder)); C = {c['id']: c for c in E.vc.cats()}; sub = E.cfg.get('vc_sub') or ''; G = {}
    for r in E.db.q("SELECT t.fid, t.cat, t.sub, f.path, f.size, f.taken, f.mtime, f.date_src FROM vc_tag t JOIN files f ON f.id=t.fid WHERE t.moved=0 AND f.state=''"):
        r = dict(r)
        if r['fid'] not in ids or r['cat'] not in C: continue
        try: d = E.vc.target_dir(C[r['cat']], r, sub)
        except Exception: d = '?'
        x = G.setdefault((C[r['cat']]['name'], d), [0, 0]); x[0] += 1; x[1] += r['size'] or 0
    return {'ok': True, 'n': len(ids), 'b': sum(v[1] for v in G.values()), 'to': [{'cat': k[0], 'dir': k[1], 'n': v[0], 'b': v[1]} for k, v in sorted(G.items(), key=lambda x: -x[1][0])]}


def undo_last(E):
    """V0.6.96 ↩ 復原上一次「開始移動」那一批（搬回原本的位置、變回分好還沒搬）."""
    L = E.cfg.get('jpg_last_move') or {}
    if not L.get('ids'): return {'ok': False, 'message': '沒有可以復原的'}
    if E.vc.mv.get('run'): return {'ok': False, 'message': '還在搬，等它搬完'}
    F = set(int(x) for x in L['ids'])
    M = [r[0] for r in E.db.q("SELECT id, fid FROM moves WHERE undone=0 AND id>? AND reason LIKE '分類：%'", (int(L.get('m0') or 0),)) if r[1] in F]
    if not M: E.cfg.set('jpg_last_move', {}); return {'ok': False, 'message': '這一批已經復原過了（或沒有真的搬）'}
    r = E.fc_undo(M); E.cfg.set('jpg_last_move', {}); E.log.w(f'🖼 JPG：復原上一批 {r.get("done", 0)} 張'); return r


def move(E, folder=''):
    """▶ 開始移動：把分好、還沒搬的圖片一次搬進各分類的資料夾（背景）."""
    ids = pending(E, folder)
    if not ids: return {'ok': False, 'message': '沒有分好、還沒搬的圖片'}
    m0 = (E.db.one('SELECT MAX(id) FROM moves') or [0])[0] or 0
    ok = E.vc.move_start(ids); E.log.w(f'🖼 JPG：開始移動 {len(ids):,} 張（{folder or "全部"}）')
    if ok: E.cfg.set('jpg_last_move', {'m0': m0, 'ids': ids[:200000], 't': time.time(), 'folder': folder})
    return {'ok': ok, 'n': len(ids), 'message': f'🚚 開始移動 {len(ids):,} 張（背景做，可以繼續分）' if ok else '已經在搬了，等一下再按'}
