// node shoot.mjs layout <tl.json> <out.json> <T,T,...> | range <tl.json> <dir> <a> <b> | stills <tl.json> <dir> <T,T,...>
import { createRequire } from 'module'; import fs from 'fs'; import path from 'path'; import { fileURLToPath } from 'url';
const here = path.dirname(fileURLToPath(import.meta.url));
let pw; for (const p of [here + '/node_modules/', '/opt/npm-tools/node_modules/']) { try { pw = createRequire(p)('playwright'); break } catch (e) {} }
const [mode, tlp, out, ...rest] = process.argv.slice(2);
const TL = JSON.parse(fs.readFileSync(tlp));
const b = await pw.chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--allow-file-access-from-files'] });
const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
p.on('pageerror', e => console.log('PAGEERR', e.message)); p.on('console', m => { if (m.type() === 'error') console.log('ERR', m.text()) });
await p.goto('file://' + path.join(here, 'scene.html')); await p.evaluate(() => window.ready); await p.evaluate(tl => window.setTL(tl), TL);
const shot = async (T, f) => { await p.evaluate(T => window.renderAt(T), T); await p.screenshot({ path: f, type: 'jpeg', quality: 93 }) };
if (mode === 'layout') { const ts = rest[0].split(',').map(Number); const r = await p.evaluate(ts => window.layout(ts), ts); fs.writeFileSync(out, JSON.stringify(r)) }
else if (mode === 'stills') { fs.mkdirSync(out, { recursive: true }); for (const s of rest[0].split(',')) await shot(+s, `${out}/s_${(+s).toFixed(2).padStart(6, '0')}.jpg`) }
else { fs.mkdirSync(out, { recursive: true }); const a = +rest[0], e = +rest[1];
  for (let i = a; i < e; i++) { const f = `${out}/${String(i).padStart(5, '0')}.jpg`; if (!fs.existsSync(f)) await shot(i / 30, f); if (i % 150 === 0) console.log(i) } }
await b.close();
