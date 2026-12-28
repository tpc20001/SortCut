"""🧠 AI 元件和模型（V0.8.98 起；原本是「AI 大腦 1.0／AI 找照片」，1.0 拿掉了，這裡只留 2.0 還要用的）.

SortCut 本身不裝 AI 套件（熱更新不能加），所以：
  ① 一鍵安裝：下載一份獨立的 Python 3.11（官方 embeddable zip）到 Data\\ai\\py，再用 pip 裝 onnxruntime-directml（顯示卡，不用 CUDA）、
     numpy、pillow、tokenizers. 不會動到你電腦裡別的 Python／ComfyUI.
  ② 模型：immich 放在 HuggingFace 的 CLIP／SigLIP（ONNX），放在 Data\\ai\\models\\<名字>.
AI 大腦 2.0（vs_brain2.py／vs_b2_worker.py）用這份 Python 和這些模型；建索引、搜尋都在 2.0 那邊，資料在 Data\\ai2.
1.0 的建索引、搜尋、找臉、每天自動更新都拿掉了；它留在 Data\\ai 的舊資料（ai.sqlite3、ai_th.sqlite3、vframes…）不會自己刪，要刪按 2.0 頁面下面的按鈕.
"""
import os, sys, json, time, threading, subprocess, zipfile, urllib.request, urllib.parse, shutil
from pathlib import Path

PY_VER = '3.11.9'
PY_URL = f'https://www.python.org/ftp/python/{PY_VER}/python-{PY_VER}-embed-amd64.zip'
GETPIP = 'https://bootstrap.pypa.io/get-pip.py'
PKGS = ['numpy<2.3', 'pillow', 'onnxruntime-directml', 'tokenizers<1', 'pillow-heif', 'onnx']
HF = ['https://huggingface.co', 'https://hf-mirror.com']
NO_WINDOW = 0x08000000 if os.name == 'nt' else 0
LOWPRI = 0x00004000 if os.name == 'nt' else 0                                     # BELOW_NORMAL：建索引時電腦不卡

# (名字, 顯示, 大約大小 MB, 語言, 等級, 說明)
MODELS = [   # V0.7.23 雲端實測（8 句中文全部第一名對，CPU 每秒幾張）排過
    ('XLM-Roberta-Base-ViT-B-32__laion5b_s13b_b90k', 'XLM-R 基本 B/32', 1490, '中英多語', '小', '★ 建議先用：最快（雲端 CPU 每秒 13 張），中文 8/8 對，差距也拉得開；1060 首選'),
    ('nllb-clip-large-siglip__v1', 'NLLB-SigLIP 大', 4820, '中英多語', '大', '★ 3060 最準：中文 8/8、對和錯差最多；比較慢（顯示卡建議）'),
    ('XLM-Roberta-Large-Vit-B-16Plus', 'XLM-R 大 B/16+', 2730, '中英多語', '大', '中文 8/8；速度中等'),
    ('ViT-B-16-SigLIP-i18n-256__webli', 'SigLIP 多語 B/16', 1500, '中英多語', '中', 'Google SigLIP 多語版；中文 8/8'),
    ('nllb-clip-base-siglip__v1', 'NLLB-SigLIP 基本', 2070, '中英多語', '中', '中文 8/8，但對和錯差比較少'),
    ('ViT-SO400M-16-SigLIP2-384__webli', 'SigLIP2 SO400M 384', 4580, '多語', '特大', '3060（12GB）才用：最大、最慢；中文 8/8'),
    ('ViT-B-32__openai', 'OpenAI CLIP B/32', 610, '只有英文', '小', '最小最快；要打英文（dog、christmas）'),
    ('ViT-L-14__openai', 'OpenAI CLIP L/14', 1710, '只有英文', '大', '英文準度高'),
]
FACE = ('buffalo_l', '人臉 buffalo_l', 191, '—', '中', 'insightface 的找臉＋認臉（SCRFD＋ArcFace）')
INFO = {m[0]: m for m in MODELS + [FACE]}


def _G(E):
    G = E.__dict__.get('_aiG')
    if G is None and getattr(E, 'prev', None) is not None and getattr(E.prev, '__dict__', {}).get('_aiG'):   # 熱更新：接手舊的（下載、安裝都不斷）
        G = E.__dict__['_aiG'] = E.prev.__dict__['_aiG']
    if G is None:
        G = E.__dict__['_aiG'] = {'lock': threading.RLock(), 'inst': {'run': False, 'msg': ''}, 'dl': {}, 'ev': {}, 'w': None}
    for k, v in (('inst', {'run': False, 'msg': ''}), ('dl', {}), ('ev', {})):
        if not isinstance(G.get(k), dict): G[k] = v
    return G


