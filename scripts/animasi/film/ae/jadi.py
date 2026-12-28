"""builds the whole project step by step inside the listening After Effects. python -X utf8 ae/jadi.py out.aep [shots...]"""
import os,sys,json,subprocess,time; AK=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(AK); sys.path.insert(0,AK)
import adegan as F
out=os.path.abspath(sys.argv[1]).replace('\\','/'); A=sys.argv[2:] or [n for n,_,_ in F.CUT]; perlu={}
for s in A:
    for c in json.load(open(f'_cache/ae/data/{s}.json',encoding='utf8')):
        for l in c['L']:
            if l['t']=='c': perlu[l['src']]=1
w=time.time(); lanjut=os.environ.get('LANJUT')                                  # LANJUT=S27b: go on from that shot in the open project
if not lanjut: open('ae/uji/jadi.log','w').close()
def kerja(j,maks=600):
    json.dump(j,open('ae/uji/jadi.json','w')); a=os.path.getsize('ae/uji/jadi.log'); subprocess.run(['bash','ae/jalan.sh','jadi.jsx',str(maks)],capture_output=True); q=open('ae/uji/jadi.log','rb').read()[a:].decode('utf8','replace').replace('\r',''); print(round(time.time()-w),q.replace('\n',' | '),flush=True)
    if 'BERES' not in q: sys.exit('berhenti')
if lanjut: A=A[A.index(lanjut):]
else: kerja(dict(mulai=1,set=perlu))
for i in range(0,len(A),3): kerja(dict(shot=A[i:i+3]))
kerja(dict(master=1,simpan=out)); kerja(dict(cek=1))
