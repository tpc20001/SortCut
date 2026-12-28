"""AI 大腦 2.0 的 AI 工人（V0.8.66 起，排程第 1 步：骨架）.

跟 1.0 完全分開：自己的資料夾 Data/ai2、自己的資料庫 brain2.sqlite3。
只向 1.0 借「認圖的模型」那一段（vs_ai_worker 的 Models／load_image），其他全部新寫。
跑在 AI 元件的 Python 環境裡（有 numpy／PIL／onnxruntime）；主程式那邊（vs_brain2.py）只用標準函式庫。

溝通：stdin 一行一個 JSON 要求 {op, id, ...}；stdout 一行一個 JSON 回覆 {id, ok, ...}，或事件 {ev, ...}。
"""
import sys, os, io, json, time, threading, sqlite3, traceback, argparse
NOWIN = 0x08000000 if os.name == "nt" else 0; LOWPRI = 0x00004000 if os.name == "nt" else 0   # 不開黑窗、低優先（讓主程式順）
from concurrent.futures import ThreadPoolExecutor
try:                                                                             # V0.9.26 🌙 Windows 正在關機：不開新的 FFmpeg，停掉的不記成壞檔（共用規則 8）
    import importlib.util as _iu; _s = _iu.spec_from_file_location('vs_quit', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'vs_quit.py')); _q = _iu.module_from_spec(_s); _s.loader.exec_module(_q); _q.install()
except Exception: pass

API = 2                                                                          # 主程式看這個決定要不要換新工人（2＝V0.8.96：事件有 end、待做分開算）
SCHEMA = 1
try: DOGV = max(5.0, float(os.environ.get('VS_B2_DOG') or 180))                   # 抽畫面等多久沒有新畫面算卡住（秒；測試時可以用環境變數調短）
except ValueError: DOGV = 180.0
A = None; np = None; Image = None
_OUT = threading.Lock()

TKD = ('tiklive 工作暫存', 'tiklive 舊帳號暫存')                                  # V0.9.23 TikLive 自己的暫存資料夾：不看、不做


class SysErr(Exception):
    """V0.8.96 不是某一個檔案的錯（模型算不動、硬碟不見了、ffmpeg 開不了）：這一段先停、主程式等一下再試；檔案不記成壞檔."""


class EmbedErr(Exception):
    """畫面都抽出來了，可是模型算不動."""


def out(o):
    with _OUT:
        sys.stdout.write(json.dumps(o, ensure_ascii=False) + '\n'); sys.stdout.flush()


def log(*a):
    try: sys.stderr.write(time.strftime('%m-%d %H:%M:%S ') + ' '.join(str(x) for x in a) + '\n'); sys.stderr.flush()
    except Exception: pass


# ------------------------------------------------------------------ 資料庫
DDL = '''
CREATE TABLE IF NOT EXISTS meta(k TEXT PRIMARY KEY, v TEXT);
CREATE TABLE IF NOT EXISTS files(
  id INTEGER PRIMARY KEY, path TEXT UNIQUE NOT NULL, folder TEXT NOT NULL, kind TEXT NOT NULL,
  size INTEGER DEFAULT 0, mtime REAL DEFAULT 0, dur REAL DEFAULT 0, nf INTEGER DEFAULT 0,
  state INTEGER DEFAULT 0, tries INTEGER DEFAULT 0, err TEXT DEFAULT '', t REAL DEFAULT 0);
CREATE INDEX IF NOT EXISTS files_folder ON files(folder);
CREATE INDEX IF NOT EXISTS files_state ON files(state, kind);
CREATE TABLE IF NOT EXISTS frames(id INTEGER PRIMARY KEY, file_id INTEGER NOT NULL, ts REAL DEFAULT 0, emb BLOB NOT NULL);
CREATE INDEX IF NOT EXISTS frames_file ON frames(file_id);
CREATE TABLE IF NOT EXISTS thumbs(file_id INTEGER PRIMARY KEY, jpg BLOB);
'''
# state：0＝待做、1＝好了、-1＝壞檔（試了 2 次都不行）、2＝檔案不見了、3＝在排除的資料夾裡（V0.9.08；做好的畫面留著，不排除了就回來）


class DB:
    """一個連線＋一把鎖；寫入遇到「database is locked」會等一下再試（最多 3 分鐘）."""
    def __init__(self, path):
        self.c = sqlite3.connect(path, timeout=30, check_same_thread=False)
        self.c.execute('PRAGMA journal_mode=WAL'); self.c.execute('PRAGMA synchronous=NORMAL'); self.c.execute('PRAGMA journal_size_limit=67108864')
        self.lock = threading.RLock(); self.ver = 0; self.full = 0                # full：有「好了」的檔案被改回待做／不見了 → 搜尋快取要整個重讀
                                     # ver：每次寫入＋1（搜尋快取看這個作廢）
        self._try(lambda: self.c.executescript(DDL))
        if not self.q("SELECT v FROM meta WHERE k='schema'"): self.x("INSERT INTO meta VALUES('schema',?)", (str(SCHEMA),)); self.commit()

    def _try(self, f):
        t0 = time.time()
        while True:
            try:
                with self.lock: return f()
            except sqlite3.OperationalError as ex:
                if 'locked' not in str(ex) or time.time() - t0 > 180: raise
                time.sleep(0.5)

    def q(self, sql, a=()): return self._try(lambda: self.c.execute(sql, a).fetchall())
    def x(self, sql, a=()): return self._try(lambda: self.c.execute(sql, a))
    def many(self, sql, rows): return self._try(lambda: self.c.executemany(sql, rows))
    def commit(self): self.ver += 1; return self._try(lambda: self.c.commit())

    def tidy(self):
        """V0.9.03 一段做完：暫存檔（-wal）的內容收進資料庫、縮回去，不會越長越大."""
        try:
            with self.lock: self.c.commit(); self.c.execute('PRAGMA wal_checkpoint(TRUNCATE)').fetchall()
        except Exception as ex: log(f'收暫存檔：{ex}')

    def tx(self, fn):
        """一整筆交易（例如一支影片的全部畫面＋state=1）：中途出錯就整筆不算."""
        def go():
            try:
                self.c.execute('BEGIN'); r = fn(self.c); self.c.execute('COMMIT'); self.ver += 1; return r
            except Exception:
                try: self.c.execute('ROLLBACK')
                except Exception: pass
                raise
        return self._try(go)


# ------------------------------------------------------------------ 工人
class Rate:
    """V0.9.03 最近 10 分鐘的速度（不是從頭平均；讓路等的時間不算），順便記進 Data/ai2/speed.json：每天做了幾個、花幾秒（之後能比）."""
    def __init__(self, data, kind): self.f = os.path.join(data, 'speed.json'); self.k = kind; self.L = []; self.t = self.t0 = time.time(); self.acc = [0, 0.0, 0.0]; self.ts = time.time(); self.drv = {}

    def held(self, sec):
        if sec > 0: self.L = [(t + sec, a) for t, a in self.L]; self.t += sec; self.t0 += sec

    def add(self, n, amt, path='', sec=0.0):
        now = time.time(); self.acc[0] += n; self.acc[1] += amt; self.acc[2] += now - self.t; self.t = now; self.L.append((now, amt)); self.L = [x for x in self.L if now - x[0] <= 600] or self.L[-1:]
        if path and sec > 0: d = self.drv.setdefault(os.path.splitdrive(path)[0] or '/', [0.0, 0.0]); d[0] += sec; d[1] += amt
        if now - self.ts > 60: self.save()

    def rate(self):
        now = time.time(); a = max(self.t0, now - 600); return sum(x[1] for x in self.L) / max(1.0, now - a)

    def slow(self):
        """最慢的那一顆硬碟（至少兩顆都有做過、差兩成以上才說）."""
        D = {k: a / s for k, (s, a) in self.drv.items() if s > 5 and a > 0}
        if len(D) < 2: return ''
        k = min(D, key=D.get); return k if D[k] < 0.8 * max(D.values()) else ''

    def save(self):
        self.ts = time.time()
        if not self.acc[0]: return
        try:
            try: o = json.load(open(self.f, encoding='utf-8'))
            except Exception: o = {}
            x = o.setdefault(time.strftime('%Y%m%d'), {}).setdefault(self.k, [0, 0.0, 0.0])
            for i in range(3): x[i] = round(x[i] + self.acc[i], 1)
            self.acc = [0, 0.0, 0.0]; o = {k: o[k] for k in sorted(o)[-90:]}
            with open(self.f + '.tmp', 'w', encoding='utf-8') as h: json.dump(o, h)
            os.replace(self.f + '.tmp', self.f)
        except Exception as ex: log(f'記速度：{ex}')


class Card2:
    """V0.9.12 🎮 另一張顯示卡上的計算程式：只負責「圖 → 特徵」，不碰資料庫；一來一回走管子."""
    def __init__(self, mdata, name, dml, label):
        import subprocess, struct
        self.S = struct; self.name = name; self.label = label; env = dict(os.environ, VS_GPU_DML=str(dml)); env.pop('CUDA_VISIBLE_DEVICES', None)
        self.p = subprocess.Popen([sys.executable, '-I', os.path.abspath(__file__), '--data', mdata, '--embed', name], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=sys.stderr, env=env, creationflags=NOWIN | LOWPRI)
        self.lock = threading.Lock(); self._rd()

    def _n(self, n):
        b = b''
        while len(b) < n:
            c = self.p.stdout.read(n - len(b))
            if not c: raise EOFError('另一張卡的程式關掉了')
            b += c
        return b

    def _rd(self):
        n, d = self.S.unpack('<ii', self._n(8))
        if n < 0: raise RuntimeError(self._n(d).decode('utf-8', 'replace'))
        return np.frombuffer(self._n(n * d * 4), np.float32).reshape(n, d) if n else None

    def embed(self, ims):
        with self.lock:
            L = [self.S.pack('<i', len(ims))]
            for im in ims: b = im.convert('RGB').tobytes(); L += [self.S.pack('<ii', *im.size), b]
            self.p.stdin.write(b''.join(L)); self.p.stdin.flush(); return self._rd()

    def close(self):
        try: self.p.kill()
        except Exception: pass


