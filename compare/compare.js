'use strict';
const $ = id => document.getElementById(id), cv = $('cv'), g = cv.getContext('2d'), stage = $('stage');
const pct = x => (100 * x).toFixed(1).replace(/\.0$/, '') + ' percent', cache = new Map();
let B, all, st = { block: '', z: 0, a: '', b: '', cut: .5, faults: true, x: 0, y: 0, k: .5 }, cur = null, want = 0, dpr = 1, W = 1, H = 1;

const layer = (w, h) => Object.assign(document.createElement('canvas'), { width: w, height: h });
const path = (c, l, from) => { c.moveTo(l[from] / 2, l[from + 1] / 2); for (let i = from + 2; i < l.length; i += 2) c.lineTo(l[i] / 2, l[i + 1] / 2); };

/* papyrus of this plane that no sheet of the set comes near, painted at a third of the size */
function missing(p, s) {
  if (p.gap[s]) return p.gap[s];
  const f = 1 / 3, w = Math.ceil(p.im.width * f), h = Math.ceil(p.im.height * f), c = layer(w, h), t = c.getContext('2d', { willReadFrequently: true });
  t.drawImage(p.im, 0, 0, w, h);
  const d = t.getImageData(0, 0, w, h), q = d.data, lv = B.level; t.drawImage(p.block, 0, 0, w, h); const m = t.getImageData(0, 0, w, h).data;
  for (let i = 0; i < q.length; i += 4) { const on = q[i] > lv && m[i] > 128; q[i] = 40; q[i + 1] = 150; q[i + 2] = 255; q[i + 3] = on ? 165 : 0; }
  t.putImageData(d, 0, 0); t.globalCompositeOperation = 'destination-out'; t.setTransform(f, 0, 0, f, 0, 0);
  t.lineWidth = 150 / B.um; t.lineCap = t.lineJoin = 'round'; t.beginPath(); for (const l of p.d[s].lines) path(t, l, 1); t.stroke();
  return p.gap[s] = c;
}

const pic = src => new Promise((ok, no) => { const im = new Image(); im.onload = () => ok(im); im.onerror = no; im.src = src; });

function plane(i) {
  const z = B.planes[i], key = `${B.block}/z${String(z).padStart(5, '0')}`;
  if (!cache.has(key)) cache.set(key, Promise.all([fetch(`data/${key}.json?v=${all.v}`).then(r => r.json()), pic(`data/${key}.webp`), pic(`data/${key}_block.png`)]).then(([d, im, block]) => ({ z, d, im, block, gap: {} })));
  return cache.get(key);
}

function side(s, x0, x1) {
  g.save(); g.beginPath(); g.rect(x0 * dpr, 0, (x1 - x0) * dpr, H * dpr); g.clip();
  g.setTransform(st.k * dpr, 0, 0, st.k * dpr, (W / 2 - st.x * st.k) * dpr, (H / 2 - st.y * st.k) * dpr);
  g.imageSmoothingEnabled = st.k < 2.5; g.drawImage(cur.im, 0, 0);
  if (s && cur.d[s]) {
    const d = cur.d[s], px = 1 / st.k, thin = Math.max(1.25 * px, .9);
    if (st.faults) g.drawImage(missing(cur, s), 0, 0, cur.im.width, cur.im.height);
    g.lineCap = g.lineJoin = 'round';
    if (st.faults) for (const [l, col] of [[d.off, '#ffb000'], [d.skip, '#ff3b30']]) { g.strokeStyle = col; g.lineWidth = Math.max(4.6 * px, 3); g.beginPath(); for (const p of l) path(g, p, 0); g.stroke(); }
    g.lineWidth = thin;
    if (st.faults) { g.strokeStyle = 'rgba(255,250,235,.95)'; g.beginPath(); for (const l of d.lines) path(g, l, 1); g.stroke(); }
    else for (const l of d.lines) { g.strokeStyle = `hsl(${(l[0] * 137.5) % 360} 85% 64%)`; g.beginPath(); path(g, l, 1); g.stroke(); }
  }
  g.restore();
}

function tag(id, s) {
  const e = $(id), n = s && cur.d[s] && cur.d[s].n;
  e.innerHTML = n ? `<b>${B.sets[s].label}</b><span>${pct(n.reached / Math.max(1, n.papyrus))} of the papyrus reached</span><span>${n.skips} skips on this plane</span>` : '<b>The scan alone</b>';
}

