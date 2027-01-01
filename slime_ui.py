"""L'interface de la classe Humanoid Slime : cadre et entaille de Predation sur la barre de vie, invite, fenetre de Metamorphosis.
Un caractere ou un point = un pixel d'art (2 x 2 dans le fichier). Rouges du panneau de danger du jeu, bruns et ors de ses fenetres.
usage : python slime_ui.py <dossier de destination> (ecrit seulement ses images, dans images/ui/mod)"""
import os, sys
from PIL import Image

N = (0, 0, 0, 255)
ROUGE = [(96, 0, 10, 255), (167, 0, 8, 255), (209, 11, 0, 255), (254, 40, 0, 255), (255, 133, 110, 255), (255, 255, 255, 255)]   # danger_glyph.png, et une ombre
FOND = (29, 16, 11, 255)                         # le contour de la barre du jeu

def double(im): return im.resize((im.width * 2, im.height * 2), Image.NEAREST)

# --- la barre de vie : elle fait 22 pixels d'art de haut, le cadre deborde de 7 de chaque cote
MARGE, HAUT, BOUT, PAS = 7, 22 + 14, 32, 8      # BOUT : largeur des bouts et du motif repete ; PAS : images du cadre
BARRE = "C:/Program Files (x86)/Steam/steamapps/common/Barony/images/ui/HUD/enemybar/HUD_EnemyHP_"    # le jeu d'origine, en lecture seule
COIN = """
.kkkkkkkkkkk
k5544444444k
k5444333333k
k4433333322k
k443333222kk
k44333kkkkk.
k43333k.....
k43332k.....
k43322k.....
k4332kk.....
k222k.......
kkkkk.......
"""
def coin(texte):
    l = texte.strip("\n").split("\n"); im = Image.new("RGBA", (12, 12))
    for y, r in enumerate(l):
        for x, c in enumerate(r):
            if c != ".": im.putpixel((x, y), N if c == "k" else ROUGE[int(c)])
    return im
def cadre(pas):                                  # un bout gauche, un motif, un bout droit
    L = 3 * BOUT; im = Image.new("RGBA", (L, HAUT)); p = im.putpixel
    def ton(s, q=0):                             # la lueur court le long du cadre : une tete vive, une traine
        s = (s - pas * 4) % BOUT
        return max(0, (4 if s < 5 else 3 if s > 20 or s < 7 else 2) - q)
    for x in range(1, L - 1):
        for y, c in ((1, N), (2, ROUGE[ton(x)]), (3, ROUGE[ton(x, 1)]), (4, ROUGE[min(2, ton(x, 2))]), (5, N)): p((x, y), c)
        for y, c in ((HAUT - 6, N), (HAUT - 5, ROUGE[ton(-x)]), (HAUT - 4, ROUGE[ton(-x, 1)]), (HAUT - 3, ROUGE[min(2, ton(-x, 2))]), (HAUT - 2, N)): p((x, y), c)
    for y in range(2, HAUT - 2):
        for x, c in ((1, N), (2, ROUGE[ton(-y)]), (3, ROUGE[ton(-y, 1)]), (4, ROUGE[min(2, ton(-y, 2))]), (5, N)): p((x, y), c)
        for x, c in ((L - 6, N), (L - 5, ROUGE[ton(y)]), (L - 4, ROUGE[ton(y, 1)]), (L - 3, ROUGE[min(2, ton(y, 2))]), (L - 2, N)): p((x, y), c)
    crane, cap = (Image.open(BARRE + q).convert("RGBA") for q in ("Face4_00.png", "Back_Cap_01.png"))
    for y in range(6, HAUT - 6):                 # dedans : le creux autour du crane et de la barre est sombre, eux restent a nu
        for x in range(6, L - 6):
            i, j, d = x - MARGE, y - MARGE, L - MARGE - 1 - x
            nu = (0 <= i < 12 and 0 <= j < 22 and crane.getpixel((2 * i, 2 * j))[3] > 0) or (2 <= j < 19 and i >= 3 and (d >= 4 or d >= 0 and cap.getpixel((2 * (3 - d), 2 * (j - 2)))[3] > 0))
            p((x, y), (0, 0, 0, 0) if nu else FOND)
    e = 0 if pas < PAS // 2 else 1               # les coins battent comme le curseur des menus du jeu
    c = coin(COIN); sombre = {ROUGE[5]: ROUGE[4], ROUGE[4]: ROUGE[3], ROUGE[3]: ROUGE[2], ROUGE[2]: ROUGE[1]}
    bas = c.copy()
    for y in range(12):
        for x in range(12):
            q = bas.getpixel((x, y)); bas.putpixel((x, y), sombre.get(q, q))
    im.alpha_composite(c, (1 - e, 1 - e)); im.alpha_composite(c.transpose(Image.FLIP_LEFT_RIGHT), (L - 13 + e, 1 - e))
    im.alpha_composite(bas.transpose(Image.FLIP_TOP_BOTTOM), (1 - e, HAUT - 13 + e)); im.alpha_composite(bas.transpose(Image.ROTATE_180), (L - 13 + e, HAUT - 13 + e))
    return im

