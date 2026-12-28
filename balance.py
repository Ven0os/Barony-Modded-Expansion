"""Rend les reglages du mod modifiables : remplace les nombres des constantes par une lecture de data/balance.json
et ecrit le catalogue (valeurs par defaut) pour l'editeur. usage : python balance.py <barony-src/src> <catalogue.json> [--ecrire]"""
import glob, json, os, re, sys
SRC, CAT = sys.argv[1:3]
WANT = re.compile(r'PERCENT|SECONDS|COST|DAMAGE|_HP|HP_|_MP|MP_|BASE|PER_|BONUS|CHANCE|PERMILLE|RADIUS|COOLDOWN|GAIN|_MAX|MAX_|MIN|HEAL|POWER|ODDS|STEP|MORE|TENTHS|GOLD|_STR|_DEX|_CON|_INT|_CHR|FACTOR|ROCKS|MEAL|SCRAP|DELAY|REFILL|TICKS|FOOD|ARMOR|REACH|FLIGHT')
NOT = re.compile(r'APPEARANCE|^COLOR|MODEL|FLAG|SHIFT|MASK|_BIT|FIRST_|_ID$|LABEL|GAUGE|SHADE|_BYTES|LIFT|RENDER|FRAME|_Y$|_X$|_H$|_W$|WIDTH|HEIGHT|SOUND|PACKET|SKILL|SPRITE|TEXTURE|AIM_')
cat = {}
for f in sorted(glob.glob(SRC + '/mod_classes.cpp') + glob.glob(SRC + '/mod_*.inl')):
    group = os.path.basename(f).split('.')[0][4:]
    lines = open(f, 'rb').read().split(b'\n')
    for i, raw in enumerate(lines):
        t = raw.decode('latin1')
        m = re.match(r'^(\s*static (?:constexpr|const) (int|real_t|double|float|Uint32) )(.*?);(.*)$', t, re.S)
        if not m or '[' in m.group(3) or '(' in m.group(3): continue
        kind = m.group(2); parts = m.group(3).split(', '); changed = False
        for k, p in enumerate(parts):
            d = re.match(r'^(\w+) = (-?\d+(?:\.\d+)?)( \* TICKS_PER_SECOND| \* 16\.0)?$', p)
            if not d or not WANT.search(d.group(1)) or NOT.search(d.group(1)): continue
            name, val, unit = d.group(1), d.group(2), d.group(3) or ''
            key = '%s.%s' % (group if group != 'classes' else 'general', name)
            real = '.' in val
            cat[key] = dict(value=float(val) if real else int(val), unit='seconds' if 'TICKS' in unit else 'tiles' if '16' in unit else '', note=m.group(4).split('//')[-1].strip().encode('latin1').decode('utf8', 'replace') if '//' in m.group(4) else '')
            parts[k] = '%s = ModBalance::%s("%s", %s)%s' % (name, 'real' if real else 'get', key, val, unit); changed = True
        if changed:
            head = m.group(1).replace('constexpr', 'const')
            lines[i] = (head + ', '.join(parts) + ';' + m.group(4)).encode('latin1')
    if '--ecrire' in sys.argv: open(f, 'wb').write(b'\n'.join(lines))
json.dump(cat, open(CAT, 'w', encoding='utf8'), indent=1, ensure_ascii=False)
from collections import Counter
print(len(cat), 'reglages', dict(Counter(k.split('.')[0] for k in cat)))

