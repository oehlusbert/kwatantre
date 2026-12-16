import json,subprocess,os,numpy as np,soundfile as sf,matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
from neural import speak,SR
plt.rcParams['font.family']=['Helvetica Neue','Arial Unicode MS'];INK,MUT,RED,BG='#1d1c1a','#6f6c66','#d6401f','#f6f4ef';VO='if_sara'
os.makedirs('data/c2',exist_ok=True)
def at(p,rate,v=VO):
    b=min(np.arange(.7,2.3,.05),key=lambda s:abs(speak(p,v,s)[1]-rate));y,q,_=speak(p,v,float(b));return y,q
def card(name,head,sh,en):
    f=plt.figure(figsize=(8,8),facecolor=BG);f.text(.08,.9,'Kwatantre',fontsize=34,fontweight='bold',color=INK);f.text(.08,.86,head,fontsize=14,color=MUT);lines=[];cur=''
    for q in [w for w in sh.split() if w not in ',.?']:
        if len(cur)+len(q)>17: lines.append(cur);cur=''
        cur=(cur+' '+q).strip()
    for k,q in enumerate(lines+[cur]): f.text(.08,.62-.105*k,q,fontsize=46,fontweight='bold',color=RED)
    f.text(.08,.14,en,fontsize=20,color=INK);f.savefig(f'data/c2/{name}.png',dpi=135,facecolor=BG);plt.close(f)
def movie(items,out):
    l=[];A=[]
    for i,(y,head,sh,en,gap) in enumerate(items):
        n=f'{out}{i}';card(n,head,sh,en);y=np.concatenate([np.zeros(int(.15*SR)),y*(.8/m if (m:=np.abs(y).max())>1e-6 else 0),np.zeros(int(gap*SR))]);A.append(y);l.append(f"file '{n}.png'\nduration {len(y)/SR:.3f}\n")
    l.append(f"file '{n}.png'\n");open(f'data/c2/{out}.txt','w').write(''.join(l));sf.write(f'data/c2/{out}.wav',np.concatenate(A),SR)
    subprocess.run(f"cd data/c2 && ffmpeg -y -loglevel error -f concat -safe 0 -i {out}.txt -i {out}.wav -vf fps=30,format=yuv420p -c:v libx264 -af loudnorm=I=-16:TP=-1.5 -ar 48000 -c:a aac -b:a 192k -shortest ../../out/{out}.mp4",shell=True,check=True);print(out,round(sum(map(len,A))/SR,1),'s')
X=json.load(open('data/texts.json'));ST=[(r[1],r[0]) for r in X['story']];LV=X['phr'][0][1]
it=[];y,q=at('kwá tán tre shë ?',3.3);it.append((y,'synthetic voice','kwá tán tre shë','How do you know?',.6))
for s,e in ST: y,q=at(s,4.9);print(round(q,1),s);it.append((y,'talking pace, synthetic voice',s,e,.15))
s,e=ST[-1];y,q=at(s,7.2);print('fast',round(q,1));it.append((y,f'the same line at {q:.1f} syllables per second',s,e,.5));movie(it,'kwatantre-clip')
it=[]
for en,sh,g,nm,_n in X['phr']:
    if nm: continue
    y,q=at(sh,2.8);it.append((y,'listen',sh,en,.1));it.append((y*0,'now you',sh,en,.6));y,q=at(sh,4.5);it.append((y,'talking pace',sh,en,.5))
movie(it,'kwatantre-learn')
