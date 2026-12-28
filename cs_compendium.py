"""Range les sorts du mod dans le Compendium du jeu et complete leurs etiquettes. Usage : python cs_compendium.py <dossier du jeu>"""
import io, json, os, re, sys
J = sys.argv[1]
def lire(p):
    with io.open(os.path.join(J, p), encoding='utf8', newline='') as f: return f.read()
def ecrire(p, t):
    json.loads(t)
    with io.open(os.path.join(J, p), 'w', encoding='utf8', newline='') as f: f.write(t)
DEGATS = ['plasma_burst', 'scorching_railgun', 'frost_bomb', 'hungry_hex', 'card_throw', 'card_fan', 'showdown', 'time_rift']
EFFETS = ['pugilist_judgement', 'mana_arrow', 'stone_form', 'shadow_dash', 'rewind']
ORDRE = ['pugilist_judgement', 'mana_arrow', 'plasma_burst', 'scorching_railgun', 'frost_bomb', 'shadow_dash', 'rewind', 'time_rift', 'stone_form', 'hungry_hex', 'card_throw', 'card_fan', 'showdown']
# etiquettes de progression
d = json.loads(lire('items/items.json'))
for nom in DEGATS + EFFETS:
    d['spells']['spell_' + nom]['effect_tags'] = ['UTILITY', 'SPELL_LEVEL_DMG' if nom in DEGATS else 'SPELL_LEVEL_EFFECT']
t = lire('items/items.json')
nl = '\r\n' if '\r\n' in t else '\n'
for nom in DEGATS + EFFETS:
    i = t.index('"spell_%s"' % nom); a = t.index('"effect_tags"', i); b = t.index(']', a) + 1
    t = t[:a] + '"effect_tags": ' + json.dumps(d['spells']['spell_' + nom]['effect_tags']) + t[b:]
ecrire('items/items.json', t)
# la page
t = lire('data/compendium/comp_magic.json')
if '"class spells"' not in t:
    nl = '\r\n' if '\r\n' in t else '\n'
    page = {"lore_points": 0, "spell_category": True, "items": [{"spell_" + n: {}} for n in ORDRE],
        "events": ["SPELL_CASTS", "SPELL_FAILURES", "SPELL_DMG", "SPELL_TARGETS"], "events_display": ["RUNS_COLLECTED"]}
    i = t.index('"items"'); i = t.index('{', i) + 1
    t = t[:i] + nl + '\t\t"class spells": ' + json.dumps(page) + ',' + t[i:]
    ecrire('data/compendium/comp_magic.json', t)
t = lire('lang/compendium_lang/contents_magic.json')
if 'class spells' not in t:
    nl = '\r\n' if '\r\n' in t else '\n'
    t = t.replace('{"    SORCERY": "-"},', '{"    BARONY MODDED": "-"},' + nl + '\t\t{"CLASS SPELLS": "class spells"},' + nl + '\t\t{"    SORCERY": "-"},', 1)
    a = t.index('contents_alphabetical'); i = t.index('{"CONTRAVENTION"', a)
    t = t[:i] + '{"CLASS SPELLS": "class spells"},' + nl + '\t\t' + t[i:]
    ecrire('lang/compendium_lang/contents_magic.json', t)
t = lire('lang/compendium_lang/lang_magic.json')
if '"class spells"' not in t:
    nl = '\r\n' if '\r\n' in t else '\n'
    lignes = ["CLASS SPELLS are never found in books.", "Each one belongs to a single calling,", "and no other adventurer can learn it.", "", "Casting them still trains Sorcery or", "Thaumaturgy, like any other spell."]
    i = t.index('{') + 1
    t = t[:i] + nl + '    "class spells": ' + json.dumps({"blurb": lignes}, indent=4).replace('\n', nl + '    ') + ',' + t[i:]
    ecrire('lang/compendium_lang/lang_magic.json', t)
print('ok')
