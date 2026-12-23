# tools/dev：開發時自己跑的測試（不會打包進程式、雲端也不會跑）

都在 Linux 上跑：主程式那一半用 python3.11（只有標準函式庫），AI 工人用有 numpy／Pillow 的 python3，模型用假的（`fake`）。

| 檔案 | 做什麼 |
|---|---|
| `mk.py <資料夾>` | 做測試資料：12 支好影片、60 個壞的小影片、30 張照片、3 張壞照片 |
| `h.py` | 假的引擎＋假的 vs_dance／vs_yield（其他測試都 import 它） |
| `ta.py` | AI 大腦 2.0 整套跑一次（60 個壞檔排在最前面也要全部做完） |
| `tb.py B C D F` | 硬碟不見、掃描找回來＋壞檔再試、熱更新接手、讓路最多等多久 |
| `te.py` | 連續等不到畫面＝不記壞檔；FFmpeg 被限速時放寬 |
| `tm.py` | 索引認定一個模型、換模型、1.0 收掉、1.0 舊資料刪除 |
| `tl.py`／`pwl.py` | 🧪 AI 大腦分析整套跑一次／分析頁截圖 |
| `tv.py` | 抽畫面的幾種做法（關鍵畫面、顯示卡解碼、間隔、縮小）和自己退回 |
| `tq.py`／`pwq.py` | 2.0 搜尋（好幾樣、以圖找圖、日期、壞檔清單）／畫面 |
| `tbig.py [萬張]` | 很多畫面時的搜尋速度、記憶體 |
| `tw.py`／`tw2.py` | 「誰在用 CPU／GPU」的分組和算法 |
| `jscheck.py` | 手機頁的 JavaScript 語法（node --check） |
| `pw.py`／`pwh.py`／`mkst.py` | 用 Playwright 開手機頁、給假資料、截圖 |
| `undef.py 檔案…` | 簡單檢查有沒有用到沒定義的名字 |
| `rel.sh`／`poll.sh` | 發版（改版本、寫更新紀錄、推上去、等雲端打包） |

先 `python3 mk.py /tmp/b2t/media`，把 `ffslow.sh` 放到 `/tmp/b2t/`，再跑上面的。
