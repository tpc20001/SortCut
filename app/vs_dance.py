"""V0.7.47 💃 跳舞精華：把螢幕錄影（或任何影片資料夾）用 AI 找出跳舞的段落，剪成「只剩跳舞」的精華版.

AI 用 TikLive 同一個元件（tlm_ai：YOLOX 找人＋RTMPose 姿勢＋CLIP＋聲音節拍；DirectML 用顯示卡，不用裝 CUDA）：
  從 TikLive 的 GitHub Releases（ai-v*）下載 TikLive_AI_V*.zip（約 400 MB）解到 Data\\tlm_ai（失敗自動重試）.
流程（都在背景、自動）：裝 AI → 一支一支看（結果存 Data\\dance\\<雜湊>.json，看過不再看）→ 找跳舞段落 → ffmpeg 剪下來接成一支 → 放到「精華放哪」.
效能上限：預設 50%（AI 跑一段、停一段；平常用電腦不卡）.
原檔不動（之後要不要丟由使用者決定）.
只用 Python 內建模組.
"""
import hashlib
import json
import urllib.parse
import os
import re
import shutil
import vs_gentle
import subprocess
import sys
import threading
import time
from pathlib import Path

REPO = 'tpc20001/TikLive'
VID = {'.mp4', '.mov', '.m4v', '.mkv', '.webm', '.avi', '.ts'}
NOWIN = 0x08000000 if os.name == 'nt' else 0
S = sys.__dict__.setdefault('_sortcut_dance', {'inst': {'run': False, 'msg': '', 'pct': 0, 'tries': 0}, 'job': {'run': False, 'stop': False, 'msg': '', 'cur': '', 'pct': 0, 'done': 0, 'total': 0, 'paused': False},
                                               'lock': threading.Lock()})


def _cfg(E):
    c = dict(E.cfg.get('dance') or {})
    c.setdefault('src', ''); c.setdefault('out', ''); c.setdefault('cap', 90); c.setdefault('sens', 1.0); c.setdefault('min', 6); c.setdefault('auto', True); c.setdefault('local', True); c.setdefault('helpers', True)
    c.setdefault('pxcap', 40); c.setdefault('upmb', 0); c.setdefault('dlmb', 4)
    if not c.get('lim92'): c['upmb'] = 1.0; c['dlmb'] = 1.0; c['lim92'] = 1          # V0.8.92 平常（沒開大量傳輸）上傳、下載都限 1 MB/s（使用者要的）
    c.setdefault('bulk', {}); b_ = c['bulk']; b_.setdefault('on', False); b_.setdefault('gb', 180); b_.setdefault('ssid', '3GS_Golden')   # V0.7.77 限速（MB/s，0＝不限）：上傳＝主電腦傳給幫手、下載＝幫手從主電腦拿                                                   # V0.7.74 總效能裡先給「轉 480p 給幫手」用幾 %，剩下的給本機 AI
    return c


def setup(E, **kw):
    c = _cfg(E)
    if TK and any(kw.get(k) is not None and str(kw[k]).strip().strip('"') != c[k] for k in ('src', 'out')):      # V0.9.22 交給 TikLive 了：這兩個位置它在用，不能再改
        return {'ok': False, 'message': '跳舞分析已經交給 TikLive：「影片在哪」「精華放哪」不能再改'}
    for k in ('src', 'out'):
        if kw.get(k) is not None: c[k] = str(kw[k]).strip().strip('"')
    for k in ('upmb', 'dlmb'):
        if kw.get(k) is not None: c[k] = max(0.0, min(1000.0, float(kw[k])))
    if kw.get('lpar') is not None:
        n_ = max(0, min(10, int(kw['lpar'])))
        if n_ == 0: AT.update(t0=0, hist={}, msg='', n=2)
        nm_ = lambda v: '🧠 智能' if v == 0 else f'{v} 支'
        if n_ != c.get('lpar', 1): mark_add(E, f"📍 {lab('')} 這台同時看 {nm_(n_)}（以前 {nm_(c.get('lpar', 1))}）")   # 記下來，之後比速度
        c['lpar'] = n_
    if kw.get('amax') is not None: c['amax'] = max(10, min(600, int(kw['amax'])))
    if kw.get('px480') is not None: c['pxcap'] = 0 if not kw['px480'] else (int(c.get('pxcap') or 0) or 40)      # V0.9.15 效能拉桿拿掉了：只剩「要不要先轉 480p」
    c['pxcap'] = min(c['pxcap'], c['cap'] - 10)
    if kw.get('sens') is not None: c['sens'] = max(0.3, min(3.0, float(kw['sens'])))
    if kw.get('min') is not None: c['min'] = max(2, min(120, int(kw['min'])))
    if kw.get('auto') is not None: c['auto'] = bool(kw['auto'])
    for k in ('local', 'helpers', 'pxall'):
        if kw.get(k) is not None: c[k] = bool(kw[k])
    E.cfg.set('dance', c)
    return {'ok': True}


def adir(E): return Path(E.data) / 'tlm_ai'


def exe(E):
    p = adir(E) / 'tlm_ai' / ('tlm_ai.exe' if os.name == 'nt' else 'tlm_ai')
    return p if p.exists() else None


def jdir(E):
    d = Path(E.data) / 'dance'; d.mkdir(parents=True, exist_ok=True); return d


def _key(p):
    try: st = os.stat(p); return hashlib.sha1(f'{os.path.abspath(p).lower()}|{st.st_size}|{int(st.st_mtime)}'.encode('utf-8', 'replace')).hexdigest()[:20]
    except Exception: return ''


# ---------------------------------------------------------------- V0.9.22 跳舞分析交給 TikLive（使用者 12/26 決定：以後全部由 TikLive 做；細節在試算表「對接」TikLive V1.6.12 那一列）
# ①手上這支看完就停，這台和幫手都不再接新的，重開也不會自己開始 ②停好 → 出交接單 Data\dance\_交接_TikLive.json ③之後凍結：原檔、結果檔、歷程、dance.src／out 都不再動，不再搬壞檔
# ④剪好的精華留著 ⑤效能調度不再報 dance、dance_b. 看以前結果的畫面照留；交接以後的 👍 ⭐、順滑版記在 Data\dance_marks.json（結果檔不能再改）.
TK = True                                                                        # 測試舊流程時才關
TKM = '💃 跳舞分析已經交給 TikLive 了：這裡不再看新的影片，以前的結果和精華照樣可以看'
HAND = '_交接_TikLive.json'; TKD = ('tiklive 工作暫存', 'tiklive 舊帳號暫存')      # TKD：TikLive 自己的暫存資料夾（萬一放在「影片在哪」裡），不算這一批
HD = S.setdefault('hand', {})
for _k, _v in (('ok_t', 0.0), ('msg', ''), ('run', False), ('frz', False)): HD.setdefault(_k, _v)
HD['load'] = time.time(); HD['ok_t'] = 0.0; QUIET = 20.0                         # 都停了以後再等 20 秒才出交接單（幫手交回來的結果可能還在路上）


def hand(E): return dict(E.cfg.get('dance_hand') or {})


def frozen(E):
    """交接單出了：原檔、結果檔、歷程都不能再動."""
    return TK and (bool(HD.get('frz')) or hand(E).get('st') == 'done')


_FF = {'t': 0.0, 'v': None}


def frozen_file(E, p):
    """這個檔是不是交給 TikLive 的那批原檔（交接以後；在「影片在哪」裡、不是精華、不在底線開頭的資料夾）. 5 秒才重讀一次設定."""
    now = time.time()
    if now - _FF['t'] > 5:
        c = _cfg(E); _FF['t'] = now
        _FF['v'] = (os.path.normcase(os.path.abspath(c['src'])).rstrip('\\/') + os.sep, (os.path.normcase(os.path.abspath(c['out'])).rstrip('\\/') + os.sep) if c['out'] else '\0') if frozen(E) and c['src'] else None
    v = _FF['v']
    if not v: return False
    a = os.path.normcase(os.path.abspath(str(p)))
    if not a.startswith(v[0]) or a.startswith(v[1]) or os.path.splitext(a)[1].lower() not in VID or a.endswith(os.path.normcase('_跳舞精華.mp4')): return False
    return not any(x.startswith(('_', '.')) or x.lower() in TKD for x in a[len(v[0]):].split(os.sep)[:-1])


def _hand_busy(E):
    """還有哪些沒停好（空的＝都停了）. 只算「正在看的」：排著還沒看的不等."""
    now = time.time(); L = []; J = S['job']
    n = (len([w for w in list((S.get('jw') or {}).values()) if isinstance(w, dict) and w.get('cur')]) if J.get('run') else 0) + len(oldies())
    if n or J.get('run'): L.append(f'這台還有 {max(1, n)} 支在看')
    if PXJ: L.append(f'{len(PXJ)} 支在轉 480p')
    if HS.get('run'): L.append('這台幫主電腦算的還沒交回去')
    hq = sum(1 for q in list(Q.values()) if q.get('who') not in (RSV, '再試一次', '本機') and now - q.get('t', 0) < LEASE)
    sc = sum(1 for h in list(HL.values()) for v in list((h.get('scans') or {}).values()) if now - v[1] < 150)
    if hq or sc: L.append(f'幫手那台還有 {max(hq, sc)} 支沒交回來')
    if S.get('finn', 0) > 0: L.append('有結果正在存')
    return L


def _hl_count(E):
    """剪好的精華有幾支、多大（「_待刪除」裡的另外算）."""
    out = _cfg(E)['out']; n = b = tn = 0
    if not out or not os.path.isdir(out): return 0, 0, 0
    td = os.path.normcase(os.path.join(os.path.abspath(out), '_待刪除'))
    for r, _ds, fs in os.walk(out):
        tr = (os.path.normcase(os.path.abspath(r)) + os.sep).startswith(td + os.sep)
        for f in fs:
            if tr: tn += 1
            elif f.endswith('_跳舞精華.mp4'):
                try: b += os.path.getsize(os.path.join(r, f)); n += 1
                except OSError: pass
    return n, b, tn


def _hand_items(E):
    """交接單的每一筆：檔名（不含路徑）、大小、結果檔名、秒數、狀態（ok 看完／none 還沒看／part 只看到一部分／err 看不了）. 慢慢讀，不衝硬碟."""
    C = _Dirs(); jd = Path(jdir(E)); items = []; n = {'ok': 0, 'none': 0, 'part': 0, 'err': 0}
    for p in list_src(E):
        s = C.st(p)
        if not s: continue
        rp = _res_fast(E, p, C, jd); hit = rp is not None and str(rp) in _RC; R = _summary(rp) if rp else None
        st = 'none' if rp is None else 'err' if R is None or R.get('_err') else 'part' if R.get('_part') else 'ok'
        try: d = round(float((R or {}).get('dur') or 0), 1)
        except (TypeError, ValueError): d = 0
        items.append({'n': os.path.basename(p), 'z': int(s[0]), 'k': rp.stem if rp is not None and re.fullmatch(r'[0-9a-f]{20}', rp.stem) else '', 'dur': d, 'st': st}); n[st] += 1
        if rp is not None and not hit: time.sleep(0.02)                          # 剛讀了一個大的結果檔：歇一下
        if S.get('gen') is not GEN: raise RuntimeError('程式要關了')
    return items, n


def _hand_htmp(E):
    """幫手這台：先傳好、還沒算的暫存影片還給主電腦、清掉（那些只是複本，原檔都在主電腦）."""
    t = _hcfg(E).get('tmp') or ''; d = Path(t) if t else Path(E.data) / 'dance_h'; n = z = bad = 0
    try:
        if not d.is_dir(): return
        for f in sorted(d.glob('sc_*')):
            try:
                if f.name.endswith('.json'):
                    try:
                        if bad < 2: _hcall(E, 'fail', {'p': json.loads(f.read_text(encoding='utf-8'))['p'], 'err': '跳舞分析交給 TikLive 了'}, 8)      # 跟主電腦說一聲；連不到就算了
                    except Exception: bad += 1
                else: z += f.stat().st_size; n += 1
                f.unlink(); time.sleep(0.05)
            except Exception: pass
        if n: E.log.w(f'🤝 幫手：先傳好還沒算的 {n} 支暫存影片清掉了（{z / 1e9:.1f} GB；只是複本，原檔都在主電腦）')
    except Exception: E.log.err('🤝 清幫手暫存')


def _hand_step(E):
    """每 5 秒看一次：都停好了就出交接單. 回 True＝這台交接完了（不用再看）."""
    H = hand(E)
    if H.get('st') in ('done', 'none'): return True
    if not H.get('st'):
        H = {'st': 'stop', 't0': round(time.time())}; E.cfg.set('dance_hand', H)
        E.log.w('💃 跳舞分析交給 TikLive：手上正在看的看完就停，不再接新的、重開也不會自己開始；停好會出交接單')
    try:
        if E.boot_left() > 0: HD['msg'] = '剛開程式，等一下'; return False
    except Exception: pass
    B = _hand_busy(E)
    if B: HD.update(msg='、'.join(B) + '，看完就停', ok_t=0.0); return False
    HD['ok_t'] = HD.get('ok_t') or time.time()
    if time.time() - HD['ok_t'] < QUIET or time.time() - HD['load'] < QUIET: HD['msg'] = '都停了，再確認一下就出交接單'; return False
    _hand_htmp(E); c = _cfg(E)
    if not c['src']: E.cfg.set('dance_hand', dict(H, st='none', t=round(time.time()))); HD['msg'] = ''; return True      # 這台沒有設「影片在哪」：沒有東西要交
    if not os.path.isdir(c['src']): HD['msg'] = '影片資料夾不在（硬碟沒接上？）：接上以後才出交接單'; return False
    with FIN:                                                                    # 沒有結果正在存；從這一刻起結果檔、歷程、原檔都不再動
        if _hand_busy(E): HD['ok_t'] = 0.0; return False
        HD['frz'] = True
    try:
        HD['msg'] = '正在出交接單（一支一支對）…'; px_save(E, True); items, n = _hand_items(E); jd = Path(jdir(E))
        if not items and next((1 for f in jd.glob('*.json') if re.fullmatch(r'[0-9a-f]{20}', f.stem)), 0):
            HD.update(frz=False, ok_t=0.0, msg='影片資料夾裡一支影片都沒有（硬碟沒接好？）：先不出交接單'); return False
        hn, hb, tn = _hl_count(E); pn = pb = 0
        try:
            for f in pxdir(E).glob('*.mkv'): pb += f.stat().st_size; pn += 1
        except OSError: pass
        S.pop('badn', None); sm = dict(n, bad=bad_count(E), hl=hn, hl_b=hb, hl_del=tn, px=pn, px_b=pb); t = round(time.time())
        f = jd / HAND; tmp = jd / (HAND + '.tmp')
        tmp.write_text(json.dumps({'v': 1, 't': t, 'frozen': True, 'items': items, 'sum': sm}, ensure_ascii=False), encoding='utf-8'); os.replace(tmp, f)
        E.cfg.set('dance_hand', dict(H, st='done', t=t, sum=sm)); HD['msg'] = ''; _FF['t'] = 0
        with S['lock']: PX.clear(); [Q.pop(p, None) for p, q in list(Q.items()) if q.get('who') in (RSV, '再試一次')]
        E.log.w('💃 跳舞分析交給 TikLive：交接單出好了（' + hand_txt(sm) + '）。原檔、結果、歷程從現在起都不再動'); return True
    except Exception:
        HD.update(frz=False, ok_t=0.0, msg='交接單沒寫成，等一下再試'); E.log.err('💃 出交接單'); return False


def hand_txt(sm):
    g = lambda k: int(sm.get(k) or 0)
    return (f"看完 {g('ok'):,} 部、還沒看 {g('none'):,} 部、只看到一部分 {g('part'):,} 部、看不了 {g('err'):,} 部；待查壞檔 {g('bad'):,} 部；"
            f"精華 {g('hl'):,} 支共 {g('hl_b') / 1e9:.1f} GB" + (f"（另外「_待刪除」裡 {g('hl_del'):,} 個）" if g('hl_del') else ''))


def _hand_bg(E):
    try:
        while S.get('gen') is GEN and not getattr(E, 'stop_all', False):
            try:
                if _hand_step(E): break
            except Exception: E.log.err('💃 交給 TikLive')
            for _ in range(5):
                if S.get('gen') is not GEN: return
                time.sleep(1)
    finally:
        if HD.get('gen') is GEN: HD['run'] = False


def hand_start(E):
    """開程式、更新後、打開跳舞頁都會叫：還沒交接完就在背景顧著（馬上回）."""
    if not TK or hand(E).get('st') in ('done', 'none') or (HD.get('run') and HD.get('gen') is GEN): return
    HD.update(run=True, gen=GEN); threading.Thread(target=_hand_bg, args=(E,), name='DanceHand', daemon=True).start()


def hand_view(E):
    """畫面用：{'st': stop 還在停／done 交接好了／none 這台沒有東西要交, 'msg', 'sum', 't', 'txt', 'px': [幾支, 位元組]}；沒有交給 TikLive（測試）回 None."""
    if not TK: return None
    hand_start(E); H = hand(E); st = H.get('st') or 'stop'; o = {'st': st, 'msg': HD.get('msg') or '', 't': H.get('t') or 0, 'sum': H.get('sum') or None, 'txt': hand_txt(H['sum']) if H.get('sum') else ''}
    if st == 'done':
        c = HD.get('pxc')
        if not c or time.time() - c[0] > 30:
            n = b = 0
            try:
                for f in (Path(E.data) / 'dance' / 'proxy').glob('*.mkv'): b += f.stat().st_size; n += 1
            except OSError: pass
            c = HD['pxc'] = (time.time(), n, b)
        o['px'] = [c[1], c[2]]; o['pxrun'] = bool(HD.get('pxdel'))
    return o


def px_clear(E):
    """交接以後，以前先轉好等幫手拿的 480p 暫存已經用不到：使用者按了才清（一個一個刪、中間歇一下）. 原檔、結果、精華都不碰."""
    if not frozen(E): return {'ok': False, 'message': '交接單出好以後才能清'}
    if HD.get('pxdel'): return {'ok': False, 'message': '已經在清了'}
    HD['pxdel'] = True

    def go():
        n = z = 0
        try:
            for f in list((Path(E.data) / 'dance' / 'proxy').glob('*')):
                try:
                    if f.is_file(): z += f.stat().st_size; f.unlink(); n += 1
                except OSError: pass
                if n % 20 == 0: time.sleep(0.1)
            E.log.w(f'🧹 跳舞：以前轉給幫手用的 480p 暫存清掉了（{n:,} 個、{z / 1e9:.1f} GB）')
        finally: HD['pxdel'] = False; HD['pxc'] = None; S.pop('pxgb', None)
    threading.Thread(target=go, name='DancePxClear', daemon=True).start()
    return {'ok': True, 'message': '🧹 開始清 480p 暫存（慢慢刪；原檔、結果、精華都不會動）'}


# 交接以後 👍 ⭐、順滑版、回報記在這裡（結果檔不能再改）：{結果檔名: {'_like': …}}
def _ov(E):
    if HD.get('ov') is None:
        try: HD['ov'] = json.loads((Path(E.data) / 'dance_marks.json').read_text(encoding='utf-8'))
        except Exception: HD['ov'] = {}
    return HD['ov']


def _ov_save(E):
    f = Path(E.data) / 'dance_marks.json'; t = f.with_suffix('.tmp'); t.write_text(json.dumps(HD.get('ov') or {}, ensure_ascii=False), encoding='utf-8'); os.replace(t, f)


# ---------------------------------------------------------------- 裝 AI（跟 TikLive 同一個元件）
def install(E, auto=False):
    I = S['inst']
    if TK and auto: return {'ok': False, 'message': TKM}                          # V0.9.22 不再自己裝 AI 元件（已經裝的留著）
    if I['run']: return {'ok': False, 'message': '已經在下載了'}
    I.update(run=True, msg='找最新版…', pct=0)
    threading.Thread(target=_install_bg, args=(E,), daemon=True).start()
    return {'ok': True, 'message': '開始下載 AI 元件（約 400 MB，只要下載一次）'}


# ---------------------------------------------------------------- ⚡ 加速版（V0.9.04，TikLive V1.5.34 的 app/aicore.py，這裡叫 vs_aicore.py）
# 解影片、找人、關節、聽節拍同時做，算出來一樣。要多一份執行環境（TikLive 唱歌實驗室那一份，只當「跑 Python 的殼」用），模型用 tlm_ai 裡原本的。
FAST = sys.__dict__.setdefault('_vs_dfast', {'bad': 0, 'run': False, 'msg': '', 'pct': 0, 'lock': threading.Lock()})
FAST_URL = 'https://github.com/' + REPO + '/releases/download/sing-v1.0.0/TikLive_Sing_V1.0.0.zip'


def fast_exe(E, chk=True):
    """(執行檔, vs_aicore.py)；沒裝、關掉、或連續 3 次跑不起來 → None＝用原本的."""
    try:
        if chk and (FAST['bad'] >= 3 or not _cfg(E).get('fast', True)): return None
        e0 = adir(E) / 'tlm_sing' / ('tlm_sing.exe' if os.name == 'nt' else 'tlm_sing'); core = Path(__file__).with_name('vs_aicore.py')
        if not e0.exists() or not core.exists() or not exe(E): return None
        e1 = e0.with_name('tlm_aifast' + e0.suffix)                              # 換個名字，跟 TikLive 的唱歌工人分開
        with FAST['lock']:
            if not e1.exists() or e1.stat().st_size != e0.stat().st_size: shutil.copy2(e0, e1)
        return e1, core
    except Exception: return None


def fast_state(E):
    c = _cfg(E); return {'have': bool(fast_exe(E, False)), 'on': bool(c.get('fast', True)), 'bad': FAST['bad'] >= 3, 'run': FAST['run'], 'msg': FAST['msg'], 'pct': FAST['pct'], 'cmp': E.cfg.get('dance_fast_cmp') or {}}


def fast_set(E, a):
    if a == 'on' or a == 'off':
        c = _cfg(E); c['fast'] = a == 'on'; E.cfg.set('dance', c); FAST['bad'] = 0
        if a == 'on': E.cfg.set('dance_fast_cmp', {})
        return {'ok': True, 'message': '用加速版（第一支會先跟原本的比一次）' if a == 'on' else '改回原本的'}
    if FAST['run']: return {'ok': False, 'message': '已經在下載了'}
    if not exe(E): return {'ok': False, 'message': '先裝原本的 AI'}
    FAST.update(run=True, msg='準備下載…', pct=0)

    def go():
        import urllib.request, zipfile
        d = adir(E); zp = d / '_dlfast.zip'
        try:
            with urllib.request.urlopen(urllib.request.Request(FAST_URL, headers={'User-Agent': 'SortCut'}), timeout=120) as r, open(zp, 'wb') as f:
                n = int(r.headers.get('Content-Length') or 0); got = 0
                while True:
                    b = r.read(1 << 20)
                    if not b: break
                    f.write(b); got += len(b); FAST.update(pct=round(100 * got / max(1, n)), msg=f'下載加速版 {got / 1e6:.0f}／{n / 1e6:.0f} MB')
            if n and got != n: raise RuntimeError('下載不完整')
            FAST['msg'] = '解壓縮…'; nd = d / '_newfast'; shutil.rmtree(nd, ignore_errors=True)
            with zipfile.ZipFile(zp) as z:
                for m in z.namelist():
                    if m.startswith('/') or '..' in m.replace('\\', '/').split('/'): raise RuntimeError('壓縮檔內容怪怪的，不解')
                z.extractall(nd)
            shutil.rmtree(d / 'tlm_sing', ignore_errors=True); os.replace(nd / 'tlm_sing', d / 'tlm_sing'); shutil.rmtree(nd, ignore_errors=True)
            FAST.update(bad=0, msg='✔ 裝好了：下一支開始用，第一支會先跟原本的比一次', pct=100); E.cfg.set('dance_fast_cmp', {}); E.log.w('💃 跳舞精華：加速版裝好了')
        except Exception as ex: FAST['msg'] = f'沒裝成：{ex}'[:200]
        finally:
            FAST['run'] = False
            try: zp.unlink()
            except Exception: pass
    threading.Thread(target=go, name='DanceFastInst', daemon=True).start(); return {'ok': True, 'message': '開始下載加速版（只要一次）'}


def _same(a, b):
    """兩份結果一不一樣：關鍵格的人數、站著、細看段落的動作，差不到 3% 就算一樣."""
    def flat(R):
        k = R.get('kf') or {}; o = [float(x or 0) for x in (k.get('np') or [])] + [float(x or 0) for x in (k.get('st') or [])]
        for d in R.get('dn') or []: o += [float(x or 0) for x in (d.get('mv') or [])]
        return o
    x, y = flat(a), flat(b)
    if not x or abs(len(x) - len(y)) > max(2, len(x) * 0.02): return False
    n = min(len(x), len(y)); return sum(abs(p - q) > 0.05 + 0.05 * abs(p) for p, q in zip(x[:n], y[:n])) <= n * 0.03


def _same_card(gid):
    """AI 大腦跟這支是不是在同一張卡（不同張就不用輪流）."""
    b = (getattr(sys, '_vs_b2G', None) or {}).get('gid') or ''; return not b or b == gid


def _card_cmp(E, p, J, f, R):
    """V0.9.12 第二張卡看的第一支（2 分鐘以上），再用 3060 看一次：結果要一樣才繼續用第二張."""
    U = _dual(); g = J.get('_gid') or ''; m = U.main_() if U else None; c = U.cfg(E) if U else {}
    if not U or not m or g == m['id'] or (c.get('cmp') or {}).get('id') == g or FAST.get('cmp') or float(R.get('dur') or 0) < 120 or J['stop'] or not U.free_main(E): return   # 3060 有人在用：等它閒的時候再比
    FAST['cmp'] = True
    try:
        J['msg'] = '兩張卡各看一次，比對結果'; t1 = max(0.1, R.get('_t1') or 0.1); t = time.time(); J['_gid'] = m['id']; R0 = _scan1(E, p, J, f); t0 = max(0.1, time.time() - t - float(R0.get('_pz') or 0)); sm = _same(R0, R)
        c = U.cfg(E); c['cmp'] = {'id': g, 'ok': sm, 't0': round(t0), 't1': round(t1), 't': time.time()}
        if not sm: c['k']['dance'] = m['id']; c['off_why'] = f'{U.label(g)} 看出來的結果跟 {m["short"]} 不一樣：跳舞改回只用 {m["short"]}'
        E.cfg.set('gpu2', c); E.log.w(f"🎮 兩張卡看同一支：{m['short']} {t0:.0f} 秒、{U.label(g)} {t1:.0f} 秒，結果{'一樣' if sm else '不一樣 → 跳舞改回只用 ' + m['short']}"); return None if sm else R0
    except (GiveUp, SystemExit): raise
    except Exception as ex: E.log.w(f'🎮 兩張卡比對沒成（之後再比）：{str(ex)[:160]}')
    finally: FAST['cmp'] = False; J['_gid'] = g


