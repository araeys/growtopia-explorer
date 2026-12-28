// builds After Effects comps from the descriptions that susun.py writes. ES3.
$.global.BA=(function(){
var T='ADBE Transform Group',P='ADBE Effect Parade',MO='ADBE Material Options Group',LO='ADBE Light Options Group',CO='ADBE Camera Options Group',FPS=60;
var A={foot:{},comp:{},fold:{},INFO:null,ROOT:'',log:[]};
function L(s){A.log.push(s);}
function baca(p){var f=new File(p); f.encoding='UTF-8'; if(!f.open('r')) throw new Error('tidak bisa buka '+p); var s=f.read(); f.close(); return eval('('+s+')');}
A.baca=baca;
function folder(n,par){var k=(par?par.name+'/':'')+n; if(!A.fold[k]){A.fold[k]=app.project.items.addFolder(n); if(par) A.fold[k].parentFolder=par;} return A.fold[k];}
A.folder=folder;
function gambar(n){
 if(A.foot[n]) return A.foot[n]; var i=A.INFO[n]; if(!i||!i.p) throw new Error('gambar tidak ada: '+n);
 var io=new ImportOptions(new File(A.ROOT+i.p)); if(i.n>1) io.sequence=true; var it=app.project.importFile(io); it.name=n; it.mainSource.alphaMode=AlphaMode.STRAIGHT; if(i.n>1) it.mainSource.conformFrameRate=1;
 var a=i.p.split('/'); it.parentFolder=folder({karakter:'gambar karakter','set':'gambar set',partikel:'gambar partikel',makhluk:'gambar monster & Shadow',cahaya:'gambar cahaya'}[a[0]]||a[0],folder('FOOTAGE')); A.foot[n]=it; return it;
}
// ---- keyframes
var HOLD=KeyframeInterpolationType.HOLD,BEZ=KeyframeInterpolationType.BEZIER,LIN=KeyframeInterpolationType.LINEAR;
function ease(s){return new KeyframeEase(s,100/3);}
function isi(p,d){
 if(d===undefined||d===null) return;
 if(d.k===undefined&&d.h===undefined){ p.setValue(d); return; }
 var t=[],v=[],i,j,K=d.k||d.h,V=PropertyValueType,satu=p.propertyValueType==V.COLOR||p.propertyValueType==V.TwoD_SPATIAL||p.propertyValueType==V.ThreeD_SPATIAL; // colours and places have one speed for all numbers
  for(i=0;i<K.length;i++){t.push(K[i][0]/FPS); v.push(K[i][1]);} p.setValuesAtTimes(t,v); var ke=function(i){return p.numKeys==t.length?i+1:p.nearestKeyIndex(t[i]);}; // time remap already has keys of its own: count past them
 if(d.h){for(i=0;i<t.length;i++) p.setInterpolationTypeAtKey(ke(i),HOLD,HOLD); return;}
 for(i=0;i<K.length;i++){ var a=K[i][2],b=K[i][3],x=[],y=[]; if(a instanceof Array&&satu){x=[ease(0)]; y=[ease(0)];} else if(a instanceof Array){for(j=0;j<a.length;j++){x.push(ease(a[j])); y.push(ease(b[j]));}} else {x=[ease(a)]; y=[ease(b)];} p.setInterpolationTypeAtKey(ke(i),BEZ,BEZ); p.setTemporalContinuousAtKey(ke(i),false); p.setTemporalEaseAtKey(ke(i),x,y); if(K[i][4]) p.setInterpolationTypeAtKey(ke(i),BEZ,HOLD); } // the 5th number: hold until the next key (a cut)
}
function gerak(d){return d!==null&&typeof d=='object'&&(d.k!==undefined||d.h!==undefined);}
function posisi(tr,d,d3){ // d: [x,y(,z)], each a number or keyframes
 var p=tr.property('ADBE Position'),g=false,i; for(i=0;i<d.length;i++) g=g||gerak(d[i]);
 if(!g){p.setValue(d); return;} p.dimensionsSeparated=true; for(i=0;i<d.length;i++) isi(tr.property('ADBE Position_'+i),d[i]);
}
function jangkar(tr,d){ if(gerak(d)){isi(tr.property('ADBE Anchor Point'),d); return;} var g=false,i; for(i=0;i<d.length;i++) g=g||gerak(d[i]); var p=tr.property('ADBE Anchor Point'); if(!g){p.setValue(d); return;}
 var q=gerak(d[0])?d[0]:d[1],t=[],v=[]; for(i=0;i<q.h.length;i++){t.push(q.h[i][0]/FPS); v.push([gerak(d[0])?d[0].h[i][1]:d[0],gerak(d[1])&&d[1].h[i]?d[1].h[i][1]:(gerak(d[1])?d[1].h[0][1]:d[1]),0]);} p.setValuesAtTimes(t,v); for(i=1;i<=t.length;i++) p.setInterpolationTypeAtKey(i,HOLD,HOLD);}
function efek(l,e){var x=l.property(P).addProperty(e.m),i; if(e.n) x.name=e.n; for(var k in e.v) isi(x.property(parseInt(k,10)),e.v[k]); if(e.cari) for(k in e.cari){ for(i=1;i<=x.numProperties;i++) if(x.property(i).name==k){isi(x.property(i),e.cari[k]); break;} if(i>x.numProperties) throw new Error('tidak ada '+k); } return x;}
function suara(n){ if(A.foot[n]) return A.foot[n]; var it=app.project.importFile(new ImportOptions(new File(A.ROOT+'audio/'+n))); it.parentFolder=folder('audio',folder('FOOTAGE')); A.foot[n]=it; return it; }
function elips(l,e){var m=l.property('ADBE Mask Parade').addProperty('ADBE Mask Atom'),h=new Shape(),k=.5523,rx=e[0],ry=e[1]; h.vertices=[[960,540-ry],[960+rx,540],[960,540+ry],[960-rx,540]]; h.outTangents=[[rx*k,0],[0,ry*k],[-rx*k,0],[0,-ry*k]]; h.inTangents=[[-rx*k,0],[0,-ry*k],[rx*k,0],[0,ry*k]]; h.closed=true; m.property('ADBE Mask Shape').setValue(h); m.maskMode=MaskMode.SUBTRACT; m.property('ADBE Mask Feather').setValue([e[2],e[3]]);}
function bahan(l,m){ if(!l.threeDLayer) return; var o=l.property(MO); function s(n,v){try{o.property(n).setValue(v);}catch(e){}}
 s('ADBE Ambient Coefficient',100); s('ADBE Diffuse Coefficient',100); s('ADBE Specular Coefficient',0); s('ADBE Casts Shadows',0); if(m=='monster') s('ADBE Diffuse Coefficient',45); if(m=='tokoh') s('ADBE Diffuse Coefficient',50); if(m=='gelap'){s('ADBE Ambient Coefficient',30); s('ADBE Diffuse Coefficient',10);} if(m=='nyala'){s('ADBE Accepts Lights',0); s('ADBE Accepts Shadows',0);} else s('ADBE Accepts Shadows',m=='set'?1:0); }
function solid(c,d,f){var l=c.layers.addSolid(d.col||[0,0,0],d.n,d.w||1920,d.h||1080,1,f/FPS); try{l.source.parentFolder=folder('SOLID',folder('FOOTAGE'));}catch(e){} return l;}
// ---- one comp
A.buat=function(d){
 var c=app.project.items.addComp(d.n,d.w,d.h,1,d.f/FPS,FPS),i,N={},Y=[]; c.renderer='ADBE Advanced 3d'; c.parentFolder=folder(d.fold||'LAIN'); c.bgColor=d.bg||[0,0,0]; A.comp[d.n]=c;
 if(d.mb){c.shutterAngle=d.mb; c.shutterPhase=-d.mb/2; c.motionBlur=true;}
 for(i=0;i<d.L.length;i++){ var q=d.L[i],l;
  if(q.t=='f') l=c.layers.add(gambar(q.src)); else if(q.t=='c') l=c.layers.add(A.comp[q.src]); else if(q.t=='null'){l=c.layers.addNull(d.f/FPS); try{l.source.parentFolder=folder('SOLID',folder('FOOTAGE'));}catch(e){}} else if(q.t=='solid'||q.t=='adj'){l=solid(c,q,d.f); if(q.t=='adj') l.adjustmentLayer=true;} else if(q.t=='garis') l=c.layers.addShape(); else if(q.t=='kamera'){l=c.layers.addCamera(q.n,[0,0]); l.autoOrient=AutoOrientType.NO_AUTO_ORIENT;} else if(q.t=='lampu'){l=c.layers.addLight(q.n,[0,0]); l.lightType=q.jenis=='ambient'?LightType.AMBIENT:LightType.POINT;} else if(q.t=='audio') l=c.layers.add(suara(q.file)); else throw new Error('jenis '+q.t);
  l.name=q.n; N[q.n]=l; Y.push(l); if(q.d3) l.threeDLayer=true; if(q.tutup) l.collapseTransformation=true; if(q.mode=='add') l.blendingMode=BlendingMode.ADD; if(q.ket) l.comment=q.ket;
  if(q.shy) l.shy=true; if(q.mati) l.enabled=false; if(q.mb||q.t=='c'||q.t=='f') try{l.motionBlur=!!d.utama;}catch(e){} if(q.label!==undefined) l.label=q.label;
 }
 for(i=0;i<d.L.length;i++) if(d.L[i].par){ if(!N[d.L[i].par]) throw new Error(d.n+': induk '+d.L[i].par+' tidak ada'); Y[i].setParentWithJump(N[d.L[i].par]); }
 for(i=0;i<d.L.length;i++){ try{ hiasi(c,d,d.L[i],Y[i]); }catch(e){ throw new Error(d.n+' / '+d.L[i].n+': '+e.toString()+' baris '+e.line); } }
 if(d.tanda) for(i=0;i<d.tanda.length;i++) c.markerProperty.setValueAtTime(d.tanda[i][0]/FPS,new MarkerValue(d.tanda[i][1]));
 c.hideShyLayers=true; return c;
};
function hiasi(c,d,q,l){
 var tr=l.property(T),k,x,i,o; l.startTime=(q.mulai||0)/FPS; if(q.elips) elips(l,q.elips); if(q.penanda) for(i=0;i<q.penanda.length;i++) l.property('ADBE Marker').setValueAtTime(q.penanda[i][0],new MarkerValue(q.penanda[i][1])); if(q.t=='audio') return; if(l.source&&l.source.mainSource&&q.tm===undefined&&q.extm===undefined&&q.t!='c') l.outPoint=c.duration;
 if(q.t=='lampu'){ if(q.jenis!='ambient') posisi(tr,q.p,true); o=l.property(LO); isi(o.property('ADBE Light Color'),gerak(q.col)?q.col:[q.col[0],q.col[1],q.col[2],1]); isi(o.property('ADBE Light Intensity'),q.i); if(q.exi) o.property('ADBE Light Intensity').expression=q.exi; if(q.jk){o.property('ADBE Light Falloff Type').setValue(2); o.property('ADBE Light Falloff Start').setValue(0); isi(o.property('ADBE Light Falloff Distance'),q.jk);} if(q.bay){o.property('ADBE Casts Shadows').setValue(1); o.property('ADBE Light Shadow Darkness').setValue(q.bay); o.property('ADBE Light Shadow Diffusion').setValue(q.lembut||8);} rentang(q,l); return; }
 if(q.t=='kamera'){ posisi(tr,q.p,true); isi(tr.property('ADBE Rotate X'),q.rx); isi(tr.property('ADBE Rotate Z'),q.r); o=l.property(CO); isi(o.property('ADBE Camera Zoom'),q.zoom); o.property('ADBE Camera Depth of Field').setValue(0); if(q.ex.rx) tr.property('ADBE Rotate X').expression=q.ex.rx; if(q.ex.r) tr.property('ADBE Rotate Z').expression=q.ex.r; if(q.ex.zoom) o.property('ADBE Camera Zoom').expression=q.ex.zoom; return; }
 if(q.t=='garis'){ var g=l.property('ADBE Root Vectors Group').addProperty('ADBE Vector Group'); g.name='jejak'; var v=g.property('ADBE Vectors Group'); var ph=v.addProperty('ADBE Vector Shape - Group'); var sh=new Shape(),I=[],O=[]; for(i=0;i<q.titik.length;i++){I.push([0,0]);O.push([0,0]);} sh.vertices=q.titik; sh.inTangents=I; sh.outTangents=O; sh.closed=false; ph.property('ADBE Vector Shape').setValue(sh);
  var tm=v.addProperty('ADBE Vector Filter - Trim'); isi(tm.property('ADBE Vector Trim End'),q.ujung); var st=v.addProperty('ADBE Vector Graphic - Stroke'); st.property('ADBE Vector Stroke Color').setValue(q.col); st.property('ADBE Vector Stroke Width').setValue(q.tebal); st.property('ADBE Vector Stroke Line Cap').setValue(2); st.property('ADBE Vector Stroke Line Join').setValue(2); }
 if(q.tm!==undefined||q.extm!==undefined){ var J=A.INFO[q.src].n; l.timeRemapEnabled=true; var r=l.property('ADBE Time Remapping'); if(q.extm!==undefined){ while(r.numKeys>1) r.removeKey(r.numKeys); r.expression=q.extm; } else { var tt=q.tm; if(!gerak(tt)) tt={h:[[0,tt]]}; else if(tt.k){ var k2={k:[]}; for(i=0;i<tt.k.length;i++){var z=tt.k[i].slice(0); if(z[4]&&z[1]===Math.floor(z[1])) z[1]+=.5; k2.k.push(z);} tt=k2; } var ada=function(t){for(var i=0;i<(tt.k||tt.h).length;i++) if(Math.abs((tt.k||tt.h)[i][0]-t*FPS)<.1) return true; return false;}; if(tt.h){var h2={h:[]}; for(i=0;i<tt.h.length;i++) h2.h.push([tt.h[i][0],(tt.h[i][1]===Math.floor(tt.h[i][1])?tt.h[i][1]+.5:tt.h[i][1])]); tt=h2;} isi(r,tt); for(i=r.numKeys;i>=1;i--) if(!ada(r.keyTime(i))) r.removeKey(i); } l.outPoint=c.duration; }
 if(q.a) gerak(q.a)||((l.threeDLayer||q.a.length>2)&&gerak2(q.a))?jangkar(tr,q.a):tr.property('ADBE Anchor Point').setValue(q.a);
 if(q.p) posisi(tr,q.p,l.threeDLayer);
 if(q.s!==undefined) isi(tr.property('ADBE Scale'),tiga(q.s,tr.property('ADBE Scale')));
 if(q.rx!==undefined) isi(tr.property('ADBE Rotate X'),q.rx); if(q.ry!==undefined) isi(tr.property('ADBE Rotate Y'),q.ry); if(q.r!==undefined) isi(tr.property('ADBE Rotate Z'),q.r); if(q.op!==undefined) isi(tr.property('ADBE Opacity'),q.op);
 bahan(l,q.mat); if(q.bay&&l.threeDLayer) l.property(MO).property('ADBE Casts Shadows').setValue(1);
 if(q.slider) for(i=0;i<q.slider.length;i++){ x=l.property(P).addProperty('ADBE Slider Control'); x.name=q.slider[i][0]; isi(l.property(P).property(q.slider[i][0]).property(1),q.slider[i][1]); }
 if(q.fx) for(i=0;i<q.fx.length;i++) efek(l,q.fx[i]);
 if(q.redup!==undefined&&q.redup!==0){ x=l.property(P).addProperty('ADBE Exposure2'); x.name='sisi jauh lebih gelap'; x.property(22).setValue(1); isi(x.property(3),q.redup); }
 if(q.warp) lengkung(l,q);
 if(q.bez){ x=l.property(P).addProperty('ADBE BEZMESH'); x.name='tangkai mata'; for(i=0;i<12;i++) x.property(i+1).expression=q.bez[i]; }
 if(q.hadap) l.autoOrient=AutoOrientType.CAMERA_OR_POINT_OF_INTEREST;
 if(q.hadapY!==undefined){ x=l.property(P).addProperty('ADBE Slider Control'); x.name='Putar dari kamera'; isi(l.property(P).property('Putar dari kamera').property(1),q.hadapY); tr.property('ADBE Orientation').expression='k=thisComp.layer("RIG KAMERA").transform;q=transform;[0,radiansToDegrees(Math.atan2(q.position[0]-k.position[0],q.position[2]-k.position[2]))+effect("Putar dari kamera")(1),0]'; }
 if(q.layar){ tr.property('ADBE Orientation').expression='[0,thisComp.layer("RIG KAMERA").transform.yRotation,0]'; tr.property('ADBE Rotate X').expression='thisComp.layer("KAMERA").transform.xRotation*'+(q.layar===1?1:(1-q.layar)).toFixed(3); tr.property('ADBE Rotate Z').expression='value+thisComp.layer("KAMERA").transform.zRotation'+(q.layar===1?'':'*'+(1-q.layar).toFixed(3)); }
 if(q.ex){ var MP={p:'ADBE Position',s:'ADBE Scale',op:'ADBE Opacity',ry:'ADBE Rotate Y',rx:'ADBE Rotate X',r:'ADBE Rotate Z'}; for(k in q.ex) tr.property(MP[k]).expression=q.ex[k]; }
 rentang(q,l);
}
function gerak2(a){for(var i=0;i<a.length;i++) if(gerak(a[i])) return true; return false;}
function rentang(q,l){ if(q['in']!==undefined){ l.inPoint=q['in']/FPS; l.outPoint=q.out/FPS; } }
function tiga(d,p){ var n=p.value.length; function f(v){v=v.slice(0); while(v.length<n) v.push(v===null?0:100); return v.slice(0,n);} if(!gerak(d)) return f(d); var o={k:[]},K=d.k; for(var i=0;i<K.length;i++){ var a=K[i][2].slice(0),b=K[i][3].slice(0); while(a.length<n){a.push(0);b.push(0);} o.k.push([K[i][0],f(K[i][1]),a.slice(0,n),b.slice(0,n),K[i][4]]); } return o; }
function lengkung(l,q){ // hair: one slider bends it
 var W=l.source.width,H=l.source.height,w=q.warp,E=l.property(P),n=q.ayun!==undefined?'effect("Ayunan rambut")(1)':'thisComp.layer("rambut").effect("Ayunan rambut")(1)'; if(q.ayun!==undefined){ var x=E.addProperty('ADBE Slider Control'); x.name='Ayunan rambut'; isi(E.property('Ayunan rambut').property(1),q.ayun); }
 var b=E.addProperty('ADBE BEZMESH'); b.name='lengkung rambut'; var V=[[0,0,0],[W/3,0,0],[2*W/3,0,0],[W,0,0],[W,H/3,1],[W,2*H/3,2],[W,H,3],[2*W/3,H,3],[W/3,H,3],[0,H,3],[0,2*H/3,2],[0,H/3,1]]; for(var i=0;i<12;i++) b.property(i+1).expression='['+V[i][0].toFixed(2)+'+'+n+'*('+w[V[i][2]]+'),'+V[i][1].toFixed(2)+']';
}
A.render=function(c,fr,out){ var rq=app.project.renderQueue.items.add(c); rq.timeSpanStart=fr/FPS; rq.timeSpanDuration=1/FPS; var om=rq.outputModule(1); om.applyTemplate('TIFF Sequence with Alpha'); om.file=new File(out+'_[#####].tif'); return rq; };
return A;
})();
