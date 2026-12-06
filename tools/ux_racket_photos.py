"""Schläger-Fotos vereinheitlichen (Guti 6.12.2026: «alle sehen etwas anders aus, andere Grösse, anderer Hintergrund»).

Für jedes Foto in images/rackets/hd/ (Quelle, beste Auflösung):
- Hintergrund rein weiss (heller, grauer/beiger Grund, der vom Rand her zusammenhängt, wird weiss)
- Frontansicht: Schlägerkopf immer gleich breit (46 % der Bildbreite), Kopf oben auf 9 %, waagrecht mittig.
  Hängt die Schlaufe zu weit runter, wird etwas kleiner skaliert, damit nichts abgeschnitten wird.
- Seitenansicht (schmal): gleiche Höhe wie eine Frontansicht ohne Schlaufe
- Detailbilder (Motiv berührt den Rand), liegende Schläger und dunkle Hintergründe bleiben, wie sie sind.
Schreibt hd/<name>.jpg (gleiche Grösse wie vorher), <name>.jpg in 1000 px, bei Ansicht 1 auch das Shop-Bild <slug>.jpg,
und vorhandene .webp-Geschwister neu. Läuft mehrfach ohne Schaden (schon passende Bilder werden übersprungen).

Aufruf aus dem Repo-Hauptordner:  python3 tools/ux_racket_photos.py [--dry]
"""
import glob, os, re, sys
from PIL import Image, ImageChops, ImageDraw, ImageFilter

D = os.environ.get('RACKET_DIR', 'images/rackets/')
HEAD_W, TOP, BOTTOM_MAX, SIDE_H = 0.46, 0.09, 0.965, 0.80


def backdrop_min(im):
    """Hellster Kanal-Tiefstwert in einer Zeile ganz oben (1 %), mittig: 255 = weisser Grund, ~237 = beiger Kasten."""
    w, h = im.size
    return min(min(im.getpixel((x, int(h * 0.01)))) for x in range(int(w * .35), int(w * .65), 5))


def bg_mask(im):
    """255 = Hintergrund (heller, wenig gesättigter Bereich, der mit dem Rand verbunden ist).
    Bei weissem Grund streng (nur fast reines Weiss), sonst verschwinden weisse Rahmenteile (Guti 6.12.: Defy White).
    Nur bei farbigem Grund (beiger Kasten) auch hellgraue/beige Töne."""
    thr = 250 if backdrop_min(im) >= 248 else 222
    r, g, b = im.split()
    mn = ImageChops.darker(ImageChops.darker(r, g), b)
    light = Image.eval(mn, lambda v: 255 if v >= thr else 0)
    lowsat = Image.eval(im.convert('HSV').split()[1], lambda v: 255 if v < 40 else 0)
    m = ImageChops.multiply(light, lowsat)
    w, h = m.size
    for xy in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)]:
        if m.getpixel(xy) == 255:
            ImageDraw.floodfill(m, xy, 128, thresh=0)
    return Image.eval(m, lambda v: 255 if v == 128 else 0)


def analyse(im):
    w, h = im.size
    corners = [im.getpixel(p) for p in [(2, 2), (w - 3, 2), (2, h - 3), (w - 3, h - 3)]]
    if min(min(c) for c in corners) < 200:
        return None, 'dunkler Hintergrund'
    bg = bg_mask(im)
    # Vordergrund: kein Hintergrund und nicht fast weiss (weisse Rahmen mit grauem Rand bleiben drin)
    fg = ImageChops.invert(bg)
    bb = fg.getbbox()
    if not bb:
        return None, 'leer'
    x0, y0, x1, y1 = bb
    e = max(3, w // 300)
    if x0 <= e or y0 <= e or x1 >= w - e or (y1 >= h - e and (y1 - y0) < h * 0.9):   # unten darf die Schlaufe den Rand berühren
        return None, 'Detailbild'
    bw, bh = x1 - x0, y1 - y0
    if bw > bh * 0.9:
        return None, 'liegend'
    side = bw < bh * 0.3
    # Kopfbreite: breiteste Zeile im oberen Teil (Kopf), ohne Schlaufe/Griff
    px = fg.load()
    head_w, head_c = 0, (x0 + x1) / 2
    if not side:
        for y in range(y0, y0 + int(bh * 0.55), max(1, bh // 200)):
            xs = [x for x in range(x0, x1, 2) if px[x, y]]
            if xs and xs[-1] - xs[0] > head_w:
                head_w, head_c = xs[-1] - xs[0], (xs[-1] + xs[0]) / 2
    return dict(bg=bg, bb=bb, side=side, head_w=head_w, head_c=head_c), None


def normalise(im, a):
    w, h = im.size
    x0, y0, x1, y1 = a['bb']
    if a['side']:
        s = SIDE_H * h / (y1 - y0)
        cx = (x0 + x1) / 2
    else:
        s = HEAD_W * w / a['head_w']
        if TOP * h + (y1 - y0) * s > BOTTOM_MAX * h:
            s = (BOTTOM_MAX - TOP) * h / (y1 - y0)
        cx = a['head_c']
    # Hintergrund weiss machen (auch Ränder des alten beigen Grunds)
    white = Image.new('RGB', im.size, (255, 255, 255))
    soft = a['bg'].filter(ImageFilter.MaxFilter(3))
    clean = Image.composite(white, im, soft)
    nw, nh = round(w * s), round(h * s)
    big = clean.resize((nw, nh), Image.LANCZOS)
    out = Image.new('RGB', (w, h), (255, 255, 255))
    ox = round(w / 2 - cx * s)
    oy = round(TOP * h - y0 * s)
    out.paste(big, (ox, oy))
    # was beim Verschieben ausserhalb des alten Bildes lag, ist schon weiss (Canvas)
    return out, s, ox, oy


def main(dry=False):
    done, skipped = [], []
    for src in sorted(glob.glob(D + 'hd/*.jpg')):
        name = os.path.basename(src)[:-4]          # z. B. wilson-defy-pro-1
        im = Image.open(src).convert('RGB')
        a, why = analyse(im)
        if not a:
            skipped.append((name, why)); continue
        out, s, ox, oy = normalise(im, a)
        w = im.size[0]
        if abs(s - 1) < 0.07 and abs(ox) <= w * 0.01 and abs(oy) <= w * 0.01:   # schon vereinheitlicht: nicht nochmals skalieren (Gegenleser G7)
            skipped.append((name, 'passt schon')); continue
        done.append((name, round(s, 2)))
        if dry:
            continue
        out.save(src, quality=90, optimize=True, progressive=True)
        small = out.resize((1000, 1000), Image.LANCZOS)
        targets = [D + name + '.jpg']
        if name.endswith('-1'):
            targets.append(D + name[:-2] + '.jpg')   # Shop-Bild = Ansicht 1
        for t in targets:
            small.save(t, quality=88, optimize=True, progressive=True)
        for jpg, img in [(src, out)] + [(t, small) for t in targets]:
            wp = jpg[:-4] + '.webp'
            if os.path.exists(wp):
                img.save(wp, quality=82)
    print('angepasst:', len(done))
    for n, s in done: print('  ', n, 'x' + str(s))
    print('unverändert:', len(skipped))
    for n, why in skipped: print('  ', n, '-', why)


if __name__ == '__main__':
    main('--dry' in sys.argv)