def _scan(E, p, J):
    """V0.9.04 有加速版就用；第一支兩種都看一次，結果一樣、而且比較快才繼續用（記在設定，網頁上看得到）；跑不起來自動用原本的."""
    f = fast_exe(E); C = E.cfg.get('dance_fast_cmp') or {}
    if not f or C.get('ok') is False: return _scan1(E, p, J)
    t = time.time()
    try: R = _scan1(E, p, J, f)
    except SystemExit: raise
    except Exception as ex:
        if J['stop']: raise
        U = _dual() if J.get('_gid') else None
        if U:                                                                    # V0.9.12 兩張卡：先算在這張卡頭上，這支退回去；同一支第 2 次改用原本的方式再看，還是不行才算影片的問題
            U.fail(E, J['_gid'], str(ex), 'dance'); n_ = S.setdefault('cardx', {}); n_[p] = n_.get(p, 0) + 1
            if n_[p] < 2: raise GiveUp(f"{U.label(J['_gid'])} 出錯")
            g_ = J['_gid']; J['pct'] = 0; J['_gid'] = ''; E.log.w(f'💃 這支在指定的卡上失敗 2 次 → 用原本的 AI（不指定卡）再看一次')
            try: R = _scan1(E, p, J); n_.pop(p, None); return R
            except Exception as ex2:
                if J['stop']: raise
                raise RuntimeError(f'{U.label(g_)}：{ex}；原本的也不行：{ex2}')
            finally: J['_gid'] = g_
        FAST['bad'] += 1; E.log.w(f'💃 加速版跑不起來（第 {FAST["bad"]} 次，連續 3 次就先不用）：{str(ex)[:200]} → 這支用原本的'); J['pct'] = 0
        return _scan1(E, p, J)
    FAST['bad'] = 0; t1 = max(0.1, time.time() - t - float(R.get('_pz') or 0))
    if J.get('_gid'):
        U = _dual(); U and U.good(J['_gid']); R['_t1'] = t1; R = _card_cmp(E, p, J, f, R) or R; R.pop('_t1', None)
    if C.get('ok') or FAST.get('cmp') or float(R.get('dur') or 0) < 120 or J['stop']: return R
    FAST['cmp'] = True                                                           # 只比一次：同時看好幾支時其他的照跑
    try:
        t = time.time(); J['pct'] = 0; R0 = _scan1(E, p, J); t0 = max(0.1, time.time() - t - float(R0.get('_pz') or 0)); sm = _same(R0, R); ok = sm and t1 < t0 * 0.97
        E.cfg.set('dance_fast_cmp', {'ok': ok, 'same': sm, 't0': round(t0), 't1': round(t1), 't': time.time()}); E.log.w(f'💃 加速版比一次：原本 {t0:.0f} 秒、加速版 {t1:.0f} 秒，結果{"一樣" if sm else "不一樣"} → {"以後用加速版" if ok else "先用原本的"}')
        R0['_pz'] = round(float(R0.get('_pz') or 0) + float(R.get('_pz') or 0) + t1, 1); return R0
    except Exception as ex:
        if J['stop']: raise
        E.log.w(f'💃 加速版比到一半出錯：{str(ex)[:160]}'); return R
    finally: FAST['cmp'] = False


def _install_bg(E):
    import urllib.request, zipfile
    I = S['inst']; d = adir(E); d.mkdir(parents=True, exist_ok=True); zp = d / '_dl.zip'
    for k in range(3):                                                          # 失敗自動重試 3 次
        try:
            hd = {'User-Agent': 'SortCut', 'Accept': 'application/vnd.github+json'}
            with urllib.request.urlopen(urllib.request.Request(f'https://api.github.com/repos/{REPO}/git/matching-refs/tags/ai-v', headers=hd), timeout=60) as r:
                TG = [str(x.get('ref', '')).rsplit('/', 1)[-1] for x in json.loads(r.read().decode('utf-8'))]
            vk = lambda t: tuple(int(x) for x in t[4:].split('.') if x.isdigit()) or (0,)
            best = None
            for tg in sorted(TG, key=vk, reverse=True)[:3]:
                try:
                    with urllib.request.urlopen(urllib.request.Request(f'https://api.github.com/repos/{REPO}/releases/tags/{tg}', headers=hd), timeout=60) as r: rl = json.loads(r.read().decode('utf-8'))
                except Exception: continue
                for a in rl.get('assets') or []:
                    n = str(a.get('name', ''))
                    if n.startswith('TikLive_AI_V') and n.endswith('.zip') and (best is None or vk(tg) > best[0]): best = (vk(tg), a['browser_download_url'], int(a.get('size') or 0), tg)
            if not best: raise RuntimeError('GitHub 上找不到 AI 元件')
            I['msg'] = f'下載 AI 元件 {best[3]}（{best[2] / 1e6:.0f} MB）'
            with urllib.request.urlopen(urllib.request.Request(best[1], headers={'User-Agent': 'SortCut'}), timeout=120) as r, open(zp, 'wb') as f:
                got = 0
                while True:
                    b = r.read(1 << 20)
                    if not b: break
                    f.write(b); got += len(b); I['pct'] = round(got / max(1, best[2]) * 100, 1)
            if best[2] and zp.stat().st_size != best[2]: raise RuntimeError('下載不完整')
            I['msg'] = '解壓縮…'; nd = d / '_new'; shutil.rmtree(nd, ignore_errors=True)
            with zipfile.ZipFile(zp) as z:
                for m in z.namelist():
                    if m.startswith('/') or '..' in m.replace('\\', '/').split('/'): raise RuntimeError('壓縮檔內容怪怪的，不解')
                z.extractall(nd)
            old = d / 'tlm_ai'
            if old.exists():
                bk = d / f'_old{int(time.time())}'; os.replace(old, bk); shutil.rmtree(bk, ignore_errors=True)
            os.replace(nd / 'tlm_ai', old); shutil.rmtree(nd, ignore_errors=True)
            i = info(E)
            if not i.get('ver'): raise RuntimeError(f"裝好了但打不開：{i.get('err') or '沒有回應'}")
            I.update(run=False, msg=f"✔ AI 裝好了 V{i['ver']}（{'顯示卡' if 'GPU' in str(i.get('dev')) or 'Dml' in str(i.get('dev')) else str(i.get('dev') or '')}）", pct=100, ok=True)
            try: E.log.w(f'💃 跳舞精華：AI 元件裝好了 V{i["ver"]}')
            except Exception: pass
            try: zp.unlink()
            except Exception: pass
            if _cfg(E).get('auto'): start(E)                                    # 裝好就直接開始看（使用者要的：不用再按）
            return
        except Exception as ex:
            I['msg'] = f'沒裝成（第 {k + 1} 次）：{ex}'[:200]
            try: zp.unlink()
            except Exception: pass
            time.sleep(15 * (k + 1))
    I['run'] = False


FF_URLS = ['https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-win64-gpl.zip',   # V0.7.58 這個名字一直都在（原本寫死 7.1 版，已經被下架）
           'https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-n8.1-latest-win64-gpl-8.1.zip',
           'https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-n9.0-latest-win64-gpl-9.0.zip']


def ensure_ff(E):
    """V0.7.50 新電腦（例如幫手筆電）沒有 FFmpeg：自己下載到 SortCut\\ffmpeg（AI 看影片要用）."""
    if getattr(E, 'ff', '') and os.path.exists(E.ff): return True
    if os.name != 'nt': return False
    import urllib.request, zipfile
    I = S['inst']; d = Path(E.root) / 'ffmpeg'; d.mkdir(parents=True, exist_ok=True); zp = d / '_ff.zip'
    try:
        I['msg'] = '這台沒有 FFmpeg，下載中（約 150 MB）…'
        r = None; last = ''
        for u in FF_URLS:
            try: r = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'SortCut'}), timeout=120); break
            except Exception as ex: last = str(ex)
        if r is None: raise RuntimeError(f'GitHub 上的 FFmpeg 都下載不到（{last}）')
        with r, open(zp, 'wb') as f:
            tot = int(r.headers.get('Content-Length') or 0); got = 0
            while True:
                b = r.read(1 << 20)
                if not b: break
                f.write(b); got += len(b); I['pct'] = round(got / max(1, tot) * 100, 1) if tot else 0
        with zipfile.ZipFile(zp) as z:
            for m in z.namelist():
                n = m.replace('\\', '/').rsplit('/', 1)[-1]
                if m.replace('\\', '/').split('/')[-2:-1] == ['bin'] and n in ('ffmpeg.exe', 'ffprobe.exe'):
                    with z.open(m) as src, open(d / n, 'wb') as dst: shutil.copyfileobj(src, dst)
        zp.unlink()
        if (d / 'ffmpeg.exe').exists():
            E.ff = str(d / 'ffmpeg.exe'); E.ffprobe = str(d / 'ffprobe.exe'); I['msg'] = '✔ FFmpeg 裝好了'; return True
    except Exception as ex:
        I['msg'] = f'FFmpeg 沒裝成：{ex}'[:200]
        try: zp.unlink()
        except Exception: pass
    return False


def info(E):
    ex = exe(E)
    if not ex: return {'ok': False}
    try:
        r = subprocess.run([str(ex), 'info'], capture_output=True, timeout=180, creationflags=NOWIN)
        return json.loads((r.stdout or b'{}').decode('utf-8', 'replace').strip().splitlines()[-1])
    except Exception as ex_: return {'ok': False, 'err': str(ex_)[:200]}


# ---------------------------------------------------------------- 找跳舞段落（從 tlm_ai 的結果）
def segments(R, sens=1.0, min_len=6.0):
    """回 [(開始, 結束, 分數)]：
    - 密集段落（dn，每秒 4 張）：1～2 個人、站著、手腳在動（超過這支影片平常的動作量）→ 算在跳
    - 前後 6 秒一半以上在跳才算；中間斷不到 5 秒的接起來；前後各多留 1.5 秒；至少 min_len 秒
    - 沒有密集段落時退而用 AI 自己挑的段落（aw：站著或 CLIP 覺得像跳舞）."""
    sens = max(0.3, min(3.0, float(sens or 1)))
    dur = float(R.get('dur') or 0)
    pts = []
    for w in R.get('dn') or []:
        for i, t in enumerate(w.get('t') or []):
            mv = (w.get('mv') or [None])[i] if i < len(w.get('mv') or []) else None
            ml = (w.get('ml') or [None])[i] if i < len(w.get('ml') or []) else None
            st = (w.get('st') or [0])[i] if i < len(w.get('st') or []) else 0
            np_ = (w.get('np') or [0])[i] if i < len(w.get('np') or []) else 0
            pts.append((float(t), mv, ml, float(st or 0), int(np_ or 0)))
    out = []
    if pts:
        pts.sort()
        V = sorted(max(x[1] or 0, x[2] or 0) for x in pts if x[1] is not None)
        q30 = V[int(0.3 * (len(V) - 1))] if V else 0.0                         # 平常（沒在跳）的動作量：取比較安靜的那三成
        thr = max(0.012, min(q30 * 2.5, 0.03)) / sens                          # 比平常動很多；但動作量本身夠大（整支都在跳）也算
        act = [(x[0], 1 <= x[4] <= 2 and x[3] >= 0.35 and max(x[1] or 0, x[2] or 0) >= thr) for x in pts]
        T = [a for a, _ in act]; A = [b for _, b in act]; n = len(T); on = [False] * n; j0 = j1 = cnt = 0
        for i in range(n):
            while j1 < n and T[j1] <= T[i] + 3: cnt += A[j1]; j1 += 1
            while T[j0] < T[i] - 3: cnt -= A[j0]; j0 += 1
            on[i] = (j1 - j0) >= 4 and cnt / (j1 - j0) >= 0.5
        segs = []
        for i in range(n):
            if not on[i]: continue
            if segs and T[i] - segs[-1][1] <= 5: segs[-1][1] = T[i]; segs[-1][2] += 1
            else: segs.append([T[i], T[i], 1])
        for a, b, k in segs:
            a = max(0.0, a - 1.5); b = b + 1.5 if not dur else min(dur, b + 1.5)
            if b - a >= min_len: out.append((round(a, 2), round(b, 2), round(k / max(1.0, (b - a) * 4), 2)))
    if not out and not pts:
        for w in R.get('aw') or []:
            a, b = float(w[0]), float(w[1])
            if b - a >= min_len: out.append((a, b, 0.5))
    return out


# ---------------------------------------------------------------- 背景工作：一支一支看、剪
def list_src(E):
    c = _cfg(E); src = c['src']; L = []
    if not src or not os.path.isdir(src): return L
    outn = os.path.normcase(os.path.abspath(c['out'])) if c['out'] else '\0'
    for r, ds, fs in os.walk(src):
        ds[:] = [d for d in ds if os.path.normcase(os.path.abspath(os.path.join(r, d))) != outn and not d.startswith(('_', '.')) and d.lower() not in TKD]
        for f in fs:
            if os.path.splitext(f)[1].lower() in VID and not f.endswith('_跳舞精華.mp4'): L.append(os.path.join(r, f))
    L.sort()
    return L


def _res_path(E, p): k = _key(p); return jdir(E) / f'{k}.json' if k else None


def _out_path(E, p):
    c = _cfg(E); src = c['src']; rel = os.path.relpath(os.path.dirname(p), src) if src else ''
    return os.path.join(c['out'], rel if rel != '.' else '', os.path.splitext(os.path.basename(p))[0] + '_跳舞精華.mp4')


def start(E):
    if TK: return {'ok': False, 'message': TKM}                                   # V0.9.22
    c = _cfg(E); J = S['job']
    if not exe(E): return install(E, True)
    if not ensure_ff(E): return {'ok': False, 'message': f"這台沒有 FFmpeg（自動下載沒成功）：{S['inst'].get('msg', '')}"[:220]}
    if not c['src'] or not os.path.isdir(c['src']): return {'ok': False, 'message': '先選「影片在哪」'}
    if not c['out']: return {'ok': False, 'message': '先選「精華放哪」'}
    with S['lock']:
        if J['run']: return {'ok': False, 'message': '已經在跑'}
        if time.time() - J.get('stop_t', 0) < 20: return {'ok': False, 'message': '舊的那條剛停，等一下再開'}
        J.update(run=True, stop=False, msg='開始…', cur='', pct=0, done=0, total=0, paused=False)
    threading.Thread(target=_job_bg, args=(E,), daemon=True).start()
    return {'ok': True}


def stop(E): S['job']['stop'] = True; return {'ok': True}


def _ctl(path, o):
    try: tp = Path(str(path) + '.w'); tp.write_text(json.dumps(o), encoding='utf-8'); os.replace(tp, path)
    except Exception: pass


def helpers_busy():
    now = time.time(); return any(now - v.get('seen', 0) < 600 for v in HL.values())


def px_brief():
    """給幫手小視窗看的 3060 轉檔進度（不含檔名）."""
    J_ = list(PXJ.values())
    return {'on': bool(J_), 'n': len(J_), 'pct': round(sum(x.get('pct', 0) for x in J_) / len(J_), 1) if J_ else 0, 'ready': sum(1 for p in PX if (Q.get(p) or {}).get('who') == RSV), 'done': PXS.get('done', 0), 'msg': PXS.get('msg', '')}


TLS = S.setdefault('tls', {'t': 0, 'v': None})
TL_SHARE = r'C:\ProgramData\TikLive\gpu_share.json'


def tl_share():
    """V0.7.92 對接 TikLive「3060 顯示卡讓路」：TikLive 幫手每分鐘寫 gpu_share.json；busy 而且 180 秒內有更新 → 回傳 TikLive 要用的 %（SortCut 退到剩下的）."""
    now = time.time()
    if now - TLS['t'] < 15: return TLS['v']
    if _freed(): return None                                                     # V0.9.21 🚦 按了「繼續」：不聽別的軟體叫停
    TLS['t'] = now; v = None
    try:
        if os.path.isfile(TL_SHARE):
            j = json.loads(open(TL_SHARE, encoding='utf-8-sig').read())
            t = float(j.get('t') or 0)
            if t > 1e12: t /= 1000
            if j.get('busy') and now - t <= 180: v = {'cap': max(0, min(100, int(j.get('cap') or 80))), 'kinds': list(j.get('kinds') or [])[:6]}
    except Exception: v = None
    TLS['v'] = v; return v


# ---------------------------------------------------------------- V0.7.93 跟 TikLive 共用效能上限（規格寫在試算表「對接 TikLive×SortCut」六）
SBS = S.setdefault('sb', {'run': False, 't': 0, 'total': None, 'tl': None, 'rt': 0})


def sb_dir():
    return Path(r'C:\ProgramData\SharedBudget') if os.name == 'nt' else Path(os.environ.get('SB_DIR', '/tmp/SharedBudget'))


def _sb_put(name, D):
    try:
        d = sb_dir(); d.mkdir(parents=True, exist_ok=True); tmp = d / (name + '.tmp')
        tmp.write_text(json.dumps(D, ensure_ascii=False), encoding='utf-8'); os.replace(tmp, d / name)
    except Exception: pass


def _sb_get(name):
    try: return json.loads((sb_dir() / name).read_text(encoding='utf-8-sig'))
    except Exception: return None


def sb_write(total):
    t = int(time.time()); SBS['total'] = int(total); SBS['t'] = t
    _sb_put('budget.json', {'v': 1, 'total': int(total), 't': t, 'by': 'SortCut'})


def _sb_want():
    k = []
    if S['job'].get('run'): k.append('ai')
    if PXJ: k.append('480p')
    if HS.get('run') and (HS.get('sc') or {}).get('on'): k.append('ai')
    return sorted(set(k))


