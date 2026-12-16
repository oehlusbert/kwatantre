import csv,json,random,math,collections as C,pickle,sys
import lang,build;from build import *
from seal import val
OUT={}
# 1 ---------- PHOIBLE: how common is each Kwatantre sound
I=C.defaultdict(set);own=C.defaultdict(set)
for r in csv.DictReader(open('data/phoible/p.csv',encoding='utf8')):
    i=r['InventoryID'];own[r['Glottocode']].add(i);p=r['Phoneme'];I[i].add(p)
    if r['SegmentClass']=='tone': I[i].add('TONE')
    if r['SegmentClass']=='vowel' and chr(0x303) in p: I[i].add('NASAL')
A=dict(p=['p','pʰ'],b=['b','ɓ'],t=['t','t̪','tʰ','t̪ʰ','t̺'],d=['d','d̪','ɗ','d̺'],k=['k','kʰ'],g=['ɡ'],f=['f','ɸ'],v=['v','ʋ','β'],s=['s','s̪','s̺'],z=['z','z̪','z̺'],m=['m'],n=['n','n̪','n̺'],l=['l','l̪','ɭ','l̺'],r=['r','ɾ','ɹ','ɻ','ʁ','r̪','ɽ','ɾ̪'],h=['h','ɦ','x','χ','ħ'],y=['j'],w=['w','ʋ','ɥ'],sh=['ʃ','ɕ','ʂ'],ch=['t̠ʃ','t̠ʃʰ','tɕ','tɕʰ','ʈʂ','ʈʂʰ'],j=['d̠ʒ','dʑ','ɖʐ'],a=['a','ɑ','æ','ɐ','aː','ɑː'],e=['e','ɛ','e̞','eː','ɛː'],i=['i','iː'],o=['o','ɔ','o̞','oː','ɔː'],u=['u','uː','ʊ','ɯ'],ë=['ə','ɜ','ɨ','ʌ','ɤ','əː'])
# a sound counts for a language if at least half of its inventories have some variant of it
A['nasal vowels']=['NASAL'];A['tone']=['TONE']
has={k:{x for x,v in A.items() if 2*sum(bool(I[i]&set(v)) for i in own[k])>=len(own[k])} for k in own}
L=list(has);sh={x:sum(x in has[k] for k in L)/len(L) for x in A};miss=lambda k:[x for x in A if x not in has[k]];m=sorted(len(miss(k)) for k in L);full=[k for k in L if not miss(k)]
big={'Mandarin':'mand1415','Hindi':'hind1269','Spanish':'stan1288','English':'stan1293','Arabic':'stan1318','Bengali':'beng1280','Portuguese':'port1283','Japanese':'nucl1643','Yoruba':'yoru1245','Hausa':'haus1257','Swahili':'swah1253','Vietnamese':'viet1252','French':'stan1290','Indonesian':'indo1316','Turkish':'nucl1301','Korean':'kore1280','German':'stan1295','Russian':'russ1263','Tamil':'tami1289'}
OUT['phoible']=dict(n=len(L),share=sh,median_missing=m[len(m)//2],q=[m[len(m)//10],m[9*len(m)//10]],full=full[:40],nfull=len(full),big={b:miss(g) for b,g in big.items() if g in has})
# 2 ---------- other source languages through the same grammar (Universal Dependencies)
lang.VOW='aeiouë';lang.HUSH=['sh','ch','j'];FRM=len(frames(build_onsets()))
def ud(p):
    out=[];sent=[]
    def feats(f): return dict(x.split('=') for x in f.split('|') if '=' in x)
    def flush():
        if not sent: return
        kids=C.defaultdict(set);head={t[0]:t for t in sent}
        for t in sent: kids[t[6]].add(t[7].split(':')[0])
        for t in sent:
            f=feats(t[5]);u=t[3];l=t[2].lower();d=t[7].split(':')[0]
            if u in('PUNCT','PROPN','SYM','X') or any(c.isdigit() for c in l) or l in('_',''): continue
            if u=='DET' and f.get('PronType')=='Art': continue
            if d=='cop' and f.get('Tense','Pres')=='Pres': continue
            if d=='mark' and u=='SCONJ' and t[6] in head and head[t[6]][7].startswith('ccomp'): continue
            if d=='case' and u=='PART' and False: continue
            c=0
            if u=='NOUN' and f.get('Number')=='Plur': c=1
            if u in('VERB','AUX'):
                vf=f.get('VerbForm');c=2 if vf=='Part' else 3 if vf in('Ger','Conv') else 1 if f.get('Tense') in('Past','Imp') else 0
                if u=='VERB' and f.get('Person') and not kids[t[0]]&{'nsubj','csubj'} : out.append(('PRO'+f['Person']+f.get('Number',''),0))
            if u=='ADJ': c={'Cmp':1,'Sup':2}.get(f.get('Degree'),0)
            if u in('NOUN','PRON') and f.get('Case') not in(None,'Nom','Acc') and 'case' not in kids[t[0]]: out.append(('CASE'+f['Case'],0))
            out.append((l+'/'+('N' if u=='NOUN' else 'V' if u in('VERB','AUX') else 'A'),c))
    for line in open(p,encoding='utf8'):
        if line=='\n': flush();sent=[]
        elif line[0]!='#':
            t=line.rstrip('\n').split('\t')
            if t[0].isdigit(): sent.append(t)
    flush();return out
def score(c):
    M=FRM*4;cap=[M,69*M,10**9];Ln={};l=0
    for _,x,need,__ in groups(c):
        while cap[l]<need:l+=1
        cap[l]-=need;Ln[x]=l+1
    n=sum(c.values());H=-sum(v/n*math.log2(v/n) for v in c.values());return H/(sum(v*Ln[x] for (x,_),v in c.items())/n)
N=45000;R={}
for c in 'en es fr it pt de ru hi ar tr fi eu zh ja id'.split():
    T=ud(f'data/ud/{c}.conllu')
    if len(T)<N: print('short',c,len(T));continue
    R[c]=round(score(C.Counter(T[:N])),3)
OUT['ud']=dict(N=N,ID=R)
# 3 ---------- corpus size: the estimator is biased low on small samples
Adat=pickle.load(open('data/parsed_tat.pkl','rb'))+pickle.load(open('data/parsed.pkl','rb'));random.seed(5);random.shuffle(Adat);sst=[o for o in stream(Adat)];OUT['size']={}
for n in(45000,200000,1000000,3000000,7000000):
    c=C.Counter();k=0
    for o in sst:
        c.update(o);k+=len(o)
        if k>=n:break
    OUT['size'][k]=round(score(c),3)
# 4 ---------- learning effort: roots needed to cover everyday text
T=pickle.load(open('data/parsed_tat.pkl','rb'));c=C.Counter(x for o in stream(T) for x,_ in o);n=sum(c.values());cs=0;cov={}
for i,(x,v) in enumerate(c.most_common(),1):
    cs+=v
    if i in(100,250,500,1000,2000,5000): cov[i]=round(cs/n,3)
OUT['coverage']=cov
# 5 ---------- noise: slips per syllable, with and without the seal
lex,al=pickle.load(open('data/lex_final.pkl','rb'));SS=set(SYL);cons=PLAIN+['y','w'];mods=['','y','w','l','r']
def near(s):
    o=s[0];c,md=(o,'') if o in HUSH or o in cons else (o[0],o[1:])
    q=[(c2+md,)+s[1:] for c2 in cons+HUSH]+[(c+m2,)+s[1:] for m2 in mods]+[(o,v)+s[2:] for v in VOW]+[s[:2]+(1-s[2],s[3]),s[:3]+(1-s[3],)]
    return [x for x in q if x in SS and x!=s]
real={enc(lex,x,k) for x in lex for k in range(len(lex[x][2]))};r=random.Random(9);NB={s:near(s) for s in SYL}
words=list(al.items());pick=r.choices([enc(lex,x,k) for (x,k),_ in words],weights=[v for _,v in words],k=40000);hit=tot=0
for w in pick:
    i=r.randrange(len(w));b=w[:i]+(r.choice(NB[w[i]]),)+w[i+1:]
    tot+=1;hit+=(b in real) and b[-1][0] not in HUSH and all(s[0] in HUSH for s in b[:-1])
OUT['slip_is_real_word']=round(hit/tot,3)
sents=[[s for x,k in o for s in enc(lex,x,k)] for o in stream(T[:60000])];sents=[s for s in sents if 5<=len(s)<=15][:20000];OUT['noise']={}
for p in(.01,.02,.05,.1):
    bad=und=0
    for s in sents:
        t=[r.choice(NB[x]) if r.random()<p else x for x in s]
        if t!=s: bad+=1;und+=sum(map(val,t))%24==sum(map(val,s))%24
    OUT['noise'][p]=[round(bad/len(sents),3),round(und/len(sents),4)]
OUT['seal_cost']=round(1/(sum(map(len,sents))/len(sents)),3)
json.dump(OUT,open('exps.json','w'),indent=1,ensure_ascii=False);print(json.dumps(OUT,ensure_ascii=False,indent=0))
