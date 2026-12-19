
# Everyday Wants pin maker v3 (Nov 2026; v2 single-product pins + make_roundup): product name big + "See it on Amazon" button.
#   import requests; ns={}; exec(requests.get(RAW+"make_pin.py").text, ns); ns["setup"]()
#   photo = ns["pixabay_photo"]("throw blanket sofa", KEY, skip_ids=set(), require=["blanket","throw"])
#   ns["make_pin"](photo["path"], "GIFTS FOR MOM", "Cozy Gift Ideas for Mom", "out.jpg", style="A", product="Caramel Throw Blanket")
import os, requests
from PIL import Image, ImageDraw, ImageFont, ImageOps
RAW = "https://raw.githubusercontent.com/computeragent7/everyday-wants-pins/main/"
W, H = 1000, 1500
CREAM=(247,242,234); INK=(33,37,34); GREEN=(46,74,58); MUTED=(96,98,90)
WORK = "/tmp/pinwork"
def setup():
    os.makedirs(WORK, exist_ok=True)
    for f in ("serif.ttf","sans.ttf"):
        p = os.path.join(WORK, f)
        if not os.path.exists(p):
            r = requests.get(RAW+"fonts/"+f, timeout=60); r.raise_for_status(); open(p,"wb").write(r.content)
def _font(name, size, wt=None):
    f = ImageFont.truetype(os.path.join(WORK, name), size)
    if wt:
        try: f.set_variation_by_axes([wt])
        except Exception: pass
    return f
def _wrap(d, text, f, maxw):
    lines, cur = [], ""
    for w in text.split():
        t = (cur+" "+w).strip()
        if d.textlength(t, font=f) <= maxw: cur = t
        else:
            if cur: lines.append(cur)
            cur = w
    lines.append(cur); return lines
def _fit(d, text, name, maxw, start, minsize, maxlines, wt=None):
    size = start
    while True:
        f = _font(name, size, wt); lines = _wrap(d, text, f, maxw)
        if (len(lines) <= maxlines and all(d.textlength(l,font=f)<=maxw for l in lines)) or size <= minsize:
            return f, lines, size
        size -= 4
def pixabay_photo(query, key, skip_ids=(), orientation="vertical", require=None):
    """require: list of words; only accept photos whose Pixabay tags contain at least one (so the photo shows the item type)."""
    r = requests.get("https://pixabay.com/api/", params={"key":key,"q":query,"image_type":"photo",
        "orientation":orientation,"safesearch":"true","per_page":40,"order":"popular"}, timeout=60)
    r.raise_for_status()
    req = [w.lower() for w in (require or [])]
    for h in r.json().get("hits", []):
        if h["id"] in skip_ids or h.get("imageHeight",0) < 1200: continue
        tags = h.get("tags","").lower()
        tl = [t.strip() for t in tags.split(",")]
        # the item must be one of the photo's MAIN subjects (first 4 tags), not a side mention
        if req and not any(any(w in t for w in req) for t in tl[:4]): continue
        if any(b in tags for b in ("baby","child","children","kid","toddler","infant","boy","girl","newborn")): continue
        animals = ("horse","cow","sheep","goat","pig","cattle","deer","bird","wildlife")
        if any(a in tags for a in animals) and not any(a in " ".join(req) for a in animals): continue
        img = requests.get(h["largeImageURL"], timeout=60); img.raise_for_status()
        p = os.path.join(WORK, f"px_{h['id']}.jpg"); open(p,"wb").write(img.content)
        return {"id": h["id"], "path": p, "page": h.get("pageURL"), "tags": h.get("tags","")}
    return None
def _cta(d, cx, y, text, left=None):
    f = _font("sans.ttf", 32, 650)
    tw = d.textlength(text, font=f); pw, ph = tw+76, 70
    x0 = (cx - pw/2) if left is None else left
    d.rounded_rectangle([x0, y, x0+pw, y+ph], 35, fill=GREEN)
    d.text((x0+pw/2, y+ph/2), text, font=f, fill=CREAM, anchor="mm")
    return y+ph
