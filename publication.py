# usage : publication.py <jeu modde> <jeu Steam, lu seulement> <captures> <fiches anglaises> <sortie>
# Assemble ce qui part sur le Workshop : seulement les fichiers du mod, jamais ceux du jeu.
import hashlib, os, shutil, sys
from PIL import Image
GAME, STEAM, SHOTS, SHEETS, OUT = sys.argv[1:6]
HERE = os.path.dirname(os.path.abspath(__file__)); TXT = os.path.join(HERE, 'publication')
MOD = os.path.join(OUT, 'SanctifierThanaturge'); PAGE = os.path.join(OUT, 'Page Steam')
sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest().upper()
walk = lambda r: {os.path.relpath(os.path.join(d, f), r).replace('\\', '/') for d, _, fs in os.walk(r) for f in fs}
for d in (MOD, PAGE):
    if os.path.isdir(d): shutil.rmtree(d)
os.makedirs(os.path.join(PAGE, 'images'))

# les fichiers du mod. Les polices n'y sont pas : leur licence interdit d'en diffuser une version modifiee
SKIP = ('fonts/', 'config/', 'savegames/', 'scores/', 'logfiles/', 'crashlogs/', 'mods/', 'LISEZMOI', 'README', 'log.txt', 'barony_base.exe')
# steam_api64.dll et steam_appid.txt vont avec barony.exe (kit Steamworks) : fournis, mais sans controle de l'original
# le mod est installe dans ce jeu : les fichiers d'origine sont dans backup_before_mod, et ceux qu'il a ajoutes ne comptent pas
BACKUP = os.path.join(STEAM, 'backup_before_mod'); LIST = os.path.join(BACKUP, 'added_files.txt')
added = {l.strip().replace('\\', '/') for l in open(LIST, encoding='utf-8-sig')} if os.path.exists(LIST) else set()
orig = lambda k: os.path.join(BACKUP, k) if os.path.exists(os.path.join(BACKUP, k)) else os.path.join(STEAM, k)
a, b = {k for k in walk(STEAM) if k not in added and not k.startswith('backup_before_mod/')}, walk(GAME); base = []
for k in sorted(b):
    if k.startswith(SKIP): continue
    if k in a and sha(orig(k)) == sha(os.path.join(GAME, k)): continue
    t = os.path.join(MOD, 'files', k); os.makedirs(os.path.dirname(t), exist_ok=True); shutil.copy2(os.path.join(GAME, k), t)
    if k in a and k not in ('barony.exe', 'steam_api64.dll', 'steam_appid.txt'): base.append('%s  %s' % (sha(orig(k)), k))
open(os.path.join(MOD, 'barony_5.0.2.sha256'), 'w', newline='\r\n').write('\n'.join(base) + '\n')
for f in ('Install.bat', 'install.ps1'): shutil.copy2(os.path.join(TXT, f), MOD)
shutil.copy2(os.path.join(HERE, 'README.txt'), MOD)
lic = open(os.path.join(HERE, '..', 'barony-src', 'LICENSE.txt'), encoding='utf-8', errors='replace').read()
open(os.path.join(MOD, 'LICENSE.txt'), 'w', encoding='utf-8', newline='\r\n').write(
    'Barony Modded Expansion is an unofficial mod for Barony, a game by Turning Wheel LLC.\n'
    'Its barony.exe is a modified build of the Barony open source release (version 5.0.2).\n'
    'The licenses of that source code follow. The licenses of the libraries shipped with the\n'
    "game (LICENSE.*.txt) are in the player's own copy of Barony.\n\n" + '=' * 80 + '\n\n' + lic)

# vignette (moins de 1 Mo) et banniere : l'illustration, rendue par moddev/illustration (scene.py, pixels.py, titres.py)
ART = os.path.join(HERE, 'illustration'); shutil.copy2(os.path.join(ART, 'vignette.png'), os.path.join(MOD, 'preview.png')); shutil.copy2(os.path.join(ART, 'vignette.png'), os.path.join(PAGE, 'vignette.png'))

# images de la page, en anglais
NAMES = ('Sanctifier', 'Thanaturge', 'Gunslinger', 'Assassin', 'Chronomancer', 'Colossus', 'Hexeater', 'Gambler')
PICS = [(os.path.join(ART, 'banniere.png'), 'banner', None)] + [(os.path.join(SHEETS, n + '.png'), n.lower(), None) for n in NAMES] + [
    (os.path.join(SHOTS, 'fusil/test_fusil_atelier.png'), 'rifle_upgrades', (318, 174, 962, 546)), (os.path.join(SHOTS, 'fusilsorts/test_fusil_sort_choix.png'), 'rifle_spells', (318, 174, 962, 546)),
    (os.path.join(SHOTS, 'giga/test_giga_inventaire.png'), 'giga_item', (0, 0, 570, 384)),
    (os.path.join(SHOTS, 'fusil/test_fusil_infobulle.png'), 'rifle_tooltip', (0, 40, 640, 640)),
    (os.path.join(SHOTS, 'sanct/test_sanct_effets.png'), 'holy_powers', (0, 366, 380, 712)), (os.path.join(SHOTS, 'vfx/test_vfx_sort_0.png'), 'mana_arrow_spell', (0, 226, 580, 712))]
for n, (src, q, box) in enumerate(PICS, 1):
    i = Image.open(src).convert('RGB')
    if box: i = i.crop(box); i = i.resize((i.width * 2, i.height * 2), Image.NEAREST)  # le detail en grand
    i.save(os.path.join(PAGE, 'images', '%02d_%s.jpg' % (n, q)), quality=94, subsampling=0, optimize=True)
cards = Image.new('RGB', (len(NAMES) * 320, 660))  # les fiches du menu, cote a cote
for n, name in enumerate(NAMES): cards.paste(Image.open(os.path.join(SHOTS, 'menu/test_menu_%s_details.png' % {'Gunslinger': 'fusilier', 'Gambler': 'cardsharp'}.get(name, name.lower()))).convert('RGB').crop((0, 60, 320, 720)), (n * 320, 0))
cards.save(os.path.join(PAGE, 'images', '%02d_class_menu.jpg' % (len(PICS) + 1)), quality=90, subsampling=0, optimize=True)
open(os.path.join(PAGE, 'titre.txt'), 'w', encoding='utf-8').write('Barony Modded Expansion')
open(os.path.join(PAGE, 'description_courte.txt'), 'w', encoding='utf-8').write(
    open(os.path.join(TXT, 'description_courte.txt'), encoding='utf-8').read())
for f in ('description_EN.txt', 'description_FR.txt'): shutil.copy2(os.path.join(TXT, f), PAGE)
shutil.copy2(os.path.join(TXT, 'GUIDE.txt'), os.path.join(OUT, 'GUIDE - publier sur Steam.txt'))
for r in (MOD, PAGE): print(os.path.basename(r), len(walk(r)), 'fichiers, %.1f Mo' % (sum(os.path.getsize(os.path.join(r, k)) for k in walk(r)) / 1e6))
print('vignette', os.path.getsize(os.path.join(MOD, 'preview.png')) // 1000, 'Ko ; images', {k: os.path.getsize(os.path.join(PAGE, 'images', k)) // 1000 for k in sorted(os.listdir(os.path.join(PAGE, 'images')))})
print('remplaces :', [l.split('  ')[1] for l in base])
