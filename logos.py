"""Les petits logos du mod (effets, passifs, ameliorations), peints a la main en 16 x 16 comme les icones d'etat de Barony :
contour noir, lumiere en haut a gauche, ombre violette en bas a droite, matiere mouchetee.
Chaque dessin tient dans 14 x 14 ; le contour s'ajoute tout seul."""
import colorsys
from PIL import Image


def hexa(s): return [tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) for c in s.split()]


PAL = {}
for letters, tones in (
    ('abcdef', '4b1f10 7e3618 b4641e dc9c34 f4cc5c fff2b4'),      # or
    ('ghij', '4a0c18 841820 c42c28 f06c50'),                      # rouge
    ('lmno', '5c4638 9c8462 d0b888 f8ecc4'),                      # os, lin
    ('pqrs', '30363e 58686e 8ca4aa dcecec'),                      # acier
    ('tuvw', '34180e 643618 965a28 c88c48'),                      # bois, cuir
    ('ABCD', '241640 48287a 7a44b8 b88cec'),                      # violet
    ('EFGH', '16265c 2654a4 4494e0 b0e4ff'),                      # bleu
    ('IJKL', '0c3836 187466 3cc498 b8ffe0'),                      # sarcelle
    ('MNOP', '84200e d04c18 fa9428 ffdc6c'),                      # feu
    ('QRST', '1c3612 386820 70a834 c4e870'),                      # vert
    ('UVWX', '54104a a83484 e86cbc ffc4e8'),                      # rose
    ('xyzZ', '38343c 5e5652 8a8274 bcb29c')):                     # pierre
    PAL.update(zip(letters, hexa(tones)))
PAL.update({'k': (0, 0, 0), 'Y': (255, 255, 246), 'n': PAL['n']})


def dark(c): return c[3] > 40 and max(c[:3]) < 34


def lum(c): return (c[0] * 30 + c[1] * 59 + c[2] * 11) / 25500


def alike(a, b): # deux pixels de la meme matiere
    if a[3] <= 40 or b[3] <= 40 or dark(a) != dark(b): return False
    (ha, sa, va), (hb, sb, vb) = (colorsys.rgb_to_hsv(*[v / 255 for v in c[:3]]) for c in (a, b))
    if sa < .18 and sb < .18: return abs(va - vb) < .45
    if min(sa, sb) < .18: return False
    return min(abs(ha - hb), 1 - abs(ha - hb)) < .09


def mix(c, t, k): return tuple(c[i] + (t[i] - c[i]) * k for i in range(3))


def barony(im, force=1.0, bright=.82):
    """Donne a un dessin a plat la matiere du jeu : volume par morceau, lumiere generale, moucheture, ombres froides. Au-dessus de bright, une couleur brille d'elle-meme."""
    w, h = im.size; P = im.load(); out = im.copy(); Q = out.load()
    solid = [(x, y) for x in range(w) for y in range(h) if P[x, y][3] > 40]
    if not solid: return out
    x0, x1 = min(x for x, _ in solid), max(x for x, _ in solid); y0, y1 = min(y for _, y in solid), max(y for _, y in solid)
    at = lambda x, y: P[x, y] if 0 <= x < w and 0 <= y < h else (0, 0, 0, 0)
    for x, y in solid:
        c = P[x, y]
        if dark(c):
            if max(c[:3]) < 20 or any(at(x + a, y + b)[3] <= 40 for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))): Q[x, y] = (0, 0, 0, 255)
            continue
        t = (.10 if not alike(c, at(x - 1, y)) else 0) + (.14 if not alike(c, at(x, y - 1)) else 0) - (.16 if not alike(c, at(x + 1, y)) else 0) - (.18 if not alike(c, at(x, y + 1)) else 0)
        t += .10 - .28 * ((x - x0) / max(1, x1 - x0) * .45 + (y - y0) / max(1, y1 - y0) * .55)
        t += .05 if (x * 7 + y * 13 + x * y * 3) % 5 < 2 else -.035
        t *= force
        if lum(c) > bright: t = max(-.06, min(t, .03))
        q = mix(c, (255, 246, 214), min(.55, t * 1.3)) if t > 0 else mix(c, (26, 10, 40), min(.72, -t * 1.75))
        Q[x, y] = tuple(max(0, min(255, int(round(v / 6) * 6))) for v in q) + (255,)
    return out


def outline(im):
    w, h = im.size; P = im.load(); out = im.copy(); Q = out.load()
    for x in range(w):
        for y in range(h):
            if P[x, y][3] <= 40 and any(0 <= x + a < w and 0 <= y + b < h and P[x + a, y + b][3] > 40 for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))): Q[x, y] = (0, 0, 0, 255)
    return out


def off(im): # la meme icone, eteinte
    out = im.copy(); Q = out.load()
    for x in range(im.width):
        for y in range(im.height):
            c = Q[x, y]
            if c[3] > 40 and max(c[:3]) > 0: g = int(18 + 92 * lum(c)); Q[x, y] = (g, g, min(255, g + 6), 255)
    return out


def paint(rows, force=.7, bright=.82, size=16):
    rows = [r for r in rows.strip('\n').split('\n')]
    im = Image.new('RGBA', (size, size), (0, 0, 0, 0)); P = im.load()
    top = 1 + (size - 2 - len(rows)) // 2
    for y, row in enumerate(rows):
        row = row.rstrip()
        assert len(row) <= size - 2, (row, len(row))
        for x, c in enumerate(row):
            if c not in '. ': P[1 + x, top + y] = PAL[c] + (255,)
    return outline(barony(im, force, bright))


# les tons exacts des icones d'armes du jeu : fer de l'arbalete, son noyer, le bronze de la rapiere, le bleu de l'arc a poulies
GAME = {}
for letters, tones in (('123456', 'd0e1df 99b0af 779598 5e7980 455964 352c38'), ('wvuts', '964b1a 823211 622111 4b1811 301515'), ('fedcb', 'f5c86d f0a03f b07932 886739 503523'), ('YHGF', 'efffff 78e0fc 2c94d8 145c80')):
    GAME.update(zip(letters, hexa(tones)))


def exact(rows, size=18): # un dessin deja ombre a la main : aucun filtre, seulement le contour noir
    rows = rows.strip('\n').split('\n'); im = Image.new('RGBA', (size, size), (0, 0, 0, 0)); P = im.load()
    assert len(rows) <= size - 2 and max(map(len, rows)) <= size - 2
    for y, row in enumerate(rows):
        for x, c in enumerate(row):
            if c not in '. ': P[1 + x, 1 + y] = GAME[c] + (255,)
    return outline(im)


