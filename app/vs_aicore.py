"""V1.5.34 AI 看跳舞的加速版（程式跟 tlm_ai.exe V1.0.6 同一份，算出來的數字一樣，只改「怎麼排工作」）。
用 3060 上已經有的 tlm_sing.exe 當執行環境（test 這個入口會執行指定的 .py），模型用 tlm_ai 資料夾裡的，不用重新下載 1.2 GB；以後改 AI 只要熱更新。
改了什麼：① 解影片、找人、關節、CLIP 各自一條線同時做（以前一張一張輪流等）② 聽節拍跟看畫面同時做 ③ 動作段落一段接一段先解好。

原本的說明：TikLive AI 判斷元件（tlm_ai.exe）：在 3060 本機用顯示卡看影片，幫「精華找跳舞」打分數。完全本地、不連任何雲端 AI。

使用者 12/11：「用本地端的 CLIP…3060 效能這麼高…有沒有更全面的配套…現在偵測動作雖然只要 18 秒，可是就是不準」
「要做完整、做詳細、做仔細，我會小規模先測試」

模型（都放在元件資料夾 models\\，ONNX，用 onnxruntime-directml 跑：任何 DX12 顯示卡都行，不用裝 CUDA）：
  person.onnx   YOLOX-m 找人（V1.0.3 起；原本 tiny）（OpenMMLab RTMPose 專案的 ONNX，Apache-2.0）
  pose.onnx     RTMPose-m 17 個關節點（V1.0.3 起；原本 s）（同上）
  clip.onnx     CLIP ViT-B/32 影像（Xenova 轉的 ONNX）；prompts.json＝打包時先算好的文字向量（跳舞／坐著聊天／分割畫面…）
聲音：自己用 numpy 算音量和節拍（不用模型）。

用法（TikLive 幫手版會叫；也可以手動跑來測）：
  tlm_ai.exe scan --ff ffmpeg.exe --src 影片路徑或網址 --out 結果.json [--win 30-90,400-520] [--ctl ctl.json] [--prog prog.json]
  tlm_ai.exe info                        → 印出元件版本、用的是顯示卡還是 CPU
  tlm_ai.exe selftest --ff ffmpeg.exe    → 自己做一支測試影片跑一遍
結果 JSON（v=1）：
  kf：整支影片每個關鍵格（約每 2 秒）的 t、np（幾個人）、st（主角站著 0～1）、h（主角身高佔畫面比例）、clip 各類分數、e10（每 10 秒平均的 CLIP 向量，fp16 base64，給 TikLive 學你的 👍👎）
  dn：--win 指定的段落每秒 4 張的姿勢：t、mv（手腳動多少，用身高當單位）、st、np
  au：每秒 rms（音量）、bt（節拍有多明顯 0～1）、mu（像不像音樂 0～1）
"""
import base64, json, math, os, queue, re, struct, subprocess, sys, threading, time

VER = '1.0.6'                                                                   # 結果格式跟元件 1.0.6 一樣
FAST = '1.0'
HERE = os.environ.get('TLM_AI_HOME') or os.path.dirname(os.path.abspath(__file__))
MD = os.path.join(HERE, 'models')
NOWIN = 0x08000000 if os.name == 'nt' else 0
FW, FH = 288, 512                                                               # 抽出來的畫面大小（直的 9:16；橫的影片會補黑邊）

import numpy as np


# ---------------- 小工具 ----------------
def jdump(p, o):
    if not p: return
    tp = p + '.tmp'
    with open(tp, 'w', encoding='utf-8') as f: json.dump(o, f, ensure_ascii=False)
    os.replace(tp, p)


class Ctl:
    """TikLive 寫 ctl.json 叫它暫停／取消（3060 玩遊戲、超過上限、ComfyUI 在跑時）；也寫進度給 TikLive 看."""
    def __init__(self, ctl, prog):
        self.ctl = ctl; self.prog = prog; self.t = 0; self.cancel = False; self.stage = ''; self.pct = 0.0

    def check(self):
        if not self.ctl or time.time() - self.t < 1.0: return
        self.t = time.time()
        while True:
            try:
                with open(self.ctl, encoding='utf-8') as f: d = json.load(f)
            except Exception: d = {}
            if d.get('cancel'): self.cancel = True; raise SystemExit(5)
            if not d.get('pause'): return
            self.say(self.stage, self.pct, '暫停中（3060 在忙別的）'); time.sleep(2)

    def say(self, stage, pct, msg=''):
        self.stage = stage; self.pct = pct
        try: jdump(self.prog, {'t': round(time.time(), 1), 'stage': stage, 'pct': round(pct, 1), 'msg': msg})
        except Exception: pass


def ff_dur(ff, src):
    try:
        r = subprocess.run([ff, '-hide_banner', '-i', src], capture_output=True, text=True, errors='replace', timeout=60, creationflags=NOWIN)
        m = re.search(r'Duration:\s*(\d+):(\d+):([\d.]+)', r.stderr)
        if m: return int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))
    except Exception: pass
    return 0.0