function paint() {
  if (!cur) return;
  g.setTransform(1, 0, 0, 1, 0, 0); g.fillStyle = '#000'; g.fillRect(0, 0, cv.width, cv.height);
  const m = st.cut * W; side(st.a, 0, m); side(st.b, m, W);
  $('knob').style.left = m + 'px';
  const mm = [5, 2, 1, .5, .2, .1].find(v => v * 1000 / B.um * st.k < W * .22) || .1;
  $('ruler').firstElementChild.style.width = mm * 1000 / B.um * st.k + 'px'; $('ruler').lastElementChild.textContent = mm + ' mm';
  $('zval').textContent = 'z ' + cur.z.toLocaleString('en');
}

let raf = 0; const draw = () => { if (!raf) raf = requestAnimationFrame(() => { raf = 0; paint(); }); };
let ht = 0; const mark = () => { clearTimeout(ht); ht = setTimeout(() => history.replaceState(null, '', '#' + new URLSearchParams({ block: B.block, z: cur.z, left: st.a || 'scan', right: st.b || 'scan', x: Math.round(st.x), y: Math.round(st.y), zoom: st.k.toFixed(2), faults: +st.faults })), 250); };

async function show() {
  const me = ++want, i = st.z; $('plane').value = i;
  const p = await plane(i).catch(() => null); if (me !== want) return;
  if (!p) { $('note').textContent = 'This plane did not load. Move the slider once more.'; return; }
  $('note').textContent = ''; cur = p; tag('ta', st.a); tag('tb', st.b); draw(); mark();
  for (const j of [i + 1, i - 1]) if (B.planes[j] !== undefined) plane(j).catch(() => cache.delete(j));
}

function fit() { const r = stage.getBoundingClientRect(); W = r.width; H = r.height; dpr = Math.min(2, devicePixelRatio || 1); cv.width = W * dpr; cv.height = H * dpr; draw(); }
function hold() { const [h, w] = B.size, lo = Math.min(W / w, H / h) * .9; st.k = Math.min(8, Math.max(lo, st.k)); st.x = Math.min(w, Math.max(0, st.x)); st.y = Math.min(h, Math.max(0, st.y)); }
function zoom(f, cx, cy) { const x = st.x + (cx - W / 2) / st.k, y = st.y + (cy - H / 2) / st.k; st.k *= f; hold(); st.x = x - (cx - W / 2) / st.k; st.y = y - (cy - H / 2) / st.k; hold(); draw(); mark(); }

function table() {
  const s = Object.keys(B.sets), best = (k, up) => { const v = s.map(i => +(100 * B.sets[i][k]).toFixed(1)); return up ? Math.max(...v) : Math.min(...v); };
  const row = (t, f) => `<tr><th scope="row">${t}</th>${s.map(i => `<td>${f(i)}</td>`).join('')}</tr>`;
  const num = (t, k, up) => { const b = best(k, up); return row(t, i => { const v = +(100 * B.sets[i][k]).toFixed(1); return v === b ? `<b>${v}</b>` : v; }); };
  let h = `<thead><tr><td></td>${s.map(i => `<th scope="col"><a href="${B.sets[i].link}">${B.sets[i].label}</a><small>${B.sets[i].by}</small></th>`).join('')}</tr></thead><tbody>`;
  h += row('Sheets', i => B.sets[i].sheets) + row('Surface, cm<sup>2</sup>', i => Math.round(B.sets[i].cm2));
  h += num('Papyrus with a sheet within 0.075 mm, percent <small>higher is better</small>', 'reached', 1) + num('Surface that lies on papyrus, percent <small>higher is better</small>', 'on_papyrus', 1);
  const low = Math.min(...s.map(i => B.sets[i].skip));
  h += row('Skips, cm of line per cm<sup>2</sup> where it jumps to another sheet <small>lower is better</small>', i => B.sets[i].skip === low ? `<b>${B.sets[i].skip}</b>` : B.sets[i].skip);
  for (const j of s) h += row(`Of the sheets of ${B.sets[j].short}, how much stays on one sheet here, percent`, i => i === j ? '' : (100 * B.judge[j][i].of_these_on_one).toFixed(1).replace(/\.0$/, ''));
  $('table').innerHTML = h + '</tbody>'; $('use').innerHTML = B.use.map(p => `<p>${p}</p>`).join('');
}

function pick(name, keep) {
  B = all.blocks.find(b => b.block === name) || all.blocks[0]; st.block = B.block; const s = Object.keys(B.sets);
  if (!keep || (st.a && !B.sets[st.a])) st.a = B.start.left; if (!keep || (st.b && !B.sets[st.b])) st.b = B.start.right;
  if (!keep) { st.z = B.planes.indexOf(B.start.z); st.x = B.start.x; st.y = B.start.y; st.k = Math.max(.12, B.start.zoom * Math.min(1, W / 1000)); }
  const o = s.map(i => `<option value="${i}">${B.sets[i].label}, ${B.sets[i].by}</option>`).join('') + '<option value="">The scan alone</option>';
  for (const k of ['a', 'b']) { $(k).innerHTML = o; $(k).value = st[k]; }
  $('plane').max = B.planes.length - 1; for (const b of $('blocks').children) b.setAttribute('aria-pressed', b.dataset.b === B.block);
  hold(); table(); show();
}

