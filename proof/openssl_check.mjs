// Independent check: OpenSSL 3.5 or later verifies a signature made inside a Secure Enclave. Run: node openssl_check.mjs
import{decode}from'./proof.js';import{readFileSync,writeFileSync,mkdtempSync}from'fs';import{execFileSync}from'child_process';import{tmpdir}from'os';
const W=mkdtempSync(tmpdir()+'/kwatantre-'),l=JSON.parse(readFileSync('enclave.json'))[0],d=decode(l.body),pre=Buffer.from('308207b2300b0609608648016503040312038207a100','hex');
writeFileSync(W+'/k',Buffer.concat([pre,Buffer.from(d.key,'base64')]));writeFileSync(W+'/s',Buffer.from(l.sig,'base64'));
const run=b=>{writeFileSync(W+'/m',b);try{execFileSync('openssl',['pkeyutl','-verify','-pubin','-keyform','DER','-inkey',W+'/k','-rawin','-in',W+'/m','-sigfile',W+'/s','-pkeyopt','hexcontext-string:'+Buffer.from('kwatantre-proof/1/'+d.custody).toString('hex')],{stdio:'pipe'});return true}catch{return false}};
console.log('original accepted:',run(l.body),'| altered accepted:',run(l.body+' '));
