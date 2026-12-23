"""很多畫面時的搜尋速度和記憶體：python3 tbig.py [幾萬張畫面]（真的 768 維）"""
import os, sys, time, shutil, argparse, resource, sqlite3
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'app'))
import numpy as np, PIL.Image, vs_b2_worker as WM
WM.np = np; WM.Image = PIL.Image; WM.A = argparse.Namespace(cpu=True, data='/tmp/b2t/big', bare=False); D = '/tmp/b2t/big'; NF = int(sys.argv[1]) * 10000 if len(sys.argv) > 1 else 1000000
rss = lambda: next(int(x.split()[1]) // 1024 for x in open('/proc/self/status') if x.startswith('RssAnon'))
if not os.path.exists(D + '/brain2.sqlite3'):
    W = WM.Worker(D); rng = np.random.default_rng(1); c = W.db.c; fid = 0; k = 0
    while k < NF:
        n = 1 if fid % 11 else 100; X = rng.standard_normal((n, 768), np.float32); X[:, :40] += rng.standard_normal(40) * 3; X /= np.linalg.norm(X, axis=1, keepdims=True); fid += 1; k += n
        c.execute('INSERT INTO files(id,path,folder,kind,size,mtime,dur,nf,state,t) VALUES(?,?,?,?,1,1e9,60,?,1,?)', (fid, f'/x/{fid}', '/x', 'v' if n > 1 else 'p', n, fid)); c.executemany('INSERT INTO frames(file_id,ts,emb) VALUES(?,?,?)', [(fid, j * 2.0, e.tobytes()) for j, e in enumerate(X.astype(np.float16))])
    W.db.commit(); print('做資料', fid, '檔', k, '張', os.path.getsize(D + '/brain2.sqlite3') >> 20, 'MB')
W = WM.Worker(D); class_ = type('M', (), {'embed_text': lambda s, q: Q}); W.model = lambda a, b: class_(); r0 = rss()
Q = np.frombuffer(W.db.q('SELECT emb FROM frames WHERE id=777')[0][0], np.float16).astype(np.float32); Q /= np.linalg.norm(Q)
for i in range(4): t = time.time(); r = W.op_search({'q': 'x', 'model': 'm'}); print(f"第 {i + 1} 次搜尋 {time.time() - t:.2f} 秒，前 3 名 {[(x['id'], x['score']) for x in r['items'][:3]]}，多用記憶體 {rss() - r0} MB")
t = time.time(); print('op_info', W.op_info({})['frames'], f'{time.time() - t:.2f} 秒')
A = np.concatenate([np.frombuffer(x[0], np.float16).reshape(1, -1) for x in W.db.q('SELECT emb FROM frames ORDER BY id LIMIT 20000')]).astype(np.float32) @ Q; B = W.vx.scores(Q); e = W.vx.E; print('1 byte 跟原本差最多', float(np.abs(A[:e['a'][500]] - B[:e['a'][500]]).max()))
