import os, sys, time, json, threading, tempfile, shutil
sys.path.insert(0,__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..', '..', 'app')); os.environ['VIDEOSIFT_SELFTEST']='1'
from pathlib import Path
import core, vs_spd as P, vs_sched as C, vs_xfer as X
P._c.__defaults__=(3.0,None)
R = Path(tempfile.mkdtemp()); [(R / d).mkdir() for d in ('Data','LOG','UPDATE')]; V=R/'v'; V.mkdir()
E = core.Engine(R, start=False, version='0'); E.ff='/usr/local/bin/ffmpeg'; E.ffprobe=shutil.which('ffprobe') or '/usr/local/bin/ffprobe'
for i in range(3):
    os.system(f"ffmpeg -hide_banner -loglevel error -y -i /tmp/b2t/mb3.mp4 -c copy -f mpegts {V}/t{i}.ts")
E.cfg.d.update(roots=[str(V)], cv_enc='cpu', cv_n=2, cv_per_disk=2, cv_mode='fixed'); E.retired=False; E.scan_st['running']=True; E._scan([str(V)])
for r in E.db.q('SELECT id,path FROM files'):
    p=core.probe(E.ffprobe, r['path']); E.db.x('UPDATE files SET probed=1,has_v=1,dur=?,vcodec=?,w=?,h=?,fps=?,acodecs=? WHERE id=?',(p.get('dur'),p.get('vcodec'),p.get('w'),p.get('h'),p.get('fps'),p.get('acodecs') or '',r['id']))
print('added', E.conv_add([r['id'] for r in E.db.q('SELECT id FROM files')]))
E.boot_go=True; E.gpu_st['checked']=True; E.bg_hold=lambda k: False; E.bg_cap=lambda k,n: n
threading.Thread(target=E._conv_boss, daemon=True).start(); C.S['E']=E; t0=time.time(); last=None
while time.time()-t0 < 100:
    L=C.actions(E); a=next(x for x in L if x['id']=='conv'); s=json.dumps({k:a.get(k) for k in ('state','prog','speed','cur','work','left_s','all','got','q','note','need')}, ensure_ascii=False)
    if s!=last and int(time.time()-t0)%8<2: print(round(time.time()-t0), s, flush=True)
    last=s
    if a['state']=='idle' and time.time()-t0>30 and not a.get('q'): break
    time.sleep(2)
print('ledger', json.dumps(P.S['led'], ensure_ascii=False)[:300]); print([dict(r) for r in E.db.q('SELECT name,cv_state,cv_err,cv_osz,cv_nsz FROM files')])
os._exit(0)
