"""Icones des effets sanctifies, au format des effets de Barony : dessin de 16x16 double en 32x32, cerne de noir.
La meme icone sert dans l'infobulle de l'objet et dans la rangee d'effets en bas a gauche ; _off : l'effet se recharge."""
import os, sys
from PIL import Image
OUT = (sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'jeu')) + '/images/ui/mod/effet_%s.png'
INK = {'.': None, 'w': '#ffffff', 'W': '#e9dfc4', 'c': '#c2ac84', 'k': '#141012',
       'y': '#fff0a0', 'g': '#ffcc3c', 'G': '#d8921c', 'd': '#8e5312', 'D': '#54300e',
       'r': '#ff6a52', 'R': '#c62a2e', 'q': '#701622', 'o': '#ff9a34', 'O': '#d8591c',
       'p': '#b58af0', 'P': '#7547b8', 'v': '#43276e', 'V': '#271644',
       't': '#a8fff0', 'T': '#42c9b8', 'u': '#1d7a80', 'U': '#12474f', 'm': '#d2ffe0', 'M': '#64dc98', 'n': '#2a8a5c',
       'b': '#b07842', 'B': '#7a4a26', 'e': '#4a2a16', 's': '#d9dfea', 'S': '#8f9ab2', 'z': '#525c74'}
ART = {
'ferveur': """
......y.......
.....yg..y....
..o..gg.yg.o..
..go.go.go.oo.
.rrroogoorrRR.
rwwrrrRrrrrRRR
rwrrrrrrrrRRRq
rrrrrrrrrrRRRq
rrrrrrrrRRRRqq
.rrrrrRRRRRqq.
..rrRRRRRRqq..
...RRRRRqqq...
....RRRqqq....
.....Rqqq.....
""",
'aureole': """
......yy......
..g...yy...g..
...g..gg..g...
..............
....yyyyyy....
..yygggggggG..
.yggG....GggG.
.gg........gG.
.ggG......GgG.
..GggGGGGggd..
....GGGGdd....
..............
...G..GG..d...
..G...Gd...d..
""",
'rempart': """
gg..yygg..gG..
gg..yggg..GG..
ggggggggGGGG..
gyyggggggGGGd.
.dddddddddddd.
.yggGggGggGGd.
.gGGGGGGGGGGd.
.gggdkkkkdGGd.
.gGGkkkkkkGGd.
.yggkkkkkkGdd.
.gGGkkkkkkGGd.
.yggkkkkkkGdd.
.gGGkkkkkkGGd.
gggGkkkkkkGGGd
""",
'suaire': """
.....pppP.....
...pppPPPPv...
..pppPPPPPPv..
..ppPVVVVVPv..
.ppPVVVVVVVPv.
.ppVVwVVVwVVv.
.ppVVyVVVyVVv.
.ppPVVVVVVVPv.
.pppPVVVVVPPv.
.ppPPPPPPPPvv.
ppPPPvPPPvPPvv
pPPPPvPPPvPPPv
pPPPvv.PPvPPPv
.PPv....Pv.PP.
""",
'pelerin': """
...WWWWc......
...wWWWc..y...
...BBBBe..yg..
...WWWWc.yygg.
...wWWWc.wygG.
...wWWWcwwygG.
...wWWWcwyggd.
...wWWWcyyGd..
...wWWWWcgG...
..wWWWWWWWc...
.wWWWWWWWWWWc.
.wWWWWWWWWWWcc
.BBBBBBBBBBBee
.bBBe....BBeee
""",
'clarte': """
......t.......
......tT......
.....ttT......
.....ttTT.....
....wttTT.....
....wtTTTu....
...wttTTTu....
...wtTTTTTu...
..wttTTTTTuu..
..wtTTTTTTuu..
..wtTTTTTuuU..
..ttTTTTTuuU..
...TTTTuuuU...
.....uuUU.....
""",
'egide': """
yyyyyyggggggGG
ygggggwwGGGGGd
ygGGGGwwGGGGdd
ygGGGGwWGGGGdd
ygGwwwwWWWWGdd
ygGwwwwWWWcGdd
ygGGGGwWGGGGdd
ygGGGGwWGGGGdd
.gGGGGwWGGGdd.
.gGGGGwWGGGdd.
..gGGGWcGGdd..
...gGGWcGdd...
....gGGGdd....
......dd......
""",
'moisson': """
....sssssss...
..sswwwwsssS..
.swwsSSSSSssbB
.wsS......SbBe
swS.......bBSS
sS.......bBe.S
s.......bBe...
.......bBe....
......bBe.....
.....gGe......
....bBe.......
...bBe........
..bBe.........
.gGe..........
""",
'chatiment': """
......yw......
..g...ww...g..
...g..ww..g...
......ww......
......ww......
.gyyyywwyyygG.
gwwwwwwwwwwwwG
.gyyyywwyyygG.
......ww......
......ww......
..G...ww...G..
.....gwwG.....
....g.ww.G....
...G..yy..d...
""",
'verdict': """
...WWWWWWWc...
..wwWWWWWWWc..
.wwWWWWWWWWcc.
.wWWWWWWWWWWc.
.wWkkkWWkkkWc.
.wWkrkWWkrkWc.
.wWkRkWWkRkcc.
.wWWkWWWWkWcc.
..WWWWkkWWcc..
..cWWWkkWWcc..
...cWWWWWcc...
...WkWkWkWc...
...WkWkWkcc...
....WcWcWc....
""",
'epines': """
.w....yy....w.
.yg...gG...gG.
..ggggGGGGGG..
..gyygGGGGGd..
..gyG.dd.dGd..
..gg......dd..
yggd..rr..dGGd
ygGd.rrRR.dGGd
..GG..RR..dd..
..GGd.dd.dGd..
..gGGGGGGGdd..
..GGdddddddd..
.gG...Gd...Gd.
.d....d.....d.
""",
'purete': """
......ww......
......wm...m..
.m....wm..mwm.
......mm...m..
.....wmMM.....
.....wmMM.....
..wwwmmMMMMM..
wwmmmmMMMMMnnn
..MMMMMMMnnn..
.....mMMn.....
.....MMnn.....
..m...Mn......
.mwm..Mn...M..
..m...nn......
""",
'festin': """
......OOOO....
....OoooOOBB..
...OoowoOOOBB.
...OowooOOOBB.
..OoowoOOOOBBe
..OooooOOOOBBe
..OooOOOOOBBBe
..OOOOOOOBBBe.
...OOOOOBBBee.
...cWOBBBeee..
..cWWcBeee....
wWWWc.........
wWwWc.........
.wWc..........
""",
'dime': """
....yyyygg....
..yyggggGGGG..
.yygGGyyGGGGd.
.ygGGGyyGGGGd.
ygGGyyyyyyGGdd
ygGyyDDyyDGGdd
ygGyyyyDDGGGdd
ygGGDyyyyyGGdd
ygGGGDDDyyDGdd
ygGyyyyyyDGGdd
.gGGDDyyDGGdd.
.gGGGGyyDGGdd.
..GGGGDDGddd..
....dddddd....
""",
'plaie': """
...........www
.........wwrr.
.......wwrRr..
......wrRqr...
....wwrRqRr...
...wrRqqRr....
..wrRqRRr.....
.wrRRrrr..R...
wrrrrR.......R
.....R..rR..rR
....rR..wRR.RR
....wRR.RRq...
....RRq.......
.....q........
""",
}
def draw(rows):
    im = Image.new('RGBA', (16, 16))
    for y, row in enumerate(rows):
        for x, c in enumerate(row):
            if INK[c]: im.putpixel((x + 1, y + 1), tuple(int(INK[c][i:i + 2], 16) for i in (1, 3, 5)) + (255,))
    full = {(x, y) for x in range(16) for y in range(16) if im.getpixel((x, y))[3]}
    for x in range(16):
        for y in range(16):
            if (x, y) not in full and any((x + a, y + b) in full for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))): im.putpixel((x, y), (0, 0, 0, 255))
    return im
