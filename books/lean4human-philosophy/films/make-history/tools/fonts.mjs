// Convert font subsets to three.js typeface JSON (same conversion as TTFLoader) -> fonts.js
import fs from 'fs';
import opentype from 'opentype.js';
const ASCII = Array.from({ length: 95 }, (_, i) => String.fromCharCode(32 + i)).join('');
const MATH = '∑∫∮√∞πλθφψΩΔ∂∇≤≥≠≈±×÷∀∃¬∧∨→↔⊢⊨ℕℤℚℝℂ∈∉⊂⊆∪∩⟨⟩²³ⁿ₀₁₂αβγδεζημνξρστχω·…—’';
const SPECS = {
  serif: ['/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf', ASCII + MATH],
  serifB: ['/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', ASCII + MATH],
  mono: ['/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Medium.ttf', ASCII],
  monoM: ['/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf', ASCII + MATH],
  display: ['/usr/share/fonts/opentype/inter/InterDisplay-Light.otf', ASCII + '·→'],
  displayM: ['/usr/share/fonts/opentype/inter/InterDisplay-Medium.otf', ASCII + '·→'],
};
const round = Math.round;
function convert(font, chars) {
  const scale = 100000 / ((font.unitsPerEm || 2048) * 72);
  const glyphs = {};
  for (const ch of new Set([...chars])) {
    const g = font.charToGlyph(ch);
    if (!g || g.index === 0) continue;
    const tok = { ha: round(g.advanceWidth * scale), x_min: round((g.xMin || 0) * scale), x_max: round((g.xMax || 0) * scale), o: '' };
    for (const c of g.path.commands) {
      const ty = c.type.toLowerCase() === 'c' ? 'b' : c.type.toLowerCase();
      tok.o += ty + ' ';
      if (c.x !== undefined) tok.o += round(c.x * scale) + ' ' + round(c.y * scale) + ' ';
      if (c.x1 !== undefined) tok.o += round(c.x1 * scale) + ' ' + round(c.y1 * scale) + ' ';
      if (c.x2 !== undefined) tok.o += round(c.x2 * scale) + ' ' + round(c.y2 * scale) + ' ';
    }
    glyphs[ch] = tok;
  }
  return { glyphs, familyName: font.names.fullName?.en || 'f', ascender: round(font.ascender * scale), descender: round(font.descender * scale),
    underlinePosition: font.tables.post.underlinePosition, underlineThickness: font.tables.post.underlineThickness,
    boundingBox: { xMin: font.tables.head.xMin, xMax: font.tables.head.xMax, yMin: font.tables.head.yMin, yMax: font.tables.head.yMax }, resolution: 1000 };
}
const out = {};
for (const [k, [file, chars]] of Object.entries(SPECS)) {
  const buf = fs.readFileSync(file);
  const font = opentype.parse(buf.buffer.slice(buf.byteOffset, buf.byteOffset + buf.byteLength));
  out[k] = convert(font, chars);
  const miss = [...new Set([...chars])].filter(c => !out[k].glyphs[c] && c !== ' ');
  console.log(k, Object.keys(out[k].glyphs).length, 'glyphs; missing:', miss.join(''));
}
fs.writeFileSync(process.argv[2] || 'fonts.js', 'window.FONTS=' + JSON.stringify(out) + ';');
console.log('fonts.js', fs.statSync(process.argv[2] || 'fonts.js').size);
