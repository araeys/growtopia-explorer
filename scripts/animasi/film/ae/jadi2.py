"""builds the project with few comps (gabung.py) step by step inside the listening After Effects. python -X utf8 ae/jadi2.py out.aep   (LANJUT=adegan3: go on from there in the open project)"""
import os,sys,json,subprocess,time; AK=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(AK)
out=os.path.abspath(sys.argv[1]).replace('\\','/'); w=time.time(); lanjut=os.environ.get('LANJUT'); S={c['n']:1 for c in json.load(open('_cache/ae/data2/set.json',encoding='utf8'))}
if not lanjut: open('ae/uji/jadi.log','w').close()
def kerja(j,maks=580):
    json.dump(dict(j,data='data2'),open('ae/uji/jadi.json','w')); a=os.path.getsize('ae/uji/jadi.log'); r=subprocess.run(['bash','ae/jalan.sh','jadi.jsx',str(maks)],capture_output=True); q=open('ae/uji/jadi.log','rb').read()[a:].decode('utf8','replace').replace('\r',''); print(round(time.time()-w),q.replace('\n',' | '),flush=True)
    if 'BERES' not in q: sys.exit('berhenti '+r.stdout.decode('utf8','replace')[-400:])
L=['orang']+[f'adegan{i+1}' for i in range(5)]
if lanjut: L=L[L.index(lanjut):]
else: kerja(dict(mulai=1,set=S))
for s in L: kerja(dict(shot=[s]))
kerja(dict(master=1,simpan=out)); kerja(dict(cek=1))
