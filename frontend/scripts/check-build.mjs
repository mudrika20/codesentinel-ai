import assert from 'node:assert/strict';
import { readFile, readdir } from 'node:fs/promises';
import { gzipSync } from 'node:zlib';

const html = await readFile(new URL('../dist/index.html', import.meta.url), 'utf8');
assert.ok(!html.includes('src="/assets/') && !html.includes('href="/assets/'), 'Assets must support a static project subpath.');
const assets = new URL('../dist/assets/', import.meta.url);
let javascript = 0;
let css = 0;
for (const file of await readdir(assets)) {
  const size = gzipSync(await readFile(new URL(file, assets))).length;
  if (file.endsWith('.js')) javascript += size;
  if (file.endsWith('.css')) css += size;
}
assert.ok(javascript > 0 && javascript <= 180 * 1024, 'Combined compressed JavaScript exceeded the 180 KiB project budget.');
assert.ok(css <= 16 * 1024, 'Compressed CSS exceeded the 16 KiB project budget.');
console.log(`Build checks passed: JavaScript ${(javascript / 1024).toFixed(1)} KiB gzip; CSS ${(css / 1024).toFixed(1)} KiB gzip; relative assets.`);
