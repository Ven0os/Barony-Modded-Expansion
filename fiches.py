# Fiches PNG des huit classes : portraits de l'illustration, images prises en jeu, icones et polices du jeu modde.
# usage : fiches.py <jeu modde> <captures, un dossier par scenario> <portraits (scene.py <heros>, pixels.py 4)> <sortie> <fr|en>
import os, sys
from PIL import Image, ImageDraw, ImageFont
J, SHOTS, HEROES, OUT, LANG = sys.argv[1:6]
TIPS = dict(giga=('tip', 218, 0, 563, 318), fusil=('tip', 221, 52, 606, 368))  # ou se trouve l'infobulle dans la capture
L = lambda fr, en: fr if LANG == 'fr' else en
W, M = 1600, 40
TITLE = lambda z: ImageFont.truetype(os.path.join(J, 'fonts', 'alphbeta.ttf'), z)
BODY = ImageFont.truetype(os.path.join(J, 'fonts', 'pixelmix.ttf'), 16)
CS = 'images/ui/Main Menus/Play/PlayerCreation/ClassSelection/ClassSelect_'
TEXT, MUTED, PANEL, BACK = (236, 230, 216), (168, 160, 150), (33, 30, 41), (20, 18, 26)

def load(path): return Image.open(os.path.join(J, path)).convert('RGBA')

