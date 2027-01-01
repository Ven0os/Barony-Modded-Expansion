	// Scenarios du Colosse. Inclus par mod_tests.cpp, dans son espace de noms anonyme.
	int monumentOf(int player) { return bits(player, CURSE_FLAG, 16, 16); }
	int monumentPart(int player) { return bits(player, CURSE_FLAG, 0, 16); }
	void stoneCast() { once([]() { st()->MP = st()->MAXMP; castSpellInit(me()->getUID(), getSpellFromID(SPELL_STONE_FORM), false, false); }); step([]() { return st()->getEffectActive(EFF_STONE_FORM) || elapsed() > 200; }); }
	void restStone() // la vraie recharge, le temps en accelere
	{
		once([]() { if ( st()->weapon ) { st()->weapon->status = EXCELLENT; } });
		once([]() { turbo = 7; });
		step([]() { return !ModClasses::stoneForm(st()) && wordOf("mod stone gauge", "stone text") == "Ready" || elapsed() > 900; });
		once([]() { turbo = 0; check(wordOf("mod stone gauge", "stone text") == "Ready", "Forme de pierre a nouveau prete", wordOf("mod stone gauge", "stone text")); keepAlive(); });
	}
	void hoverSlot(Player::PaperDoll_t::PaperDollSlotType part, const std::string& picture)
	{
		auto point = [=]() { const SDL_Rect at = weaponSlot(part); mousex = omousex = at.x; mousey = omousey = at.y; mousexrel = 1; inputs.getVirtualMouse(0)->draw_cursor = true; inputs.getVirtualMouse(0)->lastMovementFromController = false; };
		step([=]() { point(); return elapsed() > 60; });
		once([=]() { pendingShot = "test_" + picture + ".png"; });
		step([=]() { point(); return pendingShot.empty() || elapsed() > 100; });
	}

	void scenarioColosse()
	{
		static Uint32 prey, other, bot; static int hp0, dealt; static real_t x0, y0, far0; static struct { ItemType type; Uint32 appearance; } keystone0;
		once([]() {
			if ( st()->weapon ) { keystone0 = { st()->weapon->type, st()->weapon->appearance }; }
			check(client_classes[0] == CLASS_COLOSSUS, "classe choisie", playerClassLangEntry(client_classes[0], 0));
			check(st()->MAXHP == 55 && st()->MAXMP == 20 && st()->CON >= 4, "55 PV, 20 PM", f("FOR %d DEX %d CON %d INT %d PER %d CHR %d, PV %d PM %d", st()->STR, st()->DEX, st()->CON, st()->INT, st()->PER, st()->CHR, st()->MAXHP, st()->MAXMP));
			check(ModClasses::relicName(st()->weapon) && ModClasses::relicName(st()->shield) && ModClasses::relicName(st()->helmet) && ModClasses::relicName(st()->breastplate), "quatre reliques portees",
				f("%s, %s, %s, %s", st()->weapon ? st()->weapon->getName() : "-", st()->shield ? st()->shield->getName() : "-", st()->helmet ? st()->helmet->getName() : "-", st()->breastplate ? st()->breastplate->getName() : "-"));
			{ // les jambieres ne sont que pour l'allure
				Item* const legs = st()->shoes; const int own = AC(st()); st()->shoes = nullptr; const int bare = AC(st()); st()->shoes = legs;
				check(legs && ModClasses::relicName(legs) && legs->armorGetAC(st()) == 0 && own == bare, "jambieres de basalte portees, sans armure", f("%s, %d, CA %d avec, %d sans", legs ? legs->getName() : "-", legs ? legs->armorGetAC(st()) : -1, own, bare));
				say("      jambes : %d %d", limb(me(), 2) ? limb(me(), 2)->sprite : 0, limb(me(), 3) ? limb(me(), 3)->sprite : 0);
			}
			check(knows(SPELL_STONE_FORM) && getCostOfSpell(getSpellFromID(SPELL_STONE_FORM), me()) == 5, "sort Forme de pierre, 5 PM", f("%d PM", getCostOfSpell(getSpellFromID(SPELL_STONE_FORM), me())));
			std::string bar; for ( int i = 0; i < NUM_HOTBAR_SLOTS; ++i ) { Item* it = uidToItem(players[0]->hotbar.slots()[i].item); bar += f("[%s] ", it ? it->getName() : "-"); }
			say("      barre : %s ; attaque %d, armure %d", bar.c_str(), Entity::getAttack(me(), st(), true), AC(st()));
			const int worn = ModClasses::wornWeight(0), all = players[0]->movement.getCharacterWeight();
			client_classes[0] = CLASS_WARRIOR; const int heavy = players[0]->movement.getCharacterWeight(); client_classes[0] = CLASS_COLOSSUS;
			check(worn > 60 && heavy - all == worn, "l'armure portee ne pese rien", f("%d au lieu de %d", all, heavy));
		});
		clearFloor();
		once([]() { corridor(6); keepAlive(); });
		wait(20);
		once([]() { check(wordOf("mod stone gauge", "stone text") == "Ready" && wordOf("mod stone gauge", "monument text") == "+0 HP", "jauge", wordOf("mod stone gauge", "stone text") + " | " + wordOf("mod stone gauge", "monument text")); });
		shot("colosse_yeux");
		// sans la pierre : un coup compte pour le Monument, un poison non
		once([]() {
			me()->modHP(-10); check(st()->HP == 45 && monumentPart(0) == 10, "un coup de 10 : 10 PV perdus, 10 au Monument", f("%d PV, %d", st()->HP, monumentPart(0)));
			check(!me()->setEffect(EFF_KNOCKBACK, true, 30, false) && !st()->getEffectActive(EFF_KNOCKBACK), "rien ne le repousse");
			check(me()->setEffect(EFF_POISONED, true, 200, true) && st()->getEffectActive(EFF_POISONED), "debout, le poison le touche");
			keepAlive();
		});
		// Forme de pierre
		once([]() { prey = dummy(2.0, false, 300, GOBLIN, false, 0.4); other = dummy(3.5, false, 300, GOBLIN, false, -0.8); });
		wait(3);
		once([]() { for ( Uint32 id : { prey, other } ) { if ( Entity* e = uidToEntity(id) ) { e->monsterReleaseAttackTarget(true); } } });
		stoneCast();
		once([]() {
			check(ModClasses::stoneForm(st()) && !st()->getEffectActive(EFF_POISONED), "statue, et le poison s'en va");
			Entity* a = uidToEntity(prey), *b = uidToEntity(other);
			check(a && b && a->monsterTarget == me()->getUID() && b->monsterTarget == me()->getUID(), "les ennemis proches se tournent vers lui");
			for ( Uint32 id : { prey, other } ) { if ( Entity* e = uidToEntity(id) ) { e->setEffect(EFF_PARALYZED, true, 5000, false); e->setEffect(EFF_STUNNED, true, 5000, false); } }
			check(!me()->setEffect(EFF_POISONED, true, 200, true) && !me()->setEffect(EFF_BLEEDING, true, 200, true) && !me()->setEffect(EFF_WEBBED, true, 200, true) && !me()->SetEntityOnFire(nullptr) && !me()->flags[BURNING], "ni poison, ni saignement, ni toile, ni feu");
			keepAlive(); st()->MAXHP = 55; hp0 = st()->HP; me()->modHP(-50);
			check(hp0 - st()->HP == 10, "80 % du coup absorbe", f("50 recus, %d perdus", hp0 - st()->HP));
			check(monumentPart(0) == 60, "le Monument compte le coup entier", f("%d", monumentPart(0)));
			x0 = me()->x; y0 = me()->y; walking = true;
		});
		wait(22);
		shot("colosse_pierre_yeux");
		once([]() {
			walking = false;
			check(hypot(me()->x - x0, me()->y - y0) < 0.5, "une statue ne marche pas", f("%.2f unite", hypot(me()->x - x0, me()->y - y0)));
			check(wordOf("mod stone gauge", "stone text") == std::to_string((int)std::lround((8 + 2 * st()->CON) * 0.7) + 20), "jauge : degats de l'eclatement", wordOf("mod stone gauge", "stone text"));
			check(ModClasses::refusesCast(0, SPELL_FORCEBOLT), "la pierre ne lance pas de sorts");
			hp0 = st()->HP; far0 = uidToEntity(prey) ? entityDist(uidToEntity(prey), me()) : 0;
			clicking = true;
		});
		wait(4);
		once([]() { clicking = false; });
		wait(3);
		shot("colosse_eclat_yeux");
		once([]() {
			check(!ModClasses::stoneForm(st()) && st()->HP - hp0 == 8, "attaquer fait eclater la pierre et rend 15 % des degats subis", f("%d PV rendus, annonce : %s", st()->HP - hp0, popup("Stone Form").c_str()));
			dealt = 300 - hpOf(prey); check(dealt > 15 && hpOf(other) == 300, "l'eclat touche a 2 cases, pas a 3,5", f("%d degats de pres, %d de loin", dealt, 300 - hpOf(other)));
			check(ModClasses::refusesCast(0, SPELL_STONE_FORM) && wordOf("mod stone gauge", "stone text") == "12 s", "12 s de recharge avec le Menhir", wordOf("mod stone gauge", "stone text"));
		});
		once([]() { check(st()->getEffectActive(EFF_AFTERSHOCK) == 8 && abs(st()->EFFECTS_TIMERS[EFF_AFTERSHOCK] - 1500) < 30, "Replique prete : 15 % des 50 subis", f("+%d, %d ticks", st()->getEffectActive(EFF_AFTERSHOCK), st()->EFFECTS_TIMERS[EFF_AFTERSHOCK])); });
		wait(25);
		once([]() { Entity* e = uidToEntity(prey); check(e && entityDist(e, me()) > far0 + 6, "l'eclat repousse", f("de %.0f a %.0f unites", far0, e ? entityDist(e, me()) : 0)); });
		removeAll();
		// Replique : le prochain coup qui porte ajoute 8, un seul
		wait(30);
		shot("colosse_replique_yeux");
		once([]() { players[0]->openStatusScreen(GUI_MODE_INVENTORY, INVENTORY_MODE_ITEM); });
		wait(40);
		hoverStatus("Aftershock", "colosse_replique_effet");
		once([]() {
			Frame* tip = StatusEffectQueue[0].statusEffectTooltipFrame; std::string all;
			if ( tip && !tip->isDisabled() ) { for ( Field* x : tip->getFields() ) { if ( !x->isDisabled() ) { all += std::string(x->getText()) + " / "; } } }
			std::replace(all.begin(), all.end(), '\n', ' ');
			check(all.find("AFTERSHOCK") != std::string::npos && all.find("+8 Damage") != std::string::npos, "la case en bas a gauche explique la Replique", all);
		});
		once([]() { players[0]->closeAllGUIs(CLOSEGUI_ENABLE_SHOOTMODE, CLOSEGUI_CLOSE_ALL); prey = dummy(1.1, false, 3000); });
		wait(3);
		once([]() {
			Entity* e = uidToEntity(prey);
			if ( !e ) { check(false, "cible"); return; }
			const int left = st()->getEffectActive(EFF_AFTERSHOCK);
			int first = 0, plain = 0;
			for ( int i = 0; i < 40; ++i ) { e->getStats()->HP = 3000; me()->attack(1, Stat::getMaxAttackCharge(st()), e); plain += 3000 - hpOf(prey); if ( !i ) { check(!st()->getEffectActive(EFF_AFTERSHOCK), "un seul coup la depense"); } }
			plain = 0; for ( int i = 0; i < 40; ++i ) { e->getStats()->HP = 3000; me()->attack(1, Stat::getMaxAttackCharge(st()), e); plain += 3000 - hpOf(prey); }
			for ( int i = 0; i < 40; ++i ) { me()->setEffect(EFF_AFTERSHOCK, (Uint8)30, 1500, true, true, true, true); e->getStats()->HP = 3000; me()->attack(1, Stat::getMaxAttackCharge(st()), e); first += 3000 - hpOf(prey); }
			check(left == 8 && abs((first - plain) / 40.0 - 30) < 4, "Replique : ses degats s'ajoutent en entier au coup", f("%.1f sans, %.1f avec 30", plain / 40.0, first / 40.0));
			me()->setEffect(EFF_AFTERSHOCK, (Uint8)30, 1500, true, true, true, true);
		});
		wait(10);
		once([]() { if ( Entity* e = uidToEntity(prey) ) { e->getStats()->HP = 3000; me()->attack(1, Stat::getMaxAttackCharge(st()), e); } });
		wait(3);
		shot("colosse_replique_coup");
		once([]() { check(popup("Aftershock") == "Aftershock +30 Damage", "annonce de la Replique", popup("Aftershock")); me()->setEffect(EFF_AFTERSHOCK, (Uint8)30, 5, true, true, true, true); });
		wait(15);
		once([]() { check(!st()->getEffectActive(EFF_AFTERSHOCK), "sans coup, elle s'eteint seule"); });
		removeAll();
		restStone();
		// jusqu'au bout des 4 secondes, avec 10 de CON : etourdit
		once([]() { st()->CON = 10; prey = dummy(1.6, false, 400, GOBLIN, false); });
		wait(3);
		stoneCast();
		once([]() { if ( Entity* e = uidToEntity(prey) ) { e->setEffect(EFF_PARALYZED, true, 190, false); } dealt = ticks; });
		step([]() { return !ModClasses::stoneForm(st()) || elapsed() > 300; });
		wait(3);
		once([]() { Entity* e = uidToEntity(prey); check(abs((int)(ticks - dealt) - 200) < 14 && e && hpOf(prey) < 400 && e->getStats()->getEffectActive(EFF_STUNNED), "apres 4 s, elle eclate seule ; 10 CON : etourdit", f("%d ticks, %d degats", (int)(ticks - dealt), 400 - hpOf(prey))); });
		removeAll();
		// Monument
		once([]() { keepAlive(); st()->MISC_FLAGS[CURSE_FLAG] = (4 << 16) | 95; st()->MAXHP = 60; st()->HP = 60; me()->modHP(-10); check(st()->MAXHP == 61 && monumentOf(0) == 5 && monumentPart(0) == 5 && st()->HP == 51, "Monument : +1 PV max tous les 100 degats", f("%d/%d PV, %d points, reste %d", st()->HP, st()->MAXHP, monumentOf(0), monumentPart(0))); });
		wait(15);
		once([]() { check(popup("Monument") == "Monument +1 Max HP" && wordOf("mod stone gauge", "monument text") == "+5 HP", "annonce et jauge du Monument", popup("Monument") + " | " + wordOf("mod stone gauge", "monument text")); });
		shot("colosse_monument");
		once([]() { // plus profond, plus de PV : 1 jusqu'a l'etage 10, 2 jusqu'au 20, puis 3
			const int here = currentlevel; std::string won;
			for ( int floor : { 10, 11, 20, 21 } ) { currentlevel = floor; st()->MISC_FLAGS[CURSE_FLAG] = 95; st()->MAXHP = st()->HP = 60; me()->modHP(-10); won += f("%d ", st()->MAXHP - 60); }
			currentlevel = here; check(won == "1 2 2 3 ", "Monument : 1, 2 puis 3 PV selon l'etage", won); st()->MISC_FLAGS[CURSE_FLAG] = (5 << 16) | 5; st()->MAXHP = 61; keepAlive();
		});
		// le poids du Colosse : 5 % de ses PV max en degats avec toute arme de melee, plus propre a la Clef de voute
		once([]() { prey = dummy(1.1, false, 3000); });
		wait(3);
		once([]() {
			if ( !st()->weapon ) { say("      la Clef de voute s'est cassee avant la mesure : une neuve"); st()->weapon = newItem(keystone0.type, EXCELLENT, 0, 1, keystone0.appearance, true, nullptr); }
			Item* const arm = st()->weapon; Item* axe = newItem(IRON_AXE, EXCELLENT, 0, 1, 0, true, nullptr);
			// degats gagnes par coup entre 60 et 460 PV max ; l'arme est remise a neuf avant chaque coup, l'usure du jeu peut la casser
			auto gain = [](Item* held) { int total[2] = { 0, 0 }; st()->weapon = held; for ( int k = 0; k < 2; ++k ) { st()->MAXHP = st()->HP = k ? 460 : 60; for ( int i = 0; i < 40; ++i ) { Entity* e = uidToEntity(prey); if ( !e ) { break; } if ( held ) { held->status = EXCELLENT; } e->getStats()->HP = 3000; me()->attack(1, Stat::getMaxAttackCharge(st()), e); total[k] += 3000 - hpOf(prey); } } return (total[1] - total[0]) / 40.0; };
			const double keystone = gain(arm), picked = gain(axe), fists = gain(nullptr);
			client_classes[0] = CLASS_SANCTIFIER; const double other_ = gain(arm); client_classes[0] = CLASS_COLOSSUS;
			st()->weapon = arm; free(axe); st()->MAXHP = st()->HP = 60;
			check(abs(keystone - 20) < 4 && abs(picked - 20) < 4, "Colosse : 5 % des PV max en degats, avec la Clef de voute comme avec une hache ramassee", f("+%.1f a la masse, +%.1f a la hache", keystone, picked));
			check(abs(fists) < 4 && abs(other_) < 4, "rien a mains nues, ni pour une autre classe qui tient la Clef de voute", f("+%.1f aux poings, +%.1f a une autre classe", fists, other_));
			check(ModClasses::itemRows(arm).find("Max HP") == std::string::npos, "l'infobulle de la Clef de voute n'annonce plus de passif", ModClasses::itemRows(arm));
		});
		removeAll();
		// Gardien : son suiveur souffre 20 % de moins de pres, pas de loin
		once([]() { bot = dummy(1.5, false, 2000, HUMAN, true); });
		wait(3);
		once([]() {
			Entity* e = uidToEntity(bot);
			check(e && forceFollower(*me(), *e), "un allie le suit");
			if ( !e ) { return; }
			e->monsterAllyIndex = 0;
			st()->MISC_FLAGS[CURSE_FLAG] = 0; e->getStats()->HP = 2000; e->modHP(-100);
			const int near_ = 2000 - e->getStats()->HP, part = monumentPart(0);
			const real_t x = e->x; e->x = me()->x + 16 * 6; e->getStats()->HP = 2000; e->modHP(-100); const int away = 2000 - e->getStats()->HP; e->x = x;
			check(near_ == 80 && away == 100 && part == 0, "Gardien : -20 % a 4 cases, la jauge ne monte pas pour un allie", f("%d de pres, %d de loin, Monument %d", near_, away, part));
			// coups recus : un allie ne compte pas, le Minotaure compte pour un quart
			st()->MISC_FLAGS[CURSE_FLAG] = 0; st()->HP = st()->MAXHP = 500;
			ModClasses::deepForce(me(), e); me()->modHP(-40); const int friendly = monumentPart(0);
			const Monster kind = e->getStats()->type; const int owner = e->monsterAllyIndex; e->monsterAllyIndex = -1; e->getStats()->type = MINOTAUR;
			ModClasses::deepForce(me(), e); me()->modHP(-40); const int beast = monumentPart(0);
			e->getStats()->type = kind; e->monsterAllyIndex = owner;
			check(friendly == 0 && beast == 10, "allie : rien ; Minotaure : 75 % de moins", f("allie %d, Minotaure %d", friendly, beast));
			int sum = 0; e->getStats()->HP = 2000; for ( int i = 0; i < 300; ++i ) { e->modHP(-3); } sum = 2000 - e->getStats()->HP; check(abs(sum - 720) < 60, "juste en moyenne sur de petits coups", f("%d pour 900", sum));
		});
		removeAll();
		once([]() { keepAlive(); players[0]->openStatusScreen(GUI_MODE_INVENTORY, INVENTORY_MODE_ITEM); });
		wait(40);
		hoverSlot(Player::PaperDoll_t::SLOT_WEAPON, "colosse_infobulle_masse");
		hoverSlot(Player::PaperDoll_t::SLOT_OFFHAND, "colosse_infobulle_bouclier");
		hoverSlot(Player::PaperDoll_t::SLOT_BOOTS, "colosse_infobulle_jambieres");
		once([]() { players[0]->inventory_mode = INVENTORY_MODE_SPELL; });
		wait(30);
		hover(45, 262, "colosse_infobulle_sort");
		once([]() { players[0]->inventoryUI.itemTooltipDisplay.expanded = true; }); hover(45, 262, "colosse_details_sort"); once([]() { players[0]->inventoryUI.itemTooltipDisplay.expanded = false; });
		once([]() { players[0]->inventory_mode = INVENTORY_MODE_ITEM; players[0]->closeAllGUIs(CLOSEGUI_ENABLE_SHOOTMODE, CLOSEGUI_CLOSE_ALL); });
		once([]() {
			savegameCurrentFileIndex = 9; st()->MISC_FLAGS[CURSE_FLAG] = (12 << 16) | 34;
			const int res = saveGame(9);
			SaveGameInfo info = getSaveGameInfo(true, 9);
			check(res == 0 && !info.players.empty() && info.players[0].char_class == CLASS_COLOSSUS && info.players[0].stats.MISC_FLAGS.size() > CURSE_FLAG && info.players[0].stats.MISC_FLAGS[CURSE_FLAG] == ((12 << 16) | 34), "sauvegarde relue : classe et Monument");
			deleteSaveGame(SINGLE, 9);
			for ( int i = 0; i < 12; ++i ) { st()->EXP = 100; me()->handleEffects(st()); }
			check(st()->LVL > 5, "montee de niveau", f("niveau %d, FOR %d DEX %d CON %d INT %d PER %d CHR %d, PV %d PM %d", st()->LVL, st()->STR, st()->DEX, st()->CON, st()->INT, st()->PER, st()->CHR, st()->MAXHP, st()->MAXMP));
		});
	}

	void scenarioColosseVue() // images : de l'exterieur, a chaque instant de la Forme de pierre
	{
		clearFloor();
		once([]() { corridor(6); keepAlive(); });
		wait(10);
		once([]() { players[0]->hud.hudFrame->setDisabled(false); });
		outside(true, 0.85);
		once([]() { players[0]->camera().z = 0.5; players[0]->camera().vang = 0.0; });
		wait(5);
		shot("colosse_dehors");
		stoneCast();
		for ( int i = 1; i <= 3; ++i ) { wait(2); shot(f("colosse_prise_%d", i)); }
		wait(20);
		shot("colosse_statue");
		once([]() { me()->yaw += 1.2; me()->modHP(-20); });
		wait(4);
		shot("colosse_coup");
		once([]() { me()->modHP(-90); });
		wait(24);
		shot("colosse_chaude");
		once([]() { me()->yaw -= 1.2; me()->setEffect(EFF_STONE_FORM, false, 0, true); });
		for ( int i = 1; i <= 5; ++i ) { wait(i < 3 ? 2 : 6); shot(f("colosse_eclat_%d", i)); }
		wait(40);
		shot("colosse_sol");
		once([]() { say("      Replique : +%d", st()->getEffectActive(EFF_AFTERSHOCK)); });
		once([]() { st()->MISC_FLAGS[CURSE_FLAG] = 60 << 16; });
		wait(10);
		shot("colosse_grand");
		once([]() { for ( Item** slot : { &st()->weapon, &st()->shield, &st()->helmet, &st()->breastplate } ) { *slot = nullptr; } });
		wait(20);
		shot("colosse_nu");
		outside(false);
		shot("colosse_mains_nues");
	}

	// ----- hote5 : Sanctificateur ; client5 : Colosse. Un objet Giga pose au sol, puis la Forme de pierre vue des deux cotes
	void scenarioHost5()
	{
		static int hp0, max0; static Uint32 lying;
		openHost();
		chooseClass("sanctifier");
		waitGame();
		placeGuest("place");
		once([]() {
			check(client_classes[1] == CLASS_COLOSSUS && stats[1]->weapon && ModClasses::relicName(stats[1]->weapon), "l'invite est Colosse, ses reliques en main");
			lying = 0;
			Item* giga = newItem(CRYSTAL_SWORD, DECREPIT, 4, 1, mark(1) | (1u << 14), true, nullptr);
			Entity* e = newEntity(-1, 1, map.entities, nullptr);
			e->flags[INVISIBLE] = false; e->flags[UPDATENEEDED] = true; e->x = guest()->x + 14 * wayX; e->y = guest()->y + 14 * wayY; e->z = 6; e->sizex = 4; e->sizey = 4; e->flags[PASSABLE] = true; e->behavior = &actItem;
			e->skill[10] = giga->type; e->skill[11] = giga->status; e->skill[12] = giga->beatitude; e->skill[13] = giga->count; e->skill[14] = giga->appearance; e->skill[15] = giga->identified;
			lying = e->getUID();
			check(ModClasses::isGiga(giga), "l'objet pose est bien Giga", f("%s, apparence %08X", giga->getName(), giga->appearance));
			free(giga);
		});
		tell("objet", []() { return std::vector<int>{ (int)lying, uidToEntity(lying) ? (int)uidToEntity(lying)->skill[14] : 0 }; });
		await("objet_vu");
		once([]() { if ( Entity* e = uidToEntity(lying) ) { list_RemoveNode(e->mynode); } stats[1]->MP = stats[1]->MAXMP; stats[1]->HP = stats[1]->MAXHP; });
		// Gardien : l'hote pres de l'invite souffre moins
		once([]() { st()->breastplate = nullptr; st()->HP = st()->MAXHP = 100; stats[1]->MISC_FLAGS[CURSE_FLAG] = 0; me()->modHP(-20); check(st()->HP == 84 && monumentPart(1) == 0, "Gardien : l'hote pres du Colosse souffre 20 % de moins", f("%d PV, Monument %d", st()->HP, monumentPart(1))); });
		tell("sort");
		step([]() { return ModClasses::stoneForm(stats[1]) || elapsed() > 600; });
		wait(20);
		once([]() { check(ModClasses::stoneForm(stats[1]), "l'invite est de pierre chez l'hote"); hp0 = stats[1]->HP; max0 = stats[1]->MAXHP; guest()->modHP(-40); check(hp0 - stats[1]->HP == 8, "80 % absorbes", f("%d perdus", hp0 - stats[1]->HP)); me()->yaw = atan2(guest()->y - me()->y, guest()->x - me()->x); });
		wait(10);
		shot("duo_statue");
		tell("coup");
		await("brise");
		once([]() { check(!ModClasses::stoneForm(stats[1]) && stats[1]->HP == hp0 - 2 && stats[1]->getEffectActive(EFF_AFTERSHOCK) == 6, "l'invite brise sa pierre : 15 % rendus, Replique prete", f("%d puis %d PV", hp0, stats[1]->HP)); guest()->modHP(-30); stats[1]->HP = stats[1]->MAXHP; guest()->modHP(-30); check(stats[1]->HP > 0 && stats[1]->MAXHP == max0 + 1, "Monument de l'invite : +1 PV max", f("%d puis %d, reste %d", max0, stats[1]->MAXHP, monumentPart(1))); });
		wait(40);
		tell("monument", []() { return std::vector<int>{ stats[1]->MAXHP, stats[1]->MISC_FLAGS[CURSE_FLAG] }; });
		await("monument_vu");
		tell("etage");
		changeFloor(-1);
		tell("fin");
		wait(200);
	}
	void scenarioClient5()
	{
		static Uint32 lying; static int looks; static real_t yaw0;
		joinHost();
		chooseClass("colossus");
		waitGame();
		takePlace("place");
		await("objet");
		once([]() { lying = heard.size() > 1 ? (Uint32)heard[0] : 0; looks = heard.size() > 1 ? heard[1] : 0; me()->pitch = 0.6; });
		step([]() { Entity* e = uidToEntity(lying); return (e && e->itemReceivedDetailsFromServer) || elapsed() > 400; });
		wait(40);
		once([]() {
			Entity* e = uidToEntity(lying); Item* item = e ? newItemFromEntity(e, true) : nullptr;
			check(item && ModClasses::isGiga(item) && ModClasses::isSanctified(item) && (int)item->appearance == looks, "au sol, l'invite voit l'objet Giga sanctifie comme l'hote", item ? f("apparence %08X, attendue %08X", item->appearance, looks) : "objet absent");
			if ( item ) { free(item); }
		});
		shot("duo_giga_sol");
		once([]() { me()->pitch = 0; });
		tell("objet_vu");
		await("sort");
		once([]() { castSpellInit(me()->getUID(), getSpellFromID(SPELL_STONE_FORM), false, false); });
		step([]() { return ModClasses::stoneForm(st()) || elapsed() > 600; });
		await("coup");
		once([]() { check(ModClasses::stoneForm(st()) && atoi(wordOf("mod stone gauge", "stone text").c_str()) >= 8 + 2 * st()->CON + 16, "l'invite voit les degats qu'il rendra", wordOf("mod stone gauge", "stone text")); });
		shot("duo_pierre_yeux");
		once([]() { clicking = true; });
		wait(5);
		once([]() { clicking = false; });
		step([]() { return !ModClasses::stoneForm(st()) || elapsed() > 300; });
		wait(15);
		once([]() { check(!ModClasses::stoneForm(st()) && wordOf("mod stone gauge", "stone text") == "12 s", "attaquer brise la pierre chez l'invite aussi", wordOf("mod stone gauge", "stone text")); check(st()->getEffectActive(EFF_AFTERSHOCK) == 6, "l'invite connait la force de sa Replique", f("+%d", st()->getEffectActive(EFF_AFTERSHOCK))); });
		shot("duo_replique_yeux");
		tell("brise");
		await("monument");
		static int late; once([]() { late = 0; say("      a l'arrivee : %08X, Monument de l'hote %08X", st()->MISC_FLAGS[CURSE_FLAG], heard.size() > 1 ? heard[1] : 0); });
		step([]() { late = elapsed(); return (heard.size() > 1 && st()->MISC_FLAGS[CURSE_FLAG] == heard[1]) || elapsed() > 150; });
		once([]() { check(heard.size() > 1 && st()->MAXHP == heard[0] && st()->MISC_FLAGS[CURSE_FLAG] == heard[1], "l'invite a le meme Monument que l'hote", f("%d PV max, %08X, %d ticks apres", st()->MAXHP, st()->MISC_FLAGS[CURSE_FLAG], late)); });
		tell("monument_vu");
		await("etage");
		await("fin", 3000);
		wait(150);
	}
