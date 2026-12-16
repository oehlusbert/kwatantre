import lang,json;from lang import *
lang.VOW='aeiouë';lang.HUSH=['sh','ch','j']
A=pickle.load(open('data/parsed.pkl','rb'));T=pickle.load(open('data/parsed_tat.pkl','rb'));S=A+T
def sc(c,frames_,cells,hush):
    M=frames_*cells;O=hush-3;cap=[M,O*M,10**9];L={};l=0
    for _,x,need,__ in groups(c):
        need=min(need,cells)
        while cap[l]<need:l+=1
        cap[l]-=need;L[x]=l+1
    n=sum(c.values());H=-sum(v/n*math.log2(v/n) for v in c.values());a=sum(v*L[x] for (x,_),v in c.items())/n
    return round(H/a,3),round(n*a/11640992,3)
full=C.Counter(x for o in stream(S) for x in o);F=len(frames(build_onsets()));R={}
keep=C.Counter(x for o in stream(S,()) for x in o)
def iso(articles):
    c=C.Counter()
    for s in segments(S):
        for x in s:
            if x=='the' and not articles: continue
            c[x,0]+=1
    return c
R['English-style grammar, same sounds']=sc(iso(1),F,4,72)
R['+ articles dropped']=sc(iso(0),F,4,72)
R['+ inflection stacked into pitch and nasality']=sc(keep,F,4,72)
R['+ present "be", "do" and "that" dropped = Kwatantre']=sc(full,F,4,72)
for k,v in R.items(): print(k,v)
lang.VOW='aeiou';f5=len(frames(build_onsets()));R['5 vowels']=sc(full,f5,4,60);lang.VOW='aeiouë'
R['no clusters']=sc(full,F-12*6,4,72);print(R['5 vowels'],R['no clusters'],F,f5)
json.dump(R,open('ablation.json','w'),indent=1)