def ff_keytimes(ff, src):
    """關鍵格的時間（秒）：用「照抄、不解碼」讀一遍封包（很快），封包沒有 F=0x0 的就是關鍵格.
    （本來用 showinfo 拿時間，但 FFmpeg 的 log 會晚到、跟畫面對不起來 → 改這樣.）"""
    r = subprocess.run([ff, '-hide_banner', '-loglevel', 'error', '-i', src, '-map', '0:v:0', '-c', 'copy', '-f', 'framecrc', '-'],
                       capture_output=True, text=True, errors='replace', timeout=3600, creationflags=NOWIN)
    tb = 1 / 90000.0; T = []
    for ln in r.stdout.splitlines():
        m = re.match(r'#tb 0:\s*(\d+)/(\d+)', ln)
        if m: tb = int(m.group(1)) / int(m.group(2)); continue
        if ln.startswith('#') or not ln.strip(): continue
        f = [x.strip() for x in ln.split(',')]
        if len(f) >= 6 and not any(x.startswith('F=0x0') for x in f[6:]):
            try: T.append(int(f[1]) * tb)
            except Exception: pass
    return sorted(T)


def ff_frames(ff, src, args_in, vf, ctl=None):
    """FFmpeg 解碼 → 一張一張 RGB 陣列（FH×FW×3）；時間由呼叫的人自己算（關鍵格用 ff_keytimes，其他用 fps）."""
    sc = f'scale={FW}:{FH}:force_original_aspect_ratio=decrease,pad={FW}:{FH}:(ow-iw)/2:(oh-ih)/2'
    cmd = [ff, '-hide_banner', '-nostats', '-loglevel', 'error'] + args_in + ['-i', src, '-an', '-sn', '-vf', f'{vf},{sc}', '-fps_mode', 'passthrough', '-pix_fmt', 'rgb24', '-f', 'rawvideo', 'pipe:1']
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL, creationflags=NOWIN)
    n = FW * FH * 3
    try:
        while True:
            b = p.stdout.read(n)
            if not b or len(b) < n: break
            if ctl: ctl.check()
            yield np.frombuffer(b, np.uint8).reshape(FH, FW, 3)
    finally:
        try: p.kill()
        except Exception: pass


def stage(it, fn=None, n=8):
    """流水線的一站：另一條執行緒一直做、做好放進小佇列（最多 n 個），下一站拿；順序不變，出錯／取消照樣往後傳."""
    q = queue.Queue(n); stop = threading.Event(); END = object()
    def put(x):
        while not stop.is_set():
            try: q.put(x, timeout=0.5); return True
            except queue.Full: pass
        return False
    def run():
        try:
            for x in it:
                if not put((0, fn(x) if fn else x)): break
            put((1, END))
        except BaseException as e: put((2, e))
        finally:
            try: it.close()
            except Exception: pass
    threading.Thread(target=run, daemon=True).start()
    try:
        while True:
            k, x = q.get()
            if k == 1: return
            if k == 2: raise x
            yield x
    finally: stop.set()


class Bg:
    """背景先做一件事，要用的時候再拿（出錯在拿的時候才丟出來）."""
    def __init__(self, fn, *a):
        self.r = self.e = None
        def run():
            try: self.r = fn(*a)
            except BaseException as e: self.e = e
        self.t = threading.Thread(target=run, daemon=True); self.t.start()
    def get(self):
        self.t.join()
        if self.e is not None: raise self.e
        return self.r