def embed_main(mdata, name):
    """另一張卡那個程式的主迴圈."""
    import struct; sys.path.insert(0, os.environ.get('VS_APPDIR') or os.path.dirname(os.path.abspath(__file__))); fi, fo = sys.stdin.buffer, os.fdopen(os.dup(1), 'wb'); os.dup2(2, 1)
    def rd(n):
        b = b''
        while len(b) < n:
            c = fi.read(n - len(b))
            if not c: os._exit(0)
            b += c
        return b
    def bad(ex): m = f'{type(ex).__name__}: {ex}'[:300].encode('utf-8'); fo.write(struct.pack('<ii', -1, len(m)) + m); fo.flush()
    try:
        import vs_ai_worker as V; from PIL import ImageOps as IO_; V.np = np; V.Image = Image; V.ImageOps = IO_; V.A = argparse.Namespace(cpu=False); M = V.Models(mdata).get(name)
        if 'CPU' in str(getattr(M, 'provider', '')) and name != 'fake': raise RuntimeError('這張卡開不起來')
        fo.write(struct.pack('<ii', 0, 0)); fo.flush()
    except Exception as ex: bad(ex); return 1
    _parent_watch()
    while True:
        n, = struct.unpack('<i', rd(4)); ims = []
        for _ in range(n): w, h = struct.unpack('<ii', rd(8)); ims.append(Image.frombytes('RGB', (w, h), rd(w * h * 3)))
        try: e = np.asarray(M.embed_images(ims), np.float32); fo.write(struct.pack('<ii', *e.shape) + e.tobytes()); fo.flush()
        except Exception as ex: bad(ex)


