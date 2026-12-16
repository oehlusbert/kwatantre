import json,inspect,neural,torch,numpy as np,parselmouth,matplotlib,soundfile as sf;matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams.update({'font.family':['Helvetica Neue','Arial Unicode MS'],'pdf.fonttype':42});INK,MUT,ACC='#1d1c1a','#6f6c66','#d6401f'
TX=json.load(open('data/texts.json'))['fig'][0][1]
exec(inspect.getsource(neural.speak).replace("return y,len(syl)/T,syl","return y,fr,len(syl)/T").replace("def speak","def sa").replace("@torch.no_grad()\n",""),neural.__dict__)
with torch.no_grad():
    b=min(np.arange(.8,1.8,.05),key=lambda s:abs(neural.speak(TX,'if_sara',s)[1]-4.9));y,fr,q=neural.sa(TX,'if_sara',float(b))
print('rate',round(q,2));lab=['nan','já','tá','nyan','tan','nwá','lyë','trún'];B=[np.flatnonzero(fr==k)[[0,-1]]*300/24000 for k in range(8)]
sn=parselmouth.Sound(y.astype(float),24000);sp=sn.to_spectrogram(window_length=.006,maximum_frequency=5000);Z=10*np.log10(sp.values+1e-12)
p=sn.to_pitch(time_step=.005,pitch_floor=120,pitch_ceiling=400);f=p.selected_array['frequency'];f[f==0]=np.nan
F,ax=plt.subplots(figsize=(7.2,2));ax.pcolormesh(sp.x_grid(),sp.y_grid(),Z,vmin=Z.max()-50,cmap='Greys',rasterized=True)
for (a,e),s in zip(B,lab): ax.axvline(a,color='white',lw=1.2);ax.text((a+e)/2,5250,s,ha='center',fontsize=10.5,fontweight='bold',color=INK)
ax.set_ylim(0,5000);ax.set_xlim(B[0][0],B[-1][1]);ax.set_xticks([]);ax.set_yticks([0,2500,5000],['0','2.5','5 kHz'],fontsize=7.5,color=MUT)
a2=ax.inset_axes([0,0,1,1]);a2.patch.set_alpha(0);a2.plot(p.xs(),f,color='white',lw=5);a2.plot(p.xs(),f,color=ACC,lw=2.6);a2.set_xlim(ax.get_xlim());a2.set_ylim(60,340);a2.axis('off')
for a,e,t in[(0,0,'we'),(1,2,'build + PAST'),(3,3,'one'),(4,4,'that'),(5,5,'not'),(6,6,'have'),(7,7,'to')]: ax.text((B[a][0]+B[e][1])/2,-1000,t,ha='center',fontsize=8.5,color=MUT,style='italic')
ax.plot([B[1][0]+.02,B[2][1]-.02],[-430]*2,color=INK,lw=1,clip_on=False);ax.tick_params(length=0);[s.set_visible(False) for s in ax.spines.values()]
F.savefig('paper/fig2.pdf',bbox_inches='tight',dpi=300);F.savefig('out/fig2.png',bbox_inches='tight',dpi=170)
