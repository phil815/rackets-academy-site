"""Baut aus dem Frontfoto eines Schlägers ein 3D-Modell (Umriss + Löcher + Dicke) fürs Web.
Aufruf: python build_racket3d.py <front.jpg> <out_dir> <slug>
Ergebnis: <slug>.json (Netz, base64) und <slug>.webp (Textur 1024 px)."""
import sys, json, base64, math
import numpy as np, cv2
from scipy import ndimage
import mapbox_earcut as earcut

src, out_dir, slug = sys.argv[1:4]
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
gh = int(0.095 * head_w)                       # halbe Griffbreite mit Rand (Griff ca. 4 cm bei 26 cm Kopf)
g0 = int(ty + 1.27 * head_w)                    # ab hier nur noch Griff
solid[g0:, :max(0, axis - gh)] = 0
solid[g0:, axis + gh + 1:] = 0
for y in range(int(ty + 0.9 * head_w), cut + 1):  # Schläger ist symmetrisch, die Schlaufe hängt nur auf einer Seite
    xs_ = np.nonzero(solid[y])[0]
    if not len(xs_): continue
    half = min(axis - xs_.min(), xs_.max() - axis)
    if half < 0: solid[y] = 0; continue
    solid[y, :axis - half] = 0; solid[y, axis + half + 1:] = 0
solid = cv2.morphologyEx(solid, cv2.MORPH_OPEN, k(9))
cs, _ = cv2.findContours(solid, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
outer_px = max(cs, key=cv2.contourArea)[:, 0, :].astype(np.float64)
fill = np.zeros((H, W), np.uint8); cv2.drawContours(fill, [outer_px.astype(np.int32)], -1, 1, -1)

# ---------- Löcher ----------
inner = cv2.erode(fill, k(31))
cand = cv2.morphologyEx(((img.min(axis=2) > 232) & (inner > 0)).astype(np.uint8), cv2.MORPH_OPEN, k(7))
hs, _ = cv2.findContours(cand, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
x0, y0, bw, bh = cv2.boundingRect(outer_px.astype(np.int32))
holes = []                                   # Liste von Punktlisten (Pixel)
for c in hs:
    a = cv2.contourArea(c); p = cv2.arcLength(c, True)
    if a < 500 * S * S or p == 0: continue
    circ = 4 * math.pi * a / (p * p)
    (cx, cy), r = cv2.minEnclosingCircle(c)
    if circ > 0.72 and a < 9000 * S * S:      # rundes Loch -> sauberer Kreis
        r = math.sqrt(a / math.pi) * 1.04
        N = 14
        holes.append(('c', np.array([[cx + r * math.cos(2 * math.pi * i / N), cy + r * math.sin(2 * math.pi * i / N)] for i in range(N)])))
    elif a > 3000 * S * S and circ > 0.3:    # Öffnungen im Herz
        holes.append(('t', c[:, 0, :].astype(np.float64)))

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
uv = np.clip(np.round(np.c_[u, v] * 65535), 0, 65535).astype('<u2')
assert len(V) < 65536, len(V)
out = dict(n=int(len(V)), t=int(len(I)),
           p=base64.b64encode(pos.tobytes()).decode(), q=base64.b64encode(nb.tobytes()).decode(),
           u=base64.b64encode(uv.tobytes()).decode(), i=base64.b64encode(I.astype('<u2').tobytes()).decode())
json.dump(out, open(f'{out_dir}/{slug}.json', 'w'), separators=(',', ':'))

# ---------- Textur: Hintergrund und Löcher mit nächster Schlägerfarbe füllen ----------
keep = cv2.erode(fill, k(17)) & (1 - cv2.dilate(cand, k(9)))
band = fill & (1 - cv2.erode(fill, k(75)))                    # Randzone: helle Stellen sind Seitenschrift/Reflexe, nicht die Fläche
keep &= 1 - (band & (img.min(axis=2) > 150).astype(np.uint8))
_, (iy, ix) = ndimage.distance_transform_edt(keep == 0, return_indices=True)
tex = img[iy, ix]
tex = cv2.resize(tex, (1024, 1024), interpolation=cv2.INTER_AREA)
cv2.imwrite(f'{out_dir}/{slug}.webp', tex, [cv2.IMWRITE_WEBP_QUALITY, 84])

# Kontrolle
dbg = img.copy()
cv2.polylines(dbg, [outer.astype(np.int32)], True, (0, 200, 0), 3)
for t, P in holes: cv2.polylines(dbg, [P.astype(np.int32)], True, (255, 0, 0) if t == 'c' else (0, 0, 255), 3)
cv2.line(dbg, (0, int(grip_top)), (W, int(grip_top)), (0, 160, 255), 2)
cv2.imwrite(f'{out_dir}/{slug}-debug.jpg', cv2.resize(dbg, (1000, 1000)))
print('verts', len(V), 'tris', len(I), 'holes', len(holes), 'round', sum(t == 'c' for t, _ in holes))
