"""🌙 Windows 要關機、重開、登出的時候，自己乖乖收工（V0.9.26，共用規則 8）.

「PowerShell 應用程式錯誤 0xc0000142」＝Windows 正在關的時候，還有程式想開小程式，開不起來就跳一個視窗。四層：
① 收到 Windows 的通知（Qt 的 commitDataRequest＝WM_QUERYENDSESSION）→ begin()；沒收到也沒關係，每次要開小程式以前都直接問 Windows「是不是正在關」
② 只有一個門：這個程式裡全部的 subprocess 都要經過 gate()。正在關 → 不開；背景的線停在原地等（不算失敗、不會記成壞檔），關機被取消就接著做
③ 真的漏掉的也不跳視窗：跟 Windows 說「這個程式和它開的小程式，開不起來就算了，不要跳錯誤」（SetErrorMode，會傳給子程式）
④ 真的要關了（aboutToQuit）→ end()：最多 3 秒，存設定、停轉檔和 AI；不擋 Windows
只用標準函式庫，不靠 SortCut 其他檔：別套軟體可以直接拿去用（install() 叫一次；有 Qt 的接 begin、end）.
"""
import ctypes
import os
import subprocess
import sys
import threading
import time

NT = os.name == 'nt'
S = sys.__dict__.setdefault('_vs_quit', {'on': 0.0, 'kept': 0, 'fake': None, 'quit': False})      # 掛在 sys：熱更新換新版也是同一份
_U = ctypes.WinDLL('user32') if NT else None                                     # 先載好：正在關的時候才載會失敗


def going():
    """直接問 Windows：現在是不是正在關機／登出（SM_SHUTTINGDOWN）."""
    if S['fake'] is not None: return bool(S['fake'])
    try: return bool(_U.GetSystemMetrics(0x2000)) if NT else False
    except Exception: return False


def closing(): return bool(S['on']) or going()


def begin(dog=None):
    """dog＝掛著的看門狗：要關了，先請它走（TikLive 12/28 請的）；關機被取消再開一隻."""
    S['on'] = S['on'] or time.time()
    try: dog is not None and dog.poll() is None and dog.kill()
    except Exception: pass


def cancelled():
    """關機被取消了嗎（使用者按取消、別的程式擋住）：還在關 → False；真的取消 → 放行、回 True."""
    if going() or S['quit']: return False
    S['on'] = 0.0; return True


def _park():
    """背景的線：停在原地，等關機（程式會直接結束）或等取消."""
    S['kept'] += 1
    while closing(): time.sleep(0.5)


def _main(): return threading.current_thread() is threading.main_thread()


def gate():
    """全部的 subprocess 都先過這裡（熱更新後再叫一次就換成新版的）."""
    P = subprocess.Popen; o = P.__dict__.get('_vs_o') or (P.__init__, P.wait); P._vs_o = o

    def init(self, *a, **k):
        if closing():
            if _main(): raise OSError(1115, 'Windows 正在關機，不開新的程式')       # 畫面那條線不能停著等
            _park()
        o[0](self, *a, **k)

    def wait(self, *a, **k):
        rc = o[1](self, *a, **k)
        if rc and closing() and not _main(): _park()                              # 手上的 FFmpeg、AI 是被關機停掉的：不是影片壞掉
        return rc
    P.__init__ = init; P.wait = wait


def quiet():
    """開不起來的小程式不要跳錯誤視窗；子程式會照著用."""
    if not NT: return
    try: k = ctypes.WinDLL('kernel32'); k.SetErrorMode(k.GetErrorMode() | 1)       # SEM_FAILCRITICALERRORS
    except Exception: pass


def first():
    """關機的時候 Windows 先通知我（預設 0x280；先收工，手上的小程式才不會比我早被關掉）."""
    if not NT: return
    try: ctypes.WinDLL('kernel32').SetProcessShutdownParameters(0x3F0, 0)
    except Exception: pass


def install(main=False):
    quiet(); gate()
    if main: first()


def end(E, log=None):
    """真的要關了：最多 3 秒."""
    if not closing() or S['quit']: return
    S['quit'] = True; begin()

    def job():
        for f in (lambda: log and log(f'🌙 Windows 要關機／登出：收工（{S["kept"]} 個背景工作停在原地，下次打開接著做）'), lambda: E.cfg.flush(), lambda: setattr(E, 'stop_all', True),
                  lambda: [p.kill() for p in list(E.procs)], *[lambda m=m: sys.modules[m].shutdown() for m in ('vs_dance', 'vs_brain2') if m in sys.modules]):
            try: f()
            except Exception: pass
    t = threading.Thread(target=job, name='VsWinEnd', daemon=True); t.start(); t.join(3)
    if NT and S['fake'] is None: k = threading.Timer(4, lambda: os._exit(0)); k.daemon = True; k.start()      # 停著的線不能讓程式關不掉


class _PE(ctypes.Structure):
    _fields_ = [('size', ctypes.c_ulong), ('u', ctypes.c_ulong), ('pid', ctypes.c_ulong), ('heap', ctypes.c_void_p), ('mod', ctypes.c_ulong), ('th', ctypes.c_ulong),
                ('ppid', ctypes.c_ulong), ('pri', ctypes.c_long), ('fl', ctypes.c_ulong), ('exe', ctypes.c_wchar * 260)]


def procs():
    """現在開著的程式 [(pid, 上一層 pid, 檔名小寫)]：直接問 Windows，不用開 tasklist、PowerShell. 問不到 → None."""
    if not NT: return None
    try:
        k = ctypes.WinDLL('kernel32'); k.CreateToolhelp32Snapshot.restype = ctypes.c_void_p; h = k.CreateToolhelp32Snapshot(2, 0); L = []
        if not h or h == ctypes.c_void_p(-1).value: return None
        try:
            e = _PE(); e.size = ctypes.sizeof(_PE); ok = k.Process32FirstW(ctypes.c_void_p(h), ctypes.byref(e))
            while ok: L.append((int(e.pid), int(e.ppid), str(e.exe).lower())); ok = k.Process32NextW(ctypes.c_void_p(h), ctypes.byref(e))
        finally: k.CloseHandle(ctypes.c_void_p(h))
        return L or None
    except Exception: return None
