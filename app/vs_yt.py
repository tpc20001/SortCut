"""V0.7.62 ▶ YouTube（官方介面）：登入自己的頻道 → 列出全部影片（含私人）→ 把私人／草稿改成「不公開」.

- 鑰匙（OAuth 用戶端 ID／密鑰）是使用者自己在 Google Cloud 建的「電腦版應用程式」；存在這台電腦的設定，不上傳、不寫試算表
- 登入：在這台電腦的瀏覽器開 Google 登入頁（密碼使用者自己輸入），回到 http://127.0.0.1:隨機埠 拿授權碼（PKCE）
- 官方每天額度預設 10,000：列清單很省（每 50 支 2 點），改一支 50 點 → 一天大約 190 支（留一點給列清單）
只用 Python 內建模組.
"""
import base64
import hashlib
import json
import os
import secrets
import socket
import sys
import threading
import time
import urllib.parse
import urllib.request
from pathlib import Path

SCOPE = 'https://www.googleapis.com/auth/youtube'
API = 'https://www.googleapis.com/youtube/v3/'
S = sys.__dict__.setdefault('_sortcut_yt', {'login': {'run': False, 'msg': ''}, 'job': {'run': False, 'msg': '', 'done': 0, 'total': 0, 'ok': 0, 'bad': 0, 'stop': False, 'res': []},
                                            'list': None, 'used': {'day': '', 'units': 0}})


def _cfg(E):
    c = dict(E.cfg.get('yt') or {}); c.setdefault('cid', ''); c.setdefault('sec', ''); return c


def _tok_path(E): return Path(E.data) / 'yt_token.json'


def _tok(E):
    try: return json.loads(_tok_path(E).read_text(encoding='utf-8'))
    except Exception: return {}


def _save_tok(E, t): _tok_path(E).write_text(json.dumps(t), encoding='utf-8')


def setup(E, cid=None, sec=None):
    c = _cfg(E)
    if cid is not None: c['cid'] = str(cid).strip()
    if sec is not None and str(sec).strip(): c['sec'] = str(sec).strip()
    E.cfg.set('yt', c); return {'ok': True}


def _units(n):
    d = time.strftime('%Y-%m-%d', time.gmtime(time.time() - 8 * 3600))      # 額度在美國太平洋時間半夜歸零（約台灣下午 3、4 點）
    U = S['used']
    if U['day'] != d: U.update(day=d, units=0)
    U['units'] += n


# ---------------------------------------------------------------- 登入（PKCE＋本機回呼）
def login(E):
    c = _cfg(E)
    if not c['cid'] or not c['sec']: return {'ok': False, 'message': '先填鑰匙（用戶端 ID 和密鑰）'}
    L = S['login']
    if L['run']: return {'ok': False, 'message': '登入中，看一下這台電腦的瀏覽器'}
    L.update(run=True, msg='在這台電腦的瀏覽器打開 Google 登入頁…')
    threading.Thread(target=_login_bg, args=(E, c), daemon=True).start()
    return {'ok': True, 'message': '在這台電腦（不是手機）的瀏覽器登入 Google、按允許'}


def _login_bg(E, c):
    L = S['login']; got = {}
    try:
        srv = socket.socket(); srv.bind(('127.0.0.1', 0)); srv.listen(5); srv.settimeout(1); port = srv.getsockname()[1]   # V0.7.68 舊 EXE 沒有 http.server：自己收一次回呼
        ver = secrets.token_urlsafe(48); chal = base64.urlsafe_b64encode(hashlib.sha256(ver.encode()).digest()).rstrip(b'=').decode(); st = secrets.token_hex(8)
        red = f'http://127.0.0.1:{port}/'

        def one():
            try: cn, _ = srv.accept()
            except socket.timeout: return
            try:
                cn.settimeout(10); b = b''
                while b'\r\n' not in b and len(b) < 65536:
                    x = cn.recv(4096)
                    if not x: break
                    b += x
                pth = (b.split(b'\r\n', 1)[0].decode('latin-1').split(' ') + ['', ''])[1]
                q = urllib.parse.parse_qs(urllib.parse.urlparse(pth).query)
                if q.get('state', [''])[0] == st: got['code'] = q.get('code', [''])[0]; got['err'] = q.get('error', [''])[0]
                h = '<meta charset="utf-8"><h2>SortCut：好了，可以關掉這頁</h2>'.encode('utf-8')
                cn.sendall(b'HTTP/1.1 200 OK\r\nContent-Type: text/html; charset=utf-8\r\nContent-Length: ' + str(len(h)).encode() + b'\r\nConnection: close\r\n\r\n' + h)
            except Exception: pass
            finally:
                try: cn.close()
                except Exception: pass
        url = 'https://accounts.google.com/o/oauth2/v2/auth?' + urllib.parse.urlencode({'client_id': c['cid'], 'redirect_uri': red, 'response_type': 'code', 'scope': SCOPE, 'access_type': 'offline',
                                                                                       'prompt': 'consent', 'code_challenge': chal, 'code_challenge_method': 'S256', 'state': st})
        _open_url(url); L['msg'] = '等你在瀏覽器登入、按允許（5 分鐘內）…'; t0 = time.time()
        while 'code' not in got and time.time() - t0 < 300: one()
        srv.close()
        if not got.get('code'): raise RuntimeError(got.get('err') or '沒有登入（超過 5 分鐘）')
        t = _post('https://oauth2.googleapis.com/token', {'code': got['code'], 'client_id': c['cid'], 'client_secret': c['sec'], 'redirect_uri': red, 'grant_type': 'authorization_code', 'code_verifier': ver})
        t['exp'] = time.time() + int(t.get('expires_in', 3600)) - 60; t['at'] = time.time(); _save_tok(E, t)   # V0.7.65 記登入時間：測試版 7 天過期要提醒
        ch = me(E); L['msg'] = f"✔ 登入了：{ch.get('title', '')}" if ch.get('ok') else '登入了，但讀不到頻道：' + ch.get('message', '')
    except Exception as ex:
        L['msg'] = f'登入沒成功：{ex}'[:300]
    finally:
        L['run'] = False


