// 从 src/art/palette.js 生成 src/art/ui-tokens.css。改了色板后运行：node tools/gen-ui-css.mjs
import { writeFileSync } from 'node:fs';
import { PALETTE, UI } from '../src/art/palette.js';

const kebab = (s) => s.replace(/[A-Z]/g, (c) => '-' + c.toLowerCase());
const lines = [];
for (const [k, v] of Object.entries(PALETTE)) {
  if (typeof v === 'string') lines.push(`  --c-${kebab(k)}: ${v};`);
  else for (const [k2, v2] of Object.entries(v)) lines.push(`  --c-${kebab(k)}-${kebab(k2)}: ${v2};`);
}
for (const [k, v] of Object.entries(UI)) lines.push(`  --ui-${kebab(k)}: ${v};`);

const css = `/* 自动生成，请勿手改。来源：src/art/palette.js（node tools/gen-ui-css.mjs） */
:root {
${lines.join('\n')}
}
`;
writeFileSync(new URL('../src/art/ui-tokens.css', import.meta.url), css);
console.log('wrote src/art/ui-tokens.css');