# stats de depart des huit classes : chaque nombre de initStats devient un reglage, les absents valent 0
NAMES = dict(SANCTIFIER='Sanctifier', THANATURGE='Thanaturge', FUSILIER='Gunslinger', ASSASSIN='Assassin', CHRONOMANCER='Chronomancer', COLOSSUS='Colossus', HEXEATER='Hexeater', CARDSHARP='Gambler')
STATS = ['STR', 'DEX', 'CON', 'INT', 'PER', 'CHR', 'HP', 'MP']
path = SRC + '/mod_classes.cpp'
text = open(path, 'rb').read().decode('latin1')
start = text.index('\tvoid initStats(int classnum, Stat* stat)')
end = text.index('\n\t}', start)
body = text[start:end]
heads = list(re.finditer(r'classnum == CLASS_(\w+)', body))
assert heads, 'initStats introuvable'
new, last = body[:heads[0].start()], heads[0].start()
spans = [(h.start(), heads[i + 1].start() if i + 1 < len(heads) else len(body), h.group(1)) for i, h in enumerate(heads)]
for a, b, cls in spans:
    part = body[a:b]; name = NAMES[cls]; seen = set()
    def stat(m):
        s = m.group(2); v = int(m.group(4)) * (1 if m.group(3) == '+=' else -1); key = 'class.%s.%s' % (name, s.replace('MAX', ''))
        if s in ('HP', 'MP'): return '%sstat->%s += ModBalance::get("%s", %d);' % (m.group(1), s, key, v)
        seen.add(s.replace('MAX', '')); cat[key] = dict(value=v, unit='', note='')
        return '%sstat->%s += ModBalance::get("%s", %d);' % (m.group(1), s, key, v)
    part = re.sub(r'(\t*)stat->(STR|DEX|CON|INT|PER|CHR|MAXHP|MAXMP|HP|MP) (\+=|-=) (\d+);', stat, part)
    def skill(m):
        key = 'class.%s.skill_%s' % (name, m.group(1)); cat[key] = dict(value=int(m.group(2)), unit='', note='')
        return 'setProficiency(PRO_%s, ModBalance::get("%s", %s))' % (m.group(1), key, m.group(2))
    part = re.sub(r'setProficiency\(PRO_(\w+), (\d+)\)', skill, part)
    extra = ''
    for s in STATS:
        if s in seen: continue
        key = 'class.%s.%s' % (name, s); cat[key] = dict(value=0, unit='', note='')
        for field in (['MAX' + s, s] if s in ('HP', 'MP') else [s]): extra += '\t\t\tstat->%s += ModBalance::get("%s", 0);\r\n' % (field, key)
    k = part.index('{') + 1
    new += part[:k] + '\r\n' + extra.rstrip('\r\n') + part[k:]
# couts en mana des sorts ecrits dans des tables
def spells(file, pattern, group):
    p = SRC + '/' + file; t = open(p, 'rb').read().decode('latin1'); n = [0]
    def one(m):
        ident, name, cost = m.group(2), m.group(4), m.group(3)
        key = 'spell.%s.mana' % name; cat[key] = dict(value=int(cost), unit='MP', note=''); n[0] += 1
        return m.group(1) + 'ModBalance::get("%s", %s)' % (key, cost) + m.group(5)
    t = re.sub(pattern, one, t)
    if '--ecrire' in sys.argv: open(p, 'wb').write(t.encode('latin1'))
    print(file, 'sorts :', n[0])
if '--ecrire' in sys.argv:
    text = text[:start] + new + text[end:]
    if '#include "mod_balance.hpp"' not in text: text = text.replace('#include "mod_classes.hpp"', '#include "mod_classes.hpp"\r\n#include "mod_balance.hpp"', 1)
    open(path, 'wb').write(text.encode('latin1'))
json.dump(cat, open(CAT, 'w', encoding='utf8'), indent=1, ensure_ascii=False)
print(len(cat), 'reglages en tout')
def cost(m):
    if m.group(2) == 'MANA_ARROW': return m.group(1) + 'MANA_ARROW_COST' + m.group(5)
    if m.group(3) == '0': return m.group(0)
    key = 'spell.%s.mana' % m.group(4).replace(' ', '_'); cat[key] = dict(value=int(m.group(3)), unit='MP', note='')
    return m.group(1) + 'ModBalance::get("%s", %s)' % (key, m.group(3)) + m.group(5)
p = SRC + '/mod_chronomancien.inl'; t = open(p, 'rb').read().decode('latin1')
t = re.sub(r'(\{ SPELL_(\w+), )(\d+)(?=, "([^"]+)")(,)', cost, t)
if '--ecrire' in sys.argv: open(p, 'wb').write(t.encode('latin1'))
json.dump(cat, open(CAT, 'w', encoding='utf8'), indent=1, ensure_ascii=False)
print(len(cat), 'reglages avec les sorts')
