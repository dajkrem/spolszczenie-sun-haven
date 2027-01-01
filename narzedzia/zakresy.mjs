// Publiczny odczyt GitHuba. Bez checkoutu, bez wykonania kodu z badanych gałęzi.
import { execFileSync } from 'node:child_process';
import { pathToFileURL } from 'node:url';

const repo = 'dajkrem/spolszczenie-sun-haven';
const url = 'https://github.com/' + repo + '.git';
const git = (...args) => execFileSync('git', args, {
  encoding: 'utf8', maxBuffer: 32 * 1024 * 1024,
  env: {...process.env, GIT_TERMINAL_PROMPT:'0'}
});
const clean = s => JSON.stringify(s ?? '').replaceAll('::', ': :');

// Token jest opcjonalny. Bez niego GitHub pozwala na 60 zapytań na godzinę z jednego adresu IP.
const token = process.env.GH_TOKEN || process.env.GITHUB_TOKEN;
const headers = token ? {Authorization:'Bearer ' + token} : {};

async function list(endpoint) {
  const result = [];
  for (let page = 1; ; page++) {
    const addr = new URL('https://api.github.com/repos/' + repo + '/' + endpoint);
    addr.searchParams.set('per_page','100');
    addr.searchParams.set('page',String(page));
    const r = await fetch(addr, {headers, signal:AbortSignal.timeout(30000)});
    if (r.headers.get('x-ratelimit-remaining')==='0' && !r.ok)
      throw Error('Wyczerpany limit zapytań GitHub API. Spróbuj później albo ustaw GH_TOKEN.');
    if (!r.ok) throw Error('GitHub API ' + r.status + ' (' + endpoint + ')');
    const data = await r.json();
    if (!Array.isArray(data)) throw Error('Niepoprawna odpowiedź API');
    result.push(...data);
    if (data.length < 100) return result;
  }
}

export function sources(branches, pulls) {
  const main = branches.find(x=>x.name==='main')?.commit.sha;
  if (!main) throw Error('Nie znaleziono main');
  const work = pulls.map(p=>({
    label:'#'+p.number, title:p.title, sha:p.head.sha,
    ref:'refs/pull/'+p.number+'/head'
  }));
  for (const b of branches) {
    if (b.name==='main' || pulls.some(p=>p.head.repo?.full_name===repo &&
        p.head.ref===b.name && p.head.sha===b.commit.sha)) continue;
    work.push({label:'gałąź '+b.name, title:'bez PR', sha:b.commit.sha, ref:'refs/heads/'+b.name});
  }
  for (const sha of [main,...work.map(x=>x.sha)]) {
    if (!/^[a-f0-9]{40}$/.test(sha)) throw Error('Niepoprawny identyfikator commitu');
  }
  return {main,work};
}

// Czytamy identyfikatory i wartości wyłącznie jako dane. Nie wypisujemy tłumaczeń.
const files = new Map(), revisions = new Map();
function readRevision(sha) {
  if (revisions.has(sha)) return revisions.get(sha);
  const rows = new Map();
  const tree = git('ls-tree','-rz',sha,'--','tlumaczenie/');
  for (const line of tree.split('\0').filter(Boolean)) {
    const match = /^100(?:644|755) blob ([a-f0-9]{40})\t(.+\.json)$/u.exec(line);
    if (!match) {
      if (/\.json$/i.test(line)) throw Error('Nietypowa ścieżka w tlumaczenie/');
      continue;
    }
    const [,hash,file] = match;
    if (!files.has(hash)) {
      const obj = JSON.parse(git('cat-file','blob',hash));
      if (!obj || Array.isArray(obj) || typeof obj !== 'object') throw Error('Zły format: '+file);
      const data = Object.entries(obj).map(([id,row])=>{
        if (!/^[0-9a-f]{8}$/.test(row?.en) || typeof row?.en!=='string' ||
            typeof row.pl!=='string' || !row.pl.trim() || Object.keys(row).length!==2)
          throw Error('Niepoprawne en/pl: '+file+' / '+id);
        return [id, JSON.stringify([row.en,row.pl])];
      });
      files.set(hash,data);
    }
    for (const [id,value] of files.get(hash)) {
      if (rows.has(id)) throw Error('Powtórzony klucz '+id+' w '+rows.get(id).file+' i '+file);
      rows.set(id,{file,value});
    }
  }
  revisions.set(sha,rows);
  return rows;
}

