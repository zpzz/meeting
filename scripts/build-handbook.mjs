import { readFile, mkdir, writeFile, mkdtemp } from 'node:fs/promises';
import { createHash } from 'node:crypto';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import bank from '../site/bank.js';

const read = async name => (await readFile(new URL('../site/' + name, import.meta.url),'utf8')).replace(/\r\n/g,'\n');
let html = await read('index.html');
const topics = JSON.parse(html.split('<script>const DB=')[1].split(',EX=')[0]);
const marker = '/* PUBLISHED_QUESTIONS */[]';
if (!html.includes(marker) || !topics.length) throw Error('Missing handbook data or injection point');
async function get(url) {
  const res = await fetch(url,{headers:{Authorization:'Bearer '+process.env.GITHUB_TOKEN,
    Accept:'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28'}, redirect:'error',signal:AbortSignal.timeout(25000)});
  if (!res.ok) throw Error('GitHub issue list unavailable ('+res.status+'). Retaining previous deployment.');
  return res.json();
}

const offline = process.argv.includes('--offline');
if (!offline && (!process.env.GITHUB_TOKEN || process.env.GITHUB_REPOSITORY !== bank.repo))
  throw Error('Only the configured Pages workflow may fetch the published list. Use --offline locally.');
const added = offline ? [] : await bank.list(get, topics.length);
const safe = JSON.stringify(added).replaceAll('<','\\u003c');
html = html.replace(marker,()=>safe);
for (const name of ['bank.js','editor.js']) {
  const code = await read(name);
  html = html.replace('<script src="'+name+'"></script>',()=>'<script>'+code+'</script>');
}
const css = await read('editor.css');
html = html.replace('<link rel="stylesheet" href="editor.css">',()=>'<style>'+css+'</style>');
const scripts = Array.from(html.matchAll(/<script>([\s\S]*?)<\/script>/g), ([,s]) => s);
if (scripts.length!==3 || html.includes('<script src=')) throw Error('Unexpected script tags');
const hashes = scripts.map(s=>"'sha256-"+createHash('sha256').update(s,'utf8').digest('base64')+"'");
const policy = "default-src 'none'; script-src "+hashes.join(' ')+
  "; style-src 'unsafe-inline'; connect-src 'self' https://api.github.com; base-uri 'none'; form-action 'none'; object-src 'none'";
html = html.replace('<head>',()=>'<head><meta http-equiv="Content-Security-Policy" content="'+policy+'"><meta name="referrer" content="no-referrer">');
// Keep the public documents explicit so local drafts never enter the Pages artifact.
const out = offline ? 'build/handbook' : await mkdtemp(join(tmpdir(),'meeting-pages-'));
await mkdir(out,{recursive:true});
await writeFile(join(out,'index.html'),html);
for (const name of ['projects.html', 'marketing-prd.html', 'service-prd.html', 'marketing-notes.html', 'service-notes.html', 'vpp-notes.html']) {
  await writeFile(join(out, name), await read(name));
}
await writeFile(join(out,'questions.json'),safe);
console.log(topics.length+' topics, '+topics.reduce((n,t)=>n+t.rows.length,0)+' originals, '+added.length+' additions.');
if (!offline) {
  const {appendFile} = await import('node:fs/promises');
  await appendFile(process.env.GITHUB_OUTPUT, 'site='+out+'\n');
}