def sb_share(E):
    """這台 SortCut 可以用幾 %：總上限 ÷ 正在忙的程式數（TikLive 60 秒內回報 want 才算）."""
    tot = int(_cfg(E).get('cap') or 90); tl = SBS.get('tl'); C = _sched()
    if C is not None and C.resp() is not None: return 100                       # V0.9.15 中央在管：份量只聽它的
    if _freed() or C is not None and C.peer('TikLive'): return tot                          # V0.9.10 兩邊都接上調度中心：由中央分，不再一人一半
    if tl and tl.get('want') and time.time() - float(tl.get('t') or 0) <= 60: return max(10, tot // 2)
    return tot


def _sb_bg(E):
    try:
        while S.get('gen') is GEN:
            B = _sb_get('budget.json')                                          # 每 5 秒：TikLive 那邊拉過拉桿 → 跟上
            if B and isinstance(B.get('total'), (int, float)) and float(B.get('t') or 0) > SBS.get('t', 0):
                SBS['t'] = float(B['t']); SBS['total'] = int(max(10, min(100, B['total'])))
                c = _cfg(E)
                if int(c.get('cap') or 0) != SBS['total']: c['cap'] = SBS['total']; E.cfg.set('dance', c)
            elif B is None and SBS.get('total') is None: sb_write(int(_cfg(E).get('cap') or 90))   # 還沒有這個檔：用現在的值開一個
            SBS['tl'] = _sb_get('tiklive.json')
            if time.time() - SBS['rt'] >= 10:                                    # 每 10 秒：回報自己
                SBS['rt'] = time.time(); k = _sb_want()
                _sb_put('sortcut.json', {'v': 1, 't': int(time.time()), 'want': bool(k), 'kinds': k, 'use': sb_share(E) if k else 0})
            time.sleep(5)
    finally:
        SBS['run'] = False


def sb_start(E):
    if not SBS['run']: SBS['run'] = True; threading.Thread(target=_sb_bg, args=(E,), daemon=True).start()


def sb_view(E):
    tl = SBS.get('tl') or {}; on = bool(tl.get('want')) and time.time() - float(tl.get('t') or 0) <= 60
    return {'total': int(_cfg(E).get('cap') or 90), 'tl_on': on, 'tl_seen': bool(tl) and time.time() - float(tl.get('t') or 0) <= 60, 'tl_kinds': tl.get('kinds') or [], 'share': sb_share(E)}


# ---------------------------------------------------------------- V0.8.01 同一台電腦：🧠 AI 大腦（建索引／找臉）跟 💃 跳舞精華輪流用顯示卡（使用者要的：一邊一件）
TURN = S.setdefault('turn', {'who': 'dance', 'until': 0, 'wait': False})


class GiveUp(BaseException):
    """V0.9.10 🚦 有人要整張顯示卡：這支先放回去排隊（不是出錯）。不是 Exception，中間的「出錯就換別種做法」不會攔到它."""


def _sched():
    """V0.9.10 🚦 效能調度中心（1060）：沒設定、連不到、關著時 resp() 是 None＝照原本的方式."""
    try: import vs_sched; return vs_sched
    except Exception: return None


def _sc_gate(J=None, aid='dance'):
    """開始看下一支之前：中央說先停 → 等（每秒問一次；中央不見了 20 秒內自動放行）."""
    C = _sched()
    while C is not None:
        w = C.ask(aid)
        if not w or (J.get('stop') if J is not None else HS.get('stop')) or S.get('gen') is not GEN: return
        if J is not None: J['msg'] = w
        else: HS['msg'] = w
        time.sleep(1)


def _freed():
    """V0.9.21 🚦 使用者在效能調度按了「繼續」（1060 除外）."""
    C = _sched()
    try: return bool(C is not None and C.free_any())
    except Exception: return False


def _stopped(*ids):
    """V0.9.21 🚦 這幾個有沒有被按「先停」：停著的不可以佔著「一次一個」的位子."""
    C = _sched()
    try: return C is not None and any(C._held(i) for i in ids)
    except Exception: return False


def _ramp(J, aid, stop):
    """V0.9.21 剛放行：第一支馬上開始，後面的隔 15 秒加一支."""
    C = _sched()
    while C is not None and int(J.get('_i') or 0) >= C.slow_n(aid, 99) and not stop() and S.get('gen') is GEN: J['msg'] = '🚦 剛放行，慢慢加'; time.sleep(1)


def _brain():
    """V0.8.98 AI 大腦 1.0 拿掉了：只看 2.0."""
    return _brain2()


def _brain2():
    """V0.8.75 🧠 AI 大腦 2.0 在做（照片／影片；只是在看有哪些檔案不算，沒用顯示卡）."""
    G2 = getattr(sys, '_vs_b2G', None)
    if not G2: return None
    try:
        lb = G2['ev'].get('lab') or {}; w_ = G2.get('w')
        if lb.get('run') and w_ is not None and w_.alive(): return {'k': 'b2', 'done': int(lb.get('k') or 0), 'total': int(lb.get('n') or 0), 'msg': '🧪 AI 大腦分析：' + str(lb.get('msg') or ''), 'hold': '', 'rate': 0}   # V0.8.99
        j = G2['ev'].get('job') or {}
        if not j.get('run') or j.get('phase') not in ('photos', 'videos') or j.get('state') == 'retry': return None   # V0.8.96 出錯在等重試＝沒在用顯示卡：不要讓跳舞白白停著
        d = int(j.get('done') or 0); l_ = int(j.get('left') or 0)
        return {'k': 'b2', 'done': d, 'total': d + l_, 'msg': j.get('msg', ''), 'hold': G2.get('paused') or G2.get('yld') or '', 'rate': j.get('per_hour', 0)}
    except Exception: return None


GWK = ('dance', 'brain', 'smooth', 'px')
GWN = {'dance': '💃 跳舞精華', 'brain': '🧠 AI 大腦', 'smooth': '🎞 轉順滑版', 'px': '🔵 轉 480p'}
GWD = {'dance': 5, 'brain': 3, 'smooth': 1, 'px': 1}


def gw(E):
    """V0.8.63 顯示卡分數（使用者定）：正在用顯示卡的幾件事各給 0～10 分；分數最高的全速，其他照分數比例放慢；
    0＝先停（到設定的時間後自己變回 1 分）。使用者設過分數之後就照分數，不再用「跳舞／AI 大腦一邊一件輪流」."""
    c = _cfg(E); W = dict(GWD); W.update({k: int(v) for k, v in (c.get('gw') or {}).items() if k in GWD}); Z = dict(c.get('gz') or {}); ch = False
    for k, u in list(Z.items()):
        if time.time() < float(u): W[k] = 0
        else:
            Z.pop(k); ch = True
            if W.get(k, 0) <= 0: W[k] = 1; G_ = dict(c.get('gw') or {}); G_[k] = 1; c['gw'] = G_
    if ch: c['gz'] = Z; E.cfg.set('dance', c)
    S['gwon'] = False; S['gwc'] = (time.time(), W, Z)                          # V0.8.65 使用者決定拿掉顯示卡分數：一律不用（照舊輪流）
    return W


def gw_active():
    A = set()
    if S['job'].get('run') or HS.get('scs'): A.add('dance')
    if _brain(): A.add('brain')
    if SMQ.get('run'): A.add('smooth')
    if PXJ: A.add('px')
    return A


def gw_ratio(E, k):
    return 1.0                                                                  # V0.8.65 分數功能拿掉
    c_ = S.get('gwc')
    W = c_[1] if c_ and time.time() - c_[0] < 3 else gw(E)
    if W.get(k, 1) <= 0: return 0.0
    if not S.get('gwon'): return 1.0                                            # 還沒設過分數：照舊（輪流）
    m = max([W.get(x, 1) for x in gw_active() | {k}] or [1])
    return W.get(k, 1) / m if m > 0 else 1.0


def gw_set(E, k, v, hours=None):
    c = _cfg(E); G_ = dict(c.get('gw') or GWD); Z = dict(c.get('gz') or {})
    v = max(0, min(10, int(v))); G_[k] = v
    if v == 0: Z[k] = time.time() + max(0.25, min(72, float(hours or 1))) * 3600
    else: Z.pop(k, None)
    c['gw'] = G_; c['gz'] = Z; E.cfg.set('dance', c); gw(E)
    return {'ok': True, 'message': f"{GWN.get(k, k)}：{v} 分" + (f"（先停 {hours} 小時，之後自己變回 1 分）" if v == 0 else '')}


def turn_wait_dance(J=None, gate=True):
    """跳舞精華要開始看下一支之前：AI 大腦也在忙、而且輪到它 → 等它那一段做完."""
    C = _sched()
    if gate: _sc_gate(J)
    while not S.get('gwon') and TURN['who'] == 'ai' and _brain() and time.time() < TURN['until'] and not _stopped('ai_brain'):
        if C is not None and C.resp() is not None and not brain_prio(): break       # V0.9.10 🚦 中央在管：兩邊各照份量一起跑，不用輪流
        TURN['wait'] = True
        if J is not None:
            try: J['msg'] = '⏳ 輪到 🧠 AI 大腦用顯示卡，等一下就換回來'
            except Exception: pass
        if J is not None and (J.get('stop') if isinstance(J, dict) else False): break
        time.sleep(3)
    TURN['wait'] = False; TURN['who'] = 'dance'


def brain_prio():
    """V0.8.49 使用者按「🧠 插隊」：時間內 AI 大腦優先（跳舞暫停、不輪流）；AI 大腦沒事做就自己結束."""
    if not TURN.get('prio'): return False
    C = _sched()
    if C is not None and C.resp() is not None: TURN['prio'] = False; return False      # V0.9.15 先後只聽效能調度的
    if time.time() >= TURN.get('until', 0) or (time.time() - TURN.get('p0', 0) > 120 and not _brain()): TURN['prio'] = False; return False
    return True


def brain_first(minutes=30):
    TURN.update(who='ai', until=time.time() + max(5, min(240, int(minutes))) * 60, prio=True, p0=time.time())
    return {'ok': True, 'message': f'🧠 AI 大腦插隊 {int(minutes)} 分鐘：跳舞先暫停，AI 大腦做完（或時間到）自己換回來'}


def turn_after_dance(sec):
    """跳舞精華做完一支：AI 大腦也在忙 → 換它用一樣長的時間（1～15 分鐘）."""
    if _brain(): TURN['who'] = 'ai'; TURN['until'] = time.time() + max(60, min(600, (sec or 60) / max(1, lpar_n())))   # V0.8.52 同時看好幾支：每支換一次，各給 1／幾 的時間


def brain_should_pause():
    """給 vs_ai 讓路用：跳舞精華正在看、而且輪到跳舞 → 回傳原因（AI 大腦先停在這張）."""
    busy = S['job'].get('run') or bool(HS.get('scs')); C = _sched(); U = _dual()
    if U and busy and not any(_same_card(w.get('_gid')) for w in list((S.get('jw') or {}).values()) if isinstance(w, dict) and w.get('cur') and w.get('_gid')): return ''   # V0.9.12 不同張卡：不用輪流
    if C is not None and C.resp() is not None: return ''                        # V0.9.10 🚦 中央在管：照份量一起跑
    if not busy or S.get('gwon') or _stopped('dance'): return ''                                     # V0.8.63 設過分數＝照分數（vs_ai 那邊看 gw_ratio）
    if brain_prio() or (TURN['who'] == 'ai' and time.time() < TURN['until']): return ''
    if TURN['who'] == 'ai': TURN['who'] = 'dance'
    return '輪到 💃 跳舞精華用顯示卡（一邊一件）'


def gpu_work(E):
    """V0.8.01 後台懸浮窗：顯示卡／CPU 現在各在做什麼、佔多少、排隊還剩幾件."""
    X = SY.get('now') or sys_now(E) or {}; W = []; J = S['job']
    if J.get('run'):
        left = sum(1 for p in _list_cached(E) if not _has_res(E, p)) if _cfg(E).get('src') else 0
        W.append({'c': 'dance', 'k': '💃 跳舞精華 AI', 'on': 'GPU', 'pct': round(J.get('pct') or 0), 'left': left, 'share': ai_cap(E), 'state': '⏳ 等 AI 大腦' if TURN.get('wait') else ('⏸ 喘口氣' if J.get('paused') else '算中')})
    if HS.get('run'):
        W.append({'c': 'helper', 'k': '🤝 幫主電腦算跳舞', 'on': 'GPU', 'pct': (HS.get('sc') or {}).get('pct', 0), 'n': (HS.get('sc') or {}).get('n', 0), 'left': HS.get('wait', 0), 'share': ai_cap(E), 'state': '算中' if (HS.get('sc') or {}).get('on') else '等影片'})
    try:                                                                         # V0.8.91 記憶體：主程式＋AI 工人（10 分鐘查一次）；也寫清掉幾個留在背景的
        G2 = getattr(sys, '_vs_b2G', None) or {}; m_ = G2.get('mem')
        if m_ and (m_.get('main_mb') or m_.get('ai_mb')):
            W.append({'c': '', 'k': '🧮 記憶體', 'on': 'RAM', 'state': f"主程式 {m_['main_mb'] / 1024:.1f} GB・AI 工人 {m_['ai_n']} 個 {m_['ai_mb'] / 1024:.1f} GB" + (f"・已清掉背景多餘的 {G2.get('reaped')} 個" if G2.get('reaped') else '')})
    except Exception: pass
    try:                                                                         # V0.8.85 幫手（4080）有在幫忙：寫它現在幾倍（只寫效率，不列 CPU／GPU）
        for k_, v_ in sorted(HL.items()):
            if time.time() - v_.get('seen', 0) >= 90: continue
            sp_ = v_.get('spd') or {}; x_ = sp_.get('x'); wn = sp_.get('win')
            W.append({'c': '', 'k': f'🤝 {lab(k_)} 幫忙算跳舞', 'on': '那台的顯示卡', 'state': (f'⚡ 整台 {x_}× 倍速' + (f"（最近 {'1 小時' if wn == 60 else str(wn) + ' 分鐘'}）" if wn else '')) if x_ else '算中（倍速還沒量出來）'})
    except Exception: pass
    if PXJ or PX: W.append({'c': 'px', 'k': '🔵 轉 480p 給幫手', 'on': 'GPU 編碼／解碼', 'pct': round(sum(x.get('pct', 0) for x in PXJ.values()) / len(PXJ)) if PXJ else 0, 'n': len(PXJ), 'left': len(PX), 'state': f'同時 {len(PXJ)} 支' if PXJ else '轉夠了，等幫手拿'})
    B = _brain()
    if SMQ.get('run'): W.append({'c': 'smooth', 'k': '🎞 精華轉順滑版', 'on': 'GPU 編碼', 'pct': round(SMQ.get('done', 0) * 100 / max(1, SMQ.get('done', 0) + SMQ.get('left', 0))), 'left': SMQ.get('left', 0),   # V0.8.62
                                 'state': f"轉好 {SMQ.get('done', 0)} 支" + (f"・跳過 {SMQ['err']} 支" if SMQ.get('err') else '') + (f"・現在：{SMQ.get('cur')}" if SMQ.get('cur') else '')})
    B2 = _brain2()
    if B2: W.append({'c': 'brain2', 'k': '🧠 AI 大腦 2.0', 'on': 'GPU', 'pct': round(B2['done'] * 100 / B2['total']) if B2['total'] else 0, 'left': max(0, B2['total'] - B2['done']), 'state': ('⏸ ' + B2['hold']) if B2.get('hold') else ((B2.get('msg') or '')[:60] or '算中')})
    try:
        if getattr(E, 'cv_active', None): W.append({'c': 'conv', 'k': '🎞 SortCut 轉檔', 'on': 'GPU 編碼', 'n': len(E.cv_active), 'state': '轉檔中'})
        if getattr(E, 'th_active', None): W.append({'c': 'thumb', 'k': '🖼 SortCut 預覽圖', 'on': 'CPU＋解碼', 'n': len(E.th_active), 'state': '做預覽圖'})
    except Exception: pass
    tl = SBS.get('tl') or {}
    if tl.get('want') and time.time() - float(tl.get('t') or 0) <= 60: W.append({'k': '🟣 TikLive', 'on': 'GPU／CPU', 'state': '、'.join(tl.get('kinds') or []) or '忙', 'share': tl.get('use')})
    W_ = gw(E); Z_ = (S.get('gwc') or (0, {}, {}))[2]; AC_ = gw_active()
    for w in W:
        k = w.get('c')
        pass                                                                    # V0.8.65 分數拿掉：不送分數給畫面
    try:                                                                         # V0.9.12 兩張卡：每一行寫在哪張
        import vs_gpus
        for w in W:
            g_ = vs_gpus.where({'helper': 'dance', 'brain2': 'b2'}.get(w.get('c'), w.get('c')))
            if g_: w['g'] = '＋'.join(g_)
    except Exception: pass
    both = bool(_brain()) and (J.get('run') or HS.get('run'))
    if brain_prio(): tn = f"🧠 AI 大腦分析中（再 {max(0, round((TURN['until'] - time.time()) / 60))} 分鐘，跳舞先暫停）"
    else: tn = ('輪流：現在輪到 ' + (f"🧠 AI 大腦（再 {max(0, round((TURN['until'] - time.time()) / 60))} 分鐘換回跳舞）" if TURN['who'] == 'ai' and time.time() < TURN['until'] else '💃 跳舞精華（這支看完換 AI 大腦）')) if both else \
         ('顯示卡：只有 💃 跳舞精華在用（AI 大腦沒有要建的）' if J.get('run') or HS.get('run') else '')
    return {'sys': X, 'work': W, 'turn': tn, 'total': int(_cfg(E).get('cap') or 90)}


# ---------------------------------------------------------------- V0.8.05 照時段記速度（每 3 小時一格）：白天效能模式／晚上安靜模式各算多快 → 推算還要幾天
SLOTS = [(0, 3), (3, 6), (6, 9), (9, 12), (12, 15), (15, 18), (18, 21), (21, 24)]
_LB = S.setdefault('lb', {'t': 0, 'v': None})


def left_brief(E):
    """主電腦：還剩幾支、多大（60 秒算一次）."""
    if time.time() - _LB['t'] < 60: return _LB['v']
    try:
        L = [p for p in _list_cached(E) if not _has_res(E, p)] if _cfg(E).get('src') else []
        Z = {}
        for p in L:
            try: Z[p] = os.path.getsize(p)
            except OSError: pass
        v = {'n': len(L), 'z': sum(Z.values())}; _LB['L'] = Z                     # V0.8.95 儀表板要用：還沒看完的每一支多大
    except Exception: v = None
    _LB.update(t=time.time(), v=v); return v


def slot_add(E, dur, wall):
    """算完一支：記（時間、影片幾秒、花幾秒）；留 14 天."""
    try:
        L = list(E.cfg.get('dance_slot') or []); now = time.time()
        L.append([int(now), round(float(dur or 0), 1), round(float(wall or 0), 1)])
        L = [x for x in L if now - x[0] < 14 * 86400][-20000:]; E.cfg.set('dance_slot', L)
    except Exception: pass


def slot_view(E):
    """每 3 小時一格：算完幾支／每小時、影片幾小時／每小時（同時算幾支都算進去）；最近 7 天，越新越重."""
    L = E.cfg.get('dance_slot') or []; now = time.time(); out = []
    for a, b in SLOTS:
        X = [x for x in L if now - x[0] < 7 * 86400 and a <= time.localtime(x[0]).tm_hour < b]
        hrs = {time.strftime('%Y%m%d%H', time.localtime(x[0])) for x in X}
        if len(X) < 3 or not hrs: out.append({'s': f'{a:02d}–{b:02d}', 'n': len(X)}); continue
        w = {h: 0.5 ** ((now - time.mktime(time.strptime(h, '%Y%m%d%H'))) / (2 * 86400)) for h in hrs}   # 半衰期 2 天：最近的比較算數
        cnt = {}; vs = {}
        for x in X:
            h = time.strftime('%Y%m%d%H', time.localtime(x[0])); cnt[h] = cnt.get(h, 0) + 1; vs[h] = vs.get(h, 0) + x[1]
        H = sorted(hrs, key=lambda h: cnt[h])
        if len(H) >= 5: H = H[1:-1]                                              # 去掉最多、最少的那一小時（剛開始、卡住、換模式那種）
        W = sum(w[h] for h in H) or 1
        out.append({'s': f'{a:02d}–{b:02d}', 'n': len(X), 'h': len(hrs), 'fph': round(sum(cnt[h] * w[h] for h in H) / W, 1), 'vhph': round(sum(vs[h] * w[h] for h in H) / W / 3600, 2)})
    return out


def eta_days(E, left):
    """照每個時段的速度一小時一小時往後推，算到剩下的做完（沒資料的時段用全部的平均）."""
    V = slot_view(E); ok = [x['fph'] for x in V if x.get('fph')]
    if not ok or not left: return None
    avg = sum(ok) / len(ok); t = time.time(); n = float(left); L = E.cfg.get('dance_slot') or []
    if L and t - min(x[0] for x in L) > 2 * 86400: avg = 0                                         # 記滿 2 天了：沒資料的時段＝這台那時沒開，不算
    for k in range(24 * 120):
        hr = time.localtime(t + k * 3600).tm_hour; v = next((x.get('fph') for x in V if int(x['s'][:2]) <= hr < int(x['s'][3:])), None) or avg
        n -= v
        if n <= 0: return round((k + 1) / 24, 1)
    if not avg and not any(ok): return None
    return None


def ai_cap(E):
    """V0.7.74 本機 AI 用的 %＝總效能 −（有幫手在時）轉 480p 用的 %；最少 10%."""
    C = _sched(); sh = C.share('dance') if C is not None else None
    if sh is not None: return max(1, min(100, int(sh)))                          # V0.9.15 🚦 只看中央給的份量；轉 480p 不算在顯示卡運算裡
    c = _cfg(E); tot = max(10, min(100, sb_share(E))); px = int(c.get('pxcap') or 0)   # V0.7.93 總上限跟 TikLive 公平分
    tl = SBS.get('tl')
    if not (tl and time.time() - float(tl.get('t') or 0) <= 60):              # TikLive 還沒做新的回報檔：照舊的 gpu_share.json 退
        T = tl_share()
        if T: tot = min(tot, max(10, 100 - T['cap']))
    if px > 0 and c.get('helpers', True) and helpers_busy() and PXJ: tot -= min(px, max(0, tot - 10))   # V0.7.76 正在轉才分給轉檔；轉夠了 AI 全速
    return max(10, tot)


def gd_status(E, ver=''):
    """V0.7.92 唯讀狀態（GridDeck／TikLive 九宮格用）：在做什麼、佇列、進度、倍速、從哪來／送去哪、CPU／RAM／GPU。不含檔名、路徑、密碼."""
    me = lab(''); J = S['job']; h = _hcfg(E); X = SY.get('now') or sys_now(E) or {}; jobs = []
    try: todo = sum(1 for p in _list_cached(E) if not _has_res(E, p)) if _cfg(E).get('src') else 0
    except Exception: todo = 0
    if J.get('run'): jobs.append({'app': 'SortCut', 'what': 'AI 看跳舞', 'left': todo, 'pct': round(J.get('pct') or 0), 'x': (spd_view() or {}).get('x'), 'from': me, 'to': me})
    if PXJ or PX: jobs.append({'app': 'SortCut', 'what': '轉 480p 給幫手', 'left': len(PX), 'n': len(PXJ), 'pct': round(sum(x.get('pct', 0) for x in PXJ.values()) / len(PXJ)) if PXJ else 0,
                               'from': me, 'to': ','.join(sorted({lab(k) for k, v in HL.items() if time.time() - v.get('seen', 0) < 600})) or '幫手'})
    if h['on'] and HS.get('run'):
        mk = lab(urllib.parse.urlparse(h.get('master') or '').hostname or '') if h.get('master') else '主電腦'
        jobs.append({'app': 'SortCut', 'what': '幫忙 AI 看跳舞', 'left': HS.get('wait', 0), 'pct': round((HS.get('sc') or {}).get('pct') or 0), 'x': (spd_view() or {}).get('x'), 'from': mk, 'to': mk})
    busy = bool(J.get('run') or PXJ or (h['on'] and (HS.get('sc') or {}).get('on')))
    err = (J.get('msg') or '') if '錯' in (J.get('msg') or '') else ''
    T = tl_share()
    return {'ok': True, 'name': 'SortCut', 'ver': ver, 'pc': me, 'state': 'error' if err else ('busy' if busy else 'ok'),
            'msg': err or ('；'.join(f"{j['what']}（剩 {j['left']}）" for j in jobs) if jobs else '閒著'), 'jobs': jobs,
            'queue': {'todo': todo, 'ready480': len(PX), 'converting': len(PXJ), 'helper_wait': HS.get('wait', 0) if h['on'] else 0},
            'per_hour': per_hour(), 'cap': _cfg(E).get('cap'), 'ai_cap': ai_cap(E), 'yield_to_tiklive': T, 'shared': sb_view(E),
            'sys': {k: X.get(k) for k in ('cpu', 'ram', 'gpu', 'enc', 'dec', 'vram', 'gt', 'ct', 'rx', 'tx')},
            'helpers': [{'pc': lab(k), 'on': time.time() - v.get('seen', 0) < 90, 'pct': v.get('pct', 0), 'x': (v.get('spd') or {}).get('x'), 'sys': v.get('sys')} for k, v in sorted(HL.items())],
            't': int(time.time())}


def _amax(E):
    """V0.8.45 細看（每秒 4 張看姿勢）最多幾分鐘：跟 TikLive 一樣預設 60（以前 600＝整場站著就整場細看，慢好幾倍）；幫手照主電腦的設定."""
    v = HS.get('amax') if _hcfg(E).get('on') else None
    return max(10, min(600, int(v or _cfg(E).get('amax') or 60)))


def _dual():
    """V0.9.12 🎮 兩張卡：沒開、或只有一張卡時回 None."""
    try:
        import vs_dual as U; return U if U.active() else None
    except Exception: return None


def _ffenv(kind):
    """FFmpeg 用哪張卡：({'env':…}, 卡的代號)；一張卡時是 ({}, '')＝跟以前一樣."""
    U = _dual(); g = U.pick(U.S['E'], kind) if U else ''
    return ({'env': U.env(g)}, g) if g else ({}, '')


def _gon(kind, g):
    if not g: return 0
    import vs_gpus; return vs_gpus.begin(kind, g)


def _goff(tok):
    if tok: import vs_gpus; vs_gpus.end(tok)


def _slowx():
    """V0.9.04 這邊的 FFmpeg 正被壓速度（主程式優先、讓路、控溫）→ 解影片本來就慢，等久一點再說卡住（最多 10 倍）."""
    try:
        import vs_brain2; c = vs_brain2.ff_cap(); return min(10.0, 100.0 / max(10.0, c)) if c is not None and c < 100 else 1.0
    except Exception: return 1.0


def _who(kind, pid):
    """V0.8.97 📟 誰在用 CPU／GPU：記下這個外面的程式是哪一件事開的（那一頁照這個分組量）."""
    try:
        import vs_who; vs_who.reg(kind, pid)
    except Exception: pass


def _scan1(E, p, J, fast=None):
    """叫 tlm_ai 看一支；效能上限＝跑一段、停一段（例如 50%：跑 6 秒停 6 秒）."""
    d = jdir(E); k = os.urandom(5).hex(); out = d / f'_{k}.json'; ctl = d / f'_{k}.ctl'; prog = d / f'_{k}.prog'
    cmd = [str(exe(E)), 'scan', '--ff', str(E.ff), '--src', p, '--out', str(out), '--ctl', str(ctl), '--prog', str(prog), '--auto-win', '--auto-max', str(_amax(E))]
    kw = {'creationflags': NOWIN | (0x00004000 if os.name == 'nt' else 0)}     # BELOW_NORMAL：比平常用的程式低一點
    gid = J.get('_gid') or ''; U_ = _dual() if gid else None
    if fast: kw['env'] = dict((U_.env(gid) if U_ else None) or os.environ, TLM_AI_HOME=str(exe(E).parent), TLM_AI_ARGS=json.dumps(cmd[1:])); cmd = [str(fast[0]), 'test', str(fast[1])]
    erf = d / f'_{k}.err'; eh = open(erf, 'wb')                                # V0.7.69 錯誤訊息寫檔：以前用管子沒人讀，AI 寫多了就塞住、卡在 90% 一整晚
    pr = subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=eh, **kw); _who('dance', pr.pid); _own(pr); tk_ = _gon('dance', gid if U_ else ''); sec_ = bool(U_ and gid != U_.main_()['id']); hp_ = 0
    t0 = time.time(); per = 12.0; last = (None, time.time()); J['_pz'] = 0; J['_bt'] = 0; C_ = _sched()
    try:
        while pr.poll() is None:
            cap = U_.cap(E, gid) if sec_ else min(ai_cap(E), U_.cap(E, gid)) if U_ and not (C_ is not None and C_.resp() is not None) else ai_cap(E)      # V0.9.12 每張卡各自的上限
            f_ = min(1.0, cap / 100.0) * gw_ratio(E, 'dance')                      # V0.8.63 顯示卡分數：比最高分少的照比例放慢；0 分＝停
            ph = (time.time() - t0) % per; pause = f_ < 0.999 and ph >= per * f_
            bz_ = brain_prio() and (not U_ or _same_card(gid)) or (not S.get('gwon') and (not U_ or _same_card(gid)) and not (C_ is not None and C_.resp() is not None) and TURN['who'] == 'ai' and time.time() < TURN['until'] and bool(_brain()) and not _stopped('ai_brain'))   # V0.8.49 插隊／V0.8.51 輪到 AI 大腦：跳舞這支先停在這裡
            hw_ = U_.hold(E, gid, 'dance') if U_ else ''
            if hw_:                                                              # V0.9.12 這張卡要還人、太熱：停在原地（進度留著）；借來的停超過 10 分鐘才放回去
                hp_ = hp_ or time.time(); J['why'] = hw_
                if not sec_ and time.time() - hp_ > 600 and not J['stop']: pr.kill(); raise GiveUp(hw_)
                bz_ = True
            else: hp_ = 0; J['why'] = ''
            aid_ = 'dance_b' if sec_ else 'dance'; sw_ = C_.ask(aid_) if C_ is not None else ''                        # V0.9.10 🚦 中央說先停
            if sw_:
                pc_ = float(J.get('pct') or 0); lf_ = (time.time() - t0 - J.get('_pz', 0)) * (100 - pc_) / pc_ if pc_ >= 5 else 9e9
                J['why'] = sw_
                if lf_ <= 150 and not C_.S['h0'].get(aid_): C_.finishing(aid_, lf_); sw_ = ''                 # 快看完了：讓它看完（告訴中央還要幾秒）
                elif C_.unload(aid_) and not J['stop']:
                    pr.kill(); raise GiveUp('讓出顯示卡')                          # 要整張卡：AI 關掉（顯示記憶體才放得掉），這支之後重看
                else: bz_ = True
            elif C_ is not None and int(J.get('_i') or 0) >= C_.slow_n(aid_, 99): bz_ = True     # V0.9.21 剛放行：一支一支接回來，不要一次全開
            if bz_: pause = True
            tb_ = time.time()
            if bz_ and J.get('_bt'): J['_pz'] = J.get('_pz', 0) + (tb_ - J['_bt'])   # 停給 AI 大腦的時間（算速度時扣掉）
            J['_bt'] = tb_ if bz_ else 0
            J['paused'] = pause; _ctl(ctl, {'pause': pause, 'cancel': bool(J['stop'])})
            if U_ and U_.S['rest'].get(gid, 0) > time.time() and not J['stop']: pr.kill(); raise GiveUp('這張卡先休息')
            try:
                g = json.loads(prog.read_text(encoding='utf-8')); J['pct'] = float(g.get('pct') or 0); J['msg'] = f"AI {g.get('stage', '')} {round(J['pct'])}%"
            except Exception: pass
            if J['stop']: _ctl(ctl, {'cancel': True})
            if time.time() - t0 - J.get('_pz', 0) - (time.time() - J['_bt'] if J.get('_bt') else 0) > 6 * 3600: pr.kill(); raise RuntimeError('看太久（6 小時）')
            try: sig = (prog.stat().st_mtime, J.get('pct', 0))                # V0.7.73 幫手那邊一開始沒有 pct（以前會出錯「'pct'」）
            except Exception: sig = (None, J.get('pct', 0))
            if sig != last[0] or pause: last = (sig, time.time())                # 喘口氣的時間不算
            elif time.time() - last[1] > 120 * _slowx(): pr.kill(); raise RuntimeError(f"AI 卡住 2 分鐘沒動（停在 {round(J.get('pct', 0))}%），跳過這支")   # V0.7.70 使用者要的：卡 2 分鐘就跳下一支
            time.sleep(1)
        if pr.returncode != 0:
            eh.flush()
            try: er = erf.read_bytes().decode('utf-8', 'replace')[-300:]
            except Exception: er = ''
            raise RuntimeError(f'AI 沒跑完（{pr.returncode}）{er}')
        R_ = json.loads(out.read_text(encoding='utf-8')); R_['_pz'] = round(J.get('_pz', 0) + ((time.time() - J['_bt']) if J.get('_bt') else 0), 1); return R_
    finally:
        _goff(tk_)
        try:
            if pr.poll() is None: pr.kill()
        except Exception: pass
        try: eh.close()
        except Exception: pass
        for f in (out, ctl, prog, erf, Path(str(ctl) + '.w')):
            try: f.unlink()
            except Exception: pass


def _cut(E, p, segs, dst):
    """每段用 stream copy 剪下來（不重新壓，很快、畫質不變），再接成一支."""
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    tmp = Path(dst + '.parts'); shutil.rmtree(tmp, ignore_errors=True); tmp.mkdir(parents=True)
    try:
        L = []
        for i, (a, b, _s) in enumerate(segs):
            f = tmp / f'{i:03d}.mp4'
            r = vs_gentle.run([E.ff, '-hide_banner', '-loglevel', 'error', '-y', '-ss', f'{a:.2f}', '-i', p, '-t', f'{b - a:.2f}', '-map', '0:v:0', '-map', '0:a?', '-c', 'copy',
                                '-avoid_negative_ts', 'make_zero', str(f)], 1800, (p, dst))      # V0.9.21 🐢 直接剪：限速，不衝硬碟
            if r.returncode == 0 and f.exists() and f.stat().st_size > 0: L.append(f)
        if not L: raise RuntimeError('剪不出來')
        lst = tmp / 'list.txt'; lst.write_text(''.join(f"file '{x.as_posix()}'\n" for x in L), encoding='utf-8')
        part = dst + '.part.mp4'
        r = vs_gentle.run([E.ff, '-hide_banner', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(lst), '-c', 'copy', '-movflags', '+faststart', part], 3600, (dst,))
        if r.returncode != 0 or not os.path.exists(part): raise RuntimeError('接不起來：' + (r.stderr or b'').decode('utf-8', 'replace')[-200:])
        os.replace(part, dst)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


# ---------------------------------------------------------------- V0.7.48 排隊：本機和幫手電腦一起從同一條隊伍拿（有空就拿下一支，快的自然拿得多）
LEASE = 15 * 60
Q = S.setdefault('q', {})                                                       # {影片路徑: {'who': 誰, 't': 上次有消息的時間}}
HL = S.setdefault('helpers', {})                                                # {幫手名字: {'seen', 'cur', 'pct', 'done', 'cap', 'dev', 'ver', 'msg'}}
FIN = S.setdefault('fin', threading.Lock())


SPD = S.setdefault('spd', [])                                                 # V0.7.61 這台最近 10 支的速度：[(影片秒數, 檔案大小, 花了幾秒)]


def spd_add(dur, z, wall):
    if wall > 0.5 and float(dur or 0) > 0: SPD.append((float(dur or 0), float(z or 0), float(wall), time.time())); del SPD[:-300]                     # V0.8.81 留多一點：要能算最近 1 小時


def _union(iv):
    """V0.8.53 一堆 [開始, 結束] 合起來實際佔了幾秒（同時看好幾支時重疊的只算一次）."""
    tot = 0.0; cur = None
    for a, b in sorted(iv):
        if cur and a <= cur[1]: cur[1] = max(cur[1], b)
        else:
            if cur: tot += cur[1] - cur[0]
            cur = [a, b]
    return tot + (cur[1] - cur[0] if cur else 0)


def spd_view():
    """回 {'x': 每秒處理幾秒影片（倍速）, 'mb': 每秒幾 MB, 'n': 幾支算的}；還沒有資料回 None."""
    L0 = [x for x in SPD if x[0] > 0 and x[2] > 0]                              # V0.7.84 只算有算完的；去掉最快、最慢的（卡住、失敗那種），剩下的才是顯示卡真正的速度
    if not L0: return None
    now = time.time(); win = 0                                                  # V0.8.81 使用者要的：只看最近 30 分鐘（太少就 1 小時；再少才用全部）
    for m in (30, 60):
        L = [x for x in L0 if len(x) > 3 and now - x[3] <= m * 60]
        if len(L) >= 4: win = m; break
    else: L = L0[-40:]
    if len(L) >= 4: L = sorted(L, key=lambda x: x[0] / x[2])[1:-1]
    w = sum(x[2] for x in L); x1 = sum(x[0] for x in L) / w
    T = [x for x in L if len(x) > 3]                                            # V0.8.53 整台的倍速：同時看好幾支時，重疊的時間只算一次（使用者：要看整體的效能，不是一支一支）
    u = _union([(x[3] - x[2], x[3]) for x in T]) if len(T) >= 2 else 0
    if u > 0 and u < w * 0.95:
        xs = sum(x[0] for x in T) / u
        return {'x': round(xs, 2), 'x1': round(x1, 2), 'par': round(w / u, 1), 'mb': round(sum(x[1] for x in T) / u / 1e6, 2), 'n': len(L), 'win': win}
    return {'x': round(x1, 2), 'mb': round(sum(x[1] for x in L) / w / 1e6, 2), 'n': len(L), 'win': win}


def _has_res(E, p):
    rp = _res_path(E, p); return bool(rp and rp.exists())


_ORD = S.setdefault('ord', {'k': None, 'L': None})
RECENT = S.setdefault('recent', [])                                              # 最近發出去的主播（轉好的那批也照這個輪流發）


def _who_key(p):
    w = who_of(os.path.basename(p))[0]
    return w or os.path.basename(p)[:6]


def _interleave(L):
    """V0.8.13 主播輪流：每個主播一支一支輪下去（不要同一個主播連著幾十支）；名字照主播清單的併法."""
    k = (len(L), L[0] if L else '', L[-1] if L else '')
    if _ORD['k'] == k: return _ORD['L']
    try:
        W = {p: _who_key(p) for p in L}; M = who_merge(list(W.values())); G = {}
        for p in L: G.setdefault(M.get(W[p], W[p]), []).append(p)
        import random as _r; R_ = _r.Random(hash(k)); out = []; Q_ = [list(v) for v in G.values()]
        for q in Q_: R_.shuffle(q)                                               # 使用者要的：交錯＋隨機（每輪主播順序也打亂）
        while Q_:
            R_.shuffle(Q_)
            for q in Q_: out.append(q.pop(0))
            Q_ = [q for q in Q_ if q]
    except Exception: out = list(L)
    _ORD.update(k=k, L=out); return out


_SZ = S.setdefault('sz', {'k': None, 'L': None})


