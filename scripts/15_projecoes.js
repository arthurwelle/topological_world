// Ordinary map in six projections, computed once at build time with d3 (the page itself has no d3).
// node scripts/15_projecoes.js <node_modules folder>  ->  dados/processados/projecoes.json
// key -> {vb, esfera: outline path, p: {code: path}, n: [neutral paths], d: {code: [x, y]} small-country dots}
const {createRequire} = require('module');
const fs = require('fs');
const req = createRequire(process.argv[2].replace(/\/?$/, '/'));
const d3 = {...req('d3-geo'), ...req('d3-geo-projection'), ...req('d3-geo-polygon')};

const W = 1400, PAD = 8;
const PROJ = {
  equalearth: () => d3.geoEqualEarth(),
  winkel: () => d3.geoWinkel3(),
  robinson: () => d3.geoRobinson(),
  goode: () => d3.geoInterruptedHomolosine(),
  dymaxion: () => d3.geoAirocean(),
  imago: () => d3.geoImago().k(0.68),   // Kunimune's Imago at the exponent closest to the AuthaGraph
};
const geo = JSON.parse(fs.readFileSync('dados/processados/paises_geo.json', 'utf8'));
const sphere = {type: 'Sphere'};
// "M1,2L3,4L5,6Z" with whole numbers -> "M1 2l2 2 2 2z": relative steps are short; repeated points dropped
function compact(d) {
  if (!d) return d;
  let s = '';
  for (const ring of d.split('M').slice(1)) {
    const pts = ring.replace(/Z$/, '').split('L').map(p => p.split(',').map(Number));
    let [x, y] = pts[0], part = `M${x} ${y}`, l = '', n = 0;
    for (const [a, b] of pts.slice(1)) {
      if (a === x && b === y) continue;
      const dx = a - x, dy = b - y;
      l += (dx < 0 || l === '' ? '' : ' ') + dx + (dy < 0 ? '' : ' ') + dy;
      x = a; y = b; n++;
    }
    if (n >= 2) s += part + 'l' + l + 'z';
  }
  return s;
}
const out = {};
for (const [key, make] of Object.entries(PROJ)) {
  const pr = make().precision(0.2);
  pr.fitWidth(W, sphere);
  const path = d3.geoPath(pr).digits(0);
  const [[x0, y0], [x1, y1]] = path.bounds(sphere);
  const r = {vb: [x0 - PAD, y0 - PAD, x1 - x0 + 2 * PAD, y1 - y0 + 2 * PAD].map(v => Math.round(v)).join(' '),
             esfera: compact(path(sphere)), p: {}, n: [], d: {}};
  for (const f of geo.features) {
    const d = compact(path(f)) || '', c = f.properties.c;
    if (!c) { if (d) r.n.push(d); continue; }
    r.p[c] = d;
    // dot for countries too small to point at (some vanish at whole numbers): the largest part's centre
    if (path.area(f) < 22 || !d) {
      const big = f.geometry.coordinates.map(p => ({type: 'Polygon', coordinates: p}))
        .sort((a, b) => d3.geoArea(b) - d3.geoArea(a))[0];
      const [x, y] = path.centroid(big);
      if (isFinite(x)) r.d[c] = [Math.round(x * 10) / 10, Math.round(y * 10) / 10];
    }
  }
  out[key] = r;
  const lost = Object.keys(r.p).filter(c => !r.p[c] && !r.d[c]);
  if (lost.length) throw new Error(key + ' sem desenho: ' + lost);
  console.log(key, r.vb, Object.keys(r.p).length, 'países', Object.keys(r.d).length, 'pontos',
              Math.round(JSON.stringify(r).length / 1024), 'KB');
}
fs.writeFileSync('dados/processados/projecoes.json', JSON.stringify(out));
