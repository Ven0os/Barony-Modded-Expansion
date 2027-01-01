BARONY MODDED EXPANSION - for Barony 5.0.2 (formerly MO: Classes)
Classes: Sanctifier, Thanaturge, Gunslinger, Assassin, Chronomancer, Colossus, Hexeater, Gambler, Humanoid Slime
Races: Stone Golem and Card Soldier. Endless mode. Bonus dungeon: the House of Cards.
==================================================================

INSTALL
  This mod has its own .exe: do not load it in the game's Mods menu, it does nothing there.
  1. Double-click Install.bat in this folder. It makes a separate copy of your own Barony
     (about 1.3 GB) and adds the mod to that copy. Your Steam game is not modified.
  2. Start barony.exe in the new folder, or use the desktop shortcut.

  By hand, without the script:
  1. Copy your whole Barony folder to another place.
  2. Copy everything inside "files" into that copy, and accept to replace the files.
  3. Start barony.exe in that copy.

  Never start the barony.exe inside "files": it lacks the game's own files there,
  and Windows will say that libpng16.dll is missing.

  Update: run Install.bat again, with the same folder. Your modded saves are kept.
  Uninstall: delete the modded copy. Your Steam game was never touched.

  The first launch plays the intro (Esc, three times, to skip it) and offers the tutorial:
  this is normal, the modded copy starts with fresh settings. The main menu shows the
  mod's banner, and the eight classes are at the end of the class list.

LANGUAGE
  English, like Barony itself.

STAT SCALING OF THE CLASSES
  Diminishing: stat points 1-10 count fully, 11-25 count 35%, above 25 count 25%.
  Class spells start at 70% strength and reach 100% at level 16.

HUMANOID SLIME
  Playable as a Slime. It wears an armor that cannot be removed, and only accessories.
  Predation: devour an enemy below 5% HP. A red frame on its health bar shows when you can.
  Metamorphosis: take the shape, stats and spells of a creature you devoured. The more of
  them you eat, the stronger the shape.

SANCTIFIER - 40 HP, 30 MP, +2 STR, +2 CON, -1 DEX, -1 PER
  Starts with a full armor set of its own (Hallowed Diadem, Sanctifier's Cuirass and
  Boots, Hallowed Wraps) with plain leather stats, a healing potion, a torch and bread.
  Fists: a fully charged punch heals you, and nearby allies by half. Doubled vs undead.

  Seals: each kill lights a seal, 10 at most. With 10 seals, open your bag, press the
  Sanctify button and pick any item, cursed or not. The first one of the run is free.
  An item that is already Sanctified cannot be sanctified again.
    Sanctified       +1 (never above +5), +1 to a random stat and one power.
                     A cursed item becomes +0, and still gets its stat and its power.
    Giga Sanctified  1.5% chance, 3% on a cursed item. +5 with no limit (a -2 becomes +3),
                     3 stat points (sometimes 4), stronger base effects (up to 50%),
                     one more perk, 20% lighter, unbreakable.
  Perks: food satiation, meat from kills, retaliation, damage resistance, HP when eating,
  MP regeneration, or Deep Wound on melee weapons and gloves.
  Sanctified food, potions and scrolls also give 20% of your max MP.
  A Sanctified item sells for 1.5 times its price, a Giga Sanctified one for 3.75 times.

  One power per item, drawn from its type:
    weapon, gloves       Fervor, Smite, Verdict, Harvest
    helm, mask           Heal Aura, Aegis, Purity, Feast
    chest, shield        Rampart, Aegis, Thorns
    cloak                Shroud, Harvest, Purity, Feast
    boots                Pilgrim, Purity, Harvest, Tithe
    jewelry              Clarity, Aegis, Purity, Tithe
    bow, staff, book     Clarity, Harvest
  What they do:
    Aegis      a shield worth 10% of your Max HP, with its own bar above your health.
               It takes damage first, then refills after 8 s without taking any
    Rampart    one hit reduced by 30% every 45 s
    Shroud     +15% damage resistance below 30% HP
    Thorns     returns 20% of melee damage
    Purity     Poison, Bleed and Slow last half as long
    Heal Aura  +2% HP every 6 s, nearby allies too
    Fervor     charged hits give 6% HP
    Harvest    +4% HP and MP on kill
    Smite      melee +20% against undead and demons
    Verdict    melee +20% against a foe below 30% HP
    Pilgrim    +25% HP and MP on each new floor
    Clarity    +3% MP every 8 s
    Feast      +1% satiation on kill
    Tithe      +2% of your gold on kill (3 to 10)
  Each power you wear shows as an icon at the bottom left: hover it to read what it does,
  and how long Aegis or Rampart still recharges.
  At most two items stack the same power. Aegis, Rampart and Shroud never stack, and a
  new floor recharges neither Aegis nor Rampart.
  A curse removed another way (scroll, spell, fountain) leaves the item at +1, no power.

  Starting spell, Pugilist's Judgement (12 MP, 12 s): puts the weapon away and sets the
  fists ablaze. +15% attack speed, 1 + 30% of your Strength as damage, +10% damage resistance,
  5% lifesteal. When it ends, the backlash costs 10% of your Max HP. It can't kill you.