def _by_size(L):
    """照檔案大小（小的先；約等於片長短的先）；清單沒變就用上次排好的."""
    k = (len(L), L[0] if L else '', L[-1] if L else '')
    if _SZ['k'] == k: return _SZ['L']
    def z(p):
        try: return os.path.getsize(p)
        except OSError: return 1 << 60
    o = sorted(L, key=z); _SZ.update(k=k, L=o); return o


def claim(E, who):
    """拿下一支還沒看、也沒人在看的."""
    if TK: return None                                                           # V0.9.22 交給 TikLive：這台和幫手都不再接新的
    now = time.time()
    L = _interleave(list_src(E))
    if _cfg(E).get('short1', True): L = _by_size(L)                             # V0.8.42 使用者要的：短的（檔案小的）先做，剩下的支數掉得快
    if _cfg(E).get('srlast', True): L = sorted(L, key=lambda x: 1 if os.path.basename(x).lower().startswith(('screenrecorder', 'screen_recorder', 'screen recorder')) else 0)   # V0.7.91 先看主播的，Screenrecorder 系列放最後（已經轉好排著的照排）
    with S['lock']:
        for p in L:
            q = Q.get(p)
            if q and now - q['t'] < LEASE: continue                                # 有人在看／剛看完正在剪
            if _has_res(E, p): continue
            bn = os.path.basename(p)                                            # V0.7.72 保險：本機或任何幫手正在看的，不要再發給別人（同一支兩邊一起算）
            if (S['job'].get('run') and S['job'].get('cur') == bn and who != '本機') or any(k != who and v.get('cur') == bn and now - v.get('seen', 0) < LEASE for k, v in HL.items()): continue
            Q[p] = {'who': who, 't': now}; RECENT.append(_who_key(p)); del RECENT[:-30]; jr(p, claim=round(now, 1), **({} if who == RSV else {'give': round(now, 1), 'to': who})); return p
    return None


def release(p):
    with S['lock']: Q.pop(p, None)


# ---------------------------------------------------------------- V0.8.22 每支影片的經過（主電腦記）＋ 4080 各模式測試
JR = S.setdefault('jr', {})                                                     # {原檔: {事件: 時間…}}


def jr(p, **kw):
    try:
        d = JR.setdefault(p, {'n': os.path.basename(p)})
        for k, v in kw.items():
            if k.endswith('!') or k not in d: d[k.rstrip('!')] = v
    except Exception: pass


def jdir2(E):
    d = Path(E.data) / 'dance' / '歷程'; d.mkdir(parents=True, exist_ok=True); return d


def jr_write(E, p, R):
    """看完一支 → 把它從頭到尾的經過寫一行（每月一個檔，也給畫面用）."""
    try:
        d = JR.pop(p, None) or {'n': os.path.basename(p)}; now = time.time()
        hw = R.get('_hw') or {}
        o = dict(d, p=p, fin=round(now, 1), by=R.get('_by', ''), dur=R.get('dur'), z=os.path.getsize(p) if os.path.exists(p) else 0,
                 segs=len(R.get('_segs') or []), err=(R.get('_err') or '')[:120], part=R.get('_part'), dl=hw.get('dl'), hq=hw.get('q'), scan=hw.get('scan'),
                 cut=round(now - d['got'], 1) if d.get('got') else None, mode=mode_at(E, now),
                 kfn=len((R.get('kf') or {}).get('t') or []), dns=round(sum(float(w.get('b', 0)) - float(w.get('a', 0)) for w in R.get('dn') or []), 1), ais=R.get('secs'))   # V0.8.41 AI 時間花在哪：粗看幾格、細看幾秒
        with open(jdir2(E) / f"{time.strftime('%Y-%m')}.jsonl", 'a', encoding='utf-8') as f: f.write(json.dumps(o, ensure_ascii=False) + '\n')
        JRL.append(o); del JRL[:-3000]
    except Exception: pass


JRL = S.setdefault('jrl', [])
HSY = S.setdefault('hsy', [])                                                   # 幫手（4080）每分鐘的溫度、使用率


def jr_load(E, days=3):
    if JRL and S.get('jrl_ok'): return JRL
    out = []; t0 = time.time() - days * 86400
    try:
        for f in sorted(jdir2(E).glob('*.jsonl'))[-2:]:
            for ln in f.read_text(encoding='utf-8', errors='replace').splitlines():
                try:
                    o = json.loads(ln)
                    if o.get('fin', 0) >= t0: out.append(o)
                except Exception: pass
        f = jdir2(E) / '幫手狀態.jsonl'
        if f.exists() and not HSY:
            for ln in f.read_text(encoding='utf-8', errors='replace').splitlines()[-20000:]:
                try:
                    o = json.loads(ln)
                    if o.get('t', 0) >= t0: HSY.append(o)
                except Exception: pass
    except Exception: pass
    JRL[:0] = [o for o in out if o not in JRL]; S['jrl_ok'] = True; return JRL


def hsy_add(E, who, X):
    """幫手每次回報（約 15 秒）→ 每 60 秒存一筆溫度／使用率."""
    try:
        if not X: return
        last = next((o for o in reversed(HSY[-20:]) if o.get('w') == who), None)
        if last and time.time() - last['t'] < 60: return
        o = {'t': round(time.time()), 'w': who, **{k: X.get(k) for k in ('cpu', 'ram', 'gpu', 'gt', 'ct', 'enc', 'dec', 'vram') if X.get(k) is not None}}
        HSY.append(o); del HSY[:-20000]
        if frozen(E): return                                                     # V0.9.22 交接以後歷程不再寫
        with open(jdir2(E) / '幫手狀態.jsonl', 'a', encoding='utf-8') as f: f.write(json.dumps(o, ensure_ascii=False) + '\n')
    except Exception: pass


MODES = ['靜音', '效能', '增強（Turbo）', '手動', 'Windows 平衡', '其他']


def mode_log(E): return list(E.cfg.get('dance_modes') or [])


def mark_add(E, txt):
    L = list(E.cfg.get('dance_marks') or []); L.append({'t': round(time.time()), 'x': str(txt)[:160]}); E.cfg.set('dance_marks', L[-300:])


def marks(E, days=7): return [m for m in (E.cfg.get('dance_marks') or []) if m['t'] > time.time() - days * 86400]


def mode_at(E, t):
    m = ''
    for x in mode_log(E):
        if x['t'] <= t: m = x['m']
    return m


def mode_add(E, m, t=None, note='', e=None, pc=None):
    L = mode_log(E); x = {'t': float(t or time.time()), 'm': str(m)[:30], 'note': str(note)[:80]}
    if pc: x['pc'] = str(pc)[:12]                                                # V0.8.46 這段測哪台（3060／4080）
    if e: x['e'] = float(e)                                                     # V0.8.28 可以自己填結束時間
    L.append(x); L.sort(key=lambda x: x['t']); E.cfg.set('dance_modes', L[-200:]); return L


def mode_upd(E, old, m=None, t=None, note=None, e=None, pc=None):
    """V0.8.28 改之前的那一段：模式、開始、結束、備註."""
    L = mode_log(E)
    for x in L:
        if abs(x['t'] - float(old)) <= 0.5:
            if pc: x['pc'] = str(pc)[:12]
            if m: x['m'] = str(m)[:30]
            if t: x['t'] = float(t)
            if note is not None: x['note'] = str(note)[:80]
            if e is not None:
                if e: x['e'] = float(e)
                else: x.pop('e', None)
    L.sort(key=lambda x: x['t']); E.cfg.set('dance_modes', L); return L


def mode_del(E, t):
    L = [x for x in mode_log(E) if abs(x['t'] - float(t)) > 0.5]; E.cfg.set('dance_modes', L); return L


def _avg(L):
    L = [x for x in L if isinstance(x, (int, float))]
    return round(sum(L) / len(L), 1) if L else None


def mode_view(E):
    """每一段模式：做了幾支、每小時幾支、影片時數、傳了多少、下載／AI 平均幾秒、3060 轉了幾支、4080 平均溫度使用率."""
    L = mode_log(E); R = jr_load(E); now = time.time(); out = []; host = os.environ.get('COMPUTERNAME') or '本機'
    for i, x in enumerate(L):
        a = x['t']; nx = next((y for y in L[i + 1:] if (y.get('pc') or '4080') == (x.get('pc') or '4080')), None); b = x.get('e') or (nx['t'] if nx else now); b = min(b, now) if b > a else a + 1; hrs = max(1e-6, (b - a) / 3600)
        pc = x.get('pc') or '4080'; me = pc == lab(host)                        # V0.8.46 測 3060 自己跑：只算這台做完的；每段算到同一台的下一段
        X = [o for o in R if a <= o.get('fin', 0) < b and not o.get('err') and ((not o.get('by') or str(o.get('by')).upper() == host.upper()) if me else (o.get('by') and o.get('by') != host and (pc in ('4080', '幫手') or lab(o['by']) == pc)))]
        P = [o for o in R if a <= (o.get('px1') or 0) < b and not o.get('via')]
        G = [o for o in R if a <= (o.get('give') or 0) < b]
        Y = [o for o in HSY if a <= o['t'] < b and ((lab(o.get('w')) == lab(host)) == me)]
        sd = sum(o.get('dur') or 0 for o in X); ss = sum(o.get('scan') or 0 for o in X)
        out.append({'pc': pc, 't': a, 'e': b, 'fixe': bool(x.get('e')), 'live': not x.get('e') and nx is None, 'm': x['m'], 'note': x.get('note', ''), 'h': round(hrs, 2), 'n': len(X), 'fph': round(len(X) / hrs, 1),
                    'vh': round(sd / 3600, 2), 'vhph': round(sd / 3600 / hrs, 2), 'x': (lambda u_: round(sd / u_, 1) if u_ else (round(sd / ss, 1) if ss else None))(_union([((o.get('got') or o['fin']) - o['scan'], (o.get('got') or o['fin'])) for o in X if o.get('scan')])),   # V0.8.53 整台倍速（同時看好幾支：重疊的時間只算一次）
                    'x1': round(sd / ss, 1) if ss else None,
                    'gb': round(sum(o.get('pz') or o.get('z') or 0 for o in G) / 1e9, 2), 'give': len(G), 'dl': _avg([o.get('dl') for o in X]), 'scan': _avg([o.get('scan') for o in X]),
                    'px': len(P), 'pxs': _avg([(o['px1'] - o['px0']) for o in P if o.get('px0')]),
                    'gpu': _avg([o.get('gpu') for o in Y]), 'gt': _avg([o.get('gt') for o in Y]), 'gtmax': max([o['gt'] for o in Y if o.get('gt') is not None] or [None] if Y else [None]),
                    'cpu': _avg([o.get('cpu') for o in Y]), 'ct': _avg([o.get('ct') for o in Y]), 'ns': len(Y),
                    'dsh': (lambda Z: round(sum(o['dns'] for o in Z) / max(1, sum(o.get('dur') or 0 for o in Z)) * 100) if Z else None)([o for o in X if o.get('dns') is not None])})   # V0.8.41 細看佔全長幾 %
    return {'modes': MODES, 'rows': out, 'marks': marks(E)[-30:][::-1], 'pcs': ['4080', lab(host)] if lab(host) != '4080' else ['4080']}


def _jr_all(E, days):
    """V0.8.43 每小時統計：要幾天就讀幾天（「有紀錄以來」＝全部月份檔）."""
    if days <= 3: return jr_load(E)
    out = []; t0 = time.time() - days * 86400
    try:
        for f in sorted(jdir2(E).glob('20*.jsonl')):
            for ln in f.read_text(encoding='utf-8', errors='replace').splitlines():
                try:
                    o = json.loads(ln)
                    if o.get('fin', 0) >= t0: out.append(o)
                except Exception: pass
    except Exception: pass
    return out


