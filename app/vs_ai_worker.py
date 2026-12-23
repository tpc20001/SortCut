"""🧠 AI 工人（V0.7.18）：用 Data\\ai\\py 那份獨立的 Python 跑（不是 SortCut 本身）。
需要 numpy、pillow；真的模型另外要 onnxruntime(-directml)、tokenizers。SortCut 用一行一個 JSON 跟它講話：
  進：{"id": 1, "op": "search", ...}      出：{"id": 1, "ok": true, ...}；進度是 {"ev": "index", ...}
資料：<data>\\ai.sqlite3（圖片清單、特徵）、<data>\\ai_th.sqlite3（縮圖）、<data>\\models\\<名字>\\（模型）。
模型格式照 immich 放在 HuggingFace 的那種：config.json、visual/model.onnx＋preprocess_cfg.json、textual/model.onnx＋tokenizer.json。
'fake' 模型＝測試用（平均顏色當特徵、「紅／綠／藍」當文字），不用下載任何東西。
"""
import sys, os, json, time, threading, sqlite3, io, traceback, string, base64, argparse
from concurrent.futures import ThreadPoolExecutor

RAW_EXT = ('.cr2', '.cr3', '.nef', '.arw', '.dng', '.raf', '.orf', '.rw2', '.pef', '.srw')
IMG_EXT = ('.jpg', '.jpeg', '.png', '.webp', '.bmp', '.gif', '.tif', '.tiff', '.jfif', '.heic', '.heif') + RAW_EXT
SKIP_DIRS = {'$recycle.bin', 'system volume information', '.vsdata', '_vs_tmp', '_to_delete'}
TH = 256
_out_lock = threading.Lock()
A = None; np = None; Image = None; ImageOps = None


def out(o):
    with _out_lock:
        sys.stdout.write(json.dumps(o, ensure_ascii=False) + '\n'); sys.stdout.flush()


def log(*a):
    try: sys.stderr.write(time.strftime('%m-%d %H:%M:%S ') + ' '.join(str(x) for x in a) + '\n'); sys.stderr.flush()
    except Exception: pass


# ------------------------------------------------------------------ 資料庫
class DB:
    def __init__(self, d):
        os.makedirs(d, exist_ok=True)
        self.c = sqlite3.connect(os.path.join(d, 'ai.sqlite3'), check_same_thread=False, timeout=30); self.lock = threading.RLock()
        c = self.c; c.execute('PRAGMA journal_mode=WAL'); c.execute('PRAGMA synchronous=NORMAL')
        c.execute('ATTACH DATABASE ? AS t', (os.path.join(d, 'ai_th.sqlite3'),)); c.execute('PRAGMA t.journal_mode=WAL')
        c.executescript('''
CREATE TABLE IF NOT EXISTS img(id INTEGER PRIMARY KEY, path TEXT UNIQUE, size INTEGER, mtime REAL, w INTEGER, h INTEGER, bad INTEGER DEFAULT 0, t REAL);
CREATE TABLE IF NOT EXISTS emb(img INTEGER, model TEXT, vec BLOB, PRIMARY KEY(img, model));
CREATE INDEX IF NOT EXISTS emb_m ON emb(model);
CREATE TABLE IF NOT EXISTS face(id INTEGER PRIMARY KEY, img INTEGER, x1 REAL, y1 REAL, x2 REAL, y2 REAL, score REAL, vec BLOB, person INTEGER DEFAULT 0, auto INTEGER DEFAULT 1);
CREATE INDEX IF NOT EXISTS face_i ON face(img);
CREATE INDEX IF NOT EXISTS face_p ON face(person);
CREATE TABLE IF NOT EXISTS facedone(img INTEGER PRIMARY KEY, n INTEGER);
CREATE TABLE IF NOT EXISTS person(id INTEGER PRIMARY KEY, name TEXT DEFAULT '', kind TEXT DEFAULT '', hidden INTEGER DEFAULT 0, cover INTEGER DEFAULT 0, t REAL);
CREATE TABLE IF NOT EXISTS t.th(img INTEGER PRIMARY KEY, jpg BLOB);
CREATE TABLE IF NOT EXISTS t.fth(face INTEGER PRIMARY KEY, jpg BLOB);
''')
        for col in ('vid TEXT', 'vt REAL'):                                    # V0.7.21 影片：這張是哪部影片的第幾秒（預覽圖）
            try: c.execute(f'ALTER TABLE img ADD COLUMN {col}')
            except Exception: pass
        try: c.execute('ALTER TABLE img ADD COLUMN taken REAL')               # V0.7.20 拍攝時間（EXIF）：「聖誕節」也比對 12/20～12/26 拍的
        except Exception: pass
        c.commit()

    def _try(self, fn):                                                         # V0.8.26 資料庫被別的程式鎖住：等一下再試（最多約 3 分鐘），不要整個建索引失敗
        for k in range(6):
            try:
                with self.lock: return fn()
            except sqlite3.OperationalError as ex:
                if 'locked' not in str(ex) or k == 5: raise
                time.sleep(5 + k * 5)

    def q(self, sql, a=()): return self._try(lambda: self.c.execute(sql, a).fetchall())

    def x(self, sql, a=()): return self._try(lambda: self.c.execute(sql, a))

    def many(self, sql, rows): return self._try(lambda: self.c.executemany(sql, rows))

    def commit(self): return self._try(lambda: self.c.commit())


# ------------------------------------------------------------------ 圖片
def load_image(path, want=768):
    """打開一張圖（JPEG 先用小倍率解，快很多）、照 EXIF 轉正 → (RGB 圖, 原圖寬, 原圖高)."""
    if path.lower().endswith(RAW_EXT):                                         # V0.7.25 RAW：讀相機存在裡面的 JPEG 預覽（要 rawpy）
        import rawpy
        with rawpy.imread(path) as r_:
            t_ = r_.extract_thumb()
            im = Image.open(io.BytesIO(t_.data)) if t_.format == rawpy.ThumbFormat.JPEG else Image.fromarray(t_.data)
            im.load()
    else: im = Image.open(path)
    w0, h0 = im.size
    try: im.draft('RGB', (want, want))
    except Exception: pass
    try: im = ImageOps.exif_transpose(im)
    except Exception: pass
    if im.mode != 'RGB': im = im.convert('RGB')
    if max(im.size) > want * 2: im.thumbnail((want * 2, want * 2))
    return im, w0, h0


def taken_of(path):
    """EXIF 拍攝時間 → 本地時間的 epoch；沒有就 0."""
    try:
        ex = Image.open(path).getexif(); v = ex.get_ifd(0x8769).get(36867) or ex.get(306)
        if not v: return 0.0
        return time.mktime(time.strptime(str(v).strip()[:19], '%Y:%m:%d %H:%M:%S'))
    except Exception: return 0.0


def thumb_bytes(im, size=TH):
    t = im.copy(); t.thumbnail((size, size)); b = io.BytesIO(); t.save(b, 'JPEG', quality=74); return b.getvalue()


def walk(folder, skip=()):
    st = [folder]
    while st:
        d = st.pop()
        if skip and os.path.normcase(os.path.abspath(d)).rstrip('\\/') in skip: continue     # V0.8.13 SortCut 自己的 Data\\ai（影片畫面、縮圖）不當照片
        try: it = list(os.scandir(d))
        except OSError: continue
        for e in it:
            try:
                if e.is_dir(follow_symlinks=False):
                    if e.name.lower() not in SKIP_DIRS and not e.name.startswith('.'): st.append(e.path)
                elif e.name.lower().endswith(IMG_EXT) and e.is_file(follow_symlinks=False):
                    s = e.stat(); yield e.path, s.st_size, s.st_mtime
            except OSError: pass


def _nv(vp):
    """V0.8.13 影片路徑存成同一種寫法（Windows：斜線一律反斜線），資料夾才比得到."""
    try: return os.path.normpath(vp) if vp else vp
    except Exception: return vp


def l2(v):
    v = v.astype(np.float32); n = np.linalg.norm(v, axis=-1, keepdims=True); n[n == 0] = 1; return v / n


# ------------------------------------------------------------------ 模型
class Fake:
    """測試用：圖片＝平均顏色（＋一點亮度），文字＝裡面有「紅 red／綠 green／藍 blue／亮 白／暗 黑」."""
    dim = 4; size = 32; kind = 'fake'; provider = 'CPU'

    def embed_images(self, ims):
        V = []
        for im in ims:
            a = np.asarray(im.resize((8, 8)), dtype=np.float32).reshape(-1, 3).mean(0) / 255.0; V.append([a[0], a[1], a[2], a.mean() * 0.2])
        return l2(np.array(V, dtype=np.float32))

    def embed_text(self, s, raw=False, prefix=None):
        s = s.lower(); v = np.zeros(4, dtype=np.float32)
        for k, i in (('紅', 0), ('red', 0), ('綠', 1), ('green', 1), ('藍', 2), ('blue', 2)):
            if k in s: v[i] += 1
        if '白' in s or '亮' in s or 'white' in s: v[:3] += 1
        if not v.any(): v[:] = 1
        return l2(v[None])[0]


GPU_LOCK = threading.Lock()                                                     # V0.7.33 同一時間只讓一個模型用顯示卡（找臉、搜尋一起跑時不打架）


