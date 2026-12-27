"""🔁 轉檔的來源（V0.9.25）：硬碟拔掉的不列、不能加、不算在排隊；檔案真的不在的自己拿掉.

- away(E)：現在碰不到的影片庫（拔掉、斷線、代號被別顆硬碟占了、整個資料夾不見）. 不只看設定裡的影片庫，清單裡有的都看
- verify(E, ids)：加進排隊以前，一部一部對過檔案還在不在（一個資料夾只看一次）
- tidy(E)：排隊的定時整理. 檔案不在 → 拿掉；硬碟沒接上 → 先擱著、不算在排隊，24 小時沒接回來就拿掉
只動清單，不動任何檔案；預覽圖、分級都留著.
"""
import os
import time

HOLD = 86400.0                                                                   # 硬碟拔掉多久以後，排著的就拿掉
OUT = 'cv_state=CASE WHEN cv_redo>0 THEN 3 ELSE 5 END, cv_redo=0'                # 跟「取消」一樣：重轉的回到「轉好了」


def _st(E): return E.__dict__.setdefault('_cvq', {'roots': (0.0, []), 'ex': {}, 'fd': {}, 't': 0.0, 'tv': 0.0})


def _up(E, r, S):
    """這個影片庫現在碰得到嗎（設定裡的照原本的判斷：連硬碟序號都對）."""
    if r in {str(x) for x in E.cfg.get('roots') or []}: return not E.root_offline(r)
    c = S['ex'].get(r)
    if c and time.time() - c[0] < 20: return c[1]
    try: ok = os.path.exists(r)
    except Exception: ok = False
    S['ex'][r] = (time.time(), ok); return ok


def away(E):
    S = _st(E); t, R = S['roots']
    if time.time() - t > 120:
        try: R = [str(x[0]) for x in E.db.q("SELECT DISTINCT root FROM files WHERE missing=0 AND root!=''")]
        except Exception: pass
        S['roots'] = (time.time(), R)
    return sorted(r for r in set(R) | {str(x) for x in E.cfg.get('roots') or []} if r and not _up(E, r, S))


def sql(E):
    """接在 WHERE 後面：硬碟沒接上的不算."""
    try: L = away(E)
    except Exception: L = []
    return " AND COALESCE(root,'') NOT IN (" + ','.join("'" + r.replace("'", "''") + "'" for r in L) + ')' if L else ''


def under(E, folder):
    """這個資料夾在哪一個沒接上的影片庫底下（沒有 → ''）."""
    f = str(folder or '').lower().rstrip('\\/').replace('/', '\\') + '\\'
    return next((r for r in away(E) if f.startswith(r.lower().rstrip('\\/').replace('/', '\\') + '\\')), '')


def _gone(E, rows):
    if rows: E.db.xm('UPDATE files SET missing=1, cv_state=CASE WHEN cv_state=1 THEN (CASE WHEN cv_redo>0 THEN 3 ELSE 0 END) WHEN cv_state=4 THEN 0 ELSE cv_state END, cv_redo=0 WHERE id=?', [(int(r['id']),) for r in rows]); E.info_c['t'] = 0


def verify(E, ids, budget=8.0):
    """→ (檔案真的在的 id, 幾部硬碟沒接上, 幾部檔案不在了). 超過 budget 秒還沒看完的先當作在（真的要轉的時候還會再看一次）."""
    ids = [int(i) for i in ids]; Q = {}; t0 = time.time(); off = set(away(E)); na = 0; G = []; bad = set()
    for i in range(0, len(ids), 500):
        for r in E.db.q(f"SELECT id,path,folder,name,root,cv_redo FROM files WHERE id IN ({','.join(map(str, ids[i:i + 500]))})"):
            if str(r['root']) in off or str(r['path'])[:1] == '|': na += 1; bad.add(int(r['id']))
            elif not r['cv_redo']: Q.setdefault(str(r['folder']), []).append(r)
    for f, L in Q.items():
        if time.time() - t0 > budget: break
        try: N = {x.name.lower() for x in os.scandir(f)}
        except (FileNotFoundError, NotADirectoryError): N = None
        except OSError: continue                                                 # 沒權限、忙：看不出來就不要亂說不在
        M = [r for r in L if N is None or (str(r['name']).lower() not in N and not os.path.exists(r['path']))]
        if not M: continue
        rt = str(M[0]['root'])
        if rt and (E.root_offline(rt, fresh=True) if rt in {str(x) for x in E.cfg.get('roots') or []} else not os.path.exists(rt)): na += len(L); bad |= {int(r['id']) for r in L}; continue      # 看到一半拔掉了：不是檔案不見
        G += M; bad |= {int(r['id']) for r in M}
    _gone(E, G); return [i for i in ids if i not in bad], na, len(G)


