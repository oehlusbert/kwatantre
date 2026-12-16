/* Kwatantre proofs. A proof shows that a key approved these exact words, and that the supplied chain is intact.
   It does NOT show that a human wrote, said or believed them. Signature: ML-DSA-65 (FIPS 204). Hash: SHA3-256. */
import{ml_dsa65}from'@noble/post-quantum/ml-dsa.js';import{sha3_256}from'@noble/hashes/sha3.js';
const te=new TextEncoder(),FIELDS=['v','alg','kind','role','custody','key','to','time','exp','nonce','say','en','prev'];
export const hex=b=>Array.from(b,x=>x.toString(16).padStart(2,'0')).join('');
export const b64=b=>{let s='';for(const x of b)s+=String.fromCharCode(x);return btoa(s)};
export const unb64=s=>{const r=Uint8Array.from(atob(s),c=>c.charCodeAt(0));if(b64(r)!==s)throw Error('bad base64');return r};
const rnd=n=>crypto.getRandomValues(new Uint8Array(n));
const ctx=c=>te.encode('kwatantre-proof/1/'+c);               // practice and device signatures can never be swapped
export const keyId=k=>hex(sha3_256(te.encode('kwatantre-key/1|'+k)));
export const linkId=l=>hex(sha3_256(te.encode('kwatantre-link/1|'+l.body.length+'|'+l.body+'|'+l.sig)));
const BAD=/[\p{Cc}\p{Cf}\p{Co}\p{Cn}\p{Zl}\p{Zp}]/u,VOW={a:'a',e:'e',i:'i',o:'o',u:'u',ë:'ë',á:'a',é:'e',í:'i',ó:'o',ú:'u',ế:'ë'};
export const encode=o=>JSON.stringify(FIELDS.map(f=>o[f]));
export function decode(body){const a=JSON.parse(body);if(!Array.isArray(a)||a.length!==FIELDS.length||a.some(x=>typeof x!=='string')||JSON.stringify(a)!==body)throw Error('not in the exact standard form');return Object.fromEntries(FIELDS.map((f,i)=>[f,a[i]]))}
/* leading bare vowels: [{v,n}] outermost first, and the rest */
export function witness(say){const w=say.split(' '),s=[];while(w.length&&/^[aeiouëáéíóúế]n?$/.test(w[0])){const t=w.shift();s.push({v:VOW[t[0]],n:t.length>1,t})}return{stack:s,words:w}}
export function newKey(){const k=ml_dsa65.keygen(rnd(32));return{pub:b64(k.publicKey),sec:k.secretKey}}
export function draft(o,chain=[]){return{v:'1',alg:'ML-DSA-65',kind:'claim',role:'person',custody:'practice',key:'',to:'all',time:new Date().toISOString().slice(0,19)+'Z',exp:'',nonce:hex(rnd(16)),say:'',en:'',prev:chain.length?linkId(chain.at(-1)):'',...o}}
export function sign(d,sec){const body=encode(d);return{body,sig:b64(ml_dsa65.sign(te.encode(body),sec,{context:ctx(d.custody)}))}}
/* opts: now (Date), met {keyId:label}, revoked Set, roles {keyId:role}, asked Set of nonces I issued and have not used, seen Map prev->linkId */
export function check(chain,opts={}){
  const errors=[],flags=[],links=[],bad=(i,m)=>errors.push({link:i+1,m}),flag=(i,m)=>flags.push({link:i+1,m}),met=opts.met||{},roles=new Map(Object.entries(opts.roles||{})),seen=opts.seen||new Map();
  if(!Array.isArray(chain)||!chain.length||chain.length>64)return{ok:false,errors:[{link:0,m:'This is not a Kwatantre proof.'}],flags,links};
  for(let i=0;i<chain.length;i++){const l=chain[i];let d;
    if(!l||Object.keys(l).sort().join()!=='body,sig'||typeof l.body!=='string'||typeof l.sig!=='string'){bad(i,'This part is malformed.');break}
    try{d=decode(l.body)}catch{bad(i,'The text is not in the exact standard form.');break}
    if(d.v!=='1'||d.alg!=='ML-DSA-65'){bad(i,'Unknown version or signature type.');break}
    if(!['practice','device'].includes(d.custody)||!['person','machine'].includes(d.role)||!['claim','retell','question','answer'].includes(d.kind)){bad(i,'Unknown kind of statement.');break}
    let pub,sig;try{pub=unb64(d.key);sig=unb64(l.sig)}catch{bad(i,'The key or signature is damaged.');break}
    if(pub.length!==1952||sig.length!==3309){bad(i,'The key or signature has the wrong length.');break}
    let good=false;try{good=ml_dsa65.verify(sig,te.encode(l.body),pub,{context:ctx(d.custody)})}catch{}
    if(!good){bad(i,'The signature does not fit these words. Something was changed, or it was signed by another key.');break}
    const id=keyId(d.key),p=links.at(-1),w=witness(d.say),own=w.stack[0];
    if([d.say,d.en,d.time,d.to].some(x=>BAD.test(x)||x!==x.normalize('NFC')))bad(i,'It contains hidden or direction-changing characters.');
    if(!/^[0-9a-f]{32}$/.test(d.nonce)||!/^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$/.test(d.time)||(d.exp&&!/^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$/.test(d.exp))||!(d.to==='all'||/^[0-9a-f]{64}$/.test(d.to))||!w.words.length)bad(i,'A field has the wrong shape.');
    if(roles.has(id)&&roles.get(id)!==d.role)bad(i,'The same key says it is a person in one place and a machine in another.');roles.set(id,d.role);
    if(i===0){if(d.prev)bad(i,'The beginning of the chain is missing.');if(d.kind==='retell'||d.kind==='answer')bad(i,'A retelling or an answer cannot stand alone.')}
    else{
      if(d.prev!==linkId(chain[i-1]))bad(i,'It does not follow the part before it. Something in between was removed or replaced.');
      if(d.kind==='claim'||d.kind==='question')bad(i,'A new statement was inserted in the middle of a chain.');
      if(d.kind==='retell'&&!['claim','retell'].includes(p.kind))bad(i,'Only statements can be retold.');
      if(d.kind==='retell'&&p.to!=='all'&&p.to!==id)bad(i,'This teller is not the one it was told to. A teller in between was cut out.');
      if(d.kind==='answer'){if(p.kind!=='question')bad(i,'It answers something that is not a question.');else if(p.to==='all')bad(i,'The question was not addressed to anyone, so nobody can close it.');else if(p.to!==id)bad(i,'The wrong key answered. Only the one who was asked can close the question.');
        if(i!==chain.length-1)bad(i,'Nothing may follow an answer.')}}
    if(d.kind==='claim'||d.kind==='retell'){
      if(own&&own.n!==(d.role==='machine'))bad(i,d.role==='machine'?'A machine key used a person\u2019s vowel.':'A person\u2019s key used a machine\u2019s vowel.');
      if(d.kind==='claim'&&!own)flag(i,'No witness vowel. The speaker does not say how they know.');
      if(d.kind==='claim'&&w.stack.length>1)flag(i,'It speaks of earlier tellers who did not sign.');
      if(d.kind==='retell'){const q=p?witness(p.say).stack.map(x=>x.t).join(' '):'',m=w.stack.slice(1).map(x=>x.t).join(' ');if(!own||own.v!=='e')bad(i,'A retelling must open with the vowel for \u201cI was told\u201d.');else if(m!==q)bad(i,'The earlier witness vowels were changed or left out.');if(p&&w.words.join(' ')!==witness(p.say).words.join(' '))flag(i,'The wording differs from what was told before.')}}
    if(d.kind==='question'&&w.words.at(-1)!=='shë')bad(i,'A question must end on the open word.');
    if(d.kind==='answer'&&!/^shë./.test(w.words[0]))bad(i,'An answer must finish the open word.');
    if((opts.revoked||new Set()).has(id))flag(i,'This key was withdrawn.');
    if(d.custody==='device')flag(i,'It says the key is locked inside a device. A proof cannot show that.');
    if(d.custody==='practice')flag(i,'Practice key. Anyone with access to that browser could have signed.');
    const fork=d.prev||null;if(fork){if(seen.has(fork)&&seen.get(fork)!==linkId(l))flag(i,'Another version of this step exists.');seen.set(fork,linkId(l))}
    links.push({...d,id,met:met[id]||null})}
  const last=links.at(-1);
  if(last?.kind==='answer'&&!errors.length){const q=links[0];
    if(q.exp&&opts.now&&new Date(q.exp)<opts.now)bad(links.length-1,'The question had already expired.');
    if(opts.asked){if(!opts.asked.has(q.nonce))bad(0,'You did not ask this question, or it was already answered.');}}
  return{ok:!errors.length&&links.length===chain.length,errors,flags,links}}
/* a key has a name you can say: 13 syllables, 132 bits of its hash. A shortcut for the ear, not a replacement for the full key. */
const ON='p b t d k g f v s z m n l r h y w py by ky gy fy vy my ny ly pw bw tw dw kw gw fw vw sw mw nw lw pl bl kl gl fl pr br tr dr kr gr fr sh ch j'.split(' ');
export const SYL=ON.flatMap(o=>[...'aeiouë'].filter(v=>!(o.endsWith('y')&&v==='i'||o.endsWith('w')&&v==='u')).flatMap(v=>[0,1].flatMap(n=>[0,1].map(h=>({o,v,n,h})))));
export function spoken(id){let x=BigInt('0x'+id),out=[];for(let i=0;i<13;i++){out.push(SYL[Number(x%BigInt(SYL.length))]);x/=BigInt(SYL.length)}return out}
