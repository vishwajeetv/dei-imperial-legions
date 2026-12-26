// The shield and the six role insignia, drawn as SVG. Brass on crimson, lit from the left.
const SIGNS = {
  legionaria: '<path d="M27 122 73 38M73 122 27 38"/><path class="f" d="m73 38-12 9 8 5zM27 38l12 9-8 5z"/><circle class="f" cx="50" cy="80" r="8"/>',
  evocata: '<path d="M22 56h16v48H22zM42 48h16v64H42zM62 56h16v48H62z"/><path class="f" d="M27 77h6v6h-6zM47 77h6v6h-6zM67 77h6v6h-6z"/>',
  aquilae: '<path d="M50 78v52M38 92h24"/><path class="f" d="M50 48c5-1 7-6 4-9-3-4-9-3-10 1l-5 3 6 1c0 2 2 4 5 4zM44 52C34 50 24 44 17 33c0 18 7 30 24 36l5 12h8l5-12c17-6 24-18 24-36-7 11-17 17-27 19z"/>',
  praetorii: '<path d="M50 104v18"/><path class="f" d="M50 28 59 44v54H41V44zM33 98h34v7H33z"/><circle class="f" cx="50" cy="126" r="7"/><path d="M50 44v46" style="stroke:#6f1320;stroke-width:2.5"/>',
  clibanariorum: '<path class="f" d="M26 46q24 12 48 0l-1 12q-23 11-46 0zM27 63q23 11 46 0l-1 12q-22 10-44 0zM28 80q22 10 44 0l-1 12q-21 10-42 0zM29 97q21 10 42 0l-2 13q-19 9-38 0z"/>',
  germanica: '<path d="M50 28v64"/><path class="f" d="M42 84h16L50 132z"/><path class="f" d="M20 82l16-4 3 9-5 6 5 11-17-2zM80 82l-16-4-3 9 5 6-5 11 17-2z"/><path d="M41 38h18"/>',
};
const shield = (sign = '') => `<svg viewBox="0 0 100 160" aria-hidden="true">
<path d="M8 8Q50 0 92 8V152Q50 160 8 152Z" fill="#a31b2b"/><path d="M58 3.500Q76 5 92 8V152Q76 155 58 156.500Z" fill="#6f1320"/>
<path d="M8 8Q50 0 92 8V152Q50 160 8 152Z" fill="none" stroke="#d2a95f" stroke-width="4"/>
<path d="M12 11Q30 7 50 6" fill="none" stroke="#ffe7b5" stroke-width="2"/>
<g class="sign">${SIGNS[sign] || SIGNS.aquilae}</g></svg>`;
document.head.insertAdjacentHTML('beforeend', '<style>.sign{fill:none;stroke:#d2a95f;stroke-width:5;stroke-linejoin:round;stroke-linecap:round}.sign .f{fill:#d2a95f;stroke-width:1}</style>');
document.querySelectorAll('[data-shield]').forEach(e => { e.innerHTML = shield(e.dataset.shield) + e.innerHTML; });
