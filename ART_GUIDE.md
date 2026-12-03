# 《纸船漂流》美术规范

> 雨后的水沟里操控一只纸船，躲开落叶和石子一路漂下去。
> 平台：手机浏览器 + Three.js；低多边形、平面着色；一盏方向光 + 环境光。

**唯一颜色来源：`src/art/palette.js`。** 游戏代码、材质、HTML UI 一律从这里取色，不在别处写 hex。
HTML/CSS 用生成的 `src/art/ui-tokens.css`（CSS 变量）。`node tools/check-colors.mjs` 会检查 `src/` 下有没有硬编码颜色。

---

## 1. 色板（定稿：方案 A「石板蓝灰 + 钠灯黄」）

候选对比图：`art/step1-palette-options.png`（2026-12-03 选定 A）。

### 60% 主底色 — 雨后积水 + 雾

| 代码名 | hex | 用在哪 |
|---|---|---|
| `PALETTE.water.deep` | `#2E4250` | 水沟中线，最深处 |
| `PALETTE.water.mid` | `#3F5868` | 深浅过渡 |
| `PALETTE.water.shallow` | `#5E7A88` | 贴近路缘的浅水 |
| `PALETTE.fog` | `#8A9AA3` | 远处雾气、背景 |

### 30% 材质中间色 — 路缘、石子、落叶

| 代码名 | hex | 用在哪 |
|---|---|---|
| `PALETTE.concrete` | `#7D878C` | 水沟两侧路缘 |
| `PALETTE.wetline` | `#56616A` | 路缘贴水的一圈水渍线 |
| `PALETTE.pebble` | `#A39D91` | 石子（障碍物） |
| `PALETTE.leaf` | `#AE9563` | 落叶（障碍物） |

### 10% 点睛色 — 只给焦点和可交互物

| 代码名 | hex | 用在哪 |
|---|---|---|
| `PALETTE.accent` | `#E9B44C` | 可收集物、路灯倒影、主按钮 |
| `PALETTE.accentDark` | `#B8862E` | 按钮厚度边、按下态 |

### 功能色

| 代码名 | hex | 用在哪 |
|---|---|---|
| `PALETTE.paper` | `#F3F0E7` | 纸船、纸质 UI 卡片。微暖的纸白，**不是 `#FFFFFF`** |
| `PALETTE.ink` | `#1E2A32` | 文字、接触阴影色。偏蓝的墨色，**不是 `#000000`** |

### 用色规则

1. **明度层级固定**：纸船（最亮）> 点睛黄 > 障碍物 > 路缘 > 水。任何新物体加入前先确认它在这个层级里的位置，不能比纸船亮。
2. **黄色 = 好东西 / 能点**。只用于可收集物、可交互物、主按钮、路灯倒影。**障碍物绝不用黄色**——所以落叶是褪色的灰棕 `#AE9563`，而不是秋天的亮黄。
3. 比例是画面面积的目标（游戏中截一帧看大致占比），不是硬切；纸船作为主角单独计，不算进 10%。
4. 需要新颜色时，先在 `palette.js` 加一个有语义的名字，再用；不要在调用处临时调色。

---

## 2. 材质词

在低多边形 + 平面着色 + 无贴图的前提下，"材质"靠**颜色 + 面的大小和走向 + 剪影**表达，不靠贴图和高光。

| 物体 | 材质词 | 建模落实（初始建议，可在建模时调整） |
|---|---|---|
| 纸船 | **折痕分明的哑光作业纸** | 面少而大，每个面就是一次折纸；棱线锐利，不倒角；船身 + 帐篷形船帆，剪影一眼是"折纸船" |
| 路缘 | **被雨泡透的粗水泥路缘** | 方块拼接、每块略有歪斜和高低差；贴水处加一圈 `wetline` 色的窄条 |
| 落叶 | **泡软卷边的梧桐枯叶** | 7～9 边的扁平多边形，边缘向上微卷；双面渲染 |
| 石子 | **积水里的碎石子** | 二十面体（detail 0）压扁，半截没入水中 |
| UI | **厚卡纸** | 纯色块 + 底边一道深色"厚度"，像一张硬卡纸，见第 4 节 |

