"""🧠 認圖的模型（AI 大腦 2.0 的工人 vs_b2_worker 會載入這個檔；V0.9.07 把 1.0 的工人、資料庫、找臉都拿掉，只留這一段）。
在 Data\\ai\\py 那份獨立的 Python 裡跑，需要 numpy、pillow；真的模型另外要 onnxruntime(-directml)、tokenizers。
模型格式照 immich 放在 HuggingFace 的那種：config.json、visual/model.onnx＋preprocess_cfg.json、textual/model.onnx＋tokenizer.json。
'fake' 模型＝測試用（平均顏色當特徵、「紅／綠／藍」當文字），不用下載任何東西。
"""
import sys, os, json, time, threading, sqlite3, io, traceback, string, base64, argparse
from concurrent.futures import ThreadPoolExecutor

RAW_EXT = ('.cr2', '.cr3', '.nef', '.arw', '.dng', '.raf', '.orf', '.rw2', '.pef', '.srw')
IMG_EXT = ('.jpg', '.jpeg', '.png', '.webp', '.bmp', '.gif', '.tif', '.tiff', '.jfif', '.heic', '.heif') + RAW_EXT
TH = 256
_out_lock = threading.Lock()
A = None; np = None; Image = None; ImageOps = None


def out(o):
    with _out_lock:
        sys.stdout.write(json.dumps(o, ensure_ascii=False) + '\n'); sys.stdout.flush()


def log(*a):
    try: sys.stderr.write(time.strftime('%m-%d %H:%M:%S ') + ' '.join(str(x) for x in a) + '\n'); sys.stderr.flush()
    except Exception: pass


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


def thumb_bytes(im, size=TH):
    t = im.copy(); t.thumbnail((size, size)); b = io.BytesIO(); t.save(b, 'JPEG', quality=74); return b.getvalue()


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


def tok_ok():
    """V0.9.06 tokenizers 1.0 拿掉了我們用的功能（搜尋的字會讀不進去）→ 裝到新的就換回 1.0 以前的（還沒載入，換得掉）."""
    import importlib.metadata as im_, subprocess
    try: v = im_.version('tokenizers')
    except Exception: v = '0'
    if v.split('.')[0].isdigit() and int(v.split('.')[0]) < 1: return
    log(f'tokenizers {v} 太新 → 換回 1.0 以前的')
    subprocess.run([sys.executable, '-m', 'pip', 'install', '--no-warn-script-location', '--disable-pip-version-check', '-q', '--prefer-binary', 'tokenizers<1'], check=True, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                   creationflags=0x08000000 if os.name == 'nt' else 0)
    import importlib; importlib.invalidate_caches()


def make_session(path, threads=0):
    import onnxruntime as ort
    avail = ort.get_available_providers(); want = [p for p in ('DmlExecutionProvider', 'CUDAExecutionProvider') if p in avail and not A.cpu] + ['CPUExecutionProvider']
    last = None; dv = os.environ.get('VS_GPU_DML') or ''                           # V0.9.12 兩張卡時指定 DirectML 第幾張；沒指定＝跟以前一樣
    if dv.isdigit(): want = [('DmlExecutionProvider', {'device_id': dv}) if p == 'DmlExecutionProvider' else p for p in want]
    for i in range(len(want)):
        try:
            so = ort.SessionOptions(); so.log_severity_level = 3
            if threads: so.intra_op_num_threads = threads
            if want[i] == 'DmlExecutionProvider' or isinstance(want[i], tuple): so.enable_mem_pattern = False; so.execution_mode = ort.ExecutionMode.ORT_SEQUENTIAL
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
        tok_ok(); from tokenizers import Tokenizer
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
                self.m[name] = Fake() if name == 'fake' else Clip(os.path.join(self.data, 'models', name), name)
                self.m[name].load_s = round(time.time() - t, 1)
            return self.m[name]

    def unload_idle(self, sec=300):
        with self.lock:
            for k in [k for k, t in self.used.items() if time.time() - t > sec and k in self.m]:
                log(f'{k} 閒了 {sec} 秒：從記憶體放掉'); self.m.pop(k, None)

    def unload(self):
        with self.lock: self.m.clear()
