import inspect,json,neural,torch,numpy as np,parselmouth
exec(inspect.getsource(neural.speak).replace("return y,len(syl)/T,syl","return y,fr,syl").replace("def speak","def sa").replace("@torch.no_grad()\n",""),neural.__dict__)
X=json.load(open('data/texts.json'));g=b=0
for k in X:
    for r in X[k]:
        with torch.no_grad(): y,fr,S=neural.sa(r[1],'if_sara',1.1)
        s=parselmouth.Sound(y.astype(float),24000).to_pitch(time_step=.005,pitch_floor=100,pitch_ceiling=420);t=s.xs();f=s.selected_array['frequency'];m=[]
        for i in range(len(S)):
            q=np.flatnonzero(fr==i)*300/24000;v=f[(t>=q[0]+.3*(q[-1]-q[0]))&(t<=q[-1])];v=v[v>0];m.append(np.median(v) if len(v) else np.nan)
        for i in range(1,len(S)):
            if S[i][3]!=S[i-1][3]:
                if np.isnan(m[i]+m[i-1]): print('unmeasured');continue
                if (m[i]>m[i-1])==S[i][3]: g+=1
                else: b+=1
print('PITCH right',g,'wrong',b)
