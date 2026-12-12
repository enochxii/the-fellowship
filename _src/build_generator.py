import json, base64, os
OUT = '/workspace/work/sprites-blitz'
kit = json.load(open(os.path.join(OUT, 'sprite-kit.json')))
files = set(b['file'] for g in kit['bodies'].values() for b in g.values()) | set(l['file'] for l in kit['layers'].values()) | set(h['file'] for h in kit['hairStyles'].values())
for sp in kit['creatures']['species'].values():
    files.add(sp['file']); files |= set(p['file'] for c in sp['parts'].values() for p in c.values())
imgs = {f: 'data:image/png;base64,' + base64.b64encode(open(os.path.join(OUT, f), 'rb').read()).decode() for f in sorted(files)}
core = open(os.path.join(OUT, '_src/core.js')).read()
SW = {'light': '#ffe2cc', 'medium': '#f0c098', 'tan': '#cc9268', 'deep': '#926046'}
HW = {'brown': '#9c6440', 'black': '#463e58', 'auburn': '#d66848', 'blond': '#f6d278', 'pink': '#f6a0be', 'lavender': '#b69ce8', 'silver': '#d6dae8'}
PW = {'crimson': '#b8323c', 'forest': '#4a8a3c', 'royal': '#3c58b8', 'gold': '#d8a830', 'violet': '#8a4ab8',
      'steel': '#9aa4b8', 'bronze': '#b07838', 'mythril': '#6ab0b0', 'obsidian': '#4a4458', 'mint': '#8ad8c0', 'rose': '#f49ab8',
      'sky': '#96c8f4', 'butter': '#f6dc8a', 'lilac': '#c6a8f0', 'shadow': '#6a6478', 'coral': '#f49a86'}
