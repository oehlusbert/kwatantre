const $=i=>document.getElementById(i),S=Kwatantre,NS='http://www.w3.org/2000/svg';
const WAYS=[['a','I saw or heard it'],['e','I was told'],['i','I worked it out'],['o','I remember it'],['u','I feel it'],['ë','I am imagining it']];
const st={text:$('txt').value,how:'a',who:0,sure:1,told:0,ans:null,slip:null};let BACK=new Map(),YES='yen',NO='nó',ready=false;
function svg(o,{hi=-1,ansK=99,names=new Set(),label='',bold=1}={}){
  const e=o.extent,s=document.createElementNS(NS,'svg');s.setAttribute('viewBox',`${-e} ${-e} ${2*e} ${2*e}`);s.setAttribute('role','img');s.setAttribute('aria-label',label);const lw=.085*Math.max(o.cell,.13)*bold;
  for(const p of o.prims){const col=p.core||p.seal?'var(--seal)':p.k===hi?'var(--seal)':p.k>=ansK?'var(--other)':names.has(p.k)?'var(--soft)':'var(--ink)';let n;
    if(p.p){n=document.createElementNS(NS,'polyline');n.setAttribute('points',p.p.map(q=>q.map(v=>v.toFixed(4)).join()).join(' '));n.setAttribute('fill','none');n.setAttribute('stroke-width',(lw*(p.w||1)).toFixed(4));n.setAttribute('stroke-linecap','round');n.setAttribute('stroke-linejoin','round');n.style.stroke=col}
    else{n=document.createElementNS(NS,'circle');n.setAttribute('cx',p.d[0]);n.setAttribute('cy',p.d[1]);n.setAttribute('r',p.d[2]);n.style.fill=col}s.append(n)}
  return s}
const syls=w=>w.includes('|')?w.split('|').flatMap(S.parse):S.parse(w);
function build(){
  const q=/\?\s*$/.test(st.text),W=Speak.speak(st.text).slice(0,26),words=W.map(x=>syls(x.w)),names=new Set();let k=0;
  W.forEach((x,i)=>{for(const _ of words[i]){if(x.kind==='name')names.add(k);k++}});
  const stance=q?[]:[...Array(st.told).fill({v:'e',n:0,h:0}),{v:st.how,n:st.who,h:st.sure?0:1}];let ansK=99;
  if(q&&st.ans){ansK=k;words.push([{o:'sh',v:'ë',n:0,h:0},...S.parse(st.ans==='yes'?YES:NO)])}
  return{q,W,words,names,stance,ansK,n:k}}
const shown=(x,w)=>x.kind==='name'?(t=>t[0].toUpperCase()+t.slice(1))(w.map(S.spell).join('')):S.word(w);
function draw(){
  if(!ready)return;const b=build();$('claim').hidden=b.q;$('ask').hidden=!b.q;$('yes').setAttribute('aria-pressed',st.ans==='yes');$('no').setAttribute('aria-pressed',st.ans==='no');
  if(!b.words.length){$('ring').replaceChildren();$('say').textContent='';$('gloss').textContent='Type a sentence and its ring appears here.';return}
  const open=b.q&&!st.ans,good=S.seal(b.words);let hi=-1,words=b.words;
  if(st.slip){words=b.words.map(w=>w.map(s=>({...s})));const[i,j,s]=st.slip;if(words[i]?.[j]){words[i][j]=s;hi=words.slice(0,i).reduce((a,w)=>a+w.length,0)+j}else st.slip=null}
  const o=S.ring(words,{stance:b.stance,seal:open?null:good,open});$('ring').replaceChildren(svg(o,{hi,ansK:b.ansK,names:b.names,label:'Kwatantre ring for: '+st.text}));
  const say=$('say');say.replaceChildren();const red=t=>{const e=document.createElement('b');e.textContent=t;return e};
  if(b.stance.length)say.append(red(b.stance.map(S.bare).join(' ')),'  ');
  words.forEach((w,i)=>{if(i)say.append(' ');const x=b.W[i],t=x?shown(x,w):null;if(!x){const e=document.createElement('i');e.textContent=S.word(w.slice(1));say.append('shë',e)}else if(st.slip&&st.slip[0]===i)say.append(red(t));else say.append(t)});
  if(open)say.append(' shë…');else say.append('  ',red(S.bare(S.vowelOf(good))));
  $('gloss').textContent=b.W.map(x=>x.g).filter(Boolean).join(' · ');
  const N=$('note');N.replaceChildren();
  if(st.slip){const i=st.slip[0],w=S.word(words[i]),m=BACK.get(w),s=document.createElement('strong');s.textContent=`The seal says ${good}, the sounds add up to ${S.seal(words)}.`;N.append(`You heard “${w}”${m?`, which means “${m}”,`:', which is no word,'} instead of “${b.W[i]?b.W[i].g:'the answer'}”. `,s,' Ask again.')}
  else if(b.q)N.textContent=st.ans?'Closed. The last word has two speakers: you began it, they finished it.':'A question ends on an unfinished word, shë. If a machine finishes it for you, it does not count as your answer.';
  else N.textContent=(st.told?`The outer ${st.told>1?'frames are':'frame is'} retelling. `:'')+(st.who?'The square centre says a machine found this out':'The round centre says a person found this out')+(st.sure?'.':', and the broken line says they are not sure.')}