ART = {}

# --- Sanctifier : un objet de culte ou une image simple par effet ----------------------------------
ART['ferveur'] = '''
......P.......
...P..PO..P...
...OP.OO.PO...
..POOPNOPNOP..
..NONMNNMNON..
.hiiMhMMhMiih.
hijjiihhiiiiih
hijjiiiiiiiiih
hiijiiiiiiiihh
.hiiiiiiiiihh.
..hiiiiiiihh..
...hiiiiihh...
....hiiihh....
......hh......'''
ART['aureole'] = '''
...cdefffec...
.cde......edc.
.bcd......dcb.
...bccddccb...
..............
..hii....iih..
.hijjiiiiiiih.
.hijiiYYiiiih.
.hiiYYYYYYiih.
..hiiiYYiiih..
...hiiYYiih...
....hiiiih....
.....hiih.....
......hh......'''
ART['rempart'] = '''
.ZZz.ZZz.zzy..
.Zzz.Zzz.zzy..
.Zzzzzzzzzzy..
.yxxxxxxxxxx..
..ZzzzyzzzyY..
..zzyzzzzyzy..
..ZzzzccczzY..
..zyzckkkczy..
..Zzzckakczy..
..zzyckakczy..
..Zzzcaaaczy..
..zyzcaaaczy..
.ZzzzcaaaczzyY
.yyyyyyyyyyyxx'''.replace('Y', 'y')
ART['suaire'] = '''
.....ooo......
...ooonnoo....
..oonnnnnno...
..onmkkkkmno..
.oonkkkkkknn..
.onmkkkkkkmn..
.onmkkkkkkmn..
.onnmkkkkmnn..
.oonnmkkmnnnm.
.onnnnmmnnnnm.
oonnmnnnnmnnmm
onnmnnmnnnmnnm
onmm.nnmmn.mnm
.m...mm..m...m'''
ART['pelerin'] = '''
.........oo...
...uvvvu.nooo.
...uvwvvnnoooo
...uvwvvmnnooo
...uvvvvvmnnn.
...tuuuuutmm..
...uvwvvvu....
...uvwvvvu....
...uvvvvvuu...
..uvvvvvvvvuu.
..uvwwvvvvvvvu
..uvvvvvvvvvvu
..cdddddcccccc
..bbb...bbbbb.'''
ART['clarte'] = '''
......H.......
......HG......
.....HHGG.....
.....HGGG.....
....HHGGGF....
....HGGGGF....
...HHGGGGFF...
..HHGGGGGGFF..
..HYYGGGGGFF..
..HYYGGGGGFF..
..GHGGGGGFFE..
..FGGGGGGFFE..
...FGGGFFFE...
.....FFEE.....'''
ART['egide'] = '''
cdeeeeeeeeeddc
cdHHHGeeGGGFdc
cdHHGGefGGGFdc
cdHGGGefGGFFdc
cdHGGGefGGFFdc
cdeeeeffeeeedc
cdffffffffeddc
.dGGGGefGGFFc.
.cdGGGefGFFdc.
.cdGGGefGFFdc.
..cdGGefFFdc..
...cdGefFdc...
....cdeedc....
......cc......'''
ART['moisson'] = '''
...rssssssr...
.rsssrrrrssss.
rssrqqqqqqrsss
rsqq......uvrs
sq.......uvv.r
r........uv...
........uvv...
.......uwv....
.......uvu....
......uvv.....
..uv.uwvu.....
...uuvvu......
....uvu.......
...tvu........'''
ART['chatiment'] = '''
....Pfe.......
...fffeed.....
..ffeeeddd.P..
.feeedddccc...
.eeedddcccb...
..dddcccccb...
...dcccccb....
....cccbvw....
..P..cb.vww...
.........vww..
..........vwu.
.P.........vuu
............cd
.............b'''
ART['verdict'] = '''
......ef......
......de......
.de..deed..de.
.eddddeeddddd.
.c.c..de..c.c.
.c..c.de.c..c.
c...c.de.c...c
cc.cc.de.cc.cc
deeed.de.deeed
.ddd..de..iii.
......de..ii..
......de...i..
....cdeedc....
...bccddccb...'''
ART['epines'] = '''
..w....w...w..
...w.uvwv.w...
...uvvvuuvu...
w.uvw.u..uvu..
.uvw......uvww
.uvu......wuv.
wvu........uv.
.vu........uvw
.uvw......uvu.
.wvu......uvw.
w.uvu.w..uvu..
...uvvuuvvu.w.
..w.wuvvuw....
.w....w...w...'''
ART['purete'] = '''
......L.......
..L..LYL..L...
.......L......
.sLKKLLKKKLr..
.srLKKKKKLrq..
.srrrrrrrrrq..
.srLssrrrrqq..
..srsrrrrqq...
...srrrrqq....
.....erd......
......ed......
.....sre......
....srrrq.....
...rrrrqqq....'''
ART['festin'] = '''
.....uvvvu....
...uvwwwvvvu..
..uvwOOwvvvvu.
..vwOOwvvvvvu.
.uvwOwvvvvvvut
.uvwwvvvvvvuut
.uvvvvvvvvvut.
..uvvvvvvvuut.
..tuvvvvvuut..
..nttuuuutt...
.nnn.tttt.....
onnm..........
oonm..........
.om...........'''
ART['dime'] = '''
.....uv.vu....
....uvwvwvu...
.....ccccc....
....uvvvvu....
...uvwvvvvu...
..uvwwvvvvvu..
.uvwwvvvvvvvu.
.uvwvvvvvvvvu.
.uvvvvvvvdeeec
.uvvvvvvdeffed
..uvvdeedefeed
.deeedeffdeedc
deffeddeedccc.
.dccc.ccc.....'''
ART['plaie'] = '''
.............j
...........jji
..j......jiih.
.........iig..
.......jiigh..
...j..jiiggh..
.....jiigghi..
....jiigghi...
...jiigghi..j.
..jiigghi.....
..iigghi......
.jighii.h.....
.iih.i..i.....
ii...i..i.....'''
ART['jugement'] = '''
....P....P....
..P.OP..PO..P.
..OPNO.PON.PO.
.PONNOPONNONO.
.ONeedeedeedN.
PNefdefdefdcNO
ONeedeedeedcMO
ONeedeedeedcMN
ONdddddddddcMN
.MdeedddddccM.
.NMdddddddcMN.
..MMccccccMM..
...hiiiiiih...
...ghhhhhhg...'''
ART['giga'] = '''
......f.......
......fe......
P....ffed....P
.O...feed...O.
.....feed.....
ffffffeeeeeedd
.feeeffeeeddc.
..feefYfeddc..
...eeeffedc...
...feeeedddc..
..ffeedcdddc..
..feed..cddcb.
.Ofec....cdbO.
P.d........c.P'''
ART['fleche'] = '''
........GHHHHH
.........GHHHH
..........GHHG
.........HHGGG
........HHG.FG
.......HHG...F
......HHG.....
.....HHG......
....HHG.......
.GGHHG........
GHGHG.........
.GGGGF........
..FGGF........
...FF.........'''

