import argparse
from collections import Counter
from pathlib import Path

from PIL import Image

parser = argparse.ArgumentParser(description="检查像素画的颜色、透明度和局部改动")
parser.add_argument("image", type=Path)
parser.add_argument("--palette", action="store_true", help="列出全部可见颜色，默认仅列出前 16 种")
parser.add_argument("--before", type=Path, help="对比用的底图")
region = parser.add_mutually_exclusive_group()
region.add_argument("--box", nargs=4, action="append", type=int, metavar=("X0", "Y0", "X1", "Y1"),
                    help="允许改动的矩形，包含两端，可重复指定")
region.add_argument("--mask", type=Path, help="同尺寸黑白蒙版，白色可改，黑色保护")
parser.add_argument("--preview", type=Path, help="新建最近邻放大的 PNG 预览")
parser.add_argument("--beside", type=Path, help="将另一张同尺寸图片放在预览右侧")
parser.add_argument("--scale", type=int, default=8)
args = parser.parse_args()
if (args.box or args.mask) and not args.before:
    parser.error("--box 或 --mask 需要配合 --before 使用")
if args.scale < 1:
    parser.error("放大倍率必须是正整数")
if args.beside and (not args.preview or args.before):
    parser.error("--beside 仅用于 --preview，请先用 --before 分别验收两张图")

with Image.open(args.image) as source:
    print(source.format, source.size, source.mode)
    image = source.convert("RGBA")
colors = Counter(image.get_flattened_data())
visible = [(bytes(p).hex(), n) for p, n in colors.most_common() if p[3]]
print("全透明像素", sum(n for p, n in colors.items() if not p[3]), "可见颜色数", len(visible))
print("RGBA", " ".join(f"#{color}×{n}" for color, n in (visible if args.palette else visible[:16])))

if args.before:
    with Image.open(args.before) as source:
        if source.size != image.size:
            parser.error(f"底图尺寸 {source.size} 与当前图 {image.size} 不一致")
        before = source.convert("RGBA")
    changed = [(x, y) for y in range(image.height) for x in range(image.width)
               if before.getpixel((x, y)) != image.getpixel((x, y))]
    print("变化像素", len(changed))
    if args.mask:
        with Image.open(args.mask) as mask:
            if mask.size != image.size or mask.mode not in ("1", "L") or set(mask.get_flattened_data()) - {0, 255}:
                parser.error("蒙版应与底图同尺寸，使用 1 或 L 模式且仅包含黑色和白色")
            outside = [p for p in changed if not mask.getpixel(p)]
    if args.box:
        outside = [(x, y) for x, y in changed
                   if not any(left <= x <= right and top <= y <= bottom
                              for left, top, right, bottom in args.box)]
    if args.box or args.mask:
        print("范围外变化", len(outside), outside[:8])
        if outside:
            raise SystemExit(1)

if args.preview:
    preview = image
    if args.beside:
        with Image.open(args.beside) as right:
            if right.size != image.size:
                parser.error(f"右图尺寸 {right.size} 与左图 {image.size} 不一致")
            preview = Image.new("RGBA", (image.width * 2 + 2, image.height))
            preview.paste(image, (0, 0))
            preview.paste(right.convert("RGBA"), (image.width + 2, 0))
    size = (preview.width * args.scale, preview.height * args.scale)
    with args.preview.open("xb") as output:
        preview.resize(size, Image.Resampling.NEAREST).save(output, "PNG")