# ---------------- 模型 ----------------
class Models:
    def __init__(self, cpu=False):
        import onnxruntime as ort
        self.ort = ort
        av = ort.get_available_providers()
        pv = (['DmlExecutionProvider'] if 'DmlExecutionProvider' in av and not cpu else []) + (['CUDAExecutionProvider'] if 'CUDAExecutionProvider' in av and not cpu else []) + ['CPUExecutionProvider']
        dv = os.environ.get('VS_GPU_DML') or ''                                  # SortCut V0.9.12：兩張卡時指定第幾張；沒指定＝跟以前一樣
        if dv.isdigit(): pv = [('DmlExecutionProvider', {'device_id': dv}) if p == 'DmlExecutionProvider' else p for p in pv]
        so = ort.SessionOptions(); so.log_severity_level = 3
        def S(name):
            p = os.path.join(MD, name)
            if not os.path.exists(p): return None
            try: return ort.InferenceSession(p, so, providers=pv)
            except Exception:
                return ort.InferenceSession(p, so, providers=['CPUExecutionProvider'])
        self.det = S('person.onnx'); self.pose = S('pose.onnx'); self.clip = S('clip.onnx'); self.aud = S('audio.onnx'); self.lmk = S('face106.onnx')   # V1.0.4 🎤 AST；V1.0.5 臉部 106 點
        try:
            with open(os.path.join(MD, 'audio_labels.json'), encoding='utf-8') as f: self.AL = json.load(f)
        except Exception: self.AL = None
        self.dev = 'GPU' if pv[0] != 'CPUExecutionProvider' else 'CPU'
        try:
            used = (self.clip or self.det).get_providers()[0]
            self.dev = 'CPU' if used == 'CPUExecutionProvider' else ('GPU(' + used.replace('ExecutionProvider', '') + ')')
        except Exception: pass
        self.P = None
        try:
            with open(os.path.join(MD, 'prompts.json'), encoding='utf-8') as f: self.P = json.load(f)
            self.PK = [k for k in self.P['keys']]
            self.PE = np.asarray(self.P['emb'], np.float32)                     # 每一類的平均文字向量（已正規化）
        except Exception: self.P = None
        if self.clip is not None:
            ci = self.clip.get_inputs()[0]; self.clip_in = ci.name; self.clip_f16 = 'float16' in ci.type
            outs = [o.name for o in self.clip.get_outputs()]
            self.clip_out = 'image_embeds' if 'image_embeds' in outs else outs[0]
        if self.det is not None:
            di = self.det.get_inputs()[0]; self.det_in = di.name; self.det_f16 = 'float16' in di.type
            sh = di.shape; self.det_hw = (int(sh[2]) if isinstance(sh[2], int) else 640, int(sh[3]) if isinstance(sh[3], int) else 640)
        if self.pose is not None:
            pi = self.pose.get_inputs()[0]; self.pose_in = pi.name; self.pose_f16 = 'float16' in pi.type
            sh = pi.shape; self.pose_hw = (int(sh[2]) if isinstance(sh[2], int) else 256, int(sh[3]) if isinstance(sh[3], int) else 192)

    # --- 找人（YOLOX，mmdeploy end2end：輸出 dets [x1,y1,x2,y2,分數]、labels）---
    def det_prep(self, img):
        if self.det is None: return None
        H, W = self.det_hw; h, w = img.shape[:2]; r = min(H / h, W / w)
        nh, nw = int(round(h * r)), int(round(w * r))
        x = np.full((H, W, 3), 114, np.uint8)
        x[:nh, :nw] = _resize(img, nw, nh)
        x = x[:, :, ::-1].transpose(2, 0, 1)[None].astype(np.float16 if self.det_f16 else np.float32)   # BGR、不正規化（YOLOX 的做法）
        return x, r, h, w

    def persons(self, img, pre=None):
        if self.det is None: return []
        x, r, h, w = pre or self.det_prep(img)
        out = self.det.run(None, {self.det_in: x})
        dets = np.asarray(out[0])[0]; labels = np.asarray(out[1])[0] if len(out) > 1 else np.zeros(len(dets))
        R = []
        for d, l in zip(dets, labels):
            if int(l) != 0 or float(d[4]) < 0.35: continue
            x1, y1, x2, y2 = [float(v) / r for v in d[:4]]
            x1 = max(0.0, x1); y1 = max(0.0, y1); x2 = min(float(w), x2); y2 = min(float(h), y2)
            if (x2 - x1) * (y2 - y1) < 0.01 * w * h: continue                   # 太小的（背景裡的人、海報）不算
            R.append((x1, y1, x2, y2, float(d[4])))
        R.sort(key=lambda b: -(b[2] - b[0]) * (b[3] - b[1]) * b[4])
        return R[:4]

    # --- 關節點（RTMPose，SimCC）---
    def keypoints(self, img, box):
        if self.pose is None: return None
        H, W = self.pose_hw
        x1, y1, x2, y2 = box[:4]; cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
        bw, bh = (x2 - x1) * 1.25, (y2 - y1) * 1.25
        if bw / bh > W / H: bh = bw * H / W
        else: bw = bh * W / H
        sx, sy = bw / W, bh / H                                                 # 輸入一格＝原圖幾格
        xs = (np.arange(W) + 0.5) * sx + cx - bw / 2; ys = (np.arange(H) + 0.5) * sy + cy - bh / 2
        xi = np.clip(xs.astype(np.int32), 0, img.shape[1] - 1); yi = np.clip(ys.astype(np.int32), 0, img.shape[0] - 1)
        crop = img[yi][:, xi].astype(np.float32)
        oob = ((xs < 0) | (xs >= img.shape[1]))[None, :] | ((ys < 0) | (ys >= img.shape[0]))[:, None]
        crop[oob] = 0
        crop = (crop - np.array([123.675, 116.28, 103.53], np.float32)) / np.array([58.395, 57.12, 57.375], np.float32)
        x = crop.transpose(2, 0, 1)[None].astype(np.float16 if self.pose_f16 else np.float32)
        out = self.pose.run(None, {self.pose_in: x})
        sxc, syc = np.asarray(out[0], np.float32)[0], np.asarray(out[1], np.float32)[0]   # (K, W*2)、(K, H*2)
        kx = sxc.argmax(1) / (sxc.shape[1] / W); ky = syc.argmax(1) / (syc.shape[1] / H)
        sc = np.minimum(sxc.max(1), syc.max(1))
        px = kx * sx + cx - bw / 2; py = ky * sy + cy - bh / 2
        return np.stack([px, py, sc], 1)                                       # 17×3（原圖座標）

    # --- CLIP ---
    def clip_emb(self, imgs):
        if self.clip is None or not imgs: return None
        X = np.stack([_clip_prep(i) for i in imgs]).astype(np.float16 if self.clip_f16 else np.float32)
        e = np.asarray(self.clip.run([self.clip_out], {self.clip_in: X})[0], np.float32)
        return e / np.maximum(1e-6, np.linalg.norm(e, axis=1, keepdims=True))

    def clip_scores(self, E):
        if E is None or self.P is None: return None
        lg = 100.0 * E @ self.PE.T
        lg -= lg.max(1, keepdims=True); p = np.exp(lg); return p / p.sum(1, keepdims=True)


def _resize(img, nw, nh):
    h, w = img.shape[:2]
    yi = np.clip(((np.arange(nh) + 0.5) * h / nh).astype(np.int32), 0, h - 1); xi = np.clip(((np.arange(nw) + 0.5) * w / nw).astype(np.int32), 0, w - 1)
    return img[yi][:, xi]


