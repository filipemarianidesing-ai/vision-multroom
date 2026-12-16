"""Tratamento de cor das cenas de show: teto mais escuro, mais contraste e cor (sai em .jpg para o vídeo)."""
import sys, numpy as np
from PIL import Image, ImageEnhance
ent, sai = sys.argv[1], sys.argv[2]
im = Image.open(ent).convert('RGB')
im = ImageEnhance.Color(im).enhance(1.35)
a = np.asarray(im).astype(np.float32) / 255
h = a.shape[0]
y = np.linspace(0, 1, h)[:, None, None]
a *= 0.45 + 0.55 * np.clip(y / 0.36, 0, 1) ** 1.3          # teto escurecido
a = np.clip((a - 0.04) * 1.12, 0, 1) ** 1.08                  # contraste
Image.fromarray((a * 255 + .5).astype(np.uint8)).save(sai, quality=95)
