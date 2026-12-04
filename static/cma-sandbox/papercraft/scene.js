// CMA 沙箱生命周期 · 纸艺版。用 xikhar/papercraft 的方法与工具库搭建（harness.js 与 lib/ 原样使用，MIT）。
//
// PAPER SPEC
// BRIEF    一个云端沙箱里 Agent 完成一次任务的全过程，七个阶段；素材是 cma 品牌原型（像素幽灵、青柠绿、深色面板）。
// SUBJECT  一张裁切垫上的纸质“云端工位”：三折屏风式的沙箱，幽灵是站立的纸片；第一眼看中间那只幽灵。
// STOCK    哑光卡纸，纤维很淡。
// PALETTE  垫面 #e6e6da / 水洗 #d9dfc6；主色青柠 #c6ee63（浅 #dcf79a，深 #8eb43b）；对比色：墨 #21211e、深面板 #2b2b30、
//          粉 #ef7fa9、牛皮纸 #c9a474；奶白 #fffdf4；阴影偏橄榄 #7c7a3e。取自品牌浅色主题，没有用示例场景的颜色。
// LIGHT    模板默认的侧上方暖主光，正面补光；阴影色改为橄榄。
// LENS     fov 26，俯角 47，距离 54；地面铺满画面，没有地平线。
// GROUND   带点阵和十字标的裁切垫；每个沙箱下是一块撕边的浅青柠垫片；一条虚线纸带是“运行指针”的路线。
// LAYOUT   引导线：任务板 → 沙箱 A → 沙箱 B → Artifact 架；后排六个环境；四周是文件、文件夹、盆栽、机柜和纸云。
// MOTION   只有绕折线的翻起与折下；按时间轴提示逐件翻起，结尾整页合上后重播。
// LIFE     幽灵各干各的：画画、敲电脑、打算盘（小幅摆动）；没有天气。
// SOUND    工具库自带的纸张翻动声（第一次点击后才有声音）。
import * as P2 from 'papercraft/lib/paperkit-2d.js';
import { createHarness } from './harness.js';

const C = { ground: '#dfe4de', wash: '#cfdacb', washB: '#e9ece6', pad: '#d3e8a4', dot: '#a9b3a6', route: '#f7f9f3',
  lime: '#c6ee63', limeLt: '#dcf79a', limeDk: '#8eb43b', leaf: '#6f9150', leafB: '#8fb05a',
  ink: '#21211e', panel: '#2b2b30', panelLt: '#45454e', cream: '#fffdf4', metal: '#9a96a6', metalDk: '#6f6b7c',
  kraft: '#c9a474', kraftDk: '#a07c4e', pink: '#ef7fa9', red: '#d2504f', blue: '#6fa8c9', amber: '#ecc04f' };
const D = P2.draw2, MONO = 'ui-monospace, "SF Mono", Menlo, Consolas, monospace';

const H = createHarness({ ground: C.ground, stock: '#f3f5ef', autoOpen: false,
  view: { pitch: 47, dist: 56, target: [0.5, 1.5, -4.6] }, bounds: { x0: -58, x1: 58, z0: -54, z1: 34 }, subject: [-1.5, -1.5], light: { leak: '#6f7a4a', key: '#fff3e2', fill: '#eef2ea', sky: '#f3f7f0', ground: '#b4b8a2' },
  lens: { focusBand: 0.46, ramp: 0.42, maxBlur: 9, haze: '#dfe2cf', hazeAmount: 0.18, greenDesat: 0, tint: [1.0, 1.0, 1.0], saturation: 1.0, exposure: 0.88, contrast: 1.12, aoTint: '#565a3a', shadowTint: '#2a2c1a' } });

// ---- 布局 ------------------------------------------------------------------------------------------------------
const A = { x: -4.5, z: -1.5 }, B = { x: 5.5, z: -1.5 }, BOARD = { x: -15.2, z: -3.6 }, SHELF = { x: 15.4, z: 0.4 };
const ROW_Z = -11.8, ROW_S = 0.78;
const ROW = [
  { name: 'Design preview', act: 'paint' }, { name: 'Customer research', act: 'type' }, { name: 'Billing fixtures', act: 'abacus' },
  { name: 'Documentation', act: 'sleep' }, { name: 'Mobile QA', act: 'type' }, { name: 'Checkout lab', act: 'fail' },
].map((r, i) => ({ ...r, x: -18.5 + i * 7.4, z: ROW_Z }));
const route = P2.pathLine([[BOARD.x + 0.8, BOARD.z + 2.6], [-12.2, 2.0], [-8.4, 4.5], [A.x, 3.2], [0.4, 4.7], [B.x, 3.2], [10.4, 4.8], [SHELF.x - 0.8, SHELF.z + 2.8]]);

