"""SortCut 手機網頁（V0.1.51：介面、操作方式照 TikLive V0.8.18 的風格）— 整個頁面（HTML＋CSS＋JS，一個檔，不用網路上的東西）。
__VER__ 會換成程式版本。"""

PAGE = r"""<!doctype html>
<html lang="zh-Hant" data-mode="dark"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#0a0e13"><meta name="mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-capable" content="yes">
<link rel="manifest" href="manifest.webmanifest"><link rel="icon" href="icon-192.png"><link rel="apple-touch-icon" href="apple-touch-icon.png">
<title>SortCut</title>
<style>
.vgT.scn{box-shadow:inset 4px 0 0 #ff8a3c}.vgT.stc{filter:brightness(.35)}.vgT.hot{box-shadow:inset 0 -4px 0 #ff4d6d}.vgT.hot.scn{box-shadow:inset 4px 0 0 #ff8a3c,inset 0 -4px 0 #ff4d6d}.vgT.stc::after{content:'😴';position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-size:18px}
body.bnav:not(.pc) nav#tabs{position:fixed;left:0;right:0;bottom:0;z-index:60;background:var(--nav);padding:6px 8px calc(6px + env(safe-area-inset-bottom));border-top:1px solid var(--line);margin:0}body.bnav:not(.pc) main#v{padding-bottom:78px}body.bnav.fopen nav#tabs,body.bnav .vbox~nav#tabs{display:none}
body.pv .c .th,body.pv .vgT,body.pv video,body.pv .pc2 img,body.pv .rvT{filter:blur(18px) saturate(.6)}body.pv .c .th:active,body.pv .vgT:active{filter:none}
:root{--bg:#0e1116;--nav:#0a0e13;--panel:#11161c;--card:#151a21;--line:#252c35;--line2:#2a3340;--text:#e8ecf2;--strong:#fff;--sub:#8994a4;--muted:#7f8a99;--hover:#161e28;
--tab:#11161c;--tabon:#202a35;--tabline:#405064;--head:#191f27;--headtext:#aeb7c4;--chart:#0d1218;--grid:#26303b;--vline:#43d9ff;--track:#2a3038;--btn:#171d26;--btnh:#222b37;--sel:#263342;
--green:#45d483;--red:#ff4d6d;--purple:#9b6dff;--orange:#f0ad4e;--pink:#ff5c8a;--blue:#4dc9ff;--accent:#e51e63;--safe:env(safe-area-inset-bottom,0px);
--S:#ffc94d;--A:#45d483;--E:#4dc9ff;--F:#ff4d6d;--fs:14px}
html[data-mode=light]{--S:#c99400;--A:#1f9d55;--E:#1386c4;--F:#d92b4b;--bg:#f3f5f8;--nav:#e8ecf1;--panel:#ffffff;--card:#ffffff;--line:#d5dce4;--line2:#c2cbd6;--text:#1b2430;--strong:#0b121a;--sub:#5d6978;--muted:#6b7685;--hover:#dde4ec;
--tab:#e8ecf1;--tabon:#ffffff;--tabline:#6f9fd3;--head:#eef1f5;--headtext:#3d4856;--chart:#ffffff;--grid:#e6ebf0;--vline:#0a84c6;--track:#dfe5ec;--btn:#ffffff;--btnh:#e7ecf2;--sel:#d3e6fb}
*{box-sizing:border-box;-webkit-tap-highlight-color:transparent}
html,body{margin:0;background:var(--bg);color:var(--text);font:var(--fs)/1.4 system-ui,-apple-system,"Segoe UI","Microsoft JhengHei","PingFang TC",sans-serif}
button{font:inherit;cursor:pointer;color:inherit}
header{position:sticky;top:0;z-index:20;background:var(--nav);border-bottom:1px solid var(--line);padding-top:env(safe-area-inset-top,0px)}
.bar{display:flex;align-items:center;justify-content:space-between;padding:8px 12px 6px}
.logo{font-weight:800;font-size:15px;color:var(--strong);display:flex;align-items:center;gap:7px;letter-spacing:.2px;white-space:nowrap;flex:none}
.logo i{width:9px;height:9px;border-radius:50%;background:var(--accent);box-shadow:0 0 8px var(--accent)}
.logo img{width:24px;height:24px;border-radius:7px;flex:none}
.pcn{font-size:12px;font-weight:800;margin-left:2px;white-space:nowrap}
.inst{background:var(--accent);color:#fff;border:0;border-radius:14px;padding:4px 11px;font-weight:800;font-size:12.5px}
.clk{font-size:11px;color:var(--sub);font-variant-numeric:tabular-nums}.rt{display:flex;align-items:center;justify-content:flex-end;gap:8px;min-width:0;flex:1;margin-left:8px}
.ver{font-size:11px;color:var(--sub);border:1px solid var(--line);border-radius:8px;padding:1px 6px;white-space:nowrap;font-variant-numeric:tabular-nums}
nav#tabs{display:flex;gap:6px;padding:0 10px 8px}
/* V0.2.13 🖥 網頁版（照 TikLive 的「網頁版」：電腦／平板的大螢幕版面；同一個網址，記在這台的瀏覽器） */
:root{--pw:min(50vw,900px)}
body.pc #app{display:grid;grid-template-columns:210px minmax(0,1fr);min-height:100vh}
body.pc header{position:sticky;top:0;height:100vh;border-bottom:0;border-right:1px solid var(--line);display:flex;flex-direction:column;overflow:auto;padding-bottom:150px}
body.pc .bar{flex-direction:column;align-items:stretch;gap:8px;padding:12px}
body.pc .bar .rt{justify-content:flex-start;flex-wrap:wrap;margin-left:0}
body.pc .logo{font-size:17px}
body.pc #tabs{flex-direction:column;gap:4px;padding:6px 10px}
body.pc #tabs button{flex:none!important;width:100%;text-align:left;padding:10px 12px;font-size:14px}
body.pc #sysFab{left:10px;top:auto;bottom:12px;transform:none;flex-direction:column;align-items:stretch;width:190px}
body.pc #sysFab button{height:30px;font-size:12.5px}
body.pc #v{padding:12px 16px 40px;min-width:0}
body.pc .fxw{display:grid;grid-template-columns:300px minmax(0,1fr);gap:14px;align-items:start}
body.pc #ftree{position:sticky;top:12px;max-height:calc(100vh - 24px);overflow:auto;background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:8px}
body.pc.fopen #v{padding-right:calc(var(--pw) + 16px)}body.pc.fopen #ftree{display:none}body.pc.fopen .fxw{grid-template-columns:minmax(0,1fr)}
body.pc #fov{left:auto;right:0;width:var(--pw);border-left:1px solid var(--line);box-shadow:-8px 0 24px rgba(0,0,0,.35)}
body.pc #fov .rph{padding-top:10px}
body.pc #cutbar{left:auto;right:0;width:var(--pw)}
.vsw{font-size:11.5px;padding:2px 8px;border:1px solid var(--line);border-radius:8px;background:var(--card);color:var(--text);white-space:nowrap}
nav#tabs button{flex:2;background:var(--tab);border:1px solid var(--line);color:var(--sub);border-radius:9px;padding:8px 0;font-weight:700;white-space:nowrap}
nav#tabs button.on{background:var(--tabon);border-color:var(--tabline);color:var(--strong)}nav#tabs button.tset{flex:1;font-size:13px}nav#tabs button.tbg{flex:1.5;font-size:12.5px}
main{padding:10px 10px calc(30px + var(--safe))}
.search{width:100%;background:var(--card);border:1px solid var(--line);border-radius:9px;color:var(--text);padding:9px 11px;font:inherit;font-size:16px;outline:none}.search:focus{border-color:var(--tabline)}
.tools{display:flex;gap:8px;align-items:center}.tools .search{flex:1;min-width:0}
.seg{display:flex;border:1px solid var(--line);border-radius:9px;overflow:hidden;flex:none}
.seg button{background:var(--card);border:0;border-left:1px solid var(--line);color:var(--sub);height:40px;min-width:34px;padding:0 9px;font-weight:800}
.seg button:first-child{border-left:0}.seg button.on{background:var(--tabon);color:var(--strong)}
.sh{display:flex;align-items:center;gap:8px;font-weight:800;font-size:13px;margin:14px 2px 8px;padding-bottom:5px;border-bottom:1px solid var(--line);color:var(--sub)}
.panel{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:10px;margin-bottom:10px}
.pill{background:var(--btn);border:1px solid var(--line);color:var(--text);border-radius:9px;padding:6px 11px;font-weight:700;font-size:13px;white-space:nowrap}
.pill:active{background:var(--btnh)}.pill.on{background:var(--tabon);border-color:var(--tabline);color:var(--strong)}.pill.acc{background:var(--accent);border-color:var(--accent);color:#fff}
.pill.ok{border-color:var(--green);color:var(--green)}.pill.wa{border-color:var(--orange);color:var(--orange)}.pill.er{border-color:var(--red);color:var(--red)}.pill:disabled{opacity:.45}
.row{display:flex;gap:6px;align-items:center;flex-wrap:wrap}.grow{flex:1;min-width:0}
.mu{color:var(--sub);font-size:12px}
.empty{color:var(--sub);text-align:center;padding:34px 0}
.back{background:none;border:0;color:var(--vline);font-size:15px;padding:2px 0 8px}
.tlh{display:flex;align-items:center;gap:10px;margin:0 0 8px}.tlh b{font-size:16px;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.tlh .back{width:36px;height:36px;padding:0;border-radius:10px;border:1px solid var(--line);background:var(--tab);color:inherit;font-size:20px;flex:none}
.tgh{font-weight:800;font-size:14px;margin:14px 2px 6px;color:var(--sub)}
.wsGrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:8px}
.xfHero{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin:4px 0 8px;padding:12px;border-radius:14px;background:linear-gradient(160deg,rgba(47,155,255,.14),rgba(77,214,138,.08));border:1px solid rgba(127,127,127,.25)}.xfHero>div{display:flex;flex-direction:column}.xfHero small{opacity:.7;font-size:11px}.xfHero b{font-size:22px;font-weight:800;font-variant-numeric:tabular-nums}.xfHero b small{font-size:12px;opacity:.7}.xfHero em{font-style:normal;font-size:11px;opacity:.7}.xfHero .hl b{color:#4dd68a}.xfDks{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:8px;margin-bottom:8px}.xfDk{border:1px solid rgba(127,127,127,.3);border-top:3px solid #2f9bff;border-radius:12px;padding:8px 10px;background:rgba(0,0,0,.12)}.xfDk.bad{border-color:#c62828}.xfDh{display:flex;align-items:center;gap:6px}.xfDh i{font-style:normal;font-size:11px;padding:1px 7px;border-radius:9px;background:rgba(127,127,127,.2)}.xfDh i.on{background:#1e7d4a;color:#fff}.xfBz{margin-left:auto;font-size:24px;font-weight:800;font-variant-numeric:tabular-nums;color:#4dc9ff}.xfBz small{font-size:12px}.warm{color:#f0ad4e!important}.hot{color:#ff5252!important}.rsMini i.warm{background:#f0ad4e}.rsMini i.hot{background:#ff5252}.xfDg{display:grid;grid-template-columns:1fr 1fr;gap:6px;margin:6px 0}.xfDg>div{background:rgba(0,0,0,.15);border-radius:8px;padding:5px 8px;display:flex;flex-direction:column}.xfDg small{font-size:10px;opacity:.7}.xfDg b{font-size:16px;font-variant-numeric:tabular-nums}.xfDio{font-size:12px;opacity:.9}.xfUse{margin-top:5px}.xfUse small{font-size:11px;opacity:.85}.xfDraft{display:flex;gap:8px;align-items:stretch}.xfCol{flex:1;min-width:0;display:flex;flex-direction:column;gap:6px}.xfCh{font-weight:700;font-size:13px}.xfArrow{align-self:center;font-size:22px;opacity:.6}@media(max-width:620px){.xfDraft{flex-direction:column}.xfArrow{transform:rotate(90deg)}.xfHero b{font-size:17px}}.xfList{min-height:64px;max-height:460px;overflow:auto;border:1.5px dashed rgba(127,127,127,.45);border-radius:10px;padding:4px}.xfIt{display:flex;align-items:center;gap:6px;padding:4px 6px;border-bottom:1px solid rgba(127,127,127,.12);font-size:13px}.xfIt span{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.xfIt.none{opacity:.55}.xfAdv{margin:4px 0;border:1px solid rgba(127,127,127,.25);border-radius:10px;padding:4px 8px}.xfAdv>summary{cursor:pointer;font-size:13px;padding:3px 0}.xfTag{font-style:normal;font-size:11px;margin-left:6px;padding:1px 7px;border-radius:9px;background:rgba(47,155,255,.2)}.xfIt.dup,.xfTr.dup{background:rgba(229,72,77,.16);color:#ff8a8a}.xfIt.prt,.xfTr.prt{background:rgba(240,173,78,.12)}.xfDp{font-style:normal;font-size:10px;margin-left:6px;padding:0 6px;border-radius:8px;background:#c62828;color:#fff;white-space:nowrap}.xfDp.part{background:#b7791f}.xfTw{border:0;background:transparent;color:inherit;width:20px;flex:none;padding:0;font-size:12px;cursor:pointer}.xfTree{border-left:2px solid rgba(47,155,255,.35);margin:0 0 4px 10px}.xfTr{display:flex;align-items:center;gap:5px;padding:2px 4px 2px calc(var(--d)*16px + 4px);font-size:12px;border-bottom:1px solid rgba(127,127,127,.08)}.xfTr.off{opacity:.42;text-decoration:line-through}.xfTn[data-act],.xfIt span[data-act]{cursor:pointer}.xfAct{gap:6px;background:rgba(47,155,255,.08)}.xfAct .pill{font-size:12px;padding:2px 10px}.xfTr input{margin:0;flex:none}.xfTn{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.xfTb{flex:0 0 70px;height:6px;border-radius:3px;background:rgba(127,127,127,.2);overflow:hidden}.xfTb b{display:block;height:100%;background:#2f9bff}.xfTr.dup .xfTb b{background:#e5484d}.xfTs{flex:0 0 64px;text-align:right;font-variant-numeric:tabular-nums}.xfTc{flex:0 0 58px;text-align:right;opacity:.6;font-variant-numeric:tabular-nums}.xfDd{margin-top:4px;background:#c62828!important;color:#fff!important;border-color:#c62828!important}.xfEst{flex:none;font-size:11px;opacity:.8;font-variant-numeric:tabular-nums}.xfEst.sc{color:#f0ad4e}.xfSum{font-size:13px;padding:6px 8px;border-radius:8px;background:rgba(47,155,255,.1)}.xfSum i{font-style:normal;color:#f0ad4e;font-size:12px}.xfSum.bad{background:rgba(198,40,40,.18)}.xfIt button{border:0;background:transparent;color:#ff6b6b;font-size:15px}.xfEmpty{text-align:center;opacity:.6;font-size:13px;padding:14px 6px}.rsGo.xfGo{background:linear-gradient(135deg,#1e7d4a,#2f9bff)}.rsGo.xfGo:disabled{opacity:.4}.xfJ{border:1px solid rgba(127,127,127,.28);border-left:4px solid #455a75;border-radius:12px;padding:8px 10px;margin:6px 0}.xfJ.xdrag{opacity:.5;outline:2px dashed #2f9bff}.xfJ.xdover{border-top:3px solid #4dd68a}.xfN{cursor:grab}.xfJ.run{border-left-color:#4dd68a;background:rgba(77,214,138,.05)}.xfJ.pause{border-left-color:#f0ad4e}.xfJ.done{opacity:.75;border-left-color:#2f9bff}.xfJ.fail{border-left-color:#c62828}.xfJh{display:flex;align-items:center;gap:8px}.xfN{font-weight:800;opacity:.6}.xfSt{color:#fff;font-size:12px;font-weight:700;padding:2px 9px;border-radius:10px}.xfPc{margin-left:auto;font-size:22px;font-variant-numeric:tabular-nums}.xfPc small{font-size:12px;opacity:.7}.xfRt{display:flex;gap:6px;font-size:13px;margin:4px 0;align-items:center;min-width:0}.xfRt span{min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.xfRt em{font-style:normal;opacity:.6;flex:none}.xfSt2{display:flex;flex-wrap:wrap;gap:4px 12px;font-size:12px;font-variant-numeric:tabular-nums}.xfLat,.xfMsg{font-size:11px;opacity:.75;margin-top:3px}.xfSpd{display:block;width:100%;height:34px;margin-top:4px;background:rgba(0,0,0,.12);border-radius:6px}.xfCur{font-size:11px;opacity:.7;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.xfCur em{font-style:normal;margin-left:6px}.xfBt{display:flex;gap:6px;flex-wrap:wrap;margin-top:6px}.xfBt button{border:1px solid rgba(127,127,127,.45);background:transparent;color:inherit;border-radius:12px;padding:3px 11px;font-size:12px}.rsStop{border-radius:12px;padding:12px 14px;margin:8px 0;font-size:14px}.rsStop.wait{background:rgba(240,173,78,.15);border:1px solid #f0ad4e;color:#f0c27a}.rsStop.ok{background:rgba(77,214,138,.13);border:1px solid #4dd68a}.rsVol{display:flex;flex-wrap:wrap;align-items:center;gap:8px;padding:6px 0;border-bottom:1px solid rgba(127,127,127,.15)}.rsVol>span{font-weight:800;color:#4dd68a}.rsVol.bad>span{color:#f0ad4e}.rsVol em{font-style:normal;opacity:.75;font-size:12px}.rsVol i{font-style:normal;font-size:12px;color:#4dd68a;margin-left:auto}.rsVol label{margin-left:auto;font-size:13px}.rsVol select{padding:4px 8px}.rsDrvs{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin:8px 0}@media(max-width:560px){.rsDrvs{grid-template-columns:1fr}}.rsDk{background:linear-gradient(180deg,rgba(0,0,0,.22),rgba(0,0,0,.08));border:1px solid color-mix(in srgb,var(--c) 45%,transparent);border-top:3px solid var(--c);border-radius:12px;padding:8px 10px}.rsDh{display:flex;align-items:center;gap:6px}.rsDh b{font-size:15px}.rsDh i{font-style:normal;font-size:11px;padding:1px 7px;border-radius:9px;background:color-mix(in srgb,var(--c) 22%,transparent);color:var(--c)}.rsDh span{margin-left:auto;font-size:22px;font-weight:800;font-variant-numeric:tabular-nums;color:var(--c)}.rsDh span.hot{color:#ff6b6b}.rsDl{display:flex;justify-content:space-between;font-size:10px;opacity:.6;margin-top:5px}.rsDl em{font-style:normal}.rsSv{width:100%;height:auto;display:block;border:1px solid color-mix(in srgb,var(--c) 35%,transparent);border-radius:4px;background:rgba(0,0,0,.18)}.rsSv:first-of-type{aspect-ratio:300/70}.rsSv{aspect-ratio:300/46}.rsGr line{stroke:color-mix(in srgb,var(--c) 18%,transparent);stroke-width:1;vector-effect:non-scaling-stroke}.rsDf{display:flex;justify-content:space-between;font-size:12px;margin-top:5px}.rsDf b{font-variant-numeric:tabular-nums}.rsDf i{display:inline-block;width:14px;height:0;border-top:2px solid var(--c);vertical-align:middle;margin-right:4px}.rsDf i.dash{border-top-style:dashed}.rsPace{position:sticky;top:0;z-index:5;background:var(--panel,#16202c);border:1px solid #2f9bff55;border-radius:12px;padding:10px 12px;margin-bottom:8px;box-shadow:0 4px 14px rgba(0,0,0,.25)}.rsPh{display:flex;align-items:center;gap:8px}.rsPh b{flex:1}.rsPv{font-size:20px;font-weight:800;color:#4dc9ff;font-variant-numeric:tabular-nums}.rsSm{border:1px solid #888;background:transparent;color:inherit;border-radius:16px;padding:4px 10px;font-weight:700}.rsSm.on{background:linear-gradient(135deg,#6a3df0,#2f9bff);border-color:transparent;color:#fff}#rsPct{width:100%;margin:8px 0 0;accent-color:#2f9bff;height:26px}#rsPct.dim{opacity:.4}.rsTick{display:flex;justify-content:space-between;font-size:10px;opacity:.55}.rsPi{font-size:12px;margin-top:4px;opacity:.9}.rsSeg{display:flex;flex-wrap:wrap;align-items:center;gap:4px;margin-top:6px;font-size:12px}.rsSeg button{border:1px solid rgba(127,127,127,.45);background:transparent;color:inherit;border-radius:12px;padding:2px 9px;font-size:12px}.rsSeg button.on{background:#2f9bff;border-color:#2f9bff;color:#fff}.rsSeg em{font-style:normal;opacity:.7;margin-left:4px}.rsPace details summary,.rsNext summary,details.rsWarn summary{cursor:pointer;font-size:12px;opacity:.8;margin-top:4px}.rsCardB{border-radius:12px}.rsRole{font-style:normal;font-size:11px;padding:1px 7px;border-radius:9px;background:rgba(47,155,255,.18);color:#7cc4ff;margin-right:4px}.rsHero{border-radius:14px;padding:12px;margin:8px 0;background:linear-gradient(160deg,rgba(47,155,255,.12),rgba(77,214,138,.08));border:1px solid rgba(127,127,127,.25)}.rsHt{display:flex;align-items:baseline;justify-content:space-between}.rsBig{font-size:40px;font-weight:800;font-variant-numeric:tabular-nums;line-height:1}.rsBig small{font-size:18px;margin-left:2px;opacity:.7}.rsSt{font-weight:700;padding:3px 10px;border-radius:12px;background:rgba(127,127,127,.2)}.rsSt.run{background:#1e7d4a;color:#fff}.rsSt.pause{background:#8a6d1f;color:#fff}.rsSt.done{background:#2f9bff;color:#fff}.rsBar.big{height:14px;border-radius:7px}.rsBar.big i{background:linear-gradient(90deg,#2f9bff,#4dd68a);transition:width .8s}.rsTiles{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:8px;margin:10px 0}.rsTile{background:rgba(0,0,0,.18);border-radius:10px;padding:8px 10px;display:flex;flex-direction:column}.rsTile small{opacity:.7;font-size:11px}.rsTile b{font-size:18px;font-variant-numeric:tabular-nums}.rsTile em{font-style:normal;font-size:11px;opacity:.75}.rsTile.hl{box-shadow:inset 0 0 0 1px #4dd68a}.rsTile.hl b{color:#4dd68a}.rsTile.bad b{color:#ff6b6b}.rsDrv{margin:6px 0}.rsDrv>div:first-child{display:flex;gap:6px;align-items:center;font-size:13px;flex-wrap:wrap}.rsDrv span{opacity:.8;font-size:12px}.rsMini{height:6px;border-radius:3px;background:rgba(127,127,127,.25);overflow:hidden;margin-top:3px}.rsMini i{display:block;height:100%;background:#4dd68a;transition:width .8s}.rsFile{border:1px solid rgba(127,127,127,.25);border-radius:12px;padding:8px 10px;margin:6px 0}.rsFile.idle{display:flex;gap:8px;align-items:center;opacity:.6}.rsFh{display:flex;gap:8px;align-items:center}.rsIc{width:30px;height:30px;border-radius:8px;display:flex;align-items:center;justify-content:center;flex:none}.rsFn{flex:1;min-width:0}.rsFn b{display:block;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.rsFn small{opacity:.75;font-size:11px}.rsFp{font-weight:800;font-variant-numeric:tabular-nums}.rsPath{display:block;font-size:10px;opacity:.5;word-break:break-all;margin-top:2px}.rsRec{max-height:420px;overflow:auto;border:1px solid rgba(127,127,127,.2);border-radius:10px}.rsR{display:flex;gap:8px;align-items:center;padding:5px 8px;border-bottom:1px solid rgba(127,127,127,.12)}.rsR>span{color:#4dd68a;font-weight:800}.rsR.bad>span{color:#ff6b6b}.rsR>div{flex:1;min-width:0}.rsR b{display:block;font-size:13px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.rsR small{font-size:11px;opacity:.7}.rsR em{font-style:normal;font-size:11px;opacity:.6;font-variant-numeric:tabular-nums}.rsCard{display:flex;align-items:center;gap:10px;margin:6px 0 10px;padding:12px 14px;border-radius:12px;background:linear-gradient(135deg,#7a1010,#c62828);color:#fff;text-decoration:none;border:2px solid #ff5252;box-shadow:0 0 0 3px rgba(255,82,82,.18)}.rsCard>i{font-style:normal;font-size:28px}.rsCard b{font-size:16px;display:block}.rsCard small{opacity:.9;display:block;margin-top:2px}.rsCard>div{flex:1;min-width:0}.rsCard>span{font-size:22px}.rsWarn{background:rgba(198,40,40,.14);border:1px solid #c62828;border-radius:10px;padding:10px;margin-bottom:8px}.rsRow{display:flex;align-items:center;gap:8px;margin:4px 0}.rsRow label{width:110px;flex:none}.rsRow select{flex:1;min-width:0;padding:6px}.rsGo{width:100%;padding:14px;margin:8px 0;font-size:17px;font-weight:700;color:#fff;background:#c62828;border:0;border-radius:12px}.rsBar{height:10px;border-radius:5px;background:rgba(127,127,127,.25);margin:6px 0;overflow:hidden}.rsBar i{display:block;height:100%;background:#4dd68a}.rsT{margin:3px 0}.rsU{font-size:12px;padding:2px 0;border-bottom:1px solid rgba(127,127,127,.15);word-break:break-all}.rsU span{color:#ff8a80;margin-right:6px;font-weight:700}.rsU em{float:right;font-style:normal;opacity:.7;margin-left:6px}.wsCard{display:flex;flex-direction:column;align-items:flex-start;gap:2px;padding:12px;border-radius:12px;border:1px solid var(--line);background:var(--card);color:inherit;text-align:left;cursor:pointer}
.wsCard i{font-style:normal;font-size:22px}.wsCard b{font-size:14px}.wsCard small{font-size:11.5px;opacity:.7;line-height:1.35}
.wsCard.pinned{box-shadow:inset 0 0 0 2px #ffc94d}.wsCard.pinned b::after{content:' 📌'}
.tbgS{padding:12px;border-radius:12px;border:1px solid rgba(63,182,242,.4);background:rgba(63,182,242,.1);font-size:13.5px;cursor:pointer;margin-bottom:6px}.tbgS span{float:right;opacity:.75}
.toast{position:fixed;left:50%;bottom:20vh;transform:translateX(-50%);background:rgba(20,24,32,.92);color:#fff;-webkit-backdrop-filter:blur(6px);backdrop-filter:blur(6px);border:1px solid var(--line2);padding:8px 14px;border-radius:10px;z-index:10000;font-size:13px;line-height:1.45;display:none;max-width:min(90vw,560px);text-align:center;box-shadow:0 6px 22px rgba(0,0,0,.45);pointer-events:none}
/* ---- 卡片（檔案總管） */
.grid{display:grid;grid-template-columns:repeat(var(--cols,2),minmax(0,1fr));gap:8px;touch-action:pan-y}
.c{background:var(--card);border:1px solid var(--line2);border-radius:9px;overflow:hidden;cursor:pointer;position:relative;min-width:0;-webkit-touch-callout:none;user-select:none;-webkit-user-select:none}
.c.sel{outline:3px solid var(--vline);outline-offset:-3px}
.c .th{aspect-ratio:16/9;background:#05080c center/cover no-repeat;display:flex;align-items:center;justify-content:center;color:var(--sub);font-size:11px;position:relative}
.c .du{position:absolute;right:4px;bottom:4px;font:600 11px/1.25 ui-monospace,Consolas,monospace;background:rgba(0,0,0,.6);color:#fff;padding:0 5px;border-radius:4px}
.c .cutb{position:absolute;top:5px;left:31px;height:22px;border-radius:6px;font-weight:800;font-size:11.5px;display:flex;align-items:center;padding:0 6px;background:#2f8fe0;color:#fff;white-space:nowrap}.c .cutb.run{background:#f0a030;color:#0b0e13}.c .cutb.nog{left:5px}
.c .gb{position:absolute;top:5px;left:5px;min-width:22px;height:22px;border-radius:6px;font-weight:800;font-size:13px;display:flex;align-items:center;justify-content:center;color:#fff;padding:0 5px}
.c .fl{position:absolute;top:5px;right:6px;font-size:12px;text-shadow:0 0 3px #000}
.c .ck{display:none;position:absolute;right:6px;top:6px;width:22px;height:22px;border-radius:50%;border:2px solid #fff;background:rgba(0,0,0,.4)}
.grid.selmode .c .ck{display:block}.grid.selmode .c.sel .ck{background:var(--vline);border-color:var(--vline)}.grid.selmode .c .fl{right:34px}
.c .nm{font-weight:800;color:var(--strong);font-size:12.5px;padding:5px 7px 0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.c .mch{display:flex;gap:4px;padding:4px 6px 6px;flex-wrap:nowrap;overflow:hidden}
.ch{border-radius:7px;padding:2px 6px;line-height:1.3;text-align:center;font-size:11.5px;font-weight:800;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;font-variant-numeric:tabular-nums}
.ch.xd{background:color-mix(in srgb,var(--blue) 15%,transparent);color:var(--blue)}.ch.xs{background:color-mix(in srgb,var(--sub) 13%,transparent);color:var(--sub)}
.ch.xp{background:color-mix(in srgb,var(--purple) 16%,transparent);color:var(--purple)}
.pinin{display:contents}@media (max-width:520px){#fbtn{max-width:22vw!important;padding:0 8px}#findb,#smode,.pinin .pill{padding:0 8px;font-size:12px}}.grid.tiny{gap:2px}.grid.tiny .nm,.grid.tiny .gb,.grid.tiny .mch{display:none}.grid.tiny .dur{font-size:9px;padding:0 2px}@media (max-width:760px){.pint{display:none}}
.grid.dense{gap:5px}.grid.dense .nm{font-size:11px;padding:3px 5px 0}.grid.dense .mch{display:none}.grid.dense .gb{min-width:18px;height:18px;font-size:11px;top:3px;left:3px}
.grid.one .c{display:grid;grid-template-columns:42% 1fr;align-items:center}.grid.one .c .th{grid-row:1/3}.grid.one .nm{white-space:normal;font-size:14px}.grid.one .mch{flex-wrap:wrap}
.gS{background:var(--S);color:#111!important}.gA{background:var(--A);color:#111!important}.gE{background:var(--E)}.gF{background:var(--F)}
.c.bS{border-color:var(--S)}.c.bA{border-color:var(--A)}.c.bE{border-color:var(--E)}.c.bF{border-color:var(--F)}
.chips{display:flex;gap:6px;overflow-x:auto;padding:8px 0 2px;scrollbar-width:none}.chips::-webkit-scrollbar{display:none}
.hidn{font-size:12px;color:var(--sub);margin:4px 2px}.hidn a{color:var(--vline)}
#more{color:var(--sub);text-align:center;padding:18px 0}
/* ---- 一部影片 */
.ov{position:fixed;inset:0;z-index:50;background:var(--bg);overflow-y:auto;padding-bottom:calc(84px + var(--safe))}
.rph{position:sticky;top:0;z-index:5;display:flex;align-items:center;gap:8px;background:var(--nav);border-bottom:1px solid var(--line);padding:calc(38px + env(safe-area-inset-top,0px)) 10px 8px}
.rph .back{width:36px;height:36px;padding:0;border-radius:10px;border:1px solid var(--line);background:var(--tab);color:inherit;font-size:20px;flex:none}
.rph .t{flex:1;min-width:0}.rph .t b{display:block;color:var(--strong);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.rph .t small{color:var(--sub);font-size:11.5px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;display:block}
.gbt{display:grid;grid-template-columns:repeat(6,1fr);gap:6px;margin:8px 0}
.gbt button.D{border-color:var(--S);color:var(--S);font-size:15px}.gbt button.D small{color:inherit;opacity:.85}
#fov #gb{position:sticky;z-index:4;background:var(--bg);margin:0 -10px;padding:8px 10px;box-shadow:0 6px 10px -8px rgba(0,0,0,.6)}
.rvsep{display:flex;align-items:center;justify-content:center;color:var(--vline);font-weight:800;font-size:13px;border-top:1px dashed var(--line);margin:0 -10px;padding:0 10px;text-align:center}
.gbt button{padding:10px 0;font-size:17px;font-weight:800;border-radius:10px;border:2px solid var(--line);background:var(--btn)}
.gbt button small{display:block;font-size:11px;font-weight:700;color:var(--sub);font-variant-numeric:tabular-nums}
.gbt button.S{border-color:var(--S);color:var(--S)}.gbt button.A{border-color:var(--A);color:var(--A)}.gbt button.E{border-color:var(--E);color:var(--E)}.gbt button.F{border-color:var(--F);color:var(--F)}
.gbt button.S small,.gbt button.A small,.gbt button.E small,.gbt button.F small{color:inherit;opacity:.85}
.gbt button.on.S{background:var(--S);border-color:var(--S);color:#111}.gbt button.on.A{background:var(--A);border-color:var(--A);color:#111}.gbt button.on.E{background:var(--E);border-color:var(--E);color:#06202b}
.gbt button.on.F{background:var(--F);border-color:var(--F);color:#fff}.gbt button.on.N{background:var(--tabon);border-color:var(--tabline)}.gbt button.on small{color:inherit}
.vgBar{display:flex;gap:6px;align-items:center;flex-wrap:wrap;margin:6px 0}
.vgGrid{display:grid;grid-template-columns:repeat(var(--vgc,4),minmax(0,1fr));gap:0;user-select:none;-webkit-user-select:none;touch-action:pan-y;margin:0 -10px}
.vgT{position:relative;background:#151a22 no-repeat;overflow:hidden;cursor:pointer;-webkit-touch-callout:none}
.vgT b{position:absolute;left:50%;bottom:3px;transform:translateX(-50%);font:600 11px/1.25 ui-monospace,Consolas,monospace;color:#fff;background:rgba(0,0,0,.5);padding:0 5px;border-radius:4px;text-shadow:0 1px 2px #000;pointer-events:none;white-space:nowrap}
.vgGrid.small .vgT b{font-size:8px;padding:0 2px}
.vgT.on::after{content:"";position:absolute;inset:0;border:3px solid #fff;box-shadow:inset 0 0 0 1px rgba(0,0,0,.6);pointer-events:none}
.vgT.on b{background:#fff;color:#111;text-shadow:none}.vgT.anchor::after{content:"";position:absolute;inset:0;border:3px dashed var(--orange);pointer-events:none}
.vgAct{position:fixed;left:0;right:0;bottom:0;z-index:60;background:var(--nav);border-top:1px solid var(--line);padding:8px 10px calc(8px + var(--safe));display:flex;gap:6px;overflow-x:auto;align-items:center}
.vgAct .pill{flex:none}
.kv{display:grid;grid-template-columns:auto 1fr;gap:3px 10px;font-size:12.5px}.kv b{color:var(--sub);font-weight:400}
/* ---- 選單、播放 */
.sheet{position:fixed;inset:0;z-index:80;background:rgba(0,0,0,.45);display:flex;align-items:flex-end}
.sheet>div{background:var(--panel);width:100%;max-height:84vh;overflow-y:auto;border-radius:16px 16px 0 0;padding:14px 12px calc(14px + var(--safe));border-top:1px solid var(--line)}
.sheet h3{margin:0 0 10px;color:var(--strong)}
.mi{display:block;width:100%;text-align:left;background:none;border:0;border-bottom:1px solid var(--line);color:var(--text);padding:12px 4px;font-size:15px}.mi:last-child{border-bottom:0}.mi.cur{color:var(--vline);font-weight:800}
.fr{display:flex;align-items:center;gap:10px;margin:8px 0}.fr>b{width:58px;color:var(--sub);font-weight:600;flex:none;font-size:13px}.fr .seg{flex-wrap:wrap}
.vbox{position:fixed;inset:0;z-index:9500;background:rgba(0,0,0,.85);display:flex;align-items:center;justify-content:center;padding:8px}
.vw{width:min(96vw,900px);max-height:94vh;display:flex;flex-direction:column;gap:6px}.vh{display:flex;align-items:center;gap:6px;color:#fff}.vh b{flex:1;min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.vw video{width:100%;max-height:78vh;background:#000;border-radius:8px;display:block}
.vst{position:relative;touch-action:pan-y;-webkit-user-select:none;user-select:none}
.swp{position:absolute;left:50%;top:45%;transform:translate(-50%,-50%);background:rgba(0,0,0,.62);color:#fff;border-radius:14px;padding:10px 18px;text-align:center;pointer-events:none;z-index:30;display:none;font-variant-numeric:tabular-nums;min-width:150px}
.swp b{display:block;font-size:24px;font-weight:800;line-height:1.2}.swp small{font-size:13px;opacity:.85}.swp i{display:block;height:4px;border-radius:2px;background:rgba(255,255,255,.25);margin-top:7px;overflow:hidden}.swp i u{display:block;height:100%;background:var(--accent);width:0}
.vtip{color:#aab3c0;font-size:11.5px;text-align:center}
input,select,textarea{background:var(--btn);color:var(--text);border:1px solid var(--line);border-radius:9px;padding:8px 10px;font:inherit;font-size:15px;max-width:100%}
#undo{position:fixed;right:10px;bottom:calc(76px + var(--safe));z-index:90;box-shadow:0 4px 14px rgba(0,0,0,.4)}
/* ---- 最上面正中間「📊 效能／🖥 背景／✂ 轉檔／🗂 分類」浮動視窗（照 TikLive） */
#sysFab{position:fixed;top:calc(env(safe-area-inset-top,0px) + 7px);left:50%;transform:translateX(-50%);z-index:9810;display:flex;gap:6px;pointer-events:none}
#sysFab button{pointer-events:auto;height:24px;padding:0 8px;border-radius:12px;border:1px solid rgba(140,150,165,.5);background:rgba(18,22,30,.88);color:#fff;font-weight:800;font-size:11px;margin:0;cursor:pointer;white-space:nowrap;box-shadow:0 2px 8px rgba(0,0,0,.35);-webkit-backdrop-filter:blur(6px);backdrop-filter:blur(6px);position:relative}
#sysFab button.on{background:#1f8ef1;border-color:#1f8ef1}
#sysFab em{font-style:normal;position:absolute;top:-7px;right:-6px;background:var(--red);color:#fff;border-radius:8px;padding:0 4px;font-size:9.5px;line-height:14px}#sysFab em.r{top:auto;bottom:-7px;background:#1f8ef1}
@media (max-width:430px){.logo{font-size:0;gap:0}.logo i{width:11px;height:11px}.logo img{width:28px;height:28px}.clk{display:none}}
#sysPop{position:fixed;inset:0;z-index:9800;background:rgba(0,0,0,.28)}
.sysPopW{position:absolute;left:15%;width:70%;top:calc(env(safe-area-inset-top,0px) + 38px);height:50%;display:flex;flex-direction:column;background:var(--bg);color:var(--text);border:1px solid rgba(140,150,165,.45);border-radius:12px;box-shadow:0 14px 40px rgba(0,0,0,.6);overflow:hidden}
.sysPopW>*{zoom:.86}
@media (max-width:520px){.sysPopW{left:4%;width:92%}}
@media (min-width:900px){.sysPopW{left:calc(50% - 360px);width:720px}}
.sysPopH{display:flex;align-items:center;gap:8px;padding:8px 10px;border-bottom:1px solid rgba(127,127,127,.25)}.sysPopH b{font-size:15px;white-space:nowrap}.sysPopN{flex:1;font-size:11.5px;opacity:.6;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.sysPopX{width:40px;height:32px;margin:0;border:0;border-radius:9px;background:rgba(127,127,127,.18);color:inherit;font-size:16px;cursor:pointer}
.sysPopB{flex:1 1 auto;min-height:0;overflow-y:auto;overscroll-behavior:contain;padding:8px 10px 12px;-webkit-overflow-scrolling:touch}
.sysPopR{flex:none;height:22px;display:flex;align-items:center;justify-content:center;cursor:ns-resize;touch-action:none;border-top:1px solid rgba(127,127,127,.25);background:rgba(127,127,127,.06)}
.sysPopR i{width:56px;height:5px;border-radius:3px;background:rgba(160,170,185,.6)}.sysPopR.on{background:rgba(31,142,241,.18)}.sysPopR.on i{background:#1f8ef1}
@media (pointer:coarse){.sysPopR{height:34px}.sysPopR i{width:70px;height:6px}}
.pfG{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:8px}
.pfC{border:1px solid var(--line);border-radius:10px;padding:8px 10px;background:var(--card)}.pfC small{color:var(--sub);font-size:11.5px}.pfC b{display:block;font-size:22px;color:var(--strong);font-variant-numeric:tabular-nums}
.pfC svg{display:block;width:100%;height:34px;margin-top:4px}
.pfW{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:6px}.pfW>a{display:block;border:1px solid var(--line);border-radius:9px;padding:6px 7px;background:var(--card);color:var(--text);text-decoration:none;min-width:0}.pfW>a.use{border-color:var(--green)}
.pfW h5{margin:0 0 3px;font-size:12px;color:var(--strong);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.pfW div{display:grid;grid-template-columns:27px 1fr 32px;gap:4px;align-items:center;font-size:11px;color:var(--sub);line-height:1.5}.pfW div b{text-align:right;color:var(--strong);font-variant-numeric:tabular-nums}
.pfW u{display:block;height:4px;border-radius:3px;background:var(--track);overflow:hidden}.pfW u i{display:block;height:100%}.pfW svg{display:block;width:100%;height:20px;margin-top:3px}
.pg{height:6px;background:var(--track);border-radius:6px;overflow:hidden}.pg i{display:block;height:100%;background:var(--vline)}
.edjH{font-size:12px;opacity:.7;margin:10px 0 4px;font-weight:700}
.edjI{border:1px solid rgba(140,150,165,.3);border-radius:10px;padding:7px 9px;margin:0 0 6px;background:rgba(127,127,127,.06)}.edjI.run{border-color:#1f8ef1}
.edjT{display:flex;align-items:center;gap:7px;flex-wrap:wrap}.edjT b{font-size:13.5px;min-width:0;overflow:hidden;text-overflow:ellipsis}.edjT em{font-style:normal;font-size:11px;font-weight:800;padding:1px 7px;border-radius:9px;background:#f0ad4e;color:#111}
.edjI.run .edjT em{background:#1f8ef1;color:#fff}.edjI.ok .edjT em{background:var(--green);color:#06210f}.edjI.bad .edjT em{background:var(--red);color:#fff}.edjI small{display:block;font-size:11.5px;opacity:.75;margin-top:2px}
.lvsC{display:flex;align-items:center;gap:10px;width:100%;border:1px solid var(--line);border-left:5px solid var(--c);border-radius:10px;padding:9px 10px;margin-bottom:6px;background:var(--card);text-align:left}
.lvsC b{font-size:18px;width:26px;color:var(--c)}.lvsC span{flex:1}.lvsC em{font-style:normal;font-weight:800;font-size:16px;color:var(--strong)}.lvsC small{color:var(--sub);font-size:11.5px;width:110px;text-align:right}
.lvsBar{display:flex;height:12px;border-radius:6px;overflow:hidden;margin:6px 0 10px;background:var(--track)}.lvsBar i{display:block;height:100%}
/* ---- 設定（照 TikLive：左邊分類、右邊內容） */
.s2{display:flex;gap:10px;align-items:flex-start}
.scat{position:sticky;top:calc(var(--hh,96px) + 8px);flex:none;width:clamp(96px,28vw,200px);display:flex;flex-direction:column;gap:5px;max-height:calc(100vh - var(--hh,96px) - 20px);overflow-y:auto}
.scat .sch{font-size:11px;color:var(--sub);margin:6px 4px 0;font-weight:700}
.scat button{text-align:left;background:var(--tab);border:1px solid var(--line);color:var(--sub);border-radius:9px;padding:9px 8px;font-weight:700;font-size:13px;line-height:1.25}
.scat button small{display:block;font-weight:500;font-size:10.5px;opacity:.75;margin-top:2px}.scat button.on{background:var(--tabon);border-color:var(--tabline);color:var(--strong)}
.ssearch{width:100%;height:34px;border-radius:9px;border:1px solid var(--line);background:var(--card);color:inherit;padding:0 8px;font-size:13px;margin-bottom:2px}
#updBan{background:linear-gradient(90deg,#173a2a,#14301f);border:1px solid #2f7a4f}#mqBan{background:#12283a;border:1px solid #2f9bff}html[data-mode=light] #updBan{background:#e8f7ee;border-color:#6cc08e;color:#14301f}html[data-mode=light] #mqBan{background:#e8f2fd;border-color:#5aa9f5;color:#12283a}   /* V0.6.64 淺色主題也看得清楚 */
#v:not(.tq) .tcol .tmore,#v.tq .tmoreB,.wsGrid:not(.tcol) .tmoreB{display:none!important}
.bdck{display:inline-flex;align-items:center;gap:4px;padding:4px 9px;border-radius:999px;border:1px solid var(--c);font-size:12.5px;cursor:pointer}.bdck input{accent-color:var(--c)}
.bdrow{display:flex;align-items:center;gap:6px;padding:6px 4px;border-bottom:1px solid var(--line);font-size:13px;cursor:pointer}.bdrow:active{background:var(--line)}.bdtw{width:12px;flex:none;opacity:.7}.bdnm{min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.bdsz{flex:none;font-variant-numeric:tabular-nums;font-weight:600;font-size:12px}.bdn{flex:none;font-size:11px;width:44px;text-align:right}.bdmini{flex:none;display:flex;width:54px;height:7px;border-radius:4px;overflow:hidden;background:var(--line)}.bdmini b{display:block;height:100%}
.sbody{flex:1;min-width:0}.stt{font-size:19px;margin:2px 2px 12px;color:var(--strong)}
@media(max-width:600px){.s2{flex-direction:column;gap:6px}.scat{position:static;width:100%;max-height:none;flex-direction:row;flex-wrap:nowrap;overflow-x:auto;overflow-y:hidden;gap:6px;padding-bottom:4px;scrollbar-width:none}.scat::-webkit-scrollbar{display:none}.scat .ssearch{flex:0 0 120px;margin:0}.scat .sch{display:none}.scat button{flex:none;white-space:nowrap;padding:7px 11px;border-radius:999px}.scat button small{display:none}.scat .scl{flex:none;white-space:nowrap;margin:0!important;padding:7px 11px!important;border-radius:999px!important}.scat .scl small{display:none!important}}   /* V0.6.60 手機直的：設定分類改成上面一排可滑，內容全寬 */
.ssec{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:6px 14px;margin-bottom:14px}
.si{padding:14px 0;border-bottom:1px solid var(--line)}.si:last-child{border-bottom:0}.si>b{display:block;color:var(--strong);margin-bottom:9px;font-size:15px}.si small{display:block;color:var(--sub);font-size:12px;margin-top:8px;line-height:1.5}
.si .seg{flex-wrap:wrap}.si .seg button{height:36px}
.pnum{display:flex;align-items:center;gap:6px}.pnum button{width:42px;height:40px;border-radius:10px;border:1px solid var(--line);background:var(--btn);color:var(--text);font-size:20px;font-weight:700}
.pnum input{width:96px;height:40px;text-align:center;border-radius:10px;font-size:16px;font-weight:700;color:var(--strong)}.pnum span{color:var(--sub)}
.tg{position:relative;width:48px;height:28px;flex:none;display:inline-block}.tg input{opacity:0;width:0;height:0}
.tg i{position:absolute;inset:0;background:var(--track);border-radius:20px;transition:.2s}.tg i::before{content:"";position:absolute;width:22px;height:22px;left:3px;top:3px;background:#cfd8e3;border-radius:50%;transition:.2s}
.tg input:checked+i{background:var(--green)}.tg input:checked+i::before{transform:translateX(20px)}
.si.tgr{display:flex;align-items:center;gap:10px}.si.tgr>b{margin:0;flex:1}
.extg{display:flex;flex-wrap:wrap;gap:6px}
/* ---- 👤 人物 */
.pgr{display:grid;grid-template-columns:repeat(auto-fill,minmax(96px,1fr));gap:8px}
.pc2{display:flex;flex-direction:column;align-items:center;text-align:center;gap:3px;padding:8px 4px 7px;border-radius:10px;border:1px solid var(--line2);background:var(--card);position:relative;-webkit-touch-callout:none;user-select:none;cursor:pointer}
.pc2.sel{outline:3px solid var(--vline);outline-offset:-3px}.pc2.hid{opacity:.55}
.fav{width:64px;height:64px;border-radius:50%;background:#2b3440 no-repeat;border:1.5px solid var(--line2);flex:none;overflow:hidden}
.pc2 b{font-size:12.5px;color:var(--strong);max-width:100%;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.pc2.un b{color:var(--sub);font-weight:600}
.pc2 small{font-size:11px;color:var(--sub)}
.fstrip{display:flex;gap:6px;overflow-x:auto;padding:4px 0 6px}.fstrip .fav{width:56px;height:56px;border-radius:10px;cursor:pointer}.fstrip .fav.sel{outline:3px solid var(--red);outline-offset:-3px}
.pfile{display:flex;gap:9px;padding:9px 0;border-bottom:1px solid var(--line);align-items:flex-start}.pfile:last-child{border-bottom:0}
.pfile .th2{width:110px;flex:none;aspect-ratio:16/9;border-radius:7px;background:#05080c no-repeat;overflow:hidden}
.tchips{display:flex;flex-wrap:wrap;gap:4px;margin-top:4px}.tchips button{border:1px solid var(--line);background:var(--btn);border-radius:7px;padding:2px 6px;font:600 11.5px/1.3 ui-monospace,Consolas,monospace;color:var(--vline)}
.login{max-width:360px;margin:12vh auto 0;text-align:center;padding:0 12px}.login input{width:100%;font-size:22px;text-align:center;letter-spacing:4px;margin:14px 0}
pre.log{white-space:pre-wrap;word-break:break-all;font:12px/1.4 ui-monospace,Consolas,monospace;background:var(--chart);border:1px solid var(--line);border-radius:10px;padding:8px;max-height:68vh;overflow:auto}
.list .it{display:flex;gap:10px;padding:9px 2px;border-bottom:1px solid var(--line);align-items:center}.list .it:last-child{border-bottom:0}
.list .it.sel{background:rgba(67,217,255,.14);outline:2px solid var(--vline);outline-offset:-2px;border-radius:8px}.fgear{flex:none;width:34px;height:34px;border-radius:9px;border:1px solid var(--line);background:transparent;color:var(--fg,inherit);font-size:16px}

/* V0.4.56 介面整理：統一圓角、間距、按下回饋；卡片說明最多兩行，畫面更乾淨 */
.pill{border-radius:999px;padding:6px 13px;transition:background .15s,border-color .15s,transform .08s;-webkit-tap-highlight-color:transparent}
.pill:active{transform:scale(.96)}
.pill.acc{box-shadow:0 2px 8px -3px var(--accent)}
.chips{gap:7px}
.wsGrid{gap:10px}
.wsCard{min-height:92px;border-radius:14px;padding:12px 12px 10px;transition:transform .08s,border-color .15s,background .15s;-webkit-tap-highlight-color:transparent}
.wsCard:active{transform:scale(.97)}
@media (hover:hover){.wsCard:hover{border-color:var(--line2);background:var(--hover)}.pill:hover{border-color:var(--line2)}}
.wsCard i{font-size:24px;line-height:1.1;margin-bottom:2px}
.wsCard b{font-size:14.5px;line-height:1.25}
.wsCard small{display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.tgh{font-size:13px;letter-spacing:.5px;margin:18px 4px 8px;text-transform:none}
.ssearch,#tlq{height:38px;border-radius:12px;padding:0 12px;font-size:14px}
.si{padding:13px 2px}
.si>b{font-size:15px;letter-spacing:.2px}
.tbgS{border-radius:14px}
#tb .si{border-bottom:1px solid var(--line)}
input,select,textarea{border-radius:10px}
</style></head><body>
<div id="app"></div><div class="toast" id="toast"></div>
<script>
const VER='__VER__';
(()=>{const NA=el=>{if(!el||el.tagName!=='INPUT'&&el.tagName!=='TEXTAREA'||el.type==='password'||el.dataset.na)return;el.dataset.na='1';el.setAttribute('autocomplete','off');el.setAttribute('autocorrect','off');el.setAttribute('autocapitalize','off');el.setAttribute('spellcheck','false');el.setAttribute('data-lpignore','true');el.setAttribute('data-form-type','other');if(!el.name||!/^sc_/.test(el.name))el.name='sc_'+Math.random().toString(36).slice(2,8)};   // V0.8.17 手機不要跳出卡號、地址、密碼的自動填入（搜尋框、輸入框全部關掉）
  const sweep=r=>{try{(r.querySelectorAll?r.querySelectorAll('input,textarea'):[]).forEach(NA);NA(r)}catch(_){}};
  document.addEventListener('focusin',e=>NA(e.target),true);document.addEventListener('pointerdown',e=>NA(e.target),true);
  new MutationObserver(M=>M.forEach(m=>m.addedNodes.forEach(n=>n.nodeType===1&&sweep(n)))).observe(document.documentElement,{childList:true,subtree:true});document.addEventListener('DOMContentLoaded',()=>sweep(document))})();
{const si=window.setInterval.bind(window);window.setInterval=(f,t,...x)=>t>=1000&&typeof f==='function'?si(()=>{if(!document.hidden)f(...x)},t):si(f,t,...x)}   // V0.9.05 切到別的 App／分頁：每一頁都先不要一直問電腦，回來自己接著更新
const $=(s,r=document)=>r.querySelector(s), $$=(s,r=document)=>[...r.querySelectorAll(s)];
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
/* V0.8.56 全部播放器共用倍速：記住上一次；常用 1／1.25／1.5／1.75／2，還能 ±0.01 微調 */
const gRate=()=>{let v=+LS.get('gRate',0);if(!v){v=+LS.get('vrate',0)||+LS.get('dnRate',0)||1}return Math.min(4,Math.max(0.25,v))};
const fmtR=v=>(+v).toFixed(2).replace(/0$/,'')+'×';
function setRate(v){v=Math.round(Math.min(4,Math.max(0.25,+v||1))*100)/100;LS.set('gRate',v);document.querySelectorAll('video').forEach(x=>{try{x.playbackRate=v}catch(_){}});document.querySelectorAll('[data-rlab]').forEach(x=>x.textContent=fmtR(v));const c=document.getElementById('rateChip');if(c)c.textContent='⏩ '+fmtR(v);return v}
function ratePick(){let w=document.getElementById('rateBox');if(w){w.remove();return}w=document.createElement('div');w.id='rateBox';
  w.style.cssText='position:fixed;left:50%;bottom:max(16px,env(safe-area-inset-bottom));transform:translateX(-50%);z-index:999999;background:#151a22ee;color:#eef;border:1px solid #3a4250;border-radius:16px;padding:12px;width:min(360px,94vw);box-shadow:0 10px 30px #000a;font-size:14px;touch-action:manipulation';
  const b=(t,a,st)=>`<button type="button" data-rq="${a}" style="flex:1;min-width:0;padding:9px 0;border-radius:10px;border:1px solid #3a4250;background:${st||'#ffffff10'};color:inherit;font-size:15px">${t}</button>`;
  const draw=()=>{const v=gRate();w.innerHTML=`<div style="display:flex;align-items:center;margin-bottom:8px"><b style="flex:1">⏩ 播放速度</b><b data-rlab style="font-size:22px;color:#ffc94d">${fmtR(v)}</b><button type="button" data-rq="x" style="margin-left:10px;background:none;border:0;color:inherit;font-size:20px">✕</button></div>
    <div style="display:flex;gap:6px;margin-bottom:6px">${[1,1.25,1.5,1.75,2].map(x=>b(x+'×','s'+x,Math.abs(x-v)<0.001?'#2563eb':'')).join('')}</div>
    <div style="display:flex;gap:6px">${b('−0.1','d-0.1')}${b('−0.01','d-0.01')}${b('+0.01','d0.01')}${b('+0.1','d0.1')}</div>
    <div style="font-size:11.5px;opacity:.6;margin-top:6px">全部播放器都用這個速度，下次打開也記得</div>`};
  draw();document.body.appendChild(w);
  w.onclick=e=>{const t=e.target.closest('[data-rq]');if(!t)return;e.stopPropagation();const q=t.dataset.rq;if(q==='x')return w.remove();
    if(q[0]==='s')setRate(+q.slice(1));else setRate(gRate()+(+q.slice(1)));draw()};
  ['pointerdown','touchstart','keydown'].forEach(k=>w.addEventListener(k,e=>e.stopPropagation()))}
document.addEventListener('click',e=>{const b=e.target.closest&&e.target.closest('[data-rsw]');if(!b)return;e.stopPropagation();api('/api/dance',{a:'resweep',who:b.dataset.rsw}).then(r=>toast(r&&r.message||'好了',5000)).catch(()=>{})},true);   /* V0.8.65 重新找甜蜜點 */
document.addEventListener('change',e=>{const t=e.target;if(t&&t.matches&&t.matches('[data-hpw]')){api('/api/dance',{a:'hpar',who:t.dataset.hpw,par:+t.value}).then(r=>toast(r&&r.message||'已送出')).catch(()=>{});t.blur()}});   /* V0.8.61 在主電腦調幫手同時算幾支 */
document.addEventListener('play',e=>{const v=e.target;if(v&&v.tagName==='VIDEO')try{v.playbackRate=gRate()}catch(_){}},true);
document.addEventListener('loadeddata',e=>{const v=e.target;if(v&&v.tagName==='VIDEO')try{v.playbackRate=gRate()}catch(_){}},true);
setInterval(()=>{/* 沒有自己倍速鈕的大播放器：左下角放一個小倍速鈕 */let big=null;document.querySelectorAll('video').forEach(v=>{if(v.paused||v.dataset.rbtn)return;const r=v.getBoundingClientRect();if(r.width>=innerWidth*0.45||r.height>=innerHeight*0.45)big=v});
  let c=document.getElementById('rateChip');if(!big){if(c)c.remove();return}
  if(!c){c=document.createElement('button');c.id='rateChip';c.type='button';c.style.cssText='position:fixed;left:10px;bottom:max(70px,calc(env(safe-area-inset-bottom) + 60px));z-index:999990;background:#000a;color:#fff;border:1px solid #fff5;border-radius:14px;padding:4px 10px;font-size:13px';c.onclick=e=>{e.stopPropagation();ratePick()};document.body.appendChild(c)}
  c.textContent='⏩ '+fmtR(gRate())},1000);
/* V0.8.43 跟 TikLive 一樣的「每小時做了多少」：3060／4080 每小時看了幾 GB、時間花在哪、全力一天幾 GB */
async function hrOpen(days){days=days||1;let w=document.getElementById('hrBig');if(!w){w=document.createElement('div');w.id='hrBig';w.style.cssText='position:fixed;inset:0;z-index:99999;background:#000b;display:flex;align-items:center;justify-content:center;padding:10px';w.onclick=e=>{if(e.target===w)w.remove();};document.body.appendChild(w);}
  w.innerHTML='<div style="background:#111827;color:#e5e7eb;border-radius:14px;padding:14px;width:min(980px,100%);max-height:94vh;overflow:auto">讀取中…</div>';
  const M=await api('/api/dance?a=hours&days='+days,undefined,{quiet:1}).catch(e=>({ok:false,message:String(e)}));const B=w.firstChild;if(!M||M.ok===false){B.textContent='✖ '+((M&&M.message)||'讀不到');return;}
  const C={'4080':'#f59e0b','3060':'#60a5fa'},col=k=>C[k]||'#a78bfa',R=M.rows||[],P=M.perf||[];
  let G=R;if(M.days>3){const o={};R.forEach(x=>{const g=o[x.d]||(o[x.d]={h:x.d,d:x.d,ai:{},px:[0,0],sh:[0,0,0,0],gpu:{},k:0});g.k++;Object.entries(x.ai).forEach(([k,v])=>{const a=g.ai[k]||(g.ai[k]=[0,0,0]);a[0]+=v[0];a[1]+=v[1];a[2]+=v[2];});g.px[0]+=x.px[0];g.px[1]+=x.px[1];x.sh.forEach((v,i)=>g.sh[i]+=v);Object.entries(x.gpu).forEach(([k,v])=>{(g.gpu[k]=g.gpu[k]||[]).push(v);});});
    G=Object.values(o).map(g=>({...g,sh:g.sh.map(v=>Math.round(v/g.k)),gpu:Object.fromEntries(Object.entries(g.gpu).map(([k,v])=>[k,Math.round(v.reduce((a,b)=>a+b,0)/v.length)]))}));}
  const who=[...new Set(G.flatMap(x=>Object.keys(x.ai)))].sort(),bw=Math.max(8,Math.min(30,900/Math.max(1,G.length))),W=G.length*bw,H=170,mx=Math.max(.1,...G.map(x=>Object.values(x.ai).reduce((a,v)=>a+v[1],0)));
  let dl='';const bars=G.map((x,i)=>{let y=H,o='';who.forEach(k=>{const v=(x.ai[k]||[0,0])[1],hh=v/mx*H;y-=hh;o+=`<rect x="${i*bw+2}" y="${y}" width="${bw-4}" height="${hh}" fill="${col(k)}"><title>${x.d} ${x.h}${M.days>3?'':' 點'}・${k}：${v.toFixed(1)} GB</title></rect>`;});
    if(M.days<=3&&i>0&&x.h===0)dl+=`<line x1="${i*bw}" y1="0" x2="${i*bw}" y2="${H+14}" stroke="#e5e7eb" stroke-dasharray="4 3"/><text x="${i*bw+3}" y="10" font-size="10" fill="#e5e7eb">${x.d}</text>`;
    const lb=M.days>3?x.d:x.h;return o+((G.length<=48||i%Math.ceil(G.length/24)===0)?`<text x="${i*bw+bw/2}" y="${H+13}" font-size="10" fill="#94a3b8" text-anchor="middle">${lb}</text>`:'');}).join('');
  const H2=70,SC=['#22c55e','#a3a3a3','#ec4899','#334155'],tb=G.map((x,i)=>{let y=H2,o='';x.sh.forEach((v,k)=>{const hh=v/100*H2;y-=hh;o+=`<rect x="${i*bw+2}" y="${y}" width="${bw-4}" height="${hh}" fill="${SC[k]}"/>`;});return o;}).join('');
  const hostLb=M.host||'主電腦',pf=P.length?P.map(p=>`<span style="color:${col(p.who)}">■</span> <b>${esc(p.who)}</b> AI：1 GB 影片約 <b style="color:#fcd34d">${p.mpg??'—'} 分鐘</b>・1 支約 ${p.mpv} 分鐘・${p.x??'—'} 倍速（全力做一天約 <b>${p.day} GB</b>／${p.dayn} 支）<br><small class="mu">　這段時間：${p.n} 支・${p.gb} GB・${p.vh} 小時影片・顯示卡忙了約 ${p.busy} 小時</small>`).join('<br>'):'<span class="mu">還沒有紀錄（看完幾支才算得出來）</span>';
  const rg=[[1,'24 小時'],[3,'3 天'],[7,'7 天'],[0,'有紀錄以來']].map(([d,t])=>`<button type="button" onclick="hrOpen(${d})" style="padding:3px 10px;border-radius:8px;border:1px solid #475569;background:${(d===days||(!d&&!days))?'#2563eb':'transparent'};color:#e5e7eb">${t}</button>`).join(' ');
  const rows=G.slice().reverse().map(x=>`<tr style="border-top:1px solid #1f2937"><td>${M.days>3?x.d:x.h+' 點'}</td>${who.map(k=>{const v=x.ai[k];return `<td style="color:${col(k)}">${v?`${v[1].toFixed(1)} GB（${v[0]} 支）`:'—'}${x.gpu[k]!=null?`<br><small class="mu">顯示卡 ${x.gpu[k]}%</small>`:''}</td>`;}).join('')}<td>${x.px[0]?`${x.px[1].toFixed(1)} GB（${x.px[0]} 支）`:'—'}</td><td style="min-width:120px"><div style="display:flex;height:8px;border-radius:4px;overflow:hidden">${x.sh.map((v,k)=>`<i style="width:${v}%;background:${SC[k]}"></i>`).join('')}</div><small class="mu">轉 ${x.sh[0]}%・剪 ${x.sh[1]}%・AI ${x.sh[2]}%・閒 ${x.sh[3]}%</small></td></tr>`).join('');
  B.innerHTML=`<div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap"><b style="font-size:16px">📊 SortCut 每${M.days>3?'天':'小時'}做了多少（跳舞 AI）</b><span>${rg} <button type="button" onclick="document.getElementById('hrBig').remove()" style="background:none;border:0;color:#e5e7eb;font-size:20px">✕</button></span></div>
  <div style="background:#ffffff0d;border-radius:10px;padding:8px 10px;margin:8px 0;line-height:1.7;font-size:13px"><b>⚡ 效能推估（用這段時間實際花的時間算；「全力」＝顯示卡一直在忙的話）</b><br>${pf}${M.px_mpg?`<br>🔵 ${esc(hostLb)} 轉 480p：1 GB 約 ${M.px_mpg} 分鐘（全力一天約 ${M.px_day} GB）`:''}</div>
  <div style="font-size:13px;margin-bottom:6px">${esc(hostLb)} 時間分配：<span style="color:#22c55e">轉 480p ${M.tot[0]}%</span>・<span style="color:#a3a3a3">剪精華 ${M.tot[1]}%</span>・<span style="color:#ec4899">AI ${M.tot[2]}%</span>・閒著 ${M.tot[3]}%　｜　這段時間一共看了 <b>${M.n}</b> 支・<b>${M.gb} GB</b></div>
  <div style="font-size:12px" class="mu">${who.map(k=>`<span style="color:${col(k)}">■ ${esc(k)}</span>`).join(' ')} ＝ 每${M.days>3?'天':'小時'} AI 看完幾 GB（疊起來）${M.days<=3?'・虛線＝隔天':''}</div>
  <svg viewBox="0 0 ${W} ${H+16}" style="width:100%;height:200px">${dl}${bars}</svg>
  <div style="font-size:12px" class="mu">${esc(hostLb)} 每${M.days>3?'天':'小時'}時間花在哪：<span style="color:#22c55e">■ 轉 480p</span> <span style="color:#a3a3a3">■ 剪精華</span> <span style="color:#ec4899">■ AI</span> <span style="color:#64748b">■ 閒著</span>（同時做好幾件時按比例縮到 100%）</div>
  <svg viewBox="0 0 ${W} ${H2}" style="width:100%;height:80px">${tb}</svg>
  <table style="width:100%;font-size:13px;border-collapse:collapse;margin-top:6px"><tr class="mu" style="text-align:left"><th>時間</th>${who.map(k=>`<th style="color:${col(k)}">🤖 ${esc(k)} AI 看</th>`).join('')}<th>🔵 轉 480p</th><th>${esc(hostLb)} 時間花在哪</th></tr>${rows}</table>
  <div class="mu" style="font-size:11.5px;margin-top:6px">顯示卡 % 是整台電腦的（TikLive 在用也算進去）。「全力一天」＝這段時間每 1 小時顯示卡真的在忙時做了多少 × 24。</div>`;}
const GN={S:'無條件保存',A:'保存',E:'觀察',F:'刪除','':'未分級'};
const TAGS={red:'🔴',orange:'🟠',yellow:'🟡',green:'🟢',blue:'🔵',purple:'🟣'};
const LS={get(k,d){try{const x=localStorage.getItem('vs_'+k);return x==null?d:JSON.parse(x)}catch(e){return d}},set(k,v){try{localStorage.setItem('vs_'+k,JSON.stringify(v))}catch(e){}}};
let TOK=LS.get('tok','')||'';
const V0=LS.get('view',{});
const S={tab:'fx',folder:V0.folder||'',flt:V0.flt||'all',q:V0.q||'',sort:V0.sort||'name',sub:V0.sub!==false,cols:LS.get('cols','auto'),
  rows:[],total:0,loading:false,gen:0,sel:new Set(),selMode:false,state:null,undo:null,folders:null,people:null,hidden:[]};
const UI=Object.assign({mode:'dark',fs:'m'},LS.get('ui',{}));
function uiMode(){if(UI.mode!=='auto')return UI.mode==='light'?'light':'dark';const h=new Date().getHours();const L=(S&&S.state&&S.state.theme_hours)||[7,19];return h>=L[0]&&h<L[1]?'light':'dark'}   // V0.2.66 🌗 跟著時間
function applyUI(){document.documentElement.dataset.mode=uiMode();document.documentElement.style.setProperty('--fs',{s:'13px',m:'14px',l:'15.5px'}[UI.fs]||'14px');
  const m=document.querySelector('meta[name=theme-color]');if(m)m.content=uiMode()==='light'?'#e8ecf1':'#0a0e13'}
setInterval(()=>{try{if(UI.mode==='auto'&&document.documentElement.dataset.mode!==uiMode())applyUI()}catch(e){}},60000);
applyUI();
function saveView(){LS.set('view',{folder:S.folder,flt:S.flt,q:S.q,sort:S.sort,sub:S.sub})}
function fmtB(b){b=+b||0;const u=['B','KB','MB','GB','TB'];let i=0;while(b>=1024&&i<4){b/=1024;i++}return (i?b.toFixed(b>=100?0:1):b)+' '+u[i]}
function fmtT(s){s=Math.max(0,Math.round(+s||0));const h=Math.floor(s/3600),m=Math.floor(s%3600/60),x=s%60;return (h?h+':'+String(m).padStart(2,'0'):m)+':'+String(x).padStart(2,'0')}
function eta(s){if(!s)return'—';s=+s;if(s>=86400)return Math.floor(s/86400)+' 天 '+Math.floor(s%86400/3600)+' 小時';if(s>=3600)return Math.floor(s/3600)+' 小時 '+Math.floor(s%3600/60)+' 分';return Math.max(1,Math.floor(s/60))+' 分鐘'}
let TT;function toast(t,ms=2600){const d=$('#toast');d.textContent=t;d.style.display='block';clearTimeout(TT);TT=setTimeout(()=>d.style.display='none',ms)}
const vib=n=>{try{navigator.vibrate&&navigator.vibrate(n||12)}catch(e){}};
async function api(path,body,opt={}){
  const o={method:body!==undefined?'POST':'GET',headers:{'X-VS-Token':TOK},credentials:'same-origin',cache:'no-store'};
  if(body!==undefined){if(body instanceof Blob||body instanceof ArrayBuffer){o.body=body}else{o.headers['Content-Type']='application/json';o.body=JSON.stringify(body)}}
  let r;try{r=await fetch(path,o)}catch(e){if(!opt.quiet)toast('連不到電腦：Tailscale 有開嗎？電腦開著嗎？');throw e}
  let j={};try{j=await r.json()}catch(e){}
  if(r.status===401&&j.login){showLogin();throw new Error('login')}
  if(!r.ok&&!opt.quiet&&j.message)toast(j.message);
  return j}
const U=(p,q)=>p+'?'+new URLSearchParams(q).toString();
/* 預覽格子：從預覽圖大張用 CSS 切出第 k 張 */
function tileCSS(fid,k,cols,rows){const per=cols*rows,s=Math.floor(k/per),q=k%per,cx=q%cols,cy=Math.floor(q/cols);
  return `background-image:url('${U('/api/sheet',{id:fid,i:s})}');background-size:${cols*100}% ${rows*100}%;background-position:${cols>1?cx*100/(cols-1):0}% ${rows>1?cy*100/(rows-1):0}%`}
/* 臉：同一張大圖，放大到臉填滿方框（臉周圍多留一點） */
function faceCSS(f){if(!f)return '';const cols=f.cols||10,rows=f.rows||10,ar=(f.vw&&f.vh)?f.vw/f.vh:16/9;
  const s=Math.min(1,Math.max(f.w,f.h/ar)*1.7),sy=s*ar;            /* 方框邊長：s 個格子寬＝sy 個格子高 */
  const col=f.q%cols,row=Math.floor(f.q/cols),cx=col+f.x+f.w/2,cy=row+f.y+f.h/2;
  const bx=cols/s,by=rows/sy;const px=bx>1?(cx/s-.5)/(bx-1)*100:0,py=by>1?(cy/sy-.5)/(by-1)*100:0;
  return `background-image:url('${U('/api/sheet',{id:f.file_id,i:f.si||0})}');background-size:${(bx*100).toFixed(2)}% ${(by*100).toFixed(2)}%;background-position:${px.toFixed(3)}% ${py.toFixed(3)}%`}

/* ================= 手機返回鍵（照 TikLive）：先關最上面的（浮動視窗 → 選單 → 播放 → 影片頁 → 多選 → 子頁），最後才離開；離開前再按一次確認 ================= */
const BK=[];const IGN=[];let LASTBACK=0;
function bkPush(fn){BK.push(fn);try{history.pushState({bk:BK.length},'')}catch(e){}}
function bkGo(n){return new Promise(res=>{IGN.push(res);try{history.go(-n)}catch(e){}setTimeout(()=>{const k=IGN.indexOf(res);if(k>=0){IGN.splice(k,1);res()}},450)})}
function bkDone(fn){const i=BK.lastIndexOf(fn);if(i<0)return Promise.resolve();const n=BK.length-i;BK.splice(i);return bkGo(n)}
window.addEventListener('popstate',e=>{
  if(IGN.length){IGN.shift()();return}
  const d=(e.state&&e.state.bk)||0;
  if(BK.length>d){const F_=BK.splice(d);for(let i=F_.length-1;i>=0;i--){try{F_[i](true)}catch(x){}}return}
  if(e.state&&e.state.root){
    const HM='#dvs';if(location.hash!==HM){history.pushState({guard:1},'',HM);route();return}   // V0.8.36 最上層按返回＝回「總覽」（以前回 10 秒剪輯）
    if(Date.now()-LASTBACK<2200){history.back();return}
    LASTBACK=Date.now();toast('再按一次返回鍵離開');history.pushState({guard:1},'')}});
function layer(el,onClose,reuse){let done=false;const close=fromBack=>{if(done)return Promise.resolve();done=true;try{onClose&&onClose()}catch(e){}el.remove();return fromBack===true?Promise.resolve():bkDone(close)};
  el._close=close;el._kill=()=>{if(done)return;done=true;try{onClose&&onClose()}catch(e){}el.remove()};if(reuse)BK.push(close);else bkPush(close);return close}
function replaceLayer(old){const k=old&&old._close?BK.lastIndexOf(old._close):-1;if(k<0||k!==BK.length-1){if(old&&old._close)old._close();return false}BK.splice(k,1);old._kill();return true}
function closeAll(){if(!BK.length)return Promise.resolve();const n=BK.length;const F_=BK.splice(0);for(let i=F_.length-1;i>=0;i--){try{F_[i](true)}catch(x){}}return bkGo(n)}

// ---------------------------------------------------------------- 登入
async function boot(){
  if('serviceWorker' in navigator){navigator.serviceWorker.register('sw.js').catch(()=>{})}
  let h={};try{const ac=new AbortController();setTimeout(()=>ac.abort(),9000);const r=await fetch('/api/hello',{headers:{'X-VS-Token':TOK},credentials:'same-origin',cache:'no-store',signal:ac.signal});if(r.status>=500)return offline('down');h=await r.json().catch(()=>({}))}catch(e){return offline()}   // V0.7.41 連不到：喚醒畫面（請 1060 的 TikLive 叫醒這台）
  if(!h.authed)return showLogin(h);
  shell();roBadge(!!h.ro);   // V0.4.30
  liteBoot();
}
// ================================================================ V0.7.75 這台是幫手電腦（精簡模式）：手機打開先看小視窗那些；按「完整版」才進原本的畫面（下次打開又是幫手畫面）
let LITE_T=null;
async function liteBoot(){let L;try{L=await api('/api/dance?a=lite',undefined,{quiet:1})}catch(e){return}   // V0.7.84 幫手電腦：手機打開只顯示「💃 跳舞精華」那一頁（完整），右上角「完整版」才看得到其他功能
  if(!L||!L.lite||sessionStorage.getItem('sc_full'))return;
  if(!$('#lmCss')){const c=document.createElement('style');c.id='lmCss';c.textContent='body.lm header,body.lm #sysFab{display:none!important}body.lm #lmBtn{display:block}#lmBtn{display:none;position:fixed;top:max(8px,env(safe-area-inset-top));right:10px;z-index:9999}';document.head.appendChild(c)}
  document.body.classList.add('lm');location.hash='#tool/dance';
  if(!$('#lmBtn')){const b=document.createElement('button');b.id='lmBtn';b.className='pill acc';b.textContent='完整版';b.onclick=()=>{sessionStorage.setItem('sc_full','1');document.body.classList.remove('lm');b.remove();$('#lmVer')&&$('#lmVer').remove()};document.body.appendChild(b)}
  if(!$('#lmVer')&&L.ver){const v=document.createElement('span');v.id='lmVer';v.textContent='V'+L.ver;v.style.cssText='position:fixed;top:max(14px,calc(env(safe-area-inset-top) + 6px));right:96px;z-index:9999;font-size:13px;opacity:.75';document.body.appendChild(v)}}   // V0.8.06 幫手畫面右上角直接看版本
function liteDraw(L){const d=$('#liteV');if(!d||!L)return;const I=L.inst||{},dl=L.dl||{},sc=L.sc||{},X=L.mpx,sp=x=>x?`${x.x}×・${x.mb} MB/s${x.par?`（同時 ${x.par} 支・單支 ${x.x1}×）`:''}`:'還在量';
  const bar=(p,c)=>`<div style="height:8px;border-radius:4px;background:#2a303a;margin:6px 0 14px"><i style="display:block;height:100%;border-radius:4px;width:${Math.max(0,Math.min(100,p))}%;background:${c}"></i></div>`;
  const ai=(I.run||!L.ai)?('🤖 AI：'+esc(I.msg||'下載中…')+(I.run&&I.pct?` ${I.pct}%`:'')):'🤖 AI：裝好了';
  const msg=`已算完 ${L.done} 支`+(L.wait?`・等著算 ${L.wait} 支`:'')+(L.msg&&!String(L.msg).startsWith('✔')?'・'+esc(L.msg):'');
  const ae=document.activeElement,keep=ae&&['ltCap','ltU','ltD','ltP'].includes(ae.id);
  const html=`<div style="max-width:520px;margin:0 auto;font-size:15px;line-height:1.5">
    <div style="display:flex;align-items:center;gap:8px;margin-bottom:12px"><span style="font-size:18px">${L.run?'🟢':'⚪'}</span>${L.mk?`<b style="background:${esc(L.col||'#888')};color:#0b0e13;border-radius:10px;padding:0 7px">${esc(L.mk)}</b>`:''}<b style="font-size:18px">SortCut 幫手</b><span class="grow"></span><button class="pill" id="ltFull">完整版</button></div>
    ${L.hand?`<div style="margin:6px 0 10px;padding:8px 10px;border-radius:10px;border:1px solid #b48cff;background:rgba(180,140,255,.12)">💃 <b>跳舞分析已經交給 TikLive 了</b>：這台不用再幫忙算。${L.hand.st==='stop'&&L.hand.msg?'<br><span class="mu" style="font-size:13px">⏳ '+esc(L.hand.msg)+'</span>':''}</div>`:''}
    ${(I.run||!L.ai)&&!L.hand?`<div class="mu">${ai}</div>`:''}
    <div style="margin-top:8px">📥 ${dl.on?`${fmtB(dl.got)}／${fmtB(dl.z)}`:(L.on?'等下一支':'—')}</div>${bar(dl.on?dl.got*100/Math.max(1,dl.z):0,'#ff7eb6')}
    <div>🧠 ${sc.on?`${fmtB(sc.z)}　${Math.round(sc.pct||0)}%`+(L.paused?'　⏸ 喘口氣':''):'—'}</div>${bar(sc.on?sc.pct:0,'#ff7eb6')}
    <div class="mu" style="font-size:13px">${msg}</div>
    <div style="margin-top:10px">⚡ 這台：${sp(L.spd)}　｜　主電腦：${sp(L.mspd)}</div>
    ${X?`<div class="mu" style="font-size:13px;margin-top:4px">🔵 主電腦轉 480p：${X.on?`同時轉 ${X.n||1} 支・平均 ${X.pct}%`:'沒在轉'}・轉好待傳 ${X.ready} 支・已轉好 ${X.done} 支${X.msg?`・${esc(X.msg)}`:''}</div>`:''}
    <div style="display:flex;align-items:center;gap:8px;margin-top:10px;font-size:13px">同時算 <input id="ltP" type="number" min="0" max="20" step="1" value="${L.par??2}" style="width:52px"> 支<span class="mu">（0＝🧠 智能：自己一支一支往上加找最快的、記住；最多 20；太熱調回 1）</span></div>${L.tune?`<div style="font-size:12.5px;color:#ffc94d;margin-top:4px">${esc(L.tune)}${L.sweet?`・記住的甜蜜點 ${L.sweet.n} 支（${L.sweet.x}×）`:''}</div>`:''}
    <div style="display:flex;align-items:center;gap:8px;margin-top:10px;flex-wrap:wrap;font-size:13px">限速 MB/s<span>⬆ <input id="ltU" type="number" min="0" step="0.5" value="${+L.upmb||0}" style="width:60px"></span><span>⬇ <input id="ltD" type="number" min="0" step="0.5" value="${+L.dlmb||0}" style="width:60px"></span><span class="mu">0＝不限</span></div>
    <div style="display:flex;align-items:center;gap:8px;margin-top:12px"><span class="mu grow" id="ltUp">☁ V${esc(L.ver||'')}</span><button class="pill" id="ltCk">檢查更新</button><button class="pill acc" id="ltGo" style="display:none">⬇ 更新</button></div>
    ${L.hand?'':`<div style="display:flex;gap:8px;margin-top:16px"><button class="pill acc grow" id="ltOn" style="padding:10px">${L.on?'⏸ 暫停幫忙':'▶ 開始幫忙'}</button></div>`}</div>`;
  if(keep)return;d.innerHTML=html;
  $('#ltFull').onclick=()=>{sessionStorage.setItem('sc_full','1');clearInterval(LITE_T);d.remove()};
  $('#ltP').onchange=e=>api('/api/dance',{a:'hsetup',par:+e.target.value});
  $('#ltU').onchange=e=>api('/api/dance',{a:'setup',upmb:+e.target.value});$('#ltD').onchange=e=>api('/api/dance',{a:'setup',dlmb:+e.target.value});
  if($('#ltOn'))$('#ltOn').onclick=async()=>{await api('/api/dance',{a:'hsetup',on:!L.on});toast(L.on?'暫停了':'開始幫忙')};
  $('#ltCk').onclick=async()=>{$('#ltUp').textContent='檢查中…';const r=await api('/api/cloud_upd',{a:'check'}).catch(()=>null);liteUp(r)};
  $('#ltGo').onclick=async()=>{const r=await api('/api/cloud_upd',{a:'go'}).catch(()=>null);$('#ltUp').textContent=(r&&r.message)||'更新中…（好了會自己換新版）'};
  if(LITE_UP)liteUp(LITE_UP)}
let LITE_UP=null;
function liteUp(r){if(!r)return;LITE_UP=r;const e=$('#ltUp'),g=$('#ltGo');if(!e)return;const I=r.info||{};const n=r.ok!==false&&r.newer;e.textContent=r.ok===false?('☁ '+(r.message||'連不到')):(n?`☁ 有新版 V${I.version}`:'☁ 已是最新');if(g)g.style.display=n?'':'none'}
// ================================================================ V0.7.41 ⏰ 這台電腦睡著／關機：請 1060（一直開著）的 TikLive 用網路喚醒（跟 ComfyRemote 同一套；1060 的網址和網頁密碼只存在這支手機）
const W60=()=>{const c=LS.get('w1060',{u:'',pw:''});if(!c.u&&location.hostname.endsWith('.ts.net'))c.u='https://desktop-797chjd'+location.hostname.slice(location.hostname.indexOf('.'))+'/';return c};let WAKE=null,OFFK='';
async function w60(path,body){const c=W60(),u=(c.u||'').replace(/\/+$/,'');const ac=new AbortController(),t=setTimeout(()=>ac.abort(),10000);
  try{const o={credentials:'include',signal:ac.signal,headers:{'X-TLM-PW':c.pw}};if(body!==undefined){o.method='POST';o.headers['Content-Type']='application/json';o.body=JSON.stringify(body)}
    let r=await fetch(u+path,o);
    if(r.status===401&&path!=='/login'){const L=await fetch(u+'/login',{method:'POST',credentials:'include',signal:ac.signal,headers:{'Content-Type':'application/json'},body:JSON.stringify({pw:c.pw})});
      if(!L.ok){const j=await L.json().catch(()=>({}));return {ok:false,message:L.status===429?'1060 密碼錯太多次，5 分鐘後再試':(j.message||'1060 的網頁密碼不對')}}
      r=await fetch(u+path,o)}
    if(r.status===404)return {ok:false,nf:true,message:'1060 沒有這個功能（TikLive 版本太舊？）'};
    return await r.json().catch(()=>({ok:false,message:'1060 回的不是預期的資料（網址對嗎？）'}))}
  catch(e){return {ok:false,net:true,message:/^http:/i.test(u)?'1060 的網址要用 https（Tailscale 的 ts.net 網址）':'1060 也連不到（手機 Tailscale 沒開？1060 的 TikLive 沒開？）'}}
  finally{clearTimeout(t)}}
function offline(kind){if(kind)OFFK=kind;kind=OFFK;const dn=kind==='down',c=W60(),last=LS.get('w60t',0),ago=last?Math.round((Date.now()-last)/60000):null;
  $('#app').innerHTML=`<div class="login"><div class="panel" style="max-width:520px;margin:30px auto;text-align:center">
    <div style="font-size:40px">${dn?'🔌':'😴'}</div><h2 style="margin:6px 0">${dn?'電腦開著，但 SortCut 沒開':'連不到電腦'}</h2><p class="mu">${dn?'電腦有回應（Tailscale 通），只是 SortCut 關掉了：到電腦上打開它，或用下面「🔁 重開電腦」（SortCut 設成開機自動執行的話會自己起來）':'電腦沒開機或睡著了（或手機的 Tailscale 沒開）'}</p>
    ${c.u?`<div id="wks" class="mu" style="margin-top:12px;text-align:left;line-height:1.7">① 電腦有沒有開：？<br>② SortCut：連不到</div><button class="pill" id="wkc" style="margin-top:8px">🔍 問 1060：電腦有沒有開</button><br><button class="pill acc" id="wk" style="margin-top:12px;padding:11px 20px;font-size:15px">⏰ 喚醒電腦（透過 1060）</button><br><button class="pill" id="wkb" style="margin-top:8px;display:none">🔁 重開電腦（透過 1060）</button><div id="wkm" class="mu" style="margin-top:8px">${ago!=null?`上次喚醒：${ago<1?'剛剛':ago+' 分鐘前'}`:''}</div>`:''}
    <details ${c.u&&c.pw?'':'open'} style="margin-top:14px;text-align:left"><summary class="mu">⚙ 1060 設定${c.u&&c.pw?'':'（填 TikLive 網頁密碼才能喚醒）'}</summary>
      <div class="mu" style="margin:8px 0 4px">1060 的網址（TikLive 的手機網址，https 的 ts.net 網址）</div><input id="w6u" style="width:100%" placeholder="https://desktop-xxxx.tailxxxx.ts.net/" value="${esc(c.u)}">
      <div class="mu" style="margin:8px 0 4px">1060 的網頁密碼（TikLive「🔑 網頁密碼」那組，只存在這支手機）</div><input id="w6p" type="password" style="width:100%" value="${esc(c.pw)}">
      <button class="pill acc" id="w6s" style="margin-top:8px">儲存</button></details>
    <button class="pill" id="wkr" style="margin-top:14px">🔄 再連一次</button></div></div>`;
  $('#w6s').onclick=()=>{LS.set('w1060',{u:$('#w6u').value.trim(),pw:$('#w6p').value});toast('存好了');offline()};
  $('#wkr').onclick=()=>{$('#app').innerHTML='<div class="login"><div class="mu">連線中…</div></div>';boot()};
  if(dn&&$('#wkb')){$('#wkb').style.display='';const e=$('#wks');if(e)e.innerHTML='① 電腦：✔ 開著（Tailscale 有回應）<br>② SortCut：✖ 沒開'}
  if($('#wk'))$('#wk').onclick=()=>wakeGo('wake');if($('#wkc'))$('#wkc').onclick=w60Check;if($('#wkb'))$('#wkb').onclick=()=>{if(confirm('電腦開著但 SortCut 沒回應：請 1060 叫這台電腦重新開機？'))wakeGo('reboot')};if(WAKE)wakeShow()}
async function w60Check(){const e=$('#wks'),b=$('#wkc');if(b)b.disabled=true;e.innerHTML='① 電腦有沒有開：問 1060 中…<br>② SortCut：連不到';const j=await w60('/api/pc/helper/live');if(b)b.disabled=false;
  if(!j.ok)return e.innerHTML='① 電腦有沒有開：✖ '+esc(j.message||'問不到')+'<br>② SortCut：連不到';
  if(j.set===false)return e.innerHTML='① 1060 還沒設定幫手電腦：TikLive → 工具 → 🤝 幫手電腦';
  if(j.awake){e.innerHTML='① 電腦：✔ 開著<br>② SortCut：✖ 沒回應（可能沒開或當掉）→ 到電腦上打開 SortCut，不行再「🔁 重開電腦」';$('#wkb').style.display=''}
  else e.innerHTML='① 電腦：😴 睡著或沒開機 → 按「⏰ 喚醒電腦」'}
function wakeShow(){const b=WAKE&&WAKE.rb?$('#wkb'):$('#wk'),m=$('#wkm');if(!b||!WAKE)return;const s=Math.round((Date.now()-WAKE.t0)/1000);b.disabled=true;b.textContent=`${WAKE.rb?'重開中':'喚醒中'}… ${Math.floor(s/60)}:${String(s%60).padStart(2,'0')}`;if(m)m.textContent=WAKE.msg||''}
async function wakeGo(k){if(WAKE)return;const r=await w60('/api/pc/helper/'+k,{pw:W60().pw});const m=$('#wkm');
  if(!r.ok){if(m)m.textContent='✖ '+(r.message||'叫不起來');return}
  LS.set('w60t',Date.now());WAKE={t0:Date.now(),msg:r.message||(k==='reboot'?'叫電腦重開機了':'喚醒封包送出去了'),awake:false,rb:k==='reboot'};wakeShow();const tk=setInterval(wakeShow,1000);
  WAKE.iv=setInterval(async()=>{const w=WAKE;if(!w)return;
    if(Date.now()-w.t0>(w.rb?300000:180000)){clearInterval(w.iv);clearInterval(tk);WAKE=null;offline();const m=$('#wkm');if(m)m.textContent='叫不醒：電腦可能是關機（不是睡眠）、沒插網路線，或 BIOS 的網路喚醒沒開';return}
    if(!w.awake){const j=await w60('/api/pc/helper/live');if(j&&j.set===false)w.msg='1060 還沒設定幫手電腦：TikLive → 工具 → 🤝 幫手電腦';else if(j&&j.awake){w.awake=true;w.msg='電腦醒了，等 SortCut 起來…'}else w.msg=(j&&j.net)?j.message:'還在睡…（開機大約 30 秒～2 分鐘）';if(!w.awake)return}
    try{const r=await fetch('/api/hello',{headers:{'X-VS-Token':TOK},cache:'no-store'});if(r.ok){clearInterval(w.iv);clearInterval(tk);WAKE=null;toast('✔ 電腦醒了');boot()}}catch(e){}},5000)}
function showLogin(h){
  $('#app').innerHTML=`<div class="login"><div class="logo" style="justify-content:center;font-size:22px"><img src="icon-192.png" alt="" style="width:40px;height:40px;border-radius:11px">SortCut</div><div class="mu" style="margin-top:6px">影片初剪整理　手機遙控　V${esc(VER)}</div>
  <div class="panel" style="margin-top:18px">${h&&h.pin_set===false?'<p class="mu">電腦上還沒設定 PIN：到 SortCut 的 設定 → 📱 手機網頁 設一個。</p>':''}
  <input id="pin" type="password" autocomplete="current-password" placeholder="PIN"><button class="pill acc" style="width:100%;padding:11px" id="go">登入</button>
  <p class="mu" style="margin-bottom:0">登入一次就會記住，程式重開、更新都不用再輸入。</p></div></div>`;
  const go_=async()=>{const j=await api('/api/login',{pin:$('#pin').value},{quiet:true});if(j.ok){TOK=j.token;LS.set('tok',TOK);shell();roBadge(!!j.ro)}else toast(j.message||'PIN 不對')};
  $('#go').onclick=go_;$('#pin').onkeydown=e=>{if(e.key==='Enter')go_()};setTimeout(()=>$('#pin')?.focus(),100);
}

// ---------------------------------------------------------------- 外框（照 TikLive：上面 logo＋分頁，正中間浮動按鈕）
const V=()=>$('#v');
const isPC=()=>document.body.classList.contains('pc');
function setView(v){LS.set('view',v);closeAll().then(()=>{document.body.classList.toggle('pc',v==='pc');document.body.classList.remove('fopen');shell();toast(v==='pc'?'🖥 網頁版（這台瀏覽器會記住；左上可以切回手機版）':'📱 手機版')})}
(()=>{const q=location.search;if(/[?&]m=1/.test(q))LS.set('view','phone');else if(/[?&]pc=1/.test(q))LS.set('view','pc');if(LS.get('view','')==='pc')document.body.classList.add('pc')})();
let INSTP=null;window.addEventListener('beforeinstallprompt',e=>{e.preventDefault();INSTP=e;const b=$('#inst');if(b)b.hidden=false});
let SHELL=false;
function shell(){
  $('#app').innerHTML=`<header><div class="bar"><div class="logo"><img src="icon-192.png" alt="">SortCut</div>${mswHTML(curMode())}<button id="inst" class="inst" hidden>📲 安裝 App</button><div class="rt"><div id="clk" class="clk"></div><span class="ver" title="程式版本">V${esc(VER)}</span><button class="vsw" id="vsw" title="${isPC()?'切回手機版介面':'切到網頁版（電腦／平板的大螢幕版面）'}">${isPC()?'📱 手機版':'🖥 網頁版'}</button></div>${dspHTML()}</div>
<nav id="tabs">${tabsHTML(curMode())}</nav></header><main id="v"></main>`;
  $('#vsw').onclick=()=>setView(isPC()?'phone':'pc');
  setTimeout(fabFit,50);setTimeout(fabFit,600);
  dspTick();
  $('#inst').hidden=!INSTP;$('#inst').onclick=async()=>{if(!INSTP)return;INSTP.prompt();try{await INSTP.userChoice}catch(e){}INSTP=null;$('#inst').hidden=true};
  $('#tabs').onclick=e=>{const b=e.target.closest('button[data-t]');if(!b)return;if(b.dataset.t==='fcx'){location.href='/fc/';return}   // V0.5.00 🗂 整理＝FileCompare 的手機版
  if(location.hash==='#'+b.dataset.t){window.scrollTo({top:0,behavior:'smooth'});return}closeAll().then(()=>{location.hash=b.dataset.t})};
  const hh=()=>document.documentElement.style.setProperty('--hh',$('header').offsetHeight+'px');hh();window.addEventListener('resize',hh);
  if(!SHELL){window.addEventListener('hashchange',route);SHELL=true;
    const start=(location.hash&&!/^#(fx|rv|ppl)?$/.test(location.hash.replace(/\/.*$/,''))&&!/^#fx/.test(location.hash)?location.hash:'#dvs');if(location.hash!==start)try{history.replaceState(null,'',start)}catch(e){}   // V0.8.35 一打開一律先到「總覽」（不再回到上次的 10 秒剪輯：有私人影片）try{history.replaceState({root:1},'',start);history.pushState({guard:1},'',start)}catch(e){}
    sysFabInit();setInterval(poll,3000)}
  route();poll();
}
// V0.5.68 🎛 模式：vs（10 秒剪輯）／h265（轉檔）；整理是另一頁（/fc/）
function curMode(){const t=(location.hash||'').slice(1).split('/')[0];if(location.hash==='#tool/b2')return 'ai';if(location.hash==='#tool/dance'||location.hash==='#tool/ddash')return 'dance';if(t==='dh'||t==='cv')return 'h265';if(t==='dvs'||t==='fx')return 'vs';return LS.get('mode','vs')==='h265'?'h265':'vs'}
function tabsHTML(m){return (m==='h265'?[['dh','📊 總覽'],['cv','🗜 轉檔工作區'],['tools','工具','tset'],['set','設定','tset']]:[['dvs','📊 總覽'],['fx','▦ 10 秒剪輯'],['tools','工具','tset'],['set','設定','tset']]).map(([t,l,c])=>`<button data-t="${t}" class="${c||''}">${l}</button>`).join('')}
function modeSync(){const m=curMode();LS.set('mode',m);const n=$('#tabs');if(n&&n.dataset.m!==m){n.dataset.m=m;n.innerHTML=tabsHTML(m)}const w=$('#msw');if(w){w.dataset.m=m;$$('#msw button').forEach(b=>b.classList.toggle('on',b.dataset.m===m))}}
function route(){modeSync();const h=(location.hash||'#dvs').slice(1);const [t,arg]=h.split('/');const tab=['fx','rv','ppl','tools','set','dvs','dh','cv'].includes(t)?t:(t==='tool'?'tools':(t==='person'?'ppl':'dvs'));
  S.tab=tab;LS.set('tab',tab);$$('#tabs button').forEach(b=>b.classList.toggle('on',b.dataset.t===tab));if(S.selMode)setSel(false);if(PP.selMode)pSel(false);
  ['#cvbar','#pbar'].forEach(x=>{const b=$(x);b&&b.remove()});V().onclick=null;V().onchange=null;V().classList.remove('tq');S.gen++;
  if(t==='tool'&&arg==='h265'){location.replace('#dh');return}   // V0.9.08 🗜 H265 從左上角拿掉，放在工具裡
  if(t==='tool'&&arg)viewTool(decodeURIComponent(arg));else if(t==='person'&&arg)viewPerson(+arg);else if(tab==='rv'||tab==='ppl'||tab==='fcx'){LS.set('tab','fx');try{history.replaceState(null,'','#fx')}catch(e){}location.href='/fc/';return}else ({fx:viewFx,tools:viewTools,set:viewSet,dvs:()=>dzShow(V(),'vs',api),dh:()=>dzShow(V(),'h265',api),cv:()=>{viewTool('conv');$$('#tabs button').forEach(b=>b.classList.toggle('on',b.dataset.t==='cv'))}})[tab]();window.scrollTo(0,0)}
function connBar(ok){try{if(!(S.state&&S.state.lab&&S.state.lab.conn_bar))return;let b=$('#connb');   // V0.4.02 📶 連不到電腦時頂端一直顯示，連回來自動消失
  if(ok){S._lastOk=Date.now();if(b){b.textContent='✅ 連回來了';b.style.background='#1d3a2a';setTimeout(()=>{const x=$('#connb');if(x)x.remove()},1500)}return}
  if(!b){b=document.createElement('div');b.id='connb';b.style.cssText='position:fixed;top:0;left:0;right:0;z-index:9999;background:#5a1d1d;color:#fff;font-size:13px;padding:6px 10px;text-align:center';document.body.appendChild(b)}
  const t=S._lastOk?new Date(S._lastOk).toTimeString().slice(0,5):'—';b.textContent=`⚠ 連不到電腦，自動重試中…（上次連上 ${t}；看一下 Tailscale、電腦開著嗎）`}catch(e){}}
function roBadge(on){S.ro=on;if(!on||$('#robadge'))return;const b=document.createElement('div');b.id='robadge';b.textContent='👀 唯讀';b.style.cssText='position:fixed;right:8px;bottom:64px;z-index:9998;background:#3a3150;color:#fff;font-size:12px;padding:3px 8px;border-radius:10px;opacity:.85';document.body.appendChild(b)}   // V0.4.30 👀
async function poll(){
  if(document.hidden)return;
  let s;try{s=await api('/api/state',undefined,{quiet:true})}catch(e){connBar(false);return}
  if(!s.ok)return;connBar(true);try{if(s.brk&&s.brk.id&&LS.get('brkSaid',0)!==s.brk.id){LS.set('brkSaid',s.brk.id);toast(`👀 已經連續分級 ${s.brk.mins} 分鐘（${s.brk.n} 部）了，休息一下吧`,15000);try{if(document.hidden&&Notification.permission==='granted'&&!ntfQuiet())new Notification('SortCut',{body:'👀 連續分級 '+s.brk.mins+' 分鐘了，休息一下吧'})}catch(e){}}}catch(e){}try{const a=S.state&&S.state.sprint,b=s.sprint;if(a&&a.on&&b&&!b.on)toast(`🏁 衝刺結束：${b.min} 分鐘分了 ${b.n} 部（每分鐘 ${b.rate}）${b.new_best?'　🏆 新紀錄！':''}`,12000)}catch(e){}try{notifyDiff(S.state,s)}catch(e){}S.state=s;try{document.body.classList.toggle('bnav',!!(s.lab&&s.lab.bottom_nav))}catch(e){}try{goalBar();upGoalBar();S._sprAt=Date.now();sprBar();const lg=JSON.stringify(s.lab||{});if(lg!==S._labSig){const first=S._labSig===undefined;S._labSig=lg;{const b=$('#qsyn');if(b)b.style.display=labOn('smart_search')?'':'none';const r=$('#qrnd');if(r)r.style.display=labOn('random_pick')?'':'none'}if($('#chips')&&(!first||S.lastChips!==undefined))chips(S.lastChips)}}catch(e){}const c=$('#clk');if(c)c.textContent=s.time||'';
  if(s.ver&&s.ver!==VER){toast('電腦更新到 V'+s.ver+'，重新載入…');setTimeout(()=>location.reload(),1200);return}
  const w=$('#sysPop');if(w&&w.dataset.t==='bg')bgRender($('.sysPopB',w));if(w&&w.dataset.t==='ed')edRender($('.sysPopB',w));
  edbPaint();if(S.tab==='tools'&&$('#tbgS')){tbgPaint();cardLive()}
}

/* ================= 📊 效能／🖥 背景／✂ 轉檔／🗂 分類（浮動視窗；點旁邊回到原本的頁面，原本在看的不會停） ================= */
const SYSPOP_T={pf:'📊 電腦效能',bg:'🖥 後台狀態',ed:'✂ 轉檔（初剪／轉檔）',lv:'🗂 分類（分級）'};
function sysFabInit(){if($('#sysFab'))return;const b=document.createElement('div');b.id='sysFab';
  b.innerHTML='<button type="button" data-t="pf">📊 效能</button><button type="button" data-t="bg">🖥 背景</button><button type="button" data-t="ed">✂ 轉檔<em class="n" hidden></em><em class="r" hidden></em></button><button type="button" data-t="lv">🗂 分類</button>';
  b.onclick=e=>{const x=e.target.closest('[data-t]');if(!x)return;e.stopPropagation();const w=$('#sysPop');if(!w)sysPopOpen(x.dataset.t);else if(w.dataset.t===x.dataset.t)w._close();else w._tab(x.dataset.t)};
  document.body.appendChild(b)}
function edbCount(){const s=S.state;if(!s)return null;const J=s.jobs||{};const done=(J.cuts||[]).filter(c=>c.state==='done').length;const run=(J.cut_active||0)+(J.conv||[]).length;return {done,run}}
function edbPaint(){const c=edbCount(),b=$('#sysFab [data-t="ed"]');if(!c||!b)return;let seen=+LS.get('edb_seen',-1);if(seen<0||seen>c.done){seen=c.done;LS.set('edb_seen',seen)}
  const n=Math.max(0,c.done-seen),N=$('.n',b),R=$('.r',b);N.hidden=!n;N.textContent='+'+n;R.hidden=!c.run;R.textContent=c.run}
function sysPopOpen(t0){if($('#sysPop'))return;const w=document.createElement('div');w.id='sysPop';
  w.innerHTML=`<div class="sysPopW"><div class="sysPopH"><b class="sysPopTt"></b><span class="sysPopN">點旁邊回到原本的頁面</span><button type="button" class="sysPopX" title="關閉">✕</button></div><div class="sysPopB"><div class="empty">讀取中…</div></div><div class="sysPopR" title="上下拖：調整視窗高度（點兩下恢復 50%）"><i></i></div></div>`;
  document.body.appendChild(w);const W=$('.sysPopW',w),body=$('.sysPopB',w);
  const setH=f=>{f=Math.max(.25,Math.min(.9,+f||.5));W.style.height=(f*100)+'%';return f};let hf=setH(LS.get('syspop_h',.5));
  const gr=$('.sysPopR',w);let dg=null;
  gr.onpointerdown=e=>{gr.setPointerCapture(e.pointerId);dg={y:e.clientY,h:W.getBoundingClientRect().height};gr.classList.add('on');e.preventDefault();e.stopPropagation()};
  gr.onpointermove=e=>{if(!dg)return;hf=setH((dg.h+e.clientY-dg.y)/w.getBoundingClientRect().height)};
  gr.onpointerup=gr.onpointercancel=()=>{if(!dg)return;dg=null;gr.classList.remove('on');LS.set('syspop_h',+hf.toFixed(3))};gr.ondblclick=()=>{hf=setH(.5);LS.set('syspop_h',.5)};
  let iv=null;const tick=()=>{if(!w.isConnected){clearInterval(iv);return}if(document.hidden)return;const t=w.dataset.t;if(t==='pf')pfLoad(body);else if(t==='lv')lvLoad(body)};
  const tab=t=>{w.dataset.t=t;$('.sysPopTt',w).textContent=SYSPOP_T[t]||'';$$('#sysFab [data-t]').forEach(b=>b.classList.toggle('on',b.dataset.t===t));body.innerHTML='<div class="empty">讀取中…</div>';body._ok=0;body._t=0;body.onclick=null;
    if(t==='bg')bgRender(body);if(t==='ed'){edRender(body);LS.set('edb_seen',(edbCount()||{}).done||0);edbPaint()}tick()};
  w._tab=tab;tab(SYSPOP_T[t0]?t0:'pf');iv=setInterval(tick,2000);
  const close=layer(w,()=>{clearInterval(iv);$$('#sysFab [data-t]').forEach(b=>b.classList.remove('on'))});
  w.addEventListener('click',e=>{if(e.target===w)close()});$('.sysPopX',w).onclick=()=>close()}
function spark(H,color){const v=(H||[]).map(x=>x==null?null:+x);if(!v.length)return '';const n=v.length;let d='',pen=false;v.forEach((y,i)=>{if(y==null){pen=false;return}const X=(i/(Math.max(1,n-1))*100).toFixed(2),Y=(33-Math.min(100,Math.max(0,y))*0.32).toFixed(2);d+=(pen?' L':' M')+X+' '+Y;pen=true});
  return `<svg viewBox="0 0 100 34" preserveAspectRatio="none"><path d="${d.trim()}" fill="none" stroke="${color}" stroke-width="1.6" vector-effect="non-scaling-stroke"/></svg>`}
const PFW_N={b2:'🧠 AI 大腦',dance:'💃 跳舞',px:'🔵 轉 480p',conv:'🔁 轉檔',smooth:'✨ 順滑版',thumb:'🖼 預覽圖',main:'🖥 主程式',tk:'🟣 TikLive',other:'⬜ 其他'};
function pfWho(D){if(!D||!D.ok)return '';const c1='#338ced',c2='#e76624',PC=v=>(v>=9.95?Math.round(v):Math.round((v||0)*10)/10)+'%',ln=(H,c)=>{const a=(H||[]).slice(-60);if(!a.length||Math.max(...a)<=0)return '';return `<polyline fill="none" stroke="${c}" stroke-width="1.4" vector-effect="non-scaling-stroke" points="${a.map((v,i)=>((60-a.length+i)/59*100).toFixed(1)+','+(19-Math.min(100,Math.max(0,v))*.18).toFixed(1)).join(' ')}"/>`};   // V0.9.07 📟 誰在用：九格縮小放在硬碟下面
  return `<div class="edjH">📟 誰在用（<span style="color:${c1}">■</span> CPU　<span style="color:${c2}">■</span> GPU，整台電腦的幾 %）</div>`+(!D.ready?'<div class="mu" style="font-size:12px">量測中…（第一次要等幾秒）</div>':`<div class="pfW">${D.cards.map(c=>{const g=Math.max(c.gpu||0,c.enc||0,c.dec||0);return `<a href="#tool/who" class="${c.state==='use'?'use':''}" title="${esc(c.name)}${c.text?'：'+esc(c.text):''}"><h5>${esc(PFW_N[c.k]||c.name)}</h5><div>CPU<u><i style="width:${Math.min(100,c.cpu||0)}%;background:${c1}"></i></u><b>${PC(c.cpu)}</b></div><div>GPU<u><i style="width:${Math.min(100,g)}%;background:${c2}"></i></u><b>${PC(g)}</b></div><svg viewBox="0 0 100 20" preserveAspectRatio="none">${ln((c.hist||{}).cpu,c1)}${ln((c.hist||{}).gpu,c2)}</svg></a>`}).join('')}</div>`)}
const gpuRows=G=>G.map(u=>`<div class="edjI"><div class="edjT"><b>${esc(u.short)}</b><span class="mu">${u.disp?'接螢幕・':''}<span style="${u.temp>=83?'color:var(--red)':''}">${Math.round(u.temp||0)}°C</span></span><b style="margin-left:auto">${Math.round(u.util||0)}%</b></div><div class="pg" style="margin:5px 0"><i style="width:${Math.min(100,u.util||0)}%"></i></div><small>壓縮 ${Math.round(u.enc||0)}%・解碼 ${Math.round(u.dec||0)}%・記憶體 ${((u.mem||0)/1024).toFixed(1)}／${Math.round((u.mem_t||0)/1024)} GB</small></div>`).join('');   // V0.9.12 兩張卡才有
async function pfLoad(body){let P,WH=null;try{[P,WH]=await Promise.all([api('/api/perf',undefined,{quiet:true}),api('/api/who',undefined,{quiet:1}).catch(()=>null)])}catch(e){if(!body._ok)body.innerHTML='<div class="empty">連不到電腦或資料讀取失敗</div>';return}if(!body.isConnected||!P.ok||$('#sysPop').dataset.t!=='pf')return;body._ok=1;
  const g=P.gpu||{},H=P.hist||{};const card=(t,v,u,h,c,sub)=>`<div class="pfC"><small>${t}</small><b>${v==null||isNaN(v)?'—':v}<small>${u||''}</small></b>${sub?`<small>${sub}</small>`:''}${spark(h,c)}</div>`;
  const st=body.scrollTop;body.innerHTML=`<div class="mu" style="margin-bottom:6px">${esc(P.time)} · 每 2 秒更新　做中：預覽圖 ${P.jobs.th} · 轉檔 ${P.jobs.cv} · 初剪 ${P.jobs.cut}</div><div class="pfG">
   ${card('CPU',P.cpu==null?null:Math.round(P.cpu),'%',H.cpu,'#4dc9ff')}${card('記憶體',P.ram==null?null:Math.round(P.ram),'%',H.ram,'#9b6dff',P.ram_total?fmtB(P.ram_used)+'／'+fmtB(P.ram_total):'')}
   ${g.name?card('顯示卡',Math.round(g.util),'%',H.gpu,'#45d483',esc(g.name)+(g.temp!=null?' · '+Math.round(g.temp)+'°C':'')):''}
   ${g.name?card('壓縮 NVENC',Math.round(g.enc),'%',H.enc,'#f0ad4e'):''}${g.name?card('解碼',Math.round(g.dec),'%',H.dec,'#ff5c8a'):''}
   ${g.name?card('顯示記憶體',g.mem_t?Math.round(g.mem*100/g.mem_t):null,'%',H.vram,'#43d9ff',g.mem_t?Math.round(g.mem)+'／'+Math.round(g.mem_t)+' MB':''):''}</div>
   ${(P.gpus||[]).length>1?`<div class="edjH">🎮 每張顯示卡</div>${gpuRows(P.gpus)}`:''}<div class="edjH">💽 硬碟</div>${(P.disks||[]).map(d=>{const pu=d.total?Math.round((d.total-d.free)*100/d.total):null;return `<div class="edjI"><div class="edjT"><b>${esc(d.label)}</b><span class="mu">${esc(d.media||'')}${d.busy!=null?' · 忙碌 '+Math.round(d.busy)+'%':''} · 預覽圖 ${d.th||0} · 轉檔 ${d.cv||0}</span></div>
   ${pu!=null?`<div class="pg" style="margin:5px 0"><i style="width:${pu}%;background:${pu>=90?'var(--red)':pu>=75?'var(--orange)':'var(--vline)'}"></i></div><small>已用 ${pu}% · 剩 ${fmtB(d.free)}／${fmtB(d.total)}${d.eta?' · 預覽圖還要 '+eta(d.eta):''}</small>`:''}${d.note?`<small>${esc(d.note)}</small>`:''}</div>`}).join('')||'<div class="mu">—</div>'}${pfWho(WH)}`;body.scrollTop=st}
const BGST={run:['▶ 進行中','var(--green)'],wait:['⏳ 排隊中','var(--orange)'],pause:['⏸ 暫停中','var(--red)'],idle:['— 沒事','var(--sub)'],err:['✖ 出錯','var(--red)']};
function ovHTML(L,all){return (L||[]).filter(o=>all||o.state!=='idle').map(o=>{const [nm,col]=BGST[o.state]||[o.state,'var(--sub)'];const bits=[];if(o.left!=null)bits.push('剩 '+(+o.left).toLocaleString()+' 個');if(o.speed)bits.push(esc(o.speed));if(o.eta)bits.push('還要 '+eta(o.eta));
  return `<div class="edjI ${o.state==='run'?'run':o.state==='err'?'bad':''}"><div class="edjT"><b>${o.icon} ${esc(o.name)}</b><span style="color:${col};font-weight:800;font-size:12px">${nm}</span><span class="mu" style="margin-left:auto">${bits.join(' · ')}</span></div>
   ${(o.items||[]).map(x=>`<small style="white-space:nowrap;overflow:hidden;text-overflow:ellipsis">⚙ ${esc(x.name||'')}${x.sub?' · '+esc(x.sub):''}</small>${x.pct!=null?`<div class="pg" style="margin:3px 0"><i style="width:${x.pct||0}%"></i></div>`:''}`).join('')}${o.note?`<small>${esc(o.note)}</small>`:''}</div>`}).join('')}
const CST={run:['▶ 進行中','var(--green)'],idle:['— 沒事','var(--sub)'],pause:['⏸ 暫停中','var(--red)'],hold:['⚖ 讓路中','var(--orange)']};
function ctlHTML(c){const M=c.mf||{};return `<div class="edjH">⏯ 總控制（CPU ${c.cpu}%・誰先、用多少在右上角 🚦）</div>${M.active?`<div style="border:1px solid #f0ad4e;border-radius:10px;padding:6px 10px;margin:6px 0;color:#f0c27a">🛟 <b>主程式優先中</b>（${esc(M.why||'')}）：背景先退開，順了 ${M.left} 秒後慢慢放回來</div>`:''}
  ${c.kinds.map(k=>{const [nm,col]=CST[k.state]||[k.state,'var(--sub)'];return `<div class="edjI ${k.state==='run'?'run':''}"><div class="edjT"><b>${k.prio}. ${k.icon} ${esc(k.name)}</b><span style="color:${col};font-weight:800;font-size:12px">${nm}</span>
   <span class="mu" style="margin-left:auto">${k.pct!=null?k.pct+'%（'+(+k.done).toLocaleString()+'／'+(+k.total).toLocaleString()+'）':''}</span></div>
   ${k.pct!=null?`<div class="pg" style="margin:3px 0"><i style="width:${k.pct}%"></i></div>`:''}${k.last?`<small>${k.state==='pause'?'⏸ 停在':'最近'}：${esc(k.last)}</small>`:''}${k.held?`<small style="color:var(--orange)">${esc(k.held)}</small>`:''}${k.ramp?`<small>慢慢加速中：現在最多同時 ${k.ramp} 個</small>`:''}${k.slow?`<small style="color:var(--orange)">電腦很忙：降速成同時最多 ${k.slow} 個</small>`:''}
   <div class="row" style="margin-top:5px;gap:6px">${k.state==='pause'?`<button class="pill ok" data-bc="resume" data-k="${k.k}">▶ 繼續</button>`:`<button class="pill wa" data-bc="pause" data-k="${k.k}">⏸ 暫停</button>`}${k.running&&k.k!=='hotzone'?`<button class="pill er" data-bc="stop" data-k="${k.k}">⏹ 立刻停</button>`:''}</div></div>`}).join('')}
  <div class="row" style="margin:6px 0;gap:6px"><button class="pill" data-bc="all_pause">⏸ 全部暫停</button><button class="pill" data-bc="all_resume">▶ 全部繼續（照順序慢慢加）</button><button class="pill" data-bc="pack_now">💾 現在寫到各硬碟</button></div>
  ${c.log&&c.log.length?`<small class="mu">${c.log.slice(0,5).map(esc).join('<br>')}</small>`:''}`}
function gwHours(k){return new Promise(res=>{const d=document.createElement('div');d.style.cssText='position:fixed;inset:0;z-index:1000000;background:#0008;display:flex;align-items:center;justify-content:center';
  d.innerHTML=`<div style="background:#151a22;color:#eef;border:1px solid #3a4250;border-radius:14px;padding:14px;width:min(340px,92vw)"><b>設 0 分＝先停</b><div class="mu" style="font-size:12.5px;margin:4px 0 10px">要停多久？時間到自己變回 1 分</div><div style="display:flex;flex-wrap:wrap;gap:6px">${[0.5,1,2,4,8,24].map(h=>`<button class="pill acc" data-gh="${h}">${h<1?'30 分鐘':h+' 小時'}</button>`).join('')}<button class="pill" data-gh="0">取消</button></div></div>`;
  d.onclick=e=>{const b=e.target.closest('[data-gh]');if(!b&&e.target!==d)return;e.stopPropagation();d.remove();res(b?+b.dataset.gh:0)};document.body.appendChild(d)})}
async function bcClick(e){const b=e.target.closest('[data-bc]');if(!b)return false;e.stopPropagation();const a=b.dataset.bc;if(a==='stop'&&!confirm('立刻停：正在做的也停掉，放回排隊（下次從頭做那一部）？'))return true;
  if(a==='work'&&b.dataset.k==='all'&&!confirm('全部停：背景工作暫停、跳舞停、AI 大腦停、這台不當幫手、不轉 480p。確定？'))return true;if(a==='boot_go'||a==='boot_pause'){const x=$('#bootBar');if(x)x.remove()}
  if(a==='gw'){const v=+b.dataset.v;if(v===0){const h=await gwHours(b.dataset.k);if(!h)return true;b.dataset.h=h}}   /* V0.8.63 顯示卡分數：設 0 先問停幾小時 */
  const body={a,k:b.dataset.k};if(b.dataset.c)body.c=b.dataset.c;if(a==='guard')body.on=b.dataset.on==='1';if(a==='gw'){body.v=+b.dataset.v;body.h=+(b.dataset.h||1)}const j=await api('/api/bgctl',body);if(j.ok)toast(j.message||'好了',j.message?6000:undefined);const bd=document.querySelector('#sysPop .sysPopB');if(bd){bd._t=0;bgRender(bd)}return true}
document.addEventListener('click',e=>{if(e.target.closest('[data-bc]'))bcClick(e)},true);
async function bootBar(){let d;try{d=await api('/api/bg',undefined,{quiet:true})}catch(e){return}const bt=d&&d.ok&&(d.ctl||{}).boot;let x=$('#bootBar');   // V0.8.25 剛開程式：上面一條，告訴你 2 分鐘後要開始做哪些、可以現在開始或全部先暫停
  if(!bt){if(x)x.remove();return}
  if(!x){x=document.createElement('div');x.id='bootBar';x.style.cssText='position:fixed;left:8px;right:8px;bottom:calc(env(safe-area-inset-bottom) + 66px);z-index:9700;background:#2b2410;border:1px solid #ffc94d;color:#fff;border-radius:12px;padding:8px 10px;font-size:13px;box-shadow:0 4px 16px #0008';document.body.appendChild(x)}
  x.innerHTML=`<b>⏳ ${bt.left} 秒後開始背景工作</b> <small style="opacity:.8">（${bt.what.map(esc).join('、')}）</small><div style="display:flex;gap:6px;margin-top:6px"><button class="pill acc" data-bc="boot_go">▶ 現在開始</button><button class="pill" data-bc="boot_pause">⏸ 全部先暫停</button><button class="pill" onclick="this.closest('#bootBar').remove()">先不管</button></div>`;
  setTimeout(()=>{if($('#bootBar'))bootBar()},5000)}
setTimeout(bootBar,1500);
document.addEventListener('click',async e=>{const b=e.target.closest('[data-share]');if(!b)return;e.stopPropagation();   // V0.3.29 兩台電腦同步新功能設定
  if(b.dataset.share==='x'){const j=await api('/api/new',{a:'share_export'});return toast(j.message||'',5000)}
  const j=await api(U('/api/new',{a:'share_list'}));const L=(j.rows||[]).filter(x=>!x.mine);if(!L.length)return toast('硬碟上沒有另一台存的設定（另一台先按「🔄 設定存到硬碟」）',5000);
  menu('📥 套用哪一份？',L.map(x=>[`${x.d}:　${x.pc_name}　${new Date(x.t*1000).toLocaleString()}　打開 ${x.n_on} 個`,async()=>{if(!confirm('套用這份設定？（這台的上傳資料夾、讓路程式不會被蓋掉）'))return;const r=await api('/api/new',{a:'share_import',d:x.d});toast(r.message||'');try{SETD=await api('/api/settings');setCat('lab')}catch(e){}}]))},true);
document.addEventListener('click',async e=>{const b=e.target.closest('[data-pack]');if(!b)return;e.stopPropagation();if(!confirm('一次打開「'+b.dataset.pack+'」？（之後可以一個一個關）'))return;const j=await api('/api/new',{a:'pack_on',name:b.dataset.pack});toast(j.message||'');if(j.ok){try{SETD=await api('/api/settings');setCat('lab')}catch(x){}}},true);   // V0.2.93
document.addEventListener('click',async e=>{const b=e.target.closest('[data-cp]');if(!b)return;e.stopPropagation();if(b.dataset.cp==='clear'&&!confirm('清掉還沒開始的排隊？'))return;const j=await api('/api/new',{a:'copy_ctl',do:b.dataset.cp});toast(j.message||'');if(j.ok&&S.state)S.state.copy=j.copy},true);   // V0.2.76
function fcRow(f){if(!f)return '';const t=[f.run.length?'▶ '+f.run.join('、'):'',f.pause.length?'⏸ 暫停：'+f.pause.join('、'):'',f.auto.length?'⚖ 電腦忙讓路：'+f.auto.join('、'):'',f.hold?'🤝 '+f.hold:''].filter(Boolean);   // V0.5.10 整理（FileCompare）的背景也在這裡看
  return `<a class="edjI" href="/fc/?go=tool:bg" style="display:block;text-decoration:none;color:inherit"><div class="edjT"><b>🗂 整理（FileCompare）</b><span style="margin-left:auto">看詳細 ›</span></div><small>${t.length?t.map(esc).join('<br>'):'現在沒有背景工作 ✔'}</small></a>`}
async function bgRender(body){const s=S.state;if(!body)return;if(body._busy)return;if(body._t&&Date.now()-body._t<1800)return;body._busy=1;let d;try{d=await api('/api/bg',undefined,{quiet:true})}catch(e){body._busy=0;return}body._busy=0;body._t=Date.now();
  if(!body.isConnected||!d.ok||($('#sysPop')&&$('#sysPop').dataset.t!=='bg'))return;const paused=d.th_paused&&d.cv_paused;const st=body.scrollTop;
  const gwH=(()=>{const G=d.gw;if(!G)return'';const X=G.sys||{},pc=v=>v==null?'—':Math.round(v)+'%',dg=v=>v==null?'—':Math.round(v)+'°';   // V0.8.01 顯示卡／CPU 正在做什麼
    return `<div class="edjI" style="border:1px solid var(--vline);border-radius:12px;padding:8px;margin-bottom:8px"><div class="edjT"><b>🎛 顯示卡／CPU 正在做什麼</b></div>
      <small>🖥 CPU ${pc(X.cpu)}・記憶體 ${pc(X.ram)}・顯示卡 ${pc(X.gpu)}（編碼 ${pc(X.enc)}／解碼 ${pc(X.dec)}）・顯卡 ${dg(X.gt)}${X.ct!=null?'・CPU '+dg(X.ct):''}${(X.gpus||[]).length>1?'<br>'+X.gpus.map(u=>`🎮 <b>${esc(u.n)}</b> ${pc(u.gpu)}（編碼 ${pc(u.enc)}／解碼 ${pc(u.dec)}）・記憶體 ${pc(u.vram)}・${dg(u.gt)}`).join('<br>'):''}</small>
      ${G.turn?`<div style="font-size:12.5px;color:#ffc94d;margin-top:3px">🔁 ${esc(G.turn)}</div>`:''}
      ${(G.work||[]).length?(G.work||[]).slice().sort((a,b)=>(b.gw??-1)-(a.gw??-1)).map(w=>{const T=(G.work||[]).filter(x=>x.gw!=null&&x.act!==false),sm=T.reduce((s,x)=>s+(+x.gw||0),0)||1,pc=Math.round((+w.gw||0)/sm*10*10)/10;
        /* V0.8.64 對齊：左邊固定寬的分數格（不會跟著文字長短跳），中間名字＋狀態，右邊按鈕 */
        return `<div style="display:grid;grid-template-columns:136px 1fr auto;gap:8px;align-items:center;font-size:13px;margin-top:5px;border-top:1px solid #8882;padding-top:5px">
        <div>${w.gw!=null?`<div style="display:grid;grid-template-columns:30px 26px 30px;align-items:center;border:1px solid #ffc94d88;border-radius:8px;padding:2px;color:#ffc94d;text-align:center"><button class="pill" data-bc="gw" data-k="${w.c}" data-v="${Math.max(0,w.gw-1)}" style="height:24px;padding:0">−</button><b style="font-size:15px">${w.gw}</b><button class="pill" data-bc="gw" data-k="${w.c}" data-v="${Math.min(10,w.gw+1)}" style="height:24px;padding:0">＋</button></div><div class="mu" style="font-size:11px;text-align:center;margin-top:1px;white-space:nowrap">${w.gz?'⏸ 停到 '+new Date(w.gz*1000).toTimeString().slice(0,5):(w.act===false?'沒在用・不佔':'＝ '+pc+'／10')}</div>`:''}</div>
        <div style="min-width:0"><b>${esc(w.k)}</b>${w.g?` <span style="font-size:11px;border:1px solid #7fb3ff;color:#7fb3ff;border-radius:6px;padding:0 5px">${esc(w.g)}</span>`:''} <span class="mu" style="font-size:11.5px">${w.real?`CPU ${Math.round(w.real[0])}%・GPU ${Math.round(w.real[1])}%`:'用 '+esc(w.on)}</span><div style="font-size:12px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">${esc(w.state||'')}${w.pct!=null&&w.pct!==''?`・${w.pct}%`:''}${w.n?`・同時 ${w.n}`:''}${w.left!=null?`・還剩 ${Number(w.left).toLocaleString()} 件`:''}${w.share?`・分到 ${w.share}%`:''}</div></div>
        <div style="display:flex;flex-direction:column;gap:4px;align-items:stretch">${w.c?`<button class="pill" data-bc="work" data-k="${w.c}" style="height:24px;padding:0 8px;white-space:nowrap">⏹ 停</button>`:''}</div></div>`}).join(''):'<div class="mu" style="font-size:12.5px;margin-top:4px">顯示卡現在沒在做事</div>'}
      <div class="row" style="margin-top:8px;gap:6px;flex-wrap:wrap"><button class="pill er" data-bc="work" data-k="all">⏸ 全部停（背景＋跳舞＋AI 大腦＋幫手）</button><button class="pill" onclick="(async()=>{const w=document.getElementById('sysPop');if(w&&w._close)await w._close();location.hash='tool/who'})()">📟 誰在用 CPU／GPU（每一件各用多少）</button></div></div>`})();
  const bt=(d.ctl||{}).boot,btH=bt?`<div class="edjI" style="border:1px solid #ffc94d;border-radius:12px;padding:8px;margin-bottom:8px"><b>⏳ 剛開程式：${bt.left} 秒後才開始背景工作</b><br><small class="mu">會開始的：${bt.what.map(esc).join('、')}</small><div class="row" style="margin-top:6px;gap:6px"><button class="pill acc" data-bc="boot_go">▶ 現在開始</button><button class="pill" data-bc="boot_pause">⏸ 全部先暫停</button></div></div>`:'';   // V0.8.25
  body.innerHTML=`${btH}${gwH}${fcRow(d.fc)}${s&&s.still_left!=null?`<div class="edjI"><div class="edjT"><b>😴 背景算靜止比例</b></div><small>${s.still_left?'還有 '+s.still_left.toLocaleString()+' 部要算（一次一部，慢慢來）':'全部算好了'}</small></div>`:''}${s&&s.auto_scan?`<div class="edjI"><div class="edjT"><b>👀 自動找新影片</b></div><small>${s.auto_scan.run?'掃描中…':'上次 '+(s.auto_scan.last_t?new Date(s.auto_scan.last_t*1000).toLocaleTimeString():'還沒跑過')+(s.auto_scan.last_t?'・多了 '+(s.auto_scan.last_new||0)+' 部':'')}</small></div>`:''}${s&&s.copy&&(s.copy.run||s.copy.q)?`<div class="edjI"><div class="edjT"><b>📤 複製到上傳資料夾</b></div><small>${esc(s.copy.cur||'')} ${s.copy.pct||0}%・還有 ${s.copy.q} 部・${fmtB(s.copy.speed||0)}/s・好了 ${s.copy.done}${s.copy.fail?'・失敗 '+s.copy.fail:''}<br>→ ${esc(s.copy.dir)}</small><div class="row" style="margin-top:4px"><button class="pill" data-cp="${s.copy.paused?'resume':'pause'}">${s.copy.paused?'▶ 繼續':'⏸ 暫停'}</button><button class="pill er" data-cp="clear">🗑 清空排隊</button></div></div>`:''}${s&&s.disk_warn&&s.disk_warn.length?`<div class="edjI bad"><div class="edjT"><b>⚠ 硬碟空間不足</b></div><small>${s.disk_warn.map(x=>esc(x.d)+(x.label?'（'+esc(x.label)+'）':'')+' 只剩 '+fmtB(x.free)+(x.days_full!=null?'，約 '+x.days_full+' 天滿':'')).join('、')}</small></div>`:''}${s&&s.offline&&s.offline.length?`<div class="edjI bad"><div class="edjT"><b>⚠ 硬碟離線</b></div><small>${s.offline.map(esc).join('、')}：這顆的工作先暫停，接回來會自動繼續</small></div>`:''}
  ${s&&s.db&&s.db.ok===false?`<div class="edjI bad"><div class="edjT"><b>⚠ 資料庫有問題</b></div><small>${esc(s.db.msg)}</small></div>`:''}
  <div class="row" style="margin-bottom:8px"><button class="pill ${paused?'ok':'wa'}" onclick="ctl('${paused?'resume_all':'pause_all'}')">${paused?'▶ 全部繼續':'⏸ 全部暫停'}</button>
   <button class="pill" onclick="ctl('${d.th_paused?'resume_th':'pause_th'}')">${d.th_paused?'▶ 預覽圖繼續':'⏸ 預覽圖暫停'}</button><button class="pill" onclick="ctl('${d.cv_paused?'resume_cv':'pause_cv'}')">${d.cv_paused?'▶ 轉檔繼續':'⏸ 轉檔暫停'}</button>
   <button class="pill" onclick="ctl('scan')">🔄 掃描</button><button class="pill" onclick="ctl('retry_failed')">↻ 失敗重做</button><button class="pill" onclick="ctl('cover')">🏠 電腦切到封面</button></div>
  ${d.ctl?ctlHTML(d.ctl):''}
  <div class="edjH">正在跑的（${d.time}）</div>${ovHTML(d.items,false)||'<div class="empty">現在沒有背景工作 ✔</div>'}
  <div class="edjH">全部項目</div>${ovHTML((d.items||[]).filter(o=>o.state==='idle'),true)}`;body.scrollTop=st}
function edRender(body){const s=S.state;if(!s||!body)return;const J=s.jobs||{};const SN={wait:'排隊中',run:'剪輯中',done:'初剪好了',fail:'失敗'};
  const st=body.scrollTop;let h=`<div class="edjH">🔁 轉檔（${(J.conv||[]).length} 個在轉 · 排隊 ${J.cv_wait||0}）</div>`;
  h+=(J.conv||[]).map(c=>`<div class="edjI run"><div class="edjT"><b>${esc(c.name)}</b><em>${c.pct||0}%</em><span>${esc(c.speed||'')}</span><button class="pill er" style="margin-left:auto" data-cvx="${c.id}">取消</button></div><div class="pg" style="margin:4px 0"><i style="width:${c.pct||0}%"></i></div></div>`).join('');
  h+=`<div class="row" style="margin-bottom:4px"><button class="pill" data-cvp>${s.cv_paused?'▶ 轉檔繼續':'⏸ 轉檔暫停'}</button>${J.cv_wait?'<button class="pill er" data-cvall>取消全部排隊</button>':''}</div>`;
  h+=`<div class="edjH">✂ 初剪（最近 ${(J.cuts||[]).length} 個）· 點一筆打開那部影片 <button class="pill" data-ccsv="1" style="float:right;padding:0 8px;font-size:11px">🧾 初剪清單 CSV</button></div>`;   // V0.7.06
  h+=(J.cuts||[]).length?J.cuts.map(c=>`<div class="edjI ${c.state==='run'?'run':c.state==='done'?'ok':c.state==='fail'?'bad':''}" data-fid="${c.fid}"><div class="edjT"><b>${esc(c.name)}</b><em>${SN[c.state]||esc(c.state)}</em><span>${c.nseg} 段 · ${fmtT(c.secs)} · ${c.merge?'合併':'分段'}${c.state==='run'&&c.pct!=null?' · '+Math.round(c.pct)+'%':''}${c.gone?' · 原檔已刪':''}</span>
   ${c.state==='done'&&!c.gone?`<button class="pill er" style="margin-left:auto" data-del="${c.fid}">刪原檔</button>`:''}</div>${c.err?`<small style="color:var(--red)">${esc(c.err)}</small>`:''}${(c.outs||[]).map(o=>`<small>→ ${esc(String(o).split(/[\\/]/).pop())}</small>`).join('')}</div>`).join(''):'<div class="empty">還沒有初剪</div>';
  body.innerHTML=h;body.scrollTop=st;
  body.onclick=async e=>{if(e.target.closest('[data-ccsv]')){e.stopPropagation();return dlCsv(U('/api/new',{a:'cuts_csv'}),'SortCut_初剪清單.csv')}const d=e.target.closest('[data-del]');if(d){e.stopPropagation();if(!confirm('刪除這部的原檔？（丟到資源回收筒；初剪檔留著）'))return;const j=await api('/api/op',{kind:'delete_original',ids:[+d.dataset.del]});toast(j.message||'');return}
    const x=e.target.closest('[data-cvx]');if(x){const j=await api('/api/op',{kind:'conv_cancel',ids:[+x.dataset.cvx]});toast(j.message||'');return}
    if(e.target.closest('[data-cvp]')){ctl(S.state.cv_paused?'resume_cv':'pause_cv');return}
    if(e.target.closest('[data-cvall]')){if(confirm('取消全部排隊中的轉檔？'))ctl('conv_cancel_all');return}
    const it=e.target.closest('.edjI[data-fid]');if(!it)return;const w=$('#sysPop');if(w&&w._close)await w._close();openFile(+it.dataset.fid)}}
const LVC={S:'#ffc94d',A:'#45d483',E:'#4dc9ff',F:'#ff4d6d','':'#5b6676'};
async function lvLoad(body){if(body._busy)return;if(body._t&&Date.now()-body._t<15000)return;body._busy=1;let d;try{d=await api('/api/grades',undefined,{quiet:true})}catch(e){body._busy=0;return}body._busy=0;body._t=Date.now();if(!body.isConnected||!d.ok||$('#sysPop').dataset.t!=='lv')return;
  const T=d.tot||1,P=b=>Math.round(b*1000/T)/10;const K=['S','A','E','F',''];const done=(d.tot||0)-(d.g[''].b||0);
  body.innerHTML=`<div class="row" style="justify-content:space-around;margin-bottom:6px"><div style="text-align:center"><div class="mu">待整理</div><b style="font-size:20px">${fmtB(d.tot)}</b><div class="mu">${d.n.toLocaleString()} 部</div></div>
   <div style="text-align:center"><div class="mu">已分級</div><b style="font-size:20px">${P(done)}%</b></div><div style="text-align:center"><div class="mu">未分級</div><b style="font-size:20px">${P(d.g[''].b)}%</b><div class="mu">${d.g[''].n.toLocaleString()} 部</div></div></div>
   <div class="lvsBar">${K.map(k=>P(d.g[k].b)?`<i style="width:${P(d.g[k].b)}%;background:${LVC[k]}"></i>`:'').join('')}</div>
   ${K.map(k=>`<button class="lvsC" data-g="${k}" style="--c:${LVC[k]}"><b>${k||'—'}</b><span>${GN[k]}</span><em>${P(d.g[k].b)}%</em><small>${d.g[k].n.toLocaleString()} 部 · ${fmtB(d.g[k].b)}</small></button>`).join('')}
   ${(d.arch||[]).length?`<div class="edjH">📦 已歸檔</div>`+d.arch.map(a=>`<div class="edjI"><div class="edjT"><b>${esc(a.name)}</b><span>${a.n.toLocaleString()} 部 · ${fmtB(a.b)}</span></div></div>`).join(''):''}
   <div class="mu" style="margin-top:6px">點一格＝檔案總管只看那個分級（％ 是占容量的比例）</div>`;
  body.onclick=async e=>{const b=e.target.closest('.lvsC');if(!b)return;const g=b.dataset.g;S.flt=g?g:'nograde';saveView();await closeAll();if(location.hash==='#fx'||!location.hash)viewFx();else location.hash='fx'}}
async function ctl(a){const j=await api('/api/control',{a});if(j.message)toast(j.message);setTimeout(poll,400)}

// ---------------------------------------------------------------- 檔案總管
const FLT=[['all','全部'],['ready','✅ 可以審'],['thumbok','預覽圖好了'],['nograde','未分級'],['S','S'],['A','A'],['E','E'],['F','F'],['unseen','沒看過'],['fav','★收藏'],['cut','有初剪'],['tagany','有標籤'],['noted','有備註'],['nothumb','預覽圖還沒好'],['archived','已歸檔']];
const SORTS=[['name','檔名'],['size','大→小'],['size_asc','小→大'],['dur','長→短'],['dur_asc','短→長'],['mtime','最新'],['added','最近加入'],['grade','分級'],['viewed','看過的在前'],['still','😴 靜止多→少'],['up_t','📤 最近上傳']];
const COLS=['auto','1','2','3','4','5','6'];
function colsN(){const W=Math.min(window.innerWidth,1400)-20;return S.cols==='auto'?(W<640?2:W<900?3:W<1200?4:5):+S.cols}
function needPeople(){if(S.people)return Promise.resolve(S.people);return api('/api/people',undefined,{quiet:true}).then(j=>{S.people=(j.people||[]).filter(p=>p.name);return S.people}).catch(()=>[])}
function viewFx(){
  const PCW=isPC();
  V().innerHTML=(PCW?'<div class="fxw"><aside id="ftree"></aside><div id="fxm">':'')+`<div class="tools"><button class="pill" id="fbtn" style="max-width:34vw;overflow:hidden;text-overflow:ellipsis;height:40px">📁 <span id="fname"></span></button><input class="search" id="q" placeholder="${labOn('smart_search')?'🔍 檔名 或 >10m g:S 沒上傳 -字':'🔍 搜尋檔名'}" value="${esc(S.q)}" enterkeyhint="search"><span id="pinr" class="pinin"></span><button class="pill" id="findb" style="height:40px">⚙ 篩選</button><button class="pill" id="smode" style="height:40px">☑ 多選</button></div><div id="goalb"></div><div id="upgb"></div><div id="sprb"></div><div class="chips" id="chips"></div><div class="chips" id="durc"></div><div class="chips" id="resc"></div><div class="hidn" id="hidn"></div><div class="grid" id="grid"></div><div id="more"></div>`+(PCW?'</div></div>':'');
  if(PCW)pickFolder($('#ftree'));
  $('#fname').textContent=S.folder?S.folder.split(/[\\/]/).filter(Boolean).pop():'全部影片';
  $('#fbtn').onclick=pickFolder;$('#findb').onclick=findPanel;$('#smode').onclick=()=>setSel(!S.selMode);
  try{pinRow()}catch(e){}
  let qt;$('#q').oninput=e=>{clearTimeout(qt);qt=setTimeout(()=>{S.q=e.target.value.trim();saveView();loadList(true)},400)};
  {const q=$('#q');q.insertAdjacentHTML('afterend',`<button class="pill" id="qrnd" title="隨便抽一部還沒分級的" style="${labOn('random_pick')?'':'display:none'}">🎲</button>`);   // V0.3.84 🎲
   $('#qrnd').onclick=async()=>{const j=await api(U('/api/new',{a:'random',folder:S.folder||''}));if(!j.ok)return;if(!(j.ids||[]).length)return toast('🎲 這裡沒有還沒分級的了 🎉');toast('🎲 隨便抽了一部',1200);openFile(j.ids[0])}}
  {const q=$('#q');q.insertAdjacentHTML('afterend',`<button class="pill" id="qsyn" title="搜尋語法" style="${labOn('smart_search')?'':'display:none'}">🔎＋</button>`);   // V0.3.82 點一下加條件
    const TK=[['g:S','只要 S'],['g:SA','S 和 A'],['g:none','還沒分級'],['沒上傳','還沒上傳'],['已上傳','已經上傳'],['★','收藏'],['沒看過','沒看過'],['>10m','長度超過 10 分'],['<1m','短於 1 分'],['>2gb','大於 2 GB'],['4k','4K'],['1080p','1080p'],['hevc','HEVC 編碼'],['note:','備註有…（後面打字）'],['-','檔名不要有…（後面打字）']];
    $('#qsyn').onclick=()=>menu('🔎 加一個搜尋條件',TK.map(([t,n])=>[`${t}　${n}`,()=>{const v=q.value.trim();q.value=(v?v+' ':'')+t;if(t.endsWith(':')||t==='-'){q.focus();return}S.q=q.value.trim();saveView();loadList(true)}]).concat([['✕ 清掉搜尋',()=>{q.value='';S.q='';saveView();loadList(true)}]]))}
  if(S.state&&S.state.lab&&S.state.lab.search_hist){const q=$('#q');q.setAttribute('list','qhist');q.insertAdjacentHTML('afterend','<datalist id="qhist"></datalist>');   // V0.2.65 🔎 搜尋紀錄
    const fill=R=>{const d=$('#qhist');if(d)d.innerHTML=(R||[]).map(x=>`<option value="${esc(x)}">`).join('')};api(U('/api/new',{a:'shist'}),undefined,{quiet:true}).then(j=>fill(j.rows)).catch(()=>{});
    q.addEventListener('change',()=>{const v=q.value.trim();if(v.length>1)api('/api/new',{a:'shist_push',q:v},{quiet:true}).then(j=>fill(j.rows)).catch(()=>{})})}
  if($('#seg'))$('#seg').onclick=e=>{const b=e.target.closest('button');if(!b)return;S.cols=b.dataset.c;LS.set('cols',S.cols);applyCols()};
  if(S.flt.startsWith('person:'))needPeople().then(()=>$('#chips')&&S.lastChips&&chips(S.lastChips));
  applyCols();loadList(true);
  const io=new IntersectionObserver(es=>{if(es[0].isIntersecting&&!S.loading&&S.rows.length<S.total)loadList(false)},{rootMargin:'600px'});io.observe($('#more'));
  pinch($('#grid'),d=>{S.cols=String(Math.max(1,Math.min(20,colsN()+d)));LS.set('cols',S.cols);applyCols();toast('一列 '+S.cols+' 張',900)});   // V0.5.84 兩指縮放：1～20 張
  $('#grid').addEventListener('wheel',e=>{if(!e.ctrlKey)return;e.preventDefault();S.cols=String(Math.max(1,Math.min(20,colsN()+(e.deltaY>0?1:-1))));LS.set('cols',S.cols);applyCols()},{passive:false});   // 電腦：Ctrl＋滾輪
}
function applyCols(){const g=$('#grid');if(!g)return;const n=colsN();g.style.setProperty('--cols',n);g.classList.toggle('dense',n>=4);g.classList.toggle('tiny',n>=10);g.classList.toggle('one',n===1);$$('#seg button').forEach(b=>b.classList.toggle('on',b.dataset.c===String(S.cols)))}
window.addEventListener('resize',()=>{if(S.tab==='fx'&&S.cols==='auto')applyCols()});
async function findPanel(){
  await needPeople();const PS=S.people||[];
  const d=document.createElement('div');d.className='sheet';
  d.innerHTML=`<div><div class="row"><h3 class="grow" style="margin:0">⚙ 篩選與排序</h3><button class="pill" data-x>✕</button></div>
   <div class="fr"><b>排序</b><div class="seg" id="fs">${SORTS.map(x=>`<button data-v="${x[0]}"${x[0]===S.sort?' class="on"':''}>${x[1]}</button>`).join('')}</div></div>
   <div class="fr"><b>顯示</b><select id="ff" class="grow">${FLT.map(x=>`<option value="${x[0]}"${x[0]===S.flt?' selected':''}>${x[1]}</option>`).join('')}${labOn('bookmarks')?`<option value="bmk"${S.flt==='bmk'?' selected':''}>🔖 有書籤</option>`:''}${labOn('still_scan')?`<option value="still"${S.flt==='still'?' selected':''}>😴 大多是靜止的</option>`:''}${labOn('copy_to')?`<option value="uped"${S.flt==='uped'?' selected':''}>📤 已經複製到上傳</option><option value="notup"${S.flt==='notup'?' selected':''}>📤 S／A 還沒上傳</option>`:''}<option value="notpub"${S.flt==='notpub'?' selected':''}>✅ 複製了、還沒發佈</option><option value="pub"${S.flt==='pub'?' selected':''}>✅ 已發佈</option><option value="bad"${S.flt==='bad'?' selected':''}>⚠ 讀不了／可能壞掉</option><option value="novideo"${S.flt==='novideo'?' selected':''}>🔇 只有聲音</option>${Object.entries(TAGS).map(([k,v])=>`<option value="tag:${k}"${S.flt==='tag:'+k?' selected':''}>${v} 標籤</option>`).join('')}
     ${PS.map(p=>`<option value="person:${p.id}"${S.flt==='person:'+p.id?' selected':''}>👤 ${esc(p.name)}（${p.n_files}）</option>`).join('')}${(S.hidden||[]).map(h=>`<option value="ext:${h[0]}"${S.flt==='ext:'+h[0]?' selected':''}>🚫 ${h[0].slice(1)}（${h[1]} 部，沒列出來的）</option>`).join('')}</select></div>
   <div class="fr"><b>子資料夾</b><label class="tg"><input type="checkbox" id="fsub" ${S.sub?'checked':''}><i></i></label><span class="mu">包含底下所有資料夾</span></div>
   <div class="mu">🧪 開了「進階搜尋語法」搜尋框還可以打：&gt;1h　&lt;10m　&gt;2gb　4k　1080p　hevc　ext:avi</div>
   <div class="row" style="margin-top:12px"><button class="pill" id="freset">清除篩選</button><span class="grow"></span><button class="pill acc" id="fok">套用</button></div></div>`;
  document.body.appendChild(d);const close=layer(d);let sort=S.sort;
  $('#fs',d).onclick=e=>{const b=e.target.closest('button');if(!b)return;sort=b.dataset.v;$$('#fs button',d).forEach(x=>x.classList.toggle('on',x===b))};
  $('#fok',d).onclick=()=>{S.sort=sort;S.flt=$('#ff',d).value;S.sub=$('#fsub',d).checked;saveView();close().then(()=>loadList(true))};
  $('#freset',d).onclick=()=>{S.q='';S.sort='name';S.flt='all';S.sub=true;saveView();const q=$('#q');if(q)q.value='';close().then(()=>loadList(true))};
  d.addEventListener('click',e=>{if(e.target===d||e.target.closest('[data-x]'))close()})}
function fltName(k){if(k.startsWith('tag:'))return TAGS[k.slice(4)]+' 標籤';if(k.startsWith('person:'))return '👤 '+((S.people||[]).find(p=>'person:'+p.id===k)||{name:'人物'}).name;if(k.startsWith('ext:'))return '🚫 '+k.slice(5);if(k.startsWith('month:'))return '📅 '+k.slice(6);if(k==='bmk')return '🔖 有書籤';if(k==='still')return '😴 大多是靜止的';if(k==='uped')return '📤 已上傳';if(k==='notup')return '📤 S／A 還沒上傳';if(k==='bad')return '⚠ 讀不了／可能壞掉';if(k==='notpub')return '✅ 複製了、還沒發佈';if(k==='pub')return '✅ 已發佈';if(k==='novideo')return '🔇 只有聲音';return k}
async function purgeTrash(){const fd=S.folder||'';const r=await api(U('/api/lib',{a:'trash',folder:fd}));if(!r.ok)return toast(r.message||'讀不到');   // V0.6.35 也看 X:\DELETE（轉檔前的原檔）
  const fl='';const where=fd||'整個影片庫';
  if(!r.n&&!r.del_n&&!r.f_n)return alert('待刪、DELETE、F 級都是空的'+(r.skip?`（${r.skip} 個是初剪或正在用，保留）`:''));
  const go=async(w,n,b,what,f='')=>{if(!confirm(`永久刪除 ${what}：${n.toLocaleString()} 個檔（${fmtB(b)}）？\n\n・不經過資源回收筒，空間馬上回來，刪了救不回來\n・待刪、F 級：預覽圖、人臉資料、清單那一筆一起清掉；剪好的片段（初剪）100% 保留\n・DELETE 的：轉好的 MP4 留著，只刪轉檔前的原檔（轉完反而變大的原檔不刪）`))return;
    if(n>20&&!confirm(`再確認一次：永久刪除 ${n.toLocaleString()} 個檔、${fmtB(b)}？`))return;const x=await api('/api/lib',{a:'trash_purge',del:w,f,folder:fd});toast(x.message||'',8000);setTimeout(()=>loadList(true),3000)};
  const L=[];if(r.trash_n)L.push([`🗑 只清 VideoSIFT\\待刪：${r.trash_n.toLocaleString()} 個・${fmtB(r.trash_b)}`,()=>go('',r.trash_n,r.trash_b,'VideoSIFT\\待刪')]);
  if(r.del_n)L.push([`🔁 只清 DELETE（轉檔前的原檔）：${r.del_n.toLocaleString()} 個・${fmtB(r.del_b)}`,()=>go('only',r.del_n,r.del_b,'X:\\DELETE 裡轉檔前的原檔')]);
  if(r.trash_n&&r.del_n)L.push([`🔥 待刪＋DELETE：${(r.trash_n+r.del_n).toLocaleString()} 個・${fmtB(r.trash_b+r.del_b)}`,()=>go('with',r.trash_n+r.del_n,r.trash_b+r.del_b,'待刪＋DELETE')]);
  if(r.f_n)L.push([`🅵 F 級直接永久刪除（${where}）：${r.f_n.toLocaleString()} 部・${fmtB(r.f_b)}`,()=>go('',r.f_n,r.f_b,`F 級（${where}，不用先移到待刪）`,'only')]);   // V0.6.36
  if(r.f_n&&(r.trash_n||r.del_n)){const n=r.trash_n+r.del_n+r.f_n,b=r.trash_b+r.del_b+r.f_b;L.push([`🔥 全部一起（待刪＋DELETE＋F 級）：${n.toLocaleString()} 個・${fmtB(b)}`,()=>go('with',n,b,'待刪＋DELETE＋F 級','with')])}
  if(fl)toast(fl.trim(),9000);menu('🔥 清空待刪'+(r.del_skip?`（DELETE 有 ${r.del_skip} 個轉完變大的原檔保留）`:''),L)}
const DURS=[['','全部時長'],['s','< 1 分'],['m','1–10 分'],['l','10–60 分'],['x','> 1 小時'],['z','沒時長']];
function durChips(){const el=$('#durc');if(!el)return;const on=S.state&&S.state.lab&&S.state.lab.dur_chips;if(!on){el.innerHTML='';el.style.display='none';return}el.style.display='';
  el.innerHTML=DURS.map(([k,n])=>`<button class="pill ${(S.dur||'')===k?'on':''}" data-d="${k}">⏱ ${n}</button>`).join('');
  $$('#durc .pill').forEach(b=>b.onclick=()=>{S.dur=b.dataset.d;saveView();loadList(true)})}
// V0.2.39 ⌨ 鍵盤操作（電腦瀏覽器開網頁版時；實驗工作區「⌨ 快捷鍵一覽」打開才有）
const WKEYS=[['?','這個快捷鍵一覽'],['H','🙈 隱私模糊 開／關（要打開 🙈 隱私模糊）'],['/','跳到搜尋框'],['Esc','關掉最上層的視窗'],['看檔案時 1／2／3／4','分級 S／A／E／F'],['看檔案時 0','取消分級'],['看檔案時 G','🤖 照分級建議分（要打開 🤖 分級建議）'],['看檔案時 ←／→','上一部／下一部'],['Ctrl+Shift+U','📋 打開上傳看板'],['看檔案時 U','📤 標成／取消「已上傳」（要打開 📤 複製到上傳資料夾）'],['看檔案時 P','✅ 標成／取消「已發佈」'],['看影片時 空白鍵','播放／暫停'],['看影片時 ←／→','±5 秒（Shift＝±1 秒）'],['看影片時 ↑／↓','音量'],['看影片時 B','🔖 加時間書籤（要打開 🔖 時間書籤）']];
function keysOv(){const old=$('#kov');if(old){old.remove();return}const d=document.createElement('div');d.id='kov';d.className='ov';d.style.cssText='z-index:9999;display:flex;align-items:center;justify-content:center';
  d.innerHTML=`<div class="si" style="max-width:520px;width:92%;background:var(--card,#222);border-radius:12px;padding:14px"><b>⌨ 快捷鍵一覽</b><table style="margin-top:8px;width:100%">${WKEYS.map(([k,n])=>`<tr><td style="padding:3px 12px 3px 0;white-space:nowrap"><code>${esc(k)}</code></td><td>${esc(n)}</td></tr>`).join('')}</table><div class="mu" style="margin-top:8px">再按一次 ? 或 Esc 關掉</div></div>`;
  d.onclick=()=>d.remove();document.body.appendChild(d)}
document.addEventListener('keydown',e=>{try{if(!(S.state&&S.state.lab&&S.state.lab.keys_help))return;if(e.ctrlKey||e.metaKey||e.altKey)return;
  const t=e.target,typing=t&&(t.tagName==='INPUT'||t.tagName==='TEXTAREA'||t.tagName==='SELECT'||t.isContentEditable);if(typing){if(e.key==='Escape')t.blur();return}
  const vid=$('#vov video');
  if(e.key==='?'){e.preventDefault();keysOv();return}
  if((e.key==='h'||e.key==='H')&&S.state.lab.privacy){e.preventDefault();pvSet(!document.body.classList.contains('pv'));return}
  if(e.key==='Escape'){const k=$('#kov');if(k){k.remove();return}if(BK.length){e.preventDefault();history.back()}return}
  if(vid){if(e.key===' '){e.preventDefault();vid.paused?vid.play():vid.pause();return}
    if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();vid.currentTime=Math.max(0,vid.currentTime+(e.key==='ArrowLeft'?-1:1)*(e.shiftKey?1:5));return}
    if((e.key==='b'||e.key==='B')&&$('#vov [data-bma]')){e.preventDefault();$('#vov [data-bma]').click();return}
    if(e.key==='ArrowUp'||e.key==='ArrowDown'){e.preventDefault();vid.volume=Math.min(1,Math.max(0,vid.volume+(e.key==='ArrowUp'?.1:-.1)));return}}
  if(F.f&&!vid){const G={'1':'S','2':'A','3':'E','4':'F','0':''};if(e.key in G){e.preventDefault();setGrade(G[e.key]);return}if((e.key==='g'||e.key==='G')&&$('#gguess')){e.preventDefault();$('#gguess').click();return}if(e.key==='r'&&(e.ctrlKey||e.metaKey)&&labOn('random_pick')&&$('#qrnd')){e.preventDefault();$('#qrnd').click();return}if((e.key==='p'||e.key==='P')&&labOn('copy_to')){e.preventDefault();const on=F.f.pub_t>0?0:1;api('/api/new',{a:'pub_mark',ids:[F.f.id],on}).then(j=>{F.f.pub_t=on?Date.now()/1000:0;toast(j.message||'')});return}if((e.key==='u'||e.key==='U')&&labOn('copy_to')){e.preventDefault();const on=F.f.up_t>0?0:1;api('/api/new',{a:'up_mark',ids:[F.f.id],on}).then(j=>{F.f.up_t=on?Date.now()/1000:0;toast(j.message||'')});return}
    if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();stepFile(e.key==='ArrowLeft'?-1:1);return}}
  if((e.key==='U'||e.key==='u')&&e.ctrlKey&&e.shiftKey&&labOn('copy_to')){e.preventDefault();location.hash='tool/upb';return}   // V0.4.41 📋
  if(e.key==='/'){const q=$('#q');if(q){e.preventDefault();q.focus();q.select()}}}catch(err){}});
async function viewsPick(){let j={};try{j=await api(U('/api/new',{a:'views'}))}catch(e){return}const V=j.views||[];   // V0.2.40 ⭐ 常用篩選
  const desc=v=>[(v.folder||'').split(/[\\/]/).filter(Boolean).pop()||'全部',v.flt&&v.flt!=='all'?((FLT.find(x=>x[0]===v.flt)||[0,fltName(v.flt)])[1]):'',v.q?'「'+v.q+'」':'',v.dur?'⏱'+((DURS.find(x=>x[0]===v.dur)||['',''])[1]):''].filter(Boolean).join('・');
  const d=document.createElement('div');d.className='sheet';
  d.innerHTML=`<div><div class="row"><h3 class="grow" style="margin:0">⭐ 常用篩選</h3><button class="pill" data-x>✕</button></div><div class="mu" style="margin:6px 0">電腦和手機共用；按一下就回到那個資料夾＋篩選</div>
   ${V.map(v=>`<div class="row"><button class="mi grow" data-v="${esc(v.name)}" style="text-align:left">⭐ ${esc(v.name)}<br><small class="mu">${esc(desc(v))}</small></button><button class="pill er" data-del="${esc(v.name)}">🗑</button></div>`).join('')||'<div class="mu">還沒存過</div>'}
   <button class="mi" data-new style="text-align:left">＋ 把目前的篩選存起來…</button></div>`;
  document.body.appendChild(d);const close=layer(d);$('[data-x]',d).onclick=()=>close();
  d.onclick=async e=>{const b=e.target.closest('[data-v],[data-del],[data-new]');if(!b)return;
    if(b.dataset.new!==undefined){const n=prompt('名字（例如「F 槽 未分級 長片」）',((S.folder||'').split(/[\\/]/).filter(Boolean).pop()||'全部')+(S.q?' '+S.q:''));if(!n)return;
      const r=await api('/api/new',{a:'view_save',name:n,view:{folder:S.folder||'',flt:S.flt||'all',q:S.q||'',sort:S.sort||'name',sub:!!S.sub,dur:S.dur||'',res:S.res||''}});toast(r.ok?'⭐ 已存（電腦也看得到）':(r.message||'沒存到'));close();return}
    if(b.dataset.del!==undefined){if(!confirm('刪除「'+b.dataset.del+'」？'))return;await api('/api/new',{a:'view_del',name:b.dataset.del});close();viewsPick();return}
    const v=V.find(x=>x.name===b.dataset.v);if(!v)return;S.folder=v.folder||'';S.flt=v.flt||'all';S.q=v.q||'';S.sort=v.sort||'name';S.sub=v.sub!==false;S.dur=v.dur||'';S.res=v.res||'';saveView();
    const q=$('#q');if(q)q.value=S.q;await close();if(location.hash==='#fx'||!location.hash)loadList(true);else location.hash='fx';toast('⭐ '+v.name)}}
function sprBar(){const el=$('#sprb');if(!el)return;const V=S.state&&S.state.sprint;if(!V){el.innerHTML='';return}   // V0.3.72 ⏱ 衝刺
  const left=Math.max(0,V.left-Math.floor((Date.now()-(S._sprAt||Date.now()))/1000));const on=V.on&&left>0;
  el.innerHTML=`<div style="display:flex;align-items:center;gap:8px;margin:2px 0 4px;cursor:pointer" onclick="location.hash='tool/spr'"><small style="color:${on?'#ffc94d':'#45d483'}">${on?'⏱ 衝刺 <b>'+Math.floor(left/60)+':'+String(left%60).padStart(2,'0')+'</b>・已分 <b>'+V.n+'</b> 部':'🏁 衝刺結束：<b>'+V.n+'</b> 部・每分 '+V.rate+(V.new_best?' 🏆 新紀錄':'')}</small></div>`;
  if(on&&!S._sprIv)S._sprIv=setInterval(()=>{if(!(S.state&&S.state.sprint&&S.state.sprint.on)){clearInterval(S._sprIv);S._sprIv=0}sprBar()},1000)}
function upGoalBar(){const el=$('#upgb');if(!el)return;const G=S.state&&S.state.up_goal;if(!G){el.innerHTML='';return}   // V0.3.63 📤 每天上傳目標
  const p=Math.min(100,G.n/G.goal*100);el.innerHTML=`<div style="display:flex;align-items:center;gap:8px;margin:2px 0 4px"><small>${G.done?'🎉':(G.by==='pub'?'✅':'📤')} 今天${G.by==='pub'?'發佈':'上傳'} <b>${G.n}</b>／${G.goal}</small><div style="flex:1;height:6px;border-radius:3px;background:rgba(127,127,127,.25);overflow:hidden"><i style="display:block;height:100%;width:${p.toFixed(1)}%;background:${G.done?'#45d483':'#4dd68a'}"></i></div></div>`}
function goalBar(){const el=$('#goalb');const G=S.state&&S.state.goal;if(!el)return;if(!G){el.innerHTML='';return}   // V0.2.44 🎯
  const p=Math.min(100,G.n/G.goal*100);el.innerHTML=`<div style="display:flex;align-items:center;gap:8px;margin:4px 0;cursor:pointer"><small>${G.done?'🎉':'🎯'} 今天 <b>${G.n.toLocaleString()}</b>／${G.goal.toLocaleString()}${(G.streak||0)>=2?' 🔥'+G.streak+' 天':''}</small><div style="flex:1;height:8px;border-radius:4px;background:rgba(127,127,127,.25);overflow:hidden"><i style="display:block;height:100%;width:${p.toFixed(1)}%;background:${G.done?'#45d483':'#4dc9ff'}"></i></div></div>`;
  el.onclick=async()=>{const n=prompt('🎯 一天要分級幾部？',G.goal);if(!n||!(+n>0))return;const r=await api('/api/new',{a:'goal',n:+n});if(r.ok){S.state.goal=r.goal;goalBar();toast('🎯 目標改成每天 '+r.n+' 部')}}}
async function recentPick(){let j={};try{j=await api(U('/api/new',{a:'recent'}))}catch(e){return}const R=j.rows||[];   // V0.2.56 🕘
  const d=document.createElement('div');d.className='sheet';const nm=p=>p.split(/[\\/]/).filter(Boolean).pop()||p;
  d.innerHTML=`<div><div class="row"><h3 class="grow" style="margin:0">🕘 最近開過的資料夾</h3><button class="pill" data-x>✕</button></div>${R.map(p=>`<button class="mi" data-f="${esc(p)}" style="text-align:left">📁 ${esc(nm(p))}<br><small class="mu">${esc(p)}</small></button>`).join('')||'<div class="mu">還沒有</div>'}</div>`;
  document.body.appendChild(d);const close=layer(d);$('[data-x]',d).onclick=()=>close();
  d.onclick=async e=>{const b=e.target.closest('[data-f]');if(!b)return;S.folder=b.dataset.f;saveView();await close();if(location.hash==='#fx'||!location.hash)loadList(true);else location.hash='fx'}}
function ntfQuiet(){if(!LS.get('ntfQ',false))return false;const h=new Date().getHours();return h>=23||h<7}   // V0.7.08 🌙 勿擾：23:00～7:00 不跳系統通知（打開 App 還是看得到）
function notifyDiff(a,b){try{if(a&&b&&a.xfer&&b.xfer&&b.xfer.seq>a.xfer.seq&&b.xfer.msg){toast(b.xfer.msg,10000);if(document.hidden&&window.Notification&&Notification.permission==='granted'&&!ntfQuiet())new Notification('SortCut',{body:b.xfer.msg})}}catch(e){}   // V0.6.89 🚛 穩定搬檔做完／失敗
  if(!a||!b||!(b.lab&&b.lab.phone_notify))return;const M=[];   // V0.2.72 🔔 狀態變化提醒
  if(b.auto_scan&&a.auto_scan&&b.auto_scan.last_t&&b.auto_scan.last_t!==a.auto_scan.last_t&&b.auto_scan.last_new>0)M.push(`👀 多了 ${b.auto_scan.last_new} 部新影片`);
  if(a.copy&&b.copy&&(a.copy.run||a.copy.q)&&!b.copy.run&&!b.copy.q)M.push(`📤 複製完成：${b.copy.done} 部`+(b.copy.fail?`、失敗 ${b.copy.fail}`:''));
  if(b.auto_rule&&(!a.auto_rule||a.auto_rule.t!==b.auto_rule.t))M.push(`⚡ 自動規則分了 ${b.auto_rule.n} 部`);   // V0.3.31
  try{const h=new Date().getHours(),day=new Date().toDateString();if(b.goal&&!b.goal.done&&h>=(+b.nag_h||21)&&(+b.nag_h||21)<24&&LS.get('goalNag','')!==day){LS.set('goalNag',day);M.push(`🎯 今天還差 ${b.goal.goal-b.goal.n} 部就達成${(b.goal.streak||0)>=1?'（連續 '+b.goal.streak+' 天的紀錄別斷了 🔥）':''}`)}}catch(e){}   // V0.3.45 晚上 9 點提醒一次
  try{if(b.lab&&b.lab.done_notify){if((b.busy||[]).length){if(!S._bz0)S._bz0=Date.now();S._bzL=Date.now()}else if(S._bz0&&Date.now()-S._bzL>20000){const d=S._bzL-S._bz0;S._bz0=0;if(d>=300000)M.push('🔔 電腦背景全部做完了')}}}catch(e){}   // V0.4.04
  try{const h=new Date().getHours(),day=new Date().toDateString();if((b.unpub||0)>0&&h>=22&&LS.get('pubNag','')!==day){LS.set('pubNag',day);M.push(`⬜ 還有 ${b.unpub} 部複製了還沒發佈`)}}catch(e){}   // V0.4.37 晚上 10 點提醒一次
  if(a.goal&&b.goal&&!a.goal.done&&b.goal.done)M.push(`🎉 今天的目標 ${b.goal.goal} 部達成！`);
  if(a.sprint&&a.sprint.on&&b.sprint&&!b.sprint.on)M.push(`🏁 衝刺結束：分了 ${b.sprint.n} 部${b.sprint.new_best?'（🏆 新紀錄）':''}`);if(a.up_goal&&b.up_goal&&!a.up_goal.done&&b.up_goal.done)M.push(`🎉 今天上傳 ${b.up_goal.goal} 部的目標達成！`);   // V0.3.73
  const dw=x=>(x||[]).map(d=>d.d).join(',');if(b.disk_warn&&b.disk_warn.length&&dw(b.disk_warn)!==dw(a.disk_warn))M.push('⚠ 硬碟空間不足：'+b.disk_warn.map(d=>d.d).join('、'));
  if((b.jobs&&a.jobs)&&(a.jobs.cut_active||0)>0&&!(b.jobs.cut_active||0))M.push('✂ 剪輯都好了');
  if(M.length)toast(M.join('　'),6000);for(const m of M){try{if(document.hidden&&window.Notification&&Notification.permission==='granted'&&!ntfQuiet())new Notification('SortCut',{body:m})}catch(e){}}}
function pvSet(on){on=!!on&&!!(S.state&&S.state.lab&&S.state.lab.privacy);document.body.classList.toggle('pv',on);LS.set('pv',on);const b=$('#pvp');if(b)b.classList.toggle('acc',on);toast(on?'🙈 模糊中（按住預覽圖可以暫時看）':'👁 取消模糊',1500)}   // V0.2.55
const RESS=[['','全部畫質'],['sd','< 720p'],['hd','720p'],['fhd','1080p'],['4k','4K']];   // V0.2.78 📺
function resChips(){const el=$('#resc');if(!el)return;el.innerHTML='';el.style.display='none';if(!labOn('res_chips'))return;   // V0.2.94 跟時長放同一排（省一排）
  const host=labOn('dur_chips')&&$('#durc')&&$('#durc').style.display!=='none'?$('#durc'):el;if(host===el)el.style.display='';
  host.insertAdjacentHTML('beforeend',(host===el?'':'<span style="flex:none;width:1px;align-self:stretch;background:var(--line);margin:0 4px"></span>')+RESS.map(([k,n])=>`<button class="pill ${(S.res||'')===k?'on':''}" data-r="${k}">📺 ${n}</button>`).join(''));
  $$('[data-r]',host).forEach(b=>b.onclick=()=>{S.res=b.dataset.r;loadList(true)})}
function chips(c){S.lastChips=c;try{if(LS.get('pv',false)&&S.state&&S.state.lab&&S.state.lab.privacy)document.body.classList.add('pv');else if(!(S.state&&S.state.lab&&S.state.lab.privacy))document.body.classList.remove('pv')}catch(e){}try{durChips();resChips();goalBar()}catch(e){}
  const L=FLT.slice();if(!FLT.some(x=>x[0]===S.flt))L.unshift([S.flt,fltName(S.flt)]);
  $('#chips').innerHTML=L.map(([k,n])=>{let x='';if(c){if(k==='all')x=c.all;else if(k==='nograde')x=c.nograde;else if(c[k]!==undefined)x=c[k]}
    const bb=c&&c.bytes?c.bytes[k==='all'?'all':k]:null;const gb=bb==null?'':bb<=0?'0GB':(bb>=1e12?(bb/1e12).toFixed(1)+'TB':bb>=1e8?(bb/1e9).toFixed(1)+'GB':Math.max(1,Math.round(bb/1e6))+'MB');
    return `<button class="pill ${S.flt===k?'on':''}" data-k="${esc(k)}"${gb?' style="line-height:1.15;padding-top:4px;padding-bottom:4px"':''}>${esc(n)}${x!==''&&x!=null?' '+x:''}${gb?`<br><small style="opacity:.8;font-weight:600">${gb}</small>`:''}</button>`}).join('');
  $$('#chips .pill').forEach(b=>b.onclick=()=>{S.flt=b.dataset.k;saveView();loadList(true)});
  if(labOn('playlist')){$('#chips').insertAdjacentHTML('afterbegin',`<button class="pill" id="plp">▶</button>`);$('#plp').onclick=()=>playList((S.rows||[]).slice(),0)}
  if(S.state&&S.state.lab&&S.state.lab.recent_dirs){$('#chips').insertAdjacentHTML('afterbegin',`<button class="pill" id="rcp">🕘</button>`);$('#rcp').onclick=recentPick}
  if(S.state&&S.state.lab&&S.state.lab.privacy){$('#chips').insertAdjacentHTML('afterbegin',`<button class="pill${document.body.classList.contains('pv')?' acc':''}" id="pvp">🙈</button>`);$('#pvp').onclick=()=>pvSet(!document.body.classList.contains('pv'))}
  if(S.state&&S.state.lab&&S.state.lab.views){$('#chips').insertAdjacentHTML('afterbegin',`<button class="pill acc" id="vwp">⭐</button>`);$('#vwp').onclick=viewsPick}
  if(S.flt==='F'){$('#chips').insertAdjacentHTML('beforeend',`<button class="pill" id="tpurge" style="background:#c62845;border-color:#c62845;color:#fff">🔥 清空待刪</button>`);$('#tpurge').onclick=purgeTrash}
  const on=$('#chips .pill.on'),row=$('#chips');if(on&&row)row.scrollLeft=(on.offsetLeft-row.offsetLeft+on.offsetWidth<=row.clientWidth-8)?0:Math.max(0,on.offsetLeft-row.offsetLeft-row.clientWidth/2+on.offsetWidth/2);   /* V0.2.77 前面幾顆看得到就不捲 */   /* 只捲標籤列本身（scrollIntoView 會把整頁捲回最上面） */
}
/* 往下捲很快時：還在讀的那一批不會被打斷、也不會清掉重來 → 不會跳回最上面 */
async function loadList(reset){
  if(!$('#grid'))return;
  if(reset){S.gen++;S.rows=[];S.total=0;S.loading=false;$('#grid').innerHTML='';window.scrollTo(0,0)}
  if(S.loading)return;S.loading=true;const gen=S.gen;$('#more').textContent='讀取中…';
  let j;try{j=await api(U('/api/list',{folder:S.folder,flt:S.flt,q:S.q,dur:S.dur||'',res:S.res||'',sort:S.sort,sub:S.sub?1:0,off:S.rows.length,lim:90}))}catch(e){j=null}
  if(gen!==S.gen)return;S.loading=false;
  if(!j||!j.ok||!$('#grid')){const m=$('#more');if(m)m.innerHTML='讀取失敗　<button class="pill" onclick="loadList(false)">再試一次</button>';return}
  S.total=j.total;if(j.off===0){chips(j.chips);S.hidden=j.hidden||[];
    $('#hidn').innerHTML=S.hidden.length?`🚫 沒列出來：${S.hidden.slice(0,6).map(h=>esc(h[0].slice(1))+' '+h[1]).join('、')}　<a href="#set" onclick="S.scat='ext'">設定可以改</a>`:''}
  const have=new Set(S.rows.map(r=>r.id));const g=$('#grid');let h='';j.rows.forEach(r=>{if(have.has(r.id))return;S.rows.push(r);h+=cardHTML(r)});g.insertAdjacentHTML('beforeend',h);
  bindCards();$('#more').textContent=S.rows.length?(S.rows.length<S.total?'往下捲載入更多（'+S.rows.length+'／'+S.total+'）':'共 '+S.total+' 部'):'這裡沒有影片'+(S.flt!=='all'||S.q?'（篩選中）':'');
  /* 一次捲很遠、底部還在畫面裡 → 接著讀下一批 */
  const m=$('#more');if(m&&S.rows.length<S.total&&m.getBoundingClientRect().top<window.innerHeight+600)setTimeout(()=>loadList(false),30);
}
function cardHTML(r){
  const g=r.grade||'';const img=r.th_state===2?`style="background-image:url('${U('/api/card',{id:r.id})}')"`:'';
  return `<div class="c ${g?'b'+g:''} ${S.sel.has(r.id)?'sel':''}" data-id="${r.id}"><div class="th" ${img}>${r.th_state===2?'':'預覽圖還沒好'}${r.dur?`<span class="du">${fmtT(r.dur)}</span>`:''}</div>
   ${g?`<div class="gb g${g}">${g}</div>`:''}${(r.cut_n||r.cut_pend)?`<div class="cutb${r.cut_pend?' run':''}${g?'':' nog'}">${r.cut_pend?'-':'√'}剪輯${(r.cut_n||0)+(r.cut_pend||0)}</div>`:''}<div class="fl">${r.fav?'★':''}${r.viewed?'✔':''}${(r.up_t>0&&S.state&&S.state.lab&&S.state.lab.copy_to)?(r.pub_t>0?'✅':'📤'):''}${TAGS[r.tag]||''}</div><i class="ck"></i>
   <div class="nm">${esc(r.name)}</div><div class="mch"><span class="ch xs">${fmtB(r.size)}</span>${r.h?`<span class="ch xd">${r.h}p</span>`:''}${(r.still||0)>=0.3&&labOn('still_scan')?`<span class="ch" title="靜止／黑畫面佔的比例">😴${Math.round(r.still*100)}%</span>`:''}${(r.people||[]).map(p=>`<span class="ch xp">👤${esc(p)}</span>`).join('')}</div></div>`}
function bindCards(){$$('#grid .c').forEach(c=>{if(c._b)return;c._b=1;let lp=null,fired=false;
  c.addEventListener('pointerdown',e=>{if(e.pointerType==='mouse')return;fired=false;const x0=e.clientX,y0=e.clientY;clearTimeout(lp);
    lp=setTimeout(()=>{lp=null;fired=true;vib();if(!S.selMode)setSel(true);const id=+c.dataset.id;S.sel.add(id);c.classList.add('sel');selBar()},550);
    const mv=ev=>{if(Math.abs(ev.clientX-x0)+Math.abs(ev.clientY-y0)>12){clearTimeout(lp);lp=null}};c.addEventListener('pointermove',mv,{passive:true});
    const up=()=>{clearTimeout(lp);c.removeEventListener('pointermove',mv)};c.addEventListener('pointerup',up,{once:true});c.addEventListener('pointercancel',up,{once:true})});
  c.onclick=()=>{if(fired){fired=false;return}const id=+c.dataset.id;if(S.selMode){S.sel.has(id)?S.sel.delete(id):S.sel.add(id);c.classList.toggle('sel');selBar()}else openFile(id)};
  c.oncontextmenu=e=>{e.preventDefault()}})}
let SELCLOSE=null;
function setSel(on){if(on===S.selMode)return;
  if(on){S.selMode=true;const close=fromBack=>{if(!S.selMode)return Promise.resolve();S.selMode=false;SELCLOSE=null;S.sel.clear();$$('#grid .c.sel').forEach(c=>c.classList.remove('sel'));$('#grid')&&$('#grid').classList.remove('selmode');paintSm();selBar();return fromBack===true?Promise.resolve():bkDone(close)};SELCLOSE=close;bkPush(close)}
  else if(SELCLOSE)SELCLOSE();
  $('#grid')&&$('#grid').classList.toggle('selmode',S.selMode);paintSm();selBar()}
function paintSm(){const b=$('#smode');if(b){b.textContent=S.selMode?'✖ 結束多選':'☑ 多選';b.classList.toggle('on',S.selMode)}}
function selBar(){let b=$('#selbar');if(!S.selMode){b&&b.remove();return}
  if(!b){b=document.createElement('div');b.id='selbar';b.className='vgAct';document.body.appendChild(b)}
  const n=S.sel.size;b.innerHTML=`<span class="mu" style="flex:none">已選 <b>${n}</b> 部</span>${['S','A','E','F'].map(g=>`<button class="pill" style="border-color:var(--${g});color:var(--${g})" onclick="batch({grade:'${g}'})">${g}</button>`).join('')}
  <button class="pill" onclick="batch({grade:''})">取消分級</button><button class="pill" onclick="batch({viewed:1})">✔看過</button><button class="pill" onclick="batch({fav:1})">★</button>
  <button class="pill" onclick="batchMenu()">更多…</button><button class="pill" onclick="selAll()">全選</button><button class="pill" onclick="selNone()">全不選</button>`}
function selAll(){S.rows.forEach(r=>S.sel.add(r.id));$$('#grid .c').forEach(c=>c.classList.add('sel'));selBar()}
function selNone(){S.sel.clear();$$('#grid .c').forEach(c=>c.classList.remove('sel'));selBar()}
async function batch(kw){const ids=[...S.sel];if(!ids.length)return toast('先點選影片');const j=await api('/api/flags',{ids,...kw});if(j.ok){S.undo=j.undo;toast(`${j.n} 部已改（右下「↩ 復原」可以改回）`);applyFlags(ids,kw);undoBtn()}}
function applyFlags(ids,kw){ids.forEach(id=>{const r=S.rows.find(x=>x.id===id);if(r)Object.assign(r,kw);const c=$(`#grid .c[data-id="${id}"]`);if(c&&r){const sel=c.classList.contains('sel');c.outerHTML=cardHTML(r);if(sel)$(`#grid .c[data-id="${id}"]`).classList.add('sel')}});bindCards()}
function undoBtn(){let u=$('#undo');if(!u){u=document.createElement('button');u.id='undo';u.className='pill wa';document.body.appendChild(u)}
  u.textContent='↩ 復原';u.onclick=async()=>{if(!S.undo)return;const L=S.undo;S.undo=null;u.remove();const j=await api('/api/undo_flags',{undo:L});if(j.ok){toast('已復原');L.forEach(x=>{const kw={...x};delete kw.id;applyFlags([x.id],kw);if(F.f&&F.f.id===x.id){Object.assign(F.f,kw);paintFile()}})}};
  clearTimeout(u._t);u._t=setTimeout(()=>u.remove(),15000)}
async function batchMenu(){const ids=[...S.sel];if(!ids.length)return toast('先點選影片');const f=await api(U('/api/file',{id:ids[0]}));const T=(f.file&&f.file.arch_targets)||[];
  menu(`${ids.length} 部`,[...T.map(t=>[`📦 歸檔到 ${t.name}`,()=>op(t.kind,ids,true)]),['🗑 移到待刪',()=>op('trash',ids,true)],['⭐ 收藏（複製到收藏）',()=>op('fav',ids)],...(S.state&&S.state.lab&&S.state.lab.copy_to?[['📤 複製到上傳資料夾',()=>copyTo(ids)],['📤 剪好的片段複製到上傳資料夾',()=>copyTo(ids,1)],[`📤 ${ids.length} 部標成已上傳`,async()=>{const r=await api('/api/new',{a:'up_mark',ids,on:1});toast(r.message||'');loadList(true)}],[`✅ ${ids.length} 部標成已發佈`,async()=>{const r=await api('/api/new',{a:'pub_mark',ids,on:1});toast(r.message||'');loadList(true)}]]:[]),...(labOn('caption')?[[`📋 複製 ${ids.length} 部的上傳文案`,async()=>{const T=[];for(const id of ids.slice(0,50)){const j=await api(U('/api/new',{a:'caption',id}),undefined,{quiet:true}).catch(()=>({}));if(j.text)T.push(j.text)}const t=T.join('\n\n');try{await navigator.clipboard.writeText(t);toast(`📋 已複製 ${T.length} 部的文案`)}catch(e){prompt('長按複製：',t)}}]]:[]),...(labOn('scenes')?[[`✂ 都剪掉 😴 靜止段落（${ids.length} 部）`,async()=>{if(!confirm(`${ids.length} 部：每部把靜止／黑畫面剪掉，有內容的合成一個新檔（原檔不動）？`))return;const r=await api('/api/new',{a:'cut_static',ids});toast(r.message||'',7000)}]]:[]),['🔁 加入轉檔',()=>op('conv',ids)],
   ['⚡ 先做預覽圖',()=>op('front',ids)],['🔁 重做預覽圖（精準）',()=>op('redo_precise',ids)],['❌ 刪除已剪輯的原檔（資源回收筒）',()=>op('delete_original',ids,true)],['• 標成沒看過',()=>batch({viewed:0})],
   ...Object.entries(TAGS).map(([k,v])=>[v+' 顏色標籤',()=>batch({tag:k})]),['拿掉顏色標籤',()=>batch({tag:''})]])}
async function op(kind,ids,confirmIt){if(confirmIt&&!confirm(`確定？（${ids.length} 部）`))return;const j=await api('/api/op',{kind,ids});if(j.message)toast(j.message);
  if(j.ok&&(['trash','delete_original'].includes(kind)||kind.startsWith('grade:')||kind.startsWith('cat:'))){const fo=$('#fov');if(fo&&fo._close)await fo._close();if(S.selMode)setSel(false);setTimeout(()=>S.tab==='fx'&&loadList(true),900)}}
function menu(title,items){const d=document.createElement('div');d.className='sheet';d.innerHTML=`<div><h3>${esc(title)}</h3>${items.map((x,i)=>`<button class="mi" data-i="${i}">${esc(x[0])}</button>`).join('')}<button class="mi" style="color:var(--sub)" data-x>取消</button></div>`;
  document.body.appendChild(d);const close=layer(d);
  d.onclick=e=>{const b=e.target.closest('.mi');if(e.target===d||(b&&b.dataset.x!==undefined)){close();return}if(b&&b.dataset.i!==undefined){const fn=items[+b.dataset.i][1];close().then(fn)}}}
async function pickFolder(el){
  if(el&&el.nodeType!==1)el=null;
  const j=S.folders||await api('/api/folders');S.folders=j;const roots=j.roots||[];
  const F_=(j.folders||[]).slice().sort((a,b)=>a.path.localeCompare(b.path));
  const agg={};F_.forEach(f=>{const r=roots.find(x=>f.path.toLowerCase().startsWith(x.toLowerCase().replace(/[\\/]+$/,'')))||'';let p=f.path;
    while(true){agg[p]=agg[p]||{n:0,gr:0,root:r};agg[p].n+=f.n;agg[p].gr+=f.gr;if(!r||p.length<=r.replace(/[\\/]+$/,'').length)break;const q=p.replace(/[\\/][^\\/]*$/,'');if(q===p||!q)break;p=q}});
  const keys=Object.keys(agg).sort((a,b)=>a.localeCompare(b));
  const d=el||document.createElement('div');if(!el)d.className='sheet';
  d.innerHTML=`<div><div class="row"><h3 class="grow" style="margin:0">📁 ${el?'資料夾':'選資料夾'}</h3>${el?'':'<button class="pill" data-x>✕</button>'}</div><div class="row" style="margin-top:8px;gap:6px"><button class="pill" data-la="add">＋ 加硬碟／資料夾</button><button class="pill" data-la="scan">🔄 全部重新掃描</button><button class="pill" data-la="set">⚙ 影片庫設定</button></div><input class="search" id="fq" placeholder="🔍 找資料夾" style="margin:8px 0"><div id="fl"></div><div class="mu" style="margin-top:6px">▸＝展開子資料夾（只看你要的那一個）；點名稱＝只看這個資料夾；⚙＝先做預覽圖、一鍵歸檔、排除、重新掃描…</div></div>`;
  const rootOf=k=>(agg[k]||{}).root.replace(/[\\/]+$/,'');const isRoot=k=>k.length<=rootOf(k).length;const par=k=>isRoot(k)?'':k.replace(/[\\/][^\\/]*$/,'');
  const kids={};keys.forEach(k=>{const p=par(k);if(p){(kids[p]=kids[p]||[]).push(k)}});
  const EXP=new Set(LS.get('fexp',[]));if(S.folder){let p=par(S.folder);while(p){EXP.add(p);p=par(p)}}
  const vis=k=>{let p=par(k);while(p){if(!EXP.has(p))return false;p=par(p)}return true};
  const row=(k,flat)=>{const a=agg[k],root=rootOf(k);const depth=isRoot(k)?0:k.slice(root.length).split(/[\\/]/).filter(Boolean).length;const nm=depth?k.split(/[\\/]/).filter(Boolean).pop():k;
    const pc=a.n?Math.round(a.gr*100/a.n):0;const off=(j.offline||[]).some(o=>k.toLowerCase().startsWith(o.toLowerCase().replace(/[\\/]+$/,'')));
    const tg=!flat&&kids[k]?`<button class="ftg pill" data-t="${esc(k)}" style="flex:none;width:44px;height:40px;padding:0;font-size:18px;font-weight:800;margin-right:4px${EXP.has(k)?';border-color:var(--vline);color:var(--vline)':''}">${EXP.has(k)?'▾':'▸'}</button>`:'<span style="display:inline-block;width:48px;flex:none"></span>';
    return `<div class="row" style="gap:0;padding-left:${flat?0:depth*14}px">${tg}<button class="mi grow ${S.folder===k?'cur':''}" data-p="${esc(k)}" style="text-align:left">${depth?'📁':'💽'} ${esc(nm)} <span class="mu">${a.n.toLocaleString()}${pc?' · 分級 '+pc+'%':''}${off?' · 💤 離線':''}</span></button><button class="fgear" data-gear="${esc(k)}">⚙</button></div>`};
  const draw=(q)=>{const L=q?keys.filter(k=>k.toLowerCase().includes(q.toLowerCase())).slice(0,400):keys.filter(vis);
    $('#fl',d).innerHTML=`<button class="mi ${!S.folder?'cur':''}" data-p="">🎬 全部影片</button>`+L.map(k=>row(k,!!q)).join('')+(q&&L.length>=400?'<div class="mu">只列前 400 個，請打更多字</div>':'')};
  let close;if(el)close=()=>Promise.resolve();else{document.body.appendChild(d);close=layer(d)}draw('');$('#fq',d).oninput=e=>draw(e.target.value);
  d.onclick=e=>{const gr=e.target.closest('[data-gear]');if(gr){const k=gr.dataset.gear;close().then(()=>folderGear(k));return}
    const la=e.target.closest('[data-la]');if(la){const k=la.dataset.la;if(k==='scan'){ctl('scan');return}close().then(()=>k==='add'?addRoot():(S.scat='lib',location.hash='set/lib'));return}
    const t=e.target.closest('.ftg');if(t){const k=t.dataset.t;EXP.has(k)?EXP.delete(k):EXP.add(k);LS.set('fexp',[...EXP].slice(-300));draw($('#fq',d).value);return}
    const b=e.target.closest('.mi');if(e.target===d||e.target.closest('[data-x]')){close();return}if(b){const p=b.dataset.p;close().then(()=>{S.folder=p;S.folders=null;saveView();viewFx()})}};
  const cur=$('.mi.cur',d);if(cur&&!el)cur.scrollIntoView({block:'center'})}
async function folderMove(k){const j=await api(U('/api/new',{a:'drives',folder:k}));if(!j.ok)return toast(j.message||'讀不到硬碟');if(!(j.rows||[]).length)return toast('沒有偵測到別顆硬碟');
  menu('🚚 搬到哪一顆？',j.rows.map(x=>[`${x.d}:（${x.label||'沒有名稱'}）剩 ${fmtB(x.free)}`,async()=>{const to=prompt('新位置（可以改）：',x.d+':'+k.slice(2));if(!to)return;
    if(!confirm(`${k}\n→ ${to}\n\n整個資料夾（含子資料夾）搬過去，分級、備註、預覽圖都跟著過去。每個檔先複製、比對一樣才刪原檔；背景慢慢搬。`))return;
    const r=await api('/api/new',{a:'folder_move',folder:k,to});toast(r.message||'',6000)}]))}
async function folderGear(k){const j=await api(U('/api/lib',{a:'fold',folder:k}));if(!j.ok)return toast(j.message||'讀不到');const G=j.grades||{},nm=k.split(/[\\/]/).filter(Boolean).pop()||k;
  const to=g=>g==='F'&&j.f_trash?'待刪':((j.names||{})[g]||g);const L=[['🗺 看大小／能省多少（檔案總覽）',()=>{EX.p=String(k).replace(/[\\/]+$/,'');EX.q='';exSave();location.hash='tool/explore'}],['🔁 轉檔這個資料夾…',()=>exConvMenu(String(k).replace(/[\\/]+$/,''),String(k).split(/[\\/]/).filter(Boolean).pop()||k)],['⚡ 這個資料夾的預覽圖先做',async()=>{const r=await api('/api/lib',{a:'front',folder:k});toast(r.message||'')}]];
  ['S','A','E','F'].forEach(g=>{const [n,sz]=G[g]||[0,0];if(n)L.push([`📦 歸檔 ${g}（${GN[g]}）${n.toLocaleString()} 部・${fmtB(sz)} → VideoSIFT\\${to(g)}`,async()=>{if(!confirm(`把「${k}」裡分級 ${g}（${GN[g]}）的 ${n.toLocaleString()} 部（${fmtB(sz)}）搬到各自硬碟的 VideoSIFT\\${to(g)}？\n\n同一顆硬碟只是改位置，很快；歸進去就不再出現在清單。\n每一筆都記在「📒 操作紀錄」，搬錯可以搬回來。`))return;const r=await api('/api/lib',{a:'archive',g,folder:k});toast(r.message||'',6000);S.folders=null;setTimeout(()=>S.tab==='fx'&&loadList(true),1500)}])});
  if(j.is_root){L.push(['🔄 重新掃描這顆',async()=>{const r=await api('/api/lib',{a:'rescan',path:k});toast(r.message||'')}]);
    L.push(['➖ 從影片庫移除（檔案、預覽圖都不刪）',async()=>{if(!confirm(`從影片庫移除 ${k}？\n只是不再列出，檔案和已做好的預覽圖都不會刪。`))return;const r=await api('/api/lib',{a:'root_del',path:k});toast(r.message||'');S.folders=null;if(S.folder&&S.folder.toLowerCase().startsWith(k.toLowerCase())){S.folder='';saveView()}viewFx()}])}
  if(!j.is_root&&labOn('folder_move'))L.push(['🚚 搬到別顆硬碟…',()=>folderMove(k)]);   // V0.2.99 手機也能搬資料夾
  else{L.push(['🚫 排除這個資料夾（含子資料夾）',async()=>{if(!confirm(`排除「${k}」？之後不再掃描、清單不列（檔案沒動；可以在 ⚙ 影片庫設定 取消）`))return;const r=await api('/api/lib',{a:'exclude',kind:'dir',x:k});toast(r.message||'');S.folders=null;viewFx()}]);
    L.push([`🚫 排除所有叫「${nm}」的資料夾`,async()=>{if(!confirm(`不管在哪一層，叫「${nm}」的資料夾全部排除？`))return;const r=await api('/api/lib',{a:'exclude',kind:'name',x:nm});toast(r.message||'');S.folders=null;viewFx()}])}
  menu('⚙ '+nm,L)}
async function addRoot(path,pk){const j=await api(U('/api/lib',{a:'dirs',path:path||''}));if(!j.ok)return toast(j.message||'打不開');
  const d=document.createElement('div');d.className='sheet';
  d.innerHTML=`<div><div class="row"><h3 class="grow" style="margin:0">${pk?esc(pk.title):'＋ 加硬碟／資料夾（電腦上）'}</h3><button class="pill" data-x>✕</button></div><div class="mu" style="margin:6px 0;word-break:break-all">${j.path?'📂 '+esc(j.path):'選一顆硬碟'}</div>
   <div class="row" style="gap:6px">${j.path?`<button class="pill ok" data-ok>${pk?'✔ 就是這裡':'✔ 加入這個資料夾'}</button>`:''}${j.path?`<button class="pill" data-up="${esc(j.up||'')}">⬆ 上一層</button>`:''}</div><div style="margin-top:8px">${(j.dirs||[]).map(x=>`<button class="mi" data-p="${esc(x.path)}" style="text-align:left">${j.path?'📁':'💽'} ${esc(x.name)}</button>`).join('')||'<div class="mu">這裡沒有子資料夾</div>'}</div></div>`;
  document.body.appendChild(d);const close=layer(d);
  d.onclick=async e=>{if(e.target===d||e.target.closest('[data-x]')){close();return}const u=e.target.closest('[data-up]');if(u){close().then(()=>addRoot(u.dataset.up,pk));return}
    const b=e.target.closest('[data-p]');if(b){close().then(()=>addRoot(b.dataset.p,pk));return}
    if(e.target.closest('[data-ok]')&&pk){close();pk.ok(j.path);return}
    if(e.target.closest('[data-ok]')){if(!confirm(`把「${j.path}」加入影片庫並開始掃描？`))return;const r=await api('/api/lib',{a:'root_add',path:j.path});toast(r.message||'',6000);if(r.ok){close();S.folders=null;if(S.tab==='set'&&S.scat==='lib')setCat('lib')}}}}
function pinch(el,step){let pz=null;
  el.addEventListener('touchstart',e=>{if(e.touches.length===2){pz={d:Math.hypot(e.touches[0].clientX-e.touches[1].clientX,e.touches[0].clientY-e.touches[1].clientY)}}},{passive:true});
  el.addEventListener('touchmove',e=>{if(!pz||e.touches.length!==2)return;e.preventDefault();const d=Math.hypot(e.touches[0].clientX-e.touches[1].clientX,e.touches[0].clientY-e.touches[1].clientY);
    if(d/pz.d>1.3){step(-1);pz.d=d}else if(d/pz.d<0.77){step(1);pz.d=d}},{passive:false});
  el.addEventListener('touchend',e=>{if(e.touches.length<2)pz=null},{passive:true})}

// ---------------------------------------------------------------- 一部影片（每 N 秒一張圖排滿畫面，點選→初剪）
const F={};const GSTEPS=[2,4,6,8,10,20,30,60,120,180,300,600];const TCOLS=Array.from({length:29},(_,i)=>i+2);
// V0.2.12 📜 連續分級（手機）：滑到最下面空一列接下一部；上一部完全滑出去又沒分級（停留 ≥1.5 秒）→ 自動 F；一輪 10 部
const RV={n:1,t0:0,next:null,loading:false,stop:false,auto:[]};const RV_N=0,RV_MIN=0;   /* V0.2.15 不限部數 */
const rvOn=()=>LS.get('rvcont',true)!==false;
// V0.2.14 分級按鈕下面＝目前資料夾裡這個分級的總大小（跟檔案總管上面的標籤同一份）
function gbSize(k){const b=((S.lastChips||{}).bytes||{})[k];if(b==null)return k==='nograde'?'未分級':GN[k]||'';return b<=0?'0GB':(b>=1e12?(b/1e12).toFixed(1)+'TB':b>=1e8?(b/1e9).toFixed(1)+'GB':Math.max(1,Math.round(b/1e6))+'MB')}
// V0.2.14 格子的長寬比照預覽圖本身（有些影片記錄的寬高是轉向前的，格子會變扁）
function fixAR(el,f){if(!el||!f||!f.th_n)return;const im=new Image();im.onload=()=>{const c=f.th_cols||10,r=f.th_rows||10;if(!im.width||!im.height)return;const ar=(im.width/c)/(im.height/r);
  $$('.vgT',el).forEach(t=>t.style.aspectRatio=ar)};im.src=U('/api/sheet',{id:f.id,i:0})}
function tilesHTML(f){const st=f.th_step||2,m=Math.max(1,Math.round(F.gs/st)),gs=m*st,n=Math.ceil((f.th_n||0)/m),cols=f.th_cols||10,rows=f.th_rows||10,ar=(f.w&&f.h)?(f.w/f.h):16/9;let h='';
  const BT=(f.bm||[]).map(x=>x[0]);   // V0.2.96 🔖 有書籤的格子右上角黃色標記
  for(let i=0;i<n;i++){const hb=BT.some(t=>t>=i*gs&&t<(i+1)*gs);h+=`<div class="vgT" style="aspect-ratio:${ar};${tileCSS(f.id,i*m,cols,rows)}"><b>${fmtT(i*gs)}</b>${hb?'<i style="position:absolute;top:2px;right:2px;width:8px;height:12px;background:#ffc94d;border-radius:2px"></i>':''}</div>`}return h}
function rvNextId(after){if(!F.f)return null;const R=F.review;if(R){const k=after?R.ids.indexOf(after):R.i;return k>=0&&k+1<R.ids.length?R.ids[k+1]:null}
  const i=S.rows.findIndex(r=>r.id===(after||F.f.id));for(let k=i+1;k<S.rows.length;k++){const r=S.rows[k];if(r&&!r.grade&&r.th_state===2)return r.id}return null}
async function rvScroll(){const ov=$('#fov'),T=$('#tiles'),gb=$('#gb');if(!ov||!T||!gb||!F.f||!rvOn()||F.f.th_state!==2||!F.f.th_n)return;
  const top=gb.getBoundingClientRect().bottom,tb=T.getBoundingClientRect().bottom,th=(T.firstElementChild||{}).offsetHeight||120;
  if(!RV.next&&!RV.loading&&!RV.stop&&tb<innerHeight*2+300){                                     // V0.2.20 剩兩個畫面就先接
    let box=$('#rvnx');if(!box){box=document.createElement('div');box.id='rvnx';T.after(box)}
    if(RV_N&&RV.n>=RV_N){RV.stop=true;box.innerHTML=`<div class="rvsep" style="height:${th}px">⏸ 這一輪 ${RV_N} 部看完了：按 ▶ 或分級，開始下一輪</div>`;return}
    const nid=rvNextId();if(!nid){RV.stop=true;box.innerHTML=`<div class="rvsep" style="height:${th}px">— 清單最後一部了 —</div>`;return}
    RV.loading=true;const cur=F.f.id;let j;try{j=await api(U('/api/file',{id:nid}),undefined,{quiet:true})}catch(e){j=null}RV.loading=false;
    if(!F.f||F.f.id!==cur||!j||!j.ok)return;const f2=j.file;if(f2.th_state!==2||!f2.th_n){RV.stop=true;box.innerHTML=`<div class="rvsep" style="height:${th}px">下一部預覽圖還沒好：${esc(f2.name)}（按 ▶）</div>`;return}
    RV.next=f2;box.style.minHeight=innerHeight+'px';box.innerHTML=`<div class="rvsep" style="height:${th}px">▼ 下一部（連續第 ${RV.n+1} 部）：${esc(f2.name)}</div><div class="vgGrid${F.tcols>=8?' small':''}" id="rvgrid" style="--vgc:${F.tcols};pointer-events:none">${tilesHTML(f2)}</div>`;fixAR($('#rvgrid'),f2);
    const n2=rvNextId(f2.id);if(n2){let j2;try{j2=await api(U('/api/file',{id:n2}),undefined,{quiet:true})}catch(e){j2=null}      // V0.2.20 一次接兩部：再下一部也先接上
      if(j2&&j2.ok&&j2.file.th_state===2&&j2.file.th_n&&F.f&&F.f.id===cur&&RV.next===f2){const f3=j2.file;box.insertAdjacentHTML('beforeend',`<div class="rvsep" style="height:${th}px;color:var(--sub)">▼ 再下一部：${esc(f3.name)}</div><div class="vgGrid${F.tcols>=8?' small':''}" id="rvgrid2" style="--vgc:${F.tcols};pointer-events:none">${tilesHTML(f3)}</div>`);fixAR($('#rvgrid2'),f3)}}
    return}
  if(RV.next&&tb<top&&Date.now()-RV.t0>500){const g=$('#rvgrid');const off=g?Math.min(Math.max(0,top-g.getBoundingClientRect().top),Math.max(0,g.offsetHeight-th*2)):0;const prev=F.f,nx=RV.next;RV.next=null;
    const sg=segs();
    if(sg.length){const g0=prev.grade||'';const r=await api('/api/cut',{id:prev.id,segs:sg,merge:true});     // V0.2.15 有選片段就滑到下一部 → 全部合併輸出成 1 個，標 F
      if(r.ok){if(!g0){const q=await api('/api/flags',{ids:[prev.id],grade:'F'});if(q.ok)applyFlags([prev.id],{grade:'F'})}toast(`${prev.name}：選的 ${sg.length} 段合併輸出成 1 個初剪檔${g0?'（分級照你按的 '+g0+'）':'，標 F'}`,4000)}
      else toast('自動輸出初剪失敗：'+(r.message||''),6000)}
    else if(!prev.grade){const stay=Date.now()-RV.t0;
      if(stay<RV_MIN)toast(`只看了 ${(stay/1000).toFixed(1)} 秒就滑過去（太快，可能是誤觸）→ 沒標 F`,3000);
      else{const r=await api('/api/flags',{ids:[prev.id],grade:'F'});if(r.ok){RV.auto=RV.auto.slice(-49).concat([prev.id]);applyFlags([prev.id],{grade:'F'});toast(`${prev.name} 滑過去沒分級 → 自動 F（「↩ 復原自動 F」可以改回）`,3500)}}}
    RV.n++;const R=F.review;openFile(nx.id,{rvAdv:true,off,review:R?Object.assign(R,{i:R.i+1}):null})}}
async function rvUndo(){const ids=RV.auto.slice();if(!ids.length)return;const r=await api('/api/flags',{ids,grade:''});if(r.ok){applyFlags(ids,{grade:''});RV.auto=[];toast(`↩ 自動標的 F 改回沒分級：${ids.length} 部`);const b=$('#rvundo');if(b)b.style.display='none'}}
async function openFile(id,opt={}){
  const j=await api(U('/api/file',{id}));if(!j.ok)return;const f=j.file;
  if(!opt.rvAdv)RV.n=1;RV.t0=Date.now();RV.next=null;RV.loading=false;RV.stop=false;
  const old=$('#fov');let reuse=false;if(old)reuse=replaceLayer(old);
  Object.assign(F,{f,sel:new Set(),anchor:null,range:false,last:-1,gs:LS.get('gs',Math.max(f.th_step||2,f.grid_sec||2)),tcols:LS.get('tcols',window.innerWidth<500?4:8),review:opt.review||null});
  const ov=document.createElement('div');ov.id='fov';ov.className='ov';document.body.appendChild(ov);layer(ov,()=>{F.f=null;$('#cutbar')&&$('#cutbar').remove();document.body.classList.remove('fopen')},reuse);document.body.classList.add('fopen');
  if(S.state&&S.state.lab&&S.state.lab.swipe_nav){let sw=null;   // V0.2.42 👆 左滑下一部、右滑上一部
    ov.addEventListener('touchstart',e=>{if(e.touches.length!==1||e.target.closest('input,textarea,select,#cutbar,.sheet')){sw=null;return}const t=e.touches[0];sw={x:t.clientX,y:t.clientY,t:Date.now()}},{passive:true});
    ov.addEventListener('touchend',e=>{if(!sw||!F.f)return;const t=e.changedTouches[0],dx=t.clientX-sw.x,dy=t.clientY-sw.y,dt=Date.now()-sw.t;sw=null;
      if(Math.abs(dx)>90&&Math.abs(dy)<Math.abs(dx)*0.4&&dt<700&&!$('#vov')){toast(dx<0?'👉 下一部':'👈 上一部',900);stepFile(dx<0?1:-1)}},{passive:true})}
  const R=F.review;
  ov.innerHTML=`<div class="rph"><button class="back" id="fback">‹</button><div class="t"><b>${esc(f.name)}</b><small>${R?`🗂 分級 ${R.i+1}／${R.ids.length} · `:''}${fmtB(f.size)} · ${f.dur?fmtT(f.dur):'—'} · ${f.w&&f.h?f.w+'×'+f.h+' ':''}${esc(f.vcodec||'')}</small></div>
   <button class="pill" id="fprev">◀</button><button class="pill" id="fnext">▶</button><button class="pill" id="fmenu">⋯</button></div><main style="padding-top:6px">
   ${labOn('copy_to')&&(f.up_t>0||f.pub_t>0)?`<div class="mu" style="margin:2px 0;font-size:12px;color:#3fd0c9">${f.up_t>0?'📤 '+new Date(f.up_t*1000).toLocaleDateString()+' 複製到上傳':''}${f.pub_t>0?'・✅ '+new Date(f.pub_t*1000).toLocaleDateString()+' 發佈':(f.up_t>0?'・⬜ 還沒發佈（按 P 或 ⋯ 標）':'')}</div>`:''}   ${f.dup_up?`<div class="mu" style="margin:2px 0;font-size:12px;color:#ffc94d">♻ 同一支影片已經傳過了（${esc(f.dup_up)}）</div>`:''}   ${f.guess&&!f.grade?`<div class="mu" id="gguess" data-g="${f.guess.g}" style="margin:2px 0 4px;font-size:12px;cursor:pointer">🤖 猜 <b style="color:var(--${f.guess.g})">${f.guess.g}</b>・${esc(f.guess.why)}　<u>點這裡照建議分</u></div>`:''}<div class="gbt" id="gb">${['S','A','E','F'].map(g=>`<button class="${g}" data-g="${g}">${g}<small>${gbSize(g)}</small></button>`).join('')}<button class="N" data-g="">—<small>${R?'跳過':gbSize('nograde')}</small></button><button class="D" data-fold="1" title="用資料夾分類：自動標 S，搬到 VideoSIFT\\資料夾">📁<small>資料夾</small></button></div>
   <div class="row"><button class="pill" id="bfav"></button><button class="pill" id="bview"></button><button class="pill" id="btag"></button><button class="pill" id="bnote"></button><button class="pill acc" id="bplay">▶ 播放</button></div>
   <div class="kv" style="margin:8px 0"><b>資料夾</b><span style="word-break:break-all">${esc(f.folder)}</span>${f.people&&f.people.length?`<b>人物</b><span>${f.people.map(p=>'👤'+esc(p)).join('　')}</span>`:''}${f.bm&&f.bm.length?`<b>🔖 書籤</b><span>${f.bm.map(([t,n])=>`<a href="#" data-bmt="${t}" style="color:#ffc94d">▶ ${fmtT(t)}${n?' '+esc(n):''}</a>`).join('　')}　<a href="#" data-bmsel style="color:var(--vline)">✂ 書籤附近選成片段</a></span>`:''}${f.cuts&&f.cuts.length?`<b>初剪</b><span>${f.cuts.map(c=>`<a href="#" data-out="${esc(c)}" style="color:var(--vline)">▶ ${esc(c)}</a>`).join('<br>')}</span>`:''}${f.arch?`<b>已歸檔</b><span>${esc(f.arch)}</span>`:''}</div>
   <div class="vgBar"><select id="gs"></select><button class="pill" id="tz1">－</button><select id="tc">${TCOLS.map(c=>`<option value="${c}">一列 ${c} 張</option>`).join('')}</select><button class="pill" id="tz2">＋</button><button class="pill" id="brange">↔ 範圍</button><button class="pill${rvOn()?' on':''}" id="rvtg">📜 連續</button><button class="pill" id="rvundo" style="display:${RV.auto.length?'':'none'}">↩ 復原自動 F（${RV.auto.length}）</button><span class="mu" id="thelp" style="flex:1 1 100%"></span></div>
   ${labOn('scenes')||labOn('bookmarks')?'<div class="mu" style="font-size:11px;margin:2px 0">🎬 橘線＝換場景　🔥 紅線＝動得多　😴 變暗＝靜止　🔖 黃塊＝書籤</div>':''}<div class="vgGrid" id="tiles"></div><div style="height:30px"></div></main>`;
  const cb=document.createElement('div');cb.id='cutbar';cb.className='vgAct';document.body.appendChild(cb);
  $('#fback').onclick=()=>ov._close();$('#fmenu').onclick=fileMenu;$('#fprev').onclick=()=>stepFile(-1);$('#fnext').onclick=()=>stepFile(1);
  $$('[data-out]',ov).forEach(a=>a.onclick=e=>{e.preventDefault();playOut(f.id,a.dataset.out)});
  $$('[data-bmt]',ov).forEach(a=>a.onclick=e=>{e.preventDefault();play(f,+a.dataset.bmt)});   // V0.2.80 🔖 從書籤播
  {const bs=$('[data-bmsel]',ov);if(bs)bs.onclick=e=>{e.preventDefault();const {n}=tileCount(),gs=F.gs;let k=0;   // V0.2.97 ✂ 前 5 秒～後 15 秒
    for(const [t] of f.bm)for(let i=Math.max(0,Math.floor((t-5)/gs));i<=Math.min(n-1,Math.floor((t+15)/gs));i++){if(!F.sel.has(i)){F.sel.add(i);k++}}drawSel();cutBar();toast(`✂ 選了 ${f.bm.length} 段（${k} 格），下面可以輸出初剪`)}}
  {const gg=$('#gguess',ov);if(gg)gg.onclick=()=>setGrade(gg.dataset.g)}   // V0.2.86 🤖 照建議分
  $$('#gb button[data-g]').forEach(b=>b.onclick=()=>setGrade(b.dataset.g));const bfd=$('#gb [data-fold]');if(bfd)bfd.onclick=foldPick;
  $('#bfav').onclick=()=>flag({fav:F.f.fav?0:1});$('#bview').onclick=()=>flag({viewed:F.f.viewed?0:1});
  $('#btag').onclick=()=>menu('顏色標籤',[...Object.entries(TAGS).map(([k,v])=>[v,()=>flag({tag:k})]),['拿掉標籤',()=>flag({tag:''})]]);
  $('#bnote').onclick=()=>{const NL=(S.state&&S.state.note_list)||[];const typ=()=>{const n=prompt('備註',F.f.note||'');if(n!==null)flag({note:n})};if(!NL.length)return typ();   // V0.2.82 ✎ 快速備註
    menu('✎ 備註',[...NL.map(t=>['＋ '+t,()=>{const o=F.f.note||'';if(o.includes(t))return toast('已經有了');flag({note:(o?o+'、':'')+t})}]),['✎ 自己打…',typ]])};$('#bplay').onclick=()=>play(F.f,F.f.last_pos||0);
  const st=f.th_step||2;const G=GSTEPS.filter(x=>x>=st&&x%st===0);$('#gs').innerHTML=G.map(x=>`<option value="${x}">每 ${x>=60?(x/60)+' 分':x+' 秒'}</option>`).join('');if(!G.includes(F.gs))F.gs=G[0];$('#gs').value=F.gs;
  $('#gs').onchange=e=>setStep(+e.target.value);$('#tc').value=String(F.tcols);$('#tc').onchange=e=>setTcols(+e.target.value);$('#tz1').onclick=()=>setTcols(F.tcols-1);$('#tz2').onclick=()=>setTcols(F.tcols+1);
  $('#brange').onclick=()=>{F.range=!F.range;F.anchor=null;paintRange();drawSel()};
  paintFile();paintRange();drawTiles();cutBar();tileEvents($('#tiles'));pinch($('#tiles'),d=>setTcols(F.tcols+d));
  F.sc=[];F.st=[];F.hl=[];if(labOn('scenes')&&f.th_state===2){const fid_=f.id;api(U('/api/new',{a:'scenes',id:fid_}),undefined,{quiet:true}).then(j=>{if(j&&j.ok&&F.f&&F.f.id===fid_){F.sc=j.rows||[];F.st=j.static||[];F.hl=j.hot||[];drawTiles();
    const sn=F.st.reduce((s_,[a,z])=>s_+z-a+1,0)*(f.th_step||2);if(F.sc.length||sn)toast(`🎬 ${F.sc.length} 個換場景`+(sn?`・😴 靜止 ${fmtT(sn)}`:''),2500);
    if(F.hl.length&&!$('#hlsel')){$('#tiles').insertAdjacentHTML('beforebegin',`<button class="pill" id="hlsel" style="margin:4px 4px 4px 0">🔥 選動得最多的地方</button>`);$('#hlsel').onclick=()=>{const {m,n}=tileCount();let k=0;for(const q of F.hl){const i=Math.floor(q/m);for(let j=Math.max(0,i-1);j<=Math.min(n-1,i+1);j++)if(!F.sel.has(j)){F.sel.add(j);k++}}drawSel();cutBar();toast(`🔥 選了 ${k} 格`)}}
    if(sn&&!$('#stsel'))$('#tiles').insertAdjacentHTML('beforebegin',`<button class="pill" id="stsel" style="margin:4px 0">✂ 選全部、跳過 😴 靜止的（${fmtT(sn)}）</button>`),$('#stsel').onclick=()=>{const {m,n}=tileCount(),ST=new Set(F.st.flatMap(([a,z])=>Array.from({length:z-a+1},(_,k)=>a+k)));F.sel.clear();for(let i=0;i<n;i++){let all=true;for(let q=i*m;q<i*m+m;q++)if(!ST.has(q)){all=false;break}if(!all)F.sel.add(i)}drawSel();cutBar();toast('✂ 選好了（跳過靜止的）')}}}).catch(()=>{})}   // V0.3.09／V0.3.11
  const rph=$('.rph',ov);$('#gb').style.top=(rph?rph.offsetHeight:0)+'px';                    // 分級按鈕一直停在上面
  $('#rvtg').onclick=()=>{const on=!rvOn();LS.set('rvcont',on);$('#rvtg').classList.toggle('on',on);toast(on?'📜 連續分級：開（滑到底接下一部）':'📜 連續分級：關');if(!on){const b=$('#rvnx');if(b)b.remove();RV.next=null}};$('#rvundo').onclick=rvUndo;
  ov.addEventListener('scroll',()=>{if(!ov._rvq){ov._rvq=1;requestAnimationFrame(()=>{ov._rvq=0;rvScroll()})}},{passive:true});
  if(opt.rvAdv){const T=$('#tiles'),gb=$('#gb');requestAnimationFrame(()=>{ov.scrollTop=Math.max(0,T.offsetTop-gb.offsetHeight-(rph?rph.offsetHeight:0)+(opt.off||0));setTimeout(rvScroll,300)})}else setTimeout(rvScroll,400)
}
function stepFile(d){if(!F.f)return;const R=F.review;if(R){const i=R.i+d;if(i<0||i>=R.ids.length){toast(d>0?'這一批分級完了 ✔':'已經是第一部');return}R.i=i;openFile(R.ids[i],{review:R});return}
  const i=S.rows.findIndex(r=>r.id===F.f.id);const r=S.rows[i+d];if(!r){toast(d>0?'已經是清單最後一部':'已經是第一部');return}openFile(r.id)}
function paintFile(){if(!F.f||!$('#fov'))return;const f=F.f;$$('#gb button').forEach(b=>b.classList.toggle('on',b.dataset.g===(f.grade||'')));
  $('#bfav').textContent=f.fav?'★ 已收藏記號':'☆ 收藏記號';$('#bview').textContent=f.viewed?'✔ 看過':'• 沒看過';$('#btag').textContent=(TAGS[f.tag]||'🏷')+' 標籤';$('#bnote').textContent='✎ 備註'+(f.note?'：'+f.note.slice(0,10):'')}
function paintRange(){const b=$('#brange');if(!b)return;b.textContent='↔ 範圍'+(F.range?'：開':'');b.classList.toggle('on',F.range);
  $('#thelp').textContent=F.range?'點起點、再點終點＝整段':(matchMedia('(pointer:fine)').matches?'點選、拖曳連選、Shift 連選、點兩下播放':'點一下選；按住到震動不放往下拉＝連選（從已選的開始拉＝取消）；按住 2 秒＝播放；兩指捏合＝一列幾張')}
function setTcols(n){n=Math.max(2,Math.min(30,n|0));if(n===F.tcols)return;const top=topTile();F.tcols=n;LS.set('tcols',n);const s=$('#tc');if(s)s.value=String(n);
  const g=$('#tiles');g.style.setProperty('--vgc',n);g.classList.toggle('small',n>=8);if(top>=0){const el=$(`#tiles .vgT[data-i="${top}"]`);const ov=$('#fov');if(el&&ov)ov.scrollTop=el.offsetTop-$('.rph',ov).offsetHeight}}
function topTile(){const ov=$('#fov');if(!ov)return -1;const y=ov.scrollTop+$('.rph',ov).offsetHeight;for(const el of $$('#tiles .vgT')){if(el.offsetTop+el.offsetHeight>y)return +el.dataset.i}return -1}
function setStep(s){const old=segs();F.gs=s;LS.set('gs',s);F.sel.clear();const {n}=tileCount();for(let i=0;i<n;i++){const mid=i*s+s/2;if(old.some(g=>mid>=g[0]&&mid<=g[1]))F.sel.add(i)}drawTiles();cutBar()}
function tileCount(){const f=F.f,m=Math.max(1,Math.round(F.gs/(f.th_step||2)));return {m,n:Math.ceil((f.th_n||0)/m)}}
function drawTiles(){const f=F.f,el=$('#tiles');if(!el)return;el.style.setProperty('--vgc',F.tcols);el.classList.toggle('small',F.tcols>=8);
  if(f.th_state!==2||!f.th_n){el.style.setProperty('--vgc',1);el.innerHTML=`<div class="empty">預覽圖還沒做好${f.th_err?'：'+esc(f.th_err):''}<br>（已經排到最前面做了）</div>`;return}
  const cols=f.th_cols||10,rows=f.th_rows||10,{m,n}=tileCount(),ar=(f.w&&f.h)?(f.w/f.h):16/9;let h='';
  const BT=(f.bm||[]).map(x=>x[0]),HL=new Set(F.hl||[]),SC=new Set(F.sc||[]),ST=new Set((F.st||[]).flatMap(([a,z])=>Array.from({length:z-a+1},(_,k)=>a+k)));   // V0.2.97 🔖 有書籤的格子右上角黃色標記；V0.3.09 🎬 換場景的格子左邊橘線
  for(let i=0;i<n;i++){const hb=BT.some(t=>t>=i*F.gs&&t<(i+1)*F.gs);let sc=false,stc=true,hot=false;for(let q=i*m;q<i*m+m;q++){if(SC.has(q))sc=true;if(!ST.has(q))stc=false;if(HL.has(q))hot=true}h+=`<div class="vgT ${F.sel.has(i)?'on':''}${sc?' scn':''}${stc&&ST.size?' stc':''}${hot?' hot':''}" data-i="${i}" style="aspect-ratio:${ar};${tileCSS(f.id,i*m,cols,rows)}"><b>${fmtT(i*F.gs)}</b>${hb?'<i class="bmk" style="position:absolute;top:2px;right:2px;width:8px;height:12px;background:#ffc94d;border-radius:2px;pointer-events:none"></i>':''}</div>`}el.innerHTML=h;fixAR(el,f)}
function tileEvents(G){let drag=null,lp=null,skip=false,lastPT='mouse',td=null;
  const at=e=>{const t=e.target&&e.target.closest?e.target.closest('.vgT'):null;return t?+t.dataset.i:-1};
  const set=(i,on)=>{if(i<0)return;on?F.sel.add(i):F.sel.delete(i);const t=$(`#tiles .vgT[data-i="${i}"]`);if(t)t.classList.toggle('on',on)};
  G.addEventListener('pointerdown',e=>{lastPT=e.pointerType;const i=at(e);if(i<0)return;
    if(e.pointerType==='mouse'){if(e.button!==0||F.range)return;e.preventDefault();skip=true;
      if(e.shiftKey&&F.last>=0){const a=Math.min(F.last,i),b=Math.max(F.last,i);for(let k=a;k<=b;k++)set(k,true);F.last=i;cutBar();return}
      const on=!F.sel.has(i);set(i,on);F.last=i;drag={on,i};cutBar();return}
    });
  // V0.6.32 手機：點一下＝選／取消；按住 0.45 秒（震一下）不放直接拖＝連選（從已選的格子開始拖＝整段取消）；按住 2 秒不動＝播放。不再用點兩下播放
  const tAt=(x,y)=>{const el=document.elementFromPoint(x,y);const t=el&&el.closest?el.closest('#tiles .vgT'):null;return t?+t.dataset.i:-1};
  const tFill=i=>{if(!td||!td.drag||i<0)return;const a=Math.min(td.i0,i),b=Math.max(td.i0,i);
    for(const k of td.touched)if(k<a||k>b){set(k,td.orig.get(k));td.touched.delete(k)}
    for(let k=a;k<=b;k++){if(!td.orig.has(k))td.orig.set(k,F.sel.has(k));set(k,td.on);td.touched.add(k)}td.cur=i;F.last=i;cutBar()};
  const tStop=()=>{if(!td)return;clearTimeout(td.t1);clearTimeout(td.t2);clearInterval(td.as);td=null};
  G.addEventListener('touchstart',e=>{if(e.touches.length!==1){tStop();return}const t=e.touches[0],i=tAt(t.clientX,t.clientY);if(i<0)return;tStop();
    td={i0:i,x0:t.clientX,y0:t.clientY,y:t.clientY,drag:false,moved:false,on:true,orig:new Map(),touched:new Set(),cur:i,as:0};
    td.t1=setTimeout(()=>{if(!td)return;td.drag=true;skip=true;vib();td.on=!F.sel.has(i);tFill(i);
      td.as=setInterval(()=>{if(!td||!td.drag)return;const ov=$('#fov');if(!ov)return;const r=ov.getBoundingClientRect(),y=td.y,ed=70;   // 手指靠近上下邊緣：自動捲動
        const v=y>r.bottom-ed?(y-(r.bottom-ed)):y<r.top+ed+60?-((r.top+ed+60)-y):0;if(v){ov.scrollTop+=v/4;tFill(tAt(td.x0,td.y))}},30)},450);
    td.t2=setTimeout(()=>{if(!td||td.moved)return;for(const k of td.touched)set(k,td.orig.get(k));const i0=td.i0;tStop();skip=true;cutBar();vib();preview(i0)},2000)},{passive:true});
  G.addEventListener('touchmove',e=>{if(!td)return;const t=e.touches[0],d=Math.abs(t.clientX-td.x0)+Math.abs(t.clientY-td.y0);
    if(!td.drag){if(d>12)tStop();return}
    e.preventDefault();td.y=t.clientY;if(d>12)td.moved=true;tFill(tAt(t.clientX,t.clientY))},{passive:false});
  G.addEventListener('touchend',()=>{if(td&&td.drag)skip=true;tStop()},{passive:true});G.addEventListener('touchcancel',tStop,{passive:true});
  G.addEventListener('pointerover',e=>{if(!drag)return;const i=at(e);if(i<0||i===drag.i)return;const a=Math.min(drag.i,i),b=Math.max(drag.i,i);for(let k=a;k<=b;k++)set(k,drag.on);drag.i=i;F.last=i;cutBar()});
  document.addEventListener('pointerup',()=>{drag=null});
  G.addEventListener('click',e=>{if(skip){skip=false;return}const i=at(e);if(i<0)return;
    if(F.range){if(F.anchor===null){F.anchor=i;drawSel();return}const a=Math.min(F.anchor,i),b=Math.max(F.anchor,i),add=!(F.sel.has(i)&&F.sel.has(F.anchor));for(let k=a;k<=b;k++)set(k,add);F.anchor=null;F.last=i;drawSel();cutBar();return}
    set(i,!F.sel.has(i));F.last=i;cutBar()});
  G.addEventListener('dblclick',e=>{if(lastPT!=='mouse')return;const i=at(e);if(i<0)return;e.preventDefault();cutBar();preview(i)});   // 點兩下播放只給滑鼠
  G.addEventListener('contextmenu',e=>{if(at(e)>=0)e.preventDefault()})}
function drawSel(){$$('#tiles .vgT').forEach(t=>{const i=+t.dataset.i;t.classList.toggle('on',F.sel.has(i));t.classList.toggle('anchor',F.anchor===i)})}
function segs(){const L=[...F.sel].sort((a,b)=>a-b),out=[],dur=F.f?F.f.dur||0:0;let a=null,p=null;
  for(const i of L){if(a===null){a=i;p=i}else if(i===p+1){p=i}else{out.push([a*F.gs,Math.min((p+1)*F.gs,dur||1e9)]);a=i;p=i}}
  if(a!==null)out.push([a*F.gs,Math.min((p+1)*F.gs,dur||1e9)]);return out}
function cutBar(){const b=$('#cutbar');if(!b)return;const sg=segs(),tot=sg.reduce((s,x)=>s+x[1]-x[0],0);
  b.innerHTML=sg.length?`<span class="mu" style="flex:none">已選 <b>${F.sel.size}</b> 張 → <b>${sg.length}</b> 段 · ${fmtT(tot)}</span><button class="pill" onclick="play(F.f,segs()[0][0])">▶ 看第一段</button>
   <button class="pill acc" onclick="doCut(false)">✂ 初剪 ${sg.length} 段</button><button class="pill" onclick="doCut(true)">✂ 合併成一個</button><button class="pill" onclick="F.sel.clear();drawSel();cutBar()">清除</button>`
  :`<span class="mu">點圖片選要留下的片段（可複選），連續的合成一段</span><button class="pill" onclick="selectAllTiles()">全選</button>`}
function selectAllTiles(){const {n}=tileCount();for(let i=0;i<n;i++)F.sel.add(i);drawSel();cutBar()}
async function doCut(merge){const sg=segs();if(!sg.length)return;const j=await api('/api/cut',{id:F.f.id,segs:sg,merge});toast(j.message||(j.ok?'已排入初剪':'失敗'));if(j.ok){F.sel.clear();drawSel();cutBar()}}
async function foldPick(){if(!F.f)return;let j={};try{j=await api(U('/api/lib',{a:'info'}))}catch(e){return}const C=j.cats||[];   // V0.2.29 📁 用資料夾分類
  const d=document.createElement('div');d.className='sheet';
  d.innerHTML=`<div><div class="row"><h3 class="grow" style="margin:0">📁 用資料夾分類</h3><button class="pill" data-x>✕</button></div><div class="mu" style="margin:6px 0">選一個資料夾：這部自動標 S，搬到它所在硬碟的 VideoSIFT\\資料夾</div>
   ${C.map(c=>`<button class="mi" data-c="${esc(c)}" style="text-align:left">📁 ${esc(c)}</button>`).join('')||'<div class="mu">還沒有資料夾</div>'}<button class="mi" data-new style="text-align:left">＋ 新增資料夾…</button></div>`;
  document.body.appendChild(d);const close=layer(d);
  const go=async c=>{close();const fid=F.f.id;const g=await flag({grade:'S'});if(!g||!g.ok)return;const r=await api('/api/op',{kind:'cat:'+c,ids:[fid]});toast(r.ok?`📁 → S，搬到 VideoSIFT\\${c}`:(r.message||'沒搬成'),4000);
    if(F.review)setTimeout(()=>stepFile(1),250);else if(S.state&&S.state.lab&&S.state.lab.auto_next)setTimeout(nextUngraded,250)};
  d.onclick=async e=>{if(e.target===d||e.target.closest('[data-x]')){close();return}const b=e.target.closest('[data-c]');if(b)return go(b.dataset.c);
    if(e.target.closest('[data-new]')){const n=prompt('新資料夾名稱（例如：工作用）');if(!n||!n.trim())return;const r=await api('/api/lib',{a:'cat_add',name:n.trim()});if(!r.ok&&!C.includes(n.trim()))return toast(r.message||'名稱不能用');go(n.trim())}}}
async function setGrade(g){const R=F.review;if(R&&g===''){stepFile(1);return}const j=await flag({grade:g});if(j&&j.ok&&R)setTimeout(()=>stepFile(1),250);else if(j&&j.ok&&g&&S.state&&S.state.lab&&S.state.lab.auto_next)setTimeout(nextUngraded,250)}
function nextUngraded(){if(!F.f)return;const i=S.rows.findIndex(r=>r.id===F.f.id);const n=S.rows.length;for(let k=1;k<=n;k++){const r=S.rows[(i+k)%n];if(r&&!r.grade){openFile(r.id);return}}toast('這個清單都分級好了 👍')}
async function flag(kw){if(!F.f)return;const j=await api('/api/flags',{ids:[F.f.id],...kw});if(j.ok){Object.assign(F.f,kw);S.undo=j.undo;undoBtn();applyFlags([F.f.id],kw);paintFile();if('grade' in kw)toast(kw.grade?`→ ${kw.grade}（${GN[kw.grade]}）`:'→ 未分級')}return j}
function fileMenu(){const f=F.f,T=f.arch_targets||[];
  menu(f.name,[...(labOn('caption')?[['📋 複製上傳文案',async()=>{const j=await api(U('/api/new',{a:'caption',id:f.id}));try{await navigator.clipboard.writeText(j.text||'');toast('📋 已複製：'+(j.text||'').slice(0,40))}catch(e){prompt('長按複製：',j.text||'')}}]]:[]),...(labOn('caption')&&S.state&&S.state.cap2?[['📋 複製上傳文案（第二組範本）',async()=>{const j=await api(U('/api/new',{a:'caption',id:f.id,n:2}));try{await navigator.clipboard.writeText(j.text||'');toast('📋 已複製：'+(j.text||'').slice(0,40))}catch(e){prompt('長按複製：',j.text||'')}}]]:[]),...(labOn('file_hist')?[['📜 這部的紀錄',()=>fileHist(f)]]:[]),...T.map(t=>[`📦 歸檔到 ${t.name}`,()=>op(t.kind,[f.id],true)]),['🗑 移到待刪',()=>op('trash',[f.id],true)],['⭐ 收藏（複製到收藏資料夾）',()=>op('fav',[f.id])],...(S.state&&S.state.lab&&S.state.lab.copy_to?[['📤 複製到上傳資料夾',()=>copyTo([f.id])],...(f.cut_n?[['📤 剪好的片段複製到上傳資料夾',()=>copyTo([f.id],1)]]:[]),[f.up_t>0?'↩ 取消「已上傳」標記':'📤 標成「已上傳」',async()=>{const on=f.up_t>0?0:1;const j=await api('/api/new',{a:'up_mark',ids:[f.id],on});f.up_t=on?Date.now()/1000:0;toast(j.message||'');try{loadList(true)}catch(e){}}]]:[]),
   ['🔁 加入轉檔',()=>op('conv',[f.id])],['🧪 試轉 10 秒（看會變多大、畫質）',()=>trial(f)],['⚡ 先做預覽圖',()=>op('front',[f.id])],['🔁 重做預覽圖（精準）',()=>op('redo_precise',[f.id])],
   ...(f.th_running?[['⏹ 停掉這部正在做的預覽圖（跳過，晚點再做）',()=>op('thumb_cancel',[f.id])]]:[]),
   ...(f.cut_n?[['❌ 刪除已剪輯的原檔（資源回收筒）',()=>op('delete_original',[f.id],true)]]:[]),['🧬 找跟這部畫面相似的',async()=>{await closeAll();location.hash='tool/like';setTimeout(()=>likeOf(f.id),400)}],
   ['🚫 排除所在資料夾',()=>{if(confirm('排除「'+f.folder+'」？之後不再掃描這個資料夾'))api('/api/op',{kind:'exclude_folder',folder:f.folder,ids:[]}).then(j=>j.message&&toast(j.message))}]])}
async function trial(f){const r=await api('/api/conv2',{a:'trial',ids:[f.id],secs:10});if(!r.ok)return toast(r.message||'不能試轉');toast('🧪 試轉中…（10 秒的片段，大約 10～60 秒）',4000);
  for(let i=0;i<240;i++){await new Promise(z=>setTimeout(z,1500));const j=await api(U('/api/conv2',{a:'trial'}));const J=j.job;if(!J||J.run)continue;
    if(!J.res)return toast(J.msg||'試轉失敗',8000);const x=J.res;
    alert(`🧪 試轉 ${(+x.secs).toFixed(1)} 秒：${x.name}\n\n整部推估：${fmtB(x.est)}（原檔 ${fmtB(x.osz)}，變成 ${Math.round((x.ratio||0)*100)}%${x.kn?'；照之前 '+x.kn+' 筆校正':''}）\n畫質 SSIM：${(x.ssim||0).toFixed(3)}${x.ssim>=0.985?' ✔':' ⚠'}\n${x.w}×${x.h} · ${x.kbps} kbps（原檔 ${x.src_kbps} kbps）· ${x.enc}\n速度 ${(x.speed||0).toFixed(2)}× · 整部大約要 ${fmtT(x.full_time||0)}`);return}
  toast('試轉還沒好，晚點在 LOG 看結果',6000)}
function vbox(title,src,t,extra){const old=$('#vov');const reuse=old?replaceLayer(old):false;
  const v=document.createElement('div');v.id='vov';v.className='vbox';
  v.innerHTML=`<div class="vw"><div class="vh"><b>${esc(title)}</b>${extra||''}<button class="pill" data-x>✕</button></div><div class="vst"><video id="vid" controls playsinline autoplay preload="metadata" src="${src}#t=${Math.max(0,Math.floor(t||0))}"></video><div class="swp"><b></b><small></small><i><u></u></i></div></div>
  <div class="row"><button class="pill" data-r>1×</button><button class="pill" data-fs="-1" title="暫停，往回 1 格">◀1格</button><button class="pill" data-fs="1" title="暫停，往前 1 格">1格▶</button><button class="pill" data-ab title="A-B 重複：第 1 下起點、第 2 下終點、第 3 下取消">🔁 A-B</button>${swMax()?`<span class="vtip" style="margin:0">在畫面上按住左右滑＝畫面跟著走（滑得快、滑得長＝跳得遠，一次最多 ${swFmtMax(swMax())}；慢慢滑＝細調）</span>`:''}</div></div>`;
  document.body.appendChild(v);const vid=$('#vid',v);const close=layer(v,()=>{try{vid.pause();vid.removeAttribute('src');vid.load()}catch(e){}},reuse);
  ['click','pointerdown','touchstart','dblclick'].forEach(ev=>$('.vw',v).addEventListener(ev,e=>e.stopPropagation()));
  v.addEventListener('click',e=>{if(e.target===v)close()});$('[data-x]',v).onclick=()=>close();
  vid.addEventListener('error',async()=>{try{const u=new URL(src,location.href);const q=Object.fromEntries(u.searchParams);if(!u.pathname.endsWith('/api/video'))return;
    const code=vid.error?vid.error.code:0;const j=await api(U('/api/vinfo',Object.assign(q,{err:code})));
    const box=document.createElement('div');box.className='mu';box.style.cssText='color:#fff;background:#3a1d1d;padding:8px 10px;border-radius:8px;margin-top:6px;font-size:13px';
    box.innerHTML='⚠ 手機播不了（錯誤碼 '+code+'）'+(j.exists?'：'+esc((j.codec||'?')+' '+(j.pix||'')+' '+(j.w||'')+'×'+(j.h||'')+' · 標記 '+(j.tag||'?')):'')+'<br>'+(j.why||[]).map(esc).join('<br>')+'<br><span style="opacity:.8">（已記在電腦的 LOG；電腦上的播放器可以播）</span>';
    $('.vw',v).appendChild(box)}catch(e){}});
  vbSwipe($('.vst',v),vid);vid.dataset.rbtn=1;$('[data-r]',v).setAttribute('data-rlab','');$('[data-r]',v).textContent=fmtR(gRate());$('[data-r]',v).onclick=e=>{e.stopPropagation();ratePick()};   /* V0.8.56 倍速：點開選 1／1.25／1.5／1.75／2、±0.01 微調 */
  try{vid.muted=!!LS.get('vmute',false);vid.volume=Math.min(1,Math.max(0,+LS.get('vvol',1)));vid.playbackRate=gRate();vid.addEventListener('loadedmetadata',()=>{try{vid.playbackRate=R[ri]}catch(x){}});vid.addEventListener('volumechange',()=>{LS.set('vmute',vid.muted);LS.set('vvol',vid.volume)})}catch(e){}   // V0.4.48 記住音量／靜音／速度
  {let A=null,Bt=null;const ab=$('[data-ab]',v),fm=x=>Math.floor(x/60)+':'+String(Math.floor(x%60)).padStart(2,'0');   // V0.3.67 🔁 A-B 重複（跟電腦 R 鍵一樣）
   ab.onclick=()=>{if(A==null){A=vid.currentTime;ab.textContent='🔁 A '+fm(A)+' → 按終點';ab.classList.add('acc')}else if(Bt==null){if(vid.currentTime<=A+0.3){toast('終點要在起點後面');return}Bt=vid.currentTime;ab.textContent='🔁 '+fm(A)+'–'+fm(Bt)+' ✕';vid.currentTime=A;vid.play().catch(()=>{})}else{A=Bt=null;ab.textContent='🔁 A-B';ab.classList.remove('acc')}};
   vid.addEventListener('timeupdate',()=>{if(A!=null&&Bt!=null&&vid.currentTime>=Bt){vid.currentTime=A}})}
  $$('[data-fs]',v).forEach(b=>b.onclick=()=>{try{vid.pause();vid.currentTime=Math.max(0,Math.min((vid.duration||1e9)-0.01,vid.currentTime+(+b.dataset.fs)/(+(F.f&&F.f.fps)||30)))}catch(e){}});   // V0.3.68 ◀▶ 一格一格看（跟電腦 D／G 一樣）
  vid.play().catch(()=>{});return v}
/* ================= 影片上左右滑動快轉／倒退（照 TikLive：滑得快、滑得長＝跳得遠，慢慢滑＝細調，放開才跳；一次最多＝設定「左右滑動一次最多」，預設 10 分鐘） ================= */
function swMax(){const v=LS.get('swipeMax',600);return +v||0}
function swFmtMax(m){return m>=60?(m/60)+' 分鐘':m+' 秒'}
function vbSwipe(st,vid){if(!st||!vid)return;let g=null;const box=$('.swp',st);
  st.addEventListener('pointerdown',e=>{const max=swMax();if(!max||!vid.duration||e.button>0)return;
    const r=st.getBoundingClientRect();if(e.clientY>r.bottom-56)return;                       /* 最下面是播放器自己的進度列，不搶 */
    g={id:e.pointerId,x0:e.clientX,y0:e.clientY,x:e.clientX,t:performance.now(),base:vid.currentTime,acc:0,on:false,max,play:!vid.paused}});
  st.addEventListener('pointermove',e=>{if(!g||e.pointerId!==g.id)return;const dx=e.clientX-g.x0,dy=e.clientY-g.y0;
    if(!g.on){if(Math.abs(dy)>14&&Math.abs(dy)>Math.abs(dx)){g=null;return}if(Math.abs(dx)<14||Math.abs(dx)<Math.abs(dy)*1.3)return;
      g.on=true;try{st.setPointerCapture(e.pointerId)}catch(x){}g.x=e.clientX;g.t=performance.now();box.style.display='block';try{vid.pause()}catch(x){}}
    const now=performance.now(),ddx=e.clientX-g.x,dt=Math.max(8,now-g.t);g.x=e.clientX;g.t=now;
    const W=Math.max(200,st.getBoundingClientRect().width),sp=Math.abs(ddx)/dt,kk=Math.min(1,Math.max(0.12,(sp-0.05)/1.3));   /* 慢＝細、快＝遠 */
    g.acc=Math.max(-g.max,Math.min(g.max,g.acc+ddx/W*g.max*1.6*kk));
    const dur=vid.duration||0,tgt=Math.max(0,Math.min(Math.max(0,dur-0.5),g.base+g.acc)),d=tgt-g.base,a=Math.abs(Math.round(d));
    $('b',box).textContent=(d<0?'⏪ −':'⏩ +')+(a>=60?Math.floor(a/60)+':'+String(a%60).padStart(2,'0'):a+' 秒');$('small',box).textContent=fmtT(tgt)+' / '+fmtT(dur);
    $('u',box).style.width=Math.round(Math.abs(g.acc)/g.max*100)+'%';
    if(now-(g.ls||0)>150&&!vid.seeking){g.ls=now;try{if(vid.fastSeek)vid.fastSeek(tgt);else vid.currentTime=tgt}catch(x){}}   /* 拖著不放：畫面跟著走 */
    e.preventDefault()});
  st.addEventListener('pointerup',e=>{if(!g||e.pointerId!==g.id)return;const was=g;g=null;if(!was.on)return;box.style.display='none';st._swiped=performance.now();
    if(vid.duration)vid.currentTime=Math.max(0,Math.min(vid.duration-0.5,was.base+was.acc));if(was.play)vid.play().catch(()=>{})});
  st.addEventListener('pointercancel',()=>{if(g&&g.on){box.style.display='none';if(g.play)vid.play().catch(()=>{})}g=null});
  st.addEventListener('click',e=>{if(performance.now()-(st._swiped||0)<350){e.stopPropagation();e.preventDefault()}},true)}
function playList(R,i){R=R.filter(r=>r&&r.th_state!==undefined);if(!R.length)return toast('清單是空的');if(i>=R.length)return toast('▶ 連播播完了');const f=R[i];   // V0.2.90 ▶ 連播
  const v=vbox(`▶ ${i+1}／${R.length}　${f.name}`,U('/api/video',{id:f.id}),0,i+1<R.length?'<button class="pill" data-pnext>⏭ 下一部</button>':'');bmBar(v,f.id);
  const vid=$('video',v);let gone=false;const next=()=>{if(gone)return;gone=true;playList(R,i+1)};vid.addEventListener('ended',()=>setTimeout(next,600));const nb=$('[data-pnext]',v);if(nb)nb.onclick=next}
async function fileHist(f){const j=await api(U('/api/new',{a:'hist',id:f.id}));if(!j.ok)return;const d=document.createElement('div');d.className='sheet';   // V0.2.98 📜
  d.innerHTML=`<div><div class="row"><h3 class="grow" style="margin:0">📜 ${esc(f.name)}</h3><button class="pill" data-x>✕</button></div>${(j.rows||[]).map(h=>`<div class="si"><small class="mu">${h.t?new Date(h.t*1000).toLocaleString():''}</small><br><b>${esc(h.what)}</b>${h.detail?'<br><small style="word-break:break-all">'+esc(h.detail)+'</small>':''}</div>`).join('')||'<div class="mu">還沒有紀錄</div>'}</div>`;
  document.body.appendChild(d);const close=layer(d);$('[data-x]',d).onclick=()=>close()}
async function bmBar(v,fid){if(!(S.state&&S.state.lab&&S.state.lab.bookmarks)||!fid)return;const vid=$('video',v);if(!vid)return;   // V0.2.41 🔖 時間書籤
  const bar=document.createElement('div');bar.className='row';bar.style.cssText='flex-wrap:wrap;gap:4px;margin-top:6px';$('.vw',v).appendChild(bar);
  const dur=(F.f&&F.f.id===fid&&F.f.dur)||((S.rows||[]).find(r=>r.id===fid)||{}).dur||0;   // V0.2.79 書籤位置條
  const paint=L=>{bar.innerHTML=(dur&&(L||[]).length?`<div style="position:relative;width:100%;height:12px;background:rgba(127,127,127,.25);border-radius:6px">${L.map(([t,n])=>`<i data-bt="${t}" title="${esc(n||'')}" style="position:absolute;top:0;left:calc(${(t/dur*100).toFixed(2)}% - 5px);width:10px;height:12px;background:#ffc94d;border-radius:3px;cursor:pointer"></i>`).join('')}</div>`:'')+`<button class="pill acc" data-bma>🔖 加在這裡</button><button class="pill" data-bmc title="加書籤，順便剪這裡前 5 秒～後 10 秒">✂ 剪這裡</button>`+(L||[]).map(([t,n])=>`<button class="pill" data-bt="${t}">▶ ${fmtT(t)}${n?' '+esc(n):''}</button><button class="pill er" data-bd="${t}" style="padding:2px 6px">✕</button>`).join('')};
  let j={};try{j=await api(U('/api/new',{a:'bm',id:fid}),undefined,{quiet:true})}catch(e){}paint(j.rows);
  bar.onclick=async e=>{{const c=e.target.closest('[data-bmc]');if(c){e.stopPropagation();const t=vid.currentTime||0;await api('/api/new',{a:'bm_add',id:fid,t,note:'✂'});const r=await api('/api/new',{a:'bm_clip',id:fid,t,before:5,after:10});toast(r.ok?`✂ ${fmtT(Math.max(0,t-5))}～${fmtT(t+10)} 排進初剪了`:(r.message||'沒排進去'));try{const jj=await api(U('/api/new',{a:'bm',id:fid}),undefined,{quiet:true});paint(jj.rows)}catch(x){}return}}   // V0.4.19 ✂ 剪這裡
  const b=e.target.closest('[data-bma],[data-bt],[data-bd]');if(!b)return;e.stopPropagation();
    if(b.dataset.bt!==undefined){vid.currentTime=+b.dataset.bt;vid.play().catch(()=>{});return}
    if(b.dataset.bd!==undefined){const r=await api('/api/new',{a:'bm_del',id:fid,t:+b.dataset.bd});if(r.ok)paint(r.rows);return}
    const t=vid.currentTime||0;const n=prompt(`🔖 ${fmtT(t)} 的說明（可以留空）`,'');if(n===null)return;const r=await api('/api/new',{a:'bm_add',id:fid,t,note:n});if(r.ok){paint(r.rows);toast('🔖 '+fmtT(t))}else toast(r.message||'沒加成')}}
function snapBtn(v,fid){const vid=$('video',v);if(!vid)return;const b=document.createElement('button');b.className='pill';b.textContent='📷 截圖';b.style.margin='6px 6px 0 0';$('.vw',v).appendChild(b);   // V0.3.34 跟電腦 Ctrl+E 一樣
  b.onclick=async e=>{e.stopPropagation();const r=await api('/api/new',{a:'snap',id:fid,t:vid.currentTime||0});toast(r.message||'',5000)}}
function scnBtns(v,f){if(!labOn('scenes'))return;const vid=$('video',v);if(!vid)return;   // V0.3.37 🎬 上／下一個換場景
  api(U('/api/new',{a:'scenes',id:f.id}),undefined,{quiet:true}).then(j=>{const L=((j&&j.rows)||[]).map(b=>b*(f.th_step||2)).sort((a,b)=>a-b);if(!L.length||!document.body.contains(v))return;
    const w=document.createElement('span');w.innerHTML='<button class="pill" data-sp>⏮ 上一個場景</button><button class="pill" data-sn>下一個場景 ⏭</button>';w.style.cssText='display:inline-flex;gap:6px;margin:6px 6px 0 0';$('.vw',v).appendChild(w);
    const go=d=>{const c=vid.currentTime||0;const t=d>0?L.find(x=>x>c+1):[...L].reverse().find(x=>x<c-2);if(t==null)return toast('🎬 沒有了',1000);vid.currentTime=t;toast('🎬 '+fmtT(t),900)};
    $('[data-sp]',w).onclick=e=>{e.stopPropagation();go(-1)};$('[data-sn]',w).onclick=e=>{e.stopPropagation();go(1)}}).catch(()=>{})}
function play(f,t){const v=vbox(f.name,U('/api/video',{id:f.id}),t);bmBar(v,f.id);scnBtns(v,f);snapBtn(v,f.id);
  if(S.state&&S.state.lab&&S.state.lab.resume){const vid=$('video',v);let last=t||0,cur=t||0;vid.addEventListener('timeupdate',()=>{if(vid.currentSrc&&vid.readyState>0)cur=vid.currentTime});const save=()=>{const t=cur;if(Math.abs(t-last)<3)return;last=t;f.last_pos=t;api('/api/new',{a:'pos',id:f.id,t},{quiet:true}).then(r=>{if(r&&r.ok)f.last_pos=r.t}).catch(()=>{})};   // V0.2.71 ⏯ 續播
    vid.addEventListener('timeupdate',()=>{if(Date.now()-(vid._ps||0)>10000){vid._ps=Date.now();save()}});vid.addEventListener('pause',save);
    const mo=new MutationObserver(()=>{if(!document.body.contains(v)){try{save()}catch(e){}mo.disconnect()}});mo.observe(document.body,{childList:true})}if(f.playable===false)$('.vw',v).insertAdjacentHTML('afterbegin','<p class="mu" style="color:#fff">這個格式手機可能播不了（例如 AVI、FLV、MPEG-2）；轉成 MP4 後就可以。</p>')}
function preview(i){const f=F.f;if(!f)return;const t=i*F.gs;const v=vbox(`${fmtT(t)}　${f.name}`,U('/api/video',{id:f.id}),Math.max(0,t-2),`<button class="pill" data-psel>${F.sel.has(i)?'✔ 已選取':'選取這張'}</button>${(F.sc||[]).length?'<button class="pill" data-pscn>🎬 選這整個場景</button>':''}`);bmBar(v,f.id);snapBtn(v,f.id);
  {const sb=$('[data-pscn]',v);if(sb)sb.onclick=()=>{const {m,n}=tileCount(),b=i*m,C=(F.sc||[]).slice().sort((x,y)=>x-y),a=Math.max(0,...C.filter(x=>x<=b)),z=Math.min(f.th_n||0,...C.filter(x=>x>b));let k=0;for(let j=Math.floor(a/m);j<=Math.min(n-1,Math.ceil(z/m)-1);j++){if(!F.sel.has(j)){F.sel.add(j);k++}}drawSel();cutBar();toast(`🎬 選了這個場景（${k} 格）`)}}   // V0.3.10
  const b=$('[data-psel]',v);b.onclick=()=>{const on=!F.sel.has(i);on?F.sel.add(i):F.sel.delete(i);b.textContent=on?'✔ 已選取':'選取這張';drawSel();cutBar()}}
function playOut(id,name){vbox('✂ '+name,U('/api/video',{id,out:name}),0)}
async function playAt(fid,t){const j=await api(U('/api/file',{id:fid}));if(j.ok)play(j.file,Math.max(0,t-2))}

// ---------------------------------------------------------------- 🗂 分級（一部一部看預覽圖，分 S／A／E／F，分完自動下一部）
async function viewRv(){const gen=S.gen;
  V().innerHTML=`<div class="sh">🗂 分級：還沒分級的影片，一部一部看預覽圖、按 S／A／E／F，分完自動跳下一部</div>
   <div class="panel"><div class="row"><span class="grow">範圍：<b>📁 ${esc(S.folder?S.folder.split(/[\\/]/).filter(Boolean).pop():'全部影片')}</b>　排序：<b>${esc((SORTS.find(x=>x[0]===S.sort)||['',''])[1])}</b></span><button class="pill" onclick="location.hash='fx'">換資料夾（檔案總管）</button></div>
   <div class="mu" id="rvn" style="margin:8px 0">讀取中…</div><div class="row"><button class="pill acc" id="rvgo" disabled>▶ 開始分級</button><button class="pill" id="rvrand" disabled>🎲 隨機順序</button></div></div>
   <div class="mu">S＝無條件保存　A＝保存　E＝觀察　F＝刪除　—＝跳過。分級中也可以點圖片選片段直接初剪；按返回鍵回到這裡。</div>`;
  const j=await api(U('/api/list',{folder:S.folder,flt:'nograde',sort:S.sort,sub:S.sub?1:0,off:0,lim:500}));if(gen!==S.gen||!j.ok||!$('#rvn'))return;
  const ids=(j.rows||[]).filter(r=>r.th_state===2).map(r=>r.id);$('#rvn').textContent=`還沒分級 ${j.total.toLocaleString()} 部（預覽圖好了的前 ${ids.length} 部先排進來）`;
  $('#rvgo').disabled=$('#rvrand').disabled=!ids.length;$('#rvgo').onclick=()=>openFile(ids[0],{review:{ids,i:0}});
  $('#rvrand').onclick=()=>{const a=ids.slice();for(let i=a.length-1;i>0;i--){const k=Math.floor(Math.random()*(i+1));[a[i],a[k]]=[a[k],a[i]]}openFile(a[0],{review:{ids:a,i:0}})}}

// ---------------------------------------------------------------- 👤 人物
const PP={q:'',hidden:false,named:false,sel:new Set(),selMode:false,iv:null};
function viewPpl(){
  V().innerHTML=`<div class="panel" id="fst"><div class="mu">讀取中…</div></div>
   <div class="tools"><input class="search" id="pq" placeholder="🔍 找名字" value="${esc(PP.q)}"><button class="pill" id="pnamed" style="height:40px">${PP.named?'✔ ':''}有名字的</button><button class="pill" id="psel" style="height:40px">☑ 多選</button></div>
   <div class="row" style="margin:6px 0"><span class="mu grow" id="pcnt"></span><button class="pill" id="phid">${PP.hidden?'✔ ':''}顯示隱藏的</button></div><div class="pgr" id="pgr"></div>
   <div class="mu" style="margin-top:10px">點一個人：看他出現的所有影片和時間點、幫他取名字。長按＝多選（合併成同一個人、隱藏）。</div>`;
  let qt;$('#pq').oninput=e=>{clearTimeout(qt);qt=setTimeout(()=>{PP.q=e.target.value.trim();loadPeople()},350)};
  $('#pnamed').onclick=()=>{PP.named=!PP.named;viewPpl()};$('#phid').onclick=()=>{PP.hidden=!PP.hidden;viewPpl()};$('#psel').onclick=()=>pSel(!PP.selMode);
  faceStatus();loadPeople();clearInterval(PP.iv);PP.iv=setInterval(()=>{if(!$('#fst')){clearInterval(PP.iv);return}if(!document.hidden)faceStatus()},4000)}
async function faceStatus(){const el=$('#fst');if(!el)return;let j;try{j=await api('/api/faces',undefined,{quiet:true})}catch(e){return}if(!j.ok||!$('#fst')){if(j.message)el.innerHTML=`<div class="mu">${esc(j.message)}</div>`;return}const s=j.st;const pc=s.total?Math.round(s.done*100/s.total):0;
  el.innerHTML=`<div class="row"><b class="grow">${s.running?'<span style="color:var(--green)">● 人臉分類跑中</span>':s.state==='error'?'<span style="color:var(--red)">● 人臉分類出錯了</span>':'<span style="color:var(--sub)">● 人臉分類沒在跑</span>'}</b>
   ${s.running?'<button class="pill wa" data-fa="stop">⏹ 停止</button>':'<button class="pill acc" data-fa="start">▶ 開始</button><button class="pill" data-fa="recluster">🔁 重新分群</button>'}<button class="pill" data-fa="cfg">⚙</button></div>
   <div class="mu" style="margin-top:6px">影片 ${(s.done||0).toLocaleString()}／${(s.total||0).toLocaleString()}（${pc}%）· ${s.people||0} 個人（有名字 ${s.named||0}）</div>
   <div class="pg" style="margin:6px 0"><i style="width:${pc}%"></i></div><div class="mu">${s.running&&s.eta?'還要約 '+eta(s.eta)+' · ':''}${esc(s.provider||'')}${s.msg?' · '+esc(String(s.msg).slice(0,90)):''}${s.err?` · <span style="color:var(--red)">${esc(String(s.err).slice(0,120))}</span>`:''}</div>`;
  el.onclick=e=>{const b=e.target.closest('[data-fa]');if(!b)return;const a=b.dataset.fa;if(a==='cfg'){S.scat='faces';location.hash='set';return}faceCtl(a)};
  if(PP._wasRun&&!s.running)loadPeople();PP._wasRun=s.running}
async function faceCtl(a){const j=await api('/api/faces',{a});toast(j.message||'');setTimeout(faceStatus,800)}
async function loadPeople(){const j=await api(U('/api/people',{q:PP.q,hidden:PP.hidden?1:0}));if(!j.ok||!$('#pgr'))return;
  let L=j.people||[];if(PP.named)L=L.filter(p=>p.name);
  $('#pcnt').textContent=j.total?`${L.length} 個人${PP.named?'（有名字的）':''}`:'還沒有結果：按上面「▶ 開始」（第一次要先在電腦的 👤 人物 → ⚙ 設定 檢查環境、安裝套件）';
  $('#pgr').innerHTML=L.map(p=>`<div class="pc2 ${p.name?'':'un'} ${p.hidden?'hid':''} ${PP.sel.has(p.id)?'sel':''}" data-p="${p.id}"><div class="fav" style="${faceCSS(p.face)}"></div><b>${esc(p.name||'未命名 #'+p.id)}</b><small>${p.n_files} 部 · ${p.n_faces} 張${p.auto_cat?' · 📦':''}</small></div>`).join('');
  $$('#pgr .pc2').forEach(c=>{let lp=null,fired=false;c.addEventListener('pointerdown',e=>{if(e.pointerType==='mouse')return;fired=false;clearTimeout(lp);lp=setTimeout(()=>{fired=true;vib();if(!PP.selMode)pSel(true);PP.sel.add(+c.dataset.p);c.classList.add('sel');pBar()},550)});
    c.addEventListener('pointerup',()=>clearTimeout(lp));c.addEventListener('pointercancel',()=>clearTimeout(lp));c.oncontextmenu=e=>e.preventDefault();
    c.onclick=()=>{if(fired){fired=false;return}const id=+c.dataset.p;if(PP.selMode){PP.sel.has(id)?PP.sel.delete(id):PP.sel.add(id);c.classList.toggle('sel');pBar()}else location.hash='person/'+id}})}
let PSELC=null;
function pSel(on){if(on===PP.selMode)return;if(on){PP.selMode=true;const close=fb=>{if(!PP.selMode)return Promise.resolve();PP.selMode=false;PSELC=null;PP.sel.clear();$$('#pgr .pc2.sel').forEach(c=>c.classList.remove('sel'));pBar();return fb===true?Promise.resolve():bkDone(close)};PSELC=close;bkPush(close)}else if(PSELC)PSELC();pBar();const b=$('#psel');if(b)b.classList.toggle('on',PP.selMode)}
function pBar(){let b=$('#pbar');if(!PP.selMode){b&&b.remove();return}if(!b){b=document.createElement('div');b.id='pbar';b.className='vgAct';document.body.appendChild(b)}
  b.innerHTML=`<span class="mu" style="flex:none">已選 <b>${PP.sel.size}</b> 個</span><button class="pill acc" onclick="pMerge()">🔗 合併成同一個人</button><button class="pill" onclick="pHide()">🙈 隱藏</button><button class="pill" onclick="pSel(false)">結束</button>`}
async function pMerge(){const ids=[...PP.sel];if(ids.length<2)return toast('至少選 2 個');const all=await api(U('/api/people',{hidden:1}));const P=(all.people||[]).filter(p=>ids.includes(p.id));if(!P.length)return;
  const tgt=(P.find(p=>p.name)||P.slice().sort((a,b)=>b.n_faces-a.n_faces)[0]);if(!confirm(`合併成「${tgt.name||'未命名 #'+tgt.id}」？（${ids.length} 群 → 1 個人）`))return;
  const j=await api('/api/person',{a:'merge',id:tgt.id,ids:ids.filter(x=>x!==tgt.id)});toast(j.message||'');S.people=null;pSel(false);loadPeople()}
async function pHide(){for(const id of PP.sel)await api('/api/person',{a:'hide',id,v:1});toast('已隱藏（「顯示隱藏的」可以找回來）');pSel(false);loadPeople()}
async function viewPerson(id){const gen=S.gen;
  V().innerHTML='<div class="empty">讀取中…</div>';const j=await api(U('/api/person',{id}));if(gen!==S.gen)return;if(!j.ok){V().innerHTML=`<div class="tlh"><button class="back" onclick="history.back()">‹</button><b>人物</b></div><div class="empty">${esc(j.message||'找不到')}</div>`;return}
  const p=j.person;const nm=p.name||'未命名 #'+p.id;const sel=new Set();
  V().innerHTML=`<div class="tlh"><button class="back" onclick="history.back()">‹</button><div class="fav" style="width:46px;height:46px;${faceCSS(p.samples&&p.samples[0])}"></div><b class="grow">${esc(nm)}</b><span class="mu">${p.files.length} 部 · ${p.n_faces} 張臉</span></div>
   <div class="panel"><div class="tools"><input class="search" id="pnm" placeholder="幫這個人取名字（之後新影片長得像就自動套用）" value="${esc(p.name||'')}"><button class="pill acc" id="pnms" style="height:40px">存</button></div>
    <div class="row" style="margin-top:10px"><label class="tg"><input type="checkbox" id="pac" ${p.auto_cat?'checked':''}><i></i></label><span class="grow">新影片自動歸到分類資料夾「${esc(p.name||'名字')}」</span></div>
    <div class="row" style="margin-top:8px"><button class="pill" id="pflt">📁 檔案總管只看他</button><button class="pill" id="pcat">📦 現在歸類他的影片</button><button class="pill" id="phide">${p.hidden?'🙉 取消隱藏':'🙈 隱藏'}</button></div></div>
   <div class="sh">臉（點選認錯的 → 不是他）<span class="grow"></span><button class="pill er" id="pnot" disabled>🚫 不是他</button></div><div class="fstrip" id="pfs">${(p.samples||[]).map(f=>`<div class="fav" data-f="${f.id}" style="${faceCSS(f)}" title="${fmtT(f.t)}"></div>`).join('')}</div>
   <div class="sh">出現的影片（點時間＝從那裡播放）</div><div class="panel" id="pfl">${p.files.map(f=>`<div class="pfile" data-fid="${f.file_id}"><div class="th2" style="${f.face?tileCSS(f.file_id,f.face.k,f.th_cols||10,f.th_rows||10):''}"></div><div class="grow"><b style="word-break:break-all">${esc(f.name)}</b>
    <div class="mu">${f.faces} 次 · ${f.dur?fmtT(f.dur):'—'} · ${fmtB(f.size)}${f.grade?' · '+f.grade:''}${f.arch?' · 📦'+esc(f.arch):''}</div><div class="tchips">${f.times.slice(0,40).map(t=>`<button data-t="${t}">${fmtT(t)}</button>`).join('')}${f.times.length>40?`<span class="mu">…還有 ${f.times.length-40} 個</span>`:''}</div>
    <div class="row" style="margin-top:5px"><button class="pill" data-open>開啟</button><button class="pill" data-rm>這部不是他</button></div></div></div>`).join('')||'<div class="empty">沒有</div>'}</div>`;
  $('#pnms').onclick=async()=>{const r=await api('/api/person',{a:'rename',id:p.id,name:$('#pnm').value.trim()});toast(r.message||(r.ok?'✔ 已儲存':''));S.people=null;if(r.id&&r.id!==p.id)location.replace('#person/'+r.id);else viewPerson(p.id)};
  $('#pnm').onkeydown=e=>{if(e.key==='Enter')$('#pnms').click()};
  $('#pac').onchange=async e=>{if(e.target.checked&&!p.name){toast('先取名字');e.target.checked=false;return}if(e.target.checked&&!confirm(`之後找到「${p.name}」的影片會自動搬到分類資料夾「${p.name}」（操作紀錄可以搬回）。確定？`)){e.target.checked=false;return}
    const r=await api('/api/person',{a:'auto_cat',id:p.id,v:e.target.checked});toast(r.ok?'✔ 已儲存':(r.message||'沒存到'))};
  $('#pcat').onclick=async()=>{if(!p.name)return toast('先取名字');if(!confirm(`把「${p.name}」的影片搬到分類資料夾「${p.name}」？（操作紀錄可以搬回）`))return;const r=await api('/api/person',{a:'apply_cat',id:p.id});toast(r.message||'')};
  $('#phide').onclick=async()=>{await api('/api/person',{a:'hide',id:p.id,v:!p.hidden});viewPerson(p.id)};
  $('#pflt').onclick=()=>{S.flt='person:'+p.id;S.folder='';saveView();S.people=null;location.hash='fx'};
  $('#pfs').onclick=e=>{const f=e.target.closest('[data-f]');if(!f)return;const i=+f.dataset.f;sel.has(i)?sel.delete(i):sel.add(i);f.classList.toggle('sel');$('#pnot').disabled=!sel.size;$('#pnot').textContent=sel.size?`🚫 不是他（${sel.size}）`:'🚫 不是他'};
  $('#pnot').onclick=async()=>{const r=await api('/api/person',{a:'not_me',id:p.id,faces:[...sel]});toast(r.message||'');viewPerson(p.id)};
  $('#pfl').onclick=async e=>{const row=e.target.closest('.pfile');if(!row)return;const fid=+row.dataset.fid;const t=e.target.closest('[data-t]');
    if(t){playAt(fid,+t.dataset.t);return}if(e.target.closest('[data-open]')){openFile(fid);return}
    if(e.target.closest('[data-rm]')){if(!confirm('這部不是他？（拿掉這部裡被算成他的臉）'))return;const r=await api('/api/person',{a:'rm_file',id:p.id,file_id:fid});toast(r.message||'');viewPerson(p.id)}}}

// ---------------------------------------------------------------- 工具（照 TikLive：卡片）
const TOOLS=[['重複與相似',[['dupes','🔍','找重複的影片','大小一樣、或長度一樣大小差不多'],['sim','🧬','找畫面相似的','看預覽圖比對：轉過檔、縮小、重複下載都找得到'],['like','🎯','跟某一部相似的','從影片頁「⋯」進來']]],
  ['整理',[['rand','🎲','隨機抽一部沒看過的','不知道從哪部開始'],['stats','📊','整理成果統計','省了多少空間、每天分級幾部'],['health','🩺','影片庫健康檢查','壞掉、超短、沒畫面的']]],
  ['🆕 新功能',[['report','📈','分級報表','今天／7 天分級、剪輯、省下的空間、14 天長條圖'],['cre','👥','依作者／主播','從檔名猜作者：每個人幾部、分級了多少'],['sched','🕑','背景工作時段','轉檔、預覽圖…只在幾點到幾點做'],['csv','📤','清單匯出 CSV','檔案總管目前的資料夾＋篩選，存成 Excel 表格'],['space','💽','硬碟空間地圖','每顆硬碟 S／A／E／F／未分級 各佔多少、還剩多少'],['empty','🧹','空資料夾清理','找出一個檔都沒有的資料夾，勾選刪掉'],['week','📆','每週回顧','這 7 天分了幾部（跟前 7 天比）、上傳、剪輯、省下的空間'],['unplug','🔌','拔硬碟前看一下','每顆硬碟現在有沒有在讀寫，✅ 才拔'],['bmall','🔖','所有時間書籤','每部影片標的書籤一次列出，一按從那裡開始播'],['spr','⏱','分級衝刺','倒數 10～45 分鐘專心分級，看分了幾部、有沒有破紀錄'],['upb','📋','上傳看板','還沒傳 → 排隊中 → 今天傳好的，一按排進複製'],['upold','🧺','清理上傳資料夾','上傳資料夾裡放很久的複本丟到資源回收筒'],['mon','📅','依月份','每個月幾部、分級了多少，點一下只看那個月'],['pcs','🖥','硬碟在哪台電腦','每顆硬碟的紀錄最後是哪台電腦寫的'],['rule','⚡','規則分級','還沒分級的，用條件一次標好（可預覽、可復原）'],['flow','🚀','建議的新流程','怎麼把這些新功能串起來用（一步一步）'],['find','⌘','快速找','打幾個字找影片、資料夾、功能（跟電腦 Ctrl+K 一樣）'],['fprog','📂','各資料夾分級進度','哪個資料夾還有最多可以審的，點了直接去'],['chk','🩺','新功能自我檢查','資料庫、設定、上傳資料夾有沒有問題']]],
  ['電腦',[['b2','🧠','AI 大腦 2.0','照片＋影片一起找，每個資料夾自己勾照片／影片；跟跳舞輪流用顯示卡（上面橘色 🧠 AI 就是這個）'],['b2lab','🧪','AI 大腦分析','用同一個測試資料夾，把每個模型都跑一遍，比誰找得準、誰跑得快'],['dance','💃','跳舞精華','螢幕錄影交給 AI 看，找出跳舞的段落，剪成只剩跳舞的精華版（跟 TikLive 同一套 AI，自己電腦跑）'],['ddash','📊','跳舞精華儀表板','3060 轉 480p、傳給 4080、AI 在看：各有多少、多快、預計多久（看完的不算）'],['gpu2','🎮','兩張顯示卡','電腦裝了第二張顯示卡時，哪件事用哪張；只有一張時不用理它'],['hz','🩺','主程式順不順','開程式、更新、關程式各花幾秒；手機請求要等多久；記憶體 24 小時有沒有一直長大'],['heat','🌡','過熱保護','顯示卡、CPU、主機板到幾度就先停轉檔（保護電腦，跟調度無關）'],['disp','🚦','效能調度','這台的 SortCut 每個功能在做什麼、多快、還剩多少；右上角 🚦 打開三台電腦、四套軟體的全貌（只能看）'],['who','📟','誰在用 CPU／GPU','AI 大腦、跳舞、轉 480p、轉檔、預覽圖…每一件一張卡：現在用了整台幾 % 的 CPU、顯示卡幾 %，沒在用就是 0'],['portal','📱','其他手機入口（工作／私人…）','再開幾個乾淨的手機網頁：自己的網址和 PIN，只看得到一個資料夾（照片、影片、文件、3D 照月份排）'],['ig','📥','IG 整理','各顆硬碟裡 IG 下載的照片、影片，依帳號收成一個資料夾、分年份、改成看得懂的日期檔名；帳號做成小卡、分 S／A 級'],['xfer','🚛','穩定搬檔（排隊、不卡硬碟）','左邊拉要搬的、右邊選目標，按開始就排進清單；同一顆硬碟一筆一筆、不同硬碟同時傳；硬碟塞住自動降速'],['explore','🗺','檔案總覽','像 Everything 搜尋＋哪個資料夾最大、能省多少；長按資料夾 → 轉檔'],['conv','🔁','轉檔工作區','非 MP4、H.264 → H.265；轉檔中／轉檔完成／刪原檔'],['h265','🗜','H265 總覽','轉檔瘦身：省了多少、還有多少能轉（原本在左上角）'],['learn','📈','滾動式參數','🎯 自動轉檔累積的經驗：每一類用哪種方式、CQ、抽查'],['ops','📒','操作紀錄','30 天：搬到哪、原本叫什麼，可以搬回'],['log','📜','LOG','錯誤、警告、背景工作'],['upd','🆕','版本與更新','上傳更新包，電腦熱更新']]]];
const ADV=['b2','b2lab','ig','dance','portal','xfer'];   // V0.7.17 🧩 進階功能：這幾個＋「🆕 新功能」整組收進一格
function advKeys(){const K=[...ADV];TOOLS.forEach(([g,L])=>{if(g.startsWith('🆕'))L.forEach(x=>K.push(x[0]))});return K}
const TLAB={unplug:'unplug_check',bmall:'bookmarks',week:'weekly',spr:'sprint',upb:'copy_to',upold:'copy_to',find:'cmdk',fprog:'folder_prog',rule:'rules',report:'report',cre:'creators',sched:'bg_sched',csv:'list_csv',space:'space_map',empty:'empty_dirs',mon:'months',pcs:'pc_overview'};   // V0.2.53 🆕 工具對應的實驗開關
function labOn(k){return !!(S.state&&S.state.lab&&S.state.lab[k])}
function toolName(k){if(k==='adv')return '🧩 進階功能';for(const [,L] of TOOLS)for(const x of L)if(x[0]===k)return x[1]+' '+x[2];return '工具'}
function pinRow(){const el=$('#pinr');if(!el)return;const P=LS.get('pinTools',[])||[];if(!P.length){el.innerHTML='';return}   // V0.4.11 📌 釘選的工具放檔案總管上面
  const M={};TOOLS.forEach(g=>g[1].forEach(x=>M[x[0]]=x));const L=P.filter(k=>M[k]);
  el.innerHTML=L.map(k=>`<button class="pill" data-pin="${k}" title="${esc(M[k][2])}" style="height:40px">${M[k][1]}<span class="pint"> ${esc(M[k][2])}</span></button>`).join('');   // V0.5.84 跟搜尋同一列
  el.onclick=e=>{const b=e.target.closest('[data-pin]');if(b){e.stopPropagation();location.hash='tool/'+b.dataset.pin}}}
async function quickRow(){if(!labOn('views')&&!labOn('recent_dirs')&&!labOn('copy_to'))return;const host=$('#tbgS');if(!host)return;
  const [a,b]=await Promise.all([labOn('views')?api(U('/api/new',{a:'views'}),undefined,{quiet:true}).catch(()=>({})):{},(labOn('recent_dirs')||labOn('copy_to'))?api(U('/api/new',{a:'recent'}),undefined,{quiet:true}).catch(()=>({})):{}]);
  const V=(a.views||[]).slice(-6).reverse(),R=labOn('recent_dirs')?(b.rows||[]).slice(0,6):[],LF=labOn('recent_dirs')?b.last:null,UL=labOn('copy_to')?(b.up_left||0):0,UP=labOn('copy_to')?(b.unpub||0):0;if(!V.length&&!R.length&&!LF&&!UL&&!UP||!$('#tbgS'))return;const nm=p=>p.split(/[\\/]/).filter(Boolean).pop()||p;
  host.insertAdjacentHTML('afterend',`<div class="chips" id="qrow" style="margin:6px 0">${UP?`<button class="pill" data-qp="1" style="border-color:#3fd0c9">⬜ 還沒發佈 ${UP.toLocaleString()} 部</button>`:''}${UL?`<button class="pill" data-qu="1" style="border-color:#4dd68a">📤 還沒上傳 ${UL.toLocaleString()} 部</button>`:''}${LF?`<button class="pill ok" data-ql="${LF.id}">⏯ 繼續：${esc(LF.name.slice(0,18))}</button>`:''}${V.map((v,i)=>`<button class="pill acc" data-qv="${i}">⭐ ${esc(v.name)}</button>`).join('')}${R.map(p=>`<button class="pill" data-qr="${esc(p)}">🕘 ${esc(nm(p))}</button>`).join('')}</div>`);
  $('#qrow').onclick=e=>{if(e.target.closest('[data-qp]')){e.stopPropagation();S.folder='';S.flt='notpub';S.q='';S.sort='up_t';S.sub=true;S.dur='';S.res='';saveView();location.hash='fx';return}if(e.target.closest('[data-qu]')){e.stopPropagation();S.folder='';S.flt='notup';S.q='';S.sort='grade';S.sub=true;S.dur='';S.res='';saveView();location.hash='fx';return}const lf=e.target.closest('[data-ql]');if(lf){e.stopPropagation();openFile(+lf.dataset.ql);return}const v=e.target.closest('[data-qv]'),r=e.target.closest('[data-qr]');if(v){const x=V[+v.dataset.qv];S.folder=x.folder||'';S.flt=x.flt||'all';S.q=x.q||'';S.sort=x.sort||'name';S.sub=x.sub!==false;S.dur=x.dur||'';S.res=x.res||''}else if(r){S.folder=r.dataset.qr}else return;e.stopPropagation();saveView();location.hash='fx'}}
function viewTools(){
  const TT=topTools(6);
  V().innerHTML=`<div class="tbgS" id="tbgS">🖥 後台狀態讀取中…</div>${TT.length?`<div class="tgh">⭐ 最近常用</div><div class="chips" style="margin:2px 0 8px">${TT.map(x=>`<button class="pill" onclick="location.hash='tool/${x[0]}'" style="height:40px">${x[1]} ${esc(x[2])}</button>`).join('')}</div>`:''}${LS.get('tour5','')?'':`<div class="si" id="tour5" style="border:1px solid #2f9bff;border-radius:10px;margin:6px 0;display:block"><div>🗂 <b>FileCompare 合併進來了</b>（取代「審核」，👤 人物拿掉）：照下面 ①～⑥ 從上往下做；下面一排「🗂 整理」就是原本的 FileCompare。</div><small>兩邊不會同時大量讀同一顆硬碟、同一部影片不會兩邊都轉。舊電腦的整理紀錄要在電腦上按「📥 匯入舊 FileCompare 資料」。</small><div class="row" style="margin-top:6px"><button class="pill" onclick="LS.set('tour5','1');this.closest('#tour5').remove()">知道了</button></div></div>`}<div class="tgh">🧭 工作流程</div><div class="wsGrid"><a class="wsCard" href="/fc/?go=vc" style="text-decoration:none;border-top:3px solid #2f9bff"><i>①</i><b>檔案管理</b><small>16 格快速分類</small></a><a class="wsCard" href="#fx" style="text-decoration:none;border-top:3px solid #4dc9ff"><i>②</i><b>檔案剪輯</b><small>每 10 秒一張・初剪</small></a><a class="wsCard" href="#tool/conv" style="text-decoration:none;border-top:3px solid #f0ad4e"><i>③</i><b>畫質降容量</b><small>轉 H.265・SSIM</small></a><a class="wsCard" href="/fc/?go=tool:hl" style="text-decoration:none;border-top:3px solid #ff6b6b"><i>④</i><b>壞檔・隔離區</b><small>損毀檢查・修復</small></a><a class="wsCard" href="/fc/?go=tool:dup" style="text-decoration:none;border-top:3px solid #b48cff"><i>⑤</i><b>重複檔案</b><small>指紋・最佳解</small></a><a class="wsCard" href="/fc/?go=tool:sim" style="text-decoration:none;border-top:3px solid #ff7eb6"><i>⑥</i><b>照片分類</b><small>相似・日期・地圖</small></a></div><div class="chips" style="margin:6px 0"><button class="pill acc" onclick="location.hash='tool/explore'">🗺 檔案總覽：哪個資料夾最大・能省多少</button><button class="pill" onclick="S.folder='';S.flt='bad';S.q='';S.sub=true;saveView();location.hash='fx'">⚠ ④ SortCut 讀不了的影片</button></div>`+(LS.get('tourSeen','')!=='0.4.00'&&LS.get('tour5','')?`<div class="si" id="tour" style="border:1px solid var(--vline);border-radius:10px;margin:6px 0;display:block"><div>🎉 <b>SortCut 0.4</b>：新功能都在下面，全部預設關著。</div><small>暗的卡片按一下就打開；長按卡片可以釘到檔案總管上面。</small><div class="row" style="margin-top:6px"><button class="pill acc" data-tour="go">去 實驗功能</button><button class="pill" data-tour="x">知道了</button></div></div>`:'')+(labOn('phone_notify')&&window.Notification&&Notification.permission==='default'?`<button class="pill acc" id="ntfy" style="width:100%;margin:6px 0">🔔 允許手機通知（切到別的 App 時也提醒）</button>`:'')+(window.Notification&&Notification.permission==='granted'?`<button class="pill${LS.get('ntfQ',false)?' acc':''}" id="ntfQ" style="width:100%;margin:4px 0">🌙 勿擾 23:00～7:00：${LS.get('ntfQ',false)?'開（半夜不跳系統通知）':'關'}</button>`:'')+`<div class="row" style="gap:6px;margin:6px 0"><input id="tlq" class="ssearch grow" placeholder="🔍 找工具" style="min-width:0">${(window.SpeechRecognition||window.webkitSpeechRecognition)?'<button class="pill" id="tlMic" title="用說的：「暫停搬檔」「繼續搬檔」「找狗狗」「打開穩定搬檔」">🎤</button>':''}</div>`+`<div class="wsGrid" style="margin:6px 0"><button class="wsCard" data-tl="adv" style="border-top:3px solid #b48cff;grid-column:1/-1"><i>🧩</i><b>進階功能</b><small>🧠 AI 找照片・🚛 穩定搬檔・🔁 兩邊比對・🚚 多步搬硬碟・🆕 新功能 ${advKeys().length-ADV.length} 個（${advKeys().map(k=>toolName(k).split(' ').slice(1).join(' ')).join('、')}）</small></button></div>`+TOOLS.filter(g=>!g[0].startsWith('🆕')).map(([g,L])=>[g,L.filter(x=>!ADV.includes(x[0]))]).filter(([g,L])=>L.length).map(([g,L])=>{const col=g.startsWith('🆕')&&L.length>8&&!LS.get('toolsAll',false);   // V0.6.70 🆕 新功能先列 6 個，其他收起來（按一下展開，會記住）
    return `<div class="tgh">${g}</div><div class="wsGrid${col?' tcol':''}">${L.map(([k,ic,t,sub],i)=>{const off=TLAB[k]&&!labOn(TLAB[k]);return `<button class="wsCard${col&&i>=6?' tmore':''}" data-tl="${k}"${off?' data-off="1" style="opacity:.55"':''}><i>${ic}</i><b>${t}</b><small>${sub}${off?'<br>（還沒打開・按一下打開）':''}</small></button>`}).join('')}${col?`<button class="wsCard tmoreB" onclick="LS.set('toolsAll',true);this.parentNode.classList.remove('tcol')"><i>▾</i><b>其他 ${L.length-6} 個</b><small>按一下全部列出來（會記住）</small></button>`:''}</div>`}).join('')+
   `<div class="tgh">其他</div><div class="wsGrid"><button class="wsCard" data-tl="cover"><i>🏠</i><b>電腦切到封面</b><small>隱私：電腦畫面不留影片內容</small></button><button class="wsCard" data-tl="logout"><i>🚪</i><b>登出這支手機</b><small>下次要重新輸入 PIN</small></button></div>`;
  {const mb=$('#tlMic');if(mb)mb.onclick=()=>voiceCmd(mb)}
  {const q=$('#tlq');if(q)q.oninput=()=>{const k=q.value.trim().toLowerCase();V().classList.toggle('tq',!!k);$$('.wsCard').forEach(c=>{c.style.display=!k||c.textContent.toLowerCase().includes(k)?'':'none'});$$('.tgh').forEach(h=>{const g=h.nextElementSibling;h.style.display=g&&[...g.children].some(c=>c.style.display!=='none')?'':'none'})}}   // V0.3.87 🔍 找工具
  V().oncontextmenu=e=>{const c=e.target.closest('.wsCard[data-tl]');if(!c)return;e.preventDefault();const k=c.dataset.tl;if(['cover','logout'].includes(k))return;let P=LS.get('pinTools',[])||[];   // V0.4.11 長按＝釘到檔案總管上面
    if(P.includes(k)){P=P.filter(x=>x!==k);toast('📌 取消釘選')}else{P=[...P,k].slice(-8);toast('📌 釘到檔案總管上面了（再長按一次取消）')}LS.set('pinTools',P);$$('.wsCard[data-tl]').forEach(x=>x.classList.toggle('pinned',P.includes(x.dataset.tl)))};
  {let lt=null,lp=false;V().addEventListener('touchstart',e=>{const c=e.target.closest('.wsCard[data-tl]');if(!c)return;lp=false;lt=setTimeout(()=>{lp=true;V().oncontextmenu({target:c,preventDefault(){}});try{navigator.vibrate&&navigator.vibrate(30)}catch(x){}},600)},{passive:true});   // V0.4.12 iPhone 長按也能釘
   ['touchend','touchmove','touchcancel'].forEach(ev=>V().addEventListener(ev,()=>{clearTimeout(lt)},{passive:true}));V().addEventListener('click',e=>{if(lp&&e.target.closest('.wsCard')){e.stopPropagation();e.preventDefault();lp=false}},true)}
  setTimeout(()=>{const P=LS.get('pinTools',[])||[];$$('.wsCard[data-tl]').forEach(x=>x.classList.toggle('pinned',P.includes(x.dataset.tl)))},0);
  V().onclick=async e=>{const tb_=e.target.closest('[data-tour]');if(tb_){LS.set('tourSeen','0.4.00');$('#tour')&&$('#tour').remove();if(tb_.dataset.tour==='go'){S.scat='lab';location.hash='set'}return}if(e.target.closest('#ntfQ')){const v=!LS.get('ntfQ',false);LS.set('ntfQ',v);const q=e.target.closest('#ntfQ');q.classList.toggle('acc',v);q.textContent='🌙 勿擾 23:00～7:00：'+(v?'開（半夜不跳系統通知）':'關');return}if(e.target.closest('#ntfy')){try{const p=await Notification.requestPermission();toast(p==='granted'?'🔔 好了':'沒有允許（可以到手機設定改）');e.target.closest('#ntfy').remove()}catch(x){}return}const b=e.target.closest('[data-tl]');if(b){const k=b.dataset.tl;if(b.dataset.off){const r=await api('/api/settings',{k:'lab:'+TLAB[k],v:true});if(!r.ok)return toast(r.message||'沒打開');if(S.state&&S.state.lab)S.state.lab[TLAB[k]]=true;toast('🧪 已打開（設定 → 實驗功能 可以關）')}if(k==='cover')return ctl('cover');if(k==='logout')return logout();if(k==='rand')return rnd();location.hash='tool/'+k;return}if(e.target.closest('#tbgS'))sysPopOpen('bg');if(e.target.closest('#tgoal'))location.hash='tool/conv'};
  quickRow();weekBanner();wnBanner();cardLive();   // V0.3.05 ⭐🕘 一按就去
  tbgPaint()}
async function tAdv(){const tb=$('#tb');const M={};TOOLS.forEach(g=>g[1].forEach(x=>M[x[0]]=x));   // V0.7.17 🧩 進階功能：一格一格的入口
  const card=k=>{const x=M[k];if(!x)return '';const off=TLAB[k]&&!labOn(TLAB[k]);return `<button class="wsCard" data-tl="${k}"${off?' data-off="1" style="opacity:.55"':''}><i>${x[1]}</i><b>${x[2]}</b><small>${x[3]}${off?'<br>（還沒打開・按一下打開）':''}</small></button>`};
  const G=[['🧠 AI',['b2','b2lab']],['📥 照片整理',['ig','dance','ddash']],['📱 手機入口',['portal']],['🚛 搬檔',ADV.filter(k=>!['b2','b2lab','ig','portal','ddash'].includes(k))],...TOOLS.filter(g=>g[0].startsWith('🆕')).map(([g,L])=>[g,L.map(x=>x[0])])];
  tb.innerHTML=`<div class="mu" style="margin:2px 0 8px">比較少用、或是新加的功能都在這裡；點一格進去。</div>`+G.map(([g,L])=>`<div class="tgh">${g}</div><div class="wsGrid">${L.map(card).join('')}</div>`).join('');
  tb.onclick=async e=>{const b=e.target.closest('[data-tl]');if(!b)return;const k=b.dataset.tl;if(b.dataset.off){const r=await api('/api/settings',{k:'lab:'+TLAB[k],v:true});if(!r.ok)return toast(r.message||'沒打開');if(S.state&&S.state.lab)S.state.lab[TLAB[k]]=true;toast('🧪 已打開（設定 → 實驗功能 可以關）')}location.hash='tool/'+k};
  cardLive()}
const aiQ={io:null,q:[],n:0,max:6};   // V0.7.35 縮圖自己排隊載（最多同時 6 張、只載看得到的）：滑很快也不會一片黑
function aiPump(){while(aiQ.n<aiQ.max&&aiQ.q.length){const im=aiQ.q.shift();if(!im.isConnected||im.src||!im.dataset.src)continue;aiQ.n++;const done=()=>{aiQ.n--;aiPump()};
  im.onload=done;im.onerror=()=>{done();if(!im.dataset.r){im.dataset.r=1;setTimeout(()=>{im.removeAttribute('src');aiQ.q.unshift(im);aiPump()},800)}else aiBad(im)};im.src=im.dataset.src}}
function aiObserve(root){if(!window.IntersectionObserver){(root||document).querySelectorAll('img[data-src]').forEach(im=>{im.src=im.dataset.src});return}
  if(!aiQ.io)aiQ.io=new IntersectionObserver(es=>{es.forEach(e=>{const im=e.target;if(e.isIntersecting){if(!im.src){aiQ.q.push(im);}}else{const i=aiQ.q.indexOf(im);if(i>=0)aiQ.q.splice(i,1)}});aiPump()},{rootMargin:'500px'});
  (root||document).querySelectorAll('.aiG img[data-src]').forEach(im=>{if(!im.dataset.ob){im.dataset.ob=1;aiQ.io.observe(im)}})}
function aiBad(im){const d=document.createElement('div');d.style.cssText='display:flex;align-items:center;justify-content:center;height:100%;font-size:11px;padding:4px;word-break:break-all;background:#2228;text-align:center';d.textContent='🖼 '+(im.dataset.n||'')+'　讀不到';im.replaceWith(d)}   // V0.7.34 縮圖讀不到：寫檔名，不要空白
function voiceCmd(btn){   // V0.7.26 🎤 手機語音指令：暫停／繼續搬檔、找照片、打開工具
  const SR=window.SpeechRecognition||window.webkitSpeechRecognition;if(!SR)return toast('這個瀏覽器不能用語音');const r=new SR();r.lang='zh-TW';r.interimResults=false;if(btn)btn.textContent='🔴';
  r.onend=()=>{if(btn)btn.textContent='🎤'};r.onerror=e=>toast('沒聽到：'+e.error);
  r.onresult=async ev=>{const t=(ev.results[0][0].transcript||'').replace(/[。，,.!！?？\s]/g,'');toast('🎤 '+t);
    if(/暫停|停一下/.test(t)&&/搬/.test(t)){const j=await api('/api/xfer',{a:'ctl',op:'pause_all'});return toast(j.message||'⏸')}
    if(/繼續|開始/.test(t)&&/搬/.test(t)){const j=await api('/api/xfer',{a:'ctl',op:'resume_all'});return toast(j.message||'▶')}
    const m=t.match(/^(?:幫我)?(?:找|搜尋|搜|查)(?:一下)?(.+)$/);if(m){LS.set('b2F',{kind:'',folder:'',q:m[1].replace(/的照片$|照片$|的影片$|影片$/,'')});location.hash='tool/b2';return}
    const k=t.replace(/^(?:打開|開啟|去|到)/,'');const q=$('#tlq');if(q){q.value=k;q.oninput&&q.oninput()}
    const C=[...document.querySelectorAll('.wsCard')].filter(c=>c.style.display!=='none'&&c.textContent.includes(k));if(k&&C.length===1)C[0].click()};
  r.start()}
function feedPlay(L,i,X){if(!L.length)return toast('沒有可以播的');i=Math.max(0,Math.min(L.length-1,i||0));const sec=s=>{s=Math.round(+s||0);return s>=3600?`${Math.floor(s/3600)}:${String(Math.floor(s%3600/60)).padStart(2,'0')}:${String(s%60).padStart(2,'0')}`:`${Math.floor(s/60)}:${String(s%60).padStart(2,'0')}`};const K=r=>X.key(r);   // V0.8.78 主播清單的連播播放器（同一套手感），抽成共用：X＝{key,src,img,start,title,thumb,segs}   // V0.7.49 ▶ 連播：像 TikTok 一樣上下滑換下一支，左右拖快轉；下一支先偷偷載好
    let rate=gRate(),loop=!!LS.get('dnLoop',false),mu=true;try{const m_=JSON.parse(sessionStorage.getItem('dnMuS')||'null');if(m_&&Date.now()-m_.t<60000)mu=!!m_.mu}catch(_){}const d=document.createElement('div');const muK=()=>{try{sessionStorage.setItem('dnMuS',JSON.stringify({mu,t:Date.now()}))}catch(_){}};const muT=setInterval(()=>{if(!d.isConnected)return clearInterval(muT);muK()},3000);   // V0.8.14 關掉播放器 1 分鐘內再開別支：照剛才的聲音狀態；超過 1 分鐘才變回靜音
    d.style.cssText='position:fixed;inset:0;z-index:99000;background:#000;touch-action:none;user-select:none;-webkit-user-select:none';
    const snT=setInterval(()=>{if(!d.isConnected)return clearInterval(snT);if(!X.seen)return clearInterval(snT);const r=L[i];if(!r||r.sn)return;if(snT.k!==K(r)){snT.k=K(r);snT.t=Date.now();return}if(Date.now()-snT.t>800){r.sn=1;X.seen(r)}},1000);   /* V0.8.52 點開過（停在這支 1 秒）＝看過：主播清單的數字減一、下次連播就不放 */
    d.innerHTML=`<div id="fS" style="position:absolute;inset:0;overflow:hidden"><video playsinline data-rbtn="1" class="fOn" style="position:absolute;inset:0;width:100%;height:100%;object-fit:contain;transition:transform .25s"></video><video playsinline data-rbtn="1" muted preload="auto" style="position:absolute;inset:0;width:100%;height:100%;object-fit:contain;transform:translateY(100%);transition:transform .25s"></video>
      <div id="fM" style="position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);font-size:46px;pointer-events:none;opacity:0;transition:opacity .3s;text-shadow:0 2px 10px #000"></div></div>
      <style>#fSide button{display:block;width:52px;height:52px;margin:10px 0;border-radius:26px;border:none;background:#0007;color:#fff;font-size:24px;line-height:1}#fSide button.on{background:#ff7eb6}#fSide small{display:block;font-size:10px;margin-top:-2px}</style>
      <div id="fSide" style="position:absolute;right:10px;bottom:120px;z-index:2;text-align:center;${X.side?'':'display:none'}"><button data-fk="like" title="讚">👍<small>讚</small></button><button data-fk="fav" title="加到最愛">⭐<small>最愛</small></button><button data-fk="del" title="移到待刪除">🗑<small>刪除</small></button></div>
      <div style="position:absolute;top:0;left:0;right:0;padding:max(10px,env(safe-area-inset-top)) 10px 18px;background:linear-gradient(#000b,transparent);display:flex;gap:6px;align-items:center"><div id="fT" style="flex:1;min-width:0;font-size:12.5px;color:#fff;line-height:1.35;text-shadow:0 1px 3px #000"></div><button class="pill" data-fx>✕</button></div>
      <div id="fBot" style="position:absolute;bottom:0;left:0;right:0;padding:6px 10px max(10px,env(safe-area-inset-bottom));background:#000">
        <div id="fCF" style="position:relative;height:${LS.get('dnCF',true)?'118px':'0'};overflow:hidden;margin-bottom:4px;transition:height .2s"></div>
        <div id="fBar" style="position:relative;height:22px;cursor:pointer"><div style="position:absolute;left:0;right:0;top:9px;height:4px;background:#fff3;border-radius:2px"></div><div id="fPg" style="position:absolute;left:0;top:9px;height:4px;background:#ff7eb6;border-radius:2px;width:0"></div></div>
        <style>#fCt .pill{padding:6px 9px;font-size:13px}</style><div class="row" id="fCt" style="gap:4px;align-items:center;color:#fff;font-size:12px;flex-wrap:nowrap"><span id="fTm" style="min-width:74px">0:00 / 0:00</span><span class="grow"></span>
          <button class="pill" data-fm title="聲音">${mu?'🔇':'🔊'}</button><button class="pill" data-fr data-rlab>${fmtR(rate)}</button><button class="pill${loop?' acc':''}" data-fl title="這支重複播（不自動下一支）">🔁</button>${X.segs?`<button class="pill" data-fo title="跳到下一個符合的片段">⏭ 片段</button>`:''}<a class="pill" id="fD" style="text-decoration:none;color:inherit">⬇</a><button class="pill" data-fn="-1">▲</button><button class="pill" data-fn="1">▼</button><button class="pill${LS.get('dnCF',true)?' acc':''}" data-fcf title="下面的縮圖列（像相簿一樣，點哪張就跳過去）">🎞</button></div>
        <div class="mu" style="font-size:11px;text-align:center;margin-top:4px">上下滑＝換一支・左右拖＝快轉／倒退・點一下＝暫停</div></div>`;
    document.body.appendChild(d);const close=layer(d);const S_=$('#fS',d);let A=S_.children[0],B=S_.children[1];
    const fit=()=>{const h=$('#fBot',d).offsetHeight;S_.style.bottom=h+'px'};fit();setTimeout(fit,300);addEventListener('resize',fit);   // V0.7.89 畫面不要被下面的播放列擋到：影片只放在播放列上面
    const cur=()=>A,show=m=>{const e=$('#fM',d);e.textContent=m;e.style.opacity=1;clearTimeout(show.t);show.t=setTimeout(()=>e.style.opacity=0,600)};
    const load=(v,r,auto)=>{if(X.img&&X.img(r)){v.removeAttribute('src');v.poster=X.src(r);try{v.load()}catch(_){}return}v.removeAttribute('poster');v.src=X.src(r);const s0=+(X.start&&X.start(r))||0;if(s0)v.addEventListener('loadedmetadata',()=>{try{v.currentTime=s0}catch(_){}},{once:true});v.playbackRate=rate;v.muted=!auto||mu;if(auto)v.play().catch(()=>{})};
    const pre=()=>{const n=L[i+1];if(n&&B.dataset.k!==K(n)){B.dataset.k=K(n);load(B,n,false);B.pause()}};
    const info=()=>{const r=L[i];$('#fT',d).innerHTML=X.title(r,i,L);cf();$('[data-fk="like"]',d).classList.toggle('on',!!r.like);$('[data-fk="fav"]',d).classList.toggle('on',!!r.fav);const a=$('#fD',d);a.href=X.src(r);a.download=(X.name?X.name(r):String(K(r))).split(/[\\/]/).pop()};
    const cf=()=>{const el=$('#fCF',d);if(!el||!LS.get('dnCF',true))return;const W=el.clientWidth||innerWidth,cw=70,K=Math.max(3,Math.min(8,Math.floor(W/2/48)));let h='';   // V0.8.29 相簿式縮圖列：正在播的在中間最上面，兩邊一層一層疊下去；左＝比較新
      for(let k=-K;k<=K;k++){const j=i+k,r=L[j];if(!r)continue;const a=Math.abs(k),x=W/2-cw/2+k*(a?Math.max(30,58-a*3):0)+(k?Math.sign(k)*22:0),sc=a?Math.max(.55,.86-a*.05):1;
        h+=`<div data-fj="${j}" style="position:absolute;left:${x}px;top:${a?8+a*2:0}px;width:${cw}px;height:${Math.round(cw*1.5)}px;transform:scale(${sc});transform-origin:center top;z-index:${50-a};border-radius:8px;overflow:hidden;background:#222;cursor:pointer;box-shadow:0 2px 8px #000c;${a?`filter:brightness(${Math.max(.45,.85-a*.06)})`:'outline:2px solid #ff7eb6'};transition:left .25s,transform .25s"><img loading="lazy" src="${X.thumb(r)}" onerror="this.remove()" style="width:100%;height:100%;object-fit:cover;display:block"><span style="position:absolute;left:0;right:0;bottom:0;background:#000a;color:#fff;font-size:9.5px;padding:1px 3px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">${esc(X.cap?X.cap(r):(r.who||''))}</span></div>`}
      el.innerHTML=h};
    const go=(n)=>{const j=i+n;if(!L[j]){show(n>0?'最後一支了':'第一支');return}const old=A;i=j;
      if(n===1&&B.dataset.k===K(L[i])){A=B;B=old}else{load(old,L[i],true);info();pre();return}
      old.style.transition=A.style.transition='transform .25s';A.style.transform='translateY(0)';old.style.transform='translateY(-100%)';
      try{old.pause()}catch(_){};A.muted=mu;if(!(X.img&&X.img(L[i]))){try{A.currentTime=+(X.start&&X.start(L[i]))||0}catch(_){}A.playbackRate=rate;A.play().catch(()=>{})}
      setTimeout(()=>{old.style.transition='none';old.style.transform='translateY(100%)';old.removeAttribute('data-k');pre()},300);info()};
    [S_.children[0],S_.children[1]].forEach(v=>{v.addEventListener('timeupdate',()=>{if(v!==A)return;const t=v.currentTime,dd=v.duration||0;$('#fPg',d).style.width=(dd?t/dd*100:0)+'%';$('#fTm',d).textContent=`${sec(t)} / ${sec(dd)}`});
      v.addEventListener('ended',()=>{if(v!==A)return;if(loop){v.currentTime=0;v.play().catch(()=>{})}else go(1)})});
    A.dataset.k=K(L[i]);load(A,L[i],true);info();setTimeout(pre,800);
    let sx=0,sy=0,st0=0,mode='',moved=false;
    /* V0.8.57 左右拖＝順順地快轉：時間跟著手走（緩進緩出），拖越快畫面越模糊；放開後像空拍機一樣再滑一下、慢慢停住才接著播 */
    const PH={on:false,tgt:0,pos:0,v:0,lt:0,hx:[],wasP:false,raf:0,rel:false};
    const phStep=ts=>{const dt=Math.min(0.05,PH.lt?(ts-PH.lt)/1000:0.016);PH.lt=ts;const dd=A.duration||0;
      if(PH.rel){PH.tgt+=PH.v*dt;PH.v*=Math.exp(-dt/0.16)}
      PH.tgt=Math.max(0,Math.min(dd?dd-0.2:0,PH.tgt));const k=1-Math.exp(-dt/0.07),np=PH.pos+(PH.tgt-PH.pos)*k,sp=Math.abs(np-PH.pos)/Math.max(dt,0.001);PH.pos=np;
      if(Math.abs((A.currentTime||0)-PH.pos)>0.04){try{if(A.fastSeek&&sp>8)A.fastSeek(PH.pos);else A.currentTime=PH.pos}catch(_){}}
      A.style.filter=sp>1.5?`blur(${Math.min(3.5,sp*0.12).toFixed(2)}px) brightness(1.04)`:'';
      const del=PH.pos-st0;show(`${del>=0?'⏩':'⏪'} ${del>=0?'+':'−'}${sec(Math.abs(del))}・${sec(PH.pos)}`);
      if(PH.rel&&Math.abs(PH.v)<0.3&&Math.abs(PH.tgt-PH.pos)<0.03){PH.on=false;PH.rel=false;A.style.filter='';if(!PH.wasP)A.play().catch(()=>{});return}
      PH.raf=requestAnimationFrame(phStep)};
    const phStart=()=>{if(PH.on)return;PH.on=true;PH.rel=false;PH.wasP=A.paused;try{A.pause()}catch(_){}PH.pos=PH.tgt=A.currentTime||0;PH.v=0;PH.lt=0;PH.hx=[];cancelAnimationFrame(PH.raf);PH.raf=requestAnimationFrame(phStep)};
    S_.addEventListener('pointerdown',e=>{sx=e.clientX;sy=e.clientY;st0=A.currentTime||0;mode='';moved=false});
    S_.addEventListener('pointercancel',()=>{if(PH.on&&!PH.rel){PH.v=0;PH.rel=true}mode=''});
    S_.addEventListener('pointermove',e=>{if(e.buttons===0&&e.pointerType==='mouse')return;const dx=e.clientX-sx,dy=e.clientY-sy;
      if(!mode&&Math.hypot(dx,dy)>12)mode=Math.abs(dx)>Math.abs(dy)?'x':'y';
      if(mode==='x'){moved=true;const dd=A.duration||0;if(dd){phStart();PH.tgt=Math.max(0,Math.min(dd-0.2,st0+dx/innerWidth*Math.min(120,dd)));const n_=performance.now();PH.hx.push([n_,PH.tgt]);PH.hx=PH.hx.filter(h=>n_-h[0]<120)}}
      else if(mode==='y'){moved=true;A.style.transition='none';A.style.transform=`translateY(${dy*0.6}px)`}});
    S_.addEventListener('pointerup',e=>{const dy=e.clientY-sy;if(mode==='x'&&PH.on){const h=PH.hx;PH.v=h.length>1?(h[h.length-1][1]-h[0][1])/Math.max(0.03,(h[h.length-1][0]-h[0][0])/1000):0;PH.v=Math.max(-90,Math.min(90,PH.v));PH.rel=true;mode='';return}
      if(mode==='y'){A.style.transition='transform .25s';A.style.transform='translateY(0)';if(Math.abs(dy)>70)go(dy<0?1:-1)}
      else if(!moved){if(A.paused){A.play().catch(()=>{});show('▶')}else{A.pause();show('⏸')}}mode=''});
    $('#fBar',d).onclick=e=>{const r=e.currentTarget.getBoundingClientRect(),dd=A.duration||0;if(dd)A.currentTime=(e.clientX-r.left)/r.width*dd};
    const kb=e=>{if(!document.body.contains(d))return document.removeEventListener('keydown',kb);if(e.key==='ArrowDown')go(1);else if(e.key==='ArrowUp')go(-1);else if(e.key==='ArrowRight')A.currentTime+=5;else if(e.key==='ArrowLeft')A.currentTime-=5;else if(e.key===' '){e.preventDefault();A.paused?A.play():A.pause()}else if(e.key==='Escape')close()};document.addEventListener('keydown',kb);
    d.addEventListener('wheel',e=>{if(Math.abs(e.deltaY)>40&&!d._w){d._w=1;go(e.deltaY>0?1:-1);setTimeout(()=>d._w=0,500)}},{passive:true});
    d.onclick=async e=>{const b=e.target.closest('[data-fx],[data-fm],[data-fr],[data-fl],[data-fo],[data-fn],[data-fk],[data-fj],[data-fcf]');if(!b)return;const D=b.dataset;
      if(D.fj!=null){const j=+D.fj;if(j!==i)go(j-i);return}
      if(D.fcf!=null){const on=!LS.get('dnCF',true);LS.set('dnCF',on);b.classList.toggle('acc',on);$('#fCF',d).style.height=on?'118px':'0';setTimeout(()=>{fit();cf()},250);return}
      if(D.fm!=null){mu=!mu;muK();A.muted=mu;if(!mu)A.play().catch(()=>{});b.textContent=mu?'🔇':'🔊';show(mu?'🔇':'🔊');return}
      if(D.fk&&X.mark){X.mark(D.fk,L[i],b,{show,close,go:n_=>go(n_)});return}
      if(D.fx!=null){[A,B].forEach(v=>{try{v.pause();v.removeAttribute('src');v.load()}catch(_){}});return close()}
      if(D.fr!=null){ratePick();const t_=setInterval(()=>{if(!d.isConnected||!document.getElementById('rateBox')){clearInterval(t_);rate=gRate()}},500);return}
      if(D.fl!=null){loop=!loop;LS.set('dnLoop',loop);b.classList.toggle('acc',loop);return}
      if(D.fo!=null){const S=(X.segs&&X.segs(L[i]))||[];if(!S.length)return show('沒有片段');const t=A.currentTime||0;const nx=S.find(s=>s[0]>t+1)||S[0];A.currentTime=nx[0];A.play().catch(()=>{});show(`⏭ ${sec(nx[0])}–${sec(nx[1])}`);return}
      if(D.fn)go(+D.fn)}}
async function tDDash(){const tb=$('#tb');let T=null;const N=n=>(+n||0).toLocaleString();   // V0.8.95 📊 跳舞精華儀表板
  const hm=t=>{t=Math.max(0,Math.round(+t||0));const d_=Math.floor(t/86400),h=Math.floor(t%86400/3600),m=Math.floor(t%3600/60);return d_?`${d_} 天 ${h} 小時`:h?`${h} 小時 ${m} 分`:m?`${m} 分`:`${t} 秒`};
  const fin=t=>{if(!t)return'';const x=new Date(Date.now()+t*1000),n=new Date();return (x.toDateString()===n.toDateString()?'今天 ':`${x.getMonth()+1}/${x.getDate()} `)+String(x.getHours()).padStart(2,'0')+':'+String(x.getMinutes()).padStart(2,'0')};
  const mbs=b=>b>=1048576?(b/1048576).toFixed(1)+' MB/s':b>0?Math.round(b/1024)+' KB/s':'0';
  const card=(ic,ti,big,sub,col)=>`<div style="border:1px solid ${col||'var(--vline,#3a414d)'};border-radius:14px;padding:10px 12px;background:#8881;min-width:0"><div class="mu" style="font-size:12px">${ic} ${ti}</div><div style="font-size:24px;font-weight:800;margin:2px 0;color:${col||'inherit'}">${big}</div><div class="mu" style="font-size:12px;line-height:1.45">${sub||''}</div></div>`;
  tb.innerHTML=`<div class="row" style="gap:8px;align-items:center;margin:4px 0 8px"><button class="pill" onclick="location.hash='tool/dance'">← 跳舞精華</button><span class="grow"></span><span id="ddT" class="mu" style="font-size:11px"></span></div><div id="ddB"></div>`;
  tb.onclick=async e=>{if(!e.target.closest('[data-bb]'))return;if(!confirm('把「_待查壞檔」裡的搬回原本的位置、再看一次？\n真的壞掉的，看完會再搬回去。'))return;const r=await api('/api/dance',{a:'badback'});if(r&&r.message)toast(r.message,5000);draw()};
  async function draw(){if(!$('#ddB'))return clearInterval(T);const D=await api('/api/dance',{a:'dash'},{quiet:1}).catch(()=>null);if(!D||!D.ok||!$('#ddB'))return;
    const g='display:grid;grid-template-columns:repeat(auto-fill,minmax(160px,1fr));gap:8px;margin:6px 0 12px';const H=D.helpers||[];
    const flow=[
      card('🎬','還沒看完（總共）',N(D.left.n)+' 支',`${D.left.gb} GB`),
      card('⏳',`${esc(D.me)} 還沒轉 480p`,N(D.rest.n)+' 支',`${D.rest.gb} GB${D.rest.eta?`<br>⏱ 再 ${hm(D.rest.eta)}（${fin(D.rest.eta)}）轉完`:''}${D.px_on?'':'<br>（沒在轉 480p：直接傳原檔）'}`),
      card('🔵','轉 480p 中',N(D.conv.n)+' 支',`${D.conv.n?'平均 '+D.conv.pct+'%<br>':''}速度 ${D.conv.mbps} MB/s 原片・每小時 ${D.conv.per_h} 支${D.conv.free!=null?`<br>💽 硬碟剩 ${D.conv.free} GB`:''}${D.pxgb!=null?`・480p 暫存共 ${D.pxgb} GB`:''}${D.sq?`<br><span style="color:#ffc94d">🐢 最近 1 小時有 ${D.sq} 分鐘被壓速度</span>`:''}${D.conv.msg?'<br>'+esc(D.conv.msg):''}`,'#5aa9ff'),
      card('📦','轉好、還沒傳',N(D.ready.n)+' 支',`480p ${D.ready.gb} GB（原片 ${D.ready.src_gb} GB）${D.pxall?'<br>全部先轉好模式':'<br>只先轉 50 支'}`),
      card('📤','已交給幫手',N(D.given.n)+' 支','傳輸中＋在幫手那邊排隊＋在看')];
    const hs=H.map(h=>{const dl=h.dl||{},pc=dl.z?Math.round(dl.got*100/dl.z):0;return `<div style="border:1px solid ${h.bulk_ok?'#ff9f43':'var(--vline,#3a414d)'};border-radius:14px;padding:10px 12px;margin:6px 0">
      <div class="row" style="gap:6px;align-items:center"><b class="grow" style="font-size:15px">${h.on?'🟢':'⚪'} ${esc(h.name)}</b><span style="font-size:12px;color:${h.bulk_ok?'#ff9f43':'inherit'}">${h.bulk_ok?'🚚 大量傳輸・不限速':`🐢 平常${h.up_lim?'・'+(h.up_lim/1048576).toFixed(1)+' MB/s':''}`}${h.ssid?'・📶 '+esc(h.ssid):''}</span></div>
      <div style="${g};margin:6px 0 0">
        ${card('⬇','正在傳',dl.on?'1 支':'0',dl.on?`${esc(dl.n||'')}<br>${pc}%・${mbs(dl.bps)}`:'沒在傳')}
        ${card('🗂','傳到了、排隊等 AI',N(Math.max(0,(h.held_n||0)-(h.scan_n||0)))+' 支',`存了 ${h.held_gb??'—'} GB${h.free_gb!=null?`・硬碟剩 ${Math.round(h.free_gb)} GB`:''}`)}
        ${card('🤖','AI 在看',N(h.scan_n)+' 支',`${h.x?`⚡ 整台 <b>${h.x}×</b>${h.win?`（最近 ${h.win===60?'1 小時':h.win+' 分'}）`:''}・${h.mb} MB/s`:'倍速還沒量出來'}<br>同時看 ${h.smart?'🧠 智能':N(h.par)+' 支'}`,'#7ee0a0')}
      </div>${h.bulk_msg?`<div style="font-size:12px;margin-top:4px;color:${h.bulk_ok?'#ff9f43':'#ffc94d'}">${esc(h.bulk_msg)}</div>`:''}</div>`}).join('')||'<div class="mu">還沒有幫手連上來</div>';
    const L=D.local;
    const U=D.use,us=U?`<div style="font-size:13px;margin-top:4px">🎮 顯示卡現在：💃 跳舞 <b>${Math.round(U.dance||0)}%</b>・🧠 AI 大腦 <b>${Math.round(U.b2||0)}%</b>・🔵 轉 480p <b>${Math.round(U.px||0)}%</b></div>`:'';
    $('#ddB').innerHTML=`<div style="border-radius:14px;padding:12px;background:linear-gradient(135deg,rgba(126,224,160,.14),rgba(90,169,255,.12));margin-bottom:10px">
        <div class="mu" style="font-size:12px">⚡ 全部一起（${esc(D.me)}${L.n?'＋本機 AI':''}＋幫手）</div>
        <div style="font-size:30px;font-weight:900">${D.ai.x?D.ai.x+'×':'—'}</div>
        <div style="font-size:13px">還剩約 <b>${D.ai.left_h} 小時</b>的片${D.ai.est?'（先用一般畫質估）':'（估）'}${D.ai.eta?`・⏱ 預計再 <b>${hm(D.ai.eta)}</b>（${fin(D.ai.eta)}）全部看完`:''}</div>
        ${us}<div class="mu" style="font-size:12px;margin-top:2px">${D.bulk&&D.bulk.on?`🚚 大量傳輸開著（幫手存到 ${D.bulk.gb} GB、Wi-Fi ${esc(D.bulk.ssid||'')}）`:'🐢 平常模式（幫手存 50 支、上傳下載限速）'}</div></div>
      <b>${esc(D.me)}：轉 480p</b><div style="${g}">${flow.join('')}</div>
      <b>${esc(D.me)}：本機 AI</b><div style="${g}">${card('🖥','本機 AI 在看',N(L.n)+' 支',L.n?`⚡ ${L.x??'—'}×・${L.mb??'—'} MB/s`:(L.on?'沒有在看':'「這台自己也算」關著'),'#7ee0a0')}</div>
      <b>幫手電腦</b>${hs}`;
    if(D.back)$('#ddB').insertAdjacentHTML('beforeend',`<div class="mu" style="margin-top:10px;font-size:13px">🔁 ${esc(D.back)}</div>`);
    if(D.badn)$('#ddB').insertAdjacentHTML('beforeend',`<div style="border:1px solid var(--vline,#3a414d);border-radius:14px;padding:10px 12px;margin-top:10px;font-size:13px">⚠ 「_待查壞檔」裡有 <b>${N(D.badn)}</b> 支。以前這台很忙的時候，慢的也會被當成壞檔。<div style="margin-top:6px"><button class="pill" data-bb>🔁 搬回去再看一次</button></div></div>`);
    $('#ddT').textContent='更新 '+new Date().toLocaleTimeString()}
  draw();T=setInterval(draw,3000)}
function fastH(f,inst){if(!f||!inst)return '';const c=f.cmp||{},t=c.t0?`（比過：原本 ${c.t0} 秒、加速版 ${c.t1} 秒，結果${c.same?'一樣':'不一樣'}）`:'';   // V0.9.04 ⚡ 跳舞 AI 加速版
  if(f.run)return `<span class="mu" style="font-size:12.5px;align-self:center">⚡ ${esc(f.msg)}</span>`;if(!f.have)return `<button class="pill" data-fast="get">⚡ 裝加速版（結果一樣、看得比較快）</button>${f.msg?`<span class="mu" style="font-size:12px;align-self:center">${esc(f.msg)}</span>`:''}`;
  return `<button class="pill${f.on&&!f.bad&&c.ok!==false?' acc':''}" data-fast="${f.on&&!f.bad&&c.ok!==false?'off':'on'}">⚡ 加速版：${f.bad?'跑不起來，先用原本的（按一下再試）':c.ok===false?'先用原本的'+t:f.on?'開'+(t||'（下一支先跟原本的比一次）'):'關'}</button>`}
async function tWho(){const tb=$('#tb');let T=null,built=false;   // V0.8.97 📟 誰在用 CPU／GPU：每件大工作一張卡，現在用了整台電腦幾 % 的 CPU、顯示卡幾 %（沒在用就是 0）
  const PC=v=>v==null?'—':(v>=9.95?Math.round(v):Math.round(v*10)/10)+'%',MB=m=>m>=1024?(m/1024).toFixed(1)+' GB':Math.round(m||0)+' MB',G3=c=>Math.max(c.gpu||0,c.enc||0,c.dec||0);
  const STT={use:['background:var(--wGood);border-color:var(--wGood)','正在用'],wait:['background:var(--wWarn);border-color:var(--wWarn)','有工作，這一刻沒在用'],idle:['background:transparent;border-color:var(--sub)','沒在用']},GO={b2:'tool/b2',dance:'tool/dance',px:'tool/ddash'};
  tb.innerHTML=`<style>
    .who{--wCpu:#338ced;--wGpu:#e76624;--wCpuT:rgba(51,140,237,.2);--wGpuT:rgba(231,102,36,.2);--wGood:#0aac23;--wWarn:#fbb315}
    html[data-mode=light] .who{--wCpu:#257de0;--wGpu:#f47230;--wCpuT:rgba(37,125,224,.16);--wGpuT:rgba(244,114,48,.18)}
    .whoK{display:grid;grid-template-columns:repeat(auto-fill,minmax(84px,1fr));gap:8px;margin:4px 0 12px;align-items:start}
    .whoK>div{border:1px solid var(--line);border-radius:12px;padding:8px 10px;background:var(--card);min-width:0}
    .whoK small{display:block;color:var(--sub);font-size:12px;white-space:nowrap}.whoK b{font-size:20px;font-weight:700;color:var(--strong);white-space:nowrap}.whoK b u{text-decoration:none;font-size:12px;font-weight:600;color:var(--sub)}
    .whoA{font-size:13.5px;line-height:1.6;margin:4px 0;overflow-wrap:anywhere}.whoA b{color:var(--strong)}
    .whoG{display:grid;grid-template-columns:repeat(auto-fill,minmax(290px,1fr));gap:10px;margin-top:10px}
    .whoC{border:1px solid var(--line);border-radius:14px;padding:12px;background:var(--card);min-width:0;display:flex;flex-direction:column}
    .whoC h4{margin:0;font-size:15px;color:var(--strong);display:flex;gap:8px;align-items:baseline;justify-content:space-between}
    .whoS{font-size:12px;font-weight:700;white-space:nowrap;color:var(--text)}.whoS i{display:inline-block;width:9px;height:9px;border-radius:50%;border:2px solid;margin-right:5px;vertical-align:-1px;box-sizing:border-box}
    .whoM{display:grid;grid-template-columns:38px 1fr 50px;gap:8px;align-items:center;margin-top:8px;font-size:13px}
    .whoM span{color:var(--sub)}.whoM b{text-align:right;color:var(--strong);font-variant-numeric:tabular-nums}
    .whoB{height:8px;border-radius:4px;overflow:hidden}.whoB i{display:block;height:100%;width:0;border-radius:0 4px 4px 0;transition:width .5s}
    .whoX{color:var(--sub);font-size:12px;margin-top:6px;line-height:1.5;overflow-wrap:anywhere;white-space:pre-line}
    .whoT{color:var(--text);font-size:13px;margin-top:8px;line-height:1.45;overflow-wrap:anywhere}
    .whoH{position:relative;margin-top:auto;padding-top:10px;height:50px;touch-action:pan-y}.whoH svg{display:block;width:100%;height:40px;overflow:visible}
    .whoH polyline{fill:none;stroke-width:2;stroke-linejoin:round;stroke-linecap:round;vector-effect:non-scaling-stroke}
    .whoTip{position:absolute;top:-6px;transform:translate(-50%,-100%);background:var(--head);border:1px solid var(--line2);border-radius:8px;padding:4px 8px;font-size:12px;white-space:nowrap;pointer-events:none;color:var(--text);z-index:5}
    .whoSw{display:inline-block;width:8px;height:8px;border-radius:2px;margin:0 4px 0 0;vertical-align:baseline}
    .whoTb{width:100%;border-collapse:collapse;font-size:12.5px;margin-top:8px}.whoTb th,.whoTb td{padding:5px 6px;border-bottom:1px solid var(--line);text-align:right;font-variant-numeric:tabular-nums}.whoTb th:first-child,.whoTb td:first-child,.whoTb td:last-child,.whoTb th:last-child{text-align:left}.whoTb th{color:var(--sub);font-weight:600}
  </style><div class="who" id="whoR">
    <div class="mu" style="font-size:12px;margin-top:2px;line-height:1.5">每張卡寫它現在用了「整台電腦」的幾 %，沒在用就是 0。GPU＝運算、編碼、解碼裡最高的那個。每 2 秒更新，只有開著這一頁才會量（平常不佔資源）。<span id="whoAt" style="white-space:nowrap"></span></div>
    <div id="whoA"></div><div class="mu" style="font-size:12px;margin-top:10px">整台電腦</div><div class="whoK" id="whoK"></div><div class="whoG" id="whoG"><div class="mu">量測中…（第一次要等幾秒）</div></div>
    <details style="margin-top:12px"><summary class="mu" style="cursor:pointer;font-size:13px">📋 用表格看同一份數字</summary><div style="overflow-x:auto"><table class="whoTb" id="whoTb"></table></div></details></div>`;
  const pts=(a,key)=>{const n=a.length,W=120,L=60;return a.map((v,i)=>`${((L-n+i)*W/(L-1)).toFixed(1)},${(38-Math.min(100,Math.max(0,v))*.36).toFixed(1)}`).join(' ')};
  function build(D){$('#whoG').innerHTML=D.cards.map(c=>`<div class="whoC" data-k="${c.k}"><h4><span>${esc(c.name)}</span><span class="whoS" data-s></span></h4>
      <div class="whoM"><span>CPU</span><div class="whoB" style="background:var(--wCpuT)"><i data-bc_ style="background:var(--wCpu)"></i></div><b data-vc></b></div>
      <div class="whoM"><span>GPU</span><div class="whoB" style="background:var(--wGpuT)"><i data-bg_ style="background:var(--wGpu)"></i></div><b data-vg></b></div>
      <div class="whoX" data-x></div><div class="whoT" data-t></div>
      <div class="whoH" data-h><svg viewBox="0 0 120 40" preserveAspectRatio="none" role="img"><line x1="0" y1="39" x2="120" y2="39" stroke="var(--grid)" stroke-width="1" vector-effect="non-scaling-stroke"/><line data-cx x1="0" y1="0" x2="0" y2="39" stroke="var(--sub)" stroke-width="1" vector-effect="non-scaling-stroke" style="display:none"/><polyline data-lc stroke="var(--wCpu)"/><polyline data-lg stroke="var(--wGpu)"/></svg></div>
      <div class="whoX" style="margin-top:4px;display:flex;gap:10px;align-items:center"><span><i class="whoSw" style="background:var(--wCpu)"></i>CPU</span><span><i class="whoSw" style="background:var(--wGpu)"></i>GPU</span><span class="grow">最近 2 分鐘</span>${GO[c.k]?`<a href="#${GO[c.k]}" style="color:inherit;text-decoration:underline;white-space:nowrap">打開這一頁 →</a>`:''}</div></div>`).join('');
    $('#whoG').querySelectorAll('[data-h]').forEach(h=>{const hide=()=>{const t=h.querySelector('.whoTip');if(t)t.remove();h.querySelector('[data-cx]').style.display='none'};
      h.addEventListener('pointermove',e=>{const H=h._h;if(!H||!H.cpu.length)return;const r=h.getBoundingClientRect(),n=H.cpu.length,L=60,fx=Math.min(1,Math.max(0,(e.clientX-r.left)/r.width)),i=Math.min(n-1,Math.max(0,Math.round(fx*(L-1))-(L-n)));
        const x=(L-n+i)/(L-1),ago=(n-1-i)*(h._ev||2);let t=h.querySelector('.whoTip');if(!t){t=document.createElement('div');t.className='whoTip';h.appendChild(t)}
        t.innerHTML=`${ago?ago+' 秒前':'現在'}　<i class="whoSw" style="background:var(--wCpu)"></i>CPU ${PC(H.cpu[i])}　<i class="whoSw" style="background:var(--wGpu)"></i>GPU ${PC(H.gpu[i])}`;t.style.left=Math.min(Math.max(x*100,22),78)+'%';
        const cx=h.querySelector('[data-cx]');cx.style.display='';cx.setAttribute('x1',x*120);cx.setAttribute('x2',x*120)});
      h.addEventListener('pointerleave',hide);h.addEventListener('pointercancel',hide)});built=true}
  function upd(D){const t=D.tot||{},K=[['CPU',PC(t.cpu)],['顯示卡',PC(t.gpu)],['編碼',PC(t.enc)],['解碼',PC(t.dec)],['顯卡記憶體',t.vram!=null?(t.vram/1024).toFixed(1)+(t.vram_t?`<u>／${Math.round(t.vram_t/1024)} GB</u>`:'<u> GB</u>'):'—'],['記憶體',t.ram!=null?t.ram+'%':'—'],['顯卡溫度',t.temp!=null?Math.round(t.temp)+'°':'—']];
    $('#whoK').innerHTML=K.map(([a,b])=>`<div><small>${a}</small><b>${b}</b></div>`).join('')+((t.gpus||[]).length>1?t.gpus.map(u=>`<div style="grid-column:span 2"><small>🎮 ${esc(u.short)}${u.disp?'（接螢幕）':''}</small><b>${PC(u.util)}<u> ${Math.round(u.temp)}°・${(u.mem/1024).toFixed(1)}／${Math.round(u.mem_t/1024)} GB</u></b></div>`).join(''):'');
    const top=(f,min)=>D.cards.filter(c=>f(c)>=min).sort((a,b)=>f(b)-f(a)).slice(0,4).map(c=>`${esc(c.name)} <b>${PC(f(c))}</b>`).join('、');
    const hr=L=>(L||[]).map(([k,v])=>`${esc((D.cards.find(c=>c.k===k)||{}).name||k)} ${PC(v)}`).join('、')||'都沒在用';
    const g=top(G3,1),u=top(c=>c.cpu||0,1);
    $('#whoA').innerHTML=!D.ready?'':`<div class="whoA">🎮 顯示卡現在是：${g||'<b>沒有程式在用（都是 0）</b>'}</div><div class="whoA">🧮 CPU 現在是：${u||'<b>沒有程式在用（都不到 1%）</b>'}</div>`+(D.err?`<div class="whoA" style="color:var(--orange)">⚠ ${esc(D.err)}</div>`:'')+(D.sq?`<div class="whoA" style="color:var(--orange)">🐢 這邊的 FFmpeg 現在被壓到 ${D.sq.cap}%（${esc(D.sq.why)}）</div>`:'')+((D.hour&&D.hour.per||[]).length>1?`<div class="whoA mu">最近 ${D.hour.min} 分鐘每張卡：${D.hour.per.map(p=>`<b>${esc(p[0])}</b> ${hr(p[1])}`).join('；')}</div>`:'')+(D.hour?`<div class="whoA mu">最近 ${D.hour.min} 分鐘平均　GPU：${hr(D.hour.gpu)}　CPU：${hr(D.hour.cpu)}</div>`:'')+(D.help||[]).map(h=>`<div class="whoA">🤝 ${esc(h.name)}（幫手）：CPU <b>${PC(h.cpu)}</b>・GPU <b>${PC(h.gpu)}</b>・編碼 ${PC(h.enc)}・解碼 ${PC(h.dec)}${h.x?`・算跳舞 <b>${h.x}×</b>`:''}</div>`).join('')+(D.win?'':'<div class="whoA mu">這台不是 Windows：量不到顯示卡，只有 CPU</div>');
    if(!built)build(D);
    for(const c of D.cards){const el=$('#whoG').querySelector(`[data-k="${c.k}"]`);if(!el)continue;const s=STT[c.state]||STT.idle,g3=G3(c);
      el.querySelector('[data-s]').innerHTML=`<i style="${s[0]}"></i>${s[1]}`;
      el.querySelector('[data-bc_]').style.width=Math.min(100,c.cpu||0)+'%';el.querySelector('[data-bg_]').style.width=Math.min(100,g3)+'%';el.querySelector('[data-vc]').textContent=PC(c.cpu||0);el.querySelector('[data-vg]').textContent=PC(g3);
      el.querySelector('[data-x]').textContent=`顯示卡：運算 ${PC(c.gpu||0)}・編碼 ${PC(c.enc||0)}・解碼 ${PC(c.dec||0)}・顯卡記憶體 ${MB(c.vram)}`+(c.n?`・${c.n} 個程式`:'')+((c.by||[]).length?'\n'+c.by.map(b=>`${b.g}：運算 ${PC(b.gpu)}・編碼 ${PC(b.enc)}・解碼 ${PC(b.dec)}・記憶體 ${MB(b.vram)}`).join('\n'):'');
      el.querySelector('[data-t]').innerHTML=(c.text?esc(c.text):`<span class="mu">${esc(c.what)}</span>`)+(c.sub?`<div class="whoX" style="margin-top:2px">${esc(c.sub)}</div>`:'');
      const h=el.querySelector('[data-h]'),H=c.hist||{cpu:[],gpu:[]};h._h=H;h._ev=D.every||2;el.querySelector('[data-lc]').setAttribute('points',Math.max(0,...H.cpu)>0?pts(H.cpu):'');el.querySelector('[data-lg]').setAttribute('points',Math.max(0,...H.gpu)>0?pts(H.gpu):'');
      h.querySelector('svg').setAttribute('aria-label',`${c.name} 最近 2 分鐘：CPU 最高 ${PC(Math.max(0,...H.cpu))}、GPU 最高 ${PC(Math.max(0,...H.gpu))}`)}
    $('#whoTb').innerHTML=`<tr><th>哪一件</th><th>CPU</th><th>GPU 運算</th><th>編碼</th><th>解碼</th><th>顯卡記憶體</th>${(t.gpus||[]).length>1?'<th>哪張卡</th>':''}<th>狀態</th></tr>`+D.cards.map(c=>`<tr><td>${esc(c.name)}</td><td>${PC(c.cpu||0)}</td><td>${PC(c.gpu||0)}</td><td>${PC(c.enc||0)}</td><td>${PC(c.dec||0)}</td><td>${MB(c.vram)}</td>${(t.gpus||[]).length>1?`<td>${esc((c.by||[]).map(b=>b.g).join('＋')||'—')}</td>`:''}<td>${esc((STT[c.state]||STT.idle)[1])}${c.text?'：'+esc(c.text):''}</td></tr>`).join('');
    $('#whoAt').textContent='（更新 '+new Date().toLocaleTimeString()+'）'}
  async function draw(){if(!$('#whoR'))return clearInterval(T);const D=await api('/api/who',undefined,{quiet:1}).catch(()=>null);if(!D||!D.ok||!$('#whoR'))return;upd(D)}
  draw();T=setInterval(draw,2000)}
async function tGpu2(){const tb=$('#tb');let T=null,D=null,sig='';   // V0.9.12 🎮 兩張顯示卡
  const post=async b=>{const r=await api('/api/gpu2',b).catch(()=>null);toast((r&&r.message)||'沒存成',4500);sig='';draw();return r};
  tb.innerHTML='<div id="g2"><div class="mu">讀取中…</div></div>';const el=$('#g2');
  const P=x=>x==null?'—':Math.round(x)+'%';
  const help=`<details class="si" style="margin-top:10px"><summary style="cursor:pointer;font-weight:700">📖 怎麼用（一頁說明）</summary><div style="font-size:13.5px;line-height:1.75;margin-top:6px"><b>第一次開：</b>裝好卡、螢幕線插在 3060 → 按「🔍 檢查每張卡」，全部打勾 → 打開上面的開關。<br><b>開了之後：</b>跳舞、AI 大腦、轉 480p 用第二張卡；3060 留給 TikLive、ComfyUI 和螢幕。3060 閒著 2 分鐘以上，跳舞才去借，別的程式一用，幾秒內就讓開。<br><b>要關：</b>把開關關掉，正在看的那支看完就回到一張卡。<br><b>出事：</b>一張卡連續出錯會自己休息 30 分鐘；一天三次就自動整個關掉，不用等更新。覺得怪怪的，直接關開關最快。<br><b>驅動：</b>1080 Ti 只能用 580 這一代的驅動，不要更新到 590 以上。</div></details>`;
  async function draw(){if(!$('#g2'))return clearInterval(T);if(document.hidden||document.activeElement&&el.contains(document.activeElement)&&document.activeElement.tagName==='SELECT')return;
    const r=await api('/api/gpu2',undefined,{quiet:1}).catch(()=>null);if(!r||!r.ok||!$('#g2'))return;D=r;const s=JSON.stringify(r);if(s===sig)return;sig=s;const st=$('#g2 details');const op=st&&st.open;
    const C=D.cards,K=D.chk;
    el.innerHTML=(!D.multi?`<div class="si"><b>${C.length?'這台現在只有一張顯示卡：'+esc(C[0].name):'這台看不到 NVIDIA 顯示卡'}</b><div class="mu" style="margin-top:4px;font-size:13px">不用設定。裝了第二張以後，再回來這一頁。</div></div>`
      :`<div class="si"><div class="row"><b class="grow" style="font-size:16px">${D.on?'🟢 兩張卡一起用':'⚪ 沒開（照一張卡的方式跑）'}</b><button class="pill ${D.want?'':'ok'}" data-on="${D.want?0:1}" style="height:40px">${D.want?'關掉':'打開'}</button></div>${D.off_why?`<div style="color:#ffb020;font-size:13px;margin-top:4px">${esc(D.off_why)}</div>`:''}</div>`)
      +(D.note?`<div class="si" style="margin-top:8px;font-size:13.5px;white-space:pre-line">${esc(D.note)}</div>`:'')
      +C.map(c=>`<div class="si" style="margin-top:8px"><div class="row"><b class="grow" style="font-size:16px">🎮 ${esc(c.short)}</b><span class="mu" style="font-size:12.5px">${c.gb} GB${c.disp?'・接螢幕':''}</span></div><div style="font-size:13.5px;margin:4px 0">${esc(c.why)}</div><div class="mu" style="font-size:12.5px">用 <b>${P(c.util)}</b>・編碼 ${P(c.enc)}・解碼 ${P(c.dec)}・記憶體 ${((c.mem||0)/1024).toFixed(1)} GB・<span style="${c.temp>=83?'color:#ff5d6c':''}">${Math.round(c.temp||0)}°C</span></div></div>`).join('')
      +(D.multi?`<div class="si" style="margin-top:8px"><b>哪件事用哪張</b>${D.kinds.map(k=>`<div class="row" style="gap:8px;margin-top:7px"><span class="grow">${esc(k.n)}</span><select data-k="${k.k}"><option value="auto" ${k.v==='auto'?'selected':''}>自動（${esc(k.auto)}）</option>${C.map(c=>`<option value="${c.id}" ${k.v===c.id?'selected':''}>${esc(c.short)}</option>`).join('')}</select></div>`).join('')}<div class="row" style="gap:8px;margin-top:9px"><span class="grow">${esc((C.find(c=>c.disp)||C[0]).short)} 閒著時可以借來用</span><button class="pill ${D.borrow?'ok':''}" data-bor="${D.borrow?0:1}" style="height:36px">${D.borrow?'可以':'不要'}</button></div></div>`:'')
      +(C.length?`<div class="si" style="margin-top:8px"><div class="row"><b class="grow">🔍 檢查每張卡</b><button class="pill" data-chk="1" style="height:40px" ${K&&K.run?'disabled':''}>${K&&K.run?'檢查中…':'開始（1～2 分鐘）'}</button></div>${K?`<div style="margin-top:6px;font-size:13.5px"><b>${esc(K.msg||'')}</b>${K.cards.map(c=>`<div style="margin-top:6px"><b>${esc(c.short)}</b>${c.rows.map(r=>`<div class="row" style="gap:6px;font-size:13px"><span>${r[1]===true?'✔':r[1]===false?'✖':'—'}</span><span class="grow">${esc(r[0])}</span><span class="mu" style="text-align:right">${esc(r[2])}</span></div>`).join('')}</div>`).join('')}${K.same?`<div style="margin-top:6px">${K.same[0]?'✔':'✖'} ${esc(K.same[1])}</div>`:''}</div>`:''}</div>`:'')+(D.multi?help:'');
    if(op&&$('#g2 details'))$('#g2 details').open=true}
  el.onclick=e=>{const b=e.target.closest('button');if(!b)return;if(b.dataset.on!=null)post({on:b.dataset.on==='1'});else if(b.dataset.bor!=null)post({borrow:b.dataset.bor==='1'});else if(b.dataset.chk)post({a:'check'})};
  el.onchange=e=>{const s=e.target;if(s.dataset.k)post({k:s.dataset.k,v:s.value});s.blur()};
  draw();T=setInterval(draw,3000)}
async function tHz(){const tb=$('#tb');tb.innerHTML='<div class="mu">讀取中…</div>';   // V0.9.11 🩺 主程式順不順（只能看）
  const D=await api('/api/health2').catch(()=>null);if(!D||!D.ok)return tb.innerHTML='<div class="empty">讀不到</div>';
  const S=x=>x==null?'—':x<1?Math.round(x*1000)+' 毫秒':x.toFixed(1)+' 秒',T=t=>{const d=new Date(t*1000);return `${d.getMonth()+1}/${d.getDate()} ${String(d.getHours()).padStart(2,'0')}:${String(d.getMinutes()).padStart(2,'0')}`},L=(a,f,n)=>a.length?a.map(x=>`<div class="row" style="gap:10px;margin-top:5px;font-size:13.5px;align-items:baseline"><span class="mu" style="white-space:nowrap">${T(x[0])}</span><span class="grow">${f(x)}</span></div>`).join(''):`<div class="mu">${n}</div>`;
  const W=(t,w)=>`<div class="row" style="margin-top:5px"><span class="grow">${t}</span>${w.n?`<span>一般 <b>${S(w.p50)}</b>・慢的 <b>${S(w.p95)}</b>・最久 <b style="${w.max>=3?'color:#ffb020':''}">${S(w.max)}</b></span>`:'<span class="mu">還沒有</span>'}</div>`;
  let ch='';const M=D.mem;if(M.length>5){const hi=Math.max(...M.map(m=>m[1])),mx=Math.max(1024,Math.ceil(hi/1024)*1024),t0=M[0][0],t1=M[M.length-1][0],X=t=>(t-t0)/Math.max(1,t1-t0)*300,Y=v=>78-v/mx*74;
    ch=`<svg viewBox="0 0 300 80" preserveAspectRatio="none" style="width:100%;height:90px;display:block;margin-top:8px" role="img" aria-label="記憶體，最高 ${(hi/1024).toFixed(1)} GB"><line x1="0" y1="78" x2="300" y2="78" stroke="var(--line)" vector-effect="non-scaling-stroke"/><polyline fill="none" stroke="#338ced" stroke-width="2" vector-effect="non-scaling-stroke" points="${M.map(m=>X(m[0]).toFixed(1)+','+Y(m[1]).toFixed(1)).join(' ')}"/></svg><div class="row mu" style="font-size:12px"><span class="grow">${T(t0)}</span><span>最高 ${(hi/1024).toFixed(1)} GB・現在 ${(M[M.length-1][1]/1024).toFixed(1)} GB</span></div>`}
  tb.innerHTML=`<div class="si"><b>📱 手機按一下要等多久（最近 24 小時）</b>${W('全部',D.web)}${W('CPU 九成以上的時候',D.webBusy)}<div class="mu" style="font-size:12px;margin-top:4px">同時最多有 ${D.web.q||0} 個請求在做</div></div>
   <div class="si" style="margin-top:10px"><b>🧮 主程式記憶體</b>${ch||'<div class="mu" style="margin-top:4px">開著幾十分鐘後才有曲線</div>'}${D.grow!=null?`<div style="margin-top:4px;font-size:13px">${D.grow>800?`<span style="color:#ffb020">一直在長大：比剛開始多 ${(D.grow/1024).toFixed(1)} GB</span>`:'穩定，沒有一直長大'}</div>`:''}</div>
   <div class="si" style="margin-top:10px"><b>🚀 開程式</b>${L(D.boot,x=>`${S(x[1])}看到畫面、<b>${S(x[2])}</b>可以操作　<span class="mu">V${esc(x[3])}</span>`,'下次開程式才會有')}</div>
   <div class="si" style="margin-top:10px"><b>⚡ 更新</b>${L(D.hot,x=>`V${esc(x[1])} 花 <b>${S(x[2])}</b>　<span class="mu">${(x[3]||[]).filter(s=>s[1]>=.3).map(s=>esc(s[0])+' '+S(s[1])).join('、')}</span>`,'下次更新才會有')}</div>
   <div class="si" style="margin-top:10px"><b>🚪 關程式</b>${L(D.quit,x=>`<b>${S(x[1])}</b>　<span class="mu">${(x[2]||[]).map(s=>esc(s[0])+' '+S(s[1])).join('、')}</span>`,'還沒有')}</div>
   ${D.db.length?`<div class="si" style="margin-top:10px"><b>🐢 資料庫被佔著超過 3 秒</b>${L(D.db,x=>`「${esc(x[1])}」　<span class="mu">${esc(x[3])}</span>`,'')}</div>`:''}`}
async function tHeat(){const tb=$('#tb');tb.innerHTML='<div class="mu">讀取中…</div>';   // V0.9.15 🌡 過熱保護：從以前的 Lv 視窗搬出來；只管溫度，誰先、用多少在 🚦
  const draw=async b=>{const v=await api('/api/yield',b).catch(()=>null);if(!v||!v.ok)return b?toast((v&&v.message)||'沒存成'):(tb.innerHTML='<div class="empty">讀不到</div>');if(b)toast('存好了');
    const H=v.heat||{},S=Object.entries(H.sens||{}),sel=(k,L,x)=>`<select data-h="${k}">${[...new Set([...L,Math.round(x)])].sort((a,b)=>a-b).map(t=>`<option value="${t}" ${t===Math.round(x)?'selected':''}>${t}°C</option>`).join('')}</select>`,row=(t,x)=>`<div class="row" style="gap:8px;margin-top:8px"><span class="grow">${t}</span>${x}</div>`;
    tb.innerHTML=(v.alert?`<div class="si" style="border:1px solid #e5484d"><b style="color:#ff5d6c">⚡ TikLive 斷電警報（24 小時內 ${v.alert.n24??'?'} 次）</b><div style="font-size:13.5px;margin-top:4px">${esc(v.alert.msg||'')}<br>這邊先停轉檔，到 ${new Date((v.alert.until||0)*1000).toLocaleString()}。要提早解除：到 TikLive 按「解除警報」。</div></div>`:'')
      +`<div class="si"><b>🌡 到幾度就先停轉檔</b>${row('CPU',sel('heat_cpu',[70,75,80,85,90,95],v.heat_cpu))}${row('主機板感測器',sel('heat_board_max',[70,75,80,85,90,95,100,105],v.heat_board_max))}${row('看哪個主機板感測器',`<select data-h="heat_board" style="max-width:55%"><option value="auto">自動</option><option value="off" ${v.heat_board==='off'?'selected':''}>不看</option>${S.map(([k])=>`<option ${v.heat_board===k?'selected':''}>${esc(k)}</option>`).join('')}</select>`)}
       <div class="mu" style="font-size:12.5px;margin-top:8px">${esc(H.why||'')}${S.length?'<br>現在：'+S.slice(0,10).map(([k,t])=>esc(k.split('｜').pop())+' '+Math.round(t)+'°C').join('、'):(H.sens_err?'<br>'+esc(H.sens_err):'')}</div></div>
      <div class="si" style="margin-top:10px"><div class="row"><b class="grow">🛟 保守模式</b><button class="pill ${v.th_on?'ok':''}" data-th="${v.th_on?0:1}" style="height:40px">${v.th_on?'開著（按一下關）':'關著（按一下開）'}</button></div>${row('顯示卡到幾度先停轉檔',sel('th_gpu',[60,65,70,72,75,78,80,85],v.th_gpu))}<div class="mu" style="font-size:12.5px;margin-top:6px">主機板會過熱斷電的電腦才要開：這邊同時只做 1 個，轉完休息一下再轉，會慢很多。</div></div>`;
    tb.onclick=e=>{const b=e.target.closest('[data-th]');if(b)draw({th_on:b.dataset.th==='1'})};tb.onchange=e=>{const k=e.target.dataset.h;if(k)draw({[k]:k==='heat_board'?e.target.value:+e.target.value})}};
  draw()}
async function tDisp(){const tb=$('#tb');let T=null,sig='',F=false;   // V0.9.13 🚦 效能調度：這裡只有「怎麼連」和這台自己的動作；三台的全貌開中央的公版畫面（四套同一頁）
  const ST={run:['▶','#22c55e'],wait:['⏸','#ffb020'],idle:['·','var(--sub)']},P=x=>x==null?'—':Math.round(x)+'%';let idO=false;
  // V0.9.23 📊 每個功能在做什麼、多快、還剩多少、要不要你處理（跟回報給中央的是同一份）
  const nf=v=>v>=10?Math.round(v):Math.round(v*10)/10,gbT=g=>g>=1000?nf(g/1000)+' TB':g<.1?Math.max(1,Math.round(g*1000))+' MB':nf(g)+' GB',hrT=h=>h<1?Math.max(1,Math.round(h*60))+' 分鐘':nf(h)+' 小時',etT=h=>h>=48?nf(h/24)+' 天':hrT(h),un=w=>/照片/.test(w)?'張':/影片/.test(w)?'支':'個';
  const wk=(z,n)=>[z.n!=null&&n?`${z.what} ${z.n.toLocaleString()} ${un(z.what)}`:z.what,z.gb?gbT(z.gb):'',z.h?'片長 '+hrT(z.h):'',z.x?`${nf(z.x)} ${z.u}`:'',z.s?`還要 ${etT(z.s/3600)}`:''].filter(Boolean).join('・');
  const when=s=>{const d=new Date(Date.now()+s*1000),t=new Date(),n=Math.round((new Date(d.getFullYear(),d.getMonth(),d.getDate())-new Date(t.getFullYear(),t.getMonth(),t.getDate()))/864e5);return n>13?'':n<3?`${['今天','明天','後天'][n]} ${d.getHours()} 點左右做完`:`${d.getMonth()+1}/${d.getDate()} 左右做完`};
  const GO={conv:'tool/conv',ai_brain:'tool/b2',brain_b:'tool/b2',xfer:'tool/xfer',smooth:'tool/dance'},HREF={slim:'/fc/?go=tool:slim',tidy:'/fc/'};
  const card=(a,cen)=>{const run=a.state==='run',t=ST[a.state]||ST.idle,p=a.speed||{},W=a.work||[],L=[],R=(k,v,c)=>v&&L.push(`<i>${k}</i><span${c?` style="color:${c}"`:''}>${v}</span>`);
    if(a.still)R('⚠ 卡住？',`手上這件 ${a.still} 分鐘沒動靜`,'var(--F)');
    R('狀態',a.hold?'你在效能調度按了「先停」':a.block?esc(a.block):a.why?esc(a.why):'','var(--S)');
    R('現在',a.cur?esc(wk(a.cur,a.cur.n>1)):run&&a.note?esc(a.note):'');W.forEach((z,i)=>R(i?'':'還有',esc(wk(z,1))));if(!W.length&&a.q>0)R('還有',a.q.toLocaleString()+' 件');
    if(a.all&&a.all.of>1)R('整批',`${esc(a.all.w||'')}做完 ${a.all.n.toLocaleString()} ／ ${a.all.of.toLocaleString()}（${a.all.p<10?a.all.p:Math.round(a.all.p)}%）`);
    const sp=[run&&p.now!=null?'現在 '+nf(p.now):'',p.avg!=null?'平均 '+nf(p.avg):p.old?'以前大約 '+nf(p.old):''].filter(Boolean);if(sp.length)R('速度',sp.join('・')+' '+esc(p.unit||''),'var(--A)');
    const h=W.reduce((s,z)=>s+(z.h||0),0);if(a.left_s)R('大約還要',etT(a.left_s/3600)+(run?(when(a.left_s)?`（${when(a.left_s)}）`:''):'（一直做的話）'));else if(h&&p.avg&&p.unit==='倍速')R('大約還要',etT(h/p.avg)+'（一直做的話）');
    R('近一天',(/^看了/.test(a.got||'')?[esc(a.got)]:[p.n?p.n.toLocaleString()+' 件':'',p.h?hrT(p.h)+'的影片':'',a.got?esc(a.got):'']).concat(a.bad?[`<span style="color:var(--F)">失敗 ${a.bad.toLocaleString()} 件</span>`]:[]).filter(Boolean).join('・'));   // AI 大腦：成果那一句已經分照片、影片寫了
    if(a.ask)R('要你動手',esc(a.ask),'var(--F)');
    const to=GO[a.id]?`<button class="pill" data-go="${GO[a.id]}" data-id="${a.id}">去看 ›</button>`:HREF[a.id]?`<a class="pill" style="text-decoration:none" href="${HREF[a.id]}">去看 ›</a>`:'';
    return `<div class="dpA${run?' on':a.state==='wait'||a.block||a.hold?' wt':''}"><div class="row" style="gap:8px"><span style="color:${t[1]};width:16px;text-align:center;flex:none">${t[0]}</span><b class="grow" style="font-size:15px">${esc(a.label)}</b>${run&&a.prog!=null?`<b style="color:var(--A)">${a.prog}%</b>`:''}${cen&&a.tier?`<span class="mu">順位 ${({3:'高',2:'中',1:'低'})[a.tier]}</span>`:''}${to}</div>${run&&a.prog!=null?`<div class="dpB"><i style="width:${a.prog}%"></i></div>`:''}${L.length?`<div class="dpG">${L.join('')}</div>`:''}${a.about?`<div class="mu" style="font-size:12px;margin-top:5px;line-height:1.5">${esc(a.about)}</div>`:''}</div>`};
  tb.innerHTML=`<style>.dpA{border:1px solid var(--line);border-left:4px solid var(--line2);border-radius:12px;padding:10px 12px;margin-top:8px;background:var(--card)}.dpA.on{border-left-color:#22c55e}.dpA.wt{border-left-color:#ffb020}.dpB{height:6px;border-radius:4px;background:var(--track);overflow:hidden;margin-top:7px}.dpB i{display:block;height:100%;background:#22c55e}.dpG{display:grid;grid-template-columns:auto minmax(0,1fr);gap:3px 10px;font-size:13.5px;line-height:1.5;margin-top:7px}.dpG i{font-style:normal;color:var(--sub);white-space:nowrap}.dpG span{overflow-wrap:anywhere}@media(min-width:900px){#dpL{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:0 10px;align-items:start}}</style><div id="dpT" class="si"><span class="mu">讀取中…</span></div><div id="dpM"></div>
    <details class="si" id="dpS" style="margin-top:10px"><summary style="cursor:pointer;font-weight:700">🔑 怎麼連中央（貼一次就好）</summary>
      <div class="mu" style="font-size:12.5px;line-height:1.6;margin:8px 0">到 1060 的「調度 App」最下面按「🔑」複製金鑰，貼到這裡。每一台的 SortCut 都要貼一次。沒貼就不會連，用保底的方式跑。</div>
      <div class="mu" style="font-size:12.5px">中央網址（可以好幾個，照順序試）</div><input id="dpU" placeholder="https://…:9060" autocomplete="off" autocapitalize="off" spellcheck="false" style="width:100%;margin:4px 0 8px">
      <div class="mu" style="font-size:12.5px">金鑰</div><input id="dpK" type="password" placeholder="金鑰" autocomplete="new-password" style="width:100%;margin:4px 0 8px">
      <div class="row" style="gap:8px;flex-wrap:wrap"><button class="pill ok" style="height:40px" id="dpGo">💾 存起來、開始連</button><button class="pill" style="height:40px" id="dpTe">測試網址</button><button class="pill" style="height:40px" id="dpOff"></button></div><div id="dpR" class="mu" style="font-size:13px;margin-top:6px"></div></details>`;
  const post=async b=>{const r=await api('/api/sched',b).catch(()=>null);toast((r&&r.message)||'沒存成',5000);draw();setTimeout(draw,1500);return r};
  $('#dpGo').onclick=async()=>{const r=await post({url:$('#dpU').value.trim(),key:$('#dpK').value.trim(),on:true});if(r&&r.ok)$('#dpK').value=''};
  $('#dpTe').onclick=async()=>{const b=$('#dpTe');b.disabled=true;$('#dpR').textContent='測試中…';await api('/api/sched',{url:$('#dpU').value.trim()}).catch(()=>null);const r=await api('/api/sched',{a:'test'}).catch(()=>null);b.disabled=false;$('#dpR').innerHTML=r&&r.ok?`${esc(r.message)}${(r.tests||[]).map(x=>`<br>${x[1]?'✔':'✖'} ${esc(x[0])}`).join('')}`:'測試沒成功'};
  $('#dpOff').onclick=e=>post({on:e.target.dataset.v==='1'});
  async function draw(){if(!$('#dpT'))return clearInterval(T);if(document.hidden)return;const D=await api('/api/sched',undefined,{quiet:1}).catch(()=>null);if(!D||!D.ok||!$('#dpT'))return;
    if(!F){F=true;$('#dpU').value=D.url||D.def||(location.hostname.endsWith('.ts.net')?'https://desktop-797chjd'+location.hostname.slice(location.hostname.indexOf('.'))+':9060':'');if(!D.on)$('#dpS').open=true}
    $('#dpK').placeholder=D.has_key?'已經存了，不用再貼；要換才貼':'從調度 App 複製來的';const o=$('#dpOff');o.style.display=D.has_key?'':'none';o.dataset.v=D.sw?'0':'1';o.textContent=D.sw?'⏹ 先不要連':'▶ 恢復連線';
    const s=JSON.stringify(D);if(s===sig)return;sig=s;const L=(D.mine||[]);
    const TN={3:'高',2:'中',1:'低'},A=D.acts||[],up=x=>x.state==='run'?0:x.state==='wait'||x.block||x.hold?1:(x.work||[]).length||x.q>0?2:3,AC=A.filter(x=>up(x)<3||x.ask||x.bad).sort((p,q)=>up(p)-up(q)),AI=A.filter(x=>!AC.includes(x));
    $('#dpM').innerHTML=A.length?`<div class="row" style="margin-top:12px;gap:10px;flex-wrap:wrap"><b style="font-size:15px">📊 這台的 SortCut 在做什麼</b><span class="mu">在做 ${A.filter(x=>up(x)===0).length}・停著 ${A.filter(x=>up(x)===1).length}・等著做 ${A.filter(x=>up(x)===2).length}</span></div><div id="dpL">${AC.map(x=>card(x,D.mode==='central')).join('')}</div>${AI.length?`<details id="dpI" ${idO?'open':''} style="margin-top:10px"><summary class="mu" style="cursor:pointer;font-size:13.5px;padding:6px 0">現在沒事做的：${AI.map(x=>esc(x.label)).join('、')}</summary>${AI.map(x=>card(x,0)).join('')}</details>`:''}`:'';
    {const d=$('#dpI');if(d)d.ontoggle=()=>{idO=d.open}}$('#dpM').onclick=e=>{const g=e.target.closest('[data-go]');if(!g)return;if(g.dataset.id==='conv'){const c=A.find(x=>x.id==='conv')||{};CV.tab=c.bad&&!(c.work||[]).length?'fail':'run';LS.set('cv',CV)}location.hash=g.dataset.go};
    $('#dpT').innerHTML=`<div class="row" style="gap:8px"><i style="width:12px;height:12px;border-radius:50%;background:${esc(D.dot)};flex:none"></i><b class="grow">${esc(D.tip)}</b></div><div class="mu" style="font-size:13px;margin-top:4px">這台是 ${esc(D.me)}${D.mode==='central'?`・SortCut 最多用 ${P(D.cpu_share)} 的 CPU，留 ${P(D.reserve)} 給你`:''}</div>`
      +(D.open&&D.mode!=='off'?`<div style="margin-top:8px"><a class="pill ok" style="text-decoration:none;display:inline-flex;align-items:center;height:40px" href="${esc(D.open)}" target="_blank" rel="noopener">🚦 打開效能調度（三台電腦、四套軟體）</a></div>`:'')
      +(L.length&&!A.length?`<div style="margin-top:10px;border-top:1px solid var(--line);padding-top:6px"><b style="font-size:13.5px">這台的 SortCut 回報的</b>${L.map(a=>{const t=ST[a.state]||ST.idle;return `<div class="row" style="gap:8px;margin-top:4px;font-size:13.5px"><span style="color:${t[1]};width:16px;text-align:center">${t[0]}</span><span class="grow">${esc(a.label)}${a.state==='wait'?' <span style="color:#ffb020">在等</span>':''}${a.why?`<br><span style="color:#ffb020;font-size:12.5px">${esc(a.why)}</span>`:''}</span>${D.mode==='central'?`<span class="mu">${a.tier?'順位 '+TN[a.tier]:''}${a.state==='run'&&a.share!=null?'・份量 '+P(a.share):''}</span>`:''}</div>`}).join('')}</div>`:'')}
  draw();T=setInterval(draw,4000)}
async function tB2Lab(){const tb=$('#tb');let T=null,S1=null,R=null,rid='',sA='',sR='',Q='',KD=LS.get('lbKD','m');const N=n=>(+n||0).toLocaleString(),P=x=>x==null?'—':Math.round(x*100)+'%',GB=z=>z>=1e9?(z/1e9).toFixed(1)+' GB':Math.max(1,Math.round((z||0)/1e6))+' MB',sec=s=>s==null?'—':s<90?(+s).toFixed(s<10?1:0)+' 秒':(s/60).toFixed(1)+' 分';   // V0.8.99 🧪 AI 大腦分析：同一個測試資料夾，每種做法都跑一遍，比誰準、誰快
  const post=async b=>{const r=await api('/api/b2lab',b).catch(()=>null);if(r&&r.message)toast(r.message,5000);return r||{}};
  tb.innerHTML=`<style>.lbT{width:100%;border-collapse:collapse;font-size:13px}.lbT th,.lbT td{padding:7px 6px;border-bottom:1px solid var(--line);text-align:right;white-space:nowrap;font-variant-numeric:tabular-nums}.lbT th:first-child,.lbT td:first-child{text-align:left;white-space:normal;min-width:120px}.lbT th{color:var(--sub);font-weight:600;font-size:12px}
    .lbG{display:flex;gap:6px;overflow-x:auto;padding-bottom:4px}.lbC{position:relative;flex:none;width:104px;border-radius:8px;overflow:hidden;border:2px solid transparent;background:#8882}.lbC.ok{border-color:#3ddc84}.lbC img{width:100%;height:104px;object-fit:cover;display:block}
    .lbC div{display:flex}.lbC button{flex:1;height:34px;border:0;background:transparent;font-size:15px;opacity:.45}.lbC button.on{opacity:1;background:#8885}.lbC span{position:absolute;left:3px;top:3px;background:#000b;color:#fff;font-size:10.5px;padding:1px 5px;border-radius:4px}</style>
    <div class="mu" style="font-size:12.5px;line-height:1.5;margin-bottom:8px">準備一個小資料夾放照片和影片，每種做法都用它跑一遍，比誰找得準、誰跑得快。先比模型，選好之後再比加速。不會動到 AI 大腦 2.0 正式的索引。</div>
    <div class="si" id="lbA"><span class="mu">讀取中…</span></div><div id="lbP"></div><div id="lbR"></div>`;
  function setup(S){const c=S.cnt||{},have=S.wfs.filter(w=>w.have&&w.on),miss=S.wfs.filter(w=>!w.have&&w.on);
    return `<b>① 測試資料夾</b><div class="row" style="gap:6px;align-items:center;margin:6px 0;flex-wrap:wrap"><span class="grow" style="font-size:13px;overflow-wrap:anywhere">${S.dir?esc(S.dir)+(S.there?`<div class="mu" style="font-size:12px">📷 ${N(c.p)} 張・🎞 ${N(c.v)} 支・${GB(c.z)}${c.more?'（還在數…）':''}</div>`:'<div style="color:var(--orange,#ff9f43)">找不到這個資料夾（硬碟沒接上？）</div>'):'<span class="mu">還沒選。建議幾十到幾百張照片、10～50 支影片，用子資料夾分好（例如 牛仔褲、海邊），子資料夾的名字會自動變考題。</span>'}</span><button class="pill ${S.dir?'':'acc'}" data-l="dir">📁 選資料夾</button></div>
      <b>② 考題</b><div class="mu" style="font-size:12px;margin-top:2px">要找的字。📁＝子資料夾名字，那個資料夾裡的就是對的答案。按一下可以不考。</div>
      <div class="row" style="gap:6px;flex-wrap:wrap;margin:6px 0">${S.qs.map(q=>`<button class="pill${q.on?' acc':''}" data-l="${q.auto?'tog':'del'}" data-q="${esc(q.q)}">${q.auto?'📁 ':''}${esc(q.q)}${q.auto?'':' ✕'}</button>`).join('')||'<span class="mu" style="font-size:12.5px">還沒有考題</span>'}</div>
      <div class="row" style="gap:6px"><input class="search grow" id="lbQ" placeholder="加考題：牛仔褲、海邊、狗狗" style="min-width:0"><button class="pill" data-l="add">＋ 加</button></div>
      <div class="row" style="gap:6px;margin-top:12px;flex-wrap:wrap"><b style="align-self:center">③ 比什麼</b><button class="pill${KD==='m'?' acc':''}" data-l="kd" data-k="m">比模型</button><button class="pill${KD==='s'?' acc':''}" data-l="kd" data-k="s">⚡ 比加速（影片）</button></div>${KD==='s'?`<div style="font-size:13px;margin-top:8px">用哪個模型：<select class="pill" id="lbB">${S.wfs.filter(w=>w.have).map(w=>`<option value="${esc(w.model)}" ${w.model===S.base?'selected':''}>${esc(w.name)}</option>`).join('')||'<option>還沒有模型</option>'}</select></div>${S.speed.map(w=>`<div style="padding:6px 0;border-bottom:1px solid var(--line);font-size:13px">${esc(w.name)}<span class="mu" style="font-size:12px">・${esc(w.note)}</span></div>`).join('')}<div class="row" style="gap:6px;margin-top:10px"><button class="pill acc grow" data-l="go" ${S.run?'disabled':''} style="height:42px">▶ 7 種抽法全部跑一遍</button></div>`:`${S.wfs.map(w=>`<label style="display:flex;gap:8px;align-items:center;padding:6px 0;border-bottom:1px solid var(--line)"><input type="checkbox" data-m="${esc(w.model)}" ${w.on?'checked':''} style="width:20px;height:20px;flex:none"><span class="grow" style="font-size:13px">${esc(w.name)}${w.cur?'（2.0 現在用這個）':''}<span class="mu" style="font-size:12px">・${esc(w.lang)}・${GB(w.mb*1e6)}</span></span><span style="font-size:12px;white-space:nowrap">${w.have?'✔ 有':(w.dl||{}).run?esc(w.dl.msg||'下載中'):'<span class="mu">還沒下載</span>'}</span></label>`).join('')}
      <div class="row" style="gap:6px;flex-wrap:wrap;margin-top:8px;align-items:center">${S.dl.run?'<button class="pill" data-l="dls">⏹ 停止下載</button>':miss.length?`<button class="pill" data-l="dl">⬇ 勾的還有 ${miss.length} 個沒下載（共 ${GB(miss.reduce((a,w)=>a+w.mb*1e6,0))}）</button>`:''}${S.dl.msg&&!S.dl.run?`<span class="mu" style="font-size:12px">${esc(S.dl.msg)}</span>`:''}</div>
      <div class="row" style="gap:6px;margin-top:10px"><button class="pill acc grow" data-l="go" ${S.run?'disabled':''} style="height:42px">▶ 全部跑一遍（${have.length} 個模型）</button></div>`}
      ${S.lock.id?`<div class="row" style="gap:6px;align-items:center;margin-top:8px;font-size:13px"><span class="grow">🔒 AI 大腦 2.0 的影片現在用「${esc(S.lock.name)}」</span><button class="pill" data-l="unl">改回標準</button></div>`:''}
      ${S.err?`<div style="color:var(--orange,#ff9f43);font-size:13px;margin-top:6px">⚠ ${esc(S.err)}</div>`:''}<div class="mu" style="font-size:12px;margin-top:6px">跑的時候，正式的建索引和這台的跳舞 AI 會先等，跑完自己接著做。</div>`}
  function prog(S){const e=S.ev||{};if(!S.run)return e.end==='error'?`<div class="si" style="border-color:var(--orange,#ff9f43)">⚠ 上次沒跑完：${esc(e.why||e.msg)}</div>`:'';const f=e.n?((Math.max(1,e.k)-1)+(e.m?e.i/e.m:0))/e.n:0;
    return `<div class="si"><div class="row" style="gap:8px;align-items:center"><b class="grow" style="font-size:14px">⏳ ${esc(e.msg||'準備中')}</b><button class="pill er" data-l="stop">停</button></div><div style="height:6px;border-radius:3px;background:#8883;margin:8px 0 4px;overflow:hidden"><div style="height:100%;width:${Math.round(f*100)}%;background:var(--acc,#ff7eb6)"></div></div><div class="mu" style="font-size:12px;overflow-wrap:anywhere">${e.m?`${N(e.i)}／${N(e.m)} 個檔案　${esc(e.cur||'')}`:''}</div></div>`}
  function res(S){if(!S.runs.length)return '';const L=S.runs.map(r=>`<option value="${r.id}" ${r.id===rid?'selected':''}>${new Date(r.t*1000).toLocaleString('zh-TW',{month:'numeric',day:'numeric',hour:'2-digit',minute:'2-digit',hour12:false})}・${r.kind==='s'?'加速':'模型'} ${r.nw} 種${r.end==='done'?'':'（沒跑完）'}</option>`).join('');
    let h=`<div class="si"><div class="row" style="gap:8px;align-items:center"><b class="grow">結果</b><select id="lbS" class="pill">${L}</select></div>`;if(!R||!R.ok)return h+'</div>';
    const dW=w=>w.prev&&w.prev.same&&w.prev.wall?`<div class="mu" style="font-size:11px">上次 ${sec(w.prev.wall)}</div>`:'',dA=w=>w.prev&&w.prev.acc!=null?`<div class="mu" style="font-size:11px">上次 ${P(w.prev.acc)}</div>`:'';
    const nm=id=>esc((R.wfs.find(w=>w.id===id)||{}).name||''),b=R.best,D=R.wfs.filter(w=>w.st==='done').sort((a,c)=>((c.sc||{}).tot??-1)-((a.sc||{}).tot??-1)),X=R.wfs.filter(w=>w.st!=='done');
    h+=`<div style="font-size:14px;line-height:1.7;margin:8px 0">${b.tot?`<div>⭐ 建議用：<b>${nm(b.tot)}</b></div>`:''}${b.acc?`<div>🎯 最準：<b>${nm(b.acc)}</b></div>`:''}${b.spd?`<div>⚡ 最快：<b>${nm(b.spd)}</b></div>`:''}${!b.acc&&D.length?'<div class="mu" style="font-size:12.5px">還沒有對的答案可以比：用子資料夾分類、比兩種以上，或在下面按 👍。</div>':''}${R.kind==='s'&&b.tot?(b.tot===(S.lock.id||'std')?'<div class="mu" style="font-size:12.5px">AI 大腦 2.0 現在就是用這個。</div>':`<button class="pill acc" data-l="lock" data-w="${b.tot}">🔒 用「${nm(b.tot)}」建索引</button>`):''}${R.kind!=='s'&&b.tot?(()=>{const w=R.wfs.find(x=>x.id===b.tot),c=(S.wfs.find(x=>x.model===w.model)||{});return c.cur?'<div class="mu" style="font-size:12.5px">AI 大腦 2.0 現在就是用這個模型。</div>':c.have?`<button class="pill" data-l="usem" data-m="${esc(w.model)}">🔒 AI 大腦 2.0 換成這個模型</button>`:''})():''}</div>
      <div style="overflow-x:auto"><table class="lbT"><tr><th>做法</th><th>總分</th><th>準</th><th>花多久</th>${R.kind==='s'?'<th>影片</th><th>像標準</th><th>退回</th><th>失敗</th><th></th>':'<th>照片</th><th>影片</th><th>失敗</th>'}</tr>${D.map(w=>`<tr><td><b>${esc(w.name)}</b>${/^CPU/.test(w.dev||'')?'<div style="font-size:11px;color:var(--orange,#ff9f43)">用 CPU 跑的</div>':''}</td><td><b>${(w.sc||{}).tot==null?'—':Math.round(w.sc.tot*100)}</b></td><td>${P((w.sc||{}).acc)}${dA(w)}</td><td>${sec(w.wall)}${dW(w)}</td>${R.kind==='s'?'':`<td>${w.np&&w.wall_p?(w.np/w.wall_p).toFixed(1)+' 張/秒':'—'}</td>`}<td>${w.nv&&w.wall_v?(w.vsec/w.wall_v).toFixed(0)+'×':'—'}</td>${R.kind==='s'?`<td>${w.id==='std'?'—':P(w.sim)}</td><td>${w.fb?N(w.fb)+' 支':'0'}</td>`:''}<td>${N(w.bad)}</td>${R.kind==='s'?`<td>${w.id===(S.lock.id||'std')?'🔒 用這個':`<button class="pill" data-l="lock" data-w="${w.id}">用這個</button>`}</td>`:''}</tr>`).join('')}</table></div>
      ${X.map(w=>`<div style="font-size:12.5px;color:var(--orange,#ff9f43);margin-top:6px">⚠ ${esc(w.name)}：${w.st==='err'?'跑不動 — '+esc(w.err||''):'沒跑完'}</div>`).join('')}
      <details style="margin-top:8px"><summary class="mu" style="cursor:pointer;font-size:12.5px">時間花在哪</summary><div style="overflow-x:auto"><table class="lbT"><tr><th>做法</th><th>讀照片</th><th>算照片</th><th>抽畫面</th><th>算畫面</th><th>畫面</th><th>載入模型</th></tr>${D.map(w=>`<tr><td>${esc(w.name)}</td><td>${sec(w.t_read)}</td><td>${sec(w.t_emb_p)}</td><td>${sec(w.t_ext)}</td><td>${sec(w.t_emb_v)}</td><td>${N(w.nfr)} 張</td><td>${sec(w.load)}</td></tr>`).join('')}</table></div><div class="mu" style="font-size:12px;margin-top:4px">讀照片、抽畫面是好幾個同時做，秒數加起來會比「花多久」多。</div></details>
      <div class="mu" style="font-size:12px;margin-top:8px;line-height:1.5">這次用了 📷 ${N(R.np)} 張、🎞 ${N(R.nv)} 支${(R.kind!=='s'&&R.all_p>R.np)||R.all_v>R.nv?`（資料夾裡共 ${N(R.all_p)} 張、${N(R.all_v)} 支，太多了，平均挑出來測）`:''}。總分＝準 65%＋速度 35%。準＝前 12 名裡有幾個是對的。${R.kind==='s'?'像標準＝標準抽到的畫面，這種做法也抽到幾乎一樣的比例。退回＝這種抽法不行、自己改回標準的影片。建議＝沒有變差的裡面最快的。':''}${R.busy?`<br>⚠ 跑的時候 ${esc(R.busy)} 也在用這台，速度會偏慢。`:''}${R.warm?'':'<br>⚠ 檔案太大，沒辦法先全部讀過一遍，第一種做法的速度可能偏慢。'}</div></div>`;
    if(!R.qs.length||!D.length)return h;if(!R.qs.some(q=>q.q===Q))Q=R.qs[0].q;const q=R.qs.find(x=>x.q===Q),ok=new Set(q.ok),mk=R.marks[Q]||{},SRC={dir:`對的答案＝「${esc(Q)}」那個子資料夾裡的 ${N(q.n)} 個`,most:`對的答案＝過半數做法都找到的 ${N(q.n)} 個（按 👍👎 可以改）`,you:`對的答案＝你改過的，共 ${N(q.n)} 個`}[q.src]||'還沒有對的答案，按 👍 告訴我哪些是對的';
    const nq=S.qs.filter(x=>x.on&&!R.qs.some(y=>y.q===x.q)).length;
    return h+`<div class="si"><b>對答案</b>${nq?`<button class="pill" data-l="exam" style="margin-left:8px" ${S.run?'disabled':''}>有 ${nq} 個新考題 → 補考（不用重跑）</button>`:''}<div class="row" style="gap:6px;flex-wrap:wrap;margin:8px 0">${R.qs.map(x=>`<button class="pill${x.q===Q?' acc':''}" data-l="q" data-q="${esc(x.q)}">${esc(x.q)}</button>`).join('')}</div>
      <div class="mu" style="font-size:12px">${SRC}。綠框＝對的。</div>${D.map(w=>{const L=(R.tops[w.id]||{})[Q]||[];return `<div style="margin-top:10px;font-size:13px"><b>${esc(w.name)}</b>　${q.hit[w.id]==null?'':P(q.hit[w.id])}</div><div class="lbG">${L.map(([i,t])=>{const f=R.files[i];return `<div class="lbC${ok.has(i)?' ok':''}" title="${esc(f[0])}"><img loading="lazy" src="${U('/api/b2',t>0?{a:'pth',p:f[0],t}:{a:'pth',p:f[0]})}" onerror="this.style.visibility='hidden'">${f[1]==='v'?`<span>🎞 ${Math.floor(t/60)}:${String(Math.floor(t%60)).padStart(2,'0')}</span>`:''}<div><button data-l="mk" data-i="${i}" data-v="1" class="${mk[i]===1?'on':''}" aria-label="對">👍</button><button data-l="mk" data-i="${i}" data-v="-1" class="${mk[i]===-1?'on':''}" aria-label="不對">👎</button></div></div>`}).join('')||'<span class="mu">沒有結果</span>'}</div>`}).join('')}</div>`}
  function paint(){const S=S1;let h=JSON.stringify([S.dir,S.there,S.cnt,S.qs,S.wfs,S.dl,S.run,S.err,S.base,S.lock,KD]);if(h!==sA){sA=h;const v=($('#lbQ')||{}).value||'',fo=document.activeElement&&document.activeElement.id==='lbQ';$('#lbA').innerHTML=setup(S);$('#lbQ').value=v;if(fo)$('#lbQ').focus()}
    $('#lbP').innerHTML=prog(S);h=JSON.stringify([S.runs,S.run,S.qs,R,Q,rid,S.lock]);if(h!==sR){sR=h;const y=[...document.querySelectorAll('#lbR .lbG')].map(e=>e.scrollLeft),op=!!$('#lbR details[open]');$('#lbR').innerHTML=res(S);document.querySelectorAll('#lbR .lbG').forEach((e,i)=>{e.scrollLeft=y[i]||0});if(op&&$('#lbR details'))$('#lbR details').open=true}}
  async function draw(){if(!$('#lbA'))return clearInterval(T);if(document.hidden)return;const S=await api('/api/b2lab',undefined,{quiet:1}).catch(()=>null);if(!S||!S.ok||!$('#lbA'))return;const was=S1&&S1.run,nr=S.runs.length&&(!S1||!S1.runs.length||S1.runs[0].id!==S.runs[0].id);
    const k0=S1&&JSON.stringify(S1.runs);S1=S;if(nr||!S.runs.some(r=>r.id===rid))rid=(S.runs[0]||{}).id||'';
    if(rid&&(!R||R.id!==rid||was!==S.run||k0!==JSON.stringify(S.runs)))await load();if(!rid)R=null;if($('#lbA'))paint()}
  async function load(){const r=await api(U('/api/b2lab',{a:'run',id:rid}),undefined,{quiet:1}).catch(()=>null);if(r&&r.ok)R=r}
  function pick(){const d=document.createElement('div');d.className='sheet';d.innerHTML=`<div><div class="row"><h3 class="grow" style="margin:0">📁 選測試資料夾</h3><button class="pill" data-x>✕</button></div><div id="lpP" class="mu" style="font-size:12.5px;margin:8px 0;overflow-wrap:anywhere"></div><div class="row" style="gap:6px"><button class="pill" data-up>⬆ 上一層</button><button class="pill acc grow" data-ok>✔ 用這個資料夾</button></div><div id="lpL" style="margin-top:8px"></div></div>`;document.body.appendChild(d);const close=layer(d);let P='',up='';
    const go=async p=>{const r=await api(U('/api/ig',{a:'dirs',p}),undefined,{quiet:1}).catch(()=>null);if(!r||!r.ok)return toast((r&&r.message)||'讀不到');P=r.path;up=r.up;$('#lpP',d).textContent=P||'選一顆硬碟';$('[data-ok]',d).disabled=!P;$('[data-up]',d).disabled=r.up==null;$('#lpL',d).innerHTML=(r.dirs||[]).map(x=>`<button class="mi" data-dp="${esc(x.p)}" style="text-align:left">📁 ${esc(x.n)}</button>`).join('')||'<div class="mu" style="padding:10px">（這裡沒有子資料夾）</div>'};
    d.onclick=async e=>{if(e.target===d||e.target.closest('[data-x]'))return close();const b=e.target.closest('[data-dp]');if(b)return go(b.dataset.dp);if(e.target.closest('[data-up]'))return go(up||'');if(e.target.closest('[data-ok]')){const r=await post({a:'dir',p:P});if(r.ok){close();R=null;rid='';draw()}}};go((S1&&S1.dir)||'')}
  const add=async()=>{const v=$('#lbQ').value.trim();if(!v)return;const r=await post({a:'q',add:v});if(r.ok){$('#lbQ').value='';draw()}};
  tb.onkeydown=e=>{if(e.target.id==='lbQ'&&e.key==='Enter')add()};
  tb.onchange=async e=>{if(e.target.dataset.m){await post({a:'wf',m:e.target.dataset.m});draw()}if(e.target.id==='lbB'){await post({a:'base',m:e.target.value});draw()}if(e.target.id==='lbS'){rid=e.target.value;R=null;await load();paint()}};
  tb.onclick=async e=>{const b=e.target.closest('[data-l]');if(!b)return;const k=b.dataset.l;if(k==='dir')return pick();if(k==='add')return add();if(k==='q'){Q=b.dataset.q;return paint()}
    if(k==='mk'){const i=+b.dataset.i,v=b.classList.contains('on')?0:+b.dataset.v;const r=await post({a:'mark',id:rid,q:Q,i,v});if(r.ok){await load();paint()}return}
    if(k==='tog')await post({a:'q',tog:b.dataset.q});if(k==='del')await post({a:'q',del:b.dataset.q});if(k==='dl')await post({a:'dl'});if(k==='dls')await post({a:'dl_stop'});if(k==='go'){b.disabled=true;await post({a:'start',kind:KD})}if(k==='kd'){KD=b.dataset.k;LS.set('lbKD',KD);sA='';return paint()}
    if(k==='lock'){await post({a:'lock',id:rid,w:b.dataset.w})}if(k==='unl')await post({a:'lock',w:''});
    if(k==='usem'){const n=(S1.wfs.find(w=>w.model===b.dataset.m)||{}).name;if(!confirm(`AI 大腦 2.0 換成「${n}」？\n\n索引只能用一個模型：做好的要整個重做，資料多的話要好幾天，重做完之前搜尋找不到東西。\n\n確定要換？`))return;const r=await api('/api/ai',{a:'use',name:b.dataset.m}).catch(()=>null);if(r&&r.message)toast(r.message,6000)}if(k==='exam')await post({a:'start',id:rid});if(k==='stop')await post({a:'stop'});draw()};
  draw();T=setInterval(draw,2000)}
async function tB2(){const tb=$('#tb');let T=null,sig='';const N=n=>(+n||0).toLocaleString();   // V0.8.76 🧠 AI 大腦 2.0（上半：資料夾、建索引、進度）
  const post=async(x,quiet)=>{const r=await api('/api/b2',x);if(!quiet&&r&&r.message)toast(r.message);return r};
  tb.innerHTML=`<div id="b2Top"><div class="si"><div class="row" style="gap:6px"><b class="grow">📁 要找的資料夾</b><button class="pill acc" data-b2="add">＋ 加資料夾</button></div>
      <div class="mu" style="font-size:12px;margin-top:4px">每個資料夾自己勾 📷 照片、🎞 影片。子資料夾另外加也可以，已經做好的不會重做。</div><div id="b2Roots" style="margin-top:6px"></div><div id="b2Ex" style="margin-top:8px;border-top:1px solid var(--line);padding-top:8px"></div></div>
    <div class="si" id="b2St"></div>
    <details class="si" id="b2Ai"><summary style="cursor:pointer;font-weight:700;color:var(--strong)">⚙ AI 元件和模型</summary><div id="b2AiB" style="margin-top:8px"><span class="mu">讀取中…</span></div></details></div><div id="b2Low"></div>`;
  function rootsHtml(R){if(!R.length)return '<div class="mu" style="padding:8px 2px">還沒有資料夾：按「＋ 加資料夾」</div>';
    return R.map(r=>`<div class="row" style="gap:6px;align-items:center;margin:4px 0;padding:6px 8px;border:1px solid var(--line,#3a414d);border-radius:10px" data-p="${esc(r.path)}">
      <span class="grow" style="word-break:break-all;font-size:13px">📁 ${esc(r.path)}</span>
      <button class="pill${r.photo?' acc':''}" data-b2="ph" title="照片">📷${r.photo?' ✔':''}</button><button class="pill${r.video?' acc':''}" data-b2="vd" title="影片">🎞${r.video?' ✔':''}</button>
      <button class="pill" data-b2="del" title="不再做這個資料夾（做好的資料留著）">✕</button></div>`).join('')}
  function exHtml(X){return `<div class="row" style="gap:6px;align-items:center"><b class="grow" style="font-size:13.5px">🚫 排除的資料夾${X.length?`（${X.length}）`:''}</b><button class="pill" data-b2="exsug" title="只是建議，不會自己排除">💡 有沒有該排除的</button><button class="pill" data-b2="exadd">＋ 排除資料夾</button></div><div id="b2Sug"></div>
      <div class="mu" style="font-size:12px;margin-top:4px">這些資料夾（含裡面的）不看、不做、也找不到。拿掉排除就回來，做好的不用重做。</div>${X.map(p=>`<div class="row" style="gap:6px;align-items:center;margin:4px 0;padding:5px 8px;border:1px solid var(--line,#3a414d);border-radius:10px"><span class="grow" style="word-break:break-all;font-size:13px">🚫 ${esc(p)}</span><button class="pill" data-b2="exdel" data-x="${esc(p)}">不排除了</button></div>`).join('')}<div class="row" style="gap:8px;margin-top:8px;font-size:13px"><span class="grow">🔹 太小的圖（圖示、表情）</span><select data-b2min style="height:34px">${[[0,'也看'],[64,'小於 64 點不看'],[128,'小於 128 點不看'],[256,'小於 256 點不看']].map(([v,n])=>`<option value="${v}" ${(lastS&&lastS.minpx||0)===v?'selected':''}>${n}</option>`).join('')}</select></div>`}   // V0.9.08
  const hm=t=>{t=Math.max(0,Math.round(+t||0));const d_=Math.floor(t/86400),h=Math.floor(t%86400/3600),m=Math.floor(t%3600/60);return d_?`${d_} 天 ${h} 小時`:h?`${h} 小時 ${m} 分`:m?`${m} 分`:`${t} 秒`};   // V0.8.86
  const fin=t=>{const x=new Date(Date.now()+t*1000),n=new Date();const same=x.toDateString()===n.toDateString();return (same?'今天 ':`${x.getMonth()+1}/${x.getDate()} `)+String(x.getHours()).padStart(2,'0')+':'+String(x.getMinutes()).padStart(2,'0')};
  let spO=false;function stHtml(S){const j=S.job||{},e=(S.ev||{}).job||{},on=!!j.on,run=!!e.run,D=S.diag||{},n=S.n||{},ph=on||run?({scan:'看有哪些檔案',photos:'做照片',videos:'做影片',done:'做完了'}[e.phase||j.phase]||''):'';
    const inf=S.info||{},pct=e.left!=null&&(e.done||e.left)?Math.round((e.done||0)*100/Math.max(1,(e.done||0)+(e.left||0))):null;
    /* V0.8.96 白話寫清楚：現在在做什麼、待做的為什麼沒在做（讓路、出錯等一下再試、沒在跑、硬碟沒接上、不在勾的資料夾裡…） */
    const col={run:'#3ddc84',done:'#3ddc84',yield:'#ffc94d',boot:'#ffc94d',retry:'#ff9f43',idle:'#ff9f43',nomodel:'#ff9f43'}[D.state]||'#8886';
    const dg=D.head?`<div style="margin-top:8px;padding:8px 10px;border-radius:10px;border:1px solid ${col};font-size:13px;line-height:1.5;overflow-wrap:anywhere"><b>${esc(D.head)}</b>
      ${(D.lines||[]).map(x=>`<div style="margin-top:4px;font-size:12.5px;${x[0]==='warn'?'color:var(--orange,#ff9f43)':'opacity:.85'}">${esc(x[1])}</div>`).join('')}
      ${n.bad?`<div style="margin-top:6px"><button class="pill" data-b2="retry">🔁 壞檔再試一次（${N(n.bad)} 個）</button> <button class="pill" data-b2="bad">📋 看是哪些</button></div>`:''}</div>`:'';
    return `<div class="row" style="gap:6px;align-items:center"><b class="grow">🧠 建索引${ph?'：'+ph:''}</b>${on||run?`<button class="pill" data-b2="stop">⏸ 停</button>`:`<button class="pill acc" data-b2="start" ${S.roots&&S.roots.length?'':'disabled'}>▶ 建索引</button>`}</div>
      ${dg}
      ${pct!=null&&run?`<div style="height:6px;border-radius:3px;background:#8883;margin:8px 0 4px;overflow:hidden"><div style="height:100%;width:${pct}%;background:var(--acc,#ff7eb6)"></div></div>`:''}
      ${on||run?`<div class="mu" style="font-size:12.5px;margin-top:4px;word-break:break-all">${esc(e.msg||'準備中…')}</div>`:(e.msg&&D.state!=='idle'&&D.state!=='empty'?`<div class="mu" style="font-size:12.5px;margin-top:4px;word-break:break-all">上次：${esc(e.msg)}</div>`:'')}
      ${e.cur&&run?`<div class="mu" style="font-size:12px;margin-top:2px;word-break:break-all">現在：${esc(String(e.cur).split(/[\\/]/).pop())}</div>`:''}
      ${e.per_hour?`<div class="mu" style="font-size:12px;margin-top:2px">每小時約 ${N(e.per_hour)} 個${e.x&&e.phase==='videos'?`・<b style="color:var(--acc,#ff7eb6)">${e.x}×</b>（1 秒做完 ${e.x} 秒影片）`:''}</div>`:''}
      ${run&&e.phase==='videos'&&(e.rem_sec||e.done_sec)?`<div class="mu" style="font-size:12px;margin-top:2px">🎞 影片還剩約 <b>${hm(e.rem_sec)}</b> 的片（估${e.est_n?`，照做好的 ${N(e.est_n)} 支推算`:'，先用一般畫質估'}，越做越準）・做好 ${hm(e.done_sec)}${e.eta?`・⏱ 預計再 <b>${hm(e.eta)}</b>（${fin(e.eta)} 左右）做完`:''}</div>`:''}
      ${run&&e.phase==='photos'&&e.eta?`<div class="mu" style="font-size:12px;margin-top:2px">⏱ 照片預計再 <b>${hm(e.eta)}</b>（${fin(e.eta)} 左右）做完，接著做影片</div>`:''}
      <div class="mu" style="font-size:12px;margin-top:6px">共 ${N(inf.files)} 個（📷 ${N(inf.photos)}・🎞 ${N(inf.videos)}）・做好 ${N(inf.done)}・待做 <b>${N(inf.todo)}</b>${n.todo_p!=null&&inf.todo?`（📷 ${N(n.todo_p)}・🎞 ${N(n.todo_v)}）`:''}・壞檔 ${N(inf.bad)}${inf.gone?`・<a href="#" data-b2="gone" style="color:inherit">不見了 ${N(inf.gone)}</a>`:''}${S.model?'・模型 '+esc(S.model):'・⚠ 還沒有模型'}</div>
      <label class="row" style="gap:8px;align-items:center;margin-top:8px;font-size:13px;cursor:pointer"><input type="checkbox" data-b2="auto" ${S.auto?'checked':''} style="width:20px;height:20px;flex:none"><span class="grow">每天自動看有沒有新檔（早上 4 點以後一次，有新的就做）</span></label>${(S.speed||[]).length?`<details id="b2Sp" ${spO?'open':''} style="margin-top:8px"><summary class="mu" style="cursor:pointer;font-size:12.5px">📈 每天的速度</summary><table style="width:100%;font-size:12.5px;border-collapse:collapse;margin-top:4px;text-align:right"><tr class="mu"><td style="text-align:left">日期</td><td>照片</td><td>每小時</td><td>影片</td><td>倍速</td></tr>${S.speed.slice().reverse().map(r=>`<tr><td style="text-align:left">${r[0]}</td><td>${N(r[1])}</td><td>${r[2]?N(r[2])+' 張':'—'}</td><td>${N(r[3])}</td><td>${r[4]?r[4]+'×':'—'}</td></tr>`).join('')}</table></details>`:''}
      ${S.err?`<div style="color:var(--orange);font-size:12px;margin-top:4px">${esc(S.err)}</div>`:''}`}
  /* V0.8.98 ⚙ AI 元件和模型（原本在 AI 大腦 1.0 那一頁；1.0 拿掉了，搬到這裡）：裝元件、下載／刪模型、選哪個模型、1.0 留下來的舊資料 */
  let aiS=null,aiSig='',lastS=null,aiFirst=true;const GBm=mb=>mb>=1000?(mb/1000).toFixed(1)+' GB':mb+' MB',GBb=z=>z>=1e9?(z/1e9).toFixed(1)+' GB':z>=1e6?Math.round(z/1e6)+' MB':z>0?'不到 1 MB':'0';
  function aiHtml(A){const cur=A.cur||'',I=A.inst||{},o=A.old||{},od=A.old_del||{},use=cur||(lastS&&lastS.model)||'',lab=n=>((A.models.find(m=>m.name===n)||{}).label||n);
    const old=(o.ready&&!o.files&&!od.msg)?'':`<div style="border-top:1px solid var(--line);margin-top:10px;padding-top:8px"><b>🗑 AI 大腦 1.0 留下來的舊資料</b>
        <div class="mu" style="font-size:12px;margin-top:2px;line-height:1.5">1.0 拿掉了，它以前做的索引、縮圖、抽出來的影片畫面還在硬碟上（Data\\ai）。2.0 用不到這些。按刪掉不會動到 AI 元件、模型和 2.0 的索引。</div>
        <div class="row" style="gap:8px;align-items:center;margin-top:6px;flex-wrap:wrap"><span style="font-size:13px">${od.run?esc(od.msg||'刪除中…'):o.ready?(o.files?`${GBb(o.bytes)}・${N(o.files)} 個檔`:'已經沒有了'):`計算中…${o.files?'（已經數到 '+N(o.files)+' 個檔・'+GBb(o.bytes)+'）':''}`}</span>${o.ready&&o.files&&!od.run?`<button class="pill er" data-b2="ai_old" data-z="${esc(GBb(o.bytes))}">刪掉 1.0 的舊資料</button>`:''}${od.msg&&!od.run?`<span class="mu" style="font-size:12px">${esc(od.msg)}</span>`:''}</div></div>`;
    return `<div style="font-size:13px;line-height:1.5">${A.installed?'✅ AI 元件裝好了':(I.run?'⏳ '+esc(I.msg||'安裝中…'):'還沒裝 AI 元件：一份獨立的 Python（約 300 MB），裝一次就好，不會動到電腦裡別的 Python')}${!I.run&&I.err?`<div style="color:var(--orange)">${esc(I.msg||'')}</div>`:''}</div>
      <div class="row" style="gap:6px;flex-wrap:wrap;margin:6px 0">${A.installed?'':`<button class="pill acc" data-b2="ai_inst" ${I.run?'disabled':''}>① 安裝 AI 元件</button>`}${!A.installed||!A.models.some(m=>m.have)?`<button class="pill" data-b2="ai_quick" ${A.quick?'disabled':''}>⚡ 一鍵準備（裝元件＋下載建議的模型）</button>`:''}
        <label class="pill" style="font-weight:500"><input type="checkbox" id="b2Cpu" ${A.cpu?'checked':''}> 不用顯示卡（只用 CPU，會慢很多）</label></div>
      ${A.gpu&&A.gpu.name?`<div class="mu" style="font-size:12px">這台的顯示卡：${esc(A.gpu.name)}${A.gpu.tip?'・'+esc(A.gpu.tip):''}</div>`:''}
      <div style="font-weight:700;margin-top:10px;color:var(--strong)">模型${use?`：現在用 ${esc(lab(use))}`:''}</div>
      <div class="mu" style="font-size:12px;line-height:1.5">索引只能用一個模型；換模型＝整個索引重做。</div>
      ${A.models.map(m=>{const d=m.dl||{},isU=m.name===use;return `<div style="border:1px solid ${isU?'var(--acc,#ff7eb6)':'var(--line,#3a414d)'};border-radius:10px;padding:8px 10px;margin:6px 0" data-m="${esc(m.name)}" data-l="${esc(m.label)}">
          <div class="row" style="gap:6px;align-items:baseline;flex-wrap:wrap"><b class="grow">${esc(m.label)}</b><span class="mu" style="font-size:12px">${esc(m.lang)}・${esc(m.tier)}・${GBm(m.mb)}</span></div>
          <div class="mu" style="font-size:12px;margin-top:2px;line-height:1.45">${esc(m.note)}</div>
          <div class="row" style="gap:6px;margin-top:6px;flex-wrap:wrap;align-items:center">${d.run?`<span style="font-size:12.5px">${esc(d.msg||'下載中…')}</span><button class="pill" data-b2="ai_dls">停止下載</button>`:m.have?(isU?`<span style="font-size:12.5px">✔ ${cur?'索引用的就是這個':'建索引會用這個'}</span>`:`<button class="pill" data-b2="ai_use" data-cur="${cur?1:''}">${cur?'換成這個（整個重做）':'用這個'}</button><button class="pill" data-b2="ai_rm">🗑 刪掉檔案</button>`):`<button class="pill" data-b2="ai_dl" ${A.installed?'':'disabled'}>⬇ 下載（${GBm(m.mb)}）</button>${d.msg?`<span class="mu" style="font-size:12px">${esc(d.msg)}</span>`:''}`}</div></div>`}).join('')}${old}`}
  async function drawAi(force){const el=$('#b2Ai');if(!el)return;const act=aiS&&((aiS.inst||{}).run||aiS.quick||aiS.models.some(m=>(m.dl||{}).run)||(aiS.old_del||{}).run||(el.open&&aiS.old&&!aiS.old.ready));
    if(!force&&!act&&!(el.open&&Date.now()-(drawAi.t||0)>10000))return;drawAi.t=Date.now();   /* 收著、也沒有東西在跑：不用一直問 */
    const A=await api('/api/ai',undefined,{quiet:1}).catch(()=>null);if(!A||!A.ok||!$('#b2AiB'))return;aiS=A;
    if(aiFirst){aiFirst=false;if(!A.installed||!A.models.some(m=>m.have))el.open=true}
    const h=JSON.stringify(A)+'|'+((lastS&&lastS.model)||'');if(h===aiSig)return;aiSig=h;$('#b2AiB').innerHTML=aiHtml(A)}
  async function draw(){if(!$('#b2Top'))return clearInterval(T);const S=await api('/api/b2',undefined,{quiet:1}).catch(()=>null);if(!S||!$('#b2Top'))return;lastS=S;drawAi();
    window._b2R=S.roots||[];const h=JSON.stringify([S.roots,S.ex,S.job,(S.ev||{}).job,S.info,S.model,S.err,S.diag,S.n,S.auto,S.speed,S.minpx]);if(h===sig||(document.activeElement&&document.activeElement.matches('[data-b2min]')))return;sig=h;spO=!!$('#b2Sp[open]');$('#b2Roots').innerHTML=rootsHtml(S.roots||[]);$('#b2Ex').innerHTML=exHtml(S.ex||[]);$('#b2St').innerHTML=stHtml(S)}
  async function pick(ex){const d=document.createElement('div');d.style.cssText='position:fixed;inset:0;z-index:9000;background:#0009;display:flex;align-items:flex-end;justify-content:center';
    d.innerHTML=`<div style="background:var(--panel,#1b1f27);border:1px solid var(--line,#3a414d);border-radius:16px 16px 0 0;width:min(900px,100%);max-height:92vh;display:flex;flex-direction:column;padding:10px">
      <div class="row" style="gap:6px"><b class="grow">${ex?"🚫 排除哪些資料夾":"📁 加哪些資料夾／檔案"}</b><button class="pill" data-x>✕</button></div><div id="bpP" class="mu" style="font-size:12px;margin:6px 0;word-break:break-all"></div>
      <div id="bpS" style="overflow:auto;flex:1;min-height:120px"><div id="bpL"></div><div id="bpM"></div><div id="bpG" style="display:grid;grid-template-columns:repeat(auto-fill,minmax(104px,1fr));gap:4px"></div><div id="bpMore"></div></div>
      <div class="row" style="gap:6px;margin-top:8px;flex-wrap:wrap"><button class="pill" data-up>⬆ 上一層</button><span class="grow"></span>
        <label class="pill" ${ex?'style="display:none"':''}><input type="checkbox" id="bpPh" checked> 📷</label><label class="pill" ${ex?'style="display:none"':''}><input type="checkbox" id="bpVd" checked> 🎞</label><button class="pill acc" data-ok>${ex?"🚫 排除這個":"✔ 加這個"}</button><button class="pill acc" data-okm style="display:none"></button></div>
      <div id="bpN" style="font-size:12px;margin-top:4px;color:var(--acc,#ff7eb6);word-break:break-all"></div><div class="mu" style="font-size:11.5px;margin-top:2px">${ex?'要排除的打勾（點進子資料夾也能勾，回上一層勾的都還在）；都不勾＝排除現在這個資料夾':'資料夾、影片、圖片都可以打勾（點進子資料夾也能勾，回上一層勾的都還在）；都不勾＝加現在這個資料夾'}</div></div>`;
    document.body.appendChild(d);const close=layer(d);let P='';const SEL=new Set();   // V0.8.83 可以複選：子資料夾裡也能勾，回上一層原本勾的還在
    const GB=z=>z>=1e9?(z/1e9).toFixed(z>=1e11?0:1)+' GB':z>=1e6?Math.round(z/1e6)+' MB':z>0?'<1 MB':'0';
    let gq=0;const cnts=async(L,my)=>{   // V0.8.84 每個資料夾：幾支影片、幾張圖片、加起來多大（zip 之類不算）；背景慢慢數、記 3 天，還沒好的寫「計算中…」過一下再問
      let left=L;while(left.length&&my===gq&&d.isConnected){const r=await api('/api/b2',{a:'counts',paths:left},{quiet:1}).catch(()=>null);if(my!==gq||!r||!r.ok)return;
        for(const [p,c] of Object.entries(r.items||{})){const el=[...d.querySelectorAll('[data-cn]')].find(e=>e.dataset.cn===p);if(el)el.textContent=(c.v||c.p)?`🎞 ${N(c.v)} 支・📷 ${N(c.p)} 張・${GB(c.z)}`:'（沒有影片、圖片）'}
        left=r.pending||[];if(left.length)await new Promise(ok=>setTimeout(ok,2500))}};
    let cq=0;const selUI=()=>{const n=SEL.size,b=$('[data-okm]',d);b.style.display=n?'':'none';b.textContent=ex?'🚫 排除勾的':'✔ 加勾的';$('[data-ok]',d).style.display=n?'none':'';const N_=$('#bpN',d);   // V0.8.83 寫照片／影片數（外層、裡層都勾只算一次）
      if(!n){N_.textContent='';return}N_.textContent='已選：計算中…';const my=++cq;
      const ask=()=>api('/api/b2',{a:'count',paths:[...SEL]},{quiet:1}).then(r=>{if(my!==cq||!r||!r.ok||!d.isConnected)return;const m=r.more?'至少 ':'';N_.textContent=`已選：🎞 ${m}${N(r.v)} 支・📷 ${m}${N(r.p)} 張・${m}${GB(r.z)}`+(r.more?'（還在數…）':'');if(r.more)setTimeout(ask,2500)}).catch(()=>{});ask()};
    // V0.8.85 像檔案總管：上面子資料夾、中間一條「這一層幾支影片、幾張圖片、多大」＋排序＋全選、下面縮圖（影片一個畫面、圖片小圖）
    let FL=[],shown=0,srt=LS.get('b2PickSort','name');
    const fdt=t=>{const x=new Date(t*1000);return `${x.getFullYear()}/${x.getMonth()+1}/${x.getDate()}`};
    const tile=f=>`<label style="position:relative;display:block;cursor:pointer;border-radius:6px;overflow:hidden;background:#8882">
        <img loading="lazy" src="${U('/api/b2',{a:'pth',p:f.p})}" onerror="this.style.visibility='hidden'" style="width:100%;aspect-ratio:1;object-fit:cover;display:block">
        <input type="checkbox" data-ck="${esc(f.p)}" ${SEL.has(f.p)?'checked':''} style="position:absolute;left:4px;top:4px;width:20px;height:20px">
        ${f.k==='v'?'<span style="position:absolute;right:3px;top:3px;background:#000b;color:#fff;font-size:10px;padding:1px 4px;border-radius:4px">🎞</span>':''}
        <div style="position:absolute;left:0;right:0;bottom:0;background:#000a;color:#fff;font-size:10px;padding:2px 4px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis" title="${esc(f.n)}">${esc(f.n)}<br><span style="opacity:.8">${GB(f.z)}・${fdt(f.t)}</span></div></label>`;
    const sortF=()=>{const c=new Intl.Collator('zh-Hant',{numeric:true});FL.sort(srt==='date'?(a,b)=>b.t-a.t:srt==='size'?(a,b)=>b.z-a.z:(a,b)=>c.compare(a.n,b.n))};
    const paintF=more=>{const g=$('#bpG',d);if(!more){g.innerHTML='';shown=0}const L=FL.slice(shown,shown+300);g.insertAdjacentHTML('beforeend',L.map(tile).join(''));shown+=L.length;
      $('#bpMore',d).innerHTML=shown<FL.length?`<button class="pill" data-fmore style="width:100%;margin:6px 0">再顯示 ${N(Math.min(300,FL.length-shown))} 個（共 ${N(FL.length)}）</button>`:''};
    const mid=r=>{const all=FL.length&&FL.every(f=>SEL.has(f.p));$('#bpM',d).innerHTML=`<div class="row" style="gap:6px;align-items:center;flex-wrap:wrap;margin:8px 0 6px;padding:6px 8px;border-radius:8px;background:#8881">
        <b style="font-size:12.5px" class="grow">這一層：🎞 ${N(r.v)} 支・📷 ${N(r.p)} 張・${GB(r.z)}${r.more?'（太多，只列前 5000 個）':''}</b>
        ${[['name','名稱'],['date','日期'],['size','大小']].map(([k,n])=>`<button class="pill${srt===k?' acc':''}" data-fs="${k}" style="height:26px;padding:0 8px">${n}</button>`).join('')}
        <label class="pill" style="height:26px;padding:0 8px"><input type="checkbox" data-fall ${all?'checked':''}> 全選</label></div>`};
    let lq=0;const files=async()=>{const my=++lq;$('#bpM',d).innerHTML='';$('#bpG',d).innerHTML='';$('#bpMore',d).innerHTML='';FL=[];if(!P||ex)return;
      $('#bpM',d).innerHTML='<div class="mu" style="font-size:12px;margin:8px 2px">讀取這一層的影片、圖片…</div>';
      const r=await api('/api/b2',{a:'ls',folder:P},{quiet:1}).catch(()=>null);if(my!==lq||!d.isConnected)return;if(!r||!r.ok){$('#bpM',d).innerHTML='';return}
      FL=r.files||[];d._ls=r;if(!FL.length){$('#bpM',d).innerHTML='';return}sortF();mid(r);paintF(false)};
    const go=async p=>{const r=await api(U('/api/ig',{a:'dirs',p}),undefined,{quiet:1}).catch(()=>null);if(!r||!r.ok){toast((r&&r.message)||'讀不到');return}P=r.path;d._up=r.up;
      $('#bpP',d).textContent=P||'選一顆硬碟';$('[data-ok]',d).disabled=!P;$('[data-up]',d).disabled=r.up==null;
      $('#bpL',d).innerHTML=(r.dirs||[]).map(x=>`<div class="row" style="gap:6px;align-items:center;margin:3px 0"><label style="padding:6px 4px;display:flex;align-items:center" title="勾起來（可以勾好幾個）"><input type="checkbox" data-ck="${esc(x.p)}" ${SEL.has(x.p)?'checked':''} style="width:20px;height:20px"></label><button class="pill grow" data-dp="${esc(x.p)}" style="display:block;text-align:left;font-weight:500">📁 ${esc(x.n)}${P?`<div class="mu" data-cn="${esc(x.p)}" style="font-size:11px;font-weight:400;margin-top:2px">計算中…</div>`:''}</button></div>`).join('')||'<div class="mu" style="padding:10px">（這裡沒有子資料夾）</div>';selUI();if(P)cnts((r.dirs||[]).map(x=>x.p),++gq);else gq++;$('#bpS',d).scrollTop=0;files()};
    d.onclick=async e=>{if(e.target===d||e.target.closest('[data-x]'))return close();const b=e.target.closest('[data-dp]');if(b)return go(b.dataset.dp);
      if(e.target.closest('[data-up]'))return go(d._up||'');
      const ck=e.target.closest('[data-ck]');if(ck){ck.checked?SEL.add(ck.dataset.ck):SEL.delete(ck.dataset.ck);if(d._ls&&FL.length)mid(d._ls);return selUI()}
      const fa=e.target.closest('[data-fall]');if(fa){FL.forEach(f=>fa.checked?SEL.add(f.p):SEL.delete(f.p));d.querySelectorAll('#bpG [data-ck]').forEach(c=>c.checked=fa.checked);return selUI()}
      const fs=e.target.closest('[data-fs]');if(fs){srt=fs.dataset.fs;LS.set('b2PickSort',srt);sortF();mid(d._ls);paintF(false);return}
      if(e.target.closest('[data-fmore]'))return paintF(true);
      if(ex&&(e.target.closest('[data-okm]')||e.target.closest('[data-ok]'))){const L=e.target.closest('[data-okm]')?[...SEL]:[P];const r=await post({a:'ex_add',paths:L});if(r&&r.ok){close();sig='';draw();reload()}return}
      if(e.target.closest('[data-okm]')){const ph=$('#bpPh',d).checked,vd=$('#bpVd',d).checked;if(!ph&&!vd)return toast('照片、影片至少勾一個');let ok=0,bad=[];
        const T_=(await api('/api/b2',{a:'top',paths:[...SEL]},{quiet:1}).catch(()=>null)||{}).paths||[...SEL];   // 外層有勾的，裡層不用再加
        for(const p of T_){const r=await post({a:'root_add',path:p,photo:ph,video:vd},1);r.ok?ok++:bad.push(r.message||p)}
        toast(`✔ 加好 ${ok} 個`+(bad.length?`；沒加到 ${bad.length} 個：${bad[0]}`:''));close();sig='';draw();return}
      if(e.target.closest('[data-ok]')){const ph=$('#bpPh',d).checked,vd=$('#bpVd',d).checked;if(!ph&&!vd)return toast('照片、影片至少勾一個');const r=await post({a:'root_add',path:P,photo:ph,video:vd},1);
        if(r.ok){toast('✔ 加好了：'+P);close();sig='';draw()}else toast(r.message||'沒加到')}};
    go('')}
  $('#b2Ai').addEventListener('toggle',()=>{if($('#b2Ai').open)drawAi(true)});
  $('#b2Top').addEventListener('change',async e=>{if(e.target.matches('[data-b2min]')){const v=+e.target.value;e.target.blur();await post({a:'minpx',v});sig='';draw();return}if(e.target.id!=='b2Cpu')return;const r=await api('/api/ai',{a:'cpu',v:e.target.checked});if(r&&r.message)toast(r.message);drawAi(true)});
  $('#b2Top').onclick=async e=>{const b=e.target.closest('[data-b2]');if(!b)return;const k=b.dataset.b2,row=b.closest('[data-p]'),p=row&&row.dataset.p;
    if(k.startsWith('ai_')){const m=b.closest('[data-m]'),name=m&&m.dataset.m,lab=m&&m.dataset.l,done=((lastS&&lastS.n)||{}).done||0;let body=null;
      if(k==='ai_inst')body={a:'install'};if(k==='ai_quick')body={a:'quick'};if(k==='ai_dl')body={a:'dl',name};if(k==='ai_dls')body={a:'dl_stop',name};
      if(k==='ai_rm'){if(!confirm(`刪掉「${lab}」的檔案？\n之後要用得重新下載。`))return;body={a:'rm',name}}
      if(k==='ai_use'){if(b.dataset.cur&&!confirm(`換成「${lab}」？\n\n索引只能用一個模型。換了以後，現在做好的 ${N(done)} 個要整個重做（資料多的話要好幾天），重做完之前搜尋找不到東西。\n\n確定要換？`))return;body={a:'use',name}}
      if(k==='ai_old'){if(!confirm(`刪掉 AI 大腦 1.0 留下來的舊資料（${b.dataset.z}）？\n\n刪掉就救不回來。AI 大腦 2.0 的索引、AI 元件、模型都不會動。`))return;body={a:'old_del'}}
      if(!body)return;b.disabled=true;const r=await api('/api/ai',body).catch(()=>null);if(r&&r.message)toast(r.message,6000);aiSig='';await drawAi(true);sig='';draw();return}
    if(k==='bad'||k==='gone'){e.preventDefault();F.st=k==='bad'?-1:2;F.q='';F.like=null;$('#b2Q').value='';reload();$('#b2Low').scrollIntoView({behavior:'smooth'});return}
    if(k==='auto'){const r=await post({a:'auto',v:!(lastS&&lastS.auto)});sig='';draw();return}
    if(k==='add')return pick();
    if(k==='exadd')return pick(true);
    if(k==='exsug'){b.disabled=true;const r=await api('/api/b2',{a:'ex_sug'},{quiet:1}).catch(()=>null);b.disabled=false;const L=(r&&r.rows)||[];$('#b2Sug').innerHTML=L.length?`<div class="mu" style="font-size:12px;margin-top:6px">看起來是程式或遊戲的（只是建議，要按才會排除）：</div>`+L.map(x=>`<div class="row" style="gap:6px;align-items:center;margin:4px 0;font-size:13px"><span class="grow" style="word-break:break-all">📁 ${esc(x.p)}<br><span class="mu" style="font-size:12px">${N(x.n)} 個檔${x.bad?`・打不開 ${N(x.bad)}`:''}・${esc(x.why)}</span></span><button class="pill" data-b2="exone" data-x="${esc(x.p)}">🚫 排除</button></div>`).join(''):`<div class="mu" style="font-size:12.5px;margin-top:6px">✔ ${esc((r&&r.message)||'讀不到')}</div>`;return}
    if(k==='exone'){if(!confirm('排除這個資料夾？（之後可以拿掉）\n'+b.dataset.x))return;b.disabled=true;await post({a:'ex_add',paths:[b.dataset.x]});sig='';draw();reload();return}
    if(k==='exdel'){if(!confirm('不排除了？\n'+b.dataset.x))return;b.disabled=true;await post({a:'ex_del',path:b.dataset.x});sig='';draw();reload();return}
    if(k==='ph'||k==='vd'){const on=!b.classList.contains('acc');await post(k==='ph'?{a:'root_set',path:p,photo:on}:{a:'root_set',path:p,video:on},1)}
    if(k==='del'){if(!confirm('不再做這個資料夾？\n'+p+'\n（已經做好的資料留著，之後加回來不用重做）'))return;await post({a:'root_del',path:p},1)}
    if(k==='start')await post({a:'start'});
    if(k==='stop')await post({a:'stop'});
    if(k==='retry'){if(!confirm('壞檔再試一次？\n以前因為硬碟太忙、被限速、顯示卡出錯而失敗的，可以救回來；真的壞掉的試完還是會回到壞檔。'))return;await post({a:'retry_bad'})}
    sig='';draw()};
  // ---- V0.8.77 下半：搜尋、篩選、位置＋子資料夾、結果格子（捲到底載入更多；沒打字就列全部）
  let F=LS.get('b2F',null)||{kind:'',folder:'',q:''},items=[],total=0,busy=false,end=false,src='list',shown=0,gen=0;
  const fmtT=t=>{t=Math.max(0,Math.round(+t||0));const h=Math.floor(t/3600),m=Math.floor(t%3600/60),s_=t%60;return (h?h+':'+String(m).padStart(2,'0'):m)+':'+String(s_).padStart(2,'0')};
  const base=p=>String(p||'').split(/[\\/]/).pop();
  $('#b2Low').innerHTML=`<div class="si" id="b2Bar" style="position:sticky;top:var(--hh,96px);z-index:5;box-shadow:0 6px 14px #0008;background:var(--panel,#1b1f27);opacity:1"><form id="b2F" class="row" style="gap:6px" autocomplete="off"><input id="b2Q" class="grow" type="search" placeholder="🔍 打字找（照片＋影片）：海邊、狗狗、跳舞…" autocomplete="off" autocorrect="off" autocapitalize="off" spellcheck="false" style="min-width:0">
      <button class="pill acc">找</button><button type="button" class="pill" data-img title="以圖找圖：選一張照片，找像的">📷</button><input type="file" id="b2Im" accept="image/*" style="display:none"></form>
      <div class="row" style="gap:6px;margin-top:8px;flex-wrap:wrap" id="b2K"></div></div><div class="si">
      <style>#b2Loc a{color:var(--acc,#ff7eb6);text-decoration:none;font-weight:600}</style><div id="b2Loc" class="mu" style="font-size:12px;margin-top:8px;word-break:break-all"></div><div id="b2Dirs" style="display:grid;grid-template-columns:repeat(auto-fill,minmax(130px,1fr));gap:6px;margin-top:6px"></div></div>
    <div id="b2BadD"></div><div id="b2Info" class="mu" style="font-size:12.5px;margin:6px 2px"></div>
    <style>#b2G.lay-rows::after{content:'';flex-grow:999999}</style><div id="b2G" style="display:grid;grid-template-columns:repeat(auto-fill,minmax(110px,1fr));gap:4px"></div><div id="b2End" style="height:40px"></div>`;
  $('#b2Q').value=F.q||'';
  F.st=0;if(F.like&&F.like.img)F.like=null;const save=()=>LS.set('b2F',{...F,st:0,like:F.like&&!F.like.img?F.like:null});
  let lay=LS.get('b2Lay','grid'),cols=+LS.get('b2Cols',innerWidth<600?3:6)||3;/* V0.8.90 每排幾個（像縮放：少＝圖大） */const LAYS=[['grid','⬜ 方格'],['rows','🧱 原比例・一排一排'],['mason','🧩 原比例・瀑布流（直橫交錯）'],['big','🖼 大圖・一排一個']];
  const applyLay=()=>{const g=$('#b2G');if(!g)return;g.className='lay-'+lay;g.style.cssText=lay==='rows'?'display:flex;flex-wrap:wrap;gap:4px':lay==='mason'?`display:block;column-count:${cols};column-gap:4px`:lay==='big'?'display:block':`display:grid;grid-template-columns:repeat(${cols},1fr);gap:4px`;const c_=$('#b2Cn');if(c_)c_.textContent=lay==='big'?'1':cols};
  function kinds(){$('#b2K').innerHTML=[['','全部'],['p','📷 照片'],['v','🎞 影片']].map(([k,n])=>`<button class="pill${F.kind===k?' acc':''}" data-k2="${k}">${n}</button>`).join('')
      +`<select id="b2D" class="pill" title="照日期" style="height:30px">${[['','📅 全部日期'],['1','今天'],['7','7 天內'],['30','30 天內'],['365','一年內'],['c','自己選…']].map(([k,n])=>`<option value="${k}" ${(F.d||'')===k?'selected':''}>${n}</option>`).join('')}</select>`+(F.d==='c'?`<input type="date" id="b2D0" class="pill" style="height:30px" value="${F.d0||''}">～<input type="date" id="b2D1" class="pill" style="height:30px" value="${F.d1||''}">`:'')
      +(F.st?`<button class="pill acc" data-k2="st">✕ ${F.st===-1?'只看壞檔':'只看不見了的'}</button>`:'')+(F.like?`<button class="pill acc" data-k2="lk">✕ 找像「${esc(F.like.n)}」的</button>`:'')
      +`<select id="b2Lay" class="pill" title="結果怎麼排" style="height:30px">${LAYS.map(([k,n])=>`<option value="${k}" ${lay===k?'selected':''}>${n}</option>`).join('')}</select><button class="pill" data-lay title="切換排法">🔀</button><span class="pill" style="display:inline-flex;align-items:center;gap:2px;padding:0 4px;height:30px" title="每排幾個（少＝圖大、多＝圖小）"><button class="pill" data-cz="-1" style="height:24px;padding:0 8px" title="少一個（圖變大）">－</button><span style="font-size:12px">每排 <b id="b2Cn">${lay==='big'?1:cols}</b> 個</span><button class="pill" data-cz="1" style="height:24px;padding:0 8px" title="多一個（圖變小）">＋</button></span>`+(F.q?`<button class="pill" data-k2="clr">✕ 清掉「${esc(F.q)}」</button>`:'')}
  async function loc(){const r=await api('/api/b2',{a:'dirs',folder:F.folder||''},{quiet:1}).catch(()=>null);if(!r||!r.ok){$('#b2Dirs').innerHTML='';return}
    const roots=(window._b2R||[]).map(x=>x.path);const R=roots.find(x=>F.folder&&(F.folder===x||F.folder.startsWith(x.replace(/[\\/]+$/,'')+'/')||F.folder.startsWith(x.replace(/[\\/]+$/,'')+'\\')));
    let crumbs=`<a href="#" data-loc="">🏠 全部資料夾</a>`;
    if(F.folder&&R){const rest=F.folder.slice(R.length).split(/[\\/]/).filter(Boolean);let acc=R;crumbs+=` › <a href="#" data-loc="${esc(R)}">${esc(R)}</a>`;
      rest.forEach(n=>{acc=acc.replace(/[\\/]+$/,'')+(R.includes('\\')?'\\':'/')+n;crumbs+=` › <a href="#" data-loc="${esc(acc)}">${esc(n)}</a>`})}
    $('#b2Loc').innerHTML='📍 '+crumbs;
    $('#b2Dirs').innerHTML=(r.dirs||[]).map(d=>`<button class="pill" data-loc="${esc(d.path)}" style="display:block;text-align:left;padding:6px 8px;height:auto;white-space:normal;line-height:1.3">
      <div style="font-weight:600;word-break:break-all;font-size:12.5px">📁 ${esc(F.folder?d.name:d.path)}</div><div class="mu" style="font-size:11px">📷 ${N(d.p)}・🎞 ${N(d.v)}・好了 ${N(d.done)}／${N(d.n)}</div></button>`).join('')}
  const dr=()=>{const day=n=>{const x=new Date();x.setHours(0,0,0,0);return x/1000-(n-1)*86400};if(!F.d)return {};if(F.d!=='c')return {t0:day(+F.d)};return {t0:F.d0?new Date(F.d0+'T00:00')/1000:0,t1:F.d1?new Date(F.d1+'T00:00')/1000+86400:0}};   // V0.9.02 日期篩選
  const rowc=x=>`<div style="display:flex;gap:8px;align-items:baseline;padding:7px 4px;border-bottom:1px solid var(--line);font-size:13px;grid-column:1/-1;column-span:all;width:100%"><span>${x.kind==='v'?'🎞':'📷'}</span><span class="grow" style="overflow-wrap:anywhere;min-width:0"><b>${esc(base(x.path))}</b>${x.why?`<span style="color:var(--orange,#ff9f43)">・${esc(x.why)}</span>`:''}<div class="mu" style="font-size:11.5px">${esc(String(x.path).slice(0,-base(x.path).length-1))}</div></span><span class="mu" style="white-space:nowrap;font-size:12px">${fmtB(x.size)}</span></div>`;
  function cell(x){if(F.st)return rowc(x);const st=x.state,bad=st===-1,todo=st===0,v=x.kind==='v';
    const tag=bad?`<span style="position:absolute;left:3px;top:3px;background:#c33d;color:#fff;font-size:10px;padding:1px 4px;border-radius:4px" title="${esc(x.err||'')}">壞檔</span>`:todo?`<span style="position:absolute;left:3px;top:3px;background:#0009;color:#fff;font-size:10px;padding:1px 4px;border-radius:4px">⏳ 還沒做</span>`:'';
    const tm=v?`<span style="position:absolute;right:3px;bottom:3px;background:#000b;color:#fff;font-size:10.5px;padding:1px 4px;border-radius:4px">${x.ts!=null&&src==='search'?'▶ '+fmtT(x.ts):'🎞 '+(x.dur?fmtT(x.dur):'')}</span>`:'';
    const segs=v&&x.segs&&x.segs.length>1?`<span style="position:absolute;left:3px;bottom:3px;background:#000b;color:#fff;font-size:10px;padding:1px 4px;border-radius:4px">${x.segs.length} 段</span>`:'';const dp=x.dup&&x.dup.length?`<span title="${esc('一樣的還有：\n'+x.dup.join('\n'))}" style="position:absolute;left:3px;top:3px;background:#000b;color:#ffc94d;font-size:10.5px;padding:1px 5px;border-radius:4px">＋${x.dup.length} 份一樣的</span>`:'';
    const ar=lay==='grid'?1:(+x.ar||1),H=lay==='rows'?Math.max(40,(($('#b2G')||{}).clientWidth||innerWidth)/cols*0.9):0;   // V0.8.87 排法：方格／原比例一排一排／瀑布流／大圖
    const box=lay==='rows'?`flex-grow:${ar};flex-basis:${(ar*H).toFixed(1)}px;`:lay==='mason'?`display:inline-block;width:100%;margin:0 0 4px;break-inside:avoid;aspect-ratio:${ar};`:lay==='big'?`aspect-ratio:${ar};max-height:85vh;margin:0 auto 6px;width:min(100%,${(85*ar).toFixed(1)}vh);`:'aspect-ratio:1;';
    return `<div data-i="${x._i}" style="position:relative;${box}background:#8882;border-radius:6px;overflow:hidden;cursor:pointer">${lay==='rows'?`<i style="display:block;padding-bottom:${(100/ar).toFixed(2)}%"></i>`:''}${st===1||src==='search'?`<img loading="lazy" src="${U('/api/b2',{a:'th',id:x.id})}" data-n="${esc(base(x.path))}" onerror="aiBad(this)" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover">`:`<div class="mu" style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-size:11px;padding:4px;text-align:center;word-break:break-all">${v?'🎞':'📷'} ${esc(base(x.path))}</div>`}${tag}${tm}${segs}${dp}${st===1?`<button data-lk="${x._i}" title="找像這個的" aria-label="找像這個的" style="position:absolute;right:0;top:0;width:34px;height:34px;border:0;background:transparent;font-size:14px;opacity:.8;text-shadow:0 0 4px #000">🔍</button>`:''}</div>`}
  function paint(more){const g=$('#b2G');if(!g)return;const L=items.slice(more?shown:0,(more?shown:0)+60);if(!more){g.innerHTML='';shown=0}g.insertAdjacentHTML('beforeend',L.map(cell).join(''));shown+=L.length}
  async function load(reset){if(busy&&!reset)return;const my=reset?++gen:gen;busy=true;
    try{if(reset){items=[];shown=0;end=false;$('#b2G').innerHTML='';$('#b2Info').textContent='讀取中…'}
      if((F.q||F.like)&&!F.st){src='search';if(reset){const r=await api('/api/b2',{a:'search',q:F.like?'':F.q,kind:F.kind,folder:F.folder||'',lim:300,...dr(),...(F.like?(F.like.img?{img:F.like.img}:{like:F.like.id,t:F.like.t}):{})});if(my!==gen)return;
          if(!r.ok){$('#b2Info').textContent=r.message||'找不到';end=true;return}items=(r.items||[]).map((x,i)=>Object.assign(x,{_i:i,state:1}));end=true;
          $('#b2Info').textContent=`找到 ${N(items.length)} 個（從 ${N(r.n_frames)} 張畫面裡找，${r.ms} 毫秒）`+((r.terms||[]).length?`・要同時有：${r.terms.join('＋')}`:'')+(items.length?'':'：換個說法試試')}
        if(shown<items.length)paint(shown>0);return}
      src='list';if(end){return}
      const r=await api('/api/b2',{a:'list',folder:F.folder||'',kind:F.kind,off:items.length,lim:120,st:F.st||null,...dr()});if(my!==gen)return;
      if(!r||r.ok===false){$('#b2Info').textContent=(r&&r.message)||'讀不到';end=true;return}
      const L=(r.items||[]).map((x,i)=>Object.assign(x,{_i:items.length+i}));items=items.concat(L);total=r.total;end=items.length>=total||!L.length;
      $('#b2Info').textContent=total?F.st?(F.st===-1?`壞檔 ${N(total)} 個`:`不見了 ${N(total)} 個（硬碟上找不到了，只剩索引裡的紀錄）`):`共 ${N(total)} 個（沒打字＝全部列出，包括還沒做的）`:F.st||F.d?'沒有符合的':'這裡還沒有檔案：上面加資料夾、按 ▶ 建索引';if(F.st===2&&total)$('#b2Info').insertAdjacentHTML('beforeend',' <button class="pill" data-gc>🧹 從索引清掉</button>');
      const g=$('#b2G');g.insertAdjacentHTML('beforeend',L.map(cell).join(''));shown=items.length}
    finally{if(my===gen)busy=false}}
  async function badD(){const el=$('#b2BadD');if(!el)return;if(F.st!==-1){el.innerHTML='';return}el.innerHTML='<div class="si"><span class="mu">看壞檔都在哪些資料夾…</span></div>';   // V0.9.08 壞檔都在哪，一鍵排除
    const r=await api('/api/b2',{a:'bad_dirs'},{quiet:1}).catch(()=>null);if(!$('#b2BadD')||F.st!==-1)return;const L=(r&&r.rows)||[];el.innerHTML=L.length?`<div class="si"><b>壞檔最多的資料夾</b><div class="mu" style="font-size:12px;margin-top:2px">如果是程式、遊戲的資料夾，按「排除」就不會再看它。</div>${L.map(x=>`<div class="row" style="gap:6px;align-items:center;padding:6px 0;border-bottom:1px solid var(--line)"><span class="grow" style="word-break:break-all;font-size:13px">📁 ${esc(x.p)}<div class="mu" style="font-size:12px">壞檔 ${N(x.bad)}／共 ${N(x.n)} 個</div></span><button class="pill" data-exb="${esc(x.p)}">🚫 排除</button></div>`).join('')}</div>`:'';
    el.onclick=async e=>{const b=e.target.closest('[data-exb]');if(!b||!confirm('排除這個資料夾（含裡面的）？\n'+b.dataset.exb+'\n\n不會刪檔案，之後可以拿掉排除。'))return;b.disabled=true;const r=await post({a:'ex_add',paths:[b.dataset.exb]});if(r&&r.ok){sig='';draw();reload()}}}
  function reload(){save();kinds();applyLay();loc();badD();load(true)}
  const setLay=k=>{lay=k;LS.set('b2Lay',lay);applyLay();const L=items.slice(0,Math.max(shown,60));$('#b2G').innerHTML=L.map(cell).join('');shown=L.length;const se=$('#b2Lay');if(se)se.value=lay};
  $('#b2Low').addEventListener('change',e=>{if(e.target.id==='b2Lay')setLay(e.target.value);if(e.target.id==='b2D'){F.d=e.target.value;return reload()}if(e.target.id==='b2D0'||e.target.id==='b2D1'){F[e.target.id==='b2D0'?'d0':'d1']=e.target.value;return reload()}
    if(e.target.id==='b2Im'){const f=e.target.files[0];e.target.value='';if(!f)return;createImageBitmap(f,{imageOrientation:'from-image'}).then(b=>{const k=Math.min(1,640/Math.max(b.width,b.height)),c=document.createElement('canvas');c.width=Math.max(1,b.width*k);c.height=Math.max(1,b.height*k);c.getContext('2d').drawImage(b,0,0,c.width,c.height);F.like={img:c.toDataURL('image/jpeg',.88).split(',')[1],n:f.name.slice(0,20)};F.q='';F.st=0;$('#b2Q').value='';reload()}).catch(()=>toast('這張圖打不開（HEIC 要先轉成 JPG）'))}});
  $('#b2F').onsubmit=e=>{e.preventDefault();F.q=$('#b2Q').value.trim();F.like=null;F.st=0;$('#b2Q').blur();reload()};
  $('#b2Low').onclick=e=>{if(e.target.closest('[data-img]'))return $('#b2Im').click();if(e.target.closest('[data-gc]')){if(confirm(`從索引清掉「不見了」的 ${N(total)} 個？\n硬碟上本來就找不到了，這裡只清索引裡的紀錄。之後檔案又出現，會當成新的重做。`))api('/api/b2',{a:'gone_clear'}).then(r=>{if(r&&r.message)toast(r.message);F.st=0;reload();sig='';draw()});return}
    const lk=e.target.closest('[data-lk]');if(lk){const x=items[+lk.dataset.lk];F.like={id:x.id,t:x.ts||0,n:base(x.path).slice(0,20)};F.q='';$('#b2Q').value='';reload();$('#b2Low').scrollIntoView();return}
    const cz=e.target.closest('[data-cz]');if(cz){if(lay==='big')setLay('grid');cols=Math.max(1,Math.min(12,cols+(+cz.dataset.cz)));LS.set('b2Cols',cols);return setLay(lay)}if(e.target.closest('[data-lay]')){const i_=LAYS.findIndex(x=>x[0]===lay);return setLay(LAYS[(i_+1)%LAYS.length][0])}const k=e.target.closest('[data-k2]');if(k){if(k.dataset.k2==='st'){F.st=0;return reload()}if(k.dataset.k2==='lk'){F.like=null;return reload()}if(k.dataset.k2==='clr'){F.q='';$('#b2Q').value=''}else F.kind=k.dataset.k2;return reload()}
    const l=e.target.closest('[data-loc]');if(l){e.preventDefault();F.folder=l.dataset.loc;return reload()}
    const c=e.target.closest('[data-i]');if(c){const x=items[+c.dataset.i];if(x)b2Open(x,items,src)}};
  function b2Open(x){   // V0.8.78 跟主播清單一模一樣的連播播放器：清單＝現在的結果；影片從符合的那一秒開始，照片顯示大圖
    const L=items.filter(y=>y.state!==-1),i=Math.max(0,L.indexOf(x));
    feedPlay(L,i,{key:r=>'b2:'+r.id,src:r=>U('/api/b2',{a:'file',id:r.id}),img:r=>r.kind==='p',start:r=>r.kind==='v'&&src==='search'?Math.max(0,(+r.ts||0)-1):0,
      thumb:r=>U('/api/b2',{a:'th',id:r.id}),name:r=>r.path,cap:r=>r.kind==='v'&&src==='search'?'▶ '+fmtT(r.ts):String(r.path||'').split(/[\/]/).pop(),segs:src==='search'?(r=>r.kind==='v'?(r.segs||[]):[]):null,
      title:(r,j,LL)=>{const p=String(r.path||''),parts=p.split(/[\\/]/),dir=parts.slice(-2,-1)[0]||'',sg=(r.segs||[]).length;
        return `<div style="font-size:15px;font-weight:700">${r.kind==='v'?'🎞':'📷'} ${esc(parts.pop())} <span style="font-weight:400;font-size:12px;opacity:.85">${j+1}／${LL.length}${src==='search'&&r.kind==='v'?'・▶ '+fmtT(r.ts)+(sg?'・符合 '+sg+' 段':''):''}${r.state===0?'・⏳ 還沒做':''}</span></div><div style="opacity:.85;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">📁 ${esc(dir)}${src==='search'&&r.segs&&r.segs.length?'　'+r.segs.slice(0,4).map(s=>fmtT(s[0])+'–'+fmtT(s[1])).join('、'):''}</div>`}})}
  const io=new IntersectionObserver(es=>{if(es.some(e=>e.isIntersecting)&&$('#b2G'))load(false)},{rootMargin:'600px'});io.observe($('#b2End'));
  {const r0=await api('/api/b2',undefined,{quiet:1}).catch(()=>null);window._b2R=(r0&&r0.roots)||[]}
  reload();
  draw();T=setInterval(draw,2000)}
async function tIg(){const tb=$('#tb');let T=null,ST=null,ACC=null,CUR=null,FL=null,lastJ='';   // V0.7.40 📥 IG 整理：帳號小卡（像 TikLive 主播清單）→ 年份 → 照片／影片
  const N=n=>(+n||0).toLocaleString();const post=async(x,quiet)=>{const r=await api('/api/ig',x);if(!quiet&&r&&r.message)toast(r.message);return r};
  const F=r=>U('/api/ig',{a:'f',r});const KD=()=>LS.get('igKd',{img:true,vid:true});const LVF=()=>LS.get('igLv','all');
  if(!$('#igCss')){const c=document.createElement('style');c.id='igCss';c.textContent=`.igGrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(132px,1fr));gap:8px}
.igC{position:relative;aspect-ratio:3/4;border-radius:14px;overflow:hidden;background:#1d2430;border:2px solid transparent;cursor:pointer;-webkit-touch-callout:none;user-select:none;-webkit-user-select:none;padding:0;color:#fff;text-align:left}
.igC>img,.igC>video{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;pointer-events:none}.igC>i{position:absolute;inset:0;display:grid;place-items:center;font-size:42px;font-style:normal;opacity:.35}
.igC .igI{position:absolute;left:0;right:0;bottom:0;padding:22px 8px 7px;background:linear-gradient(transparent,#000d 55%);line-height:1.3}.igC .igI b{display:block;font-size:13.5px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.igC .igI small{display:block;font-size:11px;opacity:.85;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.igC .igB{position:absolute;top:6px;right:6px;min-width:24px;height:24px;padding:0 5px;border-radius:12px;color:#111;font:800 12.5px system-ui;display:flex;align-items:center;justify-content:center;box-shadow:0 2px 6px #0008}
.igLvH{grid-column:1/-1;display:flex;align-items:center;gap:8px;padding:10px 4px 2px;font-size:14px;color:var(--gc);border-bottom:2px solid var(--gc)}.igLvH b{font-size:17px}.igLvH em{font-style:normal;opacity:.65;font-size:12px;margin-left:auto}
.igChip{border:1px solid var(--gc,#8a93a366);background:transparent;color:var(--text);border-radius:16px;padding:4px 11px;font-size:13px}.igChip.on{background:var(--gc,#8a93a3);color:#111;font-weight:700}
.igT{display:grid;grid-template-columns:repeat(auto-fill,minmax(104px,1fr));gap:4px}.igT>div{position:relative;aspect-ratio:1;border-radius:8px;overflow:hidden;background:#1d2430;cursor:pointer}.igT img,.igT video{width:100%;height:100%;object-fit:cover;pointer-events:none}
.igT s{position:absolute;right:4px;bottom:3px;text-decoration:none;font-size:12px;background:#000a;color:#fff;border-radius:6px;padding:0 5px}
.igY{position:sticky;top:0;z-index:3;background:var(--bg,#0e1116);padding:8px 2px 6px;margin-top:4px;font-weight:700;display:flex;gap:8px;align-items:center}.igY small{font-weight:400;opacity:.65}`;document.head.appendChild(c)}
  const lvs=()=>(ST&&ST.levels)||[];const lvOf=k=>lvs().find(x=>x.k===k);
  const kdBtns=()=>{const k=KD();return `<button class="pill${k.img?' acc':''}" data-kd="img">🖼 圖片</button><button class="pill${k.vid?' acc':''}" data-kd="vid">🎞 影片</button>`};
  tb.innerHTML=`<div id="igTop"></div><div id="igJob"></div><div id="igPlan"></div><div id="igBody"></div>`;
  async function state(){ST=await api('/api/ig',undefined,{quiet:1}).catch(()=>null);if(!ST||!$('#igTop'))return false;const J=ST.job||{};
    const setOpen=LS.get('igSet',null)??!ST.dest;const tsig=JSON.stringify([ST.dest,setOpen,J.can_undo,J.run]);   // V0.7.42 沒變就不重畫（不然輸入框、選單一直被洗掉）
    if(tsig!==$('#igTop').dataset.sig){$('#igTop').dataset.sig=tsig;$('#igTop').innerHTML=`<div class="row" style="gap:6px;flex-wrap:wrap;margin:4px 0"><span class="mu" style="font-size:12px;min-width:0;overflow:hidden;text-overflow:ellipsis">${ST.dest?'📁 '+esc(ST.dest):'還沒選目的地'}</span><span class="grow"></span>${J.can_undo&&!J.run?'<button class="pill" data-undo title="把上一次整理的全部搬回原本的位置">↩ 復原上一次</button>':''}<button class="pill${setOpen?' acc':''}" data-set>🛠 設定・掃描</button></div>
      <div id="igSet" style="display:${setOpen?'block':'none'};border:1px solid var(--vline);border-radius:12px;padding:8px;margin:4px 0">
        <div class="mu" style="font-size:12px;margin-bottom:4px">把各顆硬碟裡 IG 下載的照片、影片（YTDown、RPOSTY 的檔名）收進同一個資料夾：每個帳號一個資料夾、裡面再分年份；檔名改成「2026-11-21 19.15.07 帳號 代碼 06.jpg」。直接移動，每一筆都有紀錄、可以一鍵復原；一模一樣的重複檔放進「_重複」，不會刪。</div>
        <div class="row" style="gap:6px;margin:6px 0"><span style="white-space:nowrap">① 收到哪：</span><input id="igDest" class="ssearch grow" placeholder="按右邊「📁 選」一層一層點" value="${esc(ST.dest||'')}" style="min-width:0"><button class="pill acc" data-dpick>📁 選</button><button class="pill" data-dsave>存</button></div>
        <div style="margin:6px 0">② 要掃哪幾顆：<span id="igDr" class="row" style="gap:6px;flex-wrap:wrap;display:inline-flex"><span class="mu">讀取中…</span></span></div>
        <div style="margin:6px 0">③ 要找什麼：${[['ig','📥 IG 下載'],['rec','📱 螢幕錄影'],['shot','📸 螢幕截圖']].map(([k,t])=>`<label class="pill" style="display:inline-flex;gap:4px;align-items:center;cursor:pointer;margin:2px"><input type="checkbox" data-kind="${k}"${(ST.kinds||['ig','rec','shot']).includes(k)?' checked':''}>${t}</label>`).join('')}<label style="display:flex;gap:6px;align-items:center;margin:4px 0"><input type="checkbox" id="igSkip"${ST.skip_done!==false?' checked':''}>排除已分類（目的地裡已經整理好的不再掃；取消＝再掃一次、重新提出來）</label><div class="mu" style="font-size:11.5px">螢幕錄影＝檔名有 screen record、recorder、RPReplay、錄屏…的影片；螢幕截圖＝檔名有 screenshot、截圖…的圖片。各收進「螢幕錄影」「螢幕截圖」資料夾、分年份，檔名前面加上日期時間</div></div>
        <div class="row" style="gap:6px"><button class="pill acc" data-scan ${J.run?'disabled':''}>🔍 ④ 掃描（先看會怎麼搬，還不會動）</button></div></div>`;
    if(setOpen)drives()}
    const jk=JSON.stringify([J.run,J.stage,J.msg,J.done,J.found]);if(jk!==lastJ){lastJ=jk;
      $('#igJob').innerHTML=J.run?`<div class="si" style="display:block;border:1px solid var(--vline);border-radius:10px;margin:4px 0;padding:8px">${J.stage==='scan'?`🔍 掃描中：看過 ${N(J.done)} 個檔、找到 ${N(J.found)} 個要整理的檔`:`${J.stage==='undo'?'↩ 復原中':'📥 整理中'} ${N(J.done)}／${N(J.total)}`}<div class="mu" style="font-size:11px;word-break:break-all">${esc(J.cur||'')}</div>${J.total?`<div class="pg" style="margin-top:5px"><i style="width:${Math.round(100*J.done/Math.max(1,J.total))}%"></i></div>`:''}<button class="pill" data-stop style="margin-top:6px">⏹ 停</button></div>`
        :(J.msg&&J.stage!=='plan'?`<div class="mu" style="margin:4px 0">${esc(J.msg)}${J.res&&J.res.errs&&J.res.errs.length?`<details><summary>${J.res.errs.length} 個問題</summary>${J.res.errs.map(e=>`<div>${esc(e)}</div>`).join('')}</details>`:''}</div>`:'');
      if(!J.run&&ST.has_plan)plan();else if(!ST.has_plan)$('#igPlan').innerHTML='';
      if(!J.run&&(J.stage==='done')&&!CUR)accs(true)}
    return J.run}
  async function drives(){const r=await api(U('/api/ig',{a:'drives'}),undefined,{quiet:1}).catch(()=>null);if(!r||!$('#igDr'))return;const on=new Set(ST.roots||[]);
    $('#igDr').innerHTML=(r.rows||[]).map(d=>`<label class="pill" style="display:inline-flex;gap:4px;align-items:center;cursor:pointer" title="${esc(d.note||'')}"><input type="checkbox" data-root="${esc(d.p)}"${on.has(d.p)?' checked':''}>${esc(d.p)}${d.label?' '+esc(d.label):''}${d.total?` <small class="mu">${fmtB(d.total-d.free)}</small>`:''}</label>`).join('')||'<span class="mu">沒有硬碟</span>'}
  async function plan(){const r=await api(U('/api/ig',{a:'plan'}),undefined,{quiet:1}).catch(()=>null);const p=r&&r.plan;if(!p||!$('#igPlan'))return;
    $('#igPlan').innerHTML=`<div style="border:2px solid #45d483;border-radius:12px;padding:8px;margin:6px 0"><b>🔍 掃完了：${N(p.n_acc)} 個帳號</b>
      <div style="margin:4px 0">要整理 <b>${N(p.n_mv)}</b> 個檔（${fmtB(p.b_mv)}）・重複 <b>${N(p.n_dup)}</b> 個（同一篇同一張、大小一樣；放進 _重複，不刪）・已經放好 ${N(p.stay)} 個</div>
      <div class="mu" style="font-size:12px">從哪裡來：${Object.entries(p.srcd||{}).map(([k,v])=>`${esc(k)} ${N(v)} 個`).join('・')}${p.cache?`<br>⚡ ${esc(p.cache)}`:''}</div>
      <div style="max-height:30vh;overflow:auto;margin:6px 0;font-size:13px">${p.acc.map(a=>`<div class="row" style="gap:6px;padding:2px 0;border-bottom:1px solid #8883"><b class="grow" style="min-width:0;overflow:hidden;text-overflow:ellipsis">📁 ${esc(a.u)}</b><small class="mu">${Object.keys(a.years).sort().reverse().map(y=>y+'（'+a.years[y]+'）').join(' ')}</small><small>🖼 ${N(a.img)}${a.vid?' 🎞 '+N(a.vid):''}</small></div>`).join('')}${p.n_acc>p.acc.length?`<div class="mu">…還有 ${N(p.n_acc-p.acc.length)} 個帳號</div>`:''}</div>
      ${p.sample&&p.sample.length?`<details><summary class="mu" style="font-size:12px">看幾個例子（原本 → 之後）</summary>${p.sample.map(([a,b])=>`<div style="font-size:11.5px;word-break:break-all;margin:3px 0">${esc(a)}<br>→ <b>${esc(b)}</b></div>`).join('')}</details>`:''}
      <div class="row" style="gap:6px;margin-top:6px">${p.n_dup?'<button class="pill" data-dups>🔍 看重複的（左右對比）</button>':''}<button class="pill acc" data-run ${p.n_mv+p.n_dup?'':'disabled'}>📥 開始整理（直接移動）</button><button class="pill" data-scan>🔄 重新掃</button></div></div>`}
  async function accs(force){const r=await api(U('/api/ig',force?{a:'acc',force:1}:{a:'acc'}),undefined,{quiet:1}).catch(()=>null);if(!r||!$('#igBody'))return;ACC=r.rows||[];if(r.levels)ST.levels=r.levels;if(!CUR)drawAccs()}
  function drawAccs(){const f=LVF(),q=(LS.get('igQ','')||'').toLowerCase(),k=KD();const C={};ACC.forEach(a=>C[a.g||'']=(C[a.g||'']||0)+1);
    let L=ACC.filter(a=>(f==='all'||(a.g||'none')===f)&&(!q||a.u.toLowerCase().includes(q))&&((k.img&&a.img)||(k.vid&&a.vid)));
    const ord=lvs().map(x=>x.k);L.sort((a,b)=>((ord.indexOf(a.g)+99)%99||98)-((ord.indexOf(b.g)+99)%99||98)||(b.img+b.vid)-(a.img+a.vid));
    const chip=(key,lab,n,col)=>`<button class="igChip${f===key?' on':''}" data-lf="${key}"${col?` style="--gc:${col}"`:''}>${lab} <em style="font-style:normal;opacity:.7">${n||0}</em></button>`;
    let out='',cur=null;L.forEach(a=>{const g=a.g||'';if(f==='all'&&g!==cur){cur=g;const v=lvOf(g);out+=`<div class="igLvH" style="--gc:${v?v.color:'#8a93a3'}">${v?`<b>${v.k}</b> ${esc(v.name)}`:'<b>－</b> 未分級'} <em>${C[g]||0} 個</em></div>`}out+=card(a)});
    const tot=ACC.reduce((s,a)=>[s[0]+a.img,s[1]+a.vid,s[2]+a.b],[0,0,0]);
    $('#igBody').innerHTML=ACC.length?`<div class="row" style="gap:6px;flex-wrap:wrap;margin:6px 0">${chip('all','全部',ACC.length)}${lvs().map(v=>chip(v.k,v.k+' '+esc(v.name),C[v.k],v.color)).join('')}${chip('none','未分級',C[''])}</div>
      <div class="row" style="gap:6px;margin:4px 0"><input id="igQ" class="ssearch grow" placeholder="🔍 找帳號" value="${esc(LS.get('igQ',''))}" style="min-width:0">${kdBtns()}</div>
      <div class="mu" style="font-size:12px;margin:2px 0 6px">${N(ACC.length)} 個帳號・🖼 ${N(tot[0])}・🎞 ${N(tot[1])}・${fmtB(tot[2])}　<small>長按小卡＝分級（S、A…）</small></div><div class="igGrid">${out||'<div class="mu">沒有符合的</div>'}</div>`
      :(ST&&ST.dest?'<div class="mu" style="padding:20px;text-align:center">目的地還沒有整理好的帳號：按「🛠 設定・掃描」→「🔍 掃描」</div>':'');
    const qi=$('#igQ');if(qi){qi.oninput=()=>{LS.set('igQ',qi.value);clearTimeout(qi._t);qi._t=setTimeout(()=>{const p=qi.selectionStart;drawAccs();const n=$('#igQ');if(n){n.focus();try{n.setSelectionRange(p,p)}catch(_){}}},300)}}}
  function card(a){const v=lvOf(a.g),y=Object.keys(a.years||{}).sort(),yr=y.length?(y[0]===y[y.length-1]?y[0]:y[0]+'–'+y[y.length-1]):'';
    return `<button type="button" class="igC" data-u="${esc(a.u)}" style="${v?'border-color:'+v.color:''}"><i>${esc((a.u.replace(/^[_.]+/,'')||'?').slice(0,1).toUpperCase())}</i>${a.cover?`<img loading="lazy" alt="" src="${F(a.cover)}" onerror="this.remove()">`:''}${v?`<span class="igB" style="background:${v.color}">${v.k}</span>`:''}
      <span class="igI"><b>${esc(a.u)}</b><small>🖼 ${N(a.img)}${a.vid?' · 🎞 '+N(a.vid):''} · ${fmtB(a.b)}</small><small>${yr}</small></span></button>`}
  async function openAcc(u){CUR=u;LS.set('igCur',u);const r=await api(U('/api/ig',{a:'files',u}),undefined,{quiet:1}).catch(()=>null);if(!r||!r.ok){CUR=null;return accs()}FL=r.rows||[];drawAcc(r.g)}
  function rowsF(){const k=KD();return FL.filter(x=>x.v?k.vid:k.img)}
  function drawAcc(g){const a=(ACC||[]).find(x=>x.u===CUR)||{},L=rowsF(),Y={};L.forEach(x=>(Y[x.y]=Y[x.y]||[]).push(x));g=g!=null?g:a.g;
    $('#igBody').innerHTML=`<div class="row" style="gap:6px;flex-wrap:wrap;margin:6px 0"><button class="pill" data-back>‹ 全部帳號</button><b style="font-size:16px">${esc(CUR)}</b><span class="mu" style="font-size:12px">${N(L.length)} 個</span><span class="grow"></span>${kdBtns()}<button class="pill" data-of title="在電腦上打開這個資料夾">📂</button></div>
      <div class="row" style="gap:5px;flex-wrap:wrap;margin:2px 0 6px">${lvs().map(v=>`<button class="igChip${g===v.k?' on':''}" data-setlv="${v.k}" style="--gc:${v.color}">${v.k} ${esc(v.name)}</button>`).join('')}<button class="igChip${!g?' on':''}" data-setlv="">未分級</button></div>
      ${Object.keys(Y).sort().reverse().map(y=>`<div class="igY">📅 ${esc(y)} <small>${N(Y[y].length)} 個</small></div><div class="igT">${Y[y].map(x=>`<div data-fi="${esc(x.r)}">${x.v?`<video preload="metadata" muted playsinline src="${F(x.r)}#t=0.5"></video><s>▶</s>`:`<img loading="lazy" alt="" src="${F(x.r)}" onerror="this.replaceWith(Object.assign(document.createElement('small'),{textContent:'${x.n.endsWith('.heic')?'HEIC':'?'}',style:'display:grid;place-items:center;height:100%;opacity:.6'}))">`}</div>`).join('')}</div>`).join('')||'<div class="mu">這個帳號沒有勾的類型</div>'}`}
  function big(r){const L=rowsF();let k=Math.max(0,L.findIndex(x=>x.r===r));const d=document.createElement('div');   // 跟 JPG 分類一樣的翻頁：中間一張、左右各兩張
    d.style.cssText='position:fixed;inset:0;z-index:9000;background:#0008;display:flex;align-items:center;justify-content:center';
    d.innerHTML=`<div style="position:relative;width:min(94vw,1300px);height:min(78vh,960px);background:#15171ccc;border:1px solid #fff2;border-radius:16px;box-shadow:0 10px 40px #000a;overflow:hidden">
      <div id="igS" style="position:absolute;inset:44px 0 56px 0;overflow:hidden;background:radial-gradient(ellipse at 50% 60%,#1d2430,#07090d 75%);touch-action:pan-y"></div>
      <div class="row" style="position:absolute;top:6px;left:8px;right:8px;gap:6px"><b id="igPT" class="grow" style="font-size:12px;word-break:break-all;color:#fff"></b><button class="pill" data-x>✕</button></div>
      <div class="row" style="position:absolute;bottom:8px;left:8px;right:8px;gap:6px;justify-content:center"><button class="pill" data-nv="-1">◀</button><a class="pill" id="igPD" style="text-decoration:none">⬇ 下載</a><button class="pill" data-cov title="這張當帳號小卡的底圖">🖼 當封面</button><button class="pill" data-nv="1">▶</button></div></div>`;
    document.body.appendChild(d);const close=layer(d);
    if(!$('#aiPcCss')){const c=document.createElement('style');c.id='aiPcCss';c.textContent=`.aiPc{position:absolute;top:2%;bottom:2%;left:21%;width:58%;transition:transform .26s cubic-bezier(.25,.9,.3,1),opacity .26s;will-change:transform;cursor:pointer}
.aiPc img,.aiPc video{width:100%;height:100%;object-fit:contain;border-radius:8px}.aiPc img{pointer-events:none}.aiPc[data-o="0"]{z-index:5;transform:none;cursor:default}.aiPc[data-o="0"] img{filter:drop-shadow(0 10px 22px #000c)}
.aiPc[data-o="1"]{z-index:4;transform:translateX(56%) scale(.7);opacity:.55}.aiPc[data-o="-1"]{z-index:4;transform:translateX(-56%) scale(.7);opacity:.55}
.aiPc[data-o="2"]{z-index:3;transform:translateX(92%) scale(.5);opacity:.26}.aiPc[data-o="-2"]{z-index:3;transform:translateX(-92%) scale(.5);opacity:.26}
.aiPc[data-o="3"]{z-index:2;transform:translateX(125%) scale(.4);opacity:0}.aiPc[data-o="-3"]{z-index:2;transform:translateX(-125%) scale(.4);opacity:0}`;document.head.appendChild(c)}
    const draw=()=>{const x=L[k]||{},st=$('#igS');if(!st)return;const have=new Map([...st.querySelectorAll('.aiPc')].map(e=>[e.dataset.r,e])),show=new Set();
      for(let o=-2;o<=2;o++){const y=L[k+o];if(!y)continue;show.add(y.r);let e=have.get(y.r);if(e&&e._rm){clearTimeout(e._rm);e._rm=0}
        if(!e){e=document.createElement('div');e.className='aiPc';e.dataset.r=y.r;e.innerHTML=y.v?`<video preload="metadata" playsinline src="${F(y.r)}#t=0.5"></video>`:`<img src="${F(y.r)}" draggable="false" alt="">`;e.dataset.o=o>0?3:-3;st.appendChild(e);void e.offsetWidth}
        e.dataset.o=o;e.dataset.pv=o;const vv=e.querySelector('video');if(vv){if(o===0){vv.controls=true}else{vv.controls=false;try{vv.pause()}catch(_){}}}}
      for(const [r_,e] of have)if(!show.has(r_)){e.dataset.o=L.findIndex(y=>y.r===r_)<k?-3:3;e.removeAttribute('data-pv');const vv=e.querySelector('video');if(vv)try{vv.pause()}catch(_){};if(!e._rm)e._rm=setTimeout(()=>e.remove(),280)}
      $('#igPT').textContent=`${k+1}／${L.length}　${x.n||''}`;const a=$('#igPD');a.href=U('/api/ig',{a:'f',r:x.r,dl:1});a.download=x.n||'';$('[data-cov]',d)&&($('[data-cov]').style.display=x.v?'none':'')};
    const go=n=>{if(L[k+n]){k+=n;draw()}};draw();
    let sx=null;const st=$('#igS');st.addEventListener('pointerdown',e=>{sx=e.clientX});st.addEventListener('pointerup',e=>{if(sx!=null&&Math.abs(e.clientX-sx)>50)go(e.clientX<sx?1:-1);sx=null});
    const kb=e=>{if(!document.body.contains(d))return document.removeEventListener('keydown',kb);if(e.key==='ArrowRight')go(1);else if(e.key==='ArrowLeft')go(-1);else if(e.key==='Escape')close()};document.addEventListener('keydown',kb);
    d.onclick=async e=>{const x=L[k]||{};if(e.target===d||e.target.closest('[data-x]'))return close();const pv=e.target.closest('[data-pv]');if(pv&&pv.dataset.pv!=='0')return go(+pv.dataset.pv);
      if(e.target.closest('[data-cov]')){await post({a:'cover',u:CUR,r:x.r});toast('✔ 這張當封面');const a=(ACC||[]).find(y=>y.u===CUR);if(a)a.cover=x.r;return}
      const nv=e.target.closest('[data-nv]');if(nv)go(+nv.dataset.nv)}}
  function lvMenu(u,x,y){const old=$('#igLvM');if(old)old.remove();const a=(ACC||[]).find(z=>z.u===u)||{};const m=document.createElement('div');m.id='igLvM';
    m.style.cssText=`position:fixed;z-index:9100;left:${Math.min(x,innerWidth-230)}px;top:${Math.min(y,innerHeight-300)}px;background:var(--panel,#1b1f27);border:1px solid var(--line,#3a414d);border-radius:14px;padding:8px;box-shadow:0 8px 28px #0009;width:220px`;
    m.innerHTML=`<b style="display:block;margin-bottom:6px;overflow:hidden;text-overflow:ellipsis">${esc(u)}</b><div style="display:grid;gap:5px">${lvs().map(v=>`<button class="igChip${a.g===v.k?' on':''}" data-ml="${v.k}" style="--gc:${v.color};text-align:left">${v.k}　${esc(v.name)}</button>`).join('')}<button class="igChip" data-ml="">－　未分級</button></div>
      <div class="row" style="gap:5px;margin-top:8px"><button class="pill" data-mn>✏ 改等級名稱</button><button class="pill" data-mx>✕</button></div>`;
    document.body.appendChild(m);const close=layer(m);
    m.onclick=async e=>{const b=e.target.closest('[data-ml]');if(b){await post({a:'lv',u,g:b.dataset.ml},1);a.g=b.dataset.ml;close();return CUR?drawAcc(a.g):drawAccs()}
      if(e.target.closest('[data-mn]')){close();const v=lvs();for(const z of v){const n=prompt(`${z.k} 級叫什麼？（例如 S＝家人朋友）`,z.name);if(n===null)break;if(n.trim()&&n.trim()!==z.name){await post({a:'lvname',k:z.k,name:n.trim()},1);z.name=n.trim()}}return CUR?drawAcc():drawAccs()}
      if(e.target.closest('[data-mx]'))close()}}
  async function dups(){let k=0,n=0,R={};const d=document.createElement('div');d.style.cssText='position:fixed;inset:0;z-index:9000;background:#0009;display:flex;align-items:center;justify-content:center';   // V0.7.44 重複的：左＝留下、右＝放進 _重複，看路徑就知道是不是自己複製的備份
    d.innerHTML=`<div style="position:relative;width:min(96vw,1300px);height:min(86vh,980px);background:#15171cf2;border:1px solid #fff2;border-radius:16px;box-shadow:0 10px 40px #000a;display:flex;flex-direction:column;padding:10px">
      <div class="row" style="gap:6px"><b id="dcT" class="grow"></b><button class="pill" data-x>✕</button></div>
      <div id="dcB" style="flex:1;min-height:0;display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:8px"></div>
      <div class="mu" style="font-size:12px;margin-top:6px">左邊會留下、搬進帳號資料夾；右邊放進「_重複」（不刪）。搬之前還會再比一次內容，真的不一樣就兩個都留。</div>
      <div class="row" style="gap:6px;justify-content:center;margin-top:6px"><button class="pill" data-dn="-10">⏪</button><button class="pill" data-dn="-1">◀ 上一組</button><button class="pill" data-dn="1">下一組 ▶</button><button class="pill" data-dn="10">⏩</button></div></div>`;
    document.body.appendChild(d);const close=layer(d);
    const side=(x,w,lab,col)=>{const src=U('/api/ig',{a:'df',i:x.i,w});const pth=w==='dup'?x.dup:x.keep,z=w==='dup'?x.z:x.kz;
      return `<div style="display:flex;flex-direction:column;min-height:0;border:2px solid ${col};border-radius:12px;overflow:hidden"><div style="padding:5px 8px;background:${col};color:#111;font-weight:700;font-size:13px">${lab}</div>
        <div style="flex:1;min-height:0;background:#07090d;display:flex;align-items:center;justify-content:center">${x.v?`<video controls playsinline preload="metadata" src="${src}" style="max-width:100%;max-height:100%"></video>`:`<img src="${src}" style="max-width:100%;max-height:100%;object-fit:contain" alt="">`}</div>
        <div style="padding:6px 8px;font-size:12px;word-break:break-all">${esc(pth||'（找不到）')}<br><span class="mu">${fmtB(z)}</span></div></div>`};
    const load=async off=>{const r=await api(U('/api/ig',{a:'dups',off}),undefined,{quiet:1}).catch(()=>null);if(!r||!r.ok){toast((r&&r.message)||'讀不到');return}n=r.n;(r.rows||[]).forEach(x=>R[x.i]=x)};
    const draw=async()=>{if(!R[k])await load(Math.floor(k/60)*60);const x=R[k];if(!x)return;
      const dirA=(x.keep||'').replace(/[\\/][^\\/]*$/,''),dirB=x.dup.replace(/[\\/][^\\/]*$/,'');
      $('#dcT',d).innerHTML=`重複 ${N(k+1)}／${N(n)}　<small class="mu">${dirA===dirB?'同一個資料夾':'不同資料夾'}・${x.z===x.kz?'大小一樣':'大小不同'}</small>`;
      $('#dcB',d).innerHTML=side(x,'keep','✔ 留下（搬進帳號資料夾）','#45d483')+side(x,'dup','↪ 放進 _重複','#ffc94d')};
    d.onclick=e=>{if(e.target===d||e.target.closest('[data-x]'))return close();const b=e.target.closest('[data-dn]');if(b){k=Math.max(0,Math.min(n-1,k+(+b.dataset.dn)));draw()}};
    const kb=e=>{if(!document.body.contains(d))return document.removeEventListener('keydown',kb);if(e.key==='ArrowRight'){k=Math.min(n-1,k+1);draw()}else if(e.key==='ArrowLeft'){k=Math.max(0,k-1);draw()}else if(e.key==='Escape')close()};document.addEventListener('keydown',kb);
    await load(0);draw()}
  async function dpick(){const d=document.createElement('div');d.style.cssText='position:fixed;inset:0;z-index:9000;background:#0009;display:flex;align-items:flex-end;justify-content:center';   // V0.7.42 一層一層點電腦的資料夾
    d.innerHTML=`<div style="background:var(--panel,#1b1f27);border:1px solid var(--line,#3a414d);border-radius:16px 16px 0 0;width:min(640px,100%);max-height:82vh;display:flex;flex-direction:column;padding:10px">
      <div class="row" style="gap:6px"><b class="grow">📁 收到哪個資料夾</b><button class="pill" data-x>✕</button></div><div id="dpP" class="mu" style="font-size:12px;margin:6px 0;word-break:break-all"></div>
      <div id="dpL" style="overflow:auto;flex:1;min-height:120px"></div>
      <div class="row" style="gap:6px;margin-top:8px;flex-wrap:wrap"><button class="pill" data-up>⬆ 上一層</button><button class="pill" data-mk>＋ 新資料夾</button><span class="grow"></span><button class="pill acc" data-ok>✔ 就是這裡</button></div></div>`;
    document.body.appendChild(d);const close=layer(d);let P='';
    const go=async(p,first)=>{const r=await api(U('/api/ig',{a:'dirs',p}),undefined,{quiet:1}).catch(()=>null);if(!r||!r.ok){if(first&&p)return go('');toast((r&&r.message)||'讀不到');return}P=r.path;d._up=r.up;
      $('#dpP',d).textContent=P||'選一顆硬碟';$('[data-ok]',d).disabled=!P;$('[data-mk]',d).disabled=!P;$('[data-up]',d).disabled=r.up==null;
      $('#dpL',d).innerHTML=(r.dirs||[]).map(x=>`<button class="pill" data-dp="${esc(x.p)}" style="display:block;width:100%;text-align:left;margin:3px 0;font-weight:500">📁 ${esc(x.n)}</button>`).join('')||'<div class="mu" style="padding:10px">（這裡沒有子資料夾）</div>'};
    d.onclick=async e=>{if(e.target===d||e.target.closest('[data-x]'))return close();const b=e.target.closest('[data-dp]');if(b)return go(b.dataset.dp);
      if(e.target.closest('[data-up]'))return go(d._up||'');
      if(e.target.closest('[data-mk]')){const n=prompt('新資料夾叫什麼？（例如 IG）','IG');if(!n)return;const r=await post({a:'mkdir',p:P,name:n});if(r.ok)go(r.path);return}
      if(e.target.closest('[data-ok]')){$('#igDest').value=P;close();const r=await post({a:'setup',dest:P});if(r.ok){toast('✔ 收到 '+P);accs(true);state()}}};
    const cur=$('#igDest').value.trim();go(cur||'',true)}
  let lp=null,lpXY=null;tb.addEventListener('pointerdown',e=>{const c=e.target.closest('[data-u]');if(!c)return;lpXY=[e.clientX,e.clientY];lp=setTimeout(()=>{lp='L';try{navigator.vibrate&&navigator.vibrate(30)}catch(_){}lvMenu(c.dataset.u,lpXY[0],lpXY[1])},550)});
  tb.addEventListener('pointermove',e=>{if(lp&&lp!=='L'&&lpXY&&Math.hypot(e.clientX-lpXY[0],e.clientY-lpXY[1])>10){clearTimeout(lp);lp=null}});
  ['pointerup','pointercancel'].forEach(t=>tb.addEventListener(t,()=>{if(lp&&lp!=='L'){clearTimeout(lp);lp=null}}));tb.addEventListener('contextmenu',e=>{if(e.target.closest('[data-u]'))e.preventDefault()});
  tb.onclick=async e=>{const b=e.target.closest('[data-set],[data-dups],[data-dpick],[data-dsave],[data-scan],[data-run],[data-stop],[data-undo],[data-lf],[data-kd],[data-u],[data-back],[data-fi],[data-setlv],[data-of]');if(!b)return;const D=b.dataset;
    if(D.u!=null){if(lp==='L'){lp=null;return}return openAcc(D.u)}
    if(D.set!=null){LS.set('igSet',$('#igSet').style.display==='none');return state()}
    if(D.dpick!=null)return dpick();
    if(D.dups!=null)return dups();
    if(D.dsave!=null){const r=await post({a:'setup',dest:$('#igDest').value});if(r.ok){toast('✔ 存好了');accs(true);state()}return}
    if(D.scan!=null){const cb=[...document.querySelectorAll('[data-root]')],kb=[...document.querySelectorAll('[data-kind]')];if(cb.length)await post({a:'setup',dest:$('#igDest').value,roots:cb.filter(x=>x.checked).map(x=>x.dataset.root),kinds:kb.length?kb.filter(x=>x.checked).map(x=>x.dataset.kind):undefined,skip_done:$('#igSkip')?$('#igSkip').checked:undefined},1);const r=await post({a:'scan'});if(r.ok){lastJ='';LS.set('igSet',false)}return state()}
    if(D.run!=null){if(!confirm('開始整理：把上面這些檔直接移動到目的地（每個帳號一個資料夾、分年份、改檔名）。\n每一筆都有紀錄，可以按「↩ 復原上一次」全部搬回去。\n\n要開始嗎？'))return;await post({a:'run'});lastJ='';return state()}
    if(D.stop!=null){await post({a:'stop'},1);return}
    if(D.undo!=null){if(!confirm('把上一次整理的檔全部搬回原本的位置？'))return;await post({a:'undo'});lastJ='';return state()}
    if(D.lf){LS.set('igLv',D.lf);return drawAccs()}
    if(D.kd){const k=KD();k[D.kd]=!k[D.kd];if(!k.img&&!k.vid)k[D.kd==='img'?'vid':'img']=true;LS.set('igKd',k);return CUR?drawAcc():drawAccs()}
    if(D.back!=null){CUR=null;LS.set('igCur','');return drawAccs()}
    if(D.setlv!=null){await post({a:'lv',u:CUR,g:D.setlv},1);const a=(ACC||[]).find(x=>x.u===CUR);if(a)a.g=D.setlv;return drawAcc(D.setlv)}
    if(D.of!=null)return post({a:'open',u:CUR})
    if(D.fi)return big(D.fi)};
  const run=await state();await accs();const c0=LS.get('igCur','');if(c0&&(ACC||[]).some(a=>a.u===c0))openAcc(c0);
  const tick=async()=>{if(!$('#igTop'))return;const r=await state();T=setTimeout(tick,r?1500:4000)};T=setTimeout(tick,run?1500:4000)}
function dirSheet(start,title,onOk){const d=document.createElement('div');d.style.cssText='position:fixed;inset:0;z-index:9000;background:#0009;display:flex;align-items:flex-end;justify-content:center';   // V0.7.42 一層一層點電腦的資料夾（共用）
  d.innerHTML=`<div style="background:var(--panel,#1b1f27);border:1px solid var(--line,#3a414d);border-radius:16px 16px 0 0;width:min(640px,100%);max-height:82vh;display:flex;flex-direction:column;padding:10px">
    <div class="row" style="gap:6px"><b class="grow">📁 ${esc(title)}</b><button class="pill" data-x>✕</button></div><div id="dsP" class="mu" style="font-size:12px;margin:6px 0;word-break:break-all"></div>
    <div id="dsL" style="overflow:auto;flex:1;min-height:120px"></div>
    <div class="row" style="gap:6px;margin-top:8px;flex-wrap:wrap"><button class="pill" data-up>⬆ 上一層</button><button class="pill" data-mk>＋ 新資料夾</button><span class="grow"></span><button class="pill acc" data-ok>✔ 就是這裡</button></div></div>`;
  document.body.appendChild(d);const close=layer(d);let P='';
  const go=async(p,first)=>{const r=await api(U('/api/ig',{a:'dirs',p}),undefined,{quiet:1}).catch(()=>null);if(!r||!r.ok){if(first&&p)return go('');toast((r&&r.message)||'讀不到');return}P=r.path;d._up=r.up;
    $('#dsP',d).textContent=P||'選一顆硬碟';$('[data-ok]',d).disabled=!P;$('[data-mk]',d).disabled=!P;$('[data-up]',d).disabled=r.up==null;
    $('#dsL',d).innerHTML=(r.dirs||[]).map(x=>`<button class="pill" data-dp="${esc(x.p)}" style="display:block;width:100%;text-align:left;margin:3px 0;font-weight:500">📁 ${esc(x.n)}</button>`).join('')||'<div class="mu" style="padding:10px">（這裡沒有子資料夾）</div>'};
  d.onclick=async e=>{if(e.target===d||e.target.closest('[data-x]'))return close();const b=e.target.closest('[data-dp]');if(b)return go(b.dataset.dp);
    if(e.target.closest('[data-up]'))return go(d._up||'');
    if(e.target.closest('[data-mk]')){const n=prompt('新資料夾叫什麼？','工作');if(!n)return;const r=await api('/api/ig',{a:'mkdir',p:P,name:n});if(r.ok)go(r.path);else toast(r.message||'建不了');return}
    if(e.target.closest('[data-ok]')){close();onOk(P)}};
  go(start||'',true)}
async function tPortal(){const tb=$('#tb');let T=null;   // V0.7.42 📱 其他手機入口（工作／私人／出去玩…）：每個一個乾淨的網址＋PIN，只看得到一個資料夾
  const post=async x=>{const r=await api('/api/portal',x);if(r&&r.message)toast(r.message);return r};const COL=['#45d483','#4dc9ff','#ffc94d','#ff7eb6','#b48cff','#ff8a3d'];
  tb.innerHTML=`<div class="mu" style="font-size:12.5px;margin:4px 0 8px">每個入口是一個<b>乾淨的手機網頁</b>：自己的網址、名字、PIN，只看得到你指定的那一個資料夾（照片、影片、Word、txt、3D…照月份排），SortCut 其他功能和私人的東西都看不到。資料夾所在的硬碟拔掉，手機就顯示「資料夾不在」。電腦睡著一樣有 ⏰ 喚醒。</div>
    <div id="ptL"></div><div style="border:1px dashed var(--vline);border-radius:12px;padding:10px;margin-top:10px"><b>＋ 新增一個入口</b>
      <div class="row" style="gap:6px;margin-top:6px"><input id="ptN" class="ssearch grow" placeholder="名字（例如：工作）" style="min-width:0"><input id="ptP" class="ssearch" type="password" placeholder="PIN（4～20 個字）" style="width:150px"></div>
      <div class="row" style="gap:6px;margin-top:6px"><input id="ptF" class="ssearch grow" placeholder="哪個資料夾（按右邊選）" style="min-width:0"><button class="pill" data-pf>📁 選</button></div>
      <div class="row" style="gap:6px;margin-top:6px;flex-wrap:wrap">${COL.map((c,i)=>`<button class="pill${i?'':' acc'}" data-pc="${c}" style="border-color:${c};color:${c}">●</button>`).join('')}<span class="grow"></span><button class="pill acc" data-add>＋ 開這個入口</button></div></div>`;
  let col=COL[0];
  async function draw(){const r=await api('/api/portal',undefined,{quiet:1}).catch(()=>null);if(!r||!$('#ptL'))return;
    $('#ptL').innerHTML=(r.rows||[]).map(p=>`<div style="border:2px solid ${esc(p.color)};border-radius:12px;padding:10px;margin:6px 0">
      <div class="row" style="gap:6px;flex-wrap:wrap"><b style="font-size:16px;color:${esc(p.color)}">${esc(p.name)}</b><small class="mu">${p.on?(p.running?'● 開著':'⚠ 沒開起來'+(p.err?'：'+esc(p.err):'')):'○ 關著'}</small><span class="grow"></span>
        <button class="pill" data-on="${p.id}" data-v="${p.on?0:1}">${p.on?'⏸ 關掉':'▶ 打開'}</button><button class="pill" data-ed="${p.id}">✏</button><button class="pill" data-rm="${p.id}">🗑</button></div>
      <div class="mu" style="font-size:12px;margin-top:4px;word-break:break-all">📁 ${esc(p.folder)} ${p.here?'':'<b style="color:var(--red,#ff6b6b)">（現在不在：硬碟拔掉了？）</b>'}　・本機埠 ${p.port}・手機用 Tailscale 的 :${p.https}</div>
      <button class="pill acc" data-ts="${p.id}" style="margin-top:6px">📱 打開手機網址（設定 Tailscale＋複製網址）</button></div>`).join('')||'<div class="mu">還沒有入口</div>'}
  tb.onclick=async e=>{const b=e.target.closest('[data-pf],[data-pc],[data-add],[data-on],[data-ed],[data-rm],[data-ts]');if(!b)return;const D=b.dataset;
    if(D.pf!=null)return dirSheet($('#ptF').value.trim(),'這個入口只看得到哪個資料夾',p=>{$('#ptF').value=p});
    if(D.pc){col=D.pc;tb.querySelectorAll('[data-pc]').forEach(x=>x.classList.toggle('acc',x===b));return}
    if(D.add!=null){const r=await post({a:'add',name:$('#ptN').value,folder:$('#ptF').value,pin:$('#ptP').value,color:col});if(r.ok){$('#ptN').value='';$('#ptP').value='';$('#ptF').value=''}return draw()}
    if(D.on){await post({a:'edit',id:D.on,on:D.v==='1'});return draw()}
    if(D.rm){if(!confirm('關掉並刪除這個入口？（資料夾裡的東西不會動）'))return;await post({a:'rm',id:D.rm});return draw()}
    if(D.ed){const r=await api('/api/portal',undefined,{quiet:1});const p=(r.rows||[]).find(x=>x.id===D.ed);if(!p)return;const nm=prompt('名字',p.name);if(nm===null)return;
      const pin=prompt('新的 PIN（空白＝不換；換了每支手機都要重新登入）','');if(pin===null)return;
      const ch=confirm('要換資料夾嗎？（按「確定」去選）');if(ch)return dirSheet(p.folder,'改成哪個資料夾',async f=>{await post({a:'edit',id:p.id,name:nm,pin:pin||null,folder:f});draw()});
      await post({a:'edit',id:p.id,name:nm,pin:pin||null});return draw()}
    if(D.ts){toast('設定 Tailscale 中…（第一次可能要 10～30 秒）',30000);const r=await api('/api/portal',{a:'ts',id:D.ts});
      if(r.ok&&r.url){try{await navigator.clipboard.writeText(r.url)}catch(_){}toast('✔ 網址已複製：'+r.url,6000);if(confirm('網址：'+r.url+'\n\n現在用這支手機打開？（打開後可以「加到主畫面」變成一個 App）'))location.href=r.url}else toast('✖ Tailscale 沒設定成功：'+(r.message||''),8000);return}};
  draw();const tick=()=>{if(!$('#ptL'))return;draw();T=setTimeout(tick,5000)};T=setTimeout(tick,5000)}
async function tDance(){const tb=$('#tb');let T=null,ST=null,sig='';const N=n=>(+n||0).toLocaleString();   // V0.7.47 💃 跳舞精華：螢幕錄影 → AI 找跳舞 → 剪成只剩跳舞
  const post=async x=>{const r=await api('/api/dance',x);if(r&&r.message)toast(r.message);return r};const F=p=>U('/api/dance',{a:'f',p});const AV=r=>U('/api/dance',{a:'av',p:r.out,v:r.oz||0});   // V0.7.98 頭像用存好的小圖（不再每次載影片）
  const sec=s=>{s=Math.round(+s||0);return s>=3600?`${Math.floor(s/3600)}:${String(Math.floor(s%3600/60)).padStart(2,'0')}:${String(s%60).padStart(2,'0')}`:`${Math.floor(s/60)}:${String(s%60).padStart(2,'0')}`};
  tb.innerHTML=`<div id="dnTop"></div><div id="dnJob"></div><button type="button" id="dnDb" onclick="location.hash='tool/ddash'" style="margin:4px 6px 4px 0;padding:6px 12px;border-radius:10px;border:1px solid #ff9f43;background:rgba(255,159,67,.12);color:inherit;font-weight:700">📊 儀表板（轉檔／傳輸／AI 一頁看）</button><button type="button" onclick="hrOpen(1)" style="margin:4px 0;padding:6px 12px;border-radius:10px;border:1px solid var(--vline);background:transparent;color:inherit">📊 每小時做了多少（3060／4080 效能）</button><div id="dnMode"></div><div id="dnHelp"></div><div id="dnL"></div>`;let hsig='';
  let mdT=0,mdOpen=LS.get('dnMdO',false),jvOpen=false,mdEd=null;const dl=t=>{const x=new Date(t*1000-new Date().getTimezoneOffset()*60000);return x.toISOString().slice(0,16)},pd=v=>v?new Date(v).getTime()/1000:0;   // V0.8.28 開始／結束自己填、之前的可以改   // V0.8.22 🧪 4080 各模式測試＋每支的經過
  async function mdDraw(force){const el=$('#dnMode');if(!el)return;if(!force&&(Date.now()-mdT<20000||mdEd!=null||el.contains(document.activeElement)))return;mdT=Date.now();
    const M=await api('/api/dance?a=modes',undefined,{quiet:1}).catch(()=>null);if(!M||!$('#dnMode'))return;const R=M.rows||[];const hm=d=>{const x=new Date(d*1000);return String(x.getHours()).padStart(2,'0')+':'+String(x.getMinutes()).padStart(2,'0')};
    const v=(x,u)=>x==null?'—':x+(u||'');const now=new Date(),nv=String(now.getHours()).padStart(2,'0')+':'+String(now.getMinutes()).padStart(2,'0');
    const best=R.filter(r=>r.n>=3&&r.x).sort((a,b)=>b.x-a.x)[0];   // V0.8.32 用速度倍數比（影片長短不同、3060 供不供得上都不影響）
    el.innerHTML=`<details ${mdOpen?'open':''} id="mdD" style="border:1px solid var(--vline);border-radius:10px;margin:6px 0;padding:8px"><summary><b>🧪 模式測試（3060／4080）</b> <span class="mu">${R.length?`${R.length} 段・現在：${esc((R[R.length-1]||{}).m||'')}`:'還沒記（切模式時按「＋」記一下）'}</span></summary>
      ${M.ok===false?`<div class="mu">⚠ ${esc(M.message||'')}</div>`:''}
      <div class="row" style="flex-wrap:wrap;gap:6px;margin:8px 0"><span class="mu" style="font-size:12px">測哪台</span><select id="mdPC">${(M.pcs||['4080']).map(x=>`<option${x===((R[R.length-1]||{}).pc||'4080')?' selected':''}>${esc(x)}</option>`).join('')}</select><select id="mdM">${(M.modes||[]).map(m=>`<option>${esc(m)}</option>`).join('')}</select><label class="mu" style="font-size:12px">開始 <input id="mdT" type="datetime-local" value="${dl(Date.now()/1000)}"></label><label class="mu" style="font-size:12px">結束 <input id="mdE" type="datetime-local" value=""></label><input id="mdN" placeholder="備註（例如 風扇最大）" style="flex:1;min-width:120px"><button class="pill acc" data-mdadd>＋ 加這一段</button></div>
      <div class="mu" style="font-size:12px;margin-bottom:6px">結束可以空著＝算到下一段開始（最後一段算到現在）。之前的段按 ✏ 可以改模式、開始、結束、備註。選「4080」＝只算幫手做完的；選「3060」（主電腦）＝只算主電腦自己 AI 看完的（測 3060 時記得把 4080 小幫手關掉）。</div>
      ${R.length?`<div style="overflow:auto"><table style="font-size:12.5px;white-space:nowrap;border-collapse:collapse;width:100%"><tr class="mu"><td>模式</td><td>時間</td><td>做完</td><td>每小時</td><td>影片時數/時</td><td>速度</td><td>傳了</td><td>平均下載</td><td>平均 AI</td><td>3060 轉了</td><td>那台顯示卡</td><td>顯示卡溫度</td><td>CPU</td><td></td></tr>
      ${R.map(r=>mdEd===r.t?`<tr style="border-top:1px solid var(--vline);background:#4dc9ff18"><td colspan="14"><div class="row" style="flex-wrap:wrap;gap:6px;padding:4px 0"><select id="edPC">${(M.pcs||['4080']).map(x=>`<option${x===(r.pc||'4080')?' selected':''}>${esc(x)}</option>`).join('')}</select><select id="edM">${(M.modes||[]).map(m=>`<option${m===r.m?' selected':''}>${esc(m)}</option>`).join('')}</select><label class="mu" style="font-size:12px">開始 <input id="edT" type="datetime-local" value="${dl(r.t)}"></label><label class="mu" style="font-size:12px">結束 <input id="edE" type="datetime-local" value="${r.fixe?dl(r.e):''}"></label><input id="edN" value="${esc(r.note||'')}" placeholder="備註" style="flex:1;min-width:100px"><button class="pill acc" data-mdsave="${r.t}">💾 存</button><button class="pill" data-mdcancel>取消</button></div></td></tr>`:`<tr style="border-top:1px solid var(--vline)${best&&best.t===r.t?';background:#45d48322':''}"><td><b style="background:${r.pc==='4080'?'#f59e0b':'#60a5fa'};color:#0b0e13;border-radius:6px;padding:0 5px">${esc(r.pc||'4080')}</b> <b>${esc(r.m)}</b>${r.note?`<br><small class="mu">${esc(r.note)}</small>`:''}</td><td>${hm(r.t)}–${r.live?'現在':hm(r.e)}<br><small class="mu">${sec(r.h*3600)}</small></td><td>${r.n} 支</td><td>${r.fph} 支</td><td>${r.vhph} 小時</td><td>${v(r.x,'×')}${r.x1!=null&&r.x1!==r.x?`<div class="mu" style="font-size:11px">單支 ${r.x1}×</div>`:''}${r.dsh!=null?`<div class="mu" style="font-size:11px">細看 ${r.dsh}%</div>`:''}</td><td>${r.give} 支・${r.gb} GB</td><td>${v(r.dl,' 秒')}</td><td>${v(r.scan,' 秒')}</td><td>${r.px} 支${r.pxs!=null?`<br><small class="mu">每支 ${r.pxs} 秒</small>`:''}</td><td>${v(r.gpu,'%')}</td><td>${v(r.gt,'°C')}${r.gtmax!=null?`<br><small class="mu">最高 ${r.gtmax}°C</small>`:''}</td><td>${v(r.cpu,'%')}${r.ct!=null?`<br><small class="mu">${r.ct}°C</small>`:''}</td><td style="white-space:nowrap"><button class="pill" data-mded="${r.t}" style="height:24px;padding:0 6px">✏</button> <button class="pill" data-mddel="${r.t}" style="height:24px;padding:0 6px">✕</button></td></tr>`).join('')}</table></div>
      ${best?`<div style="margin-top:6px">🏆 目前最快：<b>${esc(best.m)}</b>（速度 ${best.x}×＝AI 每秒看 ${best.x} 秒影片）</div>`:''}${(M.marks||[]).length?`<div style="margin-top:6px;font-size:12.5px"><b>📍 設定改變紀錄</b>（這條以下＝新設定）${M.marks.slice(0,8).map(m=>`<div class="mu">${hm(m.t)}　${esc(m.x)}</div>`).join('')}</div>`:''}<div class="mu" style="font-size:12px">用「速度」倍數比（整台：影片總長 ÷ 實際花的時間，同時看好幾支時重疊的時間只算一次；下面小字＝單支的），影片長短不影響；「每小時」那兩欄還會受 3060 轉 480p 供不供得上影響，只當參考。做完 3 支以上的段才比；綠底＝目前最快</div>`:''}
    </details>
    <details id="jvD" ${jvOpen?'open':''} style="border:1px solid var(--vline);border-radius:10px;margin:6px 0;padding:8px"><summary><b>📜 每支影片的經過</b> <span class="mu">從轉檔、傳送到 AI 看完，各花多久</span></summary><div id="jvL" class="mu">打開才載入</div></details>`;
    $('#mdD').ontoggle=e=>{mdOpen=e.target.open;LS.set('dnMdO',mdOpen)};$('#jvD').ontoggle=e=>{jvOpen=e.target.open;if(jvOpen)jvDraw()};if(jvOpen)jvDraw();
    el.onclick=async e=>{const b=e.target.closest('button');if(!b)return;
      if(b.dataset.mdadd!==undefined){const t=pd($('#mdT').value)||Date.now()/1000,e=pd($('#mdE').value);if(e&&e<=t)return toast('結束要比開始晚');
        await api('/api/dance',{a:'mode_add',pc:$('#mdPC').value,m:$('#mdM').value,t,e,note:$('#mdN').value.trim()});toast('記下來了：'+$('#mdM').value);return mdDraw(true)}
      if(b.dataset.mded!==undefined){mdEd=+b.dataset.mded;return mdDraw(true)}
      if(b.dataset.mdcancel!==undefined){mdEd=null;return mdDraw(true)}
      if(b.dataset.mdsave!==undefined){const t=pd($('#edT').value),e=pd($('#edE').value);if(!t)return toast('開始時間要填');if(e&&e<=t)return toast('結束要比開始晚');
        await api('/api/dance',{a:'mode_upd',old:+b.dataset.mdsave,pc:$('#edPC').value,m:$('#edM').value,t,e:e||0,note:$('#edN').value.trim()});mdEd=null;toast('改好了');return mdDraw(true)}
      if(b.dataset.mddel!==undefined){if(!confirm('刪掉這一段的紀錄？（影片本身不受影響）'))return;await api('/api/dance',{a:'mode_del',t:+b.dataset.mddel});return mdDraw(true)}}}
  async function jvDraw(){const el=$('#jvL');if(!el)return;const r=await api('/api/dance?a=journey&n=80',undefined,{quiet:1}).catch(()=>null);if(!r||!$('#jvL'))return;const L=r.rows||[];
    if(!L.length){el.innerHTML='還沒有（這版開始記，新做完的才會有；幫手那台要更新到 V0.8.22 才有下載／AI 時間）';return}
    const hm=d=>{const x=new Date(d*1000);return (x.getMonth()+1)+'/'+x.getDate()+' '+String(x.getHours()).padStart(2,'0')+':'+String(x.getMinutes()).padStart(2,'0')};
    const MK=(r.marks||[]).slice().sort((a,b)=>b.t-a.t);let mi=0;const mk=t=>{let h='';while(mi<MK.length&&MK[mi].t>t){h+=`<div style="margin:6px 0;padding:4px 8px;border-left:3px solid #ffc94d;background:#ffc94d18;font-size:12.5px">📍 ${hm(MK[mi].t)}　${esc(MK[mi].x)}　<span class="mu">（這條以上＝新設定）</span></div>`;mi++}return h};
    el.innerHTML=L.map(o=>mk(o.fin)+`<div style="border-top:1px solid var(--vline);padding:6px 0;color:var(--fg)"><div style="word-break:break-all"><b>${esc(o.n)}</b> <small class="mu">📁 ${esc(o.dir||'')}</small></div>
      <small class="mu">${fmtB(o.z)}${o.pz?` → 480p ${fmtB(o.pz)}`:''}・影片 ${sec(o.dur||0)}・${esc(o.by||'')}${o.via?`・${esc(o.via)}`:''}${o.mode?`・模式 ${esc(o.mode)}`:''}・${hm(o.fin)} 完成${o.tot!=null?`・全程 ${sec(o.tot)}`:''}${o.segs?`・💃 ${o.segs} 段`:''}${o.err?`・⚠ ${esc(o.err)}`:''}${o.part?`・只用前 ${sec(o.part)}`:''}</small>
      <div style="display:flex;flex-wrap:wrap;gap:4px;margin-top:3px">${(o.st||[]).map((x,i)=>`<span class="pill" style="height:auto;padding:1px 7px;font-size:12px">${i+1}. ${esc(x[0])} ${sec(x[1])}</span>`).join('')}</div></div>`).join('')}
  async function draw(){ST=await api('/api/dance',undefined,{quiet:1}).catch(()=>null);if(!ST||!$('#dnTop'))return false;mdDraw();const c=ST.cfg,I=ST.inst,J=ST.job,Sm=ST.sum;
    const HD=ST.hand,s1=JSON.stringify([c,ST.installed,I.run,HD]);if($('#dnDb'))$('#dnDb').style.display=HD&&HD.st!=='stop'?'none':'';
    if(s1!==sig&&HD){sig=s1;const px=HD.px||[0,0];   // V0.9.22 跳舞分析交給 TikLive：設定和開始鈕收起來，只留說明、交接到哪、以前的結果
      $('#dnTop').innerHTML=`<div class="row" style="justify-content:flex-end;margin:2px 0"><button class="pill acc" data-rv>👥 主播清單</button></div>
      <div style="border:1px solid #b48cff;border-radius:12px;padding:10px;margin:4px 0;background:rgba(180,140,255,.10);line-height:1.6">💃 <b>跳舞分析已經交給 TikLive 了</b>：SortCut 不再看新的影片。
        ${HD.st==='stop'?`<div>⏳ ${esc(HD.msg||'正在收尾')}。停好以後會自己出交接單給 TikLive。</div>`:HD.st==='done'?`<div>✔ 交接單 ${esc(new Date(HD.t*1000).toLocaleString('zh-TW',{month:'numeric',day:'numeric',hour:'2-digit',minute:'2-digit',hour12:false}))} 出好了：${esc(HD.txt||'')}。</div><div class="mu" style="font-size:12.5px">原片和結果從現在起都不再動；剪好的精華留著，下面照樣可以看。</div>`:'<div>這台沒有要交的東西，也不用再幫忙算了。</div>'}
        ${c.src?`<div class="mu" style="font-size:12px;word-break:break-all">影片：${esc(c.src)}<br>精華：${esc(c.out||'')}</div>`:''}
        ${px[0]?`<div class="row" style="gap:8px;margin-top:8px;flex-wrap:wrap"><button class="pill" data-pxc ${HD.pxrun?'disabled':''}>${HD.pxrun?'🧹 清理中…':`🧹 清掉 480p 暫存（${N(px[0])} 個、${fmtB(px[1])}）`}</button><span class="mu grow" style="font-size:12px;min-width:150px">以前先轉好等幫手來拿的，已經用不到</span></div>`:''}</div>`}
    else if(s1!==sig){sig=s1;
      $('#dnTop').innerHTML=`<div class="row" style="justify-content:flex-end;margin:2px 0"><button class="pill acc" data-rv>👥 主播清單</button></div><div class="mu" style="font-size:12.5px;margin:4px 0">把影片（例如 IG 整理收好的「螢幕錄影」）交給 AI 看：找出<b>跳舞的段落</b>，剪下來接成一支「…_跳舞精華.mp4」。AI 跟 TikLive 用同一套（自己電腦跑、不上傳）。原檔不動。</div>
      <div style="border:1px solid var(--vline);border-radius:12px;padding:8px;margin:4px 0">
        <div class="row" style="gap:6px;margin:4px 0"><span style="white-space:nowrap">① 影片在哪：</span><span class="grow mu" style="min-width:0;word-break:break-all;font-size:12.5px">${esc(c.src||'還沒選')}</span><button class="pill" data-pk="src">📁 選</button></div>
        <div class="row" style="gap:6px;margin:4px 0"><span style="white-space:nowrap">② 精華放哪：</span><span class="grow mu" style="min-width:0;word-break:break-all;font-size:12.5px">${esc(c.out||'還沒選')}</span><button class="pill" data-pk="out">📁 選</button></div>
        <label class="row" style="gap:8px;margin:6px 0"><input type="checkbox" id="dnPx" ${(+c.pxcap||0)>0?'checked':''}> <span>🔵 先轉成 480p 再給幫手<span class="mu" style="font-size:12px">（不勾＝幫手直接拿原檔）</span></span></label>
        <div class="row" style="gap:8px;margin:6px 0;flex-wrap:wrap"><span>🎯 靈敏度 <b id="dnSnV">${(+c.sens).toFixed(1)}</b></span><input type="range" min="0.5" max="2" step="0.1" value="${c.sens}" id="dnSn" class="grow" style="min-width:120px"><span>最短 <input id="dnMin" type="number" min="2" max="120" value="${c.min}" style="width:58px"> 秒</span></div>
        <div class="row" style="gap:8px;margin:6px 0;flex-wrap:wrap"><span>🔍 細看最多</span><select id="dnAmax">${[[60,'60 分鐘（跟 TikLive 一樣，快）'],[120,'120 分鐘'],[240,'240 分鐘'],[600,'不限（整場站著就整場細看，最慢）']].map(([v,t])=>`<option value="${v}"${(+c.amax||60)===v?' selected':''}>${t}</option>`).join('')}</select><span class="mu" style="font-size:12px">站著的段落每秒看 4 張；超過上限只細看分數最高的</span></div>
        <div class="row" style="gap:8px;margin:6px 0;flex-wrap:wrap"><span>🧵 這台同時看</span><select id="dnLpar">${[0,1,2,3,4,5,6,7,8,9,10].map(v=>`<option value="${v}"${(c.lpar??1)===v?' selected':''}>${v?v+' 支':'🧠 智能（1～10 支都試，找最快的記住）'}</option>`).join('')}</select>${ST.sweet?`<span class="mu" style="font-size:12px">記住的甜蜜點：${ST.sweet.n} 支（${ST.sweet.x}×）</span>`:''}<button class="pill" data-rsw="" style="height:26px;padding:0 9px">🔄 重新找甜蜜點</button>${ST.at?`<span style="font-size:12.5px;color:#ffc94d">現在 ${ST.at.n} 支・${esc(ST.at.msg||'量速度中…')}</span>`:''}<span class="mu" style="font-size:12px">顯示卡只用兩三成時開多一點；AI 都是「比平常低」的優先權，主程式不會卡；調少了正在看的那支看完才停</span></div>
        <label style="display:flex;gap:6px;align-items:center;margin:4px 0"><input type="checkbox" id="dnAuto"${c.auto?' checked':''}>全自動：AI 沒裝就自己裝（失敗會重試），有新影片就自己看、自己剪</label>
        <div class="row" style="gap:6px;margin-top:6px;flex-wrap:wrap">${ST.installed?'':`<button class="pill acc" data-ins ${I.run?'disabled':''}>⬇ 安裝 AI（約 400 MB）</button>`}${fastH(ST.fast,ST.installed)}<button class="pill acc" data-go>▶ 開始看</button><button class="pill" data-stop>⏹ 停</button></div></div>`;
      $('#dnPx').onchange=e=>post({a:'setup',px480:e.target.checked});
      const sn=$('#dnSn');sn.oninput=()=>$('#dnSnV').textContent=(+sn.value).toFixed(1);sn.onchange=()=>post({a:'setup',sens:+sn.value});
      $('#dnMin').onchange=e=>post({a:'setup',min:+e.target.value});$('#dnAmax').onchange=e=>post({a:'setup',amax:+e.target.value});$('#dnLpar').onchange=e=>post({a:'setup',lpar:+e.target.value});$('#dnAuto').onchange=e=>post({a:'setup',auto:e.target.checked})}
    const LT=ST.lite||{},hcf=ST.hcfg||{};const ltBox=(hcf.on&&!(HD&&HD.st!=='stop'))?(()=>{const dl=LT.dl||{},sc=LT.sc||{},X=LT.mpx,sp=x=>x?`${x.x}×・${x.mb} MB/s${x.par?`（同時 ${x.par} 支・單支 ${x.x1}×）`:''}`:'還在量',bar=p=>`<div class="pg" style="margin:3px 0 8px"><i style="width:${Math.max(0,Math.min(100,p))}%"></i></div>`;   // V0.7.84 這台是幫手：上面先放幫手狀態
      return `<div style="border:1px solid var(--vline);border-radius:12px;padding:8px;margin:6px 0"><b>${LT.run?'🟢':'⚪'} 這台當幫手</b>${(ST.helpers||[]).length?'':''}
        <div style="font-size:13px;margin-top:6px">📥 傳輸：${dl.on?`${fmtB(dl.got)}／${fmtB(dl.z)}`:(LT.on?'等下一支':'—')}</div>${bar(dl.on?dl.got*100/Math.max(1,dl.z):0)}
        <div style="font-size:13px">🧠 辨識：${sc.on?`${(sc.n||1)>1?'同時 '+sc.n+' 支・':'1 支・'}${esc((ST.hs||{}).cur||'')}　${fmtB(sc.z)}　${Math.round(sc.pct||0)}%`+(LT.paused?'　⏸ 喘口氣':''):'—'}</div>${bar(sc.on?sc.pct:0)}
        <div class="mu" style="font-size:12.5px">已算完 ${N(LT.done||0)} 支${LT.wait?`・已傳好排著等算 ${LT.wait} 支`:''}${LT.msg&&!String(LT.msg).startsWith('✔')?'・'+esc(LT.msg):''}</div>
        <div class="mu" style="font-size:12.5px">⚡ 這台 ${sp(LT.spd)}　｜　主電腦 ${sp(LT.mspd)}</div>${X?`<div class="mu" style="font-size:12.5px">🔵 主電腦轉 480p：${X.on?`同時轉 ${X.n||1} 支・平均 ${X.pct}%`:'沒在轉'}・轉好待傳 ${X.ready} 支・已轉 ${X.done} 支</div>`:''}${LT.net!=null?`<div style="font-size:12.5px">🌐 跟主電腦的網路 ${LT.net} MB/s：${LT.net>=(LT.netf||20)?'<b>同一個區網</b>→ 直接傳原檔（主電腦不用轉 480p、不限速）':'外網（比較慢）→ 主電腦先轉 480p 再傳'}</div>`:''}${(()=>{const SL=LT.slots||[],ml=LT.mleft,md=h=>h>=12&&h<18?'上班・效能':h>=18?'下班・安靜':'';if(!SL.some(x=>x.fph)&&!ml)return '';   // V0.8.05 每 3 小時一格的速度 + 還要幾天
          return `<details style="margin-top:6px"><summary class="mu" style="font-size:12.5px">⏱ 各時段速度${ml?`・主電腦還剩 ${N(ml.n)} 支（${fmtB(ml.z)}）`:''}${LT.eta_d!=null?`・只靠這台約 <b>${LT.eta_d} 天</b>做完`:''}</summary><table style="font-size:12.5px;width:100%;margin-top:4px"><tr class="mu"><td>時段</td><td>每小時</td><td>影片時數/時</td><td></td></tr>${SL.map(x=>`<tr><td>${x.s}</td><td>${x.fph!=null?x.fph+' 支':'<span class=mu>還沒資料（'+x.n+'）</span>'}</td><td>${x.vhph!=null?x.vhph+' 小時':''}</td><td class="mu">${md(+x.s.slice(0,2))}</td></tr>`).join('')}</table><div class="mu" style="font-size:11.5px">最近 7 天、越新越算數；去掉最快最慢那一小時</div></details>`})()}</div>`})():'';
    const sysBox=(()=>{const X=ST.sys||{};if(!Object.keys(X).length||(HD&&HD.st!=='stop'))return '';   // V0.7.87 這台電腦的儀表板：CPU／記憶體／顯示卡／溫度／網路；幫手還會寫「瓶頸在哪」和每支影片的時間
      const hot=(v,a,b)=>v==null?'':v>=b?'#ff4d6d':v>=a?'#ffc94d':'#45d483',t=(k,v,sub,c)=>`<div style="background:var(--card,#151a21);border:1px solid var(--vline);border-radius:10px;padding:7px 9px"><div class="mu" style="font-size:11px">${k}</div><div style="font-size:18px;font-weight:700;${c?'color:'+c:''}">${v}</div>${sub?`<div class="mu" style="font-size:10.5px">${sub}</div>`:''}</div>`,pc=v=>v==null?'—':Math.round(v)+'%',dg=v=>v==null?'讀不到':Math.round(v)+'°';
      const D=LT.diag,TLs=LT.tl||[],sec_=v=>v>=60?Math.floor(v/60)+'分'+(v%60)+'秒':v+'秒';
      return `<div style="border:1px solid var(--vline);border-radius:12px;padding:8px;margin:6px 0"><b>🖥 ${esc(ST.me||'這台')} 電腦狀態</b>${X.gname?`<span class="mu" style="font-size:11.5px">　${esc(X.gname)}</span>`:''}
        <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(92px,1fr));gap:6px;margin-top:6px">${t('CPU',pc(X.cpu),'',hot(X.cpu,80,95))}${t('記憶體',pc(X.ram),'',hot(X.ram,80,90))}${t('顯示卡',pc(X.gpu),X.enc!=null?`編碼 ${pc(X.enc)}・解碼 ${pc(X.dec)}`:'',hot(X.gpu,90,101))}${t('顯示卡記憶體',pc(X.vram),'',hot(X.vram,85,95))}${t('顯示卡溫度',dg(X.gt),'',hot(X.gt,75,83))}${t('CPU 溫度',dg(X.ct),X.ct==null?'Windows 不給':'',hot(X.ct,85,95))}${t('網路 ⬇',X.rx==null?'—':X.rx.toFixed(1),'MB/s')}${t('網路 ⬆',X.tx==null?'—':X.tx.toFixed(1),'MB/s')}</div>
        ${D?`<div style="margin-top:8px;padding:8px;border-radius:10px;background:#ffc94d22;border:1px solid #ffc94d66;font-size:13px">🔎 <b>瓶頸：${esc(D.who||'—')}</b>　${esc(D.why||'')}</div>`:''}
        ${TLs.length?`<div class="mu" style="font-size:12px;margin-top:8px">最近幾支花的時間（傳過來／排隊／AI 閒著等／AI 算）</div><div style="overflow-x:auto"><table style="width:100%;font-size:12px;border-collapse:collapse;margin-top:4px"><tr class="mu" style="text-align:right"><th style="text-align:left">#</th><th>大小</th><th>傳</th><th>排隊</th><th>閒等</th><th>算</th><th>顯卡</th><th>CPU</th><th>溫度</th></tr>${TLs.slice().reverse().map(r=>`<tr style="text-align:right;border-top:1px solid #8882"><td style="text-align:left">${r.i+1}</td><td>${fmtB(r.z)}</td><td>${sec_(r.dl)}</td><td>${sec_(r.q)}</td><td>${sec_(r.idle)}</td><td><b>${sec_(r.scan)}</b></td><td>${pc(r.gpu)}</td><td>${pc(r.cpu)}</td><td>${dg(r.gt)}</td></tr>`).join('')}</table></div>`:''}</div>`})();
    const tlyB=ST.tly?`<div style="margin:6px 0;padding:7px 9px;border-radius:10px;background:#b48cff22;border:1px solid #b48cff66;font-size:13px">🟣 TikLive 正在用顯示卡（${esc((ST.tly.kinds||[]).join('、'))}，要 ${ST.tly.cap}%）：SortCut 的 AI 先退到 ${ST.aicap}%</div>`:'';
    const SB_=ST.sb;const sbB=SB_&&!HD?`<div class="mu" style="font-size:12.5px;margin:4px 0">🤝 總上限 ${SB_.total}%（跟 TikLive 共用，在哪邊拉都一樣）：${SB_.tl_on?`TikLive 也在忙 → 公平分，SortCut 用 ${SB_.share}%`:(SB_.tl_seen?'TikLive 閒著 → SortCut 可以用全部':'TikLive 還沒回報（舊版）')}</div>`:'';
    $('#dnJob').innerHTML=sbB+tlyB+ltBox+sysBox+(I.run||I.msg&&!ST.installed?`<div class="si" style="display:block;border:1px solid var(--vline);border-radius:10px;margin:4px 0;padding:8px">🤖 ${esc(I.msg||'')}${I.run&&I.pct?`<div class="pg" style="margin-top:5px"><i style="width:${I.pct}%"></i></div>`:''}</div>`:'')
      +((ST.px&&ST.px.busy&&c.pxcap)?`<div class="mu" style="font-size:12.5px;margin:4px 0">🔵 轉 480p 給幫手：${(ST.px.jobs||[]).length?`同時轉 ${ST.px.jobs.length} 支（${ST.px.jobs.map(j=>Math.round(j.pct)+'%').join('、')}）`:'等著'}・準備好 ${ST.px.ready} 支・轉好過 ${ST.px.done} 支　🩷 本機 AI 用 ${ST.px.aicap}%${(ST.helpers||[]).filter(h=>h.on&&h.net!=null).map(h=>`<br>🌐 ${esc(h.lab||h.name)} 網路 ${h.net} MB/s：${h.net>=20?'同一個區網 → 直接傳原檔（不用轉 480p）':'外網 → 先轉 480p 再傳'}`).join('')}</div>`:'')
      +(J.run?((J.ws||[]).length?`<div class="si" style="display:block;border:1px solid var(--vline);border-radius:10px;margin:4px 0;padding:8px"><b>💃 這台同時看 ${J.ws.length} 支</b>${J.ws.map((w,k)=>`<div style="margin-top:6px;padding-top:6px;${k?'border-top:1px solid #8883':''}"><div style="font-size:13px;word-break:break-all">${k+1}. ${esc(w.cur||'')}${w.g?` <span style="color:#7fb3ff">［${esc(w.g)}］</span>`:''}</div><div class="mu" style="font-size:12px">${esc(w.msg||'')}${w.paused?'・⏸ 暫停中':''}</div><div class="pg" style="margin-top:4px"><i style="width:${Math.round(+w.pct||0)}%"></i></div></div>`).join('')}</div>`:`<div class="si" style="display:block;border:1px solid var(--vline);border-radius:10px;margin:4px 0;padding:8px">💃 ${esc(J.cur||'')}<div class="mu" style="font-size:12px">${esc(J.msg||'')}${J.paused?'・⏸ 讓電腦喘口氣（份量）':''}</div><div class="pg" style="margin-top:5px"><i style="width:${Math.round(+J.pct||0)}%"></i></div></div>`):(J.msg?`<div class="mu" style="margin:4px 0">${esc(J.msg)}</div>`:''))
      +(()=>{const sp=x=>x?`整台 ${x.x}× 倍速${x.win?`<span class="mu">（最近 ${x.win===60?'1 小時':x.win+' 分鐘'}）</span>`:''}（每秒看 ${x.x} 秒影片）・${x.mb} MB/s${x.par?`<span class="mu">（同時 ${x.par} 支，單支 ${x.x1}×）</span>`:''}`:'還在量';const H=(ST.helpers||[]).filter(h=>h.on&&h.spd);   // V0.7.61 速度＋大概什麼時候看完
        const mb=(ST.spd&&ST.cfg.local!==false?ST.spd.mb:0)+H.reduce((s,h)=>s+(h.spd.mb||0),0),todo=(ST.rows||[]).filter(r=>r.st==='todo'),tz=todo.reduce((s,r)=>s+r.z,0);
        if(HD||(!ST.spd&&!H.length))return '';const eta=mb?tz/1e6/mb:0;
        return `<div class="mu" style="font-size:12.5px;margin:4px 0;line-height:1.6">⚡ ${esc(ST.me||'本機')}：${sp(ST.spd)}${H.map(h=>`<br>⚡ ${esc(h.lab||h.name)}：${sp(h.spd)}`).join('')}</div>`})()
      +(()=>{const todo=(ST.rows||[]).filter(r=>r.st==='todo'),tz=todo.reduce((s,r)=>s+r.z,0),ph=ST.ph,phz=ST.phz,hrs=phz?tz/1e9/phz:(ph?todo.length/ph:0);   /* V0.8.47 用 GB 算（小檔先做時支數會灌水） */   // V0.7.86 儀表板：剩幾支（倒數）、每小時幾支、大約幾小時後完成、已完成…
        const t=(k,v,sub,c)=>`<div style="background:var(--card,#151a21);border:1px solid var(--vline);border-radius:12px;padding:10px 12px"><div class="mu" style="font-size:11.5px">${k}</div><div style="font-size:22px;font-weight:700;${c?'color:'+c:''}">${v}</div>${sub?`<div class="mu" style="font-size:11px">${sub}</div>`:''}</div>`;
        if(!Sm.n)return '';
        return `<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:8px;margin:8px 0">${HD?t('🟣 還沒看的',N(todo.length)+' 支','TikLive 接手','#b48cff'):t('⏳ 還剩',N(todo.length)+' 支',fmtB(tz),'#4dc9ff')}${HD?'':t('🚀 每小時',ph!=null?'約 '+Math.round(ph)+' 支':'還在量',(phz?'約 '+phz.toFixed(1)+' GB・':'')+'全部電腦一起')}${HD?'':t('🏁 大約完成',hrs?(hrs>=1?'約 '+Math.round(hrs)+' 小時':'不到 1 小時'):'—',hrs?(phz?'後（照每小時幾 GB 算）':'後'):'')}${t('✔ 已完成',N(Sm.done)+' 支','')}${t('💃 有跳舞',N(Sm.dance)+' 支','','#ff7eb6')}${t('🎬 精華',fmtB(Sm.oz),'')}</div>`})()
      +(Sm.n?`<div class="row" style="gap:6px;margin:6px 0;flex-wrap:wrap"><span class="mu grow" style="font-size:12.5px">共 ${N(Sm.n)} 支（${fmtB(Sm.z)}）</span>${Sm.dance?(()=>{const un=(ST.rows||[]).filter(r=>r.out&&!r.sn).length;return `<button class="pill acc" data-feed>▶ 連播沒看過的（${N(un)}）</button><button class="pill" data-feeda>▶ 全部（含看過）</button>`})():''}${(ST.rows||[]).some(r=>r.fav&&r.out)?'<button class="pill" data-feedf>⭐ 連播最愛</button>':''}${Sm.dance?'<button class="pill" data-rv>👥 主播清單</button>':''}</div>`:'');
    const H=ST.helpers||[],hc=ST.hcfg||{},hs=ST.hs||{};const h2=HD?'hand':JSON.stringify([ST.key,ST.murl,c.local,c.helpers,c.pxall,hc,c.upmb,c.dlmb,c.bulk]);   // V0.7.48 🤝 幫手電腦
    if(h2!==hsig&&HD){hsig=h2;$('#dnHelp').innerHTML='<div id="hUp" style="margin:6px 0"></div>';upd()}
    else if(h2!==hsig){hsig=h2;$('#dnHelp').innerHTML=`<details style="border:1px solid var(--vline);border-radius:12px;padding:8px;margin:6px 0"${H.length||hc.on?' open':''}><summary><b>🤝 幫手電腦</b> <span class="mu" style="font-size:12px">（4080、第三台、第四台…一起算，有空就來拿下一支）</span></summary>
      <div style="margin-top:8px"><b>這台是主電腦（影片在這台）</b><div class="mu" style="font-size:12px;margin:4px 0">在幫手電腦的 SortCut → 💃 跳舞精華 → 「這台當幫手」填：<br>主電腦網址 <b style="user-select:all">${esc(ST.murl||'（先在設定打開手機網頁＋Tailscale）')}</b><br>配對碼 <b style="user-select:all;font-size:15px">${esc(ST.key)}</b></div>
        <label style="display:flex;gap:6px;align-items:center"><input type="checkbox" id="dnLoc"${c.local!==false?' checked':''}>這台自己也算</label><label style="display:flex;gap:6px;align-items:center"><input type="checkbox" id="dnHlp"${c.helpers!==false?' checked':''}>讓幫手電腦來拿</label><label style="display:flex;gap:6px;align-items:center" title="打勾：硬碟夠就把還沒看的全部先轉成 480p，等幫手來拿（硬碟剩不到 30 GB 才停）；不勾：只先轉好 50 支"><input type="checkbox" id="dnPxa"${c.pxall!==false?' checked':''}>🔵 3060 全部先轉好 480p 等幫手拿（不勾＝只轉 50 支）</label>
        <div class="row" style="gap:6px;margin:6px 0;flex-wrap:wrap;font-size:13px">限速（MB/s，0＝不限）<span>⬆ 上傳 <input id="dnUp" type="number" min="0" step="0.5" value="${+c.upmb||0}" style="width:64px"></span><span>⬇ 下載 <input id="dnDn" type="number" min="0" step="0.5" value="${+c.dlmb||0}" style="width:64px"></span></div>
        ${(()=>{const b=c.bulk||{};return `<div style="margin:8px 0;padding:8px;border-radius:10px;border:1px solid ${b.on?'#ff9f43':'#8884'};background:${b.on?'rgba(255,159,67,.12)':'transparent'}">
          <div class="row" style="gap:8px;align-items:center;flex-wrap:wrap"><button class="pill${b.on?' acc':''}" data-bulk="${b.on?0:1}" style="font-weight:700">${b.on?'🚚 大量傳輸中：按這裡取消':'🚚 開始大量傳輸'}</button>
            <span style="font-size:12.5px">存到 <input id="bkGb" type="number" min="5" max="4000" value="${+b.gb||180}" style="width:64px"> GB・Wi-Fi <input id="bkSs" value="${esc(b.ssid||'')}" style="width:110px"></span></div>
          <div class="mu" style="font-size:12px;margin-top:4px">${b.on?'上班時用：3060 一直轉 480p 給幫手，幫手一直存，存到上面的 GB 才停；上傳下載都不限速。幫手要連著這個 Wi-Fi 才會大量傳（不是的話會試著連過去，連不上就照平常）。':'平常：幫手最多先存 50 支、3060 也存 50 支；上傳下載照上面的限速（預設各 1 MB/s）。上班前按「開始大量傳輸」，下班前再按一次取消。'}</div></div>`})()}
        <div id="dnHL" style="margin-top:6px"></div></div>
      <div style="margin-top:10px;border-top:1px solid #8883;padding-top:8px"><b>這台當幫手</b>（例如這台是 4080）<div class="mu" style="font-size:12px;margin:2px 0"><span style="color:#ffc94d">⚠ 下面是「你現在開的這台」自己的設定，不是 4080 的；要調 4080 同時算幾支，用上面幫手那行的選單（手機調就好，那台會照做）。</span><br>去主電腦拿影片 → 自己算 → 只把結果（文字）傳回去 → 暫存檔馬上刪。用多少在 🚦 效能調度調。</div>
        <label style="display:flex;gap:6px;align-items:center"><input type="checkbox" id="hOn"${hc.on?' checked':''}>打開幫手模式</label><label style="display:flex;gap:6px;align-items:center">同時算 <input type="number" id="hPar" min="0" max="20" value="${hc.par??2}" style="width:52px" title="0＝🧠 智能"> 支</label><label style="display:flex;gap:6px;align-items:center;font-size:12.5px"><input type="checkbox" id="hLite"${hc.lite!==false?' checked':''}>精簡模式：那台電腦的大視窗藏起來，只留右下角小圖示（看不到檔名、圖片、影片）</label>
        <input id="hM" class="ssearch" placeholder="主電腦網址（https://…ts.net:9461）" value="${esc(hc.master||'')}" style="width:100%;margin:4px 0"><div class="row" style="gap:6px"><input id="hK" class="ssearch grow" placeholder="${hc.key_set?'配對碼（已存，要換再填）':'配對碼'}" style="min-width:0"><input id="hN" class="ssearch" placeholder="這台的名字" value="${esc(hc.name||'')}" style="width:130px"><button class="pill acc" data-hsave>存</button></div>
        <div id="hSt" class="mu" style="font-size:12px;margin-top:4px"></div><div id="hUp" style="margin-top:6px"></div></div></details>`;
      $('#dnLoc').onchange=e=>post({a:'local',on:e.target.checked});$('#dnHlp').onchange=e=>post({a:'helpers',on:e.target.checked});$('#dnPxa').onchange=e=>post({a:'pxall',on:e.target.checked});$('#hOn').onchange=e=>post({a:'hsetup',on:e.target.checked});if($('#hPar'))$('#hPar').onchange=e=>post({a:'hsetup',par:+e.target.value});$('#dnUp').onchange=e=>post({a:'setup',upmb:+e.target.value});$('#dnDn').onchange=e=>post({a:'setup',dlmb:+e.target.value});
      $('#dnHelp').querySelectorAll('[data-bulk]').forEach(b=>b.onclick=()=>post({a:'bulk',on:b.dataset.bulk==='1',gb:+$('#bkGb').value||180,ssid:$('#bkSs').value}));if($('#bkGb'))$('#bkGb').onchange=e=>post({a:'bulk',gb:+e.target.value});if($('#bkSs'))$('#bkSs').onchange=e=>post({a:'bulk',ssid:e.target.value});upd()}
    if($('#dnHL')&&!(document.activeElement&&document.activeElement.matches&&document.activeElement.matches('[data-hpw]')))$('#dnHL').innerHTML=H.length?H.map(h=>`<div style="font-size:12.5px;padding:3px 0;border-bottom:1px solid #8882">${h.on?'🟢':'⚪'} <b>${esc(h.lab||h.name)}</b>　${h.cur?`算 ${esc(h.cur)} ${Math.round(h.pct||0)}%`:(h.on?'等下一支':`${sec(h.ago)} 前`)}・算完 ${N(h.done)} 支${h.held_gb!=null?`・📦 存了 ${N(h.held_n||0)} 支 ${(+h.held_gb).toFixed(1)} GB${h.free_gb!=null?`（硬碟剩 ${Math.round(h.free_gb)} GB）`:''}`:''}${h.ssid?`・📶 ${esc(h.ssid)}`:''}${h.bulk_msg?`<br><span style="color:${h.bulk_ok?'#ff9f43':'#ffc94d'}">${esc(h.bulk_msg)}</span>`:''}・${(+((ST.cfg||{}).pxcap)||0)===0?'🌐 直接拿原檔':'🔵 3060 先轉 480p'}${h.net!=null?`（量到 ${(+h.net).toFixed(0)} MB/s${h.rtt!=null?`・來回 ${h.rtt} 毫秒`:''}）`:''}<br><span style="font-size:12.5px">同時算 <select data-hpw="${esc(h.name)}">${Array.from({length:21},(_,v)=>`<option value="${v}"${(h.smart?0:+h.par)===v?' selected':''}>${v?v+' 支':'🧠 智能（重新找甜蜜點）'}</option>`).join('')}</select> <span class="mu">（在這裡調就好，那台幾秒內照做）</span> <button class="pill" data-rsw="${esc(h.name)}" style="height:24px;padding:0 8px">🔄 重新找甜蜜點</button></span>${h.tune?`<br><span style="color:#ffc94d;font-size:12px">${esc(h.tune)}</span>`:''}${h.spd?`・⚡ ${h.spd.x}×・${h.spd.mb} MB/s`:''}${h.ver?`・V${esc(h.ver)}`:''}${h.sys?`<div class="mu" style="font-size:11.5px">🖥 CPU ${h.sys.cpu??'—'}%・記憶體 ${h.sys.ram??'—'}%・顯卡 ${h.sys.gpu??'—'}%・顯卡 ${h.sys.gt??'—'}°${h.sys.ct!=null?'・CPU '+h.sys.ct+'°':''}</div>`:''}${h.diag&&h.diag.who?`<div style="font-size:12px;color:#ffc94d">🔎 瓶頸：${esc(h.diag.who)}　${esc(h.diag.why)}</div>`:''}</div>`).join(''):'<div class="mu" style="font-size:12px">還沒有幫手電腦連上來</div>';
    if($('#hSt'))$('#hSt').textContent=hc.on?`${hs.run?'🟢':'⚪'} ${hs.cur?'正在算 '+hs.cur+' '+Math.round(hs.pct||0)+'%・':''}${hs.msg||''}・算完 ${hs.done||0} 支`:'';
    const ic={todo:'⏳ 還沒看',none:'😶 沒找到跳舞',err:'⚠ 出錯',dance:'💃'};
    const RW=(ST.rows||[]).map((r,i)=>[r,i]),DN_=RW.filter(([r])=>r.st!=='todo'),AC=ST.active||[];   // V0.7.80 上面：正在做的；下面：做完的收進「已完成」
    const acH=AC.length?`<div style="border:1px solid var(--vline);border-radius:12px;padding:8px;margin:6px 0"><b>⏳ 正在做（${AC.length}）</b>${AC.map(a=>`<div style="padding:6px 2px;border-bottom:1px solid #8882"><div style="font-size:13px;word-break:break-all"><b>［${esc(a.who)}］${esc(a.what)}</b>${a.k<2?` ${Math.round(a.pct||0)}%`:''}　${a.via?`<span style="font-size:12px;border:1px solid #8886;border-radius:6px;padding:0 4px">${esc(a.via)}</span> `:''}${esc(a.n)}</div>${a.k<2?`<div class="pg" style="margin-top:4px"><i style="width:${Math.round(a.pct||0)}%"></i></div>`:''}</div>`).join('')}</div>`:'';
    const op=$('#dnDone')?$('#dnDone').open:false,ls=JSON.stringify([AC,DN_.map(([r])=>[r.p,r.st,r.oz,r.by,r.like,r.fav])]);
    if(ls!==window.__dnLs||!$('#dnL').innerHTML){window.__dnLs=ls;$('#dnL').innerHTML=acH+(DN_.length?`<details id="dnDone"${op?' open':''} style="border:1px solid var(--vline);border-radius:12px;padding:8px;margin:6px 0"><summary><b>✔ 已完成（${N(DN_.length)}）</b></summary>`:'')+DN_.slice(0,window.__dnMx||200).map(([r,i])=>`<div style="border-bottom:1px solid #8883;padding:7px 2px"><div class="row" style="gap:6px"><b class="grow" style="min-width:0;word-break:break-all;font-size:13px">${esc(r.n)}</b>${r.out?`<button class="pill acc" data-pl="${i}">▶ 精華</button>`:''}<button class="pill" data-po="${i}">原片</button></div>
      <div class="mu" style="font-size:12px">${r.by?`<b>［${esc(r.by)}］</b>`:''}${r.st==='dance'?`💃 ${r.segs.length} 段、共 ${sec(r.dl)}／原本 ${sec(r.dur)}・${fmtB(r.z)} → ${fmtB(r.oz)}`:ic[r.st]}${r.err?'：'+esc(r.err):''}${r.part?`　⚠ 後面壞掉，只看前 ${sec(r.part)}`:''}</div></div>`).join('')+(DN_.length>(window.__dnMx||200)?`<button class="pill" data-dmx style="margin:8px 0">再看 200 支（還有 ${N(DN_.length-(window.__dnMx||200))} 支）</button>`:'')+(DN_.length?'</details>':'')+((ST.rows||[]).length?'':(ST.cfg.src?'<div class="mu">這個資料夾沒有影片</div>':''))}
    return J.run||I.run}
  const RVG={S:['S','無條件保存','#ffc94d'],A:['A','保存','#45d483'],AD:['AD','A-Dance','#56e39f'],AS:['AS','A-Sing','#f78fb3'],B:['B','普通','#2ec4b6'],E:['E','觀察','#4dc9ff'],G:['G','只錄聲音','#b48cff'],F:['F','刪除','#ff4d6d']},RVGK=Object.keys(RVG);   // V0.7.60 跟 TikLive 主播清單同一套等級
  function roster(){   // V0.7.60 👥 主播清單：照檔名「主播-20260111…」分人，每人一張卡（TikLive 主播清單同樣子）；點進去看他的每一場精華
    if(!$('#rvCss')){const c=document.createElement('style');c.id='rvCss';c.textContent=`.rvGrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(92px,1fr));gap:8px}
.rvC{display:flex;flex-direction:column;align-items:center;gap:3px;padding:8px 4px;border-radius:12px;background:rgba(140,150,165,.08);border:2px solid transparent;min-width:0;color:inherit;font:inherit;cursor:pointer;-webkit-touch-callout:none;user-select:none}
.rvAv{position:relative;width:64px;height:64px;border-radius:50%;background:rgba(140,150,165,.25);display:flex;align-items:center;justify-content:center;flex:none}
.rvAv i{font-style:normal;font-size:24px;opacity:.6}.rvAv img,.rvAv video{position:absolute;inset:0;width:100%;height:100%;border-radius:50%;object-fit:cover;pointer-events:none}
.rvBadge{position:absolute;top:-4px;right:-6px;color:#111;font-size:11px;min-width:22px;height:22px;padding:0 3px;border-radius:11px;display:flex;align-items:center;justify-content:center;font-weight:800}
.rvN{font-size:13px;max-width:100%;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.rvC small{font-size:11px;opacity:.65;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:100%}
.rvLvH{grid-column:1/-1;display:flex;align-items:center;gap:8px;padding:10px 4px 2px;font-size:14px;color:var(--gc);border-bottom:2px solid var(--gc)}.rvLvH b{font-size:17px}.rvLvH em{font-style:normal;opacity:.65;font-size:12px;margin-left:auto}
.rvF{border:1px solid var(--gc,#8a93a366);background:transparent;color:var(--text);border-radius:16px;padding:4px 10px;font-size:12.5px}.rvF.on{background:var(--gc,#8a93a3);color:#111;font-weight:700}
.rvS{display:flex;gap:8px;align-items:center;padding:8px 4px;border-bottom:1px solid #8883;cursor:pointer}.rvS b{font-weight:600}`;document.head.appendChild(c)}
    const d=document.createElement('div');d.style.cssText='position:fixed;inset:0;z-index:98000;background:var(--bg,#0e1116);overflow:auto;padding:max(10px,env(safe-area-inset-top)) 12px 40px';document.body.appendChild(d);const close=layer(d);
    let U_=null,f=LS.get('rvF','all'),q='',sort=LS.get('rvSort','lv');
    const people=()=>{const M={};(ST.rows||[]).filter(r=>r.out).forEach(r=>{const k=r.who||'others';(M[k]=M[k]||{u:k,rows:[],z:0,dl:0,last:''}).rows.push(r);M[k].z+=r.oz;M[k].dl+=r.dl;if((r.day||'')>M[k].last)M[k].last=r.day||''});
      return Object.values(M).map(x=>Object.assign(x,{g:(ST.lv||{})[x.u]||'',n:x.rows.length}))};
    const nNew=x=>x.rows.filter(r=>!r.sn).length;   /* V0.8.58 使用者更正：沒點開過的那幾支（點開過一支才減一；點進主播頁不算） */   /* V0.8.52 上次點開之後新做好的幾場（點開就歸零） */
    const card=x=>{const g=RVG[x.g],r0=x.rows[0],nw=nNew(x);return `<button type="button" class="rvC" data-ru="${esc(x.u)}" style="${g?'border-color:'+g[2]:''}"><span class="rvAv">${nw?`<b style="position:absolute;top:-4px;left:-6px;z-index:2;background:#ff3b5c;color:#fff;font-size:11px;min-width:20px;height:20px;padding:0 4px;border-radius:10px;display:flex;align-items:center;justify-content:center;font-weight:800">${nw}</b>`:''}<i>${esc((x.u.trim()||'?').slice(0,1))}</i>${r0?`<img loading="lazy" decoding="async" alt="" src="${AV(r0)}" onerror="this.remove()">`:''}${g?`<b class="rvBadge" style="background:${g[2]}">${g[0]}</b>`:''}</span><span class="rvN">${esc(x.u)}</span><small>${x.n} 場 · ${fmtB(x.z)}</small><small>${x.last||''}</small></button>`};
    const list=()=>{U_=null;let L=people();const C={};L.forEach(x=>C[x.g]=(C[x.g]||0)+1);
      if(f!=='all')L=L.filter(x=>f==='none'?!x.g:x.g===f);if(q)L=L.filter(x=>x.u.toLowerCase().includes(q.toLowerCase()));
      if(sort==='lv'){const O={};RVGK.forEach((k,i)=>O[k]=i);L.sort((a,b)=>((O[a.g]??99)-(O[b.g]??99))||(b.last.localeCompare(a.last)))}else if(sort==='n')L.sort((a,b)=>b.n-a.n);else L.sort((a,b)=>b.last.localeCompare(a.last));
      let out='',cur=null;L.forEach(x=>{if(sort==='lv'&&x.g!==cur){cur=x.g;const g=RVG[x.g];out+=`<div class="rvLvH" style="--gc:${g?g[2]:'#8a93a3'}">${g?`<b>${g[0]}</b> ${g[1]}`:'<b>－</b> 未分類'} <em>${C[x.g]||0} 位</em></div>`}out+=card(x)});
      const SM=ST.sm||{};d.innerHTML=`<div class="row" style="gap:6px;margin-bottom:8px"><b style="font-size:17px" class="grow">👥 主播清單 <small class="mu" style="font-size:12px">${people().length} 位</small></b><button class="pill${SM.left&&!SM.run?' acc':''}" data-rsm${SM.left&&!SM.run?'':' disabled style="opacity:.45"'} title="把精華轉成拖時間軸很順的版本（每 0.4 秒一張完整畫面）">${SM.run?`🎞 轉檔中・還有 ${SM.left} 支`:(SM.left?`🎞 一鍵轉檔（${SM.left} 支）`:'🎞 都是順滑版')}</button><button class="pill" data-rx>✕</button></div>${SM.run&&SM.msg?`<div class="mu" style="font-size:11.5px;margin:-4px 0 6px">${esc(SM.msg)}</div>`:''}
        <div class="row" style="gap:5px;flex-wrap:wrap;margin-bottom:6px"><button class="rvF${f==='all'?' on':''}" data-rf="all">全部</button>${RVGK.map(k=>`<button class="rvF${f===k?' on':''}" data-rf="${k}" style="--gc:${RVG[k][2]}">${k} ${RVG[k][1]} ${C[k]||0}</button>`).join('')}<button class="rvF${f==='none'?' on':''}" data-rf="none">未分類 ${C['']||0}</button></div>
        <div class="row" style="gap:6px;margin-bottom:8px"><input id="rvQ" class="ssearch grow" placeholder="🔍 找主播" value="${esc(q)}" style="min-width:0"><select id="rvSo" class="ssearch" style="width:auto"><option value="lv"${sort==='lv'?' selected':''}>依等級</option><option value="last"${sort==='last'?' selected':''}>最近</option><option value="n"${sort==='n'?' selected':''}>場次多</option></select></div>
        <div class="mu" style="font-size:11.5px;margin-bottom:6px">名字＝檔名裡日期（20260111、2025-10-30 這種）前面那一段，例如「名字_20251130…」「Screenrecorder-2025-10-30…」；真的找不到日期的才放 others。長按卡片＝改等級</div><div class="rvGrid">${out||'<div class="mu">還沒有精華</div>'}</div>`;
      const qi=$('#rvQ',d);qi.oninput=()=>{q=qi.value;clearTimeout(qi._t);qi._t=setTimeout(()=>{const p=qi.selectionStart;list();const n=$('#rvQ',d);n.focus();try{n.setSelectionRange(p,p)}catch(_){}},300)};
      $('#rvSo',d).onchange=e=>{sort=e.target.value;LS.set('rvSort',sort);list()}};
    let BK1=null;const back1=fb=>{if(!BK1)return;const f_=BK1;BK1=null;list();if(fb!==true)bkDone(f_)};   // V0.8.12 主播頁按返回＝回主播清單（不是關掉整個）
    const open1=u=>{U_=u;const x=people().find(y=>y.u===u);if(!x)return list();if(!BK1){BK1=fb=>back1(fb);bkPush(BK1)}const g=RVG[x.g];const R=x.rows.slice().sort((a,b)=>(b.day||'').localeCompare(a.day||'')||b.n.localeCompare(a.n));
      d.innerHTML=`<div class="row" style="gap:8px;margin-bottom:8px"><button class="pill" data-rb>‹ 主播清單</button><span class="rvAv" style="width:44px;height:44px"><i>${esc(u.slice(0,1))}</i>${R[0]?`<img decoding="async" alt="" src="${AV(R[0])}" onerror="this.remove()">`:''}</span><b class="grow" style="font-size:17px;min-width:0;overflow:hidden;text-overflow:ellipsis">${esc(u)}</b><button class="pill" data-rx>✕</button></div>
        <div class="row" style="gap:5px;flex-wrap:wrap;margin-bottom:8px">${RVGK.map(k=>`<button class="rvF${x.g===k?' on':''}" data-rl="${k}" style="--gc:${RVG[k][2]}">${k} ${RVG[k][1]}</button>`).join('')}<button class="rvF${!x.g?' on':''}" data-rl="">未分類</button></div>
        <div class="row" style="gap:6px;margin-bottom:6px"><span class="mu grow" style="font-size:12.5px">${x.n} 場・跳舞共 ${sec(x.dl)}・${fmtB(x.z)}</span><button class="pill acc" data-rp="0">▶ 全部連播</button></div>
        <div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(140px,1fr));gap:10px">${R.map((r,i)=>`<div data-rp="${i}" style="cursor:pointer;border:1px solid var(--vline);border-radius:12px;overflow:hidden;background:var(--panel,#161a21);min-width:0"><div style="position:relative;aspect-ratio:9/16;background:#000">${r.sn?'':'<b style="position:absolute;top:6px;left:6px;z-index:2;background:#ff3b5c;color:#fff;font-size:11px;border-radius:8px;padding:1px 6px">沒看過</b>'}<img loading="lazy" decoding="async" alt="" src="${U('/api/dance',{a:'av',p:r.out,v:r.oz||0,big:1})}" onerror="this.remove()" style="width:100%;height:100%;object-fit:cover;display:block"><span style="position:absolute;left:6px;bottom:6px;background:#000a;color:#fff;border-radius:8px;padding:1px 6px;font-size:12px">▶ ${sec(r.dl)}</span>${r.fav||r.like?`<span style="position:absolute;right:6px;top:6px">${r.fav?'⭐':''}${r.like?'👍':''}</span>`:''}</div><div style="padding:6px 7px;font-size:12.5px;line-height:1.35"><b>${esc(r.day||'')}</b><div style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap">${esc(r.n.replace(/\\.[^.]+$/,'').replace(r.who0||u,'').replace(u,'').replace(/^[-_ ]+/,''))}</div><small class="mu">💃 ${r.segs.length} 段・原本 ${sec(r.dur)}・${fmtB(r.oz)}</small></div></div>`).join('')}</div>`;   // V0.8.11 每場一張小卡＋直的縮圖（看當天衣服、樣子）
      d._rows=R};
    d.onclick=async e=>{const b=e.target.closest('[data-rx],[data-rb],[data-rf],[data-ru],[data-rl],[data-rp],[data-rsm]');if(!b)return;const D=b.dataset;
      if(D.rx!=null)return close();
      if(D.rsm!=null){const r=await post({a:'smooth_go'});ST.sm=Object.assign(ST.sm||{},{run:true,on:true});return U_?open1(U_):list()}if(D.rb!=null)return BK1?back1():list();
      if(D.rf){f=D.rf;LS.set('rvF',f);return list()}
      if(D.ru!=null){if(d._lp){d._lp=0;return}return open1(D.ru)}
      if(D.rl!=null){await post({a:'lv',who:U_,g:D.rl});ST.lv=ST.lv||{};if(D.rl)ST.lv[U_]=D.rl;else delete ST.lv[U_];return open1(U_)}
      if(D.rp!=null){const R=d._rows||[];return feedRows(R,+D.rp)}};
    let lp=null,xy=null;d.addEventListener('pointerdown',e=>{const c=e.target.closest('[data-ru]');if(!c)return;xy=[e.clientX,e.clientY];lp=setTimeout(()=>{d._lp=1;lvPick(c.dataset.ru,xy)},550)});
    d.addEventListener('pointermove',e=>{if(lp&&xy&&Math.hypot(e.clientX-xy[0],e.clientY-xy[1])>10){clearTimeout(lp);lp=null}});['pointerup','pointercancel'].forEach(t=>d.addEventListener(t,()=>{clearTimeout(lp);lp=null}));
    d.addEventListener('contextmenu',e=>{if(e.target.closest('[data-ru]'))e.preventDefault()});
    const lvPick=(u,xy)=>{const m=document.createElement('div');m.style.cssText=`position:fixed;z-index:98500;left:${Math.min(xy[0],innerWidth-220)}px;top:${Math.min(xy[1],innerHeight-360)}px;background:var(--panel,#1b1f27);border:1px solid var(--line,#3a414d);border-radius:14px;padding:8px;width:210px;box-shadow:0 8px 28px #0009`;
      m.innerHTML=`<b style="display:block;margin-bottom:6px;overflow:hidden;text-overflow:ellipsis">${esc(u)}</b>${RVGK.map(k=>`<button class="rvF" data-ml="${k}" style="--gc:${RVG[k][2]};display:block;width:100%;text-align:left;margin:3px 0">${k}　${RVG[k][1]}</button>`).join('')}<button class="rvF" data-ml="" style="display:block;width:100%;text-align:left;margin:3px 0">－　未分類</button>`;
      const bd=document.createElement('div');bd.style.cssText='position:fixed;inset:0;z-index:98400;background:#0005';document.body.appendChild(bd);   // V0.7.99 點旁邊空白處就關掉
      document.body.appendChild(m);const cl=layer(m,()=>bd.remove());bd.onclick=e=>{e.stopPropagation();cl()};bd.addEventListener('pointerdown',e=>e.stopPropagation());
      m.onclick=async e=>{const b=e.target.closest('[data-ml]');if(!b)return;await post({a:'lv',who:u,g:b.dataset.ml});ST.lv=ST.lv||{};if(b.dataset.ml)ST.lv[u]=b.dataset.ml;else delete ST.lv[u];cl();list()}};
    list()}
  function feed(i0,onlyFav,all){const L=(ST.rows||[]).filter(r=>r.out&&(!onlyFav||r.fav)&&(all||onlyFav||!r.sn));if(!L.length&&!all&&!onlyFav)return toast('精華都看過了，按「全部（含看過）」可以重看').slice().sort((a,b)=>String(b.day||'').localeCompare(String(a.day||''))||String(b.n).localeCompare(String(a.n)));return feedRows(L,0)}   // V0.8.29 連播全部：最新的在最前面
  function feedRows(L,i){L=L.filter(r=>r.out);if(!L.length)return toast('還沒有精華');i=Math.max(0,Math.min(L.length-1,i||0));   // V0.7.49 ▶ 連播：像 TikTok 一樣上下滑換下一支，左右拖快轉；下一支先偷偷載好
    let rate=gRate(),loop=!!LS.get('dnLoop',false),mu=true;try{const m_=JSON.parse(sessionStorage.getItem('dnMuS')||'null');if(m_&&Date.now()-m_.t<60000)mu=!!m_.mu}catch(_){}const d=document.createElement('div');const muK=()=>{try{sessionStorage.setItem('dnMuS',JSON.stringify({mu,t:Date.now()}))}catch(_){}};const muT=setInterval(()=>{if(!d.isConnected)return clearInterval(muT);muK()},3000);   // V0.8.14 關掉播放器 1 分鐘內再開別支：照剛才的聲音狀態；超過 1 分鐘才變回靜音
    d.style.cssText='position:fixed;inset:0;z-index:99000;background:#000;touch-action:none;user-select:none;-webkit-user-select:none';
    const snT=setInterval(()=>{if(!d.isConnected)return clearInterval(snT);const r=L[i];if(!r||r.sn)return;if(snT.k!==r.out){snT.k=r.out;snT.t=Date.now();return}if(Date.now()-snT.t>800){r.sn=1;api('/api/dance',{a:'seen',outs:[r.out]},{quiet:1}).catch(()=>{})}},1000);   /* V0.8.52 點開過（停在這支 1 秒）＝看過：主播清單的數字減一、下次連播就不放 */
    d.innerHTML=`<div id="fS" style="position:absolute;inset:0;overflow:hidden"><video playsinline data-rbtn="1" class="fOn" style="position:absolute;inset:0;width:100%;height:100%;object-fit:contain;transition:transform .25s"></video><video playsinline data-rbtn="1" muted preload="auto" style="position:absolute;inset:0;width:100%;height:100%;object-fit:contain;transform:translateY(100%);transition:transform .25s"></video>
      <div id="fM" style="position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);font-size:46px;pointer-events:none;opacity:0;transition:opacity .3s;text-shadow:0 2px 10px #000"></div></div>
      <style>#fSide button{display:block;width:52px;height:52px;margin:10px 0;border-radius:26px;border:none;background:#0007;color:#fff;font-size:24px;line-height:1}#fSide button.on{background:#ff7eb6}#fSide small{display:block;font-size:10px;margin-top:-2px}</style>
      <div id="fSide" style="position:absolute;right:10px;bottom:120px;z-index:2;text-align:center"><button data-fk="like" title="讚">👍<small>讚</small></button><button data-fk="fav" title="加到最愛">⭐<small>最愛</small></button><button data-fk="del" title="移到待刪除">🗑<small>刪除</small></button><button data-fk="fb" title="這段不是跳舞、或有漏掉的：告訴 AI">🚩<small>回報</small></button></div>
      <div style="position:absolute;top:0;left:0;right:0;padding:max(10px,env(safe-area-inset-top)) 10px 18px;background:linear-gradient(#000b,transparent);display:flex;gap:6px;align-items:center"><div id="fT" style="flex:1;min-width:0;font-size:12.5px;color:#fff;line-height:1.35;text-shadow:0 1px 3px #000"></div><button class="pill" data-fx>✕</button></div>
      <div id="fBot" style="position:absolute;bottom:0;left:0;right:0;padding:6px 10px max(10px,env(safe-area-inset-bottom));background:#000">
        <div id="fCF" style="position:relative;height:${LS.get('dnCF',true)?'118px':'0'};overflow:hidden;margin-bottom:4px;transition:height .2s"></div>
        <div id="fBar" style="position:relative;height:22px;cursor:pointer"><div style="position:absolute;left:0;right:0;top:9px;height:4px;background:#fff3;border-radius:2px"></div><div id="fPg" style="position:absolute;left:0;top:9px;height:4px;background:#ff7eb6;border-radius:2px;width:0"></div></div>
        <style>#fCt .pill{padding:6px 9px;font-size:13px}</style><div class="row" id="fCt" style="gap:4px;align-items:center;color:#fff;font-size:12px;flex-wrap:nowrap"><span id="fTm" style="min-width:74px">0:00 / 0:00</span><span class="grow"></span>
          <button class="pill" data-fm title="聲音">${mu?'🔇':'🔊'}</button><button class="pill" data-fr data-rlab>${fmtR(rate)}</button><button class="pill${loop?' acc':''}" data-fl title="這支重複播（不自動下一支）">🔁</button><button class="pill" data-fo title="看原片（有每段跳舞的時間）">原片</button><a class="pill" id="fD" style="text-decoration:none;color:inherit">⬇</a><button class="pill" data-fn="-1">▲</button><button class="pill" data-fn="1">▼</button><button class="pill${LS.get('dnCF',true)?' acc':''}" data-fcf title="下面的縮圖列（像相簿一樣，點哪張就跳過去）">🎞</button></div>
        <div class="mu" style="font-size:11px;text-align:center;margin-top:4px">上下滑＝換一支・左右拖＝快轉／倒退・點一下＝暫停</div></div>`;
    document.body.appendChild(d);const close=layer(d);const S_=$('#fS',d);let A=S_.children[0],B=S_.children[1];
    const fit=()=>{const h=$('#fBot',d).offsetHeight;S_.style.bottom=h+'px'};fit();setTimeout(fit,300);addEventListener('resize',fit);   // V0.7.89 畫面不要被下面的播放列擋到：影片只放在播放列上面
    const cur=()=>A,show=m=>{const e=$('#fM',d);e.textContent=m;e.style.opacity=1;clearTimeout(show.t);show.t=setTimeout(()=>e.style.opacity=0,600)};
    const load=(v,r,auto)=>{v.src=F(r.out);v.playbackRate=rate;v.muted=!auto||mu;if(auto)v.play().catch(()=>{})};
    const pre=()=>{const n=L[i+1];if(n&&B.dataset.k!==n.out){B.dataset.k=n.out;load(B,n,false);B.pause()}};
    const info=()=>{const r=L[i],dir=(r.p||'').split(/[\\/]/).slice(-2,-1)[0]||'';$('#fT',d).innerHTML=`<div style="font-size:15px;font-weight:700">👤 ${esc(r.who||'其他')} <span style="font-weight:400;font-size:12px;opacity:.85">${esc(r.day||'')}・💃 ${r.segs.length} 段・${i+1}／${L.length}</span></div><div style="opacity:.85;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">📁 ${esc(dir)}　📄 ${esc(r.n)}</div>`;cf();$('[data-fk="like"]',d).classList.toggle('on',!!r.like);$('[data-fk="fav"]',d).classList.toggle('on',!!r.fav);const a=$('#fD',d);a.href=F(r.out);a.download=r.out.split(/[\\/]/).pop()};
    const cf=()=>{const el=$('#fCF',d);if(!el||!LS.get('dnCF',true))return;const W=el.clientWidth||innerWidth,cw=70,K=Math.max(3,Math.min(8,Math.floor(W/2/48)));let h='';   // V0.8.29 相簿式縮圖列：正在播的在中間最上面，兩邊一層一層疊下去；左＝比較新
      for(let k=-K;k<=K;k++){const j=i+k,r=L[j];if(!r)continue;const a=Math.abs(k),x=W/2-cw/2+k*(a?Math.max(30,58-a*3):0)+(k?Math.sign(k)*22:0),sc=a?Math.max(.55,.86-a*.05):1;
        h+=`<div data-fj="${j}" style="position:absolute;left:${x}px;top:${a?8+a*2:0}px;width:${cw}px;height:${Math.round(cw*1.5)}px;transform:scale(${sc});transform-origin:center top;z-index:${50-a};border-radius:8px;overflow:hidden;background:#222;cursor:pointer;box-shadow:0 2px 8px #000c;${a?`filter:brightness(${Math.max(.45,.85-a*.06)})`:'outline:2px solid #ff7eb6'};transition:left .25s,transform .25s"><img loading="lazy" src="${U('/api/dance',{a:'av',p:r.out,v:r.oz||0,big:1})}" onerror="this.remove()" style="width:100%;height:100%;object-fit:cover;display:block"><span style="position:absolute;left:0;right:0;bottom:0;background:#000a;color:#fff;font-size:9.5px;padding:1px 3px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">${esc(r.who||'')}</span></div>`}
      el.innerHTML=h};
    const go=(n)=>{const j=i+n;if(!L[j]){show(n>0?'最後一支了':'第一支');return}const old=A;i=j;
      if(n===1&&B.dataset.k===L[i].out){A=B;B=old}else{load(old,L[i],true);info();pre();return}
      old.style.transition=A.style.transition='transform .25s';A.style.transform='translateY(0)';old.style.transform='translateY(-100%)';
      try{old.pause()}catch(_){};A.muted=mu;A.currentTime=0;A.playbackRate=rate;A.play().catch(()=>{});
      setTimeout(()=>{old.style.transition='none';old.style.transform='translateY(100%)';old.removeAttribute('data-k');pre()},300);info()};
    [S_.children[0],S_.children[1]].forEach(v=>{v.addEventListener('timeupdate',()=>{if(v!==A)return;const t=v.currentTime,dd=v.duration||0;$('#fPg',d).style.width=(dd?t/dd*100:0)+'%';$('#fTm',d).textContent=`${sec(t)} / ${sec(dd)}`});
      v.addEventListener('ended',()=>{if(v!==A)return;if(loop){v.currentTime=0;v.play().catch(()=>{})}else go(1)})});
    A.dataset.k=L[i].out;load(A,L[i],true);info();setTimeout(pre,800);
    let sx=0,sy=0,st0=0,mode='',moved=false;
    /* V0.8.57 左右拖＝順順地快轉：時間跟著手走（緩進緩出），拖越快畫面越模糊；放開後像空拍機一樣再滑一下、慢慢停住才接著播 */
    const PH={on:false,tgt:0,pos:0,v:0,lt:0,hx:[],wasP:false,raf:0,rel:false};
    const phStep=ts=>{const dt=Math.min(0.05,PH.lt?(ts-PH.lt)/1000:0.016);PH.lt=ts;const dd=A.duration||0;
      if(PH.rel){PH.tgt+=PH.v*dt;PH.v*=Math.exp(-dt/0.16)}
      PH.tgt=Math.max(0,Math.min(dd?dd-0.2:0,PH.tgt));const k=1-Math.exp(-dt/0.07),np=PH.pos+(PH.tgt-PH.pos)*k,sp=Math.abs(np-PH.pos)/Math.max(dt,0.001);PH.pos=np;
      if(Math.abs((A.currentTime||0)-PH.pos)>0.04){try{if(A.fastSeek&&sp>8)A.fastSeek(PH.pos);else A.currentTime=PH.pos}catch(_){}}
      A.style.filter=sp>1.5?`blur(${Math.min(3.5,sp*0.12).toFixed(2)}px) brightness(1.04)`:'';
      const del=PH.pos-st0;show(`${del>=0?'⏩':'⏪'} ${del>=0?'+':'−'}${sec(Math.abs(del))}・${sec(PH.pos)}`);
      if(PH.rel&&Math.abs(PH.v)<0.3&&Math.abs(PH.tgt-PH.pos)<0.03){PH.on=false;PH.rel=false;A.style.filter='';if(!PH.wasP)A.play().catch(()=>{});return}
      PH.raf=requestAnimationFrame(phStep)};
    const phStart=()=>{if(PH.on)return;PH.on=true;PH.rel=false;PH.wasP=A.paused;try{A.pause()}catch(_){}PH.pos=PH.tgt=A.currentTime||0;PH.v=0;PH.lt=0;PH.hx=[];cancelAnimationFrame(PH.raf);PH.raf=requestAnimationFrame(phStep)};
    S_.addEventListener('pointerdown',e=>{sx=e.clientX;sy=e.clientY;st0=A.currentTime||0;mode='';moved=false});
    S_.addEventListener('pointercancel',()=>{if(PH.on&&!PH.rel){PH.v=0;PH.rel=true}mode=''});
    S_.addEventListener('pointermove',e=>{if(e.buttons===0&&e.pointerType==='mouse')return;const dx=e.clientX-sx,dy=e.clientY-sy;
      if(!mode&&Math.hypot(dx,dy)>12)mode=Math.abs(dx)>Math.abs(dy)?'x':'y';
      if(mode==='x'){moved=true;const dd=A.duration||0;if(dd){phStart();PH.tgt=Math.max(0,Math.min(dd-0.2,st0+dx/innerWidth*Math.min(120,dd)));const n_=performance.now();PH.hx.push([n_,PH.tgt]);PH.hx=PH.hx.filter(h=>n_-h[0]<120)}}
      else if(mode==='y'){moved=true;A.style.transition='none';A.style.transform=`translateY(${dy*0.6}px)`}});
    S_.addEventListener('pointerup',e=>{const dy=e.clientY-sy;if(mode==='x'&&PH.on){const h=PH.hx;PH.v=h.length>1?(h[h.length-1][1]-h[0][1])/Math.max(0.03,(h[h.length-1][0]-h[0][0])/1000):0;PH.v=Math.max(-90,Math.min(90,PH.v));PH.rel=true;mode='';return}
      if(mode==='y'){A.style.transition='transform .25s';A.style.transform='translateY(0)';if(Math.abs(dy)>70)go(dy<0?1:-1)}
      else if(!moved){if(A.paused){A.play().catch(()=>{});show('▶')}else{A.pause();show('⏸')}}mode=''});
    $('#fBar',d).onclick=e=>{const r=e.currentTarget.getBoundingClientRect(),dd=A.duration||0;if(dd)A.currentTime=(e.clientX-r.left)/r.width*dd};
    const kb=e=>{if(!document.body.contains(d))return document.removeEventListener('keydown',kb);if(e.key==='ArrowDown')go(1);else if(e.key==='ArrowUp')go(-1);else if(e.key==='ArrowRight')A.currentTime+=5;else if(e.key==='ArrowLeft')A.currentTime-=5;else if(e.key===' '){e.preventDefault();A.paused?A.play():A.pause()}else if(e.key==='Escape')close()};document.addEventListener('keydown',kb);
    d.addEventListener('wheel',e=>{if(Math.abs(e.deltaY)>40&&!d._w){d._w=1;go(e.deltaY>0?1:-1);setTimeout(()=>d._w=0,500)}},{passive:true});
    d.onclick=async e=>{const b=e.target.closest('[data-fx],[data-fm],[data-fr],[data-fl],[data-fo],[data-fn],[data-fk],[data-fj],[data-fcf]');if(!b)return;const D=b.dataset;
      if(D.fj!=null){const j=+D.fj;if(j!==i)go(j-i);return}
      if(D.fcf!=null){const on=!LS.get('dnCF',true);LS.set('dnCF',on);b.classList.toggle('acc',on);$('#fCF',d).style.height=on?'118px':'0';setTimeout(()=>{fit();cf()},250);return}
      if(D.fm!=null){mu=!mu;muK();A.muted=mu;if(!mu)A.play().catch(()=>{});b.textContent=mu?'🔇':'🔊';show(mu?'🔇':'🔊');return}
      if(D.fk){const r=L[i];   // V0.7.59 👍 讚／⭐ 最愛／🗑 移到待刪除（不直接刪）
        if(D.fk==='fb'){const t_=A.currentTime||0;try{A.pause()}catch(_){};menu('🚩 回報給 AI（不會動到影片）',[['這一段不是跳舞（多抓了）',()=>post({a:'fb',p:r.p,k:'extra',t:t_})],['這支有跳舞沒抓到（漏掉了）',()=>post({a:'fb',p:r.p,k:'miss'})]]);const sh_=[...document.querySelectorAll('.sheet')].pop();if(sh_)sh_.style.zIndex=99999;return}
        if(D.fk==='like'){r.like=!r.like;b.classList.toggle('on',r.like);show(r.like?'👍':'取消讚');post({a:'mark',p:r.p,like:r.like});return}
        if(D.fk==='fav'){r.fav=!r.fav;b.classList.toggle('on',r.fav);show(r.fav?'⭐ 加到最愛':'取消最愛');post({a:'mark',p:r.p,fav:r.fav});return}
        if(D.fk==='del'){const w=prompt('移到「_待刪除」（不會直接刪，之後自己確認）：\n1＝只丟這支精華\n2＝只丟原片\n3＝精華和原片都丟','1');if(!w)return;const what={1:'hl',2:'orig',3:'both'}[w.trim()];if(!what)return;
          A.pause();const rr=await post({a:'trash',p:r.p,what});if(rr.ok){L.splice(i,1);if(!L.length){[A,B].forEach(v=>{try{v.pause()}catch(_){}});return close()}if(i>=L.length)i=L.length-1;B.removeAttribute('data-k');load(A,L[i],true);info();pre()}return}}
      if(D.fx!=null){[A,B].forEach(v=>{try{v.pause();v.removeAttribute('src');v.load()}catch(_){}});return close()}
      if(D.fr!=null){ratePick();const t_=setInterval(()=>{if(!d.isConnected||!document.getElementById('rateBox')){clearInterval(t_);rate=gRate()}},500);return}
      if(D.fl!=null){loop=!loop;LS.set('dnLoop',loop);b.classList.toggle('acc',loop);return}
      if(D.fo!=null){A.pause();return play(L[i],false)}
      if(D.fn)go(+D.fn)}}
  function play(r,hl){const d=document.createElement('div');d.style.cssText='position:fixed;inset:0;z-index:99500;background:#000c;display:flex;align-items:center;justify-content:center';
    d.innerHTML=`<div style="width:min(96vw,900px);max-height:94vh;background:#15171c;border:1px solid #fff2;border-radius:14px;padding:8px;display:flex;flex-direction:column;gap:6px"><div class="row" style="gap:6px"><b class="grow" style="font-size:12px;word-break:break-all">${esc(hl?r.out.split(/[\\/]/).pop():r.n)}</b><button class="pill" data-x>✕</button></div>
      <video id="dnV" controls playsinline autoplay muted src="${F(hl?r.out:r.p)}" style="width:100%;max-height:72vh;background:#000;border-radius:8px"></video>
      ${!hl&&r.segs.length?`<div class="row" style="gap:5px;flex-wrap:wrap"><span class="mu" style="font-size:12px">跳舞段落：</span>${r.segs.map(([a,b])=>`<button class="pill" data-sk="${a}">${sec(a)}–${sec(b)}</button>`).join('')}</div>`:''}
      ${hl?'<div class="mu" style="font-size:11.5px">精華＝把跳舞的段落接在一起</div>':''}</div>`;
    document.body.appendChild(d);const close=layer(d);d.onclick=e=>{if(e.target===d||e.target.closest('[data-x]'))return close();const b=e.target.closest('[data-sk]');if(b){const v=$('#dnV');v.currentTime=+b.dataset.sk;v.play()}}}
  async function upd(){const r=await api('/api/cloud_upd',undefined,{quiet:1}).catch(()=>null);const e=$('#hUp');if(!r||!e)return;const n=r.r&&r.r.newer;   // 幫手電腦也看得到有沒有新版（簡單就好）
    e.innerHTML=`<span class="mu" style="font-size:12px">☁ V${esc(r.cur)}・${n?'<b style="color:#ffc94d">有新版</b>':'已是最新'}</span> <button class="pill" data-uck>檢查</button>${n?' <button class="pill acc" data-ugo>⬇ 更新</button>':''}`}
  tb.onclick=async e=>{if(e.target.closest('[data-dmx]')){window.__dnMx=(window.__dnMx||200)+200;window.__dnLs='';return draw()}const b=e.target.closest('[data-pk],[data-ins],[data-fast],[data-go],[data-stop],[data-pl],[data-po],[data-hsave],[data-uck],[data-ugo],[data-feed],[data-feedf],[data-feeda],[data-rv],[data-pxc]');if(!b)return;const D=b.dataset;
    if(D.pxc!=null){if(!confirm('把以前先轉好、等幫手來拿的 480p 暫存清掉？\n\n這些已經用不到了。原片、結果、精華都不會動。'))return;await post({a:'pxclear'});sig='';return draw()}
    if(D.hsave!=null){const k=$('#hK').value.trim();await post({a:'hsetup',master:$('#hM').value.trim(),name:$('#hN').value.trim(),key:k||null,on:$('#hOn').checked,lite:$('#hLite').checked,par:+($('#hPar')||{}).value||2});toast('✔ 存好了');hsig='';return draw()}
    if(D.uck!=null){const r=await api('/api/cloud_upd',{a:'check'});toast(r.newer?'有新版':'已是最新');return upd()}
    if(D.ugo!=null){const r=await api('/api/cloud_upd',{a:'go'});toast(r.message||'');return}
    if(D.pk)return dirSheet(ST.cfg[D.pk],D.pk==='src'?'影片在哪（例如 IG 整理的「螢幕錄影」）':'跳舞精華放哪',async p=>{await post({a:'setup',[D.pk]:p});sig='';draw()});
    if(D.fast!=null){await post({a:'fast',v:D.fast});return draw()}
    if(D.ins!=null){await post({a:'install'});return draw()}
    if(D.go!=null){await post({a:'start'});return draw()}
    if(D.stop!=null){await post({a:'stop'});return draw()}
    if(D.pl!=null)return feed(+D.pl);
    if(D.feed!=null)return feed(0);
    if(D.feeda!=null)return feed(0,false,true);
    if(D.feedf!=null)return feed(0,true);
    if(D.rv!=null)return roster();
    if(D.po!=null)return play(ST.rows[+D.po],false)};
  const r0=await draw();const tick=async()=>{if(!$('#dnTop'))return;const r=await draw();T=setTimeout(tick,r?2000:6000)};T=setTimeout(tick,r0?2000:6000)}
async function tXfer(){const tb=$('#tb');let T=null,lastH='';   // V0.6.83 🚛 穩定搬檔：上面這一筆 → 下面傳送清單；每顆硬碟待傳／待收
  const N=n=>(+n||0).toLocaleString(),sec=s=>{s=Math.round(s||0);return s<60?s+' 秒':s<3600?Math.floor(s/60)+' 分 '+(s%60)+' 秒':rsT(s)};
  const fin=s=>{const d=new Date(Date.now()+s*1000);return String(d.getHours()).padStart(2,'0')+':'+String(d.getMinutes()).padStart(2,'0')};
  const short=p=>{p=String(p||'');const a=p.split(/[\\/]/).filter(Boolean);return a.length>3?a[0]+'\\…\\'+a.slice(-2).join('\\'):p};
  const ST={run:['▶ 傳送中','#1e7d4a'],pause:['⏸ 暫停','#8a6d1f'],wait:['⏳ 排隊','#455a75'],done:['✔ 好了','#2f9bff'],stop:['⏹ 停了','#666'],fail:['⚠ 有失敗','#c62828']};
  const hot=v=>v==null?'':v>=90?' hot':v>=70?' warm':'';
  const post=async(x,quiet)=>{const r=await api('/api/xfer',x);if(!quiet&&r&&r.message)toast(r.message);return r};
  const disk=D=>{const io=D.rd!=null?`讀 <b>${D.rd}</b>・寫 <b>${D.wr}</b> MB/s`:(D.r_rate||D.w_rate?`傳 <b>${(D.r_rate||D.w_rate).toFixed(1)}</b> MB/s`:'閒著');
    return `<div class="xfDk${D.short?' bad':''}"><div class="xfDh"><b>💽 ${esc(D.name)}${D.label?` <small style="opacity:.7;font-weight:400">${esc(D.label)}</small>`:''}</b>${D.run?'<i class="on">傳送中</i>':D.n_job?'<i>等著</i>':''}<span class="xfBz${hot(D.busy)}" title="${D.own?'這台量不到 Windows 的硬碟忙碌 %（只顯示這裡傳的速度）':'Windows 工作管理員的「使用中時間」'}">${D.busy!=null?D.busy+'<small>%</small>':'—'}</span></div>
      <div class="xfDg"><div><small>⬆ 待傳（從這顆讀走）</small><b>${D.send?fmtB(D.send):'—'}</b></div><div><small>⬇ 待收（寫進這顆）</small><b>${D.recv?fmtB(D.recv):'—'}</b></div></div>
      <div class="xfDio">⚡ ${io}</div>
      ${D.size?`<div class="xfUse"><div class="rsMini"><i class="${hot(D.used_pct)}" style="width:${D.used_pct}%"></i></div><small>已用 <b class="${hot(D.used_pct)}">${D.used_pct}%</b>・剩 ${fmtB(D.free)}／${fmtB(D.size)}${D.short?'・<b style="color:#ff6b6b">⚠ 待收比剩的多，放不下</b>':''}</small></div>`:''}</div>`};
  const job=(j,i,Q)=>{const s=ST[j.state]||[j.state,'#555'],pc=j.pct||0,act=j.state==='run'||j.state==='pause';
    const ns=j.nsrc||j.src.length,src=ns===1?short(j.src[0]):short(j.src[0])+` 等 ${N(ns)} 項`;
    return `<div class="xfJ ${j.state}" data-jid="${j.id}" draggable="true"><div class="xfJh"><span class="xfN" title="按住拖曳排順序">⠿ #${j.id}</span><span class="xfSt" style="background:${s[1]}">${s[0]}</span><b class="xfPc">${pc.toFixed(pc<10?1:0)}<small>%</small></b></div>
      <div class="xfRt"><span title="${esc(j.src.join('\n'))}">${j.clear?'🧹 清空來源':j.mode==='move'?'✂ 搬移':'📄 複製'}　${esc(src)}</span><em>→</em><span title="${esc(j.dst)}">${esc(short(j.dst))}</span></div>
      <div class="rsBar${act?' big':''}"><i style="width:${pc}%"></i></div>
      <div class="xfSt2"><span>${fmtB(j.done_b)}／${fmtB(j.total_b)}${j.est_scan?'＋（還在算）':''}</span><span>${N(j.done_n||0)}／${N(j.total_n)} 個${j.skip?'・跳過 '+N(j.skip):''}</span>
        ${j.state==='run'?`<span>⚡ <b>${j.rate!=null?j.rate+' MB/s':'—'}</b></span><span>⏱ ${j.eta!=null?'還要 '+sec(j.eta)+'・'+fin(j.eta)+' 好':'算時間中…'}</span>`:''}${j.el&&!act?`<span>花了 ${sec(j.el)}</span>`:''}</div>
      ${act?`<div class="xfLat">💽 寫進硬碟 ${j.lat!=null?j.lat+' ms':'—'}${j.lim?'・限速 '+j.lim+' MB/s':'・不限速'}${j.cap?'（上限 '+j.cap+'）':''}${j.note?'・<b style="color:#f0ad4e">'+esc(j.note)+'</b>':''}</div>`:''}
      ${(j.spd||[]).length>2?(S=>{const M=Math.max(1,...S.map(x=>x[1])),W=300,H=34,X=i=>i*W/(S.length-1),Y=v=>H-2-(H-4)*v/M;return `<svg class="xfSpd" viewBox="0 0 ${W} ${H}" preserveAspectRatio="none"><title>速度（最高 ${M} MB/s）；紅點＝硬碟塞住降速</title><polyline fill="none" stroke="#4dd68a" stroke-width="1.6" vector-effect="non-scaling-stroke" points="${S.map((x,i)=>X(i).toFixed(1)+','+Y(x[1]).toFixed(1)).join(' ')}"/>${S.map((x,i)=>x[3]?`<circle cx="${X(i).toFixed(1)}" cy="${Y(x[1]).toFixed(1)}" r="2" fill="#ff5252"/>`:'').join('')}</svg><div class="xfLat" style="margin-top:0">📈 速度：最高 ${M} MB/s・平均 ${(S.reduce((a,x)=>a+x[1],0)/S.length).toFixed(0)} MB/s${S.some(x=>x[3])?'・<span style="color:#ff5252">● 塞住降速 '+S.filter(x=>x[3]).length+' 次</span>':''}</div>`})(j.spd):''}
      ${j.cur?`<div class="xfCur" title="${esc(j.cur)}">📄 ${esc(j.cur.split(/[\\/]/).pop())}<em>${fmtB(j.cur_sz)}</em></div>`:''}
      <div class="xfMsg">${esc(j.msg||'')}</div>
      ${!act&&(j.skip||j.nren||j.nfail||j.csv)?`<details class="xfDet"><summary${j.nfail?' style="color:#ff6b6b"':''}>📋 明細：傳好 ${N(j.done_n||0)}${j.skip?'・跳過 '+N(j.skip):''}${j.nren?'・改名 '+N(j.nren):''}${j.nfail?'・⚠ 失敗 '+N(j.nfail)+'（原檔都還在）':''}</summary>
        ${j.skip?`<div class="xfLat">跳過＝目標已經有同名同大小的${j.mode==='move'?'（確認一樣後刪了來源）':''}</div>`:''}
        ${j.nren?`<div class="xfLat">改名＝目標已經有同名但不一樣的，另存成「名字 (2)」：</div>${j.ren.map(r=>`<div class="rsU">${esc(r[1].split(/[\\/]/).pop())}<em>${esc(short(r[0]))}</em></div>`).join('')}${j.nren>j.ren.length?`<div class="xfLat">…還有 ${N(j.nren-j.ren.length)} 個（看 CSV）</div>`:''}`:''}
        ${j.nfail?`<div class="xfLat" style="color:#ff6b6b">失敗：</div>${j.fail.map(f=>`<div class="rsU">${esc(short(f[0]))}<em>${esc(f[1])}</em></div>`).join('')}`:''}
        <div class="xfBt">${j.nfail?`<button data-retry="${j.id}">🔁 只重試失敗的</button>`:''}${j.csv?`<a class="pill" style="font-size:12px;padding:3px 11px" href="${U('/api/xfer',{a:'csv',id:j.id})}" download>⬇ 明細 CSV</a>`:''}</div></details>`:''}
      <div class="xfBt">${j.state==='run'?`<button data-op="pause" data-id="${j.id}">⏸ 暫停</button>`:''}${['pause','stop','fail'].includes(j.state)||(j.state==='wait'&&j.aft)?`<button data-op="resume" data-id="${j.id}">▶ 繼續</button>`:''}${['run','pause','wait'].includes(j.state)?`<button data-op="stop" data-id="${j.id}">⏹ 停止</button>`:''}${j.state==='wait'&&i?`<button data-op="top" data-id="${j.id}">⏫ 最前面</button><button data-op="up" data-id="${j.id}">⬆ 往前</button>`:''}${j.state==='wait'&&i<Q.length-1?`<button data-op="down" data-id="${j.id}">⬇ 往後</button>`:''}${!act||j.state==='pause'&&!j.run?`<button data-op="remove" data-id="${j.id}">✕ 拿掉</button>`:''}</div></div>`};
  let j_last={draft:{}};const OPEN=new Set(),TC={};   // V0.6.84 🌳 樹狀圖（像 TreeSize）：展開了哪些、抓過的
  const tkey=(src,rel)=>src+'|'+rel;
  const MORE={},ACT={v:''};   // V0.6.85 「…還有 N 個」看下一批；點名字出現「只勾這個／全部勾回來」
  async function tget(src,rel,scan,fo){const k=tkey(src,rel)+'|'+(fo||0),c=TC[k];if(c&&Date.now()-c.t<(scan?2500:6000))return c.d;const d=await api(U('/api/xfer',{a:'tree',src,rel,fo:fo||0}),undefined,{quiet:true});TC[k]={t:Date.now(),d};return d}
  const dupT=d=>d?(d.part?`<em class="xfDp part">部分已排（#${d.job}）</em>`:`<em class="xfDp">已排在 #${d.job}${d.st==='run'?'・傳送中':''}</em>`):'';
  const actRow=(src,rel,dep,top)=>ACT.v===tkey(src,rel)?`<div class="xfTr xfAct" style="--d:${dep+1}">${top?'':`<button class="pill" data-only="${esc(rel)}" data-src="${esc(src)}">☑ 只勾這個</button>`}<button class="pill" data-chkall="${esc(src)}">✅ 全部勾回來</button></div>`:'';
  async function rows(src,rel,dep,mx,scan,pOff){const t=await tget(src,rel,scan);if(!t||!t.ok)return `<div class="xfTr" style="--d:${dep}"><small>${esc((t&&t.message)||'讀不到')}</small></div>`;
    let FL=t.files,MR=t.more;for(let fo=400;fo<(MORE[tkey(src,rel)]||400);fo+=400){const t2=await tget(src,rel,scan,fo);if(t2&&t2.ok){FL=FL.concat(t2.files);MR=t2.more}}
    const M=mx||t.max||Math.max(1,...t.dirs.map(x=>x.b),...t.files.map(x=>x.b));let o='';
    for(const x of t.dirs){const k=tkey(src,x.rel),op=OPEN.has(k),off=x.off||pOff;
      o+=`<div class="xfTr${off?' off':x.dup&&!x.dup.part?' dup':x.dup?' prt':''}" style="--d:${dep}"><input type="checkbox" data-tg="${esc(x.rel)}" data-src="${esc(src)}"${off?'':' checked'}${pOff?' disabled':''}><button class="xfTw" data-tw="${esc(k)}">${op?'▾':'▸'}</button><span class="xfTn" data-act="${esc(k)}">📁 ${esc(x.n)}</span>${dupT(x.dup)}<i class="xfTb"><b style="width:${100*x.b/M}%"></b></i><span class="xfTs">${fmtB(x.b)}</span><span class="xfTc">${N(x.cnt)} 檔</span></div>`+actRow(src,x.rel,dep,false);
      if(op)o+=await rows(src,x.rel,dep+1,0,scan,off)}
    for(const x of FL){const off=x.off||pOff;o+=`<div class="xfTr f${off?' off':x.dup?' dup':''}" style="--d:${dep}"><input type="checkbox" data-tg="${esc(x.rel)}" data-src="${esc(src)}"${off?'':' checked'}${pOff?' disabled':''}><span class="xfTw"></span><span class="xfTn" data-act="${esc(tkey(src,x.rel))}">📄 ${esc(x.n)}</span>${dupT(x.dup)}<i class="xfTb"><b style="width:${100*x.b/M}%"></b></i><span class="xfTs">${fmtB(x.b)}</span><span class="xfTc"></span></div>`+actRow(src,x.rel,dep,false)}
    if(MR)o+=`<div class="xfTr" style="--d:${dep}"><button class="pill" data-more="${esc(tkey(src,rel))}">…還有 ${N(MR)} 個小檔，看下一批</button></div>`;return o}
  async function draw(){if($('#tb')!==tb)return clearInterval(T);let j;try{j=await api('/api/xfer',undefined,{quiet:true})}catch(e){return}if($('#tb')!==tb||!j)return;
    const ae=document.activeElement;if(ae&&ae.tagName==='INPUT'&&ae.type!=='checkbox'&&tb.contains(ae))return;if(XD.id)return;
    j_last=j;const D=j.draft||{},J=j.jobs||[],K=j.disks||[],live=J.filter(x=>x.state!=='done');let IT='';
    for(const I of (D.items||D.src.map(p=>({p,scan:1,n:0,d:0,b:0,isdir:1,ok:1})))){const k=tkey(I.p,''),op=OPEN.has(k);
      IT+=`<div class="xfIt${I.dup&&!I.dup.part?' dup':I.dup?' prt':''}">${I.isdir?`<button class="xfTw" data-tw="${esc(k)}">${op?'▾':'▸'}</button>`:''}<span title="${esc(I.p)}" data-act="${esc(k)}">${I.isdir?'📁':'📄'} ${esc(short(I.p))}${dupT(I.dup)}</span><small class="xfEst${I.scan?' sc':''}">${!I.ok?'⚠ 找不到':(I.isdir?N(I.d)+' 資料夾・':'')+N(I.n)+' 檔・'+fmtB(I.b)+(I.scan?'・讀取中…':'')}${I.nex?`<br>取消 ${N(I.off_n)} 檔・${fmtB(I.off_b)}`:''}</small><button data-rm="${esc(I.p)}">✕</button></div>`;
      IT+=actRow(I.p,'',-1,true);
      if(op&&I.isdir)IT+=`<div class="xfTree">${await rows(I.p,'',0,0,I.scan,false)}</div>`}
    if($('#tb')!==tb)return;
    const tot=live.reduce((a,x)=>a+(x.total_b||0),0),dn=live.reduce((a,x)=>a+(x.done_b||0),0),rate=J.reduce((a,x)=>a+(x.state==='run'?x.rate||0:0),0),eta=Math.max(0,...J.filter(x=>x.state==='run').map(x=>x.eta||0));
    let h=(LS.get('xfHint','')?'':`<div class="si" style="font-size:12.5px;border:1px solid rgba(127,127,127,.3);border-radius:10px;margin-bottom:6px">🧭 <span style="font-weight:700">三個搬檔怎麼選</span>：🚛 <span style="font-weight:700">這裡</span>＝任意檔案／資料夾一筆一筆排隊搬・📦 整顆搬（電腦版）＝整顆硬碟搬到另一顆（預覽圖、紀錄跟著走）・📤 複製到上傳＝分好級的影片放到上傳資料夾 <button class="pill" id="xfHintX" style="padding:0 8px;font-size:11px">知道了</button></div>`)+`<div class="xfHero"><div><small>還要傳</small><b>${tot?fmtB(tot-dn):'—'}</b><em>${live.length?live.length+' 筆・'+J.filter(x=>x.state==='run').length+' 筆在傳':'清單空的'}</em></div>
      <div><small>總速度</small><b>${rate?rate.toFixed(1)+'<small> MB/s</small>':'—'}</b><em>${J.filter(x=>x.state==='run').length>1?'不同硬碟同時傳':'　'}</em></div>
      <div class="hl"><small>全部預計</small><b>${eta?fin(eta):'—'}</b><em>${eta?'還要 '+sec(eta):'　'}</em></div></div>`;
    if(K.length)h+=`<div class="tgh">💽 每顆硬碟（累計）</div><div class="xfDks">${K.map(disk).join('')}</div>`;
    h+=`<div class="tgh">📥 這一筆${D.src.length&&D.dst?'<button class="pill" id="xfRS" style="float:right;padding:2px 10px;font-size:12px">⭐ 存成常用路線</button>':''}</div>`+((j.routes||[]).length?`<div class="chips" style="margin:0 0 6px">${j.routes.map((r,i)=>`<span class="pill" style="display:inline-flex;gap:4px;align-items:center;padding:2px 4px 2px 10px">⭐ ${esc(r.name)}<button class="pill" data-rt="go" data-i="${i}" style="padding:0 8px;font-size:12px" title="放回上面直接排進清單">▶</button><button class="pill" data-rt="load" data-i="${i}" style="padding:0 8px;font-size:12px" title="放回上面（可以再改）">✎</button><button class="pill" data-rt="del" data-i="${i}" style="padding:0 6px;font-size:12px">✕</button></span>`).join('')}</div>`:'')+`<div class="xfDraft"><div class="xfCol"><div class="xfCh">⬅ 要搬的（${D.src.length}）</div>
        <div class="xfList">${D.src.length?IT:'<div class="xfEmpty">按「＋ 選資料夾」，或貼上路徑<br><small>電腦版可以直接從檔案總管拖進來</small></div>'}</div>
        ${D.src.length&&D.sum?`<div class="xfSum${D.sum.short?' bad':''}">📊 共 <b>${N(D.sum.d)}</b> 個資料夾・<b>${N(D.sum.n)}</b> 個檔・<b>${fmtB(D.sum.b)}</b>${D.sum.scan?'　<i>讀取中…（不用等，可以先按開始）</i>':'　✔ 算好了'}${D.sum.ndup?`<br><button class="pill xfDd" id="xfDedup">🚫 取消紅色（${D.sum.ndup} 項下面已經排過）</button>`:''}${D.sum.free!=null?`<br><small>目標剩 ${fmtB(D.sum.free)}${D.sum.short?'・⚠ 放不下':''}</small>`:''}</div>`:''}<div class="row" style="gap:6px"><button class="pill" id="xfAdd">＋ 選資料夾</button><input id="xfP" placeholder="或貼上路徑（可以一次貼好幾行）" style="flex:1;min-width:0"><button class="pill" id="xfPa">加</button></div></div>
      <div class="xfArrow">➜</div>
      <div class="xfCol"><div class="xfCh">➡ 目標資料夾</div><div class="xfList"><div class="xfIt${D.dst?'':' none'}"><span title="${esc(D.dst||'')}">${D.dst?'📂 '+esc(D.dst):'還沒選'}</span></div></div>
        <div class="row" style="gap:6px"><button class="pill" id="xfDst">📂 選目標</button><input id="xfDp" placeholder="或貼上路徑" style="flex:1;min-width:0"><button class="pill" id="xfDpa">設</button></div></div></div>
      <div class="rsSeg"><span>方式：</span><button data-mode="copy" class="${D.mode!=='move'?'on':''}">📄 複製（原本的留著）</button><button data-mode="move" class="${D.mode==='move'&&!D.clear?'on':''}">✂ 搬移（確認好才刪原本的）</button><button data-mode="clear" class="${D.mode==='move'&&D.clear?'on':''}">🧹 清空來源（目標已經有一樣的就刪，沒有的才搬）</button></div>
      <div class="rsSeg"><span>速度上限：</span>${[[0,'🧠 自動（塞住就降）'],[50,'50'],[100,'100'],[200,'200 MB/s']].map(([v,n])=>`<button data-cap="${v}" class="${(+D.cap||0)===v?'on':''}">${n}</button>`).join('')}</div>
      <details class="xfAdv"${LS.get('xfAdv',false)?' open':''}><summary>⚙ 更多選項${[D.conflict==='newer'?'比較新的蓋過去':'',j.sched?'🕑 '+({'22-8':'晚上','0-7':'半夜','9-18':'白天'}[j.sched]||j.sched):'',D.verify&&D.mode!=='move'?'✔ 再抽查':'',D.junk?'🧹 跳過雜檔':'',j.after?({sleep:'😴 做完睡眠',off:'⏻ 做完關機'}[j.after]||''):''].filter(Boolean).map(x=>`<em class="xfTag">${x}</em>`).join('')}</summary>
      <div class="rsSeg"><span>同名不同大小：</span><button data-cf="rename" class="${D.conflict!=='newer'?'on':''}">另存「名字 (2)」</button><button data-cf="newer" class="${D.conflict==='newer'?'on':''}" title="來源的修改時間比較新才蓋過去，不然跳過（像同步）">比較新的蓋過去</button></div>
      <div class="rsSeg"><span>🕑 時段：</span>${[['','全天'],['22-8','晚上 22～8'],['0-7','半夜 0～7'],['9-18','白天 9～18']].map(([v,n])=>`<button data-sched="${v}" class="${(j.sched||'')===v?'on':''}">${n}</button>`).join('')}</div>
      ${D.mode!=='move'?`<div class="rsSeg"><span>✔ 複製完：</span><button data-vf="0" class="${D.verify?'':'on'}">不用再查</button><button data-vf="1" class="${D.verify?'on':''}" title="每個檔讀頭中尾各 64 KB 跟來源比（比較慢；搬移本來就會查）">再抽查一次</button></div>`:''}
      <div class="rsSeg"><span>雜檔：</span><button data-junk="0" class="${D.junk?'':'on'}">全部傳</button><button data-junk="1" class="${D.junk?'on':''}" title="Thumbs.db、desktop.ini、.DS_Store、~$ 開頭、.tmp">🧹 跳過系統雜檔</button></div>
      ${j.win?`<div class="rsSeg"><span>全部做完後：</span>${[['','不動'],['sleep','😴 睡眠'],['off','⏻ 關機（60 秒後）']].map(([v,n])=>`<button data-after="${v}" class="${(j.after||'')===v?'on':''}">${n}</button>`).join('')}</div>`:''}
      </details>
      <button class="rsGo xfGo" id="xfGo"${D.src.length&&D.dst?'':' disabled'}>▶ 開始傳送（排進下面的清單）</button>`;
    h+=`<div class="tgh">👀 資料夾監看${D.src.length===1&&D.dst?'<button class="pill" id="xfWA" style="float:right;padding:2px 10px;font-size:12px">👀 監看左邊這個資料夾</button>':''}</div>`+((j.watch||[]).length?(j.watch.map((w,i)=>`<div class="xfIt" style="border:1px solid rgba(127,127,127,.25);border-radius:8px;margin:3px 0"><span title="${esc(w.src)} → ${esc(w.dst)}">${w.on?'👀':'⏸'} ${esc(short(w.src))} → ${esc(short(w.dst))}　<small class="mu">${w.mode==='move'?'搬移':'複製'}・自動排過 ${N(w.n)} 項${w.last?'・上次 '+new Date(w.last*1000).toLocaleString():''}</small></span><button data-wt="toggle" data-i="${i}" style="color:inherit">${w.on?'⏸':'▶'}</button><button data-wt="del" data-i="${i}">✕</button></div>`).join('')):`<div class="xfEmpty" style="padding:6px">上面左邊只放一個資料夾、選好目標，按「👀 監看左邊這個資料夾」：之後新放進去的（下載完、2 分鐘沒再變）自動排進來</div>`);
    h+=`<div class="tgh">📋 傳送清單${J.some(x=>x.state==='run'||x.state==='wait')?'<button class="pill" id="xfPA" style="float:right;padding:2px 10px;font-size:12px;margin-left:4px">⏸ 全部暫停</button>':''}${J.some(x=>x.state==='pause')?'<button class="pill" id="xfRA" style="float:right;padding:2px 10px;font-size:12px;margin-left:4px">▶ 全部繼續</button>':''}${J.some(x=>x.state==='done')?'<button class="pill" id="xfClr" style="float:right;padding:2px 10px;font-size:12px">🧹 清掉做完的</button>':''}</div>`+(J.length?J.map(job).join(''):'<div class="xfEmpty">還沒有。上面拉好一筆按「開始傳送」就會出現在這裡；正在傳的時候也可以一直加。</div>');
    h+=`<details class="rsWarn" style="background:transparent;border-color:rgba(127,127,127,.3)"><summary>❓ 怎麼不卡的</summary><small>用到同一顆硬碟的一筆做完才換下一筆（不會好幾筆擠在同一顆上互卡）；不同硬碟的同時傳。每寫 32 MB 叫 Windows 真的寫進硬碟，量花多久：超過 1.2 秒就把速度砍一半、順了再慢慢加回去（檔案總管卡 100%、回應 10000 ms 就是它先塞滿記憶體再一次灌硬碟）。小檔：邊掃邊傳、一次讀寫完。同一顆硬碟上搬移＝直接改位置、一瞬間。目標已經有同名同大小的跳過；同名不同大小另存「名字 (2)」。</small></details>`;
    if(h===lastH)return;lastH=h;const op=[...tb.querySelectorAll('details')].map(d=>d.open);tb.innerHTML=h;[...tb.querySelectorAll('details')].forEach((d,i)=>{if(op[i])d.open=true})}
  tb.onclick=async e=>{const sp=e.target.closest('[data-act]');if(sp&&!e.target.closest('button')){ACT.v=ACT.v===sp.dataset.act?'':sp.dataset.act;lastH='';return draw()}
    const b=e.target.closest('button');if(!b||b.disabled)return;
    if(b.id==='xfRS'){const nm=prompt('常用路線的名字（空白＝自動取名）','');if(nm===null)return;await post({a:'route',op:'save',name:nm});lastH='';return draw()}
    if(b.dataset.rt){if(b.dataset.rt==='del'&&!confirm('刪掉這條常用路線？'))return;await post({a:'route',op:b.dataset.rt,i:+b.dataset.i});for(const k in TC)delete TC[k];lastH='';return draw()}
    if(b.dataset.cf){if(b.dataset.cf==='newer'&&!confirm('同名不同大小時，來源比較新就直接蓋掉目標那個（蓋掉的找不回來）。確定？'))return;await post({a:'setup',conflict:b.dataset.cf},1);lastH='';return draw()}
    if(b.dataset.vf!==undefined){await post({a:'setup',verify:b.dataset.vf==='1'},1);lastH='';return draw()}
    if(b.id==='xfWA'){if(!confirm('監看左邊這個資料夾？之後新放進去的會自動用上面的方式（'+(j_last.draft.mode==='move'?'搬移':'複製')+'）搬到目標。現在裡面已經有的不算。'))return;await post({a:'watch',op:'add'});lastH='';return draw()}
    if(b.dataset.wt){if(b.dataset.wt==='del'&&!confirm('不監看這個資料夾了？'))return;await post({a:'watch',op:b.dataset.wt,i:+b.dataset.i});lastH='';return draw()}
    if(b.dataset.sched!==undefined){await post({a:'sched',v:b.dataset.sched});lastH='';return draw()}
    if(b.dataset.junk!==undefined){await post({a:'setup',junk:b.dataset.junk==='1'},1);lastH='';return draw()}
    if(b.id==='xfPA'||b.id==='xfRA'){await post({a:'ctl',op:b.id==='xfPA'?'pause_all':'resume_all'});lastH='';return draw()}
    if(b.dataset.after!==undefined){await post({a:'after',v:b.dataset.after});lastH='';return draw()}
    if(b.dataset.retry){await post({a:'retry',id:+b.dataset.retry});lastH='';return draw()}
    if(b.dataset.more){MORE[b.dataset.more]=(MORE[b.dataset.more]||400)+400;lastH='';return draw()}
    if(b.dataset.only!==undefined){await post({a:'only',src:b.dataset.src,rel:b.dataset.only});ACT.v='';for(const k in TC)delete TC[k];lastH='';return draw()}
    if(b.dataset.chkall!==undefined){await post({a:'check_all',src:b.dataset.chkall});ACT.v='';for(const k in TC)delete TC[k];lastH='';return draw()}
    if(b.id==='xfHintX'){LS.set('xfHint','1');lastH='';return draw()}
    if(b.id==='xfAdd')return addRoot('',{title:'⬅ 要搬的資料夾',ok:async p=>{await post({a:'setup',add:[p]},1);lastH='';draw()}});
    if(b.id==='xfDst')return addRoot('',{title:'➡ 目標資料夾',ok:async p=>{await post({a:'setup',dst:p},1);lastH='';draw()}});
    if(b.id==='xfPa'){const v=$('#xfP').value.split(/\r?\n/).map(x=>x.trim()).filter(Boolean);if(!v.length)return toast('先貼路徑');$('#xfP').value='';await post({a:'setup',add:v},1);lastH='';return draw()}
    if(b.id==='xfDpa'){const v=$('#xfDp').value.trim();if(!v)return toast('先貼路徑');$('#xfDp').value='';await post({a:'setup',dst:v},1);lastH='';return draw()}
    if(b.dataset.rm!==undefined){await post({a:'setup',rm:[b.dataset.rm]},1);lastH='';return draw()}
    if(b.dataset.tw){const k=b.dataset.tw;OPEN.has(k)?OPEN.delete(k):OPEN.add(k);lastH='';return draw()}
    if(b.id==='xfDedup'){await post({a:'dedup'});for(const k in TC)delete TC[k];lastH='';return draw()}
    if(b.dataset.mode){await post({a:'setup',mode:b.dataset.mode},1);lastH='';return draw()}
    if(b.dataset.cap!==undefined){await post({a:'setup',cap:+b.dataset.cap},1);lastH='';return draw()}
    if(b.id==='xfGo'){const D=j_last.draft||{};if(D.clear&&D.mode==='move'&&!confirm('🧹 清空來源\n\n來源：'+D.src.slice(0,5).join('\n')+'\n目標：'+D.dst+'\n\n目標（含子資料夾）已經有一模一樣的：直接刪掉來源那個，不能復原。\n目標沒有的：搬過去，確認好才刪來源。\n同名但內容不同的：兩個都留。\n\n開始？'))return;b.disabled=true;await post({a:'enqueue'});lastH='';return draw()}
    if(b.id==='xfClr'){await post({a:'ctl',op:'clear_done'});lastH='';return draw()}
    if(b.dataset.op){if(b.dataset.op==='stop'&&!confirm('停止這一筆？（已經傳好的留著，之後按「繼續」會跳過已經有的）'))return;await post({a:'ctl',id:+b.dataset.id,op:b.dataset.op});lastH='';return draw()}};
  tb.addEventListener('toggle',e=>{if(e.target.classList&&e.target.classList.contains('xfAdv'))LS.set('xfAdv',e.target.open)},true);
  tb.onchange=async e=>{const c=e.target;if(c.dataset&&c.dataset.tg!==undefined){const r=await post({a:'toggle',src:c.dataset.src,rel:c.dataset.tg,on:c.checked},1);if(r&&!r.ok)toast(r.message||'');for(const k in TC)delete TC[k];lastH='';draw()}};
  // V0.6.87 傳送清單拖曳排順序：電腦滑鼠直接拖；手機按住卡片 0.45 秒再拖
  const XD={id:0,t:0,el:null};const xdIds=()=>[...tb.querySelectorAll('.xfJ[data-jid]')].map(x=>+x.dataset.jid);
  const xdDrop=async(over)=>{if(!XD.id||!over||+over.dataset.jid===XD.id){XD.id=0;return}const L=xdIds().filter(x=>x!==XD.id),k=L.indexOf(+over.dataset.jid);L.splice(k,0,XD.id);XD.id=0;await post({a:'reorder',ids:L},1);lastH='';draw()};
  tb.ondragstart=e=>{const c=e.target.closest&&e.target.closest('.xfJ[data-jid]');if(!c)return;XD.id=+c.dataset.jid;c.classList.add('xdrag');try{e.dataTransfer.setData('text/plain','x')}catch(_){}};
  tb.ondragover=e=>{if(XD.id&&e.target.closest('.xfJ[data-jid]'))e.preventDefault()};
  tb.ondrop=e=>{e.preventDefault();xdDrop(e.target.closest('.xfJ[data-jid]'))};
  tb.ondragend=()=>{tb.querySelectorAll('.xdrag').forEach(x=>x.classList.remove('xdrag'))};
  tb.addEventListener('touchstart',e=>{const c=e.target.closest('.xfJ[data-jid]');if(!c||e.target.closest('button'))return;clearTimeout(XD.t);XD.t=setTimeout(()=>{XD.id=+c.dataset.jid;XD.el=c;c.classList.add('xdrag');if(navigator.vibrate)navigator.vibrate(20)},450)},{passive:true});
  tb.addEventListener('touchmove',e=>{if(!XD.id){clearTimeout(XD.t);return}e.preventDefault();const t=e.touches[0],o=document.elementFromPoint(t.clientX,t.clientY),c=o&&o.closest('.xfJ[data-jid]');tb.querySelectorAll('.xdover').forEach(x=>x.classList.remove('xdover'));if(c&&c!==XD.el)c.classList.add('xdover')},{passive:false});
  tb.addEventListener('touchend',e=>{clearTimeout(XD.t);if(!XD.id)return;const ov=tb.querySelector('.xdover');tb.querySelectorAll('.xdover,.xdrag').forEach(x=>x.classList.remove('xdover','xdrag'));xdDrop(ov)});
  tb.onkeydown=e=>{if(e.key==='Enter'&&e.target.id==='xfP'){e.preventDefault();$('#xfPa').click()}if(e.key==='Enter'&&e.target.id==='xfDp'){e.preventDefault();$('#xfDpa').click()}};
  tb.innerHTML='<div class="xfEmpty">載入中…</div>';await draw();T=setInterval(draw,1500)}
function tbgPaint(){const s=S.state;const el=$('#tbgS');if(!s||!el)return;const I=s.info||{},J=s.jobs||{};const r=(s.th_active||[]).length+(J.conv||[]).length+(J.cut_active||0),w=(I.th_left||0)+(J.cv_wait||0);
  const B=s.busy||[],C=s.copy||{};const ex=(B.length?`<br><small>正在做：${B.map(esc).join('、')}${labOn('keep_awake')?'・☕ 電腦不會睡著':''}</small>`:'')+((C.q||C.run)&&labOn('copy_to')?`<br><small>📤 複製：${C.run?C.pct+'%・':''}還有 ${C.q} 個${!C.run&&C.last_err?'・⏳ '+esc(C.last_err):''}</small>`:'');   // V0.4.08
  el.innerHTML=(r||w?`🖥 後台：<b>▶ ${r} 個在跑 · ⏳ ${w.toLocaleString()} 個排隊</b> <span>看詳細 ›</span>`:`🖥 後台：現在沒有背景工作 ✔ <span>看詳細 ›</span>`)+ex}
document.addEventListener('click',e=>{if(e.target.closest('a[href^="/fc/"],[data-t="fcx"]'))try{sessionStorage.setItem('vsBack',location.hash||'#fx')}catch(x){}},true);   // V0.5.19 從哪裡進整理，「← SortCut」就回哪裡
document.addEventListener('click',async e=>{if(!e.target.closest('#dtxt'))return;const j=await api(U('/api/new',{a:'day_text'}));try{await navigator.clipboard.writeText(j.text||'');toast('🧾 日報複製好了')}catch(x){prompt('長按複製：',j.text||'')}});   // V0.4.34
async function heatSvg(){let j;try{j=await api(U('/api/new',{a:'heat'}),undefined,{quiet:true})}catch(e){return ''}const R=j.rows||[];if(!R.length)return '';const mx=Math.max(1,...R.map(x=>x.n));const wd0=(new Date(R[0].d+'T00:00').getDay()+6)%7;   // V0.4.09 🗓
  return `<div class="si"><b>🗓 最近 12 週</b><svg viewBox="0 0 ${Math.ceil((R.length+wd0)/7)*14+4} 104" style="width:100%;height:120px">${R.map((x,i)=>{const k=i+wd0,c=Math.floor(k/7),r=k%7,v=x.n/mx;return `<rect x="${c*14+2}" y="${r*14+2}" width="12" height="12" rx="2" fill="${x.n?`hsl(140,${40+50*v}%,${25+35*v}%)`:'rgba(127,127,127,.18)'}"><title>${x.d}：分級 ${x.n}${x.up?'、上傳 '+x.up:''}${x.pub?'、發佈 '+x.pub:''}</title></rect>`+(x.up&&labOn('copy_to')?`<circle cx="${c*14+12}" cy="${r*14+4}" r="1.6" fill="#4dd68a"/>`:'')+(x.pub&&labOn('copy_to')?`<circle cx="${c*14+4}" cy="${r*14+12}" r="1.6" fill="#3fd0c9"/>`:'')}).join('')}</svg><small>越綠＝那天分越多；右上綠點＝有複製上傳、左下藍綠點＝有發佈；按住格子看日期</small></div>`}
async function tReport(){const j=await api(U('/api/new',{a:'report'}));if(!j.ok)return;const HS=await heatSvg();const T=j.today,W=j.week,L=j.days||[];const mx=Math.max(1,...L.map(x=>x.graded));   // V0.2.36
  const row=(n,x)=>`<div class="si"><b>${n}</b><div>分級 <b>${x.graded}</b>（<span style="color:var(--S)">S ${x.S}</span> · <span style="color:var(--A)">A ${x.A}</span> · <span style="color:var(--E)">E ${x.E}</span> · <span style="color:var(--F)">F ${x.F}</span>）</div><small>剪 ${x.cuts} 段 · 轉檔 ${x.cv_n} 部省 ${fmtB(x.cv_save)} · 清掉待刪 ${x.purge_n} 個 ${fmtB(x.purge_b)}</small></div>`;
  const bars=L.map((x,i)=>{let y=120,o='';for(const g of ['F','E','A','S']){const h=x[g]/mx*100;if(h>0){y-=h;o+=`<rect x="${i*22+2}" y="${y}" width="18" height="${h}" fill="var(--${g})"/>`}}return o+`<text x="${i*22+11}" y="134" font-size="8" text-anchor="middle" fill="var(--sub)">${x.d.slice(8)}</text>`+(x.up&&labOn('copy_to')?`<text x="${i*22+11}" y="${y-2}" font-size="7" text-anchor="middle" fill="#4dd68a">↑${x.up}</text>`:'')}).join('');
  $('#tb').innerHTML=`<button class="pill acc" id="dtxt" style="width:100%;margin-bottom:6px">🧾 複製今天的日報（貼到 LINE／群組）</button>`+row('今天',T)+row('這 7 天',W)+HS+`<div class="si"><b>最近 14 天</b><svg viewBox="0 0 ${L.length*22} 138" style="width:100%;height:150px">${bars}</svg><small>還有 ${j.left.toLocaleString()} 部預覽圖好了、還沒分級</small></div>`+(j.hours?(()=>{const H=j.hours,hm=Math.max(1,...H);   // V0.2.50
    return `<div class="si"><b>⏱ 速度</b><div>最近 7 天平均每天 <b>${j.pace}</b> 部・還沒分級 <b>${(j.ungraded||0).toLocaleString()}</b> 部</div><small>${j.eta_days!=null?'照這速度大約 <b>'+j.eta_days+' 天</b>分完':'最近 7 天沒分級，算不出還要幾天'}${j.best_h>=0?'・🕘 最常在 <b>'+j.best_h+' 點</b>審':''}${j.per_file?'・⏱ 每部大概 <b>'+j.per_file+' 秒</b>':''}${j.guess_acc!=null?'・🤖 建議猜中 <b>'+j.guess_acc+'%</b>（'+j.guess_n+' 次）':''}${j.auto_7d?'・⚡ 自動規則 7 天分了 <b>'+j.auto_7d+'</b> 部':''}${labOn('copy_to')?'・📤 7 天上傳 <b>'+(j.up_7d||0)+'</b> 部・S／A 還沒傳 <b>'+(j.up_left||0)+'</b> 部':''}</small>
    <svg viewBox="0 0 240 60" style="width:100%;height:70px">${H.map((n,i)=>{const h=n/hm*44;return `<rect x="${i*10+1}" y="${48-h}" width="8" height="${h}" fill="#4dc9ff"/>`+(i%3===0?`<text x="${i*10}" y="58" font-size="7" fill="var(--sub)">${i}</text>`:'')}).join('')}</svg></div>`})():'')}
async function tCre(){const j=await api(U('/api/new',{a:'creators'}));if(!j.ok)return;const R=j.rows||[];
  let so=LS.get('creSort','bytes');const SO=[['bytes','大小'],['n','部數'],['left','還沒分'],['S','S 多'],['up','上傳多'],['stale','最久沒發']];   // V0.3.76 手機也能排序
  $('#tb').innerHTML=`<input id="crq" placeholder="找作者" style="width:100%;margin-bottom:6px"><div class="chips" id="crs" style="margin-bottom:6px"></div><div id="crl"></div>`;
  const key={bytes:x=>-x.bytes,n:x=>-x.n,left:x=>-(x.n-x.graded),S:x=>-(x.S||0),up:x=>-(x.up||0),stale:x=>x.pub?x.last_pub:(x.up?x.last_up:9e12)};
  const paint=()=>{$('#crs').innerHTML=SO.map(([k,t])=>`<button class="pill${k===so?' acc':''}" data-cs="${k}">${t}</button>`).join('');const q=($('#crq').value||'').toLowerCase();$('#crl').innerHTML=R.filter(x=>x.k.toLowerCase().includes(q)).sort((a,b)=>key[so](a)-key[so](b)).map(x=>`<div class="it" data-k="${esc(x.k)}"><div class="grow"><b>${esc(x.k)}</b><div class="mu">${x.n} 部 · ${fmtB(x.bytes)} · 分級 ${Math.round(x.graded*100/Math.max(1,x.n))}% · S ${x.S} A ${x.A} E ${x.E} F ${x.F}${x.still!=null?` · 😴 平均靜止 ${Math.round(x.still*100)}%`:''}${x.up?` · 📤 上傳過 ${x.up} 部（${Math.floor((Date.now()/1000-x.last_up)/86400)} 天前）`:''}${x.pub?` · ✅ 發佈 ${x.pub} 部（${Math.floor((Date.now()/1000-x.last_pub)/86400)} 天前）`:''}</div></div><span class="mu">›</span></div>`).join('')};
  $('#crs').onclick=e=>{const b=e.target.closest('[data-cs]');if(!b)return;so=b.dataset.cs;LS.set('creSort',so);paint()};
  $('#crq').oninput=paint;paint();$('#crl').onclick=e=>{const it=e.target.closest('[data-k]');if(!it||it.dataset.k==='（其他）')return;S.q=it.dataset.k;saveView();location.hash='fx';toast('👥 只看「'+it.dataset.k+'」（清掉搜尋就回到全部）',4000)}}
async function tCsv(){const q={a:'csv',folder:S.folder||'',flt:S.flt||'all',q:S.q||'',sort:S.sort||'name',sub:S.sub?1:0,dur:S.dur||'',res:S.res||''};   // V0.2.38
  $('#tb').innerHTML=`<div class="si"><div>會匯出：<b>${esc(S.folder||'全部資料夾')}</b>・${esc(fltName(S.flt||'all'))}${S.q?'・搜尋「'+esc(S.q)+'」':''}${S.dur?'・⏱ '+esc((DURS.find(x=>x[0]===S.dur)||['',''])[1]):''}</div></div><div class="si"><button class="pill acc" id="csvgo">📤 下載 CSV</button></div><div class="mu">要換範圍：先回檔案總管選資料夾／篩選，再來這裡。</div>`;
  $('#csvgo').onclick=async()=>{try{const r=await fetch(U('/api/new',q),{headers:{'X-VS-Token':TOK},credentials:'same-origin',cache:'no-store'});const ct=r.headers.get('content-type')||'';if(ct.includes('json')){const j=await r.json();return toast(j.message||'匯不出來')}
    const b=await r.blob();const a=document.createElement('a');a.href=URL.createObjectURL(b);a.download='VideoSift_清單.csv';document.body.appendChild(a);a.click();setTimeout(()=>{URL.revokeObjectURL(a.href);a.remove()},4000);toast('📤 已下載')}catch(e){toast('下載失敗')}}}
async function dlCsv(url,name){try{const r=await fetch(url,{headers:{'X-VS-Token':TOK},credentials:'same-origin',cache:'no-store'});const b=await r.blob();const a=document.createElement('a');a.href=URL.createObjectURL(b);a.download=name;document.body.appendChild(a);a.click();setTimeout(()=>{URL.revokeObjectURL(a.href);a.remove()},4000);toast('🧾 已下載')}catch(e){toast('下載失敗')}}   // V0.3.93
async function tSpace(){const j=await api(U('/api/new',{a:'space'}));if(!j.ok)return;const C={S:'#ffc94d',A:'#45d483',E:'#4dc9ff',F:'#ff4d6d','':'#9aa0a6',other:'#5c6168'};   // V0.2.43
  $('#tb').innerHTML=`<div class="mu" style="margin-bottom:6px">${Object.entries({S:'S',A:'A',E:'E',F:'F 待刪','':'未分級',other:'其他檔案'}).map(([k,n])=>`<span style="color:${C[k]}">■</span> ${n}`).join('　')}　□ 剩下</div>`+(j.rows||[]).map(o=>{const tot=o.total||o.lib||1;
    return `<div class="si"><b>${o.d}:</b> ${esc(o.label||'')}<br><small>影片 ${o.n.toLocaleString()} 部・${fmtB(o.lib)}${o.total?`・總共 ${fmtB(o.total)}・剩 <b>${fmtB(o.free)}</b>`:'・（沒接上）'}${o.F?`<br><span style="color:${C.F}">F 待刪 ${o.nF.toLocaleString()} 部＝清掉空出 ${fmtB(o.F)}</span>`:''}${(o.per_day||0)>1e8?`<br>📉 最近每天少 ${fmtB(o.per_day)}${o.days_full?`，大約 <b style="color:#ff8a65">${o.days_full} 天</b>會滿`:''}`:''}</small>
    <div style="display:flex;height:14px;border-radius:7px;overflow:hidden;background:rgba(127,127,127,.25);margin-top:6px">${['S','A','E','F','','other'].map(k=>o[k]>0?`<i style="width:${(o[k]/tot*100).toFixed(2)}%;background:${C[k]}"></i>`:'').join('')}</div></div>`}).join('')||'<div class="empty">影片庫還沒有影片</div>'}
function weekHTML(j){const tr=j.trend||0;return `<div class="si"><b>📆 這 7 天回顧</b><div>分級 <b>${j.graded.toLocaleString()}</b> 部（S ${j.S}・A ${j.A}）　${tr>0?'⬆ +':tr<0?'⬇ ':'➡ '}${tr}%（前 7 天 ${j.graded_prev.toLocaleString()}）</div><small>有審的天數 <b>${j.active}</b>／7${j.best_day?'・最拚 <b>'+j.best_day.slice(5)+'</b>':''}${labOn('copy_to')?'・📤 上傳 <b>'+j.up+'</b> 部（前 7 天 '+j.up_prev+'）・✅ 發佈 <b>'+(j.pub||0)+'</b> 部':''}・✂ ${j.cuts} 段・💾 ${fmtB(j.saved)}${j.sprint_n?'・⏱ 衝刺 '+j.sprint_n+' 次最快每分 '+j.sprint_best:''}${j.xfer_b?'・🚛 搬了 '+fmtB(j.xfer_b)+'（'+(j.xfer_n||0).toLocaleString()+' 個檔）':''}・還沒分 ${(+j.left||0).toLocaleString()} 部</small></div>`}   // V0.3.80 📆
async function tWeek(){const j=await api(U('/api/new',{a:'week'}));if(!j.ok)return;LS.set('weekSeen',j.wk);const HS=await heatSvg();$('#tb').innerHTML=weekHTML(j)+HS}   // V0.4.35 加 🗓 熱圖
function cardLive(){try{const st=S.state||{};const put=(k,t)=>{const c=$(`.wsCard[data-tl="${k}"]:not([data-off])`);if(!c)return;let e=$('.live',c);if(!t){if(e)e.remove();return}if(!e){e=document.createElement('em');e.className='live';e.style.cssText='display:block;font-style:normal;font-size:11px;color:#ffc94d;margin-top:2px';c.appendChild(e)}e.textContent=t};   // V0.4.54 工具卡片顯示即時狀態
  put('upb',[st.unpub?'⬜ 沒發佈 '+st.unpub:'',st.up_goal?('今天 '+st.up_goal.n+'／'+st.up_goal.goal):'',st.copy&&st.copy.q?'排隊 '+st.copy.q:''].filter(Boolean).join('・'));
  {const x=st.xfer;put('adv',x&&x.run?`🚛 在傳 ${x.run} 筆`:'');}
  {const x=st.xfer;put('xfer',x&&x.run?`🚛 在傳 ${x.run} 筆・${fmtB(x.left)}${x.rate?'・'+x.rate+' MB/s':''}${x.eta?'・還要 '+(x.eta<3600?Math.round(x.eta/60)+' 分':(x.eta/3600).toFixed(1)+' 小時'):''}`:'')}   // V0.6.97
  put('spr',st.sprint&&st.sprint.on?'衝刺中・已分 '+st.sprint.n+' 部':'');put('report',st.goal?('今天 '+st.goal.n+'／'+st.goal.goal):'')}catch(e){}}
async function wnBanner(){if(!labOn('whats_new'))return;const sn=LS.get('verSeen','');let j;try{j=await api(U('/api/new',{a:'whatsnew',since:sn}),undefined,{quiet:true})}catch(e){return}if(!j.ok)return;   // V0.3.97 🆕
  if(!sn||sn===j.cur||!(j.rows||[]).length){LS.set('verSeen',j.cur);return}if(!$('#tbgS')||$('#wnb'))return;
  $('#tbgS').insertAdjacentHTML('afterend',`<div class="si" id="wnb" style="border:1px solid var(--vline);border-radius:10px"><b>🆕 從 V${esc(sn)} 更新到 V${esc(j.cur)}</b>：中間 ${j.rows.length} 版的改變<details style="margin-top:4px"><summary>看全部</summary>${j.rows.map(x=>`<div style="margin-top:6px"><b>V${esc(x.version)}</b><ul style="margin:2px 0 0 18px;padding:0">${(x.items||[]).map(i=>`<li><small>${esc(i)}</small></li>`).join('')}</ul></div>`).join('')}</details><div class="row" style="margin-top:6px"><button class="pill acc" id="wnx">好，知道了</button></div></div>`);
  $('#wnx').onclick=e=>{e.stopPropagation();LS.set('verSeen',j.cur);$('#wnb').remove()}}
async function weekBanner(){if(!labOn('weekly'))return;let j;try{j=await api(U('/api/new',{a:'week'}),undefined,{quiet:true})}catch(e){return}if(!j.ok||LS.get('weekSeen','')===j.wk||!$('#tbgS')||$('#wkb'))return;
  $('#tbgS').insertAdjacentHTML('afterend',`<div id="wkb" style="position:relative">${weekHTML(j)}<button class="pill" id="wkx" style="position:absolute;top:6px;right:6px">✕</button></div>`);$('#wkx').onclick=e=>{e.stopPropagation();LS.set('weekSeen',j.wk);$('#wkb').remove()}}
async function tUnplug(){const tb=$('#tb');const draw=async()=>{let j;try{j=await api(U('/api/new',{a:'drive_busy'}),undefined,{quiet:true})}catch(e){return}if($('#tb')!==tb)return;   // V0.4.49 🔌
  tb.innerHTML=(j.rows||[]).map(x=>`<div class="si"><b>💽 ${esc(x.d)}:</b>　${x.busy.length?'<span style="color:#ffc94d">⚠ 正在用：'+x.busy.map(esc).join('、')+'</span>':'<span style="color:#45d483">✅ 可以拔</span>'}</div>`).join('')+'<div class="mu">每 2 秒更新；拔之前最好還是在電腦上「安全地移除硬體」。</div>'};
  await draw();const iv=setInterval(()=>{if($('#tb')!==tb){clearInterval(iv);return}draw()},2000)}
async function tBmAll(){const j=await api(U('/api/new',{a:'bm_all'}));if(!j.ok)return;const R=j.rows||[];   // V0.4.16 🔖
  $('#tb').innerHTML=`<input id="bmq" placeholder="找檔名或書籤說明" style="width:100%;margin-bottom:8px"><div id="bml"></div>`;
  const paint=()=>{const q=($('#bmq').value||'').toLowerCase();$('#bml').innerHTML=R.map((x,i)=>[x,i]).filter(([x])=>!q||(x.name+x.note).toLowerCase().includes(q)).slice(0,500).map(([x,i])=>`<div class="si" data-bi="${i}" style="cursor:pointer"><b>${x.grade?`<span style="color:var(--${x.grade})">${x.grade}</span> `:''}${fmtT(x.t)}</b>　${esc(x.note||'（沒寫說明）')}<br><small style="word-break:break-all">${esc(x.name)}</small> <button class="pill" data-bc="${i}" style="float:right">✂ 剪前後 15 秒</button></div>`).join('')||'<div class="mu">還沒有書籤（播放時按 🔖 加）</div>'};
  $('#bmq').oninput=paint;paint();$('#bml').onclick=async e=>{const bc=e.target.closest('[data-bc]');if(bc){e.stopPropagation();const x=R[+bc.dataset.bc];const r=await api('/api/new',{a:'bm_clip',id:x.id,t:x.t,before:5,after:10});toast(r.message||(r.ok?'✂ 排進初剪了':'沒排進去'));return}const it=e.target.closest('[data-bi]');if(!it)return;const x=R[+it.dataset.bi];try{play({id:x.id,name:x.name},Math.max(0,x.t-1))}catch(err){openFile(x.id)}}}
async function tSpr(){const j=await api(U('/api/new',{a:'sprint_hist'}));if(!j.ok)return;const V=j.cur,H=j.rows||[];   // V0.3.72 ⏱ 分級衝刺
  const best=Math.max(0,...H.map(h=>h.rate||0));
  $('#tb').innerHTML=`<div class="si" style="line-height:1.7">${V&&V.on?`衝刺中：還剩 <span style="font-weight:800">${Math.floor(V.left/60)}:${String(V.left%60).padStart(2,'0')}</span>，已經分了 <span style="font-weight:800">${V.n}</span> 部（每分鐘 ${V.rate}）<div class="row" style="margin-top:6px"><button class="pill er" id="spStop">🏁 現在結束</button></div>`:`選一個時間開始，倒數時專心分級：<div class="row" style="margin-top:6px">${[10,15,25,45].map(m=>`<button class="pill acc" data-spm="${m}">${m} 分鐘</button>`).join('')}</div>`}</div>`+
    `<div class="si"><b>歷史</b>（最好：每分鐘 ${best} 部）${H.map(h=>`<div><small>${new Date(h.t*1000).toLocaleString().slice(0,-3)}　${h.min} 分鐘　<b>${h.n}</b> 部　每分 ${h.rate}</small></div>`).join('')||'<div><small>還沒有</small></div>'}</div>`;
  $$('#tb [data-spm]').forEach(b=>b.onclick=async()=>{const r=await api('/api/new',{a:'sprint',min:+b.dataset.spm});toast(r.message||'');try{await poll()}catch(e){}location.hash='fx'});
  const st=$('#spStop');if(st)st.onclick=async()=>{const r=await api('/api/new',{a:'sprint',on:0});const R=r.result;toast(R?`🏁 分了 ${R.n} 部（每分鐘 ${R.rate}）`:'');try{await poll()}catch(e){}tSpr()}}
async function tUpB(){const tb=$('#tb');   // V0.3.69 📋 上傳看板
  const draw=async()=>{const j=await api(U('/api/new',{a:'up_board'}),undefined,{quiet:true}).catch(()=>({}));if($('#tb')!==tb||!j.ok)return;const G=j.goal;
    const HN={'📥 還沒傳':'按一下＝排進複製；👁＝先打開看','✅ 今天傳好的':'按一下＝打開；⬜／✅＝發佈了沒','✅ 最近 7 天傳好的':'按一下＝打開；⬜／✅＝發佈了沒'};const col=(t,L,f,h=HN[t])=>`<div class="si"><b>${t} <span class="mu" style="font-weight:400">${L.length}</span></b>${h?`<small style="margin:-6px 0 6px">${h}</small>`:''}${L.length?L.map(f).join(''):'<div><small>（沒有）</small></div>'}</div>`;
    tb.innerHTML=`<div class="si"><div style="line-height:1.6">${j.unpub?'⬜ 複製了還沒發佈 <b>'+j.unpub+'</b> 部・':''}還沒傳 <b>${(j.todo_n||0).toLocaleString()}</b> 部・排隊 <b>${j.queue.length}</b>${j.cur?'・正在複製 '+esc(j.cur)+' '+j.pct+'%':''}${j.wait?'・⏳ '+esc(j.wait):''}${j.free!=null?'・💽 上傳那顆剩 '+fmtB(j.free):''}${j.eta&&j.eta.days!=null?'・⌛ 照'+(j.eta.by==='goal'?'每天目標':'最近 7 天的速度')+' '+j.eta.per+' 部／天，大約 <b>'+j.eta.days+'</b> 天傳完':''}${G?'・今天 <b>'+G.n+'</b>／'+G.goal+(G.done?' 🎉':''):'・今天傳了 <b>'+j.done.length+'</b> 部'}</div><div class="row" style="margin-top:8px"><button class="pill acc" id="ubAll">📤 全部排進複製</button><button class="pill${j.order==='mix'?' acc':''}" id="ubMix">🔀 作者輪流排${j.order==='mix'?' ✔':''}</button><button class="pill" id="ubMore">⋯ 更多</button><span style="display:none"><button id="ubCsv"></button><button id="ubUndo"></button><button id="ubPn"></button>${labOn('caption')?'<button id="ubCap"></button>':''}</span></div></div>`+
      col('📥 還沒傳',j.todo,x=>`<div class="row" data-ub="${x.id}" style="cursor:pointer;padding:3px 0"><button class="pill" data-ubv="${x.id}" style="padding:0 6px" title="先打開看看">👁</button> <b style="color:var(--${x.grade})">${x.grade}</b>　<small style="word-break:break-all">${esc(x.name)}${x.dup?' <span style="color:#ffc94d">♻ 已經傳過同一支（'+esc(x.dup)+'）</span>':''}</small></div>`)+
      col('⏳ 排隊中',j.queue,x=>`<div><small>${x.cut?'✂':'🎬'} ${esc(x.name)}</small></div>`)+
      `<div class="row" style="margin:4px 0"><button class="pill${j.done_days===7?'':' acc'}" data-dd="1">今天</button><button class="pill${j.done_days===7?' acc':''}" data-dd="7">最近 7 天</button></div>`+col(j.done_days===7?'✅ 最近 7 天傳好的':'✅ 今天傳好的',j.done,x=>`<div data-ubo="${x.id}" style="cursor:pointer"><button class="pill" data-pub="${x.id}" data-on="${x.pub_t>0?0:1}" style="padding:0 6px">${x.pub_t>0?'✅':'⬜'}</button>${labOn('caption')?` <button class="pill" data-ucap="${x.id}" style="padding:0 6px" title="複製這部的文案">📋</button>`:''} <small>${j.done_days===7?(new Date(x.up_t*1000).getMonth()+1)+'/'+new Date(x.up_t*1000).getDate()+' ':''}${new Date(x.up_t*1000).toTimeString().slice(0,5)}　${x.grade||''}　${esc(x.name)}</small></div>`);
    {const c=$('#ubCap');if(c)c.onclick=async()=>{const r=await api(U('/api/new',{a:'caption_today'}));if(!r.n)return toast('今天還沒有傳好的');try{await navigator.clipboard.writeText(r.text);toast('📋 複製了 '+r.n+' 部的文案')}catch(e){prompt('長按複製：',r.text)}}}
    $('#ubMore').onclick=()=>menu('📋 上傳看板',[...(labOn('caption')?[['📋 今天傳好的文案全部複製',()=>$('#ubCap').click()]]:[]),['📥 貼一串檔名標成已發佈',()=>$('#ubPn').click()],['🧾 上傳紀錄匯出 CSV（30 天）',()=>$('#ubCsv').click()],['⏪ 復原上一個複製',()=>$('#ubUndo').click()],['🧺 清理上傳資料夾的舊檔',()=>{location.hash='tool/upold'}]]);   // V0.4.28 少用的收進「更多」
    $('#ubPn').onclick=async()=>{const t=prompt('一行一個檔名（可以一次貼很多；日期／分級前綴會自動去掉）：','');if(!t||!t.trim())return;const r=await api('/api/new',{a:'pub_names',text:t});toast(r.message||'',6000);draw()};
    $$('#tb [data-dd]').forEach(b=>b.onclick=async()=>{await api('/api/new',{a:'up_done_days',days:+b.dataset.dd});draw()});
    $('#ubMix').onclick=async()=>{await api('/api/new',{a:'up_order',mix:j.order==='mix'?0:1});draw()};
    $('#ubUndo').onclick=async()=>{if(!confirm('把最近一個複製到上傳的那份丟到資源回收筒、取消已上傳？（原檔不動）'))return;const r=await api('/api/new',{a:'up_undo',n:1});toast(r.message||'');draw()};
    $('#ubCsv').onclick=()=>dlCsv(U('/api/new',{a:'up_csv',days:30}),'VideoSift_上傳紀錄.csv');
    $('#ubAll').onclick=async()=>{const ids=j.todo.map(x=>x.id);if(!ids.length)return;if(!confirm(`排 ${ids.length} 部進複製？`))return;await copyTo(ids);draw()};
    $$('#tb [data-ub]').forEach(r=>r.onclick=async e=>{const v=e.target.closest('[data-ubv]');if(v){e.stopPropagation();openFile(+v.dataset.ubv);return}await copyTo([+r.dataset.ub]);draw()});$$('#tb [data-ubo]').forEach(r=>r.onclick=async e=>{const uc=e.target.closest('[data-ucap]');if(uc){e.stopPropagation();const j2=await api(U('/api/new',{a:'caption',id:+uc.dataset.ucap}));try{await navigator.clipboard.writeText(j2.text||'');toast('📋 文案複製好了，貼完記得按 ⬜ 標已發佈')}catch(x){prompt('長按複製：',j2.text||'')}return}const pb=e.target.closest('[data-pub]');if(pb){e.stopPropagation();api('/api/new',{a:'pub_mark',ids:[+pb.dataset.pub],on:+pb.dataset.on}).then(r=>{toast(r.message||'');draw()});return}openFile(+r.dataset.ubo)})};
  await draw();const iv=setInterval(()=>{if($('#tb')!==tb){clearInterval(iv);return}draw()},4000)}
async function tUpOld(){const tb=$('#tb');let days=+(LS.get('upOldDays','14'))||14;   // V0.3.66 🧺 上傳資料夾舊檔
  const draw=async()=>{tb.innerHTML='<div class="si">讀取中…</div>';const j=await api(U('/api/new',{a:'up_old',days}));if($('#tb')!==tb)return;const R=j.rows||[];
    tb.innerHTML=`<div class="si"><div style="line-height:1.7">${j.ok===false?esc(j.message||''):`📁 ${esc(j.dir||'')}<br>放超過 <select id="uod">${[0,3,7,14,30,60,90].map(n=>`<option value="${n}"${n===days?' selected':''}>${n} 天</option>`).join('')}</select>：<b>${R.length}</b> 個・${fmtB(j.bytes||0)}`}</div><div class="row" style="margin-top:8px"><button class="pill" id="uoall">全選</button><button class="pill er" id="uodel">🗑 丟到資源回收筒</button></div><small>只動上傳資料夾裡的複本，原本的影片不會動；救得回來</small></div>`+
      R.map((x,i)=>`<label class="si" style="display:flex;gap:8px;align-items:center"><input type="checkbox" data-i="${i}"${x.pub===false?'':' checked'}><small style="word-break:break-all">${x.pub===true?'✅ 已發佈・':x.pub===false?'⬜ 還沒發佈・':''}${x.age} 天・${fmtB(x.size)}・${esc(x.rel)}</small></label>`).join('');
    const sel=$('#uod');if(sel)sel.onchange=()=>{days=+sel.value;LS.set('upOldDays',String(days));draw()};
    $('#uoall').onclick=()=>$$('#tb [data-i]').forEach(c=>c.checked=true);
    $('#uodel').onclick=async()=>{const L=$$('#tb [data-i]').filter(c=>c.checked).map(c=>R[+c.dataset.i].rel);if(!L.length)return;if(!confirm(`把 ${L.length} 個檔丟到資源回收筒？`))return;const r=await api('/api/new',{a:'up_old_rm',rels:L,days});toast(r.message||'');draw()}};
  draw()}
async function tEmpty(){const tb=$('#tb');let j=await api(U('/api/new',{a:'empty'}));if(!j.ok)return;   // V0.2.45
  if(!j.done&&!j.run){const r=await api('/api/new',{a:'empty_scan'});if(!r.ok)return toast(r.message||'');j.run=true}
  while(j.run&&$('#tb')===tb){tb.innerHTML=`<div class="si">🔎 找中…已看過 ${(j.n||0).toLocaleString()} 個資料夾</div>`;await new Promise(z=>setTimeout(z,1200));j=await api(U('/api/new',{a:'empty'}),undefined,{quiet:true})}
  if($('#tb')!==tb)return;const R=j.rows||[];
  tb.innerHTML=`<div class="si">找到 <b>${R.length.toLocaleString()}</b> 個空資料夾（只刪真的空的，有檔案的自動保留）<div class="row" style="margin-top:6px"><button class="pill" id="eall">全選</button><button class="pill" id="ere">🔎 重新找</button><button class="pill er" id="edel">🗑 刪掉勾選的</button></div></div>`+
    R.map((p,i)=>`<label class="si" style="display:flex;gap:8px;align-items:center"><input type="checkbox" data-i="${i}"><small style="word-break:break-all">${esc(p)}</small></label>`).join('');
  $('#eall').onclick=()=>$$('#tb [data-i]').forEach(c=>c.checked=true);$('#ere').onclick=async()=>{await api('/api/new',{a:'empty_scan'});tEmpty()};
  $('#edel').onclick=async()=>{const L=$$('#tb [data-i]').filter(c=>c.checked).map(c=>R[+c.dataset.i]);if(!L.length)return;if(!confirm(`刪掉 ${L.length} 個空資料夾？`))return;const r=await api('/api/new',{a:'empty_rm',dirs:L});toast(r.message||'');tEmpty()}}
async function tMon(){const j=await api(U('/api/new',{a:'months'}));if(!j.ok)return;const R=j.rows||[];const mx=Math.max(1,...R.map(x=>x.n));   // V0.2.47
  $('#tb').innerHTML=`<div class="mu" style="margin-bottom:6px">時間＝檔案修改時間（通常就是錄影那天）・點一下只看那個月</div>`+R.map(x=>{const pc=Math.round(x.graded*100/Math.max(1,x.n));
    return `<div class="si" data-ym="${x.ym}" style="cursor:pointer"><b>📅 ${x.ym}</b>　${x.n.toLocaleString()} 部・${fmtB(x.bytes)}・分級 ${pc}%<br><small>S ${x.S}・A ${x.A}・E ${x.E}・F ${x.F}・還沒分 ${x.n-x.graded}</small>
      <div style="height:6px;border-radius:3px;background:rgba(127,127,127,.25);margin-top:4px;overflow:hidden"><i style="display:block;height:100%;width:${(x.n/mx*100).toFixed(1)}%;background:linear-gradient(90deg,#45d483 ${pc}%,#4dc9ff ${pc}%)"></i></div></div>`}).join('')||'<div class="empty">沒有資料</div>';
  $('#tb').onclick=e=>{const b=e.target.closest('[data-ym]');if(!b)return;S.flt='month:'+b.dataset.ym;S.folder='';saveView();location.hash='fx';toast('📅 只看 '+b.dataset.ym+'（篩選選「全部」就回去）',4000)}}
async function copyTo(ids,cuts){const r=await api('/api/new',{a:cuts?'copy_cuts':'copy_to',ids});toast(r.message||(r.ok?'📤 排好了':'沒排進去'),5000)}   // V0.2.49
async function tPcs(){const j=await api(U('/api/new',{a:'pcs'}));if(!j.ok)return;   // V0.2.51
  $('#tb').innerHTML=`<div class="si">這台：<b style="color:${esc(j.color||'')}">● ${esc(j.me||'')}</b><br><small>紀錄寫在每顆硬碟自己身上，接到哪台就在哪台用</small></div>`+(j.rows||[]).map(o=>{const who=o.has?(o.mine?'這台':'另一台：'+esc(o.pc_name)):(o.in_lib?'（影片庫裡，還沒寫過）':'（沒有紀錄）');
    return `<div class="si"><b>${o.d}:</b> ${esc(o.label||'')}<br><small style="${o.has&&!o.mine?'color:#ffb74d':''}">紀錄最後是 ${who}${o.t?'・'+new Date(o.t*1000).toLocaleString():''}</small>${o.has?`<br><small>影片 ${o.n.toLocaleString()}・分級 ${o.graded.toLocaleString()}・預覽圖 ${o.th.toLocaleString()}${o.app?'・V'+esc(o.app):''}</small>`:''}</div>`}).join('')||'<div class="empty">讀不到硬碟清單</div>'}
async function tRule(){const tb=$('#tb');   // V0.2.60 ⚡ 規則分級
  tb.innerHTML=`<div class="mu" style="margin-bottom:6px">只動「還沒分級」的；條件都要符合（0／空白＝不管）。可以復原。</div>
   <div class="si">時長短於 <input type="number" id="r_dlt" value="0" min="0" style="width:80px"> 秒</div><div class="si">時長長於 <input type="number" id="r_dgt" value="0" min="0" style="width:80px"> 分鐘</div>
   <div class="si">畫質 <select id="r_h"><option value="0">不管</option><option value="360">低於 360p</option><option value="480">低於 480p</option><option value="720">低於 720p</option><option value="1080">低於 1080p</option></select></div>
   <div class="si">檔案小於 <input type="number" id="r_sz" value="0" min="0" style="width:90px"> MB</div><div class="si">😴 靜止超過 <input type="number" id="r_st" value="0" min="0" max="100" style="width:70px"> %</div><div class="si">檔名包含 <input id="r_nm" style="width:60%"></div>
   <label class="si"><input type="checkbox" id="r_fo"${S.folder?'':' disabled'}> 只在目前資料夾（${esc(S.folder||'全部')}）</label>
   <div class="si">標成 <select id="r_g"><option value="F">F 刪除（之後在待刪確認）</option><option value="E">E 觀察</option><option value="A">A 保存</option><option value="S">S 無條件保存</option></select></div>
   <div class="si" id="r_pv">…</div><div class="row"><button class="pill" id="r_undo">↩ 復原上一次</button><span class="grow"></span><button class="pill" id="r_auto">💾 存成自動規則</button><button class="pill acc" id="r_go">⚡ 套用</button></div><div class="mu" style="margin-top:8px">⚡ 自動規則（每分鐘自動套用到還沒分級的）</div><div id="r_al"></div><button class="pill" id="r_aundo" style="margin-top:6px">↩ 復原最近 24 小時自動規則分的</button>`;
  const R=()=>({dur_lt:+$('#r_dlt').value||0,dur_gt:(+$('#r_dgt').value||0)*60,h_lt:+$('#r_h').value||0,size_lt:+$('#r_sz').value||0,still_gt:+$('#r_st').value||0,name:$('#r_nm').value.trim(),folder:$('#r_fo').checked?S.folder:'',grade:$('#r_g').value});
  let seq=0;const pv=async()=>{const k=++seq;const j=await api('/api/new',{a:'rule_prev',rule:R()});if(k!==seq||!$('#r_pv'))return;if(!j.ok||j.message){$('#r_pv').textContent=j.message||'';return}
    $('#r_pv').innerHTML=`符合 <b>${j.n.toLocaleString()}</b> 部（${fmtB(j.bytes)}）`+(j.sample||[]).map(x=>`<br><small data-oid="${x.id}" style="cursor:pointer;text-decoration:underline dotted">・${esc(x.name)}　${fmtT(x.dur||0)}　${x.h||'?'}p　${fmtB(x.size||0)}</small>`).join('')+(j.n>(j.sample||[]).length?'<br><small>…</small>':'')};
  tb.oninput=()=>pv();tb.onchange=()=>pv();pv();$('#r_pv').onclick=e=>{const o=e.target.closest('[data-oid]');if(o)openFile(+o.dataset.oid)};   // V0.3.28 例子點了打開看
  $('#r_go').onclick=async()=>{const r=R();const p=await api('/api/new',{a:'rule_prev',rule:r});if(!p.n)return toast(p.message||'沒有符合的');if(!confirm(`把 ${p.n} 部還沒分級的標成 ${r.grade}？（可以復原）`))return;const j=await api('/api/new',{a:'rule_apply',rule:r});toast(j.message||'');pv()};
  $('#r_undo').onclick=async()=>{if(!confirm('把上一次規則標的改回未分級？'))return;const j=await api('/api/new',{a:'rule_undo'});toast(j.message||'');pv()};
  const al=A=>{$('#r_al').innerHTML=(A||[]).map((x,i)=>`<div class="si row"><small class="grow">${[x.dur_lt?'短於 '+x.dur_lt+' 秒':'',x.dur_gt?'長於 '+(x.dur_gt/60)+' 分':'',x.h_lt?'低於 '+x.h_lt+'p':'',x.size_lt?'小於 '+x.size_lt+' MB':'',x.still_gt?'靜止超過 '+x.still_gt+'%':'',x.name?'檔名有「'+esc(x.name)+'」':''].filter(Boolean).join('、')} → <b>${x.grade}</b></small><button class="pill er" data-ad="${i}">🗑</button></div>`).join('')||'<div class="mu">（還沒有）</div>'};   // V0.3.21
  api(U('/api/new',{a:'rules_auto'}),undefined,{quiet:true}).then(j=>al(j.auto)).catch(()=>{});
  $('#r_aundo').onclick=async()=>{if(!confirm('把最近 24 小時自動規則分的改回未分級？（之後你自己改過的不動）'))return;const j=await api('/api/new',{a:'rule_auto_undo'});toast(j.message||'');pv()};   // V0.3.27
  $('#r_auto').onclick=async()=>{const j=await api('/api/new',{a:'rule_auto_add',rule:R()});toast(j.message||'');if(j.ok)al(j.auto)};
  $('#r_al').onclick=async e=>{const b=e.target.closest('[data-ad]');if(!b||!confirm('刪掉這條自動規則？'))return;const j=await api('/api/new',{a:'rule_auto_del',i:+b.dataset.ad});al(j.auto)}}
async function tChk(){const j=await api(U('/api/new',{a:'check'}));if(!j.ok)return;   // V0.2.73
  $('#tb').innerHTML=(j.rows||[]).map(r=>`<div class="si" style="${r.ok?'':'color:var(--orange,#ffb74d)'}">${r.ok?'✔':'⚠'} ${esc(r.t)}</div>`).join('')||'<div class="empty">沒有東西可以檢查</div>'}
async function tFprog(){const j=await api(U('/api/new',{a:'fprog'}));if(!j.ok)return;const R=j.rows||[];   // V0.2.84
  const nm=p=>p.split(/[\\/]/).filter(Boolean).slice(-2).join('\\')||p;
  $('#tb').innerHTML=`<input id="fpq" placeholder="找資料夾" style="width:100%;margin-bottom:8px"><div id="fpl"></div>`;
  const paint=()=>{const q=($('#fpq').value||'').toLowerCase();$('#fpl').innerHTML=R.filter(x=>x.folder.toLowerCase().includes(q)).slice(0,300).map(x=>`<div class="si" data-fd="${esc(x.folder)}" style="cursor:pointer"><b>📂 ${esc(nm(x.folder))}</b><br><small>${x.n.toLocaleString()} 部・${fmtB(x.bytes)}・<b>可以審 ${x.ready.toLocaleString()}</b>・還沒分 ${x.left.toLocaleString()}${x.f_bytes?'・F '+fmtB(x.f_bytes):''}${x.sa&&labOn('copy_to')?'・📤 S／A 傳了 '+x.sa_up+'／'+x.sa:''}</small>
    <div style="height:6px;border-radius:3px;background:rgba(127,127,127,.25);margin-top:4px;overflow:hidden"><i style="display:block;height:100%;width:${x.pct}%;background:${x.pct>=100?'#45d483':'#4dc9ff'}"></i></div></div>`).join('')||'<div class="empty">沒有</div>'};
  $('#fpq').oninput=paint;paint();$('#fpl').onclick=e=>{const b=e.target.closest('[data-fd]');if(!b)return;S.folder=b.dataset.fd;S.flt='ready';saveView();location.hash='fx'}}
async function tFind(){const tb=$('#tb');   // V0.3.07 ⌘ 快速找（電腦 Ctrl+K 的手機版）
  const P=[...TOOLS.flatMap(([g,L])=>L.map(x=>({k:x[0],t:x[1]+' '+x[2],s:x[3]}))),{k:'#fx',t:'▦ 檔案總管',s:''},{k:'/fc/',t:'🗂 整理（FileCompare）',s:''},{k:'#set',t:'⚙ 設定',s:''}];
  tb.innerHTML=`<input id="fq" placeholder="打字找：影片、資料夾、功能" style="width:100%;margin-bottom:8px" enterkeyhint="search"><div id="fl"></div>`;const q=$('#fq');setTimeout(()=>q.focus(),200);let seq=0;
  const paint=async()=>{const v=q.value.trim(),k=++seq;if(!v){$('#fl').innerHTML='';return}const lv=v.toLowerCase();
    const pg=P.filter(x=>(x.t+' '+x.s).toLowerCase().includes(lv)).slice(0,6);let j={};try{j=await api(U('/api/new',{a:'find',q:v}),undefined,{quiet:true})}catch(e){}if(k!==seq)return;
    const nm=p=>p.split(/[\\/]/).filter(Boolean).slice(-2).join('\\')||p;
    $('#fl').innerHTML=pg.map(x=>`<div class="si" data-pg="${esc(x.k)}">🧭 <b>${esc(x.t)}</b>${x.s?'<br><small class="mu">'+esc(x.s)+'</small>':''}</div>`).join('')+
      (j.folders||[]).map(f=>`<div class="si" data-fd="${esc(f.folder)}">📁 <b>${esc(nm(f.folder))}</b> <small class="mu">${f.n} 部</small></div>`).join('')+
      (j.files||[]).map(f=>`<div class="si" data-id="${f.id}">🎬 ${esc(f.name)} <small class="mu">${f.grade||'—'}・${fmtB(f.size)}・${fmtT(f.dur||0)}</small></div>`).join('')||'<div class="empty">找不到</div>'};
  let t_;q.oninput=()=>{clearTimeout(t_);t_=setTimeout(paint,250)};
  $('#fl').onclick=e=>{const a=e.target.closest('[data-pg]'),b=e.target.closest('[data-fd]'),c=e.target.closest('[data-id]');
    if(a){const k=a.dataset.pg;if(k.startsWith('/')){location.href=k;return}location.hash=k.startsWith('#')?k.slice(1):'tool/'+k}else if(b){S.folder=b.dataset.fd;S.flt='all';saveView();location.hash='fx'}else if(c)openFile(+c.dataset.id)}}
async function tFlow(){const j=await api(U('/api/new',{a:'flow'}));if(!j.ok)return;   // V0.3.18
  $('#tb').innerHTML=(j.rows||[]).map(([a,b])=>`<div class="si"><b>${esc(a)}</b><br><small>${esc(b)}</small></div>`).join('')+`<div class="mu">設定 → 實驗功能 最上面可以一次打開一組。</div>`}
async function tSched(){const j=await api(U('/api/new',{a:'sched'}));if(!j.ok)return;const H=[...Array(24).keys()];
  $('#tb').innerHTML=(j.on?'':`<div class="si" style="color:var(--orange)">⚠ 實驗工作區的「🕑 背景工作時段」還沒打開（設定 → 實驗功能），下面的設定先存著、打開才生效</div>`)+j.rows.map(r=>`<div class="si" data-kind="${r.kind}"><label><input type="checkbox" data-f="on" ${r.on?'checked':''}> <b>${esc(r.name)}</b></label><div class="row" style="margin-top:6px">只在 <select data-f="from">${H.map(h=>`<option ${h==r.from?'selected':''}>${h}</option>`).join('')}</select> 點到 <select data-f="to">${H.map(h=>`<option ${h==r.to?'selected':''}>${h}</option>`).join('')}</select> 點之間做</div></div>`).join('');
  $('#tb').onchange=async e=>{const b=e.target.closest('[data-kind]');if(!b)return;const g=f=>$(`[data-f="${f}"]`,b);const r=await api('/api/new',{a:'sched',kind:b.dataset.kind,on:g('on').checked,from:+g('from').value,to:+g('to').value});toast(r.ok?'✔ 已儲存':(r.message||'沒存到'))}}
function toolUse(k){try{const U_=LS.get('toolUse',{})||{};const now=Date.now();const o=U_[k]||{n:0,t:0};o.n=o.n*Math.pow(.5,(now-o.t)/(14*864e5))+1;o.t=now;U_[k]=o;LS.set('toolUse',U_)}catch(e){}}   // V0.6.39 ⭐ 常用（兩週減半）
function topTools(n){const U_=LS.get('toolUse',{})||{},now=Date.now(),M={};TOOLS.forEach(g=>g[1].forEach(x=>M[x[0]]=x));
  return Object.entries(U_).filter(([k])=>M[k]).map(([k,o])=>[k,o.n*Math.pow(.5,(now-o.t)/(14*864e5))]).filter(x=>x[1]>.6).sort((a,b)=>b[1]-a[1]).slice(0,n).map(([k])=>M[k])}
function viewTool(k){if(k==='ai'){location.replace('#tool/b2');return}   /* V0.8.98 AI 大腦 1.0 拿掉了：舊的連結、釘選都帶到 2.0 */
  toolUse(k);V().innerHTML=`<div class="tlh"><button class="back" onclick="history.back()">‹</button><b>${toolName(k)}</b>${k==='ops'?'<a class="pill" href="/fc/?go=tool:ops" style="margin-left:auto;text-decoration:none">🧾 整理的操作紀錄 ›</a>':''}</div><div id="tb"></div>`;
  const fn=({unplug:tUnplug,bmall:tBmAll,week:tWeek,spr:tSpr,upb:tUpB,upold:tUpOld,flow:tFlow,find:tFind,fprog:tFprog,chk:tChk,rule:tRule,report:tReport,cre:tCre,sched:tSched,csv:tCsv,space:tSpace,empty:tEmpty,mon:tMon,pcs:tPcs,learn:tLearn,dupes:tDupes,sim:tSim,like:tLike,stats:tStats,health:tHealth,conv:tConv,ops:tOps,log:tLog,upd:tUpd,xfer:tXfer,b2:tB2,b2lab:tB2Lab,ig:tIg,dance:tDance,ddash:tDDash,who:tWho,disp:tDisp,heat:tHeat,gpu2:tGpu2,hz:tHz,portal:tPortal,adv:tAdv,explore:tExplore})[k];if(fn)fn()}
let LG=[];
function showGroups(G,sim,msg){LG=G;const el=$('#tres');if(!el)return;$('#lmsg')&&($('#lmsg').textContent=msg||'');
  el.innerHTML=G.length?`<div class="row" style="margin:8px 0"><button class="pill wa" onclick="keepBig()">🏷 每組只留最大的：其他標 F</button></div>`+G.map((g,gi)=>`<div class="panel"><div class="mu">第 ${gi+1} 組</div><div class="list">${g.map(x=>`<div class="it" onclick="openFile(${x.id})">
   <div class="grow"><div>${x.big?'👑 ':''}${esc(x.name)}${x.me?' <span class="mu">◀你選的</span>':''}</div><div class="mu">${fmtB(x.size)} · ${x.dur?fmtT(x.dur):'—'} · ${x.w&&x.h?x.w+'×'+x.h:'—'}${sim&&!x.big?' · 差 '+x.dist:''} · ${x.grade||'未分級'}</div><div class="mu" style="font-size:11px">${esc(x.folder)}</div></div></div>`).join('')}</div></div>`).join(''):'<div class="empty">沒有找到 👍</div>'}
async function keepBig(){const keep=new Set(),ids=[];LG.forEach(g=>{const b=g.slice().sort((a,c)=>(c.size||0)-(a.size||0)||((c.w||0)*(c.h||0)-(a.w||0)*(a.h||0)))[0];keep.add(b.id)});
  LG.forEach(g=>g.forEach(x=>{if(!keep.has(x.id)&&x.grade!=='F'&&!ids.includes(x.id))ids.push(x.id)}));if(!ids.length)return toast('沒有要標的');
  if(!confirm(`${LG.length} 組裡，除了每組最大的，其他 ${ids.length} 部標成 F？（只改分級，不搬不刪）`))return;
  const j=await api('/api/flags',{ids,grade:'F'});if(j.ok){S.undo=j.undo;undoBtn();toast(`${j.n} 部標成 F（右下「↩ 復原」可以改回）`);LG.forEach(g=>g.forEach(x=>{if(ids.includes(x.id))x.grade='F'}));showGroups(LG,true,$('#lmsg')?$('#lmsg').textContent:'')}}
async function tDupes(){$('#tb').innerHTML='<div class="mu" id="lmsg">找中…</div><div id="tres"></div>';const j=await api(U('/api/lab',{a:'dupes'}));showGroups(j.groups||[],false,`${(j.groups||[]).length} 組可能重複`)}
async function tSim(){$('#tb').innerHTML=`<div class="panel"><div class="row"><div class="seg" id="thr"><button data-v="6">嚴格</button><button data-v="10" class="on">一般</button><button data-v="14">寬鬆</button></div><button class="pill acc" id="simb" style="height:40px">🧬 開始找</button></div><div class="mu" id="lmsg" style="margin-top:6px">只看預覽圖，不讀影片、不碰 HDD。</div></div><div id="tres"></div>`;
  let thr=10;$('#thr').onclick=e=>{const b=e.target.closest('button');if(!b)return;thr=+b.dataset.v;$$('#thr button').forEach(x=>x.classList.toggle('on',x===b))};
  $('#simb').onclick=async()=>{if($('#simb').dataset.run==='1'){await api('/api/lab',{a:'similar',stop:1});toast('停止中…');return}await api('/api/lab',{a:'similar',thr});pollSim()};
  const j=await api(U('/api/lab',{a:'similar'}),undefined,{quiet:true});if(j.job){if(j.job.run)pollSim();else if(j.job.groups)showGroups(j.job.groups,true,j.job.msg)}}
async function pollSim(){const b=$('#simb');if(!b)return;b.dataset.run='1';b.textContent='⏹ 停止';const j=await api(U('/api/lab',{a:'similar'}),undefined,{quiet:true});const J=j.job||{};$('#lmsg')&&($('#lmsg').textContent='🧬 '+(J.msg||''));
  if(J.run)setTimeout(pollSim,1500);else{b.dataset.run='';b.textContent='🧬 開始找';if(J.groups)showGroups(J.groups,true,J.msg)}}
function tLike(){$('#tb').innerHTML='<div class="mu" id="lmsg">在影片頁按「⋯ → 🧬 找跟這部畫面相似的」</div><div id="tres"></div>'}
async function likeOf(id){if(!$('#tres'))return;$('#lmsg').textContent='🧬 找跟這部相似的…';const j=await api(U('/api/lab',{a:'like',id,thr:12}));const g=(j.groups||[])[0]||[];
  if(g.length<2){$('#lmsg').textContent=g.length?'沒有找到畫面相似的 👍':'這部還沒有預覽圖';$('#tres').innerHTML='';return}showGroups([g],true,'跟這部畫面相似的')}
async function rnd(){const j=await api(U('/api/lab',{a:'random',folder:S.folder}));if(j.ok)openFile(j.id);else toast(j.message)}
async function tStats(){$('#tb').innerHTML='<div class="empty">計算中…</div>';const j=await api(U('/api/lab',{a:'stats'}));if(!$('#tb'))return;const s=j.stats||{};const G={S:'S 無條件保存',A:'A 保存',E:'E 觀察',F:'F 刪除','':'未分級'};
  const bars=rows=>{const mx=Math.max(1,...rows.map(r=>r[2]||0));return rows.filter(r=>r[2]).map(r=>`<div class="row" style="margin:3px 0"><span style="width:96px">${esc(G[r[0]]??(r[0]||'?'))}</span><div class="pg grow"><i style="width:${(r[2]||0)*100/mx}%"></i></div><span class="mu" style="width:110px;text-align:right">${r[1]} 部 · ${fmtB(r[2])}</span></div>`).join('')};
  const gd=s.graded_days||[];const gm=Math.max(1,...gd.map(x=>x[1]));
  $('#tb').innerHTML=`<div class="panel"><b>💾 省下的空間</b><div>刪除原檔 <b style="color:var(--green)">${fmtB(s.freed_delete)}</b>　轉檔 <b style="color:var(--green)">${fmtB(s.freed_conv)}</b></div><div class="mu">剪了 ${(s.cuts||[0,0])[0]} 個初剪檔</div></div>
   ${gd.length?`<div class="panel"><b>🏷 最近每天分級</b>${gd.map(d=>`<div class="row" style="margin:3px 0"><span style="width:56px">${esc(String(d[0]).slice(5))}</span><div class="pg grow"><i style="width:${d[1]*100/gm}%;background:var(--orange)"></i></div><span class="mu" style="width:56px;text-align:right">${d[1]}</span></div>`).join('')}</div>`:''}
   <div class="panel"><b>🗂 待整理依分級</b>${bars(s.lib||[])}</div>${(s.arch||[]).length?`<div class="panel"><b>📦 已歸檔</b>${bars(s.arch)}</div>`:''}<div class="panel"><b>📐 解析度</b>${bars(s.res||[])}</div>`}
async function tHealth(){$('#tb').innerHTML='<div class="empty">檢查中…</div>';const j=await api(U('/api/lab',{a:'health'}));if(!$('#tb'))return;const H=j.health||{};
  $('#tb').innerHTML=Object.values(H).map(h=>`<div class="panel"><b>${esc(h.name)}（${h.n}）</b><div class="list">${h.rows.slice(0,30).map(x=>`<div class="it" onclick="openFile(${x.id})"><div class="grow">${esc(x.name)}<div class="mu">${fmtB(x.size)} · ${esc((x.th_err||x.probe_err||'').slice(0,80))}</div></div></div>`).join('')||'<div class="mu">沒有 👍</div>'}</div></div>`).join('')}
const CVK=[['nonmp4','非 MP4 → MP4'],['h264','H.264 → H.265'],['all','兩種都要'],['vs','🏷 已轉過 _VS']];
const CVS=[['smart','💡 最省空間優先'],['size_desc','大 → 小'],['size_asc','小 → 大'],['name','檔名'],['folder','資料夾'],['dur_desc','長度'],['mtime_desc','最新']];
const CV=Object.assign({tab:'pick',kind:'nonmp4',sort:'size_desc',exts:[],smin:0,smax:0,folder:'',df:'all',n:0,t:0},LS.get('cv',{}));if(!CV.v611){CV.v611=1;CV.sort='size_desc'}if(!Array.isArray(CV.fds))CV.fds=CV.folder?[CV.folder]:[];delete CV.folder;
async function chooseFolders(title,cur,done){const j=await api('/api/folders');S.folders=j;const nz=x=>x.toLowerCase().replace(/\//g,'\\').replace(/\\+$/,'')+'\\',OF=(j.offline||[]).map(nz),dead=p=>OF.some(o=>nz(p).startsWith(o));   // V0.9.25 硬碟沒接上的不列
  const roots=(j.roots||[]).filter(r=>!dead(r));const P=new Set();(j.folders||[]).filter(f=>!dead(f.path)).forEach(f=>{let p=f.path;const r=roots.find(x=>p.toLowerCase().startsWith(x.toLowerCase().replace(/[\\/]+$/,'')));
    while(r&&p.length>r.replace(/[\\/]+$/,'').length){P.add(p);const q=p.replace(/[\\/][^\\/]*$/,'');if(q===p)break;p=q}});
  const ALL=[...roots.map(r=>[r,1]),...[...P].filter(p=>!roots.some(r=>r.replace(/[\\/]+$/,'')===p)).sort((a,b)=>a.localeCompare(b)).map(p=>[p,0])];const SEL=new Set(cur);const d=document.createElement('div');d.className='sheet';
  d.innerHTML=`<div><div class="row"><h3 class="grow" style="margin:0">${esc(title)}</h3><button class="pill ok" data-ok>✔ 好了</button></div>${S.folder?`<button class="pill" data-cur style="margin-top:6px">＋ 檔案總管目前的：${esc(S.folder.split(/[\\/]/).filter(Boolean).pop())}</button>`:''}<input class="search" id="cfq" placeholder="🔍 找資料夾（每顆硬碟都找得到）" style="margin:8px 0"><div id="cfl"></div></div>`;
  const draw=q=>{const L=(q?ALL.filter(([p])=>p.toLowerCase().includes(q.toLowerCase())):ALL.filter(([p,r])=>r||SEL.has(p)||!roots.some(x=>p.slice(x.replace(/[\\/]+$/,'').length+1).split(/[\\/]/).filter(Boolean).length>1&&p.toLowerCase().startsWith(x.toLowerCase().replace(/[\\/]+$/,''))))).slice(0,300);
    $('#cfl',d).innerHTML=L.map(([p,r])=>`<button class="mi${SEL.has(p)?' cur':''}" data-p="${esc(p)}" style="text-align:left;word-break:break-all">${SEL.has(p)?'☑':'☐'} ${r?'💽':'📁'} ${esc(p)}</button>`).join('')+(L.length>=300?'<div class="mu">只列 300 個，打字找更多</div>':'')+(!q?'<div class="mu">只列硬碟和第一層，更深的請用上面搜尋</div>':'')};
  document.body.appendChild(d);const close=layer(d);draw('');$('#cfq',d).oninput=e=>draw(e.target.value.trim());
  d.onclick=e=>{if(e.target===d){close();return}if(e.target.closest('[data-ok]')){close().then(()=>done([...SEL]));return}if(e.target.closest('[data-cur]')){SEL.add(S.folder);draw($('#cfq',d).value.trim());return}
    const b=e.target.closest('[data-p]');if(b){const p=b.dataset.p;SEL.has(p)?SEL.delete(p):SEL.add(p);draw($('#cfq',d).value.trim())}}}
function goalHTML(G){const ok=G.eta_days!=null&&G.eta_days<=G.left_days;return `<div class="panel" style="border-color:rgba(69,212,131,.45)"><div class="row"><b class="grow">🎯 瘦身目標：${fmtB(G.b0)} → ${fmtB(G.target)}（${G.days} 天）</b><button class="pill" id="greset">↺ 重算</button></div>
  <div class="pg" style="margin:7px 0;height:10px"><i style="width:${G.pct}%;background:var(--green)"></i></div>
  <div class="mu" style="font-size:12.5px">已省 <b style="color:var(--green)">${fmtB(G.saved)}</b>（${G.pct.toFixed(1)}%）· 現在 ${fmtB(G.cur)}${G.pend?`（含 DELETE ${fmtB(G.pend)}）`:''} · 還要省 <b style="color:var(--orange)">${fmtB(G.need)}</b> · 剩 ${G.left_days.toFixed(1)} 天 · 每天要省 ${fmtB(G.need_day)}${G.pace?` · 最近每天省 ${fmtB(G.pace)}`:''}${G.eta_days?` · 預估 <b style="color:${ok?'var(--green)':'var(--red)'}">${G.eta_days.toFixed(0)} 天</b>`:''}</div>
  ${(G.tips||[]).map(t=>`<div class="mu" style="margin-top:4px">💡 ${esc(t)}</div>`).join('')}</div>`}
// V0.6.19 🗺 檔案總覽：像 Everything 搜尋＋像 TreeSize 看哪個資料夾最大；長按資料夾 → 轉檔
const EX=Object.assign({p:'',sort:'size',q:''},LS.get('ex',{}));delete EX.noAuto;
const EXC=['#3987e5','#45b5d4','#45d483','#c9b44d','#f0ad4e','#ff7e6b','#b48cff','#ff7eb6'];
function exSave(){const {noAuto,...o}=EX;LS.set('ex',o)}
async function exConvMenu(path,name){toast('計算可以省多少…');
  const K=[['h264','H.264 → H.265'],['nonmp4','非 MP4 → MP4（H.265）'],['all','兩種都要']];
  const P=await Promise.all(K.map(([k])=>api(U('/api/conv2',{a:'plan',kind:k,sort:'size_desc',exts:'',smin:0,smax:0,folders:path,n:0,t:0}),undefined,{quiet:true}).catch(()=>({}))));
  const go=k=>{CV.fds=[path];CV.kind=k;CV.tab='pick';CV.exts=[];CV.n=0;CV.t=0;CV.sort='size_desc';LS.set('cv',CV);location.hash='tool/conv'};
  menu('🔁 轉檔「'+name+'」',[...K.map(([k,n],i)=>{const x=P[i]||{};return [`${n}：${(x.n_all||0).toLocaleString()} 部・預估省 ${fmtB(x.save_all||0)}`,()=>go(k)]}),
    ['➕ 加到目前的轉檔範圍（不清掉原本的）',()=>{if(!CV.fds.includes(path))CV.fds.push(path);CV.tab='pick';LS.set('cv',CV);toast(`➕ 轉檔範圍現在 ${CV.fds.length} 個資料夾`);location.hash='tool/conv'}],
    ['📂 到檔案總管看這個資料夾',()=>{S.folder=path;S.flt='all';S.q='';S.sub=true;saveView();location.hash='fx'}],
    ['📋 複製路徑',async()=>{try{await navigator.clipboard.writeText(path);toast('📋 '+path)}catch(e){prompt('長按複製：',path)}}]])}
function exMix(j,tot){const bar=(L,lab)=>`<div style="display:flex;height:22px;border-radius:6px;overflow:hidden;gap:2px;margin:6px 0 3px">${L.map((x,i)=>`<div title="${esc(lab(x))} ${fmtB(x.size)}" style="flex:${x.size/tot};min-width:3px;background:${EXC[i%EXC.length]}"></div>`).join('')}</div><div class="mu" style="display:flex;flex-wrap:wrap;gap:3px 10px">${L.map((x,i)=>`<span><i style="display:inline-block;width:9px;height:9px;border-radius:2px;background:${EXC[i%EXC.length]}"></i> ${esc(lab(x))} ${fmtB(x.size)}・${x.n.toLocaleString()}</span>`).join('')}</div>`;
  const C=j.codecs||[],X=j.exts||[],B=j.big||[],HT=j.hot||[];let h='';
  if(HT.length){const m=Math.max(1,...HT.map(x=>x.save));h+=`<div class="panel list"><b>💡 最值得轉的資料夾</b> <span class="mu">（不管第幾層，照轉完能省排；點一下 → 轉檔）</span>${HT.map(x=>`<div class="si" data-exh="${esc(x.path)}" data-exhn="${esc(x.name)}" style="cursor:pointer"><div style="display:flex;gap:8px"><b style="flex:1;min-width:0;word-break:break-all">📁 ${esc(x.name)}</b><b style="color:var(--green)">省 ${fmtB(x.save)}</b></div><div style="height:5px;background:var(--vline);border-radius:3px;margin:4px 0 2px"><div style="width:${x.save/m*100}%;height:5px;background:var(--green);border-radius:3px"></div></div><small class="mu" style="word-break:break-all">${esc(x.path)}・${x.conv_n.toLocaleString()} 部・${fmtB(x.conv_b)}</small></div>`).join('')}</div>`}
  if(C.length)h+=`<div class="panel"><b>🎞 影片編碼</b> <span class="mu">（H264 越多，轉 H.265 越能省）</span>${bar(C,x=>x.codec.toUpperCase())}<b style="display:block;margin-top:8px">📄 副檔名</b>${bar(X,x=>x.ext)}${(j.ages||[]).length?`<b style="display:block;margin-top:8px">📅 檔案年份（修改日期）</b>${bar(j.ages,x=>x.year)}`:''}</div>`;
  if(B.length)h+=`<div class="panel list"><b>🐘 這裡最大的 ${B.length} 個檔</b>${B.map(r=>`<div class="si" data-exf="${r.id}" style="cursor:pointer"><div style="display:flex;gap:8px"><span style="flex:1;min-width:0;word-break:break-all">${esc(r.name)}</span><b>${fmtB(r.size)}</b></div><small class="mu" style="word-break:break-all">${esc(r.folder)}・${esc((r.vcodec||'').toUpperCase())}${r.cv===3?'・✔ 轉好':''}</small></div>`).join('')}</div>`;
  return h}
async function tExplore(){const tb=$('#tb');if(!tb)return;
  const crumbs=()=>{if(!EX.p)return '<b>💽 全部影片庫</b>';const parts=EX.p.split('\\').filter(Boolean);let acc='',h=`<a href="#" data-exp="">💽</a>`;
    parts.forEach((x,i)=>{acc=i?acc+'\\'+x:x;h+=` › <a href="#" data-exp="${esc(acc)}">${esc(x)}</a>`});return h};
  tb.innerHTML=`<input id="exq" class="ssearch" placeholder="🔍 找檔案（空白分開；也可以 size:>1g ext:mkv codec:h264 dur:>30m cv:no）" value="${esc(EX.q)}" style="width:100%;margin:2px 0 4px">
   <div class="chips" id="exch" style="margin:0 0 6px">${[['size:>1g','大於 1GB'],['size:>10g','大於 10GB'],['codec:h264','H.264'],['codec:hevc','H.265'],['ext:mkv,avi,wmv,mov,ts','非 MP4'],['dur:>60m','超過 1 小時'],['cv:no','還沒轉']].map(([t,n])=>`<button class="pill${EX.q.split(/\s+/).includes(t)?' on':''}" data-ext="${t}">${n}</button>`).join('')}</div>
   <div class="row" style="align-items:center;gap:6px;flex-wrap:wrap"><div id="excr" style="flex:1;min-width:0;word-break:break-all;font-size:15px">${crumbs()}</div><style>#excr a{color:inherit;text-decoration:none;padding:4px 6px;border-radius:8px;background:var(--btn)}#excr a:last-child{font-weight:700;color:var(--blue)}</style>
   <div class="seg" id="exs">${[['size','大小'],['n','檔數'],['save','可省'],['name','名稱']].map(([k,n])=>`<button data-k="${k}"${EX.sort===k?' class="on"':''}>${n}</button>`).join('')}</div></div>
   <div id="exb"><div class="empty">讀取中…</div></div><div style="height:70px"></div>`;
  $('#exch').onclick=e=>{const b=e.target.closest('[data-ext]');if(!b)return;const t=b.dataset.ext,L=EX.q.split(/\s+/).filter(Boolean);EX.q=(L.includes(t)?L.filter(x=>x!==t):[...L,t]).join(' ');exSave();tExplore()};
  let qt=0;$('#exq').oninput=e=>{clearTimeout(qt);qt=setTimeout(()=>{EX.q=e.target.value;exSave();draw()},300)};
  $('#exs').onclick=e=>{const b=e.target.closest('button');if(!b)return;EX.sort=b.dataset.k;exSave();$$('#exs button').forEach(x=>x.classList.toggle('on',x===b));draw()};
  $('#excr').onclick=e=>{const a=e.target.closest('[data-exp]');if(!a)return;e.preventDefault();EX.p=a.dataset.exp;EX.noAuto=!EX.p;EX.q='';$('#exq').value='';exSave();tExplore()};
  const draw=async()=>{const b=$('#exb');if(!b)return;
    if(EX.q.trim()){const j=await api(U('/api/explore',{q:EX.q,prefix:EX.p,sort:EX.sort==='name'?'name':'size',limit:300}));if(!j.ok||!$('#exb'))return;
      b.innerHTML=`<div class="mu" style="margin:6px 0">${EX.p?'在 '+esc(EX.p)+' 底下':'全部'}找到 <b>${j.n.toLocaleString()}${j.more?'+':''}</b> 個・${fmtB(j.sum)}${j.more?'（只列前 300 個，多打幾個字縮小）':''}</div><div class="panel list">`+
       (j.rows||[]).map(r=>`<div class="si" data-exf="${r.id}" style="cursor:pointer"><div style="display:flex;gap:8px"><b style="flex:1;min-width:0;word-break:break-all">${esc(r.name)}</b><b>${fmtB(r.size)}</b></div><small class="mu" style="word-break:break-all">${esc(r.folder)}・${esc((r.vcodec||'').toUpperCase())}${r.cv===3?'・✔ 轉好':''}</small></div>`).join('')+'</div>'||'<div class="empty">沒有</div>';
      b.onclick=e=>{const r=e.target.closest('[data-exf]');if(r)openFile(+r.dataset.exf)};return}
    const j=await api(U('/api/explore',{prefix:EX.p,sort:EX.sort}));if(!j.ok||!$('#exb'))return;const I=j.items||[],T=j.tot||{},H=j.here||{};
    if(!EX.p&&I.length===1&&!EX.noAuto){EX.p=I[0].path;exSave();return tExplore()}   // V0.6.42 只有一個影片庫：直接進去（按 💽 還是回得來）
    const mx=Math.max(1,...I.map(x=>EX.sort==='n'?x.n:EX.sort==='save'?x.save:x.size));const tot=Math.max(1,T.size||0);
    const top=I.slice().sort((a,b)=>b.size-a.size).slice(0,7);const rest=Math.max(0,(T.size||0)-top.reduce((a,x)=>a+x.size,0));
    const strip=`<div style="display:flex;height:34px;border-radius:8px;overflow:hidden;gap:2px;margin:6px 0 4px">${top.map((x,i)=>`<div title="${esc(x.name)} ${fmtB(x.size)}" data-exd="${esc(x.path)}" style="flex:${x.size/tot};min-width:3px;background:${EXC[i]};cursor:pointer;display:flex;align-items:center;padding:0 4px;overflow:hidden"><small style="color:#fff;white-space:nowrap;text-overflow:ellipsis;overflow:hidden">${x.size/tot>.08?esc(x.name):''}</small></div>`).join('')}${rest>0?`<div title="其他 ${fmtB(rest)}" style="flex:${rest/tot};min-width:3px;background:#5c6168"></div>`:''}</div>
      <div class="mu" style="display:flex;flex-wrap:wrap;gap:4px 10px;margin-bottom:6px">${top.map((x,i)=>`<span><i style="display:inline-block;width:9px;height:9px;border-radius:2px;background:${EXC[i]}"></i> ${esc(x.name)} ${Math.round(x.size/tot*100)}%</span>`).join('')}${rest>0?`<span><i style="display:inline-block;width:9px;height:9px;border-radius:2px;background:#5c6168"></i> 其他 ${Math.round(rest/tot*100)}%</span>`:''}</div>`;
    b.innerHTML=`<div class="panel"><div style="display:flex;gap:10px;flex-wrap:wrap"><div><small class="mu">這裡總共</small><br><b style="font-size:20px">${fmtB(T.size)}</b></div><div><small class="mu">檔案</small><br><b style="font-size:20px">${(T.n||0).toLocaleString()}</b></div><div><small class="mu">能轉的</small><br><b style="font-size:20px">${(T.conv_n||0).toLocaleString()}</b></div><div><small class="mu">轉完預估省</small><br><b style="font-size:20px;color:var(--green)">${fmtB(T.save)}</b></div></div>
      ${I.length>1?strip:''}${EX.p&&T.conv_n?`<button class="pill acc" id="exconv" style="width:100%;margin-top:4px">🔁 轉檔這個資料夾（預估省 ${fmtB(T.save)}）</button>`:''}</div>
      <div class="panel list">${I.map(x=>{const v=EX.sort==='n'?x.n:EX.sort==='save'?x.save:x.size;return `<div class="si" data-exd="${esc(x.path)}" data-exn="${esc(x.name)}" style="cursor:pointer;position:relative"><div style="display:flex;gap:8px;align-items:center"><b style="flex:1;min-width:0;word-break:break-all">📁 ${esc(x.name)}</b><b>${fmtB(x.size)}</b><button class="pill" data-exm="1" style="padding:2px 10px">⋯</button></div>
        <div style="height:6px;background:var(--vline);border-radius:3px;margin:5px 0 3px;overflow:hidden;display:flex"><div style="width:${v/mx*100}%;background:#3987e5;border-radius:3px;display:flex;justify-content:flex-end"><div style="width:${x.size?Math.min(100,x.conv_b/x.size*100):0}%;background:var(--green)"></div></div></div>
        <small class="mu">${x.n.toLocaleString()} 個檔・佔 ${Math.round(x.size/tot*100)}%${x.conv_n?`・能轉 ${x.conv_n.toLocaleString()} 部，預估省 <b style="color:var(--green)">${fmtB(x.save)}</b>`:''}</small></div>`}).join('')}
      ${H.n?`<div class="si"><small class="mu">📄 直接放在這一層的檔案：${H.n.toLocaleString()} 個・${fmtB(H.size)}</small></div>`:''}${!I.length&&!H.n?'<div class="empty">這裡沒有影片</div>':''}</div>
      <div class="mu"><span style="color:#3987e5">■</span> 大小　<span style="color:var(--green)">■</span> 能轉 H.265 的部分・長按（或按 ⋯）資料夾 → 轉檔／到檔案總管</div>`+exMix(j,tot);
    const ec=$('#exconv');if(ec)ec.onclick=()=>exConvMenu(EX.p,EX.p.split('\\').pop()||EX.p);
    let lp=0,lpd=false;const down=e=>{const r=e.target.closest('[data-exn]');if(!r)return;lpd=false;clearTimeout(lp);lp=setTimeout(()=>{lpd=true;try{navigator.vibrate&&navigator.vibrate(20)}catch(x){}exConvMenu(r.dataset.exd,r.dataset.exn)},550)};
    b.onpointerdown=down;b.onpointerup=b.onpointercancel=b.onpointerleave=()=>clearTimeout(lp);b.oncontextmenu=e=>{if(e.target.closest('[data-exn]'))e.preventDefault()};
    b.onclick=e=>{if(lpd){lpd=false;return}const ff=e.target.closest('[data-exf]');if(ff)return openFile(+ff.dataset.exf);const hh=e.target.closest('[data-exh]');if(hh)return exConvMenu(hh.dataset.exh,hh.dataset.exhn);const m=e.target.closest('[data-exm]'),r=e.target.closest('[data-exd]');if(!r)return;if(m){const row=m.closest('[data-exn]');return exConvMenu(row.dataset.exd,row.dataset.exn)}EX.p=r.dataset.exd;exSave();tExplore()}};
  draw()}
// V0.6.34 🖱 滾輪速度＋絲滑（電腦瀏覽器才有；參考 TikLive）：右下角 🖱 －×1＋ ∿，每個瀏覽器自己記
(function(){if(!matchMedia('(pointer:fine)').matches)return;const WS=[0.5,0.75,1,1.5,2,2.5,3,4,5,6,8];let wm=1,sm=true;
  try{wm=parseFloat(localStorage.getItem('vs_wheel'))||1;sm=localStorage.getItem('vs_wheel_smooth')!=='0'}catch(e){}
  const box=document.createElement('div');box.id='whBox';box.style.cssText='position:fixed;right:8px;bottom:8px;z-index:60;display:flex;gap:2px;align-items:center;background:var(--panel,#1b2130);border:1px solid var(--vline,#333);border-radius:10px;padding:2px 4px;font-size:12px;opacity:.55';
  box.innerHTML='<button class="pill" id="whS" title="滾輪絲滑（緩進緩出）開／關" style="padding:2px 7px">🖱</button><button class="pill" id="whM" title="滾輪捲慢一點" style="padding:2px 7px">－</button><span id="whV" style="min-width:30px;text-align:center"></span><button class="pill" id="whP" title="滾輪捲快一點" style="padding:2px 7px">＋</button>';
  box.onmouseenter=()=>box.style.opacity='1';box.onmouseleave=()=>box.style.opacity='.55';
  const show=()=>{box.querySelector('#whV').textContent='×'+wm;const b=box.querySelector('#whS');b.textContent=sm?'🖱∿':'🖱';b.style.opacity=sm?'1':'.6'};
  const step=d=>{let i=WS.indexOf(wm);if(i<0)i=2;i=Math.max(0,Math.min(WS.length-1,i+d));wm=WS[i];try{localStorage.setItem('vs_wheel',String(wm))}catch(e){}show();toast('🖱 滾輪 ×'+wm+(wm===1?'（原本的速度）':''))};
  const init=()=>{document.body.appendChild(box);box.querySelector('#whM').onclick=()=>step(-1);box.querySelector('#whP').onclick=()=>step(1);
    box.querySelector('#whS').onclick=()=>{sm=!sm;try{localStorage.setItem('vs_wheel_smooth',sm?'1':'0')}catch(e){}show();toast(sm?'🖱 滾輪絲滑：開（緩進緩出）':'🖱 滾輪絲滑：關')};show()};
  document.readyState==='loading'?addEventListener('DOMContentLoaded',init):init();
  const canY=(el,dy)=>{const o=getComputedStyle(el).overflowY;if(!(o==='auto'||o==='scroll'||el===document.scrollingElement))return false;if(el.scrollHeight<=el.clientHeight+1)return false;return dy>0?el.scrollTop+el.clientHeight<el.scrollHeight-1:el.scrollTop>0};
  const AN=new Map(),ioq=t=>t<.5?2*t*t:1-Math.pow(-2*t+2,2)/2,oc=t=>1-Math.pow(1-t,3);
  const glide=(el,d)=>{const mx=el.scrollHeight-el.clientHeight;let A=AN.get(el);const now=performance.now();
    if(A&&now-A.t0<A.dur){A.from=el.scrollTop;A.to=Math.max(0,Math.min(mx,A.to+d));A.t0=now;A.dur=260;A.ease=oc}
    else{A={from:el.scrollTop,to:Math.max(0,Math.min(mx,el.scrollTop+d)),t0:now,dur:340,ease:ioq,raf:0};AN.set(el,A)}
    if(!A.raf){const tk=()=>{const B=AN.get(el);if(!B)return;const t=Math.min(1,(performance.now()-B.t0)/B.dur);el.scrollTop=B.from+(B.to-B.from)*B.ease(t);if(t<1)B.raf=requestAnimationFrame(tk);else{B.raf=0;AN.delete(el)}};A.raf=requestAnimationFrame(tk)}};
  addEventListener('wheel',e=>{if((wm===1&&!sm)||e.defaultPrevented||e.ctrlKey||e.metaKey||e.altKey||e.shiftKey)return;const t=e.target;if(t&&t.closest&&t.closest('select,input[type=range],textarea,video,audio'))return;
    const k=e.deltaMode===1?40:e.deltaMode===2?600:1,dy=e.deltaY*k;if(!dy||Math.abs(e.deltaX)>Math.abs(e.deltaY))return;
    for(let el=t&&t.nodeType===1?t:t&&t.parentElement;el;el=el.parentElement){if(el===document.documentElement){el=document.scrollingElement;if(!canY(el,dy))return}
      if(canY(el,dy)){e.preventDefault();if(sm)glide(el,dy*wm);else el.scrollTop+=dy*wm;return}if(el===document.scrollingElement)return}},{passive:false});
  ['pointerdown','keydown','touchstart'].forEach(ev=>addEventListener(ev,()=>{AN.forEach(A=>{if(A.raf)cancelAnimationFrame(A.raf)});AN.clear()},{passive:true,capture:true}))})();
// V0.6.42 手機：往下滑把上面那排收起來（多 20% 看得到的地方），往上滑就回來
(function(){if(matchMedia('(pointer:fine)').matches)return;let ly=scrollY,acc=0,hid=false;const on=()=>LS.get('hdrAuto','1')!=='0';const hd=()=>document.querySelector('#app > header');
  addEventListener('scroll',()=>{const h=hd();if(!h)return;const y=scrollY,d=y-ly;ly=y;if(!on()){if(hid){h.style.transform='';hid=false}return}if(!h.style.transition)h.style.transition='transform .22s ease';
    if(y<160){if(hid){h.style.transform='';hid=false}acc=0;return}acc=(d>0)===(acc>0)?acc+d:d;
    if(acc>40&&!hid){h.style.transform='translateY(-105%)';hid=true}else if(acc<-30&&hid){h.style.transform='';hid=false}},{passive:true});
  addEventListener('hashchange',()=>{const h=hd();if(h){h.style.transform='';hid=false}})})();
// V0.6.49 ☁ 有新版：每一頁最上面一條「⬇ 更新」，不用再找到「版本與更新」
async function updBanner(){try{const j=await api('/api/cloud_upd',undefined,{quiet:true});let r=j.r||{};
  if(!r.t||Date.now()/1000-r.t>3600){try{const c=await api('/api/cloud_upd',{a:'check'},{quiet:true});if(c&&c.ok!==undefined)r=c}catch(e){}}const I=r.info||{};const vt=x=>String(x||'').split('.').map(n=>+n||0);
  const nv=I.version,cmp=(a,b)=>{a=vt(a);b=vt(b);for(let i=0;i<3;i++){if((a[i]||0)!==(b[i]||0))return (a[i]||0)-(b[i]||0)}return 0};let el=$('#updBan');
  if(!(r.ok&&nv&&cmp(nv,j.cur||VER)>0)||LS.get('updSkip','')===nv){if(el)el.remove();return}
  if(!el){el=document.createElement('div');el.id='updBan';el.style.cssText='display:flex;gap:8px;align-items:center;padding:8px 12px;margin:8px 12px 0;border-radius:12px;font-size:14px';const v_=$('#v');if(!v_)return;v_.parentNode.insertBefore(el,v_)}
  el.innerHTML=`<span style="flex:1;min-width:0;overflow:hidden;white-space:nowrap;text-overflow:ellipsis" title="${esc((I.notes||[]).join('\n'))}">☁ 有新版 <b>V${esc(nv)}</b>${(I.notes||[])[0]?` <span class="mu">${esc(String(I.notes[0]).slice(0,60))}</span>`:''}</span><button class="pill acc" id="updGo">⬇ 更新</button><button class="pill" id="updNo" title="這版先不要">✕</button>`;
  $('#updGo').onclick=async()=>{$('#updGo').disabled=true;const x=await api('/api/cloud_upd',{a:'go'});toast(x.message||'',6000);el.remove()};$('#updNo').onclick=()=>{LS.set('updSkip',nv);el.remove()}}catch(e){}}
setTimeout(updBanner,4000);setInterval(updBanner,10*60*1000);
// V0.6.52 📋 多步搬移的重要通知（例：① 搬完可以開 FusionStitch、④ 要對調代號）每一頁最上面都看得到
async function tConv(){LS.set('cv',CV);
  $('#tb').innerHTML=`<div id="cvg"></div><div class="seg" id="cvtab" style="margin-bottom:8px;width:100%">${[['pick','➕ 選檔'],['run','⚙ 轉檔中'],['done','✔ 完成'],['fail','✖ 失敗']].map(([k,n])=>`<button data-k="${k}" style="flex:1"${CV.tab===k?' class="on"':''}>${n}</button>`).join('')}</div><div id="cvb"><div class="empty">讀取中…</div></div><div style="height:70px"></div>`;
  $('#cvtab').onclick=e=>{const b=e.target.closest('button');if(!b)return;CV.tab=b.dataset.k;CVSEL.clear();tConv()};
  ({pick:cvPick,run:cvRun,done:cvDone,fail:cvFail})[CV.tab]()}
async function cvPick(){const b=$('#cvb');if(!b)return;
  b.innerHTML=`<div class="fr"><b>要轉的</b><div class="seg" id="cvk">${CVK.map(([k,n])=>`<button data-k="${k}"${CV.kind===k?' class="on"':''}>${n}</button>`).join('')}</div></div>
   <div class="fr"><b>排序</b><select id="cvs" class="grow">${CVS.map(([k,n])=>`<option value="${k}"${CV.sort===k?' selected':''}>${n}</option>`).join('')}</select></div>
   <div class="fr"><b>大小</b><input id="cvmin" type="number" inputmode="numeric" placeholder="最小 MB" value="${CV.smin||''}" style="width:30%"><span>～</span><input id="cvmax" type="number" inputmode="numeric" placeholder="最大 MB" value="${CV.smax||''}" style="width:30%"></div>
   <div class="fr"><b>資料夾</b><div class="extg" id="cvfds">${CV.fds.map((f,i)=>`<button class="pill on" data-fdx="${i}" title="${esc(f)}">📁 ${esc(f.split(/[\\/]/).filter(Boolean).pop()||f)} ✕</button>`).join('')||'<span class="mu" style="align-self:center">全部範圍</span>'}<button class="pill" id="cvfd">＋ 資料夾</button></div></div>
   <div class="fr"><b>類型</b><div class="extg" id="cvx"><span class="mu">讀取中…</span></div></div>
   <div class="mu" id="cvszh" style="margin:-2px 0 6px 64px"></div>
   <div class="panel"><b>📏 數量與目標</b> <span class="mu">（照排序從第一部開始取）</span>
    <div class="fr" style="margin-top:6px"><b>數量</b><button class="pill" id="cvnm">－</button><input id="cvn" type="number" inputmode="numeric" min="0" placeholder="全部" value="${CV.n||''}" style="width:28%"><button class="pill" id="cvnp">＋</button><button class="pill" id="cvna">全部</button></div>
    <input id="cvsl" type="range" min="0" max="1" value="0" style="width:100%">
    <div class="fr"><b>目標省</b><input id="cvt" type="number" inputmode="numeric" min="0" placeholder="不設" value="${CV.t||''}" style="width:34%"><span>GB</span><span class="mu" id="cvtt"></span></div>
    <div id="cvpi" class="mu" style="margin-top:4px">計算中…</div></div>
   <div class="panel"><div id="cvsum" class="mu">讀取中…</div><button class="pill acc" id="cvgo" style="width:100%;margin-top:8px;padding:10px" disabled>▶ 範圍內全部加入轉檔</button></div><div class="panel list" id="cvl"></div>`;
  let CVP=null,cvT=0;
  const cvPlan=async()=>{const pq={a:'plan',kind:CV.kind,sort:CV.sort,exts:CV.exts.join(','),smin:CV.smin||0,smax:CV.smax||0,folders:CV.fds.join('|'),n:CV.n||0,t:CV.t||0};
    const P=await api(U('/api/conv2',pq));if(!P.ok||!$('#cvpi'))return;CVP=P;const N=P.n_all||0;
    $('#cvszh').textContent=N?`範圍內：最小 ${fmtB(P.min_all)}、最大 ${fmtB(P.max_all)}`:'';
    $('#cvsl').max=Math.max(1,N);if(P.auto){CV.n=P.n;$('#cvn').value=P.n;LS.set('cv',CV)}$('#cvsl').value=CV.n||Math.max(1,N);
    $('#cvtt').textContent=CV.t>=1000?`＝${(CV.t/1000).toFixed(2)} TB`:'';
    let h=N?`前 <b>${P.n.toLocaleString()}</b> 部（共 ${N.toLocaleString()}）：大小 <b>${fmtB(P.sel_max)}～${fmtB(P.sel_min)}</b>・合計 ${fmtB(P.sel_bytes)} → 預估省 <b style="color:var(--green)">${fmtB(P.sel_save)}</b>`:'範圍內沒有可以轉的檔';
    if(CV.t&&N)h+=P.reach?`<br>🎯 目標省 ${fmtB(CV.t*1e9)}：大約要轉 <b>${P.n.toLocaleString()}</b> 部（已自動帶入，範圍改了會重算）`:`<br><span style="color:var(--orange)">🎯 範圍內全部轉完也只能省大約 ${fmtB(P.save_all)}</span>`;
    if(N)h+=`<br>全部 ${N.toLocaleString()} 部轉完預估省 ${fmtB(P.save_all)}`;$('#cvpi').innerHTML=h;
    $('#cvgo').textContent=N&&P.n<N?`▶ 加入前 ${P.n.toLocaleString()} 部轉檔`:'▶ 範圍內全部加入轉檔'};
  const setN=(v,keepT)=>{CV.n=Math.max(0,Math.round(+v||0));if(!keepT){CV.t=0;$('#cvt').value=''}$('#cvn').value=CV.n||'';LS.set('cv',CV);clearTimeout(cvT);cvT=setTimeout(cvPlan,250)};
  $('#cvn').onchange=e=>setN(e.target.value);$('#cvsl').oninput=e=>{$('#cvn').value=e.target.value};$('#cvsl').onchange=e=>setN(e.target.value);
  $('#cvnm').onclick=()=>setN(Math.max(0,(CV.n||(CVP?CVP.n_all:0))-50));$('#cvnp').onclick=()=>setN((CV.n||0)+50);$('#cvna').onclick=()=>setN(0);
  $('#cvt').onchange=e=>{CV.t=Math.max(0,+e.target.value||0);LS.set('cv',CV);cvPlan()};
  cvPlan();
  $('#cvk').onclick=e=>{const x=e.target.closest('button');if(!x)return;CV.kind=x.dataset.k;CV.exts=[];LS.set('cv',CV);cvPick()};
  $('#cvs').onchange=e=>{CV.sort=e.target.value;LS.set('cv',CV);cvPick()};
  const num=()=>{CV.smin=+$('#cvmin').value||0;CV.smax=+$('#cvmax').value||0;LS.set('cv',CV);cvPick()};$('#cvmin').onchange=num;$('#cvmax').onchange=num;
  $('#cvfd').onclick=()=>chooseFolders('轉檔範圍（可以選好幾個，含子資料夾）',CV.fds,L=>{CV.fds=L;LS.set('cv',CV);cvPick()});
  $('#cvfds').onclick=e=>{const x=e.target.closest('[data-fdx]');if(!x)return;CV.fds.splice(+x.dataset.fdx,1);LS.set('cv',CV);cvPick()};
  const q={a:'cand',kind:CV.kind,sort:CV.sort,exts:CV.exts.join(','),smin:CV.smin||0,smax:CV.smax||0,folders:CV.fds.join('|')};
  const j=await api(U('/api/conv2',q));if(!j.ok||!$('#cvl'))return;const ratio=(j.ratio&&j.ratio[1])?j.ratio[0]:0.5;
  $('#cvx').innerHTML=(j.exts||[]).map(([e,n,bz])=>`<button class="pill ${CV.exts.includes(e)?'on':''}" data-e="${e}">${CV.exts.includes(e)?'✔ ':''}${e.slice(1)} ${n}</button>`).join('')||'<span class="mu">沒有</span>';
  $('#cvx').onclick=e=>{const x=e.target.closest('[data-e]');if(!x)return;const k=x.dataset.e;CV.exts=CV.exts.includes(k)?CV.exts.filter(z=>z!==k):[...CV.exts,k];LS.set('cv',CV);cvPick()};
  $('#cvsum').innerHTML=`範圍內 <b>${j.n.toLocaleString()}</b> 部 · ${fmtB(j.bytes)} · 轉完預估省 <b style="color:var(--green)">${fmtB(j.est_save!=null?j.est_save:j.bytes*(1-ratio))}</b>${j.est_hit?`（${j.est_hit} 部照📈同類經驗估）`:''}${j.ratio&&j.ratio[1]?`（其他照已轉好的平均 ${Math.round(ratio*100)}%）`:'（先用 50% 估）'}${j.vs_n?`<div style="color:var(--orange);margin-top:4px">🏷 另外 ${j.vs_n.toLocaleString()} 部檔名有 _VS（已轉過）沒列；真的要再轉，上面選「🏷 已轉過 _VS」</div>`:''}`;
  if((j.away||[]).length)$('#cvsum').innerHTML+=`<div class="mu" style="margin-top:4px">💤 ${esc(j.away.join('、'))} 沒接上，上面的影片不列</div>`;
  if(j.why)$('#cvsum').innerHTML+=`<div style="color:#ff9f43;margin-top:4px">ℹ ${esc(j.why)}</div>`;$('#cvgo').disabled=!j.n;$('#cvgo').onclick=async()=>{const lim0=CVP&&CVP.n_all&&CVP.n<CVP.n_all?CVP.n:0;if(!confirm(`把範圍內${lim0?'前 '+lim0.toLocaleString():' '+j.n.toLocaleString()} 部照「${(CVS.find(x=>x[0]===CV.sort)||['',''])[1]}」加入轉檔？\n轉成 H.265 MP4 放在原本的資料夾；原檔先搬到該硬碟最外層的 DELETE；預覽圖、分級都沿用。`))return;
    const lim=CVP&&CVP.n_all&&CVP.n<CVP.n_all?CVP.n:0;
    const r=await api('/api/conv2',{a:'add_filtered',kind:CV.kind,sort:CV.sort,exts:CV.exts,smin:CV.smin,smax:CV.smax,folders:CV.fds,limit:lim});toast(r.message||'');CV.tab='run';tConv()};
  $('#cvl').innerHTML=(j.rows||[]).map(r=>`<div class="it" data-id="${r.id}"><div class="grow"><div style="word-break:break-all">${esc(r.name)}</div><div class="mu">${esc(r.ext.slice(1))} · ${esc(r.vcodec||'?')} · ${r.w?r.w+'×'+r.h:''} · ${r.dur?fmtT(r.dur):'—'} · ${fmtB(r.size)} · 預估省 <span style="color:var(--green)">${fmtB(r.size*(1-(r.est_ratio!=null?r.est_ratio:ratio)))}</span>${r.cv_state==4?' · <span style="color:var(--red)">上次失敗</span>':''}</div></div><button class="pill" data-add="${r.id}">＋</button></div>`).join('')+(j.n>(j.rows||[]).length?`<div class="mu" style="padding:8px">只列前 ${(j.rows||[]).length} 部</div>`:'')||'<div class="empty">範圍內沒有要轉的 👍</div>';
  $('#cvl').onclick=async e=>{const a=e.target.closest('[data-add]');if(a){const r=await api('/api/conv2',{a:'add',ids:[+a.dataset.add]});toast(r.message||'');a.textContent='✔';a.disabled=true;return}const it=e.target.closest('.it[data-id]');if(it)openFile(+it.dataset.id)}}
async function cvRun(){const b=$('#cvb');if(!b)return;const j=await api(U('/api/conv2',{a:'queue'}));if(!j.ok||!$('#cvb'))return;
  const tot=(j.rows||[]).reduce((a,r)=>a+(r.size||0),0);
  b.innerHTML=`<div class="row" style="margin-bottom:8px"><button class="pill ${j.paused?'ok':'wa'}" id="cvp">${j.paused?'▶ 轉檔繼續':'⏸ 轉檔暫停'}</button><select id="cvrs">${CVS.map(([k,n])=>`<option value="${k}"${k==='size_desc'?' selected':''}>${n}</option>`).join('')}</select><button class="pill" id="cvro">重新排序</button><button class="pill er" id="cvca">✖ 全部取消</button></div>
   <div class="mu" style="margin-bottom:6px">轉檔中＋排隊 ${j.total.toLocaleString()} 部 · ${fmtB(tot)}　點一筆＝拿掉</div>
   ${j.eta&&j.eta.eta?`<div class="panel" style="margin-bottom:6px">⏱ 全部大約還要 <b style="color:var(--accent)">${eta(j.eta.eta)}</b>（${new Date(j.eta.done_at*1000).toLocaleString([], {month:'numeric',day:'numeric',hour:'2-digit',minute:'2-digit'})} 左右轉完；保守估、多抓）<div class="mu">${esc(j.eta.basis)}</div></div>`:(j.eta&&j.eta.n?`<div class="mu" style="margin-bottom:6px">⏱ ${esc(j.eta.basis)}</div>`:'')}<div class="panel list">${(j.rows||[]).map(r=>`<div class="it" data-id="${r.id}"><div class="grow"><div style="word-break:break-all">${r.cv_state==2?'⚙ ':''}${esc(r.name)}</div>
   <div class="mu">${esc(r.ext.slice(1))} · ${esc(r.vcodec||'')} · ${fmtB(r.size)}${r.cv_state==2?` · ${r.pct||0}% ${esc(r.enc||'')} ${esc(r.speed||'')}${r.left?' · 還要 '+fmtT(r.left):''}`:' · 排隊'}</div>${r.cv_state==2?`<div class="pg" style="margin-top:4px"><i style="width:${r.pct||0}%"></i></div>`:''}</div></div>`).join('')||'<div class="empty">沒有在轉 👍</div>'}</div>`;
  const AW=j.away||{};if(AW.n){b.insertAdjacentHTML('beforeend',`<div class="panel" id="cvaw" style="margin-top:8px;border-color:var(--orange)"><b>💤 硬碟沒接上的 ${AW.n.toLocaleString()} 部</b><div class="mu" style="margin:4px 0 8px">${AW.drives.map(x=>`${esc(x[0])} ${x[1].toLocaleString()} 部・${fmtB(x[2])}`).join('<br>')}<br>沒有算在排隊裡。一天內接回來會接著轉；超過一天自動拿掉。</div><button class="pill er" id="cvawx">✖ 現在就拿掉</button></div>`);
    $('#cvawx').onclick=async()=>{const r=await api('/api/conv2',{a:'drop_away'});toast(r.message||'');cvRun()}}
  $('#cvp').onclick=()=>ctl(j.paused?'resume_cv':'pause_cv').then(()=>setTimeout(cvRun,500));$('#cvro').onclick=async()=>{const r=await api('/api/conv2',{a:'reorder',sort:$('#cvrs').value});toast(r.message||'');cvRun()};
  $('#cvca').onclick=async()=>{if(!confirm('取消全部排隊中的轉檔（正在轉的也停）？'))return;const r=await api('/api/conv2',{a:'cancel',all:true});toast(r.message||'');cvRun()};
  b.querySelector('.panel').onclick=async e=>{const it=e.target.closest('.it[data-id]');if(!it)return;if(!confirm('從轉檔排隊拿掉這部？'))return;const r=await api('/api/conv2',{a:'cancel',ids:[+it.dataset.id]});toast(r.message||'');cvRun()};
  clearTimeout(CV._t);CV._t=setTimeout(()=>{if($('#cvb')&&CV.tab==='run'&&!document.hidden)cvRun()},4000)}
const CVDS=[['t_desc','最新轉好'],['save_desc','省最多'],['size_desc','原檔大 → 小'],['name','檔名']];const CVSEL=new Set();
async function cvRank(){const r=await api(U('/api/new',{a:'cv_rank'}));const d=document.createElement('div');d.className='sheet';   // V0.7.25
  d.innerHTML=`<div><div class="row"><h3 class="grow" style="margin:0">🏆 轉檔省最多的資料夾</h3><button class="pill" data-x>✕</button></div>${(r.rows||[]).length?(r.rows||[]).map((x,i)=>`<div class="row" style="padding:6px 0;border-bottom:1px solid var(--vline);gap:8px"><b style="width:22px">${i+1}</b><div class="grow" style="word-break:break-all">${esc(x.folder)}<br><small class="mu">${x.n} 部・原本 ${fmtB(x.osz)}</small></div><b style="color:var(--green)">省 ${fmtB(x.save)}</b></div>`).join(''):'<div class="mu">還沒有轉好的</div>'}</div>`;
  document.body.appendChild(d);const close=layer(d);d.onclick=e=>{if(e.target===d||e.target.closest('[data-x]'))close()}}
document.addEventListener('click',e=>{if(e.target.closest&&e.target.closest('#cvRank'))cvRank()});
async function cvDone(){const b=$('#cvb');if(!b)return;const D=await api(U('/api/conv2',{a:'done',q:CV.dq||'',sort:CV.dsort||'t_desc'}));if(!D.ok||!$('#cvb'))return;
  let L=D.rows||[];const F={all:r=>1,pend:r=>r.del_exists,warn:r=>!r.cv_ssim||r.cv_ssim<0.95,unseen:r=>!(r.viewed&&r.viewed>=(r.cv_t||0))};L=L.filter(F[CV.df]||F.all);
  const T_=D.today||{n:0,save:0},S_=D.session||{n:0,save:0,t0:Date.now()/1000};
  b.innerHTML=`<div class="row" style="margin:0 0 6px"><button class="pill" id="cvRank">🏆 哪些資料夾省最多</button></div><div class="panel"><div>📅 今天轉好 <b>${T_.n.toLocaleString()}</b> 部，省下 <b style="color:var(--green)">${fmtB(T_.save)}</b>　🔁 這次（${new Date(S_.t0*1000).toLocaleString([],{month:'numeric',day:'numeric',hour:'2-digit',minute:'2-digit'})} 打開後）<b>${S_.n.toLocaleString()}</b> 部，省下 <b style="color:var(--green)">${fmtB(S_.save)}</b></div>
   <div class="mu">全部：完成 <b>${D.n.toLocaleString()}</b> 部：${fmtB(D.osz)} → ${fmtB(D.nsz)}，省下 ${fmtB(Math.max(0,D.osz-D.nsz))}</div>
   ${D.offline_n?`<div class="mu" style="color:var(--orange);margin:4px 0">💤 ${(D.offline_drives||[]).map(esc).join('、')} 硬碟離線：${D.offline_n} 部暫時讀不到（檔案沒有刪），接回來就恢復</div>`:''}
   <div class="mu">${D.pending?`DELETE 裡還有 <b style="color:var(--orange)">${D.pending}</b> 個原檔、${fmtB(D.pending_bytes)} ${D.pending_by&&Object.keys(D.pending_by).length?'（'+Object.entries(D.pending_by).map(([k,v])=>esc(k)+'\\DELETE '+v[0]+' 個・'+fmtB(v[1])).join('、')+'）':''}等你抽檢後刪除`:'DELETE 裡沒有等著刪的原檔'}</div>
   ${D.big?`<div style="color:var(--red);margin-top:6px">⚠ 有 <b>${D.big}</b> 部轉完反而變大（多佔 ${fmtB(D.big_bytes)}）：按「↩ 變大的還原」刪掉轉大的、原檔搬回原位</div>`:''}
   ${(D.rows||[]).some(r=>r.src_exists&&!r.del_exists)?`<div class="mu" style="margin-top:6px">原檔還在原位的：每筆選「留 MP4」（原檔搬到 DELETE）或「留原檔」（刪掉 MP4），同一個資料夾不留兩份</div>`:''}
   <div class="row" style="margin-top:8px"><button class="pill" id="cvtag">🏷 轉好的加上 _VS</button><button class="pill" id="cvrand">🎲 隨機抽 5 部抽檢</button>${D.big?`<button class="pill" id="cvundo" style="color:var(--red)">↩ 變大的還原（${D.big}）</button>`:''}<button class="pill" id="cvrv">🔍 沒到目標的重新驗證</button><button class="pill ok" id="cvredo">🔁 沒到目標的全部重轉</button><button class="pill" id="cvlow" style="color:var(--orange)">↩ 畫質沒到目標的還原</button><span class="grow"></span><button class="pill" id="cvpall" style="background:#c62845;border-color:#c62845;color:#fff" ${D.pending?'':'disabled'}>🗑 刪除已轉檔完成的原檔</button></div></div>
   <div class="row" style="margin:8px 0;gap:6px"><input class="search grow" id="cvdq" placeholder="🔍 找檔名（按 Enter）" value="${esc(CV.dq||'')}" style="min-width:0"><select id="cvds">${CVDS.map(([k,n])=>`<option value="${k}"${(CV.dsort||'t_desc')===k?' selected':''}>${n}</option>`).join('')}</select><button class="pill ${CV.dms?'on':''}" id="cvms">☑ 多選</button></div>
   ${CV.dms?`<div class="panel" id="cvsb" style="position:sticky;top:0;z-index:5"><div class="mu">已選 <b>${[...CVSEL].filter(i=>L.some(r=>r.id===i)).length}</b> 部（點清單勾選）</div><div class="row" style="margin-top:6px;gap:6px"><button class="pill" data-sa="all">全選</button><button class="pill" data-sa="none">全不選</button><button class="pill ok" data-sa="redo">🔁 重轉</button><button class="pill acc" data-sa="redo_force">🎯 重轉到 0.985（插隊）</button><button class="pill" data-sa="stage">留 MP4</button><button class="pill" data-sa="restore">↩ 原檔搬回</button><button class="pill" data-sa="reverify">🔍 重新驗證</button><button class="pill" data-sa="purge" style="background:#c62845;border-color:#c62845;color:#fff">🗑 刪原檔</button></div></div>`:''}
   <div class="seg" id="cvdf" style="margin-bottom:8px;width:100%">${[['all','全部'],['pend','原檔在 DELETE'],['warn','⚠ 要看'],['unseen','沒抽檢']].map(([k,n])=>`<button data-k="${k}" style="flex:1"${CV.df===k?' class="on"':''}>${n}</button>`).join('')}</div>
   <div class="mu" style="margin-bottom:6px">點一筆＝播放轉好的 MP4 抽檢（看過會打 ✔）</div><div class="panel list">${L.map(r=>{const ss=r.cv_ssim||0,seen=r.viewed&&r.viewed>=(r.cv_t||0);return `<div class="it${CV.dms&&CVSEL.has(r.id)?' sel':''}" data-id="${r.id}"><div class="grow"><div style="word-break:break-all">${CV.dms?(CVSEL.has(r.id)?'☑ ':'☐ '):''}${seen?'✔ ':''}${esc(r.name)}</div>
   <div class="mu">${fmtB(r.osz)} → ${fmtB(r.nsz)} · ${r.big?'<span style="color:var(--red)">⚠ 變大</span>':'省 <span style="color:var(--green)">'+fmtB(Math.max(0,r.osz-r.nsz))+'</span>'}${r.osz?' · '+Math.round(r.nsz*100/r.osz)+'%':''} · ${ss>=0.985?'<span style="color:var(--green)">✔ 驗證 '+ss.toFixed(3)+'</span>':ss?'<span style="color:var(--orange)">⚠ '+ss.toFixed(3)+'</span>':'— 沒驗證'} · ${r.offline?'<span style="color:var(--orange)">💤 硬碟離線（檔案沒刪）</span>':r.del_exists?'原檔在 DELETE':r.src_exists?'原檔在原位':'原檔已刪'}${r.cv_how?' · '+esc(({full:'🎯 完整測試',lite:'🎯 少量確認',quick:'🎯 快速確認',trust:'🎯 直接套用',fixed:'固定',remux:'只換外殼'})[String(r.cv_how).replace('redo-','')]||r.cv_how)+(r.cv_cq?' CQ '+r.cv_cq:''):''}</div></div>
   ${r.del_exists&&(r.cv_ssim>=0.999||r.cv_how==='remux')?`<button class="pill acc" data-force="${r.id}">🎯 重轉到 0.985（插隊）</button>`:''}${r.del_exists?`<button class="pill" data-rest="${r.id}">↩ 搬回</button>`:''}${r.src_exists&&!r.del_exists?`<button class="pill" data-stage="${r.id}">留 MP4</button><button class="pill" data-undo="${r.id}">留原檔</button>`:''}${r.big&&r.del_exists?`<button class="pill" data-undo="${r.id}" style="color:var(--red)">↩ 還原</button>`:''}</div>`}).join('')||'<div class="empty">沒有</div>'}</div>`;
  $('#cvdf').onclick=e=>{const x=e.target.closest('button');if(!x)return;CV.df=x.dataset.k;LS.set('cv',CV);cvDone()};
  $('#cvdq').onchange=e=>{CV.dq=e.target.value.trim();LS.set('cv',CV);cvDone()};$('#cvds').onchange=e=>{CV.dsort=e.target.value;LS.set('cv',CV);cvDone()};
  $('#cvms').onclick=()=>{CV.dms=!CV.dms;CVSEL.clear();LS.set('cv',CV);cvDone()};
  if($('#cvsb'))$('#cvsb').onclick=async e=>{const x=e.target.closest('[data-sa]');if(!x)return;const k=x.dataset.sa;
    if(k==='all'){L.forEach(r=>CVSEL.add(r.id));return cvDone()}if(k==='none'){CVSEL.clear();return cvDone()}
    const ids=[...CVSEL].filter(i=>L.some(r=>r.id===i));if(!ids.length)return toast('先點清單勾選');
    const sel=L.filter(r=>ids.includes(r.id)),pend=sel.filter(r=>r.del_exists);
    const Q={redo:`用 DELETE 裡的原檔重轉這 ${ids.length} 部？（🎯 自動方式；到目標才換掉舊的 MP4）`,redo_force:`這 ${ids.length} 部一定整部重壓到 0.985、排到隊伍最前面？`,stage:`這 ${ids.length} 部留 MP4（原檔搬到該硬碟的 DELETE）？`,
      restore:`把這 ${ids.length} 部的原檔從 DELETE 搬回原位？`,reverify:`這 ${ids.length} 部重新驗證畫質？`,purge:`永久刪除這 ${pend.length} 部在 DELETE 裡的原檔（${fmtB(pend.reduce((a,r)=>a+(r.osz||0),0))}）？刪了救不回來（轉好的 MP4 不會動）。`}[k];
    if(k==='purge'&&!pend.length)return toast('選的這幾部原檔都不在 DELETE 裡');if(!confirm(Q))return;if(k==='purge'&&pend.length>20&&!confirm('再確認一次：真的要刪？'))return;
    const r=await api('/api/conv2',{a:k,ids:k==='purge'?pend.map(x=>x.id):ids});toast(r.message||'',6000);CVSEL.clear();cvDone()};
  const playIt=async id=>{const r=(D.rows||[]).find(x=>x.id===id);if(r&&r.offline)return toast('💤 這部所在的硬碟離線（檔案沒有刪），接回來才能播',5000);await api('/api/conv2',{a:'seen',ids:[id]});vbox('抽檢：'+(r?r.name:''),U('/api/video',{id}),r&&r.dur?r.dur*0.3:0)};
  $('#cvtag').onclick=async()=>{const d=await api('/api/conv2',{a:'tag_vs',dry:1});if(!d.n)return toast('轉好的檔名都已經有 _VS 了');if(!confirm(`把 ${d.n} 部轉好的 MP4 檔名後面加上 _VS？（abc.mp4 → abc_VS.mp4；只改名，操作紀錄可以改回）`))return;const r=await api('/api/conv2',{a:'tag_vs'});toast(r.message||'',6000);tConv()};
  $('#cvrand').onclick=()=>{const P=(D.rows||[]).filter(r=>r.del_exists&&r.out_exists);const A=(P.length?P:(D.rows||[])).slice();for(let i=A.length-1;i>0;i--){const k=Math.floor(Math.random()*(i+1));[A[i],A[k]]=[A[k],A[i]]}
    const pick=A.slice(0,5);if(!pick.length)return toast('沒有可以抽檢的');menu('🎲 抽到這 '+pick.length+' 部（點一部播放）',pick.map(r=>['▶ '+r.name,()=>playIt(r.id)]))};
  if($('#cvrv'))$('#cvrv').onclick=async()=>{const r=await api('/api/conv2',{a:'reverify',all:true});toast(r.message||'',6000)};
  if($('#cvredo'))$('#cvredo').onclick=async()=>{if(!confirm('畫質沒到目標的：用 DELETE 裡的原檔、🎯 自動方式重轉？達到目標才換掉舊的 MP4；原檔一直留在 DELETE，等你自己刪。'))return;const r=await api('/api/conv2',{a:'redo',all:true});toast(r.message||'',6000);cvDone()};
  if($('#cvlow'))$('#cvlow').onclick=async()=>{if(!confirm('畫質分數低於目標（預設 0.985）或沒驗證過的：刪掉轉好的 MP4、原檔從 DELETE 搬回原本的資料夾？之後可以重轉。'))return;const r=await api('/api/conv2',{a:'undo_low'});toast(r.message||'',6000);cvDone()};
  if($('#cvundo'))$('#cvundo').onclick=async()=>{if(!confirm(`${D.big} 部轉完反而變大：刪掉轉好的 MP4、原檔搬回原位？\n預覽圖、分級都照舊，之後可以用新設定（會封頂位元率）重轉。`))return;const r=await api('/api/conv2',{a:'undo',all:true});toast(r.message||'',5000);cvDone()};
  $('#cvpall').onclick=async()=>{const P=(D.rows||[]).filter(r=>r.del_exists&&!r.big);const warn=P.filter(r=>!r.cv_ssim||r.cv_ssim<0.95).length,seen=P.filter(r=>r.viewed&&r.viewed>=(r.cv_t||0)).length;
    if(!confirm(`永久刪除 ${D.pending} 個已轉檔完成的原檔（${fmtB(D.pending_bytes)}）？\n你抽檢過 ${seen} 部${warn?`；有 ${warn} 部驗證偏低或沒驗證`:'；全部自動驗證都通過 ✔'}\n刪了救不回來（轉好的 MP4 不會動）。`))return;
    if(D.pending>20&&!confirm('再確認一次：真的要刪？'))return;const r=await api('/api/conv2',{a:'purge',all:true});toast(r.message||'',5000);tConv()};
  b.querySelector('.panel.list').onclick=async e=>{if(CV.dms&&!e.target.closest('button')){const it=e.target.closest('.it[data-id]');if(it){const id=+it.dataset.id;CVSEL.has(id)?CVSEL.delete(id):CVSEL.add(id);cvDone()}return}
    const st=e.target.closest('[data-stage]');if(st){const r=await api('/api/conv2',{a:'stage',ids:[+st.dataset.stage]});toast(r.message||'');cvDone();return}
    const ud=e.target.closest('[data-undo]');if(ud){if(!confirm('保留原檔：刪掉轉好的 MP4、原檔留在原位（之後可以重轉）？'))return;const r=await api('/api/conv2',{a:'undo',ids:[+ud.dataset.undo]});toast(r.message||'');cvDone();return}
    const xf=e.target.closest('[data-force]');if(xf){if(!confirm('用 DELETE 裡的原檔、一定整部重壓到 0.985，排到隊伍最前面？'))return;const r=await api('/api/conv2',{a:'redo_force',ids:[+xf.dataset.force]});toast(r.message||'',5000);return}
    const x=e.target.closest('[data-rest]');if(x){if(!confirm('把原檔從 DELETE 搬回原本的位置？'))return;const r=await api('/api/conv2',{a:'restore',ids:[+x.dataset.rest]});toast(r.message||'');cvDone();return}
    const it=e.target.closest('.it[data-id]');if(it)playIt(+it.dataset.id)}}
async function cvFail(){const b=$('#cvb');if(!b)return;const j=await api(U('/api/conv2',{a:'fail'}));if(!j.ok||!$('#cvb'))return;const R=j.rows||[];
  b.innerHTML=`<div class="row" style="margin-bottom:8px"><button class="pill" id="cvra">↻ 失敗的全部重試</button><button class="pill" id="cvrs2" ${CVSEL.size?'':'disabled'}>↻ 重試勾選的（${[...CVSEL].filter(i=>R.some(r=>r.id===i)).length}）</button><span class="mu">失敗 ${R.filter(r=>r.cv_state==4).length} · 沒變小 ${R.filter(r=>r.cv_state==6).length}（已經很省，原檔不動）</span></div>
   <div class="mu" style="margin-bottom:6px">點一筆＝勾選／取消</div><div class="panel list" id="cvfl">${R.map(r=>`<div class="it${CVSEL.has(r.id)?' sel':''}" data-id="${r.id}"><div class="grow"><div style="word-break:break-all">${CVSEL.has(r.id)?'☑ ':'☐ '}${esc(r.name)}</div><div class="mu">${fmtB(r.size)} · ${r.cv_state==4?'<span style="color:var(--red)">✖ 失敗</span>':'沒變小'} · ${esc((r.cv_err||'').slice(0,140))}</div></div></div>`).join('')||'<div class="empty">沒有 👍</div>'}</div>`;
  $('#cvra').onclick=async()=>{const r=await api('/api/conv2',{a:'add',ids:R.filter(x=>x.cv_state==4).map(x=>x.id)});toast(r.message||'');CVSEL.clear();cvFail()};
  $('#cvrs2').onclick=async()=>{const ids=[...CVSEL].filter(i=>R.some(r=>r.id===i));if(!ids.length)return;const r=await api('/api/conv2',{a:'add',ids});toast(r.message||'');CVSEL.clear();cvFail()};
  $('#cvfl').onclick=e=>{const it=e.target.closest('.it[data-id]');if(!it)return;const id=+it.dataset.id;CVSEL.has(id)?CVSEL.delete(id):CVSEL.add(id);cvFail()}}
const LMN={full:'完整測試',lite:'少量確認',quick:'快速確認',trust:'直接套用＋抽查'};
async function tLearn(){const b=$('#tb');if(!b)return;const V=await api('/api/learn');if(!V.ok||!$('#tb'))return;const C=V.cfg||{};
  b.innerHTML=`<div class="panel"><div>共 <b>${(V.total||0).toLocaleString()}</b> 次經驗、<b>${(V.classes||[]).length}</b> 類　目標 SSIM ${V.target}　底線 ${C.floor}</div>
   <div class="mu" style="margin-top:4px">同一類轉越多，樣本取越少（5 段×2 秒 → 3 段×2 秒 → 3 段×1 秒）；${C.trust_n} 次以上、CQ 集中、抽查都過就直接套用（抽查 ${Math.round((C.spot||0)*100)}% 起）。抽查低於底線會更保守重轉。</div>
   <div class="row" style="margin-top:8px;gap:6px"><button class="pill ${C.on?'ok':'wa'}" data-lc="on">${C.on?'用經驗：開':'用經驗：關'}</button><button class="pill" data-lc="trust">直接套用門檻 ${C.trust_n} 次</button><button class="pill" data-lc="floor">底線 ${C.floor}</button><button class="pill er" data-lc="resetall">全部清掉</button></div></div>
   <div class="tgh">每一類</div><div class="panel list">${(V.classes||[]).map(c=>`<div class="it"><div class="grow"><div style="word-break:break-all"><b>${esc(c.cls)}</b></div>
    <div class="mu">${c.n} 次 · <span style="color:${c.mode==='trust'?'var(--green)':c.mode==='quick'?'var(--accent)':'var(--sub)'}">${LMN[c.mode]||c.mode}</span> · CQ ${c.q_med}（${c.q_min}～${c.q_max}）${c.ssim_avg?' · 樣本 '+c.ssim_avg.toFixed(4):''} · 抽查 ${c.spots}${c.spot_bad?'（<span style="color:var(--red)">沒過 '+c.spot_bad+'</span>）':''}${c.ratio_avg?' · 變成 '+Math.round(c.ratio_avg*100)+'%':''}</div>
    <div class="mu">${esc(c.reason||'')}</div></div><button class="pill" data-lr="${esc(c.cls)}">清掉</button></div>`).join('')||'<div class="empty">還沒有經驗（用 🎯 自動方式轉檔就會開始累積）</div>'}</div>
   <div class="tgh">最近的決定</div><div class="panel list">${(V.recent||[]).slice(0,60).map(x=>`<div class="it"><div class="grow"><div style="word-break:break-all">${esc(x.name||'')}</div>
    <div class="mu">${new Date((x.t||0)*1000).toLocaleString()} · ${LMN[x.mode]||x.mode} · CQ ${x.q}${x.ssim?' · 樣本 '+x.ssim.toFixed(3):''}${x.spot!=null?' · 抽查 <span style="color:'+(x.spot<C.floor?'var(--red)':'var(--green)')+'">'+x.spot.toFixed(3)+'</span>':''}${x.ratio?' · '+Math.round(x.ratio*100)+'%':''}${x.note?' · '+esc(x.note):''}</div></div></div>`).join('')||'<div class="empty">還沒有</div>'}</div>`;
  b.onclick=async e=>{const r=e.target.closest('[data-lr]');if(r){if(!confirm('清掉「'+r.dataset.lr+'」的經驗？'))return;await api('/api/learn',{a:'reset',k:r.dataset.lr});tLearn();return}
    const l=e.target.closest('[data-lc]');if(!l)return;const k=l.dataset.lc;let body=null;
    if(k==='on')body={a:'cfg',on:!C.on};else if(k==='trust'){const v=prompt('經驗幾次以上可以直接套用？',C.trust_n);if(!v)return;body={a:'cfg',trust_n:Math.max(5,+v||100)}}
    else if(k==='floor'){const v=prompt('底線 SSIM（低於這個一定重轉）',C.floor);if(!v)return;body={a:'cfg',floor:Math.min(0.995,Math.max(0.9,+v||0.975))}}
    else if(k==='resetall'){if(!confirm('全部經驗清掉？'))return;body={a:'reset'}}
    if(body){await api('/api/learn',body);tLearn()}}}
async function tOps(q=''){$('#tb').innerHTML=`<button class="pill acc" id="oundo" style="width:100%;margin-bottom:8px">↩ 復原上一次搬移（移到待刪／歸檔／收藏）</button><input class="search" id="oq" placeholder="🔍 搜尋檔名、路徑" value="${esc(q)}"><div id="ol" class="panel list" style="margin-top:8px"><div class="empty">讀取中…</div></div>`;
  $('#oundo').onclick=async()=>{const d=await api('/api/ops_undo_last',{dry:1});if(!d.n)return toast(d.message||'沒有可以復原的搬移');if(!confirm(`把上一次「${d.kind}」（${d.when}，${d.n} 個、${fmtB(d.bytes)}）整批搬回原來的位置？`))return;const r=await api('/api/ops_undo_last',{});toast(r.message||'',6000);tOps($('#oq')?$('#oq').value:'')};
  let t;$('#oq').oninput=e=>{clearTimeout(t);t=setTimeout(()=>tOps(e.target.value).then(()=>{const i=$('#oq');if(i){i.focus();i.setSelectionRange(i.value.length,i.value.length)}}),500)};
  const K={arch:'📦 歸檔',trash:'🗑 待刪',fav:'⭐ 收藏',delete:'❌ 刪除原檔',cut:'✂ 初剪',conv:'🔁 轉檔',undo:'↩ 復原',migrate:'📁 搬家',exclude:'🚫 排除',cat:'🏷 分類',rename:'🔤 改名',snap:'📷 截圖',clean:'🧹 清理'};
  const j=await api(U('/api/ops',{q}));if(!$('#ol'))return;
  $('#ol').innerHTML=(j.rows||[]).map(r=>`<div class="it"><div class="grow"><div>${K[r.kind]||esc(r.kind)} ${esc(r.name)}</div><div class="mu">${new Date(r.t*1000).toLocaleString('zh-TW',{hour12:false})}${r.size?' · '+fmtB(r.size):''}${r.undone?' · 已搬回':''}</div>
   ${r.src?`<div class="mu" style="font-size:11px;word-break:break-all">從 ${esc(r.src)}</div>`:''}${r.dst?`<div class="mu" style="font-size:11px;word-break:break-all">到 ${esc(r.dst)}</div>`:''}${r.detail?`<div class="mu" style="font-size:11px">${esc(r.detail)}</div>`:''}</div>
   ${['arch','trash','fav','rename','cat'].includes(r.kind)&&!r.undone&&r.ok?`<button class="pill" onclick="undoOp(${r.id})">↩ 搬回</button>`:''}</div>`).join('')||'<div class="empty">沒有紀錄</div>'}
async function undoOp(id){if(!confirm('搬回原來的位置？'))return;const j=await api('/api/ops_undo',{id});toast(j.message||(j.ok?'已搬回':'不行'));tOps($('#oq')?$('#oq').value:'')}
let LT;
async function tLog(){$('#tb').innerHTML=`<div class="tools"><input class="search" id="lq" placeholder="🔍 篩選（空格隔開＝都要有）"><button class="pill" id="lw" style="height:40px">只看警告</button><button class="pill" id="lpz" style="height:40px">⏸</button></div><div class="chips" style="margin-top:6px">${[['全部',''],['🚛 穩定搬檔','🚛'],['🔁 兩邊比對','🔁 兩邊'],['🖼 JPG','🖼'],['🗜 轉檔','轉檔'],['🖼 預覽圖','預覽圖'],['🚚 搬硬碟','🚚'],['⚠ 失敗','失敗']].map(([t,q])=>`<button class="pill" data-lq="${esc(q)}">${t}</button>`).join('')}</div><pre class="log" id="lp" style="margin-top:8px">讀取中…</pre>`;
  $('#tb').querySelectorAll('[data-lq]').forEach(b=>b.onclick=()=>{$('#lq').value=b.dataset.lq;load(true)});   // V0.6.97 一按只看某一類
  let warn=false,pz=false;$('#lw').onclick=e=>{warn=!warn;e.target.classList.toggle('on',warn);load(true)};$('#lpz').onclick=e=>{pz=!pz;e.target.classList.toggle('on',pz);e.target.textContent=pz?'▶':'⏸'};
  const load=async(force)=>{if(!$('#lp'))return clearInterval(LT);if((pz||document.hidden)&&!force)return;const j=await api(U('/api/log',{q:$('#lq').value,warn:warn?1:0}),undefined,{quiet:true});const p=$('#lp');if(!p)return;const atEnd=p.scrollTop+p.clientHeight>=p.scrollHeight-20;p.textContent=(j.lines||[]).join('\n')||'（沒有符合的）';if(atEnd)p.scrollTop=p.scrollHeight};
  $('#lq').oninput=()=>load(true);clearInterval(LT);LT=setInterval(load,3000);load(true)}
async function tUpd(){$('#tb').innerHTML=`<div class="panel"><b>目前 V${esc(VER)}</b><p class="mu">選 SC_V….zip（手機下載的也可以）→ 上傳 → 電腦熱更新，程式不用關、背景工作不中斷；手機會自動換新版。</p>
   <input type="file" id="uf" accept=".zip"><div class="row" style="margin-top:8px"><button class="pill acc" id="ub">⬆ 上傳並更新</button><span class="mu" id="um"></span></div></div><div id="cu2" class="panel"><b>☁ 雲端更新（GitHub）</b><div class="mu" id="cum">讀取中…</div><div class="row" style="margin-top:8px;gap:6px"><button class="pill" id="cuc">🔄 檢查</button><button class="pill acc" id="cug" style="display:none">⬇ 更新</button></div><label style="display:block;margin-top:8px"><input type="checkbox" id="cua"> 有新版自動熱更新（30 分鐘看一次，你 5 分鐘沒碰電腦才換）</label></div><div id="cl2" class="panel"><b>最近更新</b><div class="mu">讀取中…</div></div>`;
  const cuShow=r=>{const m=$('#cum');if(!m)return;if(!r){m.textContent='還沒檢查過（電腦開機 1 分鐘後會自己看一次）';return}const I=r.info||{};m.innerHTML=esc(r.message||'')+(r.newer&&(I.notes||[]).length?'<ul style="margin:4px 0;padding-left:18px">'+I.notes.slice(0,6).map(x=>`<li>${esc(x)}</li>`).join('')+'</ul>':'')+(r.newer&&I.need_shell?'<div style="color:#f0ad4e">這版要換 EXE：電腦會先問、關掉再自己打開</div>':'');$('#cug').style.display=r.newer?'':'none'};
  {const cu=$('#cu2'),p0=cu&&cu.parentNode;if(p0){p0.insertBefore(cu,p0.firstChild);const up=cu.nextElementSibling;if(up&&up!==cu&&up.querySelector('#uf')){const d=document.createElement('details');d.className='panel';d.innerHTML='<summary><b>📦 手動更新（上傳 zip）</b></summary>';while(up.firstChild)d.appendChild(up.firstChild);up.replaceWith(d)}}}   // V0.6.43 雲端更新放最上面、手動上傳收起來
  api('/api/cloud_upd').then(j=>{if($('#cua'))$('#cua').checked=!!j.auto;cuShow(j.r);$('#cum')&&($('#cum').textContent='檢查中…');return api('/api/cloud_upd',{a:'check'})}).then(j=>j&&cuShow(j)).catch(()=>{});   // V0.6.43 一打開就自己檢查，有新版直接按 ⬇ 更新
  $('#cua').onchange=async e=>{const j=await api('/api/cloud_upd',{a:'auto',on:e.target.checked});toast(j.message||'')};
  $('#cuc').onclick=async()=>{$('#cum').textContent='檢查中…';const j=await api('/api/cloud_upd',{a:'check'});cuShow(j)};
  $('#cug').onclick=async()=>{const j=await api('/api/cloud_upd',{a:'go'});toast(j.message||'',6000)};
  $('#ub').onclick=async()=>{const f=$('#uf').files[0];if(!f)return toast('先選更新包');$('#um').textContent='上傳中…';const j=await api(U('/api/update',{name:f.name}),f);$('#um').textContent=j.message||'';if(j.ok)toast(j.message,6000)};
  const j=await api('/api/changelog');if(!$('#cl2'))return;$('#cl2').innerHTML='<b>最近更新</b>'+(j.log||[]).map(e=>`<div style="margin:8px 0"><b>V${esc(e.version)}</b> <span class="mu">${esc(e.date||'')}</span><ul style="margin:4px 0;padding-left:18px">${(e.items||[]).map(i=>`<li class="mu">${esc(i)}</li>`).join('')}</ul></div>`).join('')}
async function logout(){if(!confirm('登出這支手機？下次要重新輸入 PIN'))return;await api('/api/logout',{});LS.set('tok','');TOK='';location.reload()}

// ---------------------------------------------------------------- 設定（照 TikLive：左邊分類＋搜尋、右邊一條一條）
const SCAT=[['look','🎨','外觀','主題、字體、一列幾張','phone'],['about','📱','手機網頁','版本、連線、登出','phone'],['lib','💽','影片庫','硬碟、排除、分類、備份、USB','pc'],['th','🖼','預覽圖','背景做、幾部同時、間隔','pc'],['cut','✂','初剪','分段／合併、免轉檔','pc'],['conv','🔁','轉檔','編碼器、畫質、轉好之後','pc'],
  ['ext','🗂','檔案類型','檔案總管列出哪些格式','pc'],['misc','⚙','其他','這台電腦的名稱、歸檔、備份、每日目標','pc'],['lab','🧪','實驗功能','開了才有的試用功能','pc']];
const SKEYS={th:['th_on','th_n','th_step','th_prio','probe_n','hdd_n','scan_on_start','grid_sec'],cut:['cut_merge','cut_mode'],conv:['cv_autoskip','cv_stuck_min','cv_mode','cv_target','cv_enc','cv_q','cv_res','cv_cap','cv_n','cv_per_disk','cv_after','cv_verify','cv_fast'],misc:['pc_name','pc_color','arch_f_trash','db_backup','daily_goal_n']};
let SETD=null;
async function viewSet(){const gen=S.gen;
  V().innerHTML=`<div class="s2"><aside class="scat" id="scat"></aside><div class="sbody" id="sbody"><div class="empty">讀取中…</div></div></div>`;
  const sc=$('#scat');const cur=S.scat||'look';const btn=c=>`<button data-c="${c[0]}"${cur===c[0]?' class="on"':''}>${c[1]} ${c[2]}<small>${c[3]}</small></button>`;
  sc.innerHTML=`<input class="ssearch" id="ssq" placeholder="🔍 搜尋設定"><div class="sch">這支手機</div>`+SCAT.filter(c=>c[4]==='phone').map(btn).join('')+`<div class="sch">電腦程式</div>`+SCAT.filter(c=>c[4]==='pc').map(btn).join('')+`<div class="sch">其他程式</div><a class="scl" href="/fc/?go=set" style="display:block;text-decoration:none;color:inherit;padding:8px 10px;border-radius:10px;border:1px dashed var(--line);margin:4px 0">🗂 整理（FileCompare）的設定 ›<small style="display:block;opacity:.7">背景工作、掃描、修復、分類</small></a>`;   // V0.5.24
  sc.insertAdjacentHTML('beforeend','<button id="sdiff" style="margin-top:6px">🔍 跟預設不一樣的<small>你改過的設定（兩台電腦對照）</small></button>');   // V0.7.05
  sc.onclick=async e=>{if(e.target.closest('#sdiff')){const r=await api(U('/api/settings',{a:'diff'}));const sb=$('#sbody');$$('#scat button').forEach(b=>b.classList.remove('on'));sb.innerHTML='<h2 class="stt">🔍 跟預設不一樣的設定</h2>'+((r.rows||[]).map(x=>`<div class="si"><b>${esc(x.name||x.k)}</b><br><small class="mu">${esc(x.k)}：現在 ${esc(JSON.stringify(x.v))}　預設 ${esc(JSON.stringify(x.d))}</small></div>`).join('')||'<div class="empty">全部都是預設值</div>');return}
    const b=e.target.closest('button[data-c]');if(b){$('#ssq').value='';setCat(b.dataset.c)}};
  let qt;$('#ssq').oninput=e=>{clearTimeout(qt);qt=setTimeout(()=>setSearch(e.target.value.trim()),250)};
  try{SETD=await api('/api/settings')}catch(e){return}if(gen!==S.gen)return;setCat(cur)}
function setCat(k){S.scat=k;$$('#scat button').forEach(b=>{b.classList.toggle('on',b.dataset.c===k);if(b.dataset.c===k&&innerWidth<=600)try{b.scrollIntoView({block:'nearest',inline:'center'})}catch(e){}});const sb=$('#sbody');if(!sb||!SETD)return;const c=SCAT.find(x=>x[0]===k)||SCAT[0];
  const fn={look:secLook,ext:secExt,faces:secFaces,lab:secLab,about:secAbout,lib:()=>'<div id="lset"><div class="empty">讀取中…</div></div>'}[c[0]];sb.innerHTML=`<h2 class="stt">${c[1]} ${c[2]}</h2>`+(fn?fn():secPc(SKEYS[c[0]]||[]));bindSet(sb);if(c[0]==='faces')faceSet();if(c[0]==='lib')libSet()}
function setSearch(q){const sb=$('#sbody');if(!sb||!SETD)return;if(!q){setCat(S.scat||'look');return}const ql=q.toLowerCase();const R=SETD.settings.concat(SETD.lab).filter(s=>s.name.toLowerCase().includes(ql));
  $$('#scat button').forEach(b=>b.classList.remove('on'));
  sb.innerHTML=`<h2 class="stt">🔍 「${esc(q)}」找到 ${R.length} 個設定</h2><div class="ssec">${R.map(si).join('')||'<div class="empty">找不到，換個字試試（例如：畫質、預覽圖、合併）</div>'}</div>`;bindSet(sb)}
function si(s){if(s.type==='text')return `<div class="si"><b>${esc(s.name)}</b><input type="text" data-k="${s.k}" value="${esc(s.v)}" maxlength="${+s.opt||50}" style="width:100%;margin-top:4px"><small>改了之後手機 App 的名稱和圖示要刪掉重新安裝才會變</small></div>`;
  if(s.k.startsWith('lab:')||s.type==='bool')return `<div class="si tgr"><b>${esc(s.name)}${s.ver?` <span class="mu">V${esc(s.ver)}</span>`:''}</b><label class="tg"><input type="checkbox" data-k="${s.k}" ${s.v?'checked':''}><i></i></label></div>`;
  if(s.type==='choice')return `<div class="si"><b>${esc(s.name)}</b><div class="seg" data-k="${s.k}" data-num="${typeof s.opt[0][0]==='number'?1:0}">${s.opt.map(o=>`<button data-v="${esc(o[0])}"${String(o[0])===String(s.v)?' class="on"':''}>${esc(o[1])}</button>`).join('')}</div></div>`;
  return `<div class="si"><b>${esc(s.name)}</b><div class="pnum"><button data-step="-1">－</button><input type="number" data-k="${s.k}" value="${esc(s.v)}" min="${s.opt[0]}" max="${s.opt[1]}"><button data-step="1">＋</button><span>${s.opt[0]}～${s.opt[1]}</span></div></div>`}
function secPc(keys){return `<div class="ssec">${keys.map(k=>SETD.settings.find(s=>s.k===k)).filter(Boolean).map(si).join('')||'<div class="empty">—</div>'}</div><div class="mu">改了馬上存到電腦（電腦的設定頁也會跟著變）。</div>`}
function secLab(){const vt=v=>String(v||'').split('.').map(x=>+x||0).reduce((a,x)=>a*1000+x,0);const seen=vt(LS.get('labSeen','0.2.29'));   // V0.2.46 🆕 新功能分開列、最新在上、有說明
  const N=SETD.lab.filter(s=>s.new).sort((a,b)=>vt(b.ver)-vt(a.ver)),O=SETD.lab.filter(s=>!s.new);setTimeout(()=>{try{LS.set('labSeen',(N[0]||{}).ver||'0.2.29')}catch(e){}},500);
  const XE=SETD.lab_extra||[];const xe=lk=>XE.filter(x=>x.lab===lk).map(x=>`<div class="si" style="margin-left:14px"><small>${esc(x.name)}</small>${x.type==='choice'?`<select data-lx="${x.k}">${x.opt.map(o=>`<option value="${o[0]}"${String(o[0])===String(x.v)?' selected':''}>${esc(o[1])}</option>`).join('')}</select>`:`<input data-lx="${x.k}" type="${x.type==='num'?'number':'text'}" value="${esc(x.v)}" style="width:${x.type==='num'?'90px':'100%'}">`}</div>`).join('');   // V0.2.67
  const nh1=s=>si(Object.assign({},s,{name:s.name+(vt(s.ver)>seen?' 🔴':'')}))+(s.desc?`<div class="mu" style="margin:-4px 0 8px 4px;font-size:12px">${esc(s.desc)}</div>`:'')+xe(s.k.slice(4));
  const PK=(SETD.lab_packs||[]).map(([n,K])=>`<button class="pill" data-pack="${esc(n)}">${esc(n)}</button>`).join('');   // V0.2.93 一次打開一組
  return (PK?`<div class="row" style="flex-wrap:wrap;gap:6px;margin:4px 0 8px"><small class="mu">一次打開一組：</small>${PK}</div>`:'')+`<div class="row" style="flex-wrap:wrap;gap:6px;margin:0 0 8px"><button class="pill" data-share="x">🔄 設定存到硬碟</button><button class="pill" data-share="i">📥 套用另一台的</button></div>`+(N.length?`<div class="mu" style="margin:4px 0">🆕 新功能（${N.length} 個・最新在上・🔴＝上次看之後新加的）</div>`+(()=>{const G=[...(SETD.lab_packs||[]),['🧩 其他',N.map(x=>x.k.slice(4))]],used=new Set();   // V0.3.41 分組
    return G.map(([gn,K])=>{const it=N.filter(x=>K.includes(x.k.slice(4))&&!used.has(x.k));it.forEach(x=>used.add(x.k));if(!it.length)return '';return `<div class="mu" style="margin:10px 0 4px;font-weight:700">${esc(gn)}（${it.filter(x=>x.v).length}／${it.length} 開著）</div><div class="ssec">${it.map(nh1).join('')}</div>`}).join('')})():'')+`<div class="mu" style="margin:8px 0 4px">之前的實驗功能</div><div class="ssec">${O.map(si).join('')||'<div class="empty">—</div>'}</div><div class="mu">實驗功能：試用中，好用再正式加入。</div>`}
function secLook(){const sg=(k,v,L)=>`<div class="seg" data-ui="${k}">${L.map(([a,b])=>`<button data-v="${a}"${String(v)===String(a)?' class="on"':''}>${b}</button>`).join('')}</div>`;
  return `<div class="ssec"><div class="si"><b>主題</b>${sg('mode',UI.mode,[['dark','🌙 深色'],['light','☀ 淺色'],['auto','🌗 跟著時間']])}</div><div class="si"><b>字體大小</b>${sg('fs',UI.fs,[['s','小'],['m','中'],['l','大']])}</div>
   <div class="si"><b>檔案總管一列幾張</b>${sg('cols',S.cols,COLS.map(c=>[c,c==='auto'?'自動':c]))}<small>也可以在清單上兩指捏合調整</small></div>
   <div class="si"><label><input type="checkbox" ${LS.get('hdrAuto','1')!=='0'?'checked':''} onchange="LS.set('hdrAuto',this.checked?'1':'0');toast(this.checked?'往下滑會收起上面那排':'上面那排一直留著')"> 往下滑時收起最上面那排（多出看得到的地方）</label></div>
   <div class="si"><b>預覽格子一列幾張</b><div class="pnum"><button data-uistep="-1">－</button><input type="number" data-ui="tcols" value="${LS.get('tcols',4)}" min="2" max="30"><button data-uistep="1">＋</button><span>2～30</span></div></div>
   <div class="si"><b>預覽格子每幾秒一張</b>${sg('gs',LS.get('gs',2),GSTEPS.map(c=>[c,c>=60?c/60+'分':c+'秒']))}</div>
   <div class="si"><b>播放時左右滑動一次最多</b>${sg('swipeMax',swMax(),[[0,'關閉'],[30,'30 秒'],[60,'1 分'],[120,'2 分'],[180,'3 分'],[300,'5 分'],[600,'10 分']])}<small>滑得快、滑得長＝跳得遠；慢慢滑＝幾秒幾秒微調。拖著不放畫面就跟著走。</small></div>
   <div class="si"><b>浮動視窗高度</b><div class="row"><button class="pill" data-uih>恢復 50%</button></div><small>浮動視窗（📊 效能…）下面的橫條可以上下拖。</small></div></div><div class="mu">只存在這支手機（電腦和別支手機不受影響）。</div>`}
function secExt(){const E=SETD.exts||{all:[],hide:[],count:{}},H=new Set(E.hide);return `<div class="ssec"><div class="si"><b>檔案總管要列出的格式</b><div class="extg" id="extg">${E.all.map(x=>`<button class="pill ${H.has(x)?'':'on'}" data-x="${x}">${H.has(x)?'':'✔ '}${x.slice(1)}${E.count[x]?' '+E.count[x]:''}</button>`).join('')}</div>
   <small>亮起來（✔）＝列出來。手機／遠端只能播 MP4，其他格式預設不列；沒列出來的照樣做預覽圖、在「轉檔清單」看得到，轉成 MP4 之後就會列出來。電腦的設定頁是同一個設定。</small>
   <div class="row" style="margin-top:8px"><button class="pill" data-xall="mp4">只列 MP4（預設）</button><button class="pill" data-xall="all">全部列出</button></div></div></div>`}
function secAbout(){return `<div class="ssec"><div class="si"><b>版本</b>V${esc(VER)}</div><div class="si"><b>連線</b>電腦 127.0.0.1:${SETD.web.port} → Tailscale https://電腦名稱:${SETD.web.https}/<small>SortCut 用自己的埠，不會跟其他程式打架。</small></div>
   <div class="si"><b>影片庫</b>${SETD.roots.map(r=>`<div>${esc(r)}</div>`).join('')||'<span class="mu">還沒加</span>'}<small><a href="#set/lib" onclick="S.scat='lib'">到 💽 影片庫 加入／移除</a></small></div><div class="si"><b>介面</b><div class="row"><button class="pill" onclick="setView(isPC()?'phone':'pc')">${isPC()?'📱 切回手機版':'🖥 切到網頁版'}</button></div><small>網頁版＝電腦／平板的大螢幕版面（左邊選單、資料夾樹、清單和預覽並排）。這台瀏覽器會記住；網址加 ?m=1 一定是手機版、?pc=1 一定是網頁版。</small></div><div class="si"><button class="pill er" onclick="logout()">登出這支手機</button></div><div class="si" style="opacity:.6"><small>🗄 封存的功能（平常用不到，收起來避免誤按）：<a href="#tool/rsplit">R 碟清空搬移</a>・電腦按 Ctrl+Shift+R</small></div></div>`}
async function isoSet(){const el=$('#liso');if(!el)return;let j;try{j=await api(U('/api/lib',{a:'iso'}))}catch(e){return}if(!j.ok||!$('#liso'))return;
  const D=j.drives||[],G=j.folders||[];if(!D.length&&!G.length){el.style.display='none';return}el.style.display='';
  const it=(x,i)=>`<div class="row" style="gap:6px;margin:4px 0"><span class="grow" style="word-break:break-all">${x.kind==='drive'?'💤 '+esc(x.label||'外接硬碟')+(x.sub?' \\'+esc(x.sub):''):'📁 '+esc(x.folder)} <span class="mu">${(+x.n).toLocaleString()} 部（預覽好 ${(+x.th).toLocaleString()}）${x.kind==='drive'?' · 序號 '+esc(x.serial||'?'):' · 找不到'}</span></span><button class="pill" data-iso="${i}">📍 指定位置</button></div>`;
  const A=[...D,...G];
  el.innerHTML=`<b>🗄 讀不到的（先隔離，紀錄和預覽圖都留著）</b>${A.map(it).join('')}<div class="row" style="gap:6px;margin-top:6px"><button class="pill" data-isof>🔎 現在重新找一次</button></div><small>拔掉的硬碟接回來（不管哪個代號）會自動套回去；搬走的資料夾按「📍 指定位置」選它現在在哪裡。</small>`;
  el.onclick=async e=>{e.stopPropagation();const fin=r=>{toast(r.message||(r.ok?'✔':'失敗'),6000);S.folders=null;setTimeout(libSet,600)};
    if(e.target.closest('[data-isof]'))return fin(await api('/api/lib',{a:'iso_find'}));
    const b=e.target.closest('[data-iso]');if(!b)return;const x=A[+b.dataset.iso];
    addRoot('',{title:'📍 它現在在哪裡？',ok:async p=>{const q={a:'iso_set',kind:x.kind,key:x.key||'',folder:x.folder||'',path:p};let r=await api('/api/lib',q);
      if(r.need_force){if(!confirm((r.message||'')+'\n\n還是要改過去嗎？'))return;r=await api('/api/lib',{...q,force:1})}fin(r)}})}}
async function libSet(){let j;try{j=await api(U('/api/lib',{a:'info'}))}catch(e){return}const el=$('#lset');if(!el)return;if(!j.ok){el.innerHTML=`<div class="empty">${esc(j.message||'讀不到')}</div>`;return}
  const G=j.guard||{},U_=j.usb,sg=(k,v,L)=>`<div class="seg" data-lg="${k}">${L.map(([a,b])=>`<button data-v="${a}"${String(v)===String(a)?' class="on"':''}>${b}</button>`).join('')}</div>`;
  const usbOff=U_?Object.keys(U_.map||{}).filter(k=>String((U_.map[k]||{}).bus||'').toUpperCase()==='USB'):[];
  el.innerHTML=`<div class="ssec"><div class="si" id="liso" style="display:none"></div><div class="si"><b>要整理的硬碟／資料夾</b>${(j.roots||[]).map(r=>`<div class="row" style="gap:6px;margin:4px 0"><span class="grow" style="word-break:break-all">💽 ${esc(r.path)} <span class="mu">${(+r.n).toLocaleString()} 部${r.offline?' · 💤 離線':''}</span></span><button class="pill" data-lr="rescan" data-p="${esc(r.path)}">🔄</button><button class="pill er" data-lr="del" data-p="${esc(r.path)}">➖</button></div>`).join('')||'<div class="mu">還沒加</div>'}
    <div class="row" style="gap:6px;margin-top:6px"><button class="pill ok" data-lr="add">＋ 加硬碟／資料夾</button><button class="pill" data-lr="scanall">🔄 全部重新掃描</button></div><small>${j.scan&&j.scan.running?'🔄 掃描中：'+esc(j.scan.cur||'')+'（'+(+j.scan.n||0).toLocaleString()+'）':'移除只是不再列出，檔案和預覽圖都不會刪。'}</small></div>
   <div class="si"><b>排除（不掃描、不列出）</b>${(j.ex_dirs||[]).map(x=>`<div class="row" style="gap:6px;margin:3px 0"><span class="grow" style="word-break:break-all">📁 ${esc(x)}</span><button class="pill" data-lx="dir" data-x="${esc(x)}">取消排除</button></div>`).join('')}${(j.ex_names||[]).map(x=>`<div class="row" style="gap:6px;margin:3px 0"><span class="grow">🏷 名稱：${esc(x)}</span><button class="pill" data-lx="name" data-x="${esc(x)}">取消排除</button></div>`).join('')}${!(j.ex_dirs||[]).length&&!(j.ex_names||[]).length?'<div class="mu">沒有排除任何資料夾</div>':''}
    <div class="row" style="gap:6px;margin-top:6px"><button class="pill" data-lr="exname">＋ 排除某個名稱的資料夾</button></div><small>要排除某個資料夾：檔案總管 📁 選資料夾 → 那一列的 ⚙。取消排除會重新掃描，那些影片就會回來（預覽圖不用重做）。</small></div>
   <div class="si"><b>自訂分類資料夾（歸檔目的地）</b>${(j.cats||[]).map(c=>`<div class="row" style="gap:6px;margin:3px 0"><span class="grow">🗂 ${esc(c)}</span><button class="pill" data-lc2="${esc(c)}">移除</button></div>`).join('')||'<div class="mu">還沒有</div>'}<div class="row" style="gap:6px;margin-top:6px"><button class="pill" data-lr="catadd">＋ 新增分類</button></div><small>移除分類只是不再出現在選單，資料夾和裡面的檔案不動。</small></div>
   <div class="si"><b>資料庫備份</b><div class="row" style="gap:6px;margin-bottom:6px"><button class="pill" data-lr="bk">💾 現在備份一份</button></div>${(j.backups||[]).slice(0,12).map(b=>`<div class="row" style="gap:6px;margin:3px 0"><span class="grow mu">${new Date(b.t*1000).toLocaleString()} · ${fmtB(b.size)}</span><button class="pill wa" data-lb="${esc(b.name)}">↺ 用這份還原</button></div>`).join('')||'<div class="mu">還沒有備份</div>'}<small>還原會在下次打開程式時進行，現在的資料庫會改名留著（不會刪）。</small></div>
   <div class="si"><b>🔌 USB 硬碟斷線自動救回</b>${U_?`<div class="row tgr" style="gap:6px"><span class="grow">斷線 45 秒沒回來：自動重啟那個 USB</span><label class="tg"><input type="checkbox" data-lu="on" ${U_.on?'checked':''}><i></i></label></div>
     <div class="row" style="gap:6px;margin-top:6px"><button class="pill" data-lr="usbmap">🔍 重新讀線路</button><button class="pill wa" data-lr="usbnow">🔌 離線的硬碟現在救</button></div>
     <small>${U_.win?(U_.installed?'✔ 已設定':'⚠ 還沒設定（要在電腦的 ⏯ 後台 按「🔌 設定」問一次系統管理員）'):'只有 Windows 才有'} · 記得線路：${Object.keys(U_.map||{}).sort().join('、')||'還沒讀'}（USB：${usbOff.join('、')||'無'}）${Object.keys(U_.pending||{}).length?' · 等待中：'+Object.keys(U_.pending).join('、'):''}</small>${(U_.last||[]).slice(-4).map(x=>`<small>${esc(String(x))}</small>`).join('')}`:'<div class="mu">模組沒有載入</div>'}</div>
   <div class="si tgr"><b>🛟 主程式優先（畫面、手機永遠先；一卡背景馬上退到最低）</b><label class="tg"><input type="checkbox" data-lu="mf" ${G.mf!==false?'checked':''}><i></i></label></div>
   <div class="si"><b>畫面慢了多少就算卡</b>${sg('mf_lag',G.mf_lag||400,[[250,'0.25 秒'],[400,'0.4 秒'],[700,'0.7 秒'],[1000,'1 秒']])}<small>卡了：背景工作全部不開新的、同時只做 1 個、FFmpeg 壓到 5%；順了 20 秒才慢慢放回來。</small></div>
   <div class="si"><b>開始時慢慢加速（秒）</b>${sg('ramp_sec',G.ramp_sec,[[0,'不用'],[10,'10'],[20,'20'],[30,'30'],[60,'60'],[120,'120']])}<small>背景工作一個一個慢慢加上去，不會一開就全部衝。</small></div></div>`;
  isoSet();el.onclick=async e=>{const t=e.target;if(t.closest('#liso'))return;const lr=t.closest('[data-lr]');const done=r=>{toast(r.message||(r.ok?'✔':'失敗'),6000);S.folders=null;setTimeout(libSet,600)};
    if(lr){const k=lr.dataset.lr,p=lr.dataset.p;
      if(k==='add')return addRoot();if(k==='scanall')return done(await api('/api/lib',{a:'rescan'}));if(k==='rescan')return done(await api('/api/lib',{a:'rescan',path:p}));
      if(k==='del'){if(!confirm(`從影片庫移除 ${p}？\n只是不再列出，檔案和已做好的預覽圖都不會刪。`))return;return done(await api('/api/lib',{a:'root_del',path:p}))}
      if(k==='exname'){const n=prompt('不管在哪一層，資料夾名稱是這個就排除：');if(n&&n.trim())return done(await api('/api/lib',{a:'exclude',kind:'name',x:n.trim()}));return}
      if(k==='catadd'){const n=prompt('新分類名稱（例如：工作用）');if(n&&n.trim())return done(await api('/api/lib',{a:'cat_add',name:n.trim()}));return}
      if(k==='bk')return done(await api('/api/lib',{a:'backup_now'}));if(k==='usbmap')return done(await api('/api/lib',{a:'usb_map'}));if(k==='usbnow')return done(await api('/api/lib',{a:'usb_rescue'}));return}
    const lx=t.closest('[data-lx]');if(lx){if(!confirm('取消排除「'+lx.dataset.x+'」？會重新掃描，那些影片就會回來。'))return;return done(await api('/api/lib',{a:'unexclude',kind:lx.dataset.lx,x:lx.dataset.x}))}
    const lc=t.closest('[data-lc2]');if(lc){if(!confirm('移除分類「'+lc.dataset.lc2+'」？（資料夾和裡面的檔案不動）'))return;return done(await api('/api/lib',{a:'cat_del',name:lc.dataset.lc2}))}
    const lb=t.closest('[data-lb]');if(lb){if(!confirm('下次打開程式時，用這份備份還原資料庫？\n現在的資料庫會改名留著（不會刪）。'))return;return done(await api('/api/lib',{a:'restore_db',name:lb.dataset.lb}))}
    const g=t.closest('[data-lg] button');if(g){const k=g.parentElement.dataset.lg;$$('button',g.parentElement).forEach(x=>x.classList.toggle('on',x===g));const r=await api('/api/bgctl',{a:'guard',[k]:+g.dataset.v});toast(r.ok?'✔ 已儲存':(r.message||'沒存到'))}};
  el.onchange=async e=>{const t=e.target.closest('[data-lu]');if(!t)return;const r=t.dataset.lu==='on'?await api('/api/lib',{a:'usb_on',on:t.checked}):await api('/api/bgctl',t.dataset.lu==='mf'?{a:'guard',mf:t.checked}:{a:'guard',on:t.checked});toast(r.ok?'✔ 已儲存':(r.message||'沒存到'))}}
function secFaces(){return `<div class="ssec" id="fset"><div class="empty">讀取中…</div></div>`}
async function faceSet(){let j;try{j=await api('/api/faces')}catch(e){return}const el=$('#fset');if(!el)return;if(!j.ok){el.innerHTML=`<div class="empty">${esc(j.message||'人物功能沒有載入')}</div>`;return}const c=j.st.cfg||{};
  const sg=(k,v,L)=>`<div class="seg" data-fc="${k}">${L.map(([a,b])=>`<button data-v="${a}"${String(v)===String(a)?' class="on"':''}>${b}</button>`).join('')}</div>`;
  const thrK=Math.abs(c.thr-0.52)<0.02?0.52:Math.abs(c.thr-0.38)<0.02?0.38:0.45;
  el.innerHTML=`<div class="si"><b>每部影片抽幾 % 的預覽圖</b>${sg('ratio',Math.round((c.ratio||.1)*100),[[5,'5%'],[10,'10%'],[20,'20%'],[30,'30%'],[50,'50%'],[100,'全部']])}<small>越多越準、越慢。改了只影響還沒做的影片。</small></div>
   <div class="si"><b>來源</b>${sg('src',c.src,[['thumbs','每 2 秒的預覽圖（快）'],['video','影片原畫面（準，會讀硬碟）']])}</div>
   <div class="si"><b>長得像的程度</b>${sg('thr',thrK,[[0.52,'嚴格'],[0.45,'一般'],[0.38,'寬鬆']])}<small>改了按 👤 人物 →「🔁 重新分群」才會套用（取好的名字會留著）。</small></div>
   <div class="si tgr"><b>用顯示卡</b><label class="tg"><input type="checkbox" data-fcb="gpu" ${c.gpu?'checked':''}><i></i></label></div>
   <div class="si tgr"><b>晚上自動跑（${esc(c.night_from||'01:00')}～${esc(c.night_to||'07:00')}，時段外自動停，下次接著做）</b><label class="tg"><input type="checkbox" data-fcb="night" ${c.night?'checked':''}><i></i></label></div>
   <div class="si"><b>自動歸類：一部影片出現幾次以上</b>${sg('auto_min',c.auto_min,[[1,'1'],[2,'2'],[3,'3'],[5,'5'],[10,'10']])}</div>
   <div class="si"><b>環境</b><div class="row"><button class="pill" id="fchk">🔍 檢查電腦的環境</button></div><small id="fenv">套件要在電腦的 👤 人物 → ⚙ 設定 按「安裝需要的套件」。全部只在電腦上跑，不連網、不查身分。</small></div>`;
  el.onclick=async e=>{const b=e.target.closest('[data-fc] button');if(b){const k=b.parentElement.dataset.fc;let v=b.dataset.v;if(k!=='src')v=+v;if(k==='ratio')v=v/100;$$('button',b.parentElement).forEach(x=>x.classList.toggle('on',x===b));const r=await api('/api/faces',{a:'cfg',[k]:v});toast(r.ok?'✔ 已儲存':(r.message||'沒存到'));return}
    if(e.target.id==='fchk'){$('#fenv').textContent='檢查中…（5～20 秒）';const r=await api('/api/faces',{a:'check'});const E=r.env||{};
      $('#fenv').textContent=E.ok?`✔ Python ${E.py||''}、onnxruntime ${E.ort||''}、${(E.providers||[]).filter(p=>p!=='CPUExecutionProvider').join('、')||'只有 CPU'}、模型 ${Object.keys(E.models||{}).join('、')||'沒有'}`:'還沒裝好：到電腦的 👤 人物 → ⚙ 設定 按「安裝需要的套件」'}};
  el.onchange=async e=>{const t=e.target.closest('[data-fcb]');if(!t)return;const r=await api('/api/faces',{a:'cfg',[t.dataset.fcb]:t.checked});toast(r.ok?'✔ 已儲存':(r.message||'沒存到'))}}
function bindSet(sb){
  sb.onclick=async e=>{const b=e.target.closest('.seg[data-k] button');if(b){const g=b.parentElement;let v=b.dataset.v;if(g.dataset.num==='1')v=+v;$$('button',g).forEach(x=>x.classList.toggle('on',x===b));const r=await api('/api/settings',{k:g.dataset.k,v});toast(r.ok?'✔ 已儲存':(r.message||'沒存到'));const s=SETD.settings.find(x=>x.k===g.dataset.k);if(r.ok&&s)s.v=v;return}
    const u=e.target.closest('.seg[data-ui] button');if(u){const k=u.parentElement.dataset.ui,v=u.dataset.v;$$('button',u.parentElement).forEach(x=>x.classList.toggle('on',x===u));
      if(k==='mode'||k==='fs'){UI[k]=v;LS.set('ui',UI);applyUI()}else if(k==='cols'){S.cols=v;LS.set('cols',v)}else if(k==='gs')LS.set('gs',+v);else if(k==='swipeMax')LS.set('swipeMax',+v);toast('✔ 已儲存');return}
    if(e.target.closest('[data-uih]')){LS.set('syspop_h',.5);toast('✔ 已恢復');return}
    const st=e.target.closest('[data-step]');if(st){const i=st.parentElement.querySelector('input');i.value=Math.max(+i.min,Math.min(+i.max,(+i.value||0)+ +st.dataset.step));i.dispatchEvent(new Event('change',{bubbles:true}));return}
    const us=e.target.closest('[data-uistep]');if(us){const i=us.parentElement.querySelector('input');i.value=Math.max(2,Math.min(30,(+i.value||4)+ +us.dataset.uistep));LS.set('tcols',+i.value);toast('✔ 已儲存');return}
    const x=e.target.closest('[data-x]');if(x){x.classList.toggle('on');x.textContent=(x.classList.contains('on')?'✔ ':'')+x.textContent.replace(/^✔ /,'');const hide=$$('#extg [data-x]').filter(y=>!y.classList.contains('on')).map(y=>y.dataset.x);
      const r=await api('/api/settings',{k:'hide_exts',v:hide});if(r.ok){SETD.exts.hide=r.v;toast('✔ 已儲存（檔案總管會跟著變）')}return}
    const xa=e.target.closest('[data-xall]');if(xa){const hide=xa.dataset.xall==='all'?[]:SETD.exts.all.filter(z=>z!=='.mp4'&&z!=='.m4v');const r=await api('/api/settings',{k:'hide_exts',v:hide});if(r.ok){SETD.exts.hide=r.v;setCat('ext');toast('✔ 已儲存')}}};
  sb.onchange=async e=>{const t=e.target;if(t.dataset.lx){const r=await api('/api/new',{a:'lab_set',k:t.dataset.lx,v:t.value});toast(r.ok?'✔ 已儲存':(r.message||'沒存到'));if(r.ok&&r.v!=null&&t.tagName==='INPUT')t.value=r.v;return}if(t.dataset.ui==='tcols'){LS.set('tcols',Math.max(2,Math.min(30,+t.value||4)));toast('✔ 已儲存');return}if(!t.dataset.k)return;let v=t.type==='checkbox'?t.checked:t.value;if(t.type==='number')v=+v;
    const r=await api('/api/settings',{k:t.dataset.k,v});toast(r.ok?'✔ 已儲存':(r.message||'沒存到'));if(r.ok&&t.type==='number'&&r.v!=null)t.value=r.v;const s=SETD.settings.concat(SETD.lab).find(x=>x.k===t.dataset.k);if(r.ok&&s)s.v=r.v!=null?r.v:v}}
document.addEventListener('visibilitychange',()=>{if(!document.hidden){poll();try{dspTick()}catch(e){}}});
boot();
</script></body></html>
"""


# ============================================================ V0.5.68 🎛 三段切換＋📊 一頁總覽（跟整理的網頁共用 vs_dashui）
import vs_dashui as _DZ
PAGE = PAGE.replace('</style>', _DZ.CSS + '</style>', 1).replace('function route(){', _DZ.JS + '\nfunction route(){', 1)
