# Image de la page Steam pour le mode Endless. usage : page_endless.py <captures> <Page Steam/images>
import os, sys
from PIL import Image
S, OUT = sys.argv[1:3]
shot = lambda name, box: Image.open(os.path.join(S, 'test_%s.png' % name)).convert('RGB').crop(box)
twice = lambda a: a.resize((a.width * 2, a.height * 2), Image.NEAREST)
BACK, GOLD = (20, 14, 22), (214, 166, 74)
a = twice(shot('endless_depart', (0, 160, 700, 580))); b = twice(shot('endless_page', (346, 152, 934, 572)))
im = Image.new('RGB', (a.width + b.width + 18, a.height + 12), BACK); x = 6
for one in (a, b): im.paste(GOLD, (x - 2, 4, x + one.width + 2, 8 + one.height)); im.paste(one, (x, 6)); x += one.width + 6
for q in range(94, 60, -3):
    im.save(os.path.join(OUT, '10b_endless_mode.jpg'), quality=q, subsampling=0, optimize=True)
    if os.path.getsize(os.path.join(OUT, '10b_endless_mode.jpg')) < 960000: print(im.size, q); break
