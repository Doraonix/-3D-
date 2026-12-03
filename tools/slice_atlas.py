#!/usr/bin/env python3
"""把 3:2、3×2 共 6 格的图标图集切成单个图标。

分界线固定在 x = 1/3、2/3，y = 1/2。每格：
  1. 估计底色（格子边缘像素的中位数）；
  2. 从格子四边做"连通区域"抠底（只抠和边缘连通、颜色接近底色的像素，图标内部的暗部不会被抠穿）；
  3. 按图标实际内容重新居中，四周留 --margin（默认 12%），缩放到 --size；
  4. 量化成 8-bit 调色板 PNG（带透明），并做 PNG 压缩优化。
另外输出 _preview.png：每个图标在 54px 下、分别放在墨色和纸色底上的样子，用来检查小尺寸是否可读。

依赖：Python 3.9+，Pillow（pip install pillow）。

用法：
  python3 tools/slice_atlas.py atlas.png --names boat,leaf,pebble,raindrop,bottlecap,flag --out assets/icons/items
  python3 tools/slice_atlas.py atlas.png --names ... --out ... --keep-bg      # 保留深色底，不抠透明
格子顺序：先上排从左到右，再下排从左到右。
"""
import argparse
import re
import sys
from collections import deque
from pathlib import Path

from PIL import Image

sys.stdout.reconfigure(line_buffering=True)

ROOT = Path(__file__).resolve().parent.parent
PALETTE_JS = ROOT / "src" / "art" / "palette.js"