def adir(E):
    d = Path(E.data) / 'ai'; d.mkdir(parents=True, exist_ok=True); return d


def py_exe(E):
    o = E.cfg.get('ai_py') or ''                                                  # 測試／進階：指定別的 Python
    if o: return o
    p = adir(E) / 'py' / ('python.exe' if os.name == 'nt' else 'bin/python3')
    return str(p) if p.exists() else ''


def installed(E):
    p = py_exe(E)
    return bool(p) and (bool(E.cfg.get('ai_py')) or (adir(E) / 'py' / '.ok').exists())


def _ctx():
    try:
        from vs_cloudupd import _ctx as c; return c()
    except Exception:
        import ssl; return ssl.create_default_context()


def _get(url, dest, prog=None, timeout=60):
    """下載（可以接著下載：.part 存著，斷了下次從斷的地方繼續）."""
    dest = Path(dest); dest.parent.mkdir(parents=True, exist_ok=True); part = dest.with_name(dest.name + '.part')
    have = part.stat().st_size if part.exists() else 0
    h = {'User-Agent': 'SortCut'}
    if have: h['Range'] = f'bytes={have}-'
    with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=timeout, context=_ctx()) as r:
        if have and r.status != 206: have = 0                                     # 伺服器不給接著下載：重來
        tot = have + int(r.headers.get('Content-Length') or 0)
        with open(part, 'ab' if have else 'wb') as f:
            n = have; t = 0
            while True:
                b = r.read(1 << 20)
                if not b: break
                f.write(b); n += len(b)
                if prog and time.time() - t > 0.4: t = time.time(); prog(n, tot)
    if prog: prog(n, tot)
    os.replace(part, dest); return dest


# ------------------------------------------------------------------ ① 安裝
def install(E):
    G = _G(E); S = G['inst']
    if S.get('run'): return {'ok': False, 'message': '已經在安裝了'}
    if os.name != 'nt' and not E.cfg.get('ai_py'): return {'ok': False, 'message': '只有 Windows 能一鍵安裝'}
    S.clear(); S.update(run=True, step=0, msg='準備中…', t0=time.time(), err='')
    threading.Thread(target=_install, args=(E,), name='AiInstall', daemon=True).start()
    return {'ok': True, 'message': '開始安裝 AI 元件（約 300 MB，裝一次就好）'}


