// keeps one After Effects window listening: a job is a .jsx path written in uji/job.txt. jalan.sh starts it through uji/mulai.jsx, which says where this folder is ($.global.AEDIR)
$.global.PUNYAKU=1; app.exitAfterLaunchAndEval=false;
$.global.dengar=function(){
 var j=new File($.global.AEDIR+'uji/job.txt'); if(!j.exists) return;
 j.open('r'); var p=j.read().replace(/\s+$/,''); j.close(); j.remove();
 var L=new File($.global.AEDIR+'uji/server.log'); L.encoding='UTF-8'; L.open('a'); L.writeln('mulai '+p); L.close(); var m='SELESAI_JOB';
 app.beginSuppressDialogs();
 try{ $.evalFile(new File(p)); }catch(e){ m='ERR_JOB '+e.toString()+' line '+e.line+' '+e.fileName; }
 app.endSuppressDialogs(false);
 L.open('a'); L.writeln(m); L.close();
};
(function(){ if(app.project && (app.project.file||app.project.numItems>0)) return; var L=new File($.global.AEDIR+'uji/server.log'); L.open('w'); L.writeln('siap '+app.version); L.close(); app.scheduleTask('$.global.dengar()',400,true); })();
