"""Builds the README artwork in img/room/ from the pixel room illustration.

Run from the repo root on Windows (uses Tahoma Bold):  python scripts/build_profile_art.py
Needs Pillow. Edit the BANNERS / SIGNS / SCREENS / FRAMES tables to change text or images.
"""
import base64, io, random, re
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = Path("img/room")
OUT.mkdir(parents=True, exist_ok=True)
FONT = "C:/Windows/Fonts/tahomabd.ttf"

NIGHT, DUSK, PLUM = "#1d1830", "#3a3054", "#584a75"
LAMP, CREAM, LEAF = "#f6b872", "#fbeeda", "#a9c998"
WOOD, WOOD_HI, WOOD_LO = "#8a5540", "#ad7352", "#4f2f2a"


def uri(im, q=88, **kw):
    b = io.BytesIO()
    im.save(b, "WEBP", quality=q, method=6, **kw)
    return "data:image/webp;base64," + base64.b64encode(b.getvalue()).decode()


def pixel_text(text, ppem, cell, x, y, fill, shadow=None):
    """Rasterise text without antialiasing and return it as square-pixel paths."""
    f = ImageFont.truetype(FONT, ppem)
    l, t, r, b = f.getbbox(text)
    im = Image.new("1", (r + 2, b + 2))
    d = ImageDraw.Draw(im)
    d.fontmode = "1"
    d.text((0, 0), text, 1, font=f)
    box = im.getbbox()
    im = im.crop(box)
    w, h = im.size
    p = []
    for j in range(h):
        i = 0
        while i < w:
            if im.getpixel((i, j)):
                k = i
                while k < w and im.getpixel((k, j)):
                    k += 1
                p.append(f"M{i} {j}h{k-i}v1h-{k-i}z")
                i = k
            else:
                i += 1
    path = "".join(p)
    s = ""
    if shadow:
        s += f'<path transform="translate({x+cell},{y+cell}) scale({cell})" fill="{shadow}" d="{path}"/>'
    s += f'<path transform="translate({x},{y}) scale({cell})" fill="{fill}" d="{path}"/>'
    return s, w * cell, h * cell


def svg(name, w, h, title, body, style="", defs=""):
    (OUT / f"{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" shape-rendering="crispEdges">'
        f"<title>{title}</title><style>{style}</style><defs>{defs}</defs>{body}</svg>\n",
        encoding="utf8", newline="\n")


def load_room():
    im = Image.open("img/Nen/gibor-live-room.png").convert("RGBA")
    a = im.getchannel("A").point(lambda v: 255 if v > 200 else 0).filter(ImageFilter.MinFilter(3))
    clean = Image.new("RGBA", im.size)
    clean.paste(im, (0, 0), a)
    # drop stray specks: keep only the big connected silhouette
    m = a.copy()
    ImageDraw.floodfill(m, (700, 700), 128)
    clean.putalpha(m.point(lambda v: 255 if v == 128 else 0))
    return clean


ROOM = load_room()


# ---------- skyline ----------
def skyline(w, base, seed, lo, hi, colour, lit, u=4, landmarks=False):
    r = random.Random(seed)
    body, wins, x = [], [], 0
    while x < w:
        bw = r.randrange(9, 22) * u
        bh = r.randrange(lo, hi) * u
        y = base - bh
        body.append(f"M{x} {y}h{bw}V{base}H{x}z")
        if r.random() < .4:
            body.append(f"M{x+bw//2//u*u} {y-6*u}h{u}v{6*u}h-{u}z")
        for wy in range(y + 3 * u, base - 2 * u, 4 * u):
            for wx in range(x + 2 * u, x + bw - 2 * u, 3 * u):
                if r.random() < lit:
                    wins.append(f"M{wx} {wy}h{u}v{u*2}h-{u}z")
        x += bw + r.choice([0, 0, u, 2 * u])
    return f'<path fill="{colour}" d="{"".join(body)}"/>', "".join(wins)