def make_pin(photo, label, head, out, style="A", product=None, cta="See it on Amazon →"):
    setup()
    src = Image.open(photo).convert("RGB")
    lab = _font("sans.ttf", 24, 600); foot = _font("sans.ttf", 22, 450)
    spaced = " ".join(label.upper())
    main = product or head
    sub = head if product else None
    if style == "A":
        img = ImageOps.fit(src, (W, H), centering=(0.5, 0.4)); d = ImageDraw.Draw(img)
        cx0, cx1 = 50, W-50; inner = cx1-cx0-80
        mf, mlines, ms = _fit(d, main, "serif.ttf", inner, 80, 54, 2)
        mlh = int(ms*1.1)
        if sub: sf, slines, ss = _fit(d, sub, "sans.ttf", inner, 34, 26, 2, 500); slh=int(ss*1.3)
        else: slines, slh = [], 0
        card_h = 52 + 30 + 30 + mlh*len(mlines) + (14 + slh*len(slines) if slines else 0) + 30 + 70 + 26 + 22 + 40
        y0 = H - 50 - card_h
        d.rounded_rectangle([cx0, y0, cx1, H-50], 36, fill=CREAM)
        y = y0 + 52
        d.text((W/2, y), spaced, font=lab, fill=GREEN, anchor="mt"); y += 60
        for l in mlines: d.text((W/2, y), l, font=mf, fill=INK, anchor="mt"); y += mlh
        if slines:
            y += 14
            for l in slines: d.text((W/2, y), l, font=sf, fill=MUTED, anchor="mt"); y += slh
        y += 30
        y = _cta(d, W/2, y, cta) + 26
        d.text((W/2, y), "everyday wants", font=foot, fill=MUTED, anchor="mt")
    else:
        img = Image.new("RGB", (W, H), CREAM); d = ImageDraw.Draw(img); x = 70; y = 70
        d.text((x, y), spaced, font=lab, fill=GREEN); y += 54
        mf, mlines, ms = _fit(d, main, "serif.ttf", W-2*x, 92, 60, 3)
        mlh = int(ms*1.06)
        for l in mlines: d.text((x, y), l, font=mf, fill=INK); y += mlh
        if sub:
            sf, slines, ss = _fit(d, sub, "sans.ttf", W-2*x, 36, 26, 2, 500)
            y += 22
            for l in slines: d.text((x, y), l, font=sf, fill=MUTED); y += int(ss*1.3)
        y += 26
        y = _cta(d, 0, y, cta, left=x) + 40
        top = y; ph = H - top - 90
        p = ImageOps.fit(src, (W-120, ph), centering=(0.5, 0.5))
        m = Image.new("L", p.size, 0); ImageDraw.Draw(m).rounded_rectangle([0,0,*p.size], 28, fill=255)
        img.paste(p, (60, top), m)
        d.text((W/2, H-50), "everyday wants", font=foot, fill=MUTED, anchor="mm")
    img.save(out, "JPEG", quality=88, optimize=True)
    return out


# ---- pin maker v3 addition (Nov 11 2026): numbered ROUNDUP / gift-guide pins ----
def _shadow_text(d, xy, text, font, fill=(255,255,255)):
    x,y=xy
    for dx,dy in ((1,1),(2,2)): d.text((x+dx,y+dy), text, font=font, fill=(0,0,0))
    d.text((x,y), text, font=font, fill=fill)