html = r'''<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>Fellowship Club · Sprite Generator</title>
<style>
:root{--bg:#17141f;--pn:#241f30;--ln:#3a3350;--tx:#efe7ff;--ac:#c79bff;--ac2:#ffd36b}
*{box-sizing:border-box;-webkit-tap-highlight-color:transparent}
body{margin:0;background:var(--bg);color:var(--tx);font:16px/1.35 -apple-system,system-ui,Segoe UI,Roboto,sans-serif;padding:env(safe-area-inset-top) 0 env(safe-area-inset-bottom)}
header{padding:14px 16px 4px}h1{font-size:20px;margin:0}header p{margin:2px 0 0;opacity:.7;font-size:13px}
.wrap{max-width:980px;margin:0 auto;padding:8px 12px 40px;display:grid;gap:14px}
@media(min-width:820px){.wrap{grid-template-columns:360px 1fr}}
.stage{position:sticky;top:0;z-index:5;background:var(--bg);padding:8px 0}
@media(min-width:820px){.stage{position:static}}
.view{background:repeating-conic-gradient(#2a2538 0 25%,#221e2e 0 50%) 0 0/16px 16px;border:2px solid var(--ln);border-radius:14px;display:flex;justify-content:center;align-items:center;padding:6px}
canvas#pv{width:144px;height:192px;image-rendering:pixelated;image-rendering:crisp-edges}canvas#petv{width:64px;height:64px;align-self:flex-end;image-rendering:pixelated}canvas#ridev{width:192px;height:192px;image-rendering:pixelated}canvas#ridev.off,canvas#petv.off{display:none}
.row{display:flex;flex-wrap:wrap;gap:8px;margin-top:8px}
button,.chip{min-height:48px;min-width:48px;padding:10px 14px;border-radius:12px;border:2px solid var(--ln);background:var(--pn);color:var(--tx);font-size:15px;font-weight:600;cursor:pointer}
button.on,.chip.on{border-color:var(--ac);background:#3a2b55}
button.big{flex:1;background:#4b2f78;border-color:var(--ac)}
button.gold{background:#5a4410;border-color:var(--ac2)}
.sw{width:48px;height:48px;padding:0;border-radius:50%}
.sw.on{outline:3px solid #fff;outline-offset:2px}
section.slot{background:var(--pn);border:1px solid var(--ln);border-radius:14px;padding:10px 12px}
section.slot h3{margin:0 0 4px;font-size:13px;letter-spacing:.08em;text-transform:uppercase;opacity:.75}
.modal{position:fixed;inset:0;background:#000a;display:none;align-items:center;justify-content:center;padding:16px;z-index:20}
.modal.on{display:flex}.card{background:var(--pn);border:2px solid var(--ac);border-radius:16px;padding:16px;max-width:520px;width:100%}
textarea{width:100%;min-height:110px;background:#0f0c16;color:#d9ffd0;border:1px solid var(--ln);border-radius:10px;font:13px ui-monospace,Menlo,monospace;padding:10px;word-break:break-all}
small{opacity:.7}
</style></head><body>
<header><h1>Sprite Generator</h1><p>Fellowship Club · 48×64 chibi paper-doll + pets & mounts · everything runs on this device</p></header>
<div class="wrap">
 <div class="stage">
  <div class="view"><canvas id="pv" width="48" height="64"></canvas><canvas id="petv" width="32" height="32"></canvas><canvas id="ridev" width="96" height="96"></canvas></div>
  <div class="row" id="dirs"></div>
  <div class="row" id="modes"></div>
  <div class="row"><button class="big" id="rnd">🎲 Randomize</button></div>
  <div class="row"><button id="dlp">⬇ Sheet PNG</button><button id="dlj">⬇ JSON</button><button class="gold" id="sav">Send to Savage</button></div>
  <div class="row"><button id="dlpp">⬇ Pet PNG</button><button id="dlpj">⬇ Pet JSON</button><button id="dlmp">⬇ Mount PNG</button><button id="dlmj">⬇ Mount JSON</button></div>
 </div>
 <div id="slots"></div>
</div>
<div class="modal" id="md"><div class="card"><h3 style="margin-top:0">Look code for Savage</h3><p><small>FCL1 = classic look. FCL2 = look with a hair style, pet or mount.</small></p>
<p><small>Nothing is posted from this page. Copy this code and give it to Hark, which renders the exact same sheet and handles the drop.</small></p>
<textarea id="code" readonly></textarea><div class="row"><button class="big" id="cp">Copy code</button><button id="cl">Close</button></div></div></div>
<script>
var KIT=__KIT__;var IMGS=__IMGS__;var SKINSW=__SW__,HAIRSW=__HW__,PALSW=__PW__;
__CORE__
var PIX={},look={v:1,body:'A',skin:'medium',hairc:'brown',wear:[['uw_briefs',null],['citizen_tunic',null]]};
var dir='down',mode='cycle',sheet=null,SC=null;
var SLOTCFG={underwear:{required:true}};
function $(i){return document.getElementById(i);}
function loadAll(cb){var ks=Object.keys(IMGS),n=ks.length;ks.forEach(function(k){var im=new Image();im.onload=function(){var c=document.createElement('canvas');c.width=im.width;c.height=im.height;var x=c.getContext('2d');x.drawImage(im,0,0);PIX[k]=new Uint8Array(x.getImageData(0,0,im.width,im.height).data.buffer.slice(0));if(--n===0)cb();};im.src=IMGS[k];});}
function worn(slot){var w=look.wear.find(function(w){return KIT.layers[w[0]]&&KIT.layers[w[0]].slot===slot;});return w||null;}
function setPiece(slot,id){look.wear=look.wear.filter(function(w){return !(KIT.layers[w[0]]&&KIT.layers[w[0]].slot===slot);});if(id)look.wear.push([id,null]);refresh();}
function setPal(slot,p){var w=worn(slot);if(w)w[1]=p;refresh();}
function palNames(id){var L=KIT.layers[id],s={};Object.keys(L.palettes).forEach(function(ch){Object.keys(L.palettes[ch]).forEach(function(n){s[n]=1;});});return Object.keys(s);}
function btn(lbl,on,fn,cls,bg){var b=document.createElement('button');b.textContent=lbl;if(cls)b.className=cls;if(on)b.classList.add('on');if(bg){b.style.background=bg;b.title=lbl;b.textContent='';b.setAttribute('aria-label',lbl);}b.onclick=fn;return b;}
function build(){var S=$('slots');S.innerHTML='';
 var sec=document.createElement('section');sec.className='slot';sec.innerHTML='<h3>Body</h3>';var r=document.createElement('div');r.className='row';
 [['A','Male'],['B','Female']].forEach(function(b){r.appendChild(btn(b[1],look.body===b[0],function(){look.body=b[0];var u=worn('underwear');if(u&&u[0]==='uw_briefs'&&b[0]==='B')u[0]='uw_sports';refresh();}));});sec.appendChild(r);
 r=document.createElement('div');r.className='row';KIT.skins.forEach(function(s){r.appendChild(btn(s,look.skin===s,function(){look.skin=s;refresh();},'sw',SKINSW[s]));});sec.appendChild(r);
 r=document.createElement('div');r.className='row';KIT.hairColors.forEach(function(h){r.appendChild(btn(h+' hair',look.hairc===h,function(){look.hairc=h;refresh();},'sw',HAIRSW[h]));});sec.appendChild(r);
 r=document.createElement('div');r.className='row';var curH=look.hair||KIT.hairDefault[look.body==='B'?'female':'male'];Object.keys(KIT.hairStyles).forEach(function(h){r.appendChild(btn(KIT.hairStyles[h].name,curH===h,function(){look.hair=h;refresh();}));});sec.appendChild(r);S.appendChild(sec);
 KIT.slots.slice(1).forEach(function(slot){var sec=document.createElement('section');sec.className='slot';sec.innerHTML='<h3>'+slot+'</h3>';var r=document.createElement('div');r.className='row';var w=worn(slot);
  var ids=Object.keys(KIT.layers).filter(function(i){return KIT.layers[i].slot===slot;});
  if(!ids.length){r.innerHTML='<small>No pieces yet. New layers appear here when added to the kit.</small>';}
  else{if(!(SLOTCFG[slot]&&SLOTCFG[slot].required))r.appendChild(btn('None',!w,function(){setPiece(slot,null);}));
   ids.forEach(function(i){r.appendChild(btn(KIT.layers[i].name,w&&w[0]===i,function(){setPiece(slot,i);}));});}
  sec.appendChild(r);
  if(w){var r2=document.createElement('div');r2.className='row';r2.appendChild(btn('Default',!w[1],function(){setPal(slot,null);}));palNames(w[0]).forEach(function(p){r2.appendChild(btn(p,w[1]===p,function(){setPal(slot,p);},'sw',PALSW[p]||'#888'));});sec.appendChild(r2);}
  S.appendChild(sec);});
 ['pet','mount'].forEach(function(kind){S.appendChild(creatureSec(kind));});
 var D=$('dirs');D.innerHTML='';['down','up','left','right'].forEach(function(d){D.appendChild(btn({down:'↓',up:'↑',left:'←',right:'→'}[d],dir===d,function(){dir=d;build();}));});
 var Mo=$('modes');Mo.innerHTML='';[['cycle','All'],['walk','Walk'],['idle','Idle'],['action','Action']].forEach(function(m){Mo.appendChild(btn(m[1],mode===m[0],function(){mode=m[0];t0=performance.now();build();}));});
}
var C=KIT.creatures,CSC={pet:null,mount:null};
function creatureSec(kind){var sec=document.createElement('section');sec.className='slot';sec.innerHTML='<h3>'+(kind==='pet'?'Pet':'Mount')+'</h3>';var cur=look[kind];
 var r=document.createElement('div');r.className='row';r.appendChild(btn('None',!cur,function(){delete look[kind];refresh();}));
 Object.keys(C.species).filter(function(s){return C.species[s].kind===kind;}).forEach(function(sp){r.appendChild(btn(C.species[sp].name,cur&&cur.sp===sp,function(){look[kind]={sp:sp};refresh();}));});
 r.appendChild(btn('🎲',false,function(){look[kind]=randCreature(kind);refresh();}));sec.appendChild(r);
 if(cur){var S=C.species[cur.sp];
  C.partOrder.forEach(function(cat){var r=document.createElement('div');r.className='row';var lab=document.createElement('small');lab.style.width='100%';lab.textContent=cat;r.appendChild(lab);var id=cur[cat]||S.defaults[cat];
   if(C.parts[cat].none!==undefined)r.appendChild(btn('None',id==='none',function(){cur[cat]='none';refresh();}));
   Object.keys(S.parts[cat]).forEach(function(p){r.appendChild(btn(C.parts[cat][p],id===p,function(){cur[cat]=p;refresh();}));});sec.appendChild(r);});
  [['pal','Fur'],['acc','Parts']].forEach(function(x){var r=document.createElement('div');r.className='row';var lab=document.createElement('small');lab.style.width='100%';lab.textContent=x[1]+' color';r.appendChild(lab);
   r.appendChild(btn('Default',!cur[x[0]],function(){delete cur[x[0]];refresh();}));C.palettes.forEach(function(p){r.appendChild(btn(p,cur[x[0]]===p,function(){cur[x[0]]=p;refresh();},'sw',PALSW[p]||'#888'));});sec.appendChild(r);});}
 return sec;}
function randCreature(kind){var sps=Object.keys(C.species).filter(function(s){return C.species[s].kind===kind;}),sp=pick(sps),S=C.species[sp],c={sp:sp};
 C.partOrder.forEach(function(cat){var ids=Object.keys(S.parts[cat]);if(C.parts[cat].none!==undefined)ids.push('none');c[cat]=Math.random()<0.5?S.defaults[cat]:pick(ids);});
 if(Math.random()<0.6)c.pal=pick(C.palettes);if(Math.random()<0.5)c.acc=pick(C.palettes);return c;}
function csheet(c){var n=FC.creatureSize(KIT,c),px=FC.composeCreature(KIT,c,PIX),cv=document.createElement('canvas');cv.width=n;cv.height=n;cv.getContext('2d').putImageData(new ImageData(new Uint8ClampedArray(px.buffer),n,n),0,0);return {cv:cv,px:px,n:n};}
function refresh(){CSC.pet=look.pet?csheet(look.pet):null;CSC.mount=look.mount?csheet(look.mount):null;var px=FC.compose(KIT,look,PIX),W=KIT.frame[0]*KIT.cols,H=KIT.frame[1]*KIT.rows;SC=document.createElement('canvas');SC.width=W;SC.height=H;var id=new ImageData(new Uint8ClampedArray(px.buffer),W,H);SC.getContext('2d').putImageData(id,0,0);sheet=px;build();}
var t0=performance.now();var DI={down:0,up:1,left:2,right:3};
function tick(now){var cv=$('pv'),x=cv.getContext('2d');x.clearRect(0,0,48,64);if(SC){var t=(now-t0)/1000,col=0,row=0,m=mode;
 if(m==='cycle'){var ph=t%6;m=ph<3?'walk':ph<4.5?'idle':'action';}
 if(m==='walk'){row=DI[dir];col=[0,1,2,1][Math.floor(t*KIT.fps.walk/2)%4];}else if(m==='idle'){row=4;col=DI[dir];}else{row=5;col=DI[dir];}
 x.drawImage(SC,col*48,row*64,48,64,0,0,48,64);
 var cc=m==='walk'?1+(Math.floor(t*3)%2):m==='action'?3:0,cr=DI[dir];
 var pv=$('petv');pv.className=CSC.pet?'':'off';if(CSC.pet){var px2=pv.getContext('2d');px2.clearRect(0,0,32,32);px2.drawImage(CSC.pet.cv,cc*32,cr*32,32,32,0,0,32,32);}
 var rv=$('ridev');rv.className=CSC.mount?'':'off';if(CSC.mount){var rx=rv.getContext('2d');rx.clearRect(0,0,96,96);rx.drawImage(CSC.mount.cv,cc*64,cr*64,64,64,16,28,64,64);
  var R=KIT.creatures.species[look.mount.sp].rider.riderFrameOffset[dir][cc];rx.drawImage(SC,DI[dir]*48,4*64,48,64,16+R[0],28+R[1],48,64);}}
 requestAnimationFrame(tick);}
function pick(a){return a[Math.floor(Math.random()*a.length)];}
$('rnd').onclick=function(){look.body=pick(['A','B']);look.skin=pick(KIT.skins);look.hairc=pick(KIT.hairColors);look.hair=pick(Object.keys(KIT.hairStyles));look.wear=[];if(Math.random()<0.6)look.pet=randCreature('pet');else delete look.pet;if(Math.random()<0.5)look.mount=randCreature('mount');else delete look.mount;
 KIT.slots.slice(1).forEach(function(slot){var ids=Object.keys(KIT.layers).filter(function(i){return KIT.layers[i].slot===slot;});if(!ids.length)return;
  if(!(SLOTCFG[slot]&&SLOTCFG[slot].required)&&Math.random()<0.3)return;var id=pick(ids);var ps=[null].concat(palNames(id));look.wear.push([id,pick(ps)]);});refresh();};
function dl(name,bytes,type){var b=new Blob([bytes],{type:type}),a=document.createElement('a');a.href=URL.createObjectURL(b);a.download=name;document.body.appendChild(a);a.click();setTimeout(function(){URL.revokeObjectURL(a.href);a.remove();},500);}
function base(){return 'fc_sprite_'+(look.body==='B'?'f':'m');}
$('dlp').onclick=function(){dl(base()+'.png',FC.encodePNG(sheet,KIT.frame[0]*KIT.cols,KIT.frame[1]*KIT.rows),'image/png');};
$('dlj').onclick=function(){dl(base()+'.json',JSON.stringify(FC.exportJSON(KIT,look),null,1),'application/json');};
function dlc(kind,fmt){var c=look[kind];if(!c){alert('Pick a '+kind+' first');return;}var o=CSC[kind];if(fmt==='png')dl('fc_'+kind+'_'+c.sp+'.png',FC.encodePNG(o.px,o.n,o.n),'image/png');else dl('fc_'+kind+'_'+c.sp+'.json',JSON.stringify(FC.exportCreatureJSON(KIT,c),null,1),'application/json');}
$('dlpp').onclick=function(){dlc('pet','png');};$('dlpj').onclick=function(){dlc('pet','json');};$('dlmp').onclick=function(){dlc('mount','png');};$('dlmj').onclick=function(){dlc('mount','json');};
$('sav').onclick=function(){$('code').value=FC.lookCode(look);$('md').classList.add('on');};
$('cl').onclick=function(){$('md').classList.remove('on');};
$('cp').onclick=function(){var t=$('code');t.select();t.setSelectionRange(0,99999);var ok=function(){$('cp').textContent='Copied ✓';setTimeout(function(){$('cp').textContent='Copy code';},1500);};
 if(navigator.clipboard)navigator.clipboard.writeText(t.value).then(ok,function(){document.execCommand('copy');ok();});else{document.execCommand('copy');ok();}};
loadAll(function(){refresh();requestAnimationFrame(tick);});
</script></body></html>'''
html = (html.replace('__KIT__', json.dumps(kit, separators=(',', ':'))).replace('__IMGS__', json.dumps(imgs))
        .replace('__SW__', json.dumps(SW)).replace('__HW__', json.dumps(HW)).replace('__PW__', json.dumps(PW)).replace('__CORE__', core))
open(os.path.join(OUT, 'sprite-generator.html'), 'w').write(html)
print(len(html))
