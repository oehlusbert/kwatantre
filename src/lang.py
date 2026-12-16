"""The language: syllables, grammar, lexicon allocation, scoring."""
from core import *
import random
VOW='aeiou'
# (nasal,high) cells
CELLS=[(0,0),(0,1),(1,0),(1,1)]
CELL={'+PL':1,'+PAST':1,'+MORE':1,'+DONE':2,'+MOST':2,'+ING':3}
PLAIN='p b t d k g f v s z m n l r h'.split()
HUSH='sh zh ch j'.split()
# bare vowels (20) never occur in words: reserved for the optional seal
GL_Y='py by ky gy fy vy my ny ly'.split()
GL_W='pw bw tw dw kw gw fw vw sw mw nw lw'.split()
CLU='pl bl kl gl fl pr br tr dr kr gr fr'.split()
def build_onsets(*_): return PLAIN+['y','w']+GL_Y+GL_W+CLU
def legal(o,v): return not((o.endswith('y') and v=='i') or (o.endswith('w') and v=='u'))
def frames(ons): return [(o,v) for o in ons for v in VOW if legal(o,v)]
ALL=frozenset('copula that do'.split())
CLOSED=set('IN DT CC PRP PRP$ MD WDT WP WRB EX UH'.split())
CLOSEDW=set('in on at for with from by as to of that this these those and or but if not than then so when while who what which how why where he she it they we i you me him her us them his its our your their my all some any no will would can could may might must shall should'.split())
def clause(toks,drop=ALL):
    """[(form,lemma,tag)] -> list of segments of [root,cell]; None-tokens split segments"""
    segs=[];cur=[];carry=0
    for i,(f,l,t) in enumerate(toks):
        u=unit(f,l,t)
        if u is None:
            if cur: segs.append(cur)
            cur=[];carry=0;continue
        if not u or u==['the']: continue
        # infinitive 'to' goes, unless it carries meaning (have to, ought to, used to) or is stranded
        if t=='TO' and any(x[2]=='VB' for x in toks[i+1:i+3]) and not(cur and cur[-1][0] in('have','ought','use')): continue
        r=u[0];c=CELL.get(u[1],0) if len(u)>1 and t not in CLOSED and r not in CLOSEDW else 0
        if r=='+OF' and 'poss' in drop or r=='of' and t=='IN' and 'of' in drop: continue
        if r=='that' and t=='IN' and 'that' in drop: continue
        if r=='be' and c==0 and t in('VBP','VBZ') and 'copula' in drop: continue
        if r=='do' and 'do' in drop and t in('VBP','VBZ','VBD'):
            nx=[x[2] for x in toks[i+1:i+5]]
            if 'VB' in nx: carry=c;continue
        if t=='VB' and carry: c=carry;carry=0
        cur.append((r,c))
    if cur: segs.append(cur)
    return segs
def stream(sents,drop=ALL):
    for s in sents: yield from clause(s,drop)
def groups(cnt):
    """root -> cells it needs. 1 = bare word, 2 = pitch pair, 4 = full table"""
    r=C.defaultdict(lambda:[0,0,0,0])
    for (x,c),n in cnt.items(): r[x][c]+=n
    g=[]
    for x,n in r.items():
        t=sum(n);need=4 if n[2]+n[3] else 2 if n[1] else 1
        g.append((t/need,x,need,n))
    g.sort(reverse=True);return g
def allocate(cnt,ons):
    """returns length (1,2,3) per root"""
    nfr=len(frames(ons));M=nfr*4;O=len(HUSH)*20;cap=[M,O*M,10**9];L={};lvl=0
    for d,x,need,n in groups(cnt):
        while cap[lvl]<need: lvl+=1
        cap[lvl]-=need;L[x]=lvl+1
    return L,M,O
if __name__=='__main__':
    A=pickle.load(open('data/parsed.pkl','rb'));T=pickle.load(open('data/parsed_tat.pkl','rb'));cmu=load_cmu()
    def eng(S,names=False):
        w=C.Counter(y for s in S for f,l,t in s if not t.startswith('NNP') and not PUNCT.match(f) and f in cmu for y in[syllabify(cmu[f])] if y);return ID(w),nsyl(w),w
    for nm,S in(('news',A),('everyday',T)):
        e,ne,_=eng(S);print(nm,'ENG ID',round(e,3),'syll',ne)
        for drop in((),('copula',),('copula','of'),ALL):
            c=C.Counter(x for o in stream(S,drop) for x in o);n=sum(c.values());H=-sum(v/n*math.log2(v/n) for v in c.values())
            for gl in('y','yw'):
                L,M,O=allocate(c,build_onsets(gl));l=sum(v*L[x] for (x,_),v in c.items())/n
                print('  drop',len(drop),'S',M+O,'glides',gl,'H',round(H,2),'L',round(l,3),'ID',round(H/l,3),'syll vs ENG',round(n*l/ne,3),'mono',sum(v==1 for v in L.values()),flush=True)
