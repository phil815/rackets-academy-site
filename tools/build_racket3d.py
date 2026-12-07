"""Baut aus dem Frontfoto eines Schlägers ein 3D-Modell (Umriss + Löcher + Dicke) fürs Web.
Aufruf: python build_racket3d.py <front.jpg> <out_dir> <slug> [<rueckseite.jpg>]
Ergebnis: <slug>.json (Netz, base64) und <slug>.webp (Textur 1024 px).
Mit Rückseitenfoto (Schläger hinten anders gestaltet, z. B. Viper Lebron): Textur 2048 x 1024,
links Vorderseite, rechts Rückseite; ohne bleibt die Rückseite die gespiegelte Vorderseite."""
import sys, json, base64, math
import numpy as np, cv2
from scipy import ndimage
import mapbox_earcut as earcut

src, out_dir, slug = sys.argv[1:4]
back_src = sys.argv[4] if len(sys.argv) > 4 else None
img = cv2.imread(src)                       # BGR
H, W = img.shape[:2]
S = W / 2000.0                              # Pixelmasse unten gelten für 2000 px

# ---------- Maske ----------
bg = (img.min(axis=2) > 243).astype(np.uint8)
n, lab = cv2.connectedComponents(bg, connectivity=4)
border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
outside = np.isin(lab, list(border)).astype(np.uint8)
solid = 1 - outside
k = lambda d: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(d * S) | 1, int(d * S) | 1))
solid = cv2.morphologyEx(solid, cv2.MORPH_CLOSE, k(61))      # weisse Schrift am Rand schliessen
solid = cv2.morphologyEx(solid, cv2.MORPH_OPEN, k(9))
# Handschlaufe weg (Guti 6.12.2026: Ränder sauber): Länge aus der Kopfbreite (Padel ca. 26 x 46 cm, Fotos 1.73-1.77),
# alles darunter weg; im Griffbereich pro Zeile nur das Stück behalten, das die Mittelachse trifft.
ys, xs = np.nonzero(solid)
ty, by = ys.min(), ys.max()
rows = [(y, np.nonzero(solid[y])[0]) for y in range(ty, ty + int((by - ty) * 0.5), 3)]
hy, hx = max(((y, r) for y, r in rows if len(r)), key=lambda t: t[1].max() - t[1].min())
head_w = hx.max() - hx.min(); axis = int((hx.max() + hx.min()) / 2)
cut = min(by, int(ty + 1.80 * head_w))
solid[cut + 1:] = 0
gh = int(0.11 * head_w)                        # halbe Griffbreite mit Rand (Griff ca. 4 cm bei 26 cm Kopf)
g0 = int(ty + 1.27 * head_w)                    # ab hier nur noch Griff
# Achse pro Zeile: Fotos sind oft leicht schräg, darum Gerade durch Kopfmitte und Griffmitte (Gegenleser 6.12.: Griff links zu schmal)
def run_mid(y, a):
    r = solid[y]; a = int(np.clip(a, 0, W - 1))
    if not r[a]:
        xs_ = np.nonzero(r[max(0, a - gh):a + gh + 1])[0]
        if not len(xs_): return None
        a = max(0, a - gh) + xs_[np.argmin(abs(xs_ + max(0, a - gh) - a))]
    l = a; rr = a
    while l > 0 and r[l - 1]: l -= 1
    while rr < W - 1 and r[rr + 1]: rr += 1
    return (l + rr) / 2 if rr - l <= 2.6 * gh else None   # breiter = Schlaufe hängt dran, nicht verwenden
gm = [m for m in (run_mid(y, axis) for y in range(int(ty + 1.30 * head_w), int(ty + 1.45 * head_w), 4)) if m is not None]
gy = ty + 1.375 * head_w
gx = float(np.median(gm)) if gm else float(axis)
def ax(y): return int(round(axis + (gx - axis) * (y - hy) / (gy - hy)))
for y in range(g0, cut + 1):
    a = ax(y); solid[y, :max(0, a - gh)] = 0; solid[y, a + gh + 1:] = 0