def hours_view(E, days=1):
    """V0.8.43 跟 TikLive「3060 最近 24 小時每小時做了多少」一樣：每小時看了幾 GB（分 3060／4080）、時間花在哪、效能推估（全力一天幾 GB）.
    days：1／3／7／0（0＝有紀錄以來，最多 60 天）."""
    days = int(days or 0); days = 60 if days <= 0 else min(60, days)
    R = _jr_all(E, days); now = time.time(); host = (os.environ.get('COMPUTERNAME') or '本機').upper()
    if days > 1 and R: days = max(1, min(days, int((now - min(o.get('fin') or now for o in R)) // 86400) + 1))   # 有紀錄以來：從第一筆開始
    NH = days * 24; h_end = int(now // 3600) * 3600 + 3600; h0 = h_end - NH * 3600
    def hi(t): return int((t - h0) // 3600) if t and h0 <= t < h_end else None
    V = [{'t': h0 + i * 3600, 'ai': {}, 'px': [0, 0.0, 0.0], 'cut': 0.0, 'aiL': 0.0, 'gpu': {}} for i in range(NH)]
    for o in R:
        z = (o.get('z') or 0) / 1e9; by = lab(o.get('by') or host)
        i = hi(o.get('fin'))
        if i is not None and not o.get('err'):
            a_ = V[i]['ai'].setdefault(by, [0, 0.0, 0.0, 0.0]); a_[0] += 1; a_[1] += z; a_[2] += (o.get('dur') or 0) / 3600; a_[3] += o.get('scan') or 0
            if not o.get('by') or str(o.get('by')).upper() == host: V[i]['aiL'] += o.get('scan') or 0
            if o.get('cut') is not None: V[i]['cut'] += min(3600.0, float(o['cut']))
        if o.get('px0') and o.get('px1') and not o.get('via'):
            j = hi(o['px1'])
            if j is not None: V[j]['px'][0] += 1; V[j]['px'][1] += z; V[j]['px'][2] += min(3600.0, o['px1'] - o['px0'])
    for o in HSY:
        i = hi(o.get('t'))
        if i is not None and o.get('gpu') is not None: V[i]['gpu'].setdefault(lab(o.get('w')), []).append(float(o['gpu']))
    rows = []; T = {'px': [0, 0.0, 0.0], 'cut': 0.0, 'aiL': 0.0, 'ai': {}}
    for x in V:
        p_, c_, a_ = x['px'][2] / 36, x['cut'] / 36, x['aiL'] / 36; t_ = p_ + c_ + a_
        if t_ > 100: p_, c_, a_ = p_ * 100 / t_, c_ * 100 / t_, a_ * 100 / t_
        gp = {k: round(sum(v) / len(v)) for k, v in x['gpu'].items()}
        lt = time.localtime(x['t'])
        rows.append({'h': lt.tm_hour, 'd': f'{lt.tm_mon}/{lt.tm_mday}', 'ai': {k: [v[0], round(v[1], 2), round(v[2], 2)] for k, v in x['ai'].items()}, 'px': [x['px'][0], round(x['px'][1], 2)],
                     'sh': [round(p_), round(c_), round(a_), round(max(0, 100 - p_ - c_ - a_))], 'gpu': gp})
        for k in range(3): T['px'][k] += x['px'][k]
        T['cut'] += x['cut']; T['aiL'] += x['aiL']
        for k, v in x['ai'].items():
            t = T['ai'].setdefault(k, [0, 0.0, 0.0, 0.0, 0.0])
            for m in range(4): t[m] += v[m]
            t[4] += (gp[k] / 100) if k in gp else 1.0                           # 忙了幾小時：有顯示卡用量就用它；沒有＝有做完東西的小時算一整小時
        for k, g in gp.items():
            if k not in x['ai']: T['ai'].setdefault(k, [0, 0.0, 0.0, 0.0, 0.0])[4] += g / 100
    perf = []
    for k, t in sorted(T['ai'].items(), key=lambda kv: -kv[1][1]):
        if t[0] and t[4] > 0.2:
            gph = t[1] / t[4]
            perf.append({'who': k, 'n': t[0], 'gb': round(t[1], 1), 'vh': round(t[2], 1), 'busy': round(t[4], 1), 'gbph': round(gph, 1), 'mpg': round(60 / gph, 1) if gph else None,
                         'day': round(gph * 24), 'dayn': round(t[0] / t[4] * 24), 'mpv': round(t[4] * 60 / t[0], 1), 'x': round(t[2] / t[4], 1) if t[4] else None,
                         'cap': next((v.get('cap') for n_, v in HL.items() if lab(n_) == k), None) if k != lab(host) else _cfg(E).get('cap')})   # V0.8.44 那台的效能上限（AI 跑一段停一段）
    pxr = round(T['px'][2] / 60 / T['px'][1], 1) if T['px'][1] > 0.5 and T['px'][2] > 300 else None
    tot = [round(T['px'][2] / (36 * NH)), round(T['cut'] / (36 * NH)), round(T['aiL'] / (36 * NH))]; tot.append(max(0, 100 - sum(tot)))
    return {'ok': True, 'days': days, 'rows': rows, 'perf': perf, 'px_mpg': pxr, 'px_day': round(24 * 60 / pxr) if pxr else None, 'tot': tot, 'host': lab(host),
            'gb': round(sum(t[1] for t in T['ai'].values()), 1), 'n': sum(t[0] for t in T['ai'].values())}


def journey_view(E, n=60):
    L = jr_load(E)[-n:][::-1]; out = []
    for o in L:
        st = []
        q0 = o.get('claim') or o.get('px0') or o.get('give')
        if o.get('via') == 'lan': st.append(['3060 跳過轉 480p（同一個區網，直接傳原檔）', 0])
        elif o.get('via') == 'orig': st.append(['3060 跳過轉 480p（480p 來不及，直接傳原檔）', 0])
        if o.get('px0') and not o.get('via'): st.append(['3060 轉 480p', round((o.get('px1') or o['px0']) - o['px0'])])
        if o.get('px1') and o.get('give'): st.append(['等幫手來拿', round(o['give'] - o['px1'])])
        if o.get('dl') is not None: st.append([f"傳到 {lab(o.get('by', ''))}", round(o['dl'])])
        if o.get('hq') is not None: st.append([f"{lab(o.get('by', ''))} 排隊", round(o['hq'])])
        if o.get('scan') is not None:
            dd = float(o.get('dur') or 0); ex = f"（粗看 {o['kfn']:,} 格・細看 {round(o['dns'] / 60)} 分鐘＝全長 {round(o['dns'] / dd * 100) if dd else 0}%）" if o.get('kfn') is not None else ''
            st.append([f"{lab(o.get('by', ''))} AI 看{ex}", round(o['scan'])])
        if o.get('cut') is not None: st.append(['剪精華', round(o['cut'])])
        out.append({'via': {'lan': '🌐 區網直接傳原檔', 'orig': '📦 直接傳原檔'}.get(o.get('via'), '🔵 480p' if o.get('px0') else ''), 'n': o.get('n'), 'dir': os.path.basename(os.path.dirname(o.get('p') or '')), 'z': o.get('z'), 'pz': o.get('pz'), 'dur': o.get('dur'), 'by': lab(o.get('by', '')), 'fin': o.get('fin'),
                    'tot': round(o['fin'] - q0) if q0 else None, 'st': st, 'segs': o.get('segs'), 'err': o.get('err'), 'mode': o.get('mode', ''), 'part': o.get('part')})
    return out


def finish(E, p, R, J=None):
    """看完（本機或幫手傳回來的）→ 找段落 → 剪 → 存結果. 一次剪一支（不要好幾個 ffmpeg 一起搶硬碟）."""
    S['finn'] = S.get('finn', 0) + 1
    try: return _finish(E, p, R, J)
    finally: S['finn'] = max(0, S.get('finn', 0) - 1)


def _finish(E, p, R, J=None):
    with FIN:
        if frozen(E): release(p); return                                         # V0.9.22 交接單出了：結果檔不再寫（這一份不收）
        c = _cfg(E); rp = _res_path(E, p)
        if not rp: return
        R['_src'] = p; R.setdefault('_t', time.time())
        if not R.get('_err'):
            sg = segments(R, c['sens'], c['min']); R['_segs'] = sg
            dst = _out_path(E, p); R['_out'] = dst if sg else ''
            if sg and not os.path.exists(dst):
                if J is not None: J['msg'] = f'剪 {len(sg)} 段'
                try: _cut(E, p, sg, dst)
                except Exception as ex: R['_cut_err'] = str(ex)[:300]; R['_out'] = ''
        try: rp.write_text(json.dumps(R, ensure_ascii=False), encoding='utf-8')
        except Exception: pass
    release(p); jr_write(E, p, R)
    try:                                                                         # V0.9.13 搬回去再看的：記有幾支其實是好的
        bk = E.cfg.get('dance_back') or {}
        if p in (bk.get('wait') or []): g_ = 'bad' if R.get('_bad') or R.get('_err') else 'ok'; bk = dict(bk, wait=[x for x in bk['wait'] if x != p]); bk[g_] = int(bk.get(g_) or 0) + 1; E.cfg.set('dance_back', bk)
    except Exception: pass
    FT.append(time.time()); del FT[:-3000]
    try: FZ.append((time.time(), os.path.getsize(p))); del FZ[:-3000]           # V0.8.47 每小時看完幾 GB（完成時間改用 GB 算）
    except OSError: pass                                      # V0.7.86 每小時看完幾支（全部電腦一起算）
    if R.get('_bad'): move_bad(E, p, R.get('_err', ''))


FT = S.setdefault('ft', []); S.setdefault('ft0', time.time()); FZ = S.setdefault('fz', [])


def per_hour_gb():
    """V0.8.47 最近一小時看完幾 GB（大約完成用 GB 算：小檔先做時支數會灌水）."""
    now = time.time(); w = min(3600.0, now - S['ft0'])
    if w < 300: return None
    z = sum(b for a, b in FZ if now - a <= w)
    return round(z / 1e9 / w * 3600, 2)


def per_hour():
    """最近一小時看完幾支；開始不到一小時就照比例推（至少要有 5 分鐘的資料）."""
    now = time.time(); w = min(3600.0, now - S['ft0'])
    if w < 300: return None
    n = sum(1 for t in FT if now - t <= w)
    return round(n / w * 3600, 1)


BADDIR = '_待查壞檔'


def move_bad(E, p, why=''):
    """V0.7.85 壞到救不回來的原檔 → 搬到來源資料夾裡的「_待查壞檔」（同顆硬碟、只是換位置），旁邊記一行為什麼；之後一次處理."""
    try:
        src = _cfg(E).get('src') or ''
        if not src or not os.path.isfile(p) or frozen(E): return                 # V0.9.22 交接以後原檔不再搬
        d = Path(src) / BADDIR; d.mkdir(exist_ok=True)
        rel = os.path.relpath(os.path.dirname(p), src)
        if rel not in ('.', '') and not rel.startswith('..'): d = d / rel; d.mkdir(parents=True, exist_ok=True)
        t = d / os.path.basename(p); k = 1
        while t.exists(): t = d / f"{Path(p).stem}_{k}{Path(p).suffix}"; k += 1
        os.replace(p, t)
        with open(Path(src) / BADDIR / '_待查清單.txt', 'a', encoding='utf-8') as f:
            f.write(f"{time.strftime('%Y-%m-%d %H:%M')}\t{p}\t→ {t}\t{why}\n")
        R_ = _RC.pop(p, None) if isinstance(globals().get('_RC'), dict) else None
    except Exception: pass


def _salvage(E, p, J, R):
    """AI 看原檔失敗（多半是後面壞掉）→ 把前面還能解的轉成 480p，再看一次；時間軸跟原檔一樣，剪的時候還是剪原檔."""
    st = {}; d = pxdir(E) / ('salv_' + hashlib.sha1(p.encode('utf-8', 'replace')).hexdigest()[:16] + '.mkv')
    try:
        J['msg'] = '這支有壞掉的地方：把前面好的轉出來再看'; J['pct'] = 0
        ok = _px_make(E, p, d, st)
        if not ok: R['_bad'] = True; return R
        R2 = _scan(E, str(d), J); R2['_by'] = os.environ.get('COMPUTERNAME') or '本機'; R2['_fix'] = R.get('_err', '')[:200]
        if ok == 'part': R2['_part'] = st.get('part')
        return R2
    except Exception as ex:
        R['_bad'] = True; R['_err'] = (R.get('_err', '') + '；救前段也失敗：' + str(ex))[:300]; return R
    finally:
        for f in (d, Path(str(d) + '.best.mkv'), Path(str(d) + '.part.mkv')):
            try: f.unlink()
            except Exception: pass


class _JW(dict):
    """V0.8.50 本機多條線各自一份（%、暫停、訊息）；「停」看總開關."""
    def __getitem__(self, k): return S['job']['stop'] if k == 'stop' else dict.get(self, k, '' if k == 'msg' else 0)
    def get(self, k, d=None): return S['job']['stop'] if k == 'stop' else dict.get(self, k, d)


def lpar(E):
    v = _cfg(E).get('lpar')
    n = int(AT.get('n') or 2) if v == 0 else max(1, min(10, int(v or 1)))      # 0＝🧠 智能：自己試幾支最快
    S['lpar'] = n; return n


AT = S.setdefault('at', {'n': 2, 't0': 0, 'hist': {}, 'msg': '', 'tx': 0})
FD = S.setdefault('fd', [])                                                      # 本機看完的：(時間, 影片秒數)
ATH = S.setdefault('ath', {'n': 2, 't0': 0, 'hist': {}, 'msg': '', 'tx': 0})    # V0.8.55 幫手那台自己的智能
FDH = S.setdefault('fdh', [])


def _tune(E, A, F, get_cfg, save_sweet, who, nmax=10):
    """V0.8.55 智能同時看幾支（使用者：一支到十支都試，找甜蜜點、記住）.
    ① 掃一輪：2→3→…→10 支，每種跑一段（先熱身 3 分鐘，至少 12 分鐘、看完 4 支；最多 40 分鐘），量「整台每秒看幾秒影片」；
       連兩種都比最好的慢一成以上、或 CPU 一直 96% 以上就不再往上加。
    ② 選最快的（差不到 3% 就選少的：比較不熱、不搶），記成甜蜜點（存在設定裡，之後別的功能也能參考）。
    ③ 之後每 6 小時只試甜蜜點的上下一支，看要不要換."""
    if get_cfg() != 0: return
    if A.get('t0') and (_brain() or _slowx() > 1):                               # V0.9.05 AI 大腦也在用顯示卡、或 FFmpeg 被壓：這段量出來不準 → 重新開始量，先用現在的支數
        A['t0'] = time.time(); A['cpu'] = [0, 0]; A['gpu'] = [0, 0]; return
    now = time.time(); X = SY.get('now') or {}
    if not A['t0']:
        sw = save_sweet(None)
        if sw and sw.get('n'): A.update(n=int(sw['n']), mode='hold', t0=now, tx=now, hist={}, cpu=[0, 0], msg=f"🧠 用記住的甜蜜點 {sw['n']} 支（{sw.get('x')}×）")
        else: n0 = int(A.pop('start', None) or 2); A.update(n=n0, mode='sweep', t0=now, tx=now, hist={}, cpu=[0, 0], gpu=[0, 0], msg=f'🧠 開始掃一輪：先 {n0} 支，一支一支往上加（最多 {nmax} 支）')
        return
    A.setdefault('cpu', [0, 0]); A['cpu'][0] += float(X.get('cpu') or 0); A['cpu'][1] += 1
    A.setdefault('gpu', [0, 0]); A['gpu'][0] += float(X.get('gpu') or 0); A['gpu'][1] += 1
    t1 = A['t0'] + 180; win = now - t1
    if win <= 0: return
    done = [x for x in F if x[0] >= t1]
    if not (win >= 720 and len(done) >= 4) and win < 2400: return
    # V0.8.82 使用者發現「6 支 1.82×、7 支 12×、8 支 2.4×」不合理：以前一支看完就把整支的秒數算進這段（很長的片在上一段就開始看、這段才看完 → 這段被灌水）。
    # 改成：每支只算「落在這段時間裡」的比例（影片秒數 ×（重疊時間 ÷ 這支總共花的時間））
    def part(x):
        if len(x) < 3: return x[1] if x[0] >= t1 else 0.0
        e_, d_, s_ = x[0], x[1], x[2]; ov = max(0.0, min(e_, now) - max(s_, t1))
        return d_ * ov / max(1.0, e_ - s_)
    rate = round(sum(part(x) for x in F if x[0] >= t1) / win, 2); n = int(A['n']); H = A['hist']; H[n] = rate
    cpu = A['cpu'][0] / max(1, A['cpu'][1]); A['cpu'] = [0, 0]; gpu = A['gpu'][0] / max(1, A['gpu'][1]); A['gpu'] = [0, 0]
    best = max(H.items(), key=lambda kv: kv[1]); seen = '、'.join(f'{k} 支 {v}×' for k, v in sorted(H.items()))
    def pick():
        top = max(H.values()); return min(k for k, v in H.items() if v >= top * 0.97)
    mode = A.get('mode') or 'sweep'
    if mode == 'sweep':
        slow = sum(1 for k in sorted(H) if k > best[0] and H[k] < best[1] * 0.9)
        if n < nmax and slow < 2 and cpu < 96 and gpu < 97: A.update(n=n + 1, t0=now, msg=f'🧠 掃一輪中：{n} 支＝{rate}×（CPU {round(cpu)}%・顯示卡 {round(gpu)}%），換 {n + 1} 支（量到：{seen}）'); return
        nn = pick(); save_sweet({'n': nn, 'x': H[nn], 'hist': dict(H), 't': now})
        A.update(n=nn, mode='hold', t0=now, tx=now, msg=f'🧠 甜蜜點＝{nn} 支（{H[nn]}× 最快；量到：{seen}）')
        mark_add(E, f"📍 {who} 智能找到甜蜜點：同時看 {nn} 支（{H[nn]}×；{seen}）"); return
    if mode == 'hold' and now - A['tx'] < 6 * 3600: A.update(t0=now); return
    if mode == 'hold':                                                           # 6 小時到：試上下一支
        A['base'] = n; A['try'] = [k for k in (n + 1, n - 1) if 1 <= k <= nmax]; A.update(mode='check', hist={n: rate})
    T_ = A.get('try') or []
    if T_: nn = T_.pop(0); A.update(n=nn, t0=now, msg=f'🧠 定期檢查：試 {nn} 支（量到：{seen}）'); return
    nn = pick(); save_sweet({'n': nn, 'x': H[nn], 'hist': dict(H), 't': now})
    if nn != A.get('base'): mark_add(E, f"📍 {who} 智能：甜蜜點 {A.get('base')} → {nn} 支（{seen}）")
    A.update(n=nn, mode='hold', t0=now, tx=now, msg=f'🧠 甜蜜點＝{nn} 支（{H[nn]}×；量到：{seen}）')


def resweep(E, who=''):
    """V0.8.65 「🔄 重新找甜蜜點」：從上次甜蜜點少一支開始一支一支往上加（主電腦這台＝who 空；幫手＝送過去）."""
    if who: return set_hpar(E, who, 0)
    old = (E.cfg.get('dance_sweet') or {}).get('n'); E.cfg.set('dance_sweet', None)
    c = _cfg(E); c['lpar'] = 0; E.cfg.set('dance', c)
    AT.update(t0=0, hist={}, msg='', start=max(2, int(old) - 1) if old else 2)
    return {'ok': True, 'message': f"🔄 這台重新找甜蜜點：從 {max(2, int(old) - 1) if old else 2} 支開始往上加"}


def _sweet_local(E):
    def sv(v):
        if v is None: return E.cfg.get('dance_sweet') or None
        E.cfg.set('dance_sweet', v)
    return sv


HMAX = 20


def hpar(E):
    v = _hcfg(E).get('par', 2)
    return int(ATH.get('n') or 2) if v == 0 else max(1, min(HMAX, int(v or 2)))


def _sweet_h(E):
    def sv(v):
        h = _hcfg(E)
        if v is None: return h.get('sweet') or None
        h['sweet'] = v; c = _cfg(E); c['helper'] = h; E.cfg.set('dance', c)
    return sv


AT2 = S.setdefault('at2', {'n': 2, 't0': 0, 'hist': {}, 'msg': '', 'tx': 0})     # V0.9.12 第二張卡自己的甜蜜點
FD2 = S.setdefault('fd2', [])


def _autotune(E):
    U = _dual()
    if not U: return _tune(E, AT, FD, lambda: _cfg(E).get('lpar'), _sweet_local(E), lab(''))
    def sv(v):
        c = U.cfg(E)
        if v is None: return c.get('sweet') or None
        c['sweet'] = v; E.cfg.set('gpu2', c)
    AT['t0'] = time.time(); _tune(E, AT2, FD2, lambda: 0, sv, (U.second() or {}).get('short', ''), 4)   # 3060 是借來的（一下有一下沒有），量不準：照原本的支數


def lpar_n(): return int(S.get('lpar') or 1)


def _job_bg(E):
    J = S['job']
    try:
        for p in list_src(E):                                                   # V0.7.85 以前記成壞檔的，也搬去「_待查壞檔」
            try:
                rp = _res_path(E, p)
                if rp and rp.exists() and rp.stat().st_size < 8192:
                    R_ = json.loads(rp.read_text(encoding='utf-8'))
                    if R_.get('_bad'): move_bad(E, p, R_.get('_err', ''))
            except Exception: pass
        J['total'] = sum(1 for p in list_src(E) if not _has_res(E, p))
        W_ = S['jw'] = {}                                                        # V0.8.50 本機同時看幾支（使用者調 1～5）：每支一條線，多的先排著；tlm_ai 都是「比平常低」優先權，主程式不會卡
        def one(i):
            Jw = _JW(); Jw['_i'] = i; W_[i] = Jw
            try:
                while not J['stop'] and S.get('gen') is GEN:                    # 熱更新後舊版這條自己結束
                    if _cfg(E).get('local') is False: J['msg'] = '本機不算（只給幫手電腦算）'; break
                    if W_.get('empty'): break                                    # 別條已經拿不到了＝這輪看完
                    U = _dual() if fast_exe(E, False) and (E.cfg.get('dance_fast_cmp') or {}).get('ok') is not False else None   # V0.9.12 兩張卡：只有加速版能指定卡
                    if U:
                        sl = U.slots(E, lpar(E), AT2.get('n') or 2)
                        for w in oldies():
                            if w.get('_gid') in sl: sl.remove(w['_gid'])
                        g_ = sl[i] if i < len(sl) else ''; Jw['_gid'] = g_; Jw['g'] = U.label(g_)
                        if not g_: time.sleep(3); continue
                        w_ = U.hold(E, g_, 'dance') or ('' if U.fits(g_, 'dance') else f"{U.label(g_)} 記憶體不夠，等一下")
                        if w_: Jw['msg'] = w_; time.sleep(3); continue
                        _sc_gate(Jw, 'dance' if g_ == U.main_()['id'] else 'dance_b')
                        if _same_card(g_): turn_wait_dance(Jw, False)
                    else:
                        Jw['_gid'] = ''; Jw['g'] = ''
                        if i >= lpar(E) - len(oldies()): time.sleep(3); continue                # 調少了：這條先休息（正在看的那支看完才停）
                        turn_wait_dance(Jw)                                      # V0.8.01 跟 AI 大腦輪流
                    _ramp(Jw, 'dance_b' if U and Jw['_gid'] != U.main_()['id'] else 'dance', lambda: J['stop'])
                    if J['stop']: break
                    p = claim(E, '本機')
                    if not p: W_['empty'] = True; break
                    Jw['cur'] = os.path.basename(p); Jw['pct'] = 0
                    try:
                        t0_ = time.time(); jr(p, **{'s0!': round(t0_, 1)}); R = _scan(E, p, Jw); R['_by'] = os.environ.get('COMPUTERNAME') or '本機'; sc_ = max(1.0, time.time() - t0_ - float(R.get('_pz') or 0)); R['_hw'] = {'scan': round(sc_, 1), 'pz': R.get('_pz')}; jr(p, **{'got!': round(time.time(), 1)}); spd_add(R.get('dur'), os.path.getsize(p), sc_); turn_after_dance(sc_); slot_add(E, R.get('dur'), sc_)   # V0.8.51 停給 AI 大腦的時間不算
                    except SystemExit: release(p); break
                    except GiveUp: release(p); Jw['cur'] = ''; Jw['pct'] = 0; continue   # V0.9.10 🚦 讓出顯示卡：放回去，等中央說可以再看
                    except Exception as ex:
                        R = {'_err': str(ex)[:300]}
                        if not J['stop']: R = _salvage(E, p, Jw, R)              # V0.7.78 後半段壞掉：只看前面好的那段
                    if J['stop']: release(p); break
                    Jw['cur'] = ''; finish(E, p, R, Jw); J['done'] += 1
                    if Jw.get('g'): R['_g'] = Jw['g']
                    if R.get('dur') and not R.get('_err'): F_ = FD2 if Jw.get('_gid') and not (_dual() and Jw['_gid'] == _dual().main_()['id']) else FD; F_.append((time.time(), float(R['dur']), t0_)); del F_[:-2000]   # V0.8.82 記開始時間（量甜蜜點時只算落在這段的部分）
            finally: W_.pop(i, None)
        T_ = [threading.Thread(target=one, args=(i,), name=f'DanceLocal{i}', daemon=True) for i in range(10)]
        for t_ in T_: t_.start(); time.sleep(0.3)
        while any(t_.is_alive() for t_ in T_):                                   # 畫面用：正在看的那幾支、平均 %
            L_ = [w for w in list(W_.values()) if isinstance(w, _JW) and w.get('cur')] + oldies()
            J['cur'] = '、'.join(w['cur'] for w in L_); J['pct'] = round(sum(w.get('pct', 0) for w in L_) / len(L_)) if L_ else 0
            J['paused'] = bool(L_) and all(w.get('paused') for w in L_); J['n'] = len(L_)
            try: _autotune(E)
            except Exception: pass
            J['ws'] = [{'cur': w.get('cur'), 'pct': round(float(w.get('pct') or 0)), 'msg': str(w.get('msg') or '')[:80], 'paused': bool(w.get('paused')), 'g': w.get('g') or ''} for w in L_] if len(L_) > 1 else []   # V0.8.52 每支一行
            if L_ and not J['msg'].startswith('本機不算'): J['msg'] = (L_[0].get('msg') or '') + (f'（同時 {len(L_)} 支）' if len(L_) > 1 else '')
            time.sleep(1)
        J['msg'] = '已停止' if J['stop'] else (J['msg'] if J['msg'].startswith('本機不算') else f"✔ 這輪看完 {J['done']} 支")
    except Exception as ex:
        J['msg'] = f'出錯：{ex}'[:200]
    finally:
        J['run'] = False; J['cur'] = ''; J['paused'] = False


# ---------------------------------------------------------------- 主電腦這邊：給幫手電腦用的 API（用配對碼，不用 PIN）
def key(E):
    c = _cfg(E)
    if not c.get('key'):
        c['key'] = os.urandom(5).hex(); E.cfg.set('dance', c)
    return c['key']


def bulk_set(E, on=None, gb=None, ssid=None):
    """V0.8.92 🚚 大量傳輸（上班時開）：3060 一直轉 480p 給幫手、幫手一直存到 gb GB 才停、上傳下載都不限速；
    關掉＝回到平常：幫手最多存 50 支、上傳下載各 1 MB/s。只有幫手連著指定的 Wi-Fi（例如 3GS_Golden）才會真的大量傳."""
    c = _cfg(E); b = dict(c['bulk'])
    if on is not None: b['on'] = bool(on); b['t'] = time.time()
    if gb is not None: b['gb'] = max(5, min(4000, int(gb)))
    if ssid is not None: b['ssid'] = str(ssid).strip()[:64]
    c['bulk'] = b; E.cfg.set('dance', c)
    if on is not None: mark_add(E, f"🚚 大量傳輸{'開了（幫手存到 ' + str(b['gb']) + ' GB、不限速）' if b['on'] else '關了（回到平常：幫手存 50 支、上傳下載各 1 MB/s）'}")
    return {'ok': True, 'bulk': b}


def bulk_ok(E, who):
    """這個幫手現在真的在大量傳輸嗎（主電腦開了＋幫手說它在對的 Wi-Fi）."""
    b = _cfg(E)['bulk']; h = HL.get(who) or {}
    return bool(b.get('on') and h.get('bulk_ok') and time.time() - h.get('seen', 0) < 120)


def up_rate(E, who):
    """主電腦傳給幫手的速度上限（bytes/秒，0＝不限）."""
    return 0 if bulk_ok(E, who) else float(_cfg(E).get('upmb') or 0) * 1048576


def helper_api(E, req_json, who, a):
    now = time.time(); h = HL.setdefault(who, {'done': 0})
    h['seen'] = now
    if a == 'hello':
        for k in ('cap', 'dev', 'ver', 'msg', 'spd', 'sys', 'diag', 'smart'): h[k] = req_json.get(k, h.get(k))
        hsy_add(E, who, req_json.get('sys'))
        h['qn'] = req_json.get('qn', h.get('qn'))
        for k in ('bulk_ok', 'bulk_msg', 'held_gb', 'held_n', 'ssid', 'free_gb'): h[k] = req_json.get(k, h.get(k))   # V0.8.92 大量傳輸：幫手在哪個 Wi-Fi、存了多少
        if req_json.get('net') is not None: h['net'] = req_json['net']; h['net_t'] = now; h['rtt'] = req_json.get('rtt')   # V0.8.34 幫手量到的網路速度（區網／外網自己判斷）
        if req_json.get('par') is not None: h['par'] = req_json['par']
        h['tune'] = req_json.get('tune') or ''                                   # V0.8.55 幫手智能找甜蜜點到哪
        try:                                                                    # V0.8.35 設定改了（版本、同時算幾支、區網／外網）：記一條分隔線，之後比較「這條以下＝新設定」
            sig = (str(h.get('ver') or ''), int(h.get('par') or 0), bool(is_direct(E, h)))
            if h.get('net') is None: sig = None                                 # V0.8.51 網路還沒量好：先不記（以前一開就記一條「外網」）
            if sig and h.get('sig') and tuple(h['sig']) != sig:
                mark_add(E, f"{lab(who)}：V{sig[0]}・同時算 {sig[1]} 支・{'🌐 區網直接傳原檔（3060 不轉 480p）' if sig[2] else '🔵 外網，3060 先轉 480p'}")
            if sig: h['sig'] = sig
        except Exception: pass
        for p_ in ([] if TK else req_json.get('hold') or []):                   # V0.9.22 交給 TikLive：排著還沒算的不再續約   # V0.8.33 幫手手上排著的也算「還在做」：續約（以前排太久 15 分鐘就被收回 → 算完交不出去、白做）
            q_ = Q.get(p_)
            if q_ and q_['who'] == who: q_['t'] = now
            elif not q_ and isinstance(p_, str) and os.path.exists(p_) and not _has_res(E, p_): Q[p_] = {'who': who, 't': now}   # V0.8.82 主電腦重開過（排隊紀錄不見了）：幫手手上已經有的照樣算它的，不要再發給別人、不要重傳
        return {'ok': True, 'hand': bool(TK), 'spd': spd_view(), 'px': px_brief(), 'left': None if TK else left_brief(E), 'amax': int(_cfg(E).get('amax') or 60), 'setpar': (_cfg(E).get('hpars') or {}).get(who), 'bulk': _cfg(E)['bulk']}         # V0.8.05 還剩幾支（幫手推算要幾天）；順便告訴幫手：主電腦自己的速度（幫手畫面對照用）
    if a == 'take':
        if TK: return {'ok': True, 'none': True, 'message': '跳舞分析已經交給 TikLive，沒有要算的了'}      # V0.9.22 不再發新的
        if not _cfg(E).get('helpers', True): return {'ok': True, 'none': True}
        if int(_cfg(E).get('pxcap') or 0) > 0:                                  # V0.7.73 先在主電腦轉成 480p 再給幫手（傳得快）；還沒轉好就等一下
            _px_start(E); p = _px_take(who)
            if not p and is_direct(E, h):                                       # V0.8.60 手動：拉桿 480p＝0 才給原檔（大於 0＝一定等 480p）   # V0.8.33 480p 來不及轉、幫手快沒得算了：直接給原檔（家裡區網傳得快，不要讓 4080 閒著）
                p = claim(E, who)
                if p:
                    jr(p, **{'via!': 'lan' if is_direct(E, h) else 'orig'})        # V0.8.35 記下：這支 3060 沒轉 480p（區網直接傳原檔／480p 來不及）
                    return {'ok': True, 'id': hashlib.sha1(p.encode('utf-8', 'replace')).hexdigest()[:16], 'p': p, 'n': os.path.basename(p), 'z': os.path.getsize(p), 'orig': True}
            if not p: return {'ok': True, 'none': True, 'message': '主電腦正在轉低畫質給你'}
            z = os.path.getsize(PX[p])
        else:
            p = claim(E, who)
            if not p: return {'ok': True, 'none': True}
            z = os.path.getsize(p)
        if not h.get('cur'): h['cur'] = os.path.basename(p); h['pct'] = 0     # 只是先給（之後幫手回報「正在算」才算數）
        return {'ok': True, 'id': hashlib.sha1(p.encode('utf-8', 'replace')).hexdigest()[:16], 'p': p, 'n': os.path.basename(p), 'z': z}
    p = req_json.get('p') or ''
    if TK and a in ('done', 'prog', 'fail') and (frozen(E) or (a == 'prog' and not req_json.get('scan'))):      # V0.9.22 交接單出了：晚到的結果不收；還在排、沒開始算的：收回，不用算了
        (h.get('scans') or {}).pop(os.path.basename(p), None); h['cur'] = '' if h.get('cur') == os.path.basename(p) else h.get('cur', '')
        if (Q.get(p) or {}).get('who') == who: release(p)
        return {'ok': False, 'message': '跳舞分析已經交給 TikLive，這支不用算了'}
    q = Q.get(p)
    if a == 'done' and p and (not q or q['who'] != who):                        # V0.8.33 超時被收回了也收下結果（已經算完了，不要白做）
        if q and q['who'] != RSV: E.log.w(f'💃 {lab(who)} 交回的 {os.path.basename(p)} 已經被收回給 {lab(q["who"])}，先收這份')
        Q[p] = q = {'who': who, 't': now}
    if not q or q['who'] != who: return {'ok': False, 'message': '這支不是給你的（可能超時被收回了）'}
    q['t'] = now
    if a == 'prog':
        h['msg'] = req_json.get('msg', '')
        for k in ('sys', 'diag'):
            if req_json.get(k) is not None: h[k] = req_json[k]
        bn = os.path.basename(p); sc = h.setdefault('scans', {})
        if req_json.get('scan'): h['cur'] = bn; h['pct'] = req_json.get('pct', 0); sc[bn] = (req_json.get('pct', 0), time.time())   # V0.7.95 幫手可能同時算好幾支
        elif 'scan' in req_json:
            sc.pop(bn, None)
            if h.get('cur') == bn: h['cur'] = ''
        return {'ok': True, 'px': px_brief()}
    if a == 'mode':                                                             # V0.8.22 幫手那邊記「現在是什麼模式」（記在主電腦，跟每支的經過一起算）
        op = req_json.get('op')
        if op == 'hours': return hours_view(E, req_json.get('days') or 1)
        if op == 'add': mode_add(E, req_json.get('m') or '其他', req_json.get('t'), req_json.get('note') or '', req_json.get('e'), req_json.get('pc'))
        elif op == 'upd': mode_upd(E, req_json.get('old') or 0, req_json.get('m'), req_json.get('t'), req_json.get('note'), req_json.get('e'), req_json.get('pc'))
        elif op == 'del': mode_del(E, req_json.get('t') or 0)
        return dict(mode_view(E), ok=True)
    if a == 'fail': (h.get('scans') or {}).pop(os.path.basename(p), None); h['cur'] = ''; _px_drop(p); release(p); return {'ok': True}
    if a == 'done':
        _px_drop(p); R = req_json.get('r') or {}; R['_by'] = who; jr(p, **{'got!': round(time.time(), 1)})
        if p in PXP: R['_part'] = PXP.pop(p)
        h['done'] = h.get('done', 0) + 1; h['cur'] = ''; (h.get('scans') or {}).pop(os.path.basename(p), None)
        threading.Thread(target=finish, args=(E, p, R), daemon=True).start()
        return {'ok': True}
    return {'ok': False, 'message': '不懂'}


def helper_file(E, p, who):
    q = Q.get(p or '')
    if not q or q['who'] != who or not os.path.isfile(p): return None
    q['t'] = time.time()
    x = PX.get(p)
    return x if x and os.path.isfile(x) else p


# ---------------------------------------------------------------- V0.7.73 給幫手的低畫質版（480p）：主電腦用顯示卡先轉好、排在旁邊等幫手來拿
PX = S.setdefault('px', {})                                                     # {原檔: 轉好的低畫質檔}
PXS = S.setdefault('pxs', {'run': False, 'cur': '', 'msg': ''})
PXP = S.setdefault('pxp', {})                                                   # V0.7.78 {原檔: 前面好的秒數}（後半段壞掉的）
RSV = '(轉好等幫手)'


def pxdir(E):
    d = Path(E.data) / 'dance' / 'proxy'; d.mkdir(parents=True, exist_ok=True); return d


def _px_drop(p):
    x = PX.pop(p, None)
    if x:
        try: os.remove(x)
        except Exception: pass
        PXS['dirty'] = True


def px_save(E, force=False):
    """V0.8.94 轉好的 480p 記在 proxy\\index.json：程式重開也認得（以前重開會把轉好的全部刪掉重轉；現在可能一次轉好幾千支）."""
    if not PXS.get('dirty') or (not force and time.time() - PXS.get('save_t', 0) < 30): return
    try:
        f = pxdir(E) / 'index.json'; t = f.with_suffix('.tmp'); t.write_text(json.dumps(dict(PX), ensure_ascii=False), encoding='utf-8'); os.replace(t, f)
        PXS['dirty'] = False; PXS['save_t'] = time.time()
    except Exception: pass


def px_load(E):
    try:
        D = json.loads((pxdir(E) / 'index.json').read_text(encoding='utf-8'))
        for p, x in D.items():
            if p not in PX and os.path.isfile(x) and os.path.exists(p) and not _has_res(E, p): PX[p] = x
    except Exception: pass


def _px_take(who):
    now = time.time()
    with S['lock']:
        C = [p for p, x in list(PX.items()) if (Q.get(p) or {}).get('who') == RSV and os.path.isfile(x)]
        if not C: return None
        H = RECENT[-12:]                                                         # V0.8.13 轉好的也輪流發：最近發得最少的主播先
        p = min(C, key=lambda p: H.count(_who_key(p)))
        Q[p] = {'who': who, 't': now}; RECENT.append(_who_key(p)); del RECENT[:-30]; jr(p, **{'give!': round(now, 1), 'to!': who}); return p


PROCS = S.setdefault('procs', [])                                               # 這裡開的外面程式（關程式時收掉用）


def _own(pr):
    PROCS[:] = [x for x in PROCS if x.poll() is None] + [pr]


def shutdown():
    """V0.9.06 關程式：這裡開的 AI、轉 480p 都收掉（沒做完的下次重做；排隊的、傳好的都留著）."""
    HS['stop'] = True; HS['upd'] = False; S['job']['stop'] = True; SMQ['stop'] = True; S['gen'] = None
    for pr in list(PROCS):
        try:
            if pr.poll() is None: pr.kill()
        except Exception: pass


def _px_start(E):
    if PXS['run'] or TK: return                                                  # V0.9.22 沒有幫手要拿了：不再轉 480p
    PXS['run'] = True; threading.Thread(target=_px_bg, args=(E,), daemon=True).start()


def _px_more(E):
    """V0.9.12 兩張卡：第二張有兩顆編碼晶片 → 480p 多轉一支（CPU 到 80%、硬碟很忙時不多開）."""
    U = _dual(); g = U.pick(E, 'px') if U else ''
    if not g: return False
    import vs_gpus; c = vs_gpus.get(g) or {}; b = [d.get('busy') or 0 for d in (E.disks_view() if hasattr(E, 'disks_view') else [])]
    return (c.get('caps') or {}).get('nvenc', 1) >= 2 and float(getattr(getattr(E, 'perf', None), 'cpu', 0) or 0) < 80 and max(b or [0]) < 90


def _px_make(E, p, dst, st=None):
    """轉 480p（mkv：轉到一半壞掉，前面那段一樣能用）. 回傳 True＝整支、'part'＝只有前面好的一段（V0.7.78）、False＝不行."""
    st = PXS if st is None else st
    part = str(dst) + '.part.mkv'
    st['pct'] = 0; dur = 0
    try:
        r0 = subprocess.run([getattr(E, 'ffprobe', '') or 'ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, timeout=60, creationflags=NOWIN)
        dur = float((r0.stdout or b'0').decode().strip() or 0)
    except Exception: pass
    th = str(max(1, round((os.cpu_count() or 4) * int(_cfg(E).get('pxcap') or 40) / 100 / max(1, int(_cfg(E).get('pxn') or 3)))))   # V0.7.83 幾支同時轉就分一分   # V0.7.74 用幾 % 的 CPU＝開幾條線
    tail = ['-threads', th, '-filter_threads', th, '-c:a', 'aac', '-b:a', '64k', '-ac', '1', '-f', 'matroska', part]
    best = 0.0
    nv = ['-c:v', 'h264_nvenc', '-preset', 'p4', '-cq', '32']
    for hw, vf, v in ((['-hwaccel', 'cuda', '-hwaccel_output_format', 'cuda'], 'scale_cuda=-2:480', nv),   # V0.7.81 解碼、縮小、壓縮全在顯示卡（CPU 幾乎不用）
                      (['-hwaccel', 'auto'], 'scale=-2:480', nv), ([], 'scale=-2:480', nv), ([], 'scale=-2:480', ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '30'])):
        base = [E.ff, '-hide_banner', '-loglevel', 'error', '-y', '-err_detect', 'ignore_err', '-fflags', '+discardcorrupt', '-threads', th] + hw + ['-i', p, '-map', '0:v:0', '-map', '0:a?', '-vf', vf]
        pf = str(dst) + '.prog'; ot = 0.0
        tk_ = 0
        try:
            ek_, eg_ = _ffenv('px') if hw or v is nv else ({}, ''); tk_ = _gon('px', eg_)
            pr = subprocess.Popen(base + v + ['-progress', pf, '-nostats'] + tail, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                  creationflags=NOWIN | (0x00004000 if os.name == 'nt' else 0), **ek_)
            _who('px', pr.pid); _own(pr); t0 = time.time(); last = (0.0, time.time())
            while pr.poll() is None:                                            # V0.7.74 轉到幾 %（幫手小視窗也看得到）
                time.sleep(1)
                try:
                    m = re.findall(r'out_time_us=(\d+)', open(pf, encoding='utf-8', errors='ignore').read())
                    if m: ot = int(m[-1]) / 1e6
                    if dur: st['pct'] = min(99.0, round(ot / dur * 100, 1))
                except Exception: pass
                if ot > last[0]: last = (ot, time.time())
                if _slowx() > 1: sq_note()
                if time.time() - last[1] > 120 * _slowx() and ot <= last[0]: pr.kill()                    # 後面壞掉卡住：2 分鐘沒前進就停，前面轉好的留著
                if time.time() - t0 > 3600 * _slowx(): pr.kill()
            pr.wait(30)
            if pr.returncode == 0 and os.path.getsize(part) > 0 and (not dur or ot >= dur * 0.97): os.replace(part, dst); return True
            if ot > best and os.path.exists(part) and os.path.getsize(part) > 0:  # 轉到一半：前面好的先留著，再試下一種方式看能不能更完整
                best = ot; os.replace(part, str(dst) + '.best.mkv')
        except Exception: pass
        finally:
            _goff(tk_)
            try: os.remove(pf)
            except Exception: pass
    try: os.remove(part)
    except Exception: pass
    bp = str(dst) + '.best.mkv'
    if best >= 30 and os.path.exists(bp): os.replace(bp, dst); st['part'] = round(best); return 'part'   # V0.7.78 後半段壞掉：只用前面好的那段
    try: os.remove(bp)
    except Exception: pass
    return False


PXJ = S.setdefault('pxj', {})                                                   # V0.7.83 正在轉的每一支：{原檔: {'n', 'pct', 't', 'z'}}


def sq_note():
    """V0.9.05 轉 480p 時 FFmpeg 被壓速度：一分鐘一分鐘記下來（儀表板寫最近 1 小時被壓幾分鐘）."""
    L = S.setdefault('sqm', []); m = int(time.time() // 60)
    if not L or L[-1] != m: L.append(m); del L[:-240]


def sq_min():
    m = int(time.time() // 60); return sum(1 for x in S.get('sqm') or [] if m - x < 60)


def bad_back(E):
    """V0.9.05 「_待查壞檔」裡的搬回原位、再看一次（以前 FFmpeg 被壓速度時，慢的會被當成壞檔）。真的壞的看完還是會搬回去."""
    src = _cfg(E).get('src') or ''; L = Path(src) / BADDIR / '_待查清單.txt'
    if TK: return {'ok': False, 'message': '跳舞分析已經交給 TikLive：這裡不再搬、不再重看（「_待查壞檔」裡的原樣留著）'}
    if not src or not L.exists(): return {'ok': False, 'message': '沒有待查的檔案'}
    n = miss = 0
    for ln in dict.fromkeys(L.read_text(encoding='utf-8', errors='replace').splitlines()):
        c = ln.split('\t')
        if len(c) < 3: continue
        p, t = c[1], c[2].replace('→ ', '', 1)
        try:
            if not os.path.isfile(t) or os.path.exists(p): miss += 1; continue
            os.makedirs(os.path.dirname(p), exist_ok=True); os.replace(t, p); rp = _res_path(E, p)
            if rp and rp.exists() and json.loads(rp.read_text(encoding='utf-8')).get('_bad'): rp.unlink()
            n += 1; BK_ = S.setdefault('bkadd', []); BK_.append(p)
        except Exception: miss += 1
    if S.get('bkadd'): o_ = E.cfg.get('dance_back') or {}; E.cfg.set('dance_back', {'t': time.time(), 'wait': (list(o_.get('wait') or []) + S.pop('bkadd'))[-3000:], 'ok': int(o_.get('ok') or 0), 'bad': int(o_.get('bad') or 0)})
    if n:
        try: os.replace(L, L.with_name(f"_待查清單_{time.strftime('%Y%m%d-%H%M%S')}.txt"))
        except OSError: pass
    S.pop('pxfail', None); S.pop('badn', None); return {'ok': True, 'n': n, 'message': f'{n} 支搬回去了，會再看一次' if n else '沒有可以搬回去的'}


def back_brief(E):
    b = E.cfg.get('dance_back') or {}; ok, bad, w = int(b.get('ok') or 0), int(b.get('bad') or 0), len(b.get('wait') or [])
    return f'搬回去再看的：{ok} 支其實是好的、{bad} 支真的壞' + (f'、還有 {w} 支等著看' if w else '') if ok or bad or w else ''


def bad_count(E):
    src = _cfg(E).get('src') or ''; C = S.get('badn')
    if C and time.time() - C[0] < 60: return C[1]
    try: n = sum(1 for _r, _d, fs in os.walk(os.path.join(src, BADDIR)) for f in fs if not f.startswith('_待查清單')) if src else 0
    except Exception: n = 0
    S['badn'] = (time.time(), n); return n


def _px_one(E, p):
    dst = pxdir(E) / (hashlib.sha1(p.encode('utf-8', 'replace')).hexdigest()[:16] + '.mkv')
    st = PXJ[p] = {'n': os.path.basename(p), 'pct': 0, 't': time.time(), 'z': os.path.getsize(p) if os.path.exists(p) else 0}
    jr(p, **{'px0!': round(time.time(), 1)})
    try:
        ok = _px_make(E, p, dst, st)
        jr(p, **{'px1!': round(time.time(), 1)})
        if ok:
            try: jr(p, **{'pz!': os.path.getsize(dst)})
            except Exception: pass
            PX[p] = str(dst); Q[p] = {'who': RSV, 't': time.time()}; PXS['done'] = PXS.get('done', 0) + 1; PXS['dirty'] = True
            R_ = S.setdefault('pxr', []); R_.append((time.time(), st.get('z') or 0, time.time() - st['t'])); del R_[:-500]   # V0.8.95 轉 480p 的速度
            if ok == 'part': PXP[p] = st.get('part')                            # 只有前面好的一段：結果會註明
        elif S.setdefault('pxfail', {}).setdefault(p, 0) < 1 and os.path.exists(p):   # V0.9.05 第一次轉不了：先放旁邊，15 分鐘後再試一次，還是不行才當壞檔搬走
            S['pxfail'][p] += 1; Q[p] = {'who': '再試一次', 't': time.time()}
        else: finish(E, p, {'_err': '轉 480p 失敗（可能是壞檔）', '_bad': True})  # 轉不了：多半是壞檔，記下來（之後修），不給幫手
    except Exception as ex:
        release(p); PXS['msg'] = f'轉 480p 出錯：{ex}'[:160]
    finally:
        PXJ.pop(p, None)


NET_FAST = 20                                                                    # V0.8.34 幫手跟主電腦之間 ≥ 20 MB/s ＝ 同一個區網：直接傳原檔


def is_direct(E, h):
    """V0.8.60 使用者定：手動。⚡ 拉桿藍色（轉 480p）＝0 → 幫手直接拿原檔（在家區網）；大於 0 → 一定先轉 480p（在外面）."""
    return int(_cfg(E).get('pxcap') or 0) == 0
    if not _cfg(E).get('pxauto', True): return False
    if time.time() - float(h.get('net_t') or 0) >= 1800: return False
    return float(h.get('net') or 0) >= NET_FAST or (h.get('rtt') is not None and float(h['rtt']) <= 6)   # V0.8.59 來回 6 毫秒內＝同一個區網（網路忙時量速度會偏低）


def all_direct(E):
    L = [h for h in HL.values() if time.time() - float(h.get('seen') or 0) < 600]
    return bool(L) and all(is_direct(E, h) for h in L)


def _px_bg(E):
    """幫手最近有來（10 分鐘內）就先轉好 2 支等著；幫手都不在就停."""
    try:
        px_load(E)                                                              # V0.8.94 上次轉好的接著用
        for f in pxdir(E).glob('*'):                                            # 上次留下的
            if f.name in ('index.json', 'index.tmp'): continue
            if '.part.' in f.name or '.best.' in f.name or str(f) not in PX.values():
                try: f.unlink()
                except Exception: pass
        for p in list(PX):                                                      # V0.7.83 修 0.7.78～0.7.82 的錯：轉好的也被記成「轉 480p 失敗」→ 拿掉那筆，讓幫手算完再寫
            try:
                rp = _res_path(E, p)
                if rp and rp.exists() and json.loads(rp.read_text(encoding='utf-8')).get('_err') == '轉 480p 失敗（可能是壞檔）': rp.unlink()
            except Exception: pass
        idle = 0
        while S.get('gen') is GEN and int(_cfg(E).get('pxcap') or 0) > 0 and _cfg(E).get('helpers', True):
            now = time.time()
            if not helpers_busy():
                idle += 1
                if idle > 60: break
                time.sleep(10); continue
            idle = 0
            with S['lock']:
                for p in list(PX):                                              # 轉好的一直保留給幫手（本機不會拿走）
                    q = Q.get(p)
                    if not os.path.isfile(PX[p]): PX.pop(p, None); continue
                    if not q or (q['who'] == RSV) or now - q['t'] >= LEASE: Q[p] = {'who': RSV, 't': now}
                for p in list(PXJ): Q[p] = {'who': RSV, 't': now}                 # 轉到一半的也保留著
                ready = sum(1 for p in PX if (Q.get(p) or {}).get('who') == RSV)
            px_save(E)
            hi = int(_cfg(E).get('pxbuf') or 50); lo = int(_cfg(E).get('pxlow') or 35)
            if _cfg(E).get('pxall', True):                                      # V0.8.94 使用者要的：硬碟夠就全部先轉好，等幫手來拿（硬碟剩不到 30 GB 才停）
                try: import shutil; fg = shutil.disk_usage(str(pxdir(E))).free / 1e9
                except Exception: fg = 999
                PXS['free'] = round(fg)
                if fg < 30: PXS['fill'] = False; PXS['ready'] = ready; PXS['msg'] = f'💽 硬碟只剩 {fg:.0f} GB：先不轉（已轉好 {ready} 支等著）'; time.sleep(60); continue
                hi = lo = 10 ** 9   # V0.7.76 先轉好 50 支；掉到 35 支以下才再開始轉（中間這段 AI 全速）
            if ready >= hi: PXS['fill'] = False
            elif ready <= lo: PXS['fill'] = True
            PXS['ready'] = ready
            if not PXS.get('fill', True): time.sleep(5); continue
            if all_direct(E):                                                   # V0.8.34 幫手都在同一個區網（網路夠快）：直接傳原檔，3060 不用轉
                PXS['msg'] = '🌐 幫手都在同一個區網：直接傳原檔，不用轉 480p'; time.sleep(10); continue
            PXS['msg'] = ''
            C_ = _sched(); w_ = C_.bgw('to480', True) if C_ is not None else ''; r_ = 1.0
            if w_: PXS['msg'] = w_; time.sleep(3); continue                       # V0.9.15 🚦 按了「先停」：手上的轉完就停
            n = max(1, min(6, int(_cfg(E).get('pxn') or 3))); n += 1 if _px_more(E) else 0; n = max(1, round(n * r_)); n = C_.slow_n('to480', n) if C_ is not None else n   # V0.7.83 同時轉幾支；V0.8.63 照分數比例少轉幾支
            if len(PXJ) >= n or ready + len(PXJ) >= hi: time.sleep(2); continue
            p = claim(E, RSV)
            if not p: time.sleep(30); continue
            threading.Thread(target=_px_one, args=(E, p), daemon=True).start(); time.sleep(1)
    finally:
        PXS['run'] = False; PXS['msg'] = ''


def helpers_view():
    now = time.time()
    return [{'name': k, 'lab': lab(k), 'tune': v.get('tune') or '', 'smart': bool(v.get('smart')), 'net': v.get('net'), 'direct': bool(v.get('net') is not None and now - float(v.get('net_t') or 0) < 1800 and (float(v.get('net') or 0) >= NET_FAST or (v.get('rtt') is not None and float(v['rtt']) <= 6))), 'rtt': v.get('rtt'), 'on': now - v.get('seen', 0) < 90, 'ago': round(now - v.get('seen', 0)), 'cur': v.get('cur', ''), 'pct': v.get('pct', 0), 'done': v.get('done', 0), 'cap': v.get('cap'), 'dev': v.get('dev', ''),
             'ver': v.get('ver', ''), 'msg': v.get('msg', ''), 'bulk_ok': v.get('bulk_ok'), 'bulk_msg': v.get('bulk_msg'), 'held_gb': v.get('held_gb'), 'held_n': v.get('held_n'), 'ssid': v.get('ssid'), 'free_gb': v.get('free_gb'), 'spd': v.get('spd'), 'sys': v.get('sys'), 'diag': v.get('diag'), 'net': v.get('net')} for k, v in sorted(HL.items())]


# ---------------------------------------------------------------- 幫手電腦這邊（例如 4080）：去主電腦拿影片 → 自己算 → 只把結果文字傳回去 → 刪掉暫存
HS = S.setdefault('hs', {'run': False, 'msg': '', 'cur': '', 'pct': 0, 'done': 0, 'stop': False, 'paused': False})
HS.setdefault('dl', {'z': 0, 'got': 0, 'on': False}); HS.setdefault('sc', {'z': 0, 'pct': 0, 'on': False}); HS.setdefault('wait', 0); HS.setdefault('bytes', 0)
GEN = object(); S['gen'] = GEN                                                # V0.7.66 熱更新後，舊版留下來的幫手線程用的還是舊程式（例如舊的 FFmpeg 網址）：
if HS['run']: HS['stop'] = True; HS['stop_t'] = time.time()                   #   叫它停，等一下 kick() 用新版重開
if HS['run']: HS['upd'] = True                                                #   V0.9.12 正在算的那幾支讓舊的做完、交回去（以前每次更新都砍掉重做）
if S['job'].get('run') and not S['job'].get('stop'):                          # V0.9.12 本機也一樣：舊的那幾條做完手上這支就結束；新的一份馬上可以開工，位子扣掉舊的還在用的
    S['oldw'] = {**{(id(S['jw']), k): w for k, w in (S.get('jw') or {}).items() if isinstance(w, dict) and w.get('cur')}, **{k: w for k, w in (S.get('oldw') or {}).items() if w.get('cur')}}
    S['job'] = dict(S['job'], run=False, stop=False, cur='', pct=0, paused=False, n=0, ws=[], msg='' if TK else '更新好了，接著看', stop_t=0)


def oldies():
    """更新前的那一份還在看的幾支."""
    o = S.get('oldw')
    if not o: return []
    L = [w for w in list(o.values()) if w.get('cur')]
    if not L: S['oldw'] = {}
    return L


def _hcfg(E):
    h = dict((_cfg(E).get('helper') or {}))
    h.setdefault('on', False); h.setdefault('master', ''); h.setdefault('key', ''); h.setdefault('name', os.environ.get('COMPUTERNAME') or 'helper')
    h.setdefault('tmp', ''); h.setdefault('lite', True); h.setdefault('par', 2)   # V0.7.95 同時算幾支
    return h


def htmp(E):
    t = _hcfg(E).get('tmp') or ''
    d = Path(t) if t else Path(E.data) / 'dance_h'
    try: d.mkdir(parents=True, exist_ok=True)
    except Exception: d = Path(E.data) / 'dance_h'; d.mkdir(parents=True, exist_ok=True)
    return d


def set_hpar(E, who, par):
    """V0.8.61 在主電腦（手機）直接調幫手同時算幾支：下一次幫手打招呼就照做（不用跑去那台設定）."""
    c = _cfg(E); P = dict(c.get('hpars') or {}); P[str(who)] = [max(0, min(HMAX, int(par))), time.time()]; c['hpars'] = P; E.cfg.set('dance', c)
    return {'ok': True, 'message': f"已送出：{lab(who)} 同時算 {'🧠 智能' if int(par) == 0 else str(par) + ' 支'}（幾秒內生效）"}


def helper_setup(E, **kw):
    c = _cfg(E); h = _hcfg(E)
    for k in ('on', 'master', 'key', 'name', 'tmp', 'lite'):
        if kw.get(k) is not None: h[k] = kw[k] if k in ('on', 'lite') else str(kw[k]).strip()
    if kw.get('par') is not None:
        h['par'] = max(0, min(HMAX, int(kw['par'])))                            # V0.8.61 幫手最多 20 支；0＝🧠 智能
        if h['par'] == 0:                                                       # 重新找甜蜜點：從上次甜蜜點少一支開始往上加（不用再從 2 支試起）
            old = (h.get('sweet') or {}).get('n'); h.pop('sweet', None)
            ATH.update(t0=0, start=max(2, int(old) - 1) if old else 2)
    c['helper'] = h; E.cfg.set('dance', c)
    if h['on']: helper_start(E)
    else: HS['stop'] = True; HS['upd'] = False
    return {'ok': True}


def _hcall(E, a, body=None, timeout=60):
    import urllib.request
    h = _hcfg(E); u = h['master'].rstrip('/') + '/api/dhelp'
    b = dict(body or {}); b['a'] = a
    rq = urllib.request.Request(u, data=json.dumps(b).encode('utf-8'), headers={'Content-Type': 'application/json', 'X-DH-Key': h['key'], 'X-DH-Who': h['name']})
    with urllib.request.urlopen(rq, timeout=timeout) as r: return json.loads(r.read().decode('utf-8'))


def _probe(E, mb=24):
    """V0.8.34 從主電腦抓 24 MB 看要幾秒：≥ 20 MB/s＝同一個區網（直接傳原檔）；慢＝外網（請主電腦先轉 480p）."""
    import urllib.request
    HS['net_t'] = time.time()
    try:
        h = _hcfg(E); rq = urllib.request.Request(h['master'].rstrip('/') + f'/api/dhelp?a=probe&mb={mb}', headers={'X-DH-Key': h['key'], 'X-DH-Who': h['name']})
        t0 = time.time(); n = 0
        with urllib.request.urlopen(rq, timeout=60) as r:
            while True:
                b = r.read(1 << 20)
                if not b: break
                n += len(b)
        dt = max(0.05, time.time() - t0); HS['net'] = round(n / dt / 1048576, 1) if n > 1048576 else None
        # V0.8.59 同時在下載好幾支時，量到的只是「剩下的那一點」→ 誤判外網。改成：也看這台網卡現在總共收多少、來回時間多短
        rx = float((SY.get('now') or {}).get('rx') or 0)
        if HS['net'] is not None and rx > HS['net']: HS['net'] = round(rx, 1)
        R_ = []
        for _ in range(3):
            q = urllib.request.Request(h['master'].rstrip('/') + '/api/dhelp?a=probe&mb=0', headers={'X-DH-Key': h['key'], 'X-DH-Who': h['name']})
            t1 = time.time()
            with urllib.request.urlopen(q, timeout=20) as r: r.read()
            R_.append((time.time() - t1) * 1000)
        HS['rtt'] = round(min(R_), 1)
    except Exception: HS['net'] = None


def helper_start(E):
    if TK: return                                                               # V0.9.22 交給 TikLive：不再當幫手
    if HS['run'] or time.time() - HS.get('stop_t', 0) < 45: return            # 剛叫舊線程停：等它睡醒自己結束再開
    HS.update(run=True, stop=False, upd=False, msg='連主電腦…')
    threading.Thread(target=_helper_bg, args=(E,), daemon=True).start()


# ---------------------------------------------------------------- V0.7.87 幫手儀表板：CPU／記憶體／顯示卡／網路／溫度＋每支影片流程花在哪、瓶頸在哪
SY = S.setdefault('sys', {'run': False, 'now': {}, 'net': None, 'ctemp': None, 'ct_t': 0, 'ct_bad': False})
TL = S.setdefault('tl', [])                                                     # 最近幾支的流程時間


def _netstat():
    try:
        r = subprocess.run(['netstat', '-e'], capture_output=True, timeout=10, creationflags=NOWIN)
        for ln in (r.stdout or b'').decode('mbcs' if os.name == 'nt' else 'utf-8', 'ignore').splitlines():
            n = re.findall(r'\d{4,}', ln)
            if len(n) == 2: return int(n[0]), int(n[1])
    except Exception: pass
    return None


def _cpu_temp():
    if os.name != 'nt' or SY['ct_bad']: return None
    try:
        r = subprocess.run(['powershell', '-NoProfile', '-Command', '(Get-CimInstance -Namespace root/wmi -ClassName MSAcpi_ThermalZoneTemperature -ErrorAction Stop | Select-Object -First 1).CurrentTemperature'],
                           capture_output=True, timeout=20, creationflags=NOWIN)
        v = float((r.stdout or b'').decode('ascii', 'ignore').strip() or 0)
        if v > 0: return round(v / 10 - 273.15)
    except Exception: pass
    SY['ct_bad'] = True; return None                                            # Windows 不給（多半要系統管理員）就不再試


def _sys_bg(E):
    try:
        while S.get('gen') is GEN and (time.time() - SY.get('want', 0) < 120 or HS.get('run') or S['job'].get('run') or PXJ):   # 有人在看、或正在做事就一直記
            P = getattr(E, 'perf', None); g = (getattr(P, 'gpu', None) or {}) if P else {}
            n = _netstat(); now = time.time(); rx = tx = None
            if n and SY['net']:
                dt = max(0.5, now - SY['net'][2]); rx = max(0, (n[0] - SY['net'][0]) / dt / 1048576); tx = max(0, (n[1] - SY['net'][1]) / dt / 1048576)
            if n: SY['net'] = (n[0], n[1], now)
            if now - SY['ct_t'] > 60: SY['ct_t'] = now; SY['ctemp'] = _cpu_temp()
            X = {'cpu': round(getattr(P, 'cpu', 0) or 0), 'ram': round(getattr(P, 'ram', 0) or 0), 'gpu': g.get('util'), 'enc': g.get('enc'), 'dec': g.get('dec'),
                 'gt': g.get('temp'), 'vram': round(g['mem'] * 100 / g['mem_t']) if g.get('mem_t') else None, 'ct': SY['ctemp'],
                 'rx': round(rx, 2) if rx is not None else None, 'tx': round(tx, 2) if tx is not None else None, 'gname': g.get('name', '')}
            if getattr(P, 'gpus', None): X['gpus'] = [{'n': u['short'], 'gpu': u['util'], 'enc': u['enc'], 'dec': u['dec'], 'gt': u['temp'], 'vram': round(u['mem'] * 100 / u['mem_t']) if u.get('mem_t') else None} for u in P.gpus]   # V0.9.12 兩張卡各一份
            SY['now'] = X
            SY['k'] = SY.get('k', 0) + 1
            if SY['k'] % 10 == 1: perf_log(E, 'sys', X)
            if SY['k'] % 20 == 1 and not _hcfg(E).get('on'): hsy_add(E, os.environ.get('COMPUTERNAME') or '本機', X)   # V0.8.43 主電腦自己也每分鐘記顯示卡用量（每小時統計要比 3060／4080）                         # V0.7.88 每 30 秒記一筆（之後看什麼時候做了什麼、溫度怎麼變）
            for A in list((HS.get('accs') or {}).values()):                     # 正在算（沒在喘口氣）的時候累計，算完平均
                if HS['sc'].get('on') and not HS.get('paused'):
                    A['n'] += 1
                    for k in ('cpu', 'ram', 'gpu', 'gt', 'ct'):
                        if X.get(k) is not None: A[k] = A.get(k, 0) + X[k]; A[k + '_n'] = A.get(k + '_n', 0) + 1
            time.sleep(3)
    finally:
        SY['run'] = False


def perf_log(E, kind, D):
    """記到 Data/dance/效能紀錄_YYYY-MM.csv：時間、哪一種、這台在做什麼、數值（Excel 打得開）."""
    try:
        d = Path(E.data) / 'dance'; d.mkdir(parents=True, exist_ok=True); f = d / f"效能紀錄_{time.strftime('%Y-%m')}.csv"
        new = not f.exists()
        doing = ('AI 看' if HS['sc'].get('on') or S['job'].get('run') else '') + ('・轉 480p×%d' % len(PXJ) if PXJ else '') + ('・下載' if (HS.get('dl') or {}).get('on') else '')
        with open(f, 'a', encoding='utf-8-sig' if new else 'utf-8') as o:
            if new: o.write('時間,種類,在做什麼,效能上限,轉檔佔,CPU%,記憶體%,顯卡%,編碼%,解碼%,顯卡記憶體%,顯卡溫度,CPU溫度,網路下MB/s,網路上MB/s,大小MB,傳秒,排隊秒,閒等秒,算秒,說明\n')
            c = _cfg(E); g = lambda k: '' if D.get(k) is None else D.get(k)
            o.write(','.join(str(x) for x in [time.strftime('%Y-%m-%d %H:%M:%S'), kind, doing, c.get('cap'), c.get('pxcap'), g('cpu'), g('ram'), g('gpu'), g('enc'), g('dec'), g('vram'), g('gt'), g('ct'), g('rx'), g('tx'),
                                              round(D['z'] / 1048576) if D.get('z') else '', g('dl'), g('q'), g('idle'), g('scan'), str(D.get('why', '')).replace(',', '，')]) + '\n')
    except Exception: pass


def sys_now(E):
    SY['want'] = time.time()
    if not SY['run']: SY['run'] = True; threading.Thread(target=_sys_bg, args=(E,), daemon=True).start()
    return SY['now']


def diag(E):
    """看最近幾支：時間花在哪、為什麼排隊、瓶頸是什麼."""
    L = TL[-6:]; X = SY['now'] or {}; cap = ai_cap(E)
    if not L: return {'who': '', 'why': '還在收集（算完幾支才看得出來）'}
    idle = sum(x.get('idle', 0) for x in L); sc = sum(x.get('scan', 0) for x in L) or 1
    if idle > sc * 0.25:                                                         # AI 常常在等影片
        if HS.get('none_t', 0) > idle * 0.5: return {'who': '主電腦', 'why': '這台 AI 常常閒著等：主電腦（3060）轉 480p 跟不上'}
        return {'who': '傳輸', 'why': '這台 AI 常常閒著等：影片傳過來太慢（看網路或下載限速）'}
    def avg(k):
        v = [x[k] for x in L if x.get(k) is not None]; return sum(v) / len(v) if v else None
    g, c, gt, ct, ram = avg('gpu'), avg('cpu'), avg('gt'), avg('ct'), X.get('ram')
    if (gt or 0) >= 83 or (ct or 0) >= 95: return {'who': '溫度', 'why': f"太熱可能在降速（顯示卡 {round(gt or 0)}°、CPU {ct if ct is not None else '—'}°）：墊高散熱、清灰塵"}
    if (ram or 0) >= 90: return {'who': '記憶體', 'why': f'記憶體快滿了（{ram}%）：關掉其他程式'}
    if cap < 100: return {'who': '份量', 'why': f'現在分到 {cap}%：AI 每段會休息（要改到效能調度）'}
    if (g or 0) >= 85: return {'who': '顯示卡', 'why': f'顯示卡已經跑滿（平均 {round(g)}%）：這就是這台的極限'}
    if (c or 0) >= 90: return {'who': 'CPU', 'why': f'CPU 跑滿（平均 {round(c)}%），顯示卡只有 {round(g or 0)}%：CPU 拖住了'}
    return {'who': 'AI', 'why': f"顯示卡 {round(g or 0)}%、CPU {round(c or 0)}%，都沒跑滿：AI 本身就是這個速度"}


def wifi_ssid(sec=30):
    """這台現在連的 Wi-Fi 名稱；沒有無線網卡（插網路線）回 None；查不到回 ''."""
    if os.name != 'nt': return None
    c = S.setdefault('wifi', {})
    if time.time() - c.get('t', 0) < sec: return c.get('v')
    v = ''
    try:
        r = subprocess.run(['netsh', 'wlan', 'show', 'interfaces'], capture_output=True, timeout=15, creationflags=NOWIN, stdin=subprocess.DEVNULL)
        o = r.stdout.decode('mbcs', 'ignore')
        if not o.strip() or 'There is no wireless interface' in o or '沒有無線介面' in o or r.returncode != 0: v = None
        else:
            for ln in o.splitlines():
                k_, _, val = ln.partition(':')
                if k_.strip().upper() == 'SSID': v = val.strip(); break
    except Exception: v = ''
    c.update(t=time.time(), v=v); return v


def bulk_here(E, b):
    """幫手這邊：(現在可以大量傳嗎, 說明)。主電腦開了 → 看 Wi-Fi 對不對；不對就試著連過去（5 分鐘最多一次）."""
    if not (b or {}).get('on'): return False, ''
    want = str(b.get('ssid') or '').strip(); cur = wifi_ssid(6)                    # V0.9.05 大量傳輸開著：6 秒看一次 Wi-Fi（換到公司網路馬上降回 1 MB/s）
    if not want: return True, '🚚 大量傳輸中'
    if cur is None and os.name != 'nt': return True, '🚚 大量傳輸中'                     # 不是 Windows（測試用）：查不到 Wi-Fi
    # V0.8.93 使用者說：只有 3GS_Golden（吃到飽、很快）才大量傳；公司網路（其他 Wi-Fi、插網路線）一律照平常 1 MB/s
    if cur == want: return True, f'🚚 大量傳輸中（Wi-Fi {want}）'
    c = S.setdefault('wifi', {})
    if time.time() - c.get('try', 0) > 300:
        c['try'] = time.time()
        try: subprocess.run(['netsh', 'wlan', 'connect', f'name={want}'], capture_output=True, timeout=20, creationflags=NOWIN, stdin=subprocess.DEVNULL); c['t'] = 0
        except Exception: pass
    return False, f'⚠ 大量傳輸先暫停（照平常 1 MB/s）：這台連的是「{cur or "（沒連 Wi-Fi／插網路線）"}」，不是「{want}」（正在試著連過去）'


def held_bytes(d):
    n = z = 0
    try:
        for x in d.iterdir():
            if x.name.startswith('sc_') and not x.name.endswith('.json'):
                try: z += x.stat().st_size; n += 1
                except OSError: pass
    except OSError: pass
    return n, z


def _helper_bg(E):
    """V0.7.51 邊傳邊算：一條線負責下載（最多先載好 1 支），一條線負責算；等著算的那支也會一直跟主電腦說「我還在」，不會被收回."""
    import queue
    d = htmp(E)
    QQ = queue.Queue(maxsize=100000); held = {}   # V0.8.92 支數上限改在下面判斷（平常 50 支；大量傳輸看 GB）   # V0.7.76 幫手先傳好最多 50 支排著（使用者要的）                                      # held：拿到、還沒算完的 {p: t}
    keep = set(); pend = []
    for j in sorted(d.glob('sc_*.json')):                                       # V0.8.35 重開／熱更新：上次傳好、還沒算的直接接著算（以前全部刪掉、排隊的 18 支一下子不見又要重傳）
        try:
            t = json.loads(j.read_text(encoding='utf-8')); f = Path(str(j)[:-5])
            if t.get('part'):                                                    # V0.8.82 下載到一半（更新、重開打斷）：留著，等一下從斷掉的地方接著傳
                pend.append(t); held[t['p']] = time.time(); keep |= {f.name, j.name}
            elif f.exists() and f.stat().st_size == t.get('z'):
                t['_t0'] = t['_t1'] = time.time(); QQ.put_nowait((t, t['p'], f)); held[t['p']] = time.time(); keep |= {f.name, j.name}
        except Exception: pass
    for x in list(d.iterdir()):                                                  # 上次沒刪乾淨的暫存
        if x.name.startswith('sc_') and x.name not in keep:
            try: x.unlink()
            except Exception: pass
    if keep: HS['msg'] = f'接著算上次傳好的 {QQ.qsize()} 支' + (f'，{len(pend)} 支接著傳' if pend else ''); HS['wait'] = QQ.qsize()
    live = lambda: not HS['stop'] and _hcfg(E)['on'] and S.get('gen') is GEN

    def beat():                                                                 # 每分鐘：手上每一支都跟主電腦說「我還在」
        while live():
            for p in list(held):
                x_ = (HS.get('scs') or {}).get(p); sc_ = x_ is not None          # V0.7.80 告訴主電腦：這支是正在算的（其他是排隊中）
                try: HS['mpx'] = _hcall(E, 'prog', {'p': p, 'pct': x_['pct'] if sc_ else 0, 'scan': sc_, 'msg': HS['msg'], 'sys': sys_now(E), 'diag': diag(E)}, 20).get('px') or HS.get('mpx')
                except Exception: pass
            for _ in range(60):
                if not live(): return
                time.sleep(1)

    def getter():
        import urllib.request, urllib.parse
        while live():
            if not exe(E):
                if not S['inst']['run']: install(E, True)
                HS['msg'] = '先裝 AI…'; time.sleep(20); continue
            if not ensure_ff(E): HS['msg'] = f"這台沒有 FFmpeg，30 秒後再試：{S['inst'].get('msg', '')}"[:220]; time.sleep(30); continue   # V0.7.65 直接寫出下載失敗的原因
            try:
                ver = ''
                try: ver = str(E.version)
                except Exception: pass
                if time.time() - HS.get('net_t', 0) > (600 if float(HS.get('net') or 0) >= NET_FAST else 1800):   # V0.8.34 量跟主電腦的網路速度（區網 10 分鐘一次、外網 30 分鐘一次）
                    _probe(E, 4)
                    if float(HS.get('net') or 0) >= 8: _probe(E, 24)               # 看起來快：再抓大一點量準一點（外網只花 4 MB）
                b_ = HS.get('bulk') or {}; bok, bmsg = bulk_here(E, b_); HS['bulk_on'] = bok
                hn, hz = held_bytes(d); HS['held'] = (hn, hz)
                try: import shutil; fg = shutil.disk_usage(str(d)).free / 1e9
                except Exception: fg = 999
                hr = _hcall(E, 'hello', {'bulk_ok': bok, 'bulk_msg': bmsg, 'held_gb': round(hz / 1e9, 1), 'held_n': hn, 'ssid': wifi_ssid(), 'free_gb': round(fg, 1), 'net': HS.get('net'), 'rtt': HS.get('rtt'), 'par': hpar(E), 'smart': _hcfg(E).get('par') == 0, 'tune': ATH.get('msg') if _hcfg(E).get('par') == 0 else '', 'cap': _cfg(E).get('cap'), 'ver': ver, 'msg': HS['msg'], 'spd': spd_view(), 'sys': sys_now(E), 'diag': diag(E), 'qn': QQ.qsize(), 'hold': list(held)[:300]}); HS['mspd'] = hr.get('spd'); HS['mpx'] = hr.get('px'); HS['amax'] = hr.get('amax') or HS.get('amax')
                sp_ = hr.get('setpar')                                          # V0.8.61 在主電腦（手機）調了這台同時算幾支 → 這台照做
                if sp_ and sp_[1] != _hcfg(E).get('setpar_t'): h_ = _hcfg(E); h_['setpar_t'] = sp_[1]; c_ = _cfg(E); c_['helper'] = h_; E.cfg.set('dance', c_); helper_setup(E, par=sp_[0])
                HS['mleft'] = hr.get('left') or HS.get('mleft')
                if hr.get('bulk') is not None: HS['bulk'] = hr['bulk']
                if not pend:                                                    # V0.8.92 存夠了就先不拿：平常 50 支；大量傳輸存到設定的 GB（硬碟剩不到 20 GB 也停）
                    lim_n = max(1, int(_hcfg(E).get('pre') or 50)); gb_ = float((HS.get('bulk') or {}).get('gb') or 180)
                    full = (hz >= gb_ * 1e9 or fg < 20) if bok else (QQ.qsize() >= lim_n)
                    if full:
                        HS['msg'] = (f'🚚 已經存了 {hz / 1e9:.0f} GB（{hn} 支），到 {gb_:.0f} GB 先停，邊算邊消化' if bok and hz >= gb_ * 1e9 else f'硬碟只剩 {fg:.0f} GB：先不傳' if bok else f'先存好 {QQ.qsize()} 支在排隊，算掉一些再拿') + ('' if bok or not bmsg else '・' + bmsg)
                        time.sleep(15); continue
                t = dict(pend.pop(0), ok=True) if pend else _hcall(E, 'take')      # V0.8.82 上次傳到一半的先接著傳（不用跟主電腦再要）
            except Exception as ex:
                HS['msg'] = f'連不到主電腦：{ex}'[:160]; time.sleep(30); continue
            if not t.get('ok'): HS['msg'] = t.get('message') or '主電腦不給'; time.sleep(30); continue
            if t.get('none'):
                if not HS['sc']['on']: HS['msg'] = '主電腦沒有要算的，等等再問'
                HS['none_t'] = HS.get('none_t', 0) + 30; time.sleep(30); continue
            p = t['p']; held[p] = time.time(); f = d / ('sc_' + t['id'] + os.path.splitext(t['n'])[1])
            try:
                got = f.stat().st_size if f.exists() else 0; HS['dl'] = {'z': t['z'], 'got': got, 'on': True}; t['_t0'] = time.time()
                if got < t['z']:
                    try: Path(str(f) + '.json').write_text(json.dumps(dict({k: v for k, v in t.items() if not k.startswith('_') and k != 'ok'}, part=True), ensure_ascii=False), encoding='utf-8')   # V0.8.82 傳到一半被打斷也知道是哪支
                    except Exception: pass
                while got < t['z'] and live():
                    h = _hcfg(E)
                    rq = urllib.request.Request(h['master'].rstrip('/') + '/api/dhelp?' + urllib.parse.urlencode({'a': 'get', 'p': p}),
                                                headers={'X-DH-Key': h['key'], 'X-DH-Who': h['name'], 'Range': f'bytes={got}-'})
                    try:
                        with urllib.request.urlopen(rq, timeout=120) as r, open(f, 'ab') as o:
                            tq = time.time(); gq = 0
                            while live():
                                b = r.read(1 << 18)
                                if not b: break
                                tw_ = time.time(); o.write(b); got += len(b); HS['dl']['got'] = got; HS['bytes'] += len(b); gq += len(b)
                                mb = 0 if HS.get('bulk_on') else float(_cfg(E).get('dlmb') or 0)   # V0.8.92 大量傳輸不限速；平常照設定（預設 1 MB/s，區網原檔也一樣）   # V0.7.77 下載限速 MB/s（0＝不限）；V0.8.34 區網傳原檔不限速
                                if time.time() - tw_ > 0.5: time.sleep(3)          # V0.9.21 🐢 寫不進去＝硬碟撐不住：歇一下
                                if mb > 0:
                                    w = gq / (mb * 1048576) - (time.time() - tq)
                                    if w > 0: time.sleep(min(w, 5))
                    except Exception as ex:                                     # 斷線：等一下接著下載
                        HS['msg'] = f'傳輸中斷，10 秒後接著傳（{ex}）'[:160]; time.sleep(10)
                HS['dl']['on'] = False
                if not live(): break
                if f.stat().st_size != t['z']: raise RuntimeError('下載不完整')
                t['_t1'] = time.time(); HS['wait'] = QQ.qsize() + 1
                try: Path(str(f) + '.json').write_text(json.dumps({k: v for k, v in t.items() if not k.startswith('_') and k not in ('ok', 'part')}, ensure_ascii=False), encoding='utf-8')   # V0.8.35 記下這支是哪個（重開／熱更新後直接接著算，不用重傳）
                except Exception: pass
                while live():
                    try: QQ.put((t, p, f), timeout=5); break
                    except queue.Full: pass
                HS['wait'] = QQ.qsize()
            except Exception as ex:
                HS['dl']['on'] = False; held.pop(p, None); HS['msg'] = f'下載沒成功：{ex}'[:200]
                try: _hcall(E, 'fail', {'p': p, 'err': str(ex)[:200]})
                except Exception: pass
                try: f.unlink()
                except Exception: pass
                time.sleep(10)

    threading.Thread(target=beat, daemon=True).start(); threading.Thread(target=getter, daemon=True).start()
    AGAIN = []; SCS = HS['scs'] = {}; ACC = HS['accs'] = {}                                  # V0.7.95 同時算幾支（預設 2）：一支在等 CPU 時另一支用顯示卡，顯示卡比較跑得滿

    def agg():
        L = list(SCS.values())
        HS['sc'] = {'z': sum(x['z'] for x in L), 'pct': round(sum(x['pct'] for x in L) / len(L), 1) if L else 0, 'on': bool(L), 'n': len(L)}
        HS['cur'] = '、'.join(x['n'] for x in L)

    def worker(wid):
        ti = time.time()
        while live():
            if wid >= hpar(E): time.sleep(5); continue                         # 設定改小：多出來的這條先休息
            if _brain(): turn_wait_dance()                                      # V0.8.01 這台也在跑 AI 大腦：輪流
            if AGAIN: t, p, f = AGAIN.pop()                                     # V0.9.10 🚦 剛才讓出顯示卡的那支：先看它
            else:
                try: t, p, f = QQ.get(timeout=5)
                except queue.Empty: continue
            _sc_gate(); keep = False
            if not live(): AGAIN.append((t, p, f)); break
            ts = time.time(); ACC[wid] = {'n': 0}; HS['none_t'] = HS.get('none_t', 0) * 0.8
            HS['wait'] = QQ.qsize(); SCS[p] = {'z': t['z'], 'pct': 0, 'n': t['n']}; agg()

            class _J(dict):                                                     # _scan 回報進度：記在 HS（畫面看得到）
                def __getitem__(s_, k): return (HS['stop'] and not HS.get('upd')) if k == 'stop' else dict.__getitem__(s_, k)

                def __setitem__(s_, k, v):
                    dict.__setitem__(s_, k, v)
                    if k == 'pct':
                        if p in SCS: SCS[p]['pct'] = v
                        agg(); HS['pct'] = HS['sc']['pct']
                    elif k in ('msg', 'paused'): HS[k] = v
            try:
                J = _J(stop=False, _i=wid); J.get = lambda k, d=None: J['stop'] if k == 'stop' else dict.get(J, k, d); t0_ = time.time(); R = _scan(E, str(f), J); R.pop('src', None); spd_add(R.get('dur'), t['z'], time.time() - t0_)
                if R.get('dur'): FDH.append((time.time(), float(R['dur']), t0_)); del FDH[:-2000]
                try: _tune(E, ATH, FDH, lambda: _hcfg(E).get('par', 2), _sweet_h(E), lab(''), HMAX)
                except Exception: pass
                turn_after_dance(time.time() - t0_); slot_add(E, R.get('dur'), time.time() - t0_)
                R['_hw'] = {'dl': round(t['_t1'] - t['_t0'], 1) if t.get('_t1') and t.get('_t0') else None, 'q': round(t0_ - t['_t1'], 1) if t.get('_t1') else None, 'scan': round(time.time() - t0_, 1), 'z': t['z']}   # V0.8.22 這台：下載、排隊、AI 各花幾秒
                rr = _hcall(E, 'done', {'p': p, 'r': R}, 300)
                if not rr.get('ok'): raise RuntimeError(rr.get('message') or '主電腦沒收')
                HS['done'] += 1; HS['msg'] = '✔ 算完一支（結果已傳回主電腦）'
            except GiveUp: keep = True; AGAIN.append((t, p, f))
            except SystemExit:
                break
            except Exception as ex:
                HS['msg'] = f'這支沒算成：{ex}'[:200]
                try: _hcall(E, 'fail', {'p': p, 'err': str(ex)[:200]})
                except Exception: pass
                time.sleep(5)
            finally:
                A = ACC.pop(wid, None) or {}; te = time.time()
                rec = {'i': HS['done'], 'z': t['z'], 'dl': round(t.get('_t1', ts) - t.get('_t0', ts)), 'q': round(ts - t.get('_t1', ts)), 'idle': round(max(0, ts - ti)), 'scan': round(te - ts)}
                for k in ('cpu', 'ram', 'gpu', 'gt', 'ct'):
                    if A.get(k + '_n'): rec[k] = round(A[k] / A[k + '_n'])
                TL.append(rec); del TL[:-20]; ti = te
                perf_log(E, '一支', dict(rec, why=(diag(E) or {}).get('why', '')))
                SCS.pop(p, None); agg()
                if not keep: held.pop(p, None)
                for x_ in () if keep else (f, Path(str(f) + '.json')):          # 幫手這邊不留檔（不占空間）
                    try: x_.unlink()
                    except Exception: pass

    try:
        W = [threading.Thread(target=worker, args=(k,), daemon=True) for k in range(HMAX)]
        for w in W: w.start(); time.sleep(3)                                    # 錯開一點，不要同時載入 AI
        for w in W: w.join()
    finally:
        HS['run'] = False
        keep_ = S.get('gen') is not GEN or (_hcfg(E)['on'] and not HS.get('paused'))   # V0.8.35 熱更新／重開：傳好的留著給新版接著算；真的關掉幫手才還給主電腦
        while AGAIN or not QQ.empty():                                          # 先載好、還沒算的
            try:
                t, p, f = AGAIN.pop() if AGAIN else QQ.get_nowait()
                if keep_: continue
                _hcall(E, 'fail', {'p': p, 'err': '幫手停了'}, 10)
                for x_ in (f, Path(str(f) + '.json')):
                    try: x_.unlink()
                    except Exception: pass
            except Exception: pass


def lite_state(E):
    """幫手小視窗用：不給檔名，只給大小和進度."""
    h = _hcfg(E); dl = HS.get('dl') or {}; sc = HS.get('sc') or {}
    return {'hand': hand_view(E), 'on': h['on'], 'run': HS['run'], 'msg': HS['msg'], 'done': HS['done'], 'wait': HS.get('wait', 0), 'paused': HS.get('paused', False),
            'dl': {'on': bool(dl.get('on')), 'z': dl.get('z', 0), 'got': dl.get('got', 0)}, 'sc': {'on': bool(sc.get('on')), 'z': sc.get('z', 0), 'pct': sc.get('pct', 0), 'n': sc.get('n', 1 if sc.get('on') else 0)},
            'tmp': str(htmp(E)), 'cap': _cfg(E).get('cap'), 'par': h.get('par', 2), 'tune': (ATH.get('msg') or f'🧠 智能：現在 {hpar(E)} 支') if h.get('par') == 0 else '', 'sweet': h.get('sweet'), 'spd': spd_view(), 'mspd': HS.get('mspd'), 'mpx': HS.get('mpx'), 'ai': bool(exe(E)), 'inst': {k: S['inst'].get(k) for k in ('run', 'msg', 'pct')},
            'sys': sys_now(E), 'tl': TL[-8:], 'diag': diag(E) if h['on'] else None, 'slots': slot_view(E), 'mleft': HS.get('mleft'), 'eta_d': eta_days(E, (HS.get('mleft') or {}).get('n')), 'net': HS.get('net'), 'netf': NET_FAST}


_RC = S.setdefault('rc', {})                                                    # V0.7.54 結果摘要快取（結果檔沒變就不重讀；AI 的結果檔很大，手機一直問會讓整個程式變慢）
_LC = S.setdefault('lc', {'t': 0, 'k': None, 'L': []})


def _list_cached(E):
    c = _cfg(E); k = (c['src'], c['out'])
    if _LC['k'] == k and time.time() - _LC['t'] < 20: return _LC['L']
    L = list_src(E); _LC.update(t=time.time(), k=k, L=L); return L


def _summary(rp):
    try: mt = rp.stat().st_mtime
    except Exception: return None
    c = _RC.get(str(rp))
    if c and c[0] == mt and '_t' in c[1]: return c[1]
    try: R = json.loads(rp.read_text(encoding='utf-8'))
    except Exception: return None
    sm = {k: R.get(k) for k in ('_segs', '_out', '_err', '_cut_err', 'dur', '_by', '_like', '_fav', '_part', '_fix', '_sm')}
    sm['_t'] = R.get('_t') or mt                                                 # V0.8.54 做好的時間（主播清單紅色數字要用；以前漏掉 → 數字永遠是 0）
    _RC[str(rp)] = (mt, sm); return sm


R_WHO = re.compile(r'^(.+?)[\s_\-]+(20\d{2})[-_.]?(\d{2})[-_.]?(\d{2})')                # V0.7.90 名字＝日期前面那段：「名字-20260111」「名字_20251130」「Screenrecorder-2025-10-30」都認


def who_of(name):
    """V0.7.60 主播名字＝檔名裡「-20260111」那個日期前面整段（特殊符號照留）；沒有這種日期 → 空（歸「其他」）."""
    m = R_WHO.match(os.path.splitext(name)[0])
    return (m.group(1).strip(), f'{m.group(2)}-{m.group(3)}-{m.group(4)}') if m else ('', '')


_SEP = ' _-.・|｜~～·•,，、!！?？#＃@（）()[]【】「」'


def _cp(a, b):
    n = 0
    for x, y in zip(a, b):
        if x != y: break
        n += 1
    return n


def _cjk(t): return sum(1 for ch in t if ord(ch) > 0x2E80) * 2 >= len(t)


def who_merge(names):
    """V0.8.07 同一個主播被拆成很多個：有一段時期檔名是「名字＋當天標題＋日期」→ 前面大致一樣就當同一個.
    規則：短的名字是長的開頭（中間接符號或空白）就併；或兩個開頭一樣的字夠多（中文 ≥4 字、英文 ≥6 字）就併成那段共同開頭."""
    U = sorted({n for n in names if n}, key=len); ck = hash(tuple(U)); C_ = S.setdefault('wm', {})   # V0.8.24 名字一樣就用上次算好的（每 2 秒畫面都會問）
    if C_.get('k') == ck: return C_['v']
    M = {}
    for n in U:
        best = None
        for c in set(M.values()):
            k = _cp(c, n)
            if k == len(c) and k >= 2 and (k == len(n) or n[k] in _SEP or k >= 3): best = c; break   # 已經有純名字（或已併好的開頭）
        if not best:
            for o in U:
                if o == n or o in M and M[o] != o: continue
                k = _cp(o, n); pre = n[:k].rstrip(_SEP)
                if len(pre) >= (4 if _cjk(pre) else 6) and k < len(n): best = pre; break
        M[n] = best or n
        if best and best not in M: M[best] = best
    for n in U:                                                                  # 併到後來才出現的更短開頭
        c = M[n]
        while M.get(c, c) != c: c = M[c]
        M[n] = c
    C_['k'] = ck; C_['v'] = M
    return M


def lab(n):
    """V0.7.80 電腦名稱 → 使用者叫的名字（3060／4080／1060）."""
    t = str(n or '').upper()
    if t in ('', '本機'): t = (os.environ.get('COMPUTERNAME') or '').upper()
    for k, keys in (('3060', ('3060', 'THE_TOWER')), ('4080', ('4080', 'LAPTOP-ACTDRP6N')), ('1060', ('1060', 'DESKTOP-797CHJD'))):
        if any(x in t for x in keys): return k
    return str(n or '本機')


DLP = S.setdefault('dlp', {})                                                   # V0.7.84 {幫手: {'n', 'got', 'z', 't'}} 主電腦這邊看傳到哪


def dl_prog(who, p, got, z):
    o = DLP.get(who) or {}; now = time.time()
    if o.get('n') == os.path.basename(p) and got >= o.get('got', 0): dd = got - o.get('got', 0)
    else: dd = 0
    R_ = S.setdefault('dlr', {}).setdefault(who, []); R_.append((now, dd)); del R_[:-4000]   # V0.8.95 傳輸速度（最近 60 秒）
    DLP[who] = {'n': os.path.basename(p), 'got': got, 'z': z, 't': now}


def px_gb(E):
    """480p 暫存資料夾總共多大（60 秒算一次）."""
    C = S.get('pxgb')
    if C and time.time() - C[0] < 60: return C[1]
    try: z = round(sum(f.stat().st_size for f in pxdir(E).glob('*') if f.is_file()) / 1e9, 1)
    except Exception: z = None
    S['pxgb'] = (time.time(), z); return z


def _use(E):
    """跳舞、AI 大腦、轉 480p 現在各用多少顯示卡（跟「誰在用」同一份數字）."""
    try:
        import vs_who; v = vs_who.view(E)
        return {c['k']: max(c['gpu'], c['enc'], c['dec']) for c in v['cards'] if c['k'] in ('dance', 'b2', 'px')} if v['ready'] else None
    except Exception: return None


ERRS = (('卡住 2 分鐘', 'AI 看到一半沒反應'), ('看太久', '太長了，看超過 6 小時'), ('moov atom', '影片沒錄完（檔案不完整）'), ('Invalid data', '檔案壞了'), ('轉 480p 失敗', '轉不出 480p（多半是壞檔）'), ('memory', '顯示卡或電腦記憶體不夠'),
        ('Dml', '顯示卡出錯'), ('onnxruntime', '顯示卡出錯'), ('No such file', '檔案不見了'), ('Permission', '沒有權限讀這個檔'), ('No space', '硬碟滿了'), ('AI 沒跑完', 'AI 中途關掉了'))


def plain(er):
    """錯誤改成白話；原本的字留在後面（短）."""
    er = str(er or '')
    if not er: return ''
    w = next((v for k, v in ERRS if k in er), '')
    return f'{w}（{er[:80]}）' if w and not er.startswith(w) else er


def dash(E):
    """V0.8.95 📊 跳舞精華儀表板：還沒轉 480p／轉中／轉好等著傳／傳輸中／已在 4080 排隊／AI 在看，各多少、多快、預計多久（看完的不算）."""
    now = time.time(); left_brief(E); Z = dict(_LB.get('L') or {}); me = lab('')
    gb = lambda z: round(z / 1e9, 2)
    with S['lock']:
        PXc = dict(PX); Qc = dict(Q); J_ = dict(PXJ)
    PXc = {p: x for p, x in PXc.items() if p in Z}                              # 看完的不算
    ready = [p for p in PXc if (Qc.get(p) or {}).get('who') == RSV]
    given = [p for p in Z if (Qc.get(p) or {}).get('who') not in (None, RSV, '本機') and now - (Qc.get(p) or {}).get('t', 0) < LEASE and (Qc.get(p) or {}).get('who') in HL]
    conv = [p for p in J_ if p in Z]
    loc = [w for w in list((S.get('jw') or {}).values()) if isinstance(w, dict) and w.get('cur')]
    rest = [p for p in Z if p not in PXc and p not in J_ and p not in given]
    pxz = lambda p: (os.path.getsize(PXc[p]) if p in PXc and os.path.exists(PXc[p]) else 0)
    R_ = [x for x in S.get('pxr', []) if now - x[0] < 1800]                    # 轉 480p 速度：最近 30 分鐘
    if len(R_) < 3: R_ = [x for x in S.get('pxr', []) if now - x[0] < 3600]
    if R_:
        t0 = min(x[0] - x[2] for x in R_); el = max(60.0, now - t0); pbps = sum(x[1] for x in R_) / el; pph = len(R_) / el * 3600
    else: pbps = pph = 0
    px_on = int(_cfg(E).get('pxcap') or 0) > 0 and not all_direct(E)
    rz = sum(Z[p] for p in rest)
    H = []; ai_bps = 0.0; xs = 0.0
    for k, h in sorted(HL.items()):
        if now - h.get('seen', 0) > 300: continue
        d_ = DLP.get(k) or {}; dr = [x for x in S.get('dlr', {}).get(k, []) if now - x[0] < 60]
        sp = sum(x[1] for x in dr) / 60 if dr else 0
        scans = [n for n, v in (h.get('scans') or {}).items() if now - v[1] < 150]
        hs = h.get('spd') or {}; ai_bps += float(hs.get('mb') or 0) * 1e6; xs += float(hs.get('x') or 0)
        H.append({'name': lab(k), 'on': now - h.get('seen', 0) < 90, 'held_n': h.get('held_n'), 'held_gb': h.get('held_gb'), 'free_gb': h.get('free_gb'), 'ssid': h.get('ssid'),
                  'bulk_ok': h.get('bulk_ok'), 'bulk_msg': h.get('bulk_msg') or '', 'scan_n': len(scans), 'par': h.get('par'), 'smart': bool(h.get('smart')),
                  'x': hs.get('x'), 'mb': hs.get('mb'), 'win': hs.get('win'),
                  'dl': {'n': d_.get('n'), 'got': d_.get('got'), 'z': d_.get('z'), 'bps': round(sp), 'on': bool(d_ and now - d_.get('t', 0) < 15)},
                  'given': sum(1 for p in given if (Qc.get(p) or {}).get('who') == k), 'up_lim': up_rate(E, k)})
    ls = spd_view() if loc else None
    if ls: ai_bps += float(ls.get('mb') or 0) * 1e6; xs += float(ls.get('x') or 0)
    tz = sum(Z.values())
    sp_ = [x for x in SPD if x[0] > 0 and x[1] > 0]                             # 還剩幾小時的片：用這台看過的原片「每 byte 幾秒」推（沒有就先當 3 Mbps）
    spb = (sum(x[0] for x in sp_) / sum(x[1] for x in sp_)) if len(sp_) >= 3 else 8 / 3e6; est = len(sp_) < 3
    lsec = tz * spb
    return {'ok': True, 't': now, 'me': me, 'bulk': _cfg(E)['bulk'], 'pxall': _cfg(E).get('pxall', True), 'px_on': px_on,
            'left': {'n': len(Z), 'gb': gb(tz)},
            'rest': {'n': len(rest), 'gb': gb(rz), 'eta': int(rz / pbps) if pbps > 0 and px_on else 0},
            'conv': {'n': len(conv), 'pct': round(sum(J_[p].get('pct', 0) for p in conv) / len(conv)) if conv else 0, 'mbps': round(pbps / 1e6, 2), 'per_h': round(pph, 1), 'free': PXS.get('free'), 'msg': PXS.get('msg') or ''},
            'ready': {'n': len(ready), 'gb': gb(sum(pxz(p) for p in ready)), 'src_gb': gb(sum(Z[p] for p in ready))},
            'given': {'n': len(given)}, 'sq': sq_min(), 'pxgb': px_gb(E), 'badn': bad_count(E), 'back': back_brief(E), 'use': _use(E),
            'helpers': H,
            'local': {'n': len(loc), 'x': (ls or {}).get('x'), 'mb': (ls or {}).get('mb'), 'on': _cfg(E).get('local', True) is not False},
            'ai': {'x': round(xs, 2), 'mbps': round(ai_bps / 1e6, 2), 'left_h': round(lsec / 3600, 1), 'est': est, 'eta': int(lsec / xs) if xs > 0 else 0}}


def active_view():
    """V0.7.80 正在做的：3060 轉 480p、3060 AI 在看、送去幫手（排隊／在算），每支一筆."""
    A = {}; me = lab('')
    for x in list(PXJ.values()): A[x['n']] = {'n': x['n'], 'who': me, 'what': '轉 480p', 'pct': x.get('pct', 0), 'k': 0}
    J = S['job']
    for w in [w for w in list((S.get('jw') or {}).values()) if isinstance(w, dict) and w.get('cur')] or ([J] if J.get('run') and J.get('cur') else []):   # V0.8.50 本機好幾條線各一筆
        A[w['cur']] = {'n': w['cur'], 'who': me, 'what': 'AI 看', 'pct': w.get('pct', 0), 'k': 1, 'via': '💽 本機'}
    now = time.time()
    for p, q in list(Q.items()):
        n = os.path.basename(p)
        if n in A or now - q.get('t', 0) >= LEASE: continue
        j_ = JR.get(p) or {}; via = {'lan': '🌐 區網原檔', 'orig': '📦 原檔'}.get(j_.get('via')) or ('🔵 480p' if j_.get('px0') or p in PX else '')   # V0.8.51 怎麼傳的
        if q['who'] == RSV: A[n] = {'n': n, 'who': me, 'what': '轉好 480p，等幫手拿', 'pct': 100, 'k': 3}; continue
        if q['who'] in ('本機', RSV) or q['who'] == me: continue
        h = HL.get(q['who']) or {}
        d_ = DLP.get(q['who']) or {}
        sx = (h.get('scans') or {}).get(n)
        if sx and now - sx[1] < 150: A[n] = {'n': n, 'who': lab(q['who']), 'what': 'AI 看', 'pct': sx[0], 'k': 1, 'via': via}
        elif h.get('cur') == n: A[n] = {'n': n, 'who': lab(q['who']), 'what': 'AI 看', 'pct': h.get('pct', 0), 'k': 1, 'via': via}
        elif d_.get('n') == n and d_.get('got', 0) < d_.get('z', 0) and now - d_.get('t', 0) < 60: A[n] = {'n': n, 'who': lab(q['who']), 'what': f"傳送中 {round(d_['got'] / 1048576)}／{round(d_['z'] / 1048576)} MB", 'pct': d_['got'] * 100 / max(1, d_['z']), 'k': 1, 'via': via}
        else: A[n] = {'n': n, 'who': lab(q['who']), 'what': '已送去，排隊中', 'pct': 0, 'k': 2, 'via': via}
    V = sorted(A.values(), key=lambda x: (x['k'], x['n'])); out = []; cnt = {}
    for x in V:                                                                  # V0.8.13 畫面也交錯：同一個主播不要排一長串
        w = _who_key(x['n']); x['_o'] = cnt.get((x['k'], w), 0); cnt[(x['k'], w)] = x['_o'] + 1
    return [{k: v for k, v in x.items() if k != '_o'} for x in sorted(V, key=lambda x: (x['k'], x['_o'], x['n']))]


class _Dirs:
    """V0.9.11 檔案在不在、多大：一個資料夾只問硬碟一次（以前每支影片問 5 次）."""
    def __init__(self): self.d = {}

    def st(self, p):
        a, b = os.path.split(p); D = self.d.get(a)
        if D is None:
            D = self.d[a] = {}
            try:
                with os.scandir(a or '.') as it:
                    for x in it:
                        try: s = x.stat(); D[os.path.normcase(x.name)] = (s.st_size, s.st_mtime)
                        except OSError: pass
            except OSError: pass
        return D.get(os.path.normcase(b))


def _res_fast(E, p, C, jd):
    """跟 _res_path 一樣，用上面那份；對不到再照原本的方式問一次（剛寫好的檔，資料夾裡的時間可能慢一點）."""
    s = C.st(p)
    if s:
        n = hashlib.sha1(f'{os.path.abspath(p).lower()}|{s[0]}|{int(s[1])}'.encode('utf-8', 'replace')).hexdigest()[:20] + '.json'
        if C.st(os.path.join(jd, n)): return jd / n
    rp = _res_path(E, p); return rp if rp and rp.exists() else None


def _res_f(E): return Path(E.data) / 'dance_list.json'


def _res_save(E, R, src):
    """V0.9.11 清單存一份：下次開程式先用它，馬上有畫面（5 分鐘最多存一次）."""
    if len(R) <= 60 or time.time() - S.get('resv', 0) < 300: return
    S['resv'] = time.time()
    try: f = _res_f(E); t = f.with_suffix('.tmp'); t.write_text(json.dumps({'v': 1, 'src': src, 'R': R}, ensure_ascii=False), encoding='utf-8'); os.replace(t, f)
    except Exception: pass


def results(E):
    """每支影片：看了沒、幾段跳舞、多長、精華檔在哪."""
    out = []; C = _Dirs(); jd = Path(jdir(E)); O = _ov(E) if TK else {}
    for p in _list_cached(E):
        rp = _res_fast(E, p, C, jd); R = _summary(rp) if rp else None
        if R is not None and O and rp.stem in O: R = dict(R, **O[rp.stem])
        sg = (R or {}).get('_segs') or []
        z = (C.st(p) or (0,))[0]; o = (R or {}).get('_out') or ''; os_ = C.st(o) if o else None
        w_, dy = who_of(os.path.basename(p))
        out.append({'p': p, 'n': os.path.basename(p), 'who': w_, 'day': dy, 'z': z, 'st': 'todo' if R is None else ('err' if R.get('_err') or R.get('_cut_err') else ('dance' if sg else 'none')),
                    'err': plain((R or {}).get('_err') or (R or {}).get('_cut_err')), 'dur': (R or {}).get('dur') or 0, 'segs': sg, 'dl': round(sum(b - a for a, b, _ in sg), 1),
                    'out': o if os_ else '', 'oz': os_[0] if os_ else 0, 'like': bool((R or {}).get('_like')), 'fav': bool((R or {}).get('_fav')),
                    'by': lab((R or {}).get('_by')) if R else '', 'part': (R or {}).get('_part') or 0, 'ft': (R or {}).get('_t') or 0, 'sm': bool((R or {}).get('_sm'))})   # V0.7.78 哪台算的（比對 3060／4080）、後段壞掉只算前面幾秒
    try:
        WM = who_merge([r['who'] for r in out])
        for r in out: r['who0'] = r['who']; r['who'] = WM.get(r['who'], r['who'])
    except Exception: pass
    return out


def _res_bg(E, src):
    t = S.get('rest')
    if t is not None and t.is_alive(): return
    def go():
        C0 = S.get('resc'); R = results(E)
        if S.get('resc') is C0: S['resc'] = (time.time(), R, src); _res_save(E, R, src)   # 中途按了什麼（清掉了）：這份不算，下次重看
    S['rest'] = threading.Thread(target=go, name='VsDanceList', daemon=True); S['rest'].start()


def state(E):
    c = _cfg(E); I = S['inst']; J = S['job']
    if S.get('resc') is None and c['src'] and not S.get('resl'):                 # V0.9.11 剛開程式：先給上次存的清單（馬上有畫面），背景重看
        S['resl'] = True
        try:
            j_ = json.loads(_res_f(E).read_text(encoding='utf-8'))
            if j_.get('v') == 1 and j_.get('src') == c['src'] and j_.get('R'): S['resc'] = (0.0, j_['R'], c['src'])
        except Exception: pass
    C_ = S.get('resc')                                                           # V0.9.05 每一支都要看好幾個檔在不在：幾千支時 4 秒內不重看（按了什麼就馬上重看）
    if C_ and C_[2] == c['src'] and len(C_[1]) > 60:                              # V0.9.08 先給上次的（馬上有畫面），超過 4 秒的在背景重看，下一次更新就是新的
        R = [dict(r) for r in C_[1]]
        if time.time() - C_[0] >= 4: _res_bg(E, c['src'])
    else: R = results(E) if c['src'] else []; S['resc'] = (time.time(), [dict(r) for r in R], c['src'])
    c = dict(c); c.pop('key', None)
    LV = dict(c.get('lv') or {})
    for r in R:                                                                  # V0.8.07 拆開時設過的等級，併成同一個主播後照樣帶過去
        if r.get('who0') and r['who0'] != r['who'] and r['who0'] in LV and r['who'] not in LV: LV[r['who']] = LV[r['who0']]
    SN = _seen(E)                                                                # V0.8.52 看過的精華（連播只放沒看過的）＋每位主播上次點開的時間（清單上的數字）
    for r in R:
        if r.get('out') and os.path.basename(r['out']) in SN: r['sn'] = 1
    sml = sum(1 for r in R if r.get('out') and not r.get('sm'))
    if sml and c.get('smooth') and not SMQ.get('run'): smooth_kick(E)
    return {'ok': True, 'hand': hand_view(E), 'cfg': c, 'spd': spd_view(), 'lv': LV, 'opn': _opened(E), 'sm': {'left': sml, 'on': bool(c.get('smooth')), 'run': SMQ.get('run'), 'msg': SMQ.get('msg'), 'done': SMQ.get('done')}, 'key': key(E), 'helpers': helpers_view(), 'hcfg': {k: v for k, v in _hcfg(E).items() if k != 'key'} | {'key_set': bool(_hcfg(E)['key'])},
            'hs': {k: HS.get(k) for k in ('run', 'msg', 'cur', 'pct', 'done', 'paused')}, 'lite': lite_state(E), 'installed': bool(exe(E)), 'fast': fast_state(E), 'inst': {k: I.get(k) for k in ('run', 'msg', 'pct')}, 'job': {k: J.get(k) for k in ('run', 'msg', 'cur', 'pct', 'done', 'total', 'paused', 'ws')},
            'px': {'run': PXS.get('run'), 'jobs': [{'n': x['n'], 'pct': x.get('pct', 0), 'sec': round(time.time() - x.get('t', time.time())), 'z': x.get('z', 0)} for x in list(PXJ.values())], 'ready': sum(1 for p in PX if (Q.get(p) or {}).get('who') == RSV), 'done': PXS.get('done', 0), 'aicap': ai_cap(E), 'busy': helpers_busy()},
            'active': active_view(), 'me': lab(''), 'at': {'n': AT.get('n'), 'msg': AT.get('msg')} if c.get('lpar') == 0 else None, 'sweet': E.cfg.get('dance_sweet'), 'ph': per_hour(), 'phz': per_hour_gb(), 'sys': sys_now(E), 'tly': tl_share() if not (_sched() and _sched().resp()) else None, 'aicap': ai_cap(E), 'sb': sb_view(E),
            'rows': R, 'sum': {'n': len(R), 'done': sum(1 for r in R if r['st'] != 'todo'), 'dance': sum(1 for r in R if r['st'] == 'dance'), 'z': sum(r['z'] for r in R), 'oz': sum(r['oz'] for r in R)}}


def kick(E):
    try: sys_now(E); sb_start(E); av_prewarm(E, 30)                              # V0.7.98 順便先做 30 張頭像；V0.7.88 背景一直記效能紀錄；V0.7.93 跟 TikLive 共用上限
    except Exception: pass
    """程式開著每幾分鐘叫一次：設定好了、AI 裝好了、有還沒看的 → 自己開始（使用者要的：全自動）."""
    if TK: hand_start(E); return                                                 # V0.9.22 交給 TikLive：不再自己開始、不當幫手；只顧著把交接單出好
    c = _cfg(E)
    try:
        if E.boot_left() > 0: return                                            # V0.8.25 剛開程式：先等 2 分鐘（或按「現在開始」）
    except Exception: pass
    if _hcfg(E)['on'] and not HS['run']: helper_start(E)                       # 這台是幫手電腦
    if not c.get('auto') or not c['src'] or not c['out'] or S['job']['run'] or S['inst']['run']: return
    if not exe(E): install(E, True); return
    if any(not (_res_path(E, p) or Path('/nonexist')).exists() for p in list_src(E)): start(E)


def _edit_res(E, p, fn):
    rp = _res_path(E, p)
    if not rp or not rp.exists(): return None
    with FIN:
        R = json.loads(rp.read_text(encoding='utf-8'))
        if frozen(E):                                                            # V0.9.22 交接以後結果檔不能再改：改的那幾欄另外記（看的時候合起來）
            O = _ov(E); R.update(O.get(rp.stem) or {}); b = {k: json.dumps(v, sort_keys=True, ensure_ascii=False) for k, v in R.items() if k[:1] == '_'}; fn(R)
            d = {k: v for k, v in R.items() if k[:1] == '_' and b.get(k) != json.dumps(v, sort_keys=True, ensure_ascii=False)}
            if d: O[rp.stem] = dict(O.get(rp.stem) or {}, **d); _ov_save(E)
            return R
        fn(R); rp.write_text(json.dumps(R, ensure_ascii=False), encoding='utf-8')
    return R


SMQ = S.setdefault('smq', {'run': False, 'cur': '', 'done': 0, 'err': 0, 'msg': ''})


def _smooth_file(E, src):
    """V0.8.57 精華轉成「拖起來很順」的版本：H.264、每 0.4 秒一張完整畫面（拖時間軸不用等）、聲音 AAC、檔頭在前面.
    先用顯示卡的編碼晶片（NVENC，不太搶 AI），不行才用 CPU；寫好才換掉舊的."""
    tmp = src + '.sm.mp4'
    base = [E.ff, '-hide_banner', '-loglevel', 'error', '-y', '-i', src, '-map', '0:v:0', '-map', '0:a?']
    tail = ['-g', '12', '-keyint_min', '12', '-bf', '0', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', tmp]
    for vc in (['-c:v', 'h264_nvenc', '-preset', 'p4', '-rc', 'vbr', '-cq', '23', '-b:v', '0'], ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '21']):
        ek_, eg_ = _ffenv('smooth') if 'h264_nvenc' in vc else ({}, ''); tk_ = _gon('smooth', eg_)
        try:
            pr = subprocess.Popen(base + vc + tail, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=NOWIN | (0x00004000 if os.name == 'nt' else 0), **ek_); _who('smooth', pr.pid)   # V0.8.97 改成拿得到程式編號的開法（📟 誰在用 CPU／GPU 要分得出來）
            SMQ['pr'] = pr; rc = None; n_ = 0                                     # V0.9.27 🚦 被效能調度停在原地的時間不算
            while rc is None and n_ < 3600:
                try: rc = pr.wait(5)
                except subprocess.TimeoutExpired: C_ = _sched(); n_ += 0 if C_ is not None and pr.pid in C_.S.get('fz', {}) else 5
            if rc is None: pr.kill(); pr.wait(30); rc = -9
            if rc == 0 and os.path.exists(tmp) and os.path.getsize(tmp) > 10000: os.replace(tmp, src); return True
        except Exception: pass
        finally: _goff(tk_)
        try: os.remove(tmp)
        except OSError: pass
    return False


def smooth_left(E):
    return [r for r in results(E) if r.get('out') and not r.get('sm')]


def _smooth_bg(E):
    """一支一支轉（只用一條，不跟 AI 搶太多）；轉完在結果檔記 _sm；新剪好的也會排進來."""
    SMQ.update(run=True, msg='開始轉')
    try:
        while _cfg(E).get('smooth') and not SMQ.get('stop') and S.get('gen') is GEN:   # V0.9.06 熱更新：做完手上這支就換新的一份接手
            L = smooth_left(E)
            if not L: SMQ.update(cur='', msg=f"都轉好了（這次 {SMQ['done']} 支）"); break
            C_ = _sched(); w_ = C_.bgw('smooth', True) if C_ is not None else ''
            if w_: SMQ['msg'] = w_; time.sleep(3); continue
            r = L[0]; SMQ['cur'] = r['n']; SMQ['left'] = len(L); SMQ['msg'] = f"轉順滑版：{os.path.basename(r['out'])}（還有 {len(L)} 支）"
            t_ = time.time(); ok = _smooth_file(E, r['out']); r_ = gw_ratio(E, 'smooth')
            if 0 < r_ < 1: SMQ['msg'] = f'⏳ 分數比較低，休息一下（{round(r_ * 100)}%）'; time.sleep(min(900, (time.time() - t_) * (1 / r_ - 1)))
            if ok: _edit_res(E, r['p'], lambda R: R.__setitem__('_sm', 1)); SMQ['done'] += 1
            else:
                SMQ['err'] += 1; _edit_res(E, r['p'], lambda R: R.__setitem__('_sm', -1))   # 轉不了：先跳過，不要卡在同一支
    except Exception as ex: SMQ['msg'] = f'轉檔出錯：{ex}'[:120]
    finally: SMQ.update(run=False, cur='')


def smooth_go(E):
    c = _cfg(E); c['smooth'] = True; E.cfg.set('dance', c); SMQ['stop'] = False   # 按過一次＝以後剪好的都直接轉
    if not SMQ.get('run'): threading.Thread(target=_smooth_bg, args=(E,), name='DanceSmooth', daemon=True).start()
    return {'ok': True, 'message': f'🎞 開始把 {len(smooth_left(E))} 支精華轉成順滑版（一支一支來，用顯示卡的編碼晶片）；以後剪好的也會自動轉'}


def smooth_kick(E):
    if _cfg(E).get('smooth') and not SMQ.get('run') and not SMQ.get('stop'): threading.Thread(target=_smooth_bg, args=(E,), name='DanceSmooth', daemon=True).start()


def _seen(E):
    return set(E.cfg.get('dance_seen') or [])


def seen_add(E, outs):
    L = list(E.cfg.get('dance_seen') or []); S_ = set(L)
    for o in outs or []:
        b = os.path.basename(str(o))
        if b and b not in S_: L.append(b); S_.add(b)
    E.cfg.set('dance_seen', L[-50000:]); return {'ok': True}


def seen_clear(E, outs):
    X = {os.path.basename(str(o)) for o in outs or []}
    E.cfg.set('dance_seen', [b for b in (E.cfg.get('dance_seen') or []) if b not in X]); return {'ok': True}


def _opened(E):
    """{主播: 上次點開的時間}；'_0'＝這個功能開始的時間（以前的不算新的）."""
    O = dict(E.cfg.get('dance_open') or {})
    if '_0' not in O: O['_0'] = time.time(); E.cfg.set('dance_open', O)
    return O


def open_who(E, who):
    O = _opened(E); O[str(who)] = time.time(); E.cfg.set('dance_open', O); return {'ok': True, 'opn': O}


def set_level(E, who, g):
    c = _cfg(E); L = dict(c.get('lv') or {})
    if g: L[who] = g
    else: L.pop(who, None)
    c['lv'] = L; E.cfg.set('dance', c); return {'ok': True}


def feedback(E, p, k, t=None):
    """V0.9.13 🚩 使用者說「這段不是跳舞」（t＝精華裡第幾秒）或「有漏掉的」：記在這支的結果和 Data/dance/回報.jsonl，之後調準度用；不會動到影片."""
    if k not in ('extra', 'miss') or not file_ok(E, p): return {'ok': False, 'message': '找不到這支'}
    r = {'t': round(time.time()), 'k': k, 'f': os.path.basename(p)}
    def f(R):
        if k == 'extra':
            x = float(t or 0); a = 0.0
            for s in R.get('_segs') or []:
                if a <= x < a + (s[1] - s[0]) + 0.01: r['seg'] = [s[0], s[1]]; break
                a += s[1] - s[0]
        R.setdefault('_fb', []).append({x: r[x] for x in ('t', 'k', 'seg') if x in r}); del R['_fb'][:-20]
    if not _edit_res(E, p, f): return {'ok': False, 'message': '這支沒有結果'}
    try:
        with open(jdir(E) / '回報.jsonl', 'a', encoding='utf-8') as o: o.write(json.dumps(r, ensure_ascii=False) + '\n')
    except Exception: pass
    return {'ok': True, 'message': '記下來了，之後調整 AI 會用到' + (f"（{_mmss(r['seg'][0])}～{_mmss(r['seg'][1])} 不是跳舞）" if r.get('seg') else '')}


def _mmss(s): s = int(s); return f'{s // 60}:{s % 60:02d}'


def mark(E, p, like=None, fav=None):
    """V0.7.59 👍 讚、⭐ 最愛（記在這支的結果裡）."""
    if not file_ok(E, p): return {'ok': False, 'message': '找不到這支'}
    def f(R):
        if like is not None: R['_like'] = bool(like)
        if fav is not None: R['_fav'] = bool(fav)
    return {'ok': bool(_edit_res(E, p, f))}


def trash(E, p, what='hl'):
    """V0.7.59 🗑：不直接刪，搬到「精華放哪」裡的 _待刪除（自己確認後再刪）. what＝hl 精華／orig 原片／both."""
    c = _cfg(E); p = file_ok(E, p)
    if not p or not c['out']: return {'ok': False, 'message': '找不到這支'}
    if what in ('orig', 'both') and frozen(E): return {'ok': False, 'message': '原片已經交給 TikLive 管：這裡不能搬（精華可以丟）'}      # V0.9.22
    rp = _res_path(E, p); R = json.loads(rp.read_text(encoding='utf-8')) if rp and rp.exists() else {}
    td = os.path.join(c['out'], '_待刪除'); os.makedirs(td, exist_ok=True); moved = []
    def mv(f):
        if f and os.path.isfile(f):
            d = os.path.join(td, os.path.basename(f)); b, e = os.path.splitext(d); n = 2
            while os.path.exists(d): d = f'{b} ({n}){e}'; n += 1
            vs_gentle.move(f, d); moved.append(os.path.basename(f))
    try:
        if what in ('hl', 'both'): mv(R.get('_out'))
        if what in ('orig', 'both'):
            if rp and rp.exists():                                              # 原片搬走前，結果也跟著換 key（不然會被當成新影片再看一次）
                with FIN: R['_trashed'] = True; rp.write_text(json.dumps(R, ensure_ascii=False), encoding='utf-8')
            mv(p)
    except Exception as ex: return {'ok': False, 'message': f'搬不動：{ex}'}
    _LC['t'] = 0
    return {'ok': True, 'message': f'已移到「_待刪除」：{len(moved)} 個（確認沒問題再自己刪）'}


AVS = threading.Semaphore(2)                                                    # V0.7.98 頭像一次最多做 2 張（不搶效能）


def avatar(E, p, make=True, big=False):
    """V0.7.98 主播頭像：精華影片第 3 秒的一張小圖（160×160 JPG），做過就存在 Data/dance/av，下次直接給；做不出來不存（下次再試）."""
    p = file_ok(E, p)
    if not p: return None
    try: st = os.stat(p)
    except Exception: return None
    d = jdir(E) / 'av'; d.mkdir(exist_ok=True)
    f = d / (hashlib.sha1(f"{p}|{st.st_size}|{int(st.st_mtime)}".encode('utf-8', 'replace')).hexdigest()[:20] + ('_b' if big else '') + '.jpg')   # V0.8.11 big＝直的小卡縮圖（看得到當天衣服）
    if f.exists() and f.stat().st_size > 500: return f.read_bytes()
    if not make or not getattr(E, 'ff', None): return None
    with AVS:
        if f.exists() and f.stat().st_size > 500: return f.read_bytes()
        tmp = str(f) + '.part.jpg'
        for ss in ('3', '0.5', '0'):
            try:
                subprocess.run([E.ff, '-hide_banner', '-loglevel', 'error', '-y', '-ss', ss, '-i', p, '-frames:v', '1', '-vf', 'scale=-2:480' if big else 'scale=160:160:force_original_aspect_ratio=increase,crop=160:160', '-q:v', '5', tmp],
                               capture_output=True, timeout=60, creationflags=NOWIN)
                if os.path.exists(tmp) and os.path.getsize(tmp) > 500: os.replace(tmp, f); return f.read_bytes()
            except Exception: pass
        try: os.remove(tmp)
        except Exception: pass
    return None


def av_prewarm(E, n=300):
    """背景先把頭像做好（每個主播最新那支精華），之後打開主播清單就不用等."""
    try:
        seen = set(); k = 0
        for r in results(E)[::-1]:
            if not r.get('out') or r.get('st') != 'dance': continue
            u = r.get('who') or ''
            if u in seen: continue
            seen.add(u)
            if avatar(E, r['out'], make=False) is None: avatar(E, r['out']); k += 1
            if k >= n: break
    except Exception: pass


def file_ok(E, p):
    """手機播放：只給設定裡兩個資料夾底下的影片."""
    c = _cfg(E); p = os.path.abspath(p or '')
    for root in (c['src'], c['out']):
        if root and os.path.normcase(p).startswith(os.path.normcase(os.path.abspath(root)) + os.sep) and os.path.isfile(p): return p
    return None


def modes_api(E, op='view', **kw):
    """手機／電腦畫面用：這台是幫手 → 問主電腦；是主電腦 → 自己算."""
    h = _hcfg(E)
    if h.get('on') and h.get('master'):
        try: return dict(_hcall(E, 'mode', dict(kw, op=op), 30), remote=True)
        except Exception as ex: return {'ok': False, 'message': f'連不到主電腦：{ex}'[:160], 'modes': MODES, 'rows': []}
    if op == 'hours': return hours_view(E, kw.get('days') or 1)
    if op == 'add': mode_add(E, kw.get('m') or '其他', kw.get('t'), kw.get('note') or '', kw.get('e'), kw.get('pc'))
    elif op == 'upd': mode_upd(E, kw.get('old') or 0, kw.get('m'), kw.get('t'), kw.get('note'), kw.get('e'), kw.get('pc'))
    elif op == 'del': mode_del(E, kw.get('t') or 0)
    return dict(mode_view(E), ok=True)


def work_ctl(E, c, a='stop'):
    """V0.8.25 後台懸浮窗：每一件正在用顯示卡／CPU 的事都能直接停."""
    if c in ('dance', 'all'): S['job']['stop'] = True
    if c in ('helper', 'all'): helper_setup(E, on=False)
    if c in ('px', 'all'):
        c_ = _cfg(E); c_['pxcap'] = 0; E.cfg.set('dance', c_)
    if c in ('brain', 'brain2', 'all'):                                                   # V0.8.75 🧠 AI 大腦 2.0 停
        try:
            import vs_brain2, vs_lab2; vs_lab2.stop(E); vs_brain2.job_stop(E, '在後台按了「全部停」' if c == 'all' else '在後台按了停')
        except Exception: pass
    if c in ('smooth', 'all'): SMQ['stop'] = True                                 # V0.8.62 轉順滑版先停（主播清單按「一鍵轉檔」再接著轉）
    if c in ('conv', 'thumb'): E.bg_set_pause(c, True, '後台')
    if c == 'all': E.bg_all(True)
    return {'ok': True, 'message': {'dance': '💃 跳舞精華停了（要再開：跳舞頁按開始）', 'helper': '🤝 這台先不當幫手了（幫手小視窗按「開始幫忙」恢復）',
                                    'px': '🔵 不再轉 480p 給幫手（跳舞頁效能那條拉回來就恢復）', 'brain': '🧠 AI 大腦停了', 'brain2': '🧠 AI 大腦 2.0 停了（要再開：AI 大腦 2.0 按開始）', 'smooth': '🎞 轉順滑版先停（主播清單按「一鍵轉檔」接著轉）', 'conv': '轉檔暫停', 'thumb': '預覽圖暫停',
                                    'all': '⏸ 全部停了：背景工作暫停、跳舞停、AI 大腦停、不當幫手、不轉 480p'}.get(c, '好')}
