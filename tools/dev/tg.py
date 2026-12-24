"""🎮 認得幾張顯示卡：假的驅動（fake_nvml.c 編出來的 .so）、假的 Windows 順序，0／1／2／3 張都跑."""
import os, sys, time, types, subprocess
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(D)), 'app'))
SO, CF = '/tmp/b2t/libfnv.so', '/tmp/b2t/cards.txt'; subprocess.run(['gcc', '-shared', '-fPIC', '-w', '-o', SO, D + '/fake_nvml.c'], check=True)
os.environ.update(VS_NVML=SO, VS_NVML_CARDS=CF)
# 名稱|UUID|bus|架構|接螢幕|記憶體MB|用量|溫度|編碼條數|壞掉
T = 'NVIDIA GeForce RTX 3060|GPU-aaaa|1|7|1|12288|40|60|1|0'; X = 'NVIDIA GeForce GTX 1080 Ti|GPU-bbbb|5|4|0|11264|90|80|2|0'; Y = 'NVIDIA GeForce GTX 1080 Ti|GPU-cccc|9|4|0|11264|10|50|0|0'
def put(*L): open(CF, 'w').write('\n'.join(L) + '\n')
def dx(*L): return [{'i': i, 'name': n, 'ven': v, 'soft': s, 'luid': f'0X00000000_0X{0xA000 + i:08X}', 'bus': b, 'out': o} for i, (n, v, s, b, o) in enumerate(L)]
import vs_nvml as N, vs_gpus as G
class C(dict):
    def set(s, k, v): s[k] = v
LG = []; E = types.SimpleNamespace(cfg=C(), log=types.SimpleNamespace(w=lambda m: LG.append(m), err=print), perf=None)
def rs(): N.N.update(dll=None, bad=0, cards=None, cnt=0, all=None, all_t=0); G.S.update(sig=None, dx=None)
SOFT = ('Microsoft Basic Render Driver', 0x1414, True, None, False); IG = ('Intel(R) UHD Graphics', 0x8086, False, 0, True); VT = ('AnyDesk Virtual', 0x1234, False, None, True)
put(); rs(); assert N.query() is None and G.cards() == [] and not G.multi() and G.check(E) == ''; print('✔ 0 張')
put(T); rs(); G.S['fake_dx'] = dx(('NVIDIA GeForce RTX 3060', 0x10DE, False, 1, True), SOFT); q = N.query(); assert set(q) == {'name', 'util', 'mem', 'mem_t', 'enc', 'dec', 'temp', 'nenc', 'drv'} and q['util'] == 40 and not G.multi(); c = G.cards()[0]; assert c['dml'] == 0 and c['caps']['hevc_b'] and G.machine() == '3060'; G.check(E); assert not LG; print('✔ 1 張：欄位跟以前一樣', q)
put(X, T); rs(); G.S['fake_dx'] = dx(IG, ('NVIDIA GeForce RTX 3060', 0x10DE, False, 1, True), VT, ('NVIDIA GeForce GTX 1080 Ti', 0x10DE, False, 5, False), SOFT)
c = {x['short']: x for x in G.cards()}; assert c['3060']['dml'] == 1 and c['1080 Ti']['dml'] == 3 and c['3060']['disp'] and not c['1080 Ti']['disp'] and G.machine() == '3060'; q = N.query(); assert q['name'].endswith('3060') and q['nenc'] == 3, q
k = c['1080 Ti']['caps']; assert k['hevc10'] and not k['hevc_b'] and not k['av1_enc'] and k['nvenc'] == 2; n = G.check(E); assert '多了 1080 Ti' in n and '580' in n, n; print('✔ 2 張：', n.replace('\n', '／')); ids = {x['short']: x['id'] for x in G.cards()}
put(T, X); rs(); assert {x['short']: x['id'] for x in G.cards()} == ids and G.check(E).count('變了') == 0; print('✔ 換插槽順序：代號一樣、不亂叫')
for x in G.S['fake_dx']: x['bus'] = None
rs(); c = {x['short']: x for x in G.cards()}; assert c['3060']['dml'] == 1 and c['1080 Ti']['dml'] == 3; print('✔ 問不到匯流排：用名稱對')
put(T, X.replace('|0|11264|90', '|0|11264|90')[:-1] + '1'); N.N['all_t'] = 0; assert len(N.query_all()) == 1 and N.query()['util'] == 40 and len(G.use(0)) == 1; print('✔ 一張讀不到：另一張照樣量')
put(T); assert len(N.query_all()) == 1 and not G.multi(); G.check(E); assert '少了 1080 Ti' in LG[-1], LG; print('✔ 拔掉：', LG[-1])
put(T, X); os.environ['VS_NVML_DRV'] = '596.10'; rs(); assert '不支援 1080 Ti' in G.check(E); os.environ.pop('VS_NVML_DRV'); print('✔ 驅動太新會說')
put(T, X, Y); rs(); assert [x['short'] for x in G.cards()] == ['3060', '1080 Ti #1', '1080 Ti #2'] and sum(x['disp'] for x in G.cards()) == 1; t = time.time(); [N.query_all() for _ in range(200)]; print(f'✔ 3 張；量一次 {(time.time() - t) * 5:.2f} 毫秒')
import vs_sched; vs_sched.S['me'] = ''; put(X, T); rs(); E.perf = types.SimpleNamespace(gpu={'name': 'NVIDIA GeForce GTX 1080 Ti'}); assert vs_sched.me(E) == '3060'; print('✔ 我是 3060')
