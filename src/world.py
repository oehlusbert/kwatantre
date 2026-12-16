"""Core roots shaped by 21 languages at once. Density is untouched: only labels move."""
import csv,collections as C,math,random,json,pickle,sys
import lang,build
from build import *
NEL=dict(cmn='Mandarin',hin='Hindi',spa='Spanish',eng='English',arb='Arabic',ben='Bengali',por='Portuguese',rus='Russian',jpn='Japanese',deu='German',fra='French',tur='Turkish',tam='Tamil',kor='Korean',pes='Persian')
WO=['Swahili','Hausa','Indonesian','Vietnamese','Thai','ImbaburaQuechua']
CM={}
for k,g in {'p':'pɸ','b':'bɓ','t':'tʈθ','d':'dɖðɗ','k':'kqc','g':'ɡgɢɠ','f':'f','v':'vʋβ','s':'sʂɕʃ','z':'zʐʑʒ','m':'m','n':'nɲŋɳ','l':'lɭʎɫɬ','r':'rɾɹʁɽʀɻ','h':'hħɦxχɣʔʕ','y':'j','w':'wɥɰ'}.items():
    for c in g: CM[c]=k
VM={}
for k,g in {'a':'aɑæɐʌɒ','e':'eɛøœ','i':'iɪyɨ','o':'oɔɤ','u':'uʊɯʉ','ë':'əɜɘ'}.items():
    for c in g: VM[c]=k
def segs(s):
    cs=[];vs=[]
    for x in s.split():
        x=x.split('/')[-1]
        for ch in x:
            if ch in VM: vs.append(VM[ch]);break
            if ch in CM: cs.append(('t' if x[:2] in('ts','tʃ','tɕ','tʂ') else 'd' if x[:2] in('dʒ','dʑ','dz') else CM[ch]));break
    return cs,vs
def load():
    W=C.defaultdict(lambda:C.defaultdict(list))   # concepticon gloss -> language -> forms
    P={r['ID']:r for r in csv.DictReader(open('data/nel/parameters.csv',encoding='utf8'))};eng=C.defaultdict(set)
    for r in csv.DictReader(open('data/nel/forms.csv',encoding='utf8')):
        if r['Language_ID'] in NEL:
            p=P[r['Parameter_ID']];g=p['Concepticon_Gloss'] or p['Name'];eng[p['Name'].strip('"').lower()].add(g);W[g][NEL[r['Language_ID']]].append(segs(r['Segments']))
    P={r['ID']:r for r in csv.DictReader(open('data/wold/parameters.csv',encoding='utf8'))}
    for r in csv.DictReader(open('data/wold/forms.csv',encoding='utf8')):
        if r['Language_ID'] in WO:
            p=P[r['Parameter_ID']];g=p.get('Concepticon_Gloss') or p['Name'];n=p['Name'].lower()
            for a in('the ','to '): n=n[len(a):] if n.startswith(a) else n
            import re;n=re.sub(r'\(.*?\)','',n).strip();eng[n].add(g);W[g][r['Language_ID'].replace('ImbaburaQuechua','Quechua')].append(segs(r['Segments']))
    return W,eng
REL={}
for c in CL:
    for a in c:
        for b in c: REL[a,b]=.5
def sim1(form,o,v):
    cs,vs=form;s=0
    for i,c in enumerate(cs[:3]): s=max(s,(1 if c==o[0] else REL.get((c,o[0]),0))*(1,.6,.45)[i])
    t=0
    for i,x in enumerate(vs[:2]): t=max(t,(1 if x==v else 0)*(1,.6)[i])
    return .65*s+.35*t