for y in range(int(ty + 0.9 * head_w), cut + 1):  # Schläger ist symmetrisch, die Schlaufe hängt nur auf einer Seite
    xs_ = np.nonzero(solid[y])[0]
    if not len(xs_): continue
    a = ax(y); half = min(a - xs_.min(), xs_.max() - a)
    if half < 0: solid[y] = 0; continue
    solid[y, :a - half] = 0; solid[y, a + half + 1:] = 0
solid = cv2.morphologyEx(solid, cv2.MORPH_OPEN, k(9))
cs, _ = cv2.findContours(solid, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
outer_px = max(cs, key=cv2.contourArea)[:, 0, :].astype(np.float64)
fill = np.zeros((H, W), np.uint8); cv2.drawContours(fill, [outer_px.astype(np.int32)], -1, 1, -1)

# ---------- Löcher ----------
inner = cv2.erode(fill, k(31))
mn = img.min(axis=2)
def find_cand(thr):
    c = cv2.morphologyEx(((mn > thr) & (inner > 0)).astype(np.uint8), cv2.MORPH_OPEN, k(7))
    return c, cv2.findContours(c, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0]
def circ_of(c):
    a = cv2.contourArea(c); p = cv2.arcLength(c, True)
    return a, (4 * math.pi * a / (p * p) if p else 0)
# Helligkeit in den Löchern messen (Fotohintergrund): weisse Rahmenteile (ca. 242) dürfen nicht mit Herzöffnungen (255)
# verschmelzen (Gegenleser 6.12.: offenes Herz bei Counter/Air zu, Löcher fehlten). Grund weiss -> Schwelle knapp darunter.
# Löcher im Foto meist reinweiss; bei manchen Fotos hellgrau (Wilson Defy: ca. 236) -> dann tiefer suchen
for thr0 in (232, 220, 208):
    cand, hs = find_cand(thr0)
    lv = [float(np.median(mn[cv2.drawContours(np.zeros((H, W), np.uint8), [c], -1, 1, -1) > 0])) for c in hs
          if circ_of(c)[1] > 0.68 and 500 * S * S < circ_of(c)[0] < 9000 * S * S]
    if len(lv) >= 5: break
thr_hi = max(thr0, int(np.median(lv)) - 8) if lv else thr0
# Herzöffnungen: bei reinweissem Fotogrund nur fast reines Weiss (weisse Rahmen liegen bei 242-250, Viper Technical)
thr_t = 251 if lv and np.median(lv) >= 253 else thr_hi
cand_hi, hs_hi = find_cand(thr_hi)
cand_t, hs_t = find_cand(thr_t) if thr_t != thr_hi else (cand_hi, [])
x0, y0, bw, bh = cv2.boundingRect(outer_px.astype(np.int32))
holes = []                                   # Liste von Punktlisten (Pixel)
rr = [math.sqrt(circ_of(c)[0] / math.pi) * 1.04 for c in hs if circ_of(c)[1] > 0.68 and 500 * S * S < circ_of(c)[0] < 9000 * S * S]
r_med = float(np.median(rr)) if rr else 0
def ring(cx, cy, r, N=14): return np.array([[cx + r * math.cos(2 * math.pi * i / N), cy + r * math.sin(2 * math.pi * i / N)] for i in range(N)])
def blob_med(c): return float(np.median(mn[cv2.drawContours(np.zeros((H, W), np.uint8), [c], -1, 1, -1) > 0]))
edge_d = cv2.distanceTransform(fill, cv2.DIST_L2, 5)
for c in hs:                                 # runde Löcher (Schwelle 232), nur in der Schlagfläche
    a, circ = circ_of(c)
    if a < 120 * S * S: continue
    (cx, cy), r = cv2.minEnclosingCircle(c)
    if cy > ty + 1.1 * head_w: continue      # Hals/Griff: helle Spiegelung, kein Loch (Defy White)
    if circ > 0.68 and 500 * S * S <= a < 9000 * S * S:      # rundes Loch -> sauberer Kreis
        holes.append(('c', ring(cx, cy, math.sqrt(a / math.pi) * 1.04)))
    elif r_med and 0.75 * r_med <= r <= 1.3 * r_med and a / (math.pi * r * r) > 0.6:
        # fast rundes Loch, Rand leicht angefressen (Viper Technical: Loch am Silberstreifen)
        holes.append(('c', ring(cx, cy, min(r, 1.1 * r_med))))
    elif (r_med and 0.7 * r_med <= r <= 1.25 * r_med and a < 9000 * S * S and a / (math.pi * r * r) > 0.12
          and blob_med(c) >= thr_hi and edge_d[int(cy), int(cx)] >= 1.6 * r_med):   # nicht am Rahmen (Blade: Rahmenkante)
        # schräg fotografiertes Loch am Rand: nur eine Sichel Hintergrund sichtbar -> Kreis in Lochgrösse
        holes.append(('c', ring(cx, cy, r_med)))
# zweiter Durchgang: Loch, das einen hellen Streifen berührt, ist bei 232 mit ihm verschmolzen (Viper Technical).
# Im Fleck einen runden Kern in Lochgrösse suchen, der rundum frei steht (Ring knapp ausserhalb grösstenteils nicht hell).
have = [P.mean(axis=0) for _, P in holes]
if r_med:
    ang = np.linspace(0, 2 * math.pi, 48, endpoint=False)
    for c in hs:
        a, circ = circ_of(c)
        if a < 1.2 * math.pi * r_med ** 2 or (circ > 0.68 and a < 9000 * S * S): continue
        x_, y_, w_, h_ = cv2.boundingRect(c)
        m_ = cv2.drawContours(np.zeros((h_ + 2, w_ + 2), np.uint8), [c - [x_ - 1, y_ - 1]], -1, 1, -1)
        dt = cv2.distanceTransform(m_, cv2.DIST_L2, 5)
        for _ in range(6):
            yy, xx = np.unravel_index(np.argmax(dt), dt.shape)
            if dt[yy, xx] < 0.8 * r_med: break
            dt[max(0, yy - int(1.5 * r_med)):yy + int(1.5 * r_med), max(0, xx - int(1.5 * r_med)):xx + int(1.5 * r_med)] = 0
            cx, cy = xx + x_ - 1, yy + y_ - 1
            if dt.shape and cy > ty + 1.1 * head_w: continue
            ring_in = [m_[int(np.clip(yy + 1.4 * r_med * math.sin(t), 0, h_ + 1)), int(np.clip(xx + 1.4 * r_med * math.cos(t), 0, w_ + 1))] for t in ang]
            if np.mean(ring_in) > 0.35: continue
            if all(math.hypot(cx - hx_, cy - hy_) > 1.5 * r_med for hx_, hy_ in have):
                holes.append(('c', ring(cx, cy, r_med))); have.append(np.array([cx, cy]))
# dritter Durchgang: Loch in weisser Fläche (Blade LS Rosa: Loch im weissen W) trennt sich erst auf reinem Weiss
for c in (list(hs_hi) + list(hs_t)) if r_med else []:
    a, circ = circ_of(c)
    (cx, cy), r = cv2.minEnclosingCircle(c)
    if cy > ty + 1.1 * head_w: continue
    if circ > 0.68 and 500 * S * S <= a < 9000 * S * S: rad = math.sqrt(a / math.pi) * 1.04
    elif 0.75 * r_med <= r <= 1.3 * r_med and a / (math.pi * r * r) > 0.6: rad = min(r, 1.1 * r_med)
    else: continue
    if all(math.hypot(cx - hx_, cy - hy_) > 1.5 * r_med for hx_, hy_ in have):
        holes.append(('c', ring(cx, cy, rad))); have.append(np.array([cx, cy]))
def t_ok(c, amin):
    a, circ = circ_of(c)
    solid_r = a / max(cv2.contourArea(cv2.convexHull(c)), 1)
    # schmale, längliche Schlitze (Endure) sind wenig rund, aber glatt und gefüllt (Gegenleser 6.12.)
    return a > amin and (circ > 0.3 or (circ > 0.12 and solid_r > 0.8)) and not (circ > 0.68 and a < 9000 * S * S)
t_list = [c for c in hs_hi if t_ok(c, 2000 * S * S)]
# zweiter Durchgang auf reinem Weiss: Öffnungen, die bei thr_hi mit weissem Rahmen verschmolzen sind (Viper Technical)
for c in hs_t:
    if not t_ok(c, 1000 * S * S): continue
    (cx, cy), _ = cv2.minEnclosingCircle(c)
    if any(cv2.pointPolygonTest(q, (float(cx), float(cy)), False) >= 0 for q in t_list): continue
    t_list.append(c)
# Herzöffnungen sind spiegelgleich zur Achse (mittig oder als Paar). Ein heller Steg auf nur einer Seite ist keine
# Öffnung (Gegenleser 6.12., Viper Counter: Steg links 0.22, echte Öffnungen aller Modelle 0.83-1.0)
cand_ht = (cand_hi | cand_t) > 0
def sym_of(c):
    ys_, xs_ = np.nonzero(cv2.drawContours(np.zeros((H, W), np.uint8), [c], -1, 1, -1))
    mx = np.array([2 * ax(y) - x for y, x in zip(ys_, xs_)]); ok = (mx >= 0) & (mx < W)
    return float(cand_ht[ys_[ok], mx[ok]].mean()) if ok.any() else 0.0
rej_t = [c for c in t_list if sym_of(c) < 0.6]   # verworfene Stege: in der Textur nicht als Loch auffüllen (Gegenleser 7.12. G1)
t_list = [c for c in t_list if sym_of(c) >= 0.6]
# kleine Öffnungen im Herz (Siux Fenix: Seitendreiecke): nur wenn glatt gefüllt und deutlich spiegelgleich
for c in hs_hi:
    a, circ = circ_of(c)
    (cx, cy), _ = cv2.minEnclosingCircle(c)
    if cy < ty + 0.95 * head_w or circ <= 0.12 or (circ > 0.68 and a < 9000 * S * S): continue
    if any(c is q for q in t_list): continue
    if any(cv2.pointPolygonTest(q, (float(cx), float(cy)), False) >= 0 for q in t_list): continue
    sol = a / max(cv2.contourArea(cv2.convexHull(c)), 1)
    if a > 1000 * S * S and sol > 0.8 and sym_of(c) >= 0.75:
        t_list.append(c)
for c in t_list:                             # Öffnungen im Herz
    holes.append(('t', c[:, 0, :].astype(np.float64)))
# Kreise, die in einer Herzöffnung liegen oder sie berühren, sind keine eigenen Löcher
tc = [P.astype(np.float32).reshape(-1, 1, 2) for t, P in holes if t == 't']
holes = [(t, P) for t, P in holes if t == 't' or all(
    cv2.pointPolygonTest(q, (float(P[:, 0].mean()), float(P[:, 1].mean())), True) < -1.2 * max(r_med, 1) for q in tc)]
cand = cand_hi | cand_t | cv2.drawContours(np.zeros((H, W), np.uint8), [c for c in hs if circ_of(c)[0] < 9000 * S * S], -1, 1, -1)
cand &= 1 - cv2.drawContours(np.zeros((H, W), np.uint8), rej_t, -1, 1, -1)

def smooth_closed(P, n_out, sigma):
    """Geschlossene Kurve gleichmässig abtasten und glätten."""
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.r_[P, P[:1]], axis=0), axis=1))]
    t = np.linspace(0, d[-1], n_out * 8, endpoint=False)
    Q = np.c_[np.interp(t, d, np.r_[P[:, 0], P[0, 0]]), np.interp(t, d, np.r_[P[:, 1], P[0, 1]])]
    Q = ndimage.gaussian_filter1d(Q, sigma * 8, axis=0, mode='wrap')
    return Q[::8]

