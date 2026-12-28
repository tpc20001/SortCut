"""🎮 兩張顯示卡怎麼分（V0.9.12，為了 3060＋1080 Ti）. 總開關預設關；只有一張卡、開關沒開時 active() 是 False，所有地方照原本的路走，指令和環境完全不變.

預設分法：接螢幕那張（3060）留給 TikLive、ComfyUI、螢幕；另一張給 SortCut 的跳舞、轉 480p、AI 大腦、順滑版、預覽圖. 轉 H.265 留在 3060（1080 Ti 的 H.265 沒有 B 幀，同畫質會比較大）.
3060 閒著 2 分鐘以上，跳舞才去借；別的程式一用，幾秒內就停在原地讓開（這支的進度留著），閒下來再接著看.
太熱（83 度）→ 那張停一下，降到 78 度再繼續. 一張卡連續出錯 3 次 → 休息 30 分鐘；一天休息 3 次 → 自動關掉兩張卡功能，回到一張.
怎麼指定：FFmpeg 用環境變數 CUDA_VISIBLE_DEVICES＝那張卡的硬體編號；AI 用 VS_GPU_DML＝DirectML 的號碼.
"""
import sys
import threading
import time

import vs_gpus as G

S = sys.__dict__.setdefault('_vs_dual', {})
for _k, _v in (('E', None), ('oth', {}), ('idle', {}), ('hot', {}), ('err', {}), ('rest', {}), ('rests', []), ('borrow', {}), ('bh', []), ('alt', {}), ('msg', ''), ('smp', 0.0), ('chk', None), ('hp', {}), ('lock', None)): S.setdefault(_k, _v)
if S['lock'] is None: S['lock'] = threading.RLock()
KINDS = (('dance', '💃 跳舞精華'), ('b2', '🧠 AI 大腦'), ('px', '🔵 轉 480p'), ('smooth', '✨ 順滑版'), ('thumb', '🖼 預覽圖'), ('conv', '🔁 轉 H.265'))
NEED = {'dance': 2600, 'b2': 5600, 'px': 500, 'smooth': 400, 'thumb': 300, 'conv': 700}      # 大約要幾 MB 顯示記憶體
IDLE0, HOT, COOL = 120.0, 83, 78


def cfg(E):
    c = dict(E.cfg.get('gpu2') or {}); c.setdefault('on', False); c['k'] = dict(c.get('k') or {}); c['cap'] = dict(c.get('cap') or {}); return c


def active(E=None):
    E = E or S['E']
    try: return E is not None and bool((E.cfg.get('gpu2') or {}).get('on')) and G.multi()
    except Exception: return False


def main_():
    C = G.cards(); return next((c for c in C if c['disp']), C[0] if C else None)


def second():
    """另一張（好幾張就挑記憶體最大的）."""
    m = main_(); L = [c for c in G.cards() if m and c['id'] != m['id']]; return max(L, key=lambda c: c.get('mem_t') or 0) if L else None


def _resting(gid): return S['rest'].get(gid, 0) > time.time()


def pick(E, kind):
    """這件事用哪張卡：回卡的代號；'' ＝不指定（照原本的）."""
    E = E or S['E']
    if not active(E): return ''
    m, b = main_(), second()
    if m is None or b is None: return ''
    v = str(cfg(E)['k'].get(kind) or 'auto'); g = G.get(v) if v != 'auto' else None
    if v != 'auto' and g is None and S.get('miss') != v: S['miss'] = v; E.log.w(f'🎮 設定給「{dict(KINDS).get(kind, kind)}」的那張卡不見了 → 先用自動')
    if g is None: g = m if kind == 'conv' else b
    if S['alt'].get(kind, 0) > time.time() or _resting(g['id']): g = b if g['id'] == m['id'] else m
    o = b if g['id'] == m['id'] else m
    if off(g['id']) and not off(o['id']) and not _resting(o['id']): g = o         # V0.9.27 🚦 這張在效能調度調成 0%、或實驗室要整張用：換另一張
    return '' if _resting(g['id']) else g['id']


def off(gid):
    """V0.9.27 🚦 效能調度說這張現在不要用嗎（使用者調成 0%；實驗室要用主要那張）."""
    try:
        import vs_sched as C; m = main_(); return C.card(gid) <= 0 or bool(C.lab() and m and gid == m['id'])
    except Exception: return False


