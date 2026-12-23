import h, time, json, os
B, E, D, Y = h.setup()
E.cfg.set('b2_roots', [{'path': '/tmp/b2t/media', 'photo': True, 'video': True}])
t0 = time.time(); print(B.job_start(E))
def done():
    j = B.job_get(E); ev = B.G['ev'].get('job') or {}
    return (not j.get('on')) and not ev.get('run')
last = ''
while not done() and time.time() - t0 < 300:
    ev = B.G['ev'].get('job') or {}; m = f"{ev.get('phase')} | {ev.get('state')} | {ev.get('msg')}"
    if m != last: print(f'{time.time() - t0:6.1f}', m[:150]); last = m
    time.sleep(0.5)
print('花了', round(time.time() - t0, 1), '秒'); print('job', B.job_get(E)); print('ev', {k: v for k, v in (B.G['ev'].get('job') or {}).items() if k in ('run', 'phase', 'state', 'msg')})
print('cnt', h.cnt())
st = B.status(E); print('diag', json.dumps(st['diag'], ensure_ascii=False, indent=1)); print('n', st['n'])
c = h.db(); print('errs', c.execute("SELECT err, COUNT(*) FROM files WHERE state=-1 GROUP BY err").fetchall()[:5]); print('tries', c.execute("SELECT kind, tries, COUNT(*) FROM files GROUP BY kind, tries").fetchall())
B.stop_all()
