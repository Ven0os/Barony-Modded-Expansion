import os
"""Donnees du mod : polices accentuees, icones, descriptions, raccourcis.
usage : python assets.py <jeu d'origine (lecture seule)> <dossier du mod>"""
import json, os, re, struct, sys
from PIL import Image

SRC, DST = sys.argv[1], sys.argv[2]


def origine(p):
    """fichier du jeu d'origine : l'installateur en garde une copie quand il le remplace"""
    kept = SRC + '/backup_before_mod' + p
    return kept if os.path.exists(kept) else SRC + p

CS = 'images/ui/Main Menus/Play/PlayerCreation/ClassSelection/'

# --- polices : ajoute les lettres accentuees francaises en glyphes composites ---------
ACCENTS = {  # accent -> pixels (colonne, ligne au-dessus de la lettre), largeur
    'acute': ([(2, 1), (1, 0)], 3), 'grave': ([(0, 1), (1, 0)], 3),
    'circ': ([(0, 0), (1, 1), (2, 0)], 3), 'diaer': ([(0, 0), (2, 0)], 3),
    'cedil': ([(1, -1), (0, -2)], 2),
}
LETTERS = {
    'é': ('e', 'acute'), 'è': ('e', 'grave'), 'ê': ('e', 'circ'), 'ë': ('e', 'diaer'),
    'à': ('a', 'grave'), 'â': ('a', 'circ'), 'ù': ('u', 'grave'), 'û': ('u', 'circ'),
    'ô': ('o', 'circ'), 'î': ('ı', 'circ'), 'ï': ('ı', 'diaer'), 'ç': ('c', 'cedil'),
    'É': ('E', 'acute'), 'È': ('E', 'grave'), 'À': ('A', 'grave'), 'Ê': ('E', 'circ'), 'Ç': ('C', 'cedil'),
}


def tables(b):
    n = struct.unpack('>H', b[4:6])[0]
    t = {}
    for i in range(n):
        tag, _, o, l = struct.unpack('>4sLLL', b[12 + 16 * i:28 + 16 * i])
        t[tag.decode()] = b[o:o + l]
    return b[:4], t


def read_cmap(c):
    m = {}
    for i in range(struct.unpack('>H', c[2:4])[0]):
        o = struct.unpack('>L', c[8 + 8 * i:12 + 8 * i])[0]
        if struct.unpack('>H', c[o:o + 2])[0] != 4:
            continue
        x = struct.unpack('>H', c[o + 6:o + 8])[0] // 2
        a = lambda p, f='H': struct.unpack('>%d%s' % (x, f), c[p:p + 2 * x])
        end, start, delta, rng = a(o + 14), a(o + 16 + 2 * x), a(o + 16 + 4 * x, 'h'), a(o + 16 + 6 * x)
        for k in range(x):
            for ch in range(start[k], end[k] + 1):
                if ch == 0xFFFF:
                    continue
                if rng[k] == 0:
                    g = (ch + delta[k]) & 0xFFFF
                else:
                    p = o + 16 + 6 * x + 2 * k + rng[k] + 2 * (ch - start[k])
                    g = struct.unpack('>H', c[p:p + 2])[0]
                    g = (g + delta[k]) & 0xFFFF if g else 0
                if g:
                    m.setdefault(ch, g)
    return m


def write_cmap(m):
    segs = []
    for ch in sorted(m):
        if segs and segs[-1][1] == ch - 1 and m[ch] - ch == segs[-1][2]:
            segs[-1][1] = ch
        else:
            segs.append([ch, ch, m[ch] - ch])
    segs.append([0xFFFF, 0xFFFF, 1])
    n = len(segs)
    p = 1
    while p * 2 <= n:
        p *= 2
    e = p.bit_length() - 1
    body = struct.pack('>HHHH', 2 * n, 2 * p, e, 2 * (n - p))
    body += b''.join(struct.pack('>H', s[1]) for s in segs) + b'\0\0'
    body += b''.join(struct.pack('>H', s[0]) for s in segs)
    body += b''.join(struct.pack('>H', s[2] & 0xFFFF) for s in segs) + b'\0\0' * n
    sub = struct.pack('>HHH', 4, len(body) + 6, 0) + body
    return struct.pack('>HH', 0, 2) + struct.pack('>HHL', 0, 3, 20) + struct.pack('>HHL', 3, 1, 20) + sub


