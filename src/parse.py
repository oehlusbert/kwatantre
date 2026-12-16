# corpus -> one line per sentence: form|lemma|tag tokens
import spacy,re,pickle
from pathlib import Path
src=next(Path('data/leipzig').glob('*/*-sentences.txt'))
def lines():
    for l in open(src,encoding='utf8'):
        yield l.rstrip('\n').split('\t',1)[1].replace('’',"'")
if __name__=='__main__':
    nlp=spacy.load('en_core_web_sm',disable=['parser','ner'])
    out=[]
    for d in nlp.pipe(lines(),n_process=8,batch_size=1000):
        out.append([(t.lower_,t.lemma_.lower(),t.tag_) for t in d if not t.is_space])
    pickle.dump(out,open('data/parsed.pkl','wb'))
    print(len(out),sum(map(len,out)))
