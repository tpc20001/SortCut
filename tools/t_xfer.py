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


def main():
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
    shutil.rmtree(T, ignore_errors=True)
    return '穩定搬檔測試全過：複製（跳過／改名）、搬移、熱更新接手、讓別的搬檔'


if __name__ == '__main__': print(main())