def _open_url(u):
    """用這台電腦預設的瀏覽器打開（舊 EXE 沒有 webbrowser 模組）."""
    if os.name == 'nt': os.startfile(u)
    else:
        import subprocess; subprocess.Popen(['xdg-open', u])


def logout(E):
    try: _tok_path(E).unlink()
    except Exception: pass
    S['list'] = None; return {'ok': True}


def _post(url, data):
    rq = urllib.request.Request(url, data=urllib.parse.urlencode(data).encode(), headers={'Content-Type': 'application/x-www-form-urlencoded'})
    try:
        with urllib.request.urlopen(rq, timeout=60) as r: return json.loads(r.read().decode())
    except urllib.error.HTTPError as ex: raise RuntimeError(ex.read().decode('utf-8', 'replace')[:300])


def _access(E):
    t = _tok(E)
    if not t.get('access_token'): raise RuntimeError('還沒登入')
    if time.time() > t.get('exp', 0):
        c = _cfg(E)
        try: n = _post('https://oauth2.googleapis.com/token', {'refresh_token': t['refresh_token'], 'client_id': c['cid'], 'client_secret': c['sec'], 'grant_type': 'refresh_token'})
        except Exception as ex:
            if 'invalid_grant' in str(ex): t['dead'] = True; _save_tok(E, t); raise RuntimeError('登入過期了（Google 測試版 7 天）：按「🔑 登入 YouTube」重新登入一次')
            raise
        t['access_token'] = n['access_token']; t['exp'] = time.time() + int(n.get('expires_in', 3600)) - 60; _save_tok(E, t)
    return t['access_token']


def _api(E, method, path, q, body=None, cost=1):
    u = API + path + '?' + urllib.parse.urlencode(q)
    rq = urllib.request.Request(u, data=json.dumps(body).encode() if body is not None else None, method=method,
                                headers={'Authorization': 'Bearer ' + _access(E), 'Content-Type': 'application/json'})
    _units(cost)
    try:
        with urllib.request.urlopen(rq, timeout=60) as r: return json.loads(r.read().decode() or '{}')
    except urllib.error.HTTPError as ex:
        t = ex.read().decode('utf-8', 'replace')
        try: m = json.loads(t)['error']; raise RuntimeError(f"{m.get('code')} {m.get('message')}")
        except (ValueError, KeyError): raise RuntimeError(t[:300])


def me(E):
    try:
        j = _api(E, 'GET', 'channels', {'part': 'snippet,contentDetails,statistics', 'mine': 'true'})
        it = (j.get('items') or [{}])[0]
        return {'ok': True, 'title': it.get('snippet', {}).get('title', ''), 'uploads': it.get('contentDetails', {}).get('relatedPlaylists', {}).get('uploads', ''),
                'n': it.get('statistics', {}).get('videoCount')}
    except Exception as ex: return {'ok': False, 'message': str(ex)[:300]}


# ---------------------------------------------------------------- 列清單（全部影片＋各自的狀態）
def scan(E):
    J = S['job']
    if J['run']: return {'ok': False, 'message': '正在跑'}
    J.update(run=True, stop=False, msg='讀頻道…', done=0, total=0, ok=0, bad=0, res=[])
    threading.Thread(target=_scan_bg, args=(E,), daemon=True).start(); return {'ok': True}


