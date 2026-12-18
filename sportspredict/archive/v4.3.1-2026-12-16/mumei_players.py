# Mumei player model (v4.3, Dec 15). Season per-game table in players.csv (basketball-reference, Dec 13).
# Backtest on 30 graded games: the raw levels are NOT reliable (no game-day injury data; Q9 raw is far too low),
# so use only injury_delta(): the change in Q2/Q8/Q9/Q10 when named players are ruled out, at half weight.
import csv,math,json,collections,sys
from statistics import NormalDist
N=NormalDist()
AB={'ATL':'Atlanta','BOS':'Boston','BRK':'Brooklyn','CHO':'Charlotte','CHI':'Chicago','CLE':'Cleveland','DAL':'Dallas','DEN':'Denver','DET':'Detroit','GSW':'Golden State','HOU':'Houston','IND':'Indiana','LAC':'LA Clippers','LAL':'LA Lakers','MEM':'Memphis','MIA':'Miami','MIL':'Milwaukee','MIN':'Minnesota','NOP':'New Orleans','NYK':'New York','OKC':'Oklahoma City','ORL':'Orlando','PHI':'Philadelphia','PHO':'Phoenix','POR':'Portland','SAC':'Sacramento','SAS':'San Antonio','TOR':'Toronto','UTA':'Utah','WAS':'Washington'}
P=collections.defaultdict(list)
for r in csv.DictReader(open(''+__import__('os').path.join(__import__('os').path.dirname(__file__),'players.csv')+'')):
    r={k:(v if k in('Player','Team') else float(v)) for k,v in r.items()}; P[AB[r['Team']]].append(r)
TG=26
def avail(r,out=()):
    if r['Player'] in out: return 0
    return min(1,r['G']/(0.75*TG))
def p_ge(mu,sd,th): return 1-N.cdf((th-0.5-mu)/sd)
def sd_pts(mu): return 0.30*mu+2.5
def pois_ge(l,k):
    return 1-sum(math.exp(-l)*l**i/math.factorial(i) for i in range(k))
def team_probs(t,out=(),mu_adj=0.0):
    res=[]
    for r in P[t]:
        a=avail(r,out)
        if a==0: continue
        mu=r['PTS']+mu_adj
        p30=p_ge(mu,sd_pts(mu),30); p25=p_ge(mu,sd_pts(mu),25)
        # 3s: negative binomial-ish: poisson with lambda, inflate variance by mixing lambda*{0.7,1,1.3}
        l=r['3P']; p5=sum(pois_ge(l*f,5) for f in (0.7,1,1.3))/3
        # DD: P(pts>=10)*max(P(reb>=10),P(ast>=10))
        pp=p_ge(r['PTS'],sd_pts(r['PTS']),10)
        pr=p_ge(r['TRB'],0.35*r['TRB']+1.5,10); pa=p_ge(r['AST'],0.35*r['AST']+1.5,10)
        pdd=pp*(1-(1-pr)*(1-pa))
        res.append(dict(n=r['Player'],a=a,p30=a*p30,p25=a*p25,p5=a*p5,pdd=a*pdd))
    return res
def any_of(ps): 
    q=1
    for p in ps: q*=1-p
    return 1-q
def atleast2(ps):
    p0=1;
    for p in ps: p0*=1-p
    p1=sum(p*math.prod(1-x for j,x in enumerate(ps) if j!=i) for i,p in enumerate(ps))
    return 1-p0-p1
def raw(h,a,p_home,h_out=(),a_out=()):
    H=team_probs(h,h_out); A=team_probs(a,a_out)
    q8=any_of([x['p30'] for x in H+A])
    q9=any_of([x['p5'] for x in H+A])
    q2=atleast2([x['pdd'] for x in H+A])
    Hl=team_probs(h,h_out,-1.5); Al=team_probs(a,a_out,-1.5)
    q10=(1-p_home)*any_of([x['p25'] for x in Hl])+p_home*any_of([x['p25'] for x in Al])
    return dict(Q2=q2,Q8=q8,Q9=q9,Q10=q10)
def injury_delta(h, a, p_home, h_out=(), a_out=(), weight=0.5):
    """h, a: city keys as in mumei_calc.key(). Returns points to add to Q2/Q8/Q9/Q10."""
    base = raw(h, a, p_home); new = raw(h, a, p_home, h_out, a_out)
    return {k: round(weight * 100 * (new[k] - base[k])) for k in ('Q8', 'Q9')}  # v4.3.1: Q2/Q10 deltas dropped (cost 31 RBP on Dec 15)
