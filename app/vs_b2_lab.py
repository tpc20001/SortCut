"""🧪 AI 大腦分析：工人這一端（V0.8.99）. 跑在 AI 元件的 Python 裡，由 vs_b2_worker 每次開跑時重新載入（改這個檔不用重開工人）.

同一個測試資料夾，用好幾種「做法」（模型＋抽畫面方式）各跑一遍：量速度、記每張畫面的特徵，再用同一批考題（要找的字）看各自找到什麼。
完全不碰正式的索引（brain2.sqlite3）：結果放在 Data/ai2/lab/<這次的編號>/。每次都重新算，不拿以前的來抄。
"""
import os, io, json, time, traceback
from concurrent.futures import ThreadPoolExecutor

TOP = 12; MAX_P = 3000; MAX_V = 300; WARM = 6e9                                  # 前 12 名；最多拿幾張照片、幾支影片；先讀過一遍的上限


def save(d, name, o):
    f = os.path.join(d, name); t = f + '.tmp'
    with open(t, 'w', encoding='utf-8') as h: json.dump(o, h, ensure_ascii=False)
    os.replace(t, f)


def pick(L, n):
    """太多時平均挑（照路徑排好、每隔幾個拿一個），不要只拿前面的."""
    return L if len(L) <= n else [L[int(i * len(L) / n)] for i in range(n)]


def listing(root, pext, vext, skip):
    P = []; V = []
    for d, ds, fs in os.walk(root):
        ds[:] = sorted(x for x in ds if not x.startswith(('.', '$')) and x.lower() not in skip)
        for n in sorted(fs):
            e = os.path.splitext(n)[1].lower(); k = 'p' if e in pext else 'v' if e in vext else ''
            if not k: continue
            fp = os.path.join(d, n)
            try: z = os.path.getsize(fp)
            except OSError: continue
            (P if k == 'p' else V).append({'p': fp, 'k': k, 'z': z})
    return P, V