THANATURGE - 30 HP, 40 MP, +2 INT, +1 DEX, +1 CHR, -1 STR
  Starts with the Soulstring Bow, Thanaturge's Cowl, Shroud of Souls, boots, 40 bone and
  30 swift arrows, 2 mana potions, a torch, bread and an apple. Knows the Healing spell.
  Summoning (18 MP): a melee Guardian, and from 9 INT (gear included) a Watcher with a bow.
  +3 HP per INT for the Guardian, +2 for the Watcher. Every 3 INT: +1 STR and CON to the
  Guardian, +1 DEX and PER to the Watcher. They share your level and your experience.
  They heal you and nearby players with their own HP, but always keep a quarter of it.
  Raising a dead servant costs 36 MP. Recalling a living one costs nothing extra.
  A servant that kills or helps to kill gives 3% of your max MP (7 s cooldown).
  Souls: an enemy dying nearby gives one, 3 at most. It heals a servant below 50% HP by
  itself. When you already hold 3: +3 MP.
  Mana Arrow, a spell known from level 1 (11 MP): your next shot within 30 s, with any bow or
  crossbow, becomes a blue laser. One cast, one arrow.
  It pierces enemies, who take 25% more spell damage for 8 s. +5% damage per INT, 75% at most.
  From 8 INT it breaks one wall or door in its path, never more.
  Soulstring Bow: +2 MP on kill. Shroud of Souls: +1 INT.
  Cowl: +1 MP every 3 s. Once per run, below 20% HP, 20% of your MP heals you and you deal
  20% more damage for 6 s. It then gives +1 CON instead.

