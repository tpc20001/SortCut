import sys, os, time, subprocess, ctypes as c, ctypes.wintypes as W
sys.path.insert(0, 'app'); import vs_yield as Y
w = Y._Win(); k = w.k; n = os.cpu_count(); kid = 'import subprocess,sys\nq=[subprocess.Popen([sys.executable,"-c","while True: pass"]) for _ in range(%d)]\nwhile True: pass' % n
def use(pid):
    T = Y._tree(w.procs(), [pid]); w.cpu_of(T, time.time()); time.sleep(4); return len(T), round(w.cpu_of(T, time.time()), 1)
def injob(pid, job):
    h = w._open(pid, 0x1000); b = W.BOOL(); r = k.IsProcessInJob(c.c_void_p(h), c.c_void_p(job), c.byref(b)); return r, b.value
print('ver', sys.getwindowsversion(), 'cpu', n)
for tag, kill, first in (('只有上限', 0, 1), ('上限＋kill', 1, 1), ('先放人再設上限', 1, 0)):
    k.CreateJobObjectW.restype = c.c_void_p; job = k.CreateJobObjectW(None, None); print('==', tag, 'job', job)
    if kill:
        x = Y._XL(); x.LimitFlags = 0x2000; print('limit', k.SetInformationJobObject(c.c_void_p(job), 9, c.byref(x), c.sizeof(x)), c.sizeof(x), k.GetLastError())
    if first: w._cr(job, 15)
    p = subprocess.Popen([sys.executable, '-c', 'import time;time.sleep(1.5)\n' + kid]); print(sys.executable, 'pid', p.pid, [z for z in w.procs() if z[1] in (p.pid, os.getpid())])
    h = w._open(p.pid, 0x0101 | 0x1000); print('open', h, 'assign', k.AssignProcessToJobObject(c.c_void_p(h), c.c_void_p(job)), k.GetLastError(), 'in', injob(p.pid, job))
    if not first: w._cr(job, 15)
    time.sleep(3); T = Y._tree(w.procs(), [p.pid]); print('tree in job', [injob(q, job) for q in T]); r = Y._CR(); print('query', k.QueryInformationJobObject(c.c_void_p(job), 15, c.byref(r), c.sizeof(r), None), hex(r.ControlFlags), r.CpuRate); print('use', use(p.pid))
    for q in T: subprocess.run(['taskkill', '/F', '/PID', str(q)], capture_output=True)
