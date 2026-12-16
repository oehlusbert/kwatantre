import neural,torch,numpy as np,soundfile as sf,re,os
from scipy.signal import resample_poly
from transformers import AutoProcessor,AutoModelForCTC
from neural import speak
import parselmouth,subprocess
os.makedirs('data/vt',exist_ok=True)
N='facebook/wav2vec2-lv-60-espeak-cv-ft';pr=AutoProcessor.from_pretrained(N);W=AutoModelForCTC.from_pretrained(N).eval()
def hear(y,sr=24000):
    x=resample_poly(y,16000//8000,sr//8000) if sr==24000 else resample_poly(y,320,441);x=x/(np.abs(x).max()+1e-9)*.7
    with torch.no_grad(): g=W(pr(x,sampling_rate=16000,return_tensors='pt').input_values).logits.argmax(-1)
    return pr.batch_decode(g)[0].split()
G=[('ʃ','ɕʂʃ'),('C','tʃ tɕ ʧ'),]
def norm(seq):
    s=''.join(seq);s=s.replace('tʃ','ʧ').replace('dʒ','ʤ').replace('tɕ','ʧ').replace('ː','').replace('ʲ','j')
    return s
CL={}
for k,g in {'a':'aɑæɐʌ','e':'eɛ','i':'iɪy','o':'oɔɒ','u':'uʊɯ','ə':'əɐʌɜɚœø','r':'ɾrɹʁ','ʃ':'ʃɕʂç','h':'hɦx','g':'ɡg','v':'vβ','n':'nɲ','w':'wʋ','f':'fɸ'}.items():
    for c in g: CL.setdefault(c,set()).add(k)
def cls(c): return CL.get(c,{c})
def per(ref,hyp):
    r=[c for c in ref if c not in'̃ŋ'];h=[c for c in hyp if c not in'̃ŋˈ']
    D=np.zeros((len(r)+1,len(h)+1));D[:,0]=range(len(r)+1);D[0]=range(len(h)+1)
    for i in range(1,len(r)+1):
        for j in range(1,len(h)+1): D[i,j]=min(D[i-1,j]+1,D[i,j-1]+1,D[i-1,j-1]+(not cls(r[i-1])&cls(h[j-1])))
    return D[-1,-1],len(r)
P=['ha lwë yu .','lwa nyan ha pyó dwo tu chakë .','ti hế jeye chufó , në ve zín fwe .','ti lú tá mi , za fi ha bí bre .','ha gwí ti së jife ,','në nan ti te di tí vya .']
def ref(p): return ''.join(''.join(neural.phon(s,'tilde')) for w in re.findall(r'[^\s,.?]+',p) for s in neural.parse(w))
if __name__=='__main__':
    e=n=0;x,sr=sf.read('data/clip/all.wav');h=0
    for i,p in enumerate(P):
        y,sr=sf.read(f'data/clip/{i}.wav');a,b=per(ref(p),norm(hear(y.astype(np.float32),sr)));e+=a;n+=b
    print('OLD robot voice: error',round(e/n,2))
    for v in['pf_dora','pm_alex','pm_santa','ff_siwis','if_sara','im_nicola','ef_dora','em_alex','af_heart','bf_emma','jf_alpha']:
        for nas in('ng','tilde'):
            e=n=0;r=[]
            for p in P:
                y,q,_=speak(p,v,.9,nas);a,b=per(ref(p),norm(hear(y)));e+=a;n+=b;r.append(q)
            print(v,nas,'error',round(e/n,2),'syll/s',round(float(np.mean(r)),1),flush=True)
