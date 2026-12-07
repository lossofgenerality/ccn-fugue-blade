# Colour a black-and-white pose drawing without any image service: lift the figure off its white ground
# (flood fill from the edges), then gradient-map its tones, with separate maps inside named regions
# (face, hair, blade). Output is RGBA with a transparent ground.
# Usage: python colour_drawing.py in.jpg out.png regions.json
# regions.json: {"base": "lacquer", "regions": [{"map": "skin", "poly": [[x,y], ...]}, ...]}
# © Computational Classnotes · CC BY-NC-SA 4.0
import sys, json, numpy as np
from PIL import Image, ImageDraw, ImageFilter

MAPS = {  # stops: (tone 0-1, hex)
    'lacquer': [(0, '#0b0a12'), (.22, '#4a0d16'), (.45, '#a3192a'), (.66, '#d9472c'), (.82, '#f0b23e'), (.93, '#fbe6a8'), (1, '#ffffff')],
    'skin':    [(0, '#0b0a12'), (.35, '#7a4532'), (.62, '#d89b7c'), (.82, '#f6d3b8'), (1, '#fff6ee')],
    'hair':    [(0, '#0b0a12'), (.45, '#1d2140'), (.75, '#4a5590'), (1, '#c9d2ff')],
    'steel':   [(0, '#0b0a12'), (.4, '#4c6178'), (.75, '#a9c0d6'), (1, '#ffffff')],
    'pcb':     [(0, '#0b0a12'), (.15, '#003b2a'), (.3, '#00c853'), (.5, '#39ff14'), (.7, '#ff2bd6'), (1, '#fff0ff')],   # circuit board in neon: green with hot-pink traces
    'glow':    [(0, '#0060ff'), (.2, '#00c8ff'), (.4, '#7ff6ff'), (.6, '#e6ffff'), (1, '#ffffff')],   # neon cyan LEDs, lit
    'glowpink': [(0, '#c000ff'), (.2, '#ff2bd6'), (.4, '#ff8ef0'), (.6, '#ffe6fb'), (1, '#ffffff')],   # neon magenta LEDs, lit
    'indigo':  [(0, '#0b0a12'), (.35, '#14275c'), (.65, '#2f5aa8'), (.88, '#8fb4ea'), (1, '#ffffff')],
}

def lut(stops):
    xs = np.array([s[0] for s in stops]); cs = np.array([[int(h[i:i + 2], 16) for i in (1, 3, 5)] for _, h in stops], float)
    t = np.linspace(0, 1, 256)
    return np.stack([np.interp(t, xs, cs[:, k]) for k in range(3)], 1).astype('uint8')

src, out, cfg = sys.argv[1], sys.argv[2], json.load(open(sys.argv[3]))
g = Image.open(src).convert('L')
W, H = g.size
# ground: near-white pixels connected to the border
m = g.point(lambda v: 255 if v > 232 else 0)
for x, y in [(0, 0), (W - 1, 0), (0, H - 1), (W - 1, H - 1)] + [(x, 0) for x in range(0, W, 40)] + [(x, H - 1) for x in range(0, W, 40)] + [(0, y) for y in range(0, H, 40)] + [(W - 1, y) for y in range(0, H, 40)]:
    if m.getpixel((x, y)) == 255: ImageDraw.floodfill(m, (x, y), 128)
for x, y in cfg.get('seeds', []):   # white ground enclosed by the figure (between the legs)
    if m.getpixel((x, y)) == 255: ImageDraw.floodfill(m, (x, y), 128)
ground = (np.asarray(m) == 128) & (not cfg.get('keep_ground'))   # keep_ground: a close-up with no white ground
alpha = Image.fromarray(np.where(ground, 0, 255).astype('uint8')).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.8))
G = np.asarray(g)
# clear: inside these polygons (and outside any skin region) the white between hair strands becomes see-through
if cfg.get('clear'):
    cm = Image.new('L', (W, H), 0); dc = ImageDraw.Draw(cm)
    for poly in cfg['clear']: dc.polygon([tuple(p) for p in poly], fill=255)
    for r in cfg.get('regions', []):
        if r['map'] == 'skin': dc.polygon([tuple(p) for p in r['poly']], fill=0)
    cm = np.asarray(cm.filter(ImageFilter.GaussianBlur(2))).astype(float) / 255
    keep = np.clip((242 - G.astype(float)) / 40, 0, 1)   # white goes, grey fades, dark strands stay
    alpha = Image.fromarray((np.asarray(alpha).astype(float) * (1 - cm * (1 - keep))).astype('uint8'))
rgb = lut(MAPS[cfg.get('base', 'lacquer')])[G]
for r in cfg.get('regions', []):
    mk = Image.new('L', (W, H), 0); ImageDraw.Draw(mk).polygon([tuple(p) for p in r['poly']], fill=255)
    mk = np.asarray(mk.filter(ImageFilter.GaussianBlur(3))).astype(float)[..., None] / 255
    if r['map'] == 'hairface':   # hair over a face: dark tones take the hair map, light tones the skin map
        w = np.clip((G.astype(float) / 255 - 0.45) / 0.3, 0, 1)[..., None]; w = w * w * (3 - 2 * w)
        layer = lut(MAPS['hair'])[G] * (1 - w) + lut(MAPS['skin'])[G] * w
    else: layer = lut(MAPS[r['map']])[G]
    rgb = (rgb * (1 - mk) + layer * mk).astype('uint8')
# neon bloom: a soft screen-blended halo around every light
HALO = {'glow': (0, 240, 255), 'glowpink': (255, 43, 214)}
for r in cfg.get('regions', []):
    if r['map'] in HALO:
        mk = Image.new('L', (W, H), 0); ImageDraw.Draw(mk).polygon([tuple(p) for p in r['poly']], fill=255)
        h = np.asarray(mk.filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(22))).astype(float)[..., None] / 255 * 1.0
        h = np.clip(h + np.asarray(mk.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(7))).astype(float)[..., None] / 255 * 0.8, 0, 1)   # bright inner bloom
        col = np.array(HALO[r['map']], float)
        rgb = (255 - (255 - rgb.astype(float)) * (255 - col * h) / 255).astype('uint8')
A = np.asarray(alpha)
# shadow: inside these polygons the hatched cast shadow on the ground becomes solid black
if cfg.get('shadow'):
    sm = Image.new('L', (W, H), 0); ds = ImageDraw.Draw(sm)
    for poly in cfg['shadow']: ds.polygon([tuple(p) for p in poly], fill=255)
    ink = Image.fromarray(np.where((G < 215) & (np.asarray(sm) > 0), 255, 0).astype('uint8'))
    ink = np.asarray(ink.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(1.5))).astype(float) / 255
    ink = ink * np.asarray(sm.filter(ImageFilter.GaussianBlur(1))).astype(float) / 255
    rgb = (rgb * (1 - ink[..., None]) + np.array([11, 10, 18]) * ink[..., None]).astype('uint8')
    A = np.maximum(A, (ink * 255).astype('uint8'))
Image.fromarray(np.dstack([rgb, A])).save(out, optimize=True)