class Sess:
    """包一層：顯示卡跑出錯（例如中文 Windows 的錯誤訊息解不開、顯示卡記憶體不夠）→ 這個模型改用 CPU 再跑一次，之後都用 CPU."""
    def __init__(self, s, path, threads=0): self.s = s; self.path = path; self.threads = threads; self.gpu = s.get_providers()[0] != 'CPUExecutionProvider'

    def get_inputs(self): return self.s.get_inputs()

    def get_outputs(self): return self.s.get_outputs()

    def get_providers(self): return self.s.get_providers()

    def __getattr__(self, k): return getattr(self.__dict__['s'], k)

    def run(self, *a, **k):
        if not self.gpu: return self.s.run(*a, **k)
        for n in range(4):                                                       # V0.9.03 顯示卡記憶體不夠（別的程式剛好佔著）：等 5、15、30 秒再試，不要馬上退到很慢的 CPU
            try:
                with GPU_LOCK: return self.s.run(*a, **k)
            except BaseException as e_:
                if isinstance(e_, (KeyboardInterrupt, SystemExit)): raise
                ex = e_; t_ = str(e_).lower()
                if n == 3 or not any(x in t_ for x in ('memory', 'alloc', '8007000e', '887a')): break
                log(f'顯示卡現在不夠用（{str(e_)[:120]}）：等 {(5, 15, 30)[n]} 秒再試'); time.sleep((5, 15, 30)[n])
        if True:
            log(f'顯示卡跑 {os.path.basename(self.path)} 出錯（{type(ex).__name__}）：改用 CPU')
            import onnxruntime as ort
            so = ort.SessionOptions(); so.log_severity_level = 3
            if self.threads: so.intra_op_num_threads = self.threads
            self.s = ort.InferenceSession(self.path, sess_options=so, providers=['CPUExecutionProvider']); self.gpu = False
            return self.s.run(*a, **k)


def make_session(path, threads=0):
    import onnxruntime as ort
    avail = ort.get_available_providers(); want = [p for p in ('DmlExecutionProvider', 'CUDAExecutionProvider') if p in avail and not A.cpu] + ['CPUExecutionProvider']
    last = None
    for i in range(len(want)):
        try:
            so = ort.SessionOptions(); so.log_severity_level = 3
            if threads: so.intra_op_num_threads = threads
            if want[i] == 'DmlExecutionProvider': so.enable_mem_pattern = False; so.execution_mode = ort.ExecutionMode.ORT_SEQUENTIAL
            s = ort.InferenceSession(path, sess_options=so, providers=want[i:]); log(f'載入 {path} → {s.get_providers()[0]}'); return Sess(s, path, threads)
        except Exception as ex: last = ex; log(f'{want[i]} 載入 {os.path.basename(path)} 失敗：{ex}')
    raise RuntimeError(f'載入不了 {path}：{last}')


NPT = {'tensor(float)': 'float32', 'tensor(float16)': 'float16', 'tensor(uint8)': 'uint8', 'tensor(int32)': 'int32', 'tensor(int64)': 'int64'}
_PUNCT = str.maketrans('', '', string.punctuation)


