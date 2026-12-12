"""V0.7.42 📱 多個手機入口（工作／私人／出去玩…）：同一個 SortCut 再開幾個「乾淨」的手機網頁.

每個入口：
- 自己的名字、顏色、PIN、埠（本機埠 8462 起，Tailscale HTTPS＝本機埠＋1000）
- 只看得到「一個資料夾」裡的東西（照片、影片、文件、3D），別的什麼都碰不到（沒有 SortCut 的其他功能、沒有私人的東西）
- 資料夾不在（硬碟拔掉）→ 手機顯示「資料夾不在」，插回來就好
- 不在那個資料夾裡寫任何東西（縮圖放 SortCut 自己的 Data\\portal_th）
- 電腦睡著：跟主網頁一樣的 ⏰ 喚醒畫面（請 1060 的 TikLive 叫醒）
只用 Python 內建模組（Qt 的 QImage 有的話拿來做縮圖）.
"""
import hashlib
import json
import os
import re
import sys
import threading
import time
from pathlib import Path

import vs_web as W

KIND = {'photo': {'.jpg', '.jpeg', '.png', '.webp', '.heic', '.heif', '.gif', '.bmp', '.tif', '.tiff'},
        'video': {'.mp4', '.mov', '.m4v', '.mkv', '.avi', '.webm', '.mts', '.m2ts', '.wmv', '.3gp'},
        'doc': {'.doc', '.docx', '.pdf', '.txt', '.md', '.xls', '.xlsx', '.csv', '.ppt', '.pptx', '.odt', '.ods', '.rtf', '.pages', '.numbers', '.key'},
        '3d': {'.stl', '.obj', '.fbx', '.3mf', '.step', '.stp', '.igs', '.iges', '.skp', '.blend', '.dwg', '.dxf', '.glb', '.gltf', '.ply', '.3ds', '.max', '.f3d', '.sldprt', '.sldasm', '.x_t'}}
EXT2K = {e: k for k, S in KIND.items() for e in S}
BASE_PORT = 8462
_REG = sys.__dict__.setdefault('_sortcut_portals', {})               # 熱更新後還找得到舊的伺服器（關掉換新版）
_IDX = {}
R_DATE = re.compile(r'(20\d{2})[-_.]?(0[1-9]|1[0-2])[-_.]?(0[1-9]|[12]\d|3[01])')


# ---------------------------------------------------------------- 設定
def _all(E): return [dict(p) for p in (E.cfg.get('portals') or [])]


def _save(E, L): E.cfg.set('portals', L)


def view(E):
    out = []
    for p in _all(E):
        s = _REG.get(p['id'])
        out.append({k: p.get(k) for k in ('id', 'name', 'color', 'folder', 'port', 'on')} | {'pin_set': bool(p.get('pin_hash')), 'https': W.https_port(p['port']),
                    'running': bool(s and s.running), 'err': (s.err if s else ''), 'here': os.path.isdir(p.get('folder') or '')})
    return {'ok': True, 'rows': out}


def add(E, name, folder, pin, color='#45d483'):
    name = (name or '').strip()[:20]; folder = (folder or '').strip().strip('"')
    if not name: return {'ok': False, 'message': '取個名字（例如「工作」）'}
    if not folder or not os.path.isabs(folder): return {'ok': False, 'message': '資料夾要寫完整路徑，例如 E:\\工作'}
    if not W.pin_ok_format(str(pin or '')): return {'ok': False, 'message': 'PIN 要 4～20 個字'}
    L = _all(E); used = {p['port'] for p in L} | {int(E.cfg.get('web_port') or 8461)}
    port = BASE_PORT
    while port in used: port += 1
    salt = W.rand_hex(8)
    L.append({'id': W.rand_hex(6), 'name': name, 'folder': folder, 'color': color or '#45d483', 'port': port, 'on': True, 'pin_salt': salt, 'pin_hash': W.pin_hash(str(pin), salt), 'tokens': []})
    _save(E, L); apply(E)
    return {'ok': True, 'message': f'✔ 開了「{name}」入口（埠 {port}）'}


def edit(E, pid, **kw):
    L = _all(E); p = next((x for x in L if x['id'] == pid), None)
    if not p: return {'ok': False, 'message': '找不到這個入口'}
    if kw.get('name'): p['name'] = str(kw['name']).strip()[:20]
    if kw.get('folder'): p['folder'] = str(kw['folder']).strip().strip('"')
    if kw.get('color'): p['color'] = kw['color']
    if 'on' in kw and kw['on'] is not None: p['on'] = bool(kw['on'])
    if kw.get('pin'):
        if not W.pin_ok_format(str(kw['pin'])): return {'ok': False, 'message': 'PIN 要 4～20 個字'}
        p['pin_salt'] = W.rand_hex(8); p['pin_hash'] = W.pin_hash(str(kw['pin']), p['pin_salt']); p['tokens'] = []    # 換 PIN：每支手機都要重新登入
    _save(E, L); _IDX.pop(pid, None); apply(E)
    return {'ok': True}


