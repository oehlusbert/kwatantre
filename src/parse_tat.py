import spacy,pickle,random
L=[l.rstrip('\n').split('\t')[2].replace('’',"'") for l in open('data/tatoeba/e.tsv',encoding='utf8')]
random.seed(1);random.shuffle(L);L=L[:400000]
if __name__=='__main__':
    n=spacy.load('en_core_web_sm',disable=['parser','ner'])
    o=[[(t.lower_,t.lemma_.lower(),t.tag_) for t in d if not t.is_space] for d in n.pipe(L,n_process=8,batch_size=1000)]
    pickle.dump(o,open('data/parsed_tat.pkl','wb'));print(len(o),sum(map(len,o)))
