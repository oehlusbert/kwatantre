from vtest import *
from kokoro import KPipeline
import json,random
it=KPipeline(lang_code='i',repo_id=neural.REPO,model=False)
IT=['Ieri sera ho aperto la porta a un gatto.','Aveva le zampe bagnate e una faccia molto seria.','Mi ha guardato come se fossi in ritardo.','Non so dove sia il mio telefono.','Domani andiamo al mare con i bambini.','La casa di mia madre è vicino alla stazione.','Vorrei qualcosa da mangiare.','Il cane dorme sotto il tavolo.','Grazie mille per il tuo aiuto.','Il treno parte alle otto di mattina.']
X=json.load(open('data/texts.json'));SH=[r[1] for k in('story','phr','fig') for r in X[k]]
vow='aeiouɛɔəɐæ'
out={}
for sp in(1.0,1.3,1.6):
    e=n=0;r=[]
    for t in IT:
        ps=it.g2p(t)[0]
        with torch.no_grad(): o=neural.M(ps,neural.PIPE.load_voice('if_sara')[len(ps)-1],sp,return_output=True)
        y=o.audio.numpy();R=norm(re.sub(r'[ˈˌ ,.?ː]','',ps));a,b=per(R,norm(hear(y)));e+=a;n+=b;r.append(sum(c in vow for c in ps)/(float(o.pred_dur[1:-2].sum())*600/24000))
    e2=n2=0;r2=[]
    for p in SH:
        y,q,_=speak(p,'if_sara',sp);a,b=per(ref(p),norm(hear(y)));e2+=a;n2+=b;r2.append(q)
    out[sp]=[round(e/n,3),round(float(np.mean(r)),2),round(e2/n2,3),round(float(np.mean(r2)),2)];print('speed',sp,'ITALIAN err',out[sp][0],'at',out[sp][1],'| KWATANTRE err',out[sp][2],'at',out[sp][3],flush=True)
json.dump(out,open('voice.json','w'))
