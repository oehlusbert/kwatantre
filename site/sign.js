(()=>{const store={get(k,d){try{return JSON.parse(localStorage.getItem('kwatantre.'+k))??d}catch{return d}},set(k,v){try{localStorage.setItem('kwatantre.'+k,JSON.stringify(v))}catch{}}};
const P=Proof;let pend='',key=null,people=store.get('people',{}),asked=store.get('asked',{});
const spokenWords=id=>{const w=[];let c=[];for(const s of P.spoken(id)){c.push(s);if(!['sh','ch','j'].includes(s.o)){w.push(c);c=[]}}if(c.length)w.push(c);return w};
const nameOf=id=>spokenWords(id).map(S.word).join(' ');
function load(){const k=store.get('practice',null);if(k){try{key={pub:k.pub,sec:P.unb64(k.sec)}}catch{}}me()}
function me(){if(!key){$('myname').textContent='not made yet';$('face').replaceChildren()}else{const id=P.keyId(key.pub);$('myname').textContent=nameOf(id);$('face').replaceChildren(svg(S.ring(spokenWords(id)),{label:'Ring of your key',bold:1.3}))}
  const t=$('to'),v=t.value;t.replaceChildren();const o=(a,b)=>{const e=document.createElement('option');e.value=a;e.textContent=b;t.append(e)};o('all','anyone');o('me','yourself, to try it out');for(const[id,n]of Object.entries(people))o(id,n);t.value=[...t.options].some(x=>x.value===v)?v:'all'}
function need(){if(!key){key=P.newKey();store.set('practice',{pub:key.pub,sec:P.b64(key.sec)});me()}return key}
function current(){if(st.slip)return'slip';if(Speak.speak(st.text).length>26)return'long';const b=build();if(!b.words.length)return null;const w=b.W.map((x,i)=>shown(x,b.words[i]));return{q:b.q,say:[...b.stance.map(S.bare),...w,...(b.q?['shë']:[])].join(' ').normalize('NFC'),en:st.text.replace(/\s+/g,' ').trim().normalize('NFC'),machine:!b.q&&!!b.stance.at(-1)?.n&&b.stance.length===1}}
const toId=()=>$('to').value==='me'?P.keyId(need().pub):$('to').value;
function request(){const c=current();if(!c)return[null,'Type a sentence first.'];if(c==='slip')return[null,'The ring shows a misheard sentence right now. Change the text or a setting to get the real one back, then sign.'];if(c==='long')return[null,'This is too long to sign in one piece. Use at most 26 words of Kwatantre.'];if(c.machine)return[null,'This opens with a machine’s vowel. Your key belongs to a person, so it cannot sign that.'];if(c.q&&$('to').value==='all')return[null,'A question needs somebody who may close it. Choose who you are asking.'];
  return[{kind:c.q?'question':'claim',say:c.say,en:c.en,to:toId(),exp:c.q?new Date(Date.now()+864e5).toISOString().slice(0,19)+'Z':''},'']}
const put=ch=>{$('proof').value=JSON.stringify(ch);verify()};
$('dosign').onclick=()=>{const[r,e]=request();if(!r){$('signnote').textContent=e;return}const k=need(),l=P.sign(P.draft({...r,key:k.pub}),k.sec);if(r.kind==='question'){asked[P.decode(l.body).nonce]='';store.set('asked',asked)}$('signnote').textContent='Signed. The proof is in the box under “Check a proof”.';put([l])};
const copy=async(t,n,m)=>{try{await navigator.clipboard.writeText(t);n.textContent=m}catch{n.textContent='Copying is blocked here.'}};
$('forchip').onclick=()=>{const[r,e]=request();if(!r){$('signnote').textContent=e;return}copy(JSON.stringify({kwatantre:'request',...r,chain:[]}),$('signnote'),'Copied. Run “kwatantre-sign sign” on your Mac.')};
$('mycard').onclick=()=>copy(JSON.stringify({kwatantre:'card',role:'person',key:need().pub}),$('pnote'),'Copied. Your key is called '+nameOf(P.keyId(need().pub))+'.');
$('addp').onclick=()=>{try{const c=JSON.parse($('card').value),n=$('who2').value.trim();if(c.kwatantre!=='card'||P.unb64(c.key).length!==1952)throw 0;if(!n){$('pnote').textContent='Add a name first.';return}const id=P.keyId(c.key);if(pend!==id){pend=id;$('pnote').textContent=`This key is called ${nameOf(id)}. Ask them to read theirs out, in person.`;$('addp').textContent='Yes, the names match';return}pend='';$('addp').textContent='Add this person';people[id]=n;store.set('people',people);$('card').value=$('who2').value='';$('pnote').textContent=`Added ${n}.`;me();verify()}catch{$('pnote').textContent='That is not a Kwatantre key card. Ask them to copy it again.'}};
let chain=null;$('card').oninput=$('who2').oninput=()=>{pend='';$('addp').textContent='Add this person'};
function verify(){const t=$('proof').value.trim(),V=$('verdict'),L=$('chain');L.replaceChildren();chain=null;$('pact').hidden=true;V.className='verdict';if(!t){V.textContent='';return}
  let c;try{c=JSON.parse(t)}catch{V.textContent='This is not a Kwatantre proof.';V.className='verdict no';return}
  const opt={now:new Date(),met:people};let qd=null;try{qd=P.decode(c[0].body)}catch{}
  const last=Array.isArray(c)&&c.length?c.at(-1):null,mine=qd&&key&&qd.key===key.pub&&qd.kind==='question'&&c.length===2,ans=mine?P.linkId(last):'';
  if(mine)opt.asked=new Set(qd.nonce in asked&&(!asked[qd.nonce]||asked[qd.nonce]===ans)?[qd.nonce]:[]);
  const r=P.check(c,opt);if(r.ok&&mine){asked[qd.nonce]=ans;store.set('asked',asked)}
  const moved=r.flags.some(f=>f.m.startsWith('The wording differs'));V.textContent=r.ok?(r.links.length>1?'Signatures fit, and this chain is intact.'+(moved?' The wording changed on the way.':''):'The signature fits these words.'):'Do not trust this.';if(!r.ok)V.className='verdict no';
  const n=Math.max(r.links.length,...r.errors.map(e=>e.link),0),my=key?P.keyId(key.pub):'';
  for(let i=1;i<=n;i++){const d=r.links[i-1],li=document.createElement('li'),add=(tag,x,cl)=>{const e=document.createElement(tag);e.textContent=x;if(cl)e.className=cl;li.append(e)},E=r.errors.filter(e=>e.link===i);if(E.length)li.className='no';
    if(d){add('b',d.say);add('span',d.en+' (translation not checked)');add('span',d.id===my?'Signed by your own key.':d.met?`Signed by the key you saved as ${d.met}.`:`Signed by a key you do not know, ${nameOf(d.id)}. It calls itself a ${d.role}.`);add('span','Time given by the signer: '+d.time.replace('T',' ').replace('Z',' UTC'))}
    E.forEach(e=>add('span',e.m,'bad'));r.flags.filter(f=>f.link===i).forEach(f=>add('span',f.m));L.append(li)}
  chain=c;$('pact').hidden=false;const e=r.links.at(-1),forMe=e&&(e.to==='all'||e.to===my);$('tamper').hidden=!r.ok;$('pass').hidden=!(r.ok&&['claim','retell'].includes(e.kind)&&forMe);$('ayes').hidden=$('ano').hidden=!(r.ok&&e.kind==='question'&&e.to===my)}
$('proof').oninput=verify;$('cpproof').onclick=async()=>{const b=$('cpproof');try{await navigator.clipboard.writeText($('proof').value);b.textContent='Copied'}catch{b.textContent='Copying is blocked here'}setTimeout(()=>b.textContent='Copy the proof',1600)};
$('tamper').onclick=()=>{const c=structuredClone(chain),l=c.at(-1),d=P.decode(l.body),w=d.say.split(' '),b=P.witness(d.say).stack;if(d.kind!=='question'&&d.kind!=='answer'&&b.length&&b.at(-1).v!=='a')w[b.length-1]='a';else w[w.length-1]=w.at(-1)==='shëyen'?'shënó':w.at(-1)==='gun'?'dun':'gun';d.say=w.join(' ');l.body=P.encode(d);put(c)};
$('pass').onclick=()=>{const k=need(),d=P.decode(chain.at(-1).body),l=P.sign(P.draft({kind:'retell',key:k.pub,say:'e '+d.say,en:d.en,to:toId()},chain),k.sec);put([...chain,l])};
const reply=(w,en)=>()=>{const k=need();put([...chain,P.sign(P.draft({kind:'answer',key:k.pub,say:'shë'+w,en},chain),k.sec)])};$('ayes').onclick=()=>reply(YES,'Yes.')();$('ano').onclick=()=>reply(NO,'No.')();
load();window.KwatantreSign={verify}})();
