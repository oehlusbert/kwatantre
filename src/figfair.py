import json,matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams['font.family']=['Helvetica Neue','Arial Unicode MS'];INK,MUT,ACC,BG='#1d1c1a','#6f6c66','#d6401f','#f6f4ef'
W=json.load(open('world.json'));B,A_,R=W['before'],W['after'],W['random'];L=sorted(A_,key=lambda l:B[l]);f=plt.figure(figsize=(12,9),facecolor=BG);ax=f.add_axes([.13,.11,.83,.70],facecolor=BG)
ax.axvspan(min(R.values()),max(R.values()),color='#ebe7dd',zorder=0)
for i,l in enumerate(L): ax.plot([B[l],A_[l]],[i,i],color='#cfcabf',lw=2,zorder=1)
ax.scatter([B[l] for l in L],range(len(L)),s=75,facecolor=BG,edgecolor=MUT,lw=1.8,zorder=3);ax.scatter([A_[l] for l in L],range(len(L)),s=90,color=ACC,zorder=4)
ax.set_yticks(range(len(L)),L,fontsize=13,color=INK);ax.set_xlim(.12,.8);ax.set_ylim(-.8,len(L)+.9);ax.set_xticks([.2,.3,.4,.5,.6,.7]);ax.tick_params(length=0,labelsize=13);ax.tick_params(axis='x',colors=MUT)
for x,t,c,w in((.207,'random words',MUT,'normal'),(.41,'words voted on by 21 languages',ACC,'bold'),(.72,'English-shaped words',MUT,'normal')): ax.text(x,len(L)+.1,t,ha='center',color=c,fontsize=13,fontweight=w)
ax.grid(axis='x',color='#e3dfd5',lw=.7);ax.set_axisbelow(True);[s.set_visible(False) for s in ax.spines.values()];ax.set_xlabel('How familiar the core words sound to speakers of each language (0 to 1)',fontsize=13,color=INK)
f.text(.04,.93,'A fair vocabulary costs no density',fontsize=27,fontfamily='Charter',fontweight='bold',color=INK);f.text(.04,.885,'Kwatantre core words before and after the vote. Both versions carry 8.049 bits per syllable.',fontsize=14,color=MUT)
f.text(.04,.02,"914 core roots. Familiarity compares consonants and vowels with each language's own words (NorthEuraLex, World Loanword Database). It is not a test with people.",fontsize=9.5,color=MUT);f.savefig('out/kwatantre-fairness.png',dpi=170,facecolor=BG)
