"""🧠 AI 找照片（V0.7.18）：打字「聖誕節」「狗狗」就找到照片、以圖搜圖、一次分類.

SortCut 本身不裝 AI 套件（熱更新不能加），所以：
  ① 一鍵安裝：下載一份獨立的 Python 3.11（官方 embeddable zip）到 Data\\ai\\py，再用 pip 裝 onnxruntime-directml（顯示卡，不用 CUDA）、
     numpy、pillow、tokenizers. 不會動到你電腦裡別的 Python／ComfyUI.
  ② 模型：immich 放在 HuggingFace 的 CLIP／SigLIP（ONNX），多選、各自下載；「比一比」看哪個又快又準.
  ③ vs_ai_worker.py 用那份 Python 跑（一行一個 JSON 講話），建索引（特徵存 Data\\ai\\ai.sqlite3）、搜尋.
設定：ai_folders（要找的資料夾）、ai_models（用哪幾個模型）、ai_cpu（不用顯示卡）. 預設什麼都不做，按了才開始.
"""
import os, sys, json, time, threading, subprocess, zipfile, sqlite3, urllib.request, urllib.parse, shutil
from pathlib import Path

PY_VER = '3.11.9'
PY_URL = f'https://www.python.org/ftp/python/{PY_VER}/python-{PY_VER}-embed-amd64.zip'
GETPIP = 'https://bootstrap.pypa.io/get-pip.py'
PKGS = ['numpy<2.3', 'pillow', 'onnxruntime-directml', 'tokenizers', 'pillow-heif', 'onnx']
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
    if G is None and getattr(E, 'prev', None) is not None and getattr(E.prev, '__dict__', {}).get('_aiG'):   # 熱更新：接手舊的（工人、下載、安裝都不斷）
        G = E.__dict__['_aiG'] = E.prev.__dict__['_aiG']
        if G.get('w') is not None: G['w'].E = E
    if G is None:
        G = E.__dict__['_aiG'] = {'lock': threading.RLock(), 'inst': {'run': False, 'msg': ''}, 'dl': {}, 'ev': {}, 'w': None, 'bench': None}
    if G.get('vprep') and G.get('vcode') != CODE_T and not G.get('vupg'):      # V0.8.31 熱更新時影片還在建：舊的那條停掉，換新程式接著做（不用自己按停再按建）
        G['vupg'] = True; G['vstop'] = True

        def _re():
            try:
                for _ in range(600):
                    if not G.get('vprep'): break
                    time.sleep(1)
                G['vstop'] = False; index_videos(E)
            except Exception: pass
            finally: G['vupg'] = False
        threading.Thread(target=_re, name='AiVidUpg', daemon=True).start()
    sys._vs_aiG = G                                                             # V0.8.49 給跳舞精華看 AI 大腦在不在忙（以前它找 vs_ai.G，根本沒有這個 → 永遠以為 AI 大腦沒事，輪流從來沒輪到 AI 大腦）
    return G


CODE_T = time.time()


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
    """V0.7.25 ⚡ 一鍵開始：沒裝就裝 → 下載建議的模型（XLM-R 基本）＋人臉 → 有選資料夾就建索引. 每一步做過就跳過."""
    G = _G(E)
    if G.get('quick'): return {'ok': False, 'message': '一鍵開始已經在跑了'}
    G['quick'] = True

    def job():
        try:
            if not installed(E):
                r = install(E)
                if not r.get('ok') and '已經' not in r.get('message', ''): return
                while G['inst'].get('run'): time.sleep(2)
                if not installed(E): return
            rec = MODELS[0][0]
            for m in (rec, FACE[0]):
                if not have_model(E, m):
                    download(E, m)
                    while (G['dl'].get(m) or {}).get('run'): time.sleep(2)
            if have_model(E, rec) and rec not in (E.cfg.get('ai_models') or []) and not _sel(E): E.cfg.set('ai_models', [rec])
            if [f for f in (E.cfg.get('ai_folders') or []) if os.path.isdir(f)]:
                index(E)
                time.sleep(3)
                while (G['ev'].get('index') or {}).get('run'): time.sleep(3)
                if have_model(E, FACE[0]): faces(E)
        except Exception: E.log.err('🧠 一鍵開始')
        finally: G['quick'] = False
    threading.Thread(target=job, name='AiQuick', daemon=True).start()
    return {'ok': True, 'message': '⚡ 一鍵開始：裝元件 → 下載建議模型＋人臉 → 建索引 → 找臉（做過的會跳過）'}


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


def remove_model(E, name):
    if name not in INFO: return {'ok': False, 'message': '不認得的模型'}
    w = _G(E).get('w')
    if w: w.call('unload', timeout=20)
    shutil.rmtree(mdir(E, name), ignore_errors=True)
    E.cfg.set('ai_models', [m for m in (E.cfg.get('ai_models') or []) if m != name])
    return {'ok': True, 'message': f'刪掉 {INFO[name][1]}（索引裡它的特徵下次建索引會清）'}


def gpu(E):
    """V0.7.21 顯示卡名字（Windows 問一次就記住）→ 建議用哪一級模型."""
    G = _G(E)
    if 'gpu' not in G:
        G['gpu'] = ''
        if os.name == 'nt':
            def q():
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


# ------------------------------------------------------------------ ③ 工人
def _kill_old_worker(E):
    """V0.8.26 記下來的上一個工人如果還活著（而且是 python）就關掉；同一時間只能有一個工人寫索引."""
    try:
        f = adir(E) / 'worker.pid'
        if not f.exists() or os.name != 'nt': return
        pid = int(f.read_text().strip() or 0)
        if not pid or pid == os.getpid(): return
        G = _G(E)
        for w in [G.get('w')]:
            if w is not None and getattr(w, 'p', None) is not None and w.p.pid == pid and w.p.poll() is None: return   # 是現在這個（還活著的）工人
        r = subprocess.run(['tasklist', '/FI', f'PID eq {pid}', '/FO', 'CSV', '/NH'], capture_output=True, timeout=15, creationflags=NO_WINDOW, stdin=subprocess.DEVNULL)
        out = r.stdout.decode('mbcs', 'ignore').lower()
        if f'"{pid}"' in out and 'python' in out:
            subprocess.run(['taskkill', '/F', '/T', '/PID', str(pid)], capture_output=True, timeout=15, creationflags=NO_WINDOW, stdin=subprocess.DEVNULL)
            E.log.w(f'🧠 關掉上次留下來的 AI 工人（PID {pid}，它還在寫索引資料庫）'); time.sleep(2)
    except Exception: pass


_SLOCK = threading.RLock()


