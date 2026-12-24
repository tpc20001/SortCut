"""📱 手機頁每個工具頁真的開一次（V0.9.07）：有任何 JavaScript 錯誤＝沒過.
自己跑：python3.11 tools/t_web.py　（開一個空的引擎＋手機網頁伺服器，再叫下面的瀏覽器去看）
雲端：ui_smoke.py 在 Windows 上開好主視窗和伺服器後，叫 python tools/t_web.py <網址> <PIN 檔>"""
import faulthandler, json, os, re, subprocess, sys, tempfile, time
faulthandler.enable()
from pathlib import Path
APP = Path(__file__).resolve().parent.parent / 'app'; sys.path.insert(0, str(APP))


def keys():
    s = (APP / 'vs_webpage.py').read_text(encoding='utf-8'); i = s.index('const TOOLS='); t = s[i:s.index('\nconst ADV=', i)]
    K = ['tool/' + k for k in dict.fromkeys(re.findall(r"\['([a-z0-9]+)','[^']{1,4}','", t))]; return ['home', 'explore', 'cut', 'tools', 'set', 'tool/adv'] + K


def visit(url, pin, only=None):
    from playwright.sync_api import sync_playwright
    bad = []; cur = ['開頭']
    with sync_playwright() as p:
        try: b = p.chromium.launch()
        except Exception: b = p.chromium.launch(channel='msedge')
        print('  瀏覽器', b.version, flush=True)
        pg = b.new_context(viewport={'width': 390, 'height': 844}).new_page(); pg.on('pageerror', lambda e: bad.append(f'{cur[0]}：{e}'[:400])); pg.on('dialog', lambda d: d.dismiss())
        pg.on('requestfailed', lambda r: print('  沒連到', r.url[:80], r.failure, flush=True)); pg.goto(url); print('  打開了', flush=True); pg.wait_for_selector('#pin', timeout=60000); pg.wait_for_timeout(1000); pg.fill('#pin', pin); pg.keyboard.press('Enter')
        try: pg.wait_for_selector('#pin', state='detached', timeout=40000)       # 雲端的電腦慢：等久一點
        except Exception: return ['登入沒成功：' + pg.inner_text('body')[:300]] + bad
        pg.wait_for_timeout(1500)
        for k in only or keys():
            cur[0] = k; n = len(bad); pg.evaluate(f"location.hash={json.dumps(k)}"); pg.wait_for_timeout(1300); t = len(pg.inner_text('body')); print('  ✔' if len(bad) == n else '  ✖', k, t, '字', flush=True)
            if t < 30: bad.append(f'{k}：整頁是空的')
        if only:                                                                 # V0.9.12 兩張卡的資料：效能小視窗也打開看
            cur[0] = '效能小視窗'; pg.evaluate("sysPopOpen('pf')"); pg.wait_for_timeout(3000); assert '1080 Ti' in pg.inner_text('#sysPop'), '效能小視窗沒有第二張卡'; print('  ✔ 效能小視窗', flush=True)
        b.close()
    return bad


def serve():
    """空的引擎＋伺服器（不開電腦版畫面）."""
    os.environ['VIDEOSIFT_SELFTEST'] = '1'; os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
    try: from PySide6.QtGui import QGuiApplication; global QA; QA = QGuiApplication([])     # 手機圖示要畫字：沒有這個，PySide6 會整個程式關掉
    except ImportError: pass
    import core, vs_web as W
    r = Path(tempfile.mkdtemp())
    for d in ('Data', 'LOG', 'UPDATE'): (r / d).mkdir()
    E = core.Engine(r, version='0.0.00'); return E, W


def start(E, W, S, port=8597):
    pin = W.rand_hex(5); E.cfg.set('web_pin_salt', 'x'); E.cfg.set('web_pin_hash', W.pin_hash(pin, 'x')); assert S.start(port), S.err
    f = Path(tempfile.mkdtemp()) / 'p'; f.write_text(pin); return f'http://127.0.0.1:{port}/', str(f)


if __name__ == '__main__':
    if len(sys.argv) > 2:
        B = visit(sys.argv[1], Path(sys.argv[2]).read_text(), sys.argv[3:]); print('\n'.join(['✖ ' + x for x in B]) or 'WEB OK', flush=True); sys.exit(1 if B else 0)
    E, W = serve(); S = W.WebServer(lambda: E, lambda: None, lambda fn: fn(), lambda: None, '0.0.00'); u, f = start(E, W, S); print('  伺服器開了', flush=True)
    r = subprocess.run([os.environ.get('PWPY') or sys.executable, __file__, u, f]).returncode;
    if r == 0:                                                                   # V0.9.12 再用「兩張卡」的資料開一次有顯示卡的頁
        import vs_gpus as G; mk = lambda i, g, n, d: {'id': g, 'i': i, 'name': 'NVIDIA GeForce ' + n, 'short': n[4:], 'mem_t': 12288, 'bus': i, 'arch': 'ampere', 'caps': {'hevc_b': d, 'nvenc': 1, 'av1_enc': False}, 'dml': i, 'luid': f'L{i}', 'disp': d}
        C2 = [mk(0, 'a', 'RTX 3060', True), mk(1, 'b', 'GTX 1080 Ti', False)]; U2 = [dict(c, util=40, enc=1, dec=2, mem=5000, temp=66, nenc=0) for c in C2]; G.cards = lambda fresh=False: [dict(c) for c in C2]; G.use = lambda age=0: [dict(u) for u in U2]
        type(E.perf).gpus = property(lambda s: [dict(u) for u in U2], lambda s, v: None); type(E.perf).gpu = property(lambda s: dict(U2[0]), lambda s, v: None); E.cfg.set('gpu2', {'on': True})
        print('  兩張卡的資料', flush=True); r = subprocess.run([os.environ.get('PWPY') or sys.executable, __file__, u, f, 'tool/gpu2', 'tool/who', 'tool/dance', 'tool/ddash', 'tool/b2', 'tool/disp', 'tool/hz']).returncode
    print('  結束碼', r, '；伺服器', S.reqs, '個請求', S.err, flush=True); S.close(); os._exit(r)