def env(gid):
    """給子程式的環境變數；沒指定回 None（＝跟以前一樣直接繼承）."""
    if not gid: return None
    import os
    c = G.get(gid); e = dict(os.environ)
    if not gid.startswith('n'): e['CUDA_VISIBLE_DEVICES'] = gid
    e['CUDA_DEVICE_ORDER'] = 'PCI_BUS_ID'
    if c and c.get('dml') is not None: e['VS_GPU_DML'] = str(c['dml'])
    return e


def fit(cmd, gid):
    """這張卡不會的設定換掉（1080 Ti 的 H.265 沒有 B 幀）."""
    c = G.get(gid) if gid else None
    if not c or 'hevc_nvenc' not in cmd or c['caps']['hevc_b']: return cmd
    o = []; i = 0
    while i < len(cmd):
        if cmd[i] in ('-bf', '-b_ref_mode', '-temporal_aq', '-temporal-aq'): i += 2; continue
        o.append(cmd[i]); i += 1
    return o


def can(kind, gid, cmd=()):
    c = G.get(gid) if gid else None
    return not (c and any('av1_nvenc' == x for x in cmd) and not c['caps']['av1_enc'])


def label(gid): c = G.get(gid) if gid else None; return c['short'] if c else ''


# ---------------------------------------------------------------- 看每張卡忙不忙（量測本來就每 2 秒在做，這裡只看數字）
def _tick(E):
    """最多 2 秒算一次：每張卡「不是 SortCut 用的」有多少、閒了多久、太熱沒."""
    now = time.time()
    if now - S['smp'] < 2: return
    S['smp'] = now; by = None
    try: import vs_yield; y = vs_yield.get(); by = (getattr(y, 'sample', None) or {}).get('by')
    except Exception: pass
    U = {u['id']: u for u in G.use(3)}; tl = False
    try: import vs_dance as D; t = D.SBS.get('tl') or {}; tl = bool(t.get('want')) and now - float(t.get('t') or 0) <= 60
    except Exception: pass
    m = main_()
    for c in G.cards():
        g = c['id']; u = U.get(g) or {}; d = (by or {}).get(g) or {}
        o = max([max(0.0, float(d.get(k) or 0) - float(d.get(k + '_vs') or 0)) for k in ('gpu', 'enc')]) if by is not None else 100.0      # 量不到＝當作有人在用（不去借）
        if m and g == m['id'] and tl: o = max(o, 100.0)
        S['oth'][g] = o
        if o >= 20: S['idle'][g] = 0
        elif not S['idle'].get(g): S['idle'][g] = now
        t_ = float(u.get('temp') or 0)
        if by is not None: _really(E, g, d, by, now)
        if t_ >= HOT: S['hot'][g] = True
        elif t_ <= COOL: S['hot'][g] = False


def _really(E, g, d, by, now):
    """開工 3 分鐘後看一次：真的跑在指定的那張卡上嗎（看顯示記憶體，不是只相信設定）."""
    L = [t for k, x, t in list(G.ON.values()) if x == g and k in ('dance', 'b2')]
    if not L or now - min(L) < 180: S.setdefault('rl', {}).pop(g, None); return
    if S.setdefault('rl', {}).get(g): return
    S['rl'][g] = 1; mb = (d.get('vram_vs') or 0) / 1048576
    if mb >= 200: return
    o = [label(x) for x, y in by.items() if x != g and (y.get('vram_vs') or 0) / 1048576 >= 200]
    E.log.w(f'⚠ 🎮 指定用 {label(g)}，可是上面只看到 {mb:.0f} MB' + (f'，實際在 {"、".join(o)}' if o else '') + '：到「兩張顯示卡」按「檢查」看看')


def idle_need():
    """借之前要先閒多久：一小時內借還超過 6 次就拉長（最多 10 分鐘），不要一直換來換去."""
    S['bh'][:] = [t for t in S['bh'] if time.time() - t < 3600]; n = len(S['bh']); return min(600.0, IDLE0 * (1 + max(0, n - 6) / 2))


def free_main(E):
    """接螢幕那張現在可以借嗎."""
    _tick(E); m = main_(); t = S['idle'].get(m['id']) if m else 0
    return bool(t) and time.time() - t >= idle_need()


def fits(gid, kind, n=1):
    u = next((x for x in G.use(3) if x['id'] == gid), None)
    return u is None or u['mem_t'] * 0.94 - u['mem'] >= NEED.get(kind, 500) * n


