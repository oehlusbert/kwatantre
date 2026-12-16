import*as P from'./proof.js';import{readFileSync,existsSync}from'fs';
const A=P.newKey(),B=P.newKey(),C=P.newKey(),M=P.newKey(),X=P.newKey(),id=k=>P.keyId(k.pub);
const S=(k,o,ch=[],role='person')=>P.sign(P.draft({key:k.pub,role,...o},ch),k.sec);
const c1=S(A,{say:'a chaka gun',en:'The bridge is closed.',to:id(B)}),r1=S(B,{kind:'retell',say:'e a chaka gun',en:'The bridge is closed.',to:id(C)},[c1]),r2=S(C,{kind:'retell',say:'e e a chaka gun',en:'The bridge is closed.'},[c1,r1]);
const q=S(A,{kind:'question',say:'mé nwa gli nen shë',en:'May I come in?',to:id(B),exp:'2099-01-01T00:00:00Z'}),a=S(B,{kind:'answer',say:'shëyen',en:'Yes.'},[q]),m1=S(M,{say:'in chaka gun',en:'The bridge is closed.'},[],'machine');
const N=c=>P.decode(c.body).nonce,ed=(l,f)=>{const d=P.decode(l.body);f(d);return{body:P.encode(d),sig:l.sig}};
let pass=0,fail=0;const T=(n,ch,want,o={},flag)=>{const r=P.check(ch,o),ok=r.ok===want&&(!flag||r.flags.some(f=>f.m.includes(flag)));ok?pass++:fail++;console.log(ok?'pass':'FAIL',n,r.errors[0]?'-> '+r.errors[0].m:flag?'-> flag':'')};
console.log('SYLLABLES',P.SYL.length,'bits',13*Math.log2(P.SYL.length));
T('honest claim',[c1],true);T('honest rumour chain of three',[c1,r1,r2],true);T('honest question and answer',[q,a],true,{asked:new Set([N(q)]),now:new Date()});T('honest machine',[m1],true);
T('1 altered English',[ed(c1,d=>d.en='The bridge is open.')],false);T('2 altered Kwatantre',[ed(c1,d=>d.say='a chaka dun')],false);T('2b altered witness',[ed(c1,d=>d.say='u chaka gun')],false);
T('3 extra field',[{body:c1.body.replace(/\]$/,',"x"]'),sig:c1.sig}],false);T('4 noncanonical spacing',[{body:c1.body.replace(',',', '),sig:c1.sig}],false);
T('5 other algorithm',[S(A,{say:'a chaka gun',alg:'none'})],false);T('6 short signature',[{body:c1.body,sig:c1.sig.slice(0,400)}],false);T('6b short key',[ed(c1,d=>d.key=d.key.slice(0,400))],false);
T('7 wrong previous hash',[c1,S(B,{kind:'retell',say:'e a chaka gun',prev:'0'.repeat(64)})],false);T('8 middle teller cut out',[c1,r2],false);T('8b beginning cut off',[r1,r2],false);
T('9 retell by the wrong person',[c1,S(X,{kind:'retell',say:'e a chaka gun'},[c1])],false);T('10 retell without e',[c1,S(B,{kind:'retell',say:'a chaka gun'},[c1])],false);T('10b origin upgraded from imagined to seen',(()=>{const z=S(A,{say:'ë chaka gun',to:id(B)});return[z,S(B,{kind:'retell',say:'e a chaka gun'},[z])]})(),false);
T('11 machine answers for you',[q,S(M,{kind:'answer',say:'shëyen',en:'Yes.'},[q],'machine')],false);T('11b stranger answers',[q,S(X,{kind:'answer',say:'shëyen'},[q])],false);T('11c asker answers herself',[q,S(A,{kind:'answer',say:'shëyen'},[q])],false);
const q2=S(A,{kind:'question',say:'mé nwa gli nen shë',to:id(B)});T('12 answer moved to another question',[q2,a],false);const q3=S(A,{kind:'question',say:'mé nwa gli nen shë'});T('13 answer to a question for nobody',[q3,S(B,{kind:'answer',say:'shëyen'},[q3])],false);
T('14 machine key, person vowel',[S(M,{say:'i chaka gun'},[],'machine')],false);T('14b person key, machine vowel',[S(A,{say:'in chaka gun'})],false);T('15 same key switches role',[S(M,{say:'a chaka gun'})],false,{roles:{[id(M)]:'machine'}});
T('16 claim inserted mid-chain',[c1,S(B,{say:'a chaka gun'},[c1])],false);T('17 question answered twice',[q,a],false,{asked:new Set(),now:new Date()});const q4=S(A,{kind:'question',say:'mé nwa gli nen shë',to:id(B),exp:'2020-01-01T00:00:00Z'});T('18 expired question',[q4,S(B,{kind:'answer',say:'shëyen'},[q4])],false,{asked:new Set([N(q4)]),now:new Date()});
const sn=new Map();P.check([c1,r1],{seen:sn});T('19 competing branch',[c1,S(B,{kind:'retell',say:'e a chaka gun',to:id(X)},[c1])],true,{seen:sn},'Another version');T('20 withdrawn key',[c1],true,{revoked:new Set([id(A)])},'withdrawn');T('21 practice key flagged',[c1],true,{},'Practice');
T('21b practice signature passed off as device',[ed(c1,d=>d.custody='device')],false);T('23 hidden characters',[S(A,{say:'a chaka gun',en:'Pay \u202e100'})],false);T('23b zero-width character',[S(A,{say:'a chaka gun',en:'Pay\u200b 100'})],false);T('24 garbage',[{}],false);T('24b empty',[],false);
// random bit flips anywhere in a proof must never verify
let slipped=0;for(let i=0;i<300;i++){const l={...c1},f=i%2?'sig':'body',j=Math.random()*l[f].length|0,ch=l[f][j],n=ch==='A'?'B':'A';l[f]=l[f].slice(0,j)+n+l[f].slice(j+1);if(P.check([l]).ok)slipped++}
console.log(slipped?'FAIL':'pass','300 random one-character changes, accepted:',slipped);slipped?fail++:pass++;
if(existsSync('enclave.json')){const e=JSON.parse(readFileSync('enclave.json'));T('25 signed inside the Secure Enclave, checked here',e,true);T('25b same, one word changed',[ed(e[0],d=>d.en+='!')],false)}
console.log('PASS',pass,'FAIL',fail,'| one link in bytes',JSON.stringify(c1).length);process.exit(fail?1:0);