class Worker:
    def __init__(self, E):
        self.E = E; self.p = None; self.n = 0; self.wait = {}; self.lock = threading.Lock(); self.ready = threading.Event(); self.info = {}; self.err = ''

    def alive(self): return self.p is not None and self.p.poll() is None

    def start(self):
        if self.alive(): return True
        with _SLOCK:                                                            # V0.8.91 好幾個地方同時叫（手機頁每 2 秒問狀態＋工作）→ 以前會一次開好幾個工人，多的變孤兒一直留著吃記憶體
            if self.alive(): return True
            return self._start()

    def _start(self):
        E = self.E; py = py_exe(E)
        if not py: self.err = '還沒安裝 AI 元件'; return False
        src = Path(__file__).with_name('vs_ai_worker.py')
        cmd = [py, '-I', str(src), '--data', str(adir(E))] + (['--cpu'] if E.cfg.get('ai_cpu') else [])
        env = dict(os.environ, PYTHONIOENCODING='utf-8', PYTHONUTF8='1'); env.pop('PYTHONPATH', None); env.pop('PYTHONHOME', None)
        env['VS_PPID'] = str(os.getpid())                                     # V0.8.91 工人看到主程式不在了會自己關
        self.ready.clear(); self.err = ''
        logf = open(adir(E) / 'worker.log', 'a', encoding='utf-8', errors='replace')
        _kill_old_worker(E)                                                     # V0.8.26 上次沒關乾淨的 AI 工人（程式被強制關掉時會留著繼續寫資料庫）→ 先關掉，不然「database is locked」
        self.p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=logf, text=True, encoding='utf-8', errors='replace', env=env, creationflags=NO_WINDOW | LOWPRI, bufsize=1)
        try: (adir(E) / 'worker.pid').write_text(str(self.p.pid))
        except Exception: pass
        threading.Thread(target=self._read, args=(self.p,), name='AiRead', daemon=True).start()
        if not self.ready.wait(120): self.err = self.err or 'AI 工人沒有回應（看 Data\\ai\\worker.log）'; return False
        return not self.err

    def _read(self, p):
        G = _G(self.E)
        for line in p.stdout:
            try: o = json.loads(line)
            except Exception: continue
            ev = o.get('ev')
            if ev == 'ready': self.info = o; self.ready.set()
            elif ev == 'fatal': self.err = o.get('message') or '工人出錯'; self.ready.set()
            elif ev:
                G['ev'][ev] = o
                if ev == 'index': _rate_sample(self.E, o)                     # V0.8.04 右上角的速度估算（最近的為主）
                if ev == 'index' and not o.get('run') and o.get('stage') == 'done' and len(o.get('models') or []) == 1 and (o.get('done') or 0) >= 30 and o.get('rate') and not o.get('vids'):
                    _speed(self.E, o['models'][0], o['rate'], '建索引', o.get('done'))      # V0.7.28 這台電腦真的跑出來的速度
            elif o.get('id') in self.wait: w = self.wait[o['id']]; w[1] = o; w[0].set()
        if not self.ready.is_set():
            tail = ''
            try:                                                                # V0.8.40 直接把紀錄最後幾行秀出來（不用自己去翻檔案）
                L_ = [x.strip() for x in (adir(self.E) / 'worker.log').read_text(encoding='utf-8', errors='replace')[-4000:].splitlines() if x.strip()]
                tail = ' ／ '.join(L_[-3:])[-300:]
            except Exception: pass
            self.err = self.err or ('AI 工人一開就關了' + (f'：{tail}' if tail else '（看 Data\\ai\\worker.log）')); self.ready.set()
        for w in list(self.wait.values()): w[1] = w[1] or {'ok': False, 'message': 'AI 工人關掉了'}; w[0].set()
        for k_ in ('index', 'faces'):                                           # V0.8.13 找臉也一樣（不然一直當成「在忙」，新版 AI 程式換不上去）
            ix = G['ev'].get(k_)
            if ix and ix.get('run') and ix.get('stage') != 'vprep': ix['run'] = False; ix['msg'] = 'AI 工人關掉了（建索引失敗的話再按一次）' if k_ == 'index' else 'AI 工人關掉了'

    def call(self, op, timeout=120, **kw):
        if not self.start(): return {'ok': False, 'message': self.err}
        with self.lock:
            self.n += 1; i = self.n; w = self.wait[i] = [threading.Event(), None]
            try: self.p.stdin.write(json.dumps(dict(kw, op=op, id=i), ensure_ascii=False) + '\n'); self.p.stdin.flush()
            except Exception as ex: self.wait.pop(i, None); return {'ok': False, 'message': f'送不出去：{ex}'}
        w[0].wait(timeout); self.wait.pop(i, None)
        return w[1] or {'ok': False, 'message': f'等了 {timeout} 秒沒回（模型第一次載入比較久，再按一次）'}

    def stop(self):
        if self.alive():
            try: self.p.stdin.write('{"op":"quit"}\n'); self.p.stdin.flush(); self.p.wait(25)
            except Exception:
                try: self.p.kill()
                except Exception: pass


def _rate_sample(E, o):
    """每次進度回報：這段時間算了幾張 ÷ 幾秒 ＝ 一個樣本（暫停、出錯多的不算）。存最近 3 小時的樣本."""
    G = _G(E); L = G.setdefault('rs', {'last': None, 'S': E.cfg.get('ai_rate_s') or []})
    if not o.get('run') or o.get('stage') != 'embed' or o.get('hold'): L['last'] = None; return
    now = time.time(); d, e = int(o.get('done') or 0), int(o.get('err') or 0); last = L['last']; L['last'] = (now, d, e)
    if not last or d <= last[1] or now - last[0] < 5: return
    dn, de, dt = d - last[1], e - last[2], now - last[0]
    if dt > 120 or de > dn * 0.2: return                                         # 中間停很久、出錯一堆的：不算
    L['S'].append([round(now), round(dn / dt, 2), 'v' if o.get('vids') else 'p']); L['S'] = [x for x in L['S'] if now - x[0] < 3 * 3600][-600:]
    if len(L['S']) % 10 == 0: E.cfg.set('ai_rate_s', L['S'])


def rate_est(E):
    """V0.8.04 估算速度（張/秒）：最近的樣本比較重（半衰期 20 分鐘）、去掉最快最慢各 10%，舊的不會把新的拉住."""
    G = _G(E); S = (G.get('rs') or {}).get('S') or E.cfg.get('ai_rate_s') or []
    now = time.time(); X = sorted((x[1], 0.5 ** ((now - x[0]) / 1200)) for x in S if now - x[0] < 3 * 3600)
    if len(X) < 3: return None
    k = len(X) // 10; X = X[k:len(X) - k] or X
    w = sum(b for _a, b in X)
    return round(sum(a * b for a, b in X) / w, 1) if w > 0 else None