def hold(E, gid, kind):
    """這張卡上的工作現在要不要停在原地：'' ＝繼續；其他＝白話原因."""
    if not gid or not active(E): return ''
    _tick(E); m = main_(); c = G.get(gid)
    if c is None: return '這張顯示卡不見了'
    if off(gid): return f"🚦 {c['short']} 在效能調度調成 0%，或實驗室在用"
    if S['hot'].get(gid): return f"{c['short']} 太熱了，降到 {COOL} 度再繼續"
    try:                                                                         # V0.9.21 🚦 使用者在效能調度按了「繼續」：借來的也不還，照做
        import vs_sched as C; mi = bool(m and gid == m['id'])
        if C.S['me'] != '1060' and C.free({'dance': 'dance', 'b2': 'ai_brain'}.get(kind, '') if mi else {'dance': 'dance_b', 'b2': 'brain_b'}.get(kind, '')): return ''
    except Exception: pass
    if m and gid == m['id'] and pick(E, kind) != gid:                           # 借來的：別人一用就讓
        if S['oth'].get(gid, 0) >= 20:
            if S['borrow'].get(gid): S['borrow'][gid] = 0; S['bh'].append(time.time())
            return f"把 {c['short']} 還給別的程式"
        if not S['borrow'].get(gid):
            if not free_main(E): return f"等 {c['short']} 閒下來"
            S['borrow'][gid] = time.time()
    return ''


def cap(E, gid):
    """每張卡各自的上限 %；接螢幕那張有人在用電腦時多留一點."""
    c = cfg(E); m = main_(); v = c['cap'].get(gid)
    if m and gid == m['id']:
        v = int(v or 90)
        try:
            import app_handshake as A; i = A.idle_seconds()
            if i is not None and i < 180: v = min(v, 75)
        except Exception: pass
        return v
    return int(v or 95)


def slots(E, n_main=2, n_sec=2):
    """跳舞同時看的位子：[卡的代號…]；第二張先、3060 可以借才加."""
    b = pick(E, 'dance'); m = main_()
    if not b or m is None: return []
    h = S['hp'].get(b); n_sec = min(n_sec, h) if h else n_sec
    L = [b] * max(1, n_sec)
    if b != m['id'] and not _resting(m['id']) and (cfg(E).get('borrow') is not False) and (S['borrow'].get(m['id']) or free_main(E)): L += [m['id']] * max(1, n_main)
    return L


# ---------------------------------------------------------------- 出錯：一張卡壞了不拖累另一張
def fail(E, gid, why, kind=''):
    if not gid: return
    low = any(x in str(why).lower() for x in ('memory', 'alloc', '8007000e'))
    with S['lock']:
        if low and kind == 'dance': S['hp'][gid] = max(1, int(S['hp'].get(gid) or 3) - 1); E.log.w(f'🎮 {label(gid)} 記憶體不夠：這張同時看少一支（現在最多 {S["hp"][gid]} 支）'); return
        n = S['err'][gid] = S['err'].get(gid, 0) + 1; E.log.w(f'🎮 {label(gid)} 出錯（連續第 {n} 次）：{str(why)[:200]}')
        if n < 3: return
        S['err'][gid] = 0; S['rest'][gid] = time.time() + 1800; S['rests'] = [t for t in S['rests'] if time.time() - t < 86400] + [time.time()]
        E.log.w(f'🎮 {label(gid)} 連續出錯 3 次：這張先休息 30 分鐘，工作交給另一張')
        if len(S['rests']) >= 3:
            c = cfg(E); c['on'] = False; c['off_why'] = f'{time.strftime("%m/%d %H:%M")} {label(gid)} 一天內休息了 3 次，自動關掉，回到一張卡'; E.cfg.set('gpu2', c); _pin(E); S['rests'] = []; E.log.w('🎮 ' + c['off_why'])


def good(gid):
    if gid and S['err'].get(gid): S['err'][gid] = 0


def alt(kind, sec=600): S['alt'][kind] = time.time() + sec


# ---------------------------------------------------------------- 🔍 檢查：每張卡真的各跑一次
def check(E):
    if (S.get('chk') or {}).get('run'): return {'ok': False, 'message': '已經在檢查了'}
    S['chk'] = {'run': True, 't': time.time(), 'cards': [], 'msg': '開始…'}; threading.Thread(target=_check, args=(E,), name='VsGpuTest', daemon=True).start(); return {'ok': True, 'message': '開始檢查，大約 1～2 分鐘'}


