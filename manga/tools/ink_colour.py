# Turn a 3D render (RGBA) into a colour manga panel figure: flat cel colours, boosted saturation, black outlines.
# Usage: python ink_colour.py in.png out.png [width]
# © Computational Classnotes · CC BY-NC-SA 4.0
import sys, colorsys, numpy as np
from PIL import Image, ImageFilter
src, out = sys.argv[1], sys.argv[2]
width = int(sys.argv[3]) if len(sys.argv) > 3 else 0
im = Image.open(src).convert('RGBA')
bb = im.getchannel('A').point(lambda v: 255 if v > 8 else 0).getbbox()
im = im.crop(bb)
a = np.asarray(im).astype(float) / 255
rgb, al = a[..., :3], a[..., 3]
# HSV: lift saturation, quantise value into three cel steps
hsv = np.asarray(Image.fromarray((rgb * 255).astype('uint8')).convert('HSV')).astype(float) / 255
h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
s = np.clip(s * 1.45, 0, 1)
v = np.where(v < 0.2, 0.12, np.where(v < 0.5, 0.45, np.where(v < 0.82, 0.78, 1.0)))
cel = np.asarray(Image.fromarray((np.dstack([h, s, v]) * 255).astype('uint8'), 'HSV').convert('RGB')).astype(float) / 255
# outlines: Sobel on luminance and alpha
L = 0.3 * rgb[..., 0] + 0.59 * rgb[..., 1] + 0.11 * rgb[..., 2]
def sob(x):
    gx = np.zeros_like(x); gy = np.zeros_like(x)
    gx[:, 1:-1] = x[:, 2:] - x[:, :-2]; gy[1:-1] = x[2:] - x[:-2]
    return np.hypot(gx, gy)
edge = (sob(L) + sob(al) * 3) > 0.25
edge = np.asarray(Image.fromarray((edge * 255).astype('uint8')).filter(ImageFilter.MaxFilter(3))) > 0
col = np.where(edge[..., None] & (al[..., None] > 0.05), 0.07, cel)
A = np.where(al > 0.05, np.maximum(al, edge * 1.0), 0)
o = Image.fromarray((np.dstack([col, A]) * 255).astype('uint8'), 'RGBA')
if width: o = o.resize((width, round(o.size[1] * width / o.size[0])), Image.LANCZOS)
o.save(out, optimize=True)
