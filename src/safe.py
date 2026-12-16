from collections import defaultdict
"""Rule 3: no dangerous opposites one slip apart. Swaps equal-class roots, so density is untouched."""
import pickle,json,random
from build import *
lex,al=pickle.load(open('data/lex_world.pkl','rb'));con=set(pickle.load(open('data/con.pkl','rb')))
PAIRS=[p.split('/') for p in '''allow/forbid accept/refuse agree/disagree yes/no not/now always/never before/after left/right up/down on/off in/out open/close start/stop go/stop go/stay come/go give/take buy/sell push/pull live/die life/death alive/dead safe/dangerous safe/unsafe help/harm help/hurt friend/enemy love/hate true/false right/wrong good/bad more/less all/none all/some everything/nothing everyone/nobody with/without can/cannot must/may should/must here/there this/that i/you my/your mine/yours we/they he/she hot/cold high/low fast/slow early/late first/last near/far big/small full/empty win/lose find/lose remember/forget know/think know/guess sick/healthy medicine/poison eat/drink food/poison water/fire north/south east/west day/night today/tomorrow yesterday/tomorrow one/two two/three three/four four/five five/six six/seven seven/eight eight/nine nine/ten hundred/thousand thousand/million million/billion above/below inside/outside enter/leave keep/throw hold/release lock/unlock increase/decrease add/remove war/peace attack/defend guilty/innocent legal/illegal possible/impossible mother/father son/daughter brother/sister man/woman wife/husband child/adult pay/owe borrow/lend arrive/leave raise/lower cause/prevent save/kill trust/doubt human/machine doctor/patient'''.split()]
PAIRS=[p for p in PAIRS if p[0] in lex and p[1] in lex]
def split(o): return (o,'') if o in PLAIN+['y','w']+HUSH else (o[0],o[1:])
def d1(a,b): (c,m),(e,q)=split(a[0]),split(b[0]);return (c!=e)+(m!=q)+(a[1]!=b[1])+(a[2]!=b[2])+(a[3]!=b[3])
def dist(L,x,y):
    a,b=enc(L,x,0),enc(L,y,0)
    return 9 if len(a)!=len(b) else sum(map(d1,a,b))   # different lengths need an inserted or lost syllable
def rep(L):
    D=[dist(L,*p) for p in PAIRS];return sum(x<=1 for x in D),sum(x==2 for x in D),sum(x<3 for x in D),sorted([(x,'/'.join(p)) for x,p in zip(D,PAIRS) if x<3])
print(len(PAIRS),'pairs; before: one slip / two slips / <3:',rep(lex))
T=json.load(open('data/texts.json'));keep=set(w.strip('^~') for k in T for r in T[k] for w in r[2].split())|{w for w,_,_ in json.load(open('data/core.json'))}
import world
W_,eng_=world.load();MM={}
for x in con:
    m=defaultdict(list)
    for g in eng_.get(x) or []:
        for l,f in W_[g].items(): m[l]+=f
    MM[x]=m
fam=lambda x,f:sum(world.sim(q,*f) for q in MM[x].values())/len(MM[x]) if x in con else .2
tot=lambda x:sum(al[x,k] for k in range(4));r=random.Random(4);L=dict(lex);part={}
for a,b in PAIRS: part.setdefault(a,set()).add(b);part.setdefault(b,set()).add(a)
moved=[]
for a,b in PAIRS:
    if dist(L,a,b)>=3: continue
    for x in sorted((a,b),key=lambda q:(q in keep,q in con)):
        cl=lambda y:(len(L[y][0]),len(L[y][2]))
        c=[y for y in L if y!=x and cl(y)==cl(x) and y not in keep and y not in part and ((y in con)==(x in con))]
        c=sorted(r.sample(c,min(600,len(c))),key=lambda y:-(math.sqrt(tot(x))*(fam(x,L[y][1])-fam(x,L[x][1]))+math.sqrt(tot(y))*(fam(y,L[x][1])-fam(y,L[y][1]))));ok=False
        for y in c:
            L[x],L[y]=L[y],L[x]
            if all(dist(L,x,z)>=3 for z in part[x]): ok=True;break
            L[x],L[y]=L[y],L[x]
        if ok: moved.append((x,y));break
print('after:',rep(L),'moved',len(moved),moved)
def sc(L):
    w=C.Counter()
    for (x,k),n in al.items(): w[enc(L,x,k)]+=n
    return ID(w),w
(i0,_),(i1,w)=sc(lex),sc(L);f=lambda s:(1 if s[0] in HUSH else len(s[0]))+1;print('density',i0,i1,'sounds/syll',sum(n*f(s) for x,n in w.items() for s in x)/nsyl(w))
assert max(C.Counter(enc(L,x,k) for x in L for k in range(len(L[x][2]))).values())==1
rnd=[];xs=[x for x in lex if len(lex[x][0])==0][:400]
pickle.dump((L,al),open('data/lex_safe.pkl','wb'));json.dump(dict(n=len(PAIRS),before=rep(lex)[:3],after=rep(L)[:3],moved=len(moved),pairs=['/'.join(p) for p in PAIRS]),open('safe.json','w'))
for x in 'yes no allow forbid before after left right stop go human machine'.split(): print(x,word(enc(L,x,0)),end=' ')

LA=sorted({l for m in MM.values() for l in m});R={}
for l in LA:
    a=b=0
    for x in con:
        if l in MM[x]: q=math.sqrt(tot(x));a+=q*world.sim(MM[x][l],*L[x][1]);b+=q
    R[l]=a/b
print('\nfairness after safety: min',round(min(R.values()),3),'max',round(max(R.values()),3));w=json.load(open('world.json'));w['after']=R;json.dump(w,open('world_safe.json','w'),indent=1)