def _ai_test(E, c):
    """用 AI 大腦的模型在這張卡上算 96 張假圖：(每秒幾張, 特徵, 說明)."""
    import os, random, struct, subprocess, vs_brain2 as B, vs_ai
    py = B.py_exe(E); nm = B.model_name(E)
    if not py or not nm: return None, None, '還沒裝 AI 大腦的元件或模型，這項跳過'
    from pathlib import Path
    e = env(c['id']) or dict(os.environ); e.update(PYTHONIOENCODING='utf-8', VS_APPDIR=str(Path(__file__).parent), VS_PPID=str(os.getpid())); e.pop('PYTHONPATH', None); e.pop('PYTHONHOME', None)
    p = subprocess.Popen([py, '-I', str(Path(__file__).with_name('vs_b2_worker.py')), '--data', str(vs_ai.adir(E)), '--embed', nm], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, env=e, creationflags=0x08004000 if os.name == 'nt' else 0)
    kill = threading.Timer(240, p.kill); kill.start()
    def rd(n):
        b = b''
        while len(b) < n:
            x = p.stdout.read(n - len(b))
            if not x: raise RuntimeError('程式關掉了')
            b += x
        return b
    try:
        n, d = struct.unpack('<ii', rd(8))
        if n < 0: raise RuntimeError(rd(d).decode('utf-8', 'replace'))
        r = random.Random(5); im = [struct.pack('<ii', 64, 64) + bytes(r.randrange(256) for _ in range(12)) * 1024 for _ in range(16)]; msg = struct.pack('<i', 16) + b''.join(im); v = None; t = 0
        for k in range(7):
            if k == 1: t = time.time()
            p.stdin.write(msg); p.stdin.flush(); n, d = struct.unpack('<ii', rd(8))
            if n < 0: raise RuntimeError(rd(d).decode('utf-8', 'replace'))
            v = struct.unpack(f'<{n * d}f', rd(n * d * 4))
        return 96 / max(0.001, time.time() - t), v[:d], nm
    finally:
        kill.cancel()
        try: p.kill()
        except Exception: pass


def _check(E):
    import subprocess, os
    K = S['chk']; V = []
    try:
        for c in G.cards(True):
            R = {'short': c['short'], 'rows': []}; K['cards'].append(R); add = lambda n, ok, t: R['rows'].append([n, ok, t]); u = next((x for x in G.use(0) if x['id'] == c['id']), {})
            K['msg'] = f"檢查 {c['short']}…"; add('讀得到', bool(u), f"{u.get('temp', 0):.0f}°C，記憶體 {u.get('mem', 0) / 1024:.1f}／{(u.get('mem_t') or 0) / 1024:.0f} GB" if u else '驅動讀不到這張'); add('AI 用的號碼', c['dml'] is not None, f"DirectML 第 {c['dml']} 張" if c['dml'] is not None else 'Windows 那邊對不到')
            for n, v in (('轉 H.264', 'h264_nvenc'), ('轉 H.265', 'hevc_nvenc')):
                t = time.time()
                try: r = subprocess.run([str(E.ff), '-hide_banner', '-nostdin', '-loglevel', 'error', '-f', 'lavfi', '-i', 'testsrc2=size=1280x720:rate=30', '-t', '8', '-c:v', v, '-preset', 'p4', '-f', 'null', '-'], capture_output=True, timeout=90, env=env(c['id']), stdin=subprocess.DEVNULL, creationflags=0x08000000 if os.name == 'nt' else 0); ok = r.returncode == 0; tx = f'{8 / max(0.01, time.time() - t):.1f} 倍速' if ok else (r.stderr.decode('utf-8', 'replace').strip().splitlines() or ['?'])[-1][:160]
                except Exception as ex: ok = False; tx = str(ex)[:160]
                add(n, ok, tx)
            try:
                sp, v, tx = _ai_test(E, c)
                if sp: V.append(v); add('AI 算圖', True, f'每秒 {sp:.0f} 張')
                else: add('AI 算圖', None, tx)
            except Exception as ex: add('AI 算圖', False, str(ex)[:160])
        if len(V) > 1:
            import math
            cs = min(sum(a * b for a, b in zip(V[0], x)) / max(1e-9, math.sqrt(sum(a * a for a in V[0]) * sum(b * b for b in x))) for x in V[1:]); K['same'] = [cs >= 0.995, f'兩張卡算出來{"一樣" if cs >= 0.995 else "不夠像"}（{cs:.4f}）']
        bad = [f"{c['short']} 的「{r[0]}」" for c in K['cards'] for r in c['rows'] if r[1] is False]; K['msg'] = ('✖ 有問題：' + '、'.join(bad)) if bad else '✔ 每張卡都正常'; E.log.w('🎮 檢查顯示卡：' + K['msg'] + '；' + '；'.join(c['short'] + ' ' + '、'.join(f'{r[0]} {r[2]}' for r in c['rows']) for c in K['cards']))
    except Exception as ex: K['msg'] = f'檢查出錯：{type(ex).__name__}: {ex}'[:200]
    finally: K['run'] = False