def palette_color(name):
    """从 src/art/palette.js 读取颜色，保证预览图用的也是同一个色板。"""
    m = re.search(rf"\b{name}:\s*'(#[0-9A-Fa-f]{{6}})'", PALETTE_JS.read_text(encoding="utf-8"))
    if not m:
        sys.exit(f"palette.js 里找不到颜色 {name}")
    h = m.group(1)
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def median_color(pixels):
    chans = list(zip(*pixels))
    return tuple(sorted(c)[len(c) // 2] for c in chans)


def dist2(a, b):
    return (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2


def border_coords(w, h):
    for x in range(w):
        yield x, 0
        yield x, h - 1
    for y in range(1, h - 1):
        yield 0, y
        yield w - 1, y


def key_background(cell, tol):
    """返回 (mask, bg, warnings)。mask: L 模式，255 = 图标，0 = 背景。"""
    w, h = cell.size
    px = cell.load()
    edge = [px[x, y][:3] for x, y in border_coords(w, h)]
    bg = median_color(edge)
    t2 = tol * tol
    warnings = []

    off_edge = sum(1 for c in edge if dist2(c, bg) > t2) / len(edge)
    if off_edge > 0.02:
        warnings.append(f"{off_edge:.0%} 的格子边缘像素不是底色：图标可能越过了分界线，或底色不均匀（有渐变/暗角）")

    is_bg = bytearray(w * h)
    q = deque()
    for x, y in border_coords(w, h):
        i = y * w + x
        if not is_bg[i] and dist2(px[x, y][:3], bg) <= t2:
            is_bg[i] = 1
            q.append((x, y))
    while q:
        x, y = q.popleft()
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= nx < w and 0 <= ny < h:
                i = ny * w + nx
                if not is_bg[i] and dist2(px[nx, ny][:3], bg) <= t2:
                    is_bg[i] = 1
                    q.append((nx, ny))

    mask = Image.frombytes("L", (w, h), bytes(0 if b else 255 for b in is_bg))
    fg = 1 - sum(is_bg) / (w * h)
    if fg < 0.03:
        warnings.append(f"图标只占格子 {fg:.1%}：可能抠掉了图标本身（图标颜色太接近底色？试试调小 --tol）")
    elif fg > 0.85:
        warnings.append(f"图标占格子 {fg:.0%}：可能没抠干净（底色不均匀？试试调大 --tol）")
    return mask, bg, warnings


def fit_square(img, bbox, margin, size, fill):
    """按内容包围盒居中，放进正方形画布，四周留 margin，再缩放到 size。"""
    content = img.crop(bbox)
    cw, ch = content.size
    side = int(round(max(cw, ch) / (1 - 2 * margin)))
    canvas = Image.new(img.mode, (side, side), fill)
    canvas.paste(content, ((side - cw) // 2, (side - ch) // 2))
    return canvas.resize((size, size), Image.Resampling.LANCZOS)


def to_8bit(img):
    if img.mode == "RGBA":
        return img.quantize(colors=256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)
    return img.convert("RGB").quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("atlas", type=Path)
    ap.add_argument("--names", required=True, help="6 个英文文件名，逗号分隔，顺序：上排左→右，下排左→右")
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--size", type=int, default=162, help="输出边长 px（默认 162 = 54px × 3 倍屏）")
    ap.add_argument("--margin", type=float, default=0.12, help="四周留白比例（默认 0.12）")
    ap.add_argument("--tol", type=float, default=30, help="抠底颜色容差，RGB 欧氏距离（默认 30）")
    ap.add_argument("--inset", type=float, default=0.015, help="切格时每边向内缩的比例，去掉接缝杂边（默认 0.015）")
    ap.add_argument("--keep-bg", action="store_true", help="保留底色，不做透明")
    args = ap.parse_args()

    names = [n.strip() for n in args.names.split(",")]
    if len(names) != 6 or not all(re.fullmatch(r"[a-z0-9_-]+", n) for n in names):
        sys.exit("--names 需要正好 6 个小写英文名（a-z 0-9 _ -）")

    atlas = Image.open(args.atlas).convert("RGBA")
    W, H = atlas.size
    if abs(W / H - 1.5) > 0.02:
        print(f"警告：图集比例 {W}x{H} = {W / H:.3f}，不是 3:2，格子不是正方形", file=sys.stderr)

    xs = [0, round(W / 3), round(2 * W / 3), W]
    ys = [0, round(H / 2), H]
    args.out.mkdir(parents=True, exist_ok=True)
    results = []
    any_warn = False

    for idx, name in enumerate(names):
        r, c = divmod(idx, 3)
        x0, x1, y0, y1 = xs[c], xs[c + 1], ys[r], ys[r + 1]
        ix, iy = round((x1 - x0) * args.inset), round((y1 - y0) * args.inset)
        cell = atlas.crop((x0 + ix, y0 + iy, x1 - ix, y1 - iy))

        mask, bg, warns = key_background(cell, args.tol)
        bbox = mask.getbbox() or (0, 0, *cell.size)
        if args.keep_bg:
            icon = fit_square(cell.convert("RGB"), bbox, args.margin, args.size, bg)
        else:
            rgba = cell.copy()
            rgba.putalpha(mask)
            icon = fit_square(rgba, bbox, args.margin, args.size, (0, 0, 0, 0))

        out = args.out / f"{name}.png"
        to_8bit(icon).save(out, optimize=True)
        results.append((name, icon, out))
        kb = out.stat().st_size / 1024
        print(f"[{idx + 1}] {name:<12} 底色 #{bg[0]:02X}{bg[1]:02X}{bg[2]:02X}  -> {out}  {kb:.1f} KB")
        for wmsg in warns:
            any_warn = True
            print(f"    警告：{wmsg}")

    # 54px 可读性预览：上排墨色底，下排纸色底
    ink, paper = palette_color("ink"), palette_color("paper")
    cell_px, pad = 54, 16
    prev = Image.new("RGB", (6 * (cell_px + pad) + pad, 2 * (cell_px + pad) + pad), ink)
    prev.paste(paper, (0, cell_px + pad + pad // 2, prev.width, prev.height))
    for i, (_, icon, _) in enumerate(results):
        small = icon.convert("RGBA").resize((cell_px, cell_px), Image.Resampling.LANCZOS)
        for row in range(2):
            x, y = pad + i * (cell_px + pad), pad + row * (cell_px + pad)
            prev.paste(small, (x, y), small)
    prev_path = args.out / "_preview.png"
    prev.save(prev_path, optimize=True)
    print(f"54px 预览 -> {prev_path}")
    if any_warn:
        print("有警告：请打开预览图检查，必要时调整 --tol 或重新生成图集。")


if __name__ == "__main__":
    main()
