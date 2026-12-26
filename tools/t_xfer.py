"""V0.6.97 🚛 穩定搬檔：不開畫面的測試（假引擎）——複製、搬移、跳過／改名、熱更新接手、別的搬檔在用同一顆就等。CI 的 ui_smoke 會叫它."""
import os, sys, time, json, shutil, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'app'))
import vs_xfer as X


class C(dict):
    def get(s, k, d=None): return dict.get(s, k, d)
    def set(s, k, v): s[k] = json.loads(json.dumps(v))


class Lg:
    def w(s, m): pass
    def err(s, m): raise RuntimeError(m)


class E: pass


def eng(data, prev=None, cfg=None):
    e = E(); e.cfg = C(cfg or {}); e.log = Lg(); e.data = data
    if prev is not None: e.prev = prev
    return e


def wait(e, n=60):
    for _ in range(n * 5):
        v = X.view(e)
        if v['jobs'] and all(j['state'] not in ('run', 'wait') for j in v['jobs']): return v
        time.sleep(0.2)
    raise RuntimeError(f'穩定搬檔測試：等太久 {[(j["id"], j["state"], j["msg"]) for j in X.view(e)["jobs"]]}')


def t_clear():
    """V0.9.16 🧹 清空來源：目標已經有一樣的刪來源、沒有的搬、內容不同的兩個都留、隔離區裡的不算."""
    od = X._disk
    for diff in (True, False):                                                   # 不同硬碟、同一顆硬碟
        T = tempfile.mkdtemp(); data = os.path.join(T, 'data'); os.makedirs(data); S = os.path.join(T, 'src', '照片'); D = os.path.join(T, 'out')
        def w(p, b): os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'wb').write(b)
        A, B, C_, F, H, K = (os.urandom(n) for n in (300_000, 400_000, 5000, 9_500_000, 7000, 8000))
        w(f'{S}/a.jpg', A); w(f'{D}/照片/a.jpg', A)                                 # 同一個位置、一樣
        w(f'{S}/s/b.jpg', B); w(f'{D}/別的地方/改過名.jpg', B)                          # 放在別處、改過名，內容一樣
        w(f'{S}/c.jpg', C_); w(f'{D}/照片/c.jpg', C_[:-1] + bytes([C_[-1] ^ 1]))       # 同名同大小、最後一個字不同
        w(f'{S}/f.mp4', F); w(f'{D}/f.mp4', F[:5_000_000] + bytes([F[5_000_000] ^ 1]) + F[5_000_001:])   # 大檔中間差一個字
        w(f'{S}/h.jpg', H); w(f'{D}/_FileCompare_待確認/重複/h.jpg', H)                 # 只在隔離區：不算有
        w(f'{S}/k.jpg', K); os.chmod(f'{S}/k.jpg', 0o444); w(f'{D}/照片/k.jpg', K); w(f'{S}/空.txt', b'')
        X._disk = (lambda p: 'X:' if os.sep + 'src' in str(p) else 'Y:') if diff else od
        e = eng(data); X.setup(e, add=[S], dst=os.path.join(D, '照片') if not diff else D, mode='clear'); r = X.enqueue(e); assert r['ok'], r
        j = wait(e)['jobs'][0]; assert j['state'] == 'done' and j.get('clear'), j
        assert not os.path.exists(S), [x for x in os.walk(S)]
        R = [open(os.path.join(d, f), 'rb').read() for d, _x, fs in os.walk(D) for f in fs]
        assert R.count(A) == 1 and R.count(K) == 1 and R.count(B) == (1 if diff else 2) and R.count(C_) == 1 and R.count(F) == 1 and R.count(H) == 2 and R.count(b'') == 1, j['msg']
        assert os.path.exists(f'{D}/照片/h.jpg') and not os.path.exists(f'{D}/照片/照片') and os.path.exists(f'{D}/照片/c (2).jpg'), j['msg']
        assert '來源清空了' in j['msg'], j['msg']; print('  🧹', j['msg'])
        X.setup(e, add=[data], dst=D, mode='move'); assert not X._draft(e).get('clear'); shutil.rmtree(T, ignore_errors=True)
    X._disk = od