GUNSLINGER - 25 HP, 30 MP, +4 DEX, +1 PER, -3 CON. Very hard.
  Picking this class sets the Automaton race if you own Legends & Pariahs, or Human if you
  don't. You can still change it. The race you had comes back if you switch class.
  Walks 10% slower forward and 5% faster backward.
  A single rifle, and no other weapon: it can't be dropped, sold, lost or broken.
  Everything that isn't a weapon can be held, in either hand: lockpicks, keys, tools, potions,
  instruments. The rifle waits in the bag while the main hand holds something else, and comes
  back as soon as it is empty. No shield, and pickaxes, spellbooks and foci count as weapons.
  Musketeer's Coat (3 AC): riveted to its frame. It can't come off, wear out or be replaced.
  Musketeer's Hat: doors, chests and objects take 40% of your bullet damage, +5% per blessing.
  Without the hat, a bullet only deals 1 to them.
  Musketeer's Boots and Gloves: riveted too. For looks only (0 AC, no bonus).
  No other armor on its body or head, only circlets, a mask, a cloak, an amulet and a ring.
  It moves at the same speed as any other class.
  No spells but the one in its rifle: it can't learn or cast any other. Scrolls still work.
  Also starts with a torch, 2 healing potions, bread and an apple.
  15 rounds per magazine, infinite ammo. It never reloads on its own: press the Reload key
  (R, in Settings > Controls) to put a fresh magazine in, full or empty.
  Walls and closed doors stop its shots, its spells and their effects.
  Shots have no travel time and no range limit. Full damage up to 5 tiles, then less and less,
  down to 75% from 15 tiles. No creature makes bullets glance off: ghouls, golems and
  skeletons take full damage. A shot that grazes a monster still hits it.
  Each cleared floor: +4 damage (no limit), +8% fire rate (10 levels) or +5 rounds
  per magazine (no limit). Esc keeps the choice for later, in the bag.
  Every 5 floors: one effect out of 3 offered. You keep 3; after that, swap one or keep yours.
    Incendiary   50% chance to burn          Tesla        5% damage to 2 nearby enemies
    Ricochet     bounces at 70% damage       Frost        Slow for 3 s
    Piercing     pierces, +50% armor pierce  Explosive    50% damage within 2 tiles
    Acid         Poison for 5 s              Scavenger    +5 rounds on kill
    Leech        10% lifesteal               Focus        +5% damage per hit in a row, +20% most
    Executioner  +30% below 30% HP           Critical     15% chance to deal double damage
    Impact       knocks back                 Concussive   10% chance to stun for 1 s
    Drum Mag     +8 rounds, 30% faster reload
  Floor 10: one spell, embedded for good. All three scale with INT and
  with the damage of your bullets, and cost bullets from the magazine instead of MP. The Railgun
  always crits.
    Plasma Burst (5 bullets, 5 s), Scorching Railgun (10 bullets, 9 s), Frost Bomb (8 bullets, 9 s)
  Plasma Burst fires 7 bolts that stick to foes and explode after 0.6 s, with half damage within
  1.5 tiles. If the foe dies first, its bolts fly to the next one, or explode if nobody is near.
  Breach: that spell has a 25% chance to blow up a locked door it hits, +3% per point of DEX
  and PER. Half that on iron doors.
  1 to 4 gold on kill. 1% damage resistance per 1000 gold, 10% at most.

ASSASSIN - 30 HP, 30 MP, +2 DEX, -1 STR, -1 CON, -1 CHR
  Starts with a Shadow Dagger, the all-black Nightfall set, a tinkering kit, 8 metal scrap,
  a torch, a healing potion and bread.
  Nightfall set: Hood (1 AC, +1 DEX), Vest (2 AC, +1 DEX), Gloves, Boots and Cloak (1 AC).
  The Hood hides your identity: shopkeepers don't know who you are, and crimes aren't held
  against you once you take it off.
  Camouflage: sneak with no shield, torch or tool in the left hand to turn invisible. An
  enemy who saw you hide still sees you, and so do the bosses that see the invisible.
  Backstab: from behind, while hidden, attack, even up close: a target that turns around at the
  last moment is still hit in the back. A critical hit that ignores armor, plus 7%
  of the target's max HP from 10 DEX. The critical hit is x2, and x3 from 21 DEX. 6 s
  cooldown, reset if the target dies. It also works on peaceful humans and shopkeepers, who
  turn hostile like after any other hit. Never on your followers.
  While hidden, you don't set off the pressure plates wired to a trap: arrows, magic, spears
  and boulders. The other plates still work.
  Shadow Daggers (Sword skill): +30% attack speed, Deep Wound deals 12% of the hit over
  3 s. It does not stack (the highest one stays) but adds to the game's own Bleed.
  Second dagger: craft it with the kit (6 metal scrap, salvage gives 2 back) and equip it.
  It goes to the left hand, adds its own attack to your hits (2 + 2), and strikes again at 75%
  damage, for 5% attack speed.
  Weapon and hunting shops may also sell a +1 or +2 Shadow Dagger while an Assassin is in
  the game.
  Shadow Dash (5 MP, 4 s cooldown), apart from the game's own Dash: from 10 DEX, 3.33 s of melee critical hits (+50% damage), and
  +15% speed for 3 s.

