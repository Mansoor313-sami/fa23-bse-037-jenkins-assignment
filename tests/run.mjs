// Runs the portal tests and writes the raw results to reports/test-results.json.
// Exits with code 1 when any test fails, so Jenkins marks the build as FAILED.
import assert from 'node:assert/strict';
import {mkdir,writeFile} from 'node:fs/promises';
import {saveSubmission,listSubmissions,validateSubmission} from '../web/portal.mjs';

const memory=()=>{const data=new Map();return {getItem:key=>data.get(key)??null,setItem:(key,value)=>data.set(key,value)};};
const valid={name:'Mansoor Ahmad',registration:'FA23-BSE-037',title:'DevOps Assignment 03',url:'https://github.com/example/assignment'};

const cases=[
 ['Complete details and valid URL are saved and displayed',()=>{const store=memory();const result=saveSubmission(valid,store);assert.equal(result.ok,true);const rows=listSubmissions(store);assert.equal(rows.length,1);assert.equal(rows[0].registration,valid.registration);assert.equal(rows[0].url,valid.url);}],
 ['Missing registration number is rejected with a message',()=>{const store=memory();const result=saveSubmission({...valid,registration:''},store);assert.equal(result.ok,false);assert.match(result.errors.registration,/required/i);assert.equal(listSubmissions(store).length,0);}],
 ['Invalid submission URL is rejected and not saved',()=>{const store=memory();const result=saveSubmission({...valid,url:'not-a-valid-url'},store);assert.equal(result.ok,false);assert.match(result.errors.url,/valid/i);assert.equal(listSubmissions(store).length,0);}],
 ['All required fields reject blank and whitespace values',()=>{for(const field of Object.keys(valid)){assert.ok(validateSubmission({...valid,[field]:'   '})[field],`${field} accepted a blank value`);}}],
 ['Unsafe URL protocols are rejected',()=>{for(const url of ['javascript:alert(1)','file:///C:/secret','ftp://example.com/file','https://']){assert.ok(validateSubmission({...valid,url}).url,`${url} was accepted`);}}],
 ['Multiple submissions survive a fresh read in latest first order',()=>{const store=memory();saveSubmission(valid,store);saveSubmission({...valid,title:'Second assignment'},store);const rows=listSubmissions(store);assert.equal(rows.length,2);assert.equal(rows[0].title,'Second assignment');assert.equal(rows[1].title,valid.title);}],
 ['Invalid attempt does not change an existing saved record',()=>{const store=memory();saveSubmission(valid,store);const before=JSON.stringify(listSubmissions(store));saveSubmission({...valid,url:'broken'},store);assert.equal(JSON.stringify(listSubmissions(store)),before);}],
 ['Valid input is trimmed before saving',()=>{const store=memory();saveSubmission({...valid,name:'  Mansoor Ahmad  '},store);assert.equal(listSubmissions(store)[0].name,'Mansoor Ahmad');}]
];

const tests=[];
for(const [name,execute] of cases){
  const start=performance.now();
  let failure=null;
  try{await execute();}catch(error){failure=error.message;}
  tests.push({name,result:failure===null?'passed':'failed',failure_message:failure,duration_ms:Math.round(performance.now()-start)});
  console.log(`${failure===null?'PASS':'FAIL'} ${name}${failure===null?'':'\n     '+failure.split('\n')[0]}`);
}
const failed=tests.filter(test=>test.result==='failed').length;
await mkdir('reports',{recursive:true});
await writeFile('reports/test-results.json',JSON.stringify(tests,null,2)+'\n');
console.log(`\n${tests.length-failed} passed, ${failed} failed, ${tests.length} total`);
process.exitCode=failed?1:0;
