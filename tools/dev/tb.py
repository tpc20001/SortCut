import h, time, json, os, sys, shutil, threading
M = '/tmp/b2t/media'
def run_job(B, E, sec=300, show=True, until=None):
    t0 = time.time(); last = ''
    while time.time() - t0 < sec:
        j = B.job_get(E); ev = B.G['ev'].get('job') or {}
        if until and until(ev): return True
        if not until and (not j.get('on')) and not ev.get('run'): return True
        m = f"{ev.get('phase')} | {ev.get('state')} | {str(ev.get('msg'))[:110]}"
        if show and m != last: print(f'   {time.time() - t0:6.1f}', m); last = m
        time.sleep(0.3)
    raise TimeoutError('工作沒有在時間內到達')

def tB():
    print('== B 硬碟不見：不能記成壞檔／不見了；接回來自己繼續')
    B, E, D, Y = h.setup(); B.BACK = (3, 3, 3, 3, 3)
    E.cfg.set('b2_roots', [{'path': M, 'photo': True, 'video': True}])
    r = B.scan(E); h.wait(lambda: (B.G['ev'].get('scan') or {}).get('run') is False, 60, what='scan')
    c0 = h.cnt(); print('   掃完', c0)
    os.rename(M, M + '_x')
    try:
        E.cfg.set('b2_job', {'on': True, 'phase': 'photos', 'only': '', 'model': ''}); B.boot(E)
        run_job(B, E, 30, until=lambda ev: ev.get('state') == 'retry')
        st = B.status(E); print('   diag', st['diag']['state'], '|', st['diag']['head']); [print('     ', x) for x in st['diag']['lines']]
        assert st['diag']['state'] == 'retry' and any('🔌' in x[1] for x in st['diag']['lines']), st['diag']
        assert h.cnt() == c0, (h.cnt(), c0)
    finally: os.rename(M + '_x', M)
    run_job(B, E, 120, show=False); c = h.cnt(); print('   接回來做完', c, B.G['ev']['job']['msg'])
    assert c == {'p-1': 3, 'v-1': 60, 'p1': 30, 'v1': 12}, c
    # 做到一半不見
    B.stop_all(); B, E, D, Y = h.setup(); B.BACK = (3, 3, 3, 3, 3); E.ff = '/tmp/b2t/ffslow.sh'
    E.cfg.set('b2_roots', [{'path': M + '/v', 'photo': False, 'video': True}]); B.job_start(E)
    run_job(B, E, 60, show=False, until=lambda ev: ev.get('phase') == 'videos' and int(ev.get('done') or 0) >= 2)
    os.rename(M, M + '_x')
    try:
        run_job(B, E, 60, show=False, until=lambda ev: ev.get('state') == 'retry')
        c1 = h.cnt(); print('   做到一半硬碟不見', c1, '|', B.G['ev']['job']['msg'][:90])
        assert not c1.get('v2') and not c1.get('v-1'), c1
    finally: os.rename(M + '_x', M)
    run_job(B, E, 120, show=False); c = h.cnt(); print('   接回來做完', c); assert c == {'v1': 12}, c
    B.stop_all(); print('   ✔ B')

def tC():
    print('== C 掃描：真的不見才標；回來而且沒變 → 接回來不用重做')
    B, E, D, Y = h.setup(); E.cfg.set('b2_roots', [{'path': M, 'photo': True, 'video': True}]); B.job_start(E); run_job(B, E, 120, show=False)
    c = h.db(); f0 = c.execute('SELECT COUNT(*) FROM frames').fetchone()[0]; c.close()
    os.makedirs('/tmp/b2t/away', exist_ok=True); mv = [M + '/p/pic00.jpg', M + '/v/good01.mp4']
    for f in mv: shutil.move(f, '/tmp/b2t/away/' + os.path.basename(f))
    try:
        B.scan(E); time.sleep(0.5); h.wait(lambda: (B.G['ev'].get('scan') or {}).get('run') is False, 60); ev = B.G['ev']['scan']; print('  ', ev['msg']); assert ev['gone'] == 2 and ev['end'] == 'done', ev
    finally:
        for f in mv: shutil.move('/tmp/b2t/away/' + os.path.basename(f), f)
    B.scan(E); time.sleep(0.5); h.wait(lambda: (B.G['ev'].get('scan') or {}).get('run') is False, 60); ev = B.G['ev']['scan']; print('  ', ev['msg']); assert ev['back'] == 2 and ev['chg'] == 0, ev
    c = h.db(); f1 = c.execute('SELECT COUNT(*) FROM frames').fetchone()[0]; s1 = c.execute('SELECT state, nf FROM files WHERE path IN (?,?)', mv).fetchall(); c.close()
    print('   畫面數', f0, '→', f1, '；狀態', s1); assert f0 == f1 and all(x[0] == 1 for x in s1)
    os.rename(M, M + '_x')
    try:
        B.scan(E); time.sleep(0.5); h.wait(lambda: (B.G['ev'].get('scan') or {}).get('run') is False, 60); ev = B.G['ev']['scan']; print('  ', ev['msg'], ev.get('off')); assert ev['gone'] == 0 and ev['off'], ev
    finally: os.rename(M + '_x', M)
    assert h.cnt() == {'p-1': 3, 'v-1': 60, 'p1': 30, 'v1': 12}, h.cnt()
    # G 壞檔再試一次
    r = B.retry_bad(E); print('  ', r); assert r['n'] == 63
    time.sleep(1); run_job(B, E, 120, show=False); c = h.cnt(); print('   再試完', c); assert c == {'p-1': 3, 'v-1': 60, 'p1': 30, 'v1': 12}, c
    B.stop_all(); print('   ✔ C＋G')