CHRONOMANCER - 30 HP, 40 MP, +3 INT, +1 STR, +1 DEX, -1 CHR
  Starts with the Clockhand Staff, Dial Mantle, Dial Hat, Dial Robe, Dial Gloves, Dial Boots,
  a torch, a healing and a mana potion, bread and an apple. Also knows Time Rift.
  The Echo: a double repeats your blows, shots, throws and damaging spells 0.7 s later, from
  where you stood, at 40% damage. Its blows also hit chests and doors. It never hurts your
  allies, and walls stop its shots.
  An enemy killed by the Echo gives 3 MP.
  Rewind (12 MP, 20 s cooldown): teleports you to where you stood 3 s ago and restores the
  HP lost since then, up to 40% of your max HP. The Echo hits at 100% for 5 s. From 10 INT,
  nearby enemies are slowed for 3 s.
  Time Rift (15 MP): aim at the floor like Meteor and tear time open there, up to 4 tiles
  away, 1.5 tile radius.
  10 damage, +2 per INT. Slows, and marks foes as Rifted for 6 s: they take +20% damage
  from your Echo. The Echo casts it again 0.7 s later.
  Press the details key on any spell of the mod to read its effects and damage bonuses.
  Clockhand Staff: 6 attack, and the Echo hits 10% harder. Dial Mantle: Rewind recharges in 16 s.
  Dial Hat: the Echo hits 5% harder: 55% with the staff.
  Dial Robe: the Echo also casts the spells you learn, for free, damage and healing alike. Not
  for sustained spells, summons, shapes, travel, crafting and spells that cost HP.
  Dial Gloves and Dial Boots: 1 armor each.
  The time left before the next Rewind shows on its icon in your hotbar.

COLOSSUS - 55 HP, 20 MP, +4 CON, +1 STR, -3 DEX, -1 INT
  Starts with the Keystone (mace), the Menhir (shield), Idol's Face, Basalt Cuirass,
  Basalt Greaves (for looks only, 0 AC), a torch, a healing potion and bread.
  Stone Form (5 MP, 15 s cooldown): you turn to stone for 4 s and can't move. 80% of the damage
  is absorbed. Fire, poison, bleeding, slows, webs and stuns end and can't touch you. Enemies
  within 5 tiles are taunted.
  Shatter: the stone bursts after 4 s, or as soon as you attack or cast it again. It deals
  8 damage, +2 per CON, +50% of the damage absorbed (your Max HP at most) within 2.5 tiles,
  knocks enemies back and heals you for 15% of the damage taken in Stone Form. From 10 CON,
  enemies are stunned for 1 s.
  Aftershock: your next melee hit also deals 15% of the damage taken in Stone Form. It lasts
  30 s and is spent on the first enemy you hit.
  Allies and Minotaurs: allies no longer raise it, Minotaurs raise it 75% slower.
  Monument: every 100 damage endured gives Max HP for good: +1 down to floor 10, +2 from
  floor 11, +3 from floor 21. Your body grows with it.
  Guardian: allies and servants within 4 tiles take 20% less damage.
  Unstoppable: nothing knocks you back, and the armor you wear weighs nothing.
  Heft: any melee weapon you hold adds 5% of your Max HP as damage, not only the Keystone.
  Menhir: Stone Form recharges in 12 s.