class Fiche:
    def __init__(self, title, tagline, icon, accent, dark, H=1180):
        self.H = H
        self.im = Image.new('RGBA', (W, H), BACK + (255,)); self.d = ImageDraw.Draw(self.im)
        self.d.fontmode = '1'
        self.accent, self.dark = accent, dark
        for y in range(0, H, 40): # pave discret, comme les murs du jeu
            for x in range(-40, W, 80):
                self.d.rectangle((x + (y // 40 % 2) * 40 + 2, y + 2, x + (y // 40 % 2) * 40 + 77, y + 37), fill=(23, 21, 30))
        self.d.rectangle((8, 8, W - 9, H - 9), outline=dark, width=6)
        self.d.rectangle((16, 16, W - 17, H - 17), outline=accent, width=2)
        self.paste(CS + 'IconBG%s_00.png' % icon, M, 34, 2); self.paste(CS + 'Icon_%sOn_00.png' % icon, M, 34, 2)
        self.d.text((M + 128, 30), title, font=TITLE(72), fill=accent)
        self.d.text((M + 132, 108), tagline, font=TITLE(32), fill=TEXT)
    def paste(self, src, x, y, scale=1):
        a = load(src) if isinstance(src, str) else src
        a = a.resize((a.width * scale, a.height * scale), Image.NEAREST); self.im.alpha_composite(a, (x, y)); return a.size
    def photo(self, name, box, x, y, w, h):
        a = Image.open(name if os.path.isabs(name) else os.path.join(SHOTS, name)).convert('RGBA'); a = a.crop(box) if box else a
        k = max(w / a.width, h / a.height); a = a.resize((round(a.width * k), round(a.height * k)), Image.LANCZOS)
        l, t = (a.width - w) // 2, (a.height - h) // 2
        self.im.paste(a.crop((l, t, l + w, t + h)), (x, y)); self.d.rectangle((x - 4, y - 4, x + w + 3, y + h + 3), outline=self.dark, width=4)
        self.d.rectangle((x - 1, y - 1, x + w, y + h), outline=self.accent)
    def tip(self, name, box, x, y, w, h):  # une infobulle entiere, sur fond sombre
        a = Image.open(os.path.join(SHOTS, name)).convert('RGBA').crop(box); k = min(1, (w - 20) / a.width, (h - 20) / a.height); a = a.resize((round(a.width * k), round(a.height * k)), Image.LANCZOS)
        self.d.rectangle((x - 4, y - 4, x + w + 3, y + h + 37), fill=(12, 11, 17), outline=self.dark, width=4); self.d.rectangle((x - 1, y - 1, x + w, y + h + 34), outline=self.accent)
        self.im.paste(a, (x + (w - a.width) // 2, y + (h - a.height) // 2))
    def caption(self, text, x, y, w):
        self.d.rectangle((x, y - 34, x + w - 1, y - 1), fill=(14, 12, 18)); self.d.text((x + 12, y - 26), text, font=BODY, fill=TEXT)
    def panel(self, title, x, y, w, h):
        self.d.rectangle((x, y, x + w - 1, y + h - 1), fill=PANEL, outline=self.dark, width=3)
        self.d.rectangle((x, y, x + 7, y + h - 1), fill=self.accent)
        self.d.text((x + 24, y + 8), title, font=TITLE(32), fill=self.accent)
    def text(self, s, x, y, w, color=TEXT, lead=26):
        line = ''
        for word in s.split(' ') + [None]:
            if word is None or self.d.textlength((line + ' ' + word).strip(), font=BODY) > w:
                self.d.text((x, y), line, font=BODY, fill=color); y += lead; line = word or ''
            else: line = (line + ' ' + word).strip()
        return y
    def big(self, value, label, x, y, w):
        f = TITLE(48); self.d.text((x + (w - self.d.textlength(value, font=f)) / 2, y), value, font=f, fill=self.accent)
        self.d.text((x + (w - self.d.textlength(label, font=BODY)) / 2, y + 54), label, font=BODY, fill=TEXT)
    def stats(self, items, x, y, w):
        n = len(items); c = (w - 10 * (n - 1)) // n
        for k, (name, value) in enumerate(items):
            a = x + k * (c + 10); self.d.rectangle((a, y, a + c - 1, y + 75), fill=PANEL, outline=self.dark, width=3)
            col = (120, 220, 130) if value[0] == '+' else (235, 110, 100) if value[0] == '-' else self.accent
            f = TITLE(40); self.d.text((a + (c - self.d.textlength(value, font=f)) / 2, y + 6), value, font=f, fill=col)
            self.d.text((a + (c - self.d.textlength(name, font=BODY)) / 2, y + 50), name, font=BODY, fill=MUTED)
    def kit(self, items, x, y, w):
        c = w // len(items)
        for k, (icon, name, relic) in enumerate(items):
            a = x + k * c + (c - 72) // 2
            self.d.rectangle((a - 4, y - 4, a + 75, y + 75), fill=(18, 16, 24), outline=self.accent if relic else self.dark, width=3)
            self.paste(icon, a, y, 2)
            for i, l in enumerate(name.split('\n')):
                self.d.text((x + k * c + (c - self.d.textlength(l, font=BODY)) / 2, y + 84 + 20 * i), l, font=BODY, fill=TEXT if relic else MUTED)
    def row(self, icon, name, what, x, y, scale=2, limit=None):  # icone, nom, effet
        a = load(icon); z = 48 # l'art du jeu double chaque pixel : on repart du pixel d'art, grossi d'un nombre entier
        half = a.resize((a.width // 2, a.height // 2), Image.NEAREST)
        if half.resize(a.size, Image.NEAREST).tobytes() == a.tobytes(): a = half
        k = max(1, z // max(a.size)); a = a.resize((a.width * k, a.height * k), Image.NEAREST)
        self.d.rectangle((x - 3, y - 3, x + z + 2, y + z + 2), fill=(18, 16, 24), outline=self.dark, width=2); self.im.paste(a, (x + (z - a.width) // 2, y + (z - a.height) // 2), a)
        if x + z + 14 + self.d.textlength(what, font=BODY) > (RX + RW - 12 if limit is None else limit): print('trop long :', what)
        self.d.text((x + z + 14, y - 4), name, font=TITLE(24), fill=self.accent); self.d.text((x + z + 14, y + 24), what, font=BODY, fill=TEXT)
    def save(self, name):
        s = L('Barony 5.0.2, mod non officiel. Valeurs au niveau 1.', 'Barony 5.0.2, unofficial mod. Values at level 1.')
        self.d.text((M, self.H - 48), s, font=BODY, fill=MUTED)
        self.im.convert('RGB').save(os.path.join(OUT, name)); print(name, self.im.size)

I = 'items/images/'; UI = 'images/ui/mod/'; FX = 'images/ui/HUD/statusfx/'
LX, LW, RX, RW, H = M, 560, 640, W - M - 640, 1450
START = L('Équipement de départ', 'Starting gear')
HP, MP, STR, DEX, CON, INT, PER, CHR = L('PV', 'HP'), L('PM', 'MP'), L('Force', 'Strength'), L('Dextérité', 'Dexterity'), 'Constitution', 'Intelligence', 'Perception', L('Charisme', 'Charisma')
THINGS = dict(torch=(I + 'Torch.png', L('Torche', 'Torch'), 0), heal=(I + 'PotionRed.png', L('Potion\nde soin', 'Healing\npotion'), 0), mana=(I + 'PotionPurple.png', L('Potion\nde mana', 'Mana\npotion'), 0),
              bread=(I + 'Bread.png', L('Pain', 'Bread'), 0), apple=(I + 'Apple.png', L('Pomme', 'Apple'), 0), boots=(I + 'LeatherBoots.png', L('Bottes', 'Boots'), 0))


def sheet(title, tagline, icon, accent, dark, hero, stats, photo, box, said, gear, note):
    f = Fiche(title, tagline, icon, accent, dark, H)
    f.photo(os.path.join(os.path.abspath(HEROES), hero + '.png'), (0, 0, 560, 600), LX, 170, LW, 600)
    (f.tip(photo, box[1:], LX, 794, LW, 366) if box[0] == 'tip' else f.photo(photo, box, LX, 794, LW, 400)); f.caption(said, LX, 1194, LW)
    f.stats(stats, RX, 170, RW)
    f.d.text((LX, 1222), START, font=TITLE(32), fill=accent); f.text(note, LX, 1266, 470, MUTED)
    f.kit([THINGS[g] if isinstance(g, str) else g for g in gear], 540, 1236, W - M - 540)
    return f


def lines(f, rows, x, y, w, color=TEXT, gap=6):
    for r in rows: y = f.text(r, x, y, w, color) + gap
    return y


# --- Sanctificateur
f = sheet(L('SANCTIFICATEUR', 'SANCTIFIER'), L('Il cogne à mains nues et change le butin en or.', 'Fights bare-handed and turns loot into gold.'), 'Sanctifier', (255, 214, 102), (134, 74, 30), 'sanct',
          [(HP, '40'), (MP, '30'), (STR, '+2'), (CON, '+2'), (DEX, '-1'), (PER, '-1')], 'giga/test_giga_inventaire.png', TIPS['giga'], L('Un objet Giga Sanctifié', 'A Giga Sanctified item'),
          [(I + 'mod/bandes.png', L('Bandages\nsacrés', 'Hallowed\nWraps'), 1), (I + 'mod/tenue.png', L('Cuirasse', 'Cuirass'), 1), (I + 'mod/jambieres.png', L('Bottes', 'Boots'), 1), (I + 'mod/diademe.png', L('Diadème', 'Diadem'), 1), 'heal', 'torch', 'bread'],
          L('Une armure unique, aux stats du cuir. La vraie force, ce sont tes objets sanctifiés.', 'A unique armor set, with leather stats. The real power is what you sanctify.'))
f.panel(L('10 éliminations : sanctifie un objet', '10 kills: sanctify any item'), RX, 262, RW, 252)
for k in range(10): f.paste(UI + 'sceau_on.png', RX + RW - 296 + 28 * k, 276, 1)
y = f.text(L("Dans ton sac, clique sur Sanctifier. Le premier est gratuit.", 'Open your bag, hit Sanctify and pick the item. The first one is free.'), RX + 24, 322, RW - 48)
f.row(UI + 'sceau_on.png', L('Sanctifié', 'Sanctified'), L("+1 (jusqu'à +5), +1 dans une stat, un pouvoir. Maudit, il devient +0.", '+1 (up to +5), +1 to a stat and one power. A cursed item becomes +0.'), RX + 26, 364)
f.row(UI + 'pouvoir_giga.png', L('Giga Sanctifié : 1,5 % de chance, 3 % si maudit', 'Giga Sanctified: 1.5% chance, 3% if cursed'), L('+5 sans limite, 3 à 4 stats, un bonus, 20 % plus léger, incassable.', '+5 with no limit, 3 to 4 stats, one more perk, 20% lighter, Unbreakable.'), RX + 26, 436)
f.panel(L('Sort de base : Jugement de Pugiliste', "Starting spell: Pugilist's Judgement"), RX, 528, RW, 160)
f.paste(I + 'spells/pugilist_judgement.png', RX + 28, 578, 2); f.text(L('12 PM, 12 s', '12 MP, 12 s'), RX + 26, 656, 200, MUTED)
for k, (a, b) in enumerate([('+15%', L('vitesse', 'attack speed')), ('+30%', L('Force, +1', 'Strength, +1')), ('+10%', L('résistance', 'resistance')), ('5%', L('vol de vie', 'lifesteal')), ('-10%', L('PV à la fin', 'HP on end'))]): f.big(a, b, RX + 150 + 152 * k, 584, 152)
f.panel(L('14 effets, affichés en bas à gauche', '14 effects, shown at the bottom left'), RX, 702, RW, 492)
P = [('egide', L('Égide', 'Aegis'), L('Bouclier de 10 % des PV max', 'Shield of 10% Max HP, refills')), ('rempart', L('Rempart', 'Rampart'), L('Un coup à -30 % toutes les 45 s', 'One hit at -30% every 45 s')),
     ('suaire', L('Suaire', 'Shroud'), L('+15 % résistance sous 30 % PV', '+15% resistance below 30% HP')), ('epines', L('Épines', 'Thorns'), L('Renvoie 20 % des coups reçus', 'Returns 20% of melee damage')),
     ('purete', L('Pureté', 'Purity'), L('Poison, saignement, lenteur -50 %', 'Poison, Bleed and Slow -50%')), ('aureole', L('Aura de soin', 'Heal Aura'), L('+2 % PV / 6 s, alliés aussi', '+2% HP every 6 s, allies too')),
     ('ferveur', L('Ferveur', 'Fervor'), L('Coup chargé : +6 % PV', '+6% HP on charged hit')), ('moisson', L('Moisson', 'Harvest'), L('+4 % PV et PM par ennemi tué', '+4% HP and MP on kill')),
     ('chatiment', L('Châtiment', 'Smite'), L('+20 % aux morts-vivants, démons', '+20% to undead and demons')), ('verdict', 'Verdict', L('+20 % aux cibles sous 30 % PV', '+20% to foes below 30% HP')),
     ('pelerin', L('Pèlerin', 'Pilgrim'), L('Nouvel étage : +25 % PV et PM', '+25% HP and MP on a new floor')), ('clarte', L('Clarté', 'Clarity'), L('+3 % PM toutes les 8 s', '+3% MP every 8 s')),
     ('festin', L('Festin', 'Feast'), L('+1 % de satiété par ennemi tué', '+1% satiation on kill')), ('dime', L('Dîme', 'Tithe'), L('+2 % de ton or par ennemi tué', '+2% of your gold on kill'))]
for k, (icon, name, what) in enumerate(P): f.row(UI + 'effet_%s.png' % icon, name, what, RX + 26 + (k % 2) * 450, 758 + (k // 2) * 61, 1, limit=RX + 466 + 450 * (k % 2))
f.save(L('Sanctificateur.png', 'Sanctifier.png'))

# --- Thanaturge
f = sheet('THANATURGE', L('Archer, invocateur et soigneur.', 'Archer, summoner and healer.'), 'Thanaturge', (112, 226, 200), (78, 52, 128), 'thana',
          [(HP, '30'), (MP, '40'), (INT, '+2'), (DEX, '+1'), (CHR, '+1'), (STR, '-1')], 'thana/test_thana_serviteurs.png', (500, 314, 780, 514), L('Le Veilleur et le Gardien', 'The Watcher and the Guardian'),
          [(I + 'mod/arc.png', L('Arc des\nâmes', 'Soulstring\nBow'), 1), (I + 'mod/capuche.png', L('Capuche', 'Cowl'), 1), (I + 'mod/linceul.png', L('Linceul\ndes âmes', 'Shroud\nof Souls'), 1), (I + 'bone_quiver.png', L('40 en os', '40 bone'), 0), (I + 'quiverswift.png', L('30 rapides', '30 swift'), 0), (I + 'PotionPurple.png', L('2 potions\nde mana', '2 mana\npotions'), 0), 'boots'],
          L('Avec une torche, du pain et une pomme. Il connaît aussi le sort Soin.', 'Plus a torch, bread and an apple. Also knows the Healing spell.'))
f.panel(L('Invocation : 18 PM', 'Summoning: 18 MP'), RX, 262, RW, 196)
for k, (p, name, a, b, c) in enumerate([('gardien', L('Gardien', 'Guardian'), L('Épée et bouclier', 'Sword and shield'), L('+3 PV par INT', '+3 HP per INT'), L('+1 FOR et CON tous les 3 INT', '+1 STR and CON per 3 INT')), ('veilleur', L('Veilleur, dès 9 INT', 'Watcher, from 9 INT'), L('Arc, à distance', 'Bow, from afar'), L('+2 PV par INT', '+2 HP per INT'), L('+1 DEX et PER tous les 3 INT', '+1 DEX and PER per 3 INT'))]):
    x = RX + 24 + 450 * k; f.paste(UI + 'portrait_%s.png' % p, x, 326, 3); f.d.text((x + 112, 318), name, font=TITLE(32), fill=f.accent)
    for n, t in enumerate((a, b, c)): f.d.text((x + 112, 360 + 27 * n), t, font=BODY, fill=TEXT)
f.panel(L('Ils soignent avec leur propre vie', 'They heal with their own life'), RX, 472, RW, 170)
lines(f, [L("Sous 70 % de PV, toi ou un allié proche êtes soignés avec leurs PV. Ils en gardent toujours un quart.", 'Below 70% HP, you or a nearby ally are healed with their HP. They always keep a quarter of it.'),
          L('Relever un serviteur mort coûte le double : 36 PM.', 'Raising a dead servant costs twice as much: 36 MP.')], RX + 24, 526, RW - 48)
f.panel(L('Sort : Flèche de mana', 'Spell: Mana Arrow'), RX, 656, RW, 226)
f.row(I + 'spells/mana_arrow.png', L('11 PM, dès le niveau 1', '11 MP, from level 1'), L('Ton prochain tir (arc ou arbalète) est un laser bleu qui perce tout.', 'Your next bow or crossbow shot is a blue laser that pierces all foes.'), RX + 26, 714, 1)
f.row(UI + 'mur_brise.png', L('Casse un mur dès 8 INT', 'Breaks a wall from 8 INT'), L('1 mur ou porte par tir, jamais plus. +5 % de dégâts par INT.', '1 wall or door per shot, never more. +5% damage per INT.'), RX + 26, 776)
f.text(L('Les ennemis touchés subissent +25 % de dégâts de sorts pendant 8 s.', 'Enemies it hits take 25% more spell damage for 8 s.'), RX + 24, 842, RW - 48, f.accent)
f.panel(L('Âmes et mana', 'Souls and mana'), RX, 896, RW, 298)
for k in range(3): f.paste(UI + 'ame_on.png', RX + RW - 170 + 48 * k, 902, 2)
f.row(UI + 'ame_on.png', L('Âmes, 3 au maximum', 'Souls, 3 at most'), L('Une par ennemi mort tout près : soigne un serviteur ou rend 3 PM.', 'Each nearby death gives one: heals a servant, or 3 MP when full.'), RX + 26, 954)
f.row(FX + 'regen_mp.png', L('Serviteurs', 'Servants'), L("3 % du mana max quand l'un d'eux tue ou aide à tuer (7 s de recharge).", '3% of max mana when one of them kills or assists (7 s cooldown).'), RX + 26, 1014, 1)
f.row(UI + 'voile_ames.png', L('Capuche', 'Cowl'), L('+1 PM / 3 s. Une fois, sous 20 % PV : soin, +20 % dégâts, puis +1 CON.', '+1 MP every 3 s. Once, below 20% HP: heals, +20% damage, then +1 CON.'), RX + 26, 1074)
f.row(I + 'mod/arc.png', L('Arc des âmes et Linceul', 'Soulstring Bow and Shroud'), L("+2 PM par ennemi tué à l'arc, +1 INT avec le Linceul.", '+2 MP per kill with the bow, +1 INT from the Shroud.'), RX + 26, 1134, 1)
f.save('Thanaturge.png')

# --- Fusilier
f = sheet(L('FUSILIER', 'GUNSLINGER'), L('Une machine, un seul fusil, un seul sort. Très difficile.', 'One machine, one rifle, one spell. Very hard.'), 'Fusilier', (132, 196, 255), (52, 74, 120), 'fusilier',
          [(HP, '25'), (MP, '30'), (DEX, '+4'), (PER, '+1'), (CON, '-3')], 'fusil/test_fusil_infobulle.png', TIPS['fusil'], L('Le fusil et tout ce qu\'il a gagné', 'The rifle and all it has earned'),
          [(I + 'mod/fusil.png', L('Prototype\nZéro', 'Prototype\nZero'), 1), (I + 'mod/manteau_drap.png', "Musketeer's\nCoat", 1), (I + 'mod/mousquetaire.png', "Musketeer's\nHat", 1), (I + 'mod/mousq_bottes.png', "Musketeer's\nBoots", 1), 'torch', (I + 'PotionRed.png', L('2 potions\nde soin', '2 healing\npotions'), 0), 'bread', 'apple'],
          L("Manteau rivé (3 CA). Chapeau : 40 % des dégâts des balles sur portes, coffres et objets.", "Riveted coat (3 AC). Hat: 40% of bullet damage to doors, chests and objects. Spells add bullet damage."))
f.panel(L('Chaque étage : une amélioration au choix', 'Every floor: pick one upgrade'), RX, 262, RW, 172)
for k, (icon, a, b) in enumerate([('degats', L('+3 dégâts', '+3 damage'), L('sans limite', 'no limit')), ('cadence', L('+8 % cadence', '+8% fire rate'), L('10 niveaux', '10 levels')), ('balles', L('+5 coups', '+5 rounds'), L('sans limite', 'no limit'))]): f.row(UI + 'fusil_%s.png' % icon, a, b, RX + 26 + 300 * k, 324, limit=RX + 316 + 300 * k)
f.text(L("15 coups, touche Reload (R). Pleins dégâts à 5 cases, 75 % dès 15 cases.", '15 rounds, Reload key (R). Full damage up to 5 tiles, 75% from 15 tiles.'), RX + 24, 394, RW - 48, MUTED)
f.panel(L('Tous les 5 étages : un effet parmi 3, trois à la fois', 'Every 5 floors: one effect out of 3, three at once'), RX, 448, RW, 520)
E = [('feu', L('Incendiaire', 'Incendiary'), L('50 % : enflamme', '50% chance to burn')), ('tesla', 'Tesla', L('5 % à 2 ennemis', '5% to 2 enemies')), ('ricochet', 'Ricochet', L('Rebondit à 70 %', 'Bounces at 70%')),
     ('givre', L('Givre', 'Frost'), L('Ralentit 3 s', 'Slows for 3 s')), ('perce', L('Perforant', 'Piercing'), L('Traverse les corps', 'Pierces, less armor')), ('explosion', L('Explosif', 'Explosive'), L('50 % à 2 cases', '50% within 2 tiles')),
     ('acide', L('Acide', 'Acid'), L('Empoisonne 5 s', 'Poisons for 5 s')), ('poche', L('Récupérateur', 'Scavenger'), L('+5 balles par mort', '+5 rounds on kill')), ('vampire', L('Vampirique', 'Leech'), L('10 % de vol de vie', '10% lifesteal')),
     ('guide', L('Concentration', 'Focus'), L('+5 % de suite, 20 % max', 'In a row: up to +20%')), ('achever', L('Exécuteur', 'Executioner'), L('+30 % sous 30 % PV', '+30% below 30% HP')), ('critique', L('Dégâts critiques', 'Critical Damage'), '+20%'),
     ('impact', 'Impact', L('Repousse', 'Knocks back')), ('choc', L('Étourdissant', 'Concussive'), L('10 % : étourdit 1 s', '10% to stun for 1 s')), ('tambour', L('Tambour', 'Drum Mag'), L('+8 coups', '+8 rounds'))]
for k, (icon, name, what) in enumerate(E): f.row(UI + 'fusil_%s.png' % icon, name, what, RX + 26 + (k % 3) * 300, 510 + (k // 3) * 80, limit=RX + 316 + 300 * (k % 3))
f.text(L("Un 4e effet ? Remplace l'un des trois, ou garde les tiens.", 'A 4th effect? Swap one of the three, or keep yours.'), RX + 24, 926, RW - 48, MUTED)
f.panel(L('Étage 10 : un seul sort, qui brise les verrous', 'Floor 10: its only spell. It can blow up locked doors.'), RX, 982, RW, 128)
for k, (icon, name, what) in enumerate([('plasma_burst', L('Rafale de plasma', 'Plasma Burst'), L('5 balles, 5 s', '5 bullets, 5 s')), ('scorching_railgun', L('Railgun ardent', 'Scorching Railgun'), L('10 balles, 9 s', '10 bullets, 9 s')), ('frost_bomb', L('Bombe de givre', 'Frost Bomb'), L('8 balles, 9 s', '8 bullets, 9 s'))]): f.row(I + 'spells/%s.png' % icon, name, what, RX + 26 + 300 * k, 1046, 1, limit=RX + 316 + 300 * k)
f.panel(L('Bonus', 'Perks'), RX, 1124, RW, 70)
f.text(L("Balles à la tête : +50 % de dégâts critiques. 1 à 4 or par ennemi tué ; -0,3 % de dégâts subis par 1000 or.", 'Headshots: +50% Critical Damage. 1-4 gold per kill, 0.3% resistance per 1000 gold.'), RX + 190, 1136, RW - 210)
f.save(L('Fusilier', 'Gunslinger') + '.png')

# --- Assassin
f = sheet('ASSASSIN', L('Disparaît, frappe dans le dos, recommence.', 'Vanishes, stabs in the back, does it again.'), 'Assassin', (190, 140, 255), (78, 46, 120), 'assassin',
          [(HP, '30'), (MP, '30'), (DEX, '+2'), (STR, '-1'), (CON, '-1'), (CHR, '-1')], 'assassin/test_assassin_backstab.png', (400, 90, 960, 490), L("Un Backstab, dans le dos d'un gobelin", 'A Backstab, right behind a goblin'),
          [(I + 'mod/dague.png', L("Dague\nd'ombre", 'Shadow\nDagger'), 1), (I + 'mod/nuit_capuche.png', L('Capuche', 'Hood'), 1), (I + 'mod/nuit_plastron.png', L('Plastron', 'Vest'), 1), (I + 'mod/nuit_gants.png', L('Gants', 'Gloves'), 1), (I + 'mod/nuit_bottes.png', L('Bottes', 'Boots'), 1), (I + 'mod/nuit_cape.png', L('Cape', 'Cloak'), 1), (I + 'tinker_toolkit.png', L('Outils', 'Tinker\nkit'), 0), (I + 'metal_scrap.png', L('8 ferraille', '8 scrap'), 0)],
          L('Avec une torche, une potion de soin et du pain. La capuche et le plastron donnent chacun +1 DEX.', 'Plus a torch, a healing potion and bread. The hood and the vest give +1 DEX each.'))
f.panel(L('Camouflage et capuche', 'Camouflage and hood'), RX, 262, RW, 184)
lines(f, [L("Accroupis-toi, la main gauche libre : tu deviens invisible, et les pièges ne se déclenchent plus.", 'Sneak with your left hand free: you turn invisible, and pressure plates no longer set off traps.'),
          L("Capuche mise, personne ne sait qui tu es : tes crimes ne te suivent pas.", 'With the hood on, nobody knows who you are: your crimes don\'t follow you.')], RX + 24, 316, RW - 48)
f.panel('Backstab', RX, 460, RW, 216)
f.paste(UI + 'backstab.png', RX + 28, 514, 2)
for k, (a, b) in enumerate([('x2', L('coup critique', 'critical hit')), ('x3', L('dès 21 DEX', 'from 21 DEX')), ('+7%', L('PV max, dès 10 DEX', 'Max HP, at 10 DEX'))]): f.big(a, b, RX + 150 + 250 * k, 516, 250)
f.text(L("Dans le dos, caché : ignore l'armure. 6 s de recharge, 0 si la cible meurt.", 'Humans and shopkeepers too. Ignores armor. 6 s, reset on kill.'), RX + 24, 632, RW - 48, f.accent)
f.panel('Shadow Dash', RX, 690, RW, 134)
f.row(UI + 'dash_on.png', L('5 PM, 4 s de recharge', '5 MP, 4 s cooldown'), L('Dès 10 DEX, 3,33 s : coups critiques (+50 % dégâts). +15 % vitesse 3 s.', 'At 10+ DEX, for 3.33 s: melee crits (+50% damage). 3 s of +15% speed.'), RX + 26, 750)
f.panel(L("Dagues d'ombre", 'Shadow Daggers'), RX, 838, RW, 356)
f.row(UI + 'dague_vitesse.png', L("+30 % de vitesse d'attaque", '+30% attack speed'), L("Une dague rangée parmi les épées.", 'A dagger that uses the Sword skill.'), RX + 26, 898)
f.row(UI + 'effet_plaie.png', L('Plaie profonde', 'Deep Wound'), L('12 % des dégâts du coup en 3 s. Ne se cumule pas : le plus fort reste.', "12% of the hit's damage over 3 s. No stacking: the highest one stays."), RX + 26, 968, 1)
f.row(UI + 'dague_paire.png', L('Une dans chaque main', 'One in each hand'), L("6 ferraille : +2 d'attaque, +75 % dégâts, -5 % vitesse d'attaque.", 'Craft it for 6 scrap: +2 attack, +75% damage, -5% attack speed.'), RX + 26, 1038)
f.row(I + 'metal_scrap.png', L('Recyclage', 'Salvage'), L('Une dague recyclée rend 2 ferraille.', 'A salvaged dagger gives back 2 scrap.'), RX + 26, 1108, 1)
f.save('Assassin.png')

# --- Chronomancien
f = sheet(L('CHRONOMANCIEN', 'CHRONOMANCER'), L('Tes coups reviennent. Toi aussi.', 'Every blow comes back. So do you.'), 'Chronomancer', (255, 158, 214), (122, 52, 98), 'chrono',
          [(HP, '30'), (MP, '40'), (INT, '+3'), (STR, '+1'), (DEX, '+1'), (CHR, '-1')], 'chrono/test_chrono_echo_coup2.png', (300, 180, 860, 580), L("L'Écho frappe à son tour, 0,7 seconde plus tard", 'The Echo strikes in turn, 0.7 seconds later'),
          [(I + 'mod/baton.png', L('Bâton-\naiguille', 'Clockhand\nStaff'), 1), (I + 'mod/manteau.png', L('Manteau-\ncadran', 'Dial\nMantle'), 1), 'boots', 'torch', 'heal', 'mana', 'bread'],
          L('Avec une pomme. Il connaît aussi Time Rift.', 'Plus an apple. Also knows Time Rift.'))
f.panel(L("L'Écho", 'The Echo'), RX, 262, RW, 254)
f.paste(UI + 'temps_echo.png', RX + 28, 326, 3)
for k, (a, b) in enumerate([('0.7 s', L('plus tard', 'later')), ('40%', L('de tes dégâts', 'of your damage')), ('+3', L('PM par ennemi tué', 'MP per Echo kill'))]): f.big(a, b, RX + 150 + 250 * k, 322, 250)
lines(f, [L("Un double de toi refait tes coups, tes tirs et tes sorts de dégâts, de là où tu étais.", 'A double of yourself repeats your blows, shots and damaging spells, from where you stood.')], RX + 24, 436, RW - 48)
f.panel(L('Sort de base : Rembobinage', 'Starting spell: Rewind'), RX, 530, RW, 330)
f.paste(I + 'spells/rewind.png', RX + 28, 584, 2); f.text(L('12 PM, 20 s', '12 MP, 20 s'), RX + 24, 664, 200, MUTED)
lines(f, [L('Tu reviens là où tu étais il y a 3 secondes.', 'You return to where you stood 3 seconds ago.'), L('Les PV perdus depuis te sont rendus, jusqu\'à 40 % de tes PV max.', 'HP lost since then is restored, up to 40% of your max HP.')], RX + 150, 592, RW - 170)
f.row(UI + 'temps_echo_fort.png', L("L'Écho à 100 % pendant 5 s", 'Echo at 100% for 5 s'), L('Frappe, rembobine, frappe encore : tout compte double.', 'Strike, rewind, strike again: everything counts twice.'), RX + 26, 712)
f.row(I + 'spells/time_rift.png', 'Time Rift', L("Dégâts selon l'INT, ennemis Rifted : +20 % de dégâts de l'Écho.", 'Placed on the floor. Rifted foes take +20% Echo damage.'), RX + 26, 784, 1)
f.panel(L('Reliques', 'Relics'), RX, 874, RW, 320)
f.row(I + 'mod/baton.png', L('Bâton-aiguille', 'Clockhand Staff'), L("Une arme d'hast. L'Écho frappe à 50 % au lieu de 40 %.", 'A polearm, 6 attack. The Echo strikes at 50% instead of 40%.'), RX + 26, 946, 2)
f.row(I + 'mod/manteau.png', L('Manteau-cadran', 'Dial Mantle'), L('Rembobinage recharge 4 s plus vite : 16 s.', 'Rewind recharges 4 s faster: 16 s.'), RX + 26, 1066, 2)
f.save(L('Chronomancien.png', 'Chronomancer.png'))

# --- Colosse
f = sheet(L('COLOSSE', 'COLOSSUS'), L("Une statue qui s'est levée. Rien ne la fait reculer.", 'A statue that woke up. Nothing moves it.'), 'Colossus', (255, 190, 104), (98, 74, 50), 'colosse',
          [(HP, '55'), (MP, '20'), (CON, '+4'), (STR, '+1'), (DEX, '-3'), (INT, '-1')], 'colosse/test_colosse_coup.png', (390, 190, 950, 590), L('La Forme de pierre encaisse les coups', 'Stone Form, soaking up the blows'),
          [(I + 'mod/clef.png', L('Clé de\nvoûte', 'Keystone'), 1), (I + 'mod/menhir.png', 'Menhir', 1), (I + 'mod/idole.png', L("Visage\nd'idole", "Idol's\nFace"), 1), (I + 'mod/basalte.png', L('Cuirasse\nde basalte', 'Basalt\nCuirass'), 1), (I + 'mod/basalte_bottes.png', L('Jambières\nde basalte', 'Basalt\nGreaves'), 1), 'torch', 'heal', 'bread'],
          L("L'armure qu'il porte ne pèse rien.", 'The armor it wears weighs nothing.'))
f.panel(L('Sort de base : Forme de pierre', 'Starting spell: Stone Form'), RX, 262, RW, 246)
f.paste(I + 'spells/stone_form.png', RX + 28, 318, 2); f.text(L('5 PM, 15 s', '5 MP, 15 s'), RX + 26, 398, 200, MUTED)
for k, (a, b) in enumerate([('4 s', L('en statue', 'as a statue')), ('80%', L('des dégâts absorbés', 'of damage absorbed')), (L('5 cases', '5 tiles'), L('ennemis attirés', 'foes taunted'))]): f.big(a, b, RX + 150 + 250 * k, 318, 250)
f.text(L("Tu ne bouges plus. Feu, poison, saignement, toile et étourdissement s'arrêtent.", "You can't move. Fire, poison, bleeding, webs and stuns end at once."), RX + 24, 442, RW - 48)
f.panel(L('Éclatement', 'Shatter'), RX, 522, RW, 236)
f.paste(UI + 'pierre_eclat.png', RX + 28, 580, 3)
for k, (a, b) in enumerate([('8', L('dégâts, +2 par CON', 'damage, +2 per CON')), ('+50%', L('des dégâts absorbés', 'of damage absorbed')), ('15%', L('des dégâts subis en PV', 'of damage taken as HP'))]): f.big(a, b, RX + 150 + 250 * k, 576, 250)
f.text(L("Éclate à la fin, ou dès que tu attaques. Repousse à 2,5 cases. Réplique : ton prochain coup de mêlée ajoute 15 % des dégâts subis (30 s).", 'Bursts at the end, or as soon as you attack. Knocks back within 2.5 tiles. Aftershock: your next melee hit adds 15% of the damage taken (30 s).'), RX + 24, 692, RW - 48)
f.panel(L('Toujours actif', 'Always on'), RX, 772, RW, 278)
f.row(UI + 'monument.png', 'Monument', L('Tous les 100 dégâts encaissés : +1 PV max, +2 dès l\'étage 11, +3 dès le 21. Tu grandis.', 'Every 100 damage: +1 Max HP, +2 from floor 11, +3 from floor 21.'), RX + 26, 830)
f.row(UI + 'pierre_prete.png', L('Gardien', 'Guardian'), L('Les alliés et serviteurs à 4 cases subissent 20 % de dégâts en moins.', 'Allies and servants within 4 tiles take 20% less damage.'), RX + 26, 884, 1)
f.row(UI + 'effet_rempart.png', L('Inébranlable', 'Unstoppable'), L("Rien ne te repousse.", 'Nothing knocks you back.'), RX + 26, 938, 1)
f.row(I + 'mod/clef.png', L('Poids', 'Heft'), L('Toute arme de mêlée ajoute 5 % de tes PV max en dégâts.', 'Any melee weapon adds 5% of your Max HP as damage.'), RX + 26, 992, 1)
f.panel(L('Reliques', 'Relics'), RX, 1064, RW, 130)
f.row(I + 'mod/menhir.png', 'Menhir', L('Un bouclier. Forme de pierre recharge en 12 s au lieu de 15.', 'A shield. Stone Form recharges in 12 s instead of 15.'), RX + 26, 1124, 1)
f.save(L('Colosse.png', 'Colossus.png'))

# --- Hexeater
f = sheet(L('MANGEMALÉFICE', 'HEXEATER'), L("Un seul sort. Il a faim.", 'One spell. It is hungry.'), 'Hexeater', (236, 110, 214), (92, 44, 110), 'hexe',
          [(HP, '25'), (MP, '45'), (INT, '+4'), (PER, '+1'), (STR, '-2'), (CON, '-2')], 'hexvue/test_hex_repas_2.png', (400, 170, 880, 510), L("Il dévore un objet maudit", 'Devouring a cursed item'),
          [(I + 'mod/hex_capuche.png', L('Capuche', "Hexeater's\nHood"), 1), (I + 'mod/hex_robe.png', L('Robe', "Hexeater's\nRobe"), 1), 'torch', 'heal', 'bread'],
          L('Et deux objets maudits à manger tout de suite.', 'And two cursed items to eat right away.'))
f.panel(L('Dévorer', 'Devour'), RX, 262, RW, 236)
f.paste(UI + 'hex_gueule.png', RX + 28, 320, 3)
for k, (a, b) in enumerate([('+1', L('par point maudit', 'Curse per -1')), ('+1', L('dégât par 2 dévorées', 'damage per 2 Curses')), ('+4%', L('dégâts par INT', 'damage per INT'))]): f.big(a, b, RX + 150 + 250 * k, 316, 250)
f.text(L("Donne-lui un objet maudit de ton sac : il est détruit, le sort grandit pour de bon. Aucune limite.", 'Feed it a cursed item from your bag: the item is destroyed, the spell grows for good. No limit.'), RX + 24, 430, RW - 48)
f.panel(L('Cinq formes, 6 PM', 'Five forms, 6 MP'), RX, 512, RW, 402)
for k, (n, fr, en, dfr, den) in enumerate(((0, 'Trait maudit', 'Hex Bolt', 'Une gueule, 10 dégâts.', 'One maw, 10 damage.'), (9, 'Fourche maudite', 'Hex Fork', 'Deux gueules de plus, à 40 % des dégâts.', 'Two more maws, 40% damage each.'),
        (22, 'Traque maudite', 'Hex Hunt', 'Les gueules poursuivent les ennemis.', 'The maws chase foes.'), (42, 'Éclat maudit', 'Hex Burst', "La grande éclate : 50 % des dégâts à 1,5 case.", 'The main one bursts: 50% damage within 1.5 tiles.'),
        (75, 'Gueule maudite', 'Hex Maw', 'Elle dévore un ennemi sous 10 % de PV (sauf boss) et rend 3 PM.', 'It devours a foe below 10% HP (not bosses), 3 MP back.'))):
    f.row(I + 'spells/hungry_hex%s.png' % ('' if k == 0 else '_%d' % (k + 1)), L(fr, en) + '  (%d)' % n, L(dfr, den), RX + 26, 570 + 68 * k, 1)
f.panel(L('Flétrissure', 'Blight'), RX, 928, RW, 122)
f.row(UI + 'hex_fletri.png', '25%', L('de tes victimes lâchent un objet maudit.', 'of the foes you kill drop a cursed item: there is always more to eat.'), RX + 26, 986)
f.panel(L('Reliques', 'Relics'), RX, 1064, RW, 130)
f.row(I + 'mod/hex_capuche.png', L('Capuche et robe', "Hexeater's Hood and Robe"), L('Flétrissure à 35 % au lieu de 25 %. +1 INT.', 'Blight at 35% instead of 25%. +1 INT.'), RX + 26, 1122, 1)
f.save(L('Mangemalefice.png', 'Hexeater.png'))

# --- Gambler
f = sheet('GAMBLER', L('La maison perd toujours.', 'The house always loses.'), 'Cardsharp', (255, 104, 96), (124, 34, 44), 'gambler',
          [(HP, '25'), (MP, '40'), (INT, '+2'), (CHR, '+2'), (STR, '-2'), (CON, '-2')], 'maison/test_maison_de_pres.png', (330, 90, 950, 533), L('Le Croupier, dans son château de cartes', 'The Dealer, in the House of Cards'),
          [(I + 'mod/cs_arc.png', L('Arc', 'Fan Bow'), 1), (I + 'mod/cs_chapeau.png', L('Chapeau', "High\nRoller's\nHat"), 1), (I + 'mod/cs_gilet.png', L('Gilet', "Gambler's\nVest"), 1), (I + 'mod/cs_gants.png', L('Gants', 'Quick\nSleeves'), 1), (I + 'mod/cs_cape.png', L('Cape', 'Cloak\nof Cards'), 1), 'heal', 'mana', 'torch'],
          L('Une carte trouvée à chaque étage.', 'And a card found on every floor. Fan Bow: [Aim Free], its cards fly straight to the crosshair.'))
f.panel(L('La table de cartes', 'The Card Table'), RX, 262, RW, 470)
f.photo('cartes/test_cartes_table_royale.png', (300, 122, 980, 600), RX + 26, 330, 372, 220)
f.text(L('La main reste sur le sort. Ses cartes ajoutent aussi leurs dégâts.', 'The hand stays on the spell. Its cards add their damage too. Straight Flush and Four of a Kind mix the effects.'), RX + 24, 572, 380)
for k, (ic, fr, en, dfr, den) in enumerate((('cs_feu', 'Paire', 'Pair', 'Le sort brûle.', 'The spell sets foes on fire.'), ('cs_rebond', 'Double paire', 'Two Pair', 'Il rebondit deux fois.', 'It bounces to 2 more foes.'), ('cs_eclair', 'Suite', 'Straight', 'Incantation 10 % plus courte.', 'Casts 10% faster.'),
        ('cs_cible', 'Couleur', 'Flush', 'Tes cartes suivent sa cible.', 'Marks foes: cards chase them.'), ('cs_explosion', 'Brelan', 'Three of a Kind', "Il explose à l'impact.", 'It explodes on impact.'), ('cs_quinte', 'Quinte royale', 'Royal Flush', 'Tout, une fois. Puis 4 cartes.', 'All of it, once. Then 4 new cards.'))):
    f.row(UI + ic + '.png', L(fr, en), L(dfr, den), RX + 428, 326 + 65 * k)
f.text(L("17 mains, jusqu'à 4 cartes par sort.", '17 hands, up to 4 cards each:'), RX + 428, 280, 420, MUTED)
f.panel(L('Pioche, comme au blackjack', 'Draw, as in blackjack'), RX, 746, RW, 168)
for k, n in enumerate((14 + 12, 1)): f.paste(UI + 'carte_%d.png' % n, RX + 26 + 70 * k, 806, 2)
for k, (a, b) in enumerate([('20 s', L('de bonus', 'of bonuses')), ('+25%', L('sur tes sorts, à 21', 'Spell Damage at 21')), ('-30%', L('au-dessus de 21', 'Bust, above 21'))]): f.big(a, b, RX + 170 + 245 * k, 806, 245)
f.panel(L('Château de cartes : le donjon bonus', 'House of Cards: the bonus dungeon'), RX, 928, RW, 266)
f.text(L("Ouvert à toutes les classes. Tu doubles sa chance d'apparaître. Bats le Croupier et choisis une carte permanente parmi trois, pour tous tes sorts :", 'Open to every class. You double its chance to appear. Beat the Dealer and pick one permanent card out of three, for every spell at once:'), RX + 24, 982, RW - 48)
for k, (n, fr, en) in enumerate(((18, u'5 de cœur', '5 of Hearts'), (37, 'valet de trèfle', 'Jack of Clubs'), (1, 'as de pique', 'Ace of Spades'))):
    x = RX + 150 + 280 * k; w, h = f.paste(UI + 'grande_%d.png' % n, x, 1050, 1); t = L(fr, en); f.d.text((x + (w - f.d.textlength(t, font=BODY)) / 2, 1050 + h + 8), t, font=BODY, fill=TEXT)
f.save('Gambler.png')