def drop_dirs(E, rows, budget=2.0):
    """清單上的影片，整個資料夾已經不在的 → 記成不見了. 回傳有沒有拿掉東西."""
    C = _st(E)['fd']; now = time.time(); D = set()
    for f, rt in {(str(r['folder']), str(r.get('root') or '')) for r in rows}:
        c = C.get(f)
        if c and now - c < 300: continue
        if time.time() - now > budget: break
        try: os.stat(f); C[f] = now
        except (FileNotFoundError, NotADirectoryError): D.add(f)
        except OSError: pass
    if len(C) > 20000: C.clear()
    n = 0
    for f in D: n += verify(E, [r['id'] for r in rows if str(r['folder']) == f])[2]
    return n > 0


def name(E, root):
    """給人看的：「H 槽」，隔離的寫硬碟的名字."""
    r = str(root)
    if r.startswith('|'): I = (E.cfg.get('parked') or {}).get(r.split('|')[1]) or {}; r = str(I.get('root') or ''); lb = str(I.get('label') or ''); return f'{r[:1].upper()} 槽' + (f'（{lb}）' if lb else '') if r[1:2] == ':' else lb or '拔掉的硬碟'
    return f'{r[:1].upper()} 槽' if r[1:2] == ':' else r


def _waiting(E):
    """排著、可是硬碟沒接上的."""
    off = set(away(E)); return [r for r in E.db.q('SELECT id,root,path,size,missing FROM files WHERE cv_state=1') if str(r['path'])[:1] == '|' or str(r['root']) in off]


def view(E):
    """轉檔頁「硬碟沒接上的」那一塊."""
    W = _waiting(E); D = {}
    for r in W: k = name(E, r['root']); d = D.setdefault(k, [0, 0]); d[0] += 1; d[1] += int(r['size'] or 0)
    return {'n': len(W), 'bytes': sum(d[1] for d in D.values()), 'drives': [[k, *v] for k, v in sorted(D.items())]}


def drop(E):
    """拿掉硬碟沒接上的."""
    L = [(int(r['id']),) for r in _waiting(E)]
    if L: E.db.xm(f'UPDATE files SET {OUT} WHERE id=? AND cv_state=1', L); E.log.w(f'🔁 轉檔排隊：硬碟沒接上的 {len(L):,} 部拿掉了（檔案和紀錄都沒動）')
    return len(L)


def tidy(E):
    """轉檔那條線每半分鐘叫一次."""
    S = _st(E); now = time.time()
    if now - S['t'] < 30: return
    S['t'] = now; off = set(away(E)); A = {}; G = []; ok = []
    for r in E.db.q('SELECT id,root,path,missing FROM files WHERE cv_state=1'):
        if str(r['path'])[:1] == '|' or str(r['root']) in off: A.setdefault(name(E, r['root']), []).append(int(r['id']))
        elif r['missing']: G.append(int(r['id']))
        else: ok.append(int(r['id']))
    if G: E.db.xm(f'UPDATE files SET {OUT} WHERE id=? AND cv_state=1', [(i,) for i in G]); E.log.w(f'🔁 轉檔排隊：{len(G):,} 部檔案已經不在了，拿掉')
    T = dict(E.cfg.get('cv_away') or {}); N = {k: float(T.get(k) or now) for k in A}
    for k in [k for k, t in N.items() if now - t > HOLD]:
        E.db.xm(f'UPDATE files SET {OUT} WHERE id=? AND cv_state=1', [(i,) for i in A[k]]); N.pop(k); E.log.w(f'🔁 轉檔排隊：{k} 拔掉超過一天，排著的 {len(A[k]):,} 部拿掉（檔案和紀錄都沒動；接回來要轉再加）')
    if N != T: E.cfg.set('cv_away', N)
    if ok and now - S['tv'] > 1800:
        S['tv'] = now; n = verify(E, ok)[2]
        if n: E.log.w(f'🔁 轉檔排隊：{n:,} 部檔案已經不在了，拿掉')
