const box = document.querySelector('#clause-lab');
const controls = [...box.querySelectorAll('input')];
const rows = JSON.parse(document.querySelector('#clause-data').textContent);
function drawResult() {
  const mask = controls.reduce((n, el, i) => el.checked ? n | (1 << i) : n, 0);
  const row = rows.results[mask];
  const number = row.ambiguous_inputs;
  document.querySelector('#wrong-count').textContent = row.wrong_pairs.toLocaleString('en-US');
  box.querySelector('.lab-track i').style.width = (100 * number / rows.inputs) + '%';
  document.querySelector('#affected').textContent = number + ' of ' + rows.inputs + ' inputs allow a wrong answer.';
  const tuple = row.first_wrong_tuple;
  let message;
  if (tuple) {
    const [free, want, g, r] = tuple;
    const correct = Math.min(free, want);
    message = 'With ' + free + ' free and ' + want + ' requested, (' + g + ', ' + r + ') passes. The intended pair is (' + correct + ', ' + (free-correct) + ').';
  } else {
    message = controls[0].checked ? 'Try removing full, then restore it and remove budget.' :
      'Balance already implies the budget bound. The remainder cannot be negative.';
  }
  document.querySelector('#witness').textContent = message;
}
box.addEventListener('change', drawResult);
document.querySelector('#reset-lab').addEventListener('click', () => {
  for (const el of controls) el.checked = true;
  drawResult();
});
drawResult();
box.hidden = false;
