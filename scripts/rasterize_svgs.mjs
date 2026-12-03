/**
 * Batch-rasterizes all SVG files in scripts/visuals_src/svg/*.svg into crisp 2x retina WebP files
 * in scripts/visuals_src/compiled_webp/*.webp using headless Chrome/Edge + HTML5 Canvas.
 * Zero npm dependencies required!
 */
import fs from 'fs';
import http from 'http';
import path from 'path';
import { spawn } from 'child_process';
import { fileURLToPath } from 'url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const SVG_DIR = path.join(__dirname, 'visuals_src', 'svg');
const OUT_DIR = path.join(__dirname, 'visuals_src', 'compiled_webp');
fs.mkdirSync(OUT_DIR, { recursive: true });

const svgFiles = fs.existsSync(SVG_DIR)
  ? fs.readdirSync(SVG_DIR).filter((f) => f.endsWith('.svg')).sort()
  : [];

if (svgFiles.length === 0) {
  console.log('No SVG files found in', SVG_DIR);
  process.exit(0);
}

const chromeCandidates = [
  'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
  'C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe',
  'C:\\Program Files\\Microsoft\\Edge\\Application\\msedge.exe',
];
const browserExe = chromeCandidates.find((p) => fs.existsSync(p));
if (!browserExe) {
  console.error('No Chrome or Edge executable found for SVG rasterization.');
  process.exit(1);
}

const manifest = svgFiles.map((file) => {
  const id = file.replace(/\.svg$/i, '');
  const svg = fs.readFileSync(path.join(SVG_DIR, file), 'utf8');
  const vb = svg.match(/viewBox="0 0 (\d+(?:\.\d+)?) (\d+(?:\.\d+)?)"/);
  const width = vb ? Math.round(Number(vb[1])) : 960;
  const height = vb ? Math.round(Number(vb[2])) : 560;
  return { id, svg, width, height };
});

let savedCount = 0;
let doneResolve;
const donePromise = new Promise((res) => {
  doneResolve = res;
});

const server = http.createServer((req, res) => {
  if (req.method === 'GET' && req.url === '/') {
    const html = `<!doctype html><html><head><meta charset="utf-8"><style>body{margin:0;background:#FAF8F3;font-family:"Segoe UI",system-ui,sans-serif;}</style></head><body><script>
const ITEMS = ${JSON.stringify(manifest)};
async function run() {
  for (const item of ITEMS) {
    const blob = new Blob([item.svg], { type: 'image/svg+xml;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const img = new Image();
    await new Promise((resolve, reject) => {
      img.onload = resolve;
      img.onerror = reject;
      img.src = url;
    });
    const scale = 1.25; // crisp 1200x700 retina output while keeping WebP compact
    const cw = Math.round(item.width * scale);
    const ch = Math.round(item.height * scale);
    const canvas = document.createElement('canvas');
    canvas.width = cw;
    canvas.height = ch;
    const ctx = canvas.getContext('2d');
    ctx.fillStyle = '#FAF8F3';
    ctx.fillRect(0, 0, cw, ch);
    ctx.drawImage(img, 0, 0, cw, ch);
    URL.revokeObjectURL(url);
    const dataUrl = canvas.toDataURL('image/webp', 0.90);
    await fetch('/save', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ id: item.id, width: cw, height: ch, dataUrl })
    });
  }
  await fetch('/done', { method: 'POST' });
}
run().catch(async (err) => {
  await fetch('/error', { method: 'POST', body: String(err) });
});
</script></body></html>`;
    res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8' });
    res.end(html);
    return;
  }

  if (req.method === 'POST' && req.url === '/save') {
    const chunks = [];
    req.on('data', (c) => chunks.push(c));
    req.on('end', () => {
      const { id, dataUrl } = JSON.parse(Buffer.concat(chunks).toString('utf8'));
      const b64 = dataUrl.replace(/^data:image\/webp;base64,/, '');
      fs.writeFileSync(path.join(OUT_DIR, `${id}.webp`), Buffer.from(b64, 'base64'));
      savedCount += 1;
      res.writeHead(200);
      res.end('ok');
    });
    return;
  }

  if (req.method === 'POST' && req.url === '/done') {
    res.writeHead(200);
    res.end('done');
    doneResolve(true);
    return;
  }

  if (req.method === 'POST' && req.url === '/error') {
    const chunks = [];
    req.on('data', (c) => chunks.push(c));
    req.on('end', () => {
      console.error('Browser raster error:', Buffer.concat(chunks).toString('utf8'));
      res.writeHead(200);
      res.end('err');
      doneResolve(false);
    });
    return;
  }

  res.writeHead(404);
  res.end();
});

server.listen(0, '127.0.0.1', () => {
  const { port } = server.address();
  const child = spawn(
    browserExe,
    [
      '--headless=new',
      '--disable-gpu',
      '--no-sandbox',
      '--disable-extensions',
      `http://127.0.0.1:${port}/`,
    ],
    { stdio: 'ignore' },
  );

  const timeout = setTimeout(() => {
    console.error('Rasterization timed out after 90s');
    child.kill();
    server.close();
    process.exit(1);
  }, 90_000);

  donePromise.then((ok) => {
    clearTimeout(timeout);
    child.kill();
    server.close();
    console.log(`Rasterized ${savedCount}/${manifest.length} SVGs to WebP -> ${OUT_DIR}`);
    process.exit(ok && savedCount === manifest.length ? 0 : 1);
  });
});