// ---- 地面：裁切垫 ----------------------------------------------------------------------------------------------
const padPts = (x, z, w, d) => [[x - w / 2, z - d / 2], [x + w / 2, z - d / 2], [x + w / 2, z + d / 2], [x - w / 2, z + d / 2]];
H.printGround(({ g, ppu, X, Z, washes, torn, bandOf }) => {
  washes([C.wash, C.wash, C.washB]);
  const b = H.bounds;
  g.fillStyle = P2.rgba(C.dot, 0.85);
  for (let x = Math.ceil(b.x0 / 2) * 2; x < b.x1; x += 2) for (let z = Math.ceil(b.z0 / 2) * 2; z < b.z1; z += 2) { g.beginPath(); g.arc(X(x), Z(z), 0.075 * ppu, 0, 7); g.fill(); }
  g.strokeStyle = P2.rgba(C.dot, 0.9); g.lineWidth = 0.09 * ppu;
  for (let x = Math.ceil(b.x0 / 10) * 10; x < b.x1; x += 10) for (let z = Math.ceil(b.z0 / 10) * 10; z < b.z1; z += 10) {
    g.beginPath(); g.moveTo(X(x - 0.5), Z(z)); g.lineTo(X(x + 0.5), Z(z)); g.moveTo(X(x), Z(z - 0.5)); g.lineTo(X(x), Z(z + 0.5)); g.stroke(); }
  for (const p of [A, B]) torn(padPts(p.x, p.z + 0.3, 10.6, 7.6), C.pad);
  for (const r of ROW) torn(padPts(r.x, r.z + 0.2, 6.9, 5.6), P2.rgba(C.pad, 0.85));
  torn(padPts(BOARD.x, BOARD.z + 0.2, 6.6, 3.6), P2.rgba(C.washB, 0.9)); torn(padPts(SHELF.x, SHELF.z + 0.3, 7.6, 4.2), P2.rgba(C.washB, 0.9));
  torn(bandOf(route.pts, 0.62), C.route);
  g.strokeStyle = P2.rgba(C.ink, 0.72); g.lineWidth = 0.2 * ppu; g.lineCap = 'round'; g.setLineDash([0.75 * ppu, 0.6 * ppu]);
  g.beginPath(); route.pts.forEach(([x, z], i) => (i ? g.lineTo(X(x), Z(z)) : g.moveTo(X(x), Z(z)))); g.stroke(); g.setLineDash([]);
});

// ---- 零件 ------------------------------------------------------------------------------------------------------
const text = (g, str, x, y, size, color, { align = 'center', weight = 700 } = {}) => {
  g.save(); g.translate(x, y); g.scale(size / 40, -size / 40); g.font = `${weight} 40px ${MONO}`; g.textAlign = align; g.textBaseline = 'middle';
  g.fillStyle = color; g.fillText(str, 0, 0); g.restore(); };
const grow = (poly, e) => {              // 把直角多边形整体向外扩 e
  let area = 0; const n = poly.length;
  poly.forEach(([x, y], i) => { const [x2, y2] = poly[(i + 1) % n]; area += x * y2 - x2 * y; });
  const s = area > 0 ? 1 : -1;
  return poly.map(([x, y], i) => { const p = poly[(i + n - 1) % n], q = poly[(i + 1) % n];
    const a = [x - p[0], y - p[1]], bb = [q[0] - x, q[1] - y], la = Math.hypot(...a), lb = Math.hypot(...bb);
    return [x + e * s * (a[1] / la + bb[1] / lb), y + e * s * (-a[0] / la - bb[0] / lb)]; });
};
// 幽灵：按品牌图形的像素轮廓裁出，墨色底卡 + 青柠身体 + 贴上去的眼睛
const GHOST = [[3, 0], [12, 0], [12, 1], [14, 1], [14, 2], [15, 2], [15, 15], [12, 15], [12, 13], [9, 13], [9, 15], [6, 15], [6, 13], [3, 13], [3, 15], [0, 15], [0, 2], [1, 2], [1, 1], [3, 1]];
function ghostPiece(w = 3.9, { eyes = 'open', tone = C.lime } = {}) {
  const e = 0.8, u = w / (15 + 2 * e), X = (c) => (c - 7.5) * u, Y = (r) => (15 - r + e) * u;
  const body = GHOST.map(([c, r]) => [X(c), Y(r)]), outline = grow(body, e * u);
  return P2.drawnPiece((g, ink) => {
    g.fillStyle = ink(C.ink); D.poly(g, outline);
    g.fillStyle = ink(tone); D.poly(g, body);
    g.fillStyle = ink(C.ink);
    if (eyes === 'open') { D.rect(g, X(5), Y(8), 2 * u, 4 * u); D.rect(g, X(10), Y(8), 2 * u, 4 * u); }
    else { D.rect(g, X(4.4), Y(7.4), 3.2 * u, 1.1 * u); D.rect(g, X(9.4), Y(7.4), 3.2 * u, 1.1 * u); }
  }, { w: w + 0.3, h: w + 0.3, name: 'ghost' });
}
// 沙箱的屏风面板：深色面板 + 点阵 + 一圈彩色边框，主面板带标题栏
const panelPts = (w, h, c = 0.35) => [[-w / 2, 0], [w / 2, 0], [w / 2, h - c], [w / 2 - c, h], [-w / 2 + c, h], [-w / 2, h - c]];
const panelPaint = (tone, bar = true) => (P) => {
  const { box } = P, t = 0.26, top = bar ? 0.82 : t;
  P.gradient(P2.shade(C.panel, 0.1), P2.shade(C.panel, -0.08), 0.5); P.felt(0.45);
  P.draw((g) => { g.fillStyle = P2.rgba(C.panelLt, 0.95);
    for (let x = box.x0 + 0.62; x < box.x1 - 0.4; x += 0.62) for (let y = box.y0 + 0.62; y < box.y1 - top - 0.2; y += 0.62) { g.beginPath(); g.arc(x, y, 0.07, 0, 7); g.fill(); } });
  P.layer((g) => { D.rect(g, box.x0, box.y0, t, box.h); D.rect(g, box.x1 - t, box.y0, t, box.h); D.rect(g, box.x0, box.y0, box.w, t); D.rect(g, box.x0, box.y1 - top, box.w, top); }, tone);
  if (bar) P.draw((g) => { g.fillStyle = P2.rgba(C.ink, 0.85); for (let i = 0; i < 3; i++) { g.beginPath(); g.arc(box.x0 + 0.62 + i * 0.5, box.y1 - 0.41, 0.14, 0, 7); g.fill(); } });
  P.innerShade('#101014', { alpha: 0.3, blurPx: 8 });
};
const signPiece = (label, dot = C.lime) => { const w = Math.max(3.0, label.length * 0.285 + 1.3);
  return P2.drawnPiece((g, ink) => {
    g.fillStyle = ink(C.kraftDk); D.rect(g, -w / 2 + 0.3, 0, 0.28, 0.5); D.rect(g, w / 2 - 0.58, 0, 0.28, 0.5);
    g.fillStyle = ink(C.cream); D.rect(g, -w / 2, 0.3, w, 0.95, 0.16);
    g.fillStyle = ink(dot); D.ell(g, -w / 2 + 0.5, 0.775, 0.19, 0.19);
    text(g, label, -w / 2 + 0.9, 0.76, 0.44, ink(C.ink, 'print'), { align: 'left' });
  }, { w: w + 0.3, h: 1.5, name: 'sign' }); };