def remove(E, pid):
    L = _all(E); p = next((x for x in L if x['id'] == pid), None)
    if not p: return {'ok': False, 'message': '找不到這個入口'}
    s = _REG.pop(pid, None)
    if s:
        try: s.close()
        except Exception: pass
    _save(E, [x for x in L if x['id'] != pid])
    threading.Thread(target=lambda: W.tailscale_serve_off(p['port']), daemon=True).start()
    return {'ok': True, 'message': f'已關掉「{p["name"]}」（資料夾裡的東西沒動）'}


def tailscale_on(E, pid):
    p = next((x for x in _all(E) if x['id'] == pid), None)
    if not p: return {'ok': False, 'message': '找不到這個入口'}
    rc, out = W.tailscale_serve_on(p['port']); T = W.tailscale_info(p['port'])
    return {'ok': rc == 0 and bool(T.get('url')), 'url': T.get('url', ''), 'message': '' if rc == 0 else (out or '')[-300:]}


def apply(E, get_eng=None, log=None):
    """照設定開／關每個入口；熱更新（類別換新了）就關掉舊的開新的."""
    ge = get_eng or (lambda: E)
    want = {p['id']: p for p in _all(E) if p.get('on') and E.cfg.get('web_on')}
    for pid in list(_REG):
        s = _REG[pid]; p = want.get(pid)
        if not p or s.port != p['port'] or type(s).__name__ != 'PortalServer' or getattr(s, 'gen', '') != GEN or not s.running:
            try: s.close()
            except Exception: pass
            _REG.pop(pid, None)
    for pid, p in want.items():
        if pid in _REG: continue
        s = PortalServer(ge, pid); s.gen = GEN
        if s.start(p['port'], bool(E.cfg.get('web_lan'))): _REG[pid] = s


def stop_all():
    for pid in list(_REG):
        try: _REG.pop(pid).close()
        except Exception: pass


GEN = W.rand_hex(4)


# ---------------------------------------------------------------- 檔案
R_YM = re.compile(r'(?<!\d)(20\d{2})(?:[-_. ]?(0[1-9]|1[0-2])(?!\d)|年 ?(1[0-2]|0?[1-9])月)')


def _when(rel, mt):
    """日期：檔名裡的日期 → 資料夾名稱裡的日期 → 資料夾名稱裡的年月（例如「2026-05 實測」）→ 檔案修改時間."""
    name = rel.rsplit('/', 1)[-1]
    for s_, rx in ((name, R_DATE), (rel, R_DATE), (rel, R_YM)):
        m = rx.search(s_)
        if m:
            try: return time.mktime((int(m.group(1)), int(m.group(2) or m.group(3)), int(m.group(3)) if rx is R_DATE else 15, 12, 0, 0, 0, 0, -1))
            except Exception: pass
    return mt


def index(E, p, force=False):
    root = p['folder']; k = p['id']
    if not os.path.isdir(root): return None
    c = _IDX.get(k)
    if c and not force and time.time() - c['t'] < 60: return c['rows']
    rows = []; st = [root]
    while st:
        d = st.pop()
        try: it = list(os.scandir(d))
        except Exception: continue
        for e in it:
            try:
                if e.name.startswith(('.', '~$', '$')) or e.name.lower() in ('thumbs.db', 'desktop.ini'): continue
                if e.is_dir(follow_symlinks=False): st.append(e.path); continue
                kd = EXT2K.get(os.path.splitext(e.name)[1].lower())
                if not kd: continue
                s_ = e.stat(); rel = os.path.relpath(e.path, root).replace('\\', '/')
                rows.append({'r': rel, 'n': e.name, 'k': kd, 'z': s_.st_size, 't': _when(rel, s_.st_mtime), 'd': os.path.dirname(rel)})
            except Exception: continue
    rows.sort(key=lambda x: -x['t'])
    _IDX[k] = {'t': time.time(), 'rows': rows}
    return rows


def safe_path(p, rel):
    if not rel: return None
    root = os.path.abspath(p['folder']); f = os.path.abspath(os.path.join(root, *rel.replace('\\', '/').split('/')))
    if not os.path.normcase(f).startswith(os.path.normcase(root) + os.sep) or not os.path.isfile(f): return None
    return f


