	// Parties a deux joueurs avec les nouvelles classes. Inclus par mod_tests.cpp, dans son espace de noms anonyme.
	// hote1/client1 : Chronomancien et Fusilier ; hote2/client2 : Fusilier et Assassin ; hote3/client3 : Assassin et Chronomancien.
	// Les deux jeux tournent sur la meme machine : ils se donnent rendez-vous par de petits fichiers, a cote de leurs dossiers.
	int duoNumber() { const char* m = getenv("MODTEST"); while ( m && *m && !isdigit(*m) ) { ++m; } return m ? atoi(m) : 0; }
	std::string duoFile(const std::string& name) { return f("../duo_%d_%s.txt", duoNumber(), name.c_str()); }
	void tell(const std::string& name, std::function<std::vector<int>()> values = nullptr)
	{
		once([=]() {
			const std::string path = duoFile(name), draft = path + ".tmp";
			if ( FILE* fp = fopen(draft.c_str(), "w") ) { if ( values ) { for ( int v : values() ) { fprintf(fp, "%d ", v); } } fclose(fp); }
			rename(draft.c_str(), path.c_str());
		});
	}
	std::vector<int> heard; // valeurs du dernier rendez-vous
	void await(const std::string& name, Uint32 limit = 1500)
	{
		step([=]() {
			if ( FILE* fp = fopen(duoFile(name).c_str(), "r") ) { heard.clear(); int v; while ( fscanf(fp, "%d", &v) == 1 ) { heard.push_back(v); } fclose(fp); return true; }
			if ( elapsed() > limit ) { check(false, ("rendez-vous manque : " + name).c_str()); return true; }
			return false;
		});
	}
	void watchDash(const std::string& name, int* seen) // l'autre joueur se rue : sa traine d'ombre doit se voir ici aussi
	{
		once([=]() { *seen = 0; });
		step([=]() { *seen = std::max(*seen, shades()); if ( FILE* fp = fopen(duoFile(name).c_str(), "r") ) { fclose(fp); return true; } return elapsed() > 1500; });
		await(name);
	}
	Entity* guest() { return players[1]->entity; }
	Uint32 guestDummy(real_t tiles, bool back, int hp, real_t aside = 0) // une proie devant l'invite
	{
		Entity* e = spawn(GOBLIN, (long)(guest()->x + 16 * tiles * wayX - 16 * aside * wayY), (long)(guest()->y + 16 * tiles * wayY + 16 * aside * wayX));
		if ( !e ) { return 0; }
		Stat* s = e->getStats();
		s->MAXHP = s->HP = hp;
		e->setEffect(EFF_PARALYZED, true, 5000, false); e->setEffect(EFF_STUNNED, true, 5000, false);
		e->yaw = e->monsterLookDir = atan2(wayY, wayX) + (back ? 0 : PI);
		return e->getUID();
	}
	void placeGuest(const std::string& name) // l'hote cherche une salle, y met l'invite et se range derriere lui
	{
		clearFloor();
		once([]() {
			if ( !guest() ) { check(false, "l'invite a disparu"); current = steps.size(); return; }
			corridor(6);
			const int tx = me()->x / 16, ty = me()->y / 16;
			me()->x += 16 * wayX * 2 - 16 * wayY; me()->y += 16 * wayY * 2 + 16 * wayX; // sur le cote, hors de la ligne de tir
			guest()->teleport(tx, ty);
		});
		wait(20);
		tell(name, []() { return std::vector<int>{ wayX, wayY }; });
	}
	void takePlace(const std::string& name) // chez l'invite
	{
		await(name);
		once([]() { wayX = heard.size() > 1 ? heard[0] : 1; wayY = heard.size() > 1 ? heard[1] : 0; me()->yaw = atan2(wayY, wayX); me()->pitch = 0; players[clientnum]->closeAllGUIs(CLOSEGUI_ENABLE_SHOOTMODE, CLOSEGUI_CLOSE_ALL); });
		step([]() { me()->yaw = atan2(wayY, wayX); return elapsed() > 25; });
	}
	int spritesNear(int sprite, const Entity* body, real_t away = 40)
	{
		int count = 0;
		for ( node_t* n = map.entities->first; body && n; n = n->next ) { Entity* e = (Entity*)n->element; count += e && e->sprite == sprite && !e->flags[INVISIBLE] && hypot(e->x - body->x, e->y - body->y) < away; }
		return count;
	}
	int bits(int player, int flag, int shift, int width) { return ((Uint32)stats[player]->MISC_FLAGS[flag] >> shift) & ((1u << width) - 1); }
	void joinHost()
	{
		openLobby("new");
		await("salon", 4000); // laisse le salon s'ouvrir

		wait(40);
		click("join");
		wait(60);
		click("lan_tab");
		click("enter_code");
		once([]() { Frame* prompt = MainMenu::main_menu_frame->findFrame("text_field_prompt"); if ( Field* field = prompt ? prompt->findField("field") : nullptr ) { field->setText(f("127.0.0.%d", 1 + duoNumber()).c_str()); } });
		click("okay");
		step([]() { return multiplayer == CLIENT && clientnum == 1 && findDeep(MainMenu::main_menu_frame, "class") ? true : elapsed() > 1500; });
		once([]() { std::string b; listButtons(MainMenu::main_menu_frame, b); say("      salon : role %d, joueur %d, boutons : %s", multiplayer, clientnum, b.substr(0, 400).c_str()); });
	}
	void openHost()
	{
		openLobby("new");
		click("host_lan");
		wait(60);
		tell("salon");
		step([]() { return !client_disconnected[1] || elapsed() > 2500; });
		wait(100);
	}
	void changeFloor(int from) // chez l'hote ; "from" : etage de depart impose, ou -1
	{
		static int before;
		once([=]() { if ( from >= 0 ) { currentlevel = from; } before = currentlevel; loadnextlevel = true; });
		step([]() { return (currentlevel != before && guest() && me() && me()->ticks > 100) || elapsed() > 1500; });
		once([]() { check(currentlevel != before && guest(), "etage suivant a deux", f("etage %d", currentlevel)); });
	}
	void followFloor()
	{
		static int before;
		once([]() { before = currentlevel; });
		await("etage");
		step([]() { return (currentlevel != before && me() && me()->ticks > 100) || elapsed() > 1500; });
		once([]() { check(currentlevel != before && me(), "etage suivant chez l'invite", f("etage %d", currentlevel)); });
	}
	void newDummy(Uint32* uid, real_t tiles, bool back, int hp) { once([=]() { *uid = guestDummy(tiles, back, hp); }); wait(20); }

	// ----- l'hote est Chronomancien, l'invite Fusilier
	void scenarioHost1()
	{
		static Uint32 prey; static int before;
		openHost();
		chooseClass("chronomancer");
		waitGame();
		placeGuest("place");
		once([]() { Entity* gun = limb(guest(), 6); check(client_classes[1] == CLASS_FUSILIER && ModClasses::isRifle(stats[1]->weapon) && gun && gun->sprite == 2461, "l'hote voit le Fusilier et son fusil", f("modele %d", gun ? gun->sprite : 0)); });
		once([]() { Entity *hat = limb(guest(), 9), *coat = limb(guest(), 1); check(coat && (coat->sprite == 2570 || coat->sprite == 2571) && hat && hat->sprite == 2569, "l'hote voit son manteau et son chapeau", f("torse %d, tete %d", coat ? coat->sprite : 0, hat ? hat->sprite : 0)); });
		newDummy(&prey, 1.3, false, 3000); // devant la table, qui arrete les balles
		tell("tir");
		await("tir_fini");
		once([]() { check(hpOf(prey) < 3000, "les balles de l'invite blessent chez l'hote", f("%d degats", 3000 - hpOf(prey))); });
		// l'Echo de l'hote frappe aussi
		removeAll();
		once([]() { prey = dummy(1.1, false, 2000); });
		wait(5);
		once([]() { me()->attack(1, Stat::getMaxAttackCharge(st()), uidToEntity(prey)); before = hpOf(prey); });
		wait(165);
		once([]() { check(hpOf(prey) < before, "l'Echo de l'hote frappe 0,7 seconde apres", f("%d puis %d", before, hpOf(prey))); });
		step([]() { if ( elapsed() < 26 && newTick() ) { me()->x += 0.9 * wayX; me()->y += 0.9 * wayY; } return elapsed() > 40; });
		tell("echo");
		await("echo_vu");
		removeAll();
		// dixieme etage : neuf ameliorations, un effet et un sort
		tell("etage");
		changeFloor(9);
		await("atelier_fini", 2500);
		once([]() { check(bits(1, CURSE_FLAG, 0, 12) == 9 && bits(1, CURSE_FLAG, 20, 2) == 2 && bits(1, SEAL_FLAG, 0, 4) != 0 && bits(1, SEAL_FLAG, 24, 8) == 0 && bits(1, SEAL_FLAG, 12, 4) == 0, "l'hote enregistre les choix de l'invite",
			f("degats %d, sort %d, effet %d, restent %d et %d", bits(1, CURSE_FLAG, 0, 12), bits(1, CURSE_FLAG, 20, 2), bits(1, SEAL_FLAG, 0, 4), bits(1, SEAL_FLAG, 24, 8), bits(1, SEAL_FLAG, 12, 4))); stats[1]->HP = stats[1]->MAXHP; });
		placeGuest("place2");
		newDummy(&prey, 3, false, 3000);
		once([]() { stats[1]->MP = stats[1]->MAXMP = 60; stats[1]->HP = stats[1]->MAXHP; });
		tell("sort");
		await("sort_fini");
		once([]() { check(hpOf(prey) < 3000 && stats[1]->MP == 60, "le Railgun de l'invite touche chez l'hote, sans mana", f("%d degats, %d PM restants", 3000 - hpOf(prey), stats[1]->MP)); });
		once([]() { if ( Entity* e = uidToEntity(prey) ) { e->setHP(1); } before = stats[1]->GOLD; });
		tell("acheve");
		await("acheve_fini");
		once([]() { check(!uidToEntity(prey) && stats[1]->GOLD > before && stats[1]->GOLD <= before + 4, "tuer rapporte 1 a 4 pieces a l'invite", f("%d puis %d", before, stats[1]->GOLD)); });
		// une porte verrouillee devant l'invite : son Railgun la fait sauter, sur les deux ecrans
		placeGuest("place3");
		once([]() {
			Entity* e = newEntity(2, 1, map.entities, nullptr); e->x = (long)(guest()->x + 40 * wayX); e->y = (long)(guest()->y + 40 * wayY); e->sizex = wayX ? 1 : 8; e->sizey = wayX ? 8 : 1; e->yaw = wayX ? 0 : -PI / 2; e->doorDir = wayX ? 0 : 1; e->behavior = &actDoor;
			prey = e->getUID(); stats[1]->DEX = stats[1]->PER = 40; stats[1]->HP = stats[1]->MAXHP;
		});
		wait(20);
		once([]() { if ( Entity* e = uidToEntity(prey) ) { e->doorLocked = 1; e->doorHealth = 100; } });
		tell("porte");
		await("porte_fini");
		once([]() { check(!uidToEntity(prey), "la porte verrouillee a saute chez l'hote"); });
		wait(100);
	}
	void scenarioClient1()
	{
		static int plates;
		joinHost();
		chooseClass("fusilier");
		waitGame();
		takePlace("place");
		once([]() { check(ModClasses::isRifle(st()->weapon) && st()->MAXHP == 25, "l'invite a son fusil et 25 PV", f("%d PV", st()->MAXHP)); useItem(st()->weapon, clientnum); check(ModClasses::isRifle(st()->weapon), "le fusil ne se range pas chez l'invite"); });
		await("tir");
		once([]() { plates = cartridges(); clicking = true; });
		wait(60);
		shot("duo_fusil_tir");
		wait(60);
		once([]() { clicking = false; check(plates == 15 && cartridges() < 15, "le chargeur de l'invite se vide", f("%d puis %d", plates, cartridges())); });
		wait(20);
		tell("tir_fini");
		await("echo");
		once([]() { me()->yaw = atan2(players[0]->entity->y - me()->y, players[0]->entity->x - me()->x); });
		wait(20);
		shot("duo_echo_de_l_hote");
		once([]() { check(spritesNear(2482, players[0]->entity) == 1, "l'invite voit l'Echo de l'hote", f("%d cadran", spritesNear(2482, players[0]->entity))); });
		tell("echo_vu");
		followFloor();
		step([]() { return players[clientnum]->gui_mode == GUI_MODE_SIGN || elapsed() > 400; });
		wait(40);
		shot("duo_atelier");
		once([]() { check(players[clientnum]->gui_mode == GUI_MODE_SIGN, "la fenetre s'ouvre chez l'invite"); });
		press(SDLK_2);
		wait(50);
		once([]() { check(fieldOf(CURSE_FLAG, 20, 2) == 2 && knows(SPELL_SCORCHING_RAILGUN), "l'invite incruste le Railgun", f("sort %d", fieldOf(CURSE_FLAG, 20, 2))); });
		for ( int k = 0; k < 10; ++k )
		{
			once([]() { if ( players[clientnum]->gui_mode != GUI_MODE_SIGN ) { ModClasses::openWorkshop(clientnum); } });
			wait(18);
			press(SDLK_1);
			wait(12);
		}
		once([]() { check(fieldOf(CURSE_FLAG, 0, 12) == 9 && fieldOf(SEAL_FLAG, 0, 4) != 0 && fieldOf(SEAL_FLAG, 24, 8) == 0, "neuf ameliorations et un effet choisis", f("degats %d, effet %d, restent %d", fieldOf(CURSE_FLAG, 0, 12), fieldOf(SEAL_FLAG, 0, 4), fieldOf(SEAL_FLAG, 24, 8))); });
		tell("atelier_fini");
		takePlace("place2");
		await("sort");
		wait(20);
		once([]() { plates = cartridges(); castSpellInit(me()->getUID(), getSpellFromID(SPELL_SCORCHING_RAILGUN), false, false); });
		step([]() { return cartridges() < plates || elapsed() > 50; });
		once([]() { check(cartridges() < plates, "le Railgun de l'invite vide son chargeur", f("%d puis %d", plates, cartridges())); });
		wait(60);
		shot("duo_railgun");
		wait(40);
		once([]() { check(ModClasses::refusesCast(clientnum, SPELL_SCORCHING_RAILGUN), "le Railgun de l'invite est en recharge"); });
		tell("sort_fini");
		await("acheve");
		once([]() { clicking = true; });
		wait(60);
		once([]() { clicking = false; check(popup("+") != "", "annonce de l'or chez l'invite", popup("+")); });
		tell("acheve_fini");
		takePlace("place3");
		await("porte");
		press(SDLK_r); // le chargeur entame ne se remplit plus tout seul
		step([]() { return !ModClasses::refusesCast(clientnum, SPELL_SCORCHING_RAILGUN) || elapsed() > 700; });
		shot("duo_porte");
		once([]() { castSpellInit(me()->getUID(), getSpellFromID(SPELL_SCORCHING_RAILGUN), false, false); });
		step([]() { return popup("Breach") != "" || popup("The lock") != "" || elapsed() > 120; });
		wait(3);
		shot("duo_porte_sautee");
		once([]() {
			check(popup("Breach") != "", "l'invite fait sauter la porte et le lit", popup("Breach") + popup("The lock"));
			Item* const coat = st()->breastplate; useItem(coat, clientnum); check(coat && st()->breastplate == coat && ModClasses::relicName(coat), "le manteau ne s'enleve pas chez l'invite");
			check(!addSpell(SPELL_HEALING, clientnum, true) && !knows(SPELL_HEALING), "aucun autre sort chez l'invite");
		});
		wait(10);
		tell("porte_fini");
		wait(60);
	}

	// ----- l'hote est Fusilier, l'invite Assassin
	void scenarioHost2()
	{
		static Uint32 prey, watcher; static int before, before2, trail;
		openHost();
		chooseClass("fusilier");
		waitGame();
		placeGuest("place");
		once([]() { Entity* blade = limb(guest(), 6); check(client_classes[1] == CLASS_ASSASSIN && blade && blade->sprite == 2467, "l'hote voit l'Assassin et sa dague", f("modele %d", blade ? blade->sprite : 0)); });
		once([]() { prey = guestDummy(1.2, true, 800); });
		tell("cache");
		await("cache_fait");
		once([]() { check(bits(1, SEAL_FLAG, 9, 1) == 1 && ModClasses::camouflaged(guest()) && ModClasses::unseen(guest(), uidToEntity(prey)), "l'hote sait l'invite camoufle, et la proie ne le voit pas"); before = hpOf(prey); });
		tell("poignarde");
		await("poignarde_fait");
		once([]() { check(before - hpOf(prey) >= 10 && !ModClasses::camouflaged(guest()), "le Backstab de l'invite blesse et le decouvre", f("%d degats", before - hpOf(prey))); });
		removeAll();
		// deux dagues et saignement
		tell("paire");
		await("paire_faite");
		once([]() { check(stats[1]->shield && stats[1]->shield->type == ANELACE_SWORD && stats[1]->weapon && stats[1]->weapon->type == ANELACE_SWORD, "l'hote voit les deux dagues de l'invite", f("%s / %s", stats[1]->weapon ? stats[1]->weapon->getName() : "-", stats[1]->shield ? stats[1]->shield->getName() : "-")); stats[1]->STR = 60; });
		newDummy(&prey, 1.0, false, 9000);
		tell("coup");
		await("coup_fait");
		once([]() { before = hpOf(prey); });
		wait(70);
		once([]() { check(before < 9000 && hpOf(prey) < before, "ses dagues font saigner", f("coups %d, puis saignement %d", 9000 - before, before - hpOf(prey))); stats[1]->STR = 1; });
		removeAll();
		once([]() { stats[1]->MP = stats[1]->MAXMP; before = stats[1]->MP; before2 = (int)(guest()->x * wayX + guest()->y * wayY); });
		tell("dash");
		watchDash("dash_fait", &trail);
		once([]() { check(trail >= 20, "l'hote voit la traine d'ombre de l'invite", f("%d silhouettes", trail)); });
		once([]() { const int moved = abs((int)(guest()->x * wayX + guest()->y * wayY) - before2); check(before - stats[1]->MP >= 4 && before - stats[1]->MP <= 5 && moved >= 16, "Dash de l'invite : 5 PM et un vrai bond chez l'hote", f("%d PM, %d unites", before - stats[1]->MP, moved)); });
		tell("etage");
		changeFloor(-1);
		wait(100);
		once([]() { check(stats[1]->weapon && guest(), "l'invite Assassin joue encore a l'etage suivant"); });
		tell("fin");
		wait(100);
	}
	void scenarioClient2()
	{
		static int before; static real_t at;
		joinHost();
		chooseClass("assassin");
		waitGame();
		takePlace("place");
		await("cache");
		once([]() { sneaking = true; });
		wait(60);
		shot("duo_assassin_cache");
		once([]() { check(st()->MISC_FLAGS[SEAL_FLAG] & 0x200, "l'invite est camoufle", f("drapeaux %x", st()->MISC_FLAGS[SEAL_FLAG])); check(shown("mod backstab"), "le bouton Backstab apparait chez l'invite"); });
		tell("cache_fait");
		await("poignarde");
		once([]() { clicking = true; });
		wait(4);
		once([]() { clicking = false; });
		wait(20);
		shot("duo_backstab");
		once([]() { check(popup("Backstab") != "", "annonce du Backstab chez l'invite", popup("Backstab")); check(!(st()->MISC_FLAGS[SEAL_FLAG] & 0x200), "l'invite n'est plus camoufle"); sneaking = false; });
		tell("poignarde_fait");
		await("paire");
		once([]() { Item* second = itemPickup(clientnum, newItem(ANELACE_SWORD, EXCELLENT, 0, 1, st()->weapon ? st()->weapon->appearance : 0, true, nullptr)); say("      deuxieme dague : va a gauche %d", (int)ModClasses::goesLeft(clientnum, second)); playerTryEquipItemAndUpdateServer(clientnum, second, true); }); // comme un clic dans le sac
		wait(40);
		once([]() { check(st()->shield && st()->shield->type == ANELACE_SWORD && st()->weapon && st()->weapon->type == ANELACE_SWORD, "l'invite tient deux dagues"); });
		tell("paire_faite");
		await("coup");
		once([]() { clicking = true; });
		wait(50);
		shot("duo_deux_dagues");
		once([]() { clicking = false; });
		wait(30);
		tell("coup_fait");
		await("dash");
		once([]() { before = st()->MP; at = me()->x * wayX + me()->y * wayY; me()->yaw += PI; });
		wait(15); // immobile, le Dash du jeu recule : dos a la salle
		once([]() { castSpellInit(me()->getUID(), getSpellFromID(SPELL_SHADOW_DASH), false, false); });
		wait(60);
		once([]() { check(fabs(me()->x * wayX + me()->y * wayY - at) >= 16 && ModClasses::refusesCast(clientnum, SPELL_SHADOW_DASH), "Dash chez l'invite, puis recharge", f("%.0f unites, %d PM puis %d", fabs(me()->x * wayX + me()->y * wayY - at), before, st()->MP)); });
		tell("dash_fait");
		followFloor();
		await("fin");
		wait(40);
	}

	// ----- l'hote est Assassin, l'invite Chronomancien
	void scenarioHost3()
	{
		static Uint32 prey; static int before, first; static real_t x0, y0;
		openHost();
		chooseClass("assassin");
		waitGame();
		placeGuest("place");
		once([]() { Entity* staff = limb(guest(), 6); check(client_classes[1] == CLASS_CHRONOMANCER && staff && staff->sprite == 2479, "l'hote voit le Chronomancien et son baton", f("modele %d", staff ? staff->sprite : 0)); stats[1]->STR = 30; });
		wait(180); // l'Echo doit avoir assez de souvenirs
		newDummy(&prey, 1.0, false, 3000);
		tell("coup");
		await("coup_fait");
		once([]() { before = 3000 - hpOf(prey); first = hpOf(prey); check(before > 0, "le coup de l'invite porte", f("%d degats", before)); });
		wait(170);
		once([]() { const int again = first - hpOf(prey); check(again > 0 && again < before, "son Echo frappe chez l'hote", f("%d puis %d", before, again)); });
		removeAll();
		once([]() { x0 = guest()->x; y0 = guest()->y; stats[1]->MAXHP = 100; stats[1]->HP = 100; stats[1]->MP = stats[1]->MAXMP; });
		wait(170);
		tell("marche");
		await("marche_faite");
		once([]() { check(hypot(guest()->x - x0, guest()->y - y0) > 12, "l'invite a marche", f("%.0f unites", hypot(guest()->x - x0, guest()->y - y0))); check(spritesNear(2482, guest(), 80) == 1, "l'hote voit l'Echo de l'invite"); stats[1]->HP = 70; guest()->modHP(-1); });
		wait(10);
		tell("rembobine");
		await("rembobine_fait");
		once([]() { check(hypot(guest()->x - x0, guest()->y - y0) < 24 && stats[1]->HP >= 95, "Rembobinage : place et PV rendus chez l'hote", f("a %.0f unites, %d PV", hypot(guest()->x - x0, guest()->y - y0), stats[1]->HP)); });
		// l'hote se cache : l'invite doit le savoir
		once([]() { sneaking = true; });
		wait(60);
		once([]() { check(ModClasses::camouflaged(me()), "l'hote se camoufle"); });
		tell("hote_cache");
		await("hote_vu");
		once([]() { sneaking = false; });
		wait(20);
		once([]() { corridor(6); st()->MP = st()->MAXMP; });
		wait(30);
		tell("hote_court");
		once([]() { walking = true; });
		wait(12);
		once([]() { castSpellInit(me()->getUID(), getSpellFromID(SPELL_SHADOW_DASH), false, false); });
		wait(60);
		once([]() { walking = false; });
		tell("hote_rue");
		wait(10);
		tell("etage");
		changeFloor(-1);
		tell("fin");
		wait(200);
	}
	void scenarioClient3()
	{
		static int hp0, trail; static real_t x0, y0;
		joinHost();
		chooseClass("chronomancer");
		waitGame();
		takePlace("place");
		await("coup");
		once([]() { clicking = true; });
		wait(5);
		once([]() { clicking = false; });
		wait(20);
		tell("coup_fait");
		wait(65);
		shot("duo_echo");
		await("marche", 2500);
		once([]() { x0 = me()->x; y0 = me()->y; });
		step([]() { if ( elapsed() < 40 && newTick() ) { me()->x += 0.9 * wayX; me()->y += 0.9 * wayY; } return elapsed() > 60; });
		tell("marche_faite");
		await("rembobine");
		once([]() { hp0 = st()->HP; castSpellInit(me()->getUID(), getSpellFromID(SPELL_REWIND), false, false); });
		wait(60);
		shot("duo_rembobinage");
		once([]() { check(hypot(me()->x - x0, me()->y - y0) < 24 && st()->HP > hp0, "l'invite revient sur ses pas et reprend ses PV", f("a %.0f unites, %d puis %d PV", hypot(me()->x - x0, me()->y - y0), hp0, st()->HP)); check(ModClasses::refusesCast(clientnum, SPELL_REWIND), "Rembobinage en recharge"); check(wordOf("mod time gauge", "echo text").find("100%") != std::string::npos, "jauge : Echo a 100 %", wordOf("mod time gauge", "echo text")); });
		tell("rembobine_fait");
		await("hote_cache");
		wait(20);
		once([]() { check(ModClasses::camouflaged(players[0]->entity), "l'invite sait l'hote camoufle"); });
		tell("hote_vu");
		await("hote_court");
		watchDash("hote_rue", &trail);
		once([]() { check(trail >= 20, "l'invite voit la traine d'ombre de l'hote", f("%d silhouettes", trail)); });
		followFloor();
		await("fin");
		wait(150);
	}
	// ----- l'hote est Sanctificateur, l'invite Thanaturge : Fleche de mana lancee et tiree chez l'invite, effets sanctifies en bas a gauche
	void rampart(Stat* who) { who->breastplate = newItem(IRON_BREASTPIECE, EXCELLENT, 2, 1, mark(ModClasses::SANCT_RAMPART), true, &who->inventory); }
	void scenarioHost4()
	{
		static Uint32 prey; static int plain, tx, ty;
		openHost();
		chooseClass("sanctifier");
		waitGame();
		placeGuest("place");
		once([]() { check(client_classes[1] == CLASS_THANATURGE && stats[1]->weapon, "l'invite est Thanaturge, arc en main"); stats[1]->INT = 10; stats[1]->MAXMP = stats[1]->MP = 60; rampart(stats[1]); });
		newDummy(&prey, 1.3, false, 3000);
		tell("tir");
		await("tir_fait");
		once([]() { plain = 3000 - hpOf(prey); check(plain > 0 && !ModClasses::manaShredded(uidToEntity(prey)), "tir ordinaire de l'invite", f("%d degats", plain)); if ( Entity* e = uidToEntity(prey) ) { e->getStats()->HP = 3000; } });
		tell("sort");
		step([]() { return stats[1]->getEffectActive(EFF_MANA_ARROW) || elapsed() > 500; });
		once([]() { check(stats[1]->getEffectActive(EFF_MANA_ARROW) && stats[1]->MP < 58, "l'hote arme le tir de l'invite et prend son mana", f("%d PM", stats[1]->MP)); });
		await("mana_tire");
		once([]() { check(ModClasses::manaShredded(uidToEntity(prey)) && 3000 - hpOf(prey) > plain && !stats[1]->getEffectActive(EFF_MANA_ARROW), "Fleche de mana de l'invite : plus forte, defenses brisees, un seul tir", f("%d contre %d", 3000 - hpOf(prey), plain)); });
		removeAll();
		once([]() { stats[1]->HP = stats[1]->MAXHP; guest()->modHP(-10); });
		tell("rempart");
		await("rempart_vu");
		once([]() { stats[1]->helmet = newItem(IRON_HELM, EXCELLENT, 2, 1, mark(ModClasses::SANCT_AEGIS), true, &stats[1]->inventory); });
		tell("egide");
		wait(560); // 8 s sans degats, puis 2 s de recharge
		tell("egide_pleine");
		await("egide_vue");
		once([]() { stats[1]->breastplate = nullptr; stats[1]->HP = stats[1]->MAXHP; const int full = std::max(1, (int)std::lround(stats[1]->MAXHP * 0.10)); guest()->modHP(-full - 3); check(stats[1]->HP == stats[1]->MAXHP - 3, "Egide de l'invite : l'hote absorbe 10 % des PV max", f("%d sur %d PV", stats[1]->HP, stats[1]->MAXHP)); });
		tell("egide_brisee");
		await("egide_vide");
		tell("etage");
		changeFloor(-1);
		tell("fin");
		wait(200);
	}
	void scenarioClient4()
	{
		joinHost();
		chooseClass("thanaturge");
		waitGame();
		takePlace("place");
		once([]() { st()->INT = 10; rampart(st()); check(ModClasses::isInnateSpell(clientnum, SPELL_MANA_ARROW), "l'invite connait la Fleche de mana"); });
		auto shoot = []() {
			once([]() { clicking = true; });
			wait(75);
			once([]() { clicking = false; });
			wait(35);
		};
		await("tir");
		shoot();
		tell("tir_fait");
		await("sort");
		once([]() { castSpellInit(me()->getUID(), getSpellFromID(SPELL_MANA_ARROW), false, false); });
		step([]() { return st()->getEffectActive(EFF_MANA_ARROW) || elapsed() > 400; });
		wait(20);
		once([]() { check(st()->getEffectActive(EFF_MANA_ARROW) && ModClasses::hudArrowModel(clientnum), "l'invite voit son tir arme et la fleche encochee"); });
		shot("duo_mana_arme");
		shoot();
		once([]() { check(!st()->getEffectActive(EFF_MANA_ARROW), "l'invite : un seul tir"); });
		tell("mana_tire");
		await("rempart");
		wait(70);
		once([]() { check(statusDesc("Rampart").find("Recharging: ") != std::string::npos, "l'invite voit la recharge de son Rempart", statusDesc("Rampart")); });
		shot("duo_rempart");
		tell("rempart_vu");
		await("egide");
		once([]() { st()->helmet = newItem(IRON_HELM, EXCELLENT, 2, 1, mark(ModClasses::SANCT_AEGIS), true, &st()->inventory); });
		await("egide_pleine");
		wait(30);
		once([]() { Frame* fr = shown("mod aegis bar"); const std::string t = fr ? fr->findField("aegis text")->getText() : "absente"; check(t == std::to_string(std::max(1, (int)std::lround(st()->MAXHP * 0.10))), "l'invite voit son bouclier plein", t); });
		shot("duo_egide");
		tell("egide_vue");
		await("egide_brisee");
		wait(20);
		once([]() { Frame* fr = shown("mod aegis bar"); const std::string t = fr ? fr->findField("aegis text")->getText() : "absente"; check(t == "0" && statusDesc("Aegis").find("Recharging: ") != std::string::npos, "l'invite voit son bouclier vide et sa recharge", t + " / " + statusDesc("Aegis")); });
		tell("egide_vide");
		followFloor();
		await("fin");
		wait(150);
	}
