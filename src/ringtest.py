"""Can a machine read the rings back from pixels alone? Template decoder; word count and breaks are not given."""
import json,subprocess,random,sys,io,math,numpy as np
from PIL import Image,ImageDraw,ImageFilter
from raster import draw
from build import *
lex,al=pickle.load(open('data/lex_safe.pkl','rb'));T=pickle.load(open('data/parsed_tat.pkl','rb'))
r=random.Random(77);S=[]
for s in r.sample(T[100000:],4000):
    w=[enc(lex,x,c) for o in clause(s) for x,c in o if x in lex and c<len(lex[x][2])];n=sum(map(len,w))
    if 3<=n<=24: S.append((w,dict(v=r.choice('aeiouë'),n=r.randrange(2),h=r.randrange(2))))
    if len(S)==400: break
q_=random.Random(2027);S=[(w,[dict(v='e',n=q_.randrange(2),h=q_.randrange(2)) for _ in range(q_.randrange(3))]+[st]) for w,st in S]   # 0, 1 or 2 retellings around the origin
tx=lambda w:' '.join(word(x) for x in w)
json.dump([dict(text=tx(w),stance=st,seal=1) for w,st in S],open('data/ring/in.json','w'));subprocess.run(['node','src/ringdump.js'],check=True);O=json.load(open('data/ring/out.json'));assert all(o['text']==tx(w) for o,(w,_) in zip(O,S))
open('tpl.js','w').write("const {Kwatantre:S}=require('./site/ring.js');const f=require('fs');const L=JSON.parse(f.readFileSync('data/ring/syl.json'));f.writeFileSync('data/ring/tpl.json',JSON.stringify(L.map(([o,v,n,h])=>S.glyph({o,v,n,h}))))")
json.dump(SYL,open('data/ring/syl.json','w'));subprocess.run(['node','tpl.js'],check=True);G=json.load(open('data/ring/tpl.json'))
import itertools
TE=[dict(v='e',n=n,h=h) for n in(0,1) for h in(0,1)];OR=[dict(v=v,n=n,h=h) for v in 'aeiouë' for n in(0,1) for h in(0,1)]
CORE=[list(t)+[o] for d in(0,1,2) for t in itertools.product(TE,repeat=d) for o in OR]   # 504 possible centres
json.dump([dict(text=tx(S[0][0]),stance=c,seal=0) for c in CORE],open('data/ring/in.json','w'));subprocess.run(['node','src/ringdump.js'],check=True);CO=json.load(open('data/ring/out.json'))
CZ=72;CR=.66;cu=((np.arange(CZ)+.5)/CZ*2-1)*CR;CX,CY=np.meshgrid(cu,cu)
def ctpl(o):
    k=60/CR*1.0;Z=160;im=Image.new('L',(Z,Z),0);d=ImageDraw.Draw(im);g=lambda p:(Z/2+p[0]*k,Z/2+p[1]*k)
    for p in o['prims']:
        if not p.get('core'): continue
        if 'p' in p: d.line([g(x) for x in p['p']],fill=255,width=max(1,round(.085*.36*k*p.get('w',1))),joint='curve')
        else: x,y=g(p['d']);a=p['d'][2]*k;d.ellipse([x-a,y-a,x+a,y+a],fill=255)
    A=np.asarray(im.filter(ImageFilter.GaussianBlur(1.3)),float);return A[np.clip((Z/2+CY*k).astype(int),0,Z-1),np.clip((Z/2+CX*k).astype(int),0,Z-1)]
CT=np.array([ctpl(o) for o in CO])
PW,PH=24,56;U=(np.arange(PW)+.5)/PW-.5;Vv=((np.arange(PH)+.5)/PH-.5)*2.3
def tpl(g,h):
    k=40;im=Image.new('L',(k*2,k*4),0);d=ImageDraw.Draw(im);f=1 if h else -1;P=lambda u,v:(k+u*k,2*k+v*f*k);w=round(.085*k*1.1)
    d.line([P(-1,0),P(1,0)],fill=255,width=w)
    for q in g:
        if 'p' in q: d.line([P(*x) for x in q['p']],fill=255,width=w,joint='curve')
        else: x,y=P(*q['d'][:2]);a=q['d'][2]*k;d.ellipse([x-a,y-a,x+a,y+a],fill=255)
    A=np.asarray(im.filter(ImageFilter.GaussianBlur(1.6)),float);X=np.clip((k+U*k).astype(int),0,2*k-1);Y=np.clip((2*k+Vv*k).astype(int),0,4*k-1);return A[np.ix_(Y,X)].ravel()
