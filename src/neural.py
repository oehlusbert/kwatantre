"""Natural Kwatantre: Kokoro says whole phrases; the two pitch levels are written into its F0 before synthesis."""
import torch,numpy as np,re,warnings;warnings.filterwarnings('ignore')
from kokoro import KModel,KPipeline
from scipy.ndimage import gaussian_filter1d
REPO='hexgrad/Kokoro-82M';M=KModel(repo_id=REPO).eval();PIPE=KPipeline(lang_code='p',repo_id=REPO,model=False);SR=24000
C={'sh':'ʃ','ch':'ʧ','j':'ʤ','y':'j','r':'ɾ','g':'ɡ'};V=dict(zip('aeiouë','aeiouə'));ACC=dict(zip('áéíóúế','aeiouë'))
def parse(word):
    """'chibí' -> [(onset,vowel,nasal,high)]"""
    b=re.fullmatch(r"([aeiouëáéíóúế])(n?)",word)
    if b: return [("",ACC.get(b[1],b[1]),bool(b[2]),b[1] in ACC)]   # a bare vowel: witness or seal
    out=[]
    for o,v,n in re.findall(r"(sh|ch|[bcdfghjklmnprstvwyz][ywlr]?)([aeiouëáéíóúế])(n(?![aeiouëáéíóúếyw]))?",word):
        out.append((o,ACC.get(v,v),bool(n),v in ACC))
    assert ''.join(o+v+('n' if n else '') for o,v,n,h in out)==''.join(ACC.get(c,c) for c in word if c!="'"),word
    return out
def phon(s,nas):
    o,v,n,h=s;c="" if not o else C.get(o) or ''.join(C.get(x,x) for x in o)
    return c,V[v]+({'tilde':'̃','ng':'̃ŋ'}[nas] if n else '')
@torch.no_grad()
def speak(phrase,voice='pf_dora',speed=1.0,nas='ng',depth=2.2,natural=.35):
    toks=[];own=[];syl=[];k=0
    def add(t,i):
        for ch in t:
            if ch in M.vocab: toks.append(M.vocab[ch]);own.append(i)
            else: raise KeyError(ch)
    for wi,w in enumerate(re.findall(r"[^\s,.?]+|[,.?]",phrase)):
        if w in ',.?': add(w,-1);continue
        if wi: add(' ',-1)
        S=parse(w)
        for j,s in enumerate(S):
            c,v=phon(s,nas);add(c,k)
            if j==len(S)-1: add('ˈ',k)
            add(v,k);syl.append(s);k+=1
    ids=torch.LongTensor([[0,*toks,0]]);own=[-1]+own+[-1];ref=PIPE.load_voice(voice)[len(toks)-1]
    L=torch.LongTensor([ids.shape[1]]);mask=torch.zeros_like(ids).bool();s=ref[:,128:]
    d_en=M.bert_encoder(M.bert(ids,attention_mask=(~mask).int())).transpose(-1,-2)
    d=M.predictor.text_encoder(d_en,s,L,mask);x,_=M.predictor.lstm(d)
    dur=torch.sigmoid(M.predictor.duration_proj(x)).sum(-1)/speed;dur=torch.round(dur).clamp(min=1).long().squeeze()
    A=torch.zeros((1,len(dur),int(dur.sum())));c=0
    for i,n in enumerate(dur): A[0,i,c:c+n]=1;c+=int(n)
    en=d.transpose(-1,-2)@A;F0,N=M.predictor.F0Ntrain(en,s)
    f=F0.squeeze().numpy().copy();voiced=f>50;fr=np.repeat(own,dur.numpy()*2)[:len(f)]
    base=np.median(np.log2(f[voiced]));t=np.zeros(len(f));last=0
    for i in range(len(f)):
        if fr[i]>=0: last=depth/12 if syl[fr[i]][3] else -depth/12
        t[i]=last
    t=gaussian_filter1d(t,2.0)+np.linspace(1.2,-1.2,len(f))/12
    nat=np.where(voiced,np.log2(np.maximum(f,50))-base,0);f=np.where(voiced,2**(base+t+natural*nat),f)
    asr=M.text_encoder(ids,L,mask)@A
    y=M.decoder(asr,torch.tensor(f,dtype=torch.float32)[None],N,ref[:,:128]).squeeze().numpy()
    idx=[i for i,o in enumerate(own) if o>=0];T=float(dur[idx[0]:idx[-1]+1].sum())*600/SR
    return y,len(syl)/T,syl