HEXEATER - 25 HP, 45 MP, +4 INT, +1 PER, -2 STR, -2 CON
  Starts with the Hexeater's Hood and Robe, a quarterstaff, boots, 2 cursed items to eat, 2 potions
  of restore magic, a healing potion, a torch and bread.
  One spell (6 MP) that evolves for good. Press Devour in your bag and pick a cursed item: it is
  destroyed and gives 1 Curse per point below 0 (a -3 ring gives 3). Stacks are eaten one at a
  time. A cursed item stuck on you can be eaten too. Ammo and keys can't.
  Damage: 10, +1 per 2 Curses devoured (no limit), +4% per INT.
  Hex Bolt (0): one maw.
  Hex Fork (9): two more maws on the sides, 40% damage each.
  Hex Hunt (22): the maws chase foes.
  Hex Burst (42): the main maw bursts on impact, 50% damage within 1.5 tiles.
  Hex Maw (75): the main maw devours foes left below 10% HP, except bosses, and gives 3 MP back.
  Blight: 25% of the foes you kill drop a cursed item, 35% with the Hexeater's Hood.
  Hexeater's Robe: +1 INT.

GAMBLER - 25 HP, 40 MP, +2 INT, +2 CHR, +1 DEX, +1 PER, -2 STR, -2 CON
  Starts with the Fan Bow, the High Roller's Hat, the Gambler's Vest, the Quick Sleeves, the
  Cloak of Cards, loafers, a healing potion, a potion of restore magic, a torch
  and bread. Knows Card Throw (5 MP), Card Fan (16 MP) and Showdown (18 MP).
  The vest, the gloves and the loafers give 1 armor each.
  You need at least one drawn card to cast. Your draw sets how many cards Card Throw and
  Card Fan use.
  Card Throw: your cards fly one after another where you aim, and follow your aim while the
  spell is cast. 2 base damage per card.
  Card Fan: your cards fan out, up to 5 tiles. Marked foes first, then the nearest, one each.
  Extra cards go back to them at half damage. 8 base damage per card.
  Both: +3% damage per INT, diminishing, and +0.3% per level. A laid hand adds from +15%
  (High Card) to +125% (Royal Flush).
  Deck: 4 cards on your first floor, then one more on every new floor, out of 52.
  Suits: your cards and your bow's arrows are cards of your deck, picked at random.
    Spades fly 10% faster, Hearts heal you for 10% of the damage, Clubs slow for 3 s, Diamonds +1 MP.
    Another class with the Fan Bow only shoots Diamonds, at -10% damage.
    The bow's cards fly straight to the crosshair.
  Card Table: open it from your inventory, pick a spell and lay up to 4 cards on it. Clicking a spell
  also opens the list of all your spells: choose the one you want in this slot. A card can only be
  on one spell at a time, except a permanent card (see the House of Cards). The hand stays there, and its cards add their damage to the spell.
    High Card         the cards add their damage
    Pair              sets foes on fire
    Rainbow           4 different suits: your cards leap and link both foes: for 5 s, the damage one takes also hurts the other
    Black Hand        4 black cards: confuses foes for 5 s: they strike each other
    Red Hand          4 red cards: heals you for 15% of the damage
    Two Pair          bounces to 2 more foes
    Skip Straight     a straight that skips one rank each time: makes you Fast for 5 s
    Twenty-One        cards worth exactly 21: one cast in three costs no MP
    Straight          casts 10% faster
    Blaze             only faces: frightens foes for 3 s
    Flush             marks foes for 8 s: your cards home in on them and deal +15% damage
    Round the Corner  a straight that goes past the ace: cast twice, the second at half power
    Three of a Kind   explodes on impact: 75% of the damage to foes 2 tiles around; a foe alone burns
    Straight Flush    casts 10% faster, and marks foes
    Four of a Kind    burns, bounces and explodes
    Dead Man's Hand   black aces and black eights: bounces, slays foes below 25% HP
    Royal Flush       every effect for one cast, then its cards become 4 new random ones
  Draw: press the Reload key (R) to draw a card, as in blackjack. Black cards boost attacks, red
  ones boost spells, aces and faces boost both, in % equal to their value, for 20 s. At exactly 21,
  all your spells deal 25% more damage. Above 21, you go Bust: they are lost, and you can't draw for 15 s (10 s
  with the Cloak of Cards) and deal 30% less damage meanwhile. The High Roller's Hat lets you go up
  to 22 and halves the damage of boulders.
  Showdown is aimed at the floor, up to 4 tiles away. The cards you drew land there and explode, 2 tiles
  around (3 at 21).
  The closer to 21, the harder it hits.
  The explosion deals half damage but leaves a red zone for 8 seconds. Showdown holds two hands at the Card Table:
  the Buff hand chooses what the zone gives (damage, speed, casting, healing, mana, temporary HP, protection...),
  the Zone hand chooses who gets it and how (allies too, follows you, 3 tiles, 12 seconds). The buff lasts 2 seconds
  after leaving, and a new zone replaces the last one. Everyone in the zone is marked with Card Enchantment,
  which shows its buffs. Without a Buff hand, it stays empty.