ART['brise'] = '''
....qrrrrq....
.qrrkrrkrrrq..
qrsrrkkrrrrrq.
rssrrrrrrDrrqp
rsrrrrrrDCrrqp
qrkrsrrDCrkqp.
..krrrDCCrk...
..krsDCBrrk...
..krrrDCCrk...
..krrrrDCBk...
...rrrrrDB....
...uuuccuuu...
..qrrrrDCrqp..
..qrrqDBqqpp..'''

# --- Gunslinger : des pieces de fusil et des munitions ; chaque effet se lit sur ce que devient la balle --------
ART['fusil_degats'] = '''
...........hh.
.........hjih.
........hjjih.
.......eijiih.
......feeihh..
.....feeedh...
....feeedc....
.O.feeedc.....
.OPeeedc......
OPPYedc.......
.PYYPcb.......
OOPPPO........
.OOPOO........
..O.O.........'''
ART['fusil_cadence'] = '''
.....rrrr.....
......qq......
...qrrssrrq...
..qrsYYYYsrq..
.qrYYYYYYYYrq.
.rsYYYkYYYYsq.
qrYYYYkYYYYYqp
qrYYYYkYYYYYqp
qrYYYYjhhhYYqp
.rsYYYYYYYYsq.
.qrYYYYYYYYqp.
..qrsYYYYsqp..
...qqrrrrqp...
.....pppp.....'''
ART['fusil_balles'] = '''
...w....w.....
..www..www..w.
..wwv..wwv.www
.wwvv.wwvvwwvv
.wvvu.wvvuwvvu
.eddc.eddceddc
.fddc.fddcfddc
.fddc.fddcfddc
.fddc.fddcfddc
.fddc.fddcfddc
.fddc.fddcfddc
.eddc.eddceddc
.aaaa.aaaaaaaa
.dccb.dccbdccb'''
ART['fusil_feu'] = '''
......N.......
......NN......
...N..NON.....
...NN.NOON....
..NON.NOOON.N.
..NOONOOPON.NN
.NOOOOOPPOONON
.NOOPOPPPPOOON
.NOPPPPYYPPOON
.NOPPYYYYYPPON
.NOPPYYYYYPPON
..NOPPYYYPPON.
..MNOPPPPPONM.
...MMNNNNNMM..'''
ART['fusil_givre'] = '''
......HH......
...H..HH..H...
..HHG.HH.GHH..
.HHGGGYHGGGHH.
..GGHGYHGHGG..
...GGHYYHGG...
HHHHYYYYYYHHHH
HHHHYYYYYYHHHG
...GGHYYHGG...
..GGHGYHGHGF..
.HHGGGYHGGFGH.
..HGG.HH.GGH..
...H..HG..H...
......HG......'''
ART['fusil_perce'] = '''
.....ZZZzz....
.....Zzzyy....
.....zzzyx....
.....zyzyx....
.....kkzyx....
.O.Okkkkkk.f..
OPOeeeeeeeeff.
PPfeeeeeeeeeef
OPOddddddddde.
.O.Okkkkkk.d..
.....kkzyx....
.....zzyyx....
.....Zzzyx....
.....yyyxx....'''
ART['fusil_explosion'] = '''
..N....N...N..
.N.O..NO..O...
...NOOOOOOO.N.
.NOOPPOPPPOO..
..OPPPPPPPPON.
NOOPPYYYPPPO..
.OPPYYYYYPPOO.
.OPPYYYYYPPOON
.OOPPYYYPPPO..
N.OPPPPPPPOO..
..OOPPOPPOONN.
.N.NOOOOONN...
...N.NO..N.N..
..N...N.......'''
ART['fusil_tesla'] = '''
.......HHHHH..
......HHHHG...
.....HYHHG....
....HYYHG.....
...HYYHG......
..HYYHHHHHH...
.HYYYYYYHG....
.GGGHYYHG.....
....HYHG......
...HYHG.......
...HHG........
..HHG.........
..HG..........
..G...........'''
ART['fusil_ricochet'] = '''
zy..........dd
zyx........ded
zzx.......dedc
yzy......eedc.
zyxO....fcdb..
zzyPO..f......
yzxOPOf.......
zzyPYPO.......
zyxOPOf.......
yzyPO..f......
zzxO....f.....
zyy......f....
yzx.......f...
zyx........f..'''
ART['fusil_guide'] = '''
......hi......
......ii......
...hiiiiiih...
..hii.ih.iih..
.hi...ih...ih.
.ii........ii.
iiiii.YY.iiiii
hiiii.YY.hhiih
.ii........ih.
.hi...ii...ih.
..hii.ii.iih..
...hiiihiih...
......ih......
......hh......'''
ART['fusil_acide'] = '''
.....uvvu.....
.....tvut.....
.....srrq.....
.....sTrq.....
....srrrrq....
...srr..rrq...
..sSSSTSSSRq..
..rSTTSSSSRq..
.sSTTSSSTSSRq.
.rSTSSkSkSSRq.
.rSSSSSkSSRRq.
.rRSSSkSkSRRp.
..qRRRSSRRRp..
...qqqqqqpp...'''
ART['fusil_choc'] = '''
...f......f...
..fed.f..fed..
.feeed.d.eedc.
..edc.d.d.dc..
..d.c....c.d..
.....rrrr.....
...rssrrrrq...
..rssrrrrrqq..
..rsrrrrrrqq..
..rkkkkkkkkq..
..rkOOkkOOkq..
..rrkkrrkkqq..
..qrkkqqkkqp..
...qq.qq.qp...'''
ART['fusil_impact'] = '''
..........P...
.....Y.....P..
......Y..O..P.
..ddd..Y..O.P.
.deeeed.Y.O..P
deffeeed.Y.O.P
deeeeeeed.Y.OP
ddeeeeeed.Y.OP
cddeeeec.Y.O.P
.cddddc.Y.O..P
..ccc..Y..O.P.
......Y..O..P.
.....Y.....P..
..........P...'''
ART['fusil_vampire'] = '''
..iii....iih..
.ijjiiiiiiiih.
ijYjiiiiiiiihh
ijjiiiiiiiiihh
iiYYnkkkkYnihh
hiYYnkkkkYnihg
.hYYnk..kYnhg.
.hiYnk..kYngg.
..hYn....nmg..
...hm.ii.mg...
....h.ii.g....
......ii......
.....ihhh.....
......hh......'''
ART['fusil_achever'] = '''
....oooonm....
..ooonnnnnmm..
.ooonnnnnnnmm.
.onnnnnnnnnmm.
oonnnnnnnnnnml
onkkknnnkkknml
onkikknkkiknml
onnkknkknkknml
.nnnnnkknnnml.
.mnnnnnnnnmml.
..mmonnonnml..
...mnmnmnml...
...mkmkmkml...
....mmlmll....'''
ART['fusil_critique'] = '''
......ff......
......fe......
.d...fYfe...d.
..e..fYfe..d..
...edfYYfde...
...dfYYYYfd...
.fffYYYYYYfee.
ffYYYYYYYYYYed
.eefYYYYYYfdd.
...efYYYYfd...
...defYYfdc...
..d..eYfd..c..
.d...efed...c.
......ed......'''
ART['fusil_tambour'] = '''
.....qrrq.....
...qrrssrrq...
..qrskkrrsrqp.
.qrskdckrrrrq.
.rrskcckrkkrqp
qrkkrrrrkdckqp
rrkdckppkcckqp
qrkcckpprkkrqp
qrrkkrrrrrrqqp
.rrrrkkrkkrqp.
.qrrkdckdckqp.
..qrkcckcckp..
...qqkkqkkp...
.....pppp.....'''
ART['fusil_poche'] = '''
...w...w...w..
..wwv.wwv.wwv.
..wvv.wvv.wvv.
..edc.edc.edc.
..edc.edc.edc.
.wwwwwwwwwwwv.
wwvvvvvvvvvvvu
wvuvvvddvvvuvu
wvvuuudcuuuvvu
wvvvvvcbvvvvvu
wvvvvvvvvvvvvu
wvvvvvvvvvvvuu
.vvvvvvvvvvuu.
..uuuuuuuuuu..'''
ART['carte_visee'] = '''
......qr......
......qr......
....pqrrrq....
...qr....qp...
..qr......qp..
..r........q..
rrr...jj...qqq
qqq...ih...ppp
..q........p..
..qq......qp..
...qq....qp...
....qqqpqp....
......qp......
......qp......'''
ART['fusil_rivet'] = '''
....qrrrrq....
...qrssssrq...
..qrssrrrrrq..
.qrssrrrrrrrq.
qrssrrkkkrrrqp
rssrrkaaakrrqp
rsrrrkabakrqqp
rrrrrkbbakrqqp
qrrrrrkkkrrqpp
.qrrrrrrrrqqp.
..qrrrrrrqqp..
...qqqqqqpp...
....pppppp....'''
ART['fusil_serrure'] = '''
....qrrrrq....
...qrssrrrq...
..qrr....rqp..
..rrq....qrp..
..rrq....qrp..
..rrq....qrp..
.deeeeeeeeddc.
.eeddddddddcc.
.edddakkaddcc.
.edddkkkkdccb.
.edddakkadccb.
.dddddkkdcccb.
.ddccckkcccbb.
.ccbbbbbbbbbb.'''
ART['fusil_breche'] = '''
.uvvvu.uvvvut.
uvwvvu..uvvvut
vwwvu.OO.uvvut
vwvv.OPPO.vvut
qqrqOPYPPOqqqp
vwvu.PYYPO.vut
vwv.OPYYYPO.ut
vvu.OPYYPPO.ut
vwvu.PPYPO.uut
qqrqpOPPOpqqqp
vwvu..OO..vdut
vwvvu....uvvut
vwwvvu..uvvvut
uvvvut..tuvuut'''
ART['fusil_objets'] = '''
..............
...uvvvvvvut..
..uvwwwwvvvut.
.uvwwwwwwvvvut
.vwwwwwwwvvvut
.vvvvvvvvvvvut
.ccccceeccccbb
.dddddkkddddcb
.uvvvvkkvvvuut
.uwwwwccwwvuut
.uwvvvvvvvvuut
.uvvvvvvvvuutt
.cbbbbbbbbbbba
.t..........t.'''
ART['fusil_choix'] = '''
......ff......
.....feee.....
....feeeed....
...feeeeeed...
..feeeeeeeed..
.feeeeeeeeeed.
.eeeeeeeedddc.
.ccc.eeedcbbb.
.....eeed.....
.....eedd.....
.....eedd.....
.....eddc.....
.....dddc.....
.....cbbb.....'''

