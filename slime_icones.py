"""Les images 2D de la race Slime et de sa classe (Humanoid Slime), dessinees pixel par pixel avec les tons exacts des slimes du jeu :
portrait, logo de classe et ses trois fonds, sorts Predation et Metamorphosis, passifs Slime Skin et Mana Blob, repere de Predation sur la barre de vie.
Un caractere = un pixel d'art (2 x 2 dans le fichier). Le contour noir s'ajoute tout seul, sauf au logo de classe.
usage : python slime_icones.py <dossier du jeu avec le mod complet> [planche.png]"""
import colorsys, os, sys
from PIL import Image
BASE = "C:/Program Files (x86)/Steam/steamapps/common/Barony"  # le jeu d'origine, en lecture seule
CL = "images/ui/Main Menus/Play/PlayerCreation/ClassSelection/ClassSelect_Icon"

def hexa(s): return [tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) for c in s.split()]
TONS = {"k": (0, 0, 0)}
for lettres, tons in (
    ("0123456789", "032623 033629 06482b 065b2e 047a31 009a02 00bd00 35d60a 70fc38 ccff96"),  # gelee, du portrait SlimeGreenB, puis deux eclats
    ("WYOV", "fcfcbc f8e85c ccb824 748c10"),                                                  # le noyau, et les yeux
    ("lmno", "5c4638 9c8462 d0b888 f8ecc4"), ("LMN", "4f6f31 70874f 93a95f"), ("Z", "afcd93"), # os ; le meme os vu a travers la gelee
    ("efgh", "8391a7 a6b6ca ccdce7 f9ffff"),                                                  # acier de l'epee du jeu
    ("PQRS", "5a3414 a06224 d8a040 f8dc84"),                                                  # bois et laiton de sa garde
    ("jpq", "b8b8b8 dbdbdb ffffff"), ("GH", "84cf7c b4f0a0"),                         # la silhouette blanche des sorts du jeu ; ses jambes dans la gelee
    ("ABCD", "3a1a12 6a3018 9c4e22 cc7c38"), ("EF", "d01c10 ff9028"),                         # le pelage et l'oeil de la bete
    ("stu", "2654a4 4494e0 b0e4ff")):                                                         # le mana
    TONS.update(zip(lettres, hexa(tons)))

PORTRAIT = """
.......67.....
.....5677.....
...56886554...
..5688765543..
.567876554432.
.566655443322.
55000034000032
540WYY020YYO02
540YOO020YOO02
55400044000033
.555444332223.
.454433221123.
..3433221123..
....323223....
"""
# la classe : il avale un os, le noyau luit au fond (le contour est deja dessine : l'os depasse du bouton)
LOGO = """
...................kk......
..................kook.kk..
.................konnokook.
.................konnnonnok
..........kkkkkk..knnnnnnok
........kk544443kkknnnnnmk.
.......k5555554431onnnnmk..
......k6666655541ZNnmkkk...
.....k6688666551ZNNMk......
....k6689766651ZNNM13k.....
...k5678777661ZNNM1334k....
...k566777611ZNNM13334k....
..k55666761ZNNNNM133234k...
..k4566661ZNNNNN1333234k...
..k455661ZNNNNNN1332234k...
..k455551ZNNMNNNM132234k...
..k4455551MM1NNNM111114k...
..k34444441141MM13VOV31k...
..k34444444443111VYYYO1k...
..k34444444433331OYWYO14k..
.k344433324443321VYYOV144k.
.k3443332113443321VOV1344k.
..k333221113343321111234k..
...k33443kkk3444333344kk...
....kk344k.kk34444444kk....
......kkk....kkkkkkkk......
...........................
"""
# la vague des slimes du jeu se referme sur sa proie, deja prise jusqu'aux jambes
PREDATION = """
.....55554......
...566777654....
..567888776543..
.56788887765432.
.567888765443321
.56777654322.221
.4566654.....122
..45543..qq.k.12
...43...pqqj..13
........pqqj..23
..............34
5......pqqqqj.43
665....pqqqqj.43
76544...pqqj.432
6655443.GH.HG321
.554443333333221
"""
# moitie gelee, moitie bete
METAMORPHOSE = """
.....66k.....oo.
....677k....onn.
...6788kDC..onm.
..56788kDDConnm.
.567877kDDDCnm..
.566776kDDDDCCB.
5666665kDDCDCCBB
5000000kAAAACCCB
50YYY03kEFEAACBB
50YOO03kAAAACDCB
5400033kDDCCDCB.
4544433kCBBAACB.
.443333kBoBoBoB.
.433332kAAAAAA..
..43232kBoBoB...
...3.2..BBBB....
"""
# la lame s'enfonce et ne coupe pas
SLIME_SKIN = """
............PQ
.......SR..PQP
........SRPQP.
.........RRP..
........gfRR..
.......gfe.RQ.
.566..gfe...Q.
56776gfe..55..
678776e1.56654
67887651156654
67776555555543
56665554444332
45555444433323
.444.43333.33.
"""
# un sort avale, sa lumiere reste dans la gelee
MANA_BLOB = """
.....5555.....
...56677654...
..56787u5554..
.567871u15443.
.56671uqt1443.
56661uqqqt1433
561uuqqqqqts13
55511tqqqs1132
455541tqs13322
4444431t132222
4444331s122223
.444333211223.
.344443333223.
..4444333333..
"""
# la gueule de gelee, pour la barre de vie
MARQUE = """
..566654..
.56787654.
5678766543
6no6no5no3
5okkokkok3
5kkkkkkkk2
4kkokkokk2
44nonkno32
.44443333.
..333332..
"""

