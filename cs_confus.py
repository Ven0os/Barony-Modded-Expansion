"""Black Hand : la spirale de la confusion, en grand (16) et en petit (11). usage : python cs_confus.py <jeu modde>"""
import math, sys
from PIL import Image
UI = sys.argv[1] + "/images/ui/mod/"
TONS = [(244, 206, 255), (206, 124, 236), (150, 70, 190), (92, 38, 130)]


def spirale(n, rayon, pas, trait):
    im = Image.new("RGBA", (n, n)); c = n / 2; art = set()
    for y in range(n):
        for x in range(n):
            dx, dy = x + .5 - c, y + .5 - c; r = math.hypot(dx, dy); a = (math.atan2(dy, dx) + math.pi * .75) % (2 * math.pi)
            for t in range(4):
                q = (a / (2 * math.pi) + t) * pas
                if q <= rayon and abs(r - q) <= trait / 2: art.add((x, y))
    for x, y in art:
        k = (x + y) / (2 * n - 2); bas = (x, y + 1) not in art and (x + 1, y) not in art
        im.putpixel((x, y), TONS[min(3, (0 if k < .34 else 1 if k < .6 else 2) + bas)] + (255,))
    for y in range(n):
        for x in range(n):
            if (x, y) not in art and any((x + i, y + j) in art for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))): im.putpixel((x, y), (0, 0, 0, 255))
    return im


for nom, im in (("cs_confus", spirale(16, 6.2, 3.7, 2.1)), ("cs_petit_confus", spirale(11, 4.6, 2.9, 1.7))):
    im.resize((im.width * 2, im.height * 2), 0).save(UI + nom + ".png")