# --- Assassin ---------------------------------------------------------------------------------
ART['dash_on'] = '''
..............
.D...D........
.DC..DC.......
..DCB.DCB.....
...DCB.DCB....
....DCB.DCB...
.D..DDCB.DDCB.
..DCCDDCCBDDCB
....DCCB.DCCB.
...DCB..DCB...
..DCB..DCB....
.DCB..DCB.....
.CB...CB......
..............'''
ART['dash_crit'] = '''
...........gi.
.i.......gijj.
.ji.....gijji.
..ji...gijji..
...i..rsjji...
.....rssri....
....rssrq.i...
...rssrq..ji..
..qssrq....ji.
.pqqrq......i.
..pqqp........
.tupqqp.......
tuv..pp.......
.ut...........'''
ART['dague_vitesse'] = '''
...........YYs
.........YYssr
........YssrYs
CCCC...YssrYs.
......YssrYs..
..CCDYssrYs...
....YssrYs....
CCD.qsrYs.....
....qqrrqq....
....vu.qq.....
...vu.........
..vu..........
..t...........'''
ART['dague_paire'] = '''
Y............Y
YY..........sY
YsY........Ysr
rsYY......Yssr
.rsYY....Yssr.
..rsYY..Yssr..
...rsYYYssr...
....rsYssr....
....rssssr....
..qqrqvvqrqq..
...qvu..uvq...
..vu......uv..
.vt........tv.'''
ART['ombre_pret'] = '''
.....BBBB.....
...BCCCCBBA...
..BCCBBBBBBA..
.BCCBBBBBBBAA.
.BCBkkkkkkBBA.
BCBkkkkkkkkBAA
BCBkkkkkkkkBAA
BCBkDDkkDDkBAA
BCBkkkkkkkkBAA
.BBBkkkkkkBBA.
.BCBBkkkkBBBA.
BCCBBBkkBBBBAA
BCBBBBBBBBBAAA
BBBAABBAABAAAA'''
ART['ombre_cache'] = '''
.....DDDD.....
...DDCCCCCB...
..DCCCCCCCCB..
.DCCCCCCCCCBB.
.DCCkkkkkkCCB.
DCCkkkkkkkkCBB
DCCkkkkkkkkCBB
DCCkYYkkYYkCBB
DCCkkkkkkkkCBB
.DCCkkkkkkCCB.
.DCCCkkkkCCCB.
DCCCCCkkCCCCBB
DCCCCCCCCCCBBB
CCCBBCCBBCBBBB'''
ART['ombre_vu'] = '''
..............
.i....i.....i.
..i...i....i..
....jjiihh....
..jjnoooonhh..
.jnooohioonnh.
jnoooikkionnmh
jnoooikkionnmh
.hnooohioonmg.
..hhnnnnnmgg..
....hhhggg....
..i...i....i..
.i....i.....i.
..............'''

