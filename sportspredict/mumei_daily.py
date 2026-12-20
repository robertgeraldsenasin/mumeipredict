# Mumei daily pass helper. Usage: copy mumei_calc.py to /tmp/an/calcv4.py, then
# python3 -I mumei_daily.py <list_markets file> <list_predictions file> <market odds json: {match name: [away%, home%, total|null]}> <now ISO>
# Writes /tmp/an/new_daily.json (batches for unforecast matches) and /tmp/an/ups_daily.json (updates of 3+ within 36h).
import sys,json,collections; sys.path.insert(0,'/tmp/an')
import calcv4 as C
from statistics import NormalDist
N=NormalDist()
def load(p):
    f=json.load(open(p)); t=f[0]['text'] if isinstance(f,list) and 'text' in f[0] else None
    d=json.loads(t) if t else f
    return d['items'] if isinstance(d,dict) else d
ms=load(sys.argv[1]); preds=load(sys.argv[2]); MK=json.load(open(sys.argv[3])); now=sys.argv[4]; ALL=len(sys.argv)>5 and sys.argv[5]=='all'
P={p['market_id']:p for p in preds}
def qtype(q):
    q=q.lower()
    for k,t in [('double-double','Q2'),('bench','Q3'),('turnover','Q4'),('foul','Q5'),('lead','Q6'),('1st quarter','Q7'),('30+','Q8'),('three','Q9'),('losing','Q10')]:
        if k in q: return t
    return 'Q1'
g=collections.defaultdict(dict); T={}
for m in ms:
    nm=m['match']['name']
    if nm in T and T[nm]!=m['match']['opening_time']: nm+='#2'
    if nm+'#2' in T: pass
    g[nm][qtype(m['question'])]=(m['id'],P.get(m['id'])); T[nm]=m['match']['opening_time']
W=C.SHRINK_WEIGHT;B=C.BASE_RATES
new_batches={}; ups=[]
from datetime import datetime,timedelta
nowd=datetime.fromisoformat(now.replace('Z','+00:00'))
for name in sorted(g,key=lambda n:T[n]):
    q=g[name]; h,a=name.split('#')[0].split(' vs '); tip=datetime.fromisoformat(T[name].replace('Z','+00:00'))
    if tip-nowd<timedelta(minutes=25): print('skip near tip',name); continue
    mk=MK.get(name)
    rm,rh,ra=C.game_from_ratings(h,a); rtot=rh+ra
    if mk: p1=mk[1]/(mk[0]+mk[1]); m=12*N.inv_cdf(p1); tot=mk[2] or rtot
    else: m=rm; p1=N.cdf(m/12); tot=rtot
    b,tv,f=C.team_gaps(h,a); fd=f-C.FOUL_LATE_PER_PT*m+getattr(C,'FOUL_HOME_ADJ',0)
    calc={'Q1':min(.85,max(.15,p1)),'Q2':0.52,
     'Q3':W['Q3']*C.p_count_gt(b,C.SIGMA_BENCH)+(1-W['Q3'])*B['Q3']/100,
     'Q4':W['Q4']*C.p_count_gt(tv+getattr(C,'TOV_HOME_ADJ',0),C.SIGMA_TOV)+(1-W['Q4'])*B['Q4']/100,
     'Q5':C.q5_from_margin(m),  # v5: market-margin model
     'Q6':W['Q6']*C.q6_both_lead(m)+(1-W['Q6'])*B['Q6']/100,
     'Q7':0.6*C.q7_both_25((tot+m)/8,(tot-m)/8)+0.4*C.BASE_RATES.get('Q7',47)/100,
     'Q8':min(.65,max(.45,0.55+0.003*(tot-226)))}
    calc.update(C.player_blend(h,a,p1))  # v5.1: Q2/Q9/Q10 player-model blend
    out={}
    for k,v in calc.items():
        v=C.pct(C.stretch(k,v) if hasattr(C,'stretch') else v); lo,hi=C.Q_CAPS.get(k,(3,97)); out[k]=min(hi,max(lo,v))
    if all(q[k][1] is None for k in q):
        new_batches[name]=[{'market_id':q[k][0],'lobby_id':'14e606a7-0334-4992-b9e0-5b0f9e49cdf9','probability':out[k]} for k in q]
        print('NEW',T[name][5:16],name,out)
    elif tip-nowd<timedelta(hours=36) or ALL:
        refresh=['Q1','Q2','Q5','Q6','Q9','Q10']+(['Q7','Q8'] if mk and mk[2] else [])
        ch=[]
        for k in refresh:
            old=q[k][1]['probability']
            if abs(out[k]-old)>=3: ups.append([q[k][1]['id'],out[k],name,k,old]); ch.append(f'{k}:{old}->{out[k]}')
        print('REF',T[name][5:16],name,' '.join(ch))
json.dump(new_batches,open('/tmp/an/new_daily.json','w')); json.dump(ups,open('/tmp/an/ups_daily.json','w'))
print(len(new_batches),'new matches',len(ups),'updates')
