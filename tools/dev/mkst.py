"""從真的 status() 做出幾種狀態的假資料（給頁面測試）"""
import h, json, time, os, sys
B, E, D, Y = h.setup(fresh=False)
E.cfg.set('b2_roots', [{'path': 'F:\\', 'photo': True, 'video': True}, {'path': 'D:\\手機備份\\2024', 'photo': True, 'video': False}])
base = {'ok': True, 'alive': True, 'info': {'files': 239412, 'done': 220318, 'todo': 14086, 'bad': 3122, 'gone': 1886, 'photos': 203911, 'videos': 35501}, 'err': '', 'roots': E.cfg.get('b2_roots'), 'model': 'ViT-B-16-SigLIP2__webli',
        'n': {'files': 239412, 'done': 220318, 'todo': 14086, 'bad': 3122, 'gone': 1886, 'photos': 203911, 'videos': 35501, 'todo_p': 12, 'todo_v': 14074, 'bad_p': 310, 'bad_v': 2812, 'done_p': 203200, 'done_v': 17118, 'retry': 37,
              'in_p': 12, 'in_v': 13200, 'off_p': 0, 'off_v': 0, 'out_p': 0, 'out_v': 874, 'off': [], 'errs': [['等太久都沒有畫面（硬碟太忙或被限速）', 2410], ['抽不到畫面（檔案壞了、太短或不是影片）', 402], ['圖片打不開（壞了或不是圖片）', 310]]}}
def mk(name, job, ev, yld='', alive=True, cap=None, **kw):
    st = json.loads(json.dumps(base)); st['job'] = job; st['ev'] = {'job': ev}; st.update(kw)
    B.G['yld'] = yld; B.G['yld_t0'] = time.time() - 412 if yld else 0; Y.obj.th['set'] = cap
    class T:
        def is_alive(s): return alive
    B.G['jt'] = T(); B.G['ev'] = st['ev']; E.cfg.set('b2_job', job)
    st['diag'] = B.diag(E, st); json.dump({'/api/b2': {'_get': st, '_post': {'list': {'ok': True, 'total': 0, 'off': 0, 'items': []}, 'dirs': {'ok': True, 'folder': '', 'here': None, 'dirs': []}}}}, open(f'/tmp/b2t/st_{name}.json', 'w', encoding='utf-8'), ensure_ascii=False)
    print(name, '→', st['diag']['head']); [print('    ', x) for x in st['diag']['lines']]
run = {'run': True, 'phase': 'videos', 'state': 'run', 'msg': '影片：做好 1,204，還有 13,200（現在：2024-11-03 東京 4K.mp4）', 'cur': 'F:\\旅遊\\2024-11-03 東京 4K.mp4', 'done': 1204, 'left': 13200, 'per_hour': 310, 'x': 41.2, 'eta': 152000, 'rem_sec': 6300000, 'done_sec': 560000, 'est_n': 17118, 'dev': 'DirectML（顯示卡）'}
mk('run', {'on': True, 'phase': 'videos'}, run)
mk('yield', {'on': True, 'phase': 'videos'}, run, yld='輪到 💃 跳舞精華用顯示卡（一邊一件）')
mk('cap', {'on': True, 'phase': 'videos'}, dict(run, dev='CPU（顯示卡算不動，先用 CPU，會很慢；每 10 分鐘再試一次顯示卡）'), cap=5.0)
mk('retry', {'on': True, 'phase': 'videos'}, dict(run, state='retry', until=time.time() + 290, tries=3, why='連續 3 支影片都等不到畫面（硬碟太忙、或 FFmpeg 被限速？）', msg='⚠ 連續 3 支影片都等不到畫面（硬碟太忙、或 FFmpeg 被限速？）（5 分鐘後自己再試）'))
mk('idle', {'on': False, 'phase': 'videos', 'stop_t': time.time() - 3 * 86400, 'stop_by': '在後台按了「全部停」'}, {'run': False, 'phase': 'videos', 'state': 'stopped', 'msg': '停了'}, alive=False)
mk('olddone', {'on': False, 'phase': 'done'}, {'run': False, 'phase': 'done', 'msg': '全部做完了'}, alive=False)
