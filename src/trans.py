import spacy,json;from kwatantre import *
n=spacy.load('en_core_web_sm',disable=['parser','ner'])
def go(t): 
    it=speak([(x.lower_,x.lemma_.lower(),x.tag_) for x in n(t)]);return text(it),hear(it),[v for k,v in it if k=='n'],sum(len(v) for k,v in it if k=='w')
D=dict(udhr=['All human beings are born free and equal in dignity and rights.','They are endowed with reason and conscience and should act towards one another in a spirit of brothers.'],
story=['Last night I opened the door to a cat.','It had wet feet and a very serious face.','It looked at me as if I was late.','I gave it some fish,','and now it thinks that this is its house.'],
fig=['We built one that does not have to.'],
phr=['I love you.','How are you?','What is your name?','Thank you very much.','I do not know.','Where is my phone?','I want to eat something.','See you tomorrow.'])
o={k:[(t,)+go(t) for t in v] for k,v in D.items()};json.dump(o,open('data/texts.json','w'),ensure_ascii=False,indent=1)
for k in o:
    for x in o[k]: print(k,x)
core='yes no i you we they he she this that who what not and one two three four five ten person man woman child mother father name hand eye ear mouth tooth head heart water fire sun moon star earth tree stone house road day night year time dog bird fish eat drink sleep see hear say know think give take come go make want love live die good bad big small new old hot cold white black red green all many here there now'.split()
con=set(pickle.load(open('data/con.pkl','rb')));t=[(w,word(enc(lex,w,0)),w in con) for w in core if w in lex];json.dump(t,open('data/core.json','w'),ensure_ascii=False);print(len(t),t)
for w in('cat','open','tree','walk'): print(w,[word(enc(lex,w,k)) for k in range(len(lex[w][2]))])
