"""V0.7.42 📱 手機入口（工作／私人…）的頁面：一個資料夾裡的照片、影片、文件、3D，照月份排. 一個檔，不用網路上的東西."""
PAGE = r"""<!doctype html><html lang="zh-Hant"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>__NAME__</title><link rel="manifest" href="manifest.webmanifest"><meta name="theme-color" content="#0b0f14"><link rel="apple-touch-icon" href="apple-touch-icon.png">
<style>
:root{--bg:#0e1116;--panel:#171c24;--line:#2a323d;--text:#e8ecf2;--mu:#8a96a8;--acc:__COLOR__}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--text);font:15px/1.45 system-ui,-apple-system,"Segoe UI","Noto Sans TC",sans-serif;-webkit-tap-highlight-color:transparent}
button,input{font:inherit;color:inherit}a.pill{color:var(--text)}.pill{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:7px 12px;font-weight:700;font-size:13.5px;white-space:nowrap;cursor:pointer}
.pill.on{background:var(--acc);border-color:var(--acc);color:#111}.mu{color:var(--mu)}input{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:10px 12px;width:100%}
header{position:sticky;top:0;z-index:20;background:var(--bg);padding:max(10px,env(safe-area-inset-top)) 12px 8px;border-bottom:3px solid var(--acc)}
.row{display:flex;gap:6px;align-items:center}.grow{flex:1;min-width:0}h1{margin:0;font-size:19px}
main{padding:6px 12px 80px}.mh{position:sticky;top:var(--hh,96px);z-index:5;background:var(--bg);padding:10px 2px 6px;font-weight:800;font-size:16px;display:flex;gap:8px;align-items:baseline}.mh small{font-weight:400;color:var(--mu);font-size:12px}
.g{display:grid;grid-template-columns:repeat(auto-fill,minmax(var(--cw,112px),1fr));gap:4px}.g>div{position:relative;aspect-ratio:1;border-radius:8px;overflow:hidden;background:#1d2430;cursor:pointer}
.g img{width:100%;height:100%;object-fit:cover;display:block}.g s{position:absolute;right:4px;bottom:3px;text-decoration:none;font-size:12px;background:#000a;color:#fff;border-radius:6px;padding:0 5px}
.dl{display:flex;gap:10px;align-items:center;padding:9px 6px;border-bottom:1px solid var(--line);text-decoration:none;color:inherit}.dl i{font-style:normal;font-size:22px}.dl b{font-weight:600;word-break:break-all}.dl small{color:var(--mu);display:block;font-size:12px}
.card{max-width:520px;margin:40px auto;background:var(--panel);border:1px solid var(--line);border-radius:16px;padding:18px;text-align:center}
.toast{position:fixed;left:50%;bottom:24px;transform:translateX(-50%);background:#222a35;border:1px solid var(--line);padding:9px 14px;border-radius:12px;display:none;z-index:99999}
.aiPc{position:absolute;top:2%;bottom:2%;left:21%;width:58%;transition:transform .26s cubic-bezier(.25,.9,.3,1),opacity .26s;will-change:transform;cursor:pointer}
.aiPc img,.aiPc video{width:100%;height:100%;object-fit:contain;border-radius:8px}.aiPc img{pointer-events:none}.aiPc[data-o="0"]{z-index:5;transform:none;cursor:default}
.aiPc[data-o="1"]{z-index:4;transform:translateX(56%) scale(.7);opacity:.55}.aiPc[data-o="-1"]{z-index:4;transform:translateX(-56%) scale(.7);opacity:.55}
.aiPc[data-o="2"]{z-index:3;transform:translateX(92%) scale(.5);opacity:.26}.aiPc[data-o="-2"]{z-index:3;transform:translateX(-92%) scale(.5);opacity:.26}
.aiPc[data-o="3"]{z-index:2;transform:translateX(125%) scale(.4);opacity:0}.aiPc[data-o="-3"]{z-index:2;transform:translateX(-125%) scale(.4);opacity:0}
</style></head><body><div id="app"></div><div class="toast" id="toast"></div>
<script>
const $=(s,r)=>(r||document).querySelector(s);const esc=s=>String(s==null?'':s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const LS={get(k,d){try{const v=localStorage.getItem(k);return v==null?d:JSON.parse(v)}catch(e){return d}},set(k,v){try{localStorage.setItem(k,JSON.stringify(v))}catch(e){}}};
let TOK=LS.get('tok','');function toast(t,ms=2600){const d=$('#toast');d.textContent=t;d.style.display='block';clearTimeout(toast.t);toast.t=setTimeout(()=>d.style.display='none',ms)}
const U=(p,q)=>p+'?'+new URLSearchParams(q).toString();const N=n=>(+n||0).toLocaleString();
function fmtB(b){b=+b||0;const u=['B','KB','MB','GB','TB'];let i=0;while(b>=1024&&i<4){b/=1024;i++}return (i?b.toFixed(b>=100?0:1):b)+' '+u[i]}
async function api(path,body){const o={method:body!==undefined?'POST':'GET',headers:{'X-PT-Token':TOK},credentials:'same-origin',cache:'no-store'};if(body!==undefined){o.headers['Content-Type']='application/json';o.body=JSON.stringify(body)}
  const r=await fetch(path,o);const j=await r.json().catch(()=>({}));if(r.status===401&&j.login){showLogin();throw new Error('login')}return j}
const KN={photo:['📷','照片'],video:['🎞','影片'],doc:['📄','文件'],'3d':['🧊','3D']};
const DI=n=>{const e=(n.split('.').pop()||'').toLowerCase();return /^(docx?|odt|rtf|pages)$/.test(e)?'📝':/^pdf$/.test(e)?'📕':/^(xlsx?|csv|ods|numbers)$/.test(e)?'📊':/^(pptx?|key)$/.test(e)?'📽':/^(txt|md)$/.test(e)?'🗒':'📄'};
let ROWS=[];const F=r=>U('/api/f',{r});const TH=r=>U('/api/th',{r});
function KS(){return LS.get('ks',{photo:true,video:true,doc:true,'3d':true})}
function showLogin(){$('#app').innerHTML=`<div class="card"><h2 style="margin:4px 0">🔒 __NAME__</h2><div class="mu" style="margin-bottom:12px">輸入這個入口的 PIN</div><input id="pin" type="password" autocomplete="current-password" placeholder="PIN"><button class="pill on" id="go" style="width:100%;margin-top:10px;padding:11px">登入</button></div>`;
  const go=async()=>{const r=await fetch('/api/login',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({pin:$('#pin').value})});const j=await r.json().catch(()=>({}));if(j.ok){TOK=j.token;LS.set('tok',TOK);boot()}else toast(j.message||'登入失敗',4000)};
  $('#go').onclick=go;$('#pin').onkeydown=e=>{if(e.key==='Enter')go()};setTimeout(()=>$('#pin')?.focus(),100)}
function shell(){$('#app').innerHTML=`<header><div class="row"><h1 class="grow">__NAME__</h1><button class="pill" id="rf" title="重新讀">🔄</button></div>
  <div class="row" style="margin-top:8px;flex-wrap:wrap" id="ks"></div><input id="q" placeholder="🔍 找檔名、資料夾" style="margin-top:8px;padding:8px 12px"></header><main id="m"><div class="mu" style="padding:30px;text-align:center">讀取中…</div></main>`;
  $('#rf').onclick=()=>load(true);$('#q').value=LS.get('q','');let t;$('#q').oninput=()=>{clearTimeout(t);t=setTimeout(()=>{LS.set('q',$('#q').value);draw()},250)};
  $('#ks').onclick=e=>{const b=e.target.closest('[data-k]');if(!b)return;const k=KS();k[b.dataset.k]=!k[b.dataset.k];if(!Object.values(k).some(Boolean))k[b.dataset.k]=true;LS.set('ks',k);draw()};
  $('#m').onclick=e=>{const c=e.target.closest('[data-i]');if(c)big(c.dataset.i)};load()}
async function load(force){const j=await api(U('/api/list',force?{force:1}:{})).catch(()=>null);if(!j)return;
  if(!j.ok){$('#m').innerHTML=`<div class="card"><div style="font-size:40px">💽</div><h3>${esc(j.message||'讀不到')}</h3><button class="pill" onclick="load(true)">🔄 再試一次</button></div>`;return}ROWS=j.rows||[];draw()}
function cur(){const k=KS(),q=($('#q')&&$('#q').value||'').trim().toLowerCase();return ROWS.filter(x=>k[x.k]&&(!q||x.r.toLowerCase().includes(q)))}
function draw(){const k=KS(),C={};ROWS.forEach(x=>C[x.k]=(C[x.k]||0)+1);
  $('#ks').innerHTML=Object.keys(KN).map(x=>`<button class="pill${k[x]?' on':''}" data-k="${x}">${KN[x][0]} ${KN[x][1]} <small style="opacity:.75">${N(C[x])}</small></button>`).join('');
  document.documentElement.style.setProperty('--hh',$('header').offsetHeight+'px');
  const L=cur(),M={},ord=[];L.forEach((x,i)=>{const d=new Date(x.t*1000),mk=d.getFullYear()+' 年 '+(d.getMonth()+1)+' 月';if(!M[mk]){M[mk]=[];ord.push(mk)}M[mk].push([x,i])});
  $('#m').innerHTML=ord.map(mk=>{const A=M[mk],med=A.filter(([x])=>x.k==='photo'||x.k==='video'),oth=A.filter(([x])=>x.k!=='photo'&&x.k!=='video');
    return `<div class="mh">📅 ${mk} <small>${med.length?N(med.length)+' 張照片／影片':''}${med.length&&oth.length?'・':''}${oth.length?N(oth.length)+' 個檔案':''}</small></div>`+
      (med.length?`<div class="g">${med.map(([x,i])=>`<div data-i="${i}"><img loading="lazy" alt="" src="${x.k==='video'?TH(x.r):TH(x.r)}" onerror="this.replaceWith(Object.assign(document.createElement('div'),{textContent:'${x.k==='video'?'🎞':'🖼'}',style:'display:grid;place-items:center;height:100%;font-size:30px;opacity:.5'}))">${x.k==='video'?'<s>▶</s>':''}</div>`).join('')}</div>`:'')+
      oth.map(([x])=>`<a class="dl" href="${U('/api/f',{r:x.r,dl:1})}" download="${esc(x.n)}"><i>${x.k==='3d'?'🧊':DI(x.n)}</i><span class="grow"><b>${esc(x.n)}</b><small>${esc(x.d||'')}　${fmtB(x.z)}</small></span><span class="pill">⬇</span></a>`).join('')}).join('')||'<div class="mu" style="padding:30px;text-align:center">這裡沒有東西</div>'}
function big(i0){const L=cur().filter(x=>x.k==='photo'||x.k==='video');const all=cur();let k=Math.max(0,L.indexOf(all[+i0]));const d=document.createElement('div');
  d.style.cssText='position:fixed;inset:0;z-index:9000;background:#000a;display:flex;align-items:center;justify-content:center';
  d.innerHTML=`<div style="position:relative;width:min(96vw,1300px);height:min(80vh,960px);background:#15171ccc;border:1px solid #fff2;border-radius:16px;overflow:hidden"><div id="pS" style="position:absolute;inset:44px 0 56px 0;overflow:hidden;background:radial-gradient(ellipse at 50% 60%,#1d2430,#07090d 75%);touch-action:pan-y"></div>
    <div class="row" style="position:absolute;top:6px;left:8px;right:8px"><b id="pT" class="grow" style="font-size:12px;word-break:break-all"></b><button class="pill" data-x>✕</button></div>
    <div class="row" style="position:absolute;bottom:8px;left:8px;right:8px;justify-content:center"><button class="pill" data-nv="-1">◀</button><a class="pill" id="pD" style="text-decoration:none">⬇ 下載</a><button class="pill" data-nv="1">▶</button></div></div>`;
  document.body.appendChild(d);const close=()=>{d.remove();document.removeEventListener('keydown',kb)};
  const draw_=()=>{const x=L[k]||{},st=$('#pS');const have=new Map([...st.querySelectorAll('.aiPc')].map(e=>[e.dataset.r,e])),show=new Set();
    for(let o=-2;o<=2;o++){const y=L[k+o];if(!y)continue;show.add(y.r);let e=have.get(y.r);if(e&&e._rm){clearTimeout(e._rm);e._rm=0}
      if(!e){e=document.createElement('div');e.className='aiPc';e.dataset.r=y.r;e.innerHTML=y.k==='video'?`<video preload="metadata" playsinline poster="${TH(y.r)}" src="${F(y.r)}"></video>`:`<img src="${TH(y.r)}" alt="">`;e.dataset.o=o>0?3:-3;st.appendChild(e);void e.offsetWidth}
      e.dataset.o=o;e.dataset.pv=o;const vv=e.querySelector('video');if(vv){vv.controls=o===0;if(o)try{vv.pause()}catch(_){}}
      if(o===0&&y.k==='photo'&&!e._big){e._big=1;const im=new Image();im.onload=()=>{const t=e.querySelector('img');if(t)t.src=im.src};im.src=F(y.r)}}
    for(const [r_,e] of have)if(!show.has(r_)){e.dataset.o=L.findIndex(y=>y.r===r_)<k?-3:3;e.removeAttribute('data-pv');const vv=e.querySelector('video');if(vv)try{vv.pause()}catch(_){};if(!e._rm)e._rm=setTimeout(()=>e.remove(),280)}
    $('#pT').textContent=`${k+1}／${L.length}　${x.r||''}`;const a=$('#pD');a.href=U('/api/f',{r:x.r,dl:1});a.download=x.n||''};
  const go=n=>{if(L[k+n]){k+=n;draw_()}};draw_();
  let sx=null;const st=$('#pS');st.addEventListener('pointerdown',e=>{sx=e.clientX});st.addEventListener('pointerup',e=>{if(sx!=null&&Math.abs(e.clientX-sx)>50)go(e.clientX<sx?1:-1);sx=null});
  const kb=e=>{if(e.key==='ArrowRight')go(1);else if(e.key==='ArrowLeft')go(-1);else if(e.key==='Escape')close()};document.addEventListener('keydown',kb);
  d.onclick=e=>{if(e.target===d||e.target.closest('[data-x]'))return close();const pv=e.target.closest('[data-pv]');if(pv&&pv.dataset.pv!=='0')return go(+pv.dataset.pv);const nv=e.target.closest('[data-nv]');if(nv)go(+nv.dataset.nv)}}
// ---- ⏰ 電腦睡著：請 1060（TikLive）叫醒（跟 SortCut 主網頁、ComfyRemote 同一套；1060 網址和密碼只存在這支手機）
const W60=()=>{const c=LS.get('w1060',{u:'',pw:''});if(!c.u&&location.hostname.endsWith('.ts.net'))c.u='https://desktop-797chjd'+location.hostname.slice(location.hostname.indexOf('.'))+'/';return c};let WAKE=null;
async function w60(path,body){const c=W60(),u=(c.u||'').replace(/\/+$/,'');const ac=new AbortController(),t=setTimeout(()=>ac.abort(),10000);
  try{const o={credentials:'include',signal:ac.signal,headers:{'X-TLM-PW':c.pw}};if(body!==undefined){o.method='POST';o.headers['Content-Type']='application/json';o.body=JSON.stringify(body)}
    let r=await fetch(u+path,o);if(r.status===401&&path!=='/login'){const L=await fetch(u+'/login',{method:'POST',credentials:'include',signal:ac.signal,headers:{'Content-Type':'application/json'},body:JSON.stringify({pw:c.pw})});if(!L.ok)return {ok:false,message:'1060 的網頁密碼不對'};r=await fetch(u+path,o)}
    return await r.json().catch(()=>({ok:false,message:'1060 回的不是預期的資料（網址對嗎？）'}))}catch(e){return {ok:false,net:true,message:'1060 也連不到（手機 Tailscale 沒開？1060 的 TikLive 沒開？）'}}finally{clearTimeout(t)}}
function offline(dn){const c=W60();$('#app').innerHTML=`<div class="card"><div style="font-size:40px">${dn?'🔌':'😴'}</div><h3 style="margin:6px 0">${dn?'電腦開著，但 SortCut 沒開':'連不到電腦'}</h3><div class="mu">${dn?'到電腦上打開 SortCut':'電腦沒開機或睡著了（或手機的 Tailscale 沒開）'}</div>
  ${c.u?`<button class="pill on" id="wk" style="margin-top:14px;padding:11px 20px">⏰ 喚醒電腦（透過 1060）</button><div id="wkm" class="mu" style="margin-top:8px"></div>`:''}
  <details ${c.u&&c.pw?'':'open'} style="margin-top:14px;text-align:left"><summary class="mu">⚙ 1060 設定${c.u&&c.pw?'':'（填 TikLive 網頁密碼才能喚醒）'}</summary><div class="mu" style="margin:8px 0 4px">1060 的網址（TikLive 的手機網址）</div><input id="w6u" placeholder="https://desktop-xxxx.tailxxxx.ts.net/" value="${esc(c.u)}"><div class="mu" style="margin:8px 0 4px">1060 的網頁密碼（只存在這支手機）</div><input id="w6p" type="password" value="${esc(c.pw)}"><button class="pill on" id="w6s" style="margin-top:8px">儲存</button></details>
  <button class="pill" id="wkr" style="margin-top:14px">🔄 再連一次</button></div>`;
  $('#w6s').onclick=()=>{LS.set('w1060',{u:$('#w6u').value.trim(),pw:$('#w6p').value});toast('存好了');offline(dn)};$('#wkr').onclick=()=>boot();
  if($('#wk'))$('#wk').onclick=async()=>{if(WAKE)return;const r=await w60('/api/pc/helper/wake',{pw:W60().pw});const m=$('#wkm');if(!r.ok){m.textContent='✖ '+(r.message||'叫不起來');return}
    WAKE=Date.now();const b=$('#wk');b.disabled=true;const iv=setInterval(async()=>{const s=Math.round((Date.now()-WAKE)/1000);if(b)b.textContent=`喚醒中… ${Math.floor(s/60)}:${String(s%60).padStart(2,'0')}`;
      if(s>180){clearInterval(iv);WAKE=null;if(m)m.textContent='叫不醒：可能是關機（不是睡眠）、沒插網路線，或 BIOS 的網路喚醒沒開';return}
      if(s%5)return;try{const r=await fetch('/api/hello',{cache:'no-store'});if(r.ok){clearInterval(iv);WAKE=null;toast('✔ 電腦醒了');boot()}}catch(e){}},1000)}}
async function boot(){let h={};try{const ac=new AbortController();setTimeout(()=>ac.abort(),9000);const r=await fetch('/api/hello',{headers:{'X-PT-Token':TOK},cache:'no-store',signal:ac.signal});if(r.status>=500)return offline(true);h=await r.json()}catch(e){return offline(false)}
  if(!h.authed)return showLogin();shell()}
if('serviceWorker' in navigator)navigator.serviceWorker.register('sw.js').catch(()=>{});
boot();
</script></body></html>"""