# ---------------------------------------------------------------- 設定、狀態
def _pin(E):
    """兩張卡開著時：沒有另外指定的 FFmpeg（影片瘦身、找設定…）一律用 3060；關掉就恢復原樣."""
    import os
    try: m = main_() if active(E) else None
    except Exception: m = None
    try:                                                                         # V0.9.27 兩張卡功能沒開、可是這台真的有兩張：都用原本那張，不要自己跑到中央分給別人的那張
        import vs_sched as C
        if m is None and C.S.get('two') and G.multi():
            x = main_(); m = x if x and C.num(x['name']) == C.S.get('me') else None
            if m and m.get('dml') is not None: os.environ['VS_GPU_DML'] = str(m['dml']); S['pin2'] = 1
    except Exception: pass
    if S.get('pin2') and active(E): S['pin2'] = 0; os.environ.pop('VS_GPU_DML', None)
    if m and not m['id'].startswith('n'):
        if os.environ.get('CUDA_VISIBLE_DEVICES') != m['id']: S['pin'] = 1; os.environ['CUDA_VISIBLE_DEVICES'] = m['id']
    elif S.get('pin'): S['pin'] = 0; os.environ.pop('CUDA_VISIBLE_DEVICES', None)


def start(E):
    if S['E'] is not E: S['E'] = E; _pin(E)


def setup(E, d):
    c = cfg(E); ids = {x['id'] for x in G.cards()}
    if 'on' in d:
        if d['on'] and not G.multi(): return {'ok': False, 'message': '這台現在只看到一張顯示卡'}
        c['on'] = bool(d['on']); c['off_why'] = ''; S['rest'].clear(); S['err'].clear()
    if d.get('k') in dict(KINDS): c['k'][d['k']] = d['v'] if d.get('v') in ids else 'auto'
    if 'borrow' in d: c['borrow'] = bool(d['borrow'])
    E.cfg.set('gpu2', c); start(E); _pin(E); return {'ok': True, 'message': '存好了' + ('，下一件工作開始照這樣分' if c['on'] else '')}


def why(E):
    """每張卡現在在做什麼、為什麼沒在跑（白話）."""
    out = {}; m = main_(); nm = dict(KINDS)
    for c in G.cards():
        g = c['id']; L = G.load(g); r = S['rest'].get(g, 0) - time.time()
        if L: t = '正在：' + '、'.join(f"{nm.get(k, k)}" + (f' {n} 件' if n > 1 else '') for k, n in L.items()) + ('（借來的）' if m and g == m['id'] and S['borrow'].get(g) else '')
        elif not active(E): t = '兩張卡功能沒開，SortCut 照原本的方式用'
        elif r > 0: t = f'剛才連續出錯，休息中（再 {r / 60:.0f} 分鐘）'
        elif S['hot'].get(g): t = f'太熱了，降到 {COOL} 度再繼續'
        elif m and g == m['id']:
            o = S['oth'].get(g, 0); i = S['idle'].get(g); t = f'別的程式在用（{o:.0f}%），留給它' if o >= 20 else f'閒著 {(time.time() - i) / 60:.0f} 分鐘，SortCut 要用時會來借' if i else '留給 TikLive、ComfyUI 和螢幕'
        else: t = '沒有工作'
        out[g] = t
    return out


def view(E):
    start(E); C = G.cards(); act = active(E)
    if act: _tick(E)
    W = why(E); U = {u['id']: u for u in G.use(3)}; c = cfg(E); m = main_(); b = second()
    return {'ok': True, 'multi': len(C) > 1, 'on': act, 'want': bool(c['on']), 'off_why': c.get('off_why', ''), 'note': G.S.get('note', ''), 'borrow': c.get('borrow') is not False, 'n_borrow': len(S['bh']),
            'cards': [{'id': x['id'], 'name': x['name'], 'short': x['short'], 'disp': x['disp'], 'gb': round((x['mem_t'] or 0) / 1024), 'dml': x['dml'], 'why': W.get(x['id'], ''),
                       **{k: (U.get(x['id']) or {}).get(k) for k in ('util', 'enc', 'dec', 'temp', 'mem', 'mem_t')}} for x in C],
            'kinds': [{'k': k, 'n': n, 'v': c['k'].get(k) or 'auto', 'now': label(pick(E, k)) if act else '', 'auto': (m if k == 'conv' else b)['short'] if m and b else ''} for k, n in KINDS], 'chk': S.get('chk'), 'cmp': c.get('cmp')}
