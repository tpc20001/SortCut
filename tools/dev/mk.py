"""做測試資料：python3 mk.py <dir>"""
import os, sys, subprocess, random
from PIL import Image
d = sys.argv[1]; os.makedirs(d + '/v/sub', exist_ok=True); os.makedirs(d + '/p/a', exist_ok=True); os.makedirs(d + '/bad', exist_ok=True)
rnd = random.Random(7)
for i in range(12):
    dur = 2 + i % 5; f = f"{d}/v/{'sub/' if i % 3 == 0 else ''}good{i:02d}.mp4"
    if os.path.exists(f): continue
    src = ['testsrc', 'testsrc2', 'smptebars', 'rgbtestsrc', 'yuvtestsrc'][i % 5]
    subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-f', 'lavfi', '-i', f'{src}=size=320x180:rate=10:duration={dur}', '-c:v', 'libx264', '-preset', 'ultrafast', '-pix_fmt', 'yuv420p', f], check=True)
for i in range(60):
    f = f'{d}/bad/broken{i:02d}.mp4'
    if not os.path.exists(f): open(f, 'wb').write(os.urandom(200 + i))      # 很小 → 照大小排會排最前面
for i in range(30):
    f = f"{d}/p/{'a/' if i % 2 else ''}pic{i:02d}.jpg"
    if not os.path.exists(f): Image.new('RGB', (320, 240), (rnd.randrange(256), rnd.randrange(256), rnd.randrange(256))).save(f, quality=85)
for i in range(3):
    f = f'{d}/p/broken{i}.jpg'
    if not os.path.exists(f): open(f, 'wb').write(b'not a jpeg' * 20)
print('ok', sum(len(fs) for _, _, fs in os.walk(d)))
