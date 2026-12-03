// 检查 src/ 下除色板文件外是否出现硬编码颜色（hex / rgb() / hsl()）。
// 用法：node tools/check-colors.mjs   发现违规时退出码为 1。
import { readdirSync, readFileSync, statSync } from 'node:fs';
import { join, relative } from 'node:path';

const root = new URL('..', import.meta.url).pathname;
const ALLOWED = new Set(['src/art/palette.js', 'src/art/ui-tokens.css']);
const EXT = /\.(js|mjs|ts|css|html)$/;
const COLOR = /#[0-9a-fA-F]{3,8}\b|\b(?:rgba?|hsla?)\s*\(|0x[0-9a-fA-F]{6}\b/g;

const bad = [];
const walk = (dir) => {
  for (const name of readdirSync(dir)) {
    const p = join(dir, name);
    if (statSync(p).isDirectory()) { if (name !== 'node_modules') walk(p); continue; }
    const rel = relative(root, p);
    if (!EXT.test(name) || ALLOWED.has(rel)) continue;
    readFileSync(p, 'utf8').split('\n').forEach((line, i) => {
      const m = line.match(COLOR);
      if (m) bad.push(`${rel}:${i + 1}  ${m.join(', ')}`);
    });
  }
};
walk(join(root, 'src'));
if (bad.length) { console.error('发现硬编码颜色，请改为从 src/art/palette.js 取色：\n' + bad.join('\n')); process.exit(1); }
console.log('check-colors: OK');
