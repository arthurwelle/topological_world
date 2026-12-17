// Square with diagonals: borders run at multiples of 45 degrees.
// Simulated annealing on the border network. Every move is refused if a line
// would cross or sweep over another, so the neighbours never change.
// Run: node scripts/10_diagonais.js SECONDS SEED OUTPUT [START]
const fs = require('fs'), D = 'dados/processados/';
const G = JSON.parse(fs.readFileSync(D + (process.argv[5] || 'diag') + '_inicio.json', 'utf8'));
const SECS = +process.argv[2] || 60, OUTF = process.argv[4];
let sd = (+process.argv[3] || 1) * 7919 + 13;
const rnd = () => { sd |= 0; sd = sd + 0x6D2B79F5 | 0; let t = Math.imul(sd ^ sd >>> 15, 1 | sd); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const OUT = 999, SEA = 0, L = G.size;
const W = { area: 3, shape: 3.2, clear: 1.6, sea: 300, bend: .45, sharp: 1.6, oct: .2 };
const SEAD = 20;
const X = G.x.slice(), Y = G.y.slice(), lock = G.lock.slice();      // lock: 0 free, 1 slides in x, 2 slides in y, 3 corner
const U = [], V = [], R = [], Lf = [], alive = [], inc = X.map(() => []), faces = {}, free = [], freeV = [];
const A = {}, P = {}, T = G.target, DD = {};
for (const f in T) { faces[f] = []; A[f] = 0; P[f] = 0; DD[f] = +f === SEA ? SEAD : Math.min(46, .42 * Math.sqrt(T[f])); }
const len = e => Math.hypot(X[U[e]] - X[V[e]], Y[U[e]] - Y[V[e]]);
function tally(e, s) {
  const a = s * (X[U[e]] * Y[V[e]] - X[V[e]] * Y[U[e]]) / 2, l = s * len(e);
  if (R[e] !== OUT) { A[R[e]] += a; P[R[e]] += l; }
  if (Lf[e] !== OUT) { A[Lf[e]] -= a; P[Lf[e]] += l; }
}
function addSeg(u, v, r, l) {
  const e = free.length ? free.pop() : U.length;
  U[e] = u; V[e] = v; R[e] = r; Lf[e] = l; alive[e] = true; inc[u].push(e); inc[v].push(e);
  if (r !== OUT) faces[r].push(e); if (l !== OUT) faces[l].push(e);
  tally(e, 1); return e;
}
const drop = (a, x) => { const i = a.indexOf(x); a[i] = a[a.length - 1]; a.pop(); };
function delSeg(e) {
  tally(e, -1); drop(inc[U[e]], e); drop(inc[V[e]], e);
  if (R[e] !== OUT) drop(faces[R[e]], e); if (Lf[e] !== OUT) drop(faces[Lf[e]], e);
  alive[e] = false; free.push(e);
}
for (const [u, v, r, l] of G.segs) addSeg(u, v, r, l);
const other = (e, v) => U[e] === v ? V[e] : U[e];
// ---- energy ----
const Q8 = Math.PI / 4;
function off(e) {               // 0 when the segment is exactly on one of the 8 directions
  const dx = Math.abs(X[U[e]] - X[V[e]]), dy = Math.abs(Y[U[e]] - Y[V[e]]), m = Math.min(dx, dy, Math.abs(dx - dy));
  if (m < 1e-6) return 0;
  const a = Math.atan2(dy, dx) / Q8; return .35 + 2 * Math.abs(a - Math.round(a));
}
const faceE = f => {
  if (f === OUT) return 0;
  const a = A[f];
  if (f === SEA) return W.sea * a / L / L;
  if (a <= 1) return 1e6;
  const g = Math.log(a / T[f]), q = P[f] * P[f] / (12.57 * a);
  return W.area * g * g + W.shape * Math.max(0, q - 1.2);
};
function nodeE(v) {             // bends and narrow angles
  const s = inc[v], n = s.length; if (lock[v] === 3) return 0;
  const a = []; for (const e of s) { const w = other(e, v); a.push(Math.atan2(Y[w] - Y[v], X[w] - X[v])); }
  let E = 0, straight = 9;
  for (let i = 0; i < n; i++) for (let j = i + 1; j < n; j++) {
    let d = Math.abs(a[i] - a[j]); if (d > Math.PI) d = 2 * Math.PI - d;
    if (d < 1.5) { const k = (1.5 - d) / .785; E += W.sharp * k * k * (d < .7 ? 3 : 1); }
    straight = Math.min(straight, Math.PI - d);
  }
  if (n === 2) E += W.bend * (straight < 1e-5 ? .6 : 1 + .5 * Math.max(0, straight - .8));
  else if (straight > 1e-5) E += W.bend * .55;
  return E;
}
function dist(px, py, e) {
  const ax = X[U[e]], ay = Y[U[e]], bx = X[V[e]] - ax, by = Y[V[e]] - ay;
  let t = ((px - ax) * bx + (py - ay) * by) / (bx * bx + by * by || 1e-9); t = t < 0 ? 0 : t > 1 ? 1 : t;
  return Math.hypot(px - ax - t * bx, py - ay - t * by);
}
const phi = (d, f) => { const D0 = DD[f]; if (d >= D0) return 0; const u = 1 - d / D0; let E = u * u * (f === SEA ? 5 : 1); if (d < 9) { const w = 1 - d / 9; E += 6 * w * w; } return E; };
function clearE(v) {            // distance between v (and its lines) and the rest of its faces
  let E = 0; const px = X[v], py = Y[v], s = inc[v], done = [];
  for (const e0 of s) for (const f of [R[e0], Lf[e0]]) {
    if (f === OUT || done.includes(f)) continue; done.push(f);
    const D0 = DD[f], mine = s.filter(e => R[e] === f || Lf[e] === f);
    for (const e of faces[f]) {
      const u = U[e], w = V[e];
      if (u !== v && w !== v) {
        const a = X[u], b = X[w], c = Y[u], d = Y[w];
        if (!((a < px - D0 && b < px - D0) || (a > px + D0 && b > px + D0) || (c < py - D0 && d < py - D0) || (c > py + D0 && d > py + D0))) E += phi(dist(px, py, e), f);
      }
      const z = R[e] === f ? u : w; if (z === v) continue;
      for (const m of mine) if (other(m, v) !== z) {
        const q = other(m, v), zx = X[z], zy = Y[z];
        if ((zx < px - D0 && zx < X[q] - D0) || (zx > px + D0 && zx > X[q] + D0) || (zy < py - D0 && zy < Y[q] - D0) || (zy > py + D0 && zy > Y[q] + D0)) continue;
        E += phi(dist(zx, zy, m), f);
      }
    }
  }
  return W.clear * E;
}
function localE(v) {
  let E = clearE(v) + nodeE(v); const done = [];
  for (const e of inc[v]) {
    E += W.oct * off(e) + nodeE(other(e, v));
    for (const f of [R[e], Lf[e]]) if (f !== OUT && !done.includes(f)) { done.push(f); E += faceE(f); }
  }
  return E;
}
// ---- validity ----
const cr = (ax, ay, bx, by, cx, cy) => (bx - ax) * (cy - ay) - (by - ay) * (cx - ax);
function hit(ax, ay, bx, by, cx, cy, dx, dy) {
  const a = cr(ax, ay, bx, by, cx, cy), b = cr(ax, ay, bx, by, dx, dy), c = cr(cx, cy, dx, dy, ax, ay), d = cr(cx, cy, dx, dy, bx, by);
  if (((a > 1e-7 && b > 1e-7) || (a < -1e-7 && b < -1e-7)) || ((c > 1e-7 && d > 1e-7) || (c < -1e-7 && d < -1e-7))) return false;
  if (Math.abs(a) <= 1e-7 && Math.abs(b) <= 1e-7) return Math.max(Math.min(ax, bx), Math.min(cx, dx)) <= Math.min(Math.max(ax, bx), Math.max(cx, dx)) && Math.max(Math.min(ay, by), Math.min(cy, dy)) <= Math.min(Math.max(ay, by), Math.max(cy, dy));
  return true;
}
function inTri(px, py, ax, ay, bx, by, cx, cy) {
  const a = cr(ax, ay, bx, by, px, py), b = cr(bx, by, cx, cy, px, py), c = cr(cx, cy, ax, ay, px, py);
  if (Math.abs(cr(ax, ay, bx, by, cx, cy)) < 1e-7) return false;
  return (a >= 0 && b >= 0 && c >= 0) || (a <= 0 && b <= 0 && c <= 0);
}
function canMove(v, nx, ny, segs) {
  const ox = X[v], oy = Y[v], done = [];
  if (nx < 0 || ny < 0 || nx > L || ny > L) return false;
  for (const e of segs) { const w = other(e, v); if (Math.hypot(X[w] - nx, Y[w] - ny) < 3) return false; }
  for (const e0 of segs) for (const f of [R[e0], Lf[e0]]) {
    if (f === OUT || done.includes(f)) continue; done.push(f);
    for (const e of faces[f]) {
      const a = U[e], b = V[e], z = R[e] === f ? a : b;
      for (const m of segs) {
        const w = other(m, v);
        if (z !== v && z !== w && inTri(X[z], Y[z], ox, oy, X[w], Y[w], nx, ny)) return false;
        if (a === v || b === v) continue;
        if (a === w || b === w) {
          const q = a === w ? b : a, dx = nx - X[w], dy = ny - Y[w], ex = X[q] - X[w], ey = Y[q] - Y[w];
          if (Math.abs(dx * ey - dy * ex) < 1e-7 * (Math.abs(dx * ex + dy * ey) + 1) && dx * ex + dy * ey > 0) return false;
        } else if (hit(nx, ny, X[w], Y[w], X[a], Y[a], X[b], Y[b])) return false;
      }
    }
  }
  // own lines must not lie on top of each other
  for (let i = 0; i < segs.length; i++) for (let j = i + 1; j < segs.length; j++) {
    const p = other(segs[i], v), q = other(segs[j], v), dx = X[p] - nx, dy = Y[p] - ny, ex = X[q] - nx, ey = Y[q] - ny;
    if (Math.abs(dx * ey - dy * ex) < 1e-7 * (Math.abs(dx * ex + dy * ey) + 1) && dx * ex + dy * ey > 0) return false;
  }
  return true;
}
function place(v, nx, ny) { for (const e of inc[v]) tally(e, -1); X[v] = nx; Y[v] = ny; for (const e of inc[v]) tally(e, 1); }
// ---- moves ----
let temp = 1; const ok = d => d <= 0 || rnd() < Math.exp(-d / temp);
const DIR = [[1, 0], [1, 1], [0, 1], [-1, 1]];
const live = []; const relist = () => { live.length = 0; for (let v = 0; v < X.length; v++) if (inc[v].length && lock[v] !== 3) live.push(v); };
relist();
function meet(a, d, b, g) {     // crossing of two lines given by point and direction
  const k = d[0] * g[1] - d[1] * g[0]; if (!k) return null;
  const t = ((X[b] - X[a]) * g[1] - (Y[b] - Y[a]) * g[0]) / k; return [X[a] + t * d[0], Y[a] + t * d[1]];
}
function spot(v, reach) {       // new place for v: random, or where its lines fall on the 8 directions
  const s = inc[v];
  if (lock[v]) {
    const k = lock[v] === 1, w = s.map(e => other(e, v)).find(q => !(k ? Math.abs(Y[q] - Y[v]) < 1e-9 : Math.abs(X[q] - X[v]) < 1e-9));
    if (w !== undefined && rnd() < .6) { const d = DIR[(rnd() * 4) | 0], p = k ? (d[1] ? [X[w] + (Y[v] - Y[w]) * d[0] / d[1], Y[v]] : null) : (d[0] ? [X[v], Y[w] + (X[v] - X[w]) * d[1] / d[0]] : null); if (p) return p; }
    const t = (rnd() - .5) * 2 * reach; return k ? [X[v] + t, Y[v]] : [X[v], Y[v] + t];
  }
  const r = rnd();
  if (r < .55 && s.length > 1) {
    const i = (rnd() * s.length) | 0, j = (i + 1 + ((rnd() * (s.length - 1)) | 0)) % s.length;
    return meet(other(s[i], v), DIR[(rnd() * 4) | 0], other(s[j], v), DIR[(rnd() * 4) | 0]);
  }
  if (r < .75) { const w = other(s[(rnd() * s.length) | 0], v), l = Math.hypot(X[w] - X[v], Y[w] - Y[v]) || 1, t = (rnd() - .5) * 2 * reach / l; return [X[v] + t * (X[w] - X[v]), Y[v] + t * (Y[w] - Y[v])]; }
  return [X[v] + (rnd() - .5) * 2 * reach, Y[v] + (rnd() - .5) * 2 * reach];
}
function moveV(v, p) {
  if (!p || Math.hypot(p[0] - X[v], p[1] - Y[v]) < 1e-9 || !canMove(v, p[0], p[1], inc[v])) return;
  const e0 = localE(v), x = X[v], y = Y[v]; place(v, p[0], p[1]);
  if (!ok(localE(v) - e0)) place(v, x, y);
}
function slide(e, reach) {      // shift a whole straight line; side lines keep their direction
  let dx = X[V[e]] - X[U[e]], dy = Y[V[e]] - Y[U[e]]; const l = Math.hypot(dx, dy); dx /= l; dy /= l;
  const chain = [U[e], V[e]], on = [e];
  for (const end of [0, 1]) for (let v = chain[end ? chain.length - 1 : 0], k = e; ;) {
    const n = inc[v].find(g => g !== k && Math.abs((X[other(g, v)] - X[v]) * dy - (Y[other(g, v)] - Y[v]) * dx) < 1e-6);
    if (n === undefined || on.includes(n) || chain.length > 14) break;
    v = other(n, v); k = n; on.push(n); if (end) chain.push(v); else chain.unshift(v);
  }
  const t = (rnd() - .5) * 2 * reach, plan = [];
  for (const v of chain) {
    if (lock[v] === 3) return;
    let gx, gy;
    if (lock[v]) { gx = lock[v] === 1 ? 1 : 0; gy = 1 - gx; }
    else { const s = inc[v].filter(g => !on.includes(g)); if (!s.length) { gx = -dy; gy = dx; } else { const w = other(s[(rnd() * s.length) | 0], v); gx = X[w] - X[v]; gy = Y[w] - Y[v]; } }
    const k = gx * -dy + gy * dx; if (Math.abs(k) < 1e-6) return;
    plan.push([v, X[v] + gx * t / k, Y[v] + gy * t / k, X[v], Y[v]]);
  }
  let dE = 0, i = 0;
  for (; i < plan.length; i++) {
    const [v, x, y] = plan[i]; if (!canMove(v, x, y, inc[v])) break;
    const a = localE(v); place(v, x, y); dE += localE(v) - a;
  }
  if (i < plan.length || !ok(dE)) while (i--) place(plan[i][0], plan[i][3], plan[i][4]);
}
function addBend(e) {
  const u = U[e], v = V[e], r = R[e], l = Lf[e]; if (r === OUT || l === OUT || len(e) < 24) return;
  const t = .2 + .6 * rnd(), mx = X[u] + t * (X[v] - X[u]), my = Y[u] + t * (Y[v] - Y[u]);
  const p = rnd() < .8 ? meet(u, DIR[(rnd() * 4) | 0], v, DIR[(rnd() * 4) | 0]) : [mx + (rnd() - .5) * 50, my + (rnd() - .5) * 50];
  if (!p) return;
  const before = localE(u) + localE(v), b = freeV.length ? freeV.pop() : X.length;
  // energies are summed around u, v and b; the overlap is the same before and after
  const g0 = group([u, v]); delSeg(e); X[b] = mx; Y[b] = my; lock[b] = 0; inc[b] = []; const s1 = addSeg(u, b, r, l), s2 = addSeg(b, v, r, l);
  const back = () => { delSeg(s1); delSeg(s2); inc[b] = []; freeV.push(b); addSeg(u, v, r, l); };
  if (!canMove(b, p[0], p[1], inc[b])) return back();
  place(b, p[0], p[1]);
  if (!ok(group([u, v, b], r, l) - g0)) { place(b, mx, my); back(); } else relist();
}
function cutBend(b) {
  if (inc[b].length !== 2 || lock[b]) return;
  const [e1, e2] = inc[b], u = other(e1, b), v = other(e2, b); if (u === v) return;
  if (inc[u].some(e => other(e, u) === v)) return;
  const t = ((X[b] - X[u]) * (X[v] - X[u]) + (Y[b] - Y[u]) * (Y[v] - Y[u])) / ((X[v] - X[u]) ** 2 + (Y[v] - Y[u]) ** 2);
  const q = Math.min(.9, Math.max(.1, t)), px = X[u] + q * (X[v] - X[u]), py = Y[u] + q * (Y[v] - Y[u]), x = X[b], y = Y[b];
  const straight = Math.hypot(px - x, py - y) < 1e-7; if (!straight && !canMove(b, px, py, inc[b])) return;
  const fwd = U[e1] === u, r = fwd ? R[e1] : Lf[e1], l = fwd ? Lf[e1] : R[e1];
  const g0 = group([u, v, b], r, l); place(b, px, py); delSeg(e1); delSeg(e2); const e = addSeg(u, v, r, l);
  if (ok(group([u, v]) - g0)) { inc[b] = []; freeV.push(b); relist(); }
  else { delSeg(e); X[b] = px; Y[b] = py; addSeg(u, b, r, l); addSeg(b, v, r, l); place(b, x, y); }
}
function group(vs) {            // energy of the parts touched when a bend appears or goes
  let E = 0; const fs = [], es = [];
  for (const v of vs) { E += nodeE(v); for (const e of inc[v]) { if (!es.includes(e)) es.push(e); } }
  const e0 = inc[vs[0]].filter(e => vs.includes(other(e, vs[0])));
  for (const e of e0.length ? e0 : es) for (const f of [R[e], Lf[e]]) if (f !== OUT && !fs.includes(f)) fs.push(f);
  for (const f of fs) E += faceE(f) + W.clear * faceClear(f);
  for (const e of es) E += W.oct * off(e);
  return E;
}
function faceClear(f) {
  let E = 0; const s = faces[f], D0 = DD[f];
  for (const a of s) { const z = R[a] === f ? U[a] : V[a], x = X[z], y = Y[z]; for (const e of s) { const u = U[e], w = V[e]; if (u === z || w === z) continue; if ((X[u] < x - D0 && X[w] < x - D0) || (X[u] > x + D0 && X[w] > x + D0) || (Y[u] < y - D0 && Y[w] < y - D0) || (Y[u] > y + D0 && Y[w] > y + D0)) continue; E += phi(dist(x, y, e), f); } }
  return E;
}
function stats() {
  let odd = 0, n = 0, q = [], er = [], bends = 0;
  for (let e = 0; e < U.length; e++) if (alive[e]) { n++; if (off(e)) odd++; }
  for (const f in T) if (+f !== SEA) { q.push(P[f] * P[f] / (12.57 * A[f])); er.push(Math.abs(A[f] / T[f] - 1)); }
  for (const v of live) if (inc[v].length === 2) bends++;
  q.sort((a, b) => a - b); er.sort((a, b) => a - b); const m = a => a[a.length >> 1];
  let E = 0; for (const f in T) E += faceE(+f) + W.clear * faceClear(+f); for (const v of live) E += nodeE(v);
  return { E, odd, n, bends, alongado: m(q), pior: q[q.length - 1], p90: q[(q.length * .9) | 0], area: m(er), areaMax: er[er.length - 1], mar: A[SEA] / L / L };
}
const show = (k, n) => { const s = stats(); console.log(`${k}s passos ${(n / 1e6).toFixed(1)}M energia ${s.E.toFixed(0)} fora de 45: ${s.odd}/${s.n} dobras ${s.bends} alongamento mediano ${s.alongado.toFixed(2)} p90 ${s.p90.toFixed(2)} max ${s.pior.toFixed(1)} area mediano ${s.area.toFixed(2)} max ${s.areaMax.toFixed(2)} mar ${(100 * s.mar).toFixed(1)}%`); return s; };
const t0 = Date.now(); let n = 0, next = 0, f = 0;
show(0, 0);
while (f < 1) {
  f = (Date.now() - t0) / 1000 / SECS;
  temp = 1.6 * Math.pow(.01, Math.min(1, f / .95)); W.oct = .25 * Math.pow(160, Math.min(1, f / .85));
  const reach = 70 * Math.pow(.12, f);
  for (let k = 0; k < 2000; k++, n++) {
    const r = rnd();
    if (r < .62) { const v = live[(rnd() * live.length) | 0]; moveV(v, spot(v, reach)); }
    else { let e; do e = (rnd() * U.length) | 0; while (!alive[e]);
      if (r < .90) { if (R[e] !== OUT && Lf[e] !== OUT) slide(e, reach); }
      else if (r < .94) addBend(e);
      else { const v = live[(rnd() * live.length) | 0]; cutBend(v); } }
  }
  if (f * 8 >= next) { show((f * SECS).toFixed(0), n); next++; }
}
const s = show('fim ' + SECS, n);
const segs = []; for (let e = 0; e < U.length; e++) if (alive[e]) segs.push([U[e], V[e], R[e], Lf[e]]);
fs.writeFileSync(OUTF, JSON.stringify({ x: X, y: Y, segs, stats: s }));
