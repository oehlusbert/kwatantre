import json,subprocess;from kwatantre import *
D=pickle.load(open('data/parsed_tat.pkl','rb'))+pickle.load(open('data/parsed.pkl','rb'))
f=C.defaultdict(C.Counter)
for s in D:
    for a,l,t in s: f[a][l,t]+=1
def rec(a,l,t):
    u=unit(a,l,t)
    if u is None: return None
    if not u: return ('',0)
    c=CELL.get(u[1],0) if len(u)>1 and t not in CLOSED and u[0] not in CLOSEDW else 0
    return (u[0],c) if u[0] in lex and c<len(lex[u[0]][2]) else None
out=[]
for a,c in sorted(f.items(),key=lambda x:-sum(x[1].values())):
    if len(out)>=16000: break
    if sum(c.values())<4 or not re.match(r"^[a-z][a-z'\-]*$",a): continue
    alt={}
    for (l,t),n in c.most_common():
        r=rec(a,l,t)
        if r is None: continue
        k='V' if t in('VB','VBP') else 'D' if t=='VBD' else 'N' if t=='VBN' else 'x'
        if k not in alt: alt[k]=(n,r,t)
    if not alt: continue
    k0=max(alt,key=lambda k:alt[k][0]);tot_=sum(v[0] for v in alt.values())
    if c.most_common(1)[0][0][1].startswith('NNP') and alt[k0][0]<.3*sum(c.values()) and alt[k0][0]<60: continue
    e=lambda r:word(enc(lex,*r)) if r[0] else ''
    z=[a,k0,alt[k0][1][0],alt[k0][1][1],e(alt[k0][1])]
    for k in 'VDN':
        if k in alt and k!=k0 and alt[k][0]>.02*tot_: z+=[k,alt[k][1][0],alt[k][1][1],e(alt[k][1])]
    out.append(z)
have={z[0] for z in out}
open('site/words.json','w').write('[\n'+',\n'.join(json.dumps(z,ensure_ascii=False,separators=(',',':')) for z in out)+'\n]')
back={}
for z in out: back.setdefault(z[4],z[2]+TAG[z[3]])
# reverse list for the mishearing demo: most frequent 9000 spoken forms
B=sorted(al.items(),key=lambda x:-x[1])[:9000];open('site/back.json','w').write('[\n'+',\n'.join(json.dumps([word(enc(lex,x,k)),x,k],ensure_ascii=False,separators=(',',':')) for (x,k),_ in B)+'\n]')
t=json.load(open('data/texts.json'));json.dump([[r[0],r[1]] for k in t for r in t[k]],open('data/webcheck.json','w'),ensure_ascii=False);print(len(out),len(B),[z for z in out if z[0] in('that','left','open','like','saw','did')])