def _install(E):
    G = _G(E); S = G['inst']; d = adir(E); py = d / 'py'

    def say(step, msg): S.update(step=step, msg=msg); E.log.w('🧠 ' + msg)
    try:
        if E.cfg.get('ai_py'): say(3, '用指定的 Python：' + E.cfg.get('ai_py'))
        else:
            if not (py / 'python.exe').exists():
                say(1, f'⬇ 下載 Python {PY_VER}（約 11 MB）…')
                z = _get(PY_URL, d / 'dl' / f'python-{PY_VER}-embed-amd64.zip', lambda n, t: S.update(msg=f'⬇ 下載 Python {n / 1e6:.1f}／{t / 1e6:.1f} MB'))
                py.mkdir(parents=True, exist_ok=True)
                with zipfile.ZipFile(z) as zf: zf.extractall(py)
            for pth in py.glob('python*._pth'):                                     # 打開 site-packages（embeddable 版預設關著）
                t = pth.read_text(encoding='utf-8', errors='ignore')
                if 'import site' not in t.replace('#import site', ''): t = t.replace('#import site', 'import site')
                if 'import site' not in t: t += '\nimport site\n'
                if 'Lib\\site-packages' not in t: t = 'Lib\\site-packages\n' + t
                pth.write_text(t, encoding='utf-8')
            if not (py / 'Scripts' / 'pip.exe').exists() and not (py / 'Lib' / 'site-packages' / 'pip').exists():
                say(2, '⬇ 下載 pip…'); gp = _get(GETPIP, d / 'dl' / 'get-pip.py')
                _run(E, [str(py / 'python.exe'), str(gp), '--no-warn-script-location', '--disable-pip-version-check'], S, '裝 pip')
        say(3, '⬇ 安裝 onnxruntime-directml、numpy、pillow、tokenizers（約 250 MB）…')
        _run(E, [py_exe(E), '-m', 'pip', 'install', '--upgrade', '--no-warn-script-location', '--disable-pip-version-check', '--prefer-binary'] + PKGS, S, '安裝套件')
        try: _run(E, [py_exe(E), '-m', 'pip', 'install', '--no-warn-script-location', '--disable-pip-version-check', '--prefer-binary', 'rawpy'], S, '安裝 RAW 讀取（rawpy，可以沒有）')
        except Exception as ex: E.log.w(f'🧠 rawpy 沒裝起來（RAW 照片會跳過）：{ex}')
        say(4, '🔎 檢查…')
        r = subprocess.run([py_exe(E), '-c', 'import numpy, PIL, tokenizers, onnxruntime as o; print(o.__version__, ",".join(o.get_available_providers()))'],
                           capture_output=True, text=True, timeout=300, creationflags=NO_WINDOW)
        if r.returncode: raise RuntimeError('裝好了但載入失敗：' + (r.stderr or '')[-400:])
        S['providers'] = r.stdout.strip()
        if not E.cfg.get('ai_py'): (py / '.ok').write_text(time.strftime('%Y-%m-%d %H:%M:%S ') + r.stdout.strip(), encoding='utf-8')
        gpu = 'Dml' in r.stdout
        say(5, '✅ AI 元件裝好了（' + ('會用顯示卡 DirectML' if gpu else '這台只能用 CPU，會慢一點') + '）；下一步：下載一個模型')
    except Exception as ex:
        S['err'] = f'{type(ex).__name__}: {ex}'[-800:]; S['msg'] = '✖ 安裝失敗：' + S['err']; E.log.err('🧠 安裝 AI 元件')
    finally:
        S['run'] = False; S['t1'] = time.time()


def _run(E, cmd, S, what):
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, text=True, encoding='utf-8', errors='replace', creationflags=NO_WINDOW)
    tail = []
    for line in p.stdout:
        line = line.strip()
        if not line: continue
        tail = (tail + [line])[-30:]
        if any(k in line for k in ('Collecting', 'Downloading', 'Installing', 'Successfully')): S['msg'] = f'{what}：{line[:140]}'
    if p.wait(): raise RuntimeError(f'{what}失敗：' + ' | '.join(tail[-6:]))


def quick(E):
    """⚡ 一鍵準備（給 AI 大腦 2.0）：沒裝元件就裝 → 下載建議的模型。做過的會跳過；建索引要自己到 2.0 按."""
    G = _G(E)
    if G.get('quick'): return {'ok': False, 'message': '一鍵準備已經在跑了'}
    G['quick'] = True

    def job():
        try:
            if not installed(E):
                r = install(E)
                if not r.get('ok') and '已經' not in r.get('message', ''): return
                while G['inst'].get('run'): time.sleep(2)
                if not installed(E): return
            if any(have_model(E, m[0]) for m in MODELS): return                  # 已經有模型了：不多下載
            rec = MODELS[0][0]; download(E, rec)
            while (G['dl'].get(rec) or {}).get('run'): time.sleep(2)
        except Exception: E.log.err('🧠 一鍵準備')
        finally: G['quick'] = False
    threading.Thread(target=job, name='AiQuick', daemon=True).start()
    return {'ok': True, 'message': '⚡ 一鍵準備：裝 AI 元件 → 下載建議的模型（做過的會跳過）'}


# ------------------------------------------------------------------ ② 模型
def mdir(E, name): return adir(E) / 'models' / name


def have_model(E, name): return name == 'fake' or (mdir(E, name) / '.ok').exists()


def _files(name):
    err = ''
    for h in HF:
        try:
            u = f'{h}/api/models/immich-app/{urllib.parse.quote(name)}/tree/main?recursive=true'
            with urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'SortCut'}), timeout=30, context=_ctx()) as r: L = json.loads(r.read().decode('utf-8'))
            F = [(f['path'], int(f.get('size') or 0)) for f in L if f.get('type') == 'file']
            F = [(p, z) for p, z in F if not any(x in p.lower() for x in ('rknpu', 'armnn', '/fp16/', 'openvino')) and not p.lower().endswith(('.md', '.gitattributes', '.rknn', '.armnn'))]
            if F: return h, F
        except Exception as ex: err = f'{h}：{type(ex).__name__}: {ex}'
    raise RuntimeError('拿不到模型清單 ' + err)