const laptopPiece = () => P2.drawnPiece((g, ink) => {
  g.fillStyle = ink(C.metalDk); D.poly(g, [[-1.25, 0], [1.25, 0], [1.05, 0.3], [-1.05, 0.3]]);
  g.fillStyle = ink(C.metal); D.rect(g, -1.0, 0.24, 2.0, 1.3, 0.12);
  g.fillStyle = ink(C.cream); D.rect(g, -0.26, 0.72, 0.52, 0.44, 0.1);
  g.fillStyle = ink(C.metal, 'print'); D.rect(g, -0.14, 0.86, 0.09, 0.16); D.rect(g, 0.06, 0.86, 0.09, 0.16);
}, { w: 2.8, h: 1.7, name: 'laptop' });
const easelPiece = () => P2.drawnPiece((g, ink) => {
  g.fillStyle = ink(C.kraftDk); D.poly(g, [[-1.25, 0], [-0.95, 0], [-0.2, 2.2], [-0.5, 2.2]]); D.poly(g, [[1.25, 0], [0.95, 0], [0.2, 2.2], [0.5, 2.2]]);
  g.fillStyle = ink(C.kraft); D.rect(g, -1.5, 1.35, 3.0, 0.24); D.rect(g, -1.42, 1.5, 2.84, 2.75, 0.06);
  g.fillStyle = ink(C.cream); D.rect(g, -1.22, 1.7, 2.44, 2.35);
  g.fillStyle = ink(C.blue); D.rect(g, -1.22, 2.9, 2.44, 1.15);
  g.fillStyle = ink(C.amber); D.ell(g, 0.62, 3.45, 0.3, 0.3);
  g.fillStyle = ink(C.leafB); D.ell(g, -0.45, 1.95, 1.0, 0.75);
  g.fillStyle = ink(C.lime); D.ell(g, 0.55, 1.8, 0.85, 0.55);
  g.fillStyle = ink(C.pink); D.ell(g, -0.6, 2.5, 0.2, 0.2); D.ell(g, 0.1, 2.3, 0.16, 0.16);
}, { w: 3.3, h: 4.5, name: 'easel' });
const brushPiece = () => P2.drawnPiece((g, ink) => {
  g.fillStyle = ink(C.kraftDk); D.rect(g, -0.13, 0, 0.26, 1.7, 0.08);
  g.fillStyle = ink(C.metal); D.rect(g, -0.17, 1.6, 0.34, 0.3);
  g.fillStyle = ink(C.pink); D.ell(g, 0, 2.15, 0.22, 0.34);
}, { w: 0.8, h: 2.6, name: 'brush' });
const abacusPiece = () => P2.drawnPiece((g, ink) => {
  g.fillStyle = ink(C.kraftDk); D.rect(g, -1.6, 0, 3.2, 2.7, 0.14);
  g.fillStyle = ink(C.cream); D.rect(g, -1.34, 0.26, 2.68, 2.18, 0.05);
  const beads = [C.pink, C.amber, C.lime, C.blue];
  for (let r = 0; r < 4; r++) {
    const y = 0.55 + r * 0.53, gap = [3, 1, 4, 2][r];
    g.fillStyle = ink(C.ink, 'print'); D.rect(g, -1.34, y - 0.035, 2.68, 0.07);
    g.fillStyle = ink(beads[r]);
    for (let i = 0; i < 6; i++) D.ell(g, -1.08 + i * 0.3 + (i >= gap ? 0.62 : 0), y, 0.14, 0.2);
  }
}, { w: 3.5, h: 2.9, name: 'abacus' });
const filePiece = (i) => P2.drawnPiece((g, ink) => {
  g.fillStyle = ink(P2.shade(C.cream, -0.1)); D.rect(g, -0.7, 0, 1.3, 1.8, 0.06);
  g.fillStyle = ink(C.cream); D.rect(g, -0.6, 0.08, 1.3, 1.8, 0.06);
  g.fillStyle = ink([C.lime, C.pink, C.amber, C.blue, C.lime, C.pink][i % 6]); D.rect(g, -0.6, 1.5, 1.3, 0.38, 0.06);
  g.fillStyle = ink(C.metalDk, 'print'); for (let k = 0; k < 4; k++) D.rect(g, -0.42, 0.35 + k * 0.27, k === 3 ? 0.6 : 0.94, 0.09);
}, { w: 1.7, h: 2.1, name: 'file' });
const bubblePiece = (kind) => P2.drawnPiece((g, ink) => {
  g.fillStyle = ink(C.metalDk); D.rect(g, -0.15, 0, 0.3, 4.3, 0.08); D.rect(g, -0.5, 0, 1.0, 0.22, 0.08);
  g.fillStyle = ink(C.ink); D.rect(g, -1.42, 4.0, 2.84, 2.34, 0.62);
  g.fillStyle = ink(C.cream); D.rect(g, -1.26, 4.16, 2.52, 2.02, 0.5);
  if (kind === '?') text(g, '?', 0, 5.12, 1.7, ink(C.ink, 'print'));
  if (kind === 'zz') { text(g, 'z', -0.42, 4.9, 1.0, ink(C.metalDk, 'print')); text(g, 'Z', 0.36, 5.3, 1.45, ink(C.metalDk, 'print')); }
  if (kind === 'dots') ['#8eb43b', C.metal, C.metal].forEach((c, i) => { g.fillStyle = ink(c); D.rect(g, -0.82 + i * 0.6, 4.95, 0.42, 0.42, 0.05); });
  if (kind === 'x') { g.fillStyle = ink(C.red); const q = 0.2; for (const sx of [-1, 1]) D.poly(g, [[-0.62 * sx, 4.6 + q], [-0.62 * sx + q * sx, 4.6], [0.62 * sx, 5.74 - q], [0.62 * sx - q * sx, 5.74]]); }
  if (kind === 'love') for (const [hx, hy, s] of [[-0.42, 5.0, 1], [0.52, 5.42, 0.72]]) { g.fillStyle = ink(C.pink);
    D.ell(g, hx - 0.2 * s, hy + 0.16 * s, 0.26 * s, 0.26 * s); D.ell(g, hx + 0.2 * s, hy + 0.16 * s, 0.26 * s, 0.26 * s); D.poly(g, [[hx - 0.44 * s, hy + 0.06 * s], [hx + 0.44 * s, hy + 0.06 * s], [hx, hy - 0.46 * s]]); }
}, { w: 3.1, h: 6.6, name: 'bubble ' + kind });
const gatePiece = () => P2.drawnPiece((g, ink) => {
  g.fillStyle = ink(C.ink); D.rect(g, -3.1, 0, 0.42, 2.1, 0.1); D.rect(g, 2.68, 0, 0.42, 2.1, 0.1);
  g.fillStyle = ink(C.amber); D.rect(g, -3.0, 1.05, 6.0, 0.8, 0.14);
  g.fillStyle = ink(C.ink); for (let i = 0; i < 5; i++) { const x = -2.5 + i * 1.15; D.poly(g, [[x, 1.05], [x + 0.42, 1.05], [x + 0.84, 1.85], [x + 0.42, 1.85]]); }
}, { w: 6.6, h: 2.3, name: 'gate' });
const pennantPiece = () => P2.drawnPiece((g, ink) => {
  g.fillStyle = ink(C.metalDk); D.rect(g, -0.95, 0, 0.3, 5.0, 0.08); D.rect(g, -1.3, 0, 1.0, 0.24, 0.08);
  g.fillStyle = ink(C.ink); D.poly(g, [[-0.8, 5.0], [1.45, 4.1], [-0.8, 3.1]]);
  g.fillStyle = ink(C.lime); D.poly(g, [[-0.66, 4.78], [1.05, 4.1], [-0.66, 3.34]]);
}, { w: 3.2, h: 5.3, name: 'pennant' });
const boardPiece = () => P2.drawnPiece((g, ink) => {
  g.fillStyle = ink(C.kraftDk); D.poly(g, [[-2.1, 0], [-1.7, 0], [-1.0, 1.6], [-1.4, 1.6]]); D.poly(g, [[2.1, 0], [1.7, 0], [1.0, 1.6], [1.4, 1.6]]);
  g.fillStyle = ink(C.kraft); D.rect(g, -2.5, 1.2, 5.0, 3.5, 0.18);
  g.fillStyle = ink(C.cream); D.rect(g, -2.2, 1.45, 4.4, 3.0, 0.08);
  g.fillStyle = ink(C.metal); D.rect(g, -0.6, 4.4, 1.2, 0.46, 0.1);
  text(g, 'TASK', -1.9, 3.85, 0.62, ink(C.ink, 'print'), { align: 'left' });
  g.fillStyle = ink(C.metalDk, 'print'); D.rect(g, -1.9, 3.1, 3.6, 0.14); D.rect(g, -1.9, 2.72, 2.9, 0.14); D.rect(g, -1.9, 2.34, 1.7, 0.14);
  g.fillStyle = ink(C.lime); D.rect(g, 0.55, 1.68, 1.4, 0.56, 0.14);
}, { w: 5.3, h: 5.0, name: 'task board' });
const shelfPiece = () => P2.drawnPiece((g, ink) => {
  g.fillStyle = ink(C.kraftDk); D.rect(g, -3.1, 0, 6.2, 2.9, 0.12);
  g.fillStyle = ink(P2.shade(C.kraft, -0.25)); D.rect(g, -2.84, 0.26, 5.68, 2.38);
  g.fillStyle = ink(P2.shade(C.cream, -0.08)); D.rect(g, -2.5, 0.26, 0.9, 1.5, 0.04); D.rect(g, -1.45, 0.26, 0.9, 1.3, 0.04);
  g.fillStyle = ink(C.blue); D.rect(g, -2.5, 1.5, 0.9, 0.26); g.fillStyle = ink(C.amber); D.rect(g, -1.45, 1.3, 0.9, 0.26);
  g.fillStyle = ink(C.cream); D.rect(g, -1.5, 2.78, 3.0, 0.84, 0.14);
  text(g, 'ARTIFACTS', 0, 3.25, 0.4, ink(C.ink, 'print'));
}, { w: 6.5, h: 3.8, name: 'shelf' });
const artifactPiece = () => P2.drawnPiece((g, ink) => {
  g.fillStyle = ink(P2.shade(C.cream, -0.1)); D.rect(g, -1.06, 0, 2.0, 2.9, 0.08);
  g.fillStyle = ink(C.cream); D.rect(g, -0.94, 0.1, 2.0, 2.9, 0.08);
  g.fillStyle = ink(C.lime); D.rect(g, -0.94, 2.4, 2.0, 0.6, 0.08);
  g.fillStyle = ink(C.metalDk, 'print'); for (let k = 0; k < 4; k++) D.rect(g, -0.68, 0.95 + k * 0.33, k === 0 ? 0.8 : 1.45, 0.11);
  g.fillStyle = ink(C.pink); D.ell(g, 0.62, 0.52, 0.3, 0.3);
}, { w: 2.5, h: 3.2, name: 'artifact' });
// 四周的陈设
const KIND = {
  docs: () => P2.drawnPiece((g, ink) => {
    [[-0.95, 0, -0.14], [-0.82, 0.14, -0.07], [-0.7, 0.28, 0]].forEach(([x, y, k]) => { g.fillStyle = ink(P2.shade(C.cream, k)); D.rect(g, x, y, 1.75, 1.2, 0.05); });
    g.fillStyle = ink(C.lime); D.rect(g, -0.7, 1.18, 1.75, 0.3, 0.05);
    g.fillStyle = ink(C.metalDk, 'print'); D.rect(g, -0.5, 0.86, 1.3, 0.09); D.rect(g, -0.5, 0.62, 1.0, 0.09);
  }, { w: 2.4, h: 1.7, name: 'docs' }),
  folder: () => P2.drawnPiece((g, ink) => {
    g.fillStyle = ink(C.kraftDk); D.rect(g, -1.05, 0, 2.1, 1.55, 0.08); D.rect(g, -1.05, 1.4, 0.9, 0.36, 0.1);
    g.fillStyle = ink(C.cream); D.rect(g, -0.85, 0.2, 1.7, 1.25);
    g.fillStyle = ink(C.kraft); D.rect(g, -1.05, 0, 2.1, 1.15, 0.08);
    g.fillStyle = ink(C.cream); D.rect(g, -0.5, 0.4, 1.0, 0.36, 0.05);
  }, { w: 2.4, h: 1.9, name: 'folder' }),
  plant: () => P2.drawnPiece((g, ink) => {
    for (const [x, y, rx, ry, rot, c] of [[-0.62, 1.7, 0.3, 0.72, 0.5, C.leaf], [0.62, 1.75, 0.3, 0.76, -0.5, C.leaf], [0, 2.1, 0.32, 0.86, 0, C.leafB], [-0.36, 1.45, 0.24, 0.56, 0.9, C.limeDk], [0.4, 1.4, 0.24, 0.56, -0.95, C.limeDk]]) { g.fillStyle = ink(c); D.ell(g, x, y, rx, ry, rot); }
    g.fillStyle = ink(C.kraft); D.poly(g, [[-0.52, 0], [0.52, 0], [0.7, 1.0], [-0.7, 1.0]]);
    g.fillStyle = ink(C.kraftDk); D.rect(g, -0.78, 0.86, 1.56, 0.26, 0.06);
  }, { w: 2.5, h: 3.1, name: 'plant' }),
  cup: () => P2.drawnPiece((g, ink) => {
    [[-0.4, C.amber, 2.3], [0, C.pink, 2.6], [0.38, C.blue, 2.2]].forEach(([x, c, top]) => { g.fillStyle = ink(c); D.rect(g, x - 0.13, 0.8, 0.26, top - 0.8 - 0.26); g.fillStyle = ink(C.ink); D.poly(g, [[x - 0.13, top - 0.28], [x + 0.13, top - 0.28], [x, top]]); });
    g.fillStyle = ink(C.metalDk); D.rect(g, -0.66, 0, 1.32, 1.3, 0.1);
    g.fillStyle = ink(C.lime); D.rect(g, -0.66, 0.5, 1.32, 0.28);
  }, { w: 1.6, h: 2.7, name: 'pencil cup' }),
  sticky: () => P2.drawnPiece((g, ink) => {
    [[-0.85, 0, C.amber], [-0.6, 0.16, C.pink], [-0.36, 0.32, C.lime]].forEach(([x, y, c]) => { g.fillStyle = ink(c); D.rect(g, x, y, 1.15, 1.0, 0.04); });
    g.fillStyle = ink(C.ink, 'print'); D.rect(g, -0.18, 0.92, 0.7, 0.08); D.rect(g, -0.18, 0.7, 0.5, 0.08);
  }, { w: 2.0, h: 1.5, name: 'sticky notes' }),
  mug: () => P2.drawnPiece((g, ink) => {
    g.fillStyle = ink(P2.shade(C.cream, -0.12)); D.rect(g, 0.45, 0.4, 0.5, 0.7, 0.2);
    g.fillStyle = ink(C.cream); D.rect(g, -0.62, 0, 1.24, 1.42, 0.16);
    g.fillStyle = ink(C.pink); D.rect(g, -0.62, 0.52, 1.24, 0.32);
  }, { w: 2.1, h: 1.6, name: 'mug' }),
  rack: () => P2.drawnPiece((g, ink) => {
    g.fillStyle = ink(C.ink); D.rect(g, -1.25, 0, 2.5, 5.4, 0.14);
    g.fillStyle = ink(C.panel); D.rect(g, -1.05, 0.2, 2.1, 5.0, 0.06);
    for (let r = 0; r < 6; r++) { g.fillStyle = ink(C.panelLt); D.rect(g, -0.88, 0.45 + r * 0.78, 1.76, 0.5, 0.06);
      g.fillStyle = ink(r % 3 === 1 ? C.pink : C.lime, 'print'); D.ell(g, -0.62, 0.7 + r * 0.78, 0.09, 0.09); D.ell(g, -0.34, 0.7 + r * 0.78, 0.09, 0.09);
      g.fillStyle = ink(C.metalDk, 'print'); D.rect(g, 0.05, 0.64 + r * 0.78, 0.66, 0.1); }
  }, { w: 2.8, h: 5.6, name: 'rack' }),
  cloud: (v = 0) => P2.drawnPiece((g, ink) => {
    const hgt = 5.2 + (v % 3) * 0.9, dx = (v % 2 ? -0.2 : 0.2);
    g.fillStyle = ink(C.metal); D.rect(g, -0.16, 0, 0.32, hgt, 0.08);
    g.fillStyle = ink('#c9d3d6'); D.ell(g, dx, hgt + 0.2, 2.2, 0.85);
    g.fillStyle = ink(C.cream); D.ell(g, dx - 1.0, hgt + 0.6, 1.0, 0.8); D.ell(g, dx + 0.95, hgt + 0.55, 0.95, 0.72); D.ell(g, dx + 0.05, hgt + 1.05, 1.15, 0.95);
  }, { w: 5.2, h: 9.4, name: 'cloud' }),
};

