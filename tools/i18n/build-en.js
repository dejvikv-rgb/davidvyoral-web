/* Vygeneruje preview-en.html z preview.html podle slovníku tools/i18n/en.js.
   Spuštění (z kořene projektu, po KAŽDÉ změně preview.html): node tools/i18n/build-en.js
   Skončí chybou, když překlad nemá v češtině protějšek nebo když na stránce zbyl český text. */
const fs = require('fs'), path = require('path');
const root = path.join(__dirname, '../..');
const pairs = require('./en.js');
const src = fs.readFileSync(path.join(root, 'preview.html'), 'utf8');

const EN_PDF = 'Sponsorship-Proposal-David-Vyoral-Simon-Tuma-EN.pdf';                    // až bude v kořeni projektu, použije se automaticky
const hasPdf = fs.existsSync(path.join(root, EN_PDF));
const jpgSize = f => {                                          // rozměry JPEG z hlavičky SOF
    const b = fs.readFileSync(path.join(root, f)); let i = 2;
    while (i < b.length) { const m = b[i + 1]; if (m >= 0xC0 && m <= 0xC3) return [b.readUInt16BE(i + 7), b.readUInt16BE(i + 5)]; i += 2 + b.readUInt16BE(i + 2); }
    throw new Error('Neznámé rozměry: ' + f);
};
// náhled pro sdílení: og-image-en.jpg, dokud neexistuje, fotka bez textu (og-image.jpg je česky)
const OG = fs.existsSync(path.join(root, 'og-image-en.jpg')) ? 'og-image-en.jpg' : 'images/akce-smec.jpg';
const [OG_W, OG_H] = jpgSize(OG);
const vars = { OG, OG_W, OG_H, PDF: hasPdf ? './' + EN_PDF : './Sponzorsky-navrh-David-Vyoral-Simon-Tuma-CZ.pdf', PDF_NOTE: hasPdf ? '' : ', in Czech' };

const map = new Map(pairs), used = new Set();
if (map.size !== pairs.length) { console.error('Duplicitní klíče:', pairs.map(p => p[0]).filter((k, i, a) => a.indexOf(k) !== i)); process.exit(1); }
const re = new RegExp([...map.keys()].sort((a, b) => b.length - a.length).map(k => k.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')).join('|'), 'g');
let out = src.replace(re, m => { used.add(m); return map.get(m).replace(/\{\{(\w+)\}\}/g, (_, v) => vars[v]); });
out = out.replace('<html lang="en">', '<html lang="en">\n<!-- GENEROVÁNO z preview.html (node tools/i18n/build-en.js) – neupravovat ručně -->');

const unused = [...map.keys()].filter(k => !used.has(k));
const blank = m => m.replace(/[^\n]/g, ' ');
const left = out.replace(/<!--[\s\S]*?-->/g, blank).replace(/\/\*[\s\S]*?\*\//g, blank).split('\n')
    .map((l, i) => [i + 1, l.replace(/(^|[^:'"])\/\/.*$/, '$1')])
    .filter(([, l]) => !/const PF_(MON|CTY) =/.test(l))          // české názvy měsíců a zemí, v EN se nepoužijí
    .map(([n, l]) => [n, l.replace(/Šimon|Tůma|ŠIMON|TŮMA|Niké|Čeština/g, '')])
    .filter(([, l]) => /[áčďéěíňóřšťúůýž]/i.test(l));
if (unused.length) console.error('Překlady bez protějšku v preview.html:\n  ' + unused.join('\n  '));
if (left.length) console.error('Nepřeložený text:\n  ' + left.map(([n, l]) => n + ': ' + l.trim().slice(0, 200)).join('\n  '));
if (unused.length || left.length) process.exit(1);
fs.writeFileSync(path.join(root, 'preview-en.html'), out);
console.log('preview-en.html OK –', used.size, 'překladů, PDF:', vars.PDF);
