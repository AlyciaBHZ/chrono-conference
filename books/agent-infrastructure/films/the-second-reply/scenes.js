'use strict';

FILM.hud = false;
FILM.cinemaSubtitles = true;
FILM.defaultPolarity = 'daylight';
const paper = pal('daylight');

function words(text, x, y, size, color = paper.ink, weight = 600) {
  txt(text, x, y, { size, c: color, fam: F.raj, w: weight });
}
function panel(x, y, w, h, fill = paper.surface) {
  ctx.beginPath();
  ctx.roundRect(x, y, w, h, 18);
  ctx.fillStyle = fill;
  ctx.fill();
  ctx.strokeStyle = paper.edge;
  ctx.lineWidth = 2;
  ctx.stroke();
}
function heading(section, title) {
  fillBox(0, 0, W, H, paper.bg, 1);
  words('Ornn', 92, 105, 74, paper.ink, 700);
  line(273, 52, 273, 105, paper.dim, 0.55, 2);
  words(section, 309, 96, 43, paper.dim);
  words('Illustrated example', 1473, 95, 35, paper.dim);
  line(92, 147, 1828, 147, paper.dim, 0.35, 2);
  words(title, 95, 312, 87, paper.ink, 700);
}
function replyCard(x, y) {
  panel(x, y, 621, 321, paper.ink);
  words('Ornn skill', x + 44, y + 76, 39, paper.edge);
  words('Damaged Order', x + 41, y + 177, 72, paper.surface);
  words('Replies', x + 41, y + 254, 72, paper.surface);
}

SCENES.create = S => {
  heading('Skill creation', 'Teach your agent how you reply');
  panel(101, 429, 785, 321);
  words('Your shop policy', 146, 506, 38, paper.amber);
  words('“If an order arrives damaged,', 144, 605, 52);
  words('offer a refund or replacement.”', 144, 685, 52);
  arrow(923, 590, 1085, 590, paper.dim, 0.8, 4);
  replyCard(1135 + 34 * (1 - ease(sinceStart(S, 0.3, 1))), 429);
};
SCENES.method = S => {
  heading('Create a skill', 'Describe the routine in your own words');
  panel(108, 418, 1150, 348);
  words('Your instructions', 158, 499, 39, paper.amber);
  words('1. Offer a refund or replacement.', 156, 593, 58);
  words('2. Ask for the order number only if missing.', 156, 688, 52);
  panel(1330, 542, 380, 82, paper.ink);
  words('Generate skill', 1384, 597, 44, paper.surface);
  const pulse = at(S, 1, 1.3);
  ring(1637, 581, 14 + 38 * pulse, paper.amber, pulse > 0 ? 1 - pulse : 0, 4);
};
SCENES.trial = S => {
  heading('Playground', 'Try it with a customer message');
  panel(98, 422, 734, 351);
  words('Customer message', 140, 506, 38, paper.amber);
  words('“My mug arrived broken.', 140, 607, 59);
  words('Order 4821.”', 140, 690, 59);
  arrow(865, 598, 997, 598, paper.dim, 1, 4);
  panel(1034, 422, 785, 351);
  words('Suggested reply', 1077, 506, 38, paper.amber);
  words(typed('“I’m sorry about order 4821.', sinceStart(S, 0.9, 1)), 1076, 597, 52);
  words(typed('Would you prefer a refund', sinceStart(S, 1.7, 1)), 1076, 669, 52);
  words(typed('or a replacement?”', sinceStart(S, 2.3, 1)), 1076, 735, 52);
};
SCENES.reuse = () => {
  heading('Saved skill', 'Use it again on the next order');
  replyCard(108, 430);
  panel(818, 430, 982, 321);
  words('Your next request', 866, 505, 38, paper.amber);
  words('“Use Damaged Order Replies', 863, 610, 64);
  words('to draft a response.”', 863, 690, 64);
};
FILM.poster = () => {
  fillBox(0, 0, W, H, paper.bg, 1);
  words('Ornn', 92, 158, 99, paper.ink, 700);
  line(96, 225, 1824, 225, paper.edge, 1, 3);
  words('The Second Reply', 89, 472, 146, paper.ink, 700);
  words('Teach your agent how to handle a damaged order.', 99, 600, 63, paper.dim);
  line(98, 710, 1819, 710, paper.edge, 1, 3);
  words('Create a skill', 101, 835, 53, paper.amber);
  arrow(407, 817, 523, 817, paper.dim, 0.85, 3);
  words('Try a message', 585, 835, 53);
  arrow(945, 817, 1062, 817, paper.dim, 0.85, 3);
  words('Reuse your instructions', 1134, 835, 53);
};
