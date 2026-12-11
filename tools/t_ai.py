"""V0.7.18 🧠 AI 找照片：不開畫面的測試（假模型 fake＝平均顏色；不用下載任何東西）.
要有 numpy＋pillow（CI 的 Python 沒有就跳過）。用 SortCut 自己的 Python 當「AI 的 Python」（ai_py）."""
import os, sys, time, json, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'app'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from t_xfer import eng, wait
import vs_ai as A, vs_xfer as X


def main():
    try: import numpy, PIL  # noqa
    except ImportError: print('AI TEST SKIP（沒有 numpy／pillow）'); return
    from PIL import Image
    T = tempfile.mkdtemp(); data = os.path.join(T, 'data'); os.makedirs(data); ph = os.path.join(T, 'photos', 'sub'); os.makedirs(ph)
    C = {'red': (230, 20, 20), 'green': (20, 210, 30), 'blue': (20, 30, 220), 'white': (250, 250, 250)}
    for i in range(40):
        k = list(C)[i % 4]; Image.new('RGB', (300 + i, 200), tuple(max(0, c - i) for c in C[k])).save(os.path.join(ph, f'{k}_{i}.jpg'), quality=90)
    open(os.path.join(ph, 'broken.jpg'), 'wb').write(b'not a jpeg')
    e = eng(data, cfg={'ai_py': sys.executable})
    class Strict(type(e.cfg)):                                                    # 跟 SortCut 的 Settings 一樣：get 只收一個參數
        def get(s, k): return dict.get(s, k)
    e.cfg = Strict(e.cfg)
    st = A.state(e); assert st['installed'] and st['n_img'] == 0, st
    assert not A.index(e, [os.path.join(T, 'photos')])['ok'], '沒有模型不能建索引'
    A.set_models(e, ['fake'])
    r = A.index(e, [os.path.join(T, 'photos')]); assert r['ok'], r
    for _ in range(300):
        ix = A.state(e)['index']
        if ix and not ix.get('run'): break
        time.sleep(0.1)
    assert ix.get('done') == 41 and ix.get('err') == 1, ix
    assert A.state(e)['n_img'] == 40
    time.sleep(0.3); assert (e.cfg.get('ai_speed') or {}).get('fake', {}).get('img_s'), '建索引要記下這台的速度'
    r = A.search(e, text='紅色'); assert r['ok'], r
    rows = r['res']['fake']['rows']; assert rows and all('red_' in os.path.basename(x['p']) for x in rows[:10]), [x['p'] for x in rows[:10]]
    r = A.search(e, text='藍', k=5); rows = r['res']['fake']['rows']; assert len(rows) == 5 and 'blue_' in rows[0]['p']
    gid = next(x['id'] for x in A.search(e, text='綠')['res']['fake']['rows'])
    r = A.search(e, iid=gid, k=8); rows = r['res']['fake']['rows']; assert all('green_' in os.path.basename(x['p']) for x in rows), rows   # 以圖搜圖：找像這張的
    assert gid not in [x['id'] for x in rows], '以圖搜圖不要列自己'
    assert A.thumb(e, gid)[:2] == b'\xff\xd8', '縮圖要是 JPEG'
    assert A.path_of(e, gid).endswith('.jpg')
    # 改一張、刪一張、加一張 → 只算變的
    os.remove(os.path.join(ph, 'red_0.jpg')); Image.new('RGB', (50, 50), (0, 0, 255)).save(os.path.join(ph, 'new_blue.jpg'))
    A.index(e)
    for _ in range(300):
        ix = A.state(e)['index']
        if ix and not ix.get('run') and ix.get('stage') == 'done': break
        time.sleep(0.1)
    assert ix.get('total') == 1 and ix.get('gone') == 1, ix
    # 一次分類：找到的紅色照片 → 複製到「紅」資料夾（走穩定搬檔）
    rows = A.search(e, text='紅', k=9)['res']['fake']['rows']; dst = os.path.join(T, 'out', '紅')
    r = A.classify(e, [x['p'] for x in rows], dst, 'copy'); assert r['ok'], r
    v = wait(e); assert v['jobs'][-1]['state'] == 'done', v['jobs'][-1]
    assert len(os.listdir(dst)) == 9 and all(n.startswith('red_') for n in os.listdir(dst)), os.listdir(dst)
    # 混合找：檔名有 christmas、或 12/24 拍的 → 「聖誕節」排前面，說為什麼
    Image.new('RGB', (60, 60), (10, 10, 200)).save(os.path.join(ph, 'christmas_party.jpg'))
    ex = Image.Exif(); ex[306] = '2023:12:24 20:00:00'; Image.new('RGB', (60, 60), (10, 200, 10)).save(os.path.join(ph, 'IMG_0001.jpg'), exif=ex)
    A.index(e)
    for _ in range(300):
        ix = A.state(e)['index']
        if ix and not ix.get('run') and ix.get('stage') == 'done' and ix.get('total') == 2: break
        time.sleep(0.1)
    rows = A.search(e, text='聖誕節', k=60)['res']['fake']['rows']; top2 = {os.path.basename(x['p']): x.get('why') for x in rows if x.get('why')}
    assert set(top2) == {'christmas_party.jpg', 'IMG_0001.jpg'} and 'christmas' in top2['christmas_party.jpg'] and '2023/12/24' in top2['IMG_0001.jpg'], rows
    r = A.search(e, text='2023 聖誕節', k=50)['res']['fake']['rows']; assert [os.path.basename(x['p']) for x in r] == ['IMG_0001.jpg'], r     # 年份
    assert not A.search(e, text='2022年 紅', k=50)['res']['fake']['rows']
    # 🎞 影片：預覽圖當影片的格子；同一部只列一次、照片／影片分開找
    vd = os.path.join(T, 'thumbs', '1'); os.makedirs(vd)
    for i in range(1, 6): Image.new('RGB', (80, 45), (240, 10, 10) if i == 3 else (10, 10, 10)).save(os.path.join(vd, f's{i:04d}.jpg'))
    vd2 = os.path.join(T, 'thumbs', '2'); os.makedirs(vd2); Image.new('RGB', (80, 45), (250, 0, 0)).save(os.path.join(vd2, 's0001.jpg'))
    it = [[os.path.join(vd, f's{i:04d}.jpg'), 'X:/v/movie.mp4', (i - 1) * 2] for i in range(1, 6)] + [[os.path.join(vd2, 's0001.jpg'), 'X:/v/red.mp4', 0]]
    A._G(e)['ev'].pop('index', None); r = A.worker(e).call('index', folders=[], models=['fake'], items=it); assert r['ok'], r
    for _ in range(300):
        ix = A.state(e)['index']
        if ix and not ix.get('run') and ix.get('stage') == 'done': break
        time.sleep(0.1)
    assert ix['done'] == 6, ix
    rows = A.search(e, text='紅', kind='video', k=10)['res']['fake']['rows']
    assert [x['p'] for x in rows] == ['X:/v/red.mp4', 'X:/v/movie.mp4'] and rows[1]['vt'] == 4, rows
    assert all('X:/v/' not in x['p'] for x in A.search(e, text='紅', k=200)['res']['fake']['rows']), '找照片不能混進影片'
    assert A.state(e)['n_vid'] == 2
    b = A.bench(e, ['fake'], n=8); assert b['ok'] and b['rows'][0].get('img_s'), b
    A.shutdown(e)
    # 人臉分人（不用模型：直接放假的臉特徵）：3 個人、各 4 張臉，加一點雜訊 → 要分成 3 個；取名一樣 → 合併
    import numpy as np, vs_ai_worker as WK
    WK.np = np; WK.Image = Image; WK.A = type('a', (), {'cpu': True})
    w = WK.Worker(os.path.join(T, 'fdata')); rng = np.random.default_rng(1); base = rng.normal(size=(3, 512))
    for k in range(12):
        iid = w.db.x('INSERT INTO img(path,size,mtime,w,h,bad,t) VALUES(?,?,?,?,?,0,?)', (f'p{k}.jpg', 1, 1, 10, 10, 0)).lastrowid
        v = base[k % 3] + rng.normal(scale=0.35, size=512); v = (v / np.linalg.norm(v)).astype(np.float16)
        w.db.x('INSERT INTO face(img,x1,y1,x2,y2,score,vec) VALUES(?,?,?,?,?,?,?)', (iid, 0, 0, 1, 1, 0.9, v.tobytes()))
    assert w.cluster() == 3, w.db.q('SELECT person, COUNT(*) FROM face GROUP BY person')
    P = w.op_people({'min': 1})['rows']; assert sorted(p['n'] for p in P) == [4, 4, 4], P
    w.op_name({'pid': P[0]['id'], 'name': '媽媽', 'kind': '家人'}); w.op_name({'pid': P[1]['id'], 'name': '媽媽'})
    P2 = w.op_people({'min': 1})['rows']; assert len(P2) == 2 and P2[0]['name'] == '媽媽' and P2[0]['n'] == 8 and P2[0]['kind'] == '家人', P2
    assert len(w.op_person({'pid': P2[0]['id']})['rows']) == 8
    R8 = w.op_person({'pid': P2[0]['id']})['rows']; w.op_notperson({'pid': P2[0]['id'], 'imgs': [R8[0]['id']]})
    assert len(w.op_person({'pid': P2[0]['id']})['rows']) == 7 and w.cluster() == 2, '不是他：拿掉後不能再被自動分回來'
    print('AI TEST OK')


if __name__ == '__main__': main()
