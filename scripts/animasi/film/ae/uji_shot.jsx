(function(){
var D=$.global.AEDIR,f=new File(D+'uji/uji_shot.log'); f.encoding='UTF-8'; f.open('w'); function L(s){f.writeln(s);} var B;
try{
 $.evalFile(new File(D+'bangun.jsx')); B=$.global.BA; var A=B.baca(D+'uji/uji_shot.json'),t0=new Date().getTime();
 app.beginUndoGroup('x'); app.project.close(CloseOptions.DO_NOT_SAVE_CHANGES); app.newProject(); app.project.bitsPerChannel=A.bpc||32; B.ROOT=D+'../../ae/(Footage)/'; B.INFO=B.baca(D+'../_cache/ae/info.json');
 var S=B.baca(D+'../_cache/ae/data/set.json'),i,j,perlu={},H=[]; for(i=0;i<A.shot.length;i++){H.push(B.baca(D+'../_cache/ae/data/'+A.shot[i]+'.json')); for(j=0;j<H[i].length;j++) for(var k=0;k<H[i][j].L.length;k++) if(H[i][j].L[k].t=='c') perlu[H[i][j].L[k].src]=1;}
 for(i=0;i<S.length;i++) if(perlu[S[i].n]) B.buat(S[i]); L('set '+(new Date().getTime()-t0)/1000);
 for(i=0;i<H.length;i++){ for(j=0;j<H[i].length;j++){ var t1=new Date().getTime(); B.buat(H[i][j]); L(H[i][j].n+' '+H[i][j].L.length+' layer '+(new Date().getTime()-t1)/1000+' s'); } }
 B.buat(B.baca(D+'../_cache/ae/data/master.json')[0]); app.endUndoGroup(); app.project.save(new File(D+'uji/uji_shot.aep')); L('jadi '+(new Date().getTime()-t0)/1000);
 for(i=0;i<A.render.length;i++) B.render(B.comp[A.render[i][0]],A.render[i][1],D+'uji/'+(A.render[i][2]||'r_'+A.render[i][0].replace(/ /g,'_')+'_'+A.render[i][1])); t0=new Date().getTime(); if(A.render.length) app.project.renderQueue.render(); L('render '+(new Date().getTime()-t0)/1000);
 var er=[],c,l; function cek(p,n){ for(var i=1;i<=p.numProperties;i++){var q=p.property(i); if(q.propertyType==PropertyType.PROPERTY){ try{ if(q.canSetExpression&&q.expression!=''&&q.expressionError!='') er.push(n+' / '+q.name+': '+q.expressionError.replace(/\s+/g,' ').substr(0,200)); }catch(e){} } else cek(q,n);} }
 for(var n in B.comp){c=B.comp[n]; for(i=1;i<=c.numLayers;i++){l=c.layer(i); cek(l,n+' / '+l.name);}} L('error ekspresi '+er.length); for(i=0;i<Math.min(8,er.length);i++) L(er[i]);
 L('SELESAI');
}catch(e){L('ERR '+e.toString()+' line '+e.line+' '+e.fileName);} f.close();
})();
