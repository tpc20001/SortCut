"""AI 大腦 2.0 的 AI 工人（V0.8.66 起，排程第 1 步：骨架）.

跟 1.0 完全分開：自己的資料夾 Data/ai2、自己的資料庫 brain2.sqlite3。
只向 1.0 借「認圖的模型」那一段（vs_ai_worker 的 Models／load_image），其他全部新寫。
跑在 AI 元件的 Python 環境裡（有 numpy／PIL／onnxruntime）；主程式那邊（vs_brain2.py）只用標準函式庫。

溝通：stdin 一行一個 JSON 要求 {op, id, ...}；stdout 一行一個 JSON 回覆 {id, ok, ...}，或事件 {ev, ...}。
"""
import sys, os, json, time, threading, sqlite3, traceback, argparse
from concurrent.futures import ThreadPoolExecutor

API = 1                                                                          # 主程式看這個決定要不要換新工人
SCHEMA = 1
A = None; np = None; Image = None
_OUT = threading.Lock()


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
# state：0＝待做、1＝好了、-1＝壞檔（試了 2 次都不行）、2＝檔案不見了


class DB:
    """一個連線＋一把鎖；寫入遇到「database is locked」會等一下再試（最多 3 分鐘）."""
    def __init__(self, path):
        self.c = sqlite3.connect(path, timeout=30, check_same_thread=False)
        self.c.execute('PRAGMA journal_mode=WAL'); self.c.execute('PRAGMA synchronous=NORMAL')
        self.lock = threading.RLock()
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
    def commit(self): return self._try(lambda: self.c.commit())

    def tx(self, fn):
        """一整筆交易（例如一支影片的全部畫面＋state=1）：中途出錯就整筆不算."""
        def go():
            try:
                self.c.execute('BEGIN'); r = fn(self.c); self.c.execute('COMMIT'); return r
            except Exception:
                try: self.c.execute('ROLLBACK')
                except Exception: pass
                raise
        return self._try(go)


# ------------------------------------------------------------------ 工人
class Worker:
    def __init__(self, data):
        self.data = data; os.makedirs(data, exist_ok=True)
        self.db = DB(os.path.join(data, 'brain2.sqlite3'))
        self.models = None                                                       # 第 3 步才用：向 1.0 借模型
        self.paused = ''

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

    def op_info(self, r):
        S = dict(self.db.q('SELECT state, COUNT(*) FROM files GROUP BY state'))
        K = dict(self.db.q('SELECT kind, COUNT(*) FROM files GROUP BY kind'))
        return {'api': API, 'schema': SCHEMA, 'files': sum(S.values()), 'done': S.get(1, 0), 'todo': S.get(0, 0), 'bad': S.get(-1, 0),
                'photos': K.get('p', 0), 'videos': K.get('v', 0), 'frames': self.db.q('SELECT COUNT(*) FROM frames')[0][0], 'np': np is not None}

    def op_pause(self, r): self.paused = str(r.get('why') or ''); return {}


def main():
    global A, np, Image
    ap = argparse.ArgumentParser(); ap.add_argument('--data', required=True); ap.add_argument('--cpu', action='store_true'); ap.add_argument('--bare', action='store_true'); A = ap.parse_args()
    for s in (sys.stdout, sys.stdin, sys.stderr):
        try: s.reconfigure(encoding='utf-8', errors='replace')
        except Exception: pass
    if not A.bare:                                                               # --bare：本機測試用（沒有 numpy 也能跑骨架）
        try:
            import numpy as np_; from PIL import Image as Im
            np = np_; Image = Im; Image.MAX_IMAGE_PIXELS = None
        except Exception as ex:
            out({'ev': 'fatal', 'message': f'缺套件：{ex}'}); return 2
    for k in range(12):
        try: W = Worker(A.data); break
        except Exception as ex:
            log(traceback.format_exc())
            if 'locked' in str(ex) and k < 11: time.sleep(10); continue
            out({'ev': 'fatal', 'message': f'AI 大腦 2.0 工人開不起來：{type(ex).__name__}: {ex}'[:300]}); return 3
    out({'ev': 'ready', **W.op_info({})})
    pool = ThreadPoolExecutor(3)
    for line in sys.stdin:
        line = line.strip()
        if not line: continue
        try: r = json.loads(line)
        except Exception: continue
        if r.get('op') == 'quit': break
        pool.submit(W.handle, r)
    return 0


if __name__ == '__main__': sys.exit(main())