class Worker:
    def __init__(self, data):
        self.data = data; os.makedirs(data, exist_ok=True)
        self.db = DB(os.path.join(data, 'brain2.sqlite3'))
        self.ex = ()
        self.models = None                                                       # 第 3 步才用：向 1.0 借模型
        self.paused = ''; self.vx = None; self.vlock = threading.Lock()
        self.cap = None                                                          # V0.8.96 主程式說：這邊的 FFmpeg 現在被壓到幾 %（讓路／主程式優先／控溫）；None＝沒被壓

    def handle(self, r):
        i = r.get('id'); op = r.get('op')
        try:
            f = getattr(self, 'op_' + str(op), None)
            res = f(r) if f else {'ok': False, 'message': f'沒有這個功能：{op}'}
            if res is None: res = {}
            res.setdefault('ok', True)
        except Exception as ex:
            log(traceback.format_exc()); res = {'ok': False, 'message': f'{type(ex).__name__}: {ex}'[:300]}
        res['id'] = i; out(res)

    def op_ping(self, r): return {'pong': time.time()}

    def beat(self, what=''):
        """心跳（主程式的看門狗看這個）：最多 5 秒送一次."""
        if time.time() - getattr(self, '_bt', 0) > 5: self._bt = time.time(); out({'ev': 'beat', 'what': what})

    def op_bump(self, r):
        """主程式看門狗：這支卡住了 → 試過次數＋1、直接跳過（state -1）."""
        p = str(r.get('path') or '')
        if r.get('soft'):                                                        # 工人在做這支時關掉：可能不是它的錯 → 試過次數＋1，第 2 次才跳過
            self.db.x("UPDATE files SET tries=tries+1, state=CASE WHEN tries+1>=2 THEN -1 ELSE 0 END, err=?, t=? WHERE path=? AND state=0", (str(r.get('why') or '')[:200], time.time(), p))
        else: self.db.x("UPDATE files SET tries=tries+1, state=-1, err=?, t=? WHERE path=? AND state=0", (str(r.get('why') or '卡住')[:200], time.time(), p))
        self.db.commit(); return {}

    def op_info(self, r):
        S = dict(self.db.q('SELECT state, COUNT(*) FROM files GROUP BY state'))
        K = dict(self.db.q('SELECT kind, COUNT(*) FROM files GROUP BY kind'))
        o = {'api': API, 'schema': SCHEMA, 'files': sum(S.values()), 'done': S.get(1, 0), 'todo': S.get(0, 0), 'bad': S.get(-1, 0), 'gone': S.get(2, 0),
             'photos': K.get('p', 0), 'videos': K.get('v', 0), 'frames': self.db.q('SELECT COALESCE(SUM(nf),0) FROM files WHERE state=1')[0][0], 'np': np is not None}
        return o

    def op_retry_bad(self, r):
        """V0.8.96 壞檔再試一次（以前因為硬碟太忙、顯示卡出錯被記成壞檔的，可以救回來）."""
        n = self.db.q('SELECT COUNT(*) FROM files WHERE state=-1')[0][0]
        self.db.x("UPDATE files SET state=0, tries=0, err='' WHERE state=-1"); self.db.commit()
        return {'n': n}

    # ---------------------------------------------------------- V0.8.99 🧪 AI 大腦分析（內容在 vs_b2_lab.py）；跑的時候正式的建索引停在下一個檔案等
    stop_lab = False; lab_on = False

    def lab_hold(self, on): self.lab_on = bool(on)

    def hold(self, stop):
        """正式的建索引在這裡等：讓路（跳舞）或分析正在跑."""
        if not (self.paused or self.lab_on): return 0
        self.held = True; t = time.time()
        try:
            while (self.paused or self.lab_on) and not stop():
                if self.unl and not self.lab_on: self.drop_gpu()
                time.sleep(0.5)
        finally: self.held = False
        return time.time() - t

    unl = False; duty = 100.0                                   # V0.9.10 🚦 調度中心：要不要把模型從顯示卡放掉、可以用幾 %

    def drop_gpu(self):
        """有人要整張顯示卡：看圖的模型放掉（字的那半留著，搜尋照樣能用）；等一下繼續時自動重新載入."""
        if self.models is None: return
        with self.models.lock:
            L = [M for M in self.models.m.values() if getattr(M, 'vis', None) is not None]
            for M in L: M.vis = None
        if not L: return
        import gc; gc.collect(); log('🚦 讓出顯示卡：模型先放掉，等一下再載入')

    def fresh(self, mdata, name, M):
        """剛才放掉過 → 重新載入."""
        if getattr(M, 'vis', 1) is not None: return M
        with self.models.lock:
            if getattr(self.models.m.get(name), 'vis', 1) is None: self.models.m.pop(name, None)
        return self.model(mdata, name)

    # ---------------------------------------------------------- V0.9.12 🎮 兩張卡一起算
    c2 = None; c2w = None; c2bad = 0.0; c2f = 0.4; c2ok = ''; ef = 0.0; eft = 0.0; efw = 0.0

    def op_card2(self, r):
        """主程式說：另一張卡現在可以幫忙（{dml, name}）／要還人了（None）."""
        v = r.get('v'); self.c2w = v if isinstance(v, dict) else None
        if not self.c2w and self.c2 is not None: c = self.c2; self.c2 = None; c.close(); log('🎮 另一張卡還給別人'); out({'ev': 'card2', 'run': False, 'msg': ''})
        elif self.c2w and self.c2 is None and time.time() > self.c2bad and getattr(self, 'mname', '') and not getattr(self, 'c2go', False): self.c2go = True; threading.Thread(target=self._c2_open, daemon=True).start()
        return {}

    def _c2_open(self):
        w = self.c2w; nm = self.mname
        try:
            c = Card2(self.models.data, nm, w['dml'], w.get('name') or '')
            if self.c2ok != nm:                                                  # 第一次：同樣 8 張兩張卡各算一次，要夠像才用
                rng = np.random.default_rng(7); T = [Image.fromarray(np.kron(rng.integers(0, 255, (8, 8, 3), dtype=np.uint8), np.ones((48, 48, 1), np.uint8))) for _ in range(8)]
                a = np.asarray(c.embed(T), np.float32); b = np.asarray(self.fresh(self.models.data, nm, self.model(self.models.data, nm)).embed_images(T), np.float32); cs = float((a * b).sum(1).min() / max(1e-6, float(np.linalg.norm(a[0]) * np.linalg.norm(b[0]))))
                if cs < 0.995: c.close(); self.c2bad = time.time() + 86400; raise RuntimeError(f'兩張卡算出來不夠像（{cs:.4f}），只用一張')
                self.c2ok = nm; log(f'🎮 兩張卡算出來一樣（{cs:.5f}）')
            if self.c2w: self.c2 = c; out({'ev': 'card2', 'run': True, 'msg': f'{c.label} 一起算'})
            else: c.close()
        except Exception as ex: self.c2bad = max(self.c2bad, time.time() + 600); log(f'🎮 另一張卡開不起來（10 分鐘後再試）：{ex}'); out({'ev': 'card2', 'run': False, 'msg': str(ex)[:120]})
        finally: self.c2go = False

    def _both(self, M, ims):
        """一批分兩份、兩張卡同時算；分多少照各自的速度自己調，讓兩邊差不多同時算完."""
        c = self.c2
        if c is None or c.name != getattr(self, 'mname', '') or len(ims) < 8: return M.embed_images(ims)
        k = max(1, min(len(ims) - 1, round(len(ims) * self.c2f))); R = {}
        def go():
            t = time.time()
            try: R['v'] = c.embed(ims[:k])
            except Exception as ex: R['e'] = ex
            R['t'] = time.time() - t
        th = threading.Thread(target=go, daemon=True); th.start(); t = time.time(); b = np.asarray(M.embed_images(ims[k:]), np.float32); tb = time.time() - t; th.join(60)
        if 'v' not in R or R['v'] is None:                                       # 另一張壞了：這一份自己補算，先不用它
            log(f"🎮 另一張卡出錯：{R.get('e') or '等太久'} → 這批自己算，10 分鐘後再試"); self.c2 = None; c.close(); self.c2bad = time.time() + 600; out({'ev': 'card2', 'run': False, 'msg': '另一張卡出錯，先用一張'})
            return np.concatenate([np.asarray(M.embed_images(ims[:k]), np.float32), b])
        ra, rb = k / max(1e-3, R['t']), (len(ims) - k) / max(1e-3, tb); self.c2f = min(0.9, max(0.1, 0.8 * self.c2f + 0.2 * ra / (ra + rb))); return np.concatenate([R['v'], b])

    def _ef(self, sec):
        """算圖的時間佔全部的幾成（1＝顯示卡一直在忙，加卡才有用）."""
        now = time.time(); self.eft += sec
        if not self.efw or now - self.efw > 120:
            if self.efw and now - self.efw < 600: self.ef = round(min(1.0, self.eft / (now - self.efw)), 2)
            self.efw = now; self.eft = 0.0
        elif now - self.efw > 20: self.ef = round(min(1.0, self.eft / (now - self.efw)), 2)

    def op_unload(self, r): self.unl = bool(r.get('v')); return {}

    def op_duty(self, r): self.duty = max(1.0, min(100.0, float(r['v']))) if r.get('v') is not None else 100.0; return {}

    def index_busy(self):
        return any(getattr(self, k, None) is not None and getattr(self, k).is_alive() for k in ('ph', 'vd')) and not getattr(self, 'held', False)

    def op_lab(self, r):
        if np is None: return {'ok': False, 'message': '這台沒有 numpy／PIL'}
        if getattr(self, 'lb', None) and self.lb.is_alive(): return {'ok': False, 'message': '分析已經在跑了'}
        self.v1(); import importlib, vs_b2_lab; vs_b2_lab = importlib.reload(vs_b2_lab); self.stop_lab = False
        self.lb = threading.Thread(target=vs_b2_lab.run, args=(self, r, sys.modules[type(self).__module__]), name='B2Lab', daemon=True); self.lb.start(); return {'started': True}

    def op_lab_stop(self, r): self.stop_lab = True; return {}

    def op_pause(self, r): self.paused = str(r.get('why') or ''); return {}

    def pin_model(self, name):
        """V0.8.98 索引只認一個模型：第一次做的時候記下來；之後別的模型不准寫進來（不同模型算的不能混，混了搜尋會亂）."""
        r = self.db.q("SELECT v FROM meta WHERE k='model'"); cur = r[0][0] if r else ''
        if not cur: self.db.x("INSERT OR REPLACE INTO meta VALUES('model',?)", (name,)); self.db.commit(); return
        if cur != name: raise SysErr(f'索引是用 {cur} 做的，現在選的是 {name}：不能混在一起（要換模型請在「⚙ AI 元件和模型」按「換成這個、重做索引」）')

    def op_reset_model(self, r):
        """換模型：算好的畫面特徵全部清掉（縮圖留著）、做好／壞檔的都改回待做、記下新的模型."""
        name = str(r.get('name') or '')
        if not name: return {'ok': False, 'message': '沒說要換成哪個'}
        for t in ('ph', 'vd'):
            th = getattr(self, t, None)
            if th is not None and th.is_alive(): return {'ok': False, 'message': '還在建索引，先停下來再換'}
        n = self.db.q('SELECT COUNT(*) FROM files WHERE state IN (1,-1)')[0][0]

        def wr(c):
            c.execute('DROP TABLE IF EXISTS frames')                             # 整張表丟掉比一筆一筆刪快很多（幾百萬筆也只要一下）
            c.execute('CREATE TABLE frames(id INTEGER PRIMARY KEY, file_id INTEGER NOT NULL, ts REAL DEFAULT 0, emb BLOB NOT NULL)'); c.execute('CREATE INDEX IF NOT EXISTS frames_file ON frames(file_id)')
            c.execute("UPDATE files SET state=0, tries=0, nf=0, err='' WHERE state IN (1,-1)")
            c.execute("UPDATE files SET nf=0 WHERE state=3")                    # 排除的：舊模型的畫面也沒了，回來時要重做
            c.execute("INSERT OR REPLACE INTO meta VALUES('model',?)", (name,))
        self.db.tx(wr); self.db.full += 1
        if self.models is not None:
            try: self.models.unload()
            except Exception: pass
        return {'n': n}

    def op_cap(self, r):
        """V0.8.96 主程式告訴工人：FFmpeg 現在被壓到幾 %（None＝沒有）。被壓的時候抽畫面本來就慢，等久一點、不要當成壞檔."""
        v = r.get('cap'); self.cap = float(v) if v is not None else None; return {}

    def dogx(self):
        """等畫面的時間要放寬幾倍（被壓到 5% → 20 倍；最多 30 倍）."""
        c = self.cap
        return 1.0 if not c or c >= 100 else max(1.0, min(30.0, 100.0 / max(1.0, c)))

    # ---------------------------------------------------------- 第 2 步：掃描
    def op_scan(self, r):
        """背景掃描（不等）：進度用事件 {ev:'scan'} 回報。roots＝[{path, photo, video}]."""
        if getattr(self, 'sc', None) and self.sc.is_alive(): return {'ok': False, 'message': '已經在掃了'}
        self.set_ex(r.get('ex'))
        self.stop_scan = False                                                   # V0.8.88 之前按過停（沒在掃）留下的旗子不要害新的一次馬上停
        self.sc = threading.Thread(target=self.scan_all, args=(r.get('roots') or [], r.get('pext') or [], r.get('vext') or [], r.get('skip') or []), name='B2Scan', daemon=True)
        self.sc.start(); return {'started': True}

    # ---- V0.9.08 🚫 排除資料夾
    def set_ex(self, L): self.ex = tuple(os.path.normcase(os.path.normpath(str(x))).rstrip(os.sep) + os.sep for x in (L or []) if x)

    def in_ex(self, d):
        if any(x.lower() in TKD for x in str(d).split(os.sep)): return True          # V0.9.23 TikLive 的暫存資料夾：一律不看
        return bool(getattr(self, 'ex', ())) and (os.path.normcase(d).rstrip(os.sep) + os.sep).startswith(self.ex)

    def ex_apply(self):
        """資料庫裡：在排除裡面的 → 3；標 3 但已經不排除的 → 回來（做過的＝好了、沒做的＝待做）."""
        C = {}; off = []; on = []
        for i, f, s_, nf in self.db.q('SELECT id, folder, state, nf FROM files' + ('' if getattr(self, 'ex', ()) else " WHERE state=3 OR folder LIKE '%TikLive %暫存%'")):
            x = C.get(f)
            if x is None: x = C[f] = self.in_ex(f or '')
            if x and s_ != 3: off.append((i,))
            elif not x and s_ == 3: on.append((1 if (nf or 0) > 0 else 0, i))
        if off: self.db.many('UPDATE files SET state=3 WHERE id=?', off)
        if on: self.db.many("UPDATE files SET state=?, tries=0, err='' WHERE id=?", on)
        if off or on: self.db.full += 1; self.db.commit()
        return {'off': len(off), 'on': len(on)}

    def op_exclude(self, r): self.set_ex(r.get('dirs')); return self.ex_apply()

    def scan_all(self, roots, pext, vext, skip):
        st = {'ev': 'scan', 'run': True, 'seen': 0, 'new': 0, 'chg': 0, 'gone': 0, 'back': 0, 'root': '', 'msg': '開始看有哪些檔案', 'end': '', 'off': []}; out(st)
        end = 'done'
        try:
            self.ex_apply()
            for R in roots:
                if getattr(self, 'stop_scan', False): break
                p = os.path.normpath(str(R.get('path') or ''))
                if p and os.path.isfile(p):                                     # V0.8.85 也可以只選單一個檔案
                    st['root'] = p; self.scan_file(p, bool(R.get('photo')), bool(R.get('video')), tuple(x.lower() for x in pext), tuple(x.lower() for x in vext), st); continue
                if not p or not os.path.isdir(p):
                    if p: st['off'].append(p); log(f'掃描：找不到 {p}（硬碟沒接上？）這次先跳過，裡面的資料不動')
                    continue
                st['root'] = p; self.scan_root(p, bool(R.get('photo')), bool(R.get('video')), tuple(x.lower() for x in pext), tuple(x.lower() for x in vext), {x.lower() for x in skip}, st)
            if not getattr(self, 'stop_scan', False): st['moved'] = self.moved()
            if getattr(self, 'stop_scan', False): end = 'stopped'
            if st.get('moved'): st['new'] = max(0, st['new'] - st['moved']); st['gone'] = max(0, st['gone'] - st['moved'])
            st.update(run=False, end=end, msg=f"看完了：{st['seen']:,} 個檔案（新的 {st['new']:,}、改過 {st['chg']:,}、不見了 {st['gone']:,}" + (f"、找回來 {st['back']:,}" if st['back'] else '') + (f"、搬家或改名 {st['moved']:,}（不用重做）" if st.get('moved') else '') + '）' + (f"；找不到 {len(st['off'])} 個資料夾（硬碟沒接上？）" if st['off'] else ''))
        except Exception as ex:
            log(traceback.format_exc()); st.update(run=False, end='error', why=f'{type(ex).__name__}: {ex}'[:200], msg=f'掃描出錯：{ex}'[:200])
        self.stop_scan = False; st['off'] = st['off'][:5]; out(st)

    def moved(self):
        """V0.9.13 「不見了」而且做好過的，跟剛出現的新檔大小、時間一樣 → 是搬家或改名：把做好的接過去，不用重做.
        大小＋時間（差不到 2 秒）要剛好只對到一個；對到好幾個時檔名也要一樣."""
        G = {}
        for i, p, k, z, mt in self.db.q('SELECT id, path, kind, size, mtime FROM files WHERE state=2 AND nf>0 AND size>2000'): G.setdefault((k, z), []).append((i, p, mt or 0))
        if not G: return 0
        n = 0; used = set()
        for i, p, k, z, mt in self.db.q('SELECT id, path, kind, size, mtime FROM files WHERE state=0 AND nf=0 AND size>2000'):
            L = [x for x in G.get((k, z)) or [] if x[0] not in used and abs(x[2] - (mt or 0)) <= 2]
            if len(L) > 1: L = [x for x in L if os.path.basename(x[1]).lower() == os.path.basename(p).lower()]
            if len(L) != 1: continue
            o = L[0][0]
            if os.path.exists(L[0][1]): continue
            used.add(o)
            def wr(c): c.execute('DELETE FROM files WHERE id=?', (i,)); c.execute("UPDATE files SET path=?, folder=?, mtime=?, state=1, tries=0, err='' WHERE id=?", (p, os.path.dirname(p), mt, o))
            self.db.tx(wr); n += 1
        if n: self.db.full += 1; self.db.commit(); log(f'搬家或改名的 {n} 個：接回做好的資料')
        return n

    def scan_file(self, fp, photo, video, pext, vext, st):
        """V0.8.85 單一個檔案：新的→待做、改過→重做."""
        e = os.path.splitext(fp)[1].lower(); k = 'p' if e in pext else 'v' if e in vext else ''
        if self.in_ex(os.path.dirname(fp)): return
        if not k or (k == 'p' and not photo) or (k == 'v' and not video): return
        try: s_ = os.stat(fp)
        except OSError: return
        st['seen'] += 1; o = self.db.q('SELECT id, size, mtime, state, nf FROM files WHERE path=?', (fp,))
        if not o: self.db.x('INSERT OR IGNORE INTO files(path, folder, kind, size, mtime, state, t) VALUES(?,?,?,?,?,0,?)', (fp, os.path.dirname(fp), k, s_.st_size, s_.st_mtime, time.time())); st['new'] += 1
        else:
            i, sz, mt, sv, nf = o[0]; same = sz == s_.st_size and abs((mt or 0) - s_.st_mtime) <= 2
            if sv == 2 and same:                                                 # V0.8.96 之前「不見了」又出現、而且沒變：接回來（做好的不用重做）
                self.db.x('UPDATE files SET state=? WHERE id=?', (1 if (nf or 0) > 0 else 0, i)); self.db.full += 1; st['back'] += 1
            elif not same or sv == 2:
                if sv == 1: self.db.full += 1
                self.db.x("UPDATE files SET size=?, mtime=?, state=0, tries=0, err='', nf=0 WHERE id=?", (s_.st_size, s_.st_mtime, i)); self.db.x('DELETE FROM frames WHERE file_id=?', (i,)); self.db.x('DELETE FROM thumbs WHERE file_id=?', (i,)); st['chg'] += 1
        self.db.commit()

    def scan_root(self, root, photo, video, pext, vext, skip, st):
        """一個資料夾（含子資料夾）：新的→待做、大小或時間變了→重做、不見了→標不見。只動有勾的種類；每 2000 筆存一次.
        V0.8.96：硬碟忙／斷線時 os.walk 會漏看 → 以前會把一大堆「好了」的標成不見、下次又整個重做。
        現在：讀不到的資料夾裡面的不標；要標之前再確認一次檔案真的不在；之前不見、現在回來而且沒變的直接接回來."""
        kinds = ({'p'} if photo else set()) | ({'v'} if video else set())
        if not kinds: return
        sep = os.sep; lo, hi = root.rstrip(sep) + sep, root.rstrip(sep) + chr(ord(sep) + 1)
        old = {p_: (i, sz, mt, s_, nf) for i, p_, sz, mt, s_, nf in self.db.q('SELECT id, path, size, mtime, state, nf FROM files WHERE path >= ? AND path < ? AND kind IN (%s)' % ','.join('?' * len(kinds)), (lo, hi, *kinds))}
        seen = set(); ins = []; upd = []; back = []; errd = []; t_ = time.time(); last = 0

        def flush():
            nonlocal ins, upd, back
            if ins: self.db.many('INSERT OR IGNORE INTO files(path, folder, kind, size, mtime, state, t) VALUES(?,?,?,?,?,0,?)', ins)
            if upd or back: self.db.full += 1
            for fid, sz, mt in upd:
                self.db.x('UPDATE files SET size=?, mtime=?, state=0, tries=0, err=\'\', nf=0 WHERE id=?', (sz, mt, fid))
                self.db.x('DELETE FROM frames WHERE file_id=?', (fid,)); self.db.x('DELETE FROM thumbs WHERE file_id=?', (fid,))
            for fid, sv in back: self.db.x('UPDATE files SET state=? WHERE id=?', (sv, fid))
            self.db.commit(); ins = []; upd = []; back = []

        def onerr(ex):                                                           # 這個資料夾讀不到（硬碟忙、沒權限）：記下來，裡面的檔案不要標「不見了」
            f = str(getattr(ex, 'filename', '') or '')
            if f: errd.append(os.path.normcase(f).rstrip(sep) + sep)
            log(f'掃描：讀不到 {f}（{type(ex).__name__}）')

        for d, ds, fs in os.walk(root, onerror=onerr):
            if getattr(self, 'stop_scan', False): break
            ds[:] = sorted(x for x in ds if not x.startswith(('.', '$')) and x.lower() not in skip)
            if self.ex: ds[:] = [x for x in ds if not self.in_ex(os.path.join(d, x))]
            for n in fs:
                e = os.path.splitext(n)[1].lower()
                k = 'p' if e in pext else 'v' if e in vext else ''
                if k not in kinds: continue
                fp = os.path.join(d, n)
                try: s_ = os.stat(fp)
                except OSError: continue
                seen.add(fp); st['seen'] += 1
                o = old.get(fp)
                if not o: ins.append((fp, d, k, s_.st_size, s_.st_mtime, t_)); st['new'] += 1
                else:
                    same = o[1] == s_.st_size and abs((o[2] or 0) - s_.st_mtime) <= 2
                    if o[3] == 2 and same: back.append((o[0], 1 if (o[4] or 0) > 0 else 0)); st['back'] += 1
                    elif not same or o[3] == 2: upd.append((o[0], s_.st_size, s_.st_mtime)); st['chg'] += 1
                if len(ins) + len(upd) + len(back) >= 2000: flush()
            if time.time() - last > 1: last = time.time(); st['msg'] = f"看有哪些檔案：{st['seen']:,}（{d[-60:]}）"; out(st)
        flush()
        if getattr(self, 'stop_scan', False): return                             # 掃完整個資料夾才標「不見了」（中途停的不標）
        if not os.path.isdir(root): log(f'掃描：{root} 掃到一半不見了（硬碟斷線？）→ 不標「不見了」'); st['off'].append(root); return
        cand = [(o[0], p_) for p_, o in old.items() if p_ not in seen and o[3] not in (2, 3) and not self.in_ex(os.path.dirname(p_)) and not any(os.path.normcase(p_).startswith(e) for e in errd)]
        gone = []; last = time.time()
        for k_, (fid, p_) in enumerate(cand):                                    # 再確認一次：真的不在了才標
            if getattr(self, 'stop_scan', False): return
            try:
                if not os.path.exists(p_): gone.append(fid)
            except OSError: pass
            if time.time() - last > 1: last = time.time(); st['msg'] = f"確認不見了的檔案：{k_ + 1:,}／{len(cand):,}"; out(st)
        if len(gone) > 200 and not os.path.isdir(root): log(f'掃描：{root} 確認到一半不見了 → 不標'); st['off'].append(root); return
        for i in range(0, len(gone), 500):
            g = gone[i:i + 500]; self.db.x('UPDATE files SET state=2 WHERE id IN (%s)' % ','.join('?' * len(g)), g)
        if gone: self.db.full += 1
        self.db.commit(); st['gone'] += len(gone)

    def op_scan_stop(self, r): self.stop_scan = True; return {}

    # ---------------------------------------------------------- 第 4 步：影片抽畫面
    def vdur(self, fp, ffprobe):
        import subprocess
        try:
            o = subprocess.run([ffprobe, '-v', 'error', '-show_entries', 'format=duration', '-of', 'default=nw=1:nk=1', fp], capture_output=True, timeout=60, creationflags=NOWIN)
            return float((o.stdout or b'0').decode('ascii', 'ignore').strip().splitlines()[0] or 0)
        except Exception: return 0.0

    @staticmethod
    def vstep(dur):
        """間隔：2 分鐘內每 2 秒、其他每 3 秒；一支最多 2000 張（超過就拉大間隔）."""
        st = 2.0 if dur <= 120 else 3.0
        if dur / st > 2000: st = dur / 2000.0
        return st

    def vframes(self, fp, ff, ffprobe, stop=None, dog=None, still=3.0, still_gap=15.0, wf=None, info=None):
        """一支影片 → ([(秒數, JPEG bytes)], 片長, 間隔)。看門狗 dog 秒沒新畫面就殺掉、丟出 TimeoutError；完全抽不到畫面丟出 ValueError.
        V0.8.96：dog 60 → 180 秒；FFmpeg 被限速時再放寬；讓路（暫停）中不算；ffmpeg 開不起來＝SysErr（不是檔案的錯）.
        V0.8.99 wf＝做法（🧪 AI 大腦分析比出來的；沒給＝原本的做法）：kf 只解關鍵畫面、hw 用顯示卡解碼、stepx 間隔放大幾倍、scale 畫面縮到多寬。
        kf／hw 抽不出來、或這支的關鍵畫面隔太遠 → 自己退回原本的做法再抽一次（info['fb'] 記退回幾次）."""
        if not os.path.exists(fp): raise FileNotFoundError(fp)
        wf = wf or {}; dog = float(dog or DOGV); dur = self.vdur(fp, ffprobe)
        stp = self.vstep(dur or 600) * max(1.0, min(10.0, float(wf.get('stepx') or 1))); W = f"{max(96, min(1024, int(wf.get('scale') or 384)))}:-2"
        if wf.get('fit'): z = max(96, min(768, int(wf['fit']))); W = f"'if(gt(iw,ih),-2,{z})':'if(gt(iw,ih),{z},-2)'"   # 短邊剛好＝模型要的大小（不多縮、也不放大）
        kf = bool(wf.get('kf')); hw = bool(wf.get('hw'))
        tries = [(kf, hw)] + ([(kf, False)] if kf and hw else []) + ([(False, False)] if kf or hw else [])
        for n, (k_, h_) in enumerate(tries):
            last = n == len(tries) - 1
            try:
                F = self._vf(fp, ff, dur, stp, W, k_, h_, stop, dog, still, still_gap)
                if k_ and not last and dur > 0 and len(F) < max(2, dur / max(stp * 4, 20.0)): raise ValueError('關鍵畫面隔太遠')   # 例如 60 秒才一張關鍵畫面：只抽關鍵畫面會漏掉很多
                return F, dur, stp
            except (InterruptedError, SysErr): raise
            except Exception as ex:
                if last: raise
                if info is not None: info['fb'] = info.get('fb', 0) + 1; info['fb_why'] = f'{type(ex).__name__}: {ex}'[:80]

    def _vf(self, fp, ff, dur, stp, W, kf, hw, stop, dog, still, still_gap):
        """跑一次 ffmpeg 抽畫面。kf：只解關鍵畫面，照真的時間每隔 stp 秒以上留一張（時間從 showinfo 讀）；不是 kf：每 stp 秒一張（原本的做法）."""
        import subprocess, re
        pre = [ff, '-hide_banner', '-nostdin', '-nostats'] + (['-skip_frame', 'nokey'] if kf else []) + (['-hwaccel', 'cuda'] if hw else [])
        if kf: vf = f"select='isnan(prev_selected_t)+gte(t-prev_selected_t\\,{stp:.3f})',scale={W},showinfo"; tail = ['-vsync' if getattr(self, '_vsync', False) else '-fps_mode', 'vfr']
        else: vf = f'fps=1/{stp:.3f},scale={W}'; tail = []
        cmd = pre + ['-loglevel', 'info' if kf else 'error', '-i', fp, '-an', '-sn', '-vf', vf] + tail + ['-f', 'image2pipe', '-c:v', 'mjpeg', '-q:v', '5', '-']
        try: P = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, creationflags=NOWIN | LOWPRI)
        except OSError as ex: raise SysErr(f'ffmpeg 開不起來：{ex}'[:200])
        box = {'t': time.time(), 'kill': ''}

        def watch():
            while P.poll() is None:
                x = self.dogx()
                if stop and stop(): box['kill'] = 'stop'
                elif self.paused: box['t'] = time.time()                         # 讓路中：不算卡住
                else:
                    if x > 1: box['t'] = min(time.time(), box['t'] + 0.5 * (1 - 1 / x)); self.beat('被限速，等畫面')   # 被限速的時間只算一小部分（壓到 5% → 算 1／20）
                    if time.time() - box['t'] > dog: box['kill'] = 'dog'
                if box['kill']:
                    try: P.kill()
                    except Exception: pass
                    return
                time.sleep(0.5)
        threading.Thread(target=watch, daemon=True).start()
        pts = []; err = []

        def rd_err():                                                           # 一行一行讀：kf 要從 showinfo 拿每張畫面真的時間；其他的留最後幾行當錯誤訊息
            try:
                for ln in iter(P.stderr.readline, b''):
                    if kf and b'pts_time:' in ln:
                        m = re.search(rb'pts_time:\s*(-?[0-9.]+)', ln)
                        if m: pts.append(float(m.group(1))); continue
                    if b'Parsed_showinfo' in ln: continue
                    err.append(ln); del err[:-8]
            except Exception: pass
        te = threading.Thread(target=rd_err, daemon=True); te.start()
        raw = []; buf = b''
        rd = getattr(P.stdout, 'read1', None) or P.stdout.read                    # V0.8.96 read(65536) 會等到滿 64 KB 才回來 → 大影片解得慢時，明明有在出畫面卻被當成「沒有新畫面」殺掉；read1＝有多少先拿多少
        while True:
            ch = rd(65536)
            if not ch: break
            buf += ch
            while True:                                                          # JPEG：FFD8 開頭、FFD9 結尾（mjpeg 不會在中間出現 FFD9）
                a_ = buf.find(b'\xff\xd8')
                if a_ < 0: buf = b''; break
                b_ = buf.find(b'\xff\xd9', a_ + 2)
                if b_ < 0: buf = buf[a_:]; break
                jpg = buf[a_:b_ + 2]; buf = buf[b_ + 2:]; box['t'] = time.time()
                self.beat('抽畫面'); raw.append((jpg, self.tiny(jpg)))
        P.wait(); te.join(5)
        if box['kill'] == 'dog': raise TimeoutError(f'{int(dog)} 秒沒有新畫面')
        if box['kill'] == 'stop': raise InterruptedError('停了')
        et = b''.join(err).decode('utf-8', 'replace').strip()
        if kf and not raw and not getattr(self, '_vsync', False) and 'fps_mode' in et and ('nrecognized' in et or 'not found' in et):   # 舊一點的 FFmpeg 不認得 -fps_mode：改用 -vsync 再來一次
            self._vsync = True; return self._vf(fp, ff, dur, stp, W, kf, hw, stop, dog, still, still_gap)
        if not raw: raise ValueError(('抽不到畫面：' + et[-300:])[:200])
        out_ = []; prev = None; prev_t = -1e9; base = pts[0] if kf and len(pts) == len(raw) else 0.0
        for k, (jpg, sig) in enumerate(raw):
            ts = round(max(0.0, pts[k] - min(base, 0.0)), 2) if kf and len(pts) == len(raw) else round(k * stp, 2)
            if prev is not None and sig is not None and ts - prev_t < still_gap and self.diff(sig, prev) < still: continue   # 幾乎沒變、又離上一張很近：跳過
            out_.append((ts, jpg)); prev = sig; prev_t = ts
        return out_

    def tiny(self, jpg):
        """16×16 灰階（比較畫面有沒有變）."""
        if Image is None: return None
        try:
            im = Image.open(io.BytesIO(jpg)); im.draft('L', (32, 32)); return im.convert('L').resize((16, 16)).tobytes()
        except Exception: return None

    @staticmethod
    def diff(a, b): return sum(abs(x - y) for x, y in zip(a, b)) / len(a)

    def op_vtest(self, r):
        """測試用：抽一支影片的畫面，只回報張數（不寫庫）."""
        try:
            F, dur, stp = self.vframes(r['path'], r['ff'], r['ffprobe'], dog=int(r.get('dog') or 0) or None)
            return {'n': len(F), 'dur': dur, 'step': stp, 'ts': [f[0] for f in F[:50]]}
        except Exception as ex: return {'ok': False, 'message': f'{type(ex).__name__}: {ex}'[:300]}

    # ---------------------------------------------------------- 第 5 步：影片寫入（一支一筆交易：中途停掉就整支不算，下次重做）
    def op_videos(self, r):
        """背景做影片（不等）：r = {mdata, model, roots, ff, ffprobe, batch}. 短片先."""
        if np is None: return {'ok': False, 'message': '這台沒有 numpy／PIL'}
        if getattr(self, 'vd', None) and self.vd.is_alive(): return {'ok': False, 'message': '影片已經在做了'}
        self.stop_vd = False; self.wf = dict(r.get('wf') or {})
        self.vd = threading.Thread(target=self.videos_run, args=(str(r.get('mdata') or ''), str(r.get('model') or ''), r.get('roots') or [], str(r.get('ff') or 'ffmpeg'), str(r.get('ffprobe') or 'ffprobe'), int(r.get('batch') or 32), bool(r.get('strict'))), name='B2Videos', daemon=True)
        self.vd.start(); return {'started': True}

    wf = {}

    def op_wf(self, r): self.wf = dict(r.get('wf') or {}); return {}             # V0.9.01 🧪 分析頁鎖定的抽畫面做法：正在跑也馬上換（下一支開始用）

    def wf_of(self, M):
        w = dict(self.wf or {})
        if w.get('fit'): w['fit'] = int(getattr(M, 'size', 224))
        return w

    def par_of(self):
        n = getattr(self, 'vpar', 0) or max(1, min(3, (os.cpu_count() or 4) // 4))   # 4 核以下 1 支、8 核 2 支、12 核以上 3 支
        return min(6, n + int((self.wf or {}).get('parx') or 0))

    def op_videos_stop(self, r): self.stop_vd = True; return {}

    @staticmethod
    def rng_sql(roots):
        """資料夾（或單一檔案）清單 → (SQL 條件, 參數)。一次不要超過 100 個（SQLite 一句話不能太長）."""
        sep = os.sep; c = []; a = []
        for p in roots:
            p = os.path.normpath(p).rstrip(sep); c.append('(path = ? OR (path >= ? AND path < ?))'); a += [p, p + sep, p + chr(ord(sep) + 1)]
        return '(' + ' OR '.join(c) + ')', a

    def todo(self, kind, roots, lim, order='folder, path', before=None, retry=False):
        """待做清單。roots＝None：全部；roots＝[…]：只要這些資料夾裡的。
        before＝這一輪開始的時間：這一輪已經失敗過的先不拿（V0.8.96：以前失敗的一直佔著最前面 50 個位子，佔滿就以為做完了）。
        retry＝True：只拿失敗過一次的（每一輪最後再試一次，還是不行才記成壞檔）."""
        w = 'kind=? AND state=0'; a0 = [kind]
        if retry: w += ' AND tries>0'
        elif before is not None: w += ' AND (tries=0 OR t<?)'; a0.append(before)
        cols = 'id, path, tries, size, folder'
        if roots is None: return self.db.q(f'SELECT {cols} FROM files WHERE {w} ORDER BY {order} LIMIT ?', (*a0, lim))
        R = []
        for i in range(0, len(roots), 100):
            ws, arg = self.rng_sql(roots[i:i + 100])
            R += self.db.q(f'SELECT {cols} FROM files WHERE {w} AND {ws} ORDER BY {order} LIMIT ?', (*a0, *arg, lim))
        if len(roots) > 100:
            key = (lambda x: (x[3], x[1])) if order.startswith('size') else (lambda x: (x[4], x[1]))
            seen = set(); R = [x for x in sorted(R, key=key) if not (x[0] in seen or seen.add(x[0]))][:lim]
        return R

    @staticmethod
    def live_roots(roots):
        """(還在的, 不見的)：硬碟沒接上的資料夾先不做（不會把裡面的檔案記成壞檔）."""
        live = []; off = []
        for p in roots or []:
            try: ok = os.path.exists(p)
            except OSError: ok = False
            (live if ok else off).append(p)
        return live, off

    @staticmethod
    def root_of(fp, roots):
        f = os.path.normcase(fp)
        for r in roots or []:
            n = os.path.normcase(os.path.normpath(r)).rstrip(os.sep)
            if f == n or f.startswith(n + os.sep): return r
        return ''

    def file_gone(self, fid, fp, roots):
        """要做的時候檔案開不到：整個資料夾／硬碟不見 → SysErr（資料不動、等一下再試）；只有這個檔不見 → 標「不見了」."""
        r = self.root_of(fp, roots); drv = os.path.splitdrive(fp)[0]; base = r or ((drv + os.sep) if drv else os.path.dirname(fp))
        try: ok = bool(base) and os.path.exists(base)
        except OSError: ok = False
        if not ok: raise SysErr(f'找不到 {base or fp}（硬碟沒接上？）')
        self.db.x('UPDATE files SET state=2, t=? WHERE id=? AND state=0', (time.time(), fid)); self.db.commit()

    def want_gpu(self):
        if getattr(A, 'cpu', False): return False
        if not hasattr(self, '_wg'):
            try:
                import onnxruntime as ort; self._wg = any(p in ort.get_available_providers() for p in ('DmlExecutionProvider', 'CUDAExecutionProvider'))
            except Exception: self._wg = False
        return self._wg

    def dev_of(self, M):
        """模型現在用什麼在算。顯示卡出過錯會自己退到 CPU（很慢）→ 畫面要寫出來."""
        v = getattr(M, 'vis', None); pv = str(getattr(M, 'provider', '') or '')
        if v is None: return pv
        on_cpu = getattr(v, 'gpu', True) is False
        if on_cpu and self.want_gpu(): return 'CPU（顯示卡算不動，先用 CPU，會很慢；每 10 分鐘再試一次顯示卡）'
        return 'CPU' if on_cpu else pv

    def gpu_back(self, mdata, name, M):
        """V0.8.96 顯示卡出過錯、退到 CPU 了：每 10 分鐘重新載入一次模型，看顯示卡能不能用了（以前要重開程式才會回到顯示卡）."""
        M = self.fresh(mdata, name, M); v = getattr(M, 'vis', None)
        if v is None or getattr(v, 'gpu', True) is not False or not self.want_gpu(): self._gl = 0; return M
        now = time.time()
        if not getattr(self, '_gl', 0): self._gl = now; log('顯示卡算不動，先用 CPU；10 分鐘後再試顯示卡'); return M
        if now - self._gl < 600: return M
        self._gl = 0; log('重新載入模型（再試一次顯示卡）')
        try:
            with self.models.lock: self.models.m.pop(name, None)
            return self.model(mdata, name)
        except Exception as ex: log(f'重新載入失敗：{ex}'); return M

    def embed(self, M, ims):
        """算一批畫面；出錯先等 2 秒再試一次（顯示卡偶爾會失手），還是不行丟 EmbedErr."""
        t_ = time.time()
        try:
            E_ = self._both(M, ims); self._ef(time.time() - t_)
            if self.duty < 99 and not self.lab_on: time.sleep(min(20.0, (time.time() - t_) * (100.0 / self.duty - 1)))   # V0.9.10 🚦 照中央給的份量：算一批、休息一下
            return E_
        except Exception as ex:
            log(f'算畫面出錯（{type(ex).__name__}: {str(ex)[:160]}）→ 2 秒後再試一次'); time.sleep(2)
            try: return M.embed_images(ims)
            except Exception as ex2: raise EmbedErr(f'模型算不動：{type(ex2).__name__}: {ex2}'[:200])

    def one_video(self, fid, fp, M, ff, ffprobe, B, pre=None):
        """一支影片：抽畫面（pre＝已經在背景抽好的）→ 分批 embed → 一次寫入。回傳 (畫面數, 影片秒數)."""
        F, dur, stp = pre.result() if pre is not None else self.vframes(fp, ff, ffprobe, stop=lambda: self.stop_vd, wf=self.wf_of(M))
        ims = []; E_ = []
        for i in range(0, len(F), B):
            if self.stop_vd: raise InterruptedError('停了')
            self.hold(lambda: self.stop_vd)
            if self.stop_vd: raise InterruptedError('停了')
            if getattr(M, 'vis', 1) is None: M = self.fresh(self.models.data, self.mname, M)
            chunk = [Image.open(io.BytesIO(j)).convert('RGB') for _, j in F[i:i + B]]
            E_.extend(np.asarray(self.embed(M, chunk), dtype=np.float16))
            self.beat('算畫面')
        cov = F[len(F) // 2][1]; now = time.time()

        def wr(c):
            c.execute('DELETE FROM frames WHERE file_id=?', (fid,))
            c.executemany('INSERT INTO frames(file_id, ts, emb) VALUES(?,?,?)', [(fid, ts, e.tobytes()) for (ts, _), e in zip(F, E_)])
            c.execute('INSERT OR REPLACE INTO thumbs(file_id, jpg) VALUES(?,?)', (fid, cov))
            c.execute("UPDATE files SET state=CASE WHEN state=3 THEN 3 ELSE 1 END, dur=?, nf=?, err='', t=? WHERE id=?", (dur, len(F), now, fid))   # V0.9.13 做到一半被排除的：資料留著、不要又跑回來
        self.db.tx(wr); return len(F), float(dur or 0)

    def fail(self, fid, er):
        """這個檔案失敗一次：試過次數＋1；第 2 次才記成壞檔。回傳失敗前的 (tries, err)（連續失敗要還原時用）."""
        o = self.db.q('SELECT tries, err FROM files WHERE id=?', (fid,)); o = o[0] if o else (0, '')
        self.db.x("UPDATE files SET tries=tries+1, err=?, state=CASE WHEN tries+1>=2 THEN -1 ELSE 0 END, t=? WHERE id=? AND state=0", (str(er)[:200], time.time(), fid)); self.db.commit()
        return o

    def unfail(self, L):
        """連續好幾支都失敗＝不是檔案的錯：把剛剛記的失敗還原（不算次數、不變壞檔）."""
        for fid, tr, er in L: self.db.x('UPDATE files SET tries=?, err=?, state=0 WHERE id=? AND state IN (0,-1)', (tr, er or '', fid))
        self.db.commit()

    def left_n(self, kind, roots):
        if roots is None: return self.db.q('SELECT COUNT(*) FROM files WHERE kind=? AND state=0', (kind,))[0][0]
        n = 0
        for i in range(0, len(roots), 100):
            w, a = self.rng_sql(roots[i:i + 100]); n += self.db.q(f'SELECT COUNT(*) FROM files WHERE kind=? AND state=0 AND {w}', (kind, *a))[0][0]
        return n

    def veta(self, st):
        """V0.8.86 影片總長和預計時間（估的，越做越準）：還沒做的片長＝還沒做的檔案大小 ×（做好的片「每 MB 幾秒」）；預計＝還沒做的片長 ÷ 倍速."""
        try:
            if time.time() - getattr(self, '_vt', 0) < 10: return                # 整張表加一次：10 秒最多一次
            self._vt = time.time()
            d_, z_ = self.db.q("SELECT COALESCE(SUM(dur),0), COALESCE(SUM(size),0) FROM files WHERE kind='v' AND state=1 AND dur>0")[0]
            tz, tn = self.db.q("SELECT COALESCE(SUM(size),0), COUNT(*) FROM files WHERE kind='v' AND state=0")[0]
            r = (d_ / z_) if z_ > 0 and d_ > 0 else 8 / 5e6                         # 還沒做過：先當 5 Mbps 估
            st['rem_sec'] = int(tz * r); st['done_sec'] = int(d_); st['est_n'] = self.db.q("SELECT COUNT(*) FROM files WHERE kind='v' AND state=1 AND dur>0")[0][0]
            x = float(st.get('x') or 0); st['eta'] = int(st['rem_sec'] / x) if x > 0 else 0
        except Exception: pass

    def videos_run(self, mdata, name, roots, ff, ffprobe, B, strict=False):
        """V0.8.80 抽畫面和算畫面同時進行：這支在算的時候，下一支（最多 PAR 支）已經在背景用 ffmpeg 抽。
        V0.8.96 重寫「拿下一批」：以前失敗過一次的檔案一直排在最前面 50 個位子，佔滿之後就以為「影片做完了」、後面幾千支都不做。
        現在：這一輪失敗過的先放旁邊、繼續做後面的；全部輪過一遍再回頭試一次，第 2 次還不行才記成壞檔。
        連續 3 支都等不到畫面／模型都算不動＝不是檔案的錯（硬碟太忙、被限速、顯示卡出錯）→ 不記壞檔，這一段先停（end='error'），主程式等一下自己再試。
        strict＝主程式已經試了好幾次都卡在同一個地方：這次不管，失敗就算檔案的（一定會往下做）."""
        st = {'ev': 'videos', 'run': True, 'done': 0, 'bad': 0, 'left': 0, 'frames': 0, 'cur': '', 'msg': '準備模型', 'x': 0, 'end': '', 'dev': '', 'off': []}; out(st)
        t00 = time.time(); rt = None; ex_ = ThreadPoolExecutor(7); vsec = 0.0; end = 'done'; why = ''; R = roots or None
        try:
            live, off = self.live_roots(roots) if roots else (None, [])
            st['off'] = off[:5]
            if roots and not live: raise SysErr('要做的資料夾現在都找不到（硬碟沒接上？）：' + '、'.join(off[:3]))
            R = live if roots else None
            self.pin_model(name); M = self.model(mdata, name); t0 = time.time(); run0 = time.time()
            self._vt = 0; rt = Rate(self.data, 'v'); st['t0'] = t0; self.veta(st); st['dev'] = self.dev_of(M); st['left'] = self.left_n('v', R); out(st)
            retry = False; tried = set(); seq = []; lt = time.time()               # seq：連續失敗的 [(fid, 原本 tries, 原本 err, 種類)]
            while not self.stop_vd:
                L = [x for x in self.todo('v', R, 50, 'size, path', before=None if retry else run0, retry=retry) if x[0] not in tried]
                if not L:
                    if retry: break
                    retry = True; continue                                       # 新的都輪過了 → 這一輪失敗過一次的，回頭再試一次
                fut = {}
                def ahead(k):
                    for j in range(k, min(len(L), k + 1 + self.par_of())):
                        fid_, fp_ = L[j][0], L[j][1]
                        if fid_ not in fut: fut[fid_] = ex_.submit(self.vframes, fp_, ff, ffprobe, lambda: self.stop_vd, wf=self.wf_of(M))
                for k, row in enumerate(L):
                    fid, fp = row[0], row[1]
                    if self.stop_vd: break
                    rt.held(self.hold(lambda: self.stop_vd))
                    if retry: tried.add(fid)
                    M = self.gpu_back(mdata, name, M); st['dev'] = self.dev_of(M)
                    ahead(k)
                    if time.time() - lt > 60: lt = time.time(); st['left'] = self.left_n('v', R)
                    st['cur'] = fp
                    st['msg'] = f"影片：做好 {st['done']:,}，還有 {st['left']:,}" + ('（回頭再試上次失敗的）' if retry else '') + f"（現在：{os.path.basename(fp)[:60]}）"; out(st)
                    kind = ''; ts_ = time.time()
                    try:
                        n, du = self.one_video(fid, fp, M, ff, ffprobe, B, fut.pop(fid, None)); st['done'] += 1; st['frames'] += n; vsec += du; seq = []; rt.add(1, du, fp, time.time() - ts_)
                    except InterruptedError: break
                    except SysErr: raise
                    except FileNotFoundError:
                        self.file_gone(fid, fp, R or [])                         # 整顆硬碟不見 → SysErr；只有這個檔不見 → 標「不見了」
                    except Exception as ex:
                        if not os.path.exists(fp): self.file_gone(fid, fp, R or []); st['left'] = max(0, st['left'] - 1); continue
                        er = f'{type(ex).__name__}: {ex}'[:200]; log(f'影片失敗 {fp}：{er}')
                        kind = 'tmo' if isinstance(ex, TimeoutError) else 'emb' if isinstance(ex, EmbedErr) else 'file'
                        o = self.fail(fid, er); st['bad'] += 1
                        seq = (seq + [(fid, o[0], o[1], kind)]) if kind != 'file' else []
                        if not strict and len(seq) >= 3 and len({x[3] for x in seq[-3:]}) == 1:
                            self.unfail([x[:3] for x in seq[-3:]]); st['bad'] -= 3
                            raise SysErr('連續 3 支影片都等不到畫面（硬碟太忙、或 FFmpeg 被限速？）' if kind == 'tmo' else '連續 3 支影片模型都算不動（顯示卡出錯？）：' + er[:80])
                    st['left'] = max(0, st['left'] - 1)
                    el = max(1e-6, time.time() - t0); st['per_hour'] = int(st['done'] / el * 3600); st['x'] = round(rt.rate(), 1); st['slow'] = rt.slow()   # 倍速＝最近 10 分鐘看了多長的影片／花的秒數
                    self.veta(st); st['ef'] = self.ef
                for f_ in fut.values(): f_.cancel()
            if self.stop_vd: end = 'stopped'
        except SysErr as ex: end = 'error'; why = str(ex)[:200]; log(f'影片先停：{why}')
        except Exception as ex:
            log(traceback.format_exc()); end = 'error'; why = f'{type(ex).__name__}: {ex}'[:200]
        try: st['left'] = self.left_n('v', R)
        except Exception: pass
        tail = f"做好 {st['done']:,}（{st['frames']:,} 張畫面），失敗 {st['bad']:,}" + (f"，平均 {vsec / max(1, time.time() - t00):.1f}×" if vsec else '')
        st.update(run=False, end=end, why=why, msg={'done': '影片做完了：', 'stopped': '停了：', 'error': f'影片出錯：{why}；'}[end] + tail)
        ex_.shutdown(wait=False, cancel_futures=True); rt and rt.save(); self.db.tidy(); out(st)

    # ---------------------------------------------------------- 第 7 步：搜尋
    closing = False

    def vec(self, model):
        """V0.9.03 搜尋資料（vs_b2_vec.py）：存在 Data/ai2/vec，重開不用重讀."""
        with self.vlock:
            if self.vx is None: self.v1(); import vs_b2_vec; self.vx = vs_b2_vec.Vec(self, sys.modules[type(self).__module__])
        return self.vx.sync(model)

    @staticmethod
    def terms(q):
        """V0.9.02 一次找好幾樣：「牛仔褲 短髮」「海邊、狗狗」→ 分開找、都要像。空白只在兩邊都是中文時才分（英文 red car 是一句話）."""
        import re
        cjk = lambda s: bool(re.search(r'[\u3040-\u30ff\u4e00-\u9fff]', s)); out_ = []
        for p in re.split(r'[、，,＋+]', q):
            W = p.split()
            if len(W) > 1 and all(cjk(w) for w in W): out_ += W
            elif p.strip(): out_.append(p.strip())
        return list(dict.fromkeys(out_))[:6]

    def like_vec(self, r, C, Mo):
        """以圖找圖的特徵：索引裡的某個檔（影片＝那一秒的畫面），或傳上來的一張圖（base64）."""
        if not r.get('img'): return C.row(int(r['like']), float(r.get('t') or 0))
        import base64
        im = Image.open(io.BytesIO(base64.b64decode(r['img']))).convert('RGB'); return np.asarray(Mo().embed_images([im])[0], np.float32).reshape(-1)

    def op_gone_clear(self, r):
        """把「不見了」的從索引清掉（硬碟上本來就沒有了；只清索引裡的紀錄和縮圖）."""
        n = self.db.q('SELECT COUNT(*) FROM files WHERE state=2')[0][0]

        def wr(c):
            for t in ('frames', 'thumbs'): c.execute(f'DELETE FROM {t} WHERE file_id IN (SELECT id FROM files WHERE state=2)')
            c.execute('DELETE FROM files WHERE state=2')
        self.db.tx(wr); self.db.full += 1; return {'n': n}

    def op_search(self, r):
        """r = {q, mdata, model, kind: ''/'p'/'v', roots:[…], lim, z}. 回傳每個檔案：最高分、最好的秒數、片段."""
        if np is None: return {'ok': False, 'message': '這台沒有 numpy'}
        t0 = time.time(); q = str(r.get('q') or '').strip()
        img = bool(r.get('img') or r.get('like'))
        if not q and not img: return {'ok': False, 'message': '請打字'}
        if self.vx is not None and self.vx.prog and not self.vx.lock.acquire(blocking=False): return {'ok': False, 'message': self.vx.prog}
        elif self.vx is not None and self.vx.prog: self.vx.lock.release()
        C = self.vec(str(r.get('model') or ''))
        with C.lock:
            if not C.n: return {'ok': True, 'items': [], 'n_frames': 0, 'ms': 0}
            md_, mn_ = str(r.get('mdata') or ''), str(r.get('model') or ''); Mo = lambda: self.fresh(md_, mn_, self.model(md_, mn_)) if r.get('img') else self.model(md_, mn_); T = [] if img else self.terms(q)
            QV = [self.like_vec(r, C, Mo)] if img else [np.asarray(Mo().embed_text(x), dtype=np.float32).reshape(-1) for x in ([q] if len(T) < 2 else T)]
            if QV[0] is None: return {'ok': False, 'message': '這個檔還沒做好，不能拿來找'}
            if QV[0].shape[0] != C.dim: return {'ok': False, 'message': '模型跟建索引時用的不一樣（要重做或換回原本的模型）'}
            S = C.scores(QV[0]); E, ts, F, live = C.E, C.T, C.F, C.live
            if len(QV) > 1:                                                      # 好幾樣：每一樣合成一句話看一次，再看最弱的那一樣（都要有）
                Z_ = lambda s: (s - s.mean()) / (float(s.std()) or 1e-6)
                jt = np.asarray(Mo().embed_text('和'.join(T)), dtype=np.float32).reshape(-1); lo = Z_(S)
                for v in QV[1:]: np.minimum(lo, Z_(C.scores(v)), out=lo)
                S = (0.7 * Z_(C.scores(jt)) + 0.3 * lo).astype(np.float32)       # V0.9.14 以「合成一句話」的分數為主：單獨一個詞在每張都差不多時，換成比平均高多少只會放大雜訊（純色圖會排到前面）
        kind = str(r.get('kind') or ''); roots = [os.path.normpath(x).rstrip(os.sep) + os.sep for x in (r.get('roots') or []) if x]; t0_ = float(r.get('t0') or 0); t1_ = float(r.get('t1') or 0) or 9e18
        use = live
        if kind or roots or t0_ or t1_ < 9e18:                                   # 照片／影片、資料夾、日期（檔案的時間）
            ok = {i for i, (p, k, d, m) in F.items() if (not kind or k == kind) and (not roots or any(p.startswith(x) for x in roots)) and t0_ <= (m or 0) < t1_}
            use = live & np.fromiter((f in ok for f in E['fid'].tolist()), bool, len(E))
        has = E['n'] > 0; best = np.full(len(E), -99.0, np.float32); best[has] = np.maximum.reduceat(S, E['a'][has])
        J = np.flatnonzero(use); best = best[J]; nf = int(E['n'][J].sum())
        if not len(J): return {'ok': True, 'items': [], 'n_frames': nf, 'ms': int((time.time() - t0) * 1000)}
        mu, sd = float(best.mean()), float(best.std()) or 1e-6; z = (best - mu) / sd
        zmin = float(r.get('z') or 2.5); lim = int(r.get('lim') or 200)
        order = np.argsort(-best); sel = [i for i in order[:max(lim, 5)] if z[i] >= zmin]
        if len(sel) < 5: sel = list(order[:5])
        sel = sel[:lim]; Sv = S if nf == len(S) else S[np.repeat(use, E['n'])]; fthr = float(Sv.mean() + zmin * (Sv.std() or 1e-6)); out_ = []
        seen = {}
        for i in sel:
            e = E[J[i]]; a_ = int(e['a']); b_ = a_ + int(e['n']); fid = int(e['fid']); p, k, d, _m = F.get(fid, ('', '', 0, 0))
            ss = S[a_:b_]; tt = ts[a_:b_]; j = int(np.argmax(ss)); segs = []
            dk = (k, round(float(d or 0), 1), int(e['n']), float(best[i]), float(ss.sum()))    # V0.9.13 同一張（同一支）存了好幾份：每一格畫面的分數都一模一樣 → 收成一格
            if len(QV) and dk in seen: seen[dk].setdefault('dup', []).append(p); continue
            if k == 'v':
                hi = np.flatnonzero(ss >= fthr)
                if not len(hi): hi = [j]                                         # 沒有特別高分的畫面：只給最好的那一秒
                for h in hi:
                    t_ = float(tt[h]); sc = float(ss[h])
                    if segs and t_ - segs[-1][1] <= 30: segs[-1][1] = t_; segs[-1][2] = max(segs[-1][2], sc)
                    else: segs.append([t_, t_, sc])
                segs = sorted(segs, key=lambda x: -x[2])[:10]; segs.sort()
            seen[dk] = o_ = {'id': fid, 'path': p, 'kind': k, 'dur': d or 0, 'score': round(float(best[i]), 4), 'z': round(float(z[i]), 2), 'ts': float(tt[j]), 'segs': [[round(a, 1), round(b, 1), round(c, 4)] for a, b, c in segs]}; out_.append(o_)
        return {'ok': True, 'items': out_, 'n_frames': nf, 'n_files': len(J), 'terms': T if len(T) > 1 else [], 'ms': int((time.time() - t0) * 1000)}

    # ---------------------------------------------------------- 第 8 步：列表（沒打字也列得出全部，包括還沒做的）
    @staticmethod
    def rng(folder):
        sep = os.sep; f = os.path.normpath(folder).rstrip(sep); return f + sep, f + chr(ord(sep) + 1), f

    def op_list(self, r):
        """r = {folder, kind, off, lim, direct, sort: 'new'/'name'/'size'}. state 2（不見了）不列."""
        st_ = r.get('st'); w = [f'state = {int(st_)}' if st_ in (-1, 2, 0) and st_ is not None else 'state NOT IN (2,3)']; a = []   # V0.9.02 st＝只看壞檔（-1）、不見了（2）、還沒做（0）
        if r.get('t0'): w.append('mtime >= ?'); a.append(float(r['t0']))
        if r.get('t1'): w.append('mtime < ?'); a.append(float(r['t1']))
        folder = str(r.get('folder') or '')
        if folder:
            lo, hi, f = self.rng(folder)
            if r.get('direct'): w.append('folder = ?'); a.append(f)
            else: w.append('path >= ? AND path < ?'); a += [lo, hi]
        k = str(r.get('kind') or '')
        if k in ('p', 'v'): w.append('kind = ?'); a.append(k)
        W = ' AND '.join(w)
        order = {'name': 'path', 'size': 'size DESC', 'old': 'mtime'}.get(str(r.get('sort') or ''), 'mtime DESC')
        off = max(0, int(r.get('off') or 0)); lim = max(1, min(1000, int(r.get('lim') or 100)))
        n = self.db.q(f'SELECT COUNT(*) FROM files WHERE {W}', a)[0][0]
        R = self.db.q(f'SELECT id, path, kind, size, mtime, dur, nf, state, err FROM files WHERE {W} ORDER BY {order} LIMIT ? OFFSET ?', (*a, lim, off))
        return {'total': n, 'off': off, 'items': [{'id': i, 'path': p, 'kind': kd, 'size': sz, 'mtime': mt, 'dur': d or 0, 'nf': nf or 0, 'state': st, 'err': er or ''} for i, p, kd, sz, mt, d, nf, st, er in R]}

    def op_dirs(self, r):
        """下一層子資料夾：各有幾個（照片／影片）、做好幾個. r = {folder}."""
        lo, hi, f = self.rng(str(r.get('folder') or ''))
        R = self.db.q('SELECT folder, kind, state, COUNT(*) FROM files WHERE path >= ? AND path < ? AND state NOT IN (2,3) GROUP BY folder, kind, state', (lo, hi))
        D = {}; here = {'p': 0, 'v': 0, 'done': 0, 'n': 0}
        for fo, kd, st, c in R:
            if os.path.normcase(fo) == os.path.normcase(f): o = here
            else:
                rest = fo[len(lo):]; name = rest.split(os.sep, 1)[0]
                o = D.setdefault(name, {'name': name, 'path': lo + name, 'p': 0, 'v': 0, 'done': 0, 'n': 0})
            o[kd] = o.get(kd, 0) + c; o['n'] += c
            if st == 1: o['done'] += c
        return {'folder': f, 'here': here, 'dirs': sorted(D.values(), key=lambda x: x['name'].lower())}

    # ---------------------------------------------------------- 第 3 步：照片（向 1.0 借模型和讀圖，資料寫自己的庫）
    def v1(self):
        """載入 1.0 的工人模組當工具箱（只借函式，不開它的資料庫）."""
        V = sys.modules.get('vs_ai_worker')
        if V is None:
            sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import vs_ai_worker as V
        if V.np is None:
            from PIL import ImageOps as IO_
            V.np = np; V.Image = Image; V.ImageOps = IO_; V.A = A
            try: import pillow_heif; pillow_heif.register_heif_opener()
            except Exception: pass
        return V

    def model(self, mdata, name):
        V = self.v1()
        if self.models is None or self.models.data != mdata: self.models = V.Models(mdata)
        self.mname = name
        return self.models.get(name)

    minpx = 0; ff1 = ''

    def by_ff(self, fp):
        if not self.ff1: return None
        import subprocess
        try:
            if os.path.getsize(fp) < 200: return None
            for inp in (fp, 'pipe:0'):                                           # 直接開；不行再用「看內容、不看副檔名」的方式
                with open(fp, 'rb') as f: p = subprocess.run([self.ff1, '-hide_banner', '-nostdin'][:2 if inp != fp else 3] + ['-loglevel', 'error', '-i', inp, '-frames:v', '1', '-vf', "scale='min(1024,iw)':-2", '-f', 'image2pipe', '-c:v', 'png', '-'], capture_output=True, timeout=40, creationflags=NOWIN | LOWPRI, stdin=subprocess.DEVNULL if inp == fp else f)
                if p.returncode == 0 and len(p.stdout) > 100: return Image.open(io.BytesIO(p.stdout)).convert('RGB')
            return None
        except Exception: return None

    def op_minpx(self, r):
        """V0.9.13 太小的圖（圖示、表情）不看；改小或關掉 → 之前跳過的回到待做."""
        n = max(0, int(r.get('v') or 0)); old = self.minpx; self.minpx = n; k = self.db.q('SELECT COUNT(*) FROM files WHERE state=4')[0][0]
        if k and (r.get('back') or n < old): self.db.x('UPDATE files SET state=0 WHERE state=4'); self.db.commit(); self.db.full += 1
        return {'n': k}

    def op_photos(self, r):
        """背景做照片（不等）：r = {mdata: 1.0 的資料夾（模型在裡面）, model, roots:[路徑…]（空＝全部）, batch}."""
        if np is None: return {'ok': False, 'message': '這台沒有 numpy／PIL'}
        if getattr(self, 'ph', None) and self.ph.is_alive(): return {'ok': False, 'message': '照片已經在做了'}
        self.stop_ph = False; self.minpx = int(r.get('minpx') or 0); self.ff1 = str(r.get('ff') or '')
        self.ph = threading.Thread(target=self.photos_run, args=(str(r.get('mdata') or ''), str(r.get('model') or ''), r.get('roots') or [], int(r.get('batch') or 32), bool(r.get('strict'))), name='B2Photos', daemon=True)
        self.ph.start(); return {'started': True}

    def op_photos_stop(self, r): self.stop_ph = True; return {}

    def photos_run(self, mdata, name, roots, B, strict=False):
        """V0.8.96：硬碟不見了不會把照片記成壞檔；模型算不動先一張一張找出是哪一張；結束時說清楚是做完、停了、還是出錯（end）."""
        st = {'ev': 'photos', 'run': True, 'done': 0, 'bad': 0, 'left': 0, 'cur': '', 'msg': '準備模型', 'end': '', 'dev': '', 'off': []}; out(st)
        end = 'done'; why = ''; R = roots or None; pool = None; rt = None
        try:
            live, off = self.live_roots(roots) if roots else (None, [])
            st['off'] = off[:5]
            if roots and not live: raise SysErr('要做的資料夾現在都找不到（硬碟沒接上？）：' + '、'.join(off[:3]))
            R = live if roots else None
            self.pin_model(name); V = self.v1(); M = self.model(mdata, name); t0 = time.time(); last = 0; lt = time.time(); run0 = time.time(); rt = Rate(self.data, 'p'); st['t0'] = t0
            nr = max(4, min(8, (os.cpu_count() or 4) // 2)); pool = ThreadPoolExecutor(nr); nxt = None; st['dev'] = self.dev_of(M); st['left'] = self.left_n('p', R); out(st)

            def load(it):
                fid, fp = it[0], it[1]
                try:
                    im, w, h = V.load_image(fp, max(getattr(M, 'size', 224) * 2, 384))
                    if self.minpx and max(w, h) < self.minpx: return fid, fp, None, None, 'small'
                    return fid, fp, im, V.thumb_bytes(im), ''
                except Exception as ex:
                    im = self.by_ff(fp)                                          # V0.9.13 圖片程式打不開的（有些 HEIC、AVIF、壞一點的 JPG）→ 用 FFmpeg 再試一次
                    if im is not None: return fid, fp, im, V.thumb_bytes(im), ''
                    try: there = os.path.exists(fp)
                    except OSError: there = False
                    return fid, fp, None, None, (f'{type(ex).__name__}: {ex}'[:200] if there else 'gone')

            while not self.stop_ph:
                rt.held(self.hold(lambda: self.stop_ph))
                M = self.gpu_back(mdata, name, M); st['dev'] = self.dev_of(M)
                if nxt is None:
                    LL = self.todo('p', R, B, 'folder, path', before=run0)
                    if not LL: break
                    nxt = (LL, [pool.submit(load, x) for x in LL])
                L, FU = nxt; seen = {x[0] for x in L}                            # V0.9.03 這批在算的時候，下一批已經在讀了
                LL = [x for x in self.todo('p', R, B * 2, 'folder, path', before=run0) if x[0] not in seen][:B]; nxt = (LL, [pool.submit(load, x) for x in LL]) if LL else None
                R_ = [f.result() for f in FU]; ok = [x for x in R_ if x[2] is not None]; gone = [x for x in R_ if x[2] is None and x[4] == 'gone']; small = [x[0] for x in R_ if x[4] == 'small']; bad = [x for x in R_ if x[2] is None and x[4] not in ('gone', 'small')]
                for x in gone: self.file_gone(x[0], x[1], R or [])               # 整顆硬碟不見 → SysErr（這一段先停，資料不動）
                E_ = []
                if ok:
                    try: E_ = list(self.embed(M, [x[2] for x in ok]))
                    except EmbedErr as ex:                                       # 整批算不動：一張一張試，找出是哪一張
                        E_ = []; ok2 = []
                        for x in ok:
                            try: E_.append(M.embed_images([x[2]])[0]); ok2.append(x)
                            except Exception as ex1: bad.append((x[0], x[1], None, None, f'模型算不動：{type(ex1).__name__}: {ex1}'[:200]))
                        if not ok2 and len(ok) >= 4 and not strict: raise SysErr(str(ex))   # 每一張都不行＝模型／顯示卡的問題，不是照片的錯
                        ok = ok2
                now = time.time()

                def wr(c):
                    for (fid, fp, im, tb, _), e in zip(ok, E_):
                        c.execute('DELETE FROM frames WHERE file_id=?', (fid,))
                        c.execute('INSERT INTO frames(file_id, ts, emb) VALUES(?,0,?)', (fid, np.asarray(e, dtype=np.float16).tobytes()))
                        c.execute('INSERT OR REPLACE INTO thumbs(file_id, jpg) VALUES(?,?)', (fid, tb))
                        c.execute("UPDATE files SET state=CASE WHEN state=3 THEN 3 ELSE 1 END, nf=1, err='', t=? WHERE id=?", (now, fid))
                    for fid in small: c.execute('UPDATE files SET state=4, tries=0, err=?, t=? WHERE id=? AND state=0', ('太小的圖（你設定不看）', now, fid))
                    for fid, fp, _, _, er in bad:
                        c.execute("UPDATE files SET state=CASE WHEN state=3 THEN 3 ELSE -1 END, tries=tries+1, err=?, t=? WHERE id=?", (er, now, fid))
                self.db.tx(wr)
                st['done'] += len(ok); st['bad'] += len(bad); st['cur'] = L[-1][1]; st['left'] = max(0, st['left'] - len(L))
                rt.add(len(ok), len(ok)); self.beat('照片')
                if time.time() - lt > 60: lt = time.time(); st['left'] = self.left_n('p', R)
                if time.time() - last > 1:
                    last = time.time()
                    sp = rt.rate() * 3600; st['per_hour'] = int(sp); st['eta'] = int(st['left'] / sp * 3600) if sp > 0 else 0   # V0.8.86 照片預計還要多久
                    st['ef'] = self.ef; st['msg'] = f"照片：做好 {st['done']:,}，還有 {st['left']:,}（每小時約 {int(sp):,} 張）"; out(st)
            if self.stop_ph: end = 'stopped'
        except SysErr as ex: end = 'error'; why = str(ex)[:200]; log(f'照片先停：{why}')
        except Exception as ex:
            log(traceback.format_exc()); end = 'error'; why = f'{type(ex).__name__}: {ex}'[:200]
        if pool is not None: pool.shutdown(wait=False, cancel_futures=True)
        try: st['left'] = self.left_n('p', R)
        except Exception: pass
        st.update(run=False, end=end, why=why, msg={'done': '照片做完了：', 'stopped': '停了：', 'error': f'照片出錯：{why}；'}[end] + f"做好 {st['done']:,}，讀不開 {st['bad']:,}")
        rt and rt.save(); self.db.tidy(); out(st)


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
    global A, np, Image
    ap = argparse.ArgumentParser(); ap.add_argument('--data', required=True); ap.add_argument('--cpu', action='store_true'); ap.add_argument('--embed', default=''); ap.add_argument('--bare', action='store_true'); A = ap.parse_args()
    for s in (sys.stdout, sys.stdin, sys.stderr):
        try: s.reconfigure(encoding='utf-8', errors='replace')
        except Exception: pass
    if not A.bare:                                                               # --bare：本機測試用（沒有 numpy 也能跑骨架）
        try:
            import numpy as np_; from PIL import Image as Im
            np = np_; Image = Im; Image.MAX_IMAGE_PIXELS = None
        except Exception as ex:
            out({'ev': 'fatal', 'message': f'缺套件：{ex}'}); return 2
    if A.embed: return embed_main(A.data, A.embed)
    for k in range(12):
        try: W = Worker(A.data); break
        except Exception as ex:
            log(traceback.format_exc())
            if 'locked' in str(ex) and k < 11: time.sleep(10); continue
            out({'ev': 'fatal', 'message': f'AI 大腦 2.0 工人開不起來：{type(ex).__name__}: {ex}'[:300]}); return 3
    out({'ev': 'ready', **W.op_info({})})
    pool = ThreadPoolExecutor(3)
    _parent_watch()
    for line in sys.stdin:
        line = line.strip()
        if not line: continue
        try: r = json.loads(line)
        except Exception: continue
        if r.get('op') == 'quit': break
        pool.submit(W.handle, r)
    try: sys.stdout.flush()
    except Exception: pass
    os._exit(0)                                                                  # V0.8.91 主程式叫關（或管子斷了）就真的關，不等背景的線


if __name__ == '__main__': sys.exit(main())
