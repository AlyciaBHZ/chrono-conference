// Wrap the committed data for film.html: timeline.json -> tl.js, data/nodes.json -> nodes.js.
import fs from 'fs';
const tl = JSON.parse(fs.readFileSync('timeline.json', 'utf8'));
fs.writeFileSync('tl.js', 'window.TL=' + JSON.stringify(tl) + ';');
const d = JSON.parse(fs.readFileSync('data/nodes.json', 'utf8'));
fs.writeFileSync('nodes.js', 'window.NODES=' + JSON.stringify(d.nodes) + ';window.SUBJ=' + JSON.stringify(d.subjects) + ';');
console.log('tl.js', tl.duration + ' s;', 'nodes.js', d.nodes.length, 'nodes sampled', d.sampled);