def sim(forms,o,v): return max(sim1(f,o,v) for f in forms)
if __name__=='__main__':
    W,eng=load();lex,al=pickle.load(open('data/lex.pkl','rb'));LA=sorted({l for g in W.values() for l in g});print(len(LA),LA)
    tot=lambda x:sum(al[x,k] for k in range(4))
    con={}
    for x in lex:
        gs=eng.get(x) or eng.get({'i':'i'}.get(x,x))
        if gs:
            m=C.defaultdict(list)
            for g in gs:
                for l,f in W[g].items(): m[l]+=f
            if len(m)>=8: con[x]=m
    print('world-built roots',len(con),'of which one-syllable',sum(not lex[x][0] for x in con),'share of root tokens',round(sum(map(tot,con))/sum(al.values()),3))
    # candidate table
    tab={x:{f:{l:sim(m[l],*f) for l in m} for f in FR} for x,m in con.items()}
    def fairness(L):
        s=C.defaultdict(float);w=C.defaultdict(float)
        for x in con:
            f=L[x][1];q=math.sqrt(tot(x))
            for l,v in tab[x][f].items(): s[l]+=q*v;w[l]+=q
        return {l:s[l]/w[l] for l in LA}
    new={};weight={l:1.0 for l in LA}
    def reassign(roots,slots):
        """slots: multiset of (opener,frame,cells) released by these roots, grouped by size"""
        free=C.defaultdict(list)
        for x in roots: free[len(lex[x][2])].append(lex[x])
        for n in free:
            ro=[x for x in roots if len(lex[x][2])==n];a=sorted([x for x in ro if x in con],key=lambda x:-tot(x));b=[x for x in ro if x not in con]
            by=C.defaultdict(list)
            for s in free[n]: by[s[1]].append(s)
            for x in a:
                best=max((f for f in by if by[f]),key=lambda f:sum(weight[l]*v for l,v in tab[x][f].items())/sum(weight[l] for l in tab[x][f])-.06*(len(f[0])-1))
                new[x]=by[best].pop()
                for l,v in tab[x][best].items(): weight[l]*=math.exp(-.12*(v-.45))
                z=sum(weight.values())/len(LA)
                for l in LA: weight[l]/=z
            cmu_=cmu
            for x in sorted(b,key=lambda x:-tot(x)):
                o,v,_=hints(x,cmu_);c=[f for f in by if by[f]] if len(b)<1500 else None
                if c is None: new[x]=None;continue
                new[x]=by[min(c,key=lambda f:cdist(o,f[0])+1.1*VD[v].index(f[1]))].pop()
            left=[s for q in by.values() for s in q];miss=[x for x in b if new[x] is None]
            if miss:
                taken=C.Counter((s[0],s[1],tuple(s[2])) for s in left);keep=[x for x in miss if taken[(lex[x][0],lex[x][1],tuple(lex[x][2]))]]
                for x in keep: k=(lex[x][0],lex[x][1],tuple(lex[x][2]));new[x]=lex[x];taken[k]-=1
                rest=list(taken.elements())
                for x,s in zip([x for x in miss if x not in set(keep)],rest): new[x]=(s[0],s[1],list(s[2]))
    cmu=load_cmu();reassign([x for x in lex if not lex[x][0]],None);reassign([x for x in lex if lex[x][0]],None)
    assert set(new)==set(lex)
    fo=C.Counter(enc(new,x,k) for x in new for k in range(len(new[x][2])));assert max(fo.values())==1
    def score(L):
        w=C.Counter()
        for (x,k),n in al.items(): w[enc(L,x,k)]+=n
        return ID(w),nsyl(w)
    a,b=score(lex),score(new);print('density before',a,'after',b)
    fa,fb=fairness(lex),fairness(new);r=random.Random(1);sh=list(con);perm=dict(zip(sh,r.sample([lex[x] for x in sh],len(sh))));fr=fairness({**lex,**perm})
    for l in sorted(LA,key=lambda l:-fa[l]): print(f'{l:12s} english-shaped {fa[l]:.2f}  world-shaped {fb[l]:.2f}  random {fr[l]:.2f}')
    json.dump(dict(before=fa,after=fb,random=fr,n=len(con),ID=[a,b],mono=sum(not lex[x][0] for x in con),share=sum(map(tot,con))/sum(al.values())),open('world.json','w'),indent=1)
    pickle.dump((new,al),open('data/lex_world.pkl','wb'));pickle.dump(list(con),open('data/con.pkl','wb'))
    for x in 'i you we love not water sun moon hand eye eat go see big good one two name human mother fire'.split(): print(x,''.join(map(spell,enc(new,x,0))),end='  ')
