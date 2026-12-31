"""Shop Shoes: the practice store from the video. The shop, the shoes and the prices are made up, and nothing is for sale.

Run:  python store.py
Open: http://localhost:8080

It answers in two ways, like stores built on Shopify do: /products/NAME is a web page, /products/NAME.js is the same shoe as JSON.
In the video the address is shopshoes.test. On your computer it is localhost:8080.
"""
import json
import random
import socket
import threading
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlencode, urlsplit

SIZES = {"Women": ("5", "6", "7", "8", "9", "10", "11"), "Men": ("9", "10", "11", "12", "13", "14", "15")}
COLORS = {"Black": "#26282c", "White": "#f4f3ef", "Navy": "#2b3f66", "Sand": "#cdb892", "Green": "#4f7a5c", "Berry": "#8f3550"}
# name, kind, price, old price, colors
WOMENS = [("City Runner", "runner", 60, 100, "Black Navy Sand"), ("Breeze Flat", "flat", 42, 70, "Black Sand Berry"), ("Cloud Slide", "slide", 30, 45, "Black White Green"), ("Beach Flip", "flip", 35, 0, "Black Navy Berry"),
          ("Day Runner", "runner", 80, 0, "Black White Navy Green"), ("Rain Runner", "runner", 95, 120, "Black Green Navy"), ("Soft Loafer", "loafer", 88, 0, "Black Sand Berry"), ("High Top", "high", 90, 0, "Black White Navy"),
          ("Varsity", "varsity", 84, 120, "Black White Navy Berry"), ("Trail Boot", "high", 135, 0, "Black Sand Green")]
MENS = [("City Runner", "runner", 65, 100, "Black Navy"), ("Day Runner", "runner", 85, 0, "Black White"), ("Cloud Slide", "slide", 30, 45, "Black Navy"), ("High Top", "high", 95, 0, "Black White"), ("Varsity", "varsity", 89, 120, "Black Navy")]
LEFT = {"womens-city-runner-black": "5", "womens-varsity-black": "5 6 8 9"}  # the sizes you can still buy; the other black ones for women have no 8


def catalog():
    shoes, pick = {}, random.Random(8)
    for who, styles in (("Women", WOMENS), ("Men", MENS)):
        for color in COLORS:
            for name, kind, price, old, colors in styles:
                if color not in colors.split():
                    continue
                handle = f"{who.lower()}s-{name.lower().replace(' ', '-')}-{color.lower()}"
                left = LEFT.get(handle, " ".join(s for s in SIZES[who] if pick.random() < 0.6 and not (s == "8" and who == "Women" and color == "Black"))).split()
                shoes[handle] = dict(handle=handle, who=who, name=f"{who}'s {name}", kind=kind, color=color, price=price, old=old, sizes=SIZES[who], left=left)
    return shoes


SHOES = catalog()