ENDLESS MODE
  A steward with long red hair, the Wanderer, stands by the path where you start. Speak to her and choose:
    Normal Run   defeat the final boss on floor 35 and escape. This is the default.
    Endless Run  defeat the final boss, step through the portal, and the dungeon starts again.
                 Floor 1 is now floor 36. You keep your character and all your equipment.
  Any player can choose, for the whole party. You can change your mind until you go down.
  From floor 36 on, monsters are tougher and stronger, wear matching armor and are 20% more
  numerous. From floor 40, every 5 floors: +4% Max HP, +1% damage reduction (75% at most),
  +2% damage.
  From floor 36 on, any monster can appear on any floor, whatever the biome. Bosses stay in their
  place, and a minotaur is rare. Armor: on the second loop, humanoid
  monsters have a 25% chance for each empty slot (head, body, hands, feet), then 10% more each
  loop, up to 75%. It goes from leather and iron to steel, then crystal.
  The Gambler finds a card on every floor again, and the Gunslinger keeps getting upgrades.
  The loop is kept in your save.

THE HOUSE OF CARDS - bonus dungeon, open to every class
  On each floor, a card portal has a 3.7% chance to appear, 7.4% with a Gambler in the party,
  7.7% with a Card Soldier, 11.4% with both. You hear cards being shuffled when it is there.
  It never replaces a boss floor.
  The House is on the same floor: enter on floor 23 and you stay on floor 23. Its exit leads to the
  next floor, 24.
  Four rooms, one per suit, are kept by card soldiers. Beat Spades and Hearts to open the west
  vault, Clubs and Diamonds to open the east one, and the Dealer to open his own. Their chests hold
  weapons, armor, jewelry, staves and spellbooks of the game. One or two pieces of Gambler
  equipment, the Ring of Gambling or a Gritted Seven also hide in the whole House. Everything is
  unidentified and often blessed.
  The Dealer has more HP and deals more damage on deeper floors. Twice in the fight he hides behind
  his great shield and calls card soldiers, then monsters of the dungeon: kill them all to bring the
  shield down. He also raises it while you look for the heart among his three cards. Nothing goes
  through it. Pick the right card and the shield shatters: he is stunned, and takes double damage for
  the first 1.5 seconds. Beat him for gold and items. A
  Card Merchant then takes over the table and sells the whole Gambler set, the Ring of Gambling, the
  Amulet of Cards, a Gritted Seven, potions, scrolls, food, arrows, a skeleton key, a spellbook and rare jewelry,
  most of them in several copies. He also sells the only Spellbook of Meteor Card, blessed +2.
  Meteor Card (30 MP, needs 100 in Sorcery): a burning ball of cards falls where you aim, up to 4
  tiles away, and hits every foe within 2 tiles. 25% more damage when a Gambler casts it, and the
  poker hand laid on it changes the meteor: fire, a wider blast, a second meteor...
  Prices rise with the floor and the blessing, and drop with your Trading skill.
    Ring of Gambling  +3 INT. Enemies you kill have a 15% chance to drop double gold, +2% per point
                      of Perception, 75% at most. Enemies without gold may drop a few coins.
    Amulet of Cards   every critical hit draws a card that changes its damage, from -50% to +50%.
                      +1 gives 1 Intelligence or 1 Dexterity, +2 gives 2, and so on. Each blessing also
                      adds 5% to every card. A fully charged melee attack is a
                      critical hit. Cursed, it only draws bad cards.
    Gritted Seven     a card held between your teeth. +1 to a random stat (+0 and +1), +2 at +2, and so
                      on. Every 7th hit you land deals +7% damage and restores 7% of your Max HP
                      and 7% of your Max MP.
                      For the Gambler, drawing a card counts as a hit too, up to the 6th.
  Each Gambler also picks one permanent card out of three real cards, for example the 5 of Hearts,
  the Jack of Clubs or the Ace of Spades. A card found on a floor serves one spell at a time. A
  permanent card goes on every spell at once, as often as you like, and is never discarded: a Royal
  Flush only replaces the other cards. Beat the Dealer again to win another one.
  Permanent cards are on the right of the Card Table.