def t_tame():
    """V0.9.21 🐢 外面的程式（FFmpeg 直接複製）衝硬碟：真的壓得住、內容不會壞；重開後沒傳完的自己接."""
    import subprocess, vs_gentle as VG
    T = tempfile.mkdtemp(); f = os.path.join(T, 'x.bin'); c = "import sys,time\nb=b'x'*(1<<20)\nf=open(sys.argv[1],'wb',buffering=0)\nfor i in range(200):\n    f.write(b); time.sleep(0.001)\n"
    p = os.path.join(T, 'w.py'); open(p, 'w').write(c); exe = getattr(sys, '_base_executable', None) or sys.executable
    t = time.time(); r = VG.run([exe, p, f], 120, (f,)); d = time.time() - t; print(f'  🐢 外面的程式寫 210 MB：{d:.1f} 秒（{210 / d:.0f} MB/s，上限 60）', r.returncode, r.stderr[-200:])
    assert r.returncode == 0 and os.path.getsize(f) == 200 << 20 and d > 2.0
    b = os.path.join(T, 'y.bin'); VG.copy2(f, b); assert open(f, 'rb').read() == open(b, 'rb').read()
    data = os.path.join(T, 'd'); os.makedirs(data); S = os.path.join(T, 's'); os.makedirs(S); open(os.path.join(S, 'k.txt'), 'w').write('k'); J = dict(id=1, src=[S], dst=os.path.join(T, 'o'), mode='move', cap=0, disks=['Q'], sd=['Q'], dd='Q', t=0, msg='')
    aft, X.AFT = X.AFT, 2
    e = eng(data, cfg={'xferq': [dict(J, state='run'), dict(J, id=2, state='run', up=1), dict(J, id=3, state='pause')]}); X._G(e); v = X.view(e)['jobs']; assert [x['state'] for x in v] == ['wait', 'pause', 'pause'] and '自己接著傳' in v[0]['msg'], v
    t = time.time()
    while X.view(e)['jobs'][0]['state'] != 'done' and time.time() - t < 20: time.sleep(.2)
    v = X.view(e)['jobs']; assert [x['state'] for x in v] == ['done', 'pause', 'pause'] and time.time() - t > 1 and os.path.exists(os.path.join(T, 'o', 's', 'k.txt')), v; X.AFT = aft; print('  🔁 重開後自己接著傳；自己按的暫停照樣停著'); shutil.rmtree(T, ignore_errors=True)


def t_adopt(old=None):
    """V0.9.17 熱更新時正在傳的不停、不重來，只換成新的限速；硬碟很慢時畫面拿狀態不用等."""
    import importlib.util
    sp = importlib.util.spec_from_file_location('vs_xfer_old', old or X.__file__); O = importlib.util.module_from_spec(sp); sp.loader.exec_module(O)
    T = tempfile.mkdtemp(); data = os.path.join(T, 'data'); os.makedirs(data); S = os.path.join(T, 'src', 'A'); D = os.path.join(T, 'out'); os.makedirs(S); os.makedirs(os.path.join(D, 'A'))
    for i in range(60):
        b = os.urandom(1_000_000)
        for d in (S, os.path.join(D, 'A')): open(os.path.join(d, f'{i}.jpg'), 'wb').write(b)
    od, nd, fu = O._disk, X._disk, O._full; O._disk = X._disk = lambda p: 'X:' if os.sep + 'src' in str(p) else 'Y:'
    O._full = lambda a, b, L: (time.sleep(0.05), fu(a, b, L))[1]                     # 舊的慢慢比，留時間更新
    e = eng(data); O.setup(e, add=[S], dst=D, mode='clear'); O.enqueue(e); time.sleep(1.3); L = O._G(e)['live'][1]; assert L['run'] and L['skip'] > 0
    e2 = eng(data, prev=e, cfg=json.loads(json.dumps(e.cfg))); X._G(e2); n0 = L['skip']; assert O._full is X._full and O._wait is X._wait, '沒有換成新的限速'
    X.setup(e2, cap=5, ret=False); time.sleep(3); n1 = L['skip'] - n0; assert L['run'] and 8 <= n1 <= 26, f'限 5 MB/s，3 秒比了 {n1} 個 1 MB 的檔'
    X.setup(e2, cap=0, ret=False); ex, du = os.path.exists, shutil.disk_usage
    X.os.path.exists = lambda p: (time.sleep(0.6), ex(p))[1]
    try:
        t = time.time(); X.view_fast(e2); X.view_fast(e2); assert time.time() - t < 0.1, '畫面被硬碟卡住'
        t = time.time(); X.view_fast(e2, 0.4); assert time.time() - t < 0.55
    finally: X.os.path.exists = ex
    v = wait(e2); assert v['jobs'][0]['state'] == 'done' and L['skip'] == 60 and not ex(S) and len(v['jobs']) == 1, v['jobs'][0]['msg']
    r = X.view_fast(e2, 3); assert r and r['jobs'][0]['state'] == 'done'
    print(f'  🐢 更新時沒有停：限速 5 MB/s 後 3 秒比了 {n1} 個；{v["jobs"][0]["msg"]}'); O._disk, X._disk = od, nd; shutil.rmtree(T, ignore_errors=True)


