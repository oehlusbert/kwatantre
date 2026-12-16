"""Optional checksum: sum of syllable values mod 24, spoken as a bare vowel."""
CONS='p b t d k g f v s z m n l r h y w sh ch j'.split();MOD={'':0,'y':5,'w':10,'l':15,'r':20};VOW='aeiouë'
RIME=[(v,n,h) for v in VOW for n in(0,1) for h in(0,1)]
def val(s):
    o,v,n,h=s
    c,m=(o,'') if o in CONS else (o[0],o[1:])
    return (CONS.index(c)+MOD[m]+RIME.index((v,n,h)))%24
def seal(syls): return RIME[sum(map(val,syls))%24]
