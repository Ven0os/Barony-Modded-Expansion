# Images de la page Steam pour le chateau de cartes et la table. usage : page_maison.py <captures : maison, chambre, boutique, cartes> <Page Steam/images>
import os, sys
from PIL import Image
S, OUT = sys.argv[1:3]
shot = lambda folder, name, box: Image.open(os.path.join(S, folder, 'test_%s.png' % name)).convert('RGB').crop(box)
twice = lambda a: a.resize((a.width * 2, a.height * 2), Image.NEAREST)
BACK, GOLD = (20, 14, 22), (214, 166, 74)
def frame(im, x, y, a): im.paste(GOLD, (x - 2, y - 2, x + a.width + 2, y + a.height + 2)); im.paste(a, (x, y))
def save(im, name):
    for q in range(94, 60, -3):
        im.save(os.path.join(OUT, name), quality=q, subsampling=0, optimize=True)
        if os.path.getsize(os.path.join(OUT, name)) < 960000: return print(name, im.size, q)
im = Image.new('RGB', (2572, 1306), BACK)
frame(im, 6, 6, twice(shot('maison', 'maison_mises', (0, 42, 1280, 470))))
frame(im, 6, 872, shot('maison', 'maison_herse', (4, 42, 1280, 470)))
frame(im, 1290, 872, shot('chambre', 'maison_chambre_est', (0, 42, 1276, 470)))
save(im, '11_house_of_cards.jpg')
save(twice(shot('boutique', 'maison_boutique', (212, 172, 726, 500))), '11b_croupier_shop.jpg')
save(twice(shot('cartes', 'cartes_table_royale', (296, 118, 984, 600))), '10_card_table.jpg')
