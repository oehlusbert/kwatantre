"""Shared: paper's ID metric, English baseline, grammar stream, fusion, word code."""
import pickle,re,math,csv,collections as C
from functools import lru_cache
import numpy as np
PUNCT=re.compile(r"^\W+$")
def paper():
    d=C.defaultdict(list);ID={}
    for r in csv.DictReader(open('data/paper/InfoRateData.csv'),delimiter='\t'):
        try: d[r['Language']].append(float(r['NS'])/float(r['Duration']))
        except ValueError: continue
        ID[r['Language']]=float(r['ID'])
    return {k:(float(np.mean(v)),ID[k]) for k,v in d.items()}
def ID(words):
    """words: Counter{tuple(syllables):count}. H(syl|previous syl in word or null). ML estimate, as in the paper."""
    big=C.Counter();ctx=C.Counter()
    for w,n in words.items():
        p=None
        for s in w: big[p,s]+=n;ctx[p]+=n;p=s
    N=sum(big.values())
    return -sum(n/N*math.log2(n/ctx[p]) for (p,s),n in big.items())
def nsyl(words): return sum(len(w)*n for w,n in words.items())
# ---------- English ----------
V=set("AA AE AH AO AW AY EH ER EY IH IY OW OY UH UW".split())
ON=set(map(tuple,(x.split() for x in """P|T|K|B|D|G|CH|JH|F|V|TH|DH|S|Z|SH|ZH|HH|M|N|L|R|W|Y|P L|P R|P Y|T R|T W|K L|K R|K W|K Y|B L|B R|B Y|D R|D W|G L|G R|G W|F L|F R|F Y|V Y|TH R|S P|S T|S K|S M|S N|S L|S W|S F|SH R|HH Y|M Y|S P R|S P L|S T R|S K R|S K W|S K Y|S P Y""".split('|'))))
def load_cmu():
    d={}
    for l in open('data/cmu/cmudict.dict',encoding='latin1'):
        l=l.split('#')[0].split()
        if l and '(' not in l[0]: d[l[0]]=l[1:]
    return d
def syllabify(ph,stress=True):
    nuc=[i for i,p in enumerate(ph) if p.rstrip('012') in V]
    if not nuc: return None
    st=[0]
    for a,b in zip(nuc,nuc[1:]):
        k=b
        while k-1>a and tuple(ph[k-1:b]) in ON: k-=1
        st.append(k)
    f=(lambda p:p.replace('2','0')) if stress else (lambda p:p.rstrip('012'))
    return tuple('.'.join(map(f,ph[i:j])) for i,j in zip(st,st[1:]+[len(ph)]))
# ---------- grammar ----------
DROP={'a','an'}
MARK={'NNS':'+PL','VBD':'+PAST','VBG':'+ING','VBN':'+DONE','JJR':'+MORE','RBR':'+MORE','JJS':'+MOST','RBS':'+MOST'}
FIX={"n't":'not',"'ll":'will',"'d":'would',"'ve":'have',"'re":'be',"'m":'be',"ca":'can',"wo":'will'}
@lru_cache(None)
def unit(form,lemma,tag):
    """English token -> list of stream tokens; None = segment break (punctuation, names, digits)."""
    if tag.startswith('NNP') or PUNCT.match(form) or any(c.isdigit() for c in form) or tag in('SYM','FW','LS','ADD','XX'): return None
    if form in DROP and tag=='DT': return []
    if tag=='TO': return ['to']
    if tag=='POS': return ['+OF']
    form=FIX.get(form,form)
    if tag=='PRP' or tag=='PRP$': return [form]
    if tag in('VBP','VB','VBZ','MD') and form in('am','is','are','be',"'s"): return ['be']
    if form in FIX.values(): lemma=form if lemma in(form,'not') or tag=='MD' else lemma
    if not re.match(r"^[a-z][a-z'\-]*$",lemma): return None
    if lemma in('more','most','much','many') and tag in('JJR','JJS','RBR','RBS'): return [form]
    m=MARK.get(tag)
    return [lemma]+([m] if m and not(tag=='NNS' and lemma==form) else [])
def segments(sents):
    for s in sents:
        cur=[]
        for t in s:
            u=unit(*t)
            if u is None:
                if cur: yield cur
                cur=[]
            else: cur+=u
        if cur: yield cur