// ---- 搭景 ------------------------------------------------------------------------------------------------------
const world = [], anim = [], keep = [];
const put = (piece, o) => H.popup(piece[0], piece[1], o);
function booth(x, z, { s = 1, tone = C.lime, name = '', dot = C.lime } = {}) {
  const w = 6.6, hgt = 6.0, a = 0.95, ww = 2.4, zb = z - 2.3 * s;
  const parts = [put([panelPts(w, hgt), panelPaint(tone)], { x, z: zb, yaw: 0, scale: s })];
  for (const sd of [-1, 1]) parts.push(put([panelPts(ww, hgt - 0.5), panelPaint(tone, false)], { x: x + sd * (w / 2 + ww / 2 * Math.cos(a)) * s, z: zb + ww / 2 * Math.sin(a) * s, yaw: -sd * a, scale: s }));
  if (name) parts.push(put(signPiece(name, dot), { x: x - 1.6 * s, z: z + 2.9 * s, yaw: 0, scale: s }));
  keep.push([x, z + 0.4 * s, 5.2 * s]);
  return parts;
}
// 后排六个环境：画画、敲电脑、打算盘、休眠、敲电脑、更新失败
for (const r of ROW) {
  const s = ROW_S, fail = r.act === 'fail', sleep = r.act === 'sleep';
  world.push(...booth(r.x, r.z, { s, tone: fail ? C.red : sleep ? C.metal : C.lime, name: r.name, dot: fail ? C.red : sleep ? C.metal : C.limeDk }));
  const gx = r.act === 'paint' ? r.x - 1.1 * s : r.act === 'abacus' ? r.x - 0.2 * s : r.x - 0.3 * s;
  const gh = put(ghostPiece(3.7, { eyes: sleep ? 'closed' : 'open' }), { x: gx, z: r.z - 0.6 * s, yaw: 0, scale: s });
  world.push(gh);
  if (r.act === 'paint') {
    world.push(put(easelPiece(), { x: r.x + 1.75 * s, z: r.z - 0.2 * s, yaw: -0.35, scale: s }));
    const br = put(brushPiece(), { x: r.x + 0.55 * s, z: r.z + 0.5 * s, yaw: 0, scale: s }); world.push(br);
    anim.push({ h: br, f: (t) => 0.42 * Math.sin(t * 2.3) + 0.1 * Math.sin(t * 5.1) }, { h: gh, f: (t) => 0.035 * Math.sin(t * 2.3 + 0.6) });
  } else if (r.act === 'type') {
    world.push(put(laptopPiece(), { x: r.x + 0.5 * s, z: r.z + 1.1 * s, yaw: 0, scale: s }));
    anim.push({ h: gh, f: (t) => 0.022 * Math.sin(t * 11 + r.x) * (Math.sin(t * 0.9 + r.x) > -0.3 ? 1 : 0) });
  } else if (r.act === 'abacus') {
    const ab = put(abacusPiece(), { x: r.x + 0.9 * s, z: r.z + 1.0 * s, yaw: -0.12, scale: s }); world.push(ab);
    anim.push({ h: ab, f: (t) => 0.05 * Math.sin(t * 3.4) }, { h: gh, f: (t) => 0.05 * Math.sin(t * 3.4 + 1.2) });
  } else if (sleep) {
    world.push(put(bubblePiece('zz'), { x: r.x + 1.7 * s, z: r.z - 0.9 * s, yaw: 0, scale: s * 0.8 }));
  } else if (fail) {
    world.push(put(bubblePiece('x'), { x: r.x + 1.7 * s, z: r.z - 0.9 * s, yaw: 0, scale: s * 0.8 }));
  }
}
// 任务板、Artifact 架
world.push(put(boardPiece(), { x: BOARD.x, z: BOARD.z, yaw: 0.3 })); keep.push([BOARD.x, BOARD.z, 3.6]);
world.push(put(shelfPiece(), { x: SHELF.x, z: SHELF.z, yaw: -0.25 })); keep.push([SHELF.x, SHELF.z, 4.2]);
// 主角：沙箱 A（当前运行时）与沙箱 B（热备）。这些零件不随全景一起翻起，由时间轴逐件提示
const heroSet = (p, label) => {
  const b = booth(p.x, p.z, { name: label, dot: C.limeDk });
  return { booth: b, ghost: put(ghostPiece(4.1), { x: p.x - 0.2, z: p.z - 0.3, yaw: 0 }), laptop: put(laptopPiece(), { x: p.x + 0.9, z: p.z + 1.6, yaw: 0 }),
    files: [0, 1, 2, 3, 4].map((i) => put(filePiece(i), { x: p.x - 3.7 + i * 0.42, z: p.z - 1.1 + i * 0.5, yaw: 0.45 })),
    flag: put(pennantPiece(), { x: p.x + 4.3, z: p.z + 2.6, yaw: 0 }) };
};
const SA = heroSet(A, 'runtime 1.14.2'), SB = heroSet(B, 'runtime 1.15.0');
SA.sleep = put(ghostPiece(4.1, { eyes: 'closed', tone: '#b7d671' }), { x: A.x - 0.2, z: A.z - 0.8, yaw: 0 });
const X_ = {
  dotsA: put(bubblePiece('dots'), { x: A.x + 2.5, z: A.z - 1.3, yaw: 0, scale: 0.9 }), q: put(bubblePiece('?'), { x: A.x + 2.5, z: A.z - 1.2, yaw: 0, scale: 0.9 }),
  zz: put(bubblePiece('zz'), { x: A.x + 2.5, z: A.z - 1.1, yaw: 0, scale: 0.9 }), gate: put(gatePiece(), { x: A.x, z: A.z + 4.3, yaw: 0 }),
  dotsB: put(bubblePiece('dots'), { x: B.x + 2.5, z: B.z - 1.3, yaw: 0, scale: 0.9 }), love: put(bubblePiece('love'), { x: B.x + 2.5, z: B.z - 1.2, yaw: 0, scale: 0.9 }),
  artifact: put(artifactPiece(), { x: SHELF.x + 1.3, z: SHELF.z + 1.2, yaw: -0.2 }),
};
// 四周的陈设：纸云在最后面，机柜夹在后排之间，文件和文具成组散开，近处放大后压在画面下沿
const rnd = P2.rng(4127), pick = (arr) => arr[Math.floor(rnd() * arr.length)];
const free = (x, z, m = 0) => route.dist(x, z) > 1.6 + m && keep.every(([a, b, r]) => Math.hypot(x - a, z - b) > r + m);
for (let i = 0; i < 11; i++) { const side = i >= 7, x = side ? [-27.5, 27.8, -29, 29.5][i - 7] : -24 + i * 8 + (rnd() - 0.5) * 2, z = side ? [-9, -10, 1.5, 0.5][i - 7] : -20.5 - (i % 2) * 2.5; world.push(put(KIND.cloud(i), { x, z, scale: 0.95 + (i % 4) * 0.12, sway: 0.5 })); keep.push([x, z, 2]); }
for (const [x, z, s] of [[-22.4, -17.5, 1], [-14.8, -18, 0.95], [-7.4, -17.6, 1], [0, -18.2, 1.05], [7.4, -17.5, 0.95], [14.8, -18, 1], [22.3, -17.4, 1], [-24.5, -6, 1.1], [24.6, -7, 1.1], [-26, 6, 1.25], [26.5, 5, 1.2]]) { world.push(put(KIND.rack(), { x, z, scale: s })); keep.push([x, z, 2.2]); }
const SMALL = ['docs', 'folder', 'plant', 'cup', 'sticky', 'mug'];
for (const [x, z, k, sc] of [[-21, 12.5, 'plant', 1.7], [-12.5, 13.5, 'rack', 1.25], [-3, 14, 'cup', 1.8], [6.5, 13.2, 'plant', 1.8], [15, 14, 'docs', 1.9], [22.5, 12.6, 'rack', 1.3], [11, 12.8, 'mug', 1.8], [-8, 12.6, 'folder', 1.8]]) { world.push(put(KIND[k](), { x, z, scale: sc, sway: k === 'plant' ? 0.5 : 0 })); keep.push([x, z, 2.4]); }
let groups = 0;
for (let tries = 0; tries < 2500 && groups < 46; tries++) {
  const x = -30 + rnd() * 60, z = -8.5 + rnd() * 19;
  if (!free(x, z, 0.9) || !H.inFrame(x, z, 0.2)) continue;
  const n = 2 + Math.floor(rnd() * 3), big = z > 8.5 ? 1.5 : 1, kinds = SMALL.slice().sort(() => rnd() - 0.5).slice(0, n);
  kinds.forEach((k, j) => { const px = x + (j - (n - 1) / 2) * 2.1 * big + (rnd() - 0.5) * 0.5, pz = z + (j % 2) * 0.9 - 0.4 + (rnd() - 0.5) * 0.4;
    world.push(put(KIND[k](), { x: px, z: pz, scale: (0.9 + rnd() * 0.25) * big, sway: k === 'plant' ? 0.5 : 0 })); });
  keep.push([x, z, 2.2 + n * 0.75 * big]); groups++;
}

