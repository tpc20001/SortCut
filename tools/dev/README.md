# tools/dev：開發時自己跑的測試（不會打包進程式）

CI 只跑其中這幾個：tg tgw th td tbg tdu thd tsp tcq tnow（看 `.github/workflows/build.yml`）。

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
| `tf.py` | 跳舞 AI 加速版（比一次、退回）＋每天比較 |
| `td.py`／`tbd.py` | 跳舞：壞檔再試、搬回去、很多結果時快不快 |
| `tc.py` | 設定檔合併存、熱更新接手、關程式收乾淨、舊設定收掉 |
| `tk.py` | 主程式優先：本來就久的請求不算卡住 |
| `tw.py`／`tw2.py` | 「誰在用 CPU／GPU」的分組和算法 |
| `jscheck.py` | 手機頁的 JavaScript 語法（node --check） |
| `pw.py`／`pwh.py`／`mkst.py` | 用 Playwright 開手機頁、給假資料、截圖 |
| `undef.py 檔案…` | 簡單檢查有沒有用到沒定義的名字 |
| `tsc.py`／`pwsc.py` | 🚦 效能調度中心：接真的中央跑一遍、中央壞掉的演練／畫面 |
| `tg.py`＋`fake_nvml.c` | 🎮 認得 0～3 張顯示卡（假的驅動） |
| `tdu.py`／`tdb.py`／`tgw.py` | 🎮 兩張假的卡：跳舞整套、AI 大腦、「誰在用」分卡 |
| `tbg.py` | 舊設定升級、50 萬筆資料庫開多快 |
| `tn.py` | 健康檢查、忘了收的東西等這一輪加的小測試 |
| `th.py` | 🩺 資料庫鎖、錯誤合成一條、記憶體曲線、開關程式 |
| `tsp.py` | 📊 每個功能在做什麼、多快、還剩多少（真的引擎和資料庫、假的時鐘；有 TikLive 就拿它的 sched.py 來收） |
| `rel.sh`／`poll.sh` | 發版（改版本、寫更新紀錄、推上去、等雲端打包） |

先 `python3 mk.py /tmp/b2t/media`，把 `ffslow.sh` 放到 `/tmp/b2t/`，再跑上面的。
| `txf.py` | 穩定搬檔・搬移：兩邊都有檔時，一樣的才刪來源、內容不同的兩個都留 |
| `tfo.py` | 🚦 停和繼續 80 項的驗收（真的中央、假的跳舞 AI） |
| `tge.py` | 🐢 慢慢搬（vs_gentle）：限速、忙就停、FFmpeg 直接複製也壓得住 |
| `thd.py` | 💃 跳舞分析交給 TikLive：手上的看完就停 → 出交接單 → 凍結；有 TikLive 的 `app/oldsc.py` 就真的拿它來讀 |
| `tcq.py` | 🔁 轉檔的來源：硬碟拔掉的不列、不能加、不算排隊；檔案不在的拿掉 |
| `tnow.py` | 🚦 中央說「馬上停」：FFmpeg 停在原地、從同一格接著轉；兩張卡各用幾 % |
| `convlive.py`／`brainlive.py` | 真的 FFmpeg 轉三支／AI 大腦跑影片，看效能調度報了什麼（要先有 `/tmp/b2t/mb3.mp4`、`/tmp/b2t/media_big`） |
| `dispjson.py`＋`cenview.py` | 假的回報資料／拿 TikLive 真的中央畫出來截圖（`TIK=` 指定 TikLive 的資料夾） |
| `sub.py` | 改程式用的小工具：`sub(檔案, [(舊, 新), …])`，每一段一定要剛好出現一次才換 |

關機收工的測試在 `tools/t_quit.py`（真的 Windows 才會跑後半段）。
