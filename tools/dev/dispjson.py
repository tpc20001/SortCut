import sys, json; sys.path.insert(0,__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..', '..', 'app')); import vs_spd as P
A=lambda i: P.ABOUT[i]
acts=[
 {'id':'ai_brain','label':'AI 大腦','state':'run','q':83212,'prog':64,'note':'看照片','about':A('ai_brain'),'speed':{'now':11.4,'avg':8.2,'unit':'張/秒','n':412000},'work':[{'what':'照片','n':81200,'gb':322.5,'x':8.2,'u':'張/秒','s':9902},{'what':'影片','n':2012,'gb':3480,'h':1210,'x':13.1,'u':'倍速','s':332519}],'left_s':342421,'all':{'p':64.1,'n':146000,'of':227200},'got':'看了照片 412000 張','bad':3,'still':22,'go':True,'tier':1,'share':45},
 {'id':'cut','label':'剪片／合併','state':'idle','q':0,'about':A('cut'),'speed':{'n':3,'h':.6,'unit':'倍速'},'got':'剪好 3 支'},
 {'id':'xfer','label':'搬檔','state':'run','q':2,'prog':41,'about':A('xfer'),'speed':{'now':38.4,'avg':31.2,'unit':'MB/s','n':812},'cur':{'what':'檔案','n':1,'gb':4.2},'work':[{'what':'要搬的檔','n':1210,'gb':812.4},{'what':'要放去上傳的','n':6,'gb':9.1}],'left_s':21300,'all':{'p':41.2,'n':850,'of':2061},'got':'搬了 1.6 TB','bad':2,'ask':'接上硬碟 有 1 筆搬檔在等它','go':True,'tier':1},
 {'id':'to480','label':'轉 480p','state':'idle','about':A('to480')},
 {'id':'conv','label':'轉檔','state':'wait','q':266,'block':'在 SortCut 按了暫停（12/26 09:13）','about':A('conv'),'left_s':287280,'speed':{'old':4.8,'unit':'倍速'},'work':[{'what':'TS 影片','n':201,'gb':1104,'h':322},{'what':'AVI 影片','n':42,'gb':61,'h':40},{'what':'重轉的影片','n':23,'gb':40,'h':21}],'all':{'p':0,'n':0,'of':266},'go':True,'tier':2},
 {'id':'slim','label':'影片瘦身','state':'idle','about':A('slim')},
 {'id':'smooth','label':'精華轉順滑版','state':'idle','about':A('smooth'),'q':0},
 {'id':'thumb','label':'預覽圖','state':'idle','q':0,'about':A('thumb')},
 {'id':'tidy','label':'整理（比對、檢查）','state':'idle','q':40,'about':A('tidy'),'work':[{'what':'檢查有沒有壞','n':40,'gb':1.2}],'speed':{'avg':1.4,'unit':'件/秒','n':5210},'x':0}]
V={'ok':True,'on':True,'sw':True,'url':'https://x.ts.net:9060','has_key':True,'me':'3060','me_set':'','mode':'central','tip':'效能調度：調度中（照中央分的份量跑）','dot':'#22c55e','open':'https://x.ts.net:9060/view','cpu_share':60,'reserve':5,'def':'','acts':acts,'mine':[{'id':a['id'],'label':a['label'],'state':a['state']} for a in acts]}
json.dump({'/api/sched':V},open('/tmp/b2t/disp.json','w'),ensure_ascii=False)