def download(E, name):
    G = _G(E)
    if name not in INFO: return {'ok': False, 'message': '不認得的模型'}
    if G['dl'].get(name, {}).get('run'): return {'ok': False, 'message': '已經在下載了'}
    G['dl'][name] = {'run': True, 'msg': '查檔案清單…', 'n': 0, 'tot': 0}
    threading.Thread(target=_download, args=(E, name), name='AiDl', daemon=True).start()
    return {'ok': True, 'message': f'開始下載 {INFO[name][1]}（約 {INFO[name][2] / 1000:.1f} GB）'}


def _download(E, name):
    G = _G(E); S = G['dl'][name]; d = mdir(E, name)
    try:
        h, F = _files(name); tot = sum(z for _p, z in F); S['tot'] = tot; done = 0; t0 = time.time()
        for p, z in F:
            if S.get('cancel'): raise RuntimeError('取消了')
            dst = d / p
            if dst.exists() and (not z or dst.stat().st_size == z): done += z; continue
            for k, hh in enumerate([h] + [x for x in HF if x != h]):
                try:
                    _get(f'{hh}/immich-app/{name}/resolve/main/{p}', dst, lambda n, t, done=done: S.update(n=done + n, msg=f'⬇ {(done + n) / 1e6:,.0f}／{tot / 1e6:,.0f} MB', rate=(done + n) / max(1, time.time() - t0)), timeout=120)
                    break
                except Exception:
                    if k == len(HF) - 1: raise
            done += z; S['n'] = done
        (d / '.ok').write_text(json.dumps({'t': time.time(), 'bytes': tot, 'files': len(F)}), encoding='utf-8')
        S['msg'] = f'✅ 下載好了（{tot / 1e9:.2f} GB）'; E.log.w(f'🧠 下載好模型 {name}')
        sel = list(E.cfg.get('ai_models') or [])
        if not sel and name != FACE[0]: E.cfg.set('ai_models', [name])
    except Exception as ex:
        S['msg'] = f'✖ 下載失敗：{type(ex).__name__}: {ex}'[:400]; E.log.err(f'🧠 下載模型 {name}')
    finally:
        S['run'] = False


def index_model(E):
    """AI 大腦 2.0 的索引是用哪個模型做的（還沒做過回 ''）."""
    try:
        import vs_brain2; return vs_brain2.index_model(E)
    except Exception: return ''


def remove_model(E, name):
    if name not in INFO: return {'ok': False, 'message': '不認得的模型'}
    if name == index_model(E): return {'ok': False, 'message': 'AI 大腦 2.0 的索引就是用這個模型做的，刪了就不能搜尋；要刪請先換成別的模型重做'}
    shutil.rmtree(mdir(E, name), ignore_errors=True)
    E.cfg.set('ai_models', [m for m in (E.cfg.get('ai_models') or []) if m != name])
    left = mdir(E, name).exists()
    return {'ok': not left, 'message': (f'{INFO[name][1]} 有檔案正在用，沒刪乾淨：等 AI 大腦停下來再按一次' if left else f'刪掉 {INFO[name][1]} 了')}


def gpu(E):
    """V0.7.21 顯示卡名字（Windows 問一次就記住）→ 建議用哪一級模型."""
    G = _G(E)
    if 'gpu' not in G:
        G['gpu'] = ''
        if os.name == 'nt':
            def q():
                try:                                                              # V0.9.26 先直接問驅動，問不到才開 PowerShell
                    import vs_nvml; G['gpu'] = '; '.join(x['name'] for x in vs_nvml.query_all(60) or [])
                    if G['gpu']: return
                except Exception: pass
                try:
                    r = subprocess.run(['powershell', '-NoProfile', '-Command', '(Get-CimInstance Win32_VideoController | Select-Object -ExpandProperty Name) -join "; "'], capture_output=True, text=True, timeout=20, creationflags=NO_WINDOW)
                    G['gpu'] = (r.stdout or '').strip()[:200]
                except Exception: pass
            threading.Thread(target=q, daemon=True).start()
    g = G['gpu']; u = g.upper()
    big = any(x in u for x in ('3060', '3070', '3080', '3090', '4060', '4070', '4080', '4090', '5070', '5080', '5090', 'A4000', 'A5000'))
    return {'name': g, 'tier': '大' if big else ('中' if any(x in u for x in ('NVIDIA', 'GEFORCE', 'RADEON', 'ARC')) else '小'), 'tip': ('這張卡建議 NLLB-SigLIP 大（最準），要快就 XLM-R 基本' if big else '建議 XLM-R 基本（最快，中文也準）') if g else ''}


