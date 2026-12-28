# L'image qui resume tout le mod, avec les memes polices et icones que les fiches. usage : comme fiches.py
exec(open('fiches.py', encoding='utf-8').read().split("I = 'items/images/'")[0])
GOLD = (255, 214, 102)
f = Fiche.__new__(Fiche); f.H = H = 1500
f.im = Image.new('RGBA', (W, H), BACK + (255,)); f.d = ImageDraw.Draw(f.im); f.d.fontmode = '1'; f.accent, f.dark = GOLD, (134, 74, 30)
for y in range(0, H, 40):
    for x in range(-40, W, 80): f.d.rectangle((x + (y // 40 % 2) * 40 + 2, y + 2, x + (y // 40 % 2) * 40 + 77, y + 37), fill=(23, 21, 30))
f.d.rectangle((8, 8, W - 9, H - 9), outline=f.dark, width=6); f.d.rectangle((16, 16, W - 17, H - 17), outline=GOLD, width=2)
def centre(t, font, x, y, w, color): f.d.text((x + (w - f.d.textlength(t, font=font)) / 2, y), t, font=font, fill=color)
centre('BARONY MODDED EXPANSION', TITLE(88), 0, 30, W, GOLD)
centre('8 new classes, a new race, a bonus dungeon and an Endless mode', TITLE(32), 0, 130, W, TEXT)
CLASSES = [('Sanctifier', 'Sanctifier', 'sanct', (255, 214, 102), (134, 74, 30), 'Bare-handed fighter. Sanctifies items: +1, a stat and a power.'),
    ('Thanaturge', 'Thanaturge', 'thana', (112, 226, 200), (78, 52, 128), 'Archer, summoner and healer. Guardian, Watcher and Mana Arrow.'),
    ('Gunslinger', 'Fusilier', 'fusilier', (132, 196, 255), (52, 74, 120), 'One rifle, upgraded every floor, and one spell. Very hard.'),
    ('Assassin', 'Assassin', 'assassin', (190, 140, 255), (78, 46, 120), 'Invisible while sneaking. Backstab, Shadow Dash and daggers.'),
    ('Chronomancer', 'Chronomancer', 'chrono', (255, 158, 214), (122, 52, 98), 'Blows, shots and spells strike twice. Rewind brings you back.'),
    ('Colossus', 'Colossus', 'colosse', (255, 190, 104), (98, 74, 50), 'A Stone Golem tank. Stone Form, Shatter, and growing Max HP.'),
    ('Hexeater', 'Hexeater', 'hexe', (236, 110, 214), (92, 44, 110), 'Eats cursed items to grow its only spell, Hungry Hex.'),
    ('Gambler', 'Cardsharp', 'gambler', (255, 104, 96), (124, 34, 44), 'Draws cards like blackjack and lays poker hands on spells.')]
CW, CH = 370, 530
for k, (name, icon, hero, a, dk, what) in enumerate(CLASSES):
    x, y = M + 4 + (k % 4) * (CW + 13), 190 + (k // 4) * (CH + 14)
    f.accent, f.dark = a, dk
    f.d.rectangle((x, y, x + CW - 1, y + CH - 1), fill=PANEL, outline=dk, width=3)
    f.photo(os.path.join(os.path.abspath(HEROES), hero + '.png'), (0, 0, 560, 600), x + 16, y + 16, CW - 32, 362)
    f.paste(CS + 'IconBG%s_00.png' % icon, x + 14, y + 388, 1); f.paste(CS + 'Icon_%sOn_00.png' % icon, x + 14, y + 388, 1)
    f.d.text((x + 76, y + 396), name.upper(), font=TITLE(40 if len(name) < 11 else 32), fill=a)
    f.text(what, x + 16, y + 450, CW - 32)
BW = (W - 2 * M - 8 - 26) // 3
def bloc(k, title, a, dk, photo, box, s):
    x, y = M + 4 + k * (BW + 13), 1280 - 4
    f.accent, f.dark = a, dk
    f.d.rectangle((x, y, x + BW - 1, y + 174), fill=PANEL, outline=dk, width=3); f.d.rectangle((x, y, x + 7, y + 174), fill=a)
    tx = x + 22; tw = BW - 40
    if photo: f.photo(photo, box, x + BW - 170, y + 16, 154, 142); tw -= 172
    f.d.text((tx, y + 8), title, font=TITLE(32), fill=a); f.text(s, tx, y + 50, tw, lead=20)
bloc(0, 'Stone Golem', (200, 190, 170), (98, 74, 50), None, None, 'New race for every class. Immune to poison and bleeding, carries any weight, pushes boulders and eats Rocks. Crystal Golems leave you alone.')
bloc(1, 'House of Cards', (255, 104, 96), (124, 34, 44), 'maison/test_maison_de_pres.png', (430, 100, 850, 490), 'Bonus dungeon behind a card portal. Beat the Dealer for a permanent card, then shop.')
bloc(2, 'Endless mode', (140, 220, 140), (50, 100, 60), 'endless/test_endless_voyageur.png', (440, 130, 840, 500), 'Ask the Wanderer at the start. After the final boss, the dungeon loops, and any monster can appear.')
f.d.text((M, H - 40), 'Barony 5.0.2, unofficial mod. On the Steam Workshop. Its own .exe: run Install.bat.', font=BODY, fill=MUTED)
f.im.convert('RGB').save(os.path.join(OUT, '00_Barony_Modded_Expansion.png')); print('resume', f.im.size)