def _scan_bg(E):
    J = S['job']
    try:
        ch = me(E)
        if not ch.get('ok'): raise RuntimeError(ch.get('message'))
        ids, tok = [], None; J['total'] = int(ch.get('n') or 0)
        while not J['stop']:
            q = {'part': 'contentDetails', 'playlistId': ch['uploads'], 'maxResults': 50}
            if tok: q['pageToken'] = tok
            j = _api(E, 'GET', 'playlistItems', q); ids += [x['contentDetails']['videoId'] for x in j.get('items', [])]; J['done'] = len(ids); J['msg'] = f'讀清單 {len(ids):,} 支…'
            tok = j.get('nextPageToken')
            if not tok: break
        rows = []
        for i in range(0, len(ids), 50):
            if J['stop']: break
            j = _api(E, 'GET', 'videos', {'part': 'snippet,status,contentDetails', 'id': ','.join(ids[i:i + 50])})
            for v in j.get('items', []):
                st = v.get('status', {}); sn = v.get('snippet', {})
                rows.append({'id': v['id'], 't': sn.get('title', ''), 'at': sn.get('publishedAt', ''), 'pv': st.get('privacyStatus', ''), 'up': st.get('uploadStatus', ''),
                             'kids': st.get('selfDeclaredMadeForKids'), 'dur': v.get('contentDetails', {}).get('duration', '')})
            J['msg'] = f'讀狀態 {len(rows):,}／{len(ids):,}'
        rows.sort(key=lambda r: r['at'])
        S['list'] = {'t': time.time(), 'rows': rows, 'listed': len(ids), 'ch': ch.get('title')}
        try: (Path(E.data) / 'yt_list.json').write_text(json.dumps(S['list'], ensure_ascii=False), encoding='utf-8')
        except Exception: pass
        C = {}
        for r in rows: C[r['pv']] = C.get(r['pv'], 0) + 1
        J['msg'] = f"✔ 讀到 {len(rows):,} 支：" + '・'.join(f'{k or "?"} {v:,}' for k, v in C.items()) + (f"（頻道說共 {ch.get('n')} 支；清單裡看不到的可能是草稿）" if ch.get('n') and int(ch['n']) > len(rows) else '')
    except Exception as ex:
        J['msg'] = f'讀清單失敗：{ex}'[:300]
    finally:
        J['run'] = False


# ---------------------------------------------------------------- 改成不公開
def unlist(E, n=5, ids=None):
    J = S['job']
    if J['run']: return {'ok': False, 'message': '正在跑'}
    L = (S.get('list') or {}).get('rows') or []
    if ids: todo = [r for r in L if r['id'] in set(ids)]
    else: todo = [r for r in L if r['pv'] == 'private'][:max(1, min(190, int(n or 5)))]
    if not todo: return {'ok': False, 'message': '沒有要改的（先按「讀清單」）'}
    J.update(run=True, stop=False, msg='改成不公開…', done=0, total=len(todo), ok=0, bad=0, res=[])
    threading.Thread(target=_unlist_bg, args=(E, todo), daemon=True).start(); return {'ok': True}


def _unlist_bg(E, todo):
    J = S['job']
    try:
        for r in todo:
            if J['stop']: break
            try:
                v = _api(E, 'PUT', 'videos', {'part': 'status'}, {'id': r['id'], 'status': {'privacyStatus': 'unlisted', 'selfDeclaredMadeForKids': False, 'embeddable': True}}, cost=50)
                pv = v.get('status', {}).get('privacyStatus'); ok = pv == 'unlisted'
                J['res'].append({'id': r['id'], 't': r['t'], 'ok': ok, 'msg': '✔ 不公開' if ok else f'回來的狀態是 {pv}'}); J['ok' if ok else 'bad'] += 1
                if ok: r['pv'] = 'unlisted'
            except Exception as ex:
                J['res'].append({'id': r['id'], 't': r['t'], 'ok': False, 'msg': str(ex)[:200]}); J['bad'] += 1
                if 'quota' in str(ex).lower(): J['msg'] = '今天的額度用完了（約台灣下午 3、4 點重置）'; break
            J['done'] += 1; J['msg'] = f"改 {J['done']}／{J['total']}"
            time.sleep(0.3)
        if not J['msg'].startswith('今天'): J['msg'] = f"✔ 改好 {J['ok']} 支" + (f"、{J['bad']} 支沒成功" if J['bad'] else '')
    finally:
        J['run'] = False


def stop(E): S['job']['stop'] = True; return {'ok': True}


def state(E):
    c = _cfg(E); t = _tok(E); L = S.get('list')
    if L is None:
        try: L = S['list'] = json.loads((Path(E.data) / 'yt_list.json').read_text(encoding='utf-8'))
        except Exception: L = None
    C = {}
    for r in (L or {}).get('rows', []): C[r['pv']] = C.get(r['pv'], 0) + 1
    J = S['job']; _units(0)
    left = None
    if t.get('refresh_token'): left = 0 if t.get('dead') else (round(7 - (time.time() - t['at']) / 86400, 1) if t.get('at') else None)   # 測試版 7 天；發布成正式版就不會過期
    return {'ok': True, 'cid': c['cid'], 'sec_set': bool(c['sec']), 'logged': bool(t.get('refresh_token')) and not t.get('dead'), 'left': left, 'login': dict(S['login']),
            'job': {k: J[k] for k in ('run', 'msg', 'done', 'total', 'ok', 'bad')}, 'res': J['res'][-50:], 'counts': C, 'n': len((L or {}).get('rows', [])), 'ch': (L or {}).get('ch', ''),
            'units': S['used']['units']}