// Pomijamy odziedziczone wpisy, ale wykrywamy też przeniesienie i usunięcie.
export function changed(base, head) {
  const ids = new Set([...base.keys(),...head.keys()]);
  return [...ids].filter(k=>base.get(k)?.value!==head.get(k)?.value ||
    base.get(k)?.file!==head.get(k)?.file);
}

export function report({main,work}, query='', only='') {
  const current = readRevision(main), owners = new Map(), conflicts = new Set();
  console.log('main', main, '| ID na main:',current.size);
  for (const {sha,label,title} of work) {
    const fork = git('merge-base',main,sha).trim();
    const base = readRevision(fork), head = readRevision(sha);
    const keys = changed(base,head);
    console.log(clean(label), sha.slice(0,8), clean(title), '| zmiany ID:',keys.length);
    for (const id of keys) {
      if (!owners.has(id)) owners.set(id, new Set());
      const set = owners.get(id);
      if (base.get(id)?.value!==current.get(id)?.value || base.get(id)?.file!==current.get(id)?.file)
        set.add('main po rozgałęzieniu');
      set.add(label);
      if (set.size>1) conflicts.add(id);
    }
  }
  if (only && !work.some(x=>x.label===only)) throw Error('Nie znaleziono otwartego PR '+only);
  const relevant=[...conflicts].filter(id=>!only || owners.get(id).has(only));
  console.log('ID w toku:',owners.size,'| kolizje:',relevant.length,only);
  for (const id of relevant.slice(0,50)) console.log('Kolizja',clean(id),clean([...owners.get(id)]));
  if (query) {
    const hits = [...new Set([...current.keys(),...owners.keys()])]
      .filter(id=>id.toLowerCase().includes(query.toLowerCase())).sort();
    console.log('Wyniki dla',clean(query),hits.length);
    for (const id of hits.slice(0,100)) console.log(clean(id),clean(current.get(id)?.file||''),clean([...(owners.get(id)||[])]));
    if (hits.length>100) console.log('Pokazano 100 wyników. Zawęź zapytanie.');
  }
  return relevant.length;
}

export function fetchRefs(snapshot, remote=url) {
  const refs=['refs/heads/main',...snapshot.work.map(x=>x.ref)];
  git('fetch','--no-tags','--no-recurse-submodules','--no-write-fetch-head','--refmap=',remote,...refs);
}

async function run() {
  const [branches,prs,issues] = await Promise.all(['branches','pulls?state=open','issues?state=open'].map(list));
  const snapshot = sources(branches,prs);
  for (const i of issues.filter(x=>!x.pull_request)) console.log('Issue',i.number,clean(i.title));
  if (git('rev-parse','--is-shallow-repository').trim()==='true')
    throw Error('Potrzebna pełna historia Git.');
  // Bez aktualizacji gałęzi roboczej, origin, indeksu, FETCH_HEAD i plików.
  fetchRefs(snapshot);
  const args=process.argv.slice(2);
  const focus=args[0]==='--pr';
  if (focus && !/^\d+$/.test(args[1])) throw Error('Podaj numer PR.');
  if (report(snapshot,focus?'':args.join(' '),focus?'#'+args[1]:'')) process.exitCode=2;
}
if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  run().catch(err=>{
    console.error('Niepełna kontrola. Sprawdź GitHub ręcznie.', clean(err.message));
    process.exitCode=1;
  });
}
