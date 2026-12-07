"""Where the product sits in each shop photo, so the shop can frame it.

The platform's photos come in every shape: square cut-outs on white, but also wide 16:9 shots with the product
small in the middle of a light grey background. Shown "contain" in a square card, the wide ones came out small,
inside a visible grey box. For each photo this measures the background colour and the box around the product;
the shop then zooms the card on that box and lifts a light grey background to white, so every card looks the same.

    fit_for(products, own_dir, own_files) -> {image id or own file name: [x0, y0, x1, y1, aspect, lift]}
        x0..y1   the product box as fractions of the photo (0..1)
        aspect   photo width / height
        lift     brightness factor that turns the background white (1 when it is white already or not plain)

Used by tools/build_shop_pages.py, which writes the result into shop/index.html. A photo added to the platform
later simply has no entry and is shown as before until the next build.
"""
import io
import time
import urllib.request

from PIL import Image

API = "https://cloud.osticlinks.uz/api/v1/public"
HEADERS = {"User-Agent": "ostic-site-build", "Origin": "https://ostic.uz"}
TOL = 9          # how far (per channel) an edge pixel may be from the background colour for a plain background
SUM_TOL = 6      # ... and how far summed over the three channels, for the product box
CELL = 6         # product pixels are grouped in CELL x CELL cells; cells up to REACH cells apart form one part
REACH = 2        # so a faint white product that only shows in pieces still counts as one
KEEP = 0.03      # a part with less than this share of the product pixels (a speck, a corner mark) is left out


def product_box(mask, w, h):
    """Box around the parts of the photo that are product: nearby cells joined, small separate parts dropped."""
    gw, gh = (w + CELL - 1) // CELL, (h + CELL - 1) // CELL
    cells = {}
    for y in range(h):
        for x in range(w):
            if mask[y * w + x]:
                k = (x // CELL, y // CELL)
                c = cells.get(k)
                if c is None:
                    cells[k] = [1, x, y, x, y]
                else:
                    c[0] += 1; c[1] = min(c[1], x); c[2] = min(c[2], y); c[3] = max(c[3], x); c[4] = max(c[4], y)
    total = sum(c[0] for c in cells.values())
    seen, parts = set(), []
    for start in cells:
        if start in seen:
            continue
        seen.add(start)
        stack, part = [start], [0, w, h, -1, -1]
        while stack:
            cx, cy = stack.pop()
            c = cells[(cx, cy)]
            part[0] += c[0]; part[1] = min(part[1], c[1]); part[2] = min(part[2], c[2])
            part[3] = max(part[3], c[3]); part[4] = max(part[4], c[4])
            for dx in range(-REACH, REACH + 1):
                for dy in range(-REACH, REACH + 1):
                    n = (cx + dx, cy + dy)
                    if n in cells and n not in seen:
                        seen.add(n)
                        stack.append(n)
        parts.append(part)
    keep = [q for q in parts if q[0] >= total * KEEP] or parts
    return (min(q[1] for q in keep), min(q[2] for q in keep), max(q[3] for q in keep) + 1, max(q[4] for q in keep) + 1), total


def fetch(product_id, image_id, tries=3):
    url = f"{API}/products/{product_id}/images/{image_id}?size=thumb"
    for n in range(tries):  # the platform sometimes drops a connection: try again before giving up
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS), timeout=60) as r:
                return r.read()
        except OSError:
            if n == tries - 1:
                raise
            time.sleep(1 + n)


def measure(data):
    im = Image.open(io.BytesIO(data))
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA")
        white = Image.new("RGBA", im.size, (255, 255, 255, 255))
        im = Image.alpha_composite(white, im)  # transparent = the card's own background, like white
    im = im.convert("RGB")
    w, h = im.size
    px = im.load()
    edge = ([px[x, 0] for x in range(w)] + [px[x, h - 1] for x in range(w)]
            + [px[0, y] for y in range(h)] + [px[w - 1, y] for y in range(h)])
    bg = tuple(sorted(c[i] for c in edge)[len(edge) // 2] for i in range(3))
    plain = sum(1 for c in edge if max(abs(c[i] - bg[i]) for i in range(3)) <= TOL) / len(edge) > 0.85
    # Summed over the channels, so a white product on a light grey background, which differs from it only by
    # a few levels, still shows. The renders have perfectly flat backgrounds; noise only makes the box larger.
    b = im.tobytes()
    mask = [abs(b[k] - bg[0]) + abs(b[k + 1] - bg[1]) + abs(b[k + 2] - bg[2]) > SUM_TOL for k in range(0, len(b), 3)]
    box, total = product_box(mask, w, h)
    if not plain or total < 20:  # a full-bleed photo (no plain background): frame the whole of it
        box = (0, 0, w, h)
    light = plain and min(bg) >= 225
    lift = round(255 / max(1, min(bg)), 3) if light and min(bg) < 252 else 1
    return [round(box[0] / w, 3), round(box[1] / h, 3), round(box[2] / w, 3), round(box[3] / h, 3), round(w / h, 3), lift]


def fit_for(products, own_dir=None, own_files=()):
    """Boxes for the platform photos of the given products, and for the shop's own files (keyed by file name)."""
    out = {name: measure((own_dir / name).read_bytes()) for name in own_files}
    for p in products:
        for image_id in p.get("images") or []:
            try:
                out[image_id] = measure(fetch(p["id"], image_id))
            except Exception as e:  # one bad photo must not stop the build: it is shown as before
                print("photo skipped:", p["id"], image_id, ascii(e))  # ascii: the Windows console is not UTF-8
    return out