# --- Chronomancer -----------------------------------------------------------------------------
ART['temps_echo'] = '''
....VWW..deed.
...VWVV.deeedc
...VVU..deedcc
...VVU..deddcc
....VU...ddcc.
..VWWV.deeedc.
.VWVVU.eeeeddc
.VWVU.deeeedcc
.VWVU.deeddccc
.VVVU.deeddccb
..VV...deddcc.
..VVU..deddcb.
..VUU..dd.dcb.
..VU...dc..cb.'''
ART['temps_echo_fort'] = '''
W...XXX..ffff.
...XWWW.feffed
.W.WWV..fefeed
...WWV..fffeed
....WV...feed.
..XXWW.ffffed.
.XWWWV.fffffed
.XWWV.fffffeed
.XWWV.fffeeedd
.WWWV.fffeeedc
..WW...ffeedd.
W.WWV..ffeedc.
..WVV..fe.edc.
W.WV...ed..dc.'''
ART['temps_retour'] = '''
.....deeed....
...deeeeeeed..
..dedEEEEEded.
..eEFFFYFFEEed
.....FFYFFFEed
e..eEFFYFFFEdd
eeeEFFFYFFFEdc
.eeEFFFYXXXEdc
..dEFFFFFFFEdc
...EEFFFFFEEc.
.dcdEEEEEEEdc.
..dcddEEEddc..
...ddccccdc...
.....cccc.....'''

# --- Colossus ---------------------------------------------------------------------------------
ART['pierre_prete'] = '''
...yzZZZzzy...
..yzZZzzzzyy..
.yzZzzzzzzzyx.
.yzzzzzzzzyyx.
.yyyyyyyyyyyx.
.xkkkkzykkkkx.
.ykOPOzyOPOkx.
.yzkkzzykkyyx.
.yzzzzzyyzyyx.
.yzzzzyyyzyxx.
.yzkkkkkkkyxx.
.yzzzzzzzyyxx.
..yyzzzyyyxx..
...xxyyyxxx...'''
ART['pierre_eclat'] = '''
ZZ....O....ZZy
Zzy..OO...ZZzy
.zyx..O..ZZzy.
..yx.OPO.zyx..
.....OPPO.x...
.O..OPYPPOO...
OOOPPYYYPPOOO.
..OOPYYYPPO.O.
....OPYPPO....
.ZZy.OPPO.zy..
ZZzyx.OO.ZZzy.
Zzyyx.O.ZZzzyx
.yyx..O..zyyx.
..x.......xx..'''
ART['pierre_replique'] = '''
.....zZZz.....
....zZZzzyO...
...zZZzOzzyy..
..zZzzOPzzyyx.
.zzzzOPOzzyyx.
.zzzzzOPOyyyx.
.yzzzzOPzyyxx.
..yzzzzOyyxx..
...yyuvuyxx...
O...tvvu......
.O...vvu..O...
.....vvu.O....
OO..tvvut..OO.
.....uuu......'''
ART['monument'] = '''
.....zZZy.....
....zZZzzy....
....zZkkyy....
....zzkkyy....
...zZzzzyyx...
...zZOOOyyx...
...zzzOzyyx...
...zzOOOyyx...
...zzzOzyyx...
..zZzzzzyyyx..
..yyyyyyyyyx..
.zZZzzzzzyyyx.
zZzzzzzzzyyyxx
yyyyyyyyxxxxxx'''

# --- Hexeater : une gueule a chaque etape ---------------------------------------------------------
ART['hex_gueule'] = '''
....CCDDCC....
..CDDCCCCCBB..
.CDCCCCCCCCBB.
.DCCCCCCCCCBB.
CDCWWCCCWWCBBA
CCCCWWCWWCCBBA
CCCCCCCCCCCBBA
CknknknnknkkBA
CkkkkkkkkkkkBA
BkkgihiihhgkBA
.knkgghggnkkA.
.BknknkknknBA.
..BBkkkkkBAA..
....BBBAAA....'''
ART['hex_fourche'] = '''
.....CDCB.....
....CDCCCB....
....CXCCXB....
....CkkkkB....
....CnkknA....
.....BhhA.....
..............
.CDCB....CDCB.
CDCCCB..CDCCCB
CXCCXB..CXCCXB
CkkkkB..CkkkkB
CnkknA..CnkknA
.BhhA....BhhA.'''
ART['hex_piste'] = '''
.......CDDCC..
......CDCCCCB.
.....CDCCCCCCB
..W..CXWCCCWXB
..VW.CCXWCWXCB
.W.WXCkkkkkkkA
.VWXXBkokkokkA
..VWXBkghhgkkA
W.VWWVBknkknA.
VWVWWWVBBBAA..
.VWWWVVU......
..VWVVU..W....
.VWVVU........
VVUU..........'''
ART['hex_eclat'] = '''
W.....WW.....W
VW....XW....WV
.VW..CDDC..WV.
..VCDDCCCCBV..
...CDCCCCCB...
..CXWCCCWXCB..
.WCCXWCWXCCBW.
WWCkkkkkkkkBVV
.VCkokkokkokU.
..BkghiihgkA..
...BknkknkA...
..VWBBBAAAVU..
.VV...WU...VU.
VV....VU....VU'''
ART['hex_devore'] = '''
no..........no
nno.CDDCCC.nnm
.nnDDCCCCCCnm.
..CXWCCCCWXB..
.CCCXWCCWXCBB.
CkkkkkkkkkkkkA
CknokkoookkonA
CkkokYooonkokA
CkkkkokokokkkA
BkgkkooonnkhkA
BkhgkkokokghkA
BknhhggggghnkA
.BonkkkkkkonA.
..BBBBBBAAAA..'''
ART['hex_ferme'] = '''
......WW......
...W..WV..W...
....CDDDCC....
.W.DCCCCCCB.V.
..DCCCCCCCBB..
..CWWCCCWWCB..
.CCCWWCWWCCBA.
.CCCCCCCCCCBA.
.CnknknknknBA.
.CknknknknkBA.
..CBBBBBBBBA..
...BBBBBAAA...
.V...BAAA...V.
......VU......'''
ART['hex_fletri'] = '''
.....QRRQ.....
....RSSSRQ....
...RSTSSSRQ...
..RSTSSSSSRQ..
..RSSkSSkSRQ..
..RSkkSSkkRQ..
..RSSSkkSSRQ..
...RSSSSSRQ...
...QkSkSkRQ...
....QRQRQQ....
.VW..QQQ...VW.
.VVWW...VWWVU.
...VVWWWVVU...
.....VVUU.....'''

