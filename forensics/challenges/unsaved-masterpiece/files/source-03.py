from PIL import Image
import numpy as np

blob = open("buffer_A.bin", "rb").read()
W = 1575
H = len(blob) // (W * 4)

arr = np.frombuffer(blob[:W * H * 4], dtype="<u4").reshape(H, W)

r = ((arr >> 16) & 0xFF).astype(np.uint8)
g = ((arr >> 8) & 0xFF).astype(np.uint8)
b = (arr & 0xFF).astype(np.uint8)

img = Image.fromarray(np.stack([r, g, b], axis=-1), "RGB")

# Windows DIBs with positive height are stored bottom-up
img.transpose(Image.FLIP_TOP_BOTTOM).save("canvas.png")