function pick(box,list,get,set){list.forEach(([v,t])=>{const b=document.createElement('button');b.type='button';b.id=box+'-'+v;b.textContent=t;b.onclick=()=>{set(v);st.slip=null;sync()};b.dataset.v=v;$(box).append(b)});pick.all.push(()=>[...$(box).children].forEach(b=>b.setAttribute('aria-pressed',String(get())===b.dataset.v)))}pick.all=[];
pick('how',WAYS,()=>st.how,v=>st.how=v);pick('who',[[0,'A person'],[1,'A machine']],()=>st.who,v=>st.who=v);pick('sure',[[1,'Sure'],[0,'Not sure']],()=>st.sure,v=>st.sure=v);
function sync(){pick.all.forEach(f=>f());$('times').textContent=st.told===1?'1 time':st.told+' times';$('less').disabled=!st.told;$('more').disabled=st.told>4;draw()}
$('txt').oninput=e=>{st.text=e.target.value;st.ans=null;st.slip=null;sync()};$('f').onsubmit=e=>e.preventDefault();
$('less').onclick=()=>{st.told=Math.max(0,st.told-1);st.slip=null;sync()};$('more').onclick=()=>{st.told=Math.min(5,st.told+1);st.slip=null;sync()};
$('yes').onclick=()=>{st.ans='yes';st.slip=null;sync()};$('no').onclick=()=>{st.ans='no';st.slip=null;sync()};
const ON=['',...'p b t d k g f v s z m n l r h y w'.split(' ')],MODS={y:'pbkgfvmnl',w:'pbtdkgfvsmnl',l:'pbkgf',r:'pbtdkgf'};
const legal=o=>{const[c,m]=S.split(o);return!m||MODS[m].includes(c)};
$('slip').onclick=()=>{const b=build();if(!b.words.length)return;
  if(b.q&&!st.ans){$('note').textContent='An open question has no seal yet. Answer it first.';return}
  const C=[];b.words.forEach((w,i)=>w.forEach((s,j)=>{if(!b.W[i]||b.W[i].kind==='name')return;const[c,m]=S.split(s.o),hush=['sh','ch','j'].includes(c),alt=[];
    for(const v of S.VOW)alt.push({...s,v});alt.push({...s,n:1-s.n},{...s,h:1-s.h});for(const d of hush?['sh','ch','j']:ON.slice(1))if(legal(d+m))alt.push({...s,o:d+m});
    for(const a of alt){const[q,r]=S.split(a.o);if(S.spell(a)===S.spell(s)||(q==='y'||r==='y')&&a.v==='i'||(q==='w'||r==='w')&&a.v==='u')continue;const w2=w.map((x,y)=>y===j?a:x),g=BACK.get(S.word(w2));C.push([i,j,a,g?1:0])}}));
  const R=C.filter(c=>c[3]),P=R.length?R:C;if(!P.length)return;st.slip=P[Math.random()*P.length|0].slice(0,3);draw()};
$('copy').onclick=async()=>{try{await navigator.clipboard.writeText($('say').textContent.replace(/ /g,'').replace(/ +/g,' ').trim()+'\n'+st.text);$('copy').textContent='Copied'}catch{$('copy').textContent='Copying is blocked here'}setTimeout(()=>$('copy').textContent='Copy the words',1600)};
async function png(){const cs=getComputedStyle(document.documentElement),c=document.createElement('canvas'),Z=1400;c.width=Z;c.height=1600;const x=c.getContext('2d'),v=n=>cs.getPropertyValue(n).trim();x.fillStyle=v('--paper');x.fillRect(0,0,Z,1600);
  const g=$('ring').querySelector('svg'),e=-g.viewBox.baseVal.x,k=620/e;x.lineCap=x.lineJoin='round';for(const n of g.children){const col=getComputedStyle(n);if(n.tagName==='polyline'){x.strokeStyle=col.stroke;x.lineWidth=n.getAttribute('stroke-width')*k;x.beginPath();n.getAttribute('points').split(' ').forEach((p,i)=>{const[a,b]=p.split(',');x[i?'lineTo':'moveTo'](Z/2+a*k,690+b*k)});x.stroke()}else{x.fillStyle=col.fill;x.beginPath();x.arc(Z/2+n.getAttribute('cx')*k,690+n.getAttribute('cy')*k,n.getAttribute('r')*k,0,7);x.fill()}}
  x.textAlign='center';const fit=(t,y,s,f)=>{do{x.font=`${s}px ${f}`;s-=2}while(x.measureText(t).width>Z-120&&s>20);x.fillText(t,Z/2,y)};x.fillStyle=v('--ink');fit($('say').textContent.replace(/ /g,' '),1420,62,'Alegreya, Georgia, serif');x.fillStyle=v('--soft');fit(st.text,1500,40,'"Alegreya Sans", sans-serif');return new Promise(r=>c.toBlob(r,'image/png'))}
