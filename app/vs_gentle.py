"""🐢 慢慢搬（V0.9.21，照試算表「共用規則」第 3 條）：SortCut 裡所有「搬檔、複製、大量寫檔」都走這裡，不准用最快速度衝.

一塊一塊寫（4 MB）、寫一段歇一段、有速度上限（效能調度給的更低就照它的）；每 3 秒看一次整台 CPU 和來源、目的、系統碟：忙就先停一下；
一塊寫太久＝硬碟撐不住 → 馬上歇、上限砍半再試；看不到用量 → 用很慢的速度. 每 64 MB 真的寫進硬碟一次（不佔一堆記憶體）.
"""
import ctypes
import os
import shutil
import subprocess
import sys
import threading
import time

CH = 4 << 20
CAP = 60.0                                                                       # 平常最快幾 MB/s（使用者設的、效能調度給的更低就照低的）
CAP60 = 10.0                                                                     # 1060 要錄影：最多這麼快
BLIND = 10.0                                                                     # 看不到用量的時候
TKD = ('tiklive 工作暫存', 'tiklive 舊帳號暫存')                                  # V0.9.23 TikLive 自己的暫存資料夾（看完它自己會刪）：SortCut 不掃、不搬、不轉（試算表「對接」TikLive V1.6.20）


def tkd(p):
    """這個路徑是不是（在）TikLive 的暫存資料夾裡."""
    return any(x.strip().lower() in TKD for x in str(p or '').replace('/', '\\').split('\\'))


def load(paths=(), own=True):
    """(整台 CPU %（own=False＝扣掉 SortCut 自己用的）, 這幾顆＋系統碟最忙的 %)；看不到的是 None. 只看記憶體裡量好的數字."""
    try:
        Y = sys.modules.get('vs_yield'); y = Y.get() if Y is not None else None; s = getattr(y, 'sample', None) or {}; D = s.get('disk') or {}
        L = {str(p)[:1].upper() for p in paths if str(p)[1:2] == ':'} | {(os.environ.get('SystemDrive') or 'C')[:1].upper()}
        V = [float(v) for k, v in D.items() if str(k)[:1].upper() in L]
        c = s.get('cpu'); return (c if own or c is None else max(0.0, float(c) - float(s.get('cpu_vs') or 0))), max(V) if V else None
    except Exception: return None, None


def _disp():
    """效能調度給搬檔的上限（MB/s；0＝沒限）、這台是不是 1060."""
    try: C = sys.modules.get('vs_sched'); return (C.limit('xfer'), C.S.get('me') == '1060') if C is not None else (0, False)
    except Exception: return 0, False


class Pace:
    """cap：最快幾 MB/s，可以給函式（拉桿拉了馬上照新的）；auto：自己會跑的（沒人在等）→ 忙的門檻更低."""

    def __init__(self, paths=(), cap=CAP, auto=False, stop=None, most=60.0):
        self.paths = [str(p) for p in paths]; self.capf = cap; self.auto = auto; self.stop = stop or (lambda: False)
        self.cut = 1.0; self.owe = 0.0; self.t = 0.0; self.slow = 0; self.most = most; self.note = ''

    def cap(self):
        c = float((self.capf() if callable(self.capf) else self.capf) or CAP); d, m60 = _disp()
        if d: c = min(c, d)
        if m60: c = min(c, CAP60)
        if self.blind: c = min(c, BLIND)
        return max(1.0, c * self.cut)

    blind = False

    def _nap(self, s):
        e = time.time() + s
        while time.time() < e and not self.stop(): time.sleep(max(0.0, min(0.2, e - time.time())))

    def busy(self):
        c, d = load(self.paths, self.auto); self.blind = c is None and d is None
        if c is not None and float(c) >= (60 if self.auto else 92): return f'電腦很忙（CPU {float(c):.0f}%）'
        if d is not None and d >= (40 if self.auto else 90): return f'硬碟很忙（{d:.0f}%）'
        return ''

    def wait(self):
        """開始前、途中每 3 秒：忙就先停（最多停 most 秒，之後用很慢的速度做，不會永遠卡住）. 回傳 False＝被叫停."""
        now = time.time()
        if now - self.t >= 3:
            w = self.busy(); t0 = now
            while w and not self.stop() and time.time() - t0 < self.most: self.note = '⏳ ' + w + '，先停一下'; self._nap(2.5); w = self.busy()
            self.note = ''; self.t = time.time(); self.cut = max(0.1, self.cut * 0.5) if w else min(1.0, self.cut * 1.1)
        return not self.stop()

    def did(self, n, dt):
        """剛讀寫了 n 位元組、花了 dt 秒 → 該歇多久就歇多久."""
        self.slow = self.slow + 1 if dt > 1.5 else 0
        if dt > 1.5: self.cut = max(0.1, self.cut * 0.5); self._nap(min(30.0, 5.0 * self.slow))      # 硬碟明顯變慢：馬上停、休息、再試
        z = self.owe + max(dt * (3.0 if self.auto else 0.3), n / (self.cap() * 1e6) - dt)
        if z < 0.02: self.owe = z; return                                       # 小檔：湊到 20 毫秒再一起歇
        self.owe = 0.0; self._nap(min(z, 8.0))