def dim(im): # en recharge : gris et sombre
    out = im.copy()
    for x in range(16):
        for y in range(16):
            r, g, b, a = im.getpixel((x, y))
            if a:
                v = int((r * 3 + g * 6 + b) / 10 * .48); out.putpixel((x, y), (v, v, min(255, v + 8), a))
    return out
for name, art in ART.items():
    rows = art.strip('\n').split('\n')
    assert len(rows) == 14 and all(len(r) == 14 for r in rows), (name, [len(r) for r in rows])
    im = draw(rows)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    im.resize((32, 32), 0).save(OUT % name)
    dim(im).resize((32, 32), 0).save(OUT % (name + '_off'))

# --- Fleche de mana : icone du sort (18x18) et mur brise de son infobulle (12x12) ---------------------------
TINT = {'K': (0, 0, 0), 'b': (30, 92, 190), 'A': (70, 176, 255), 'X': (206, 244, 255), 'g': (104, 100, 112), 'G': (150, 147, 158), 'H': (206, 203, 212)}
MANA = '''
........KKKKKKKKK.
........KAAAAAAAK.
.........KXXAAAAK.
..........KXXXAAK.
.........KXXXXXAK.
........KgXXKXXAK.
.......KgXXK.KXAK.
......KgXXK...KAK.
.....KgXXK.....KK.
.KKKKgXXK.........
.KgXKXXK..........
.KgXXXKKK.........
.KKXXXXXgK........
..KXXKXXgK........
..KgXXKKKK........
..KggggK..........
...KKKKK..........
..................
'''
WALL = '''
KKKKKKKKKKKK
KHHGKHKHHGgK
KGGKK.KKGGgK
KKKK...KKKKK
KHGK....KHGK
KGgK....KGgK
KKK......KKK
KHGK....KHGK
KGK..KK..KgK
KKKKKHGKKKKK
KHHGKGgKHHGK
KKKKKKKKKKKK
'''
for path, art in (('items/images/spells/mana_arrow.png', MANA), ('images/ui/mod/mur_brise.png', WALL)):
    rows = art.strip('\n').split('\n')
    im = Image.new('RGBA', (len(rows[0]), len(rows)))
    for y, row in enumerate(rows):
        for x, c in enumerate(row):
            if c != '.': im.putpixel((x, y), TINT[c] + (255,))
    path = OUT.replace('images/ui/mod/effet_%s.png', path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.resize((im.width * 2, im.height * 2), 0).save(path)
