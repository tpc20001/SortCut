import sys, os, time, argparse
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'app'))
import numpy, PIL.Image
import vs_b2_worker as WM
WM.np = numpy; WM.Image = PIL.Image; WM.A = argparse.Namespace(cpu=True, data='/tmp/b2t/wtest', bare=False)
W = WM.Worker('/tmp/b2t/wtest')
def run(fp, **wf):
    info = {}; t0 = time.time()
    try: F, dur, stp = W.vframes(fp, 'ffmpeg', 'ffprobe', wf=wf or None, info=info); r = f"{len(F):3d} 張 片長 {dur:.0f}s 間隔 {stp:.1f}s 時間點 {[f[0] for f in F[:6]]}…{F[-1][0]}"
    except Exception as ex: r = f'失敗 {type(ex).__name__}: {ex}'
    print(f"  {os.path.basename(fp):10} {str(wf):34} {time.time() - t0:5.2f}s {r} {info or ''}")
for fp in ('/tmp/b2t/kf2s.mp4', '/tmp/b2t/kf60s.mp4', '/tmp/b2t/media/v/good01.mp4'):
    run(fp); run(fp, kf=1); run(fp, hw=1); run(fp, kf=1, hw=1); run(fp, stepx=2); run(fp, kf=1, scale=256)