# l'entaille : un trait en biais, du haut a droite vers le bas a gauche. Repos, puis trois images de coup de lame, puis quatre de battement
LARGE = 26
def entaille(haut, bas, epais, coeur, bord, sombre, pente=.38):
    im = Image.new("RGBA", (LARGE, HAUT)); pts = {}
    milieu = (HAUT - 1) / 2
    for y in range(haut, bas + 1):
        x = LARGE / 2 + (milieu - y) * pente; t = (y - haut) / max(1, bas - haut); w = epais * min(1, 3.6 * t + .3, 3.6 * (1 - t) + .3)
        for i in range(LARGE):
            d = i + .5 - x
            if abs(d) <= w / 2: pts[i, y] = coeur if abs(d) <= w / 2 - 1.05 else bord if d < 0 else sombre
    for (x, y) in pts:
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (x + a, y + b) not in pts and 0 <= x + a < LARGE and 0 <= y + b < HAUT: im.putpixel((x + a, y + b), N)
    for k, c in pts.items(): im.putpixel(k, c)
    return im
def entailles():
    R = ROUGE; B = HAUT - 2
    return [entaille(6, HAUT - 7, 3.1, R[4], R[4], R[2]),
            entaille(1, 13, 5, R[5], R[5], R[4]), entaille(1, 26, 6.2, R[5], R[5], R[4]), entaille(1, B, 7.4, R[5], R[5], R[4]),
            entaille(1, B, 6, R[5], R[4], R[2]), entaille(1, B, 6, R[5], R[3], R[1]), entaille(2, B - 1, 5, R[4], R[3], R[1]), entaille(1, B, 6, R[5], R[3], R[1])]
# --- l'invite : le meme cadre rouge, sa lueur au meme pas, sur l'ardoise des panneaux du jeu. Trois morceaux de 32, huit images
INVITE = 28
def invite(pas):
    L, H = 3 * BOUT, INVITE; im = Image.new("RGBA", (L, H)); p = im.putpixel
    def ton(s, q=0):
        s = (s - pas * 4) % BOUT
        return max(0, (4 if s < 5 else 3 if s > 20 or s < 7 else 2) - q)
    for y in range(1, H - 1):
        for x in range(1, L - 1):
            i, j = min(x, L - 1 - x) - 1, min(y, H - 1 - y) - 1; k = min(i, j)
            s = x if y <= H // 2 and j <= i else -x if j <= i else -y if x < L // 2 else y
            p((x, y), N if k == 0 or k == 3 else ROUGE[ton(s)] if k == 1 else ROUGE[ton(s, 1)] if k == 2 else (36, 40, 46, 255) if y == 5 else (30, 34, 40, 255) if y < 10 else (22, 24, 29, 255) if y < H - 8 else (17, 18, 22, 255))
    e = 0 if pas < PAS // 2 else 1; c = coin(COIN); sombre = {ROUGE[5]: ROUGE[4], ROUGE[4]: ROUGE[3], ROUGE[3]: ROUGE[2], ROUGE[2]: ROUGE[1]}; bas = c.copy()
    for y in range(12):
        for x in range(12): q = bas.getpixel((x, y)); bas.putpixel((x, y), sombre.get(q, q))
    im.alpha_composite(c, (1 - e, 1 - e)); im.alpha_composite(c.transpose(Image.FLIP_LEFT_RIGHT), (L - 13 + e, 1 - e))
    im.alpha_composite(bas.transpose(Image.FLIP_TOP_BOTTOM), (1 - e, H - 13 + e)); im.alpha_composite(bas.transpose(Image.ROTATE_180), (L - 13 + e, H - 13 + e))
    return im

