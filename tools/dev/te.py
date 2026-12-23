import h, time, json, os, sys
from tb import run_job
print('== E 連續 3 支等不到畫面＝不是檔案的錯（不記壞檔、等一下再試）；一直卡同一個地方 → 第 6 次起照算，一定會往下走')
B, E, D, Y = h.setup(env={'VS_B2_DOG': '5', 'FFSLOW': '0'}); B.BACK = (2, 2, 2, 2, 2); E.ff = '/tmp/b2t/ffslow.sh'
E.cfg.set('b2_roots', [{'path': '/tmp/b2t/media2', 'photo': False, 'video': True}]); B.job_start(E)
run_job(B, E, 90, show=False, until=lambda ev: ev.get('state') == 'retry')
c = h.db(); print('   第一次出錯後', h.cnt(), c.execute("SELECT tries, COUNT(*) FROM files GROUP BY tries").fetchall(), '|', B.G['ev']['job']['msg']); c.close()
assert h.cnt() == {'v0': 7}
d = B.status(E)['diag']; print('   ', d['state'], d['head'])
t0 = time.time(); run_job(B, E, 400, show=True); print('   做完', h.cnt(), round(time.time() - t0), '秒')
c = h.db(); print('   ', c.execute("SELECT substr(path, -12), state, tries, err FROM files ORDER BY path").fetchall()); c.close()
assert h.cnt() == {'v-1': 4, 'v1': 3}, h.cnt()
st = B.status(E); print('   ', st['diag']['head'], st['diag']['lines'])
# 被限速（FFmpeg cap 5%）：等久一點（dog × 20）→ 不會在 5 秒就當成卡住
B.stop_all(); B, E, D, Y = h.setup(env={'VS_B2_DOG': '5', 'FFSLOW': '8'}); E.ff = '/tmp/b2t/ffslow.sh'; Y.obj.th['set'] = 5.0
E.cfg.set('b2_roots', [{'path': '/tmp/b2t/media/v', 'photo': False, 'video': True}]); E.cfg.set('b2_job', {'on': True, 'phase': 'scan', 'only': '/tmp/b2t/media/v/sub', 'model': ''}); B.boot(E)
seen = []
def w(ev):
    d = B.status(E)['diag']
    for x in d['lines']:
        if x[1] not in seen: seen.append(x[1]); print('   ', x)
    return not B.job_get(E).get('on') and not ev.get('run')
run_job(B, E, 200, show=False, until=w); print('   被限速時做完', h.cnt()); assert h.cnt() == {'v1': 4}, h.cnt(); assert any('🐢' in x for x in seen)
B.stop_all(); print('   ✔ E')