def tD():
    print('== D 熱更新後：舊程式的工作線要讓位')
    B, E, D, Y = h.setup(); E.cfg.set('b2_roots', [{'path': M, 'photo': True, 'video': True}])
    def old():
        while not B.G.get('stop'): time.sleep(0.2)
    B.G.pop('jgen', None); t = B.G['jt'] = threading.Thread(target=old, daemon=True); t.start()
    E.cfg.set('b2_job', {'on': True, 'phase': 'scan', 'only': '', 'model': ''}); B.boot(E)
    h.wait(lambda: not t.is_alive(), 20, what='舊線結束'); h.wait(lambda: B.G.get('jgen') is B.GEN, 20, what='新線開始')
    run_job(B, E, 120, show=False); print('   0.8.95 以前的舊線 → 接手做完', h.cnt()); assert h.cnt() == {'p-1': 3, 'v-1': 60, 'p1': 30, 'v1': 12}
    # 新式：再載入一份程式（＝熱更新），原本那條自己結束，新的接手
    B.stop_all(); B, E, D, Y = h.setup(); E.ff = '/tmp/b2t/ffslow.sh'; E.cfg.set('b2_roots', [{'path': M + '/v', 'photo': False, 'video': True}]); B.job_start(E)
    run_job(B, E, 60, show=False, until=lambda ev: ev.get('phase') == 'videos' and int(ev.get('done') or 0) >= 2); t1 = B.G['jt']
    sys.modules.pop('vs_brain2'); import vs_brain2 as B2; assert B2.G is B.G and B2.GEN is not B.GEN
    h.wait(lambda: not t1.is_alive(), 30, what='原本那條自己結束'); print('   原本那條結束了；job on =', B2.job_get(E).get('on'))
    B2.boot(E); h.wait(lambda: B2.G.get('jgen') is B2.GEN and B2.G['jt'].is_alive(), 300, what='新的接手')
    run_job(B2, E, 200, show=False); print('   新的一份接手做完', h.cnt()); assert h.cnt() == {'v1': 12}
    B2.stop_all(); print('   ✔ D')

def tF():
    print('== F 讓路給跳舞最多等 YMAX，就換大腦做')
    B, E, D, Y = h.setup(); B.YMAX = 4; D.busy = True; E.ff = '/tmp/b2t/ffslow.sh'
    E.cfg.set('b2_roots', [{'path': M + '/v', 'photo': False, 'video': True}]); B.job_start(E); seen = set(); t0 = time.time()
    while time.time() - t0 < 200:
        j = B.job_get(E); ev = B.G['ev'].get('job') or {}
        if not j.get('on') and not ev.get('run'): break
        d = B.status(E)['diag']
        if d['state'] not in seen: seen.add(d['state']); print(f'   {time.time() - t0:5.1f}', d['state'], '|', d['head'])
        time.sleep(0.5)
    print('   做完', h.cnt(), round(time.time() - t0), '秒', seen); assert h.cnt() == {'v1': 12} and 'yield' in seen
    B.stop_all(); print('   ✔ F')

if __name__ == '__main__':
    for n in (sys.argv[1:] or ['B', 'C', 'D', 'F']): globals()['t' + n]()