function hands() {
  const P = new Map(); let knob = false;
  stage.addEventListener('pointerdown', e => { if (e.target.closest('a,button,select')) return; stage.setPointerCapture(e.pointerId); P.set(e.pointerId, [e.offsetX, e.offsetY]); const r = stage.getBoundingClientRect(); P.set(e.pointerId, [e.clientX - r.left, e.clientY - r.top]); knob = P.size === 1 && (e.target.id === 'knob' || e.target.parentElement?.id === 'knob' || Math.abs(e.clientX - r.left - st.cut * W) < 14); });
  stage.addEventListener('pointermove', e => {
    const r = stage.getBoundingClientRect(), n = [e.clientX - r.left, e.clientY - r.top], o = P.get(e.pointerId);
    if (cur) $('where').textContent = `z ${cur.z}  y ${Math.round(B.corner[0] + st.y + (n[1] - H / 2) / st.k)}  x ${Math.round(B.corner[1] + st.x + (n[0] - W / 2) / st.k)}`;
    if (!o) return;
    if (knob) { st.cut = Math.min(1, Math.max(0, n[0] / W)); draw(); }
    else if (P.size === 1) { st.x -= (n[0] - o[0]) / st.k; st.y -= (n[1] - o[1]) / st.k; hold(); draw(); mark(); }
    else { const q = [...P].find(([i]) => i !== e.pointerId)[1], d = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]); st.x -= (n[0] - o[0]) / 2 / st.k; st.y -= (n[1] - o[1]) / 2 / st.k; zoom(d(n, q) / Math.max(1, d(o, q)), (n[0] + q[0]) / 2, (n[1] + q[1]) / 2); }
    P.set(e.pointerId, n);
  });
  for (const t of ['pointerup', 'pointercancel']) stage.addEventListener(t, e => { P.delete(e.pointerId); knob = false; });
  stage.addEventListener('wheel', e => { e.preventDefault(); const r = stage.getBoundingClientRect(); zoom(Math.exp(-e.deltaY * (e.ctrlKey ? .01 : .0016)), e.clientX - r.left, e.clientY - r.top); }, { passive: false });
  $('knob').addEventListener('keydown', e => { const d = { ArrowLeft: -.04, ArrowRight: .04 }[e.key]; if (d) { st.cut = Math.min(1, Math.max(0, st.cut + d)); draw(); e.preventDefault(); e.stopPropagation(); } });
  addEventListener('keydown', e => { if (/INPUT|SELECT/.test(e.target.tagName)) return; const d = { ArrowLeft: -1, ArrowRight: 1 }[e.key]; if (d && B.planes[st.z + d] !== undefined) { st.z += d; show(); } });
}

(async () => {
  all = await fetch('data/blocks.json?t=' + Date.now()).then(r => r.json());
  $('blocks').innerHTML = all.blocks.map(b => `<button type="button" data-b="${b.block}">${b.title}</button>`).join('');
  $('blocks').onclick = e => { const b = e.target.dataset.b; if (b) pick(b); };
  $('plane').oninput = e => { st.z = +e.target.value; show(); };
  for (const k of ['a', 'b']) $(k).onchange = e => { st[k] = e.target.value; show(); };
  $('faults').onchange = e => { st.faults = e.target.checked; document.body.classList.toggle('plain', !st.faults); draw(); mark(); };
  $('in').onclick = () => zoom(1.5, W / 2, H / 2); $('out').onclick = () => zoom(1 / 1.5, W / 2, H / 2);
  fit(); hands(); new ResizeObserver(fit).observe(stage);
  const q = new URLSearchParams(location.hash.slice(1)), b = all.blocks.find(b => b.block === q.get('block'));
  if (b) {
    pick(b.block); const i = b.planes.indexOf(+q.get('z')); if (i >= 0) st.z = i;
    for (const [k, n] of [['a', 'left'], ['b', 'right']]) if (q.has(n)) { st[k] = b.sets[q.get(n)] ? q.get(n) : ''; $(k).value = st[k]; }
    for (const [k, n] of [['x', 'x'], ['y', 'y'], ['k', 'zoom']]) if (+q.get(n) > 0) st[k] = +q.get(n);
    if (q.get('faults') === '0') { $('faults').checked = false; $('faults').onchange({ target: $('faults') }); } hold(); show();
  } else pick(all.blocks[0].block);
})();