# --- Thanaturge ---------------------------------------------------------------------------------
ART['mur_brise'] = '''
Zzzy.Zzzzy.Zzy
zzyx.zzzyx.zyx
yxxx.yyxx..yxx
......GG......
zy.Z.GHHG..zzy
yx..GHYYHG.zyx
x..GHYYYYHGG..
....HYYYYHG.xx
Zy.GGHYYHG....
zyx..GHHG..Zzy
yxx.y.GG.x.zyx
..........x...
Zzzy.Zzzy.Zzzy
zyyx.zyyx.yyxx'''


# le sceau de la jauge, 11 x 11
SEAL = '''
..eeedd..
.edeeddc.
eddefdddc
eedefeddc
effffffdc
ddeefeddb
dddefdccb
.dddeccb.
..ccbbb..'''

# --- sorts, 18 x 18 : un corps plein, comme les sorts a silhouette du jeu ------------------------------
DASH = '''
..........CCCB..
.........CDDCCB.
.D..D...CDkkkCB.
..DC.DC.CkXkXkB.
....CB..CCkkkB..
.DDC..CCDCCCB...
...CCCDDCCCCBrss
.DC...DCCCBBrsss
..CB.DCCCCB.qrr.
....DCBCCCB.....
.DDCCB.CCCBB....
...CB.CCBBCBB...
.DC..CCB..BCCB..
....CCB....BCB..
...CCB......BCB.
..BBB........BB.'''
STONE = '''
.....ZZZzzy.....
....ZZzzzzyy....
....zOPzOPyy....
....zzzzzyyy....
.ZZz.zkkkky.zyy.
ZZzzz.zyyx.zzyyx
Zzzzzzzzzzzzzyyx
zzzyZzzOzzzyzyyx
zzyyzzzOPzzyxyyx
.zyxzZzzOzyyxyx.
.zzzzzzOOzzzzyx.
.xzzzzzzzzzzyyx.
..xxyzzzzzyyxx..
....zzzyzzyx....
...zzzyxkzzyx...
...zzyyx.zyyyx..'''

# le Voile des ames du Thanaturge : son linceul violet, deux yeux d'ame, l'ourlet qui part en flammes
ART['voile_ames'] = '''
.....BCCB.....
....BCDCCB....
...BCDCCCBA...
...BCkkkkBA...
..BCCkLkLkBA..
..BCCkkkkkBA..
..BCDCkkkCBA..
..BCDCCCCCBA..
.BCDCCCDCCCBA.
.BCCCBCDCBCBA.
.BCDCBCCCBCCBA
.KCCBKCCBKCCKA
.LKBJLKBJLKBLJ
..J..J.K..J.K.'''

# --- le sort du Hexeater, 18 x 18 : une image par forme (trait, fourche, traque, eclat, gueule), et la petite tete du bouton Devour, 11 x 11
HEXES = ['''
.....CDDDCC.....
...CDDDDCCCCB...
..CDDDCCCCCCCB..
.CDDCCCCCCCCCBB.
.CDXWCCCCCCWXBB.
CDCCXXWCCWXXCBBA
CCCCCWWCCWWCCBBA
CCCCCCCCCCCCCBBA
CkkkkkkkkkkkkkBA
CkoonkoonkoonkBA
CkonkkonkkonkkBA
BkknkkknkkknkkBA
.BkghhiiihhgkkA.
.BBkonkkkonkkBA.
..BBonkkkonkAA..
....BBBBAAAA....''', '''
.....CDDCC......
....CDCCCCB.....
....CXCCCXB.....
....CkkkkkB.....
....CkokokA.....
....BkhihkA.....
.....BBBAA......
................
.CDDCC....CDDCC.
CDCCCCB..CDCCCCB
CXCCCXB..CXCCCXB
CkkkkkB..CkkkkkB
CkokokA..CkokokA
BkhihkA..BkhihkA
.BBBAA....BBBAA.''', '''
........CDDDCC..
.......CDDCCCCB.
......CDDCCCCCCB
......CDXWCCCWXB
..W..WCCCXWCWXCB
..VW.WCkkkkkkkkB
...VWXCkonkonkoB
.W.WXWCkkkkknkkA
.VWXXWVBkhiihkkA
..VWXWWVBnkonkA.
W.VWWXWVVBBBAA..
VWVWWWWVVU......
.VWWWVVVU.......
..VWVVVU..WU....
.VWVVU..........
VVUU............''', '''
W.......W......W
VW.....WXW....WV
.VWW...WWV..WWV.
..VWCDDDDCCCWV..
...CDDDCCCCCB...
..CDXWCCCCWXCB..
..CDCXWCCWXCCB..
.WCCCCCCCCCCCBW.
WWCkkkkkkkkkkBVV
.VCkonkonkonkBU.
..CkknkkkknkkA..
..BkkghiihgkkA..
...BnkonkonkA...
..VWBBBBAAAAVU..
.VWV...WVU..VVU.
VV......U.....VU''', '''
no............no
nno..........nnm
.nnCDDDDCCCCnnm.
..CDDDCCCCCCCB..
.CDXXWCCCCWXXCB.
CDCCWXXCCXXWCCBA
CCCCCCCCCCCCCBBA
CkkkkkkkkkkkkkkA
CkoonkoonkoonkkA
CkoonkoonkoonkkA
BkkonkkonkkonkkA
BkkghhiiiiihhgkA
BknkghhiiihhgnkA
BkonkknokknokonA
.BnokonokonokBA.
..BBBBBBBBAAAA..''']
HEX_FACE = '''
..CDDCC..
.CDCCCCB.
CDXCCCXCB
CCWXCXWCB
CkkkkkkkB
CkokokokA
BkhiihhkA
.BkkkkkA.
..BBBAA..'''
HEX_SHUT = HEX_FACE.replace('CkkkkkkkB\nCkokokokA\nBkhiihhkA', 'CCCCCCCCB\nCokokokoA\nBCBBBBBBA')