def thumb(E, p, rel, size=360):
    f = safe_path(p, rel)
    if not f: return None
    try: st = os.stat(f)
    except Exception: return None
    key = hashlib.sha1(f'{f}|{st.st_mtime}|{st.st_size}|{size}'.encode('utf-8', 'replace')).hexdigest()
    d = Path(E.data) / 'portal_th'; t = d / (key + '.jpg')
    if t.exists(): return t.read_bytes()
    try:
        from PySide6.QtGui import QImage
        from PySide6.QtCore import Qt, QBuffer, QByteArray, QIODevice
        img = QImage(f)
        if img.isNull(): return None
        img = img.scaled(size, size, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        ba = QByteArray(); buf = QBuffer(ba); buf.open(QIODevice.WriteOnly); img.save(buf, 'JPG', 82); b = bytes(ba.data())
    except Exception:
        return None
    try: d.mkdir(parents=True, exist_ok=True); t.write_bytes(b)
    except Exception: pass
    return b


# ---------------------------------------------------------------- 伺服器（只有這幾個網址，SortCut 其他功能都沒有）
class PortalServer(W.WebServer):
    def __init__(self, get_eng, pid):
        super().__init__(get_eng, lambda: None, lambda fn: None, lambda: None, getattr(get_eng(), 'version', ''))
        self.pid = pid

    def P(self): return next((x for x in (self.E().cfg.get('portals') or []) if x.get('id') == self.pid), None) or {}

    def _log(self, m):
        try: self.E().log.w(f'📱 入口「{self.P().get("name", "?")}」：{m}')
        except Exception: pass

    def _ck(self): return 'pt_' + self.pid

    def authed(self, req):
        t = req.headers.get('x-pt-token') or req.cookie(self._ck())
        return bool(t) and any(W.same(t, x) for x in (self.P().get('tokens') or []))

    def tok_seen(self, req): pass

    def is_ro(self, req): return True

    def login(self, req):
        E = self.E(); p = self.P(); d = req.json(); cl = req.client(); n, t0 = self.fails.get(cl, (0, 0))
        if n >= 5 and time.time() - t0 < 300: return W.jresp({'ok': False, 'message': '錯太多次，請 5 分鐘後再試'}, 429)
        if not p.get('pin_hash') or not W.same(W.pin_hash(str(d.get('pin', '')), p.get('pin_salt') or ''), p['pin_hash']):
            self.fails[cl] = (n + 1, time.time()); self._log(f'PIN 錯誤（{cl}，第 {n + 1} 次）')
            return W.jresp({'ok': False, 'message': 'PIN 不對' + (f'（再錯 {4 - n} 次會鎖 5 分鐘）' if n >= 1 else '')}, 401)
        self.fails.pop(cl, None); tok = W.rand_hex(24)
        L = list(E.cfg.get('portals') or []); L = [dict(x, tokens=(list(x.get('tokens') or [])[-19:] + [tok])) if x.get('id') == self.pid else x for x in L]; E.cfg.set('portals', L)
        self._log(f'登入（{cl}）')
        return W.jresp({'ok': True, 'token': tok}, headers={'Set-Cookie': f'{self._ck()}={tok}; Path=/; Max-Age=31536000; HttpOnly; SameSite=Strict'})

    def manifest(self):
        p = self.P(); nm = p.get('name') or '入口'
        m = {'name': nm, 'short_name': nm[:12], 'start_url': './', 'scope': './', 'display': 'standalone', 'background_color': '#0b0f14', 'theme_color': p.get('color') or '#0b0f14',
             'id': 'sortcut-portal-' + self.pid, 'lang': 'zh-TW', 'icons': [{'src': 'icon-192.png', 'sizes': '192x192', 'type': 'image/png'}, {'src': 'icon-512.png', 'sizes': '512x512', 'type': 'image/png'}]}
        return W.Resp(200, json.dumps(m, ensure_ascii=False).encode('utf-8'), 'application/manifest+json; charset=utf-8')

    def sw(self):
        js = ("const V='pt-%s-%s';self.addEventListener('install',e=>self.skipWaiting());"
              "self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(K=>Promise.all(K.filter(k=>k!==V).map(k=>caches.delete(k)))).then(()=>self.clients.claim())));"
              "self.addEventListener('fetch',e=>{const u=new URL(e.request.url);if(e.request.method!=='GET'||u.pathname.startsWith('/api/'))return;const nav=e.request.mode==='navigate'||u.pathname==='/';"
              "e.respondWith(fetch(e.request).then(r=>{if(r.ok&&(u.pathname==='/'||u.pathname.endsWith('.png'))){const c=r.clone();caches.open(V).then(x=>x.put(nav?'/':e.request,c));}"
              "if(nav&&r.status>=500)return caches.match('/',{ignoreSearch:true}).then(c=>c||r);return r;})"
              ".catch(()=>caches.match(nav?'/':e.request,{ignoreSearch:true}).then(r=>r||new Response('連不到電腦',{headers:{'Content-Type':'text/plain; charset=utf-8'}}))));});") % (self.pid, self.version)
        return W.Resp(200, js.encode('utf-8'), 'application/javascript; charset=utf-8', {'Service-Worker-Allowed': '/'})

    def page(self):
        import vs_portalpage
        p = self.P(); h = vs_portalpage.PAGE.replace('__NAME__', W_esc(p.get('name') or '入口')).replace('__COLOR__', re.sub(r'[^#0-9a-fA-F]', '', p.get('color') or '#45d483')).replace('__VER__', str(self.version))
        return W.Resp(200, h.encode('utf-8'), 'text/html; charset=utf-8', {'Cache-Control': 'no-cache'})

    def route(self, req):
        path = req.path
        if path in ('/', '/index.html'): return self.page()
        if path == '/manifest.webmanifest': return self.manifest()
        if path == '/sw.js': return self.sw()
        if path in ('/icon-192.png', '/icon-512.png', '/favicon.ico', '/apple-touch-icon.png'): return self.icon(512 if '512' in path else 192)
        p = self.P()
        if not p or not p.get('on'): return W.jresp({'ok': False, 'message': '這個入口關掉了'}, 404)
        if path == '/api/hello': return W.jresp({'ok': True, 'ver': self.version, 'authed': self.authed(req), 'name': p.get('name'), 'here': os.path.isdir(p.get('folder') or '')})
        if path == '/api/login' and req.method == 'POST': return self.login(req)
        if not self.authed(req): return W.jresp({'ok': False, 'message': '要先輸入 PIN', 'login': True}, 401)
        if path == '/api/list':
            rows = index(self.E(), p, bool(req.q('force')))
            if rows is None: return W.jresp({'ok': False, 'gone': True, 'message': '資料夾不在（硬碟拔掉了？插回來再試）'})
            return W.jresp({'ok': True, 'rows': rows, 'name': p.get('name')})
        if path == '/api/th':
            b = thumb(self.E(), p, req.q('r', ''))
            if b: return W.Resp(200, b, 'image/jpeg', {'Cache-Control': 'private, max-age=86400'})
            f = safe_path(p, req.q('r', ''))                                   # 做不出縮圖：一般的照片就直接給原檔
            if f and os.path.splitext(f)[1].lower() in ('.jpg', '.jpeg', '.png', '.webp', '.gif') and os.path.getsize(f) < 15e6:
                return W.Resp(200, b'', {'.png': 'image/png', '.webp': 'image/webp', '.gif': 'image/gif'}.get(Path(f).suffix.lower(), 'image/jpeg'), {'Cache-Control': 'private, max-age=86400'}, file=(f, 0, os.path.getsize(f) - 1, os.path.getsize(f)))
            return W.Resp(404, b'', 'text/plain')
        if path == '/api/f':
            f = safe_path(p, req.q('r', ''))
            if not f: return W.Resp(404, b'', 'text/plain')
            total = os.path.getsize(f); a_, b_ = 0, total - 1; code = 200
            m = re.match(r'bytes=(\d*)-(\d*)', req.headers.get('range') or '')
            if m:
                if m.group(1): a_ = int(m.group(1)); b_ = int(m.group(2)) if m.group(2) else total - 1
                elif m.group(2): a_ = max(0, total - int(m.group(2)))
                b_ = min(b_, total - 1)
                if a_ > b_: return W.Resp(416, b'', 'text/plain', {'Content-Range': f'bytes */{total}'})
                code = 206
            import mimetypes
            ct = W.CT.get(Path(f).suffix.lower()) or mimetypes.guess_type(f)[0] or 'application/octet-stream'
            H = {'Cache-Control': 'private, max-age=3600'}
            if req.q('dl'):
                from urllib.parse import quote as _qt
                H['Content-Disposition'] = "attachment; filename*=UTF-8''" + _qt(os.path.basename(f))
            return W.Resp(code, b'', ct, H, file=(f, a_, b_, total))
        return W.jresp({'ok': False, 'message': '沒有這個功能'}, 404)


def W_esc(s): return str(s).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;').replace("'", '&#39;').replace('`', '').replace('$', '')