def data(src, dst, P, prog=None):
    """只複製內容（dst 由呼叫的人給暫存檔名）；被叫停 → InterruptedError. 回傳幾位元組."""
    got = last = 0
    if not P.wait(): raise InterruptedError('停止')
    with open(src, 'rb', buffering=0) as fi, open(dst, 'wb', buffering=0) as fo:
        while True:
            t = time.time(); b = fi.read(CH)
            if not b: break
            fo.write(b); got += len(b)
            if got - last >= (64 << 20): os.fsync(fo.fileno()); last = got
            P.did(len(b), time.time() - t)
            if prog: prog(got)
            if not P.wait(): raise InterruptedError('停止')
        if got > CH: os.fsync(fo.fileno())
    return got


def copy2(src, dst, P=None, prog=None):
    """跟 shutil.copy2 一樣（連時間），只是慢慢來；先寫暫存檔，完整了才換上."""
    src, dst = str(src), str(dst)
    if os.path.isdir(dst): dst = os.path.join(dst, os.path.basename(src))
    P = P or Pace((src, dst)); tmp = dst + '.vsg'
    try:
        n = data(src, tmp, P, prog)
        if n != os.path.getsize(src): raise IOError('複製後大小不一樣')
        try: shutil.copystat(src, tmp)
        except OSError: pass
        os.replace(tmp, dst); return dst
    except BaseException:
        try: os.remove(tmp)
        except OSError: pass
        raise


def copytree(src, dst, P=None, **kw):
    P = P or Pace((src, dst)); return shutil.copytree(str(src), str(dst), copy_function=lambda a, b, **_k: copy2(a, b, P), **kw)


def move(src, dst, P=None):
    """同一顆硬碟＝改位置（一下就好）；不同顆＝慢慢複製、確定完整才刪原檔."""
    try: os.rename(src, dst); return dst
    except OSError: pass
    copy2(src, dst, P)
    if os.path.getsize(src) != os.path.getsize(dst): raise IOError('複製後大小不一樣，原檔留著')
    os.remove(src); return dst


def rmtree(p, P=None):
    """清很多小檔：刪 50 個歇一下."""
    n = 0
    for d, ds, fs in os.walk(str(p), topdown=False):
        for f in fs:
            try: os.remove(os.path.join(d, f))
            except OSError: pass
            n += 1
            if n % 50 == 0: time.sleep(0.05)
        for x in ds:
            try: os.rmdir(os.path.join(d, x))
            except OSError: pass
    try: os.rmdir(str(p))
    except OSError: shutil.rmtree(str(p), ignore_errors=True)


class _IOC(ctypes.Structure): _fields_ = [(n, ctypes.c_ulonglong) for n in ('ro', 'wo', 'oo', 'rb', 'wb', 'ob')]


def _io(pid):
    """這個程式到現在讀寫了幾位元組（讀寫取大的）；問不到 → None."""
    try:
        if os.name != 'nt':
            t = dict(x.split(': ') for x in open(f'/proc/{pid}/io').read().split('\n') if ': ' in x); return max(int(t['rchar']), int(t['wchar']))
        k = ctypes.windll.kernel32; k.OpenProcess.restype = ctypes.c_void_p; h = k.OpenProcess(0x1000, False, int(pid))
        if not h: return None
        try: c = _IOC(); return max(c.rb, c.wb) if k.GetProcessIoCounters(ctypes.c_void_p(h), ctypes.byref(c)) else None
        finally: k.CloseHandle(ctypes.c_void_p(h))
    except Exception: return None


def _halt(pid, on):
    """讓那個程式停在原地（on）／接著跑."""
    try:
        if os.name != 'nt': import signal; os.kill(pid, signal.SIGSTOP if on else signal.SIGCONT); return True
        k = ctypes.windll.kernel32; k.OpenProcess.restype = ctypes.c_void_p; h = k.OpenProcess(0x0800, False, int(pid))
        if not h: return False
        try: n = ctypes.windll.ntdll; return (n.NtSuspendProcess if on else n.NtResumeProcess)(ctypes.c_void_p(h)) == 0
        finally: k.CloseHandle(ctypes.c_void_p(h))
    except Exception: return False


def tame(p, paths=(), cap=CAP):
    """FFmpeg 不重壓、直接剪／接的時候會用最快速度衝硬碟 → 看著它：超過上限就讓它停一下再跑（最多停 3 秒一次，不會卡住）.
    （不用 -readrate：FFmpeg 8.1 的會慢到約 2 倍速.）"""
    def go():
        P = Pace(paths, cap, most=20.0, stop=lambda: p.poll() is not None); t0 = time.time(); a = _io(p.pid) or 0
        while p.poll() is None:
            time.sleep(0.04); b = _io(p.pid)
            if b is None: continue
            z = (b - a) / (P.cap() * 1e6) - (time.time() - t0)
            if time.time() - P.t > 3: P.t = time.time(); z = max(z, 2.0) if P.busy() else z
            if z > 0.05 and _halt(p.pid, True):
                try: time.sleep(min(z, 3.0))
                finally: _halt(p.pid, False)
            if time.time() - t0 > 5 and z <= 0: t0 = time.time(); a = b            # 只看最近這一段：之前慢的不能拿來抵
    threading.Thread(target=go, name='VsTame', daemon=True).start(); return p


def run(cmd, timeout=60, paths=(), flags=0):
    """跟 subprocess.run(capture_output=True) 一樣，只是不衝硬碟."""
    if os.name == 'nt': flags |= 0x08000000 | 0x00004000
    p = tame(subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, creationflags=flags), paths)
    try: o, e = p.communicate(timeout=timeout)
    except subprocess.TimeoutExpired: p.kill(); p.communicate(); raise
    return subprocess.CompletedProcess(cmd, p.returncode, o, e)
