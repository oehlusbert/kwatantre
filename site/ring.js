/* Kwatantre ring script. One geometry for page, figures and tests.
   A syllable is drawn in a cell: u runs along the ring, v away from it.
   Pitch decides the side: high = vowel outside the ring, low = vowel inside. */
(function(root){
const MAN={p:[-1,0],b:[-1,1],f:[-1,2],v:[-1,3],m:[-1,4],w:[-1,5],t:[0,0],d:[0,1],s:[0,2],z:[0,3],n:[0,4],l:[0,5],r:[0,6],k:[1,0],g:[1,1],h:[1,2],y:[1,5]};
const arc=(cx,cy,r,a,b,n=28)=>Array.from({length:n+1},(_,i)=>{const t=(a+(b-a)*i/n)*Math.PI/180;return[cx+r*Math.cos(t),cy+r*Math.sin(t)]});
function split(o){return o in MAN||['sh','ch','j'].includes(o)?[o,'']:[o[0],o.slice(1)]}
function vowel(v){ // centred on 0,0; radius about .2
  if(v==='a')return[{p:arc(0,0,.2,0,360)}];
  if(v==='e')return[{p:arc(0,.08,.22,180,360)}];
  if(v==='u')return[{p:arc(0,-.08,.22,0,180)}];
  if(v==='i')return[{p:[[0,-.24],[0,.24]]}];
  if(v==='o')return[{p:arc(0,0,.24,0,360)},{d:[0,0,.075]}];
  return[{p:[[-.22,0],[.22,0]]}]}
function glyph(s){ // local primitives, v>0 = vowel side
  const[c,m]=split(s.o),out=[];
  for(const q of vowel(s.v))out.push(q.p?{p:q.p.map(([x,y])=>[x,y+.46])}:{d:[q.d[0],q.d[1]+.46,q.d[2]]});
  if(s.n)out.push({d:[0,.88,.085]});
  if(!(c in MAN)){ // hush: a wave with no stem
    out.push({p:arc(0,0,.34,180,360)});
    if(c==='ch')out.push({p:arc(0,-.06,.6,205,335)});
    if(c==='j')out.push({d:[0,-.62,.085]});
    return out}
  const[lean,h]=MAN[c],x=lean*.26,y=-.82;out.push({p:[[0,0],[x,y]]});
  if(h===1)out.push({p:[[x-.22,y],[x+.22,y]]});
  if(h===2)out.push({p:[[x,y],[x-.24,y+.2]]});
  if(h===3)out.push({p:[[x-.22,y+.2],[x,y],[x+.22,y+.2]]});
  if(h===4)out.push({p:arc(x,y-.13,.13,0,360)});
  if(h===5)out.push({p:[[x-.22,y-.17],[x,y],[x+.22,y-.17]]});
  if(h===6)out.push({p:[[-.2,-.48],[.2,-.48]]},{p:[[-.2,-.66],[.2,-.66]]});
  if(m==='y')out.push({p:[[-.36,-.16],[-.12,-.16]]});
  if(m==='w')out.push({p:[[-.36,-.16],[.36,-.16]]});
  if(m==='l')out.push({d:[-.26,-.2,.075]});
  if(m==='r')out.push({d:[-.26,-.2,.075]},{d:[.26,-.2,.075]});
  return out}
/* words: [[syllable,...],...]; stance: [{v,n,h},...] outermost retelling first; seal: 0..23 or null */
function ring(words,{stance=[],seal=null,open=false}={}){
  const N=words.reduce((a,w)=>a+w.length,0),step=2*Math.PI/(N+1),R=1,cell=Math.min(step*R*.98,.36),P=[];
  const at=(k)=>-Math.PI/2+step*(k+1),put=(k,u,v)=>{const a=at(k),r=R+v*cell,t=u*cell;return[r*Math.cos(a)-t*Math.sin(a),r*Math.sin(a)+t*Math.cos(a)]};
  let k=0;
  for(const w of words){
    const a=at(k)-step*.40,b=at(k+w.length-1)+step*.40;P.push({p:arc(0,0,R,a*180/Math.PI,b*180/Math.PI,Math.max(24,w.length*16)),w:1,k});
    for(const s of w){const f=s.h?1:-1;for(const q of glyph(s)){
      if(q.p)P.push({p:q.p.map(([u,v])=>put(k,u,v*f)),w:1,k});else{const c=put(k,q.d[0],q.d[1]*f);P.push({d:[c[0],c[1],q.d[2]*cell],k})}}k++}}
  // the rim: closed for a statement, open for a question
  const rim=R+1.22*cell;
  if(open){const g=at(N-1)*180/Math.PI+step*26;P.push({p:arc(0,0,rim,-90+step*20,g,160),w:.6})}else P.push({p:arc(0,0,rim,-90,270,180),w:.6});
  if(seal!==null){const a=-Math.PI/2+seal*Math.PI/12;for(let i=0;i<24;i++){const t=-Math.PI/2+i*Math.PI/12;P.push({p:[[rim*1.03*Math.cos(t),rim*1.03*Math.sin(t)],[rim*1.055*Math.cos(t),rim*1.055*Math.sin(t)]],w:.5})}P.push({d:[rim*1.09*Math.cos(a),rim*1.09*Math.sin(a),.035],seal:1})}
  // the witness: innermost = origin, every retelling adds a ring
  const st=[...stance].reverse(),r0=Math.min(.2,.565/(Math.SQRT2*(1+.62*Math.max(0,st.length-1)))); // the outermost square must never touch the signs
  st.forEach((s,i)=>{const r=r0*(1+.62*i),seg=s.h?[[8,82],[98,172],[188,262],[278,352]]:[[0,360]];
    if(s.n){const q=r*1.0,S=[[-q,-q],[q,-q],[q,q],[-q,q],[-q,-q]];for(let e=0;e<4;e++){const A=S[e],B=S[e+1],t=s.h?.22:0;P.push({p:[[A[0]+(B[0]-A[0])*t,A[1]+(B[1]-A[1])*t],[B[0]+(A[0]-B[0])*t,B[1]+(A[1]-B[1])*t]],w:1,core:1})}}
    else for(const[a,b]of seg)P.push({p:arc(0,0,r,a-90,b-90,72),w:1,core:1});
    if(i===0)for(const q of vowel(s.v))P.push(q.p?{p:q.p.map(([x,y])=>[x*r0*2.1,-y*r0*2.1]),w:1.2,core:1}:{d:[q.d[0]*r0*2.1,-q.d[1]*r0*2.1,q.d[2]*r0*2.1],core:1})});
  return{prims:P,extent:rim*1.16,cell}}
const CONS='p b t d k g f v s z m n l r h y w sh ch j'.split(' '),MOD={'':0,y:5,w:10,l:15,r:20},VOW='aeiouë';
const val=s=>{const[c,m]=split(s.o);return(CONS.indexOf(c)+MOD[m]+VOW.indexOf(s.v)*4+(s.n?2:0)+(s.h?1:0))%24};
const seal=words=>words.flat().reduce((a,s)=>a+val(s),0)%24;
const vowelOf=i=>({v:VOW[i>>2],n:i>>1&1,h:i&1});
const ACC={á:'a',é:'e',í:'i',ó:'o',ú:'u',ế:'ë'},HI=Object.fromEntries(Object.entries(ACC).map(([a,b])=>[b,a]));
const parse=w=>[...w.matchAll(/(sh|ch|[bcdfghjklmnprstvwyz][ywlr]?)([aeiouëáéíóúế])(n(?![aeiouëáéíóúếyw]))?/g)].map(m=>({o:m[1],v:ACC[m[2]]||m[2],n:m[3]?1:0,h:m[2]in ACC?1:0}));
const spell=s=>s.o+(s.h?HI[s.v]:s.v)+(s.n?'n':'');
const word=w=>w.map((s,i)=>spell(s)+(s.n&&w[i+1]&&'yw'.includes(w[i+1].o[0])?"'":'')).join('');
const bare=s=>(s.h?HI[s.v]:s.v)+(s.n?'n':'');
root.Kwatantre={ring,glyph,seal,val,vowelOf,parse,spell,word,bare,split,CONS,MOD,VOW};
})(typeof module!=='undefined'?module.exports:globalThis);
