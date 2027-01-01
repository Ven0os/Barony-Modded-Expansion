	// Scenarios de la race Stone Golem. Inclus par mod_tests.cpp, dans son espace de noms anonyme.
	const int GOLEM_HEAD_MODEL = 2411 + 186;
	int rocks() { int n = 0; for ( node_t* k = st()->inventory.first; k; k = k->next ) { Item* i = (Item*)k->element; n += i->type == GEM_ROCK ? i->count : 0; } return n; }

	// ----- soldat1 : un Warrior de pique ; soldat2 : un Gambler de coeur
	const int JACK_MODEL = 2411 + 377;
	void scenarioSoldat(bool woman)
	{
		static Uint32 foe; static int parts;
		once([=]() {
			parts = JACK_MODEL + (woman ? 12 : 0); st()->sex = woman ? FEMALE : MALE; me()->sprite = parts;	// la partie rapide tire le sexe au sort
		});
		wait(5);
		once([=]() {
			check(st()->playerRace == RACE_CARD_SOLDIER && ModClasses::isCardSoldier(0) && st()->type == HUMAN && (st()->sex == FEMALE) == woman, "race en jeu", f("race %d, type %d", (int)st()->playerRace, (int)st()->type));
			Stat bare(0); bare.sex = st()->sex; bare.playerRace = RACE_HUMAN; bare.stat_appearance = 0; say("      PV %d PM %d, FOR %d DEX %d CON %d INT %d PER %d CHR %d", st()->MAXHP, st()->MAXMP, st()->STR, st()->DEX, st()->CON, st()->INT, st()->PER, st()->CHR);
			{ Stat one(0), two(0); one.playerRace = RACE_HUMAN; two.playerRace = RACE_CARD_SOLDIER; one.stat_appearance = two.stat_appearance = 0; one.CON = two.CON = 3; one.MAXHP = two.MAXHP = 30; ModClasses::raceStats(&one); ModClasses::raceStats(&two); check(two.CON == 3 && two.MAXHP == 30 && two.DEX == one.DEX + 2 && two.CHR == one.CHR + 1 && two.INT == one.INT + 1, "ni PV ni Constitution en moins", f("CON %d, PV %d", two.CON, two.MAXHP)); }
			{ Stat* s = st(); Entity* foe = spawn(GOBLIN, me()->x, me()->y); const int mine = ModClasses::meleeDamage(s, foe, 100, false), fists = ModClasses::meleeDamage(s, foe, 10, true); s->playerRace = RACE_HUMAN; const int his = ModClasses::meleeDamage(s, foe, 100, false); s->playerRace = RACE_CARD_SOLDIER; if ( foe ) { foe->getStats()->HP = 0; } check(his == 100 && mine == 80 && fists == 8, "20 % de degats en moins au corps a corps", f("%d contre %d, poings %d", mine, his, fists)); }
			check(me()->sprite == parts && Entity::isPlayerHeadSprite(me()->sprite) && Entity::getMonsterTypeFromSprite(me()->sprite) == HUMAN, "tete de carte", f("%d head %d body %d models %d torso %d", me()->sprite, ModClasses::raceHead(RACE_SLIME, MALE), (int)ModClasses::raceBody(0), (int)nummodels, limb(me(), 1)->sprite));
			int potions = 0; for ( node_t* k = st()->inventory.first; k; k = k->next ) { potions += ((Item*)k->element)->type == POTION_POLYMORPH; } check(potions == 0, "pas de potion de metamorphose");
		});
		clearFloor();
		once([]() { corridor(6); keepAlive(); });
		wait(10);
		once([]() {
			check(!me()->setEffect(EFF_BLEEDING, true, 200, false) && !st()->getEffectActive(EFF_BLEEDING), "il ne saigne pas");
			check(me()->setEffect(EFF_POISONED, true, 20, false), "le poison prend"); st()->clearEffect(EFF_POISONED);
			std::string all; bool good = true; static const double WANT[] = { 1.2, 0.8, 1.2, 1.0, 0.8, 1.0, 1.0 };
			Item* worn[] = { st()->helmet, st()->breastplate, st()->gloves, st()->shoes, st()->cloak }; st()->helmet = st()->breastplate = st()->gloves = st()->shoes = st()->cloak = nullptr; const Sint32 mind = st()->INT; st()->INT = 0;
			for ( int k = 0; k < 7; ++k ) { const double with = Entity::getDamageTableMultiplier(me(), *st(), (DamageTableType)k); st()->playerRace = RACE_HUMAN; const double without = Entity::getDamageTableMultiplier(me(), *st(), (DamageTableType)k); st()->playerRace = RACE_CARD_SOLDIER; good = good && fabs(with / without - WANT[k]) < 0.021; all += f("%.2f/%.2f ", with, without); }
			st()->helmet = worn[0]; st()->breastplate = worn[1]; st()->gloves = worn[2]; st()->shoes = worn[3]; st()->cloak = worn[4]; st()->INT = mind;
			check(good, "craint epees et haches, resiste aux masses et aux tirs", all);
			int con = 0, dex = 0, twice = 0, usual = 0; st()->playerRace = RACE_HUMAN; for ( int i = 0; i < 1000; ++i ) { int c[3]; me()->playerStatIncrease(client_classes[0], c); usual += c[0] == STAT_CON || c[1] == STAT_CON || c[2] == STAT_CON; } st()->playerRace = RACE_CARD_SOLDIER;
			for ( int i = 0; i < 1000; ++i ) { int c[3]; me()->playerStatIncrease(client_classes[0], c); con += c[0] == STAT_CON || c[1] == STAT_CON || c[2] == STAT_CON; dex += c[0] == STAT_DEX || c[1] == STAT_DEX || c[2] == STAT_DEX; twice += c[0] == c[1] || c[0] == c[2] || c[1] == c[2]; }
			check(abs(con - usual) < 80 && dex < 900 && twice == 0, "1000 niveaux : comme un humain", f("DEX %d, CON %d contre %d, doublons %d", dex, con, usual, twice));
		});
		// le feu : moyenne des degats de brulure, comparee a un humain
		static double burnt[2]; static int last, sum, hits;
		for ( int k = 0; k < 2; ++k )
		{
			once([=]() { st()->playerRace = k ? RACE_CARD_SOLDIER : RACE_HUMAN; st()->MAXHP = st()->HP = 900; last = 900; sum = hits = 0; me()->SetEntityOnFire(nullptr); });
			step([]() { if ( !me()->flags[BURNING] ) { me()->SetEntityOnFire(nullptr); } if ( st()->HP < last ) { sum += last - st()->HP; ++hits; } last = st()->HP = 900; return elapsed() > 900; });
			once([=]() { burnt[k] = hits ? (double)sum / hits : 0; me()->flags[BURNING] = false; if ( k ) { check(burnt[1] > burnt[0] + 0.3 && burnt[1] < burnt[0] + 2.0, "le feu lui fait plus mal", f("%.2f contre %.2f, %d coups", burnt[1], burnt[0], hits)); } });
			wait(5);
		}
		once([]() { savegameCurrentFileIndex = 9; const int res = saveGame(9); SaveGameInfo info = getSaveGameInfo(true, 9); check(res == 0 && !info.players.empty() && info.players[0].race == RACE_CARD_SOLDIER, "sauvegarde relue : la race"); deleteSaveGame(SINGLE, 9); });
		outside(true, 0.85); once([]() { players[0]->camera().z = 0.5; players[0]->camera().vang = 0.0; }); wait(20); shot(woman ? "soldat_coeur_habille" : "soldat_pique_habille");
		once([]() { st()->breastplate = nullptr; st()->shoes = nullptr; st()->gloves = nullptr; st()->helmet = nullptr; st()->cloak = nullptr; st()->mask = nullptr; });
		wait(20);
		once([]() { say("      corps nu : tete %d torse %d jambes %d %d bras %d %d", me()->sprite, limb(me(), 1)->sprite, limb(me(), 2)->sprite, limb(me(), 3)->sprite, limb(me(), 4)->sprite, limb(me(), 5)->sprite);
			check(limb(me(), 1)->sprite == parts + 1 && limb(me(), 2)->sprite == parts + 8 && limb(me(), 3)->sprite == parts + 9 && limb(me(), 4)->sprite >= parts + 2 && limb(me(), 4)->sprite <= parts + 5 && limb(me(), 5)->sprite >= parts + 2 && limb(me(), 5)->sprite <= parts + 5, "torse, bras et jambes de carte"); });
		shot(woman ? "soldat_coeur_nu" : "soldat_pique_nu");
		once([]() { players[0]->camera().ang += PI; }); wait(5); shot(woman ? "soldat_coeur_dos" : "soldat_pique_dos");
		outside(false);
		wait(10);
		once([]() { st()->MP = st()->MAXMP = 50; castSpellInit(me()->getUID(), getSpellFromID(SPELL_FORCEBOLT), false, false); });
		wait(12); shot(woman ? "soldat_coeur_mains" : "soldat_pique_mains"); wait(40);
		once([]() { players[0]->openStatusScreen(GUI_MODE_INVENTORY, INVENTORY_MODE_ITEM); }); wait(40); shot(woman ? "soldat_coeur_sac" : "soldat_pique_sac");
	}

	void scenarioGolem()
	{
		static Uint32 stone; static real_t x0, y0; static int hp0, food0, rocks0;
		once([]() {
			check(st()->playerRace == RACE_STONE_GOLEM && ModClasses::isGolem(0) && st()->type == HUMAN, "race en jeu", f("race %d, type %d", (int)st()->playerRace, (int)st()->type));
			check(st()->MAXHP == 59 && st()->MAXMP == 15, "+4 PV, -5 PM sur le Colosse", f("PV %d PM %d, FOR %d DEX %d CON %d CHR %d", st()->MAXHP, st()->MAXMP, st()->STR, st()->DEX, st()->CON, st()->CHR));
			check(rocks() == 5, "cinq cailloux au depart", f("%d", rocks()));
			Item* legs = st()->shoes; Item* coat = st()->breastplate; Item* hat = st()->helmet; Item* mask = st()->mask; (void)legs; (void)hat; (void)mask;
			check(me()->sprite == GOLEM_HEAD_MODEL && Entity::isPlayerHeadSprite(me()->sprite) && Entity::getMonsterTypeFromSprite(me()->sprite) == HUMAN, "tete de pierre", f("%d head %d body %d models %d torso %d", me()->sprite, ModClasses::raceHead(RACE_SLIME, MALE), (int)ModClasses::raceBody(0), (int)nummodels, limb(me(), 1)->sprite));
			st()->breastplate = nullptr; players[0]->entity->setDefaultPlayerModel(0, HUMAN, LIMB_HUMANOID_TORSO, me()->sprite); st()->breastplate = coat;
		});
		clearFloor();
		once([]() { corridor(6); keepAlive(); });
		wait(10);
		// ni poison ni saignement
		once([]() {
			check(!me()->setEffect(EFF_POISONED, true, 200, false) && !st()->getEffectActive(EFF_POISONED), "le poison ne prend pas");
			check(!me()->setEffect(EFF_BLEEDING, true, 200, false) && !st()->getEffectActive(EFF_BLEEDING), "il ne saigne pas");
			check(me()->setEffect(EFF_SLOW, true, 20, false), "le reste prend"); st()->clearEffect(EFF_SLOW);
		});
		// manger
		once([]() {
			Item* bread = newItem(FOOD_BREAD, EXCELLENT, 0, 1, 0, true, nullptr); Item* mine = itemPickup(0, bread); free(bread);
			st()->HUNGER = 500; useItem(mine, 0); check(find(FOOD_BREAD) && st()->HUNGER == 500, "le pain est refuse", f("satiete %d", st()->HUNGER));
			Item* tin = newItem(FOOD_TIN, EXCELLENT, 0, 1, 0, true, nullptr); mine = itemPickup(0, tin); free(tin);
			Item* opener = newItem(TOOL_TINOPENER, EXCELLENT, 0, 1, 0, true, nullptr); itemPickup(0, opener); free(opener);
			useItem(mine, 0); check(find(FOOD_TIN) && st()->HUNGER == 500, "la conserve aussi", f("satiete %d", st()->HUNGER));
			auto options = getContextMenuOptionsForItem(0, find(GEM_ROCK));
			check(std::find(options.begin(), options.end(), PROMPT_CONSUME) != options.end() && std::find(options.begin(), options.end(), PROMPT_EQUIP) != options.end(), "le caillou se mange ou s'equipe");
			st()->MAXHP = 100; st()->HP = 50; hp0 = st()->HP; Item* rock = find(GEM_ROCK); item_FoodAutomaton(rock, 0);
			check(st()->HP == 53 && st()->HUNGER == 900 && rocks() == 4, "un caillou : +3 % de PV, +400 satiete", f("%d PV, %d, reste %d", st()->HP, st()->HUNGER, rocks()));
			rock = find(GEM_ROCK); item_FoodAutomaton(rock, 0); check(rocks() == 4 && st()->HP == 53, "il mache encore", f("reste %d", rocks()));
		});
		wait(505);
		once([]() { st()->HP = 50; st()->HUNGER = 1450; Item* rock = find(GEM_ROCK); item_FoodAutomaton(rock, 0); check(rocks() == 3 && st()->HUNGER <= 1499 && st()->HUNGER > 1450, "dix secondes apres, un autre ; jamais trop plein", f("reste %d, satiete %d", rocks(), st()->HUNGER)); });
		// poids sans limite, et les niveaux : Constitution toujours, Dexterite rarement
		once([]() {
			Item* load = newItem(GEM_ROCK, SERVICABLE, 0, 999, 7, true, nullptr); Item* mine = itemPickup(0, load); free(load);
			check(players[0]->movement.getCharacterWeight() == 0, "il porte n'importe quel poids", f("%d", players[0]->movement.getCharacterWeight()));
			st()->playerRace = RACE_HUMAN; check(players[0]->movement.getCharacterWeight() > 0, "un humain, lui, est charge"); st()->playerRace = RACE_STONE_GOLEM;
			if ( mine ) { list_RemoveNode(mine->node); }
			int con = 0, dex = 0, twice = 0;
			for ( int i = 0; i < 1000; ++i ) { int c[3]; me()->playerStatIncrease(client_classes[0], c); con += c[0] == STAT_CON || c[1] == STAT_CON || c[2] == STAT_CON; dex += c[0] == STAT_DEX || c[1] == STAT_DEX || c[2] == STAT_DEX; twice += c[0] == c[1] || c[0] == c[2] || c[1] == c[2]; }
			check(con == 1000 && dex < 150 && twice == 0, "1000 niveaux : CON a chaque fois, DEX rare", f("CON %d, DEX %d, doublons %d", con, dex, twice));
		});

		// pousser un rocher
		for ( int k = 0; k < 2; ++k )
		{
			once([=]() {
				if ( k == 0 ) { st()->playerRace = RACE_HUMAN; }
				Entity* e = newEntity(245, 1, map.entities, nullptr);
				e->x = ((int)(me()->x / 16) + 1) * 16 + 8; e->y = ((int)(me()->y / 16)) * 16 + 8; e->z = 0; e->behavior = &actBoulder; e->sizex = 7; e->sizey = 7; e->flags[UPDATENEEDED] = true; e->flags[PASSABLE] = false;
				e->skill[0] = 1; stone = e->getUID(); x0 = e->x; y0 = e->y;
			});
			step([]() { Entity* e = uidToEntity(stone); if ( e && elapsed() < 12 && elapsed() > 4 ) { selectedEntity[0] = e; inrange[0] = true; actBoulder(e); } return elapsed() > 60; });
			once([=]() {
				Entity* e = uidToEntity(stone); const real_t gone = e ? hypot(e->x - x0, e->y - y0) : -1;
				check(k ? gone > 8 : fabs(gone) < 1, k ? "le golem pousse le rocher" : "un humain ne le pousse pas", f("%.1f", gone));
				if ( e ) { list_RemoveNode(e->mynode); } st()->playerRace = RACE_STONE_GOLEM;
			});
			wait(3);
		}
		// en paix avec les golems de cristal et les elementaires de terre
		once([]() {
			for ( Monster kind : { CRYSTALGOLEM, EARTH_ELEMENTAL, GOBLIN } )
			{
				Entity* e = uidToEntity(dummy(3.0, false, 500, kind));
				if ( e ) { check(e->checkEnemy(me()) == (kind == GOBLIN) && me()->checkEnemy(e) == (kind == GOBLIN), kind == GOBLIN ? "un gobelin reste un ennemi" : "un etre de pierre le laisse en paix", monstertypename[kind]); }
			}
		});
		removeAll();
		// sans armure, puis en simple apparence, puis change en bete
		once([]() { st()->breastplate = nullptr; st()->shoes = nullptr; st()->gloves = nullptr; st()->helmet = nullptr; st()->cloak = nullptr; });
		wait(5);
		once([]() {
			say("      corps nu : tete %d torse %d jambes %d %d bras %d %d", me()->sprite, limb(me(), 1)->sprite, limb(me(), 2)->sprite, limb(me(), 3)->sprite, limb(me(), 4)->sprite, limb(me(), 5)->sprite);
			check(limb(me(), 1)->sprite == GOLEM_HEAD_MODEL + 1, "torse de pierre");
			st()->stat_appearance = 1; check(!ModClasses::isGolem(0) && ModClasses::golemBody(0), "apparence seule : l'allure sans les regles"); st()->stat_appearance = 0;
			savegameCurrentFileIndex = 9; const int res = saveGame(9); SaveGameInfo info = getSaveGameInfo(true, 9);
			check(res == 0 && !info.players.empty() && info.players[0].race == RACE_STONE_GOLEM, "sauvegarde relue : la race", f("%d", info.players.empty() ? -1 : (int)info.players[0].race)); deleteSaveGame(SINGLE, 9);
		});
		once([]() { players[0]->openStatusScreen(GUI_MODE_INVENTORY, INVENTORY_MODE_ITEM); });
		wait(40);
		shot("golem_sac");
		once([]() { players[0]->closeAllGUIs(CLOSEGUI_ENABLE_SHOOTMODE, CLOSEGUI_CLOSE_ALL); });
		wait(10);
		once([]() { st()->MP = st()->MAXMP; castSpellInit(me()->getUID(), getSpellFromID(SPELL_FORCEBOLT), false, false); });
		wait(12);
		shot("golem_mains");
		wait(60);
		outside(true, 0.85);
		once([]() { players[0]->camera().z = 0.5; players[0]->camera().vang = 0.0; });
		wait(20);
		shot("golem_corps");
		outside(false);
	}

	// ----- hote7 : Assassin ; client7 : Colosse, donc Stone Golem. L'hote voit la pierre, les deux jeux sont d'accord sur le repas et le rocher
	void scenarioHost7()
	{
		static Uint32 stone; static real_t x0, y0;
		openHost();
		chooseClass("assassin");
		waitGame();
		placeGuest("place");
		once([]() {
			check(stats[1]->playerRace == RACE_STONE_GOLEM && ModClasses::isGolem(1), "l'invite est un Stone Golem chez l'hote", f("race %d", (int)stats[1]->playerRace));
			check(guest()->sprite == GOLEM_HEAD_MODEL, "sa tete de pierre", f("%d", guest()->sprite));
			check(!guest()->setEffect(EFF_POISONED, true, 200, false), "le poison ne prend pas"); stats[1]->MAXHP = 100; stats[1]->HP = 50; stats[1]->HUNGER = 500;
		});
		once([]() { if ( getenv("MODTEST") ) { pendingShot = "test_duo_golem_hote.png"; } });
		wait(5);
		tell("mange");
		await("mange_fait");
		once([]() { check(stats[1]->HP >= 53 && stats[1]->HP < 60 && stats[1]->HUNGER > 850 && stats[1]->HUNGER <= 900, "son caillou le nourrit chez l'hote, une seule fois", f("%d PV, satiete %d", stats[1]->HP, stats[1]->HUNGER)); });
		once([]() {
			const real_t dx = cos(guest()->yaw), dy = sin(guest()->yaw);
			Entity* e = newEntity(245, 1, map.entities, nullptr); const bool alongX = fabs(dx) > fabs(dy);
			e->x = ((int)(guest()->x / 16) + (alongX ? (dx > 0 ? 1 : -1) : 0)) * 16 + 8; e->y = ((int)(guest()->y / 16) + (alongX ? 0 : (dy > 0 ? 1 : -1))) * 16 + 8;
			e->behavior = &actBoulder; e->sizex = 7; e->sizey = 7; e->flags[UPDATENEEDED] = true; e->flags[PASSABLE] = false; e->skill[0] = 1; stone = e->getUID(); x0 = e->x; y0 = e->y;
		});
		step([]() { if ( elapsed() == 6 ) { selectedEntity[1] = uidToEntity(stone); client_selected[1] = selectedEntity[1]; inrange[1] = true; if ( selectedEntity[1] ) { actBoulder(selectedEntity[1]); } client_selected[1] = selectedEntity[1] = nullptr; inrange[1] = false; } return elapsed() > 70; });
		once([]() { Entity* e = uidToEntity(stone); const real_t gone = e ? hypot(e->x - x0, e->y - y0) : -1; check(gone > 8, "l'invite pousse le rocher", f("%.1f", gone)); if ( e ) { list_RemoveNode(e->mynode); } });
		tell("etage");
		changeFloor(-1);
		once([]() { check(stats[1]->playerRace == RACE_STONE_GOLEM && guest() && guest()->sprite == GOLEM_HEAD_MODEL, "toujours de pierre a l'etage suivant"); });
		tell("fin");
		wait(200);
	}
	void scenarioClient7()
	{
		joinHost();
		chooseClass("colossus");
		waitGame();
		takePlace("place");
		once([]() { check(ModClasses::isGolem(clientnum) && me()->sprite == GOLEM_HEAD_MODEL && rocks() == 5, "l'invite est un golem avec ses cailloux", f("race %d, tete %d, %d cailloux", (int)st()->playerRace, me()->sprite, rocks())); });
		await("mange");
		once([]() {
			Item* bread = find(FOOD_BREAD); check(bread != nullptr, "il a du pain"); if ( bread ) { useItem(bread, clientnum); } check(find(FOOD_BREAD) != nullptr, "le pain est refuse chez l'invite");
			Item* rock = find(GEM_ROCK); players[clientnum]->inventoryUI.activateItemContextMenuOption(rock, PROMPT_CONSUME);
		});
		wait(20);
		once([]() { Item* rock = find(GEM_ROCK); players[clientnum]->inventoryUI.activateItemContextMenuOption(rock, PROMPT_CONSUME); check(rocks() == 4, "un seul caillou mange, il mache", f("%d", rocks())); });
		wait(40);
		once([]() { check(st()->HP >= 53 && st()->HUNGER > 850, "l'invite connait son repas", f("%d PV, satiete %d", st()->HP, st()->HUNGER)); });
		tell("mange_fait");
		await("etage");
		await("fin", 3000);
		once([]() { check(me() && me()->sprite == GOLEM_HEAD_MODEL && ModClasses::isGolem(clientnum), "toujours un golem a l'etage suivant"); });
		wait(90);
	}

	void scenarioSlime()
	{
		clearFloor();
		once([]() { corridor(6); keepAlive(); st()->sex = MALE; me()->sprite = ModClasses::raceHead(RACE_SLIME, MALE); });
		wait(20);
		once([]() {
			check(st()->playerRace == RACE_SLIME && ModClasses::isSlime(0), "race Slime en jeu", f("%d", (int)st()->playerRace));
			bool acid = false; for ( node_t* n = players[0]->magic.spellList.first; n; n = n->next ) { acid = acid || ((spell_t*)n->element)->ID == SPELL_ACID_SPRAY; }
			check(acid, "jet d'acide connu");
			check(!me()->setEffect(EFF_POISONED, true, 100, false) && !me()->setEffect(EFF_BLEEDING, true, 100, false), "ni poison ni saignement");
			Item* helm = newItem(IRON_HELM, SERVICABLE, 0, 1, 0, true, nullptr);
			check(!ModClasses::refusesEquip(0, helm, &st()->helmet), "la race porte des armures"); free(helm);
			std::string all; for ( int k = 0; k < 7; ++k ) { const double with = Entity::getDamageTableMultiplier(me(), *st(), (DamageTableType)k); st()->playerRace = RACE_HUMAN; const double without = Entity::getDamageTableMultiplier(me(), *st(), (DamageTableType)k); st()->playerRace = RACE_SLIME; all += f("%.2f/%.2f ", with, without); }
			say("      degats slime/humain : %s", all.c_str());
			check(ModClasses::raceBody(0) && ModClasses::raceHead(RACE_SLIME, MALE) == me()->sprite && (st()->breastplate || limb(me(), 1)->sprite == me()->sprite + 1), "corps de gelee", f("%d head %d body %d models %d torso %d", me()->sprite, ModClasses::raceHead(RACE_SLIME, MALE), (int)ModClasses::raceBody(0), (int)nummodels, limb(me(), 1)->sprite));
		});
		once([]() { st()->MP = st()->MAXMP; castSpellInit(me()->getUID(), getSpellFromID(SPELL_ACID_SPRAY), false, false); });
		wait(60);
		once([]() { check(st()->MP < st()->MAXMP, "il crache son acide", f("%d/%d", st()->MP, st()->MAXMP)); });
		once([]() { Stat* s = st(); s->helmet = s->breastplate = s->gloves = s->shoes = s->shield = s->weapon = s->cloak = s->mask = nullptr; }); wait(10); outside(true, 0.85); once([]() { players[0]->camera().z = 0.5; players[0]->camera().vang = 0.0; }); wait(20); shot("slime_corps");
		outside(false);

	}

	static Entity* preyGoblin = nullptr;
	void scenarioSlimeClasse()
	{
		clearFloor();
		once([]() { corridor(6); keepAlive(); me()->sprite = ModClasses::raceHead(RACE_SLIME, MALE); });
		wait(20);
		once([]() {
			check(client_classes[0] == CLASS_SLIME && ModClasses::isSlime(0), "classe et race Slime", f("%d", client_classes[0]));
			say("      FOR %d DEX %d CON %d INT %d, PV %d PM %d, epee %d commerce %d", st()->STR, st()->DEX, st()->CON, st()->INT, st()->MAXHP, st()->MAXMP, st()->getProficiency(PRO_SWORD), st()->getProficiency(PRO_TRADING));
			check(st()->getProficiency(PRO_SWORD) == 0 && st()->getProficiency(PRO_TRADING) == 10, "talents : melee 0, le reste 10");
			Item* helm = newItem(IRON_HELM, SERVICABLE, 0, 1, 0, true, nullptr);
			check(ModClasses::refusesEquip(0, helm, &st()->helmet), "la classe ne porte pas d'armure"); check(!ModClasses::refusesEquip(0, helm, &st()->cloak) && !ModClasses::refusesEquip(0, helm, &st()->ring) && !ModClasses::refusesEquip(0, helm, &st()->amulet) && !ModClasses::refusesEquip(0, helm, &st()->mask), "la classe porte les accessoires"); { Stat other(0); other.playerRace = RACE_HUMAN; ModClasses::initStats(CLASS_SLIME, &other); check(other.playerRace == RACE_SLIME, "la classe impose la race"); } free(helm);
			preyGoblin = spawn(GOBLIN, me()->x + 20, me()->y); me()->yaw = 0.0; st()->MAXHP = st()->HP = 500; preyGoblin->setEffect(EFF_PARALYZED, true, 2000, false);
		});
		wait(5);
		once([]() { Stat* g = preyGoblin->getStats(); preyGoblin->x = me()->x + 20; preyGoblin->y = me()->y; g->STR = 12; g->HP = 1; updateEnemyBar(me(), preyGoblin, "goblin", 1, g->MAXHP, false, DMG_DEFAULT); });
		wait(10);
		shot("slime_repere");
		once([]() { preyGoblin->x = me()->x + 20; preyGoblin->y = me()->y; me()->yaw = 0.0; st()->MP = st()->MAXMP; preyGoblin->getStats()->MAXHP = 100; preyGoblin->getStats()->HP = 4; say("      avant : MP %d, effets para %d, proie %.0f %.0f, HP %d", st()->MP, (int)st()->getEffectActive(EFF_PARALYZED), preyGoblin->x - me()->x, preyGoblin->y - me()->y, st()->HP); castSpellInit(me()->getUID(), getSpellFromID(SPELL_PREDATION), false, false); say("      lancement : MP %d, animation %d", st()->MP, (int)cast_animation[0].active); });
		wait(60);
		once([]() { check(st()->attributes["mod_prey"].size() > 4 && st()->attributes["mod_eaten"] == "1", "Predation devore la proie", st()->attributes["mod_prey"].c_str()); st()->MP = st()->MAXMP; castSpellInit(me()->getUID(), getSpellFromID(SPELL_METAMORPHOSE), false, false); });
		wait(40);
		shot("slime_liste");
		static int str0;
		once([]() {
			str0 = statGetSTR(st(), me());
			Frame* list = gameUIFrame[0]->findFrame("mod prey list"); say("      liste %d, gui %d, MP %d, message forme %s", (int)(list != nullptr), (int)players[0]->gui_mode, st()->MP, st()->attributes["mod_form"].c_str());
			Button* b = list ? list->findButton(("prey " + std::to_string((int)GOBLIN)).c_str()) : nullptr;
			check(b != nullptr, "la liste montre le gobelin");
			if ( b ) { b->activate(); }
		});
		wait(60);
		once([]() { check(me()->effectPolymorph == GOBLIN && statGetSTR(st(), me()) > str0, "il prend sa forme et sa force", f("%d, FOR %d -> %d", me()->effectPolymorph, str0, statGetSTR(st(), me()))); });
		shot("slime_gobelin");
		once([]() { st()->MP = st()->MAXMP; castSpellInit(me()->getUID(), getSpellFromID(SPELL_METAMORPHOSE), false, false); });
		wait(60);
		once([]() { check(me()->effectPolymorph == NOTHING && statGetSTR(st(), me()) == str0, "il revient a sa forme", f("%d, FOR %d", me()->effectPolymorph, statGetSTR(st(), me()))); });
		// monter de niveau faisait planter le jeu : la classe n'avait pas de poids de caracteristiques
		static int level0;
		once([]() { level0 = st()->LVL; });
		for ( int i = 0; i < 6; ++i ) { once([]() { st()->EXP = 100; }); wait(20); }
		once([]() { check(st()->LVL >= level0 + 6, "six niveaux gagnes sans plantage", f("%d -> %d", level0, st()->LVL)); });
	}