def hero():
    W, H = 1280, 660
    far, fw = skyline(W, H, 4, 34, 62, "#352b50", .10)
    near, nw = skyline(W, H, 11, 14, 34, "#271f3f", .16)
    # Bitexco, with its helipad, and Landmark 81
    tower = ('<path fill="#41355f" d="M392 660V372h8v-32h8v-36h8v-28h8v-20h16v20h8v28h8v36h8v32h8v288z"/>'
             '<path fill="#5b4b7d" d="M456 336h44v8h-8v8h-36z"/>'
             '<path fill="#41355f" d="M84 660V448h16v-44h16v-52h16v-40h8v-40h8v40h8v40h16v52h16v44h16v212z"/>')
    src = Path("img/Nen/gibor-live-room.svg").read_text(encoding="utf8")
    fx = src[src.index("<image"):]
    fx = fx[fx.index("/>") + 2:fx.rindex("</svg>")]
    clips = re.search(r"<defs>(.*?)</defs>", src, re.S).group(1)
    css = re.search(r"<style>(.*?)</style>", src, re.S).group(1)
    t1, *_ = pixel_text("Trần", 27, 5, 42, 118, CREAM, "#6b3f45")
    t2, w2, h2 = pixel_text("Gia Bảo", 27, 5, 42, 236, CREAM, "#6b3f45")
    t3, *_ = pixel_text("Full Stack Developer", 13, 3, 44, 378, LAMP, NIGHT)
    css += """
.out{animation:fall 1.1s linear infinite}.out.b{animation:fall 1.9s linear infinite}
.beacon{animation:blink 2.4s steps(1) infinite}
.lamp{animation:lamp 2.2s steps(1) both}
@keyframes fall{to{transform:translateY(160px)}}
@keyframes lamp{0%{opacity:0}35%{opacity:.9}42%{opacity:.1}58%{opacity:1}64%{opacity:.3}72%,100%{opacity:1}}
@media(prefers-reduced-motion:reduce){.out,.beacon,.lamp{animation:none!important}}"""
    drops = random.Random(2)
    def rain(n, ln):
        return "".join(f"M{drops.randrange(0,60)*4} {drops.randrange(0,(160-ln)//4)*4}h2v{ln}h-2z" for _ in range(n))
    defs = clips + (
        f'<linearGradient id="sky" x2="0" y2="1"><stop stop-color="{NIGHT}"/><stop offset=".5" stop-color="#40335c"/><stop offset="1" stop-color="#94627f"/></linearGradient>'
        f'<radialGradient id="glow"><stop stop-color="#ffcf8a" stop-opacity=".5"/><stop offset="1" stop-color="#ffcf8a" stop-opacity="0"/></radialGradient>'
        f'<pattern id="r1" width="240" height="160" patternUnits="userSpaceOnUse"><path fill="#dbe3ff" fill-opacity=".34" d="{rain(9,20)}"/></pattern>'
        f'<pattern id="r2" width="240" height="160" patternUnits="userSpaceOnUse"><path fill="#dbe3ff" fill-opacity=".18" d="{rain(14,12)}"/></pattern>'
        f'<clipPath id="card"><rect width="{W}" height="{H}" rx="14"/></clipPath>')
    body = (f'<g clip-path="url(#card)"><rect width="{W}" height="{H}" fill="url(#sky)"/>'
            f'{far}<path fill="#e9a878" opacity=".55" d="{fw}"/><g transform="translate(0,170)">{tower}'
            f'<path class="beacon" fill="#ff8f8f" d="M116 264h8v8h-8zM420 260h8v8h-8z"/></g>'
            f'{near}<path fill="{LAMP}" opacity=".8" d="{nw}"/>'
            f'<rect class="out b" y="-160" width="{W}" height="{H+160}" fill="url(#r2)"/>'
            f'<rect class="out" y="-160" width="{W}" height="{H+160}" fill="url(#r1)"/>'
            f'<g transform="translate(546,96) scale(.475)"><image width="1536" height="1024" href="{uri(ROOM, 86)}"/>{fx}'
            f'<circle class="lamp" cx="1335" cy="520" r="300" fill="url(#glow)" clip-path="url(#wall)"/></g>'
            f'{t1}{t2}{t3}</g>')
    defs += '<clipPath id="wall"><path d="M1000 170L1500 240V690L1000 640z"/></clipPath>'
    svg("hero", W, H, "Trần Gia Bảo, Full Stack Developer", body, css, defs)