# --- la fenetre de Metamorphosis : le cadre des fenetres du jeu (Tinkering), ses bruns et ses ors passes a la gelee
FENETRE = "C:/Program Files (x86)/Steam/steamapps/common/Barony/images/ui/Tinkering/Tinker_Construct_Base_00.png"     # en lecture seule
NUIT, SOMBRE, FONDV, CLAIRV, BANDE = (10, 20, 14, 255), (19, 34, 24, 255), (28, 48, 33, 255), (46, 74, 48, 255), (24, 42, 29, 255)
LISERE = [(38, 84, 32, 255), (84, 166, 54, 255), (140, 214, 84, 255), (204, 248, 148, 255)]
def coin_filigrane():                            # le coin haut gauche, 13 x 18 : ses volutes d'or deviennent vertes
    src = Image.open(FENETRE).convert("RGBA"); im = Image.new("RGBA", (13, 18))
    for y in range(18):
        for x in range(13):
            r, g, b, a = src.getpixel((2 * x, 10 + 2 * y))
            if not a: continue
            l = (3 * r + 5 * g + b) / 9
            im.putpixel((x, y), NUIT if l < 24 else LISERE[0] if l < 74 else LISERE[1] if l < 100 else LISERE[2] if l < 150 else LISERE[3])
    return im
def fenetre(tete, frise):                        # a decouper en neuf : bords de 40, haut de tete + frise + 6, bas de 12
    L, T = 90, tete + frise; H = T + 24; im = Image.new("RGBA", (L, H)); p = im.putpixel
    for y in range(H):
        for x in range(L):
            i, j = min(x, L - 1 - x), min(y, H - 1 - y)
            if i + j < 2: continue
            c = NUIT if i == 0 or j == 0 else LISERE[1] if i == 1 or y == 1 else LISERE[0] if i == 2 or y == 2 or y == H - 2 else LISERE[1] if y == H - 3 else NUIT
            p((x, y), c)
    for y in range(4, tete - 1):                 # le bandeau du titre
        for x in range(13, L - 13): p((x, y), SOMBRE if y in (4, tete - 2) or x in (13, L - 14) else BANDE)
    for y in range(T + 1, H - 5):                # le creux ou se posent les cartes
        for x in range(5, L - 5):
            i, j = min(x - 5, L - 6 - x), min(y - T - 1, H - 6 - y); p((x, y), SOMBRE if i == 0 or j == 0 else CLAIRV if (i == 1 or j == 1) else FONDV)
    c = coin_filigrane(); im.alpha_composite(c, (0, 0)); im.alpha_composite(c.transpose(Image.FLIP_LEFT_RIGHT), (L - 13, 0))
    return im
def frise():                                     # la chaine d'anneaux des fenetres du jeu, 10 pixels de periode
    src = Image.open(FENETRE).convert("RGBA"); im = Image.new("RGBA", (10, 11))
    for y in range(11):
        for x in range(10): im.putpixel((x, y), (16, 32, 20, 255) if src.getpixel((2 * (x + 14), 10 + 2 * (31 + y)))[0] < 46 else (26, 50, 30, 255))
    return im
def detail():                                    # le panneau d'encre ou s'ecrit le corps choisi : a decouper en neuf, bords de 8
    im = Image.new("RGBA", (24, 24)); p = im.putpixel
    for y in range(24):
        for x in range(24):
            i, j = min(x, 23 - x), min(y, 23 - y)
            if i + j < 1: continue
            p((x, y), NUIT if i == 0 or j == 0 or i + j < 3 else LISERE[0] if i == 1 or j == 1 else (8, 14, 11, 255) if i == 2 or j == 2 else (13, 23, 18, 255))
    return im