M=np.array([tpl(g,s[3]) for g,s in zip(G,SYL)]);M-=M.mean(1,keepdims=True);M/=np.linalg.norm(M,axis=1,keepdims=True)
def read(im):
    g0=im.convert('L');Z=g0.size[0];best=None;A=None
    def smp(x,y,k):
        X=np.clip(Z/2+x*k-.5,0,Z-1.01);Y=np.clip(Z/2+y*k-.5,0,Z-1.01);i=X.astype(int);j=Y.astype(int);a=X-i;b=Y-j
        return (A[j,i]*(1-a)+A[j,i+1]*a)*(1-b)+(A[j+1,i]*(1-a)+A[j+1,i+1]*a)*b
    for N in range(2,27):
        step=2*math.pi/(N+1);cell=min(step*.98,.36);k=Z/2/((1+1.22*cell)*1.16);P=[]
        A=255-np.asarray(g0.filter(ImageFilter.GaussianBlur(.04*cell*k)),float)
        for j in range(N):
            a=-math.pi/2+step*(j+1);rr=1+Vv[:,None]*cell;t=U[None,:]*cell;p=smp(rr*math.cos(a)-t*math.sin(a),rr*math.sin(a)+t*math.cos(a),k).ravel();p=p-p.mean();P.append(p/(np.linalg.norm(p)+1e-6))
        Q=np.array(P)@M.T;s=Q.max(1).mean()
        if best is None or s>best[0]-.05: best=(max(s,best[0] if best else 0),N,Q.argmax(1),step,cell,k,A)   # a ring of 7 also fits 3: prefer the larger count
    s,N,idx,step,cell,k,A=best;syl=[SYL[i] for i in idx];W=[];cur=[]
    for j,x in enumerate(syl):
        cur.append(x);a=-math.pi/2+step*(j+1.5);t=np.linspace(-.02,.02,5);v=smp(np.cos(a)*(1+t),np.sin(a)*(1+t),k).max();b=-math.pi/2+step*(j+1.32);ref=smp(np.cos(b)*(1+t),np.sin(b)*(1+t),k).max()
        if j==N-1 or v<.55*ref: W.append(tuple(cur));cur=[]
    rim=(1+1.22*cell);q=[smp(np.array([rim*1.09*math.cos(-math.pi/2+i*math.pi/12)]),np.array([rim*1.09*math.sin(-math.pi/2+i*math.pi/12)]),k)[0] for i in range(24)]
    # the centre: compare only inside the glyph zone, with every possible stack of witnesses
    m=(np.hypot(CX,CY)<min(CR,1-1.12*cell));x=smp(CX,CY,k)[m];x=x-x.mean();x/=np.linalg.norm(x)+1e-6;t=CT[:,m];t=t-t.mean(1,keepdims=True);t=t/(np.linalg.norm(t,axis=1,keepdims=True)+1e-6)
    return W,int(np.argmax(q)),CORE[int((t@x).argmax())]
from seal import val
def test(nm,fx,size):
    g=t=sy=sn=sl=fl=0;bad=0;cn=0;brk=0;co=0;full=0;conf=C.Counter()
    for o,(w,st) in zip(O,S):
        W,se,ce=read(fx(draw(o,size)));co+=ce==st;full+=(ce==st and W==w);f=[s for x in w for s in x];h=[s for x in W for s in x];sn+=len(f);sy+=sum(a==b for a,b in zip(f,h)) if len(f)==len(h) else 0
        ok=W==w;g+=ok;cn+=len(f)==len(h);brk+=(f==h and W!=w);conf.update((spell(a),spell(b)) for a,b in zip(f,h) if len(f)==len(h) and a!=b);true=sum(map(val,f))%24;sl+=se==true
        if h!=f: bad+=1;fl+=sum(map(val,h))%24!=se
    R=dict(sentences=len(S),exact=g/len(S),syll=sy/sn,seal=sl/len(S),wrong=bad,flagged=fl,centre=co/len(S),everything=full/len(S));print(nm,R,'count right',cn,'only breaks wrong',brk,conf.most_common(12),flush=True);return R
rg=np.random.default_rng(1)
def noisy(sig,blur,q):
    def f(im):
        a=np.asarray(im.filter(ImageFilter.GaussianBlur(blur)),float);a=np.clip(a+rg.normal(0,sig,a.shape[:2])[...,None],0,255).astype('uint8');b=io.BytesIO();Image.fromarray(a).save(b,'JPEG',quality=q);return Image.open(io.BytesIO(b.getvalue()))
    return f
json.dump({'clean':test('clean 800px',lambda i:i,800),'small':test('small 400px, blur, noise, jpeg',noisy(25,1,40),400),'bad':test('300px, heavy blur and noise',noisy(60,1.5,20),300)},open('ringtest.json','w'),indent=1)
