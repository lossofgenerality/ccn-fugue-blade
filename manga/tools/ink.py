# Turn a 3D render (RGBA) into B&W manga ink: black outlines, three tones (white, screentone, black).
import sys, numpy as np
from PIL import Image, ImageFilter
src, out, mode = sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else 'ink'
im = Image.open(src).convert('RGBA'); a = np.asarray(im).astype(float) / 255
rgb, al = a[..., :3], a[..., 3]
L = (0.3 * rgb[..., 0] + 0.59 * rgb[..., 1] + 0.11 * rgb[..., 2])
H, W = L.shape
yy, xx = np.mgrid[0:H, 0:W]
P = 7.0  # screentone pitch in pixels, 45 degrees
u, v = (xx + yy) / P, (xx - yy) / P
cell = np.hypot(u - np.round(u), v - np.round(v))  # 0 at dot centre
if mode == 'sil':
    ink = al > 0.5
else:
    # edges: Sobel on luminance and alpha
    def sob(x):
        gx = np.zeros_like(x); gy = np.zeros_like(x)
        gx[:, 1:-1] = x[:, 2:] - x[:, :-2]; gy[1:-1] = x[2:] - x[:-2]
        return np.hypot(gx, gy)
    e = sob(L) * 1.0 + sob(al) * 3
    edge = e > 0.22
    edge = np.asarray(Image.fromarray((edge * 255).astype('uint8')).filter(ImageFilter.MaxFilter(3))) > 0
    dark = L < 0.22
    mid = (L >= 0.22) & (L < 0.62)
    tone = mid & (cell < 0.28 + 0.25 * (0.62 - L) / 0.4)
    ink = (al > 0.5) & (dark | tone) | edge & (al > 0.05)
o = np.where(ink, 0, 255).astype('uint8')
A = np.where(al > 0.05, 255, 0).astype('uint8')
Image.fromarray(np.dstack([o, o, o, A])).save(out)
