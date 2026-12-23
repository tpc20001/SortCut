"""主程式優先：本來就久的手機請求不算卡住；記憶體抽樣跑得起來."""
import os, sys, time, types
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'app'))
import vs_mainfirst as M, vs_web as W, vs_daily as Y
R = M._reg(); M.WEB_LIMIT = 0.05; R['engs'] = [types.SimpleNamespace(cfg={}, log=types.SimpleNamespace(w=print), data='/tmp')]
q = W.Req('POST', '/api/dance', {}, {}, b'{"a":"list","x":1}', ''); assert W._act(q) == '?a=list'
n0 = R['n']
for i in range(4): R['beat'] = time.time(); k = M.web_begin('/api/dance?a=list'); time.sleep(0.07); R['beat'] = time.time(); M.web_end(k)
print(M.KN, 'trip', R['n'] - n0); assert not M._web_counts('/api/dance?a=list') and M._web_counts('/api/dance?a=x'); Y.census(R['engs'][0]); print('✔')
