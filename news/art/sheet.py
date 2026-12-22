"""Contact sheet: every cover at feed size, with its square thumbnail. python3 sheet.py OUT.jpg a.jpg b.jpg ..."""
import sys
from PIL import Image
fs = sys.argv[2:]; W, H = 480, 300; cols = 3; rows = -(-len(fs) // cols)
s = Image.new("RGB", (cols * (W + 10), rows * (H + 10)), "white")
for i, f in enumerate(fs):
    im = Image.open(f).convert("RGB"); a = im.resize((W, H)); h = im.height; t = im.crop(((im.width - h) // 2, 0, (im.width + h) // 2, h)).resize((80, 80)); a.paste(t, (W - 84, 4))
    s.paste(a, (i % cols * (W + 10), i // cols * (H + 10)))
s.save(sys.argv[1], quality=88)
