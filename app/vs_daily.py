"""每天比一次（V0.9.04）：主程式記憶體、CPU、跳舞和 AI 大腦的速度，今天跟昨天差多少，寫進 LOG；FFmpeg 換版本也提醒. 每 3 分鐘被叫一次（在背景那條線），很輕."""
import json, os, subprocess, sys, time
from pathlib import Path

NOWIN = 0x08000000 if os.name == 'nt' else 0
S = sys.__dict__.setdefault('_vs_daily', {})


def _f(E): return Path(E.data) / 'daily.json'


def load(E):
    try: return json.loads(_f(E).read_text(encoding='utf-8'))
    except Exception: return {}


def ff_check(E):
    """FFmpeg 版本：開程式時記一次；跟上次不一樣就寫清楚（換版本有時候行為會變，例如 8.1 的 -readrate）."""
    if S.get('ff'): return
    S['ff'] = 1
    try: v = subprocess.run([str(E.ff), '-hide_banner', '-version'], capture_output=True, timeout=30, creationflags=NOWIN, stdin=subprocess.DEVNULL).stdout.decode('utf-8', 'ignore').splitlines()[0].split(' Copyright')[0][:120]
    except Exception: return
    old = E.cfg.get('ff_ver') or ''
    if old == v: E.log.w(f'FFmpeg：{v}')
    else: E.cfg.set('ff_ver', v); E.log.w(f'⚠ FFmpeg 換版本了：{old} → {v}（如果之後轉檔、AI 看影片怪怪的，先想到這個）' if old else f'FFmpeg：{v}')


def census(E):
    """主程式的記憶體是誰在用（抽樣估計，最多 60 秒，看一點就讓一下）：寫進 LOG 和 Data/mem_census.json."""
    try:
        import vs_memcensus as M; A = sys.modules.get('app') or sys.modules.get('__main__'); r = M.run(E, vars(A) if A else {}, sides=None, budget=60.0)
        E.log.w(M.brief(r)); (Path(E.data) / 'mem_census.json').write_text(json.dumps(r, ensure_ascii=False), encoding='utf-8')
    except Exception as ex: E.log.w(f'記憶體抽樣沒成：{type(ex).__name__}: {ex}'[:200])


def tick(E):
    ff_check(E); D = load(E); d = time.strftime('%Y%m%d'); x = D.setdefault(d, {'n': 0, 'mem': 0.0, 'memx': 0, 'cpu': 0.0})
    try:
        import vs_brain2 as B; mb = B.main_mb()
    except Exception: mb = 0
    try: import vs_health; vs_health.tick(E, mb)                                 # V0.9.11 🩺 記憶體曲線
    except Exception: pass
    x['n'] += 1; k = x['n']; x['mem'] = round(x['mem'] + (mb - x['mem']) / k, 1); x['memx'] = max(x['memx'], round(mb)); c = float(getattr(getattr(E, 'perf', None), 'cpu', 0) or 0); x['cpu'] = round(x['cpu'] + (c - x['cpu']) / k, 1)
    for u in getattr(getattr(E, 'perf', None), 'gpus', None) or []:                 # V0.9.12 兩張卡：每張平均用幾 %
        g_ = x.setdefault('g', {}).setdefault(u['short'], [0, 0.0]); g_[0] += 1; g_[1] = round(g_[1] + (float(u['util']) - g_[1]) / g_[0], 2)
    try:
        import vs_dance as DN; p = DN.per_hour_gb()
        if p: x['dgb'] = max(x.get('dgb') or 0, p)
    except Exception: pass
    try:
        import vs_who; vs_who.quick(E)                                           # 最近 1 小時哪一件用最多（3 分鐘記一次）
    except Exception: pass
    if time.time() - S.setdefault('t0', time.time()) > 1500 and time.time() - S.get('mc', 0) > 12 * 3600: S['mc'] = time.time(); census(E)
    new = S.get('d') not in (None, d) or (S.get('d') is None and len(D) > 1 and D.get(sorted(D)[-2], {}).get('said') is None)
    S['d'] = d
    if time.time() - S.get('pth', 0) > 6 * 3600:                                # V0.9.06 小縮圖太多就清最舊的
        S['pth'] = time.time()
        try: import vs_brain2; vs_brain2.pth_trim(E)
        except Exception: pass
    if new: say(E, D, d)
    D = {k: D[k] for k in sorted(D)[-60:]}; f = _f(E); t = f.with_suffix('.tmp'); t.write_text(json.dumps(D), encoding='utf-8'); os.replace(str(t), str(f))


def row(E, D, d):
    """這一天的數字：[[名字, 值, 單位]]."""
    x = D.get(d) or {}; o = [['主程式記憶體（平均）', round(x['mem'] / 1024, 2), 'GB'], ['主程式記憶體（最高）', round(x['memx'] / 1024, 2), 'GB'], ['整台 CPU（平均）', x['cpu'], '%']] if x.get('n') else []
    for n_, v_ in sorted((x.get('g') or {}).items()): o.append([f'顯示卡 {n_}（平均）', round(v_[1], 1), '%'])
    if x.get('dgb'): o.append(['跳舞 AI 最快一小時', x['dgb'], 'GB'])
    try:
        import vs_brain2 as B; s = json.loads((B.ddir(E) / 'speed.json').read_text(encoding='utf-8')).get(d) or {}
        if (s.get('p') or [0, 0, 0])[2] > 60: o.append(['AI 大腦照片每小時', int(s['p'][0] / s['p'][2] * 3600), '張'])
        if (s.get('v') or [0, 0, 0])[2] > 60: o.append(['AI 大腦影片', round(s['v'][1] / s['v'][2], 1), '×'])
    except Exception: pass
    return o


def say(E, D, today):
    L = [k for k in sorted(D) if k < today]
    if not L or D[L[-1]].get('said'): return
    a = row(E, D, L[-1]); b = {n: v for n, v, _u in row(E, D, L[-2])} if len(L) > 1 else {}; D[L[-1]]['said'] = 1
    if a: E.log.w(f'📅 {L[-1][4:6]}/{L[-1][6:]} 的數字：' + '；'.join(f'{n} {v}{u}' + (f'（前一天 {b[n]}{u}）' if n in b else '') for n, v, u in a))