if(!window.claude){$('save').hidden=false;$('save').onclick=async()=>{const u=URL.createObjectURL(await png()),l=document.createElement('a');l.href=u;l.download='kwatantre-ring.png';l.click();setTimeout(()=>URL.revokeObjectURL(u),5000)}}
window.claude?.use?.('downloads').then(d=>{if(!d)return;$('save').hidden=false;$('save').onclick=async()=>{try{await d.save({filename:'kwatantre-ring.png',data:await png()})}catch(e){if(e?.code!=='declined')$('note').textContent='The image could not be saved here. A screenshot works.'}}}).catch(()=>{});
function guide(){const w=t=>t.split(' ').map(S.parse),a=(v,n=0,h=0)=>({v,n,h}),K=[['The ring','Read clockwise from the top. Each break in the ring starts a new word.',w('nwa bra tán'),{seal:S.seal(w('nwa bra tán'))}],['The centre','Who found out, and how. Round is a person, square is a machine, a broken line is doubt.',w('nwa bra tán'),{stance:[a('ë',1,1)]}],['The frames','Each retelling adds one. A rumour looks like a rumour.',w('nwa bra tán'),{stance:[a('e'),a('e'),a('a')]}],['The gap','A question stays open until somebody else closes it.',w('má yó ze'),{open:true}]];
  for(const[h,p,x,o]of K){const d=document.createElement('div'),t=document.createElement('h3'),q=document.createElement('p');t.textContent=h;q.textContent=p;d.append(svg(S.ring(x,o),{label:h,bold:1.5}),t,q);$('key').append(d)}}
async function records(){const G=await(await fetch('gallery.json')).json();let cur=null;G.forEach((g,i)=>{const q=g.t.endsWith('?'),w=g.w.split(' ').map(S.parse),n=w.flat().length;if(g.a)w.push([{o:'sh',v:'ë',n:0,h:0},...S.parse(g.a)]);const stn=g.s.map(x=>({v:x[0],n:x.length>1?1:0,h:0})),li=document.createElement('li'),d=document.createElement('div'),a=document.createElement('strong'),b=document.createElement('span'),p=document.createElement('button');
  a.textContent=[...g.s,g.w].join(' ')+(q?' shë'+(g.a||'…'):'');b.textContent=g.t+' '+g.c;p.type='button';p.textContent='Play';p.setAttribute('aria-label','Play: '+g.t);const au=new Audio(`say${i}.mp3`);au.preload='none';p.onclick=()=>{if(cur&&cur!==au){cur.pause();cur.currentTime=0}cur=au;au.currentTime=0;au.play().catch(()=>p.textContent='No sound here')};
  d.append(a,b);li.append(svg(S.ring(w,{stance:stn,open:q&&!g.a,seal:null}),{ansK:g.a?n:99,label:g.t,bold:1.9}),d,p);$('rec').append(li)})}
async function boot(d){if(d&&typeof d==='object'){Object.assign(st,d);st.slip=null;$('txt').value=st.text}
  guide();sync();records().catch(()=>{});try{const[w,b]=await Promise.all(['words.json','back.json'].map(async f=>{const r=await fetch(f);if(!r.ok)throw 0;return r.json()}));Speak.load(w);Speak.index(b);BACK=new Map(b.slice().reverse().map(([x,g,c])=>[x,(g==='+OF'?"'s":g)+['',' (past or plural)',' (done)',' (-ing)'][c]]));YES=w.find(r=>r[0]==='yes')?.[4]||YES;NO=w.find(r=>r[0]==='no')?.[4]||NO;ready=true;sync()}catch{$('gloss').textContent='The word list did not load. Reload the page to try again.'}}
window.claude?.hot?.snapshot?.(()=>({text:st.text,how:st.how,who:st.who,sure:st.sure,told:st.told,ans:st.ans}));
window.claude?.hot?.ready?window.claude.hot.ready(boot):boot(window.claude?.hot?.data);
