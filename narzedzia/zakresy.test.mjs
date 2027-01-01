import {test} from 'node:test';
import assert from 'node:assert/strict';
import {execFileSync} from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {changed, sources, report, fetchRefs} from './zakresy.mjs';

test('przeniesienia, korekty, dodanie i usunięcie', () => {
  const x = {value:'tekst', file:'a'};
  const a = new Map([['A',x],['B',x],['C',x],['D',x]]);
  const b = new Map([['A',x],['B',{...x,file:'b'}],['C',{...x,value:'inny'}],['E',x]]);
  assert.deepEqual(changed(a,b),['B','C','D','E']);
});

test('PR z forka nie zasłania gałęzi w głównym repozytorium', () => {
  const sha='1'.repeat(40);
  const branches=['main','test'].map(name=>({name,commit:{sha}}));
  const head={ref:'test',sha,repo:{full_name:'tester/fork'}};
  assert.equal(sources(branches,[{head,number:4}]).work.length,2);
  head.repo.full_name='dajkrem/spolszczenie-sun-haven';
  assert.equal(sources(branches,[{head,number:4}]).work.length,1);
});

test('prawdziwe gałęzie Git, wspólny przodek i równoległe zmiany', t => {
  const old=process.cwd(), tmp=fs.mkdtempSync(path.join(os.tmpdir(),'sunhaven-zakresy-'));
  t.after(()=>{process.chdir(old);fs.rmSync(tmp,{recursive:true,force:true});});
  process.chdir(tmp);
  const git=(...args)=>execFileSync('git',args,{encoding:'utf8'}).trim();
  git('init','-q','-b','main');
  git('config','user.name','Test');
  git('config','user.email','test@example.invalid');
  git('config','commit.gpgsign','false');
  fs.mkdirSync('tlumaczenie');
  const write=(name,id,pl)=>{
    fs.writeFileSync('tlumaczenie/'+name+'.json',JSON.stringify({[id]:{en:'abcdef12',pl}}));
    git('add','tlumaczenie');
    git('commit','-qm',name);
    return git('rev-parse','HEAD');
  };
  const main=write('wspolny','A','Tekst');
  git('switch','-qc','jeden');
  const one=write('a','B','Raz');
  git('switch','-qc','dwa','main');
  const two=write('b','C','Dwa');
  const three=write('c','B','Trzy');
  const work=[{label:'#1',sha:one,ref:'refs/pull/1/head'},{label:'#2',sha:two,ref:'refs/heads/dwa'}];
  git('update-ref','refs/pull/1/head',one);
  const bundle=path.join(tmp,'.git','test.bundle');
  git('bundle','create',bundle,'refs/heads/main',...work.map(x=>x.ref));
  fetchRefs({main,work},bundle);
  assert.equal(git('branch','--show-current'),'dwa');
  assert.equal(git('status','--porcelain'),'');
  assert.equal(fs.existsSync('.git/FETCH_HEAD'),false);
  assert.equal(report({main,work}),0);
  work[1].sha=three;
  assert.equal(report({main,work},'B','#1'),1);
  assert.equal(report({main:one,work:[work[1]]}),1);
  assert.throws(()=>report({main,work},'','#99'),/Nie znaleziono/);
});
