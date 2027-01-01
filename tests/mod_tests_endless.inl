	// Scenarios du mode Endless. Inclus par mod_tests.cpp, apres mod_tests_maison.inl.
	Entity* theWanderer() { for ( node_t* n = map.entities->first; n; n = n->next ) { Entity* e = (Entity*)n->element; if ( e->behavior == &ModClasses::actWanderer ) { return e; } } return nullptr; }
	Frame* choiceFrame() { Frame* fr = gameUIFrame[clientnum] ? gameUIFrame[clientnum]->findFrame(f("mod endless choice %d", clientnum).c_str()) : nullptr; return fr && !fr->isDisabled() ? fr->findFrame("window") : nullptr; }
	void pointChoice(int x, int y)
	{
		Frame* fr = choiceFrame(); if ( !fr ) { return; }
		const SDL_Rect at = fr->getSize();
		mousex = omousex = (at.x + x) * xres / Frame::virtualScreenX; mousey = omousey = (at.y + y) * yres / Frame::virtualScreenY; mousexrel = 1;
		inputs.getVirtualMouse(clientnum)->draw_cursor = true; inputs.getVirtualMouse(clientnum)->lastMovementFromController = false;
	}
	void clickChoice(int x, int y) { step([=]() { pointChoice(x, y); return elapsed() > 6; }); once([]() { clicking = true; }); wait(3); once([]() { clicking = false; }); wait(4); }
	void frontOfWanderer(real_t away) { step([=]() { Entity* w = theWanderer(); if ( w && me() ) { me()->x = w->x + away * cos(w->yaw); me()->y = w->y + away * sin(w->yaw); me()->yaw = w->yaw + PI; me()->pitch = 0; me()->vel_x = me()->vel_y = 0; TileEntityList.updateEntity(*me()); } return elapsed() > 40; }); }
	void talk() { frontOfWanderer(16); once([]() { players[clientnum]->closeAllGUIs(CLOSEGUI_ENABLE_SHOOTMODE, CLOSEGUI_CLOSE_ALL); }); wait(12); once([]() { Input::keys[SDLK_f] = true; }); wait(8); once([]() { Input::keys[SDLK_f] = false; }); step([]() { return choiceFrame() || elapsed() > 150; }); wait(20); }
	void openSheet() { once([]() { players[clientnum]->openStatusScreen(GUI_MODE_INVENTORY, INVENTORY_MODE_ITEM); }); wait(30); }
	std::string floorField() { Frame* sheet = players[clientnum]->characterSheet.sheetFrame; Frame* fl = sheet ? sheet->findFrame("dungeon floor frame") : nullptr; Field* t = fl ? fl->findField("dungeon level text") : nullptr; return t ? t->getText() : "?"; }
	Entity* lastPortal() { for ( node_t* n = map.entities->first; n; n = n->next ) { Entity* e = (Entity*)n->element; if ( e->behavior == &::actExpansionEndGamePortal || e->behavior == &actWinningPortal ) { return e; } } return nullptr; }
	void throughTheEnd() // le dernier boss battu, le groupe passe le portail
	{
		once([]() { std::vector<Entity*> gone; for ( node_t* n = map.creatures->first; n; n = n->next ) { Entity* e = (Entity*)n->element; if ( e->behavior == &actMonster ) { gone.push_back(e); } } for ( Entity* e : gone ) { e->getStats()->HP = 0; } });
		safeWait(60);
		once([]() { Entity* p = lastPortal(); check(p != nullptr, "le portail de la fin est la", map.name); if ( p ) { p->flags[INVISIBLE] = false; serverUpdateEntityFlag(p, INVISIBLE); } });
		step([]() { Entity* p = lastPortal(); for ( int i = 0; i < MAXPLAYERS; ++i ) { Entity* e = players[i] ? players[i]->entity : nullptr; if ( e && p ) { e->x = p->x - 14; e->y = p->y + 6 * i; TileEntityList.updateEntity(*e); if ( i ) { e->setHP(stats[i]->MAXHP); } } } if ( me() && p ) { me()->yaw = 0; me()->pitch = 0; } keepAlive(); return elapsed() > 60; });
		once([]() { Entity* p = lastPortal(); if ( p ) { selectedEntity[0] = p; inrange[0] = true; if ( p->behavior == &actWinningPortal ) { actWinningPortal(p); } else { p->actExpansionEndGamePortal(); } selectedEntity[0] = nullptr; inrange[0] = false; } });
	}
	bool marked(Entity* e) { return e->getStats()->attributes.count("mod_scaled") != 0; }
	real_t meanBlow(int run, int count) // de vrais coups d'un gobelin sur le joueur
	{
		static Uint32 foe; ModClasses::testEndless(run);
		Entity* e = spawn(GOBLIN, (long)me()->x + 14, (long)me()->y); if ( !e ) { return 0; }
		Stat* s = e->getStats(); foe = e->getUID(); (void)foe;
		for ( Item** slot : { &s->weapon, &s->shield } ) { if ( *slot ) { if ( (*slot)->node ) { list_RemoveNode((*slot)->node); } else { free(*slot); } *slot = nullptr; } }
		s->HP = s->MAXHP = 500; s->STR = 18; s->LVL = 1;
		int total = 0, n = 0;
		for ( int i = 0; i < count; ++i )
		{
			st()->MAXHP = st()->HP = 5000; e->x = me()->x + 12; e->y = me()->y; e->yaw = PI; e->monsterState = MONSTER_STATE_ATTACK; TileEntityList.updateEntity(*e);
			e->attack(3, 0, me()); const int lost = 5000 - st()->HP; if ( lost > 0 ) { total += lost; ++n; }
		}
		list_RemoveNode(e->mynode);
		return n ? (real_t)total / n : 0.0;
	}
	void scenarioEndless1() // le Voyageur, sa fenetre, le choix, le portail, l'etage 36
	{
		static int kept;
		once([]() { Entity* w = theWanderer(); check(w && currentlevel == 0, "le Voyageur attend au depart", w ? f("%s, case %.1f %.1f ; joueur %.1f %.1f", map.name, w->x / 16, w->y / 16, me()->x / 16, me()->y / 16) : map.name);
			check(w && w->flags[PASSABLE] && !map.tiles[OBSTACLELAYER + (int)(w->y / 16) * MAPLAYERS + (int)(w->x / 16) * MAPLAYERS * map.height], "il ne bloque pas le passage"); check(ModClasses::testEndlessRun() == 0 && ModClasses::shownFloor() == 0, "partie normale tant qu'on ne choisit pas");
			std::string line; for ( int y = 4; y < 20; ++y ) { line = "      "; for ( int x = 0; x < 24; ++x ) { const int i = y * MAPLAYERS + x * MAPLAYERS * map.height; bool on = false; for ( node_t* n = map.entities->first; n; n = n->next ) { Entity* e = (Entity*)n->element; on = on || (e->behavior != &actPlayer && !e->flags[PASSABLE] && (int)(e->x / 16) == x && (int)(e->y / 16) == y); } line += w && (int)(w->x / 16) == x && (int)(w->y / 16) == y ? 'V' : map.tiles[OBSTACLELAYER + i] ? '#' : on ? 'o' : map.tiles[i] ? '.' : ' '; } say("%s", line.c_str()); } });
		wait(150); shot("endless_depart");
		frontOfWanderer(56); shot("endless_voyageur_loin");
		frontOfWanderer(26); shot("endless_voyageur"); frontOfWanderer(15); shot("endless_voyageur_pres");
		talk();
		once([]() { check(choiceFrame() != nullptr, "lui parler ouvre la fenetre"); });
		shot("endless_choix_1");
		step([]() { pointChoice(420, 200); return elapsed() > 8; }); shot("endless_choix_2"); step([]() { pointChoice(300, 360); return elapsed() > 8; }); shot("endless_page");
		clickChoice(554, 22); wait(8);
		once([]() { check(!choiceFrame() && ModClasses::testEndlessRun() == 0, "la croix ferme sans rien changer"); });
		talk(); clickChoice(420, 200); wait(12);
		once([]() { check(!choiceFrame() && ModClasses::testEndlessRun() == 1, "Endless Run choisi", messages(2)); check(messages(2).find("floor 36") != std::string::npos, "le groupe est prevenu", messages(2)); });
		shot("endless_reponse");
		talk(); clickChoice(150, 200); wait(12);
		once([]() { check(ModClasses::testEndlessRun() == 0, "on peut revenir a la partie normale", messages(1)); });
		talk(); shot("endless_choix_3"); once([]() { Input::keys[SDLK_RIGHT] = true; }); wait(4); once([]() { Input::keys[SDLK_RIGHT] = false; }); wait(4); clickChoice(420, 200); wait(10);
		once([]() { check(ModClasses::testEndlessRun() == 1, "puis changer encore d'avis"); });
		toFloor(1);
		once([]() { int n = 0, k = 0; for ( node_t* p = map.creatures->first; p; p = p->next ) { Entity* e = (Entity*)p->element; if ( e->behavior == &actMonster ) { ++n; k += marked(e); } } check(n > 0 && k == 0 && ModClasses::shownFloor() == 1 && !theWanderer(), "premiere boucle : rien ne change", f("%d monstres, %d renforces, etage affiche %d", n, k, ModClasses::shownFloor())); });
		toFloor(35);
		throughTheEnd();
		once([]() { check(loadnextlevel && !victory && ModClasses::testEndlessRun() == 2, "le portail ramene au debut, pas de generique", f("victoire %d, boucle %d", victory, ModClasses::testEndlessRun())); });
		step([]() { return (currentlevel == 1 && !loadnextlevel && me() && me()->ticks > 100) || elapsed() > 900; });
		openSheet();
		once([]() { check(currentlevel == 1 && ModClasses::shownFloor() == 36 && !strncmp(map.name, "The Mines", 5), "etage 36 : les mines", f("%s, position %d, affiche %d, vivant %d", map.name, currentlevel, ModClasses::shownFloor(), me() != nullptr)); check(messages(6).find("level 36") != std::string::npos, "le jeu annonce l'etage 36", messages(6)); check(floorField().find("36") != std::string::npos, "la fiche aussi", floorField());
			int n = 0, k = 0, foes = 0; for ( node_t* p = map.creatures->first; p; p = p->next ) { Entity* e = (Entity*)p->element; if ( e->behavior == &actMonster ) { ++n; k += marked(e); foes += e->getStats()->type != SHOPKEEPER; } } check(foes > 0 && k == foes, "tous les monstres sont renforces", f("%d sur %d", k, n)); });
		shot("endless_36"); once([]() { players[clientnum]->closeAllGUIs(CLOSEGUI_ENABLE_SHOOTMODE, CLOSEGUI_CLOSE_ALL); });
		once([]() { const int res = saveGame(9); SaveGameInfo info = getSaveGameInfo(true, 9); std::string got; for ( auto& a : info.players[0].stats.attributes ) { if ( a.first == "mod_endless" ) { got = a.second; } } check(res == 0 && got == "2" && info.dungeon_lvl == 1, "la sauvegarde garde la boucle", f("%d, %s, etage %d", res, got.c_str(), info.dungeon_lvl)); });
		once([]() { score_t* sc = scoreConstructor(0); check(sc && sc->dungeonlevel == 36, "le score compte 36 etages", f("%d", sc ? sc->dungeonlevel : -1)); });
		toFloor(2);
		once([]() { check(ModClasses::shownFloor() == 37 && messages(4).find("level 37") != std::string::npos, "l'etage suivant est le 37", messages(3)); });
	}
	void scenarioEndless2() // les monstres : vie, degats, armures ; le Croupier ; la partie normale
	{
		toFloor(3); clearFloor();
		once([]() {
			ModClasses::testEndless(1); Entity* e = spawn(GOBLIN, (long)me()->x + 20, (long)me()->y); Stat* s = e->getStats();
			const auto clean = [&]() { for ( Item** slot : { &s->helmet, &s->breastplate, &s->gloves, &s->shoes } ) { if ( *slot ) { if ( (*slot)->node ) { list_RemoveNode((*slot)->node); } else { free(*slot); } *slot = nullptr; } } s->attributes.erase("mod_scaled"); s->HP = s->MAXHP = 100; };
			clean(); ModClasses::endlessMonster(e, s); check(s->HP == 100 && s->MAXHP == 100 && !marked(e) && !s->helmet, "premiere boucle : un gobelin garde sa vie");
			std::string text; bool good = true;
			for ( int loops : { 1, 2, 5 } )
			{
				ModClasses::testEndless(loops + 1); int worn = 0, best = 0, drops = 0; const int turns = 400;
				static const ItemType TOP[4] = { LEATHER_HELM, IRON_HELM, STEEL_HELM, CRYSTAL_HELM };
				for ( int i = 0; i < turns; ++i ) { clean(); ModClasses::endlessMonster(e, s); for ( Item* one : { s->helmet, s->breastplate, s->gloves, s->shoes } ) { worn += one != nullptr; drops += one && one->isDroppable; } for ( int k = 0; k < 4; ++k ) { if ( s->helmet && s->helmet->type == TOP[k] ) { best = std::max(best, k); } } }
				const real_t share = 100.0 * worn / (4 * turns); text += f("boucle %d : %d PV, armure %.0f %%, rang %d, %d %% a ramasser ; ", loops, s->HP, share, best, worn ? 100 * drops / worn : 0);
				const int deep = ModClasses::shownFloor() < 40 ? 0 : 1 + (ModClasses::shownFloor() - 40) / 5; good = good && s->HP == (100 + 30 * loops) * (100 + 4 * deep) / 100 && s->MAXHP == s->HP && fabs(share - std::min(90, 35 + 15 * loops)) < 5 && best == std::min(3, loops);
			}
			check(good, "+30 % de PV par boucle, +4 % tous les 5 etages des 40, des armures de plus en plus souvent", text);
			const int once_ = s->MAXHP; ModClasses::endlessMonster(e, s); check(s->MAXHP == once_, "jamais deux fois");
			clean(); forceFollower(*me(), *e); say("      chef %d, indice %d", e->getStats()->leader_uid, e->monsterAllyIndex); ModClasses::endlessMonster(e, s); check(s->HP == 100 && !s->helmet, "un compagnon ne change pas");
			ModClasses::testEndless(3); Entity* rat = spawn(RAT, (long)me()->x + 20, (long)me()->y); Stat* r = rat->getStats(); for ( Item** slot : { &r->helmet, &r->breastplate } ) { *slot = nullptr; } r->attributes.erase("mod_scaled"); r->HP = r->MAXHP = 30; ModClasses::endlessMonster(rat, r); check(r->MAXHP == 48 + 48 * 4 * 7 / 100 && !r->helmet && !r->breastplate, "un rat : +60 % puis +28 % de PV, sans armure", f("%d", r->MAXHP));
		});
		clearFloor(); wait(10);
		once([]() {
			const real_t a = meanBlow(1, 300), b = meanBlow(11, 300); check(a > 0 && b / a > 1.6, "de vrais coups : plus forts dans les profondeurs (etage 353 : +126 %)", f("%.1f puis %.1f", a, b)); });
		clearFloor();
		// ils portent leurs armures a l'ecran
		once([]() { st()->MAXHP = st()->HP = 5000; ModClasses::testEndless(8); });
		toFloor(2); clearFloor();
		once([]() { int k = 0; for ( Monster type : { SKELETON, GOBLIN, HUMAN, GOATMAN, INSECTOID, GNOME } ) { if ( Entity* e = spawn(type, (long)me()->x + (long)(34 * cos(me()->yaw) - (k - 2.5) * 11 * sin(me()->yaw)), (long)me()->y + (long)(34 * sin(me()->yaw) + (k - 2.5) * 11 * cos(me()->yaw))) ) { e->getStats()->EFFECTS_TIMERS[EFF_PARALYZED] = 9999; e->setEffect(EFF_PARALYZED, true, 9999, false); e->yaw = me()->yaw + PI; } ++k; } });
		safeWait(30); shot("endless_armures");
		once([]() { ModClasses::testEndless(2); });
		clearFloor(); intoHouse(5);
		once([]() { ModClasses::testAct = DO_DEAL; }); toTheDealer(); safeWait(20);
		once([]() { Entity* foe = spawn(GOBLIN, (long)me()->x + 20, (long)me()->y); const int n = 1 + (ModClasses::shownFloor() - 40) / 5; const double hurt = ModClasses::deepForce(foe, me()), hits = ModClasses::deepForce(me(), foe); check(ModClasses::shownFloor() >= 40 && fabs(hurt - (1.0 - n / 100.0)) < 1e-6 && fabs(hits - (1.0 + 2 * n / 100.0)) < 1e-6, "1 % de reduction et 2 % de degats par palier", f("etage %d : recoit x%.2f, inflige x%.2f", ModClasses::shownFloor(), hurt, hits)); if ( foe ) { list_RemoveNode(foe->mynode); } });
		once([]() { Entity* d = theDealer(); check(d && d->getStats()->MAXHP == (150 + 45 * 5) * 130 / 100 * 104 / 100, "etage 40 : le Croupier a 4 % de vie en plus", d ? f("%d PV", d->getStats()->MAXHP) : "absent"); ModClasses::testAct = 0; });
	}
	void scenarioEndless3() // sauvegarder a l'etage 36, reprendre depuis le menu ; une partie neuve repart normale
	{
		static Uint32 seen;
		once([]() { ModClasses::testEndless(2); });
		toFloor(3); clearFloor();
		once([]() { check(ModClasses::shownFloor() == 38, "etage 38", f("%d", ModClasses::shownFloor())); saveGame(); pauseGame(2, 0); });
		wait(30);
		once([]() { MainMenu::beginFade(MainMenu::FadeDestination::RootMainMenu); });
		step([]() { return (intro && MainMenu::main_menu_frame) || elapsed() > 900; });
		wait(120);
		once([]() { check(intro && ModClasses::testEndlessRun() == 0, "au menu : plus de boucle"); inputs.getVirtualMouse(0)->draw_cursor = false; });
		once([]() { if ( !findDeep(MainMenu::main_menu_frame, "Play Game") ) { if ( Button* b = findDeep(MainMenu::main_menu_frame, "button") ) { b->activate(); } } });
		click("Play Game"); wait(40); click("continue"); wait(40);
		step([]() { static bool done; Button* b = findDeep(MainMenu::main_menu_frame, f("savegame%d", savegameCurrentFileIndex).c_str()); if ( elapsed() < 5 ) { done = false; } if ( b && !done && elapsed() > 25 ) { inputs.getVirtualMouse(0)->draw_cursor = false; b->select(); b->activate(); done = true; } return (done && elapsed() > 60) || elapsed() > 200; });
		wait(40);
		for ( const char* yes : { "yes", "okay", "confirm" } ) { once([=]() { if ( Button* b = findDeep(MainMenu::main_menu_frame, yes) ) { b->activate(); } }); }
		wait(90);
		once([]() { Input::keys[SDLK_SPACE] = true; }); wait(6); once([]() { Input::keys[SDLK_SPACE] = false; }); wait(40);
		once([]() { for ( const char* go : { "ready", "Ready", "start" } ) { if ( Button* one = findDeep(MainMenu::main_menu_frame, go) ) { one->activate(); break; } } seen = 0; });
		step([]() { return (!intro && me() && me()->ticks > 60) || ++seen > 3000; });
		once([]() { check(!intro && me() && currentlevel == 3 && ModClasses::shownFloor() == 38 && ModClasses::testEndlessRun() == 2, "partie reprise : toujours l'etage 38", f("%s, position %d, affiche %d", map.name, currentlevel, ModClasses::shownFloor())); });
		openSheet();
		once([]() { check(floorField().find("38") != std::string::npos, "la fiche dit 38", floorField()); });
	}
	void scenarioEndless4() // la partie normale garde sa fin
	{
		static std::map<int, int> kinds; static int total;
		static const auto census = []() { for ( node_t* n = map.creatures->first; n; n = n->next ) { Entity* e = (Entity*)n->element; if ( e->behavior == &actMonster ) { ++kinds[e->getStats()->type]; ++total; } } };
		once([]() { kinds.clear(); total = 0; ModClasses::testEndless(1); }); for ( int floor : { 2, 7 } ) { toFloor(floor); once(census); }
		once([]() { say("      premiere boucle, etages 2 et 7 : %d monstres, %d especes", total, (int)kinds.size()); check(kinds.count(COCKATRICE) + kinds.count(DEMON) + kinds.count(CRYSTALGOLEM) + kinds.count(KOBOLD) + kinds.count(DRYAD) == 0, "avant l'etage 36, les monstres de chaque lieu"); kinds.clear(); total = 0; ModClasses::testEndless(2); });
		for ( int floor : { 2, 7, 13, 18, 27, 33 } ) { toFloor(floor); once(census); if ( floor == 2 ) { safeWait(40); shot("endless_melange"); } }
		once([]() { std::string text; for ( const auto& one : kinds ) { text += std::string(monstertypename[one.first]) + " " + std::to_string(one.second) + ", "; } check(kinds.size() >= 22 && !kinds.count(LICH) && !kinds.count(DEVIL), "a partir de l'etage 36, tous les monstres partout", f("%d monstres, %d especes : ", total, (int)kinds.size()) + text); });
		static bool looped; static int before[2];
		static const auto lich = [](int type) { for ( Entity* e : housed(type) ) { return (int)e->getStats()->MAXHP; } return 0; };
		once([]() { ModClasses::testEndless(3); }); toFloor(35);
		once([]() { before[0] = lich(LICH_FIRE); before[1] = lich(LICH_ICE); ModClasses::testEndless(0); }); toFloor(35);
		once([]() { const int a = lich(LICH_FIRE), b = lich(LICH_ICE); check(a > 0 && b > 0 && before[0] == a * 160 / 100 * 156 / 100 && before[1] == b * 160 / 100 * 156 / 100, "les derniers boss suivent les boucles et les profondeurs", f("%d et %d, contre %d et %d", before[0], before[1], a, b)); });
		once([]() { looped = ModClasses::endlessLoop(); check(!looped && !loadnextlevel && ModClasses::testEndlessRun() == 0, "sans le choix, rien ne boucle"); });
		throughTheEnd();
		once([]() { check(victory > 0 && !loadnextlevel && currentlevel == 35, "la partie normale se gagne", f("victoire %d", victory)); });
		wait(5);
	}
	void scenarioEndless() { const int n = duoNumber(); n == 2 ? scenarioEndless2() : n == 3 ? scenarioEndless3() : n == 4 ? scenarioEndless4() : scenarioEndless1(); }

	// ----- a deux : l'invite parle au Voyageur, choisit, et les deux passent le portail
	void scenarioHost9()
	{
		openHost(); chooseClass("sanctifier"); waitGame();
		once([]() { Entity* w = theWanderer(); check(w != nullptr, "l'hote voit le Voyageur"); });
		tell("voyageur", []() { Entity* w = theWanderer(); return std::vector<int>({ w ? (int)w->getUID() : 0 }); });
		await("choisi", 2500);
		once([]() { check(ModClasses::testEndlessRun() == 1 && stats[1]->attributes["mod_endless"] == "1", "le choix de l'invite vaut pour tous", messages(2)); });
		once([]() { bothAlive(); });
		tell("etage"); toFloor(35);
		await("en_haut", 2500);
		wait(60); once([]() { bothAlive(); });
		tell("etage2");
		throughTheEnd();
		step([]() { return (currentlevel == 1 && !loadnextlevel && me() && me()->ticks > 150) || elapsed() > 1500; });
		once([]() { check(currentlevel == 1 && ModClasses::shownFloor() == 36 && !victory, "l'hote est a l'etage 36", f("%s, %d", map.name, ModClasses::shownFloor())); });
		await("fini", 2500);
	}
	void scenarioClient9()
	{
		joinHost(); chooseClass("cardsharp"); waitGame();
		await("voyageur");
		once([]() { Entity* w = theWanderer(); check(w && !heard.empty() && (int)w->getUID() == heard[0], "le meme Voyageur chez l'invite", f("%u et %d", w ? w->getUID() : 0, heard.empty() ? -1 : heard[0])); });
		talk();
		once([]() { check(choiceFrame() != nullptr, "sa fenetre s'ouvre chez l'invite"); });
		shot("endless_invite");
		clickChoice(420, 200);
		step([]() { return ModClasses::testEndlessRun() == 1 || elapsed() > 300; });
		once([]() { check(ModClasses::testEndlessRun() == 1 && !choiceFrame(), "l'invite a choisi l'Endless", messages(2)); });
		tell("choisi");
		followFloor();
		tell("en_haut");
		await("etage2", 2500);
		step([]() { return (currentlevel == 1 && me() && me()->ticks > 120) || elapsed() > 2500; });
		wait(30);
		once([]() { check(currentlevel == 1 && ModClasses::shownFloor() == 36 && !victory, "l'invite est a l'etage 36", f("%s, %d", map.name, ModClasses::shownFloor())); check(messages(6).find("level 36") != std::string::npos, "il lit l'etage 36", messages(6)); check(deckCountOf(clientnum) >= 5, "une nouvelle carte pour le nouvel etage", f("%d", deckCountOf(clientnum))); });
		tell("fini"); wait(40);
	}