# --- objets, 18 x 18 : les bottes du Gunslinger et les jambieres du Colosse, de profil comme celles du jeu
PAL.update(zip('123', hexa('1e2848 304476 506ca6')))                    # drap bleu du manteau
BOOTS = '''
....33222221....
....32222211....
...322222211....
..wwvvvvvvvuuu..
..vvuvuuvuuuut..
...uttuuttttt...
....vuuvuut.....
....vuuuuut.....
....vuvuutt.....
....vuuuuut.....
...bdedcbcdbb...
...vvuuuvuut....
...wvuuvuuuuut..
...vuuvuuuvuuut.
...uuuuuuuuuuutt
...tttttk.tttttt'''
GREAVES = '''
....ZZzzzzyy....
....Zzzzyzyx....
...ZZzzzzzzyx...
...ZzzPOzzzyx...
...zzzOPzzyyx...
...yyyyyyyyxx...
....kNOkONkk....
....Zzzzzyyx....
....zzyzzzyx....
....zzzzzyyx....
...ZZzzzzzyyx...
..RSzzzzzzzzyyx.
..RRzzyzzyzzzyyx
..zzzzzzzzzzzyyx
..zyzzyzzzyzzyyx
..xxxxxkxxxxkxxx'''

# --- classes, 27 x 27 : un objet qui resume la classe, jamais un visage (aureole ailee, lanterne d'ames, fusil, sablier, bouclier au coeur d'ambre,
# grimoire mordu) ; l'Assassin se compose avec ses objets (icones.py)
CLASSES = {}
CLASSES['Sanctifier'] = '''
............f
...........eed
oo.........eed.........oo
ooo.......eehdd.......oon
nooo......ehihd......ooon
.nooo....eehXigd....ooon
oonooo...ehXjihd...ooonon
ooonooo..ehjjihc..ooonoon
.nooonoo.ehjihgc.oononon
..nooonoo.ehihc.oonooon
oo.nnoono.edhdc.onoonn.on
nooonnonn.eeddc.nnonnooon
.nnooonnneeeeddcnnnooonm
...mnnneeefffeeddcnnnm
....meeeedddddddddccm
...eeddcb.......bccddc
..eed...............dcb
.eed.................dcb
.eed.................dcb
.eeed...............ddcb
.deeeed...........ddddcb
..defffeeeeeeeeeeeddddc
...ddeeeffffeeeeedddcc
.....ccdddddddddccbb
.........bbbbbbb'''
CLASSES['Thanaturge'] = '''
...........ooon
..........oo..mm
..........on..ml
...........nmml
.........BCDDCCBB
.......BCDDDCCCCBB
......CDDCCCCCCCBBB
.....CDDCCCCCCCCBBBA
....kkkkkkkkkkkkkkkkk
....oonIIIIIKIIIIIonm
.....onIIIIKKIIIIInm
.....onIIIIKLKIIIInm
.....onIKIKLLKIKIInm
.....onIKKKLLLKKIInm
.....onIKLLYLLLKIInm
.....onIKLYYYLLKIInm
.....onJKLYYYYLKJInm
.....onJKLYYYYLKJInm
.....onIJKLYYLKJIInm
.....onIIJKKKKJIIInm
....oonIIIJJJJIIIIonm
....kkkkkkkkkkkkkkkkk
....CDDDCCCCCCCCCBBBA
...CDDCCCCCCCCCCCCBBBA
...BBBBBBBBBAAAAAAAAAA'''
CLASSES['Chronomancer'] = '''
...cdeeeeeeeeeeeeeddc
..cdefffffeeeeeeeeeddcb
..bcccccccccccccccccbba
....ed.GHHGGGGGGGF.db
....ed.HHYGGGGGGGF.db
....ed.HYGGGGGGGFF.db
....ed.HWWWXWWWVVF.db
....ed.GWWXWWWWVVF.db
....ed..GWWWWWVVF..db
....ed...GWWWVVF...db
....ed....GWWVF....db
....ed.....GWF.....db
....ed.....HWF.....db
....ed....HGWFF....db
....ed...HGGWGFF...db
....ed..HYGGWGGFF..db
....ed.HHGGGWGGGFF.db
....ed.HYGGGWGGGGF.db
....ed.HGGGWXWGGGF.db
....ed.HGGWXWWVGGF.db
....ed.GGWXWWWVVGF.db
....ed.GWWWWWWVVVF.db
..cdeeeeeeeeeeeeeeeddcb
..cdeffeeeeeeeeeedddccb
..abbbbbbbbbbbbbbbbbbaa'''
CLASSES['Colossus'] = '''
...ZZZ...ZZZZZZZ...ZZZ
..ZzzzZxZzZzzzZzZxZzzzZ
..ZzzzzxZzzzzzzzZxzkzzZ
..Zzzzzzzzxxxxxzzzkzzzz
..Zzzxxxxxyyzyyxxxkxzzz
..Zzzxyyzyyyyyyzykyxyzz
..Zzzxyyykkkykkkyyzyyzz
..ZzzxyzkOPOkOOOkyyyxxx
..ZzzxykOPYPOPPOOkyyyzz
..xxxxzkPYYPPPPONkyyyzz
..ZzzxykOPPPPPOONkyyyzz
..ZzzxykOPPPPOONNkyyyzz
..ZzRzxykOPPOONNkyyyyzz
...RSRxyykOOONNkyyyyzz
...RSSRzyykONNkyyyyyzz
...ZRRzyyyzkNkyyyyxxxz
....Zzyyykyykzyyyyyzz
....xxxykzyyyyyyyyyzz
.....zzykyyyzyyyyyzz
......zzykyyyyyyyzz
.......zzyyyyyyyzz
........zzyyyyyzz
.........zzzyzzz
..........zzzzz
............z'''
CLASSES['Hexeater'] = '''
...CBkDDDDDDDDDDDDno
..DCBkDCCCCCCCCCCno
..DCBkDCCCCCCCCCno
..DCBkDCCCCCCCCCno
..edckDCCCCCCCCCCno
..edckDCCCCCCCCno
..DCBkDCCCCCCCno
..DCBkDCCCCCCCno
..DCBkDCCCCCCCno
..DCBkDCCCCCCCCno
..DCBkDCCCCCCCCCCno
..DCBkDCCCCeCCCCno
..DCBkDCCCeXdCCCno
..DCBkDCCeXXWdCCCno
..DCBkDCeXYXWVcCCCCno
..DCBkDeXXXWWVVcCCCBmoo
..DCBkDCdXWWVVcCCCCBnmB
..edckDCCdWVVbCCCCCBnmB
..edckDCCCdVbCCCCCCBmlB
..DCBkDCCCCbCCCCCCCBnmB
..DCBkDCCCCCCCCCCCCBnmB
..DCBkDBBBBBBBBBBBBBmlB
..nnnnmnnnnnmnnnnnmnnmB
..BBBBBBBBBBBBBBBBBBnmA
...AAAAAAAAAAAAAAAAAml'''