class Clip:
    """immich 格式的 CLIP／SigLIP：visual/model.onnx（圖 → 特徵）、textual/model.onnx＋tokenizer.json（字 → 特徵）."""
    kind = 'clip'
    lang = 'zho_Hant'                                                             # NLLB 的語言碼（CI 比過再定）

    def __init__(self, mdir, name):
        self.dir = mdir; self.name = name; self.t_load = time.time()
        self.cfg = json.load(open(os.path.join(mdir, 'config.json'), encoding='utf-8')) if os.path.exists(os.path.join(mdir, 'config.json')) else {}
        pre = json.load(open(os.path.join(mdir, 'visual', 'preprocess_cfg.json'), encoding='utf-8'))
        sz = pre.get('size', 224); self.size = int(sz[0] if isinstance(sz, (list, tuple)) else sz)
        self.mean = np.array(pre.get('mean', [0.5, 0.5, 0.5]), dtype=np.float32); self.std = np.array(pre.get('std', [0.5, 0.5, 0.5]), dtype=np.float32)
        self.resample = getattr(Image.Resampling, str(pre.get('interpolation', 'bicubic')).upper(), Image.Resampling.BICUBIC)
        self.resize_mode = pre.get('resize_mode', 'shortest')
        self.vis = make_session(os.path.join(mdir, 'visual', 'model.onnx')); i0 = self.vis.get_inputs()[0]
        self.v_name = i0.name; self.v_dt = NPT.get(i0.type, 'float32'); self.v_u8 = self.v_dt == 'uint8'; sh = list(i0.shape)
        self.v_cf = (not self.v_u8) or (len(sh) == 4 and sh[1] == 3)                 # 浮點的都是 NCHW；uint8 的看形狀
        self.v_batch = not (len(sh) and isinstance(sh[0], int))                       # 第一維不是固定數字＝可以一次好幾張
        self.provider = {'DmlExecutionProvider': 'DirectML（顯示卡）', 'CUDAExecutionProvider': 'CUDA（顯示卡）'}.get(self.vis.get_providers()[0], 'CPU')
        self.txt = None; self.tok = None; self.dim = 0
        log(f'{name}：圖 {self.size}px {self.resize_mode} 輸入 {i0.name} {i0.type} {sh}；輸出 {[(o.name, o.shape) for o in self.vis.get_outputs()]}；{self.provider}')

    def _prep(self, im):
        s = self.size
        if self.resize_mode == 'squash': im = im.resize((s, s), resample=self.resample)
        else:
            w, h = im.size
            im = im.resize((s, max(s, int(h / w * s))) if w < h else (max(s, int(w / h * s)), s), resample=self.resample)
            l = int(im.size[0] / 2 - s / 2); u = int(im.size[1] / 2 - s / 2); im = im.crop((l, u, l + s, u + s))
        a = np.asarray(im, dtype=np.uint8)
        if self.v_u8: return a.transpose(2, 0, 1) if self.v_cf else a
        f = a.astype(np.float32) / 255.0; f = (f - self.mean) / self.std
        return f.transpose(2, 0, 1).astype(self.v_dt)

    def _run_vis(self, X):
        o = self.vis.run(None, {self.v_name: X})[0]; o = np.asarray(o, dtype=np.float32)
        return o.reshape(X.shape[0], -1)

    def embed_images(self, ims):
        if len(ims) > 3:                                                         # V0.9.03 縮圖那一步幾條線一起做（以前一張一張，顯示卡在旁邊等）
            if not hasattr(self, '_pp'): self._pp = ThreadPoolExecutor(max(2, min(6, (os.cpu_count() or 4) // 2)))
            X = np.stack(list(self._pp.map(self._prep, ims)))
        else: X = np.stack([self._prep(im) for im in ims])
        if self.v_batch and len(ims) > 1:
            try: return l2(self._run_vis(X))
            except Exception as ex: log(f'{self.name} 一次多張不行（{str(ex)[:120]}）→ 改一張一張'); self.v_batch = False
        return l2(np.concatenate([self._run_vis(X[i:i + 1]) for i in range(len(ims))]))

    def _load_txt(self):
        from tokenizers import Tokenizer
        td = os.path.join(self.dir, 'textual'); tc = self.cfg.get('text_cfg') or {}
        tk = json.load(open(os.path.join(td, 'tokenizer_config.json'), encoding='utf-8')) if os.path.exists(os.path.join(td, 'tokenizer_config.json')) else {}
        tok = Tokenizer.from_file(os.path.join(td, 'tokenizer.json')); ctx = int(tc.get('context_length', 77)); pad = tk.get('pad_token')
        if isinstance(pad, dict): pad = pad.get('content')
        pid = tok.token_to_id(pad) if pad else None
        if pid is None:
            for pad in ('<pad>', '[PAD]', '<|endoftext|>', '!'):
                pid = tok.token_to_id(pad)
                if pid is not None: break
        if pid is not None: tok.enable_padding(length=ctx, pad_token=pad, pad_id=pid)
        tok.enable_truncation(max_length=ctx)
        self.canon = ((tc.get('tokenizer_kwargs') or {}).get('clean') == 'canonicalize'); self.tok = tok
        self.txt = make_session(os.path.join(td, 'model.onnx'), threads=4)
        self.t_in = [(n.name, NPT.get(n.type, 'int32'), list(n.shape)) for n in self.txt.get_inputs()]
        self.t_emb = None; meta = {}
        try: meta = self.txt.get_modelmeta().custom_metadata_map or {}
        except Exception: pass
        if any(n == 'token_embeds' for n, _d, _s in self.t_in): self.t_emb = self._mapped(os.path.join(td, 'model.onnx'), meta.get('embedding'))
        log(f'{self.name}：字 輸入 {self.t_in}；長度 {ctx}、pad {pad!r}={pid}、canonicalize={self.canon}、meta={list(meta)}')

    @staticmethod
    def _mapped(model_path, name):
        """文字模型把「字 → 向量」那張表留在外面的檔案（immich 新格式）：照 ONNX 裡寫的位置讀出來."""
        try: import onnx
        except ImportError:
            import subprocess
            subprocess.run([sys.executable, '-m', 'pip', 'install', '--no-warn-script-location', '--disable-pip-version-check', '-q', 'onnx'], check=True); import onnx
        ini = next(i for i in onnx.load(model_path, load_external_data=False).graph.initializer if i.name == name)
        d = {e.key: e.value for e in ini.external_data}; dt = onnx.helper.tensor_dtype_to_np_dtype(ini.data_type)
        return np.memmap(os.path.join(os.path.dirname(model_path), d['location']), dtype=dt, mode='r', offset=int(d.get('offset', 0)), shape=tuple(ini.dims))

    def embed_text(self, s, raw=False, prefix=None):
        if self.txt is None: self._load_txt()
        s = ' '.join(str(s).split()); cjk = any('一' <= ch <= '鿿' for ch in s)
        if raw: pass
        elif cjk and 3 <= len(s) <= 5 and '照片' not in s and '的' not in s: s = f'一張{s}的照片'    # V0.7.20 雲端比過：三到五個字包成一句話比較準；一兩個字原樣
        elif not cjk and s and len(s.split()) <= 3 and not s.lower().startswith(('a ', 'an ', 'the ')): s = f'a photo of {s}'
        if self.canon: s = s.translate(_PUNCT).lower()
        if self.name.startswith('nllb'): s = (prefix if prefix is not None else ('' if len(s) <= 2 else self.lang) if cjk else 'eng_Latn') + s   # V0.7.19 雲端比過：一兩個中文字不加語言碼最準（貓 → 貓）、一句話加 zho_Hant
        e = self.tok.encode(s); feed = {}; ids = np.array([e.ids])
        for n, dt, _sh in self.t_in:
            if n == 'token_embeds': feed[n] = np.asarray(self.t_emb[ids[0]])[None]
            elif 'mask' in n: feed[n] = np.array([e.attention_mask], dtype=dt)
            elif 'type' in n: feed[n] = np.zeros_like(ids, dtype=dt)
            else: feed[n] = ids.astype(dt)
        o = np.asarray(self.txt.run(None, feed)[0], dtype=np.float32).reshape(1, -1)
        return l2(o)[0]


class Models:
    def __init__(self, data): self.data = data; self.m = {}; self.used = {}; self.lock = threading.RLock()

    def get(self, name):
        with self.lock:
            self.used[name] = time.time()
            if name not in self.m:
                t = time.time()
                self.m[name] = Fake() if name == 'fake' else Face(os.path.join(self.data, 'models', name)) if name == 'buffalo_l' else Clip(os.path.join(self.data, 'models', name), name)
                self.m[name].load_s = round(time.time() - t, 1)
            return self.m[name]

    def unload_idle(self, sec=300):
        with self.lock:
            for k in [k for k, t in self.used.items() if time.time() - t > sec and k in self.m]:
                log(f'{k} 閒了 {sec} 秒：從記憶體放掉'); self.m.pop(k, None)

    def unload(self):
        with self.lock: self.m.clear()


# ------------------------------------------------------------------ 建索引
class Indexer(threading.Thread):
    def __init__(self, W, folders, models, items=None, partial=False):
        super().__init__(daemon=True, name='AiIndex'); self.W = W; self.folders = folders; self.models = models; self.stop = False; self.items = items; self.partial = partial   # V0.8.23 partial＝只交這一批（不檢查別的有沒有被刪）
        self.st = {'ev': 'index', 'run': True, 'stage': 'scan', 'done': 0, 'total': 0, 'err': 0, 'rate': 0.0, 'cur': '', 't0': time.time(), 'models': models, 'msg': '看有哪些照片…', 'scan_n': 0}

    def emit(self, force=False):
        if self.st.get('done') != getattr(self, '_dl', None): self._dl = self.st.get('done'); self.tp = time.time()   # V0.8.48 上次有進度的時間
        if force or time.time() - getattr(self, '_te', 0) > 0.5: self._te = time.time(); out(dict(self.st))

    def brief(self):
        """V0.8.48 別人問「前一個索引是誰」：照片還是影片、做到哪、多久沒動、是不是在讓路."""
        st = self.st; now = time.time()
        return {'kind': 'video' if self.items is not None else 'photo', 'stage': st.get('stage'), 'done': st.get('done', 0), 'total': st.get('total', 0), 'msg': str(st.get('msg') or '')[:80],
                'hold': st.get('hold') or '', 'age': round(now - st.get('t0', now)), 'idle': round(now - getattr(self, 'tp', st.get('t0', now))), 'stop': self.stop}

    def run(self):
        st = self.st; db = self.W.db
        try:
            files = {}; okroots = []; vm = {}
            vids = self.items is not None
            st['fixed'] = self.W.repair()                                        # V0.8.13 以前被當成照片的影片畫面：先改回來（不用重算）
            for fp, vp, vt in (self.items or []):                               # 影片的預覽圖：[圖, 影片, 第幾秒]
                if not vp: continue
                try: x = os.stat(fp); files[fp] = (x.st_size, x.st_mtime); vm[fp] = (_nv(vp), vt)
                except OSError: pass
                st['scan_n'] = len(files); self.emit()
            skip = {os.path.normcase(os.path.abspath(self.W.data)).rstrip('\\/')}
            vpaths = set() if vids else {r[0] for r in db.q('SELECT path FROM img WHERE vid IS NOT NULL')}
            for f in ([] if vids else self.folders):
                if not os.path.isdir(f): continue
                okroots.append(os.path.normcase(os.path.normpath(f)).rstrip('\\/') + os.sep)
                for p, sz, mt in walk(f, skip):
                    if self.stop: break
                    if p in vpaths: continue                                    # V0.8.13 已經是「影片畫面」的不要又當成照片（會把影片那筆蓋掉）
                    files[p] = (sz, mt); st['scan_n'] = len(files); self.emit()
            if vids:                                                            # V0.8.13 影片：這次交來的畫面不管以前記成什麼都認（記錯的直接改對，不重算、不換編號）
                have = {}; fix = []
                for p, i_, sz_, mt_, bad_, vid_, vt_ in db.q('SELECT path, id, size, mtime, bad, vid, vt FROM img'):
                    if p in vm:
                        have[p] = (i_, sz_, mt_, bad_)
                        if vid_ != vm[p][0] or (vt_ or 0) != (vm[p][1] or 0): fix.append((vm[p][0], vm[p][1], i_))
                    elif vid_ is not None: have[p] = (i_, sz_, mt_, bad_)
                for i in range(0, len(fix), 500): db.many('UPDATE img SET vid=?, vt=?, taken=0 WHERE id=?', fix[i:i + 500])
                if fix:
                    db.commit(); self.W.mat.clear(); st['fixed'] = (st.get('fixed') or 0) + len(fix)
                    if self.W.vok: self.W.vids_reset()
            else: have = {r[0]: (r[1], r[2], r[3], r[4]) for r in db.q('SELECT path, id, size, mtime, bad FROM img WHERE vid IS NULL')}
            embs = {m: {r[0] for r in db.q('SELECT img FROM emb WHERE model=?', (m,))} for m in self.models}
            drv = {}

            def there(p):                                                       # V0.8.13 那顆硬碟沒接上（讀不到）≠ 畫面刪掉了：索引留著
                d = os.path.splitdrive(p)[0]
                if not d: return True
                if d not in drv: drv[d] = os.path.exists(d + os.sep)
                return drv[d]
            gone = [] if self.partial else [v[0] for p, v in have.items() if p not in files and (there(p) if vids else any(os.path.normcase(p).startswith(r) for r in okroots))]   # 資料夾讀得到、檔案不在了才拿掉
            if gone and not self.stop:
                for i in range(0, len(gone), 500):
                    g = gone[i:i + 500]; qm = ','.join('?' * len(g))
                    db.x(f'DELETE FROM emb WHERE img IN ({qm})', g); db.x(f'DELETE FROM t.th WHERE img IN ({qm})', g); db.x(f'DELETE FROM face WHERE img IN ({qm})', g); db.x(f'DELETE FROM facedone WHERE img IN ({qm})', g); db.x(f'DELETE FROM img WHERE id IN ({qm})', g); db.x(f'DELETE FROM vids WHERE img IN ({qm})', g)
                db.commit(); self.W.mat.clear()
            todo = []
            for p, (sz, mt) in files.items():
                h = have.get(p)
                if h is None or h[1] != sz or abs((h[2] or 0) - mt) > 2: todo.append((p, sz, mt, h[0] if h else None, list(self.models), True))
                elif not h[3]:
                    need = [m for m in self.models if h[0] not in embs[m]]
                    if need: todo.append((p, sz, mt, h[0], need, False))
            R = db.q('SELECT id, path FROM img WHERE taken IS NULL AND bad=0')         # 以前算好、還沒讀拍攝時間的：先補（新的邊算邊讀）
            if R and not self.stop:
                st['msg'] = f'讀拍攝時間 {len(R):,} 張…'; self.emit(True)
                for i in range(0, len(R), 200):
                    if self.stop: break
                    db.many('UPDATE img SET taken=? WHERE id=?', [(taken_of(p), iid) for iid, p in R[i:i + 200]]); db.commit()
            st.update(stage='embed', total=len(todo), gone=len(gone), n_files=len(files), vids=vids, msg=f"{len(files):,} 張{'影片預覽圖' if vids else '照片'}，要算 {len(todo):,} 張"); self.emit(True)
            M = {m: self.W.models.get(m) for m in self.models} if todo else {}
            want = max([getattr(x, 'size', 224) for x in M.values()] + [TH]) if M else TH
            B = 8; t0 = time.time(); n0 = 0

            def dec(it):
                try:
                    im, w, h = load_image(it[0], want)
                    tk = (0 if it[0] in vm else taken_of(it[0])) if it[5] else None    # V0.7.31 拍攝時間邊算邊讀（不用等全部算完）
                    return it, im, w, h, (thumb_bytes(im), tk) if it[5] else (None, None)
                except Exception as ex: return it, None, 0, 0, (str(ex)[:100], None)
            with ThreadPoolExecutor(4) as pool:
                for i in range(0, len(todo), B * 4):
                    if self.stop: break
                    R = list(pool.map(dec, todo[i:i + B * 4]))
                    for j in range(0, len(R), B):
                        self.W.hold(st, self.emit, lambda: self.stop)
                        if self.stop: break
                        chunk = R[j:j + B]; good = []
                        for it, im, w, h, thk in chunk:
                            th, tk = thk
                            p, sz, mt, iid, need, fresh = it
                            if im is None:
                                st['err'] += 1
                                if iid is None: db.x('INSERT OR REPLACE INTO img(path,size,mtime,w,h,bad,t,vid,vt) VALUES(?,?,?,?,?,1,?,?,?)', (p, sz, mt, 0, 0, time.time(), *(vm.get(p) or (None, None))))
                                else: db.x('UPDATE img SET size=?, mtime=?, bad=1 WHERE id=?', (sz, mt, iid))
                                continue
                            if iid is None: iid = db.x('INSERT OR REPLACE INTO img(path,size,mtime,w,h,bad,t,vid,vt,taken) VALUES(?,?,?,?,?,0,?,?,?,?)', (p, sz, mt, w, h, time.time(), *(vm.get(p) or (None, None)), 0 if p in vm else tk)).lastrowid
                            elif fresh:
                                db.x('UPDATE img SET size=?, mtime=?, w=?, h=?, bad=0, taken=? WHERE id=?', (sz, mt, w, h, tk, iid)); db.x('DELETE FROM emb WHERE img=?', (iid,)); db.x('DELETE FROM face WHERE img=?', (iid,)); db.x('DELETE FROM facedone WHERE img=?', (iid,))
                            if th: db.x('INSERT OR REPLACE INTO t.th(img, jpg) VALUES(?,?)', (iid, th))
                            if p in vm and vm[p][0]: db.x('INSERT OR IGNORE INTO vids(vid, img, size, taken, t) VALUES(?,?,?,0,?)', (vm[p][0], iid, sz, time.time()))   # V0.8.38
                            good.append((iid, im, need))
                        for m, mod in M.items():
                            g = [(iid, im) for iid, im, need in good if m in need]
                            if not g: continue
                            V = mod.embed_images([im for _i, im in g]).astype(np.float16)
                            db.many('INSERT OR REPLACE INTO emb(img, model, vec) VALUES(?,?,?)', [(iid, m, V[k].tobytes()) for k, (iid, _im) in enumerate(g)])
                        db.commit(); st['done'] += len(chunk); st['cur'] = chunk[-1][0][0]
                        el = time.time() - t0
                        if el > 1: st['rate'] = round((st['done'] - n0) / el, 1); st['eta'] = round((st['total'] - st['done']) / st['rate']) if st['rate'] > 0 else None
                        self.emit()
            if st['done'] and todo: st['rate'] = round(st['done'] / max(0.05, time.time() - t0), 1)          # 整段的平均（這台電腦實測）
            self.W.mat.clear()
            st['msg'] = ('⏹ 停了' if self.stop else '✅ 索引好了') + f"：這次算了 {st['done']:,} 張" + (f"、讀不了 {st['err']:,} 張" if st['err'] else '') + (f"、拿掉不在的 {len(gone):,} 張" if gone else '') + f"（{time.time() - st['t0']:.0f} 秒）"
        except Exception as ex:
            st['msg'] = f'建索引出錯：{type(ex).__name__}: {ex}'; st['error'] = traceback.format_exc()[-1500:]; log(traceback.format_exc())
        finally:
            st['run'] = False; st['stage'] = 'done'; st['t1'] = time.time(); self.emit(True)


# ------------------------------------------------------------------ 人臉（V0.7.19）：immich 的 buffalo_l（SCRFD 找臉＋ArcFace 臉的特徵）
ARC = [[38.2946, 51.6963], [73.5318, 51.5014], [56.0252, 71.7366], [41.5493, 92.3655], [70.7299, 92.2041]]   # 112×112 臉的五個點（眼、鼻、嘴角）


def _sim(src, dst):
    """src 五點 → dst 五點的相似變換（Umeyama），回 2×3."""
    src = np.asarray(src, np.float64); dst = np.asarray(dst, np.float64); n = src.shape[0]
    ms, md = src.mean(0), dst.mean(0); sc, dc = src - ms, dst - md
    A = dc.T @ sc / n; d = np.ones(2)
    if np.linalg.det(A) < 0: d[1] = -1
    U, S, Vt = np.linalg.svd(A); R = U @ np.diag(d) @ Vt
    scale = (S * d).sum() / ((sc ** 2).sum() / n); t = md - scale * R @ ms
    return np.hstack([scale * R, t[:, None]])


def _nms(b, sc, th=0.4):
    x1, y1, x2, y2 = b.T; ar = (x2 - x1 + 1) * (y2 - y1 + 1); o = sc.argsort()[::-1]; keep = []
    while o.size:
        i = o[0]; keep.append(i)
        xx1 = np.maximum(x1[i], x1[o[1:]]); yy1 = np.maximum(y1[i], y1[o[1:]]); xx2 = np.minimum(x2[i], x2[o[1:]]); yy2 = np.minimum(y2[i], y2[o[1:]])
        inter = np.maximum(0, xx2 - xx1 + 1) * np.maximum(0, yy2 - yy1 + 1); o = o[1:][inter / (ar[i] + ar[o[1:]] - inter) <= th]
    return keep


class Face:
    kind = 'face'

    def __init__(self, mdir):
        self.det = make_session(os.path.join(mdir, 'detection', 'model.onnx')); self.rec = make_session(os.path.join(mdir, 'recognition', 'model.onnx'))
        self.din = self.det.get_inputs()[0].name; self.rin = self.rec.get_inputs()[0].name; self.size = 640; self.thr = 0.6; self._ac = {}
        self.provider = {'DmlExecutionProvider': 'DirectML（顯示卡）'}.get(self.det.get_providers()[0], 'CPU')

    def detect(self, im):
        w, h = im.size; S = self.size; r = min(S / w, S / h); nw, nh = max(1, int(w * r)), max(1, int(h * r))
        c = Image.new('RGB', (S, S)); c.paste(im.resize((nw, nh), Image.Resampling.BILINEAR), (0, 0))
        x = ((np.asarray(c, np.float32) - 127.5) / 128.0).transpose(2, 0, 1)[None]
        O = [np.asarray(o) for o in self.det.run(None, {self.din: x})]
        O = [o[0] if o.ndim == 3 else o for o in O]; fmc = len(O) // 3; B = []; K = []; Sc = []
        for i, st in enumerate((8, 16, 32)[:fmc]):
            sc = O[i].reshape(-1); bb = O[i + fmc].reshape(-1, 4) * st; kp = O[i + 2 * fmc].reshape(-1, 10) * st
            g = S // st; key = (g, st)
            if key not in self._ac:
                yy, xx = np.mgrid[:g, :g]; a = (np.stack([xx, yy], -1).reshape(-1, 2) * st).astype(np.float32); self._ac[key] = np.repeat(a, len(sc) // (g * g), 0)
            a = self._ac[key]; m = sc >= self.thr
            if not m.any(): continue
            a = a[m]; bb = bb[m]; kp = kp[m]
            B.append(np.stack([a[:, 0] - bb[:, 0], a[:, 1] - bb[:, 1], a[:, 0] + bb[:, 2], a[:, 1] + bb[:, 3]], -1))
            K.append(kp.reshape(-1, 5, 2) + a[:, None, :])
            Sc.append(sc[m])
        if not B: return []
        B = np.concatenate(B) / r; K = np.concatenate(K) / r; Sc = np.concatenate(Sc); keep = _nms(B, Sc)
        return [(B[i], K[i], float(Sc[i])) for i in keep]

    def embed(self, im, kps):
        M = _sim(ARC, kps)                                                      # 臉 112×112 → 原圖（PIL 要的是反過來的）
        crop = im.transform((112, 112), Image.Transform.AFFINE, M.reshape(-1).tolist(), resample=Image.Resampling.BILINEAR)
        x = ((np.asarray(crop, np.float32) - 127.5) / 127.5).transpose(2, 0, 1)[None]
        v = np.asarray(self.rec.run(None, {self.rin: x})[0], np.float32).reshape(-1)
        return v / max(1e-6, np.linalg.norm(v)), crop


class FaceJob(threading.Thread):
    def __init__(self, W, recluster=False):
        super().__init__(daemon=True, name='AiFace'); self.W = W; self.stop = False; self.recluster = recluster
        self.st = {'ev': 'faces', 'run': True, 'stage': 'faces', 'done': 0, 'total': 0, 'n_face': 0, 'err': 0, 'rate': 0.0, 't0': time.time(), 'msg': '找臉…'}

    def emit(self, force=False):
        if force or time.time() - getattr(self, '_te', 0) > 0.5: self._te = time.time(); out(dict(self.st))

    def run(self):
        st = self.st; db = self.W.db
        try:
            todo = db.q('SELECT id, path FROM img WHERE bad=0 AND vid IS NULL AND id NOT IN (SELECT img FROM facedone) ORDER BY id')
            st['total'] = len(todo); self.emit(True); t0 = time.time()
            F = self.W.models.get('buffalo_l') if todo else None
            for k, (iid, p) in enumerate(todo):
                self.W.hold(st, self.emit, lambda: self.stop)
                if self.stop: break
                n = 0
                try:
                    im, _w, _h = load_image(p, 1280)
                    for box, kps, sc in F.detect(im):
                        if (box[2] - box[0]) < 24 or (box[3] - box[1]) < 24: continue          # 太小的臉不算（認不準）
                        v, crop = F.embed(im, kps); W_, H_ = im.size
                        fid = db.x('INSERT INTO face(img,x1,y1,x2,y2,score,vec) VALUES(?,?,?,?,?,?,?)', (iid, float(box[0] / W_), float(box[1] / H_), float(box[2] / W_), float(box[3] / H_), sc, v.astype(np.float16).tobytes())).lastrowid
                        b = io.BytesIO(); crop.save(b, 'JPEG', quality=82); db.x('INSERT OR REPLACE INTO t.fth(face,jpg) VALUES(?,?)', (fid, b.getvalue())); n += 1
                except Exception as ex: st['err'] += 1; log(f'找臉 {p}：{ex}')
                db.x('INSERT OR REPLACE INTO facedone(img,n) VALUES(?,?)', (iid, n)); st['done'] = k + 1; st['n_face'] += n
                if k % 20 == 19: db.commit()
                el = time.time() - t0
                if el > 1: st['rate'] = round(st['done'] / el, 1); st['eta'] = round((st['total'] - st['done']) / st['rate']) if st['rate'] else None
                self.emit()
            db.commit(); st.update(stage='cluster', msg='分人…'); self.emit(True)
            np_ = self.W.cluster(self.recluster)
            st['msg'] = ('⏹ 停了' if self.stop else '✅ 人臉好了') + f"：看了 {st['done']:,} 張、找到 {st['n_face']:,} 張臉；分成 {np_:,} 個人（{time.time() - st['t0']:.0f} 秒）"
        except Exception as ex:
            st['msg'] = f'找臉出錯：{type(ex).__name__}: {ex}'; log(traceback.format_exc())
        finally:
            st['run'] = False; st['stage'] = 'done'; self.emit(True)


# ------------------------------------------------------------------ 工人
HUBW = ['照片', '一張圖片', '畫面', '影片截圖', '一個場景', '人', '房間', '東西', '直播', '螢幕', 'photo', 'a picture', 'an image', 'a scene', 'a video frame', 'something']   # V0.8.19 「一般的字」：用來量每張畫面有多「跟什麼都像」


class Worker:
    def __init__(self, data):
        self.data = data; self.db = DB(data); self.models = Models(data); self.idx = None; self.mat = {}; self.last = time.time(); self.fixed = 0
        self.fixed = self.repair(); self.vok = False
        threading.Thread(target=self._vfill, name='VidsFill', daemon=True).start()

    def _vfill(self):
        """V0.8.38 每支影片一筆（vids 表）：沒打字列影片、資料夾樹只查這張小表（以前每次都把幾十萬張畫面全部掃一遍，等太久就什麼都沒出來）."""
        try:
            self.db.x('CREATE TABLE IF NOT EXISTS vids(vid TEXT PRIMARY KEY, img INTEGER, size INTEGER, taken REAL, t REAL)'); self.db.commit()   # V0.8.40 不放在開工人的那一步（資料庫被鎖住時工人一開就關）
            mk = os.path.join(self.data, 'vids.ok')
            if not os.path.exists(mk):
                t0 = time.time(); self.db.x('DELETE FROM vids'); self.db.commit()
                mx = self.db.q('SELECT MAX(id) FROM img')[0][0] or 0
                for a_ in range(0, mx + 1, 20000):                              # V0.8.39 一小段一小段做（以前一次整張表，資料庫鎖住好幾分鐘 → 建索引、搜尋都在等）
                    self.db.x('INSERT OR IGNORE INTO vids(vid, img, size, taken, t) SELECT vid, MIN(id), size, taken, t FROM img WHERE id >= ? AND id < ? AND vid IS NOT NULL AND bad=0 GROUP BY vid', (a_, a_ + 20000)); self.db.commit()
                    time.sleep(0.05)
                open(mk, 'w').write('1'); log(f'vids: 建好 {self.db.q("SELECT COUNT(*) FROM vids")[0][0]} 支（{time.time() - t0:.0f} 秒）')
            self.vok = True
        except Exception: log(traceback.format_exc())

    def vids_reset(self):
        """影片編號改過（repair）→ 下次重建 vids 表."""
        try: os.remove(os.path.join(self.data, 'vids.ok'))
        except OSError: pass
        self.vok = False; threading.Thread(target=self._vfill, name='VidsFill', daemon=True).start()

    def repair(self):
        """V0.8.13 自己修：存在 <data>\\vframes\\<key>\\ 的影片畫面，如果索引裡沒記「是哪支影片」（被當成照片）→ 照 meta.json 補回去；特徵、縮圖都留著不用重算.
        回傳修了幾筆."""
        n = 0
        try:
            db = self.db; pre = os.path.normcase(os.path.abspath(os.path.join(self.data, 'vframes'))).rstrip('\\/') + os.sep; M = {}; U = []
            for iid, p in db.q("SELECT id, path FROM img WHERE vid IS NULL AND path LIKE '%vframes%'"):
                if not os.path.normcase(os.path.abspath(p)).startswith(pre): continue
                d = os.path.dirname(p)
                if d not in M:
                    try:
                        with open(os.path.join(d, 'meta.json'), encoding='utf-8') as f: M[d] = json.load(f)
                    except Exception: M[d] = None
                m = M[d]
                if not m or not m.get('vp'): continue
                try: vt = (int(os.path.splitext(os.path.basename(p))[0][1:]) - 1) * int(m.get('step') or 2)
                except ValueError: vt = 0
                U.append((_nv(m['vp']), vt, iid))
            for i in range(0, len(U), 500): db.many('UPDATE img SET vid=?, vt=?, taken=0 WHERE id=?', U[i:i + 500])
            n = len(U)
            if os.sep == '\\':                                                  # 影片路徑寫成斜線的（F:/x\\a.mp4）→ 改成反斜線，點資料夾才比得到
                n += db.x("UPDATE img SET vid=REPLACE(vid, '/', '\\') WHERE vid LIKE '%/%'").rowcount or 0
            if n:
                db.commit(); self.mat.clear(); log(f'repair: 修好 {n} 筆影片畫面')
                if getattr(self, 'vok', False): self.vids_reset()
        except Exception: log(traceback.format_exc())
        return n

    def op_repair(self, r): return {'n': self.repair()}

    def op_vdiag(self, r):
        """V0.8.13 檢查：這些影片（[影片, 畫面資料夾]）真的找得到的有幾支；畫面幾張、讀不了幾張、沒記影片幾張、還沒算特徵幾張."""
        ms = r.get('models') or []; o = {'n': 0, 'idx': 0, 'rows': 0, 'bad': 0, 'novid': 0, 'noemb': 0, 'miss': []}
        for vp, d in r.get('vids') or []:
            o['n'] += 1; d_ = d.rstrip('\\/')
            R = self.db.q('SELECT id, vid, bad FROM img WHERE path >= ? AND path < ?', (d_ + os.sep, d_ + chr(ord(os.sep) + 1)))
            good = [i for i, v, b in R if v is not None and not b]
            o['rows'] += len(R); o['bad'] += sum(1 for _i, _v, b in R if b); o['novid'] += sum(1 for _i, v, _b in R if v is None)
            ne = len(good)
            for m in ms:
                c = 0
                for k in range(0, len(good), 900):
                    g = good[k:k + 900]; c += self.db.q(f"SELECT COUNT(*) FROM emb WHERE model=? AND img IN ({','.join('?' * len(g))})", [m] + g)[0][0]
                ne = min(ne, c)
            o['noemb'] += len(good) - ne
            if ne > 0: o['idx'] += 1
            elif len(o['miss']) < 5: o['miss'].append(os.path.basename(vp))
        return o

    def matrix(self, model):
        n = self.db.q('SELECT COUNT(*), MAX(rowid) FROM emb WHERE model=?', (model,))[0]; c = self.mat.get(model)
        if c and c[0] == n: return c[1], c[2]
        R = self.db.q('SELECT img, vec FROM emb WHERE model=?', (model,))
        if not R: return np.zeros(0, dtype=np.int64), np.zeros((0, 1), dtype=np.float32)
        ids = np.array([r[0] for r in R], dtype=np.int64); Mx = np.frombuffer(b''.join(r[1] for r in R), dtype=np.float16).reshape(len(R), -1)
        self.mat[model] = (n, ids, Mx); return ids, Mx

    def vmask(self):
        n = self.db.q('SELECT COUNT(*), MAX(id) FROM img WHERE vid IS NOT NULL')[0]; c = self.mat.get('#vid')
        if c and c[0] == n: return c[1]
        a = np.array([r[0] for r in self.db.q('SELECT id FROM img WHERE vid IS NOT NULL')], dtype=np.int64); self.mat['#vid'] = (n, a); return a

    def meta(self):
        """每張照片的路徑（小寫）、拍攝時間：「混合找」加分用（快取到索引變了為止）."""
        n = self.db.q('SELECT COUNT(*), MAX(id), COUNT(taken) FROM img')[0]; c = self.mat.get('#meta')
        if c and c[0] == n: return c[1]
        R = self.db.q('SELECT id, path, taken FROM img'); D = {i: (p.lower(), t or 0) for i, p, t in R}; self.mat['#meta'] = (n, D); return D

    def _boost(self, ids, S, B):
        """V0.7.20 混合找（HotZone 的作法）：路徑／檔名有同義字、或在節日期間拍的 → 加分；回 {列: 為什麼}."""
        D = self.meta(); W_ = [w.lower() for w in (B.get('words') or []) if len(w) >= 2]; md = B.get('md'); rg = B.get('ranges') or []
        if not (W_ or md or rg) or not len(S): return {}
        sp = float(S.max() - np.median(S)); why = {}; lt = time.localtime
        for j, i in enumerate(ids.tolist()):
            p, t = D.get(i, ('', 0)); r_ = []
            w = next((w for w in W_ if w in p), None)
            if w: r_.append(f'📁 名字有「{w}」')
            if t and (md or rg):
                d = time.strftime('%m-%d', lt(t)); hit = False
                if md: hit = (md[0] <= d <= md[1]) if md[0] <= md[1] else (d >= md[0] or d <= md[1])
                if not hit and rg: hit = any(a <= t <= b for a, b in rg)
                if hit: r_.append('📅 ' + time.strftime('%Y/%m/%d', lt(t)) + ' 拍的')
            if r_: S[j] += sp * ((1.0 if w else 0) + (0.6 if len(r_) > (1 if w else 0) else 0)); why[i] = '・'.join(r_)
        return why

    def _top(self, model, q, k, exclude=None, folder=None, boost=None, only=None, kind='photo', year=None, hub=None):
        ids, Mx = self.matrix(model)
        if not len(ids): return []
        q = q.astype(np.float32); S = np.empty(len(ids), dtype=np.float32)
        for i in range(0, len(ids), 50000): S[i:i + 50000] = Mx[i:i + 50000].astype(np.float32) @ q
        if hub is not None:                                                    # V0.8.19 扣掉「跟什麼都像」的部分（每次打字都冒出來的那幾支）
            HC = self.__dict__.setdefault('_hubc', {}); hk = (model, len(ids), int(ids[-1]) if len(ids) else 0)
            if HC.get(model, (None,))[0] != hk:
                H = np.empty(len(ids), dtype=np.float32); g = hub.astype(np.float32)
                for i in range(0, len(ids), 50000): H[i:i + 50000] = Mx[i:i + 50000].astype(np.float32) @ g
                HC[model] = (hk, H)
            S -= 0.7 * HC[model][1]
        why = self._boost(ids, S, boost) if boost else {}
        ok_ = S > -5; self.last_med = float(np.median(S[ok_])) if ok_.any() else 0.0           # V0.7.25「至少多像」用：大部分照片的分數
        if exclude is not None: S[ids == exclude] = -9
        if only is not None: S[~np.isin(ids, np.array(sorted(only), dtype=np.int64))] = -9      # V0.7.20 只在某個人的照片裡找
        if year:                                                               # 只看那一年拍的（EXIF）
            D = self.meta(); y0 = time.mktime((int(year), 1, 1, 0, 0, 0, 0, 0, -1)); y1 = time.mktime((int(year) + 1, 1, 1, 0, 0, 0, 0, 0, -1))
            S[np.array([not (y0 <= D.get(i, ('', 0))[1] < y1) for i in ids.tolist()], dtype=bool)] = -9
        if kind != 'all':                                                      # 照片／影片分開找
            D = self.vmask()
            mk = np.isin(ids, D) if len(D) else np.zeros(len(ids), bool)
            S[mk if kind == 'photo' else ~mk] = -9
        if folder:                                                             # V0.8.10 只在這個資料夾：影片看「影片本身」在哪（畫面存在 Data\\ai\\vframes），先篩再排
            f_ = os.path.normpath(folder).rstrip('\\/')
            keep = np.array([r[0] for r in self.db.q('SELECT id FROM img WHERE COALESCE(vid, path) LIKE ? OR COALESCE(vid, path) LIKE ?', (f_ + '\\%', f_ + '/%'))], dtype=np.int64)
            S[~np.isin(ids, keep)] = -9
        k2 = min(len(ids), k * (6 if folder or kind != 'photo' else 1)); top = np.argpartition(-S, k2 - 1)[:k2]; top = top[np.argsort(-S[top])]
        out_ = []; qm = ','.join('?' * len(top))
        P = {r[0]: (r[1], r[2], r[3], r[4], r[5]) for r in self.db.q(f'SELECT id, path, w, h, vid, vt FROM img WHERE id IN ({qm})', [int(ids[t]) for t in top])} if len(top) <= 900 else {}
        if not P:
            for i in range(0, len(top), 900):
                tt = [int(ids[t]) for t in top[i:i + 900]]
                P.update({r[0]: (r[1], r[2], r[3], r[4], r[5]) for r in self.db.q(f"SELECT id, path, w, h, vid, vt FROM img WHERE id IN ({','.join('?' * len(tt))})", tt)})
        fn = os.path.normcase(os.path.normpath(folder)).rstrip('\\/') + os.sep if folder else None; seen = set()
        ok2 = S > -5; mu_ = float(S[ok2].mean()) if ok2.any() else 0.0; sd_ = float(S[ok2].std()) if ok2.sum() > 1 else 0.0   # V0.8.16 影片：比這次範圍裡所有畫面高出幾個標準差（太普通＝不像）
        for t in top:
            i = int(ids[t]); p = P.get(i)
            if not p or S[t] <= -5: continue
            if fn and not os.path.normcase(p[3] or p[0]).startswith(fn): continue
            if p[3]:                                                            # 影片：同一部只列最像的那一格
                if p[3] in seen: continue
                seen.add(p[3])
            out_.append({'id': i, 'p': p[3] or p[0], 's': round(float(S[t]), 4), 'w': p[1], 'h': p[2], **({'why': why[i]} if i in why else {}), **({'vt': p[4], 'frame': p[0], 'z': round((float(S[t]) - mu_) / sd_, 2) if sd_ > 0 else 0} if p[3] else {})})
            if len(out_) >= k: break
        try: self._segs(ids, S, out_, mu_, sd_)                                 # V0.8.21 影片：像的畫面接成一段一段（中間斷不到 30 秒算同一段）
        except Exception: pass
        return out_

    def _segs(self, ids, S, out_, mu_, sd_):
        V = [o for o in out_ if o.get('frame')][:80]
        if not V: return
        vids = list({o['p'] for o in V}); F = {}
        for i in range(0, len(vids), 400):
            ch = vids[i:i + 400]
            for iid, vid, vt in self.db.q(f"SELECT id, vid, vt FROM img WHERE vid IN ({','.join('?' * len(ch))}) AND vt IS NOT NULL", ch): F.setdefault(vid, []).append((float(vt), int(iid)))
        order = np.argsort(ids); sid = ids[order]
        for o in V:
            L = sorted(F.get(o['p']) or [])
            if not L: continue
            q_ = np.array([x[1] for x in L], dtype=np.int64); pos = np.searchsorted(sid, q_); pos = np.clip(pos, 0, len(sid) - 1)
            hit = sid[pos] == q_; sc = np.where(hit, S[order[pos]], -9.0)
            best = float(sc.max())
            if best <= -5: continue
            thr = max(mu_ + 2.0 * sd_, mu_ + 0.6 * (best - mu_)) if sd_ > 0 else best
            ts = [L[j][0] for j in range(len(L)) if sc[j] >= thr]
            if not ts: continue
            dt = [b - a for a, b in zip([x[0] for x in L], [x[0] for x in L][1:]) if b > a]; st = min(dt) if dt else 2.0
            seg = []
            for t in ts:
                if seg and t - seg[-1][1] <= 30: seg[-1][1] = t
                else: seg.append([t, t])
            o['segs'] = [[round(a, 1), round(b + st, 1)] for a, b in seg][:12]

    def op_info(self, r):
        o = {'py': sys.version.split()[0], 'numpy': np.__version__, 'pil': Image.__version__}
        try: import onnxruntime as ort; o['ort'] = ort.__version__; o['providers'] = ort.get_available_providers()
        except Exception as ex: o['ort'] = ''; o['ort_err'] = str(ex)[:300]
        try: import tokenizers; o['tokenizers'] = tokenizers.__version__
        except Exception as ex: o['tokenizers'] = ''; o['tok_err'] = str(ex)[:200]
        o['loaded'] = {k: {'provider': getattr(m, 'provider', ''), 'size': getattr(m, 'size', 0)} for k, m in self.models.m.items()}
        o['n_img'] = self.db.q('SELECT COUNT(*) FROM img WHERE bad=0')[0][0]
        o['api'] = 2; o['fixed'] = self.fixed                                    # V0.8.13 SortCut 用這個看工人是不是新版（舊的會被換掉）
        try: o['src_mt'] = os.path.getmtime(os.path.abspath(__file__))
        except OSError: o['src_mt'] = 0
        return o

    def op_index(self, r):
        if self.idx and self.idx.is_alive(): return {'ok': False, 'message': '已經在建索引了', 'busy': self.idx.brief()}
        self.idx = Indexer(self, r.get('folders') or [], r.get('models') or ['fake'], r.get('items'), bool(r.get('partial'))); self.idx.start(); return {'message': '開始建索引' + ('（影片預覽圖）' if r.get('items') is not None else '')}

    def op_ixinfo(self, r): return {'busy': self.idx.brief() if self.idx and self.idx.is_alive() else None}

    def op_index_stop(self, r):
        if self.idx and self.idx.is_alive(): self.idx.stop = True
        return {'message': '停止中…'}

    def op_search(self, r):
        k = int(r.get('k') or 200); res = {}; t0 = time.time()
        for m in (r.get('models') or ['fake']):
            mod = self.models.get(m); ex = None
            if r.get('img'):                                                    # 以圖搜圖（索引裡的那張）；'id' 是指令編號，不能混
                v = self.db.q('SELECT vec FROM emb WHERE img=? AND model=?', (int(r['img']), m))
                if not v: res[m] = {'rows': [], 'message': '這張還沒算這個模型的特徵'}; continue
                q = np.frombuffer(v[0][0], dtype=np.float16).astype(np.float32); ex = int(r['img'])
            elif r.get('path') or r.get('b64'):
                im = Image.open(io.BytesIO(base64.b64decode(r['b64']))) if r.get('b64') else Image.open(r['path'])
                try: im = ImageOps.exif_transpose(im)
                except Exception: pass
                q = mod.embed_images([im.convert('RGB')])[0]
            else:
                tq = time.time(); q = mod.embed_text(r.get('text') or '', bool(r.get('raw')), r.get('prefix'))
                if r.get('neg'): q = l2((q - 0.5 * mod.embed_text(r['neg']))[None])[0]
            only = {x[0] for x in self.db.q('SELECT DISTINCT img FROM face WHERE person=?', (int(r['pid']),))} if r.get('pid') else None
            hub = None
            if r.get('text') and (r.get('kind') or 'photo') != 'photo':          # V0.8.19 有些畫面（暗、糊、字多）跟什麼字都像 → 先算它「跟一般的字有多像」再扣掉
                try:
                    HQ = self.__dict__.setdefault('_hubq', {})
                    if m not in HQ: HQ[m] = l2(np.mean([mod.embed_text(w) for w in HUBW], axis=0)[None])[0]
                    hub = HQ[m]
                except Exception: hub = None
            res[m] = {'rows': self._top(m, q, k, ex, r.get('folder'), r.get('boost'), only, r.get('kind') or 'photo', r.get('year'), hub=hub), 'n': int(len(self.matrix(m)[0])), 'provider': getattr(mod, 'provider', ''), 'med': round(getattr(self, 'last_med', 0.0), 4)}
        return {'res': res, 'ms': round((time.time() - t0) * 1000)}

    def op_bench(self, r):
        """每個模型：載入幾秒、每秒幾張、打一句話幾毫秒（用已經在索引裡的照片，最多 n 張）."""
        n = int(r.get('n') or 32); P = [x[0] for x in self.db.q('SELECT path FROM img WHERE bad=0 ORDER BY id LIMIT ?', (n,))]; ims = []
        for p in P:
            try: ims.append(load_image(p, 768)[0])
            except Exception: pass
        if not ims: ims = [Image.new('RGB', (640, 480), (i * 7 % 255, 90, 160)) for i in range(n)]
        outl = []
        for m in (r.get('models') or []):
            o = {'model': m}
            try:
                self.models.m.pop(m, None); t = time.time(); mod = self.models.get(m); o['load_s'] = round(time.time() - t, 1); mod.embed_images(ims[:2])
                t = time.time(); c = 0
                for i in range(0, len(ims), 8): mod.embed_images(ims[i:i + 8]); c += len(ims[i:i + 8])
                o['img_s'] = round(c / max(1e-6, time.time() - t), 1); t = time.time(); mod.embed_text('一隻狗在草地上'); o['text_first_ms'] = round((time.time() - t) * 1000)
                t = time.time(); mod.embed_text('聖誕節'); o['text_ms'] = round((time.time() - t) * 1000); o['provider'] = getattr(mod, 'provider', ''); o['dim'] = int(mod.embed_images(ims[:1]).shape[1]); o['size'] = getattr(mod, 'size', 0)
            except Exception as ex: o['error'] = f'{type(ex).__name__}: {ex}'[:300]; log(traceback.format_exc())
            outl.append(o)
        return {'rows': outl, 'n': len(ims)}

    def op_moved(self, r):
        for i, p in (r.get('rows') or []):
            try: self.db.x('UPDATE OR REPLACE img SET path=? WHERE id=?', (p, int(i)))
            except Exception: pass
        self.db.commit(); return {}

    def op_forget(self, r):
        """不找這個資料夾了：把它底下的索引拿掉."""
        f = os.path.normcase(os.path.normpath(r.get('folder') or '')).rstrip('\\/') + os.sep
        g = [x[0] for x in self.db.q('SELECT id, path FROM img') if os.path.normcase(x[1]).startswith(f)]
        for i in range(0, len(g), 500):
            c = g[i:i + 500]; qm = ','.join('?' * len(c))
            for t in ('emb WHERE img', 't.th WHERE img', 'face WHERE img', 'facedone WHERE img', 'img WHERE id'): self.db.x(f'DELETE FROM {t} IN ({qm})', c)
        self.db.commit(); self.mat.clear(); return {'n': len(g)}

    # ---------------------------------------------------------- 人臉
    TH_SAME = 0.5                                                               # 兩張臉的特徵 cos ≥ 0.5 ＝ 同一個人（immich 預設差不多）

    def cluster(self, full=False):
        """把還沒分的臉分給「最像的那個人」（跟那個人所有臉的平均比）；都不像就開新的人. 你改過的（auto=0）不動."""
        db = self.db
        if full: db.x('UPDATE face SET person=0 WHERE auto=1'); db.x('DELETE FROM person WHERE id NOT IN (SELECT DISTINCT person FROM face WHERE person>0) AND name=\'\''); db.commit()
        P = {}
        for pid, v in db.q('SELECT person, vec FROM face WHERE person>0'):
            a = np.frombuffer(v, np.float16).astype(np.float32); x = P.get(pid)
            P[pid] = [x[0] + a, x[1] + 1] if x else [a.copy(), 1]
        ids = list(P); C = np.stack([P[i][0] / P[i][1] for i in ids]) if ids else np.zeros((0, 512), np.float32)
        C = C / np.maximum(1e-6, np.linalg.norm(C, axis=1, keepdims=True)) if len(C) else C
        R = db.q('SELECT id, vec FROM face WHERE person=0 ORDER BY score DESC')
        for fid, v in R:
            a = np.frombuffer(v, np.float16).astype(np.float32)
            if len(C):
                s_ = C @ a; j = int(s_.argmax())
                if s_[j] >= self.TH_SAME:
                    pid = ids[j]; P[pid][0] += a; P[pid][1] += 1; c = P[pid][0] / P[pid][1]; C[j] = c / max(1e-6, np.linalg.norm(c))
                    db.x('UPDATE face SET person=? WHERE id=?', (pid, fid)); continue
            pid = db.x('INSERT INTO person(t, cover) VALUES(?,?)', (time.time(), fid)).lastrowid; ids.append(pid); P[pid] = [a.copy(), 1]
            C = np.vstack([C, a[None]]) if len(C) else a[None].copy(); db.x('UPDATE face SET person=? WHERE id=?', (pid, fid))
        db.commit()
        return db.q('SELECT COUNT(DISTINCT person) FROM face WHERE person>0')[0][0]

    def op_faces(self, r):
        if getattr(self, 'fj', None) and self.fj.is_alive(): return {'ok': False, 'message': '已經在找臉了'}
        self.fj = FaceJob(self, bool(r.get('recluster'))); self.fj.start(); return {'message': '開始找臉（第一次每張照片都要看一次）'}

    def op_faces_stop(self, r):
        if getattr(self, 'fj', None) and self.fj.is_alive(): self.fj.stop = True
        return {'message': '停止中…'}

    def op_people(self, r):
        mn = int(r.get('min') or 3); kind = r.get('kind') or ''; KS = {k for k in str(kind).split(',') if k}   # V0.7.37 好幾個類別
        R = self.db.q('SELECT p.id, p.name, p.kind, p.hidden, p.cover, COUNT(DISTINCT f.img) n FROM person p JOIN face f ON f.person=p.id GROUP BY p.id ORDER BY (p.name=\'\'), n DESC')
        L = [{'id': a, 'name': b, 'kind': c, 'hidden': d, 'cover': e, 'n': n} for a, b, c, d, e, n in R if (n >= mn or b) and (not KS or c in KS) and (r.get('hidden') or not d)]
        return {'rows': L[:int(r.get('k') or 500)], 'total': len(L), 'faces': self.db.q('SELECT COUNT(*) FROM face')[0][0], 'done': self.db.q('SELECT COUNT(*) FROM facedone')[0][0]}

    def op_person(self, r):
        pid = int(r['pid']); R = self.db.q('SELECT DISTINCT i.id, i.path, i.w, i.h FROM face f JOIN img i ON i.id=f.img WHERE f.person=? ORDER BY i.path', (pid,))
        return {'rows': [{'id': a, 'p': b, 'w': c, 'h': d, 's': 1.0} for a, b, c, d in R]}

    def op_name(self, r):
        pid = int(r['pid']); n = (r.get('name') or '').strip()
        if n:                                                                   # 同名的人 → 合併成一個
            o = self.db.q('SELECT id FROM person WHERE name=? AND id<>?', (n, pid))
            if o: self.db.x('UPDATE face SET person=?, auto=0 WHERE person=?', (o[0][0], pid)); self.db.x('DELETE FROM person WHERE id=?', (pid,)); pid = o[0][0]
        self.db.x('UPDATE person SET name=?, kind=COALESCE(?, kind), hidden=COALESCE(?, hidden) WHERE id=?', (n, r.get('kind'), r.get('hidden'), pid))
        self.db.x('UPDATE face SET auto=0 WHERE person=?', (pid,)); self.db.commit(); return {'pid': pid}

    def op_notperson(self, r):
        """V0.7.21 這張照片裡的不是他：那張臉從這個人拿掉（之後自動分人也不會再放回來）."""
        n = self.db.x('UPDATE face SET person=-1, auto=0 WHERE person=? AND img IN (%s)' % ','.join('?' * len(r.get('imgs') or [0])), [int(r['pid'])] + [int(x) for x in (r.get('imgs') or [0])]).rowcount
        self.db.commit(); return {'n': n, 'message': f'拿掉 {n} 張臉'}

    def op_merge(self, r):
        a = int(r['into']); B = [int(x) for x in r.get('pids') or [] if int(x) != a]
        for b in B: self.db.x('UPDATE face SET person=?, auto=0 WHERE person=?', (a, b)); self.db.x('DELETE FROM person WHERE id=?', (b,))
        self.db.commit(); return {'n': len(B)}

    def _vrows(self, f):
        """V0.8.38 這個資料夾底下（含更下層）的影片：從 vids 小表拿，每支一筆 [vid, img, size, taken, t]."""
        if not f: return self.db.q('SELECT vid, img, size, taken, t FROM vids')
        return self.db.q('SELECT vid, img, size, taken, t FROM vids WHERE vid LIKE ? OR vid LIKE ?', (f + '\\%', f + '/%'))

    def _prows(self, f):
        """V0.8.38 這個資料夾底下的照片（用路徑範圍查，走索引，不掃整張表）."""
        R = []
        for sep in ('\\', '/'):
            a = f + sep; R += self.db.q('SELECT path, id, size, taken, t FROM img WHERE path >= ? AND path < ? AND vid IS NULL AND bad=0', (a, f + chr(ord(sep) + 1)))
        return R

    def _fast(self, r): return getattr(self, 'vok', False) and not r.get('pid') and (r.get('kind') or 'photo') in ('video', 'all')

    def op_dirs(self, r):
        if self._fast(r) and (r.get('folder') or '').rstrip('\\/'):        # V0.8.38 快的版本
            kind = r.get('kind'); f = os.path.normpath(r['folder']).rstrip('\\/'); L = len(f) + 1; C = {}; here = [0, 0, None, None]
            rows = self._vrows(f) + (self._prows(f) if kind == 'all' else [])
            for p, _i, sz, tk, _t in rows:
                tk = tk or None; rest = p[L:]; i = min([x for x in (rest.find('\\'), rest.find('/')) if x >= 0] or [-1])
                x = here if i < 0 else C.setdefault(rest[:i], [0, 0, None, None])
                x[0] += 1; x[1] += sz or 0
                if tk: x[2] = tk if x[2] is None else min(x[2], tk); x[3] = tk if x[3] is None else max(x[3], tk)
            sep = '\\' if '\\' in f or ':' in f[:3] else '/'
            return {'dirs': [{'path': f + sep + k, 'name': k, 'n': v[0], 'b': v[1], 't0': v[2], 't1': v[3]} for k, v in sorted(C.items(), key=lambda x: x[0].lower())],
                    'here': here[0], 'here_b': here[1], 'folder': f}
        if self._fast(r) and r.get('kind') == 'video':                         # 最上層（你選的資料夾）也從小表算
            out = []
            for rt in r.get('roots') or []:
                rt_ = os.path.normpath(rt).rstrip('\\/'); R = self._vrows(rt_); T = [x[3] for x in R if x[3]]
                out.append({'path': rt_, 'name': rt_, 'n': len(R), 'b': sum(x[2] or 0 for x in R), 't0': min(T) if T else None, 't1': max(T) if T else None})
            return {'dirs': out, 'here': 0, 'folder': ''}
        return self._dirs_old(r)

    def _dirs_old(self, r):
        """V0.7.29 資料夾樹：這個資料夾底下有哪些子資料夾（各幾張，含更下層）、直接放在這層的幾張；folder 空＝最上層（你選的那幾個資料夾）."""
        kind = r.get('kind') or 'photo'; vw = 'vid IS NULL' if kind == 'photo' else 'vid IS NOT NULL' if kind == 'video' else '1'
        pc = 'COALESCE(vid, path)'                                              # V0.8.02 影片照「影片本身」所在的資料夾分（畫面存在別的地方）
        f = (r.get('folder') or '').rstrip('\\/')
        if not f:
            out = []
            for rt in r.get('roots') or []:
                rt_ = os.path.normpath(rt).rstrip('\\/'); n, b, t0, t1 = self.db.q(f"SELECT COUNT(DISTINCT {pc}), TOTAL(size), MIN(NULLIF(taken,0)), MAX(NULLIF(taken,0)) FROM img WHERE bad=0 AND {vw} AND ({pc} LIKE ? OR {pc} LIKE ?)", (rt_ + '\\%', rt_ + '/%'))[0]
                out.append({'path': rt_, 'name': rt_, 'n': n, 'b': b, 't0': t0, 't1': t1})
            return {'dirs': out, 'here': 0, 'folder': ''}
        C = {}; here = [0, 0, None, None]; L = len(f) + 1

        def add(x, sz, tk):
            x[0] += 1; x[1] += sz or 0
            if tk: x[2] = tk if x[2] is None else min(x[2], tk); x[3] = tk if x[3] is None else max(x[3], tk)
        seen = set()                                                            # V0.8.08 影片算「幾支」不是「幾張畫面」
        for p, sz, tk in self.db.q(f'SELECT {pc}, size, taken FROM img WHERE bad=0 AND {vw} AND ({pc} LIKE ? OR {pc} LIKE ?)', (f + '\\%', f + '/%')):
            if p in seen: continue
            seen.add(p); rest = p[L:]; i = min([x for x in (rest.find('\\'), rest.find('/')) if x >= 0] or [-1])
            if i < 0: add(here, sz, tk)
            else: add(C.setdefault(rest[:i], [0, 0, None, None]), sz, tk)
        sep = '\\' if '\\' in f or ':' in f[:3] else '/'
        return {'dirs': [{'path': f + sep + k, 'name': k, 'n': v[0], 'b': v[1], 't0': v[2], 't1': v[3]} for k, v in sorted(C.items(), key=lambda x: x[0].lower())],
                'here': here[0], 'here_b': here[1], 'folder': f}

    def op_list(self, r):
        """V0.7.29 還沒打字：列出全部（新拍的在前面），一次一頁."""
        off = int(r.get('off') or 0); lim = max(1, min(1000, int(r.get('lim') or 300))); kind = r.get('kind') or 'photo'
        if self._fast(r):                                                       # V0.8.38 影片從 vids 小表拿（幾十萬張畫面不用每次全掃）
            f = os.path.normpath(r['folder']).rstrip('\\/') if r.get('folder') else ''
            rows = self._vrows(f) + (self._prows(f) if kind == 'all' and f else [])
            if f and r.get('direct'): L = len(f) + 1; rows = [x for x in rows if '\\' not in x[0][L:] and '/' not in x[0][L:]]
            rows.sort(key=(lambda x: x[0]) if r.get('bypath') else (lambda x: (-((x[3] or 0) or (x[4] or 0)), -x[1])))
            n = len(rows); ids = [x[1] for x in rows[off:off + lim]]; D = {}
            for k in range(0, len(ids), 900):
                g = ids[k:k + 900]
                for a, b, c, d, v, t in self.db.q(f"SELECT id, path, w, h, vid, vt FROM img WHERE id IN ({','.join('?' * len(g))})", g): D[a] = (a, b, c, d, v, t)
            R = [D[i] for i in ids if i in D]
            return {'rows': [{'id': a, 'p': v or b, 's': 0.0, 'w': c, 'h': d, **({'vt': t, 'frame': b} if v else {})} for a, b, c, d, v, t in R], 'n': n, 'off': off}
        W = ['bad=0', 'vid IS NULL' if kind == 'photo' else 'vid IS NOT NULL' if kind == 'video' else '1']; A_ = []
        if r.get('folder'):
            f = os.path.normpath(r['folder']).rstrip('\\/'); W.append('(COALESCE(vid, path) LIKE ? OR COALESCE(vid, path) LIKE ?)'); A_ += [f + '\\%', f + '/%']
            if r.get('direct'): W.append("substr(COALESCE(vid, path), ?) NOT LIKE '%\\%' AND substr(COALESCE(vid, path), ?) NOT LIKE '%/%'"); A_ += [len(f) + 2, len(f) + 2]
        if r.get('pid'): W.append('id IN (SELECT img FROM face WHERE person=?)'); A_.append(int(r['pid']))
        w = ' AND '.join(W); w = f'id IN (SELECT MIN(id) FROM img WHERE {w} GROUP BY COALESCE(vid, path))'   # V0.8.08 沒打字列出來：一支影片只放一格（不是每 2 秒一張全列）
        n = self.db.q(f'SELECT COUNT(*) FROM img WHERE {w}', A_)[0][0]
        R = self.db.q(f'SELECT id, path, w, h, vid, vt FROM img WHERE {w} ORDER BY ' + ('path' if r.get('bypath') else 'COALESCE(NULLIF(taken,0), t) DESC, id DESC') + ' LIMIT ? OFFSET ?', A_ + [lim, off])
        return {'rows': [{'id': a, 'p': v or b, 's': 0.0, 'w': c, 'h': d, **({'vt': t, 'frame': b} if v else {})} for a, b, c, d, v, t in R], 'n': n, 'off': off}

    def op_preview(self, r):
        """V0.7.34 手機看大圖／補縮圖：大檔、HEIC、TIF、RAW、怪格式 → 轉成 JPEG（size 邊長）."""
        iid = int(r['img']); q = self.db.q('SELECT path FROM img WHERE id=?', (iid,))
        if not q: return {'ok': False, 'message': '索引裡沒有這張'}
        size = max(64, min(4096, int(r.get('size') or 1600)))
        im, _w, _h = load_image(q[0][0], size)
        t = im.copy(); t.thumbnail((size, size)); b = io.BytesIO(); t.save(b, 'JPEG', quality=85 if size > TH else 74); jb = b.getvalue()
        if size <= TH: self.db.x('INSERT OR REPLACE INTO t.th(img, jpg) VALUES(?,?)', (iid, jb)); self.db.commit()
        return {'b64': base64.b64encode(jb).decode('ascii')}

    def op_unload(self, r): self.models.unload(); return {}

    paused = ''

    def hold(self, st, emit, stopped):
        """V0.7.20 讓路：SortCut 說顯示卡／硬碟在忙（轉檔中）→ 建索引、找臉先等."""
        while self.paused and not stopped():
            if st.get('hold') != self.paused: st['hold'] = self.paused; emit(True)
            time.sleep(2)
        if st.get('hold'): st['hold'] = ''; emit(True)

    def op_pause(self, r): self.paused = str(r.get('why') or ''); return {}

    def handle(self, r):
        self.last = time.time()
        try:
            fn = getattr(self, 'op_' + str(r.get('op')), None)
            if fn is None: o = {'ok': False, 'message': f"不認得的指令 {r.get('op')}"}
            else: o = fn(r) or {}; o.setdefault('ok', True)
        except Exception as ex:
            log(traceback.format_exc()); o = {'ok': False, 'message': f'{type(ex).__name__}: {ex}'[:500]}
        o['id'] = r.get('id'); out(o)



def _parent_watch():
    """V0.8.91 主程式不在了（當掉、被強制關、熱更新換掉沒收好）就自己關，不要留在背景吃記憶體."""
    try: pid = int(os.environ.get('VS_PPID') or 0)
    except ValueError: pid = 0
    if not pid: return

    def gone():
        if os.name == 'nt':
            import ctypes; k = ctypes.windll.kernel32; h = k.OpenProcess(0x00100000, False, pid)   # SYNCHRONIZE
            if not h: return True
            try: return k.WaitForSingleObject(h, 0) == 0
            finally: k.CloseHandle(h)
        try: os.kill(pid, 0); return False
        except OSError: return True

    def run():
        while True:
            time.sleep(10)
            try:
                if gone(): os._exit(0)
            except Exception: pass
    threading.Thread(target=run, name='ParentWatch', daemon=True).start()


def main():
    global A, np, Image, ImageOps
    ap = argparse.ArgumentParser(); ap.add_argument('--data', required=True); ap.add_argument('--cpu', action='store_true'); A = ap.parse_args()
    for s in (sys.stdout, sys.stdin, sys.stderr):
        try: s.reconfigure(encoding='utf-8', errors='replace')
        except Exception: pass
    try:
        import numpy as np_; from PIL import Image as Im, ImageOps as IO_
        np = np_; Image = Im; ImageOps = IO_; Image.MAX_IMAGE_PIXELS = None
        try: import pillow_heif; pillow_heif.register_heif_opener()
        except Exception: pass
    except Exception as ex:
        out({'ev': 'fatal', 'message': f'缺套件：{ex}'}); return 2
    for k in range(12):                                                         # V0.8.40 資料庫被上一個工人鎖住：等一下再開（以前直接關掉 →「AI 工人一開就關了」）
        try: W = Worker(A.data); break
        except Exception as ex:
            log(traceback.format_exc())
            if 'locked' in str(ex) and k < 11: time.sleep(10); continue
            out({'ev': 'fatal', 'message': f'AI 工人開不起來：{type(ex).__name__}: {ex}'[:300]}); return 3
    try: out({'ev': 'ready', **W.op_info({})})
    except Exception as ex:
        log(traceback.format_exc()); out({'ev': 'ready', 'n_img': 0, 'api': 2, 'info_err': str(ex)[:200]})

    def idle():
        while True:
            time.sleep(30)
            if not (W.idx and W.idx.is_alive()) and not (getattr(W, 'fj', None) and W.fj.is_alive()): W.models.unload_idle(300)
    threading.Thread(target=idle, daemon=True).start()
    pool = ThreadPoolExecutor(2)                                                 # 建索引時也能同時回答搜尋
    _parent_watch()
    for line in sys.stdin:
        line = line.strip()
        if not line: continue
        try: r = json.loads(line)
        except Exception: continue
        if r.get('op') == 'quit': break
        pool.submit(W.handle, r)
    if W.idx and W.idx.is_alive(): W.idx.stop = True; W.idx.join(20)
    try: sys.stdout.flush()
    except Exception: pass
    os._exit(0)                                                                  # V0.8.91 真的關掉，不要留在背景


if __name__ == '__main__': sys.exit(main())
