"""Writes the published tables from the final lexicon: results.json, the lexicon and the coded counts."""
import json
from build import *
lex,al=pickle.load(open('data/lex_final.pkl','rb'));con=set(pickle.load(open('data/con.pkl','rb')));w=C.Counter()
for (x,k),n in al.items(): w[enc(lex,x,k)]+=n
R=json.load(open('results.json'));f=lambda s:(1 if s[0] in HUSH else len(s[0]))+1
R['segments_per_syll']=sum(n*f(s) for x,n in w.items() for s in x)/nsyl(w);R['final_ID']=ID(w);R['final_syllables']=nsyl(w);json.dump(R,open('results.json','w'),indent=1)
with open('kwatantre-lexicon.tsv','w') as g:
    print('root\tcount\tbase\thigh\tnasal\tnasal-high\tshaped_by_21_languages',file=g)
    for x in sorted(lex,key=lambda x:-sum(al[x,k] for k in range(4))):
        q=[word(enc(lex,x,k)) for k in range(len(lex[x][2]))];print(x,sum(al[x,k] for k in range(4)),*(q+['']*(4-len(q))),int(x in con),sep='\t',file=g)
with open('kwatantre-coded-counts.tsv','w') as g:
    for x,n in w.items(): print('.'.join(map(spell,x)),n,sep='\t',file=g)
print('final density',ID(w),'| sounds per syllable',R['segments_per_syll'],'| predicted speed',6.34*R['eng_segments_per_syll']/R['segments_per_syll'])
