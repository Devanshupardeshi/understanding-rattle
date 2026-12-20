import fs from 'node:fs';
import assert from 'node:assert/strict';
import path from 'node:path';
import { renderChapter } from './chapter.mjs';

for (const fence of ['```','~~~']) {
  const {article,sections} = renderChapter([
    '# Guide', '', '## Example', '', fence+'text', '## Sample request', fence, '',
    '## Next `step`', '', 'Find this instruction.'
  ].join('\n'));
  assert.match(article, /<code class="language-text">## Sample request\n<\/code>/);
  assert.doesNotMatch(article, /id="sample-request"/);
  assert.match(article, /<h2 id="next-step">Next <code>step<\/code><\/h2>/);
  assert.deepEqual(sections.map(s=>s.anchor), ['example','next-step']);
  assert.ok(sections[0].text.includes('Sample request'));
  assert.deepEqual(sections[1], {section:'Next step',anchor:'next-step',text:'Find this instruction.'});
}

const read = file => fs.readFileSync(file,'utf8').replaceAll('\r','');
const index = JSON.parse(read('dist/index.json'));
const base = index.website;
const titles = new Set(), descriptions = new Set(), anchors = new Map();
const pages = [base,...index.chapters.map(x=>x.html)];
const sitemap = [...read('dist/sitemap.xml').matchAll(/<loc>([^<]+)<\/loc>/g)].map(m=>m[1]);
assert.deepEqual(sitemap,pages);
assert.equal(new Set(pages).size,pages.length);
const at = url => {
  const full = new URL(url);
  assert.ok(full.href.startsWith(base),url);
  const file = full.pathname.slice(new URL(base).pathname.length);
  return 'dist/'+file+(file===''||file.endsWith('/')?'index.html':'');
};
for (const url of pages) {
  const body = read(at(url));
  assert.ok(body.includes('<link rel="canonical" href="'+url+'">'),url);
  assert.doesNotMatch(body,/noindex|nofollow/i);
  assert.equal((body.match(/<h1[ >]/g)||[]).length,1);
  const schema = JSON.parse(body.match(/<script type="application\/ld\+json">(.+?)<\/script>/s)[1]);
  assert.equal(schema.url,url);
  const title = body.match(/<title>(.+)<\/title>/)[1];
  const desc = body.match(/name="description" content="([^"]+)"/)[1];
  assert.ok(title && desc && !titles.has(title) && !descriptions.has(desc),url);
  titles.add(title); descriptions.add(desc);
  const ids = [...body.matchAll(/ id="([^"]+)"/g)].map(m=>m[1]);
  assert.equal(ids.length,new Set(ids).size,'Repeated ID in '+url);
  anchors.set(at(url),new Set(ids));
  if (url !== base) assert.ok(read('dist/index.html').includes('href="'+url.slice(base.length)+'"'),url);
}
let checked = 0;
for (const url of pages) {
  for (const [,href] of read(at(url)).matchAll(/(?:href|src)="([^"]+)"/g)) {
    const link = new URL(href,url);
    assert.equal(link.protocol,'https:');
    if (link.origin !== new URL(base).origin) continue;
    const file = at(link);
    assert.ok(fs.existsSync(file),href+' in '+url);
    if (link.hash) assert.ok(anchors.get(file)?.has(link.hash.slice(1)),href+' in '+url);
    checked++;
  }
}
const full = read('dist/llms-full.txt');
for (const p of index.chapters) {
  const md = read(at(p.markdown));
  assert.ok(md.startsWith('# '+p.title+'\n') && full.includes(md) && read('llms.txt').includes(p.markdown));
}
for (const {file,url} of index.sources) {
  assert.ok(!at(url).split('/').some(part => part.startsWith('.')), 'Pages omits hidden paths '+url);
  assert.equal(read(file),read(at(url)));
  assert.ok(full.includes(read(file).trimEnd()),file);
}
assert.equal(read('dist/LICENSE.txt'),read('LICENSE'));
for (const file of ['README.md','AGENTS.md','CONTRIBUTING.md',...index.chapters.map(x=>'guide/'+x.html.split('/').at(-2)+'.md')]) {
  for (const [,href] of read(file).matchAll(/\]\(([^)]+)\)/g)) {
    if (!href.startsWith('https:') && !href.startsWith('#')) {
      assert.ok(fs.existsSync(path.resolve(path.dirname(file),href.split('#')[0])),file+' → '+href);
    }
    if (href.startsWith(base)) assert.ok(fs.existsSync(at(href)),href);
  }
}
const example = read('guide/contracts.md').split('```rattle\n')[1].split('\n```')[0];
assert.ok(read('examples/slots/src/lib.rt').includes(example),'Contract in lesson differs from source');
assert.ok(read('guide/proofs.md').includes(read('examples/slots/proofs/Lib.antt').trimEnd()),'AnTT rules in the guide changed');
const plan = read('guide/experiments.md').split('```rattle\n')[2].split('\n```')[0];
assert.ok(read('examples/slots/src/lib.rt').includes(plan),'Queue excerpt changed');
const data = JSON.parse(read(at(index.experimentData)));
assert.equal(data.results.length,16);
assert.equal(data.bound,8);
assert.equal(data.inputs,81);
const labels = ['budget','request','full','balance'];
// Cross-check the Python subset enumeration using direct enumeration per mask.
for (const [mask,row] of data.results.entries()) {
  const labelsInOrder = labels.filter((_,i) => mask & (1 << i));
  const values = Array.from({length:data.bound+1},(_,i)=>i);
  let wrong = 0, affected = 0, witness = null;
  for (const f of values) for (const w of values) {
    let ambiguous = false;
    for (const g of values) for (const r of values) {
      if ((mask&1 && g>f) || (mask&2 && g>w) || (mask&4 && g!==f && g!==w) || (mask&8 && g+r!==f)) continue;
      const left = Math.max(f-w,0);
      if (r!==left || g!==f-left) {
        wrong++; ambiguous = true; witness ??= [f,w,g,r];
      }
    }
    if (ambiguous) affected++;
  }
  assert.deepEqual(row, {clauses:labelsInOrder,wrong_pairs:wrong,ambiguous_inputs:affected,first_wrong_tuple:witness});
}
const skill = read('skills/build-rattle/SKILL.md');
assert.equal(read('dist/SKILL.md'),skill);
const refs = 'skills/build-rattle/references/';
const chapters = JSON.parse(read('site/chapters.json')).map(([slug]) => slug+'.md');
const setupTargets = [...read('guide/setup.md').matchAll(/```starlark\n([\s\S]*?)\n```/g)].map(m => m[1]);
assert.deepEqual(setupTargets, [
  read('MODULE.bazel').trim().replace('understanding_rattle','my_app').replace(/\n\n#[^\n]*\n/,'\n'),
  read('examples/slots/BUILD.bazel').trim().replaceAll('slots','core'),
  read('examples/slotplan/BUILD.bazel').trim().replaceAll('slotplan','app').replace('//examples/slots:slots','//core:core'),
], 'New application build definitions have drifted from the source targets');
assert.deepEqual(fs.readdirSync(refs).sort(), [...chapters].sort(), 'Refresh skill chapters with npm run sync:skill');
for (const name of chapters) {
  assert.equal(read(refs+name), read('dist/references/'+name), 'Stale '+name+'. Run npm run sync:skill');
  assert.ok(skill.includes('](references/'+name+')'), 'Missing chapter in SKILL.md: '+name);
  for (const [,href] of read(refs+name).matchAll(/\]\(([^)]+)\)/g)) {
    if (href.startsWith('https://') || href.startsWith('#')) continue;
    const dest = href.split('#')[0];
    assert.ok(dest === '../SKILL.md' || chapters.includes(dest), name+' has an unbundled link to '+href);
  }
}
const regression = [...read(refs+'experiments.md').matchAll(/```rattle\n([\s\S]*?)\n```/g)]
  .map(match => match[1]).find(code => code.startsWith('#[test]'));
assert.ok(regression && read('examples/slots/src/lib.rt').includes(regression),
  'The example packaged with build-rattle must match a real library test');
assert.equal(read('skills/build-rattle/LICENSE'), read('LICENSE'));
assert.ok(fs.statSync('dist/assets/preview.png').size > 10000);
const key = process.env.INDEXNOW_KEY?.trim();
if (key) assert.equal(read('dist/'+key+'.txt'),key);
console.log('Validated '+pages.length+' canonical pages, '+checked+' local references, the sitemap, source copies and the contract excerpt.');