# ---------- section banners: one camera shot of the room each ----------
BANNERS = {  # name: (heading, left, top, source width)
    "education": ("Education", 560, 290, 330),
    "experience": ("Experience", 120, 150, 500),
    "projects": ("Projects", 925, 395, 480),
    "skills": ("Skills", 900, 560, 560),
    "publications": ("Publications", 480, 372, 350),
    "awards": ("Awards", 890, 205, 590),
    "certificates": ("Certificates", 830, 700, 420),
    "activity": ("GitHub activity", 1060, 500, 330),
    "goodnight": ("Thanks for stopping by", 190, 535, 400),
}


def banner(name, heading, left, top, sw):
    W, H, PW = 1280, 168, 640
    sh = round(sw * H / PW)
    crop = ROOM.crop((left, top, left + sw, top + sh)).resize((PW, H), Image.LANCZOS)
    base = Image.new("RGBA", (PW, H), NIGHT)
    base.alpha_composite(crop)
    # pixel dissolve into the night colour, instead of a smooth gradient
    r, u = random.Random(name), 10
    d = ImageDraw.Draw(base)
    for x in range(0, 260, u):
        for y in range(0, H, u):
            if r.random() > (x / 260) ** 1.1:
                d.rectangle((x, y, x + u - 1, y + u - 1), fill=NIGHT)
    cell = 3 if len(heading) > 16 else 4
    # fixed top, so headings with descenders still share a baseline
    t, *_ = pixel_text(heading, 17, cell, 48, 64 if cell == 3 else 58, CREAM, "#6b3f45")
    extra = ""
    style = ""
    if name == "goodnight":
        z = pixel_text("z", 11, 4, 1100, 44, LAMP)[0] + pixel_text("z", 11, 3, 1132, 24, LAMP)[0]
        extra = f'<g class="z">{z}</g>'
        style = "@media(prefers-reduced-motion:no-preference){.z{animation:z 3.6s steps(6) infinite}}@keyframes z{0%{opacity:0;transform:translate(0,16px)}40%{opacity:1}100%{opacity:0;transform:translate(12px,-16px)}}"
    svg(name, W, H, heading,
        f'<g clip-path="url(#c)"><rect width="{W}" height="{H}" fill="{NIGHT}"/>'
        f'<image x="{W-PW}" width="{PW}" height="{H}" href="{uri(base.convert("RGB"), 86)}"/>{t}{extra}</g>',
        style, f'<clipPath id="c"><rect width="{W}" height="{H}" rx="14"/></clipPath>')


# ---------- hanging wooden signs, like the GIBOR06 one ----------
SIGNS = {"portfolio": "Portfolio", "linkedin": "LinkedIn", "facebook": "Facebook", "email": "Email"}