def rects_glyph(rects):
    """glyphe simple fait de rectangles (x0,y0,x1,y1)"""
    pts = []
    for x0, y0, x1, y1 in rects:
        pts += [(x0, y0), (x0, y1), (x1, y1), (x1, y0)]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    out = struct.pack('>hhhhh', len(rects), min(xs), min(ys), max(xs), max(ys))
    out += b''.join(struct.pack('>H', 4 * i + 3) for i in range(len(rects))) + b'\0\0' + b'\x01' * len(pts)
    for k in (0, 1):
        prev = 0
        for p in pts:
            out += struct.pack('>h', p[k] - prev)
            prev = p[k]
    return out + b'\0' * (-len(out) % 4)


def accent_font(path_in, path_out):
    ver, t = tables(open(path_in, 'rb').read())
    head = bytearray(t['head'])
    n = struct.unpack('>H', t['maxp'][4:6])[0]
    longloca = struct.unpack('>h', head[50:52])[0]
    loca = struct.unpack('>%dL' % (n + 1), t['loca'][:4 * (n + 1)]) if longloca else \
        [2 * v for v in struct.unpack('>%dH' % (n + 1), t['loca'][:2 * (n + 1)])]
    glyphs = [t['glyf'][loca[i]:loca[i + 1]] for i in range(n)]
    nh = struct.unpack('>H', t['hhea'][34:36])[0]
    hm = [struct.unpack('>Hh', t['hmtx'][4 * i:4 * i + 4]) for i in range(nh)]
    for i in range(n - nh):
        hm.append((hm[nh - 1][0], struct.unpack('>h', t['hmtx'][4 * nh + 2 * i:4 * nh + 2 * i + 2])[0]))
    cm = read_cmap(t['cmap'])
    box = lambda ch: struct.unpack('>hhhh', glyphs[cm[ord(ch)]][2:10])
    # taille d'un pixel : la largeur du point du i / du point final
    x0, y0, x1, y1 = box('.')
    bar = box('|') if ord('|') in cm else (x0, y0, x1, y1)
    px = min(x1 - x0, y1 - y0, bar[2] - bar[0])
    ex, ey, eX, eY = box('e')
    added = []
    # certaines polices ont ces lettres mais vides ou en pave : on les refait
    def fake(ch):
        d = glyphs[cm[ord(ch)]] if ord(ch) in cm else b''
        return len(d) == 0 or (len(d) <= 24 and struct.unpack('>h', d[:2])[0] == 1)
    blocks = {glyphs[cm[ord(ch)]] for ch in LETTERS if ord(ch) in cm and fake(ch)}
    for ch in LETTERS:
        if ord(ch) in cm and fake(ch):
            del cm[ord(ch)]
    if ord('ı') in cm and (not glyphs[cm[ord('ı')]] or glyphs[cm[ord('ı')]] in blocks):
        del cm[ord('ı')]

    def add(ch, data, adv, lsb):
        glyphs.append(data)
        hm.append((adv, lsb))
        cm[ord(ch)] = len(glyphs) - 1
        added.append(ch)

    def dotless():  # contours du i situes sous la hauteur du e
        g = glyphs[cm[ord('i')]]
        nc = struct.unpack('>h', g[:2])[0]
        ends = struct.unpack('>%dH' % nc, g[10:10 + 2 * nc])
        o = 12 + 2 * nc + struct.unpack('>H', g[10 + 2 * nc:12 + 2 * nc])[0]
        n, fl = ends[-1] + 1, []
        while len(fl) < n:
            f = g[o]; o += 1; fl.append(f)
            if f & 8:
                fl += [f] * g[o]; o += 1
        co = []
        for short, same in ((2, 16), (4, 32)):
            v, out = 0, []
            for f in fl:
                if f & short:
                    v += g[o] if f & same else -g[o]; o += 1
                elif not f & same:
                    v += struct.unpack('>h', g[o:o + 2])[0]; o += 2
                out.append(v)
            co.append(out)
        keep, start = [], 0
        for e in ends:
            c = [(co[0][k], co[1][k], fl[k] & 1) for k in range(start, e + 1)]
            start = e + 1
            if min(p[1] for p in c) < eY:
                keep.append(c)
        pts = [p for c in keep for p in c]
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        out, k = struct.pack('>hhhhh', len(keep), min(xs), min(ys), max(xs), max(ys)), -1
        for c in keep:
            k += len(c); out += struct.pack('>H', k)
        out += b'\0\0' + bytes(p[2] for p in pts)
        for q in (0, 1):
            v = 0
            for p in pts:
                out += struct.pack('>h', p[q] - v); v = p[q]
        return out + b'\0' * (-len(out) % 4)

    if ord('ı') not in cm:  # i sans point : la hauteur du e
        ix, iy, iX, iY = box('i')
        add('ı', dotless(), hm[cm[ord('i')]][0], ix)
    acc = {}
    for name, (pix, w) in ACCENTS.items():
        glyphs.append(rects_glyph([(c * px, r * px, (c + 1) * px, (r + 1) * px) for c, r in pix]))
        hm.append((w * px, 0))
        acc[name] = (len(glyphs) - 1, w)
    for ch, (base, name) in LETTERS.items():
        if ord(ch) in cm:
            continue
        g = cm[ord(base)]
        bx0, by0, bx1, by1 = struct.unpack('>hhhh', glyphs[g][2:10])
        a, w = acc[name]
        dx = bx0 + round(((bx1 - bx0) - w * px) / 2 / px) * px
        dy = by0 if name == 'cedil' else by1 + px
        ax0, ay0, ax1, ay1 = struct.unpack('>hhhh', glyphs[a][2:10])
        bb = (min(bx0, ax0 + dx), min(by0, ay0 + dy), max(bx1, ax1 + dx), max(by1, ay1 + dy))
        d = struct.pack('>hhhhh', -1, *bb)
        d += struct.pack('>HHhh', 0x0001 | 0x0002 | 0x0020 | 0x0200, g, 0, 0) + struct.pack('>HHhh', 0x0003, a, dx, dy)
        add(ch, d + b'\0' * (-len(d) % 4), hm[g][0], bb[0])
    glyf, locs = b'', [0]
    for g in glyphs:
        glyf += g + b'\0' * (-len(g) % 4)
        locs.append(len(glyf))
    t['glyf'], t['loca'] = glyf, b''.join(struct.pack('>L', v) for v in locs)
    head[50:52] = struct.pack('>h', 1)
    head[8:12] = b'\0\0\0\0'
    t['head'] = bytes(head)
    t['hmtx'] = b''.join(struct.pack('>Hh', *h) for h in hm)
    t['hhea'] = t['hhea'][:34] + struct.pack('>H', len(hm))
    mp = bytearray(t['maxp'])
    mp[4:6] = struct.pack('>H', len(glyphs))
    if len(mp) >= 32:
        v = lambda o: struct.unpack('>H', mp[o:o + 2])[0]
        mp[10:12] = struct.pack('>H', max(v(10), v(6) + 16))
        mp[12:14] = struct.pack('>H', max(v(12), v(8) + 4))
        mp[28:30] = struct.pack('>H', max(v(28), 2))
        mp[30:32] = struct.pack('>H', max(v(30), 1))
    t['maxp'] = bytes(mp)
    t['cmap'] = write_cmap(cm)
    if 'post' in t:
        t['post'] = struct.pack('>L', 0x00030000) + t['post'][4:32]
    for k in ('hdmx', 'VDMX', 'LTSH', 'DSIG', 'GSUB', 'GPOS', 'GDEF', 'kern'):
        if k != 'kern':
            t.pop(k, None)
    tags = sorted(t)
    p = 1
    while p * 2 <= len(tags):
        p *= 2
    out = ver + struct.pack('>HHHH', len(tags), 16 * p, p.bit_length() - 1, 16 * (len(tags) - p))
    off, recs, body = 12 + 16 * len(tags), b'', b''
    for tag in tags:
        d = t[tag]
        pad = d + b'\0' * (-len(d) % 4)
        cs = sum(struct.unpack('>%dL' % (len(pad) // 4), pad)) & 0xFFFFFFFF
        recs += struct.pack('>4sLLL', tag.encode(), cs, off + len(body), len(d))
        body += pad
    open(path_out, 'wb').write(out + recs + body)
    return ''.join(added), px


for f in ('pixel_maz.ttf', 'pixel_maz_multiline.ttf', 'pixel_maz_large.ttf', 'PixelMaz_monospace.ttf', 'pixelmix.ttf'):
    r = accent_font(SRC + '/fonts/' + f, DST + '/fonts/' + f)
    print('police', f, 'ajoute', len(r[0]), 'pixel', r[1])

# --- icones (27x27 doublees, comme celles du jeu) -------------------------------------
PAL = {
    '.': (0, 0, 0, 0), 'K': (12, 10, 14, 255),
    # poing / laiton
    's': (120, 70, 44, 255), 'S': (170, 104, 62, 255), 'L': (214, 146, 92, 255),
    'b': (140, 84, 12, 255), 'B': (222, 150, 30, 255), 'Y': (255, 214, 84, 255), 'W': (255, 246, 196, 255),
    'r': (112, 28, 34, 255), 'R': (170, 48, 48, 255),
    # crane / ame
    'o': (150, 142, 118, 255), 'O': (206, 198, 166, 255), 'P': (240, 234, 208, 255), 'd': (52, 40, 58, 255),
    't': (20, 110, 100, 255), 'T': (48, 190, 160, 255), 'C': (150, 250, 220, 255),
    'v': (58, 36, 78, 255), 'V': (92, 58, 122, 255),
}
FIST = """
...........................
.........KKKKKKKKK.........
.......KKYYYWWWYYYKK.......
......KBYYKKKKKKKYYBK......
......KBYK.......KYBK......
......KBYYKKKKKKKYYBK......
.......KKBBYYYYYBBKK.......
.........KKKKKKKKK.........
...........................
......KKKKKKKKKKKKKK.......
.....KLLKLLKLLKLLKSSK......
....KLLSKLSKLSKLSKSSsK.....
....KYWYKWYKWYKYYKLSsK.....
....KBYBBYBBYBBYBBLSsK.....
....KbBbbBbbBbbBbKLSsK.....
....KLSsKSsKSsKSsKSSsK.....
....KSSsKSsKSsKSsKSssK.....
....KSssKssKssKssKSssK.....
....KKKKKKKKKKKKKSSssK.....
....KSSLLLLLLSSSSSssK......
.....KsSSSSSSSSssssK.......
......KKsssssssssKK........
.......KRRRRRRRRrK.........
.......KRYRRYRRYrK.........
.......KrrrrrrrrrK.........
........KKKKKKKKK..........
...........................
"""
SKULL = """
...........................
........KKKKKKKKKK.........
......KKVVVVVVVVVVKK.......
.....KVVVvvvvvvvvVVVK......
....KVVvvKKKKKKKKvvVVK.....
....KVvKKPPPPPPPOKKvVK.....
...KVvKPPPPPPPPPPOOKvVK....
...KVvKPPPPPPPPPPPOKvVK....
...KVvKPddddPPddddOKvVK....
...KVvKPdTTdPPdTTdOKvVK....
...KVvKPdTCdPPdTCdOKvVK....
...KVvKPPddPPPPddPOKvVK....
...KVvKOPPPPddPPPPoKvVK....
...KVvvKOPPPddPPPoKvvVK....
....KVvvKKOPPPPOKKvvVK.....
....KVvvvKPdPdPdKvvvVK.....
....KVvvvKOoOoOoKvvvVK.....
.....KVvvvKKKKKKvvvVK......
.....KVvvKKTTTTKKvvVK......
......KvKTKTCCTKTKvK.......
.....KKKTCKTCCTKCTKKK......
....KTTTCCCCCCCCCCTTTK.....
.....KTCCCCCWWCCCCCTK......
......KKTTCCCCCCTTKK.......
........KKTTTTTTKK.........
..........KKKKKK...........
...........................
"""


def icon(art, name):
    rows = art.strip('\n').split('\n')
    assert len(rows) == 27, (name, len(rows))
    on = Image.new('RGBA', (27, 27))
    for y, row in enumerate(rows):
        assert len(row) == 27, (name, y, len(row))
        for x, c in enumerate(row):
            on.putpixel((x, y), PAL[c])
    off = on.copy()
    for y in range(27):
        for x in range(27):
            r, g, b, a = on.getpixel((x, y))
            if a:
                l = (r * 30 + g * 59 + b * 11) / 100
                off.putpixel((x, y), (int(14 + l * .30), int(14 + l * .31), int(18 + l * .36), a))
    for im, suf in ((on, 'On'), (off, '')):
        chemin = DST + '/' + CS + 'ClassSelect_Icon_%s%s_00.png' % (name, suf)
        if not os.path.exists(chemin): im.resize((54, 54), 0).save(chemin)  # le logo valide vient de icones.py : ne jamais le remplacer par ce premier dessin


icon(FIST, 'Sanctifier')
icon(SKULL, 'Thanaturge')

# --- textes -------------------------------------------------------------------------
p = '/data/class_descriptions.json'
d = json.load(open(origine(p), encoding='utf-8'))
d['descriptions']['sanctifier'] = {
    'id': 26, 'stats': ['good', 'bad', 'good', 'average', 'bad', 'average'], 'survival_complexity': [4, 2],
    'line_spacing': [0, 0, 0, 0, 0, 0, 0, 0, 4, 0, 0, 0],
    'desc': ['Sanctifier', 'Slays to break curses.', '', 'Ten kills light ten seals:', 'then pick any item to', 'sanctify. It gains a holy',
             'power, and maybe Giga.', "The run's first one is free.", 'Pugilist\'s Judgement sets', 'the fists ablaze: faster,', 'stronger, and a tougher', 'body.'],
    'desc_fr': ['Sanctificateur', 'Il tue pour briser le mal.', '', 'Dix morts, dix sceaux :', 'choisis alors un objet à', 'sanctifier. Il gagne un', 'pouvoir, ou devient Giga.',
                'Le tout premier est offert.', 'Le Jugement de Pugiliste', 'embrase ses poings : plus', 'vifs, plus forts, et un', 'corps plus résistant.']}
d['descriptions']['thanaturge'] = {
    'id': 27, 'stats': ['bad', 'decent', 'poor', 'good', 'average', 'average'], 'survival_complexity': [3, 3],
    'line_spacing': [0, 0, 0, 0, 0, 0, 0, 4, 0, 0, 0, 0],
    'desc': ['Thanaturge', 'Archer and soul healer.', '', 'Summons a Guardian, then a', 'Watcher at 9 INT, who heal', 'you with their own life.',
             'Mana Arrow: the next shot', 'pierces everything, even', 'one wall, from 8 INT.', 'Reaps the souls of nearby', 'dead to mend badly hurt', 'servants.'],
    'desc_fr': ['Thanaturge', "Archer, guérit par l'âme.", '', 'Invoque un Gardien, puis un', 'Veilleur à 9 INT, qui le', 'soignent de leur vie.',
                'Flèche de mana : son tir', 'suivant traverse tout, même', 'un mur, dès 8 d\'INT.', "Récolte l'âme des morts", 'proches pour soigner ses', 'serviteurs.']}
d['descriptions']['fusilier'] = {
    'id': 28, 'stats': ['average', 'good', 'bad', 'average', 'good', 'average'], 'survival_complexity': [1, 5],
    'line_spacing': [0, 0, 0, 0, 0, 0, 4, 0, 0, 0, 0, 0],
    'desc': ['Gunslinger', 'A machine and its rifle.', '', 'Each floor cleared improves', 'the rifle; every five, a new', 'effect. Floor 10: a spell.',
             'A riveted coat, no spells but', 'its own. Only 25 HP: keep', 'your distance. Kills yield', 'gold, and gold hardens the', 'shell. Extremely difficult.'],
    'desc_fr': ['Fusilier', 'Une machine et son fusil.', '', 'Chaque étage améliore le', 'fusil ; tous les cinq, un', 'effet. Étage 10 : un sort.',
                'Un manteau rivé, aucun sort', 'hors du fusil. 25 PV : tiens tes', 'distances. Tuer rapporte de', 'l\'or, et l\'or durcit sa', 'coque. Extrêmement difficile.']}
d['descriptions']['assassin'] = {
    'id': 29, 'stats': ['bad', 'good', 'bad', 'average', 'average', 'bad'], 'survival_complexity': [2, 4],
    'line_spacing': [0, 0, 0, 0, 0, 0, 0, 4, 0, 0, 0, 0],
    'desc': ['Assassin', 'Unseen, then unforgettable.', '', 'With no shield, sneaking', 'hides you from anyone who', 'has not seen you yet. From', 'behind, Backstab: a crit',
             'that ignores armor.', 'Daggers deal Deep Wounds,', 'one in each hand if you', 'craft a second. Shadow', 'Dash out of trouble.'],
    'desc_fr': ['Assassin', 'Invisible, puis inoubliable.', '', 'Sans bouclier, s\'accroupir', 'le cache de ceux qui ne', 'l\'ont pas vu. Dans le dos,', 'Backstab : un critique qui',
                'ignore l\'armure.', 'Dagues à Plaie profonde,', 'une dans chaque main si tu', 'en fabriques une autre.', 'Shadow Dash pour s\'échapper.']}
d['descriptions']['chronomancer'] = {
    'id': 30, 'stats': ['decent', 'decent', 'average', 'good', 'average', 'bad'], 'survival_complexity': [3, 4],
    'line_spacing': [0, 0, 0, 0, 0, 0, 4, 0, 0, 0, 0, 0],
    'desc': ['Chronomancer', 'Strikes twice in time.', '', 'An Echo follows 0.7 seconds', 'behind and repeats your', 'blows, shots and spells.',
             'Rewind takes you back to', 'where you stood 3s ago,', 'mends the HP lost since,', 'and brings the Echo to', 'full strength for a while.', 'Plan ahead, strike twice.'],
    'desc_fr': ['Chronomancien', 'Frappe deux fois le temps.', '', 'Un Écho du passé le suit', 'à 1,8 seconde et redonne', 'chacun de ses coups.',
                'Rembobinage le ramène où il', 'était il y a 3 secondes,', 'rend les PV perdus depuis', "et donne à l'Écho toute", 'sa force un moment.', 'Frappe, puis frappe encore.']}
d['descriptions']['colossus'] = {
    'id': 31, 'stats': ['decent', 'bad', 'good', 'bad', 'average', 'average'], 'survival_complexity': [5, 2],
    'line_spacing': [0, 0, 0, 0, 0, 0, 0, 4, 0, 0, 0, 0],
    'desc': ['Colossus', 'A statue that woke up.', '', 'Stone Form soaks up blows,', 'taunts nearby foes, then', 'shatters and hits back.', 'Nothing knocks it back.',
             'Shields the allies close by.', 'Every 100 damage endured', 'grants +1 to +3 Max HP.', 'Its melee weapons add', '5% of its Max HP as Damage.'],
    'desc_fr': ['Colosse', "Une statue qui s'est levée.", '', 'La Forme de pierre encaisse,', 'attire les ennemis proches,', 'puis éclate et rend les coups.', 'Rien ne le repousse.',
                'Il protège ses alliés proches.', 'Tous les 100 dégâts endurés,', '+1 à +3 PV max pour toujours.', 'En mêlée, ses armes ajoutent', '5% de ses PV max en dégâts.']}
d['descriptions']['hexeater'] = {
    'id': 32, 'stats': ['bad', 'average', 'bad', 'good', 'good', 'average'], 'survival_complexity': [2, 3],
    'line_spacing': [0, 0, 0, 0, 0, 0, 0, 4, 0, 0, 0, 0],
    'desc': ['Hexeater', 'His only spell is hungry.', '', 'Feed it cursed items: they', 'vanish, the spell evolves', 'through five forms and', 'its Damage keeps growing.',
             'Blight: foes he kills may', 'drop cursed items.', 'Starts with one weak bolt,', 'ends with a maw that eats', 'the weakened. Very frail.'],
    'desc_fr': ['Mangemaléfice', 'Son seul sort a faim.', '', 'Donne-lui des objets maudits :', 'ils disparaissent, le sort', 'évolue en cinq formes et', 'gagne toujours en dégâts.',
                'Flétrissure : ses victimes', 'lâchent parfois du maudit.', "D'abord un trait, à la fin", 'une gueule qui dévore les', 'blessés. Très fragile.']}
d['descriptions']['cardsharp'] = {
    'id': 33, 'stats': ['bad', 'decent', 'bad', 'good', 'decent', 'good'], 'survival_complexity': [2, 5],
    'line_spacing': [0, 0, 0, 0, 0, 0, 0, 0, 4, 0, 0, 0],
    'desc': ['Gambler', 'The house always loses.', '', 'Finds a card on every floor', 'and lays poker hands on his', 'spells: they burn, bounce,', 'explode, cost no MP...',
             'A Royal Flush does it all.', 'He also draws cards, as in', 'blackjack, to boost attacks', 'and spells. Above 21, he', 'goes Bust. Very frail.']}
# une ligne trop longue est coupee net par le jeu : le cadre fait 240 pixels
from PIL import ImageFont
_font = ImageFont.truetype(os.path.join(DST, 'fonts', 'pixel_maz_multiline.ttf'), 16)
for _c in ('sanctifier', 'thanaturge', 'fusilier', 'assassin', 'chronomancer', 'colossus', 'hexeater', 'cardsharp'):
    for _k in ('desc',):
        for _l in d['descriptions'][_c][_k]:
            _w = _font.getlength(_l)
            assert _w <= 236, (_w, _l)
for _c in d['descriptions'].values(): _c.pop('desc_fr', None) # le mod est toujours en anglais
raw = json.dumps(d, ensure_ascii=False, indent=1)
assert len(raw.encode()) < 63500, len(raw.encode())
open(DST + p, 'w', encoding='utf-8', newline='\n').write(raw)

p = '/data/class_hotbars.json'
d = json.load(open(origine(p), encoding='utf-8'))
extra = d['classes']['class_paladin']


def bar(first, base):
    out = {}
    for i in range(10):
        keep = [x for x in base[str(i)]['items'] if x.startswith('spell_') and x != 'spell_divine_zeal']
        out[str(i)] = {'items': ([first[i]] if i < len(first) and first[i] else []) + keep}
    return out


SANC = ['spell_pugilist_judgement', 'potion_healing', 'tool_torch', 'food_bread']
THAN = ['bone_shortbow', 'spell_mana_arrow', 'spell_summon', 'spell_healing', 'quiver_bone', 'quiver_lightweight', 'potion_restoremagic', 'tool_torch']
FUSI = ['crossbow', 'tool_torch', 'potion_healing', 'food_bread']
ASSA = ['anelace_sword', 'spell_shadow_dash', 'tool_tinkering_kit', 'potion_healing', 'tool_torch', 'food_bread']
CHRO = ['quarterstaff', 'spell_rewind', 'spell_time_rift', 'potion_healing', 'potion_restoremagic', 'food_bread', 'food_apple']
HEXE = ['quarterstaff', 'spell_hungry_hex', 'potion_restoremagic', 'potion_healing', 'tool_torch', 'food_bread']
CARD = ['shortbow', 'spell_card_throw', 'spell_card_fan', 'spell_marked_card', 'spell_showdown', 'tool_mirror', 'potion_healing', 'potion_restoremagic', 'tool_torch', 'food_bread']
COLO = ['iron_mace', 'spell_stone_form', 'potion_healing', 'tool_torch', 'food_bread']
for key, items in (('class_sanctifier', SANC), ('class_thanaturge', THAN), ('class_fusilier', FUSI), ('class_assassin', ASSA), ('class_chronomancer', CHRO), ('class_colossus', COLO), ('class_hexeater', HEXE), ('class_cardsharp', CARD)):
    d['classes'][key] = {lay: bar(items, extra[lay]) for lay in ('modern', 'classic')}
raw = json.dumps(d, ensure_ascii=False, indent=1)
assert len(raw.encode()) < 139000, len(raw.encode())
open(DST + p, 'w', encoding='utf-8', newline='\n').write(raw)

# --- les sorts du mod : ajoutes a la fin des fichiers du jeu, sans toucher au reste ------
LIMITS = {'items': 599999, 'names': (1 << 17) - 1, 'tooltips': (1 << 20) - 1}  # tampons de lecture du jeu


def insert(p, edits, limit):
    raw = open(origine(p), encoding='utf-8', newline='').read()
    for pattern, text in edits:
        found = list(re.finditer(pattern, raw))
        assert len(found) == 1, (p, pattern, len(found))
        raw = raw[:found[0].end()] + text + raw[found[0].end():]
    json.loads(raw)
    assert len(raw.encode()) < limit, (p, len(raw.encode()), limit)
    open(DST + p, 'w', encoding='utf-8', newline='').write(raw)
    return json.loads(raw)


def entry(number, name, mana, school, duration=0):
    return {'spell_id': number, 'spellbook_internal_name': '', 'magicstaff_internal_name': '', 'spell_type': 'SELF', 'spell_name': name, 'effect_tags': ['UTILITY'], 'format_tags': [],
            'mana': mana, 'damage': 0, 'damage_mult': 0.0, 'duration': duration, 'duration_mult': 0.0, 'cast_time': 1.0, 'cast_time_mult': 0.0, 'school': school, 'difficulty': 0, 'drop_table': -1}


# numero, nom interne, nom, image, mana, ecole ; l'ordre des images suit les numeros
NEW = [(225, 'spell_pugilist_judgement', "Pugilist's Judgement", 'pugilist_judgement', 12, 'thaumaturgy', 600), (226, 'spell_rewind', 'Rewind', 'rewind', 12, 'thaumaturgy', 0),
       (227, 'spell_plasma_burst', 'Plasma Burst', 'plasma_burst', 0, 'sorcery', 0), (228, 'spell_scorching_railgun', 'Scorching Railgun', 'scorching_railgun', 0, 'sorcery', 0),  # payes en balles
       (229, 'spell_frost_bomb', 'Frost Bomb', 'frost_bomb', 0, 'sorcery', 250), (230, 'spell_mana_arrow', 'Mana Arrow', 'mana_arrow', 11, 'sorcery', 0),
       (231, 'spell_stone_form', 'Stone Form', 'stone_form', 5, 'thaumaturgy', 200),
       (232, 'spell_shadow_dash', 'Shadow Dash', 'shadow_dash', 5, 'thaumaturgy', 60), (233, 'spell_hungry_hex', 'Hex Bolt', 'hungry_hex', 6, 'sorcery', 0),
       (234, 'spell_card_throw', 'Card Throw', 'card_throw', 5, 'sorcery', 0), (235, 'spell_card_fan', 'Card Fan', 'card_fan', 16, 'sorcery', 0),
       (236, 'spell_marked_card', 'Marked Card', 'marked_card', 5, 'sorcery', 0), (237, 'spell_showdown', 'Showdown', 'showdown', 18, 'sorcery', 0),
       (238, 'spell_time_rift', 'Time Rift', 'time_rift', 8, 'thaumaturgy', 0), (239, 'spell_meteor_card', 'Meteor Card', 'meteor_card', 30, 'sorcery', 0)]
METEOR = {'spellbook_internal_name': 'spellbook_9', 'spell_type': 'TOUCH_FLOOR', 'effect_tags': ['DAMAGE', 'SPELL_LEVEL_DMG', 'SPELL_SCALE_SPELLBOOK'], 'damage': 45, 'damage_mult': 1.25, 'cast_time': 3.0, 'cast_time_mult': 1.0, 'distance': 64.0, 'distance_mult': 0.0, 'difficulty': 100}  # le livre du Card Merchant
CARD_SPELLS = ('spell_card_throw', 'spell_card_fan', 'spell_marked_card', 'spell_showdown')
SHOTS = ('spell_plasma_burst', 'spell_scorching_railgun', 'spell_frost_bomb', 'spell_hungry_hex') + CARD_SPELLS  # lances devant soi, pas sur soi
d = insert('/items/items.json', [(r'items/images/spells/holy_beam\.png"', ''.join(', "items/images/spells/%s.png"' % n[3] for n in NEW)),
                                (r'"spells"\s*:\s*\{', ''.join('"%s": %s,' % (n[1], json.dumps(dict(entry(n[0], n[1].upper(), n[4], n[5], n[6]), **({'spell_type': 'PROJECTILE'} if n[1] in SHOTS else {}), **({'cast_time': 1.25 if n[1] == 'spell_card_throw' else 2.0, 'cast_time_mult': 1.0} if n[1] in CARD_SPELLS else {}), **({'spell_type': 'TOUCH_FLOOR', 'distance': 64.0, 'distance_mult': 0.0} if n[1] in ('spell_time_rift', 'spell_showdown') else {}), **(METEOR if n[1] == 'spell_meteor_card' else {})))) for n in NEW))], LIMITS['items'])
assert len(d['items']['spell_item']['item_images']) == 240
raw = open(DST + '/items/items.json', encoding='utf-8', newline='').read()
book = re.search(r'"spellbook_9"\s*:\s*\{[\s\S]*?"type"\s*:\s*""', raw)[0]
new = re.sub(r'"type"\s*:\s*""', '"type": "tooltip_spellbook"', re.sub(r'"stats"\s*:\s*\{\s*\}', '"stats": {"SPELLBOOK_CAST_BONUS": 100}', book.replace('"gold_value": 600', '"gold_value": 3000')))
open(DST + '/items/items.json', 'w', encoding='utf-8', newline='').write(raw.replace(book, new))
insert('/lang/item_names.json', [(r'"spell_names"\s*:\s*\{', ''.join('"%s": {"name": %s},' % (n[1], json.dumps(n[2])) for n in NEW))], LIMITS['names'])
# le module ecrit ensuite noms et infobulles dans la langue du jeu ; ceux-ci servent avant le premier chargement
insert('/items/item_tooltips.json', [(r'"templates"\s*:\s*\{', ''.join('"template_icon_%s": [%s], "template_desc_%s": ["Press [Cast] while equipped"],' % (n[1], json.dumps(n[2]), n[1]) for n in NEW))], LIMITS['tooltips'])
print('icones, descriptions, raccourcis et sort : ok')