def main():
    t_clear(); t_adopt(); t_tame()
    T = tempfile.mkdtemp(); data = os.path.join(T, 'data'); os.makedirs(data)
    src = os.path.join(T, 'src', 'A'); os.makedirs(os.path.join(src, 's'))
    for i in range(500): open(os.path.join(src, 's', f'p{i}.jpg'), 'wb').write(os.urandom(2000 + i))
    out = os.path.join(T, 'out'); os.makedirs(os.path.join(out, 'A', 's'))
    open(os.path.join(out, 'A', 's', 'p0.jpg'), 'wb').write(open(os.path.join(src, 's', 'p0.jpg'), 'rb').read())    # 同名同大小 → 跳過
    open(os.path.join(out, 'A', 's', 'p1.jpg'), 'wb').write(b'x' * 10)                                                  # 同名不同大小 → 改名 (2)
    e = eng(data)
    X.setup(e, add=[src], dst=out, mode='copy'); r = X.enqueue(e); assert r['ok'], r
    v = wait(e); j = v['jobs'][0]
    assert j['state'] == 'done' and j['skip'] == 1 and j['nren'] == 1, (j['state'], j['skip'], j['nren'], j['msg'])
    assert os.path.exists(os.path.join(out, 'A', 's', 'p1 (2).jpg')) and len(os.listdir(os.path.join(out, 'A', 's'))) == 501
    assert os.path.exists(X._csv_path(e, j['id']))
    # 搬移＋熱更新接手：新引擎（不同的設定物件）接著管，正在傳的不停
    big = os.path.join(T, 'src', 'B'); os.makedirs(big); open(os.path.join(big, 'big.bin'), 'wb').write(os.urandom(60_000_000))
    out2 = os.path.join(T, 'out2'); os.makedirs(out2)
    od = X._disk; X._disk = lambda p: 'X:' if os.sep + 'src' + os.sep in p else 'Y:'                              # 假裝是兩顆不同的硬碟（不然同一顆是直接改位置）
    X.setup(e, add=[big], dst=out2, mode='move', cap=30); X.enqueue(e); time.sleep(1.2)
    e2 = eng(data, prev=e, cfg=json.loads(json.dumps(e.cfg)))
    st = [x['state'] for x in X.view(e2)['jobs']]
    assert 'run' in st, f'熱更新後應該還在傳：{st}'
    v = wait(e2); assert all(x['state'] == 'done' for x in v['jobs']), [(x['state'], x['msg']) for x in v['jobs']]
    assert all(x['state'] == 'done' for x in e2.cfg['xferq']), '熱更新後結果沒寫到新的設定'
    assert not os.path.exists(big) and os.path.exists(os.path.join(out2, 'B', 'big.bin'))
    X._disk = od
    # 別的搬檔在用同一顆 → 先等
    X.ctl(e2, 0, 'clear_done'); X.setup(e2, cap=0)
    BZ = {'v': [{'d': 'H', 'busy': ['🚚 搬硬碟']}]}
    E.drive_busy = lambda self: BZ['v']; od = X._disk; X._disk = lambda p: 'H:'; X._OT['t'] = 0
    s3 = os.path.join(T, 'src', 'C'); os.makedirs(s3); open(os.path.join(s3, 'f'), 'wb').write(b'x' * 100)
    X.setup(e2, add=[s3], dst=os.path.join(T, 'out3')); X.enqueue(e2); time.sleep(2.5)
    j = X.view(e2)['jobs'][0]; assert j['state'] == 'wait' and '搬硬碟' in j['msg'], (j['state'], j['msg'])
    BZ['v'] = []; X._OT['t'] = 0; wait(e2); X._disk = od; del E.drive_busy
    # V0.7.02 跳過系統雜檔、全部暫停／繼續
    X.ctl(e2, 0, 'clear_done'); s4 = os.path.join(T, 'src', 'D'); os.makedirs(s4)
    for n in ('a.jpg', 'Thumbs.db', 'desktop.ini', '~$x.docx', 'b.tmp'): open(os.path.join(s4, n), 'wb').write(b'x' * 50)
    open(os.path.join(s4, 'big.bin'), 'wb').write(os.urandom(30_000_000))
    X.setup(e2, add=[s4], dst=os.path.join(T, 'out4'), junk=True, cap=10, mode='copy'); X.enqueue(e2); time.sleep(1.0)
    r = X.ctl(e2, 0, 'pause_all'); assert '1 筆' in r['message'], (r, [(x['state'], x['msg']) for x in X.view(e2)['jobs']]); time.sleep(0.6)
    assert X.view(e2)['jobs'][0]['state'] == 'pause'
    X.ctl(e2, 0, 'resume_all'); X.setup(e2, cap=0); wait(e2)
    got = sorted(os.listdir(os.path.join(T, 'out4', 'D'))); assert got == ['a.jpg', 'big.bin'], got
    # 同一顆硬碟「搬移」＋取消勾選一個子資料夾：取消的要留在原處（不能整包改位置）
    X.ctl(e2, 0, 'clear_done'); s5 = os.path.join(T, 'src', 'E')
    for sub in ('keep', 'go'): os.makedirs(os.path.join(s5, sub)); open(os.path.join(s5, sub, 'f'), 'wb').write(b'y' * 10)
    X.setup(e2, add=[s5], dst=os.path.join(T, 'out5'), mode='move', junk=False); X.toggle(e2, s5, 'keep', False); X.enqueue(e2); wait(e2)
    assert os.path.exists(os.path.join(s5, 'keep', 'f')) and os.path.exists(os.path.join(T, 'out5', 'E', 'go', 'f')) and not os.path.exists(os.path.join(T, 'out5', 'E', 'keep'))
    # V0.7.03 ⭐ 常用路線
    X.ctl(e2, 0, 'clear_done'); s6 = os.path.join(T, 'src', 'F'); os.makedirs(s6); open(os.path.join(s6, 'f'), 'wb').write(b'z' * 10)
    X.setup(e2, src=[s6], dst=os.path.join(T, 'out6'), mode='copy'); r = X.route(e2, 'save', '測試路線'); assert r['ok'], r
    X.setup(e2, src=[]); r = X.route(e2, 'go', i=0); assert r['ok'], r; wait(e2)
    assert os.path.exists(os.path.join(T, 'out6', 'F', 'f')) and X.view(e2)['routes'][0]['name'] == '測試路線'
    # V0.7.03 🕑 時段外不開始
    X.ctl(e2, 0, 'clear_done'); h = time.localtime().tm_hour; k = f'{(h + 2) % 24}-{(h + 3) % 24}'; X.SCHED[k] = '測試'
    X.set_sched(e2, k); X.setup(e2, src=[s6], dst=os.path.join(T, 'out7')); X.enqueue(e2); time.sleep(2.5)
    j = X.view(e2)['jobs'][0]; assert j['state'] == 'wait' and j['msg'].startswith('🕑'), (j['state'], j['msg'])
    X.set_sched(e2, ''); wait(e2); X.SCHED.pop(k, None)
    # V0.7.05 ✔ 複製完再抽查
    X.ctl(e2, 0, 'clear_done'); X.setup(e2, src=[src], dst=os.path.join(T, 'out8'), mode='copy', verify=True); X.enqueue(e2); v = wait(e2)
    assert '抽查 500 個都一樣' in v['jobs'][0]['msg'], v['jobs'][0]['msg']
    X.setup(e2, verify=False)
    # V0.7.10 大檔停了再繼續：從上次寫到的地方接著寫
    X.ctl(e2, 0, 'clear_done'); s9 = os.path.join(T, 'src', 'G'); os.makedirs(s9); big9 = os.path.join(s9, 'big.bin'); open(big9, 'wb').write(os.urandom(120_000_000))
    od = X._disk; X._disk = lambda p: 'X:' if os.sep + 'src' + os.sep in p else 'Y:'
    X.setup(e2, src=[s9], dst=os.path.join(T, 'out9'), mode='copy', cap=15); X.enqueue(e2); time.sleep(4.5)
    jid = X.view(e2)['jobs'][0]['id']; X.ctl(e2, jid, 'stop'); wait(e2)
    part = os.path.join(T, 'out9', 'G', 'big.bin.sortcut_part'); pos = int(open(part + '.pos').read()); assert pos >= 32 * 1024 * 1024, pos
    X.setup(e2, cap=0); X.ctl(e2, jid, 'resume'); time.sleep(1.5); note = X.view(e2)['jobs'][0].get('note', ''); v = wait(e2); X._disk = od
    assert (v['jobs'][0].get('resumed') or 0) >= 32 * 1024 * 1024, v['jobs'][0].get('resumed')
    assert v['jobs'][0]['state'] == 'done', v['jobs'][0]['msg']
    assert open(big9, 'rb').read() == open(os.path.join(T, 'out9', 'G', 'big.bin'), 'rb').read(), '續傳後內容不一樣'
    assert not os.path.exists(part) and not os.path.exists(part + '.pos')
    # V0.7.12 🧹 停了再拿掉：寫到一半的暫存檔清掉
    X.ctl(e2, 0, 'clear_done'); od = X._disk; X._disk = lambda p: 'X:' if os.sep + 'src' + os.sep in p else 'Y:'
    X.setup(e2, src=[s9], dst=os.path.join(T, 'outC'), mode='copy', cap=15); X.enqueue(e2); time.sleep(4.5)
    jid = X.view(e2)['jobs'][0]['id']; X.ctl(e2, jid, 'stop'); wait(e2); X._disk = od; X.setup(e2, cap=0)
    pc = os.path.join(T, 'outC', 'G', 'big.bin.sortcut_part'); assert os.path.exists(pc)
    X.ctl(e2, jid, 'remove'); time.sleep(1.0); assert not os.path.exists(pc) and not os.path.exists(pc + '.pos'), '拿掉後暫存檔還在'
    # V0.7.12 同名不同大小：比較新的蓋過去
    X.ctl(e2, 0, 'clear_done'); sN = os.path.join(T, 'src', 'N'); os.makedirs(sN); oN = os.path.join(T, 'outN', 'N'); os.makedirs(oN)
    open(os.path.join(sN, 'a'), 'wb').write(b'new-src'); open(os.path.join(oN, 'a'), 'wb').write(b'old'); os.utime(os.path.join(oN, 'a'), (time.time() - 999, time.time() - 999))
    open(os.path.join(oN, 'b'), 'wb').write(b'dst-newer!'); open(os.path.join(sN, 'b'), 'wb').write(b'src'); os.utime(os.path.join(sN, 'b'), (time.time() - 999, time.time() - 999))
    X.setup(e2, src=[sN], dst=os.path.join(T, 'outN'), mode='copy', conflict='newer'); X.enqueue(e2); wait(e2); X.setup(e2, conflict='rename')
    assert open(os.path.join(oN, 'a'), 'rb').read() == b'new-src' and open(os.path.join(oN, 'b'), 'rb').read() == b'dst-newer!' and sorted(os.listdir(oN)) == ['a', 'b'], os.listdir(oN)
    # V0.7.11 👀 資料夾監看：原本就在的不算、新放進去的（不再變）自動排
    X.ctl(e2, 0, 'clear_done'); wsrc = os.path.join(T, 'src', 'W'); os.makedirs(wsrc); open(os.path.join(wsrc, 'old.txt'), 'wb').write(b'o')
    G = X._G(e2); G['watch_every'] = 0.5; G['watch_quiet'] = 1
    r = X.watch_set(e2, 'add', wsrc, os.path.join(T, 'outW'), 'copy'); assert r['ok'], r
    open(os.path.join(wsrc, 'new.txt'), 'wb').write(b'n')
    for _ in range(40):
        time.sleep(0.3)
        if X.view(e2)['jobs']: break
    v = wait(e2); assert os.path.exists(os.path.join(T, 'outW', 'new.txt')) and not os.path.exists(os.path.join(T, 'outW', 'old.txt')), os.listdir(os.path.join(T, 'outW'))
    X.watch_set(e2, 'del', i=0); G['watch_every'] = 60
    shutil.rmtree(T, ignore_errors=True)
    return '穩定搬檔測試全過：複製（跳過／改名）、搬移、熱更新接手、讓別的搬檔、跳過雜檔、全部暫停、大檔續傳、資料夾監看'


if __name__ == '__main__': print(main())
