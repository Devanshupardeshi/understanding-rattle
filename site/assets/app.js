const one = s => document.querySelector(s);
const all = s => [...document.querySelectorAll(s)];
const base = document.body.dataset.base;

const demo = one('#allocator');
if (demo) {
  const slider = one('#demand');
  const toggle = one('#defect');
  function update() {
    const free = 12, want = Number(slider.value);
    const bad = toggle.getAttribute('aria-pressed') === 'true';
    const grant = bad ? 0 : Math.min(free, want);
    const left = free - grant;
    const full = grant === free || grant === want;
    one('#call').textContent = 'allocate(12, ' + want + ')';
    one('#answer').textContent = '(' + grant + ', ' + left + ')';
    one('#want').textContent = want;
    one('#granted').textContent = grant + ' granted';
    one('#left').textContent = left + ' left';
    all('.slots span').forEach((el, i) => el.classList.toggle('filled', i < grant));
    one('#status').textContent = full ? '4 of 4 clauses hold' : '3 of 4 hold · full fails';
    one('#status').classList.toggle('failed', !full);
    one('#note').textContent = bad ? (full ? 'Request zero makes this bug invisible. Increase the request.' :
      'Zero preserves the budget but leaves a valid request unfilled.') :
      'Each block is one slot. The result gives the grant and the remainder.';
    toggle.textContent = bad ? 'Restore the rule' : 'Try a zero grant';
    slider.style.setProperty('--p', want / Number(slider.max) * 100 + '%');
  }
  slider.addEventListener('input', update);
  toggle.addEventListener('click', () => {
    toggle.setAttribute('aria-pressed', String(toggle.getAttribute('aria-pressed') !== 'true'));
    update();
  });
  update();
}

const dialog = one('#finder'), query = one('#query'), matches = one('#results'), status = one('#search-status');
const records = JSON.parse(one('#search-data').textContent);
function find() {
  const terms = query.value.toLowerCase().trim().split(/\s+/);
  matches.replaceChildren();
  const choices = records.map(r => {
    const headline = (r.title + ' ' + r.section).toLowerCase();
    const words = headline + ' ' + r.text.toLowerCase();
    if (!terms.every(t => words.includes(t))) return null;
    return {r, score: terms.filter(t => headline.includes(t)).length};
  }).filter(Boolean).sort((a,b) => b.score - a.score);
  const seen = new Set();
  for (const {r} of choices) {
    if (!terms[0] && seen.has(r.slug)) continue;
    seen.add(r.slug);
    const a = document.createElement('a');
    a.href = base + r.slug + '/' + (r.anchor ? '#' + r.anchor : '');
    const title = document.createElement('strong');
    title.textContent = r.section || r.title;
    const detail = document.createElement('span');
    detail.textContent = r.section ? r.title : r.text.slice(0,110);
    a.append(title,detail);
    a.addEventListener('click', () => dialog.close());
    matches.append(a);
    if (matches.children.length === 15) break;
  }
  const count = matches.children.length;
  if (!count) matches.textContent = 'No matching section. Try a term like “budget”, “Bazel” or “loop”.';
  if (status) status.textContent = count ? `${count} matching ${count === 1 ? 'section' : 'sections'}.` : 'No matching sections.';
}
function search() {
  if (!dialog.open) dialog.showModal();
  query.value = '';
  find();
  query.focus();
}
one('#search').addEventListener('click', search);
one('#close').addEventListener('click', () => dialog.close());
query.addEventListener('input',find);
query.addEventListener('keydown', e => {
  if (e.key === 'Enter') matches.querySelector('a')?.click();
  if (e.key === 'ArrowDown') {e.preventDefault(); matches.querySelector('a')?.focus();}
});
dialog.addEventListener('click', e => {if (e.target === dialog) dialog.close();});
document.addEventListener('keydown',e => {
  if ((e.key === 'k' && (e.ctrlKey || e.metaKey)) || (e.key === '/' && !dialog.open && !e.ctrlKey && !e.metaKey && !e.altKey)) {
    e.preventDefault();
    search();
  }
});

for (const block of all('article pre')) {
  const code = block.querySelector('code');
  const button = document.createElement('button');
  button.className = 'copy';
  button.textContent = 'Copy';
  button.addEventListener('click', async () => {
    try {await navigator.clipboard.writeText(code.textContent); button.textContent = 'Copied';}
    catch {
      const range = document.createRange();
      range.selectNodeContents(code);
      const selection = getSelection();
      selection.removeAllRanges();
      selection.addRange(range);
      button.textContent = 'Selected';
    }
    setTimeout(() => {button.textContent = 'Copy';}, 1800);
  });
  block.prepend(button);
}
