const input = document.querySelector('input');
const buttons = document.querySelectorAll('button');
let group = '';
function filter() {
  let count = 0;
  for (const row of document.querySelectorAll('article')) {
    row.hidden = (group && row.dataset.state !== group) ||
      !row.textContent.toLowerCase().includes(input.value.trim().toLowerCase());
    if (!row.hidden) count++;
  }
  document.querySelector('#empty').hidden = count > 0;
}
for (const button of buttons) button.onclick = () => {
  group = button.dataset.group;
  buttons.forEach(b => b.setAttribute('aria-pressed', String(b === button)));
  filter();
};
input.oninput = filter;
