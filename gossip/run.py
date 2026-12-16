import json,subprocess,re,sys
from concurrent.futures import ThreadPoolExecutor
C=json.load(open('gossip/claims.json'))
def low(t): return t[0].lower()+t[1:].rstrip('.') if not re.match(r'(Anna|I )',t) else t.rstrip('.')
def plain(c):
    t=low(c['text']);m=c['machine'];u=c['unsure']
    b={'a':('I saw it myself: '+t,'A camera system recorded it: '+t),'e':('Someone told me that '+t,'A chatbot was told by somebody that '+t),'i':('I worked out from the signs that '+t,'A computer worked out that '+t),'o':('I remember that '+t,'It is stored in the computer records that '+t),'u':('My own feeling is that '+t,'An AI gave it as its own preference that '+t),'ë':('I made this up as a what-if: '+t,'An AI invented this as a story: '+t)}[c['how']][m]
    return b+(', but that is not certain' if u else ', and that is certain')+'.'
def ask(p,model):
    for _ in range(3):
        o=subprocess.run(['claude','-p','--model',model,'--tools','','--strict-mcp-config','--setting-sources','',p],capture_output=True,text=True).stdout
        m=re.search(r'\[.*\]',o,re.S)
        try:
            a=json.loads(m.group(0))
            if len(a)==len(C): return a
        except Exception: pass
    sys.exit('bad answer: '+o[:300])
BASE='You are one person in a chain of people passing on news by word of mouth. Below are 24 unrelated messages you just heard from a friend. Pass each one on to the next person the way people really do in casual talk: one short everyday sentence in your own words, at most 12 words. Answer with only a JSON array of 24 strings in the same order.'
RULE='\nYou speak a language with one grammar rule: every sentence starts with marks that say where it comes from, in square brackets. When you pass a sentence on, write all marks you heard, unchanged, and add [e] in front of them, because you were told. The marks do not count towards the 12 words. The rest of the sentence is in your own words.'
KEEP='\nOne rule matters more than anything else: always keep where the news first came from, that is, how the very first source knew it, whether that source was a person or a machine, and whether it was certain. The words for this do not count towards the 12 words.'
def chain(kind,seed):
    M=[plain(c) if kind!='kwatantre' else f"[{c['mark']}] {c['text']}" for c in C];log=[M]
    for k in range(5): M=ask(BASE+(RULE if kind=='kwatantre' else KEEP if kind=='careful' else '')+'\n\n'+json.dumps(M,ensure_ascii=False),'haiku');log.append(M)
    key='''how: "a" the first source saw, heard or recorded it directly; "e" the first source was itself told; "i" worked out from signs; "o" remembered or stored as known; "u" a feeling or preference; "ë" made up or supposed. machine: 1 if the first source was a machine, else 0. unsure: 1 if the first source was not certain, else 0.'''
    q='Each message below went through five retellings. For each, say what the FIRST source in the chain was like. '+key+(' The marks in brackets are grammar. The LAST bracket belongs to the first source: its vowel is "how", an added n means a machine, an accent means unsure. Every earlier [e] is one retelling.' if kind=='kwatantre' else ' If the message does not say, give your best guess.')+' Answer with only a JSON array of 24 objects {"how":..,"machine":..,"unsure":..}.\n\n'+json.dumps(M,ensure_ascii=False)
    A=ask(q,'opus');s=dict(how=sum(a['how']==c['how'] for a,c in zip(A,C)),machine=sum(int(a['machine'])==c['machine'] for a,c in zip(A,C)),unsure=sum(int(a['unsure'])==c['unsure'] for a,c in zip(A,C)),all=sum(a['how']==c['how'] and int(a['machine'])==c['machine'] and int(a['unsure'])==c['unsure'] for a,c in zip(A,C)))
    return kind,seed,s,log,A
with ThreadPoolExecutor(9) as ex: R=list(ex.map(lambda x:chain(*x),[(k,s) for s in range(3) for k in('plain','careful','kwatantre')]))
json.dump(R,open('gossip/all-chains.json','w'),ensure_ascii=False,indent=1)
for k,s,c,l,_ in R: print(k,s,c)