def data(shoe):
    """The shoe the way a Shopify store sends it."""
    number, title, cents, old = 7000 + 100 * list(SHOES).index(shoe["handle"]), f"{shoe['name']} - {shoe['color']}", shoe["price"] * 100, shoe["old"] * 100 or None
    variants = [{"id": 88000000 + number * 10 + k, "title": s, "option1": s, "option2": None, "option3": None, "sku": f"SHOP-{number}-{int(s):02}0", "requires_shipping": True, "taxable": True, "featured_image": None,
                 "available": s in shoe["left"], "name": f"{title} - {s}", "public_title": s, "options": [s], "price": cents, "weight": 520, "compare_at_price": old, "inventory_quantity": 3 if s in shoe["left"] else 0,
                 "inventory_management": "shopify", "inventory_policy": "deny", "barcode": f"0000{number}{k}", "quantity_rule": {"min": 1, "max": None, "increment": 1}, "quantity_price_breaks": [],
                 "requires_selling_plan": False, "selling_plan_allocations": []} for k, s in enumerate(shoe["sizes"])]
    pictures = [f"//localhost:8080/pictures/{shoe['handle']}-{side}.svg" for side in ("side", "back", "top", "sole", "pair", "worn")]
    text = ("<p>This shoe is made up. It belongs to a practice store that was built for a coding lesson, so you can look at the data, read it with a program and break things without bothering a real shop.</p>"
            "<p>A real store writes a long text here: what the shoe is made of, how it fits, how to wash it and how to send it back. This one tells you what you are looking at instead. At the top is everything that is true for the whole shoe, like its name and its price. "
            "Then comes a list called variants, with one part for each size. A part has the size as its title, the price again, and a value that is only true or false: it says if somebody can still order that size.</p>"
            "<p>So the word appears once for the whole shoe and once for each size. If only one size is left, the whole shoe still says true. That is how a shoe can look right in a search, and be sold out in your size.</p>"
            "<p>You can try it yourself. Open the page of any shoe in this store, take everything after the question mark out of the address, and put a dot, a J and an S at the end. The page with the pictures goes away and this text comes back. "
            "Your browser can search in it, and a few lines of Python can read it in much less than a second. If you ask for a shoe that this store has never heard of, it answers with the number four hundred and four, like most websites do.</p>"
            "<p>There are no customers here, no cart that works and no orders. The names, the prices and the sizes were all made up for this lesson, and the shoes are drawn with a few simple shapes. A public website that needs answers from a real shop should use the way that shop offers for it, and follow its rules.</p>"
            f"<ul><li>Style: {shoe['name']}</li><li>Color: {shoe['color']}</li><li>Sizes: {', '.join(shoe['sizes'])}</li><li>The price is written in cents</li><li>Every size says if you can still buy it</li></ul>")
    return {"id": 487000 + number, "title": title, "handle": shoe["handle"], "description": text, "published_at": "2026-12-01T09:00:00-08:00", "created_at": "2026-12-01T09:00:00-08:00", "vendor": "Shop Shoes", "type": "Shoes",
            "tags": ["practice-store", "made-up", "color:" + shoe["color"].lower(), "for:" + shoe["who"].lower(), "style:" + shoe["kind"], *(f"size:{s}" for s in shoe["sizes"])],
            "price": cents, "price_min": cents, "price_max": cents, "available": bool(shoe["left"]), "price_varies": False, "compare_at_price": old, "compare_at_price_min": old or 0, "compare_at_price_max": old or 0,
            "compare_at_price_varies": False, "variants": variants, "images": pictures, "featured_image": pictures[0], "options": [{"name": "Size", "position": 1, "values": list(shoe["sizes"])}], "url": f"/products/{shoe['handle']}",
            "media": [{"alt": f"{title}, picture {k + 1}", "id": 9900 + k, "position": k + 1, "preview_image": {"aspect_ratio": 1.6, "height": 1000, "width": 1600, "src": p}, "aspect_ratio": 1.6, "height": 1000, "media_type": "image", "src": p, "width": 1600} for k, p in enumerate(pictures)],
            "requires_selling_plan": False, "selling_plan_groups": []}


# ---- the drawings: every shoe is a few shapes, 400 x 200, toe on the left ---------------------------------------------------------
UPPER = {
    "runner": "M36 150 C38 126 72 116 112 102 C146 90 166 68 184 50 C194 41 211 45 216 57 C232 73 272 78 302 69 C322 62 334 49 344 37 C355 33 363 42 361 55 C363 90 369 118 372 150 Z",
    "varsity": "M34 152 C34 124 66 112 108 104 C142 96 166 74 186 56 C196 48 212 50 218 60 C240 74 280 76 312 68 C326 63 338 58 350 57 C362 58 366 68 366 82 L370 152 Z",
    "high": "M36 150 C36 124 70 114 110 104 C146 94 172 72 190 40 C198 20 206 8 222 8 C256 14 300 14 338 6 C350 4 356 12 356 24 C356 80 366 116 370 150 Z",
    "loafer": "M34 154 C36 128 80 112 128 106 C158 98 176 84 194 82 C216 92 262 92 306 78 C326 72 342 64 354 64 C364 74 368 112 370 154 Z",
    "flat": "M28 162 C40 142 84 132 120 128 C152 128 166 146 206 148 C264 148 318 124 348 92 C362 90 370 108 371 162 Z",
}
SOLE = "M30 150 L374 150 C384 168 376 184 352 184 L70 184 C38 184 22 170 30 150 Z"


