const {Kwatantre:S}=require('../site/ring.js'),fs=require('fs');
const X=JSON.parse(fs.readFileSync('data/ring/in.json'));
fs.writeFileSync('data/ring/out.json',JSON.stringify(X.map(x=>{const w=x.text.split(' ').map(S.parse);if(x.open)w.push([{o:'sh',v:'ë',n:0,h:0}]);return{...S.ring(w,{stance:x.stance||[],seal:x.seal?S.seal(w):null,open:x.open}),text:w.map(a=>S.word(a)).join(' ')}})));