def sign(name, label):
    W, H = 230, 76
    _, w, h = pixel_text(label, 12, 3, 0, 0, CREAM)
    t, *_ = pixel_text(label, 12, 3, (W - w) // 2, 31, CREAM, WOOD_LO)
    svg(f"sign-{name}", W, H, label,
        f'<path fill="{WOOD_LO}" d="M4 16h222v56H4z"/><path fill="{WOOD}" d="M8 20h214v44H8z"/>'
        f'<path fill="{WOOD_HI}" d="M8 20h214v4H8zM24 56h60v3H24zM140 58h50v3h-50z"/>'
        f'<path fill="#d9a56c" d="M40 0h5v18h-5zM185 0h5v18h-5z"/>'
        f'<path fill="{WOOD_LO}" d="M12 27h5v5h-5zM213 27h5v5h-5z"/>{t}')


# ---------- project logos on a monitor ----------
SCREENS = {"uniwallet": "img/projects/uniwallet.png", "markai": "img/projects/markai.png",
           "hds-ipo": "img/experience/hd-securities.png", "hanoi-firebeat": "img/experience/hanoi-firebeat.png"}


def screen(name, path):
    # transparent space below the monitor keeps floated README text from wrapping under it
    W, H = 520, 540
    im = Image.open(path).convert("RGBA")
    im = im.crop(im.getchannel("A").getbbox())
    im.thumbnail((740, 380), Image.LANCZOS)
    s = min(370 / im.width, 190 / im.height)
    w, h = im.width * s, im.height * s
    svg(f"screen-{name}", W, H, name,
        f'<g transform="translate(0,26)"><path fill="#4b4064" d="M8 8h504v284H8z"/><path fill="#75678f" d="M8 8h504v5H8z"/>'
        f'<path fill="#fffdf9" d="M22 22h476v252H22z"/>'
        f'<image x="{(W-w)/2:.1f}" y="{148-h/2:.1f}" width="{w:.1f}" height="{h:.1f}" href="{uri(im, 92)}"/>'
        f'<path fill="{LEAF}" d="M484 280h8v5h-8z"/>'
        f'<path fill="#3a3150" d="M224 292h72v36h-72z"/><path fill="#4b4064" d="M168 328h184v14H168z"/></g>')


def uptech():
    im = Image.open("img/experience/uptech.png").convert("RGBA")
    svg("logo-uptech", 64, 64, "Uptech", f'<rect width="64" height="64" rx="10" fill="#fffdf9"/><image x="8" y="8" width="48" height="48" href="{uri(im, 92)}"/>')


# ---------- certificates and photos in wooden frames ----------
FRAMES = {
    "fair-sft": "img/thanhTich_2026/Fair2026 (2).jpg",
    "fair-truck-loading": "img/thanhTich_2026/Fair2026 (1).jpg",
    "research-2026": "img/thanhTich_2026/nckh_CapKhoa_2026_1.png",
    "research-2025": "img/thanhTich_2025/nckh_CapTruong_2025.jpg",
    "rice-pest": "img/thanhTich_2025/khdl_CapKhoa_2025_1.png",
    "skin-cancer": "img/thanhTich_2025/khdl_CapKhoa_2025_2.png",
    "database-design": "img/thanhTich_2025/hocthuatDB_CapKhoa_2025.jpg",
}


def frame(name, path):
    from PIL import ImageOps
    W, H = 480, 360
    im = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    im = ImageOps.fit(im, (840, 600), Image.LANCZOS)
    svg(f"frame-{name}", W, H, name,
        f'<path fill="{WOOD_LO}" d="M0 0h{W}v{H}H0z"/><path fill="{WOOD}" d="M5 5h470v350H5z"/>'
        f'<path fill="{WOOD_HI}" d="M5 5h470v6H5zM5 5h6v350H5z"/><path fill="{WOOD_LO}" d="M25 25h430v310H25z"/>'
        f'<image x="30" y="30" width="420" height="300" href="{uri(im, 80)}"/>')


if __name__ == "__main__":
    hero()
    uptech()
    for k, v in BANNERS.items(): banner(k, *v)
    for k, v in SIGNS.items(): sign(k, v)
    for k, v in SCREENS.items(): screen(k, v)
    for k, v in FRAMES.items(): frame(k, v)
    for f in sorted(OUT.iterdir()): print(f"{f.stat().st_size//1024:5} KB  {f.name}")