---

## 3. 渲染与光照

配置在 `RENDER` 和 `MATERIALS` 常量里。

- 材质统一 `MeshLambertMaterial({ flatShading: true })`。Lambert 没有高光，从根上避免塑料感；不用 `MeshStandardMaterial` / `MeshPhysicalMaterial`，不调金属度/粗糙度/清漆。
- `renderer.toneMapping = THREE.NoToneMapping`，`outputColorSpace = SRGBColorSpace`，让 hex 和屏幕颜色尽量接近。
- 光：环境光 `#B4C3CE` × 1.15（偏冷）+ 方向光 `#E6EDF2` × 2.4，位置 `(-4, 5, 2)`（左上后方）。
- 雾：`Fog(#8A9AA3, 7, 15)`，远处自然淡入雾色。
- **纸船补光**：`emissive = paper`，`emissiveIntensity = 0.12`。只给纸船，防止它在冷环境光下发灰。
- **可交互物**：点睛色 + `emissiveIntensity = 0.5`，渲染后接近 `#E9B44C` 本色。
- 无后处理：不用 Bloom、不用 SSAO、不用描边 Pass（手机性能 + 风格双重理由）。
- 接触阴影、水的深浅、冷暖分区：第 3 步细化。

> 注意：表里的 hex 是**材质本色（albedo）**，经过光照后屏幕上的颜色会不同。例如湿落叶本色 `#AE9563`，在测试场景里渲染出来约 `#897B54`。调色时以实际渲染为准。

---

## 4. UI 组件

令牌在 `UI` 常量 / `ui-tokens.css` 里。整体是"厚卡纸"：纯色块、小圆角、底边硬阴影表现厚度，**不发光、不渐变**。

| 组件 | 规范 |
|---|---|
| 主按钮 | 底 `accent`，字 `ink`，底边 3px `accentDark`（卡纸厚度），圆角 6px。按下态：去掉底边、整体下移 3px |
| 次按钮 | 透明底，1.5px `ink` 35% 描边，字 `ink`，圆角 4px |
| HUD 计数牌 | 底 `ink` 78% 不透明，字 `paper`，圆角 4px，放左上角，不挡水道中线 |
| 弹窗 | `paper` 纸卡片，字 `ink`，圆角 4px，底边 2px `concrete` 硬阴影；右上角可加一个折角（`concrete` 40%） |

一屏只放一个主按钮（黄色），其余都是次按钮，保持 10% 点睛比例。

---

## 4.5 图标图集

**规则**
- 同一类图标合成一张 **3:2、3×2 共 6 格**的图集一次生成；分界线固定在 x = 1/3、2/3，y = 1/2（推荐 1536 × 1024，每格 512 × 512）。
- 统一底色 `ink #1E2A32`（纯色、无渐变），每格四周留约 12% 边距，同一视角（俯 30° 的 3/4 视角、朝右），同一光源（左上方）。
- 不带文字、数字、水印；缩到 **54px** 还能认出轮廓。
- 图标风格与游戏一致：低多边形、平面着色、哑光，颜色从第 1 节色板取。
- 每个物体最暗的面也要明显亮于底色，否则抠底时会被吃掉（切图脚本实测确认过这个风险）。

**流程**
1. 提示词放在 `art/prompts/atlas-XX-<类别>.md`，自己用生图工具跑。
2. `python3 tools/slice_atlas.py <图集.png> --names a,b,c,d,e,f --out assets/icons/<类别>`
   - 切格 → 从格子边缘连通抠底（图标内部暗部不会被抠穿）→ 按内容重新居中留 12% 边 → 162 × 162（54px × 3 倍屏）→ 8-bit 调色板 PNG。
   - `--keep-bg` 保留深色底不抠透明；`--tol` 调抠底容差（默认 30）。
   - 同时输出 `_preview.png`：54px 下在墨色底 / 纸色底上的效果。
