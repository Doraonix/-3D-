// 《纸船漂流》唯一的颜色来源 —— 方案 A「石板蓝灰 + 钠灯黄」
// 规则：游戏代码、Three.js 材质、HTML UI 只能从这里取色，不要在别处写 hex。
// 规范说明见仓库根目录 ART_GUIDE.md。改色先改这里，再运行 `node tools/gen-ui-css.mjs`。

/** 色板。hex 均为 sRGB，作为 Three.js 材质的 albedo（受光照影响，屏幕上的实际颜色会更暗或更亮）。 */
export const PALETTE = Object.freeze({
  // —— 60% 主底色：雨后积水 + 雾 ——
  water: Object.freeze({
    deep: '#2E4250',    // 水沟中线，最深
    mid: '#3F5868',
    shallow: '#5E7A88', // 贴近路缘的浅水
  }),
  fog: '#8A9AA3',       // 远处雾气 / 背景

  // —— 30% 材质中间色：路缘、石子、落叶 ——
  concrete: '#7D878C',  // 被雨泡透的粗水泥路缘
  wetline: '#56616A',   // 路缘贴水处的水渍线
  pebble: '#A39D91',    // 积水里的碎石子
  leaf: '#AE9563',      // 泡软卷边的梧桐枯叶（障碍物，刻意不用黄色）

  // —— 10% 点睛色：只给焦点和可交互物 ——
  accent: '#E9B44C',    // 钠灯黄
  accentDark: '#B8862E',// 点睛色的厚度边 / 按下态

  // —— 功能色 ——
  paper: '#F3F0E7',     // 纸船 & 纸质 UI 卡片（不是纯白）
  ink: '#1E2A32',       // 文字、阴影色（不是纯黑）
});

/** 画面面积比例目标（游戏场景中大致占比，用于验收，不是硬切）。 */
export const RATIO = Object.freeze({
  base: 0.6,     // water.* + fog
  material: 0.3, // concrete / wetline / pebble / leaf
  accent: 0.1,   // accent / accentDark（纸船单独计，属主角）
});

/** 渲染器与光照：一盏方向光 + 环境光，无色调映射、无后处理。 */
export const RENDER = Object.freeze({
  toneMapping: 'NoToneMapping',    // THREE.NoToneMapping，保证 hex 与屏幕色接近
  outputColorSpace: 'srgb',        // THREE.SRGBColorSpace（r152+ 默认）
  material: 'MeshLambertMaterial', // 无高光 → 无塑料感；统一 flatShading: true
  flatShading: true,
  ambient: Object.freeze({ color: '#B4C3CE', intensity: 1.15 }),  // 偏冷环境光
  sun: Object.freeze({ color: '#E6EDF2', intensity: 2.4, position: Object.freeze([-4, 5, 2]) }), // 左上后方
  fog: Object.freeze({ color: PALETTE.fog, near: 7, far: 15 }),
});

/** 个别物体的特殊材质参数。 */
export const MATERIALS = Object.freeze({
  // 主角补光：避免纸船在冷环境光下发灰。只给纸船用。
  paperBoat: Object.freeze({ color: PALETTE.paper, emissive: PALETTE.paper, emissiveIntensity: 0.12 }),
  // 可交互 / 可收集物：点睛色 + 自发光，渲染后接近 accent 本色。
  interactive: Object.freeze({ color: PALETTE.accent, emissive: PALETTE.accent, emissiveIntensity: 0.5 }),
  // 路灯倒影等水面暖光条：MeshBasicMaterial 半透明。
  lampReflection: Object.freeze({ color: PALETTE.accent, opacity: 0.38 }),
  // 接触阴影：径向渐变贴图 × 该颜色。细节在第 3 步定。
  contactShadow: Object.freeze({ color: PALETTE.ink, opacity: 0.45 }),
});

/** HTML UI 设计令牌（由 tools/gen-ui-css.mjs 生成 src/art/ui-tokens.css）。 */
export const UI = Object.freeze({
  text: PALETTE.ink,
  textOnDark: PALETTE.paper,
  // 主按钮：钠灯黄卡纸，底边 3px 深色模拟卡纸厚度，不发光
  buttonBg: PALETTE.accent,
  buttonText: PALETTE.ink,
  buttonEdge: PALETTE.accentDark,
  // 次按钮：透明底 + 墨线描边
  ghostBorder: PALETTE.ink + '59', // 35% 不透明
  // HUD：半透明墨色小牌
  hudBg: PALETTE.ink + 'C8',       // 78% 不透明
  // 弹窗：纸卡片，底边一道水泥色硬阴影（不是发光外发散）
  cardBg: PALETTE.paper,
  cardEdge: PALETTE.concrete,
  cardFold: PALETTE.concrete + '66',
  radiusButton: '6px',
  radiusCard: '4px',
  edgeThickness: '3px',
});
