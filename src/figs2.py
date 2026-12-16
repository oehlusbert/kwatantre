import json,matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt,numpy as np
plt.rcParams.update({'font.family':['Helvetica Neue','Arial Unicode MS'],'pdf.fonttype':42,'font.size':8});INK,MUT,GR,ACC='#1d1c1a','#6f6c66','#a5a29b','#d6401f'
def clean(ax):
    ax.tick_params(length=0,colors=MUT,labelsize=8);[s.set_visible(False) for s in ax.spines.values()];ax.grid(axis='x',color='#ebe8e1',lw=.7);ax.set_axisbelow(True)
W=json.load(open('world.json'));E=json.load(open('exps.json'))
# fairness
L=sorted(W['after'],key=lambda l:W['before'][l]);f,ax=plt.subplots(figsize=(7.2,3.9));clean(ax)
for i,l in enumerate(L): ax.plot([W['before'][l],W['after'][l]],[i,i],color='#d8d4cb',lw=1.6,zorder=1)
ax.axvspan(min(W['random'].values()),max(W['random'].values()),color='#f1eee7',zorder=0)
ax.scatter([W['before'][l] for l in L],range(len(L)),s=34,facecolor='white',edgecolor=MUT,lw=1.3,zorder=3);ax.scatter([W['after'][l] for l in L],range(len(L)),s=38,color=ACC,zorder=4)
ax.set_yticks(range(len(L)),L,fontsize=8.5,color=INK);ax.set_xlim(.12,.8);ax.set_ylim(-.8,len(L)+.9)
ax.text(.205,len(L)+.05,'random words',ha='center',color=MUT);ax.text(.40,len(L)+.05,'roots from 21 languages',ha='center',color=ACC,fontweight='bold');ax.text(W['before']['English'],len(L)+.05,'English-shaped roots',ha='center',color=MUT)
ax.set_xlabel('familiarity: how much the core roots sound like the words of each language (0 to 1)',color=MUT);f.savefig('paper/fig4.pdf',bbox_inches='tight');plt.close(f)
# source languages
N=dict(en='English',es='Spanish',fr='French',it='Italian',pt='Portuguese',de='German',ru='Russian',hi='Hindi',ar='Arabic',tr='Turkish',fi='Finnish',eu='Basque',zh='Chinese',ja='Japanese',id='Indonesian')
U=E['ud']['ID'];L=sorted(U,key=U.get);f,ax=plt.subplots(figsize=(3.4,2.9));clean(ax);ax.hlines(range(len(L)),7,[U[l] for l in L],color='#e4e0d7',lw=1.4);ax.scatter([U[l] for l in L],range(len(L)),s=26,color=[ACC if l=='en' else INK for l in L],zorder=3)
ax.set_yticks(range(len(L)),[N[l] for l in L],color=INK);ax.set_xlim(7,8.4);ax.set_xlabel('bits per syllable (axis starts at 7)',color=MUT);f.savefig('paper/fig5.pdf',bbox_inches='tight');plt.close(f)
# learning + noise
f,(a,b)=plt.subplots(1,2,figsize=(7.2,2.3),gridspec_kw=dict(wspace=.28))
for x in(a,b): clean(x);x.grid(axis='y',color='#ebe8e1',lw=.7)
C=E['coverage'];x=[int(k) for k in C];y=[100*v for v in C.values()];a.plot(x,y,color=ACC,lw=2);a.scatter(x,y,s=26,color=ACC,zorder=3);a.set_xscale('log');a.set_xticks(x,[f'{k:,}' for k in x]);a.minorticks_off();a.set_ylim(50,102)
for k,v in zip(x,y): a.text(k,v-5.5,f'{v:.0f}%',ha='left',color=INK)
a.set_xlabel('roots learned',color=MUT);a.set_title('Share of everyday words covered',loc='left',fontsize=9,color=INK,fontweight='bold')
Z=E['noise'];x=[100*float(k) for k in Z];p=[100*v[0] for v in Z.values()];q=[100*v[1] for v in Z.values()]
b.plot(x,p,color=GR,lw=2);b.scatter(x,p,s=26,color=GR,zorder=3);b.plot(x,q,color=ACC,lw=2);b.scatter(x,q,s=26,color=ACC,zorder=3)
b.text(x[-1],p[-1]+3,'damaged',ha='right',color=MUT);b.text(x[-1],q[-1]+3,'damaged and not noticed, with seal',ha='right',color=ACC);b.set_ylim(-2,62);b.set_xticks(x,[f'{k:g}%' for k in x]);b.set_yticks([0,20,40,60],['0%','20%','40%','60%']);b.set_xlabel('syllables misheard',color=MUT);b.set_title('Sentences',loc='left',fontsize=9,color=INK,fontweight='bold')
f.savefig('paper/fig6.pdf',bbox_inches='tight');plt.close(f)
# sounds of the world
S=E['phoible']['share'];K=sorted(S,key=S.get,reverse=True);f,ax=plt.subplots(figsize=(7.6,1.75));ax.bar(range(len(K)),[100*S[k] for k in K],width=.62,color=[ACC if S[k]<.45 else '#bdb9b0' for k in K]);clean(ax);ax.grid(False);ax.grid(axis='y',color='#ebe8e1',lw=.7)
ax.set_xticks(range(len(K)),[k.replace('nasal vowels','nasal').replace('tone','tone') for k in K],color=INK,fontsize=7.5);ax.get_xticklabels()[-1].set_ha('left');ax.get_xticklabels()[-2].set_ha('center');ax.set_yticks([0,50,100],['0%','50%','100%']);f.savefig('paper/fig7.pdf',bbox_inches='tight');plt.close(f)