def darker(color, by):
    return "#" + "".join(f"{max(0, min(255, round(int(color[i:i + 2], 16) * by))):02x}" for i in (1, 3, 5))


def shoe_svg(shoe, stitches=0, css="", number=[0]):
    number[0] += 1
    kind, c = shoe["kind"], COLORS[shoe["color"]]
    dark, light = (darker(c, 0.6), darker(c, 1.9)) if c != "#f4f3ef" else ("#c9c7bf", "#ffffff")
    rubber = "#3a3d42" if kind in ("runner", "high") and shoe["color"] == "Black" else "#f1efe8"
    line = f'fill="none" stroke="{dark}" stroke-width="3" stroke-linecap="round"'
    out = [f'<svg viewBox="0 0 400 200" style="{css}" role="img" aria-label="{escape(shoe["name"], True)}"><ellipse cx="202" cy="186" rx="180" ry="7" fill="#000" opacity=".13"/>']
    if kind in ("slide", "flip"):
        out.append(f'<path d="M28 150 C60 140 120 152 190 152 C260 150 330 136 372 142 C384 160 376 182 352 182 L66 182 C36 182 20 168 28 150 Z" fill="{darker(c, 1.25)}"/><path d="M28 162 C90 170 300 166 379 158" {line}/>')
        if kind == "slide":
            out.append(f'<path d="M84 154 C90 108 128 84 172 84 C196 90 210 122 214 154 Z" fill="{c}"/><path d="M100 146 C108 114 134 97 168 97" fill="none" stroke="{light}" stroke-width="4" stroke-dasharray="7 6"/>')
        else:
            out.append(f'<path d="M96 148 C104 118 118 106 132 104 C176 104 226 122 262 150" fill="none" stroke="{c}" stroke-width="17" stroke-linecap="round"/><path d="M130 104 C122 122 116 134 112 150" fill="none" stroke="{dark}" stroke-width="9" stroke-linecap="round"/>')
        return "".join(out) + "</svg>"
    name = f"cut{number[0]}"
    out.append(f'<clipPath id="{name}"><path d="{UPPER[kind]}"/></clipPath>')
    if kind == "flat":
        out.append(f'<path d="M28 162 L371 162 C374 176 368 181 352 181 L60 181 C36 181 26 174 28 162 Z" fill="{dark}"/>')
    else:
        out.append(f'<path d="{SOLE}" fill="{rubber}"/><path d="M34 168 C130 172 290 172 377 166" fill="none" stroke="#000" stroke-opacity=".16" stroke-width="3"/>')
    out.append(f'<path d="{UPPER[kind]}" fill="{c}"/><g clip-path="url(#{name})">')
    if stitches:  # the knit: one small stitch after another
        side = (360 * 150 / stitches) ** 0.5
        y, row = 30.0, 0
        while y < 154:
            x = 26 + side / 2 * (row % 2)
            while x < 376:
                out.append(f'<path d="M{x:.1f} {y:.1f}l{side * .42:.2f} {side * .3:.2f}" stroke="{light if (row + int(x / side)) % 3 else dark}" stroke-width="{side * .3:.2f}" stroke-opacity=".5"/>\n')
                x += side
            y, row = y + side, row + 1
    if kind == "varsity":
        out.append(f'<path d="M20 160 C24 112 74 104 96 104 C84 122 82 140 84 160 Z" fill="{light}"/><path d="M236 160 L262 78 M262 160 L288 76" stroke="{light}" stroke-width="11"/><path d="M322 60 L322 160 L380 160 L380 50 Z" fill="{dark}"/>')
    elif kind == "runner":
        out.append(f'<path d="M322 40 C314 90 300 120 268 152 L384 152 L374 30 Z" fill="{dark}" opacity=".75"/><path d="M36 150 C56 130 96 132 130 152" fill="{dark}" opacity=".6"/>')
    elif kind == "high":
        out.append(f'<path d="M36 152 C56 122 98 124 120 152 Z" fill="{dark}" opacity=".7"/><path d="M196 24 C240 40 310 40 360 24" {line}/><circle cx="300" cy="72" r="19" fill="{light}"/>')
    elif kind == "loafer":
        out.append(f'<path d="M140 98 C160 116 178 124 206 126 L226 92" {line}/><path d="M150 108 L214 104" stroke="{light}" stroke-width="10"/>')
    out.append("</g>")
    if kind in ("runner", "varsity", "high"):
        top = 74 if kind != "high" else 52
        for k in range(4):
            x, y = 134 + 20 * k, 100 - (100 - top) * k / 3 - (3 if kind == "high" else 0) * k
            out.append(f'<path d="M{x - 6:.0f} {y - 5:.0f} L{x + 15:.0f} {y + 17:.0f}" stroke="{"#f4f3ef" if shoe["color"] != "White" else "#8d9aa6"}" stroke-width="6" stroke-linecap="round"/>')
    return "".join(out) + "</svg>"