def dessin(texte, cote, contour=True):  # centre le dessin et l'entoure de noir
    l = texte.strip("\n").split("\n"); w = max(map(len, l)); im = Image.new("RGBA", (cote, cote)); x0, y0 = (cote - w) // 2, (cote - len(l)) // 2
    for y, r in enumerate(l):
        for x, c in enumerate(r):
            if c != ".": im.putpixel((x0 + x, y0 + y), TONS[c] + (255,))
    if not contour: return im
    out = im.copy()
    for y in range(cote):
        for x in range(cote):
            if not im.getpixel((x, y))[3] and any(0 <= x + a < cote and 0 <= y + b < cote and im.getpixel((x + a, y + b))[3] for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))): out.putpixel((x, y), (0, 0, 0, 255))
    return out
def double(im): return im.resize((im.width * 2, im.height * 2), Image.NEAREST)
def clarte(c): return (c[0] * 30 + c[1] * 59 + c[2] * 11) / 25500
def melange(tons, t):
    t = max(0, min(.9999, t)) * (len(tons) - 1); a, b, k = tons[int(t)], tons[int(t) + 1], t % 1
    return tuple(round(x + (y - x) * k) for x, y in zip(a, b))
def fond(etat):  # le bouton des classes de Legends, en olive ; un clou clair a chaque coin comme les autres classes du mod
    q = Image.open(f"{BASE}/{CL}BGLegends{etat}_00.png").convert("RGBA")
    for y in range(q.height):
        for x in range(q.width):
            c = q.getpixel((x, y))
            if c[3] and clarte(c) > .02:
                v = melange([(22, 28, 10), (74, 88, 22), (206, 208, 84)], (clarte(c) - .2) / (.62 if etat == "High" else .42))
                q.putpixel((x, y), (tuple(min(255, int(p * 1.15 + 18)) for p in v) if etat == "High" else v) + (c[3],))
    for x, y in ((4, 4), (46, 4), (4, 46), (46, 46)): q.paste((255, 246, 150, 255), (x, y, x + 4, y + 4))
    return q
def eteint(im, bouton):  # le logo d'une classe non choisie prend la teinte de son bouton
    t = colorsys.rgb_to_hsv(*[v / 255 for v in bouton.getpixel((6, 27))[:3]])[0]; out = im.copy()
    for y in range(im.height):
        for x in range(im.width):
            c = im.getpixel((x, y))
            if c[3]: out.putpixel((x, y), tuple(round(v * 255) for v in colorsys.hsv_to_rgb(t, .40, .14 + .36 * clarte(c) if max(c[:3]) > 15 else .10)) + (255,))
    return out

def images():
    logo = double(dessin(LOGO, 27, False)); f = {e: fond(e) for e in ("", "High", "Press")}
    return {"images/ui/mod/slime.png": double(dessin(PORTRAIT, 16)),
            CL + "_SlimeOn_00.png": logo, CL + "_Slime_00.png": eteint(logo, f[""]), **{f"{CL}BGSlime{e}_00.png": q for e, q in f.items()},
            "items/images/spells/predation.png": double(dessin(PREDATION, 18)), "items/images/spells/metamorphose.png": double(dessin(METAMORPHOSE, 18)),
            "images/ui/mod/slime_skin.png": double(dessin(SLIME_SKIN, 16)), "images/ui/mod/mana_blob.png": double(dessin(MANA_BLOB, 16)),
            "images/ui/mod/predation_mark.png": double(dessin(MARQUE, 12))}

if __name__ == "__main__":
    faits = images()
    for chemin, im in faits.items(): os.makedirs(os.path.dirname(f"{sys.argv[1]}/{chemin}"), exist_ok=True); im.save(f"{sys.argv[1]}/{chemin}")
    print(len(faits), "images")
    if len(sys.argv) > 2:
        P = Image.new("RGBA", (sum(i.width * 4 + 8 for i in faits.values()) + 8, 232), (44, 40, 46, 255)); x = 8
        for im in faits.values(): P.alpha_composite(im.resize((im.width * 4, im.height * 4), Image.NEAREST), (x, 8)); x += im.width * 4 + 8
        P.convert("RGB").save(sys.argv[2])
