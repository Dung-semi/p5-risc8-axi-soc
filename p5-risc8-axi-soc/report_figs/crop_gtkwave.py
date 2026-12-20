"""crop_gtkwave.py - cut the GTKWave screenshots down to signal names + waves (drops the SST panel
and the empty black area) for the report and the slides."""
import sys, os, glob
from PIL import Image
src, dst = sys.argv[1], sys.argv[2]
os.makedirs(dst, exist_ok=True)
for f in sorted(glob.glob(os.path.join(src, "*.png"))):
    im = Image.open(f).convert("RGB"); W, H = im.size
    px = im.load()
    last = 140
    for y in range(140, H - 30):            # last row with a non-black pixel in the wave area
        for x in range(520, W - 30, 3):
            r, g, b = px[x, y]
            if g > 80 and r < 120:          # green trace
                last = y; break
    box = (300, 100, W - 12, min(H, last + 14))
    im.crop(box).save(os.path.join(dst, os.path.basename(f)))
    print(os.path.basename(f), box)
