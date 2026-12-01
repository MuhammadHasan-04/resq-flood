"""Write a Photoshop .psd (flattened, 8-bit RGB, 288 dpi) from a rendered poster JPEG.

    python make_psd.py out/poster1_radar_night.jpg submission/ResQFlood_F26-163_Poster.psd
"""
import struct
import sys

import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
src, dst = sys.argv[1], sys.argv[2]
dpi = 288
a = np.asarray(Image.open(src).convert("RGB"))
h, w, _ = a.shape

res = struct.pack(">IHHIHH", dpi << 16, 1, 1, dpi << 16, 1, 1)           # ResolutionInfo, pixels per inch
block = b"8BIM" + struct.pack(">H", 0x03ED) + b"\x00\x00" + struct.pack(">I", len(res)) + res
with open(dst, "wb") as f:
    f.write(b"8BPS" + struct.pack(">H6xHIIHH", 1, 3, h, w, 8, 3))        # header: 3 channels, 8 bit, RGB
    f.write(struct.pack(">I", 0))                                         # colour mode data
    f.write(struct.pack(">I", len(block)) + block)                        # image resources
    f.write(struct.pack(">I", 0))                                         # layer and mask info (flattened)
    f.write(struct.pack(">H", 0))                                         # raw image data, planar R, G, B
    for c in range(3):
        f.write(np.ascontiguousarray(a[:, :, c]).tobytes())

b = Image.open(dst)
same = np.array_equal(np.asarray(b.convert("RGB"))[::97, ::89], a[::97, ::89])
print(dst, b.format, b.size, b.mode, "%.2f x %.2f in at %d dpi" % (w / dpi, h / dpi, dpi), "pixels match:", same)
