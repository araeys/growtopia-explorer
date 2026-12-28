#!/bin/bash
# coba.sh out.png SHOT:frame ...   builds the shots in After Effects, renders those frames through the MASTER look, puts film and AE side by side
cd "$(dirname "$0")/.."; out=$1; shift; S=$(for a in "$@"; do echo ${a%%:*}; done | awk '!x[$0]++'); python -X utf8 ae/susun.py $S | cut -c1-260 || exit 1
python -X utf8 - "$@" <<'P'
import sys,json,pickle
S=list(dict.fromkeys(a.split(':')[0] for a in sys.argv[1:])); N={s:pickle.load(open(f'_cache/ae/{s}.pkl','rb'))['n0'] for s in S}; f0=min(N.values()); json.dump(dict(shot=S,render=[['MASTER - HOLD ON',N[s]-f0+int(f),f'r_{s}_{f}'] for s,f in(a.split(':') for a in sys.argv[1:])]),open('ae/uji/uji_shot.json','w'))
P
rm -f ae/uji/r_*.tif; bash ae/jalan.sh uji_shot.jsx ${LAMA:-100} | tail -1; cat ae/uji/uji_shot.log; python -X utf8 ae/banding.py $out "$@"
