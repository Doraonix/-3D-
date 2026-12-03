# 图集 01 · 水沟物件（6 格）

> 玩法未定时的第一批：只选场景设定里一定存在、跟具体玩法无关的物件。
> 玩法确定后，第 5、6 格（瓶盖、小旗）最可能被替换；替换时只改下方"格子内容"那 6 行，其余约束不动。

## 生成设置

- 画幅 **3:2**，推荐 **1536 × 1024**（每格正好 512 × 512 的正方形）。
- 一次生成整张，不要分格单独生成——同一张里光照、底色、笔触才一致。
- 生成后存成 PNG（不要 JPG，压缩噪点会干扰抠底）。

## 提示词（英文，直接复制）

```
A 3:2 sprite sheet of 6 game icons arranged in an invisible grid of 3 columns and 2 rows, six equal square cells. No grid lines, no borders, no frames, no dividers.

Background: one completely flat, uniform solid color #1E2A32 (very dark blue-grey ink) across the whole image. No gradient, no vignette, no texture, no floor, no ground plane, no cast shadows, no reflections.

Layout: each object is centered in its own cell and fills about 76% of the cell, leaving at least 12% empty margin on every side. No object touches or crosses into a neighboring cell.

Camera: identical for all six — three-quarter view from about 30 degrees above, object facing to the right.

Lighting: identical for all six — one soft key light from the upper left. Lit facets are bright, shadow facets are mid-tone. Every part of every object, including its darkest facet, must stay clearly lighter than the background.

Style: low-poly 3D, flat shading, matte. Each facet is a single flat color with crisp facet edges. No outlines, no gradients inside facets, no textures, no specular highlights, no shine, no glow, no metallic or plastic look. Calm, muted, rainy-day palette. Bold, simple silhouettes that stay readable when shrunk to 54 pixels.

Cells, left to right, top row then bottom row:
1. A folded paper boat made of warm off-white matte paper (#F3F0E7), sharp folds, tent-shaped sail.
2. A fallen plane-tree leaf with five pointed lobes and slightly curled edges, faded greyish tan (#AE9563) with darker facets (#897B54).
3. A small flattened river pebble, warm grey (#A39D91).
4. A single water droplet, slate blue (#5E7A88) with a few lighter facets (#8A9AA3).
5. A crimped bottle cap seen from above at an angle, matte sodium-lamp yellow (#E9B44C) with darker rim facets (#B8862E), not metallic.
6. A small triangular paper flag on a thin wooden stick, flag in sodium-lamp yellow (#E9B44C), stick darker ochre (#B8862E).

No text, no letters, no numbers, no labels, no watermark, no signature, no logo.
```

## 反向提示词（工具支持 negative prompt 时填）

```
text, letters, numbers, watermark, signature, logo, grid lines, borders, frame, gradient background, vignette, floor, cast shadow, reflection, glow, neon, outline, stroke, glossy, plastic, metallic, specular highlight, photorealistic, texture, noise, rainbow, purple, neon green, cropped object, object touching edge
```

## 生成后检查

1. 运行切图：
   ```
   python3 tools/slice_atlas.py 你的图集.png --names boat,leaf,pebble,raindrop,bottlecap,flag --out assets/icons/items
   ```
2. 看脚本输出有没有**警告**，再打开 `assets/icons/items/_preview.png` 看 54px 下的样子（上排墨色底，下排纸色底）。
3. 常见问题与处理：

| 现象 | 原因 | 处理 |
|---|---|---|
| 警告"边缘像素不是底色" | 物体越过分界线，或底色有渐变/暗角 | 重新生成；底色问题可试 `--tol 40` |
| 图标暗面被抠掉、出现缺口 | 物体最暗的面太接近底色 | 先试 `--tol 18`；不行就重新生成，强调 "darkest facet clearly lighter than the background" |
| 图标外圈有一圈深色毛边 | 抗锯齿边缘混入了底色 | 放在深色 UI 上看不出；如必须放在浅色卡片上，改生成浅底版本，或用 `--keep-bg` 不抠透明 |
| 画出了网格线 / 文字 | 模型没遵守 | 重新生成，把 "No grid lines" / "No text" 挪到提示词最前面 |
| 颜色偏离 hex | 多数生图模型不精确遵守 hex | 色相、明度大致对即可；明显偏（如变成亮黄落叶、紫色水滴）就重新生成 |