// ---- 时间轴 ----------------------------------------------------------------------------------------------------
export const S = [0, 5, 11, 16, 21, 25, 32, 39], TOTAL = 39.6;
const up = (list, d = 0, gap = 0.12) => [].concat(list).forEach((h, i) => H.fold(h, true, d + i * gap));
const down = (list, d = 0, gap = 0.08) => [].concat(list).forEach((h, i) => H.fold(h, false, d + i * gap));
H.cue(0.25, () => world.forEach((h) => H.fold(h, true, 0.05 + h.order * 0.085 + h.jit)));
// 01 准备沙箱
H.cue(1.7, () => { up(SA.booth, 0, 0.16); up(SA.flag, 0.9); });
H.cue(2.7, () => up(X_.dotsA));
H.cue(3.5, () => up(SA.ghost));
H.cue(4.6, () => down(X_.dotsA));
// 02 执行任务
H.cue(5.2, () => up(SA.laptop));
[6.0, 7.1, 8.2, 9.3].forEach((t, i) => H.cue(t, () => up(SA.files[i])));
// 03 等待审批
H.cue(11.2, () => { up(X_.gate); up(X_.q, 0.4); });
H.cue(15.0, () => { down(X_.gate); down(X_.q, 0.2); });
// 04 暂停：幽灵和电脑折下，文件留着
H.cue(16.2, () => { down(SA.laptop); down(SA.ghost, 0.25); up(SA.sleep, 0.55); up(X_.zz, 1.1); });
// 05 唤醒
H.cue(21.1, () => { down(X_.zz); down(SA.sleep, 0.15); up(SA.ghost, 0.5); up(SA.laptop, 0.95); });
H.cue(23.4, () => up(SA.files[4]));
// 06 运行时更新：热备翻起，文件过去，指针一次切换，旧沙箱折下
H.cue(25.3, () => { up(SB.booth, 0, 0.16); up(X_.dotsB, 0.9); });
H.cue(27.4, () => { down(SA.files.slice().reverse(), 0, 0.1); up(SB.files, 0.5, 0.1); });
H.cue(29.0, () => { down(SA.flag); up(SB.flag, 0.05); down(SA.laptop); down(SA.ghost, 0.1); down(X_.dotsB, 0.1); up(SB.ghost, 0.45); up(SB.laptop, 0.95); });
H.cue(30.4, () => down(SA.booth.slice().reverse(), 0, 0.14));
// 07 任务完成
H.cue(32.3, () => { up(X_.love); down(SB.laptop, 0.2); });
H.cue(33.4, () => up(X_.artifact));
H.cue(37.9, () => H.setOpen(false));

