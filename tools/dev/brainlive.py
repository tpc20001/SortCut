import sys, os, time, json
sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import h
B, E, D, Y = h.setup('/tmp/b2t/data_live')
import vs_spd as P, vs_sched as C
C.share = lambda a: 100.0
M='/tmp/b2t/media_big'; P._c.__defaults__=(3.0,None)
B.root_add(E, M, photo=False, video=True); B.job_start(E); t0=time.time(); seen=set()
while time.time()-t0 < 100:
    W = C._doing(E); P.tick(E, {'ai_brain'} if 'ai_brain' in W else ())
    o = P.more(E, 'ai_brain', 'run' if 'ai_brain' in W else 'idle')
    ph = (B.G['ev'].get('job') or {}).get('phase')
    k = (ph, round((time.time()-t0)/8))
    if k not in seen: seen.add(k); print(ph, json.dumps({x: o.get(x) for x in ('speed','cur','work','left_s','all','got','prog','note','q')}, ensure_ascii=False), flush=True)
    if ph == 'done' and time.time()-t0>20: break
    time.sleep(2)
B.shutdown() if hasattr(B,'shutdown') else None
os._exit(0)
