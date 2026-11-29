#!/usr/bin/env python3
"""Pejvak LinkedIn post image generator (1080x1080, brand purple, AI network vibe).

Usage:
  python3 pejvak_post_image.py --headline "..." --sub "..." --tag "..." \
      --logo Pejvak_Icon_Only.png --fonts ./fontpkg/package/fonts/ttf --seed 7 --out post.png
Fonts: npm pack vazirmatn && tar xzf vazirmatn-*.tgz  (Vazirmatn-Black/Bold/Medium.ttf)
Requires Pillow built with RAQM (for Persian shaping).
"""
import argparse, math, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W = H = 1080
DARK = (46, 26, 71)        # #2E1A47
DEEP = (22, 12, 38)
MID = (109, 40, 217)       # #6D28D9
LIGHT = (155, 127, 224)    # #9B7FE0
WHITE = (255, 255, 255)


def font(d, name, size):
    return ImageFont.truetype(f"{d}/Vazirmatn-{name}.ttf", size, layout_engine=ImageFont.Layout.RAQM)


def wrap_rtl(draw, text, fnt, max_w):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=fnt, direction="rtl", language="fa") <= max_w:
            cur = t
        else:
            lines.append(cur); cur = w
    if cur:
        lines.append(cur)
    return lines


def background(seed):
    rnd = random.Random(seed)
    img = Image.new("RGB", (W, H), DEEP)
    px = img.load()
    cx, cy = rnd.choice([(0.85, 0.15), (0.15, 0.2), (0.8, 0.85), (0.2, 0.8)])
    for y in range(H):
        for x in range(W):
            d = math.hypot(x / W - cx, y / H - cy)
            t = max(0.0, 1 - d / 1.1)
            px[x, y] = tuple(int(DEEP[i] + (DARK[i] - DEEP[i]) * t + (MID[i] - DARK[i]) * t ** 3 * 0.55) for i in range(3))

    # neural network layer (glowing)
    net = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    nd = ImageDraw.Draw(net)
    pts = [(rnd.randint(-40, W + 40), rnd.randint(-40, H + 40)) for _ in range(46)]
    for i, a in enumerate(pts):
        near = sorted(pts, key=lambda b: (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2)[1:4]
        for b in near:
            nd.line([a, b], fill=LIGHT + (70,), width=2)
    for p in pts:
        r = rnd.choice([3, 4, 5, 7])
        nd.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=LIGHT + (200,))
    glow = net.filter(ImageFilter.GaussianBlur(6))
    img = Image.alpha_composite(img.convert("RGBA"), glow)
    img = Image.alpha_composite(img, net)

    # concentric rings motif (echoes the logo)
    rings = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    rd = ImageDraw.Draw(rings)
    rx, ry = int(W * cx), int(H * cy)
    for k, r in enumerate(range(120, 620, 95)):
        rd.ellipse([rx - r, ry - r, rx + r, ry + r], outline=MID + (90 - k * 12,), width=3)
    img = Image.alpha_composite(img, rings)

    # darken text area for legibility
    shade = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shade)
    for i in range(420):
        sd.line([(0, H - 640 + i), (W, H - 640 + i)], fill=DEEP + (int(200 * min(1, i / 260)),))
    sd.rectangle([0, H - 220, W, H], fill=DEEP + (210,))
    for i in range(240):
        sd.line([(0, i), (W, i)], fill=DEEP + (int(190 * (1 - i / 240)),))
    return Image.alpha_composite(img, shade)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--headline", required=True)
    ap.add_argument("--sub", default="")
    ap.add_argument("--tag", default="همکاری · نوآوری · هوش مصنوعی")
    ap.add_argument("--logo", required=True)
    ap.add_argument("--fonts", required=True)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--out", default="post.png")
    a = ap.parse_args()

    img = background(a.seed)
    d = ImageDraw.Draw(img)
    M = 80
    kw = dict(direction="rtl", language="fa")

    # top bar: logo + brand
    logo = Image.open(a.logo).convert("RGBA")
    logo.thumbnail((96, 96))
    plate = Image.new("RGBA", (120, 120), (0, 0, 0, 0))
    ImageDraw.Draw(plate).ellipse([0, 0, 119, 119], fill=(255, 255, 255, 235))
    plate.alpha_composite(logo, ((120 - logo.width) // 2, (120 - logo.height) // 2))
    mask = Image.new("L", (120, 120), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, 119, 119], fill=255)
    plate.putalpha(Image.composite(plate.getchannel("A"), Image.new("L", (120, 120), 0), mask))
    img.alpha_composite(plate, (W - M - 120, M - 10))
    f_brand = font(a.fonts, "Bold", 34)
    f_brand_en = font(a.fonts, "Medium", 20)
    d.text((W - M - 145, M + 12), "توسعه بین‌المللی پژواک", font=f_brand, fill=WHITE, anchor="ra", **kw)
    d.text((W - M - 145, M + 64), "PEJVAK INTERNATIONAL DEVELOPMENT", font=f_brand_en, fill=LIGHT, anchor="ra")

    # tag pill
    f_tag = font(a.fonts, "Medium", 26)
    tw = d.textlength(a.tag, font=f_tag, **kw)
    ty = H - 590
    d.rounded_rectangle([W - M - tw - 48, ty, W - M, ty + 54], radius=27, fill=MID + (255,))
    d.text((W - M - 24, ty + 27), a.tag, font=f_tag, fill=WHITE, anchor="rm", **kw)

    # headline
    f_h = font(a.fonts, "Black", 66)
    lines = wrap_rtl(d, a.headline, f_h, W - 2 * M)
    if len(lines) > 3:
        f_h = font(a.fonts, "Black", 54)
        lines = wrap_rtl(d, a.headline, f_h, W - 2 * M)
    y = ty + 90
    for ln in lines:
        d.text((W - M, y), ln, font=f_h, fill=WHITE, anchor="ra", **kw)
        y += int(f_h.size * 1.45)

    # sub
    if a.sub:
        f_s = font(a.fonts, "Medium", 32)
        for ln in wrap_rtl(d, a.sub, f_s, W - 2 * M)[:3]:
            d.text((W - M, y + 18), ln, font=f_s, fill=LIGHT, anchor="ra", **kw)
            y += 50

    # footer
    d.line([(M, H - 130), (W - M, H - 130)], fill=MID + (255,), width=3)
    f_f = font(a.fonts, "Bold", 28)
    d.text((M, H - 88), "pejvakinternational.ir", font=f_f, fill=WHITE, anchor="lm")
    d.text((W - M, H - 88), "آماده‌ی همکاری با تیم‌های نوآور", font=font(a.fonts, "Medium", 26), fill=LIGHT, anchor="rm", **kw)

    img.convert("RGB").save(a.out, "PNG", optimize=True)
    print(a.out)


if __name__ == "__main__":
    main()