const clamp01 = (v) => Math.max(0, Math.min(1, v));
const heroWobble = (t) => (t >= 11.2 && t < 15 ? 0.09 * Math.sin(t * 3.2) : t >= 32.3 ? 0.13 * Math.sin(t * 5.2) : 0.03 * Math.sin(t * 2.4) + 0.016 * Math.sin(t * 10.5));
anim.push({ h: SA.ghost, f: heroWobble }, { h: SB.ghost, f: heroWobble });
const story = [...Object.values(SA), ...Object.values(SB), ...Object.values(X_)].flat();
let now = 0, looping = false;
H.onStep((t) => {
  now = t;
  for (const a of anim) a.h.pivot.rotation.z = a.f(t) * clamp01(a.h.p);
  for (const h of story) h.group.visible = h.p > 0.012 || h.pending;
  if (t >= TOTAL && !looping) { looping = true; setTimeout(() => { const pc = window.__papercraft; pc.restart(); looping = false; if (playing) pc.resume(); }, 0); }
});
H.start();

// ---- 界面 ------------------------------------------------------------------------------------------------------
const STAGES = [
  { zh: '准备沙箱', en: 'Preparing', d: '为这个任务拉起一个独立的云端沙箱，Agent 在里面就位。', spr: 'preparing' },
  { zh: '执行任务', en: 'Working', d: 'Agent 在沙箱里干活：调用工具、读写文件，产物留在工作目录。', spr: 'working' },
  { zh: '等待审批', en: 'Waiting for approval', d: '遇到敏感操作先停下，等你点 Allow 再继续。', spr: 'question' },
  { zh: '暂停', en: 'Paused', d: '沙箱休眠，工作目录和会话原样保留。', spr: 'rest' },
  { zh: '唤醒', en: 'Resumed', d: '从停下的地方接着做，不用从头再来。', spr: 'ready' },
  { zh: '运行时更新', en: 'Runtime update', d: '热备沙箱就绪后，运行指针一次切到新运行时；切不过去就整体退回。', spr: 'preparing' },
  { zh: '任务完成', en: 'Task complete', d: '结果作为 Artifact 交付，可以打开和分享。', spr: 'love' },
];
const SPR = window.CMA_SPRITES || {}, $ = (id) => document.getElementById(id);
const reduced = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
let playing = !reduced, stageNow = -1, sprName = '', sprT0 = 0;
const chips = [...document.querySelectorAll('.chip')], mascot = $('mascot');
const stageAt = (t) => { for (let i = 6; i >= 0; i--) if (t >= S[i]) return i; return 0; };
function setSprite(name) { if (name === sprName || !SPR[name]) return; sprName = name; sprT0 = performance.now(); mascot.style.backgroundImage = `url(${SPR[name].src})`; mascot.style.backgroundSize = `${SPR[name].n * 64}px 64px`; }
function hud(ms) {
  const i = stageAt(now);
  if (i !== stageNow) {
    stageNow = i; const st = STAGES[i];
    $('step').textContent = `0${i + 1} / 07`; $('zh').textContent = st.zh; $('en').textContent = st.en; $('desc').textContent = st.d; $('actions').hidden = i !== 2;
    chips.forEach((c, k) => (k === i ? c.setAttribute('aria-current', 'step') : c.removeAttribute('aria-current')));
    if (innerWidth < 760) chips[i].scrollIntoView({ block: 'nearest', inline: 'center' });
  }
  setSprite(i === 5 && now >= 29 ? 'working' : STAGES[i].spr);
  const s = SPR[sprName];
  if (s) { let f = s.poster || 0; if (playing) { let x = (ms - sprT0) % s.d.reduce((a, b) => a + b, 0); f = 0; while (f < s.d.length - 1 && x >= s.d[f]) { x -= s.d[f]; f++; } } mascot.style.backgroundPosition = `${-f * 64}px 0`; }
  $('bar').style.width = `${Math.min(100, now / S[7] * 100).toFixed(2)}%`;
  if (!playing) window.__papercraft.step(0);      // 暂停时仍然重画，拖动视角才有反应
  requestAnimationFrame(hud);
}
function setPlaying(p) { playing = p; $('play').textContent = p ? '暂停' : '播放'; $('play').setAttribute('aria-pressed', String(p)); if (p) window.__papercraft.resume(); else window.__papercraft.step(0); }
function seek(t) { const pc = window.__papercraft; pc.restart(); pc.step(Math.max(0.05, t), 30); if (playing) pc.resume(); }
chips.forEach((c, k) => c.addEventListener('click', () => seek(S[k] + (k === 0 ? 0 : 1.6))));
$('play').addEventListener('click', () => setPlaying(!playing));
$('allow').addEventListener('click', () => { if (stageAt(now) === 2) seek(14.95); if (!playing) setPlaying(true); });
addEventListener('keydown', (e) => {
  if (e.target && e.target.tagName === 'BUTTON') return;
  if (e.key === ' ') { e.preventDefault(); setPlaying(!playing); }
  if (e.key === 'ArrowRight') seek(S[Math.min(6, stageAt(now) + 1)] + 1.6);
  if (e.key === 'ArrowLeft') seek(S[Math.max(0, stageAt(now) - 1)] + 1.6);
});
window.cmaSeek = (t) => { setPlaying(false); seek(t); window.__papercraft.step(0); };
if (reduced) { setPlaying(false); seek(9.8); } else setPlaying(true);
requestAnimationFrame(hud);
