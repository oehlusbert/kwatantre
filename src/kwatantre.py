"""English tokens <-> Kwatantre. speak() gives syllables, hear() decodes sound back to glosses."""
import pickle,re,random,sys
import lang,build
from build import *
from seal import seal
lex,al=pickle.load(open('data/lex_final.pkl','rb'))
BACK={enc(lex,x,k):(x,k) for x in lex for k in range(len(lex[x][2]))}
DIG=[(o,v,n,0) for o in 'p t k f s m n l r b'.split() for n in(0,1) for v in 'aeiou']   # 00-99
def number(d):
    d=d if len(d)%2==0 else '0'+d;p=[DIG[int(d[i:i+2])] for i in range(0,len(d),2)]
    return [(('j' if i<len(p)-1 else 'ch','ë',0,0),q) for i,q in enumerate(p)]
def speak(toks):
    """-> list of items: ('w',syllables) ('n',name) ('p',punct)"""
    out=[];buf=[]
    def flush():
        for sg in clause(buf):
            for x,c in sg: out.append(('w',enc(lex,x,c)) if x in lex and c<len(lex[x][2]) else ('n',x))
        buf.clear()
    for f,l,t in toks:
        if unit(f,l,t) is None:
            flush();g=f.replace(',','')   # decimals are read digit by digit, not packed
            if re.fullmatch(r'\d+(\.\d+)?',g):   # decimals: whole part, the word for point, then one digit at a time
                a,_,b=g.partition('.');out.extend(('w',w) for w in number(a))
                if b: out.append(('w',enc(lex,'point',0)));out.extend(('w',number(c)[0]) for c in b)
            elif f=='%': out.append(('w',enc(lex,'percent',0)))
            else: out.append(('p' if PUNCT.match(f) else 'n',f))
        else: buf.append((f,l,t))
    flush();return out
def text(items): return ' '.join(word(v) if k=='w' else v.capitalize() if k=='n' else v for k,v in items)
TAG=['','^','~','~^']
def hear(items):
    """decode from the syllable stream alone: hush = word goes on"""
    out=[];cur=()
    for k,v in items:
        if k!='w': out.append(v.capitalize() if k=='n' else v);continue
        for s in v:
            cur+=(s,)
            if s[0] in HUSH: continue
            if cur[0][0] in('j','ch') and cur[0][1:]==('ë',0,0): out.append('#%02d%s'%(DIG.index(cur[1]),'-' if cur[0][0]=='j' else ''))
            else: x,c=BACK[cur];out.append(x+TAG[c])
            cur=()
    return ' '.join(out)
if __name__=='__main__':
    A=pickle.load(open('data/parsed.pkl','rb'));T=pickle.load(open('data/parsed_tat.pkl','rb'));r=random.Random(1612)
    pick=lambda S,n,a,b:r.sample([s for s in S if a<=len(s)<=b],n)
    S=pick(T,80,6,18)+pick(A,40,10,24)
    with open('chatgpt/verify/glosses.txt','w') as g,open('data/key/blind-key.tsv','w') as k:
        for i,s in enumerate(S,1):
            it=speak(s);print(i,hear(it),sep='\t',file=g);print(i,' '.join(t[0] for t in s),text(it),sep='\t',file=k)
