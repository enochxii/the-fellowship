/* fc-sprite core v2: pure functions shared by the page and the parity test. Keep byte-for-byte in sync with render_look.py */
var FC = (function(){
var SLOTS=['body','underwear','clothes','armor','outer','hat','held','accessories'];
var CATS=['horns','back','tail','mane','feet','saddle','face'];
function bodyKey(look){return look.body==='B'?'female':'male';}
function hex2(r,g,b){return '#'+[r,g,b].map(function(v){return (v<16?'0':'')+v.toString(16);}).join('');}
function hairStyle(kit,look){var g=bodyKey(look);if(!kit.hairStyles)return null;return (look.hair&&kit.hairStyles[look.hair])?look.hair:kit.hairDefault[g];}
function layerStack(kit,look){
  var g=bodyKey(look),sk=kit.bodies[g][look.skin]?look.skin:kit.skins[0];
  var out=[{slot:'body',id:'body_'+g+'_'+sk,file:kit.bodies[g][sk].file,maps:[kit.bodies[g][sk].hair[look.hairc]||null],palette:look.hairc||null}];
  var wear=(look.wear||[]).filter(function(w){return kit.layers[w[0]];});
  wear=wear.map(function(w,i){return [w,i];}).sort(function(a,b){var za=kit.layers[a[0][0]].z,zb=kit.layers[b[0][0]].z;return za-zb||a[1]-b[1];}).map(function(x){return x[0];});
  var hs=hairStyle(kit,look),hairDone=!hs;
  function pushHair(){var H=kit.hairStyles[hs];out.push({slot:'hair',id:'hair_'+hs,file:H.file,maps:[H.maps[look.hairc]||null],palette:look.hairc||null});hairDone=true;}
  wear.forEach(function(w){var L=kit.layers[w[0]],maps=[];
    if(!hairDone&&L.z>kit.hairZ)pushHair();
    if(w[1]){Object.keys(L.palettes).sort().forEach(function(ch){if(L.palettes[ch][w[1]])maps.push(L.palettes[ch][w[1]]);});}
    out.push({slot:L.slot,id:w[0],file:L.file,maps:maps,palette:w[1]||null});});
  if(!hairDone)pushHair();
  return out;
}
function composeStack(stack,W,H,pix){
  var out=new Uint8Array(W*H*4);
  stack.forEach(function(l){var src=pix[l.file];
    for(var i=0;i<W*H*4;i+=4){if(src[i+3]===0)continue;var r=src[i],g=src[i+1],b=src[i+2];
      if(l.maps.length){var k=hex2(r,g,b);for(var m=0;m<l.maps.length;m++){if(l.maps[m]&&l.maps[m][k]){var h=l.maps[m][k];r=parseInt(h.substr(1,2),16);g=parseInt(h.substr(3,2),16);b=parseInt(h.substr(5,2),16);break;}}}
      out[i]=r;out[i+1]=g;out[i+2]=b;out[i+3]=src[i+3];}});
  return out;
}
/* pix: {file: Uint8Array RGBA W*H*4}; returns Uint8Array */
function compose(kit,look,pix){return composeStack(layerStack(kit,look),kit.frame[0]*kit.cols,kit.frame[1]*kit.rows,pix);}
/* ---- pets & mounts ---- */
function creatureStack(kit,c){
  var S=kit.creatures.species[c.sp];if(!S)return null;
  var out=[{cat:'body',id:c.sp,file:S.file,maps:c.pal&&S.palettes[c.pal]?[S.palettes[c.pal]]:[],palette:c.pal||null}];
  kit.creatures.partOrder.forEach(function(cat){var id=c[cat]||S.defaults[cat];var P=S.parts[cat]&&S.parts[cat][id];if(!P)return;
    out.push({cat:cat,id:id,file:P.file,maps:c.acc&&P.palettes[c.acc]?[P.palettes[c.acc]]:[],palette:c.acc||null});});
  return out;
}
function creatureSize(kit,c){var S=kit.creatures.species[c.sp];return S.size*4;}
function composeCreature(kit,c,pix){var n=creatureSize(kit,c);return composeStack(creatureStack(kit,c),n,n,pix);}
function normCreature(kit,c){if(!c||!c.sp)return null;var o={sp:c.sp};CATS.forEach(function(k){if(c[k])o[k]=c[k];});if(c.pal)o.pal=c.pal;if(c.acc)o.acc=c.acc;return o;}
function exportCreatureJSON(kit,c){
  var S=kit.creatures.species[c.sp],K=kit.creatures,anims={};
  K.rows.forEach(function(d,i){anims['idle_'+d]={row:i,col:0,frames:1,fps:K.fps.idle,loop:true,seq:[0]};anims['walk_'+d]={row:i,col:1,frames:2,fps:K.fps.walk,loop:true,seq:[0,1]};anims['action_'+d]={row:i,col:3,frames:1,fps:K.fps.action,loop:false,seq:[0]};});
  var o={format:'fc-creature/1',kind:S.kind,species:c.sp,look:normCreature(kit,c),frame:{w:S.size,h:S.size},
    sheet:{w:S.size*4,h:S.size*4,cols:4,rows:4,colsLayout:K.cols,rowsLayout:K.rows},anims:anims,
    layers:creatureStack(kit,c).map(function(l){return {part:l.cat,id:l.id,palette:l.palette};})};
  if(S.rider)o.rider=S.rider;
  return o;
}
/* deterministic PNG: RGBA8, filter 0, zlib stored blocks (no compression) => byte-identical everywhere */
var CRCT=null;function crc32(bytes,start,end){if(!CRCT){CRCT=new Uint32Array(256);for(var n=0;n<256;n++){var c=n;for(var k=0;k<8;k++)c=c&1?0xEDB88320^(c>>>1):c>>>1;CRCT[n]=c>>>0;}}
  var c=0xFFFFFFFF;for(var i=start;i<end;i++)c=CRCT[(c^bytes[i])&255]^(c>>>8);return (c^0xFFFFFFFF)>>>0;}
function encodePNG(rgba,W,H){
  var raw=new Uint8Array((W*4+1)*H);for(var y=0;y<H;y++){raw[y*(W*4+1)]=0;raw.set(rgba.subarray(y*W*4,(y+1)*W*4),y*(W*4+1)+1);}
  var nb=Math.ceil(raw.length/65535)||1,z=new Uint8Array(2+raw.length+nb*5+4),p=0;z[p++]=0x78;z[p++]=0x01;
  for(var b=0;b<nb;b++){var s=b*65535,len=Math.min(65535,raw.length-s);z[p++]=(b===nb-1)?1:0;z[p++]=len&255;z[p++]=len>>8;z[p++]=(~len)&255;z[p++]=((~len)>>8)&255;z.set(raw.subarray(s,s+len),p);p+=len;}
  var a=1,bb=0;for(var i=0;i<raw.length;i++){a=(a+raw[i])%65521;bb=(bb+a)%65521;}var ad=((bb<<16)|a)>>>0;z[p++]=ad>>>24;z[p++]=(ad>>>16)&255;z[p++]=(ad>>>8)&255;z[p++]=ad&255;
  var chunks=[];function chunk(type,data){var c=new Uint8Array(12+data.length),L=data.length;c[0]=L>>>24;c[1]=(L>>>16)&255;c[2]=(L>>>8)&255;c[3]=L&255;for(var i=0;i<4;i++)c[4+i]=type.charCodeAt(i);c.set(data,8);var cr=crc32(c,4,8+L);c[8+L]=cr>>>24;c[9+L]=(cr>>>16)&255;c[10+L]=(cr>>>8)&255;c[11+L]=cr&255;chunks.push(c);}
  var ih=new Uint8Array(13);ih[0]=W>>>24;ih[1]=(W>>>16)&255;ih[2]=(W>>>8)&255;ih[3]=W&255;ih[4]=H>>>24;ih[5]=(H>>>16)&255;ih[6]=(H>>>8)&255;ih[7]=H&255;ih[8]=8;ih[9]=6;
  chunk('IHDR',ih);chunk('IDAT',z);chunk('IEND',new Uint8Array(0));
  var sig=[137,80,78,71,13,10,26,10],tot=8;chunks.forEach(function(c){tot+=c.length;});var out=new Uint8Array(tot);out.set(sig,0);var o=8;chunks.forEach(function(c){out.set(c,o);o+=c.length;});return out;
}
function exportJSON(kit,look){
  var anims={},dirs=['down','up','left','right'];
  dirs.forEach(function(d,i){anims['walk_'+d]={row:i,col:0,frames:3,fps:kit.fps.walk,loop:true,seq:[0,1,2,1]};});
  dirs.forEach(function(d,i){anims['idle_'+d]={row:4,col:i,frames:1,fps:kit.fps.idle,loop:true,seq:[0]};});
  dirs.forEach(function(d,i){anims['action_'+d]={row:5,col:i,frames:1,fps:kit.fps.action,loop:false,seq:[0]};});
  return {format:'fc-sprite/1',look:normLook(look),frame:{w:kit.frame[0],h:kit.frame[1]},
    sheet:{w:kit.frame[0]*kit.cols,h:kit.frame[1]*kit.rows,cols:kit.cols,rows:kit.rows,rowsLayout:kit.rowsLayout},
    anims:anims,slots:SLOTS,
    layers:layerStack(kit,look).map(function(l){return {slot:l.slot,id:l.id,palette:l.palette};})};
}
/* v1 shape stays when nothing v2 is set (so the code is FCL1); hair/pet/mount make it v2 */
function normLook(look){
  var o={v:1,body:look.body==='B'?'B':'A',skin:look.skin,hairc:look.hairc,wear:(look.wear||[]).map(function(w){return [w[0],w[1]||null];})};
  var g=o.body==='B'?'female':'male',dflt={male:'short',female:'ponytail'}[g];
  if(look.hair&&look.hair!==dflt)o.hair=look.hair;
  if(look.pet&&look.pet.sp)o.pet=normCreature(null,look.pet);
  if(look.mount&&look.mount.sp)o.mount=normCreature(null,look.mount);
  if(o.hair||o.pet||o.mount)o.v=2;
  return o;
}
function b64urlEncode(str){var b=typeof btoa!=='undefined'?btoa(unescape(encodeURIComponent(str))):Buffer.from(str,'utf8').toString('base64');return b.replace(/\+/g,'-').replace(/\//g,'_').replace(/=+$/,'');}
function b64urlDecode(s){s=s.replace(/-/g,'+').replace(/_/g,'/');while(s.length%4)s+='=';return typeof atob!=='undefined'?decodeURIComponent(escape(atob(s))):Buffer.from(s,'base64').toString('utf8');}
function lookCode(look){var n=normLook(look);return (n.v===2?'FCL2.':'FCL1.')+b64urlEncode(JSON.stringify(n));}
function parseCode(code){code=code.trim();if(code.indexOf('FCL1.')!==0&&code.indexOf('FCL2.')!==0)throw new Error('not an FCL1/FCL2 code');return JSON.parse(b64urlDecode(code.slice(5)));}
return {SLOTS:SLOTS,CATS:CATS,layerStack:layerStack,compose:compose,composeStack:composeStack,creatureStack:creatureStack,composeCreature:composeCreature,creatureSize:creatureSize,exportCreatureJSON:exportCreatureJSON,encodePNG:encodePNG,exportJSON:exportJSON,lookCode:lookCode,parseCode:parseCode,normLook:normLook};
})();
if(typeof module!=='undefined')module.exports=FC;
