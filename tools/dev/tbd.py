"""手機頁很多格時卡不卡：3000 支跳舞結果、2000 個搜尋結果（量主執行緒被佔多久）."""
import json, asyncio, sys, time
sys.argv = ['x']; import pw
rows = [{'p': f'F:\\a\\人{i%40}-20260101-{i}.mp4', 'n': f'人{i%40}-20260101-{i}.mp4', 'who': f'人{i%40}', 'day': '20260101', 'z': 10**9, 'st': 'dance', 'err': '', 'dur': 3600, 'segs': [[1, 90, .9]] * 5, 'dl': 445, 'out': f'F:\\o\\{i}.mp4', 'oz': 10**7, 'like': False, 'fav': False, 'by': '4080', 'part': 0, 'ft': 1, 'sm': False} for i in range(3000)]
class C(dict):
    def set(s, k, v): s[k] = v
import types, vs_dance as D, os
D.TK = False
T = '/tmp/b2t/tbd'; os.makedirs(T + '/s', exist_ok=True); os.makedirs(T + '/o', exist_ok=True)
E = types.SimpleNamespace(data=T, ff='ffmpeg', ffprobe='ffprobe', cfg=C(dance={'src': T + '/s', 'out': T + '/o'}), log=types.SimpleNamespace(w=print)); st = json.loads(json.dumps(D.state(E))); st['rows'] = rows
LT = "(()=>{window.__lt=[];new PerformanceObserver(l=>l.getEntries().forEach(e=>__lt.push(Math.round(e.duration)))).observe({type:'longtask',buffered:true});return new Promise(r=>setTimeout(()=>r(__lt),6000))})()"
e, r = asyncio.run(pw.main('tool/dance', '/tmp/b2t/big1.png', {'/api/dance': {'_get': st, '_post': {}}}, 390, 844, 3000, LT)); print('跳舞 3000 支：長工作（毫秒）', r, e[:2])