def make_roundup(items, label, head, sub, out, cta=None):
    """items: list of 4 or 6 (photo_path, short caption). Numbered grid pin for roundups/gift guides."""
    from PIL import ImageFilter
    setup()
    n = len(items); assert n in (4,6), "use 4 or 6 items"
    img = Image.new("RGB", (W, H), CREAM); d = ImageDraw.Draw(img)
    lab = _font("sans.ttf", 24, 600); foot = _font("sans.ttf", 22, 450)
    y = 56
    d.text((W/2, y), " ".join(label.upper()), font=lab, fill=GREEN, anchor="mt"); y += 50
    hf, hl, hs = _fit(d, head, "serif.ttf", W-120, 84, 56, 2)
    for l in hl: d.text((W/2, y), l, font=hf, fill=INK, anchor="mt"); y += int(hs*1.06)
    if sub:
        sf, sl, ss = _fit(d, sub, "sans.ttf", W-140, 34, 26, 1, 500)
        y += 10; d.text((W/2, y), sl[0], font=sf, fill=MUTED, anchor="mt"); y += int(ss*1.3)
    top = y + 26; bottom = H - 190
    rows = n // 2; gap = 16; cw = (W - 2*50 - gap) // 2; ch = (bottom - top - gap*(rows-1)) // rows
    nf = _font("serif.ttf", 34); cf = _font("sans.ttf", 26, 650)
    for i,(p,cap) in enumerate(items):
        r_, c_ = divmod(i, 2); x0 = 50 + c_*(cw+gap); y0 = top + r_*(ch+gap)
        ph = ImageOps.fit(Image.open(p).convert("RGB"), (cw, ch), centering=(0.5,0.5))
        grad = Image.new("L", (1, ch), 0)
        for yy in range(ch): grad.putpixel((0,yy), int(max(0, (yy-ch*0.55)/(ch*0.45))*190))
        dark = Image.new("RGB", (cw, ch), (0,0,0)); ph = Image.composite(dark, ph, grad.resize((cw, ch)))
        m = Image.new("L", (cw, ch), 0); ImageDraw.Draw(m).rounded_rectangle([0,0,cw,ch], 22, fill=255)
        img.paste(ph, (x0, y0), m)
        d.ellipse([x0+14, y0+14, x0+66, y0+66], fill=CREAM)
        d.text((x0+40, y0+41), str(i+1), font=nf, fill=GREEN, anchor="mm")
        cfit, clines, cs = _fit(d, cap, "sans.ttf", cw-36, 28, 20, 2, 650)
        ty = y0 + ch - 18 - int(cs*1.2)*len(clines)
        for l in clines: _shadow_text(d, (x0+18, ty), l, cfit); ty += int(cs*1.2)
    y = bottom + 38
    _cta(d, W/2, y, cta or f"See all {n} picks →")
    d.text((W/2, H-46), "everyday wants", font=foot, fill=MUTED, anchor="mm")
    img.save(out, "JPEG", quality=88, optimize=True)
    return out


# v4 (Nov 18 2026): IDEA pin = the October look that won (inspiration photo + idea headline, no product name, no button).
def _fit_head_v1(d, text, maxw, start, minsize, maxlines=3):
    size = start
    while True:
        f = _font("serif.ttf", size); lines = _wrap(d, text, f, maxw)
        if (len(lines) <= maxlines and all(d.textlength(l,font=f)<=maxw for l in lines)) or size <= minsize:
            return f, lines, size
        size -= 4

def _pill(d, xy, text, anchor="center"):
    f = _font("sans.ttf", 30, 700)
    tw = d.textlength(text, font=f); pw, ph = tw + 64, 62
    x, y = xy
    x0 = x - pw/2 if anchor == "center" else x
    d.rounded_rectangle([x0, y, x0+pw, y+ph], 31, fill=GREEN)
    d.text((x0+pw/2, y+ph/2), text, font=f, fill=(255,255,255), anchor="mm")
    return ph