def worker(E):
    G = _G(E)
    with G['lock']:
        try: mt = os.path.getmtime(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'vs_ai_worker.py'))
        except OSError: mt = 0
        w = G['w']; old = False
        if w is not None and mt:
            old = G.get('w_mt') != mt                                           # V0.8.13 0.8.02 以前開的工人沒記時間（None）→ 以前永遠不會換，一直跑舊程式（新修的都沒用到）
            if not old and w.alive() and w.ready.is_set() and abs(float(w.info.get('src_mt') or 0) - mt) > 2 and G.get('w_try') != mt:
                old = True; G['w_try'] = mt                                     # 工人自己報的程式時間跟現在的檔案不一樣＝還在跑舊的（每個版本只換一次，不會一直重開）
        ix_ = G['ev'].get('index') or {}
        if old and not (ix_.get('run') and ix_.get('stage') != 'vprep') and not (G['ev'].get('faces') or {}).get('run'):   # V0.8.29 影片一批一批做的空檔也算閒著（以前一直顯示在跑 → 舊工人永遠不換，新修的都沒用到）
            try: w.stop()                                                       # V0.8.02 熱更新換了 AI 程式：閒著的時候換新的
            except Exception: pass
            try: E.log.w('🧠 AI 程式更新了：換新的 AI 工人')
            except Exception: pass
            G['w'] = None
        if G['w'] is None: G['w'] = Worker(E); G['w_mt'] = mt
        return G['w']


def shutdown(E):
    w = _G(E).get('w')
    if w: w.stop()


# ------------------------------------------------------------------ ④ 用
def _sel(E, models_=None):
    L = [m for m in (models_ or E.cfg.get('ai_models') or []) if have_model(E, m)]
    return L


def index(E, folders=None, models_=None):
    if folders is not None: E.cfg.set('ai_folders', [f for f in folders if f])
    F = [f for f in (E.cfg.get('ai_folders') or []) if os.path.isdir(f)]
    if not F: return {'ok': False, 'message': '先選要找的資料夾（讀不到的資料夾會跳過）'}
    M = _sel(E, models_)
    if not M: return {'ok': False, 'message': '先下載並勾一個模型'}
    _G(E)['ev'].pop('index', None)
    r = worker(E).call('index', timeout=60, folders=F, models=M)
    if r.get('ok'): E.log.w(f'🧠 建索引：{len(F)} 個資料夾、模型 {", ".join(M)}')
    return r


