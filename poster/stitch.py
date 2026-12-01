"""Join the strips written by render.sh into out/<name>.jpg and out/<name>.pdf (22.5 x 34.5 in at 288 dpi)."""
import sys
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
name, n = sys.argv[1], int(sys.argv[2])
parts = [Image.open(f"out/.bands/{name}_{i}.png").convert("RGB") for i in range(n)]
w, h = parts[0].size
page = Image.new("RGB", (w, h * n))
for i, p in enumerate(parts):
    assert p.size == (w, h), (i, p.size)
    page.paste(p, (0, i * h))
page.save(f"out/{name}.jpg", quality=92, dpi=(288, 288))
page.save(f"out/{name}.pdf", resolution=288.0)
print(name, page.size, "= %.2f x %.2f in" % (page.width / 288, page.height / 288))
