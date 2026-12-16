/* English -> Kwatantre, the same rules as the Python compiler, with a word table instead of a tagger. */
(function(root){
const BE=new Set('am is are'.split(' ')),DO=new Set('do does did'.split(' ')),SUBJ=new Set('i you he she it we they this that who what there here where how one'.split(' ')),HAVE=new Set('have has had having'.split(' ')),BEX=new Set("am is are was were be been being 's 're 'm".split(' '));
const SAY=new Set('say says said think thinks thought know knows knew believe believes hope hopes tell tells told me him her us them sure afraid glad'.split(' '));
const CT={"n't":'not',"'ll":'will',"'re":'are',"'ve":'have',"'m":'am',"'d":'would'};
let W=new Map();
function load(rows){W=new Map(rows.map(r=>{const o={main:r[1],root:r[2],cell:r[3],out:r[4],alt:{}};for(let i=5;i<r.length;i+=4)o.alt[r[i]]={root:r[i+1],cell:r[i+2],out:r[i+3]};o.alt[r[1]]={root:r[2],cell:r[3],out:r[4]};return[r[0],o]}))}
function tokens(s){
  const out=[];for(const m of s.replace(/[’‘]/g,"'").matchAll(/\d[\d,]*(?:\.\d+)?|%|[\p{L}]+(?:['-][\p{L}]+)*|[.,;:!?]/gu)){
    let t=m[0],l=t.toLowerCase(),x;
    if(l==="can't")out.push(['can'],['not']);else if(l==="won't")out.push(['will'],['not']);else if(l==='cannot')out.push(['can'],['not']);else if(l==="let's")out.push(['let'],['us']);
    else if(x=l.match(/^(.+)(n't|'ll|'re|'ve|'m|'d|'s)$/))out.push([x[1],t.slice(0,x[1].length)],[CT[x[2]]||"'s"]);else out.push([l,t])}
  return out.map(([l,t])=>({l,t:t||l}))}
const DIG=[];for(const o of 'p t k f s m n l r b'.split(' '))for(const n of['','n'])for(const v of'aeiou')DIG.push(o+v+n);
function number(d){d=d.replace(/,/g,'');if(d.length%2)d='0'+d;const p=d.match(/../g);return p.map((q,i)=>(i<p.length-1?'jë':'chë')+DIG[+q])}
/* names are written by sound, one legal syllable at a time */
function name(t){
  let s=t.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g,'').replace(/ß/g,'ss').replace(/ph/g,'f').replace(/ck|q/g,'k').replace(/tch/g,'ch').replace(/x/g,'ks').replace(/th/g,'t').replace(/c(?=[eiy])/g,'s').replace(/c(?!h)/g,'k').replace(/([bdfgjklmnprstvz])\1/g,'$1').replace(/[^a-z]/g,'');
  const out=[],ON=/^(sh|ch|[pbkgfvmnl]y|[pbtdkgfvsmnl]w|[pbkgf][lr]|[td]r|[bdfghjklmnprstvwyz])/;
  while(s){let o=(s.match(ON)||[''])[0];s=s.slice(o.length);if(o.length===2&&!/^(sh|ch)$/.test(o)&&!/^[aeiouy]/.test(s)){s=o[1]+s;o=o[0]}
    if(!o)o='h';let v=(s.match(/^[aeiou]+/)||[''])[0];if(v)s=s.slice(v.length);else if(/^y/.test(s)&&!/^y[aeiou]/.test(s)){v='i';s=s.slice(1)}
    v=v?v[0]:'ë';if(/y$/.test(o)&&v==='i')o=o.length>1?o[0]:'h';if(/w$/.test(o)&&v==='u')o=o.length>1?o[0]:'h';
    let n='';if(/^n(?![aeiouy])/.test(s)){n='n';s=s.slice(1)}else if(/^m(?=[pb])/.test(s)){n='n';s=s.slice(1)}
    out.push(o+v+n);if(out.length>11)break}
  return out}
function speak(text){
  const T=tokens(text),out=[];let carry=null;
  const isV=i=>{const w=T[i]&&W.get(T[i].l);return!!(w&&w.alt.V)};
  for(let i=0;i<T.length;i++){const{l,t}=T[i],p=T[i-1]?.l,nx=T[i+1]?.l;
    if(/^[.,;:!?]$/.test(l))continue;
    if(/^\d/.test(l)){const[a,b]=l.split('.'),n=x=>x.forEach(([w,g])=>out.push({w,g,kind:'number'}));n(number(a).map((w,i)=>[w,i?'':a]));if(b)n([[W.get('point').out,'point'],...[...b].map(c=>[number(c)[0],c])]);continue}
    if(l==='%'){out.push({w:W.get('percent').out,g:'percent',kind:'word'});continue}
    if(l==='a'||l==='an'||l==='the')continue;
    if(BE.has(l))continue;
    if(l==="'s"){if(SUBJ.has(p))continue;const o=W.get("'s");out.push({w:POSS,g:"'s",kind:'word'});continue}
    if(l==='that'&&SAY.has(p)&&nx&&!/^[.,;:!?]$/.test(nx))continue;
    if(l==='to'&&isV(i+1)&&!HAVE.has(p)&&p!=='ought'&&p!=='used')continue;
    if(DO.has(l)){let v=0;for(let j=i+1;j<Math.min(T.length,i+4);j++){if(/^[.,;:!?]$/.test(T[j].l))break;if(isV(j)&&!SUBJ.has(T[j].l)&&T[j].l!=='not'){v=1;break}}if(v){if(l==='did')carry='D';continue}}
    const w=W.get(l==='ai'?'machine':l);
    if(!w){const s=name(t);if(s.length)out.push({w:s.join('|'),g:t,kind:'name'});continue}
    let r={root:w.root,cell:w.cell,out:w.out};
    if(carry&&w.alt.V){const past=PAST.get(w.alt.V.root);if(past)r={root:w.alt.V.root,cell:1,out:past};carry=null}
    else if((w.main==='D'||w.alt.D)&&w.alt.N){let j=i-1;while(j>=0&&(T[j].l==='not'||SUBJ.has(T[j].l)||/ly$/.test(T[j].l)))j--;if(j>=0&&(HAVE.has(T[j].l)||BEX.has(T[j].l)))r=w.alt.N;else if(w.alt.D)r=w.alt.D}
    else if(w.alt.V&&w.main!=='V'&&p==='to')r=w.alt.V;
    if(r.out)out.push({w:r.out,g:r.root+['',' (past or plural)',' (done)',' (-ing)'][r.cell],kind:'word'})}
  return out}
let PAST=new Map(),POSS='ta';
function index(back){PAST=new Map(back.filter(b=>b[2]===1).map(b=>[b[1],b[0]]));const q=back.find(b=>b[1]==='+OF');if(q)POSS=q[0]}
root.Speak={load,index,speak,name,number,tokens};
})(typeof module!=='undefined'?module.exports:globalThis);