def video_items(E, per=10):
    """V0.7.21 影片也能找：用 SortCut 已經做好的預覽圖（每 2 秒一張），每部平均挑 per 張."""
    step = max(1, int(E.cfg.get('th_step') or 2)); out = []
    try: R = E.db.q("SELECT path, th_dir FROM files WHERE th_dir!='' AND COALESCE(missing,0)=0")
    except Exception: R = E.db.q("SELECT path, th_dir FROM files WHERE th_dir!=''")
    for vp, td in R:
        try: F = sorted(n for n in os.listdir(td) if n.startswith('s') and n.endswith('.jpg'))
        except OSError: continue
        if not F: continue
        k = max(1, len(F) // per)
        for i in range(k // 2, len(F), k)[:per]:
            try: t = (int(F[i][1:-4]) - 1) * step
            except ValueError: t = 0
            out.append([os.path.join(td, F[i]), vp, t])
    return out


VSTEP = 2                                                                       # V0.8.02 資料夾裡的影片：每 2 秒抽一張畫面


def _vexts():
    try:
        import core; return set(core.VIDEO_EXT)
    except Exception: return {'.mp4', '.mov', '.mkv', '.avi', '.flv', '.ts', '.m4v', '.webm', '.wmv'}


def vfr_dir(E):
    d = adir(E) / 'vframes'; d.mkdir(parents=True, exist_ok=True); return d


def folder_videos(E, fresh=False):
    """清單裡的資料夾（含子資料夾）有哪些影片（V0.8.23 記 10 分鐘：幾萬支的資料夾不要一直重掃，會讓整台電腦卡）."""
    G = _G(E); key = tuple(E.cfg.get('ai_folders') or []); c = G.get('fv')
    if not fresh and c and c[0] == key and time.time() - c[1] < 600: return c[2]
    v = _folder_videos(E); G['fv'] = (key, time.time(), v); return v


def _folder_videos(E):
    X = _vexts(); out = []
    for f in [f for f in (E.cfg.get('ai_folders') or []) if os.path.isdir(f)]:
        for r, ds, fs in os.walk(f):
            ds[:] = [d for d in ds if not d.startswith(('.', '$'))]
            out += [os.path.join(r, n) for n in fs if os.path.splitext(n)[1].lower() in X]
    return out


def _vkey(vp):
    try: st = os.stat(vp)
    except OSError: return None
    import hashlib; return hashlib.sha1(f"{os.path.normcase(vp)}|{st.st_size}|{int(st.st_mtime)}".encode('utf-8', 'replace')).hexdigest()[:20]


def _fst(E):
    """V0.8.23 在背景算（幾萬支影片要好一陣子）；畫面先拿上次的，不卡網頁、不卡電腦."""
    G = _G(E); c = G.get('fst')
    if 'video' not in (E.cfg.get('ai_idx') or []): return None
    ttl = 60 if not c or not c[1] or (c[1].get('videos') or 0) < 2000 else 300
    if (not c or time.time() - c[0] > ttl) and not G.get('fst_run'):
        G['fst_run'] = True

        def bg():
            try: v = folder_status(E)
            except Exception: v = None
            G['fst'] = (time.time(), v); G['fst_run'] = False
        threading.Thread(target=bg, name='AiFst', daemon=True).start()
    return c[1] if c else None


def folder_status(E):
    """V0.8.02 這次選的資料夾：影片幾支、畫面已經抽好幾支（＝建過索引的會直接沿用）."""
    V = folder_videos(E); d = vfr_dir(E); R = []; empty = 0
    for v in V:
        k = _vkey(v)
        if not k: continue
        try: z = (d / k / '.ok').stat().st_size
        except OSError: continue
        if z >= 3: empty += 1                                                   # 'bad'＝抽不出畫面的壞檔
        else: R.append([v, str(d / k)])
    o = {'videos': len(V), 'ready': len(R) + empty, 'empty': empty, 'step': vstep(E)}
    try:                                                                         # V0.8.20 這些影片一共抽了幾張畫面
        fr = 0
        for _, dd in R:
            fr += _nfr(Path(dd))
        o['frames'] = fr
    except Exception: pass
    try:                                                                         # V0.8.09 真的進了索引（找得到）的有幾支
        W = worker(E)
        if W.alive():
            r = W.call('vdiag', timeout=30, vids=R, models=_sel(E)) if len(R) <= 5000 else {}    # V0.8.13 一支一支對（以前是整個資料夾加起來，會被別的影片灌水）
            if r.get('ok') and r.get('idx') is not None:
                o['idx'] = int(r['idx']); o['diag'] = {k_: r.get(k_) for k_ in ('rows', 'bad', 'novid', 'noemb', 'miss')}
            else:
                if '不認得' in str(r.get('message') or ''): o['wold'] = True      # 工人還是舊版（忙完會自動換新的）
                r = W.call('dirs', timeout=20, folder='', kind='video', roots=E.cfg.get('ai_folders') or [])
                if r.get('dirs') is not None: o['idx'] = sum(int(x.get('n') or 0) for x in r['dirs'])
    except Exception: pass
    return o


def _nfr(d):
    """這支抽了幾張：記在 meta.json（第一次數完就寫回去，之後不用再數）."""
    try:
        m = json.loads((d / 'meta.json').read_text(encoding='utf-8'))
        if m.get('n') is not None: return int(m['n'])
        with os.scandir(d) as it: n = sum(1 for e in it if e.name.endswith('.jpg'))
        m['n'] = n; (d / 'meta.json').write_text(json.dumps(m, ensure_ascii=False), encoding='utf-8'); return n
    except Exception: return 0


def vstep(E):
    try: v = int(E.cfg.get('ai_vstep') or VSTEP)
    except Exception: v = VSTEP
    return v if v in (2, 3, 5, 10) else VSTEP


def _extract(E, vp, d):
    STEP = vstep(E)                                                              # V0.8.20 幾秒抽一張可以選（之後新抽的才照新的）
    """抽畫面：每 2 秒一張、短邊 384，存在 Data/ai/vframes/<key>/（建過就留著，之後不用再抽）."""
    ff = getattr(E, 'ff', None) or shutil.which('ffmpeg')
    if not ff: raise RuntimeError('找不到 FFmpeg')
    d.mkdir(parents=True, exist_ok=True)
    for f in d.glob('s*.jpg'):
        try: f.unlink()
        except OSError: pass
    pr = subprocess.Popen([ff, '-hide_banner', '-loglevel', 'error', '-y', '-threads', '2', '-err_detect', 'ignore_err', '-i', vp, '-vf', f'fps=1/{STEP},scale=-2:384', '-q:v', '5', str(d / 's%05d.jpg')],
                          stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=(0x08000000 if os.name == 'nt' else 0))
    t0 = time.time(); last = (-1, time.time())
    while pr.poll() is None:                                                    # V0.8.04 卡住（1 分鐘沒多出一張）就跳過：前面抽到的照用
        time.sleep(2); n = sum(1 for _ in d.glob('s*.jpg'))
        if n != last[0]: last = (n, time.time())
        elif time.time() - last[1] > 60 or time.time() - t0 > 3600: pr.kill(); break
        if _G(E).get('vstop'): pr.kill(); raise RuntimeError('停了')
    if not any(d.glob('s*.jpg')): (d / '.ok').write_text('bad'); (d / 'meta.json').write_text(json.dumps({'vp': vp, 'step': STEP, 'bad': 1}, ensure_ascii=False), encoding='utf-8'); raise RuntimeError('抽不出畫面（壞檔？跳過）')
    (d / 'meta.json').write_text(json.dumps({'vp': vp, 'step': STEP, 'n': sum(1 for _ in d.glob('s*.jpg'))}, ensure_ascii=False), encoding='utf-8'); (d / '.ok').write_text('1')


def folder_items(E, keys=None):
    """抽好的影片畫面（資料夾拿掉了也留著＝索引不會被清掉）；keys＝只要這幾支（V0.8.23 一批一批交，不要每批都把幾百萬張全部列一次）."""
    out = []
    for d in ([vfr_dir(E) / k for k in keys] if keys is not None else vfr_dir(E).iterdir()):
        if not (d / '.ok').exists(): continue
        try: m = json.loads((d / 'meta.json').read_text(encoding='utf-8'))
        except Exception: continue
        if m.get('skip'): continue                                              # V0.8.38 這支自己一支建索引也會出錯：跳過（不要每批都被它拖垮）
        st = int(m.get('step') or VSTEP)
        for f in sorted(d.glob('s*.jpg')):
            try: out.append([str(f), m['vp'], (int(f.stem[1:]) - 1) * st])
            except ValueError: pass
    return out


def index_videos(E, models_=None):
    M = _sel(E, models_)
    if not M: return {'ok': False, 'message': '先下載並勾一個模型'}
    G = _G(E)
    if G.get('vprep'): return {'ok': False, 'message': '影片畫面還在準備中'}
    d0 = vfr_dir(E); V = []; need = []
    G['vprep'] = True; G['vstop'] = False; G['vcode'] = CODE_T

    def go():
        """V0.8.27 邊掃邊做：照資料夾順序，每 20 支抽好畫面就建索引（做好的馬上找得到），不用等幾萬支全部掃完.
        卡住（5 分鐘沒進度）自己停掉那一批、記下來、做下一批；抽好但還沒進索引的記在 vidx_pending.json，下次先補."""
        pf = adir(E) / 'vidx_pending.json'
        def pend(keys=None):
            try:
                if keys is None: return json.loads(pf.read_text(encoding='utf-8')) if pf.exists() else []
                pf.write_text(json.dumps(keys), encoding='utf-8')
            except Exception: return []
        st = {'seen': 0, 'ok': 0, 'skip': 0, 'bad': 0, 'fail': 0, 'b': 0, 'skipv': 0}

        def msg(t, run=True, **kw):
            G['ev']['index'] = dict({'ev': 'index', 'run': run, 'stage': 'vprep', 'done': st['ok'], 'total': st['seen'], 'err': st['bad']}, msg=t, **kw)

        def index_batch(keys, extra=None):
            it = folder_items(E, keys) + (extra or [])
            if not it: return True
            pend(keys); G['ev'].pop('index', None)
            kick = 0
            for _w in range(720):                                               # 照片索引／別的還在跑 → 等它跑完再交
                r = worker(E).call('index', timeout=300, folders=[], models=M, items=it, partial=True)
                if r.get('ok') is not False or '已經在' not in str(r.get('message') or '') or G.get('vstop'): break
                bz = r.get('busy') or {}; ago = lambda s_: f"{int(s_ // 60)} 分鐘" if s_ >= 60 else f"{int(s_)} 秒"
                who = ('📷 照片索引（自動更新）' if bz.get('kind') == 'photo' else '🎞 上一批影片') + (f"：{bz.get('msg')}" if bz.get('msg') else '') + (f"・{bz.get('done', 0):,}／{bz.get('total', 0):,}" if bz.get('total') else '')
                why = f"⏸ {bz['hold']}" if bz.get('hold') else (f"已經 {ago(bz.get('idle', 0))} 沒進度" if bz.get('idle', 0) >= 60 else '做著')
                msg(f"🎞 這批畫面好了，等前一個索引做完就接著建・前一個是 {who}（{why}，跑了 {ago(bz.get('age', 0))}）" if bz else '🎞 這批畫面好了，等前一個索引做完就接著建…', hold=bz.get('hold') or '')   # V0.8.52 前一個在讓路 → 跳舞要讓它一下
                # V0.8.48 不要乾等：照片的自動更新先停（下次自動再補）；影片那批超過 10 分鐘沒進度又沒在讓路＝卡住 → 停掉
                if bz and not bz.get('stop') and kick < 3 and (bz.get('kind') == 'photo' or (bz.get('idle', 0) > 600 and not bz.get('hold'))):
                    kick += 1; E.log.w(f'🧠 影片建索引：先停掉前一個索引（{who}）讓這批先做')
                    try: worker(E).call('index_stop', timeout=30)
                    except Exception: pass
                elif bz.get('stop') and bz.get('idle', 0) > 300:                # 叫停了 5 分鐘還不停＝真的卡死：換一個新的 AI 工人
                    E.log.w('🧠 影片建索引：前一個索引叫不停，換一個新的 AI 工人')
                    try:
                        with G['lock']: w_ = G.get('w'); G['w'] = None
                        if w_: w_.stop()
                    except Exception: pass
                time.sleep(5)
            if r.get('ok') is False: E.log.w(f"🧠 影片建索引：這批交不出去：{r.get('message')}"); return False
            time.sleep(2); last = (-1, time.time())
            while (G['ev'].get('index') or {}).get('run'):                     # 等這批建完；5 分鐘沒進度＝卡住 → 停掉這批、下一批
                ix_ = G['ev'].get('index') or {}; d_ = ix_.get('done', 0)
                if d_ != last[0] or ix_.get('hold'): last = (d_, time.time())    # V0.8.38 讓路（轉檔／TikLive 在用顯示卡）在等 ≠ 卡住
                elif time.time() - last[1] > 300:
                    E.log.w('🧠 影片建索引：這批 5 分鐘沒進度，先停掉（等一下一支一支重試）')
                    try: index_stop(E); G['vstop'] = False
                    except Exception: pass
                    for _ in range(150):                                        # V0.8.39 叫停之後多等一下（最多 5 分鐘）才算卡死；換工人會讓正在搜尋的變「AI 工人關掉了」
                        if not (G['ev'].get('index') or {}).get('run'): break
                        time.sleep(2)
                    if (G['ev'].get('index') or {}).get('run'):                 # V0.8.38 叫不停＝真的卡死：換一個新的 AI 工人（不然下一批一直「已經在建索引」）
                        E.log.w('🧠 影片建索引：AI 工人卡死，換一個新的')
                        try:
                            with G['lock']: w_ = G.get('w'); G['w'] = None
                            if w_: w_.stop()
                        except Exception: pass
                        G['ev'].pop('index', None)
                    return False
                time.sleep(2)
            ix = G['ev'].get('index') or {}
            if ix.get('error') or '出錯' in str(ix.get('msg') or '') or '關掉' in str(ix.get('msg') or ''):
                E.log.w(f"🧠 影片建索引：這批出錯：{ix.get('msg')}\n{ix.get('error') or ''}"); return False
            pend([]); return True

        try:
            P = [k for k in (pend() or []) if (d0 / k / '.ok').exists()]
            if P:
                msg(f'🎞 先補上次抽好、還沒進索引的 {len(P)} 支…')
                if index_batch(P): st['ok'] += len(P)
            msg('🎞 開始：照資料夾順序，每 20 支抽好就先建索引（做好的馬上找得到）')
            B = 20; batch = []; fails = 0; X = _vexts()

            def flush():
                nonlocal batch, fails
                if not batch: return True
                D_ = sys.modules.get('vs_dance')                                 # V0.8.64 顯示卡分數設 0：連抽畫面也先停（不吃 CPU／硬碟）
                while D_ and not G.get('vstop'):
                    try:
                        if D_.gw_ratio(E, 'brain') > 0: break
                    except Exception: break
                    msg('⏸ AI 大腦分數 0：先停（時間到自己接著做）'); time.sleep(20)
                if G.get('vstop'): return False
                st['b'] += 1; keys = []
                for n_, (v, k) in enumerate(batch, 1):                           # ① 抽畫面（一支卡住 1 分鐘會自己跳過）
                    if G.get('vstop'): return False
                    msg(f"🎞 第 {st['b']} 批：抽畫面 {n_}／{len(batch)}・已經找得到 {st['ok']:,} 支（掃到 {st['seen']:,} 支、之前做好 {st['skip']:,} 支）：{os.path.basename(v)}")
                    try: _extract(E, v, d0 / k); keys.append(k)
                    except Exception as ex:
                        st['bad'] += 1; E.log.w(f'🧠 影片抽畫面失敗（跳過）：{os.path.basename(v)}：{ex}')
                        if (d0 / k / '.ok').exists(): pass
                msg(f"🎞 第 {st['b']} 批：建索引 {len(keys)} 支…・已經找得到 {st['ok']:,} 支")
                if index_batch(keys): st['ok'] += len(keys); fails = 0; G.pop('fst', None)
                else:                                                           # V0.8.38 整批出錯：一支一支重試，找出那支有問題的跳過，其他照做（以前連 3 批就整個停）
                    st['fail'] += 1
                    for n_, k in enumerate(keys, 1):
                        if G.get('vstop'): return False
                        msg(f"🎞 第 {st['b']} 批有問題：一支一支重試 {n_}／{len(keys)}・已經找得到 {st['ok']:,} 支")
                        if index_batch([k]): st['ok'] += 1; fails = 0; continue
                        fails += 1; st['skipv'] = st.get('skipv', 0) + 1
                        try:
                            mf = d0 / k / 'meta.json'; m = json.loads(mf.read_text(encoding='utf-8')); m['skip'] = 1
                            mf.write_text(json.dumps(m, ensure_ascii=False), encoding='utf-8'); E.log.w(f"🧠 影片建索引：這支有問題，跳過：{os.path.basename(m.get('vp') or k)}")
                        except Exception: pass
                        if fails >= 8: msg(f"影片建索引連續 8 支都出錯（可能是 AI 工人壞了，看 Data\\ai\\worker.log），先停；已經找得到 {st['ok']:,} 支，再按 🔄 建索引會接著做", run=False); return False
                    G.pop('fst', None)
                batch = []; return True

            for f in [f for f in (E.cfg.get('ai_folders') or []) if os.path.isdir(f)]:   # ② 邊掃邊做（不先把幾萬支全部看一遍）
                for r_, ds, fs in os.walk(f):
                    ds[:] = sorted(d for d in ds if not d.startswith(('.', '$')))
                    for n in sorted(fs):
                        if os.path.splitext(n)[1].lower() not in X: continue
                        if G.get('vstop'): break
                        v = os.path.join(r_, n); st['seen'] += 1; k = _vkey(v)
                        if not k: continue
                        if (d0 / k / '.ok').exists(): st['skip'] += 1; continue
                        batch.append((v, k))
                        if len(batch) >= B and not flush(): return
                    if G.get('vstop'): break
                if G.get('vstop'): break
            if G.get('vstop'): msg(f"⏹ 停了：已經找得到 {st['ok']:,} 支（再按建索引會從沒做的接著做）", run=False); return
            if not flush(): return
            if st['ok'] == 0 and st['skip']:                                    # 都抽好了：確認一次都在索引裡（以前沒進去的補進去）
                ks = [k for v in folder_videos(E, fresh=True) for k in [_vkey(v)] if k and (d0 / k / '.ok').exists()]
                for i_ in range(0, len(ks), 200):
                    if G.get('vstop'): break
                    msg(f"🎞 都抽好了，確認都在索引裡 {i_:,}／{len(ks):,}"); index_batch(ks[i_:i_ + 200])
            msg('🎞 最後：影片庫的預覽圖也補進索引…'); index_batch([], video_items(E))
            G.pop('fst', None)
            msg(f"✅ 影片好了：這次新做 {st['ok']:,} 支（掃到 {st['seen']:,} 支、之前做好 {st['skip']:,} 支、抽不出畫面 {st['bad']:,} 支" + (f"、有問題跳過 {st['skipv']} 支" if st.get('skipv') else '') + "）", run=False)
            E.log.w('🧠 ' + G['ev']['index']['msg'])
        except Exception as ex:
            G['ev']['index'] = {'ev': 'index', 'run': False, 'msg': f'影片建索引失敗：{ex}'[:200]}; E.log.err('🧠 影片建索引')
        finally:
            G['vprep'] = False
            ix_ = G['ev'].get('index') or {}
            if ix_.get('run') and (G.get('vstop') or ix_.get('stage') == 'vprep'):   # V0.8.64 按停之後畫面還一直寫「在建」→ 停不掉的樣子
                G['ev']['index'] = {'ev': 'index', 'run': False, 'stage': 'vprep', 'msg': '⏹ 停了（再按建索引會從沒做的接著做）'}
    threading.Thread(target=go, name='AiVidPrep', daemon=True).start()
    return {'ok': True, 'message': '🎞 開始準備影片（先看有哪些、抽畫面，再建索引；進度在上面）'}


def hist_del(E, q=''):
    E.cfg.set('ai_hist', [h for h in (E.cfg.get('ai_hist') or []) if q and h != q]); return {'ok': True}


def index_all(E):
    """V0.7.37 一顆「🔄 建索引」：勾了照片就建照片、勾了影片就接著建影片（cfg ai_idx：photo／video）."""
    K = E.cfg.get('ai_idx') or ['photo']
    if 'photo' in K:
        r = index(E)
        if r.get('ok') and 'video' in K:
            G = _G(E)

            def then():
                time.sleep(3)
                while (G['ev'].get('index') or {}).get('run'): time.sleep(3)
                try: index_videos(E)
                except Exception: E.log.err('🧠 影片建索引')
            threading.Thread(target=then, name='AiThenVid', daemon=True).start()
            r['message'] = (r.get('message') or '') + '；照片做完接著做影片'
        return r
    if 'video' in K: return index_videos(E)
    return {'ok': False, 'message': '照片、影片至少勾一個'}


def index_stop(E):
    _G(E)['vstop'] = True                                                       # V0.8.03 影片分批做：按停就不做下一批
    return worker(E).call('index_stop', timeout=20) if worker(E).alive() else {'ok': True}


def search(E, text='', iid=None, path='', models_=None, k=200, folder='', neg='', b64='', **kx):
    M = _sel(E, models_)
    if not M: return {'ok': False, 'message': '先下載並勾一個模型'}
    kw = {'models': M, 'k': int(k or 200), 'folder': folder or None, **kx}
    if iid: kw['img'] = int(iid)
    elif path: kw['path'] = path
    elif b64: kw['b64'] = b64.split(',', 1)[-1]                                     # 手機拍的／選的照片
    else:
        text = (text or '').strip()
        if not text: return {'ok': False, 'message': '打要找的東西，例如：聖誕節、狗狗、海邊'}
        import re as _re
        ys = _re.findall(r'(?<!\d)((?:19|20)\d\d)(?:年)?(?!\d)', text)                    # V0.7.21 打「2023 聖誕節」＝只找 2023 年拍的
        if ys:
            kw['year'] = int(ys[0]); text = _re.sub(r'(?<!\d)(?:19|20)\d\d(?:年)?(?!\d)', ' ', text).strip() or text
        kw['text'] = text
        if neg: kw['neg'] = neg
        if E.cfg.get('ai_mix') is not False and not kx.get('raw'): kw['boost'] = mix_boost(text)
    r = worker(E).call('search', timeout=300, **kw)
    if r.get('ok') is False and '關掉' in str(r.get('message') or ''):          # V0.8.39 搜尋到一半工人被換掉／關掉：自動再找一次（新的工人）
        try: E.log.w('🧠 搜尋時 AI 工人關掉了，自動再找一次')
        except Exception: pass
        time.sleep(1); r = worker(E).call('search', timeout=300, **kw)
    if r.get('ok'):
        H = E.cfg.get('ai_hist') or []
        if text: E.cfg.set('ai_hist', ([text] + [h for h in H if h != text])[:5])     # V0.7.37 只留 5 個
    return r


def mix_boost(text):
    """V0.7.20 混合找：用 HotZone 的同義字表（聖誕節 → christmas、xmas、santa…）比對路徑檔名；節日比對拍攝日期."""
    try:
        import hz_words as HW
        words = set(); md = None; rg = []
        for t in text.split():
            syn, head, _c = HW.expand(t); words.update(syn)
            h = HW.holiday_ranges(head) if head else None
            if isinstance(h, tuple): md = list(h)
            elif h: rg = [list(x) for x in h]
        return {'words': sorted(words)[:60], 'md': md, 'ranges': rg}
    except Exception: return {'words': [w for w in text.split() if len(w) >= 2]}


def _speed(E, model, img_s, how, n=0, prov=''):
    """V0.7.28 記下「這台電腦」實測的速度（顯示卡名字、每秒幾張、怎麼量的）→ 模型清單顯示這個，不是雲端 CPU 的."""
    try:
        D = dict(E.cfg.get('ai_speed') or {}); g = (gpu(E) or {}).get('name') or ''
        D[model] = {'img_s': round(float(img_s), 1), 'how': how, 'n': int(n or 0), 'gpu': g, 'prov': prov or ('CPU' if E.cfg.get('ai_cpu') else '顯示卡'), 't': time.time()}
        E.cfg.set('ai_speed', D)
    except Exception: pass


def dirs(E, folder='', kind='photo'):
    """V0.7.29 資料夾樹（一層一層）."""
    if not (adir(E) / 'ai.sqlite3').exists(): return {'ok': True, 'dirs': [], 'here': 0, 'folder': ''}
    return worker(E).call('dirs', timeout=60, folder=folder or '', kind=kind, roots=E.cfg.get('ai_folders') or [])


def list_all(E, off=0, lim=300, kind='photo', folder='', pid=None, direct=False):
    """V0.7.29 沒打字時：全部照片（新的在前）."""
    if not (adir(E) / 'ai.sqlite3').exists(): return {'ok': True, 'rows': [], 'n': 0, 'off': 0}
    r = worker(E).call('list', timeout=60, off=int(off), lim=int(lim), kind=kind, folder=folder or None, pid=pid, direct=bool(direct))
    if r.get('ok') is False and not pid:                                        # V0.8.40 AI 工人開不起來／太忙：直接讀索引（唯讀），沒打字照樣列得出來
        try:
            o = _list_ro(E, int(off), int(lim), kind, folder or '', bool(direct)); o['note'] = 'AI 工人沒回應，先直接讀索引：' + str(r.get('message') or '')[:120]; return o
        except Exception as ex:
            try: E.log.w(f'🧠 直接讀索引也失敗：{ex}')
            except Exception: pass
    return r


def _list_ro(E, off, lim, kind, folder, direct):
    """不靠 AI 工人：唯讀打開索引，影片每支一格（有 vids 小表就用，沒有就從畫面表分組）."""
    c = sqlite3.connect(f"file:{adir(E) / 'ai.sqlite3'}?mode=ro", uri=True, timeout=10)
    try:
        f = os.path.normpath(folder).rstrip('\\/') if folder else ''
        has_v = bool(c.execute("SELECT 1 FROM sqlite_master WHERE name='vids'").fetchone()) and (adir(E) / 'vids.ok').exists()
        rows = []
        if kind in ('video', 'all'):
            if has_v: sql, a_ = 'SELECT vid, img, taken, t FROM vids', []
            else: sql, a_ = 'SELECT vid, MIN(id), taken, t FROM img WHERE vid IS NOT NULL AND bad=0', []
            if f: sql += (' WHERE' if has_v else ' AND') + ' (vid LIKE ? OR vid LIKE ?)'; a_ += [f + '\\%', f + '/%']
            if not has_v: sql += ' GROUP BY vid'
            rows += c.execute(sql, a_).fetchall()
        if kind in ('photo', 'all'):
            if f:
                for sep in ('\\', '/'): rows += c.execute('SELECT path, id, taken, t FROM img WHERE path >= ? AND path < ? AND vid IS NULL AND bad=0', (f + sep, f + chr(ord(sep) + 1))).fetchall()
            else: rows += c.execute('SELECT path, id, taken, t FROM img WHERE vid IS NULL AND bad=0').fetchall()
        if f and direct: L = len(f) + 1; rows = [x for x in rows if '\\' not in x[0][L:] and '/' not in x[0][L:]]
        rows.sort(key=lambda x: (-((x[2] or 0) or (x[3] or 0)), -x[1]))
        ids = [x[1] for x in rows[off:off + lim]]; D = {}
        for k in range(0, len(ids), 900):
            g = ids[k:k + 900]
            for a, b, w, h, v, t in c.execute(f"SELECT id, path, w, h, vid, vt FROM img WHERE id IN ({','.join('?' * len(g))})", g): D[a] = (a, b, w, h, v, t)
        R = [D[i] for i in ids if i in D]
        return {'ok': True, 'rows': [{'id': a, 'p': v or b, 's': 0.0, 'w': w, 'h': h, **({'vt': t, 'frame': b} if v else {})} for a, b, w, h, v, t in R], 'n': len(rows), 'off': off}
    finally: c.close()


def bench(E, models_=None, n=32):
    M = _sel(E, models_ or [m for m, *_x in MODELS])
    if not M: return {'ok': False, 'message': '至少要下載一個模型'}
    r = worker(E).call('bench', timeout=1800, models=M, n=int(n))
    for o in (r.get('rows') or []) if r.get('ok') else []:
        if o.get('img_s') and not o.get('error'): _speed(E, o['model'], o['img_s'], '比一比', r.get('n'), o.get('provider') or '')
    return r


def state(E):
    G = _G(E); w = G.get('w'); n = 0; nv = 0
    try:
        p = adir(E) / 'ai.sqlite3'
        if p.exists():
            c = sqlite3.connect(f'file:{p}?mode=ro', uri=True, timeout=5)
            try:
                n = c.execute('SELECT COUNT(*) FROM img WHERE bad=0 AND vid IS NULL').fetchone()[0]; nv = c.execute('SELECT COUNT(DISTINCT vid) FROM img WHERE vid IS NOT NULL').fetchone()[0]
            except Exception: n = c.execute('SELECT COUNT(*) FROM img WHERE bad=0').fetchone()[0]
            finally: c.close()
    except Exception: pass
    return {'installed': installed(E), 'win': os.name == 'nt', 'inst': dict(G['inst']), 'models': models(E), 'folders': E.cfg.get('ai_folders') or [], 'sel': E.cfg.get('ai_models') or [],
            'cpu': bool(E.cfg.get('ai_cpu')), 'index': dict(G['ev'].get('index') or {}), 'n_img': n, 'n_vid': nv, 'worker': bool(w and w.alive()), 'winfo': (w.info if w else {}), 'werr': (w.err if w else ''),
            'hist': E.cfg.get('ai_hist') or [], 'faces': dict(G['ev'].get('faces') or {}), 'face_model': {'have': have_model(E, FACE[0]), 'dl': dict(G['dl'].get(FACE[0]) or {})}, 'kinds': KINDS, 'quick': bool(G.get('quick')), 'idx': E.cfg.get('ai_idx') or ['photo'], 'gpu': gpu(E), 'auto': bool(E.cfg.get('ai_auto')), 'mix': E.cfg.get('ai_mix') is not False, 'fvid': _fst(E), 'rate_est': rate_est(E)}


def thumb(E, iid):
    p = adir(E) / 'ai_th.sqlite3'
    if not p.exists(): return None
    c = sqlite3.connect(f'file:{p}?mode=ro', uri=True, timeout=5)
    try:
        r = c.execute('SELECT jpg FROM th WHERE img=?', (int(iid),)).fetchone(); return r[0] if r else None
    finally: c.close()


def thumbs(E, ids):
    """V0.7.29 一次讀好幾張縮圖（同一個連線，畫面一批一批補上去不卡）."""
    p = adir(E) / 'ai_th.sqlite3'; ids = [int(i) for i in ids]
    if not p.exists() or not ids: return {}
    c = sqlite3.connect(f'file:{p}?mode=ro', uri=True, timeout=5)
    try: return {r[0]: r[1] for r in c.execute(f"SELECT img, jpg FROM th WHERE img IN ({','.join('?' * len(ids))})", ids)}
    finally: c.close()


def preview(E, iid, size=1600):
    """V0.7.34 轉成 JPEG 給手機看（大檔、HEIC、RAW…）；失敗回 None."""
    import base64
    try:
        r = worker(E).call('preview', timeout=60, img=int(iid), size=int(size))
        return base64.b64decode(r['b64']) if r.get('ok') and r.get('b64') else None
    except Exception: return None


def vid_of(E, iid):
    """V0.8.16 影片畫面 → (影片路徑, 第幾秒)."""
    p = adir(E) / 'ai.sqlite3'
    if not p.exists(): return '', 0
    c = sqlite3.connect(f'file:{p}?mode=ro', uri=True, timeout=5)
    try:
        r = c.execute('SELECT vid, vt FROM img WHERE id=?', (int(iid),)).fetchone(); return (r[0] or '', float(r[1] or 0)) if r else ('', 0)
    finally: c.close()


def path_of(E, iid):
    p = adir(E) / 'ai.sqlite3'
    if not p.exists(): return ''
    c = sqlite3.connect(f'file:{p}?mode=ro', uri=True, timeout=5)
    try:
        r = c.execute('SELECT path FROM img WHERE id=?', (int(iid),)).fetchone(); return r[0] if r else ''
    finally: c.close()


def classify(E, paths, dst, mode='copy', note=''):
    """一次分類：把選的照片排進 🚛 穩定搬檔（複製或搬到 dst，同名會自動改名）."""
    if not dst: return {'ok': False, 'message': '選要放到哪個資料夾'}
    P = []; seen = set()
    for a in paths:
        if not a or not os.path.isfile(a): continue
        b = os.path.join(dst, os.path.basename(a)); base, ext = os.path.splitext(b); k = 1
        while b.lower() in seen: k += 1; b = f'{base} ({k}){ext}'
        seen.add(b.lower()); P.append([a, b])
    if not P: return {'ok': False, 'message': '選的照片都找不到了（可能搬走了，重建索引）'}
    import vs_xfer
    return vs_xfer.enqueue_pairs(E, P, 'move' if mode == 'move' else 'copy', dst, note=note or '🧠 AI 找照片')


# ------------------------------------------------------------------ ⑤ 人臉（V0.7.19）：照片裡的臉 → 分成一個一個人 → 取名字、分類（家人、朋友…）
KINDS = ['家人', '朋友', '同事', '名人', '其他']


def faces(E, recluster=False):
    if not have_model(E, FACE[0]): return {'ok': False, 'message': '先下載「人臉」模型（約 190 MB）'}
    r = worker(E).call('faces', timeout=60, recluster=bool(recluster))
    if r.get('ok'): E.log.w('🧠 找人臉')
    return r


def faces_stop(E): return worker(E).call('faces_stop', timeout=20) if worker(E).alive() else {'ok': True}


def people(E, kind='', mn=3, hidden=False): return worker(E).call('people', timeout=60, kind=kind, min=int(mn), hidden=bool(hidden))


def person(E, pid): return worker(E).call('person', timeout=60, pid=int(pid))


def name_person(E, pid, name='', kind=None, hidden=None):
    r = worker(E).call('name', timeout=30, pid=int(pid), name=name, kind=kind, hidden=None if hidden is None else int(bool(hidden)))
    if r.get('ok') and name: E.log.w(f'🧠 人臉取名：{name}' + (f'（{kind}）' if kind else ''))
    return r


def not_person(E, pid, imgs): return worker(E).call('notperson', timeout=30, pid=int(pid), imgs=[int(x) for x in imgs])


def merge(E, into, pids): return worker(E).call('merge', timeout=30, into=int(into), pids=[int(x) for x in pids])


def face_thumb(E, fid):
    p = adir(E) / 'ai_th.sqlite3'
    if not p.exists(): return None
    c = sqlite3.connect(f'file:{p}?mode=ro', uri=True, timeout=5)
    try:
        r = c.execute('SELECT jpg FROM fth WHERE face=?', (int(fid),)).fetchone(); return r[0] if r else None
    finally: c.close()


# ------------------------------------------------------------------ ⑥ 每天自動更新（V0.7.20，預設關）
def start_auto(E):
    G = _G(E)
    if G.get('auto_t') and G['auto_t'].is_alive(): G['auto_E'] = E; return
    G['auto_E'] = E

    def loop():
        while True:
            time.sleep(300)
            e = G.get('auto_E')
            try:
                if not e or not e.cfg.get('ai_auto') or not installed(e): continue
                if getattr(e, 'alive', lambda: True)() is False: return
                h = int(e.cfg.get('ai_auto_h') or 3); today = time.strftime('%Y-%m-%d')
                if time.localtime().tm_hour != h or e.cfg.get('ai_auto_last') == today: continue
                e.cfg.set('ai_auto_last', today); e.log.w('🧠 每天自動更新照片索引')
                if not index(e).get('ok'): continue
                for _ in range(24 * 120):
                    time.sleep(30); ix = G['ev'].get('index') or {}
                    if not ix.get('run'): break
                if have_model(e, FACE[0]) and e.cfg.get('ai_auto_face') is not False: faces(e)
            except Exception:
                try: e.log.err('🧠 自動更新索引')
                except Exception: pass
    def yld():                                                                  # 讓路：轉檔中 → 建索引、找臉先等（轉完自己接著做）
        last = ''
        while True:
            time.sleep(3); e = G.get('auto_E'); w = G.get('w')
            try:
                if not e or not w or not w.alive(): continue
                busy = (G['ev'].get('index') or {}).get('run') or (G['ev'].get('faces') or {}).get('run')
                why = ('轉檔中，先讓顯示卡' if getattr(e, 'cv_active', None) and e.cfg.get('ai_yield') is not False else '') if busy else ''
                if busy and not why:                                            # V0.8.01 跟 💃 跳舞精華輪流用顯示卡（一邊一件）
                    D_ = sys.modules.get('vs_dance')
                    if D_:
                        try: why = D_.brain_should_pause()
                        except Exception: why = ''
                        if busy and not why:                                    # V0.8.63 顯示卡分數：0＝先停；比最高分低＝每 30 秒只跑分數比例那段
                            try:
                                r_ = D_.gw_ratio(e, 'brain')
                                if r_ <= 0: why = '顯示卡分數 0：先停'
                                elif r_ < 0.999 and (time.time() % 30) / 30 >= r_: why = f'照顯示卡分數讓一下（{round(r_ * 100)}%）'
                            except Exception: pass
                if why != last: last = why; w.call('pause', timeout=10, why=why)
            except Exception: pass
    G['auto_t'] = threading.Thread(target=loop, name='AiAuto', daemon=True); G['auto_t'].start()
    threading.Thread(target=yld, name='AiYield', daemon=True).start()
