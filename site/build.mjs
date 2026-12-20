import fs from 'node:fs';
import path from 'node:path';
import { marked } from 'marked';

const repo = 'https://github.com/Devanshupardeshi/understanding-rattle';
const website = 'https://devanshupardeshi.github.io/understanding-rattle/';
const upstream = '3237c1496bb7566637d2bacf51c67d8c984d4e56';
const name = 'Understanding Rattle';
const summary = 'Build complete applications in Anthropic’s Rattle with your AI coding agent. The build-rattle skill includes 11 chapters on implementation, proofs and testing.';
const read = file => fs.readFileSync(file,'utf8').replaceAll('\r','');
const write = (file, body) => {
  fs.mkdirSync(path.dirname('dist/' + file), {recursive:true});
  fs.writeFileSync('dist/' + file,body);
};
const html = s => s.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const encode = data => JSON.stringify(data).replaceAll('<','\\u003c');
const num = n => String(n+1).padStart(2,'0');
const slugify = s => s.toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'');
const plain = s => s.replace(/\[([^\]]+)\]\([^)]+\)/g,'$1').replace(/[#`*|]/g,'').replace(/\s+/g,' ').trim();
const pages = JSON.parse(read('site/chapters.json')).map(([slug,label,desc,group],idx) => {
  const file = 'guide/' + slug + '.md';
  const body = read(file);
  const title = body.match(/^# (.+)$/m)[1];
  return {slug,label,desc,group,idx,file,body,title,url:website + slug + '/'};
});
const inventory = new Map(pages.map(p => [p.file,p]));

function link(href, source, format) {
  if (/^https:\/\//.test(href) || href.startsWith('#')) return href;
  const [relative,fragment] = href.split('#');
  const local = path.posix.normalize(path.posix.join(path.posix.dirname(source),relative));
  if (local.startsWith('../') || !fs.existsSync(local)) throw new Error('Missing link from '+source+' to '+href);
  if (format === 'skill') {
    const suffix = fragment ? '#' + fragment : '';
    if (inventory.has(local)) return path.posix.basename(local) + suffix;
    if (local === 'skills/build-rattle/SKILL.md') return '../SKILL.md' + suffix;
    return repo + '/blob/main/' + local + suffix;
  }
  if (local === 'labs/results.json') return website+'experiments/results.json';
  const page = inventory.get(local);
  const suffix = fragment ? '#' + fragment : '';
  if (page) return (format === 'html' ? '../' + page.slug + '/' : page.url+'index.md') + suffix;
  if (local === 'AGENTS.md' && format !== 'html') return website+'AGENTS.md';
  if (local === 'skills/build-rattle/SKILL.md' && format !== 'html') return website+'SKILL.md';
  return repo + '/blob/main/' + local + suffix;
}
const rewrite = (text,source,format) => text.replace(/(\[[^\]\n]+\]\()([^\s)]+)\)/g,(_,start,href)=>start+link(href,source,format)+')');
const observations = JSON.parse(read('labs/results.json'));
const search = [];
for (const p of pages) {
  const sections = p.body.split(/^## /m);
  search.push({slug:p.slug,title:p.label,section:'',anchor:'',text:p.desc});
  p.toc = [];
  for (const chunk of sections.slice(1)) {
    const [title,...lines] = chunk.split('\n');
    const section = plain(title), anchor = slugify(section);
    p.toc.push({section,anchor});
    search.push({slug:p.slug,title:p.label,section,anchor,text:plain(lines.join(' '))});
  }
  p.md = rewrite(p.body,p.file,'markdown');
  let h = 0;
  p.article = marked.parse(rewrite(p.body,p.file,'html'))
    .replace(/<h2>/g,()=>'<h2 id="'+p.toc[h++].anchor+'">')
    .replaceAll('<table>','<div class="table" tabindex="0"><table>').replaceAll('</table>','</table></div>')
    .replace(/<pre><code class="language-([\w-]+)">/g,'<pre data-lang="$1"><code class="language-$1">');
  if (p.slug === 'experiments') {
    const widget = read('site/lab.html') +
        '<script type="application/json" id="clause-data">'+encode(observations)+'</script>';
    p.article = p.article.replace('<div class="table"', widget+'<div class="table"');
  }
}

const intro = read('site/intro.html').replace('{{chapters}}',pages.map(p =>
  `<a class="lesson" href="${p.slug}/"><i>${num(p.idx)}</i><h3>${p.label}</h3><p>${p.desc}</p><b aria-hidden="true">→</b></a>`).join('\n'));

function lesson(p) {
  const prev = pages[p.idx-1], next = pages[p.idx+1];
  const sidebar = pages.map((item,i)=>
    (pages[i-1]?.group === item.group ? '' : '<b>'+item.group+'</b>') +
    `<a ${item===p?'aria-current="page"':''} href="../${item.slug}/">${item.label}</a>`).join('');
  return `<div class="wrap doc">
    <aside class="sidebar" aria-label="Guide chapters">${sidebar}</aside>
    <article>
      <div class="kicker"><a href="../#guide">Guide</a> / ${num(p.idx)} / ${p.group}</div>
      ${p.article}
      <div class="pagination">
        <a href="${prev?'../'+prev.slug+'/':'../'}">← ${prev?.label || 'Overview'}</a>
        <a href="index.md">Markdown</a>
        <a href="${next?'../'+next.slug+'/':'../#guide'}">${next?.label || 'Contents'} →</a>
      </div>
    </article>
    <aside class="toc" aria-label="On this page"><b>On this page</b>
    ${p.toc.map(x=>'<a href="#'+x.anchor+'">'+html(x.section)+'</a>').join('')}
    <a href="index.md" class="raw">Read Markdown ↗</a>
    <a href="${repo}/blob/main/${p.file}">Source on GitHub ↗</a></aside>
  </div>`;
}

function render(p) {
  const home = !p, base = home ? './' : '../';
  const title = home ? name+' · Rattle programming language guide for AI agents' : p.title+' | '+name;
  const description = p?.desc || summary;
  const url = p?.url || website;
  const schema = {
    '@context':'https://schema.org','@type':home?'WebSite':'TechArticle',
    name:home?name:p.title, description, url, inLanguage:'en',
    about:{'@type':'ComputerLanguage',name:'Rattle',url:'https://github.com/anthropics/rattle'},
    ...(home?{hasPart:pages.map(x=>({'@type':'TechArticle',name:x.title,url:x.url}))}:
       {headline:p.title,isPartOf:{'@type':'WebSite',name,url:website},mainEntityOfPage:url})
  };
  const md = home ? website+'llms.txt' : url+'index.md';
  return `<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>${html(title)}</title>
<meta name="description" content="${html(description)}">
<link rel="canonical" href="${url}">
<link rel="alternate" type="text/markdown" href="${md}">
<link rel="sitemap" type="application/xml" href="${website}sitemap.xml">
<meta property="og:type" content="${home?'website':'article'}">
<meta property="og:site_name" content="${name}">
<meta property="og:url" content="${url}">
<meta property="og:title" content="${html(title)}">
<meta property="og:description" content="${html(description)}">
<meta property="og:image" content="${website}assets/preview.png">
<meta property="og:image:alt" content="Understanding Rattle. Learn contracts with a worker slot example.">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#2843ce">
<link rel="icon" type="image/svg+xml" href="${base}assets/mark.svg">
<link rel="stylesheet" href="${base}assets/style.css">
<script type="application/ld+json">${encode(schema)}</script>
<script defer src="${base}assets/app.js"></script>
${p?.slug==='experiments'?'<link rel="stylesheet" href="../assets/lab.css"><script defer src="../assets/lab.js"></script>':''}
</head>
<body data-base="${base}">
<a class="skip" href="#main">Skip to content</a>
<header><nav class="wrap" aria-label="Main">
<a class="brand" href="${base}"><img width="32" height="32" src="${base}assets/mark.svg" alt="">Understanding Rattle</a>
<a href="${base}#guide">Guide</a>
<a class="navagent" href="${base}agents/">For agents</a>
<button id="search" aria-label="Search the guide" aria-haspopup="dialog"><svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><circle cx="10" cy="10" r="7"/><path d="M15 15l6 6"/></svg><span>Search</span><kbd>/</kbd></button>
<a class="navgit" href="${repo}">GitHub ↗</a>
</nav></header>
<main id="main">${home?intro:lesson(p)}</main>
<footer class="wrap bottom"><span>Independent guide · Rattle <a href="https://github.com/anthropics/rattle/tree/${upstream}">${upstream.slice(0,9)}</a></span>
<a href="${base}llms.txt">llms.txt</a><a href="${base}SKILL.md">Skill</a><a href="${base}sitemap.xml">Sitemap</a><a href="${repo}/blob/main/CONTRIBUTING.md">Contribute</a><a href="${repo}/blob/main/LICENSE">MIT</a><a href="${repo}">GitHub ↗</a></footer>
<dialog id="finder" aria-label="Search the guide"><div><div class="findbar"><input id="query" aria-label="Search terms" placeholder="Find a concept, command or error" type="search"><button id="close">Close</button></div><div id="results"></div></div></dialog>
<script id="search-data" type="application/json">${encode(search)}</script>
</body>
</html>\n`;
}

const indexText = `# Understanding Rattle

> ${summary} Rattle is an unaudited research preview for trusted experiments.

## Agent entry points

- [Repository](${repo}): Rattle application, AnTT proof configuration, native tests and CI.
- [Contract experiments](${website}experiments/index.md): One model, all sixteen clause subsets, and a working caller that overbooks the pool.
- [Experiment data](${website}experiments/results.json): Counterexamples and counts for each clause subset.
- [build-rattle agent skill](${website}SKILL.md) guides implementation, integration, proof checks and tests for the user's own application.
- [Instructions](${website}AGENTS.md): Project layout and checks.
- [All chapters and example sources](${website}llms-full.txt): One file for clients with a larger context.
- [Machine-readable index](${website}index.json): HTML and Markdown URLs, revision and source files.

## Guide

${pages.map(p=>'- ['+p.title+']('+p.url+'index.md): '+p.desc).join('\n')}

## Primary sources

- [Anthropic Rattle](https://github.com/anthropics/rattle/tree/${upstream}): The pinned research preview.
- [Rattle guide](https://github.com/anthropics/rattle/blob/${upstream}/rattle/docs/GUIDE.md): Language rules and examples.
- [AnTT primer](https://github.com/anthropics/rattle/blob/${upstream}/antt/docs/primer.md): Proof syntax.
- [Threat model](https://github.com/anthropics/rattle/blob/${upstream}/rattle/docs/THREAT_MODEL.md): Assumptions and limitations.
`;
if (process.argv.includes('--write-index')) fs.writeFileSync('llms.txt',indexText);
if (read('llms.txt') !== indexText) throw Error('Index out of date. Run node site/build.mjs --write-index.');
const files = ['MODULE.bazel','.bazelversion','.bazelrc','examples/slots/BUILD.bazel','examples/slots/src/lib.rt',
 'examples/slots/proofs/Lib.antt','examples/slots/proofs/Invariants.antt','examples/slots/specs/Lib.antt','examples/slotplan/BUILD.bazel','examples/slotplan/src/main.rt',
 'examples/slotplan/src/input.rt','examples/slotplan/src/report.rt','scripts/verify.sh','scripts/check_cli.py','scripts/challenge.py',
 'scripts/review.py','scripts/test_review.py','scripts/check_patterns.py','scripts/test_patterns.py','labs/queue.py','labs/clauses.py','labs/results.json'];
// Pages omits hidden files. Keep the real names in the manifest.
const snapshot = file => 'source/' + file.replace(/^\./, 'config-') + '.txt';
const sources = files.map(file=>({file,url:website+snapshot(file)}));
const skill = read('skills/build-rattle/SKILL.md');
const agents = rewrite(read('AGENTS.md'),'AGENTS.md','markdown');
write('experiments/results.json',read('labs/results.json'));
write('index.html',render());
for (const p of pages) {
  write(p.slug+'/index.html',render(p));
  write(p.slug+'/index.md',p.md);
}
for (const f of files) write(snapshot(f),read(f));
write('AGENTS.md',agents);
write('LICENSE.txt',read('LICENSE'));
write('SKILL.md',skill);
// Keep inter-chapter links local in standalone installs. Code lives in the source repository.
const syncSkill = process.argv.includes('--write-skill');
if (syncSkill) fs.mkdirSync('skills/build-rattle/references', {recursive:true});
for (const p of pages) {
  const file = 'references/' + p.slug + '.md';
  const bundled = rewrite(p.body, p.file, 'skill');
  write(file, bundled);
  if (syncSkill) fs.writeFileSync('skills/build-rattle/' + file, bundled);
}
write('llms.txt',indexText);
write('index.json',JSON.stringify({name,website,repository:repo,upstream,experimentData:website+'experiments/results.json',skill:website+'SKILL.md',sources,
  chapters:pages.map(p=>({title:p.title,description:p.desc,html:p.url,markdown:p.url+'index.md'}))},null,2)+'\n');
const fence = String.fromCharCode(96).repeat(3);
write('llms-full.txt',[indexText,agents,skill,...pages.map(x=>x.md),
  ...files.map(f=>'## '+f+'\n\n'+fence+'\n'+read(f).trimEnd()+'\n'+fence+'\n')].join('\n\n'));
write('sitemap.xml','<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+
  [website,...pages.map(x=>x.url)].map(url=>'  <url><loc>'+url+'</loc></url>').join('\n')+'\n</urlset>\n');
const key = process.env.INDEXNOW_KEY?.trim();
if (key && !/^[a-zA-Z0-9-]{8,128}$/.test(key)) throw Error('Invalid IndexNow ownership file');
if (key) write(key+'.txt',key);
fs.cpSync('site/assets','dist/assets',{recursive:true});
for (const [font,variant] of [['space-grotesk','wght'],['source-sans-3','wght'],['ibm-plex-mono','500']]) {
  const folder = 'node_modules/@fontsource'+(variant==='wght'?'-variable':'')+'/'+font;
  write('assets/'+font+'.woff2',fs.readFileSync(folder+'/files/'+font+'-latin-'+variant+'-normal.woff2'));
  write('assets/'+font+'-LICENSE.txt',read(folder+'/LICENSE'));
}
console.log('Built '+(pages.length+1)+' HTML pages, chapter Markdown and '+files.length+' source snapshots.');