class Lab:
    def __init__(self, W, r, B):
        self.W = W; self.r = r; self.B = B; self.np = B.np; self.Image = B.Image; self.d = str(r['out']); self.t_ev = 0
        self.ev = {'ev': 'lab', 'run': True, 'id': r['rid'], 'what': r.get('what') or 'run', 'msg': '準備中', 'k': 0, 'n': 0, 'i': 0, 'm': 0, 'end': ''}

    def say(self, force=False, **kw):
        self.ev.update(kw)
        if force or time.time() - self.t_ev > 0.7: self.t_ev = time.time(); self.B.out(dict(self.ev))

    def stop(self): return bool(self.W.stop_lab)

    def check(self):
        if self.stop(): raise InterruptedError('停了')

    def model(self, mdata, name, keep):
        """載入這個做法的模型；其他的先從記憶體放掉（正式索引在用的那個留著）."""
        self.W.v1(); M = self.W.models
        if M is not None and M.data == mdata:
            with M.lock:
                for k in [k for k in M.m if k != name and k != keep]: M.m.pop(k, None)
        return self.W.model(mdata, name)

    # ------------------------------------------------------------ 一種做法跑完整個資料夾
    def one(self, w, F, S):
        np = self.np; r = self.r; V1 = self.W.v1(); name = w['model']; wf = dict(w.get('wf') or {})
        t = time.time(); M = self.model(r['mdata'], name, r.get('keep')); S['load'] = round(time.time() - t, 1); S['dev'] = self.W.dev_of(M)
        if wf.get('fit'): wf['fit'] = int(getattr(M, 'size', 224))
        size = max(getattr(M, 'size', 224) * 2, 384)
        self.W.embed(M, [self.Image.new('RGB', (64, 64), (90, 90, 90))])         # 暖身一次：第一張特別慢，不算進速度
        B_ = max(1, int(w.get('batch') or 32)); idx = []; tss = []; E = []; bad = S['bad'] = []; info = {}
        P = [i for i, f in enumerate(F) if f['k'] == 'p']; V = [i for i, f in enumerate(F) if f['k'] == 'v']; m = len(F); done = 0

        def load(i):
            t_ = time.time()
            try: im, _w, _h = V1.load_image(F[i]['p'], size); return i, im, '', time.time() - t_
            except Exception as ex: return i, None, f'{type(ex).__name__}: {ex}'[:160], time.time() - t_
        t0 = time.time()
        with ThreadPoolExecutor(4) as ex_:                                       # 照片
            for a in range(0, len(P), B_):
                self.check(); R = list(ex_.map(load, P[a:a + B_])); S['t_read'] += sum(x[3] for x in R); ok = [x for x in R if x[1] is not None]
                bad += [[x[0], x[2]] for x in R if x[1] is None]
                if ok:
                    t_ = time.time(); X = np.asarray(self.W.embed(M, [x[1] for x in ok]), dtype=np.float16); S['t_emb_p'] += time.time() - t_
                    E.append(X); idx += [x[0] for x in ok]; tss += [0.0] * len(ok); S['np'] += len(ok)
                done += len(R); self.say(i=done, m=m, cur=os.path.basename(F[P[min(len(P), a + B_) - 1]]['p']))
        S['wall_p'] = round(time.time() - t0, 2); t0 = time.time()
        par = max(1, min(6, int(w.get('par') or 0) or (getattr(self.W, 'vpar', 0) or max(1, min(3, (os.cpu_count() or 4) // 4)))) + int(wf.get('parx') or 0))

        def ext(i):
            t_ = time.time(); fb = {}
            try: Fr, dur, _s = self.W.vframes(F[i]['p'], r['ff'], r['ffprobe'], stop=self.stop, wf=wf, info=fb); return Fr, dur, '', time.time() - t_, fb
            except InterruptedError: raise
            except self.B.SysErr: raise
            except Exception as ex: return None, 0, f'{type(ex).__name__}: {ex}'[:160], time.time() - t_, fb
        ex_ = ThreadPoolExecutor(par + 1); fut = {}
        try:                                                                     # 影片：抽畫面在背景先抽好，這邊只算
            for k, i in enumerate(V):
                self.check()
                for j in range(k, min(len(V), k + 1 + par)):
                    if V[j] not in fut: fut[V[j]] = ex_.submit(ext, V[j])
                self.say(i=done, m=m, cur=os.path.basename(F[i]['p']))
                Fr, dur, er, sec, fb = fut.pop(i).result(); S['t_ext'] += sec; S['fb'] += int(fb.get('fb') or 0) > 0
                done += 1
                if Fr is None: bad.append([i, er]); continue
                t_ = time.time()
                for a in range(0, len(Fr), B_):
                    self.check(); E.append(np.asarray(self.W.embed(M, [self.Image.open(io.BytesIO(j)).convert('RGB') for _, j in Fr[a:a + B_]]), dtype=np.float16))
                S['t_emb_v'] += time.time() - t_; idx += [i] * len(Fr); tss += [x[0] for x in Fr]; S['nv'] += 1; S['nfr'] += len(Fr); S['vsec'] += float(dur or 0)
        finally: ex_.shutdown(wait=False, cancel_futures=True)
        S['wall_v'] = round(time.time() - t0, 2); S['wall'] = round(S['wall_p'] + S['wall_v'], 2); S['dev'] = self.W.dev_of(M)
        for k in ('t_read', 't_emb_p', 't_ext', 't_emb_v', 'vsec'): S[k] = round(S[k], 2)
        X = np.concatenate(E) if E else np.zeros((0, 1), np.float16)
        np.savez(os.path.join(self.d, w['id'] + '.npz'), emb=X, idx=np.asarray(idx, np.int32), ts=np.asarray(tss, np.float32))
        return M

    def sim(self, w0, w):
        """跟標準做法像不像：標準的每一張畫面，在這個做法的同一支影片、前後 12 秒內，有沒有一張幾乎一樣（≥ 0.9）的 → 有的比例."""
        np = self.np; A = np.load(os.path.join(self.d, w0['id'] + '.npz')); B_ = np.load(os.path.join(self.d, w['id'] + '.npz')); ia, ib = A['idx'], B_['idx']; ok = n = 0
        for i in np.unique(ia):
            a = ia == i; b = ib == i; n += int(a.sum())
            if not b.any(): continue
            s = A['emb'][a].astype(np.float32) @ B_['emb'][b].astype(np.float32).T; s[np.abs(A['ts'][a][:, None] - B_['ts'][b][None]) > 12] = -1; ok += int((s.max(1) >= 0.9).sum())
        return round(ok / n, 3) if n else None

    # ------------------------------------------------------------ 考試：每個要找的字，這個做法的前 12 名
    def exam(self, w, M, qs, T):
        np = self.np; Z = np.load(os.path.join(self.d, w['id'] + '.npz')); X = Z['emb'].astype(np.float32); idx = Z['idx']; ts = Z['ts']
        for q in qs:
            self.check()
            if q in T: continue
            if not len(X): T[q] = []; continue
            s = X @ np.asarray(M.embed_text(q), np.float32); seen = set(); L = []
            for j in np.argsort(-s):
                i = int(idx[j])
                if i in seen: continue
                seen.add(i); L.append([i, round(float(ts[j]), 1), round(float(s[j]), 4)])   # 一個檔案只算最像的那張畫面
                if len(L) >= TOP: break
            T[q] = L

    def go(self):
        r = self.r; W = self.W; end = 'done'; why = ''
        try:
            os.makedirs(self.d, exist_ok=True); fn = os.path.join(self.d, 'run.json')
            W.lab_hold(True); self.say(True, msg='等正式的建索引停在下一個檔案…')
            t_ = time.time()
            while W.index_busy() and time.time() - t_ < 180: self.check(); time.sleep(0.3)
            if self.ev['what'] == 'exam': O = json.load(open(fn, encoding='utf-8'))   # 只加考題：畫面特徵都在，只要算字
            else:
                self.say(True, msg='看資料夾裡有什麼…')
                P, V = listing(r['dir'], tuple(r['pext']), tuple(r['vext']), set(r.get('skip') or [])); a, b = len(P), len(V); P = [] if r.get('kind') == 's' else pick(P, MAX_P); V = pick(V, MAX_V); F = P + V   # 比抽畫面的做法：只看影片（照片都一樣）
                if not F: raise ValueError('這個資料夾裡沒有' + ('影片' if r.get('kind') == 's' else '照片、影片'))
                O = {'id': r['rid'], 't': time.time(), 'kind': r.get('kind') or 'm', 'dir': r['dir'], 'files': F, 'all_p': a, 'all_v': b, 'wfs': [], 'tops': {}, 'qs': r['qs'], 'busy': r.get('busy') or '', 'end': ''}
                save(self.d, 'run.json', O); z = 0
                for i, f in enumerate(F):                                        # 先全部讀過一遍：不然第一種做法要等硬碟、後面的都從記憶體拿，速度比不準
                    self.check(); self.say(msg='先把檔案讀過一遍（這樣每種做法比速度才公平）', i=i, m=len(F))
                    if z + f['z'] > WARM: continue
                    try:
                        with open(f['p'], 'rb') as h:
                            while h.read(4 << 20):
                                if self.stop(): break
                        z += f['z']
                    except OSError: pass
                O['warm'] = z >= sum(f['z'] for f in F) * 0.98
            WF = r['wfs']; self.ev['n'] = len(WF)
            for k, w in enumerate(WF):
                self.check(); self.say(True, k=k + 1, i=0, m=0, wid=w['id'], msg=f"第 {k + 1}／{len(WF)} 種：{w['name']}")
                S = next((x for x in O['wfs'] if x['id'] == w['id']), None)
                try:
                    if self.ev['what'] == 'exam':
                        if not S or S.get('st') != 'done': continue
                        M = self.model(r['mdata'], w['model'], r.get('keep'))
                    else:
                        S = dict(w, st='run', np=0, nv=0, nfr=0, vsec=0.0, t_read=0.0, t_emb_p=0.0, t_ext=0.0, t_emb_v=0.0, fb=0, bad=[]); O['wfs'].append(S)
                        M = self.one(w, O['files'], S); S['st'] = 'done'
                        self.B.log(f"AI 大腦分析 {w['name']}：全部 {S['wall']} 秒（照片 {S['np']} 張 {S['wall_p']} 秒〔讀 {S['t_read']}、算 {S['t_emb_p']}〕，影片 {S['nv']} 支 {S['wall_v']} 秒〔抽 {S['t_ext']}、算 {S['t_emb_v']}，{S['nfr']} 張畫面〕），載入模型 {S['load']} 秒，讀不開 {len(S['bad'])}，退回原本抽法 {S['fb']}，{S['dev']}")
                    self.say(True, msg=f"第 {k + 1}／{len(WF)} 種：{w['name']}・考試中"); self.exam(w, M, r['qs'], O['tops'].setdefault(w['id'], {}))
                    if O.get('kind') == 's' and self.ev['what'] != 'exam' and w is not WF[0] and O['wfs'][0].get('st') == 'done': S['sim'] = self.sim(WF[0], w)
                except InterruptedError:
                    if S and S.get('st') == 'run': S['st'] = 'stop'
                    raise
                except Exception as ex:                                         # 這一種跑不動：記下來，換下一種
                    self.B.log(traceback.format_exc())
                    if S is not None and S.get('st') != 'done': S['st'] = 'err'
                    if S is not None: S['err'] = f'{type(ex).__name__}: {ex}'[:200]
                    if not os.path.isdir(r['dir']): raise ValueError('測試資料夾不見了（硬碟沒接上？）')
                O['qs'] = r['qs']; save(self.d, 'run.json', O)
        except InterruptedError: end = 'stopped'; why = '你按了停'
        except Exception as ex: self.B.log(traceback.format_exc()); end = 'error'; why = (str(ex) if isinstance(ex, ValueError) else f'{type(ex).__name__}: {ex}')[:200]
        try:
            O['end'] = end; O['why'] = why; O['t1'] = time.time(); save(self.d, 'run.json', O)
        except Exception: pass
        try:
            if W.models is not None:
                with W.models.lock:
                    for k in [k for k in W.models.m if k != r.get('keep')]: W.models.m.pop(k, None)
        except Exception: pass
        W.lab_hold(False)
        self.say(True, run=False, end=end, why=why, msg={'done': '跑完了', 'stopped': '停了', 'error': '出錯：' + why}[end])


def run(W, r, B): Lab(W, r, B).go()