def _clip_prep(img):
    """CLIP：補成正方形（直的畫面不要切掉頭腳）→ 224 → 正規化."""
    h, w = img.shape[:2]; s = max(h, w)
    sq = np.zeros((s, s, 3), np.uint8); sq[(s - h) // 2:(s - h) // 2 + h, (s - w) // 2:(s - w) // 2 + w] = img
    x = _resize(sq, 224, 224).astype(np.float32) / 255.0
    x = (x - np.array([0.48145466, 0.4578275, 0.40821073], np.float32)) / np.array([0.26862954, 0.26130258, 0.27577711], np.float32)
    return x.transpose(2, 0, 1)


# ---------------- 姿勢 → 數字 ----------------
L_SH, R_SH, L_HIP, R_HIP, L_KN, R_KN, L_AN, R_AN, L_WR, R_WR, L_EL, R_EL = 5, 6, 11, 12, 13, 14, 15, 16, 9, 10, 7, 8


def pose_feat(M, img, B=None):
    """一張畫面：幾個人、主角（最大的）站著的程度、主角高度比例、關節點（給算動作用，用主角身高正規化）."""
    if B is None: B = M.persons(img)
    o = {'np': len(B), 'st': 0.0, 'h': 0.0, 'kp': None}
    if not B: return o
    b = B[0]; H = img.shape[0]
    o['h'] = round((b[3] - b[1]) / H, 3)
    kp = M.keypoints(img, b)
    if kp is None: return o
    v = kp[:, 2] > 0.3
    # 站著：看得到膝蓋或腳踝、而且髖到膝的垂直距離夠長（坐著時大腿是橫的）
    st = 0.0
    if v[L_HIP] or v[R_HIP]:
        hip_y = np.mean([kp[i, 1] for i in (L_HIP, R_HIP) if v[i]])
        sh_y = np.mean([kp[i, 1] for i in (L_SH, R_SH) if v[i]]) if (v[L_SH] or v[R_SH]) else hip_y - (b[3] - b[1]) * 0.3
        torso = max(1.0, hip_y - sh_y)
        kn = [kp[i, 1] for i in (L_KN, R_KN) if v[i]]
        if kn: st = float(np.clip((np.mean(kn) - hip_y) / torso / 0.8, 0, 1))  # 大腿直的≈軀幹長的 0.8～1 倍；坐著接近 0
        elif any(v[i] for i in (L_AN, R_AN)): st = 0.8
    o['st'] = round(st, 2)
    hh = max(1.0, b[3] - b[1])
    o['kp'] = np.stack([(kp[:, 0] - (b[0] + b[2]) / 2) / hh, (kp[:, 1] - (b[1] + b[3]) / 2) / hh, kp[:, 2]], 1)   # 以主角中心、身高當單位
    o['c'] = ((b[0] + b[2]) / 2 / hh, (b[1] + b[3]) / 2 / hh)
    return o


def motion(prev, cur):
    """兩張之間手腳和身體動了多少（身高當單位）：手腕、手肘、膝蓋、腳踝、髖加上整個人位移."""
    if prev is None or cur is None or prev.get('kp') is None or cur.get('kp') is None: return None
    a, b = prev['kp'], cur['kp']
    ok = (a[:, 2] > 0.3) & (b[:, 2] > 0.3)
    idx = [i for i in (L_WR, R_WR, L_EL, R_EL, L_KN, R_KN, L_AN, R_AN, L_HIP, R_HIP, L_SH, R_SH) if ok[i]]
    if len(idx) < 4: return None
    d = np.hypot(a[idx, 0] - b[idx, 0], a[idx, 1] - b[idx, 1])
    dc = math.hypot(prev['c'][0] - cur['c'][0], prev['c'][1] - cur['c'][1])
    return float(np.median(d) * 0.6 + np.max(d) * 0.2 + dc * 0.2)


def limb_motion(prev, cur):
    """V1.0.2 手腳「相對身體」動了多少（扣掉整個人一起晃：坐辦公椅左右轉、鏡頭晃都不算）：
    以肩膀＋髖的中心當原點，看手腕、手肘、膝蓋、腳踝；回 (手腳, 身體中心) 兩個數字（身高當單位）."""
    if prev is None or cur is None or prev.get('kp') is None or cur.get('kp') is None: return None, None
    a, b = prev['kp'], cur['kp']
    def ctr(k):
        q = [i for i in (L_SH, R_SH, L_HIP, R_HIP) if k[i, 2] > 0.3]
        return (float(np.mean(k[q, 0])), float(np.mean(k[q, 1]))) if len(q) >= 2 else None
    ca, cb = ctr(a), ctr(b)
    if ca is None or cb is None: return None, None
    ok = (a[:, 2] > 0.3) & (b[:, 2] > 0.3)
    idx = [i for i in (L_WR, R_WR, L_EL, R_EL, L_KN, R_KN, L_AN, R_AN) if ok[i]]
    if len(idx) < 2: return None, None
    d = np.hypot((a[idx, 0] - ca[0]) - (b[idx, 0] - cb[0]), (a[idx, 1] - ca[1]) - (b[idx, 1] - cb[1]))
    return float(np.median(d)), float(math.hypot(ca[0] - cb[0] + prev['c'][0] - cur['c'][0], ca[1] - cb[1] + prev['c'][1] - cur['c'][1]))


def merge_win(W, gap=5.0):
    W = sorted(W); o = []
    for a, b in W:
        if o and a <= o[-1][1] + gap: o[-1] = (o[-1][0], max(o[-1][1], b))
        else: o.append((a, b))
    return o


def auto_windows(kf, dur, max_min=60.0):
    """從關鍵格自己挑「可能在跳舞」的段落：主角站著（1～2 個人）或 CLIP 覺得像跳舞；前後各多 8 秒、隔不到 20 秒的併起來、至少 10 秒；
    總長超過 max_min 分鐘就留分數高的."""
    T = kf.get('t') or []; C = (kf.get('clip') or {}).get('dance') or [0.0] * len(T)
    hits = []
    for i, t in enumerate(T):
        st = kf['st'][i] if 1 <= kf['np'][i] <= 2 else 0.0
        sc = max(st, min(1.0, float(C[i]) * 1.6))
        if sc >= 0.5: hits.append((t, sc))
    W = []
    for t, sc in hits:
        if W and t - 8 <= W[-1][1] + 20: W[-1][1] = t + 8; W[-1][2].append(sc)
        else: W.append([max(0.0, t - 8), t + 8, [sc]])
    W = [(a, min(b, dur or b), sum(s) / len(s)) for a, b, s in W if (min(b, dur or b) - a) >= 10]
    W.sort(key=lambda w: -w[2]); o = []; tot = 0.0
    for a, b, sc in W:
        if tot + (b - a) > max_min * 60: continue
        o.append((round(a, 1), round(b, 1))); tot += b - a
    return sorted(o)


# ---------------- 聲音：音量、節拍、像不像音樂 ----------------
def audio_feat(ff, src, dur, ctl):
    SR = 11025; HOP = 256; WIN = 1024
    cmd = [ff, '-hide_banner', '-nostats', '-loglevel', 'error', '-i', src, '-vn', '-ac', '1', '-ar', str(SR), '-f', 's16le', 'pipe:1']
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL, creationflags=NOWIN)
    rms = []; flux = []; flat = []; prev = None; buf = np.zeros(0, np.float32); hann = np.hanning(WIN).astype(np.float32)
    try:
        while True:
            b = p.stdout.read(SR * 2 * 10)
            if not b: break
            x = np.frombuffer(b[:len(b) // 2 * 2], np.int16).astype(np.float32) / 32768.0
            buf = np.concatenate([buf, x])
            n = (len(buf) - WIN) // HOP + 1
            if n <= 0: continue
            idx = np.arange(WIN)[None, :] + HOP * np.arange(n)[:, None]
            fr = buf[idx] * hann
            S = np.abs(np.fft.rfft(fr, axis=1)).astype(np.float32)
            lS = np.log1p(S * 10)
            dS = np.maximum(0, lS - np.concatenate([lS[:1] if prev is None else prev[None], lS[:-1]])); prev = lS[-1].copy(); flux.extend(dS.sum(1).tolist())
            rms.extend(np.sqrt((fr ** 2).mean(1)).tolist())
            g = np.exp(np.log(S[:, 4:200] + 1e-6).mean(1)) / (S[:, 4:200].mean(1) + 1e-6)   # 頻譜平坦度（說話、雜音高；音樂低）
            flat.extend(g.tolist())
            buf = buf[n * HOP:]
            if ctl:
                ctl.check()
    finally:
        try: p.kill()
        except Exception: pass
    fps = SR / HOP; N = int(len(rms) / fps)
    R = np.asarray(rms, np.float32); F = np.asarray(flux, np.float32); G = np.asarray(flat, np.float32)
    o_rms = []; o_bt = []; o_mu = []
    for s in range(N):
        a, b = int(s * fps), int((s + 1) * fps)
        o_rms.append(round(float(R[a:b].mean()) if b > a else 0.0, 4))
        # 節拍：前後 4 秒的起音曲線，自我相關在 0.3～1.0 秒（60～200 BPM）有沒有明顯的峰
        a2, b2 = max(0, int((s - 4) * fps)), min(len(F), int((s + 4) * fps))
        e = F[a2:b2] - F[a2:b2].mean() if b2 - a2 > fps * 3 else None
        bt = 0.0
        if e is not None and e.std() > 1e-6:
            ac = np.correlate(e, e, 'full')[len(e) - 1:]; ac = ac / (ac[0] + 1e-9)
            lo, hi = int(0.3 * fps), int(1.0 * fps)
            if hi < len(ac): bt = float(max(0.0, ac[lo:hi].max()))
        o_bt.append(round(bt, 3))
        o_mu.append(round(float(np.clip(1.0 - G[a:b].mean() * 3, 0, 1)) if b > a else 0.0, 3))
    return {'rms': o_rms, 'bt': o_bt, 'mu': o_mu}


# ---------------- V1.0.4 🎤 唱歌：AST 每 5 秒看 10 秒聲音 → 唱歌／講話／音樂 機率 ----------------
_MELB = None
def _kaldi_fbank(x):
    """16kHz 單聲道 → 128 維 log mel（照 torchaudio kaldi.fbank：25ms／10ms、hanning、預強調 0.97、去直流）."""
    global _MELB
    L = len(x); n = 1 + (L - 400) // 160
    if n <= 0: return np.zeros((0, 128), np.float32)
    idx = np.arange(400)[None, :] + 160 * np.arange(n)[:, None]
    fr = x[idx].astype(np.float64); fr = fr - fr.mean(1, keepdims=True)
    fr = np.concatenate([fr[:, :1] * (1 - 0.97), fr[:, 1:] - 0.97 * fr[:, :-1]], 1)
    fr = fr * np.hanning(400)[None, :]
    sp = np.abs(np.fft.rfft(fr, 512, axis=1)) ** 2
    if _MELB is None:
        mel = lambda f: 1127.0 * np.log(1 + f / 700.0)
        lo, hi = mel(20.0), mel(8000.0); c = np.linspace(lo, hi, 130)
        fm = mel(np.arange(257) * 16000.0 / 512)
        B = np.zeros((128, 257))
        for m in range(128):
            l_, ce, r_ = c[m], c[m + 1], c[m + 2]
            up = (fm - l_) / (ce - l_); dn = (r_ - fm) / (r_ - ce)
            B[m] = np.maximum(0, np.minimum(up, dn))
        B[:, 256] = 0; _MELB = B
    return np.log(np.maximum(sp @ _MELB.T, np.finfo(np.float32).eps)).astype(np.float32)

def sing_feat(M, ff, src, dur, ctl, url=False):
    if not M.aud or not M.AL: return None
    SR = 16000; WIN = 163840; HOP = 5 * SR                                       # 10.24 秒一窗、每 5 秒一次
    cmd = [ff, '-hide_banner', '-nostats', '-loglevel', 'error'] + (['-reconnect', '1'] if url else []) + ['-i', src, '-vn', '-ac', '1', '-ar', str(SR), '-f', 's16le', 'pipe:1']
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL, creationflags=NOWIN)
    nm = M.aud.get_inputs()[0].name; buf = np.zeros(0, np.float32); t = 0.0; P = []
    gs, gp, gm = M.AL['sing'], M.AL['speech'], M.AL['music']
    def run(w, t_):
        fb = _kaldi_fbank(w)[:1024]
        if len(fb) < 1024: fb = np.pad(fb, ((0, 1024 - len(fb)), (0, 0)))
        fb = (fb - (-4.2677393)) / (4.5689974 * 2)
        lg = M.aud.run(None, {nm: fb[None].astype(np.float32)})[0][0]
        pr = 1 / (1 + np.exp(-lg))
        P.append([round(t_, 1), round(float(pr[gs].max()), 3), round(float(pr[gp].max()), 3), round(float(pr[gm].max()), 3)])
    try:
        while True:
            b = p.stdout.read(SR * 2 * 20)
            if not b: break
            buf = np.concatenate([buf, np.frombuffer(b[:len(b) // 2 * 2], np.int16).astype(np.float32) / 32768.0])
            while len(buf) >= WIN:
                run(buf[:WIN], t); buf = buf[HOP:]; t += 5.0
                if ctl: ctl.check(); ctl.say('🎤 聽唱歌', min(99, t / max(1, dur) * 100))
        if len(buf) > SR * 3: run(buf, t)
    finally:
        try: p.kill()
        except Exception: pass
    return {'hop': 5, 'w': 10.24, 'p': P}                                       # p：[開始秒, 唱歌, 講話, 音樂]


# ---------------- V1.0.5 🎤 嘴巴有沒有在動（主播自己唱 vs 背景放原唱） ----------------
def mouth_open(M, img):
    """一張畫面 → 主角嘴巴張開程度（嘴唇上下高度 ÷ 臉寬）；看不到臉 → None."""
    if not M.lmk: return None
    B = M.persons(img)
    if not B: return None
    kp = M.keypoints(img, B[0])
    if kp is None: return None
    v = kp[:, 2] > 0.3
    if not (v[0] and (v[1] or v[2])): return None
    pts = [kp[i, :2] for i in (0, 1, 2) if v[i]]; cx, cy = np.mean(pts, 0)
    s = 0.0
    if v[3] and v[4]: s = abs(kp[3, 0] - kp[4, 0]) * 1.1
    if v[1] and v[2]: s = max(s, abs(kp[1, 0] - kp[2, 0]) * 2.4)
    if s < 16: return None
    side = s * 1.5; x0 = int(cx - side / 2); y0 = int(cy + 0.1 * s - side / 2); sd = int(side)
    H, W = img.shape[:2]; pad = np.zeros((sd, sd, 3), np.uint8)
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + sd), min(H, y0 + sd)
    if xb <= xa or yb <= ya: return None
    pad[ya - y0:yb - y0, xa - x0:xb - x0] = img[ya:yb, xa:xb]
    x = _resize(pad, 192, 192).astype(np.float32).transpose(2, 0, 1)[None]
    o = M.lmk.run(None, {M.lmk.get_inputs()[0].name: x})[0][0].reshape(-1, 2)[:106]
    o = (o + 1) * 96
    fw = float(o[0:33, 0].max() - o[0:33, 0].min())
    if fw < 20: return None
    lip = o[52:72]
    return round(float((lip[:, 1].max() - lip[:, 1].min()) / fw), 4)

def mouth_feat(M, ff, src, sg, ctl, url=False, thr=0.35, maxs=60.0, fps=2.0):
    """唱歌那幾段（sg 每 5 秒的機率 ≥ thr）每段最多看 60 秒、每秒 2 張的嘴巴張開程度 → [[秒, 張開程度或 -1]]."""
    if not M.lmk or not sg or not sg.get('p'): return None
    W = []
    for t, s_, sp, mu in sg['p']:
        if s_ >= thr and s_ >= sp * 0.6:
            if W and t - W[-1][1] <= 10: W[-1][1] = t + 10.24
            else: W.append([t, t + 10.24])
    out = []
    for a, b in [w for w in W if w[1] - w[0] >= 30][:8]:
        d = min(maxs, b - a); a2 = a + max(0.0, (b - a - d) / 2)
        cmd = [ff, '-hide_banner', '-nostats', '-loglevel', 'error', '-ss', f'{a2:.2f}', '-t', f'{d:.2f}'] + (['-reconnect', '1'] if url else []) + ['-i', src, '-an', '-sn',
               '-vf', f'fps={fps},scale=540:960:force_original_aspect_ratio=decrease,pad=540:960:(ow-iw)/2:(oh-ih)/2', '-pix_fmt', 'rgb24', '-f', 'rawvideo', 'pipe:1']
        p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL, creationflags=NOWIN); n = 540 * 960 * 3; k = 0
        try:
            while True:
                bb = p.stdout.read(n)
                if not bb or len(bb) < n: break
                if ctl: ctl.check(); ctl.say('🎤 看嘴巴', 99)
                try: mo = mouth_open(M, np.frombuffer(bb, np.uint8).reshape(960, 540, 3))
                except Exception: mo = None
                out.append([round(a2 + k / fps, 1), -1 if mo is None else mo]); k += 1
        finally:
            try: p.kill()
            except Exception: pass
    return out


# ---------------- 主流程 ----------------
def scan(a):
    ctl = Ctl(a.ctl, a.prog); t0 = time.time()
    ctl.say('準備', 0)
    M = Models(cpu=a.cpu)
    dur = ff_dur(a.ff, a.src) or float(a.dur or 0)
    out = {'v': 1, 'ver': VER, 'dev': M.dev, 'dur': round(dur, 1), 'src': os.path.basename(a.src) if not re.match(r'https?://', a.src) else 'url'}
    # 1) 整支的關鍵格：找人、站著、CLIP（本機檔：只解關鍵格；網址：整支解、每 kf_step 秒一張，360P 很輕）
    url = bool(re.match(r'https?://', a.src))
    hw = [] if a.cpu else ['-hwaccel', 'auto']
    if url:
        kin = ['-reconnect', '1', '-reconnect_streamed', '1', '-reconnect_delay_max', '10'] + hw; kvf = f'fps=1/{a.kf_step}'; KTS = None
    else:
        ctl.say('找關鍵格', 0); KTS = Bg(ff_keytimes, a.ff, a.src)
        kin = ['-skip_frame', 'nokey'] + hw; kvf = 'null'
    AU = Bg(audio_feat, a.ff, a.src, dur, ctl) if not a.no_audio else None         # 聽節拍：一開始就在旁邊做
    KT, KN, KS, KH, EB = [], [], [], [], []; batch = []; FU = []; CQ = queue.Queue(3); ER = []
    def clip_run():                                                             # CLIP 自己一條線
        while True:
            b = CQ.get()
            if b is None: return
            try:
                if not ER: FU.append(M.clip_emb(b))
            except BaseException as e: ER.append(e)
    ct = threading.Thread(target=clip_run, daemon=True); ct.start()
    def flush():
        if batch: CQ.put(list(batch)); batch.clear()
    def src_kf():
        last = -99.0; kts = KTS.get() if KTS is not None else None
        for i, img in enumerate(ff_frames(a.ff, a.src, kin, kvf, ctl)):
            if kts is None: t = i * a.kf_step + a.kf_step / 2
            elif i < len(kts): t = kts[i]
            else: break
            if t - last < a.kf_step * 0.8: continue                             # 關鍵格太密（有的 1 秒一個）就跳過一些
            last = t; yield t, img
    def line(it):                                                               # 解影片 → 準備 → 找人，各自一條線；這邊接著做關節
        x = stage(it, lambda z: z + (M.det_prep(z[-1]),), 12)
        return stage(x, lambda z: z[:-1] + (M.persons(z[-2], z[-1]),), 12)
    for t, img, B in line(src_kf()):
        pf = pose_feat(M, img, B)
        KT.append(round(t, 2)); KN.append(pf['np']); KS.append(pf['st']); KH.append(pf['h'])
        batch.append(img)
        if len(batch) >= 16: flush()
        ctl.say('看關鍵畫面', min(99, t / max(1, dur) * 100))
    flush(); CQ.put(None); ct.join()
    if ER: raise ER[0]
    for E in FU:
        if E is not None: EB.extend(E)
    kf = {'t': KT, 'np': KN, 'st': KS, 'h': KH}
    if EB:
        E = np.asarray(EB, np.float32); P = M.clip_scores(E)
        if P is not None:
            kf['clip'] = {k: [round(float(v), 3) for v in P[:, i]] for i, k in enumerate(M.PK)}
        # 每 10 秒平均一個向量（給 TikLive 學 👍👎）
        bk = {}
        for t, e in zip(KT, E): bk.setdefault(int(t // 10), []).append(e)
        ks = sorted(bk); EM = np.stack([np.mean(bk[k], 0) for k in ks]); EM /= np.maximum(1e-6, np.linalg.norm(EM, axis=1, keepdims=True))
        kf['e10'] = {'k': ks, 'd': base64.b64encode(EM.astype(np.float16).tobytes()).decode()}
    out['kf'] = kf
    # 2) 指定的段落（--win）＋自己從關鍵格挑的（--auto-win：站著、或 CLIP 覺得像跳舞）：每秒 4 張看手腳動作
    W = []
    for s in (a.win or '').split(','):
        m = re.match(r'^\s*([\d.]+)-([\d.]+)\s*$', s)
        if m and float(m.group(2)) > float(m.group(1)): W.append((float(m.group(1)), float(m.group(2))))
    if a.auto_win:
        aw = auto_windows(kf, dur, a.auto_max)
        out['aw'] = aw; W = merge_win(W + aw)
    DN = []; tot = sum(b - a_ for a_, b in W) or 1; done = 0.0
    def src_dn():                                                               # 一段接一段連著解，前一段還在算、下一段已經在解了
        for w, (wa, wb) in enumerate(W):
            din = ['-ss', f'{wa:.2f}'] + hw
            if url: din = ['-reconnect', '1', '-reconnect_streamed', '1'] + din
            for k, img in enumerate(ff_frames(a.ff, a.src, din + ['-t', f'{wb - wa:.2f}'], f'fps={a.dense}', ctl)): yield w, k, img
    DN = [{'a': wa, 'b': wb, 't': [], 'mv': [], 'st': [], 'np': [], 'ml': [], 'mt': []} for wa, wb in W]; DO = [0.0]
    for wa, wb in W: DO.append(DO[-1] + wb - wa)
    prev = None; cw = -1
    for w, k, img, B in line(src_dn()):
        if w != cw: cw = w; prev = None
        o = DN[w]; t = k / a.dense
        pf = pose_feat(M, img, B); mv = motion(prev, pf); ml, mt = limb_motion(prev, pf); prev = pf if pf.get('kp') is not None else prev
        o['t'].append(round(o['a'] + t, 2)); o['mv'].append(None if mv is None else round(mv, 4)); o['st'].append(pf['st']); o['np'].append(pf['np'])
        o['ml'].append(None if ml is None else round(ml, 4)); o['mt'].append(None if mt is None else round(mt, 4))
        ctl.say('看段落動作', min(99, (DO[w] + t) / tot * 100))
    out['dn'] = DN
    # 3) 聲音
    if getattr(a, 'sing', False):                                               # V1.0.4 🎤 有勾唱歌的主播才聽
        try: out['sg'] = sing_feat(M, a.ff, a.src, dur, ctl, url)
        except Exception as e: out['sg_err'] = str(e)[:200]
        try: out['mo'] = mouth_feat(M, a.ff, a.src, out.get('sg'), ctl, url)    # V1.0.5 唱歌那幾段看嘴巴
        except Exception as e: out['mo_err'] = str(e)[:200]
    if not a.no_audio:
        try: out['au'] = AU.get()
        except Exception as ex: out['au_err'] = str(ex)[:200]
    # 4) 小圖（YouTube 那種沒有影片檔的，卡片封面用）
    if a.thumbs:
        TH = {}
        tl = [str(round((wa + wb) / 2, 1)) for wa, wb in W] if a.thumbs == 'auto' else a.thumbs.split(',')   # auto＝每個段落的中間
        for x in tl[:60]:
            try: tt = float(x)
            except Exception: continue
            try:
                r_ = subprocess.run([a.ff, '-hide_banner', '-loglevel', 'error', '-ss', f'{tt:.2f}'] + (['-reconnect', '1'] if url else []) + ['-i', a.src, '-frames:v', '1',
                                     '-vf', 'scale=270:-2', '-q:v', '5', '-f', 'image2', '-c:v', 'mjpeg', 'pipe:1'], capture_output=True, timeout=120, creationflags=NOWIN)
                if r_.stdout[:2] == b'\xff\xd8': TH[str(x)] = base64.b64encode(r_.stdout).decode()
            except Exception: pass
        out['th'] = TH
    out['secs'] = round(time.time() - t0, 1); out['fast'] = FAST
    jdump(a.out, out); ctl.say('做完', 100)
    return 0


class NS:
    def __init__(self, **k): self.__dict__.update(k)


def main(argv):
    """只留 scan（其他用原本的 tlm_ai.exe）；自己拆參數，不用 argparse（執行環境裡不一定有）."""
    a = NS(cmd=argv[0], ff='', src='', out='', win='', ctl='', prog='', kf_step=2.0, dense=4.0, cpu=False, no_audio=False, dur=0.0, sing=False, auto_win=False, auto_max=60.0, thumbs='')
    i = 1
    while i < len(argv):
        k = argv[i].lstrip('-').replace('-', '_')
        if not hasattr(a, k): raise ValueError('不認得 ' + argv[i])
        v = getattr(a, k)
        if isinstance(v, bool): setattr(a, k, True); i += 1
        else: setattr(a, k, float(argv[i + 1]) if isinstance(v, float) else argv[i + 1]); i += 2
    return scan(a)


def _entry():
    try: rc = main(json.loads(os.environ['TLM_AI_ARGS'])) or 0
    except SystemExit as e: rc = int(e.code or 0) if not isinstance(e.code, str) else 1
    except BaseException as ex:
        sys.stderr.write(json.dumps({'ok': False, 'err': f'{type(ex).__name__}: {ex}'}, ensure_ascii=False)); rc = 1
    try: sys.stdout.flush(); sys.stderr.flush()
    except Exception: pass
    os._exit(rc)


if os.environ.get('TLM_AI_ARGS'): _entry()                                      # tlm_sing.exe test aicore.py：載入就執行，做完直接結束
