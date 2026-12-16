import json,matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt,numpy as np
from core import paper
plt.rcParams.update({'font.family':['Helvetica Neue','Arial Unicode MS','DejaVu Sans'],'pdf.fonttype':42})
R=json.load(open('results.json'));P=paper();INK='#1d1c1a';MUT='#6f6c66';GR='#a5a29b';BG='#f6f4ef';ACC='#d6401f'
NM=dict(CAT='Catalan',CMN='Mandarin',DEU='German',ENG='English',EUS='Basque',FIN='Finnish',FRA='French',HUN='Hungarian',ITA='Italian',JPN='Japanese',KOR='Korean',SPA='Spanish',SRP='Serbian',THA='Thai',TUR='Turkish',VIE='Vietnamese',YUE='Cantonese')
y=R['heldout']['ID'];x=P['ENG'][0]*R['eng_segments_per_syll']/R['segments_per_syll'];x0=max(a*b for a,b in P.values())/y
print('star',x,y,x*y,'beats French at',x0,'39.15 at',39.15/y)
def chart(path,title,w,h,bg,k=1):
    f=plt.figure(figsize=(w,h),facecolor=bg);ax=f.add_axes([.085,.135,.885,.70 if title else .84],facecolor=bg)
    g=np.linspace(4.3,9,200)
    for b in(30,39,50,60):
        ax.plot(g,b/g,ls=(0,(4,4)),lw=.8*k,color='#c9c5bc',zorder=1)
    for b,xx in((30,6.75),(39,8.38),(50,8.38),(60,8.38)):
        ax.text(xx,b/xx+.05,f'{b} bits/s',color=MUT,fontsize=9*k,rotation=-19*(b/45)**.5,ha='center',va='bottom')
    big={'VIE','JPN','FRA','ENG'}
    off=dict(CAT=(-9,3,'right'),SRP=(9,9,'left'),KOR=(0,11,'center'),FIN=(9,-3,'left'),TUR=(-9,-8,'right'),ITA=(7,-13,'left'),VIE=(0,-19,'center'))
    for c,(sx,d) in P.items():
        B=c in big;ax.scatter(sx,d,s=(60 if B else 34)*k*k,color=INK if B else GR,edgecolor=bg,lw=1.2,zorder=3)
        dx,dy,ha=off.get(c,(9,-3,'left'));ax.annotate(NM[c],(sx,d),xytext=(dx*k,dy*k),textcoords='offset points',ha=ha,fontsize=(11.5 if B else 9.5)*k,color=INK if B else MUT,fontweight='bold' if B else 'normal',zorder=4)
    ax.plot([x0,8],[y,y],color=ACC,lw=2*k,alpha=.45,zorder=4,solid_capstyle='round')
    for q in(x0,8): ax.plot([q,q],[y-.05,y+.05],color=ACC,lw=2*k,alpha=.6,zorder=4)
    ax.scatter(x,y,s=420*k*k,marker='*',color=ACC,edgecolor=bg,lw=1.5,zorder=6)
    ax.annotate('Kwatantre',(x,y),xytext=(0,17*k),textcoords='offset points',ha='center',fontsize=21*k,fontweight='bold',color=INK)
    ax.annotate(f'density measured: {y:.2f} bits\nspeed predicted: {x:.1f} syllables/s, nobody speaks it yet',(x,y),xytext=(0,-16*k),textcoords='offset points',ha='center',va='top',fontsize=9.5*k,color=MUT,linespacing=1.4,bbox=dict(fc=bg,ec='none',pad=1))
    ax.annotate('from here on it\npasses every\nlanguage tested',(x0,y),xytext=(0,14*k),textcoords='offset points',ha='center',va='bottom',fontsize=8.5*k,color=MUT,linespacing=1.3,bbox=dict(fc=bg,ec='none',pad=1))
    ax.set_xlim(4.4,8.75);ax.set_ylim(4.5,9.0);ax.set_xticks(range(5,9));ax.set_yticks(range(5,10)[:4]);ax.tick_params(length=0,labelsize=10*k,colors=MUT)
    ax.grid(color='#e6e2d9',lw=.7);ax.set_axisbelow(True)
    for s in ax.spines.values(): s.set_visible(False)
    ax.set_xlabel('Speed: syllables per second  →',fontsize=11*k,color=INK,fontweight='medium');ax.set_ylabel('Density: bits per syllable  →',fontsize=11*k,color=INK,fontweight='medium')
    if title:
        f.text(.04,.945,title[0],fontsize=23*k,fontfamily='Charter',fontweight='bold',color=INK);f.text(.04,.897,title[1],fontsize=12*k,color=MUT)
        f.text(.04,.02,title[2],fontsize=8*k,color=MUT)
    f.savefig(path,dpi=200,facecolor=bg);plt.close(f)
chart('out/kwatantre-chart.png',('We built a language for the empty corner','17 human languages, and one designed to break the trade-off between speed and density.','Grey and black: Coupé et al., Science Advances 2019, raw data. Kwatantre: density from 1.4M held-out words, same estimator. Speed is a prediction: no fluent speakers exist.'),12,9,BG,1.12)
chart('paper/fig1.pdf',None,7.2,4.9,'white',.82)
# ---- ablation ----
A=json.load(open('ablation.json'));ks=list(A)[:4];f,ax=plt.subplots(figsize=(3.5,1.75));v=[A[k][0] for k in ks]
lab=['English-style grammar','articles dropped','inflection stacked','“be”, “do”, “that” dropped']
ax.hlines(range(4),7,v,color='#d8d4cb',lw=2);ax.scatter(v,range(4),s=44,color=[GR]*3+[ACC],zorder=3)
for i,a in enumerate(v): ax.text(a-.04,i-.3,f'{a:.2f}',ha='right',va='center',fontsize=8,color=INK)
ax.set_yticks(range(4),lab,fontsize=8);ax.invert_yaxis();ax.set_xlim(7,8.45);ax.axvline(P['VIE'][1],color=MUT,lw=.8,ls=(0,(3,3)));ax.text(P['VIE'][1],-.62,'Vietnamese',fontsize=7,color=MUT,ha='center')
ax.tick_params(length=0,labelsize=8,colors=MUT);[s.set_visible(False) for s in ax.spines.values()];ax.set_xlabel('bits per syllable (axis starts at 7)',fontsize=8,color=MUT)
f.savefig('paper/fig3.pdf',bbox_inches='tight');plt.close(f)
# Figure 2: fig2n.py