def models(E):
    G = _G(E); R = []
    for n, lab, mb, lang, tier, note in MODELS:
        d = mdir(E, n); got = have_model(E, n); sz = 0
        if got:
            try: sz = json.loads((d / '.ok').read_text(encoding='utf-8')).get('bytes', 0)
            except Exception: pass
        R.append({'name': n, 'label': lab, 'mb': mb, 'lang': lang, 'tier': tier, 'note': note, 'have': got, 'bytes': sz, 'dl': dict(G['dl'].get(n) or {}), 'on': n in (E.cfg.get('ai_models') or []), 'speed': (E.cfg.get('ai_speed') or {}).get(n)})
    return R


def set_models(E, names):
    E.cfg.set('ai_models', [n for n in names if n in INFO or n == 'fake']); return {'ok': True}


# ------------------------------------------------------------------ ③ AI 大腦 1.0 收掉
def _kill_old_worker(E):
    """1.0 上次留下來的 AI 工人（記在 Data\\ai\\worker.pid）如果還活著、而且是 python → 關掉（它還拿著 1.0 的資料庫）。看過一次就把那個記號檔刪掉."""
    try:
        f = adir(E) / 'worker.pid'
        if not f.exists(): return
        try: pid = int(f.read_text().strip() or 0)
        except Exception: pid = 0
        try: f.unlink()
        except OSError: pass
        if not pid or pid == os.getpid() or os.name != 'nt': return
        w2 = (getattr(sys, '_vs_b2G', None) or {}).get('w')
        if w2 is not None and getattr(w2, 'p', None) is not None and w2.p.pid == pid: return   # 剛好跟 2.0 的工人同號：不是它
        r = subprocess.run(['tasklist', '/FI', f'PID eq {pid}', '/FO', 'CSV', '/NH'], capture_output=True, timeout=15, creationflags=NO_WINDOW, stdin=subprocess.DEVNULL)
        out = r.stdout.decode('mbcs', 'ignore').lower()
        if f'"{pid}"' in out and 'python' in out:
            subprocess.run(['taskkill', '/F', '/T', '/PID', str(pid)], capture_output=True, timeout=15, creationflags=NO_WINDOW, stdin=subprocess.DEVNULL)
            E.log.w(f'🧠 關掉 AI 大腦 1.0 留下來的 AI 工人（PID {pid}）')
    except Exception: pass


def retire(E):
    """V0.8.98 AI 大腦 1.0 拿掉了：把它還在背景跑的東西全部停掉（每天自動建索引、影片批次、它的 AI 工人）。
    元件和模型留著給 2.0 用；Data\\ai 裡的舊資料不動。同一次開程式只做一次."""
    G = _G(E)
    if G.get('retired'): return False
    G['retired'] = True
    try:
        if E.cfg.get('ai_auto'): E.cfg.set('ai_auto', False)                    # 熱更新前開的那條「每天自動建索引」線看到這個就不會再做
    except Exception: pass
    try:                                                                         # V0.9.06 1.0 留下來沒人用的設定：另外存一份在 Data\\ai 再拿掉
        o = E.cfg.drop(('ai_auto', 'ai_auto_face', 'ai_auto_h', 'ai_auto_last', 'ai_folders', 'ai_hist', 'ai_idx', 'ai_minsim', 'ai_mix', 'ai_rate_s', 'ai_vstep', 'ai_yield'))
        if o: (adir(E) / 'settings_1.0.json').write_text(json.dumps(o, ensure_ascii=False, indent=1), encoding='utf-8'); E.log.w(f'🧠 AI 大腦 1.0 沒用到的設定收掉 {len(o)} 個（另存 Data\\ai\\settings_1.0.json）')
    except Exception: pass
    G['vstop'] = True                                                            # 還在一批一批做的影片索引看到這個會停
    w = G.get('w'); G['w'] = None

    def bye():
        try:
            if w is not None:
                try: w.stop()
                except Exception:
                    try: w.p.kill()
                    except Exception: pass
            _kill_old_worker(E)
        except Exception: pass
    threading.Thread(target=bye, name='AiRetire', daemon=True).start()
    return True


