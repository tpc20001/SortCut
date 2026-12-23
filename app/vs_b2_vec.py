"""AI 大腦 2.0 的搜尋資料（V0.9.03）：把每張畫面的特徵另外存一份好讀的（Data/ai2/vec），跑在 AI 工人裡.

以前：每次開程式第一次搜尋，都要從資料庫一筆一筆讀出全部畫面、整包放記憶體（幾百萬張＝好幾 GB、等很久）。
現在：存成一整塊的檔案（每個數字 1 byte，資料庫裡是 2 byte），直接對應到檔案：不佔自己的記憶體、重開也不用重讀；新做好的只往後接。
每個檔案一段（ent：檔案編號、做好的時間、從第幾列開始、幾列）。重做過／壞掉／不見了的段落留著不算（live=False），太多才整份重寫。
"""
import os, json, time, threading, shutil
from concurrent.futures import ThreadPoolExecutor

ENT = [('fid', '<i8'), ('t', '<f8'), ('a', '<i8'), ('n', '<i8')]


class Vec:
    def __init__(self, W, B):
        self.W = W; self.np = B.np; self.log = B.log; self.root = os.path.join(W.data, 'vec'); self.lock = threading.RLock(); self.ver = None; self.g = ''; self.n = self.dim = self.ne = 0
        self.F = {}; self.live = None; self.M = None; self.pool = ThreadPoolExecutor(max(1, min(4, (os.cpu_count() or 4) // 2)))

    def p(self, n): return os.path.join(self.root, self.g, n)

    def reset(self, dim=0):
        """開一份新的（換模型、第一次、要重寫）."""
        self.M = self.S = self.T = None; self.g = f'g{int(time.time() * 1000)}'; os.makedirs(os.path.join(self.root, self.g), exist_ok=True); self.n = self.ne = 0; self.dim = dim; self.E = self.np.zeros(0, ENT); self.meta()
        for x in os.listdir(self.root):                                          # 舊的刪掉（還被佔著就下次）
            if x.startswith('g') and x != self.g: shutil.rmtree(os.path.join(self.root, x), ignore_errors=True)

    def meta(self):
        t = os.path.join(self.root, 'meta.tmp')
        with open(t, 'w') as h: json.dump({'g': self.g, 'n': self.n, 'ne': self.ne, 'dim': self.dim, 'model': self.model}, h)
        os.replace(t, os.path.join(self.root, 'meta.json'))

    def open(self):
        """第一次用：接上次存的；多寫的尾巴（寫到一半關掉）切掉；對不上就重來."""
        os.makedirs(self.root, exist_ok=True)
        try:
            m = json.load(open(os.path.join(self.root, 'meta.json')))
            assert m['model'] == self.model; self.g, self.n, self.ne, self.dim = m['g'], m['n'], m['ne'], m['dim']
            for f, z in (('v.i8', self.n * self.dim), ('sc.f4', self.n * 4), ('ts.f4', self.n * 4), ('ent', self.ne * 32)):
                if not z and not os.path.exists(self.p(f)): continue
                assert os.path.getsize(self.p(f)) >= z
                if os.path.getsize(self.p(f)) > z:
                    with open(self.p(f), 'r+b') as h: h.truncate(z)
            self.E = self.np.fromfile(self.p('ent'), ENT) if self.ne else self.np.zeros(0, ENT)
        except Exception: self.reset()

    def add(self, ids, st):
        """把這些檔案的畫面往後接（一次 400 個檔案，每批都存好，中途關掉不用重來）."""
        np = self.np; t = time.time()
        for k in range(0, len(ids), 400):
            if self.W.closing: return
            g = ids[k:k + 400]; R = {}
            for fid, ts, e in self.W.db.q('SELECT file_id, ts, emb FROM frames WHERE file_id IN (%s) ORDER BY file_id, id' % ','.join('?' * len(g)), g): R.setdefault(fid, []).append((ts, e))
            if not self.dim and R: self.dim = len(next(iter(R.values()))[0][1]) // 2
            V = []; T = []; E = []; n = self.n
            for fid in g:
                L = [x for x in R.get(fid) or [] if len(x[1]) == self.dim * 2]
                E.append((fid, st[fid], n, len(L))); n += len(L); V += [x[1] for x in L]; T += [x[0] or 0 for x in L]
            if V:
                X = np.frombuffer(b''.join(V), np.float16).reshape(-1, self.dim).astype(np.float32); s = np.maximum(np.abs(X).max(1), 1e-9) / 127
                for f, a in (('v.i8', np.rint(X / s[:, None]).astype(np.int8)), ('sc.f4', s.astype('<f4')), ('ts.f4', np.asarray(T, '<f4'))):
                    with open(self.p(f), 'ab') as h: h.write(a.tobytes())
            E = np.array(E, ENT)
            with open(self.p('ent'), 'ab') as h: h.write(E.tobytes())
            self.E = np.concatenate([self.E, E]); self.n = n; self.ne = len(self.E); self.meta(); self.W.beat('整理搜尋資料')
            if time.time() - t > 5: t = time.time(); self.say(k + len(g), len(ids))
        if len(ids) > 5000: self.log(f'搜尋資料整理好：{self.n:,} 張畫面')

    def say(self, a, b): self.prog = f'第一次搜尋要先整理資料：{a:,}／{b:,} 個檔案（只做一次，之後很快）'

    prog = ''

    def sync(self, model):
        """跟資料庫對一次：新做好的接上、不算數的標掉。資料庫沒變就直接回."""
        np = self.np
        with self.lock:
            v = self.W.db.ver
            if self.ver == (v, model) and self.M is not None: return self
            if getattr(self, 'model', None) != model or not self.g: self.model = model; self.open()
            Q = self.W.db.q('SELECT id, path, kind, dur, mtime, t FROM files WHERE state=1'); st = {r[0]: float(r[5] or 0) for r in Q}
            for again in (0, 1):
                have = dict(zip(self.E['fid'].tolist(), self.E['t'].tolist())); new = sorted(i for i, t in st.items() if have.get(i) != t)
                if new:
                    self.M = None
                    self.add(new, st)
                last = {}                                                         # 同一個檔案有好幾段：只算最後一段，而且時間要對得上
                for j, (f, t) in enumerate(zip(self.E['fid'].tolist(), self.E['t'].tolist())): last[f] = j if st.get(f) == t else -1
                self.live = np.zeros(self.ne, bool); jj = [j for j in last.values() if j >= 0]; self.live[jj] = True; self.live &= self.E['n'] > 0
                dead = self.n - int(self.E['n'][self.live].sum())
                if again or dead < 50000 or dead < self.n * 0.3: break
                self.log(f'搜尋資料：{dead:,} 張不算數的太多了，重寫一份'); self.reset(self.dim)
            self.F = {r[0]: (r[1], r[2], r[3], r[4]) for r in Q}
            if self.n: self.M = np.memmap(self.p('v.i8'), np.int8, 'r', shape=(self.n, self.dim)); self.S = np.fromfile(self.p('sc.f4'), '<f4'); self.T = np.fromfile(self.p('ts.f4'), '<f4')
            self.ver = (v, model); self.prog = ''; return self

    def scores(self, q, chunk=65536):
        """全部畫面跟 q 有多像（一塊一塊、幾條線一起算）."""
        np = self.np; o = np.empty(self.n, np.float32); q = np.asarray(q, np.float32)

        def go(a): o[a:a + chunk] = (self.M[a:a + chunk].astype(np.float32) @ q) * self.S[a:a + chunk]
        list(self.pool.map(go, range(0, self.n, chunk))); return o

    def row(self, fid, t):
        j = self.np.flatnonzero(self.live & (self.E['fid'] == fid))
        if not len(j): return None
        a, n = int(self.E['a'][j[-1]]), int(self.E['n'][j[-1]]); k = a + int(self.np.argmin(self.np.abs(self.T[a:a + n] - t)))
        return self.M[k].astype(self.np.float32) * self.S[k]