def ccw(P):                                  # in Bildkoordinaten (y nach unten) -> wir drehen y später um
    a = 0.5 * np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1])
    return a

outer = smooth_closed(outer_px, 220, 1.2)
loops = [('o', outer)] + [(t, P if t == 'c' else smooth_closed(P, 28, 0.8)) for t, P in holes]

# ---------- Masse ----------
LEN_MM = 455.0
px_mm = bh / LEN_MM
half_t = 19.0 * px_mm                        # 38 mm dick
cx_axis = x0 + bw / 2.0
# Griff: unterste ~27 % der Länge
grip_top = y0 + bh * 0.76

def to_model(P):                             # Pixel -> Modell (y nach oben, Mitte = Schlägermitte), Einheit: Pixel
    return np.c_[P[:, 0] - cx_axis, (y0 + bh / 2.0) - P[:, 1]]

def loop_normals(P, outward_sign):
    T = np.roll(P, -1, axis=0) - np.roll(P, 1, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9
    N = np.c_[T[:, 1], -T[:, 0]]             # rechts der Laufrichtung
    return N * outward_sign

V = []; I = []                               # Vertex: x,y,z, nx,ny,nz, u,v, shade
def add(x, y, z, nx, ny, nz, shade):
    V.append((x, y, z, nx, ny, nz, x, y, shade)); return len(V) - 1

face_rings = []                              # für earcut: eingerückte Konturen
for typ, Ppx in loops:
    P = to_model(Ppx)
    area = ccw(P)
    if typ == 'o':
        if area < 0: P = P[::-1]; Ppx = Ppx[::-1]
        N = loop_normals(P, 1.0)             # aus dem Material heraus
        yy = Ppx[:, 1]
        g = np.clip((yy - (grip_top - 30 * S)) / (60 * S), 0, 1)       # 0 Kopf .. 1 Griff
        b = (8.0 + g * 8.5) * px_mm
        # Öffnung nah am Rand (Siux Pegasus: Seitenschlitze 10-16 px vom Rand): Rundung dort schmaler, sonst deckt sie die Öffnung zu
        hp = [Q for t_, Q in loops if t_ != 'o']
        if hp:
            dmin = cv2.distanceTransform((1 - cv2.drawContours(np.zeros((H, W), np.uint8),
                   [Q.astype(np.int32).reshape(-1, 1, 2) for Q in hp], -1, 1, -1)).astype(np.uint8), cv2.DIST_L2, 5)
            d = dmin[np.clip(Ppx[:, 1].astype(int), 0, H - 1), np.clip(Ppx[:, 0].astype(int), 0, W - 1)]
            if (d < b).any():                    # nur wo die Rundung die Öffnung wirklich erreicht
                bc = np.where(d < 2.5 * b, np.minimum(b, 0.4 * d), b)
                b = ndimage.minimum_filter1d(bc, 9, mode='wrap')
        steps = [0.0, 0.25, 0.5, 0.75, 1.0]
        shade = 0.92
    else:
        if area > 0: P = P[::-1]
        N = loop_normals(P, 1.0)             # zeigt ins Loch (aus dem Material)
        b = np.full(len(P), 2.2 * px_mm)
        steps = [0.0, 1.0]
        shade = 0.5
    m = len(P)
    rings = []
    for s in steps:                          # s=0 Kante der Fläche, s=1 Wand
        a = s * math.pi / 2
        off = b * (1 - math.sin(a))          # nach innen
        z = half_t - b * (1 - math.cos(a))
        idx = []
        for j in range(m):
            sh = 1.0 + (shade - 1.0) * s
            idx.append(add(P[j, 0] - N[j, 0] * off[j], P[j, 1] - N[j, 1] * off[j], z[j] if hasattr(z, '__len__') else z,
                           N[j, 0] * math.sin(a), N[j, 1] * math.sin(a), math.cos(a), sh))
        rings.append(idx)
    idx = [add(P[j, 0], P[j, 1], 0.0, N[j, 0], N[j, 1], 0.0, shade) for j in range(m)]   # Wandmitte
    rings.append(idx)
    for r0, r1 in zip(rings[:-1], rings[1:]):
        for j in range(m):
            j2 = (j + 1) % m
            I += [(r0[j], r1[j], r1[j2]), (r0[j], r1[j2], r0[j2])]
    face_rings.append(rings[0])

pts = np.array([[V[i][0], V[i][1]] for r in face_rings for i in r], dtype=np.float64)
ends = np.cumsum([len(r) for r in face_rings]).astype(np.uint32)
tri = earcut.triangulate_float64(pts, ends).reshape(-1, 3)
flat = [i for r in face_rings for i in r]
for a, b_, c in tri:
    I.append((flat[a], flat[b_], flat[c]))

V = np.array(V, dtype=np.float64); I = np.array(I, dtype=np.int64)
# Wicklung prüfen: Vorderseite soll von +z aus gegen den Uhrzeigersinn sein
def fix_winding(V, I):
    p = V[:, :3]; nrm = V[:, 3:6]
    fn = np.cross(p[I[:, 1]] - p[I[:, 0]], p[I[:, 2]] - p[I[:, 0]])
    avg = nrm[I[:, 0]] + nrm[I[:, 1]] + nrm[I[:, 2]]
    flip = (fn * avg).sum(axis=1) < 0
    I[flip] = I[flip][:, ::-1]
    return I
I = fix_winding(V, I)

# Rückseite: gespiegelt in z, Textur in x gespiegelt (Aufdruck hinten lesbar wie vorne)
nV = len(V)
Vb = V.copy(); Vb[:, 2] *= -1; Vb[:, 5] *= -1; Vb[:, 6] *= -1
Ib = I[:, ::-1] + nV
V = np.r_[V, Vb]; I = np.r_[I, Ib]

# UV: Modell-xy -> Bild
u = (V[:, 6] + cx_axis) / W
v = ((y0 + bh / 2.0) - V[:, 7]) / H
scale = bh / 2.0                              # Modell auf [-1,1] in der Länge
pos = np.clip(np.round(V[:, :3] / scale * 32767), -32767, 32767).astype('<i2')
nrm = V[:, 3:6] / (np.linalg.norm(V[:, 3:6], axis=1, keepdims=True) + 1e-9)
nb = np.c_[np.round(nrm * 127), np.round(V[:, 8] * 127)].astype('i1')
if back_src:                                 # Atlas: Vorderseite links, Rückseite rechts (Rückseitenfoto liegt gespiegelt auf dem Frontfoto)
    u = u / 2.0
    u[nV:] = 0.5 + ((-V[nV:, 6] + cx_axis) / W) / 2.0
uv = np.clip(np.round(np.c_[u, v] * 65535), 0, 65535).astype('<u2')
assert len(V) < 65536, len(V)
out = dict(n=int(len(V)), t=int(len(I)),
           p=base64.b64encode(pos.tobytes()).decode(), q=base64.b64encode(nb.tobytes()).decode(),
           u=base64.b64encode(uv.tobytes()).decode(), i=base64.b64encode(I.astype('<u2').tobytes()).decode())
json.dump(out, open(f'{out_dir}/{slug}.json', 'w'), separators=(',', ':'))

# ---------- Textur: Hintergrund und Löcher mit nächster Schlägerfarbe füllen ----------
# nur echte Löcher auffüllen, nicht jede helle Fläche (Gegenleser 7.12. R2: weisser SIUX-Schriftzug zerstört)
holes_m = cv2.drawContours(np.zeros((H, W), np.uint8), [P.astype(np.int32).reshape(-1, 1, 2) for _, P in holes], -1, 1, -1)
keep = cv2.erode(fill, k(17)) & (1 - cv2.dilate(holes_m, k(15)))
band = fill & (1 - cv2.erode(fill, k(75)))                    # Randzone: helle Stellen sind Seitenschrift/Reflexe, nicht die Fläche
# nur wo der Rand selbst dunkel ist; weisse Rahmen, Herzstege und Griffe bleiben weiss (Gegenleser 6.12.: grau verschmiert)
local = cv2.blur(np.where(fill > 0, mn, 0).astype(np.float32), (int(121 * S) | 1,) * 2) / np.maximum(cv2.blur(fill.astype(np.float32), (int(121 * S) | 1,) * 2), 1e-3)
keep &= 1 - (band & (mn > 150) & (local < 120)).astype(np.uint8)
_, (iy, ix) = ndimage.distance_transform_edt(keep == 0, return_indices=True)
tex = img[iy, ix]
tex = cv2.resize(tex, (1024, 1024), interpolation=cv2.INTER_AREA)
if back_src:
    bimg = cv2.flip(cv2.resize(cv2.imread(back_src), (W, H), interpolation=cv2.INTER_AREA), 1)
    def head_mask(im):
        b = (im.min(axis=2) > 243).astype(np.uint8)
        _, lb = cv2.connectedComponents(b, connectivity=4)
        bd = set(np.unique(np.concatenate([lb[0], lb[-1], lb[:, 0], lb[:, -1]]))) - {0}
        sm = cv2.morphologyEx((1 - np.isin(lb, list(bd))).astype(np.uint8), cv2.MORPH_CLOSE, k(61))
        yy, xx = np.nonzero(sm); t_ = yy.min()
        rw = [(y, np.nonzero(sm[y])[0]) for y in range(t_, t_ + int((yy.max() - t_) * 0.5), 3)]
        y_, r_ = max(((y, r) for y, r in rw if len(r)), key=lambda q: q[1].max() - q[1].min())
        w_ = r_.max() - r_.min(); sm[int(t_ + 1.0 * w_):] = 0    # nur Kopf: Griff und Schlaufe hängen verschieden
        return sm, t_, w_, (r_.max() + r_.min()) / 2.0
    mf, tf, wf, af = head_mask(img); mb, tb, wb, ab = head_mask(bimg)
    sc = 4.0                                  # Ausrichtung auf verkleinerten Masken
    small = lambda m: cv2.GaussianBlur(cv2.resize(m.astype(np.float32), (int(W / sc), int(H / sc))), (0, 0), 3)
    s_ = wb / wf
    warp = np.array([[s_, 0, (ab - af * s_) / sc], [0, s_, (tb - tf * s_) / sc]], np.float32)
    _, warp = cv2.findTransformECC(small(mf), small(mb), warp, cv2.MOTION_AFFINE,
                                   (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 200, 1e-6), None, 5)
    warp[:, 2] *= sc
    bal = cv2.warpAffine(bimg, warp, (W, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderValue=(255, 255, 255))
    mbal = cv2.warpAffine(mb, warp, (W, H), flags=cv2.INTER_NEAREST | cv2.WARP_INVERSE_MAP)
    iou = (mf & mbal).sum() / max((mf | mbal).sum(), 1)
    print('rueckseite: Kopf-Deckung', round(float(iou), 3))
    if iou < 0.97:                           # Foto passt nicht sauber (schräg, anderer Ausschnitt): lieber gespiegelte Vorderseite
        sys.exit('Rückseitenfoto deckt den Kopf nicht genug (< 0.97), Modell ohne Rückseitenfoto bauen')
    bmn = bal.min(axis=2)
    # Löcher liegen nach dem Ausrichten übereinander; nur reinweisse Flecken an den Löchern zusätzlich weg, weisse Schrift bleibt
    near = cv2.dilate(holes_m, k(21))          # Löcher vorne/hinten nach Ausrichtung ≤ 3 px versetzt (Lebron)
    keepb = keep & (1 - ((bmn > 245) & (near > 0)).astype(np.uint8))
    _, (iy, ix) = ndimage.distance_transform_edt(keepb == 0, return_indices=True)
    tex = np.hstack([tex, cv2.resize(bal[iy, ix], (1024, 1024), interpolation=cv2.INTER_AREA)])
cv2.imwrite(f'{out_dir}/{slug}.webp', tex, [cv2.IMWRITE_WEBP_QUALITY, 84])

# Kontrolle
dbg = img.copy()
cv2.polylines(dbg, [outer.astype(np.int32)], True, (0, 200, 0), 3)
for t, P in holes: cv2.polylines(dbg, [P.astype(np.int32)], True, (255, 0, 0) if t == 'c' else (0, 0, 255), 3)
cv2.line(dbg, (0, int(grip_top)), (W, int(grip_top)), (0, 160, 255), 2)
cv2.imwrite(f'{out_dir}/{slug}-debug.jpg', cv2.resize(dbg, (1000, 1000)))
print('verts', len(V), 'tris', len(I), 'holes', len(holes), 'round', sum(t == 'c' for t, _ in holes))
