#!/usr/bin/env node
/* Render every display/inline formula with local KaTeX; report parse errors. */
const fs = require('fs');
const path = require('path');
const katex = require(path.join(__dirname, '..', 'site', 'vendor', 'katex', 'katex.min.js'));

function walk(dir, out) {
  for (const name of fs.readdirSync(dir)) {
    const p = path.join(dir, name);
    const st = fs.statSync(p);
    if (st.isDirectory()) walk(p, out);
    else if (/^body.*\.html$/.test(name)) out.push(p);
  }
  return out;
}

function extract(html) {
  const out = [];
  let i = 0;
  while (i < html.length) {
    if (html[i] === '$') {
      if (html[i + 1] === '$') {
        const j = html.indexOf('$$', i + 2);
        if (j < 0) { out.push(['D', html.slice(i + 2), 'unclosed-display']); break; }
        out.push(['D', html.slice(i + 2, j)]);
        i = j + 2;
      } else {
        const j = html.indexOf('$', i + 1);
        if (j < 0) break;
        const tex = html.slice(i + 1, j);
        if (!tex.includes('\n') && !tex.includes('</') && !tex.includes('<p') && tex.trim()) {
          out.push(['I', tex]);
          i = j + 1;
        } else {
          i++;
        }
      }
    } else i++;
  }
  return out;
}

const files = walk(path.join(__dirname, 'out'), []);
let total = 0, bad = 0;
const samples = [];
for (const f of files) {
  const html = fs.readFileSync(f, 'utf8');
  const seen = new Set();
  for (const [kind, tex, forced] of extract(html)) {
    const key = kind + tex;
    if (seen.has(key)) continue;
    seen.add(key);
    total++;
    if (forced) { bad++; if (samples.length < 40) samples.push([f, tex.slice(0, 160), forced]); continue; }
    try {
      const decoded = tex.replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&amp;/g, '&');
      katex.renderToString(decoded, { throwOnError: true, displayMode: kind === 'D', strict: false });
    } catch (e) {
      bad++;
      if (samples.length < 40) samples.push([f, tex.slice(0, 160), e.message.slice(0, 140)]);
    }
  }
}
console.log('files', files.length, 'formulas', total, 'errors', bad);
for (const s of samples) console.log('ERR', path.relative(path.join(__dirname, 'out'), s[0]), '|', JSON.stringify(s[1]), '|', s[2]);
process.exit(bad ? 1 : 0);
