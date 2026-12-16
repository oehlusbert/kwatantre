const fs=require('fs'),{Speak}=require('../site/speak.js'),{Kwatantre:S}=require('../site/ring.js');
Speak.load(JSON.parse(fs.readFileSync('site/words.json')));Speak.index(JSON.parse(fs.readFileSync('site/back.json')));
let ok=0,n=0;for(const[e,s]of JSON.parse(fs.readFileSync('data/webcheck.json'))){const a=Speak.speak(e).map(x=>x.w).join(' '),b=s.replace(/ [.,?]/g,'');n++;if(a===b)ok++;else console.log(e,'\n  js',a,'\n  py',b)}
console.log(ok,'of',n,'match python');
for(const t of['Maximilian','Grace','Xavier','Nguyen','Wolfgang','Yvonne','Schwarz','Thomas'])console.log(t,Speak.name(t).join('-'));
for(const t of["I don't know what you're doing.","She's my sister's friend.","I have seen it.","He didn't eat the 1984 apples.","An AI wrote this.","May I come in?"])console.log(t,'=>',Speak.speak(t).map(x=>x.w+'['+x.g+']').join(' '));
const L=JSON.parse(fs.readFileSync('data/ring/syl.json')).map(([o,v,n,h])=>S.spell({o,v,n,h}));const A=new Set(L);let bad=0;for(const w of fs.readFileSync(__dirname+'/names.txt','utf8').split('\n').filter(Boolean))for(const s of Speak.name(w))if(!A.has(s)){bad++;if(bad<8)console.log('illegal',w,s)}console.log('illegal name syllables',bad);
const num=t=>Speak.speak(t).map(x=>x.w).join(' '),D=['0.6%','0.06%','6%','60%','0.6','6.0','1984','19.84'].map(num);console.log('decimals all different',new Set(D).size===D.length,'|',D[0],'|',D[1]);if(new Set(D).size!==D.length||ok!==n||bad)process.exitCode=1;
