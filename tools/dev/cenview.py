import os, sys, json, time, types, shutil, threading, importlib.util, asyncio, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
TK=os.environ.get('TIK','/home/claude/tik')+'/app'; M={}
def load(n):
    if n not in M:
        sp=importlib.util.spec_from_file_location(n, f'{TK}/{n}.py'); m=importlib.util.module_from_spec(sp); M[n]=m; sp.loader.exec_module(m)
    return M[n]
T='/tmp/b2t/cenv'; shutil.rmtree(T,ignore_errors=True); os.makedirs(T); PACKAGE_ROOT=T; APP_VERSION='1.6.26'
def _side_module(n): return load(n)
class Win:
    sysmon=types.SimpleNamespace(data={'cpu':10})
    def _hlp_role(s): return False
    def pc_role(s): return 'main'
W=Win(); K=load('sched')
class Hd(BaseHTTPRequestHandler):
    def log_message(s,*a): pass
    def do_GET(s): K.handle(W,s,'GET')
    def do_POST(s): K.handle(W,s,'POST')
srv=ThreadingHTTPServer(('127.0.0.1',0),Hd); srv.daemon_threads=True; threading.Thread(target=srv.serve_forever,daemon=True).start(); U=f'http://127.0.0.1:{srv.server_port}'
key=K.key(W); K.cfg(W)['enabled']=True
acts=json.load(open('/tmp/b2t/disp.json',encoding='utf-8'))['/api/sched']['acts']
for a in acts:
    for k in ('go','tier','share'): a.pop(k,None)
    a['kind']='compute' if a['id']=='ai_brain' else 'cpu'
def rep():
    d={'v':2,'from':'3060','app':'SortCut','ver':'V0.9.24','actions':acts,'obey':True,'ui':3,'rev':4,'idle_s':900,'sys':{'cpu':41,'ram':52,'gpu':63,'vram':[7.1,12.0],'disk':[{'n':'E','busy':35}]},'use':{'cpu':22}}
    rq=urllib.request.Request(U+'/api/sched/report',data=json.dumps(d).encode(),headers={'Content-Type':'application/json','X-Sched-Key':key}); return json.loads(urllib.request.urlopen(rq).read())
r=rep(); print(r.get('ok'), list((r.get('actions') or {}).get('conv') or {}))
import hashlib,hmac
vk=hmac.new(key.encode(),b'sched-view',hashlib.sha256).hexdigest()[:40]
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        for w in (390,900):
            pg=await (await b.new_context(viewport={'width':w,'height':1500},device_scale_factor=2)).new_page(); await pg.goto(f'{U}/view#v={vk}'); rep(); await pg.wait_for_timeout(2500); await pg.screenshot(path=f'/tmp/b2t/cen_{w}.png'); 
        await b.close()
asyncio.run(main()); os._exit(0)