def carte(l, h, etat):                           # meme construction que les lignes de recettes : contour noir, lisere en trois tons, stries
    bord, fond, strie = {0: ([(34, 78, 42), (46, 102, 50), (62, 132, 58)], (24, 60, 37), (18, 47, 32)), 1: ([(84, 156, 54), (122, 200, 70), (184, 240, 116)], (42, 112, 46), (32, 92, 41)),
                         2: ([(26, 62, 34), (34, 80, 40), (46, 104, 46)], (16, 44, 29), (11, 34, 25)), 3: ([(22, 38, 28), (24, 42, 30), (26, 46, 32)], (21, 37, 26), (21, 37, 26))}[etat]
    im = Image.new("RGBA", (l, h)); p = im.putpixel
    for y in range(h):
        for x in range(l):
            i, j = min(x, l - 1 - x), min(y, h - 1 - y)
            if i + j < 2 and etat < 3: continue
            if i < 1 or j < 1 or (etat == 3 and i + j < 2): c = N[:3] if etat < 3 else SOMBRE[:3]
            elif (i < 2 or j < 2) and etat < 3: c = (16, 40, 16) if etat == 1 else N[:3]
            elif i < 4 or j < 4: c = bord[0 if min(i, l) < 8 and (j < 4 or min(y, h - 1 - y) < 6) else 1 if (i < 16 and j < 4) or j < 8 and i < 4 else 2]
            else: c = strie if any(0 <= x - (k + (y - 4) // 2 + (y * 7 % 3 == 0)) < 2 for k in (6, 11, 15, 31, 37, 62, 84, 90, 96, 109)) else fond
            if etat == 3 and i >= 2 and j >= 2: c = fond
            p((x, y), c + (255,))
    return im
def case():                                      # une niche de pierre grise, comme celle des ingredients de l'alchimie, pour le portrait
    im = Image.new("RGBA", (20, 20)); p = im.putpixel
    for y in range(20):
        for x in range(20):
            i, j = min(x, 19 - x), min(y, 19 - y)
            if i + j < 1: continue
            c = (0, 0, 0) if i == 0 or j == 0 or i + j < 3 else (24, 22, 32) if x == 1 or y == 1 else (67, 66, 79) if x == 18 or y == 18 else (42, 40, 53) if (x * 5 + y * 3 + x * y) % 7 < 2 else (52, 50, 62)
            p((x, y), c + (255,))
    return im
def jauge():                                     # un cran vide, un cran plein, un cran au plafond : 5 x 6 chacun
    im = Image.new("RGBA", (15, 6)); p = im.putpixel
    for k, t in enumerate((((12, 22, 16), (20, 34, 24), (26, 44, 30)), ((40, 120, 30), (84, 190, 44), (184, 248, 112)), ((140, 84, 8), (214, 168, 32), (252, 236, 120)))):
        for y in range(6):
            for x in range(5): p((5 * k + x, y), (N if x == 4 or y in (0, 5) else (t[2] if y == 1 else t[1] if y < 4 else t[0]) + (255,)))
    return im

# --- les corps que le jeu laisse sans portrait : 16 x 16, trois quarts gauche, contour noir, comme ses icones d'allies
PORTRAITS = {
"minotaure": ("1:2a1c18 2:3e2a22 3:56392c 4:6f4c39 5:8f684c h:e6d6b0 i:b09a74 j:6c5a44 e:ffb81c E:d8500c g:ffd24a G:b87010 n:1a1010 m:8a6a58 M:a88670", """
.##..........##.
#hi#........#ij#
#hhi#.####.#iij#
#ihhi#4433#iijj#
.#iihi54433iij#.
..#jj5544332j#..
.#4#455443332#2#
.#434444433322#1
..#3##44##332211
..#4eE#4#eE3221#
..#544443333221#
.#5MMm444333211#
.#MMmmmm43332211
.#Mnmmnmm3322111
.#mmggmmm3322111
..#mGGmm#3221111"""),
"liche": ("p:5a2a9a q:3c1a70 P:8a54d8 o:f0a01c O:c87410 y:ffd868 w:8a4a0c b:34313a B:1e1c22 c:524e5a r:ff3a22 R:a00c0c", """
.......##.......
......#Pp#..##..
..#..#Ppp#.#pq#.
.#y#.#Ppq##pqq#.
.#yo##Ppqppqq##.
.#yooPPppqqqOoO#
#yooo#oppoO#OOw#
#yoO##OooO##OOw#
#yo#ccbOObbb#Ow#
#yo#rrcOb#rr#Ow#
#oO#RrcObbRr#Ow#
.#oO#ccOObb#Oww#
.#oO#cbbbbB#Oww#
..#Oo#c#b#BOww#.
..#Ow#b#b#BOwq#.
...#OObbBBOww#.."""),
"devil": ("h:ecdcba i:b8a27e j:7c6a52 s:cabaa2 S:96866f r:cc1c18 R:8e0c10 q:5a060c o:ffa41c O:ff5a10 y:ffe878", """
#.............##
h#...........#h#
hh#.........#hi#
ihh##.###.##hii#
#ihhh#ssS#hhij#.
.#iihhssSShijj#.
..##jissrSSj##..
...#sssrrrSSR#..
..#ssSsSrSSRRq#.
..#Rss##S##SRqq#
.#rRSyo#S#oySRq#
.#rrR#OSSO#RRRq#
..#rrRRSSRRrRq#.
..#Rrhkh#hkhRq#.
...#RhOhOhOhq#..
....##o#O#o##..."""),
"marchand": ("3:b47e54 4:cc9668 5:e0b080 6:f2cc9e b:5a3c26 B:3a2618 w:f4f4f4 u:3f6fd0 U:24408c p:f0a088 n:e88878 N:c86a5c k:1c100a", """
.....######.....
...##666654##...
..#6666555443#..
.#666655554433#.
.#665555554433#.
.#5bbb455bbb43##
.#bbbB54bbbBb#4#
.#6wUu554wUu4#53
.#65uu554uu44#43
.#pp56nn5pp43#3#
.#pb5nnNn5pbB3#.
.#bbbbNNbbbbbB#.
.#bbbkkkkkbbBB#.
..#bbbbbbbbBB#..
..#BbbbbbbBBB#..
...#BBbbBBBB#..."""),
"ombre": ("0:0e0e14 1:191922 2:262631 3:363645 4:50506a e:e4dcff E:8a7cc0", """
......####......
....##4433##....
...#443332211#..
..#44343222211#.
..#43332322111#.
.#4434222321110#
.#43##2222##110#
.#4#ee#22#ee#10#
.#3#Ee#22#Ee#10#
.#433##222##100#
.#3332222111100#
..#33221111100#.
..#322#0#0#1000#
...#222111110000
...#322111100000
..#3221111000000"""),
"feu": ("y:ffe88a o:e8b824 O:b88a16 w:7a560c r:ff3a1c R:a01008 c:b4552c C:74301a D:481a10 b:241a16", """
......###...##..
.....#ccC#.#yo#.
....#cccCC##yO#.
..#.#ccCCC#yoO#.
.#y##cCCD#yoOw#.
#yyoo##D#yoOOw#.
#yooooooooOOw#..
#yooOyooOOOOw#..
#yo##ooO##OOwC#.
#oorr#oo#rrOwCC#
.#oRr#yo#RrOwCC#
.#yoo#yoO#OOwDC#
.#yO#o#o#O#Ow#C#
..#O#b#b#b#Ow#D#
..#oO#o#O#OOw##.
...#OoOoOOOw#..."""),
"glace": ("a:e6f2ff b:b4cdee c:86a4d2 d:54709e T:5cc4ee t:2a8ac0 1:185c8c 2:0e3c60 r:ff3a2c R:a01018 k:16161c 3:2c2e3a", """
.......###..##..
.....##Tt#.#T1#.
....#Ttt1##Tt1#.
...#Ttt11#Ttt1#.
..##Tt12#Ttt12#.
.#aabb#2#bc#12#.
#aabbbbbbccd#2#.
#abbbbbbcccdd##.
#ab##bbc##cdd#1#
#abrr#bc#rrcd#T1
#abRr#ac#Rrcd#t1
.#aabbabccccd#12
.#ab#b#b#c#dd##.
..#b#k#k#k#cd#..
..#ab#b#c#ccd#..
...#bbccccdd#..."""),
"chauve": ("1:2e1f22 2:42292c 3:583a3c 4:735052 5:8e6a6a r:a83440 R:6e1824 y:ffd23c Y:e8780c p:c47a78 P:84464a w:f6f0e0", """
..#..........#..
.#4#........#3#.
.#54#......#33#.
#5rr4#....#3rr2#
#4rR44####33rR2#
#4rRR44443333R1#
.#4R44444333321#
..#544443333221#
.#54##444##3221#
.#4#yY#44#yY#21#
.#4#Yy#44#Yy#21#
.#5544pp4333221#
..#44#PP#33221#.
..#4w####w3221#.
...#w#RR#w#21#..
....#.##.##1#..."""),
"coffre": ("m:8e8e98 M:5c5c66 N:3c3c46 c:a4501e d:7c3a14 e:5a280e w:f4ecd0 W:c4b48c r:7a1420 R:b42838 t:e0606a", """
...##########...
..#mMccdmMccd#..
.#mMcccdmMccdd#.
#mMcccddmMcddde#
#mMccdddmMcdddee
#mMMMMMMmMMMMMNN
#w#Ww#wW#w#Ww#w#
#w#w##w##w##w##.
#rrRrrRrrRrrrr#.
#rRttttttttRrr#.
##w##w##w##w#w##
#w#Ww#wW#w#Ww#w#
#mMMMMMMmMMMMMNN
#mMccdddmMcdddee
#mMcddddmMddde##
.#mMMMMMmMMMN#.."""),
"arme": ("w:f4fcff c:9adcff b:4c9ce8 B:2c5cb0 v:a078e8 V:6840b0 p:5a3c8c q:3c2468 y:ffe070 o:c88a1c", """
.............##.
............#wc#
...........#wcb#
..........#wcbB#
.........#wcbB#.
........#wcbB#..
.......#wcbB#...
..##..#wcbB#....
.#vv##wcbB#.....
.#vVv#cbB#......
..#vVvbB#.......
...#vvVv#.......
..#p#vVVv#......
.#pq##vVV#......
#yo#...##.......
#oo#............"""),
"inconnu": ("0:1c1e24 1:262930 2:32363e 3:414650 4:565c68 w:f4f4f4 W:b8bcc8", """
......####......
....##4433##....
...#44333322#...
..#4433333222#..
..#433wwww222#..
.#433ww##ww221#.
.#433##22ww221#.
.#433222ww#211#.
.#33222ww#2211#.
.#33222##22111#.
..#3222WW2111#..
..#32222##111#..
...#22221110#...
..#3#222110#0#..
.#33221110000#..
#3322211100000#."""),
}
def portrait(nom):
    teintes, l = PORTRAITS[nom]; l = l.strip("\n").split("\n"); pal = {"#": N, ".": (0, 0, 0, 0), "k": N}
    for t in teintes.split(): pal[t[0]] = tuple(int(t[2 + 2 * i:4 + 2 * i], 16) for i in range(3)) + (255,)
    assert len(l) == 16 and all(len(r) == 16 for r in l), (nom, [len(r) for r in l])
    im = Image.new("RGBA", (16, 16))
    for y, r in enumerate(l):
        for x, c in enumerate(r): im.putpixel((x, y), pal[c])
    return im

def planche(images, vertical):
    w, h = images[0].size; im = Image.new("RGBA", (w, h * len(images)) if vertical else (w * len(images), h))
    for i, q in enumerate(images): im.paste(q, (0, h * i) if vertical else (w * i, 0))
    return double(im)

def images():
    return {"predation_cadre": planche([cadre(i) for i in range(PAS)], True), "predation_entaille": planche(entailles(), False),
            "predation_invite": planche([invite(i) for i in range(PAS)], True),
            "forme_fenetre": double(fenetre(26, 13)), "forme_basse": double(fenetre(20, 0)), "forme_frise": double(frise()), "forme_detail": double(detail()),
            **{f"forme_{n}{q}": double(carte(l, h, e)) for n, l, h in (("carte", 122, 24), ("petite", 73, 19)) for e, q in enumerate(("", "_vive", "_pressee", "_vide"))},
            "forme_case": double(case()), **{"forme_cran_" + q: double(jauge().crop((5 * i, 0, 5 * i + 5, 6))) for i, q in enumerate(("vide", "plein", "or"))},
            **{"corps_" + n: double(portrait(n)) for n in PORTRAITS}}

if __name__ == "__main__":
    ui = sys.argv[1] + "/images/ui/mod"; os.makedirs(ui, exist_ok=True)
    for nom, im in images().items(): im.save(f"{ui}/{nom}.png"); print(nom, im.size)