STONE GOLEM - race, playable with every class
  The Colossus is one by default. Pick another race if you prefer: its class doesn't change.
  +2 CON, +4 HP, -3 DEX, -1 CHR, -5 MP.
  Pushes boulders with its bare hands. Immune to poison and bleeding.
  Carries any weight. Every level gives Constitution, and rarely Dexterity.
  When starving, it can eat a wall: 20% slower for 3 s and +10% damage taken for 5 s.
  Only eats Rocks: choose Consume on a Rock in your bag. It feeds you and heals 3% of your Max HP,
  then you chew for 10 s. You start with 5 Rocks. Ordinary food is refused, not wasted.
  Friendly with Humans and Automatons. Crystal Golems and Earth Elementals leave you alone.

CARD SOLDIER - race, playable with every class
  A soldier of the House of Cards: Spades (male) or Hearts (female). No DLC needed.
  House of Cards portals: +4% chance on each floor, on top of the Gambler's bonus. A second
  Card Soldier in the party adds nothing.
  +2 DEX, +1 CHR, +1 INT. Poor at close combat: -20% melee damage.
  Immune to Bleeding. Maces and ranged attacks deal 20% less damage to you. Swords and axes deal
  20% more, and fire deals 1 more damage each time it burns you.
  Friendly with Humans, Automatons and the soldiers of the House of Cards: they leave you alone
  unless you strike first. You must still defeat a room to take its suit from the Dealer.
  The Dealer himself has no mercy: against you, he calls dungeon monsters instead of his cards.

SPELLS OF THE MOD - what they share with the game's own spells
  Hats, foci and effects that boost magic power count for them, and so do Sigil and Absorb Magic.
  Hitting foes with them trains Sorcery or Thaumaturgy. Their explosions break furniture and
  fragile objects, never chests or doors. The Compendium has a page for them: Class Spells.

LIMITS
  Made for Barony 5.0.2 on Windows. Keep Steam running.
  Online lobbies work. Invite friends with the ROOM CODE: they open the modded game,
  go to the Lobby Browser and enter it. Do not use the Steam "Invite" button: Steam
  would start the game without the mod.
  Keep your lobby on "Friends Only": players without the mod can see public lobbies.
  Steam achievements and statistics work with this mod. Online leaderboards stay turned off.
  In multiplayer, everyone needs this same version of the mod.
  Not compatible with S.A.M. or with other mods that replace the .exe or the .json files.

OTHER MODS
  Maps, textures, models, sounds and music from other mods can be played with this one.
  In the modded game, open Mod Menu on the main menu. Workshop mods you subscribed to are in
  the Steam Workshop tab. For a downloaded mod, put its folder in the "mods" folder next to
  barony.exe: it shows up in Local Mods. Load the ones you want, then press Play Game.
  This mod itself is always on: there is nothing to load for it.
  In multiplayer, everyone should load the same mods.

Unofficial mod. Barony is a game by Turning Wheel LLC. Its source code is under the BSD
2-Clause License: see LICENSE.txt.