# --- pouvoirs des armes legendaires --------------------------------------------------------------------
ART['legende_dyrnwyn'] = '''
.....PYYP.....
....OPYYPO....
.P..OPYYPO..P.
....OPYYPO....
....OPYYPO....
..O.OPYYPO.O..
....OPYYPO....
....OPYYPO....
.O..OPYYPO..O.
..O.OPYYPO.O..
..NNOPYYPONN..
.NNOPPYYPPONN.
MNOOPPPPPPOONM
.MMNNNNNNNNMM.'''
ART['legende_gungnir'] = '''
....CCDDDC....
..CCDWWDDCCB..
.CDWWCCCCWDCB.
.CDWCBBBBCWCB.
CDWCBkkkkBCDCB
CDWCkkkkkkBDCB
CDDCkkkkkkBDCB
CDDCkkkkkkBCCB
CDDCkkkkkkBCCB
CCDDBkkkkBCCBB
.CCDCBBBBCCCB.
.BCDDCCCCCCBB.
..BBCCCCCCBB..
....BBBBBB....'''
ART['legende_khryselakatos'] = '''
.........f...e
....e...fe..ed
...ed..fe..ed.
...d..fe..ed..
.....fe..ed...
.fe.ffe.ed....
.fYffYfed...e.
..fYYYYfe..ed.
.ffYYYYYfe.d..
fYYYYYYfe.....
.eefYYffe.....
...eYfeefe....
...ef...ee....
...e..........'''
ART['legende_parashu'] = '''
....hhiN......
.......NNO....
.........NOP..
..........OPP.
...........OPP
...........OPY
...........OPY
...........PYY
..........OPYP
..i......OPPP.
.iji....NPPO..
hiihi.iNOOO...
.hhiihNNNN....
...hhhhh......'''
ART['legende_sharur'] = '''
......GHHHHH..
.....GHHYHG...
....GHHYHG....
...GHHYHG.....
..GHHYHHHHH...
.GHHHYYYYHG...
.....GHYHG..H.
....GHYHG..H..
...GHYHG......
...GYHG..H....
..GYHG..H.....
..GHG.........
.GHG....H.....
.GG...........'''


def draw(name, **k): return paint(ART[name], **k)


if __name__ == '__main__':
    import sys
    names = [n for n in ART if ART[n]]
    cols = 10; cell = 140; rows = (len(names) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * cell, rows * (cell + 40)), (58, 50, 66))
    for i, n in enumerate(names):
        im = draw(n); x, y = i % cols * cell, i // cols * (cell + 40)
        z = im.resize((128, 128), 0); sheet.paste(z, (x + 4, y + 4), z)
        z = im.resize((32, 32), 0); sheet.paste(z, (x + 4, y + 138), z)
        z = off(im).resize((32, 32), 0); sheet.paste(z, (x + 44, y + 138), z)
    sheet.save(sys.argv[1])

# --- le fusil du Gunslinger : un mousquet a chargeur ; silex de cristal bleu, fut de noyer, capucine et gueule de bronze ---
# --- fusil : la visee libre (la mire de fer) et le tir a la tete (un gobelin touche au front) ---
ART['fusil_visee'] = '''
......qr......
......qr......
....pqrrrq....
...qr....qp...
..qr......qp..
..r........q..
rrr...jj...qqq
qqq...ih...ppp
..q........p..
..qq......qp..
...qq....qp...
....qqqpqp....
......qp......
......qp......'''
ART['fusil_tete'] = '''
.....SSS......
...SSTTSSR....
..STTShSSRR...
..STSijhSRR...
S.SSShihSRR.R.
SSSSSShSSRRRR.
.SRSSSSSSRRR..
..SkkSSkkRR...
..SkcSSkcRQ...
..RSSRRSRRQ...
...RRRRRRQ....
...RoRRoRQ....
....RRRQQ.....
.....QQQ......'''

RIFLE = '''
..............f.
.............2fe
............134d
...........235..
.........fe34...
....122..2fd....
...1YH4.23wed...
...3HG5234wvc...
...54.234wvvu...
....42345wvu....
.....3455vu.....
....ww556u43....
...wwvuuv.443...
.fwwvu.uvu.5ed..
ffwvu..uuv..d...
.eedu...tu......'''
RIFLE_LOGO = '''
.....................f...
.....................fe..
....................12ed.
...................2434dc
..................13555..
.................1344....
...............ff445.....
........122..2.2ee5......
.......1YH..24234ed......
......2HHG..32335wdc.....
......3.HG..3345wvuc.....
......43...2345vvvu......
.......4322335wvvu.......
........43345vvvu........
........234554uu.........
........344556u33........
.......ww5556u442........
......wwuuv6u.5433.......
....wwwvut.uv.44433ee....
...wwwvut.uuv..543dd.....
.fwwwvvt..tuv....dd......
ffewvvu...tuvv...........
.eeeuuu....uuv...........
..eddut....tuv...........
...dcc.....tu............'''
