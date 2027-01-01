	// Showdown et sa zone. cartesorts5 : chaque buff ; cartesorts6 : la seconde main, la table, les images ; hote10 / client10 : l'invite Gambler donne ses buffs a l'hote.
	const int AIM_ = 0xFFC;
	int zoneLvl = 0; // niveau du Gambler a la pose (0 : valeurs de base)
	int zoneHp = 0; // vie du lanceur au moment de la pose (0 : pleine)
	const char* boonNow() { static std::string text; text = ModClasses::testBoons(clientnum); std::replace(text.begin(), text.end(), '\n', ' '); return text.c_str(); }
	bool boon(const char* what) { return ModClasses::testBoons(clientnum).find(what) != std::string::npos; }
	void showdown(int buff, int aimed, bool stay = true, real_t tiles = 3.0) // une zone, et le lanceur dedans ou non
	{
		static real_t x, y;
		static bool known = false;
		once([]() { if ( !known ) { known = true; x = me()->x; y = me()->y; } me()->x = x; me()->y = y; ModClasses::testNoZone(); });
		removeAll(); wait(4);
		once([=]() {
			keepAlive(); preys[0] = dummy(tiles, false, 9000);
			Hands h; std::vector<int> lasting; if ( buff ) { h[SPELL_SHOWDOWN] = allHands().at(buff); } if ( aimed ) { h[AIM_] = allHands().at(aimed); }
			for ( const auto& one : h ) { for ( int c : one.second ) { lasting.push_back(c); } } // permanentes : une carte peut servir aux deux mains
			setDeck({ D_ + 3 }, h, lasting); setDraw({ H_ + 9, C_ + 10 }); });
		wait(4);
		once([=]() { st()->LVL = zoneLvl; if ( zoneHp ) { st()->HP = zoneHp; } hp0s[0] = hpOf(preys[0]); castNowOf(SPELL_SHOWDOWN, std::min(tiles, 3.9) * 16.0); });
		step([]() { return hpOf(preys[0]) < hp0s[0] || elapsed() > 200; });
		wait(3);
		if ( stay ) { once([]() { if ( Entity* e = uidToEntity(preys[0]) ) { me()->x = e->x - 12 * wayX; me()->y = e->y - 12 * wayY; } }); wait(4); }
	}
	void scenarioZone5()
	{
		static int life, mana, seen, str0, dex0, int0; static std::set<std::string> texts;
		once([]() { st()->MAXHP = 200; st()->MAXMP = 100; });
		for ( int k = duoNumber() > 7 ? 9 : 0; k <= (duoNumber() > 7 ? 17 : 8); ++k ) // 5 et 6 : la premiere moitie ; 8 et 9 : la seconde
		{
			once([]() { ModClasses::testNoZone(); str0 = statGetSTR(st(), me()); dex0 = statGetDEX(st(), me()); int0 = statGetINT(st(), me()); });
			showdown(k, 0);
			once([=]() {
				Entity* prey = uidToEntity(preys[0]);
				const int blow = (int)std::lround(100 * ModClasses::hitBonus(prey, me(), DAMAGE_TABLE_SWORD, nullptr, 0)), spell = (int)std::lround(100 * ModClasses::hitBonus(prey, me(), DAMAGE_TABLE_MAGIC, nullptr, SPELL_FORCEBOLT));
				const int walk = (int)std::lround(100 * ModClasses::dashSpeed(0)), cast = ModClasses::castTicks(0, 100), cost = getCostOfSpell(getSpellFromID(SPELL_FIREBALL), me()), plain = getSpellFromID(SPELL_FIREBALL)->mana;
				const int dmg = k == 14 || k == 17 ? 20 : 0, str = k == 15 || k == 17 ? 4 : k == 1 ? 2 : 0, dex = k == 15 || k == 17 ? 4 : k == 2 ? 2 : 0, wits = k == 6 || k == 17 ? 3 : 0;
				const int dulled = (int)std::lround(100 * ModClasses::hitBonus(me(), prey, DAMAGE_TABLE_SWORD, nullptr, 0));
				const bool fast = k == 7 || k == 17, quick = k == 13 || k == 17, cheap = k == 12 || k == 17, swift = k == 9 || k == 17, weak = k == 4 || k == 17;
				say("      %-16s : %d degats, coup %d, sort %d, pas %d, incantation %d, cout %d/%d ; %s", handLabel(k), hp0s[0] - hpOf(preys[0]), blow, spell, walk, cast, cost, plain, boonNow());
				if ( k != 3 ) { check(spell == dmg && blow == dmg && walk == (fast ? 120 : 100) && cast == (quick ? 70 : 100) && cost == (cheap ? (plain * 75 + 99) / 100 : plain) && (k ? *boonNow() != 0 : boon("No buff in this zone")), f("buff : %s", handLabel(k)).c_str());
					const int gs = statGetSTR(st(), me()) - str0, gd = statGetDEX(st(), me()) - dex0, gi = statGetINT(st(), me()) - int0;
					check(gs == str && gd == dex && gi == wits && boon("Attack Speed") == swift && dulled == (weak ? -10 : 0), f("%s : stats, vitesse, affaibli", handLabel(k)).c_str(), f("FOR %d DEX %d INT %d, affaibli %d", gs, gd, gi, dulled)); }
			});
			if ( k == 5 || k == 8 || k == 17 )
			{
				once([]() { life = st()->HP = 100; mana = st()->MP = 40; });
				wait(154);
				once([=]() { const int up = st()->HP - life, more = st()->MP - mana; check((k == 8 || (up >= 12 && up <= 18)) && (k == 5 || (more >= 10 && more <= 20)), "soin et mana, trois secondes", f("+%d PV, +%d PM", up, more)); });
			}
			if ( k == 10 ) { once([]() { life = st()->HP = 200; me()->modHP(-40); check(st()->HP == 166, "Blaze : 40 degats en font 34", f("%d", life - st()->HP)); }); }
			if ( k == 11 ) { once([]() { life = st()->HP = 200; me()->modHP(-20); const int first = st()->HP; me()->modHP(-20); check(first == 200 && st()->HP == 190, "30 PV temporaires encaissent d'abord", f("%d puis %d", first, st()->HP)); }); }
			if ( k == 16 ) { once([]() { st()->HP = 5; me()->modHP(-50); const int left = st()->HP; check(left == 1 && !boon("lethal"), "la main du mort sauve une fois", f("%d PV ; %s", left, boonNow())); st()->HP = 200; }); wait(20); once([]() { check(!boon("lethal"), "et une seule par zone", boonNow()); }); }
			if ( k == 3 ) { once([]() { texts.clear(); }); step([]() { texts.insert(boonNow()); keepAlive(); return elapsed() > 230; }); once([]() { check(texts.size() >= 2 && texts.size() <= 4, "Rainbow : le buff change toutes les deux secondes", f("%d", (int)texts.size())); for ( const auto& t : texts ) { say("        %s", t.c_str()); } }); }
			if ( k == 17 ) { once([]() { check(handOn(SPELL_SHOWDOWN) == allHands().at(17), "Royal Flush permanente : elle reste"); }); wait(230); once([]() { check(*boonNow() == 0, "Royal Flush : cinq secondes", boonNow()); }); }
			if ( k == 2 ) // huit secondes, puis deux de plus ; et deux secondes apres en etre sorti
			{
				step([]() { seen = elapsed(); return *boonNow() == 0 || elapsed() > 700; });
				once([]() { check(seen > 440 && seen < 510, "la zone dure 8 s, le buff 2 s de plus", f("%d ticks", seen)); });
				showdown(2, 0);
				once([]() { check(boon("Dexterity"), "de nouveau dedans"); me()->x -= 60 * wayX; me()->y -= 60 * wayY; });
				step([]() { seen = elapsed(); return *boonNow() == 0 || elapsed() > 300; });
				once([]() { check(seen > 85 && seen < 115, "sorti, il garde le buff deux secondes", f("%d ticks", seen)); });
			}
		}
		if ( duoNumber() > 7 ) { return; }
		once([]() { zoneLvl = 10; ModClasses::testNoZone(); str0 = statGetSTR(st(), me()); });
		showdown(1, 0); once([]() { const int gain = statGetSTR(st(), me()) - str0; check(gain == 3, "niveau 10 : +2 Strength devient +3", f("+%d ; %s", gain, boonNow())); });
		showdown(14, 0); once([]() { check(boon("+13% Damage"), "niveau 10 : les degats montent de 13 %", boonNow()); });
		showdown(4, 0); once([]() { check(boon("-13% Damage"), "niveau 10 : Weakened aussi", boonNow()); });
		showdown(9, 0); once([]() { check(boon("+26% Attack Speed"), "niveau 10 : la vitesse d'attaque aussi", boonNow()); });
		once([]() { zoneLvl = 0; st()->LVL = 1; ModClasses::testNoZone(); });
	}
	void scenarioZone6()
	{
		static int lasted, life; static Uint32 pal;
		once([]() { st()->MAXHP = 200; st()->MAXMP = 100; });
		for ( int k = duoNumber() > 7 ? 9 : 0; k <= (duoNumber() > 7 ? 17 : 8); ++k ) // 5 et 6 : la premiere moitie ; 8 et 9 : la seconde
		{
			const bool follow = k == 1 || k == 7 || k == 14 || k == 16 || k == 17, far4 = k == 11 || k == 15 || k == 17, wide = far4 || k == 2 || k == 7 || k == 16;
			const int stays = k == 12 || k == 15 || k == 17 ? 900 : k == 3 || k == 14 || k == 6 ? 700 : 500; // zone + 2 s (Two Pair : + 6 s)
			const bool lasts = stays > 500;
			showdown(14, k, false, 3.9);
			once([=]() { Entity* prey = uidToEntity(preys[0]); check((*boonNow() != 0) == (follow || far4), f("%s : la zone %s", handLabel(k), follow ? "le suit" : far4 ? "l'atteint a 4 cases" : "reste au loin").c_str(), f("%.0f ; %s", hypot(prey->x - me()->x, prey->y - me()->y), boonNow()));
				me()->x = prey->x - 41 * wayX; me()->y = prey->y - 41 * wayY; pal = dummy(1.4, true, 500, HUMAN); if ( Entity* e = uidToEntity(pal) ) { forceFollower(*me(), *e); e->monsterAllyIndex = 0; } });
			wait(125);
			once([=]() {
				Entity *prey = uidToEntity(preys[0]), *e = uidToEntity(pal);
				check((*boonNow() != 0) == (follow || wide), f("%s : a 2,5 cases", handLabel(k)).c_str(), boonNow());
				const int help = e && prey ? (int)std::lround(100 * ModClasses::hitBonus(prey, e, DAMAGE_TABLE_SWORD, nullptr, 0)) : -1; check(help == 10, f("%s : son compagnon buffe", handLabel(k)).c_str(), f("+%d%%", help));
				me()->x = prey->x - 12 * wayX; me()->y = prey->y - 12 * wayY; });
			if ( k == 0 || lasts ) { step([]() { lasted = elapsed(); keepAlive(); return *boonNow() == 0 && elapsed() > 5 ? true : elapsed() > 1000; }); once([=]() { const int whole = lasted + 130; check(whole > stays - 60 && whole < stays + 20, f("%s : duree", handLabel(k)).c_str(), f("%d ticks", whole)); }); }
		}
		if ( duoNumber() > 7 ) { return; }
		once([]() { ModClasses::testNoZone(); });
		once([]() { life = zoneHp = 100; }); showdown(13, 5, true, 1.5); once([]() { zoneHp = 0; });
		once([]() { check(st()->HP - life >= 28 && st()->HP - life <= 36, "Red Hand : la pose soigne 15 %", f("+%d", st()->HP - life)); });
		showdown(13, 4, false); wait(70);
		once([]() { Entity* e = uidToEntity(preys[0]); check(e && e->getStats()->getEffectActive(EFF_SLOW), "Black Hand : les ennemis sont ralentis"); });
		showdown(13, 9, false); wait(70);
		once([]() { Entity* e = uidToEntity(preys[0]); check(e && e->flags[BURNING], "Straight : les ennemis brulent"); });
		showdown(13, 13, false); once([]() { hp0s[0] = hpOf(preys[0]); }); wait(120);
		once([]() { check(hpOf(preys[0]) < hp0s[0], "Trips : la zone blesse chaque seconde", f("%d", hp0s[0] - hpOf(preys[0]))); });
	}
	int zoneRings() { int n = 0; for ( node_t* e = map.entities->first; e; e = e->next ) { Entity* one = (Entity*)e->element; n += one->flags[NOUPDATE] && one->z > 6.9 && one->z < 7.1 && one->skill[5] == 9 && one->scalex > 1.2 && one->scalex < 2.8; } return n; }
	void scenarioZone10() // viser au sol : le cercle du jeu, l'anneau a la vraie taille, et rien avant d'attaquer
	{
		once([]() { st()->MAXHP = 200; st()->MAXMP = 100; });
		for ( int k = 0; k < 3; ++k )
		{
			static const real_t WHERE[] = { 32.0, 56.0, 200.0 };
			removeAll(); wait(4);
			once([=]() { ModClasses::testNoZone(); keepAlive(); me()->pitch = 0; preys[0] = dummy(k ? 4.2 : 2.6, false, 9000); preys[1] = dummy(k == 1 ? 7.5 : k ? 1.0 : 5.5, false, 9000); hp0s[0] = hp0s[1] = 9000; Hands h; h[SPELL_SHOWDOWN] = allHands().at(9); if ( k == 1 ) { h[AIM_] = allHands().at(11); } std::vector<int> l; for ( const auto& one : h ) { for ( int c : one.second ) { l.push_back(c); } } setDeck({ D_ + 3 }, h, l); setDraw({ H_ + 5, C_ + 7 }); holdAim = true; });
			wait(5); once([=]() { castNowOf(SPELL_SHOWDOWN, WHERE[k]); });
			step([]() { return cast_animation[0].spellWaitingAttackInput() || elapsed() > 200; }); wait(12);
			once([=]() { const auto& cast = cast_animation[0]; const Entity* mark = players[0]->hud.magicRangefinder; const real_t away = hypot(cast.target_x - me()->x, cast.target_y - me()->y);
				check(cast_animation[0].spellWaitingAttackInput() && mark && !mark->flags[INVISIBLE] && away <= 65.5 && (k == 2 || fabs(away - WHERE[k]) < 9), f("le carre du jeu suit le regard (%.0f)", WHERE[k]).c_str(), f("a %.0f", away));
				check(zoneRings() == 1 && hpOf(preys[0]) == 9000 && *boonNow() == 0, "un anneau montre la zone, rien n'est parti", f("%d", zoneRings())); });
			shot(f("zone_visee%d", k));
			{ static int hp; once([]() { hp = st()->MP; holdAim = false; }); step([]() { return zoneRings() == 0 || elapsed() > 60; }); wait(4); shot(f("zone_vol%d", k)); }
			step([]() { return hpOf(preys[0]) < 9000 || hpOf(preys[1]) < 9000 || elapsed() > 120; });
			once([=]() { check(hpOf(preys[0]) < 9000 && hpOf(preys[1]) == 9000, "tout saute la ou il vise, pas sur le premier ennemi", f("%d et %d", 9000 - hpOf(preys[0]), 9000 - hpOf(preys[1]))); });
			wait(6); once([]() { check(zoneRings() == 0, "l'anneau de visee s'en va", f("%d", zoneRings())); });
			once([]() { me()->pitch = 0.3; }); wait(80); shot(f("zone_ouverte%d", k)); once([]() { me()->pitch = 0; });
		}
		removeAll();
		once([]() { ModClasses::testNoZone(); keepAlive(); preys[0] = dummy(7.0, false, 9000); setDraw({ H_ + 5, C_ + 7 }); CastSpellProps_t far_; far_.caster_x = me()->x; far_.caster_y = me()->y; far_.target_x = me()->x + 112 * wayX; far_.target_y = me()->y + 112 * wayY; ModClasses::castModSpell(me(), SPELL_SHOWDOWN, &far_); });
		wait(40); once([]() { check(hpOf(preys[0]) == 9000, "quatre cases, pas plus, meme si l'invite triche"); });
	}
	void checkEnchanted(bool there, const char* what) { once([=]() { const std::string shown = statusDesc("Card Enchantment"); bool icon = false; for ( auto& one : StatusEffectQueue[clientnum].effectQueue ) { auto found = StatusEffectQueue_t::StatusEffectDefinitions_t::allEffects.find(one.effect); icon = icon || (found != StatusEffectQueue_t::StatusEffectDefinitions_t::allEffects.end() && found->second.name == "Card Enchantment"); } check(ModClasses::testEnchanted(clientnum) == there && icon == there, what, f("icone %d, « %s »", (int)icon, shown.c_str())); }); }
	void scenarioZone11() // l'effet se montre a tous, meme vide, et se remplit quand on pose une main
	{
		once([]() { st()->MAXHP = 200; st()->MAXMP = 100; });
		showdown(0, 0, false); wait(10); checkEnchanted(false, "hors de la zone : aucun effet");
		showdown(0, 0); wait(10); checkEnchanted(true, "zone vide : l'effet est la");
		once([]() { check(boon("No buff in this zone"), "et l'effet dit qu'aucun buff n'est pose", boonNow()); });
		wait(20); once([]() { players[0]->openStatusScreen(GUI_MODE_INVENTORY, INVENTORY_MODE_ITEM); }); wait(30); hover(20, 612, "zone_effet_vide");
		once([]() { setDeck({ D_ + 3 }, { { SPELL_SHOWDOWN, allHands().at(10) } }); }); wait(6);
		once([]() { check(boon("Damage taken"), "une main posee remplit la zone ouverte", boonNow()); }); hover(20, 612, "zone_effet_plein");
		once([]() { players[0]->closeAllGUIs(CLOSEGUI_ENABLE_SHOOTMODE, CLOSEGUI_CLOSE_ALL); });
		step([]() { keepAlive(); return !ModClasses::testEnchanted(0) || elapsed() > 700; }); wait(6); checkEnchanted(false, "la zone fermee, l'effet s'en va");
		once([]() { setDeck({ D_ + 3 }); players[0]->openStatusScreen(GUI_MODE_INVENTORY, INVENTORY_MODE_SPELL); }); wait(40); hover(125, 262, "zone_info"); once([]() { players[0]->inventoryUI.itemTooltipDisplay.expanded = true; }); hover(125, 262, "zone_info_x"); once([]() { players[0]->inventoryUI.itemTooltipDisplay.expanded = false; });
	}
	void meteor(int hand, bool book = false) // une salve : la main posee, puis le lancer, vise sur la premiere cible
	{
		removeAll(); wait(3); setPreys();
		once([=]() { keepAlive(); if ( hand ) { setDeck({ D_ + 3 }, { { SPELL_METEOR_CARD, allHands().at(hand) } }); } else { setDeck({ D_ + 3 }); } });
		wait(2);
		once([=]() { shotOf = Cast(); shotOf.at = ticks; shotOf.first = 0; if ( book ) { aim(); throwAt = 48.0; throwing = 0; castSpellInit(me()->getUID(), getSpellFromID(SPELL_METEOR_CARD), true, false); } else { castNowOf(SPELL_METEOR_CARD); } });
		step([]() { shotOf.mana = std::max(shotOf.mana, st()->MAXMP - st()->MP); for ( int i = 0; i < 3; ++i ) { shotOf.fire[i] = shotOf.fire[i] || burning(i); } if ( !shotOf.first && lost(0) > 0 ) { shotOf.first = elapsed(); } return elapsed() > 330 || (shotOf.first && elapsed() > (Uint32)shotOf.first + 110); });
	}
	void scenarioMeteore() // le livre du Card Merchant et son sort
	{
		static Item* book; static int plain, sum[2]; static bool learned;
		const auto read = []() { Item* one = newItem(SPELLBOOK_9, EXCELLENT, 2, 1, ModClasses::testRelic(SPELLBOOK_9), true, &st()->inventory); item_Spellbook(one, 0); return [](){ for ( node_t* n = players[0]->magic.spellList.first; n; n = n->next ) { if ( ((spell_t*)n->element)->ID == SPELL_METEOR_CARD ) { return true; } } return false; }(); };
		once([=]() {
			st()->MAXHP = 200; st()->MAXMP = 200; keepAlive(); st()->INT = 40; st()->setProficiency(PRO_SORCERY, 95);
			check(!read(), "95 de Sorcery et 40 d'INT : il ne l'apprend pas", messages(2));
			castSpellInit(me()->getUID(), getSpellFromID(SPELL_METEOR_CARD), false, false);
			check(!cast_animation[0].active, "ni ne le lance", messages(1));
			st()->setProficiency(PRO_SORCERY, 100); st()->INT = 10;
			learned = read(); check(learned, "100 de Sorcery : il l'apprend", messages(2));
			book = newItem(SPELLBOOK_9, EXCELLENT, 2, 1, ModClasses::testRelic(SPELLBOOK_9), true, &st()->inventory);
			check(ModClasses::relicName(book) && ModClasses::relicIcon(book), "le livre a son nom et son image", ModClasses::relicName(book) ? ModClasses::relicName(book) : "");
		});
		once([]() { sum[0] = sum[1] = 0; });
		for ( int k = 0; k < 4; ++k ) // Gambler, puis un autre
		{
			once([=]() { client_classes[0] = k % 2 ? CLASS_WIZARD : CLASS_CARDSHARP; });
			meteor(0);
			once([=]() { client_classes[0] = CLASS_CARDSHARP; sum[k % 2] += lost(0); say("      %s : %d / %d / %d, %d PM, touche a %d ticks", k % 2 ? "Wizard" : "Gambler", lost(0), lost(1), lost(2), shotOf.mana, shotOf.first); if ( k == 0 ) { plain = lost(0); check(lost(0) > 0 && lost(1) > 0 && lost(2) > 0, "il touche toute la zone", f("%d %d %d", lost(0), lost(1), lost(2))); check(shotOf.mana >= 28 && shotOf.mana <= 31, "30 PM", f("%d", shotOf.mana)); } });
		}
		once([]() { const double by = sum[1] ? (double)sum[0] / sum[1] : 0; check(by > 0.8 && by < 0.95, "x1.25 pour un Gambler, reduit au debut", f("%d contre %d : x%.2f", sum[0], sum[1], by)); });
		once([]() { st()->shield = book; }); wait(6);
		meteor(0, true); once([]() { say("      livre en main : %d", lost(0)); check(lost(0) > plain, "du livre beni en main, plus fort", f("%d contre %d", lost(0), plain)); });
		once([]() { st()->setProficiency(PRO_SORCERY, 99); castSpellInit(me()->getUID(), getSpellFromID(SPELL_METEOR_CARD), true, false); check(!cast_animation[0].active, "a 99, meme le livre en main ne le lance pas"); st()->setProficiency(PRO_SORCERY, 100); });
		shot("meteore_livre_main");
		for ( int k = 1; k <= 17; ++k )
		{
			meteor(k);
			once([=]() { say("      %-16s : %d / %d / %d, %d PM, touche a %d ticks, en feu %d%d%d", handLabel(k), lost(0), lost(1), lost(2), shotOf.mana, shotOf.first, shotOf.fire[0], shotOf.fire[1], shotOf.fire[2]); check(lost(0) > plain * 0.8, f("%s : le meteore touche", handLabel(k)).c_str(), f("%d", lost(0))); if ( k == 2 || k == 15 || k == 17 ) { check(shotOf.fire[0], f("%s : brule", handLabel(k)).c_str()); } if ( k == 12 ) { check(lost(1) > plain * 1.2, "Round the Corner : un second meteore", f("%d", lost(1))); } if ( k == 9 || k == 14 || k == 17 ) { check(shotOf.first > 80 && shotOf.first < 100, f("%s : un peu plus vite", handLabel(k)).c_str(), f("%d", shotOf.first)); } });
		}
	}
	bool meteorSeen() { for ( node_t* n = map.entities->first; n; n = n->next ) { if ( ((Entity*)n->element)->sprite == ModClasses::testMeteor() ) { return true; } } return false; }
	void scenarioMeteore13() // les images
	{
		once([]() { st()->MAXHP = 200; st()->MAXMP = 200; keepAlive(); st()->setProficiency(PRO_SORCERY, 100); addSpell(SPELL_METEOR_CARD, 0, true); newItem(SPELLBOOK_9, EXCELLENT, 2, 1, ModClasses::testRelic(SPELLBOOK_9), true, &st()->inventory); });
		removeAll(); wait(3); setPreys();
		once([]() { setDeck({ D_ + 3 }); castNowOf(SPELL_METEOR_CARD, 56.0); });
		step([]() { return ModClasses::testDropped() > 0 || elapsed() > 260 || lost(0) > 0 || meteorSeen(); });
		for ( int k = 0; k < 6; ++k ) { once([=]() { pendingShot = f("test_meteore_chute_%d.png", k); }); wait(7); }
		wait(60);
		once([]() { players[0]->openStatusScreen(GUI_MODE_INVENTORY, INVENTORY_MODE_ITEM); }); wait(40);
		hoverBag(SPELLBOOK_9, "meteore_livre");
		once([]() { players[0]->inventoryUI.itemTooltipDisplay.expanded = true; }); hoverBag(SPELLBOOK_9, "meteore_livre_x");
		once([]() { players[0]->inventoryUI.itemTooltipDisplay.expanded = false; players[0]->closeAllGUIs(CLOSEGUI_ENABLE_SHOOTMODE, CLOSEGUI_CLOSE_ALL); });
		for ( int k = 0; k < 2; ++k )
		{
			once([=]() { if ( k ) { setDeck({ D_ + 3 }, { { SPELL_METEOR_CARD, allHands().at(13) } }); } players[0]->openStatusScreen(GUI_MODE_INVENTORY, INVENTORY_MODE_SPELL); }); wait(40);
			for ( int i = 0; i < 2; ++i ) { once([=]() { players[0]->inventoryUI.itemTooltipDisplay.expanded = i; }); hover(165, 300, f("meteore_sort_%d%d", k, i)); }
			once([]() { players[0]->inventoryUI.itemTooltipDisplay.expanded = false; players[0]->closeAllGUIs(CLOSEGUI_ENABLE_SHOOTMODE, CLOSEGUI_CLOSE_ALL); }); wait(6);
		}
		once([]() { for ( node_t* n = st()->inventory.first; n; n = n->next ) { Item* i = (Item*)n->element; if ( i->type == SPELLBOOK_9 ) { st()->shield = i; } } st()->weapon = nullptr; }); wait(30); shot("meteore_main");
	}
	void scenarioConfus() // Black Hand : le touche se retourne contre les siens ; sans elle, non
	{
		static int hurt[4], hurtMe[4]; static bool other[4]; static int last;
		for ( int k = 0; k < 4; ++k )
		{
			removeAll(); wait(4);
			once([=]() { st()->MAXHP = 2000; keepAlive(); hurt[k] = 0; other[k] = false; preys[0] = dummy(3.0, false, 9000, GOBLIN, false); preys[1] = dummy(3.0, false, 9000, GOBLIN, false, 1.0);
				for ( int i = 0; i < 2; ++i ) { if ( Entity* e = uidToEntity(preys[i]) ) { Stat* s = e->getStats(); s->cloak = s->shield = s->weapon = nullptr; } }
				if ( k % 2 ) { setDeck({ D_ + 3 }, { { SPELL_FORCEBOLT, allHands().at(4) } }); } else { setDeck({ D_ + 3 }); } });
			wait(2);
			once([]() { aim(); castNowOf(SPELL_FORCEBOLT); });
			wait(110);
			once([]() { last = hpOf(preys[1]); hp0s[0] = hpOf(preys[0]); });
			step([=]() { st()->HP = st()->MAXHP; Entity* e = uidToEntity(preys[0]); Entity* b = uidToEntity(preys[1]); static int was[2]; for ( int i = 0; i < 2; ++i ) { const int hp = hpOf(preys[i]); if ( elapsed() > 1 && hp < was[i] ) { Entity* q = uidToEntity(preys[i]); say("        cible %d : -%d au tic %d, vise %d (moi %d, l'autre %d), feu %d, projectiles %d, tueur %d", i, was[i] - hp, (int)elapsed(), q ? q->monsterTarget : -1, (int)me()->getUID(), (int)preys[1 - i], q ? (int)q->flags[BURNING] : -1, (int)flying(true).size(), q ? (int)q->getStats()->killer : -1); } was[i] = hp; } if ( e && b && (e->monsterTarget == (Sint32)preys[1] || b->monsterTarget == (Sint32)preys[0]) ) { other[k] = true; } if ( elapsed() == 60 && k == 1 ) { pendingShot = "test_confus.png"; } return elapsed() > 230; });
			once([=]() { hurt[k] = last - hpOf(preys[1]) + hp0s[0] - hpOf(preys[0]); Entity* e = uidToEntity(preys[0]); say("      %s : se visent %d, degats entre eux %d, encore confus %d", k % 2 ? "Black Hand" : "sans main", other[k], hurt[k], e ? (int)e->getStats()->getEffectActive(EFF_CONFUSED) : -1); });
		}
		once([]() { check(other[1] && other[3], "Black Hand : les ennemis se visent entre eux"); check(hurt[1] > 0 && hurt[3] > 0, "et se frappent", f("%d et %d degats", hurt[1], hurt[3])); check(!other[0] && !other[2], "sans elle, non", f("%d et %d", hurt[0], hurt[2])); });
	}
	void scenarioZone7() // la table a la souris, puis les images
	{
		removeAll(); wait(4);
		once([]() { setDeck({ S_ + 7, H_ + 7, S_ + 4, H_ + 5, C_ + 6, D_ + 7, D_ + 2 }); });
		openTheTable();
		once([]() { check(cardTable() != nullptr, "la table s'ouvre"); });
		{ static int at; static bool found; once([]() { found = false; at = 0; }); for ( int i = 0; i < 10; ++i ) { step([=]() { if ( !found && elapsed() < 7 ) { pointTable(44 + 44 * (i % 2), 68 + 44 * (i / 2)); return false; } if ( !found ) { found = tableWord("hint").find("Showdown") == 0; if ( found ) { at = i; } } return true; }); }
			once([]() { check(found, "Showdown est a la table", f("place %d", at)); }); step([]() { pointTable(44 + 44 * (at % 2), 68 + 44 * (at / 2)); return elapsed() > 6; }); once([]() { clicking = true; }); wait(3); once([]() { clicking = false; }); wait(4); once([]() { clicking = true; }); wait(3); once([]() { clicking = false; }); wait(4); }
		once([]() { check(tableWord("spell name") == "Showdown" && tableWord("part text 0") == "Buff" && tableWord("part text 1") == "Zone", "deux mains : Buff et Zone", tableWord("spell name")); });
		clickCard(S_ + 7); clickCard(H_ + 7);
		once([]() { check(handOn(SPELL_SHOWDOWN).size() == 2 && tableWord("hand how") == "+2 Dexterity", "la Pair donne sa Dexterite", tableWord("hand how")); });
		overTable(207, 200, "zone_table_buff");
		clickTable(363, 57);
		once([]() { check(tableWord("hand how") == "2 tiles, 8s", "la seconde main est vide", tableWord("hand how")); });
		for ( int c : { S_ + 4, H_ + 5, C_ + 6, D_ + 7 } ) { clickCard(c); }
		once([]() { check(handOn(AIM_).size() == 4 && handOn(SPELL_SHOWDOWN).size() == 2 && tableWord("hand how") == "Burns foes inside", "la Straight : les ennemis brulent", tableWord("hand how") + " " + deckNow()); });
		overTable(207, 200, "zone_table_zone"); overTable(536, 60, "zone_table_liste");
		clickCard(S_ + 4); clickCard(S_ + 7);
		once([]() { check(handOn(SPELL_SHOWDOWN).size() == 1, "une carte ne sert qu'a une main", deckNow()); });
		once([]() { Input::keys[SDLK_ESCAPE] = true; }); wait(4); once([]() { Input::keys[SDLK_ESCAPE] = false; }); wait(30);
		for ( int k : { 13, 17 } )
		{
			showdown(k, k == 13 ? 9 : 11, false); shot(f("zone_%d_pose", k)); wait(20); once([]() { me()->pitch = 0.35; }); wait(3); shot(f("zone_%d_sol", k));
			once([]() { me()->pitch = 0.3; }); wait(75); shot(f("zone_%d_calme", k));
		}
		once([]() { me()->pitch = 0; ModClasses::testNoZone(); });
		for ( int k = 0; k < 4; ++k )
		{
			static const int BUFF[4] = { 0, 15, 11, 14 }, AIMED[4] = { 0, 1, 14, 5 };
			once([=]() { Hands h; std::vector<int> l; if ( k ) { h[SPELL_SHOWDOWN] = allHands().at(BUFF[k]); h[AIM_] = allHands().at(AIMED[k]); } for ( const auto& one : h ) { for ( int c : one.second ) { l.push_back(c); } } setDeck({ D_ + 3 }, h, l); players[0]->openStatusScreen(GUI_MODE_INVENTORY, INVENTORY_MODE_SPELL); });
			wait(k ? 5 : 40);
			hover(125, 262, f("zone_infobulle_%d", k));
		}
		once([]() { players[0]->inventoryUI.itemTooltipDisplay.expanded = true; }); hover(125, 262, "zone_infobulle_x"); once([]() { players[0]->inventoryUI.itemTooltipDisplay.expanded = false; });
	}
	void scenarioHost10()
	{
		openHost(); chooseClass("sanctifier"); waitGame(); placeGuest("place"); wait(60);
		static Uint32 prey;
		once([]() { prey = guestDummy(3.0, false, 9000); if ( Entity* e = uidToEntity(prey) ) { me()->x = e->x - 14 * wayX; me()->y = e->y - 14 * wayY; }
			const std::string deck = deckAs({ D_ + 3 }, { { SPELL_SHOWDOWN, { S_ + 7, H_ + 7, C_ + 7 } }, { AIM_, { S_ + 2, H_ + 2 } } }); stats[1]->attributes["mod_cards"] = deck; stats[1]->MP = stats[1]->MAXMP = 60; setDrawOf(1, { H_ + 9, C_ + 10 }); });
		wait(20); tell("lance");
		step([]() { return ModClasses::castTicks(0, 100) == 68 || elapsed() > 400; });
		once([]() { check(ModClasses::castTicks(0, 100) == 68, "l'hote profite de la zone de l'invite", ModClasses::testBoons(0)); check(ModClasses::testEnchanted(0), "l'hote est marque"); check(hpOf(prey) < 9000, "l'explosion blesse", f("%d", 9000 - hpOf(prey))); });
		wait(20); shot("duo_zone_hote");
		await("entre"); wait(30);
		once([]() { check(ModClasses::castTicks(1, 100) == 68, "l'invite aussi, une fois dedans", f("%.0f ; %s", hypot(guest()->x - uidToEntity(prey)->x, guest()->y - uidToEntity(prey)->y), ModClasses::testBoons(1).c_str())); }); tell("dedans");
		await("vu");
		// Card Throw de l'invite, qui tourne et recule : chez l'hote, chaque carte part de la ou il est et vise ou il regarde
		static std::map<Uint32, real_t> born; static real_t worst, off, spread;
		once([]() { removeAll(); setDrawOf(1, {}); stats[1]->MP = stats[1]->MAXMP; born.clear(); worst = off = spread = 0.0; guest()->teleport((int)(me()->x / 16), (int)(me()->y / 16)); });
		wait(20); tell("tourne");
		step([]() {
			for ( Entity* e : flying(false) )
			{
				if ( born.count(e->getUID()) ) { continue; }
				worst = std::max(worst, (real_t)fabs(remainder(e->yaw - guest()->yaw, 2 * PI))); off = std::max(off, (real_t)hypot(e->x - guest()->x, e->y - guest()->y));
				for ( const auto& one : born ) { spread = std::max(spread, (real_t)fabs(remainder(e->yaw - one.second, 2 * PI))); }
				born[e->getUID()] = e->yaw;
			}
			return elapsed() > 200;
		});
		once([]() { check(born.size() == 4 && worst < 0.15 && off < 16 && spread > 0.3, "Card Throw d'un invite qui tourne : chaque carte le suit", f("%d cartes, ecart %.3f, a %.1f, eventail %.2f", (int)born.size(), worst, off, spread)); });
		tell("fini"); wait(60);
	}
	void scenarioClient10()
	{
		joinHost(); chooseClass("cardsharp"); waitGame(); takePlace("place"); await("lance");
		once([]() { st()->attributes["mod_cards"] = deckAs({ D_ + 3 }, { { SPELL_SHOWDOWN, { S_ + 7, H_ + 7, C_ + 7 } }, { AIM_, { S_ + 2, H_ + 2 } } }); setDrawOf(1, { H_ + 9, C_ + 10 }); });
		wait(5); once([]() { castNowOf(SPELL_SHOWDOWN); });
		wait(110); shot("duo_zone_invite");
		once([]() { int ring = 0, pips = 0; for ( node_t* n = map.entities->first; n; n = n->next ) { Entity* e = (Entity*)n->element; if ( e->flags[NOUPDATE] && !e->flags[INVISIBLE] ) { ring += e->scalex > 1.95 && e->scalex < 2.05 && e->z > 6.9 && e->z < 7.1; pips += fabs(e->scalex - 0.9) < 0.02 && fabs(e->z - 4.0) < 0.6; } } check(ring >= 1 && pips >= 4, "l'invite voit l'anneau et ses quatre couleurs", f("%d %d", ring, pips));
			check(ModClasses::castTicks(0, 100) == 68, "l'invite sait que l'hote est dans la zone", ModClasses::testBoons(0)); });
		once([]() { for ( node_t* n = map.entities->first; n; n = n->next ) { Entity* e = (Entity*)n->element; if ( e->flags[NOUPDATE] && e->scalex > 1.95 && e->scalex < 2.05 && e->z > 6.9 && e->z < 7.1 ) { me()->x = e->x - 22 * wayX; me()->y = e->y - 22 * wayY; } } }); // il marche dans l'anneau : chez lui, comme un vrai joueur
		wait(20); tell("entre"); await("dedans");
		once([]() { check(ModClasses::castTicks(1, 100) == 68, "son incantation raccourcit chez lui", ModClasses::testBoons(1)); });
		checkEnchanted(true, "l'invite voit Card Enchantment en bas a gauche");
		tell("vu"); await("tourne");
		once([]() { st()->MP = st()->MAXMP; castNowOf(SPELL_CARD_THROW); });
		step([]() { me()->yaw += 0.02; return elapsed() > 150; });
		await("fini"); wait(20);
	}