3. 看警告和预览图，不合格就重新生成整张，不要单格补画（会破坏一致性）。

**使用注意**
- 纸白色图标（如纸船）在 `paper` 纸卡片上对比度很低，应放在 `ink` 深色底上（HUD 牌、按钮内的深色圆底）。
- 一圈封闭的"洞"（如甜甜圈形状）不会被抠透明——脚本只抠和格子边缘连通的底色。要镂空的图标避免用环形，或者手动处理。

| 图集 | 提示词 | 输出目录 | 状态 |
|---|---|---|---|
| 01 水沟物件：纸船、落叶、石子、雨滴、瓶盖、小旗 | `art/prompts/atlas-01-items.md` | `assets/icons/items/` | 提示词已写，待生成 |

---

## 5. 禁用清单

**默认禁用**
- 荧光蓝紫渐变（任何"科技感"蓝紫渐变）
- 霓虹绿
- 发光描边 / 外发光的圆角弹窗（`box-shadow` 大范围彩色扩散、`glow` 类效果）

**本项目追加**
- 彩虹配色、多色渐变（色相超过两个的渐变一律不用）
- 写实材质：照片贴图、法线贴图、PBR 金属/粗糙度
- 塑料感：镜面高光、清漆、高饱和纯色（如 `#FF0000`、`#00A0FF`）
- 纯白 `#FFFFFF`、纯黑 `#000000`（用 `paper` / `ink` 代替）
- Bloom、泛光、镜头光晕等后处理
- 黄色用在障碍物上

---

## 6. 验收数据（测试场景实测）

测试场景：Three.js r187，上述光照配置，无头 Chromium（软件渲染）截图取像素，按 WCAG 亮度对比度公式计算。

| 对比项 | 实测 | 目标 | 结论 |
|---|---|---|---|
| 纸船亮面 vs 旁边水 | 6.2 : 1 | ≥ 4.5 | 通过 |
| 纸船暗面 vs 旁边水 | 3.5 : 1 | ≥ 3 | 通过 |
| 石子 vs 中线深水 | 3.2 : 1 | ≥ 3 | 通过 |
| 落叶 vs 中线深水 | 2.7 : 1 | ≥ 3 | **未达标，已接受**：靠剪影 + 接触阴影区分，不再提亮以免接近黄色 |

**未验证**：真机屏幕（尤其 OLED、户外强光）下的观感。有可运行版本后需要在手机上实际看一次。

---

## 7. 使用方式

```js
import * as THREE from 'three';
import { PALETTE, RENDER, MATERIALS } from './art/palette.js';

renderer.toneMapping = THREE.NoToneMapping;
renderer.outputColorSpace = THREE.SRGBColorSpace;
scene.add(new THREE.AmbientLight(RENDER.ambient.color, RENDER.ambient.intensity));
const sun = new THREE.DirectionalLight(RENDER.sun.color, RENDER.sun.intensity);
sun.position.set(...RENDER.sun.position);
scene.add(sun);
scene.fog = new THREE.Fog(RENDER.fog.color, RENDER.fog.near, RENDER.fog.far);

const boatMat = new THREE.MeshLambertMaterial({ ...MATERIALS.paperBoat, flatShading: true });
const leafMat = new THREE.MeshLambertMaterial({ color: PALETTE.leaf, flatShading: true, side: THREE.DoubleSide });
```

```css
@import './art/ui-tokens.css';
.btn-primary { background: var(--ui-button-bg); color: var(--ui-button-text);
  border-bottom: var(--ui-edge-thickness) solid var(--ui-button-edge); border-radius: var(--ui-radius-button); }
```

改色流程：改 `src/art/palette.js` → `node tools/gen-ui-css.mjs` → `node tools/check-colors.mjs` → 更新本文档表格（图集提示词里的 hex 也要同步改）。
