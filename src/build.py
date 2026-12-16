"""Build the full lexicon from the training split, encode, verify, score."""
import lang,json,sys
from lang import *
lang.VOW=VOW='aeiouë';HUSH=['sh','ch','j'];ONS=build_onsets('yw');FR=frames(ONS)
SYL=[(o,v,n,h) for o,v in FR for n in(0,1) for h in(0,1)]+[(o,v,n,h) for o in HUSH for v in VOW for n in(0,1) for h in(0,1)]
ACC=dict(zip('aeiouë','áéíóúế'))
def spell(s): o,v,n,h=s;return o+(ACC[v] if h else v)+('n' if n else '')
def word(S):
    """spell a word; an apostrophe keeps a nasal vowel apart from a following y or w (chën'yu, not chë-nyu)"""
    return ''.join(spell(s)+("'" if s[2] and i+1<len(S) and S[i+1][0][0] in 'yw' else '') for i,s in enumerate(S))
RES=[(x,'ë',0,0) for x in HUSH]   # sh=reserved, j=number goes on, ch=last digits
OPEN=[(o,v,n,h) for o in HUSH for v in VOW for n in(0,1) for h in(0,1) if (o,v,n,h) not in RES]
P2O={'P':'p','B':'b','T':'t','D':'d','K':'k','G':'g','F':'f','V':'v','S':'s','Z':'z','M':'m','N':'n','NG':'n','L':'l','R':'r','HH':'h','Y':'y','W':'w','SH':'sy','ZH':'zy','CH':'ty','JH':'dy','TH':'t','DH':'d'}
P2V={'AA':'a','AE':'a','AH':'ë','AO':'o','AW':'a','AY':'a','EH':'e','ER':'ë','EY':'e','IH':'i','IY':'i','OW':'o','OY':'o','UH':'u','UW':'u'}
VD={'a':'aëoeiu','e':'eiëaou','i':'ieëuao','o':'ouaëei','u':'uoëiea','ë':'ëaeoui'}
CL=['pb','td','kg','fv','sz','mn','lr','yw','h']
def cdist(a,b):
    if a==b:return 0
    x=abs(len(a)-len(b))*1.5 if a[0]==b[0] else 0
    if x:return x
    if a[0]==b[0]:return 2
    for c in CL:
        if a[0] in c and b[0] in c:return 2+.5*(len(a)+len(b)-2)
    return 5+.7*(len(a)+len(b)-2)
def hints(w,cmu):
    p=cmu.get(w)
    if not p: return 't','a','a'
    vs=[i for i,x in enumerate(p) if x[-1].isdigit()] or [0]
    k=next((i for i in vs if p[i][-1]=='1'),vs[0]);v=P2V.get(p[k][:2],'a')
    cs=[P2O[x] for x in p[:k] if x in P2O] or [P2O[x] for x in p[k+1:] if x in P2O] or ['h']
    o=cs[0]
    if len(cs)>1 and cs[-1] in 'yw' and cs[0] in PLAIN: o=cs[0]+cs[-1]
    rest=[P2V.get(p[i][:2],'a') for i in vs if i!=k]
    return o,v,(rest or [v])[0]
def assign(cnt,cmu,name=None):
    G=groups(cnt);rank={}
    def order(o,v):
        if (o,v) not in rank: rank[o,v]=sorted(FR,key=lambda f:cdist(o,f[0])+1.1*VD[v].index(f[1]))
        return rank[o,v]
    class Slots:
        def __init__(s): s.free={f:[0,1,2,3] for f in FR};s.n=len(FR)*4
        def take(s,f,need,force=False):
            fr=s.free[f]
            if need==4: ok=[0,1,2,3] if len(fr)==4 else None
            elif need==2: ok=next((p for p in([0,1],[2,3]) if all(c in fr for c in p)),None)
            else:
                # singles: fill half-used pairs first
                ok=[next((c for c in fr if (c^1) not in fr),fr[0])] if fr else None
            if ok is None: return None
            for c in ok: fr.remove(c)
            s.n-=need;return ok
    lex={};mono=Slots();two={o:Slots() for o in OPEN};dead={1:False,2:False,4:False};three=0;gone={(q,n):False for q in OPEN for n in(1,2,4)}
    OPS={v:sorted(OPEN,key=lambda q:(VD[v].index(q[1]),q[2]+q[3],q[0])) for v in VOW}
    def fit(S,fs,need):
        for f in fs:
            t=S.take(f,need)
            if t is not None: return f,t
    def place(need,o,v,v2):
        fs=order(o,v)
        if not dead[need]:
            r=fit(mono,fs,need)
            if r: return ((),)+r
            for n in(1,2,4):
                if n>=need: dead[n]=True   # nothing this size fits any more
        ops=[q for q in OPS[v2] if not gone[q,need]]
        for q in ops[:12]:
            r=fit(two[q],fs[:14],need)
            if r: return ((q,),)+r
        for q in ops:
            r=fit(two[q],fs,need)
            if r: return ((q,),)+r
            for n in(1,2,4):
                if n>=need: gone[q,n]=True
    two['sh','i',0,0].free['r','u'].remove(0);two['sh','i',0,0].n-=1   # one two-syllable slot kept empty on purpose
    for d,x,need,n in G:
        r=place(need,*hints(x,cmu))
        if r is None:
            a,m=divmod(three,len(OPEN)*len(FR));b,c=divmod(m,len(FR));three+=1
            r=((OPEN[a],OPEN[b]),FR[c],[0,1,2,3])
        lex[x]=r
    return lex