def make_idea_pin(photo, label, head, out, style="A", cta=None):
    setup()
    src = Image.open(photo).convert("RGB")
    lab = _font("sans.ttf", 24, 600); foot = _font("sans.ttf", 26, 450)
    spaced = " ".join(label.upper())
    if style == "A":
        img = ImageOps.fit(src, (W, H), centering=(0.5, 0.45)); d = ImageDraw.Draw(img)
        cx0, cx1 = 60, W-60; inner = cx1-cx0-80
        hf, lines, size = _fit_head_v1(d, head, inner, 78, 54)
        lh = int(size*1.12)
        card_h = 60 + 30 + 34 + lh*len(lines) + 30 + 4 + 34 + (62 if cta else 26) + 50
        y0 = H - 60 - card_h
        d.rounded_rectangle([cx0, y0, cx1, H-60], 36, fill=CREAM)
        y = y0 + 60
        d.text((W/2, y), spaced, font=lab, fill=GREEN, anchor="mt"); y += 64
        for l in lines: d.text((W/2, y), l, font=hf, fill=INK, anchor="mt"); y += lh
        y += 30; d.line([(W/2-50, y), (W/2+50, y)], fill=GREEN, width=4); y += 34
        if cta: _pill(d, (W/2, y-14), cta)
        else: d.text((W/2, y), "everyday wants  ·  shop the look", font=foot, fill=MUTED, anchor="mt")
    else:
        img = Image.new("RGB", (W, H), CREAM); d = ImageDraw.Draw(img); x = 70; y = 72
        d.text((x, y), spaced, font=lab, fill=GREEN); y += 60
        hf, lines, size = _fit_head_v1(d, head, W-2*x, 96, 64)
        lh = int(size*1.08)
        for l in lines: d.text((x, y), l, font=hf, fill=INK); y += lh
        y += 24
        if cta: y += _pill(d, (x, y), cta, anchor="left") - 30
        else: d.text((x, y), "everyday wants  ·  shop the look →", font=foot, fill=MUTED)
        top = y + 60; ph = H - top - 60
        p = ImageOps.fit(src, (W-120, ph), centering=(0.5, 0.5))
        m = Image.new("L", p.size, 0); ImageDraw.Draw(m).rounded_rectangle([0,0,*p.size], 28, fill=255)
        img.paste(p, (60, top), m)
    img.save(out, "JPEG", quality=88, optimize=True)
    return out


# TikTok "pick one" photo carousel (Dec 19 2026): cover + 4 numbered photo slides, 1080x1920
TW, TH = 1080, 1920
def make_pickone(photos, title, out_prefix, label="PICK ONE"):
    """photos: list of 4 image paths. Returns list of 5 jpg paths: cover + slides 1-4."""
    setup()
    outs = []
    # cover: 2x2 grid of the 4 photos with numbers + title card
    cov = Image.new("RGB", (TW, TH), CREAM); d = ImageDraw.Draw(cov)
    lab = _font("sans.ttf", 30, 700); numf = _font("sans.ttf", 64, 800)
    gx, gy, gap = 40, 560, 16; cw = (TW - 2*gx - gap)//2; ch = (TH - gy - 60 - gap)//2
    for i, p in enumerate(photos[:4]):
        im = ImageOps.fit(Image.open(p).convert("RGB"), (cw, ch), centering=(0.5, 0.5))
        x = gx + (i % 2)*(cw+gap); y = gy + (i//2)*(ch+gap)
        m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle([0,0,*im.size], 24, fill=255)
        cov.paste(im, (x, y), m)
        d.ellipse([x+20, y+20, x+120, y+120], fill=CREAM)
        d.text((x+70, y+70), str(i+1), font=numf, fill=INK, anchor="mm")
    d.text((TW/2, 120), " ".join(label.upper()), font=lab, fill=GREEN, anchor="mt")
    hf, lines, size = _fit_head_v1(d, title, TW-140, 92, 60)
    y = 190; lh = int(size*1.1)
    for l in lines: d.text((TW/2, y), l, font=hf, fill=INK, anchor="mt"); y += lh
    p0 = out_prefix + "-0.jpg"; cov.save(p0, "JPEG", quality=88); outs.append(p0)
    for i, p in enumerate(photos[:4]):
        im = ImageOps.fit(Image.open(p).convert("RGB"), (TW, TH), centering=(0.5, 0.5)); d = ImageDraw.Draw(im)
        d.ellipse([TW/2-90, 140, TW/2+90, 320], fill=CREAM)
        d.text((TW/2, 230), str(i+1), font=_font("sans.ttf", 120, 800), fill=INK, anchor="mm")
        pi = out_prefix + f"-{i+1}.jpg"; im.save(pi, "JPEG", quality=88); outs.append(pi)
    return outs