def shutdown(E):
    """關程式時叫（以前關 1.0 的工人；現在只是保險）."""
    w = _G(E).get('w')
    if w is not None:
        try: w.stop()
        except Exception: pass


OLD_FILES = ('ai.sqlite3', 'ai.sqlite3-wal', 'ai.sqlite3-shm', 'ai_th.sqlite3', 'ai_th.sqlite3-wal', 'ai_th.sqlite3-shm', 'vidx_pending.json', 'vids.ok', 'worker.log', 'worker.pid')
OLD_DIRS = ('vframes', os.path.join('models', FACE[0]))                           # 1.0 抽的影片畫面、找臉的模型（2.0 都不用）


def old_data(E, fresh=False):
    """1.0 留在 Data\\ai 的舊資料有多大（在背景慢慢數；數好之前 ready=False）."""
    G = _G(E); O = G.get('old')
    if O and not fresh and (O.get('run') or time.time() - O.get('t', 0) < 600): return dict(O)
    O = G['old'] = {'run': True, 'ready': False, 'bytes': 0, 'files': 0, 't': time.time(), 'msg': (O or {}).get('msg', '')}

    def go():
        d = adir(E); n = z = 0
        try:
            for f in OLD_FILES:
                try: z += (d / f).stat().st_size; n += 1
                except OSError: pass
            for sub in OLD_DIRS:
                for r, _ds, fs in os.walk(d / sub):
                    for f in fs:
                        try: z += os.path.getsize(os.path.join(r, f)); n += 1
                        except OSError: pass
                    O.update(bytes=z, files=n)
                    time.sleep(0.002)                                            # 慢慢數，不搶硬碟
        finally: O.update(run=False, ready=True, bytes=z, files=n, t=time.time())
    threading.Thread(target=go, name='AiOldSize', daemon=True).start()
    return dict(O)


def old_delete(E):
    """刪掉 1.0 的舊資料（索引、縮圖、抽出來的影片畫面、找臉模型）。AI 元件（py）和 2.0 用的模型不動；Data\\ai2 完全不碰."""
    G = _G(E)
    if (G.get('old_del') or {}).get('run'): return {'ok': False, 'message': '已經在刪了'}
    S = G['old_del'] = {'run': True, 'msg': '先把 1.0 的工人關掉…', 'left': 0}
    G['retired'] = False; retire(E)

    def go():
        d = adir(E); bad = 0; n = 0
        try:
            try:
                import vs_brain2; vs_brain2.reap(E, force=True)                  # 還留在背景的 1.0 工人（拿著資料庫不放）先關掉
            except Exception: pass
            time.sleep(3)
            for f in OLD_FILES:
                p = d / f
                if not p.exists(): continue
                try: p.unlink(); n += 1
                except OSError: bad += 1
            for sub in OLD_DIRS:
                p = d / sub
                if not p.exists(): continue
                S['msg'] = f'正在刪 {sub}…'
                shutil.rmtree(p, ignore_errors=True)
                if p.exists(): bad += 1
                else: n += 1
            S['msg'] = (f'刪好了（{n} 項）' if not bad else f'刪了 {n} 項，還有 {bad} 項刪不掉（有程式正在用）：等一下再按一次')
            try: E.log.w('🧠 AI 大腦 1.0 的舊資料：' + S['msg'])
            except Exception: pass
        except Exception as ex: S['msg'] = f'刪的時候出錯：{type(ex).__name__}: {ex}'[:200]
        finally: S['run'] = False; S['left'] = bad; G.pop('old', None)
    threading.Thread(target=go, name='AiOldDel', daemon=True).start()
    return {'ok': True, 'message': '開始刪 1.0 的舊資料（AI 元件和 2.0 的模型、索引都不會動）'}


def state(E):
    """給 2.0 頁面下面的「⚙ AI 元件和模型」：裝了沒、每個模型有沒有、下載到哪、2.0 用哪個、1.0 舊資料多大."""
    G = _G(E)
    return {'ok': True, 'installed': installed(E), 'win': os.name == 'nt', 'inst': dict(G['inst']), 'models': models(E), 'sel': E.cfg.get('ai_models') or [], 'cpu': bool(E.cfg.get('ai_cpu')),
            'quick': bool(G.get('quick')), 'gpu': gpu(E), 'cur': index_model(E), 'old': old_data(E), 'old_del': dict(G.get('old_del') or {})}