def enc(lex,x,c):
    op,(o,v),cells=lex[x]
    c=cells[c]   # KeyError/IndexError = a missing inflection, must never happen
    return op+((o,v)+CELLS[c],)
if __name__=='__main__':
    cmu=load_cmu();A=pickle.load(open('data/parsed.pkl','rb'));T=pickle.load(open('data/parsed_tat.pkl','rb'))
    def cnt(S): return C.Counter(x for o in stream(S) for x in o)
    def words(lex,c):
        w=C.Counter();oov=0;extra={}
        for (x,k),n in c.items():
            if x in lex and k<len(lex[x][2]): w[enc(lex,x,k)]+=n
            else:
                oov+=n;i=extra.setdefault(x,len(extra));a,b=divmod(i,len(FR));q,a=divmod(a,len(OPEN))
                w[(OPEN[-1-q],OPEN[-1-a],FR[b]+CELLS[k])]+=n
        return w,oov/sum(c.values())
    def eng(S):
        f=C.Counter(f for s in S for f,l,t in s if t[:3]!='NNP');w=C.Counter()
        for x,n in f.items():
            y=x in cmu and not PUNCT.match(x) and syllabify(cmu[x])
            if y: w[y]+=n
        return w
    import time;t0=time.time();P=lambda *a:print(round(time.time()-t0),*a,file=sys.stderr,flush=True)
    ca,ct=cnt(A),cnt(T);ea,et=eng(A),eng(T);R={};P('counted')
    lex=assign(ca+ct,cmu)
    P('lexicon',len(lex));forms=C.defaultdict(set)
    for x in lex:
        for k in range(len(lex[x][2])): forms[enc(lex,x,k)].add(x)
    assert all(len(v)==1 for v in forms.values()),'collision'
    for nm,c,e in(('news',ca,ea),('everyday',ct,et),('pooled',ca+ct,ea+et)):
        w,_=words(lex,c);R[nm]=dict(ID=ID(w),eng=ID(e),ratio=nsyl(w)/nsyl(e),spw=nsyl(w)/sum(w.values()))
    P('scored')
    # held out: lexicon from 80 %, scored on the unseen 20 %
    S=A+T;random.seed(7);random.shuffle(S);k=len(S)*4//5
    lx=assign(cnt(S[:k]),cmu);w,oov=words(lx,cnt(S[k:]));e=eng(S[k:])
    R['heldout']=dict(ID=ID(w),eng=ID(e),ratio=nsyl(w)/nsyl(e),oov=oov)
    w,_=words(lex,ca+ct);R['inventory']=len(SYL);R['used_syllables']=len({s for x in w for s in x});N=nsyl(w)
    R['segments_per_syll']=sum(n*(len(s[0] if s[0] not in HUSH else 'x')+1) for x,n in w.items() for s in x)/N
    R['glide_share']=sum(n*(s[0] not in HUSH and len(s[0])==2) for x,n in w.items() for s in x)/N
    e=ea+et;R['eng_segments_per_syll']=sum(n*len(s.split('.')) for x,n in e.items() for s in x)/nsyl(e)
    tl=C.Counter()
    for x,n in w.items(): tl[len(x)]+=n
    R['token_len']={k:v/sum(w.values()) for k,v in tl.items()};R['roots']=len(lex);R['roots_len']=dict(C.Counter(len(v[0])+1 for v in lex.values()));R['tokens']=sum(w.values())
    print(json.dumps(R,indent=1));json.dump(R,open('results.json','w'),indent=1)
    pickle.dump((lex,ca+ct),open('data/lex.pkl','wb'))
    al=ca+ct;top=sorted(lex,key=lambda x:-sum(al[x,k] for k in range(4)))
    print(' '.join(f"{x}={''.join(map(spell,enc(lex,x,0)))}" for x in top[:220]))

    # ---- seal: exhaustive single-slip test ----
    from seal import val
    S_=set(SYL);mods=['','y','w','l','r'];cons=PLAIN+['y','w'];bad=tot=0
    def split(o): return (o,'') if o in HUSH or o in cons else (o[0],o[1:])
    for s in SYL:
        c,m=split(s[0])
        near=[(c2+m,)+s[1:] for c2 in cons+HUSH]+[(c+m2,)+s[1:] for m2 in mods]+[(s[0],v)+s[2:] for v in VOW]+[s[:2]+(1-s[2],s[3]),s[:3]+(1-s[3],)]
        for t in near:
            if t in S_ and t!=s: tot+=1;bad+=val(t)==val(s)
    r_=random.Random(3);anyb=sum(val(a)==val(b) for a,b in((r_.choice(SYL),r_.choice(SYL)) for _ in range(200000)) if a!=b)/200000
    print('seal: single slips',tot,'missed',bad,'| arbitrary syllable swaps missed',round(anyb,4));R['seal']=[tot,bad,anyb];json.dump(R,open('results.json','w'),indent=1)
    with open('kwatantre-lexicon.tsv','w') as f:
        print('root\tcount\tbase\thigh(plural/past/more)\tnasal(done/most)\tnasal-high(-ing)',file=f)
        for x in top: print(x,sum(al[x,k] for k in range(4)),*[''.join(map(spell,enc(lex,x,k))) for k in range(len(lex[x][2]))],sep='\t',file=f)
    with open('kwatantre-coded-counts.tsv','w') as f:
        for x,n in w.items(): print('.'.join(map(spell,x)),n,sep='\t',file=f)
    with open('english-coded-counts.tsv','w') as f:
        for x,n in e.items(): print('|'.join(x),n,sep='\t',file=f)
