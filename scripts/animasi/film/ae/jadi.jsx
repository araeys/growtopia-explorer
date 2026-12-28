// one step of the real project: uji/jadi.json = {mulai, set:[names], shot:[names], master, simpan, render:[[comp,frame,name]]}. The project stays open between the steps
(function(){
var D=$.global.AEDIR,J,B,i,j,t0=new Date().getTime(),f=new File(D+'uji/jadi.log'); f.encoding='UTF-8'; f.open('a'); function L(s){f.writeln(s);} function S(){return ((new Date().getTime()-t0)/1000).toFixed(1);}
try{
 var g=new File(D+'uji/jadi.json'); g.open('r'); J=eval('('+g.read()+')'); g.close();
 var DD=D+'../_cache/ae/'+(J.data||'data')+'/';
 if(J.mulai){ $.evalFile(new File(D+'bangun.jsx')); B=$.global.BA; app.project.close(CloseOptions.DO_NOT_SAVE_CHANGES); app.newProject(); app.project.bitsPerChannel=32; B.ROOT=D+'../../ae/(Footage)/'; B.INFO=B.baca(D+'../_cache/ae/info.json'); B.folder('MASTER'); B.folder(J.data?'ADEGAN':'SHOT'); B.folder('KARAKTER'); B.folder('SET'); B.folder('PARTIKEL'); B.folder('FOOTAGE'); var s=B.baca(DD+'set.json'); for(i=0;i<s.length;i++) if(J.set[s[i].n]) B.buat(s[i]); L('set '+S()); }
 B=$.global.BA;
 if(J.shot) for(i=0;i<J.shot.length;i++){ var h=B.baca(DD+J.shot[i]+'.json'); for(j=0;j<h.length;j++) B.buat(h[j]); app.purge(PurgeTarget.UNDO_CACHES); L(J.shot[i]+' '+S()); }
 if(J.master){ B.buat(B.baca(DD+'master.json')[0]); L('master '+S()); }
 if(J.simpan){ app.project.save(new File(J.simpan)); L('simpan '+S()); }
 if(J.render&&J.render.length){ var q=app.project.renderQueue; for(i=0;i<J.render.length;i++) B.render(B.comp[J.render[i][0]],J.render[i][1],D+'uji/'+J.render[i][2]); q.render(); while(q.numItems) q.item(1).remove(); app.purge(PurgeTarget.ALL_CACHES); L('render '+S()); }
 if(J.cek){ var er=[],nl=0,c,l,n; var cek=function(p,n){ for(var i=1;i<=p.numProperties;i++){var q=p.property(i); if(q.propertyType==PropertyType.PROPERTY){ try{ if(q.canSetExpression&&q.expression!=''&&q.expressionError!='') er.push(n+' / '+q.name+': '+q.expressionError.replace(/\s+/g,' ').substr(0,200)); }catch(e){} } else cek(q,n);} }; for(n in B.comp){c=B.comp[n]; for(i=1;i<=c.numLayers;i++){l=c.layer(i); nl++; cek(l,n+' / '+l.name);}} L('layer '+nl+' error ekspresi '+er.length+' '+S()); for(i=0;i<Math.min(8,er.length);i++) L(er[i]); }
 L('BERES '+S());
}catch(e){L('ERR '+e.toString()+' line '+e.line+' '+e.fileName);} f.close();
})();
