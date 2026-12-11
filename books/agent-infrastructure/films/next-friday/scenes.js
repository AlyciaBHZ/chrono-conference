'use strict';

FILM.cinemaSubtitles = true;
FILM.hud = false;
FILM.defaultPolarity = 'daylight';
FILM.polarity.places = 'deep-space';
FILM.polarity.again = 'deep-space';

const stock = pal('daylight');
const night = pal('deep-space');
const rust = stock.amber;
const headline = 'Georgia, "DejaVu Serif", serif';

function ink(value, x, y, size, color = stock.ink, family = F.raj, weight = 600) {
  txt(value, x, y, {size, c: color, fam: family, w: weight});
}
function small(value, x, y, color = stock.dim) {
  txt(value, x, y, {size: 24, ls: 2, fam: F.mono, c: color, w: 500});
}
function shape(points, fill, stroke) {
  ctx.beginPath();
  points.forEach(([x, y], i) => i ? ctx.lineTo(x, y) : ctx.moveTo(x, y));
  ctx.closePath();
  ctx.fillStyle = fill;
  ctx.fill();
  if (stroke) { ctx.strokeStyle = stroke; ctx.lineWidth = 2; ctx.stroke(); }
}
function paperRect(x, y, w, h, color = stock.surface) {
  ctx.save();
  ctx.shadowColor = rgba(stock.ink, 0.16);
  ctx.shadowBlur = 28;
  ctx.shadowOffsetY = 12;
  ctx.fillStyle = color;
  ctx.fillRect(x, y, w, h);
  ctx.restore();
}
function sheet(label, message, x, y, angle, progress) {
  ctx.save();
  ctx.translate(x + (1 - progress) * 180, y + (1 - progress) * 105);
  ctx.rotate(angle + (1 - progress) * 0.08);
  paperRect(0, 0, 635, 174);
  small(label, 42, 49, rust);
  line(42, 67, 586, 67, stock.edge, 1, 2);
  ink(message, 42, 130, 43, stock.ink, headline, 400);
  ctx.restore();
}
function header(label, p = stock) {
  small('Ornn', 105, 91, p.ink);
  line(210, 81, 267, 81, p.dim, 0.65, 2);
  small(label, 299, 91, p.dim);
}
function desk() {
  fillBox(0, 0, W, H, stock.bg, 1);
  line(104, 128, 1816, 128, stock.edge, 1, 2);
}
function noteRows(x, y, reorder) {
  const data = [
    ['Shipped', 'Pilot launched on Monday.'],
    ['Interest', 'Two customers requested demos.'],
    ['Next step', 'Maya to book the demos.']
  ];
  const targets = [1, 2, 0];
  data.forEach(([label, value], i) => {
    const top = y + (i + (targets[i] - i) * reorder) * 100;
    fillBox(x, top - 28, 6, 42, i === 2 ? rust : stock.edge, 1);
    ink(label, x + 25, top + 6, 31, i === 2 ? rust : stock.dim, F.raj);
    ink(value, x + 206, top + 6, 34);
  });
}
SCENES.friday = S => {
  desk(); header('Friday afternoon');
  ink('4:56', 95, 455, 220, stock.ink, headline, 400);
  small('FRIDAY  /  PM', 112, 529, rust);
  ink('Where are my notes?', 106, 705, 64, stock.ink, headline, 400);
  const offsets = [0.1, 0.85, 1.6];
  const cards = [['MON  /  PROJECT', 'Pilot shipped.', 926, 260, -0.075],
    ['WED  /  CUSTOMERS', 'Two demo requests.', 1030, 425, 0.055],
    ['THU  /  FOLLOW-UP', 'Maya to book demos.', 901, 589, -0.035]];
  cards.forEach((c, i) => sheet(...c, ease(sinceStart(S, offsets[i], 1.2))));
};
SCENES.find = S => {
  desk(); header('Skill playground');
  ink('Try it on', 106, 398, 108, stock.ink, headline, 400);
  ink('three lines.', 106, 516, 108, rust, headline, 400);
  ink('Weekly briefing', 112, 680, 48);
  small('ORNN  /  SKILL PREVIEW', 113, 736);
  ctx.save();
  const slide = ease(sinceStart(S, 0, 0.9));
  ctx.translate((1 - slide) * 100, 0);
  paperRect(896, 221, 891, 573);
  fillBox(896, 221, 891, 90, stock.ink, 1);
  ink('Weekly briefing', 942, 280, 41, stock.surface);
  small('SAMPLE NOTES', 942, 390, rust);
  ['Pilot shipped', 'Two demo requests', 'Maya to follow up'].forEach((v, i) => {
    ink(v, 945, 463 + i * 64, 38);
    line(944, 482 + i * 64, 1716, 482 + i * 64, stock.edge, 1, 1);
  });
  const trial = at(S, 1, 0.7);
  fillBox(942, 662, 795, 76, mix(stock.surface, stock.ink, trial), 1);
  ink(trial > 0.5 ? 'Preview ready' : 'Try with sample notes', 978, 713, 36,
    trial > 0.5 ? stock.surface : stock.ink);
  ctx.restore();
};
SCENES.brief = S => {
  desk(); header('My Ornn skill');
  const reorder = ease(at(S, 1, 1.15));
  ink('The team', 104, 394, 101, stock.ink, headline, 400);
  ink('brief.', 104, 511, 124, rust, headline, 400);
  ink(reorder > 0.5 ? 'Next step first.' : 'A first draft.', 110, 692, 49);
  ctx.save();
  ctx.translate(883, 189); ctx.rotate(-0.016 * (1 - reorder));
  paperRect(0, 0, 890, 619);
  small('TEAM EDITION', 59, 73, rust);
  ink('Friday brief', 55, 182, 81, stock.ink, headline, 400);
  line(60, 223, 821, 223, stock.ink, 1, 3);
  noteRows(60, 324, reorder);
  line(60, 573, 821, 573, stock.edge, 1, 2);
  ctx.restore();
};
SCENES.access = S => {
  desk(); header('NyxID');
  ink('You choose', 105, 376, 99, stock.ink, headline, 400);
  ink('what opens.', 105, 497, 99, rust, headline, 400);
  ink('Access for this task', 112, 688, 45);
  // The selected sheet slides out of the illustrated project folder.
  const lift = ease(sinceStart(S, 1.2, 2.4));
  const x = 966, y = 416;
  shape([[x,y],[x,y-57],[x+238,y-57],[x+290,y],[x+744,y],[x+744,y+326],[x,y+326]], stock.dim);
  paperRect(x+57, y-14-116*lift, 628, 355);
  small('PROJECT NOTES', x+105, y+58-116*lift, rust);
  ink('Read access', x+102, y+140-116*lift, 58);
  shape([[x-19,y+113],[x+759,y+113],[x+710,y+346],[x+17,y+346]], stock.surface, stock.edge);
  ink('Project folder', x+71, y+254, 55);
};
function laptop(x,y,closed) {
  const h = 204 * (1 - 0.93 * closed);
  const w = 350;
  shape([[x,y],[x+w,y],[x+w-15,y-h],[x+15,y-h]], night.bg, night.dim);
  if (h > 90) {
    line(x+61,y-h+63,x+235,y-h+63,night.accent,1,5);
    line(x+61,y-h+92,x+286,y-h+92,night.dim,0.7,4);
    line(x+61,y-h+120,x+220,y-h+120,night.dim,0.7,4);
  }
  shape([[x-26,y+6],[x+w+26,y+6],[x+w+8,y+22],[x-8,y+22]], night.dim);
}
function cloudShape(x,y,active) {
  ctx.save(); ctx.translate(x,y);
  ctx.beginPath(); ctx.moveTo(0,0);
  ctx.bezierCurveTo(-105,0,-105,-115,-20,-118);
  ctx.bezierCurveTo(8,-232,169,-222,191,-111);
  ctx.bezierCurveTo(283,-119,301,-2,214,0);
  ctx.closePath();
  ctx.fillStyle = mix(night.bg,night.surface,active); ctx.fill();
  ctx.strokeStyle = mix(night.dim,night.accent,active); ctx.lineWidth = 5; ctx.stroke();
  line(45,-56,156,-56,night.accent,active,5);
  ctx.restore();
}
SCENES.places = S => {
  fillBox(0,0,W,H,night.bg,1); header('Two places to work',night);
  const away = ease(at(S,1,1.4));
  line(958,195,958,798,night.dim,0.45,2);
  laptop(322,509,away); cloudShape(1329,499,away);
  ink('heca',309,663,86,night.ink,headline,400);
  ink('At your desk',311,736,40,night.dim);
  ink('CMA',1255,663,86,night.ink,headline,400);
  ink('In the cloud',1257,736,40,night.dim);
};
function closingPlate(progress) {
  fillBox(0,0,W,H,night.bg,1);
  plate('ornn-forge.jpg',{x:784,y:0,w:1136,h:1080},{p:progress,zoomFrom:1,zoomTo:1.065,vignette:0});
  const shade = ctx.createLinearGradient(772,0,1165,0);
  shade.addColorStop(0,night.bg); shade.addColorStop(1,rgba(night.bg,0));
  fillBox(772,0,395,H,shade,1);
}
SCENES.again = S => {
  closingPlate(S.p);
  small('Ornn',111,112,night.accent);
  ink('Next Friday,',105,405,105,night.ink,headline,400);
  ink('one sentence.',105,530,105,night.ink,headline,400);
  line(111,598,769,598,night.dim,0.7,2);
  ink('“Draft our team brief.”',112,686,48,night.ink);
  small('ornn.nyxid.ai',113,783,night.accent);
};
FILM.poster = () => {
  closingPlate(0.5);
  small('ChronoAI   /   Ornn',112,132,night.accent);
  ink('Next Friday,',104,455,110,night.ink,headline,400);
  ink('with Ornn.',104,591,110,night.ink,headline,400);
  ink('下周五，再用一次',108,734,57,night.ink,F.zh,600);
  line(112,822,719,822,night.dim,0.8,2);
  small('ornn.nyxid.ai',112,894,night.accent);
};
