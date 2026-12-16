import json,subprocess,matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
plt.rcParams.update({'font.family':['Helvetica Neue','Arial Unicode MS'],'pdf.fonttype':42});INK,MUT,RED,BLUE='#12303A','#6f6c66','#B3261E','#1D6FA3'
a=lambda v,n=0,h=0:dict(v=v,n=n,h=h)
X=[('chaka gun',[a('a')],1,0,0,'a chaka gun','The bridge is closed.','I saw it.'),('chaka gun',[a('e'),a('e'),a('a')],1,0,0,'e e a chaka gun','The bridge is closed.','Told twice. Somebody saw it.'),('chaka gun',[a('i',1,1)],1,0,0,'ín chaka gun','The bridge is closed.','A machine worked it out, unsure.'),('mé nwa gli nen',[],0,1,0,'mé nwa gli nen shë…','May I come in?','Open: waiting for you.'),('mé nwa gli nen shëyen',[],1,0,6-2,'mé nwa gli nen shëyen','May I come in? Yes.','Two speakers, one word.')]
json.dump([dict(text=x[0],stance=x[1],seal=x[2],open=x[3]) for x in X],open('data/ring/in.json','w'));subprocess.run(['node','src/ringdump.js'],check=True);O=json.load(open('data/ring/out.json'))
def ring(ax,o,ansK=None,lw=1.7,ink=INK):
    e=o['extent'];ax.set_xlim(-e,e);ax.set_ylim(e,-e);ax.set_aspect('equal');ax.axis('off')
    for p in o['prims']:
        c=RED if p.get('core') or p.get('seal') else BLUE if ansK is not None and p.get('k',-1)>=ansK else ink
        if 'p' in p: q=list(zip(*p['p']));ax.plot(q[0],q[1],color=c,lw=lw*p.get('w',1),solid_capstyle='round',solid_joinstyle='round')
        else: ax.add_patch(Circle(p['d'][:2],p['d'][2],color=c,lw=0))
if __name__=='__main__':
    f,A=plt.subplots(1,5,figsize=(10.4,2.75))
    for ax,o,x in zip(A,O,X):
        ring(ax,o,4 if x[5].endswith('yen') else None);ax.text(.5,-.07,x[5],transform=ax.transAxes,ha='center',fontsize=10.5,fontweight='bold',color=INK);ax.text(.5,-.19,x[6],transform=ax.transAxes,ha='center',fontsize=9,color=INK);ax.text(.5,-.30,x[7],transform=ax.transAxes,ha='center',fontsize=8.6,color=RED if 'Open' not in x[7] and 'Two' not in x[7] else BLUE)
    f.subplots_adjust(wspace=.08,left=.01,right=.99,top=.99,bottom=.2);f.savefig('paper/fig8.pdf',bbox_inches='tight');f.savefig('data/ring/f8.png',dpi=110,bbox_inches='tight')
    # poster for X: the rumour
    BG='#E6ECEC';f=plt.figure(figsize=(12,9),facecolor=BG);f.text(.05,.91,'A language that asks how you know',fontsize=33,fontfamily='Charter',fontweight='bold',color=INK);f.text(.05,.86,'One sentence in Kwatantre: “The bridge is closed.” The red centre shows where it comes from.',fontsize=15,color='#4E6870')
    for i in range(3):
        ax=f.add_axes([.035+.318*i,.25,.295,.53]);ring(ax,O[i],lw=3.1);t=[('I saw it.','a'),('I was told by someone\nwho was told by someone who saw it.','e e a'),('A machine worked it out.\nIt is not sure.','ín')][i];f.text(.168+.318*i,.205,t[1],ha='right',fontsize=21,fontweight='bold',color=RED);f.text(.178+.318*i,.205,'chaka gun',ha='left',fontsize=21,fontweight='bold',color=INK);f.text(.1825+.318*i,.135,t[0],ha='center',va='center',fontsize=15.5,color=INK,linespacing=1.3)
    f.text(.05,.035,'Kwatantre, a constructed language. Circle: a person. Square: a machine. Extra circles: retellings. Broken line: doubt. Outer dot: a checksum.',fontsize=11,color='#4E6870');f.savefig('out/kwatantre-rings.png',dpi=170,facecolor=BG);plt.close('all')
    # relay chart
    S=json.load(open('gossip/summary.json'));K=['how it was known','person or machine','sure or unsure','all three'];f,ax=plt.subplots(figsize=(3.4,1.95))
    for i,k in enumerate(K):
        v=S['plain'][i]/.72;ax.plot([v,100],[i,i],color='#d8d4cb',lw=1.6,zorder=1);ax.scatter(v,i,s=32,facecolor='white',edgecolor=MUT,lw=1.3,zorder=3);ax.text(v-3,i,f'{v:.0f}%',ha='right',va='center',fontsize=8,color=MUT)
        ax.scatter(S['careful'][i]/.72,i-.13,s=26,color=INK,zorder=3);ax.scatter(S['kwatantre'][i]/.72,i+.13,s=26,color=RED,zorder=4)
    ax.set_yticks(range(4),K,fontsize=8.3,color=INK);ax.invert_yaxis();ax.set_xlim(12,104);ax.set_ylim(3.5,-1.35);ax.text(62,-.75,'casual English',fontsize=8,color=MUT,ha='center');ax.text(104,-1.05,'careful English',fontsize=8,color=INK,ha='right');ax.text(104,-.6,'with marks',fontsize=8,color=RED,ha='right',fontweight='bold');ax.set_xticks([25,50,75,100],['25%','50%','75%','100%'],fontsize=8,color=MUT);ax.tick_params(length=0);[q.set_visible(False) for q in ax.spines.values()];f.savefig('paper/fig9.pdf',bbox_inches='tight');f.savefig('data/ring/f9.png',dpi=130,bbox_inches='tight')