# ---- the pages. Everything has a fixed place, 1456 wide ------------------------------------------------------------------------------
STYLE = """*{box-sizing:border-box;margin:0}body{background:#ece9e2;font-family:'Segoe UI',sans-serif;color:#1c262e;width:1456px;min-height:1180px;position:relative;overflow-x:hidden}a{color:inherit;text-decoration:none}
.a{position:absolute}.note{left:0;top:0;width:1456px;height:32px;background:#0f1f2b;color:#ffb84c;font-weight:600;font-size:15px;line-height:31px;text-align:center}
.head{left:20px;top:52px;width:1416px;height:48px;background:#0f3b45;border-radius:24px;color:#fff}.logo{left:26px;top:7px;font-weight:800;font-size:23px;letter-spacing:-.3px}.logo b{color:#7ed6b8}
.head nav{left:0;width:100%;top:13px;text-align:center;font-size:15px;font-weight:600;word-spacing:32px}.pill{border-radius:20px;background:#fff;font-size:14px;font-weight:600;line-height:30px;height:32px;text-align:center}
.card{background:#fff;border-radius:18px;overflow:hidden;height:444px;width:312px}.card h3{left:16px;top:326px;font-size:16px;font-weight:700}.card p{left:16px;font-size:14px}.now{color:#b3261e;font-weight:700}s{color:#6e7c86;font-weight:400;margin-left:5px}
.dot{width:20px;height:20px;border-radius:50%;border:2px solid #fff;box-shadow:0 0 0 1.5px #1c262e}h4{font-size:15px}.opt{font-size:14px;line-height:28px;height:28px}.sz{width:48px;height:46px;border:1px solid #b9c2c8;text-align:center;line-height:43px;font-size:15px;border-radius:8px;background:#fff}
.on{background:#0f3b45!important;color:#fff!important;font-weight:700}.off{color:#aab2b8;background:linear-gradient(to top right,#fff 48.5%,#aab2b8 49%,#aab2b8 51%,#fff 51.5%)}.on.off{background:linear-gradient(to top right,#5a646c 48.5%,#c3c9cd 49%,#c3c9cd 51%,#5a646c 51.5%)!important;color:#c9ced2!important}"""
LENS = '<svg class="a" style="left:{x}px;top:{y}px" width="22" height="22" viewBox="0 0 22 22"><circle cx="9" cy="9" r="6.5" fill="none" stroke="{c}" stroke-width="2.2"/><path d="M14 14l6 6" stroke="{c}" stroke-width="2.4"/></svg>'


def at(x, y, inside, css="", kind="", tag="div", more=""):
    return f'<{tag} class="a {kind}" style="left:{x}px;top:{y}px;{css}" {more}>{inside}</{tag}>'


def page(title, body):
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{escape(title)}</title><style>{STYLE}</style></head><body>
<div class="a note">Practice store, made for this lesson. Nothing here is for sale.</div>
<div class="a head"><a href="/" class="a logo">Shop<b>Shoes</b></a><nav class="a">Women Men New All</nav><a href="/search">{LENS.format(x=1340, y=14, c="#fff")}</a><svg class="a" style="left:1376px;top:13px" width="20" height="22"><path d="M2 7h16l-1 13H3z M6 7c0-6 8-6 8 0" fill="none" stroke="#fff" stroke-width="2"/></svg></div>
{body}</body></html>"""


def home():
    show = [SHOES[h] for h in ("womens-varsity-navy", "womens-city-runner-sand", "womens-breeze-flat-berry", "womens-day-runner-green")]
    body = at(20, 120, at(70, 90, "Shoes for<br>learning to code", "font-size:76px;font-weight:800;line-height:84px;color:#fff") + at(74, 290, "A small practice store. Look around, open the data, break nothing.", "font-size:22px;color:#cfe5df")
              + at(74, 352, "Women", "width:130px", "pill") + at(218, 352, "Men", "width:110px", "pill") + at(690, 60, shoe_svg(SHOES["womens-varsity-berry"], css="width:660px")), "width:1416px;height:460px;background:#155260;border-radius:26px;overflow:hidden")
    return page("Shop Shoes", body + "".join(at(20 + 358 * k, 600, shoe_svg(s, css="width:260px;margin:30px 41px"), "width:342px;height:230px;background:#fff;border-radius:22px") for k, s in enumerate(show)))


def find(words, size, color, under):
    """Any word may match, the best matches first: that is why a search finds too much. The filters look at what a shoe comes in, not at what is left."""
    words = [w for w in words.lower().replace("'", "").replace("$", "").split() if w]
    score = lambda s: sum(w in f"{s['handle']} {s['name']}".lower().replace("'", "").replace("-", " ").split() or w in s["handle"].split("-") for w in words)
    found = sorted((s for s in SHOES.values() if not words or score(s)), key=lambda s: -score(s))
    order = ["womens-day-runner-black", "womens-high-top-black", "womens-varsity-black", "womens-soft-loafer-black", "womens-breeze-flat-black", "womens-city-runner-black"]  # the bestsellers first
    found.sort(key=lambda s: (-score(s), order.index(s["handle"]) if s["handle"] in order else 9))
    return [s for s in found if (not size or size in s["sizes"]) and (not color or s["color"].lower() == color) and (not under or s["price"] < int(under))]


def card(s, x, y, size=""):
    same = [t for t in SHOES.values() if t["name"] == s["name"]]
    dots = "".join(at(18 + 27 * k, 405, "", f"background:{COLORS[t['color']]}", "dot") for k, t in enumerate(sorted(same, key=lambda t: t["color"] != s["color"])))
    price = f'<span class="{"now" if s["old"] else ""}" style="font-weight:700">${s["price"]}</span>' + (f"<s>${s['old']}</s>" if s["old"] else "")
    return at(x, y, (at(14, 14, "Sale", "background:#ffe2ad;width:58px;height:28px;line-height:26px", "pill") if s["old"] else "") + shoe_svg(s, css="position:absolute;left:22px;top:110px;width:268px")
              + f'<h3 class="a">{escape(s["name"])}</h3>' + at(16, 350, s["color"], "", "", "p") + at(16, 375, price, "", "", "p") + dots, "", "card", "a", f'href="/products/{s["handle"]}{"?size=" + size if size else ""}"')


def search(q):
    words, size, color, under, is_open = (q.get(k, [""])[0] for k in ("q", "size", "color", "under", "open"))
    link = lambda **new: "/search?" + urlencode({k: v for k, v in (dict(q=words, size=size, color=color, under=under, open=is_open) | new).items() if v})
    found = find(words, size, color, under)
    body = [at(366, 152, escape(words) or '<span style="color:#6e7c86">What are you looking for?</span>', "width:700px;height:41px;border-bottom:2px solid #1c262e;font-size:22.5px;line-height:39px;padding-left:15px") + LENS.format(x=1036, y=162, c="#1c262e")]
    if not words:
        return page("Search · Shop Shoes", "".join(body) + "".join(card(s, 88 + 323 * (k % 4), 240 + 460 * (k // 4)) for k, s in enumerate(list(SHOES.values())[12:20])))
    shown = find(words, "", "", "") if is_open else found
    body.append(at(528, 212, f"We found {len(shown)} shoes for this search", "width:400px;text-align:center;font-size:17px"))
    icon = '<svg class="a" style="left:14px;top:14px" width="36" height="36"><circle cx="18" cy="18" r="16.5" fill="none" stroke="#1c262e" stroke-width="1.6"/><path d="M10 14h16M10 22h16M15 11v6M21 19v6" stroke="#1c262e" stroke-width="1.8"/></svg>'
    chips = [(s, x, w) for s, on, x, w in ((size, size, 124, 60), (color.title(), color, 194, 86), (f"Under ${under}", under, 290, 118)) if on]
    tags = "".join(at(x, 16, f"{s} &nbsp;×", f"width:{w}px", "pill") for s, x, w in chips)
    body.append(at(88, 268, icon + at(58, 20, "Filter", "font-size:16px;font-weight:600", "", "a", f'href="{link(open=1)}"') + tags + at(1130, 16, "Best match", "width:130px", "pill"), "width:1280px;height:64px;background:#d9e5df;border-radius:32px"))
    body += [card(s, 88 + 323 * (k % 4), 340 + 458 * (k // 4), size) for k, s in enumerate(shown[:12])]
    if is_open:
        box = [at(24, 20, "✕ &nbsp;Close", "font-size:16px;font-weight:600"), at(1130, 16, "Show shoes", "width:134px", "pill on", "a", f'href="{link(open="")}"'), tags]
        for x, title in ((24, "Size"), (280, "Color"), (536, "Price"), (792, "Style")):
            box.append(at(x, 86, title, "font-size:17px;font-weight:700"))
        for k, s in enumerate(SIZES["Women"]):
            box.append(at(24 + 53 * (k % 4), 148 + 54 * (k // 4), s, "", "sz" + (" on" if s == size else ""), "a", f'href="{link(size=s)}"'))
        for k, (name, value) in enumerate(COLORS.items()):
            on = name.lower() == color
            box.append(at(280, 124 + 38 * k, at(0, 3, "✓" if on else "", f"background:{value};width:22px;height:22px;color:#fff;font-size:12px;line-height:18px;text-align:center", "dot") + at(34, 0, name, "font-weight:700" if on else ""), "width:160px", "opt", "a", f'href="{link(color=name.lower())}"'))
        for k, (name, value) in enumerate((("Under $75", "75"), ("Under $100", "100"), ("Under $150", "150"))):
            on = value == under
            box.append(at(536, 121 + 38 * k, at(0, 5, "✓" if on else "", f"width:18px;height:18px;border:1.6px solid #1c262e;border-radius:4px;font-size:12px;line-height:15px;text-align:center;{'background:#0f3b45;color:#fff' if on else ''}") + at(32, 0, name, "font-weight:700" if on else ""), "width:160px", "opt", "a", f'href="{link(under=value)}"'))
        for k, name in enumerate(("Runner", "Flat", "Slide", "Loafer", "High top")):
            box.append(at(792, 121 + 38 * k, at(0, 5, "", "width:18px;height:18px;border:1.6px solid #8a959d;border-radius:4px") + at(32, 0, name, "width:120px"), "width:160px", "opt"))
        body.append('<div class="a" style="left:0;top:110px;width:1456px;height:1070px;background:rgba(236,233,226,.72);backdrop-filter:blur(5px)"></div>' + at(88, 268, "".join(box), "width:1280px;height:560px;background:#fff;border-radius:24px;box-shadow:0 14px 40px rgba(0,0,0,.2)"))
    return page("Search · Shop Shoes", "".join(body))


def product(shoe, size):
    picked, gone = size in shoe["sizes"], size in shoe["sizes"] and size not in shoe["left"]
    price = f'<span class="now">${shoe["price"]}</span>' + (f'<s>${shoe["old"]}</s><span style="font-size:15px" class="now"> &nbsp;Sale</span>' if shoe["old"] else "")
    same = sorted((s for s in SHOES.values() if s["name"] == shoe["name"]), key=lambda s: s["color"] != shoe["color"])
    box = [at(33, 27, escape(shoe["name"]), "font-size:32px;font-weight:700;white-space:nowrap", "", "h1"), at(33, 76, "Made up for this lesson", "font-size:15px;color:#6e7c86"), at(33, 113, price, "font-size:20px"),
           at(33, 184, f"Color: <b>{shoe['color']}</b>", "font-size:16px")] + [at(34 + 38 * k, 216, "", f"background:{COLORS[s['color']]};width:27px;height:27px", "dot") for k, s in enumerate(same)] + [at(33, 266, "Women’s sizes" if shoe["who"] == "Women" else "Men’s sizes", "font-size:16px;font-weight:700")]
    box += [at(32 + 71 * k, 303, s, "width:63px;height:44px;line-height:41px", "sz" + (" on" if s == size else "") + ("" if s in shoe["left"] else " off"), "a", f'href="?size={s}"') for k, s in enumerate(shoe["sizes"])]
    box.append(at(33, 362, "A practice shoe. It fits everyone who is learning.", "font-size:14px;color:#6e7c86"))
    if gone:
        box.append(at(33, 433, "Out of stock", "width:488px;text-align:center;color:#b3261e;font-size:16px;font-weight:600;line-height:24px"))
    box.append(at(32, 462 if gone else 437, "Tell me when it’s back" if gone else "Add to cart" if picked else "Select A Size", "width:490px;height:52px;border-radius:26px;text-align:center;line-height:48px;font-size:16px;font-weight:700;font-family:inherit;color:inherit;" + ("background:#fff;border:2px solid #1c262e" if gone else "border:0;background:#0f3b45;color:#fff" if picked else "border:0;background:#dfe5e8;color:#5d6a73"), "", "button"))
    body = at(20, 108, f"Home / {shoe['who']}", "font-size:14px") + at(20, 132, at(18, 18, "Sale", "background:#ffe2ad;width:58px;height:28px;line-height:26px", "pill") * bool(shoe["old"]) + shoe_svg(shoe, 8720, "position:absolute;left:44px;top:40px;width:764px"), "width:846px;height:470px;background:#e3e9e4;border-radius:24px")
    body += "".join(at(20 + 429 * k, 618, shoe_svg(shoe, 1500, f"width:300px;margin:60px 58px;transform:{turn}"), "width:417px;height:300px;background:#e3e9e4;border-radius:24px;overflow:hidden") for k, turn in enumerate(("scaleX(-1)", "rotate(-14deg)")))
    return page(shoe["name"], body + at(883, 132, "".join(box), "width:553px;height:572px;background:#fff;border-radius:24px"))


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        url = urlsplit(self.path)
        q, name = parse_qs(url.query), url.path.removeprefix("/products/")
        status, kind = 200, "text/html"
        if url.path == "/":
            body = home()
        elif url.path == "/search":
            body = search(q)
        elif url.path.startswith("/products/") and name.removesuffix(".js") in SHOES:
            shoe = SHOES[name.removesuffix(".js")]
            body, kind = (json.dumps(data(shoe), separators=(",", ":")), "text/javascript") if name.endswith(".js") else (product(shoe, q.get("size", [""])[0]), kind)
        else:
            status, body = 404, page("Nothing here", at(0, 300, "404. Nothing at this address.", "width:1456px;text-align:center;font-size:40px;font-weight:700"))
        body = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


class Server6(ThreadingHTTPServer):
    address_family = socket.AF_INET6


def serve(port=8080):
    """Only this computer can open it. localhost has two addresses, and answering at both keeps Python quick on Windows."""
    try:
        threading.Thread(target=Server6(("::1", port), Handler).serve_forever, daemon=True).start()
    except OSError:
        pass  # this computer only uses the other one
    ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()


if __name__ == "__main__":
    print("Shop Shoes, the practice store: http://localhost:8080  (press Ctrl+C to stop)")
    try:
        serve()
    except KeyboardInterrupt:
        pass
