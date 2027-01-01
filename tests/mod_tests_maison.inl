	// Scenarios de la Maison des cartes, le donjon du Cardsharp. Inclus par mod_tests.cpp, apres mod_tests_cartes.inl.
	const int HOUSE_FIRST = CARD_MODEL + 79;	// les soldats : quatre couleurs, cinq poses
	enum { DO_DEAL = 1, DO_SLAM, DO_SPADES, DO_HEARTS, DO_CLUBS, DO_DIAMONDS, DO_SHELLS, DO_RAISE = 9, DO_ROULETTE, DO_WAVE };
	Entity* cardDoor(int which) { for ( node_t* n = map.entities->first; n; n = n->next ) { Entity* e = (Entity*)n->element; if ( e->behavior == &ModClasses::actCardDoor && e->skill[0] == which ) { return e; } } return nullptr; }
	std::vector<Entity*> housed(int type) { std::vector<Entity*> v; for ( node_t* n = map.creatures->first; n; n = n->next ) { Entity* e = (Entity*)n->element; if ( e->behavior == &actMonster && e->getStats() && (int)e->getStats()->type == type ) { v.push_back(e); } } return v; }
	std::vector<Entity*> guardsOf(int suit) { std::vector<Entity*> v; for ( Entity* e : housed(MONSTER_UNUSED_6) ) { if ( (e->sprite - HOUSE_FIRST) / 5 == suit ) { v.push_back(e); } } return v; }
	Entity* theDealer() { auto v = housed(MONSTER_UNUSED_7); return v.empty() ? nullptr : v[0]; }
	int board(int which) { Entity* e = cardDoor(2); return e ? e->skill[which] : -1; }	// 6 : couleurs perdues, 7 : ou en est le combat
	void safeWait(int t) { step([=]() { if ( me() ) { keepAlive(); } return elapsed() >= (Uint32)t; }); }
	void toFloor(int floor) { once([=]() { currentlevel = floor - 1; loadnextlevel = true; }); step([=]() { return (currentlevel == floor && !loadnextlevel && me() && me()->ticks > 60) || elapsed() > 900; }); }
	void standAt(real_t x, real_t y, real_t yaw) { once([=]() { if ( !me() ) { return; } me()->x = x * 16; me()->y = y * 16; me()->yaw = yaw; me()->pitch = 0; me()->vel_x = me()->vel_y = 0; TileEntityList.updateEntity(*me()); }); }
	const real_t NORTH = 3 * PI / 2, EAST = 0, SOUTH = PI / 2, WEST = PI;
	void useHeld(int t = 45) { once([]() { Input::keys[SDLK_f] = true; }); wait(t); once([]() { Input::keys[SDLK_f] = false; }); wait(4); }
	void intoHouse(int floor) // partie reprise dans la Maison : la meme voie que celle d'une sauvegarde
	{
		once([=]() { st()->attributes["mod_house"] = f("%d 0", floor); });
		toFloor(floor);
		step([]() { return (ModClasses::inCardHouse() && me() && me()->ticks > 40) || elapsed() > 600; });
		once([]() { check(ModClasses::inCardHouse(), "reprise : il revient dans la Maison", f("%s, etage %d", map.name, currentlevel)); });
	}
	void passagesFree();
	void toTheDealer()
	{
		once([]() { st()->MAXHP = st()->HP = 5000; });
		standAt(16, 9, NORTH);
		step([]() { keepAlive(); return board(7) >= 2 || elapsed() > 400; });
	}
	int lastMessage = 0;
	std::string messages(int count) { std::string text; int n = 0; for ( Message* one : players[clientnum]->messageZone.notification_messages ) { if ( n++ >= count ) { break; } if ( one && one->text ) { text += std::string(one->text->data ? one->text->data : "") + " / "; } } return text; }

	void why(int which) // l'invite devant une porte
	{
		once([=]() {
			Entity* d = cardDoor(which); auto& ui = players[clientnum]->worldUI;
			say("      porte %d : uid %u, invite sur %u, vue %d, attente %d, tir %d, a portee %d", which, d ? d->getUID() : 0, ui.uidForActiveTooltip, (int)ui.tooltipView, ui.gimpDisplayTimer, players[clientnum]->shootmode, (int)ui.tooltipsInRange.size());
			for ( node_t* n = map.worldUI->first; n; n = n->next ) { Entity* t = (Entity*)n->element; Entity* p = uidToEntity(t->parent); if ( d && t->parent == d->getUID() ) { say("      sienne : %.1f %.1f, joueur %.1f %.1f, portee %.2f, parent %d", t->x, t->y, me()->x, me()->y, ui.tooltipInRange(*t), p != nullptr); } }
			say("      vivant %d, passable %d, cap %.2f", players[clientnum]->isLocalPlayerAlive(), me()->flags[PASSABLE], me()->yaw);
			lineTrace(me(), me()->x, me()->y, me()->yaw, STRIKERANGE, 0, false); say("      devant : %s", hit.entity ? f("modele %d", hit.entity->sprite).c_str() : "rien");
		});
	}
	bool hallGate(const Entity* e) { return e->behavior == &actGate && (int)(e->y / 16) == 10; }
	int gatesShut(int x, int y) { int n = 0; for ( node_t* k = map.entities->first; k; k = k->next ) { Entity* e = (Entity*)k->element; n += e->behavior == &actGate && !e->flags[PASSABLE] && (int)(e->x / 16) == x && (int)(e->y / 16) == y; } return n; }
	std::vector<Entity*> chests() { std::vector<Entity*> v; for ( node_t* k = map.entities->first; k; k = k->next ) { Entity* e = (Entity*)k->element; if ( e->behavior == &actChest ) { v.push_back(e); } } return v; }
	bool houseSong() { FMOD::Sound* now = nullptr; bool on = false; if ( music_channel ) { music_channel->isPlaying(&on); music_channel->getCurrentSound(&now); } return on && now && now == ModClasses::houseMusic; }
	Entity* floorDoor() { return cardDoor(0); }
	void frontOfDoor(real_t far_, real_t aside = 0) { if ( Entity* d = floorDoor() ) { me()->x = d->x + far_ * cos(d->yaw) - aside * sin(d->yaw); me()->y = d->y + far_ * sin(d->yaw) + aside * cos(d->yaw); me()->yaw = d->yaw + PI; me()->pitch = 0; me()->vel_x = me()->vel_y = 0; TileEntityList.updateEntity(*me()); } }
	void scenarioMaison1() // la porte, l'entree, les salles
	{
		static Uint32 foe; static int hp, hits, most;
		clearFloor();
		once([]() {
			std::string rates; bool good = true; for ( int floor : { 1, 5, 12, 23, 30 } ) { const double r = ModClasses::testDoorRate(floor, false, false), g = ModClasses::testDoorRate(floor, true, false), c = ModClasses::testDoorRate(floor, false, true), b = ModClasses::testDoorRate(floor, true, true); good = good && r > 0.034 && r < 0.040 && g > 0.069 && g < 0.079 && c > 0.072 && c < 0.082 && b > 0.108 && b < 0.120; rates += f("%d : %.2f, %.2f, %.2f et %.2f %% ; ", floor, r * 100, g * 100, c * 100, b * 100); }
			check(good, "une porte sur 3,7 % des etages, 7,4 % avec un Gambler, 7,7 % avec un Card Soldier, 11,4 % avec les deux", rates);
			check(ModClasses::testDoorRate(20, true, true) == 0 && ModClasses::testDoorRate(24, true, true) == 0 && ModClasses::testDoorRate(35, true, true) == 0, "jamais a la place d'un boss");
			setDeck({ S_ + 3, H_ + 9 }); ModClasses::testDoor = 1; });
		toFloor(5); clearFloor();
		once([]() { Entity* d = cardDoor(0); check(d && !d->flags[INVISIBLE], "etage 5 : la carte-porte est la", d ? f("%s, %.1f %.1f", map.name, d->x / 16, d->y / 16) : map.name);
			frontOfDoor(18); });
		wait(50);
		shot("maison_porte_fermee");
		once([]() { if ( Entity* d = cardDoor(0) ) { say("      invite : %s", ModClasses::cardDoorText(d).c_str()); } });
		useHeld(10);
		once([]() { Entity* d = cardDoor(0); check(d && d->skill[1] == 1, "elle s'ouvre sans rien demander", messages(2)); });
		wait(8); shot("maison_porte_ouvre");
		wait(60); shot("maison_porte_ouverte");
		once([]() { me()->pitch = 0.42; });
		wait(330); shot("maison_portail"); once([]() { me()->pitch = 0; });
		wait(5);
		once([]() { if ( Entity* d = cardDoor(0) ) { say("      invite : %s, tenir la touche : %d", ModClasses::cardDoorText(d).c_str(), d->bEntityTooltipRequiresButtonHeld()); } });
		useHeld(70);
		step([]() { return (ModClasses::inCardHouse() && me() && me()->ticks > 30) || elapsed() > 500; });
		once([]() {
			check(ModClasses::inCardHouse() && currentlevel == 5, "elle mene a la Maison, au meme etage", f("%s, etage %d, %s", map.name, currentlevel, st()->attributes["mod_house"].c_str()));
			check(housed(MONSTER_UNUSED_6).size() == 16 && guardsOf(0).size() == 4 && guardsOf(3).size() == 4 && theDealer(), "seize soldats et le Croupier", f("%d soldats", (int)housed(MONSTER_UNUSED_6).size()));
			if ( Entity* d = theDealer() ) { Stat* s = d->getStats(); say("      Croupier %d PV ; soldat %d PV, FOR %d, CON %d", s->MAXHP, housed(MONSTER_UNUSED_6)[0]->getStats()->MAXHP, housed(MONSTER_UNUSED_6)[0]->getStats()->STR, housed(MONSTER_UNUSED_6)[0]->getStats()->CON); }
			int others = 0; for ( node_t* n = map.creatures->first; n; n = n->next ) { Entity* e = (Entity*)n->element; others += e->behavior == &actMonster && e->getStats() && !ModClasses::houseCreature(e->getStats()->type); }
			check(others == 0, "personne d'autre", f("%d", others));
			const Uint32 at = me()->ticks; (void)at; say("      depart %.1f %.1f, cap %.2f", me()->x / 16, me()->y / 16, me()->yaw);
		});
		safeWait(30); shot("maison_entree");
		standAt(16, 21, NORTH); safeWait(25); shot("maison_galerie");
		standAt(19, 14, WEST); safeWait(25); shot("maison_enseigne");
		standAt(5, 14.5, NORTH); safeWait(20); shot("maison_haut");
		standAt(9.5, 14, WEST); safeWait(12); shot("maison_piques");
		// un soldat attaque : ses coups, sa pose
		once([]() { hits = 0; most = 0; hp = st()->HP; foe = 0; st()->MAXHP = st()->HP = 500; hp = 500; });
		step([]() { if ( st()->HP < hp ) { ++hits; most = std::max(most, hp - st()->HP); } st()->HP = 500; hp = 500; return hits >= 6 || elapsed() > 500; });
		once([]() { check(hits > 0 && most > 0 && most < 25, "les piques le frappent", f("%d coups, %d PV au plus", hits, most)); });
		standAt(8.2, 14, WEST);
		{ static const auto near0 = []() -> int { auto g = guardsOf(0); if ( g.empty() ) { return -1; } Entity* e = g[0]; for ( Entity* o : g ) { if ( entityDist(o, me()) < entityDist(e, me()) ) { e = o; } } me()->yaw = atan2(e->y - me()->y, e->x - me()->x); return (int)e->skill[8]; };
		step([]() { st()->HP = 500; return near0() == 4 || elapsed() > 300; }); safeWait(12); shot("maison_coup1");
		step([]() { st()->HP = 500; return near0() == 1 || elapsed() > 300; }); safeWait(5); shot("maison_coup2"); safeWait(30); shot("maison_coup3"); }
		shot("maison_piques_combat");
		once([]() { for ( Entity* e : guardsOf(0) ) { e->getStats()->HP = 0; } });
		safeWait(6); shot("maison_piques_tombent");
		safeWait(20); shot("maison_couleur_perdue");
		once([]() { check(guardsOf(0).empty() && (board(6) & 1) == 1, "la salle videe prive le Croupier de sa couleur", f("masque %d", board(6))); });
		standAt(16.5, 14, WEST); safeWait(40); shot("maison_enseigne_retournee");
		standAt(9.5, 20, WEST); safeWait(12); shot("maison_coeurs");
		standAt(22.5, 14, EAST); safeWait(12); shot("maison_trefles");
		standAt(22.5, 20, EAST); safeWait(12); shot("maison_carreaux");
		// sortir sans se battre
		standAt(16.2, 29.7, SOUTH); safeWait(40); shot("maison_sortie"); why(1);
		useHeld(70);
		step([]() { return (!ModClasses::inCardHouse() && currentlevel == 6 && me()) || elapsed() > 500; });
		once([]() { check(currentlevel == 6 && !ModClasses::inCardHouse() && st()->attributes["mod_house"] == "0 0", "la sortie mene a l'etage suivant", f("%s, etage %d, %s", map.name, currentlevel, st()->attributes["mod_house"].c_str())); });
	}

	struct Blow { const char* name; int act, length; };
	std::string intruders() // les soldats entres dans le tripot derriere le joueur : ils fausseraient les mesures
	{
		int n = 0; for ( Entity* e : housed(MONSTER_UNUSED_6) ) { if ( e->y < 160 && e->getStats()->HP > 0 ) { ++n; e->getStats()->HP = 0; } } return f("%d soldats", n);
	}
	void watchAct(int act, int length, bool moving, int* loss) // le Croupier fait ce geste ; ce qu'il coute a qui reste la, ou a qui marche
	{
		once([=]() { const std::string who = intruders(); if ( who[0] != '0' ) { say("      dans le tripot : %s", who.c_str()); } ModClasses::testAct = act; *loss = 0; me()->x = 16 * 16; me()->y = 7.5 * 16; me()->yaw = moving ? EAST : NORTH; });
		step([=]() { *loss += 5000 - st()->HP; st()->HP = st()->MAXHP = 5000; walking = moving; if ( moving && me()->x > 21 * 16 ) { me()->yaw = WEST; } if ( moving && me()->x < 11 * 16 ) { me()->yaw = EAST; } return elapsed() >= (Uint32)length; });
		once([]() { walking = false; ModClasses::testAct = 0; });
		step([=]() { *loss += 5000 - st()->HP; st()->HP = 5000; return elapsed() > 60; });
	}
	void scenarioMaison2() // le combat : chaque attaque, son tour de cartes, All in
	{
		static int still[8], moved[8], before; static Uint32 heart;
		static const Blow blows[] = { { "cartes", DO_DEAL, 220 }, { "poing", DO_SLAM, 220 }, { "piques", DO_SPADES, 260 }, { "carreaux", DO_DIAMONDS, 260 }, { "relance", DO_RAISE, 260 }, { "roulette", DO_ROULETTE, 260 } };
		clearFloor();
		once([]() { setDeck({ S_ + 3 }, { { SPELL_FORCEBOLT, { S_ + 4, H_ + 4 } } }); });
		intoHouse(5);
		once([]() { ModClasses::testAct = DO_DEAL; check(board(7) == 0, "il attend"); before = theDealer()->getStats()->HP; theDealer()->modHP(-30); check(theDealer()->getStats()->HP == before, "intouchable avant le combat"); });
		once([]() { st()->MAXHP = st()->HP = 5000; }); standAt(16, 9, NORTH); // sa premiere phrase, dite par la voix du Dealer
		step([]() { keepAlive(); return board(7) >= 1 || elapsed() > 400; });
		wait(85); shot("dealer_phrase_1");
		toTheDealer();
		once([]() { int shut = 0; for ( node_t* n = map.entities->first; n; n = n->next ) { Entity* e = (Entity*)n->element; shut += hallGate(e) && !e->flags[PASSABLE]; }
			check(board(7) == 2 && shut == 2, "les herses se ferment, le combat commence", f("etape %d, %d herses fermees", board(7), shut)); });
		for ( const Blow& one : blows )
		{
			if ( duoNumber() != 2 ) { break; }
			const int i = (int)(&one - blows);
			static int again; again = 0;
			watchAct(one.act, one.length, false, &still[i]);
			if ( one.act == DO_DIAMONDS ) { watchAct(one.act, one.length, false, &again); once([=]() { still[i] += again; }); } // la rangee laisse un passage au hasard : il pouvait y etre
			watchAct(one.act, one.length, true, &moved[i]);
			once([=]() { check(still[i] > 0 && moved[i] <= (blows[i].act >= DO_RAISE ? 90 : 75), blows[i].name, f("immobile %d PV perdus, en marchant %d, sur %d ticks chacun", still[i], moved[i], blows[i].length)); });
		}
		if ( duoNumber() == 2 ) { return; }
		// son coeur : il soigne, on le casse, il est etourdi
		once([]() { theDealer()->getStats()->HP = theDealer()->getStats()->MAXHP * 7 / 10; before = theDealer()->getStats()->HP; ModClasses::testAct = DO_HEARTS; heart = 0; });
		step([]() { keepAlive(); st()->HP = 5000; auto v = housed(MONSTER_UNUSED_8); if ( v.size() ) { heart = v[0]->getUID(); ModClasses::testAct = DO_DEAL; } return heart || elapsed() > 200; });
		safeWait(110);
		once([]() { check(heart && theDealer()->getStats()->HP > before, "son coeur le soigne", f("%d puis %d, coeur %d PV", before, theDealer()->getStats()->HP, hpOf(heart))); if ( Entity* e = uidToEntity(heart) ) { e->modHP(-hpOf(heart)); } });
		safeWait(12);
		once([]() { check(!uidToEntity(heart) && (theDealer()->monsterSpecialState & 15) == 6, "coeur brise : il est etourdi", f("pose %d", theDealer()->monsterSpecialState & 15)); before = theDealer()->getStats()->HP; theDealer()->modHP(-20); });
		once([]() { check(before - theDealer()->getStats()->HP == 30, "etourdi, il prend moitie plus", f("%d", before - theDealer()->getStats()->HP)); });
		// ses renforts
		once([]() { ModClasses::testAct = DO_CLUBS; });
		step([]() { keepAlive(); st()->HP = 5000; int n = 0; for ( Entity* e : guardsOf(2) ) { n += e->y < 160; } if ( n ) { ModClasses::testAct = DO_DEAL; } return n >= 2 || elapsed() > 400; });
		once([]() { int n = 0; for ( Entity* e : guardsOf(2) ) { if ( e->y < 160 ) { ++n; e->getStats()->HP = 0; } } check(n == 2, "deux trefles le rejoignent", f("%d", n)); });
		// ou est la dame ?
		for ( int round = 0; round < 2; ++round )
		{
			once([=]() { if ( round == 0 ) { theDealer()->getStats()->HP = theDealer()->getStats()->MAXHP / 2 + 5; theDealer()->modHP(-9000); check(theDealer()->getStats()->HP == 1, "il ne quitte pas la table avant son tour", f("%d PV", theDealer()->getStats()->HP)); theDealer()->getStats()->HP = theDealer()->getStats()->MAXHP / 2 - 1; } });
			if ( round ) { break; }
			step([]() { keepAlive(); st()->HP = 5000; return housed(MONSTER_UNUSED_8).size() == 3 || elapsed() > 300; });
			once([]() { check(housed(MONSTER_UNUSED_8).size() == 3, "trois cartes sur le tapis"); before = theDealer()->getStats()->HP; theDealer()->modHP(-50); check(theDealer()->getStats()->HP == before, "intouchable pendant son tour de cartes"); });
			safeWait(60);
			once([]() { heart = 0; std::string seen; for ( Entity* e : housed(MONSTER_UNUSED_8) ) { seen += f("%d ", e->sprite); if ( e->sprite == CARD_MODEL + 99 + 1 ) { heart = e->getUID(); } } check(heart != 0, "la dame de coeur est montree", seen); });
			step([]() { keepAlive(); st()->HP = 5000; return elapsed() > 400; });
			once([]() { std::string seen; for ( Entity* e : housed(MONSTER_UNUSED_8) ) { seen += f("%.0f:%d ", e->x, e->sprite - CARD_MODEL - 99); } say("      apres le melange : %s", seen.c_str()); if ( Entity* e = uidToEntity(heart) ) { e->modHP(-5); } });
			safeWait(80);
			once([]() { check(housed(MONSTER_UNUSED_8).empty() && (theDealer()->monsterSpecialState & 15) == 6, "la bonne carte : il est etourdi", f("pose %d, %d cartes", theDealer()->monsterSpecialState & 15, (int)housed(MONSTER_UNUSED_8).size())); });
		}
		once([]() { theDealer()->getStats()->HP = theDealer()->getStats()->MAXHP / 4; });
		step([]() { keepAlive(); st()->HP = 5000; return (theDealer()->monsterSpecialState >> 4 & 3) == 3 || elapsed() > 500; });
		once([]() { check((theDealer()->monsterSpecialState >> 4 & 3) == 3, "au quart de sa vie, il mise tout"); before = 0; ModClasses::testAct = 0; });
		wait(60); shot("dealer_phrase_2");
		step([]() { before += 5000 - st()->HP; st()->HP = 5000; return elapsed() > 600; });
		once([]() { say("      douze secondes de « All in » sans bouger : %d PV perdus", before); });
	}

	void scenarioMaison3() // images du combat
	{
		clearFloor();
		once([]() { setDeck({ S_ + 3 }, { { SPELL_FORCEBOLT, { S_ + 4, H_ + 4 } } }); });
		intoHouse(5);
		standAt(16, 13, NORTH); safeWait(15); shot("maison_herse");
		toTheDealer();
		shot("maison_mises");
		struct View { const char* name; int act, first, pace, count; };
		static const View views[] = { { "donne", DO_DEAL, 30, 7, 4 }, { "poing", DO_SLAM, 14, 12, 5 }, { "lames", DO_SPADES, 22, 14, 5 }, { "rangee", DO_DIAMONDS, 24, 18, 4 }, { "coeur", DO_HEARTS, 16, 24, 3 }, { "renforts", DO_CLUBS, 16, 14, 4 }, { "relance", DO_RAISE, 40, 10, 5 }, { "roulette", DO_ROULETTE, 30, 20, 5 } };
		static int lastSerial = 0;
		for ( const View& one : views )
		{
			once([=]() { ModClasses::testAct = one.act; if ( one.act == DO_HEARTS ) { theDealer()->getStats()->HP = theDealer()->getStats()->MAXHP * 8 / 10; } me()->x = 16 * 16; me()->y = 8.6 * 16; me()->yaw = NORTH; });
			step([=]() { keepAlive(); st()->HP = 5000; const int pose = theDealer()->monsterSpecialState & 15; const bool fresh = theDealer()->monsterSpecialState != lastSerial; return (fresh && pose == (one.act == DO_DEAL || one.act == DO_RAISE ? 2 : one.act == DO_SLAM ? 3 : 4) && (pose != 4 || one.act == DO_ROULETTE || (theDealer()->monsterSpecialState >> 9 & 3) == one.act - DO_SPADES)) || elapsed() > 500; });
			safeWait(one.first);
			for ( int i = 0; i < one.count; ++i ) { shot(f("maison_%s_%d", one.name, i + 1)); safeWait(one.pace); }
			once([]() { lastSerial = theDealer()->monsterSpecialState; });
		}
		once([]() { me()->x = 16 * 16; me()->y = 5.6 * 16; me()->yaw = NORTH; });
		safeWait(10); shot("maison_de_pres");
		once([]() { ModClasses::testAct = DO_DEAL; for ( Entity* e : guardsOf(2) ) { e->getStats()->HP = 0; } theDealer()->getStats()->HP = theDealer()->getStats()->MAXHP / 2 - 1; });
		step([]() { keepAlive(); st()->HP = 5000; return housed(MONSTER_UNUSED_8).size() == 3 || elapsed() > 300; });
		standAt(16, 9.4, NORTH);
		safeWait(60); shot("maison_dame_montree");
		safeWait(95); shot("maison_dame_melange_1"); safeWait(20); shot("maison_dame_melange_2");
		safeWait(260); shot("maison_dame_question");
		once([]() { for ( Entity* e : housed(MONSTER_UNUSED_8) ) { e->modHP(-5); break; } });
		safeWait(30); shot("maison_dame_reponse");
		safeWait(40); shot("maison_dame_suite");
		once([]() { theDealer()->getStats()->HP = theDealer()->getStats()->MAXHP / 4 - 1; });
		step([]() { keepAlive(); st()->HP = 5000; return (theDealer()->monsterSpecialState >> 4 & 3) == 3 || elapsed() > 700; });
		safeWait(12); shot("maison_tapis");
	}

	int offeredIn(const std::string& mark) { int inside = 0; Uint64 offer = 0; std::istringstream(mark) >> inside >> offer; return __builtin_popcountll(offer); }
	Frame* offerFrame() { Frame* fr = gameUIFrame[clientnum] ? gameUIFrame[clientnum]->findFrame(f("mod card offer %d", clientnum).c_str()) : nullptr; return fr && !fr->isDisabled() ? fr->findFrame("window") : nullptr; }
	void pointOffer(int x, int y)
	{
		Frame* fr = offerFrame(); if ( !fr ) { return; }
		const SDL_Rect at = fr->getSize();
		mousex = omousex = (at.x + x) * xres / Frame::virtualScreenX; mousey = omousey = (at.y + y) * yres / Frame::virtualScreenY; mousexrel = 1;
		inputs.getVirtualMouse(clientnum)->draw_cursor = true; inputs.getVirtualMouse(clientnum)->lastMovementFromController = false;
	}
	void clickOffer(int x, int y)
	{
		step([=]() { pointOffer(x, y); return elapsed() > 6; });
		once([]() { clicking = true; }); wait(3); once([]() { clicking = false; }); wait(4);
	}
	void scenarioMaison4() // la victoire, la carte permanente, la sortie
	{
		static int cards, gold; static std::string mark;
		clearFloor();
		once([]() { setDeck({ S_ + 3 }, { { SPELL_FORCEBOLT, { S_ + 4, H_ + 4 } } }); });
		intoHouse(5);
		once([]() { ModClasses::testAct = DO_DEAL; for ( Entity* e : guardsOf(0) ) { e->getStats()->HP = 0; } });
		safeWait(20);
		toTheDealer();
		once([]() { theDealer()->getStats()->HP = theDealer()->getStats()->MAXHP / 2 - 1; });
		step([]() { keepAlive(); st()->HP = 5000; return housed(MONSTER_UNUSED_8).size() == 3 || elapsed() > 300; });
		safeWait(420);
		once([]() { for ( Entity* e : housed(MONSTER_UNUSED_8) ) { e->modHP(-5); break; } });
		safeWait(80);
		once([]() { cards = deckCount(); gold = 0; for ( node_t* n = map.entities->first; n; n = n->next ) { gold += ((Entity*)n->element)->behavior == &actGoldBag; } theDealer()->setHP(0); });
		safeWait(10); shot("maison_victoire_1");
		safeWait(25); shot("maison_victoire_2");
		once([]() {
			int bags = 0, loot = 0, shut = 0; for ( node_t* n = map.entities->first; n; n = n->next ) { Entity* e = (Entity*)n->element; bags += e->behavior == &actGoldBag; loot += e->behavior == &actItem; shut += hallGate(e) && !e->flags[PASSABLE]; }
			check(gatesShut(4, 5) == 0, "sa chambre forte s'ouvre");
			check(!theDealer() && board(7) == 3 && shut == 0, "vaincu : les herses se rouvrent", f("etape %d, %d herses fermees", board(7), shut));
			check(bags > gold && loot >= 2, "de l'or et deux objets", f("%d sacs, %d objets", bags - gold, loot));
			check(deckCount() == cards + 3, "une carte par couleur affrontee", f("%d puis %d", cards, deckCount()));
			Entity* d = cardDoor(2); check(d && d->skill[1] == 1 && !d->flags[INVISIBLE], "une sortie s'ouvre a l'est");
			mark = st()->attributes["mod_house"]; check(offeredIn(mark) == 3, "trois cartes permanentes a choisir", mark);
		});
		step([]() { return offerFrame() || elapsed() > 800; });
		wait(20);
		once([]() { check(offerFrame() != nullptr, "la fenetre s'ouvre seule"); });
		shot("maison_choix_1");
		step([]() { pointOffer(300, 90); return elapsed() > 8; }); shot("maison_choix_2");
		clickOffer(574, 22);
		wait(10);
		once([]() { check(!offerFrame() && st()->attributes["mod_house"] == mark, "fermee sans choisir : l'offre reste"); ModClasses::runBagAction(0, "mod_cards"); });
		wait(20);
		once([]() { check(offerFrame() != nullptr, "son paquet la remontre"); });
		clickOffer(300, 90); step([]() { pointOffer(300, 308); return elapsed() > 8; }); shot("maison_choix_3");
		clickOffer(300, 308);
		wait(20);
		once([]() { const int trumps = lastingCount(deckNow()); check(!offerFrame() && trumps == 1 && st()->attributes["mod_house"] == "5 0", "la carte est a lui, une seule", f("%d permanente, %s", trumps, st()->attributes["mod_house"].c_str())); });
		shot("maison_choix_4");
		standAt(25.6, 5.5, EAST); wait(40); shot("maison_sortie_est"); why(2);
		useHeld(70);
		step([]() { return (!ModClasses::inCardHouse() && currentlevel == 6 && me()) || elapsed() > 500; });
		once([]() { check(currentlevel == 6 && st()->attributes["mod_house"] == "0 0", "elle mene a l'etage suivant", f("%s, etage %d", map.name, currentlevel)); });
	}
	void scenarioMaison5(); void scenarioMaison8(); void scenarioMaison9();
	void scenarioMaison7() // un compagnon se bat contre les soldats, puis contre le Croupier ; ils le frappent aussi
	{
		static Uint32 pal; static int before, hurt;
		clearFloor();
		intoHouse(5);
		once([]() { for ( int suit : { 1, 2, 3 } ) { for ( Entity* e : guardsOf(suit) ) { e->getStats()->HP = 0; } } auto v = guardsOf(0); for ( Entity* e : v ) { if ( e != v.front() ) { e->getStats()->HP = 0; } else { e->getStats()->MAXHP = e->getStats()->HP = 2000; } } me()->x = 9.5 * 16; me()->y = 13.5 * 16; TileEntityList.updateEntity(*me()); });
		wait(20);
		once([]() { Entity* e = spawn(GOBLIN, 7 * 16 + 8, 13 * 16 + 8); pal = e ? e->getUID() : 0; if ( e ) { forceFollower(*me(), *e); e->monsterAllyIndex = 0; e->getStats()->MAXHP = e->getStats()->HP = 3000; } check(e && e->monsterAllyGetPlayerLeader() == me(), "un gobelin le suit"); });
		step([]() { keepAlive(); st()->MAXHP = st()->HP = 5000; return elapsed() > 500; });
		once([]() { auto v = guardsOf(0); Entity* e = uidToEntity(pal); check(!v.empty() && v.front()->getStats()->HP < 2000 && e && e->getStats()->HP < 3000, "compagnon et soldat se battent", f("soldat %d, gobelin %d", v.empty() ? -1 : v.front()->getStats()->HP, hpOf(pal))); for ( Entity* g : v ) { g->getStats()->HP = 0; } });
		wait(20);
		once([]() { ModClasses::testAct = DO_SLAM; if ( Entity* e = uidToEntity(pal) ) { e->getStats()->HP = 3000; e->x = 16.5 * 16; e->y = 6 * 16; TileEntityList.updateEntity(*e); } });
		standAt(16, 8.5, NORTH);
		step([]() { keepAlive(); return board(7) >= 2 || elapsed() > 400; });
		once([]() { before = theDealer()->getStats()->HP; if ( Entity* e = uidToEntity(pal) ) { e->x = 16.5 * 16; e->y = 5 * 16; TileEntityList.updateEntity(*e); hurt = e->getStats()->HP; e->monsterAcquireAttackTarget(*theDealer(), MONSTER_STATE_PATH); } });
		step([]() { keepAlive(); st()->MAXHP = st()->HP = 5000; return elapsed() > 600; });
		once([]() { check(theDealer()->getStats()->HP < before, "le compagnon frappe le Croupier", f("%d puis %d ; gobelin %d puis %d", before, theDealer()->getStats()->HP, hurt, hpOf(pal))); });
		shot("maison_compagnon");
	}
	void scenarioMaison6() // ce que vaut un soldat, a cote des monstres du jeu : coups recus en 12 secondes sans bouger, et sa vie
	{
		static int lost, blows, most, life; static Uint32 foe;
		clearFloor();
		intoHouse(5);
		once([]() { for ( int suit : { 1, 2, 3 } ) { for ( Entity* e : guardsOf(suit) ) { e->getStats()->HP = 0; } } });
		wait(10);
		static const Monster kinds[] = { NOTHING, GOBLIN, INSECTOID, SKELETON, CRAB };
		for ( const Monster& kind : kinds )
		{
			const int which = (int)(&kind - kinds);
			if ( which == 4 ) { break; }
			for ( int round = 0; round < 2; ++round )
			{
				once([=]() {
					auto v = guardsOf(0); for ( Entity* e : v ) { if ( which || e != v.front() ) { e->getStats()->HP = 0; } }
					for ( node_t* n = map.creatures->first; n; n = n->next ) { Entity* e = (Entity*)n->element; if ( e->behavior == &actMonster && e->getStats() && !ModClasses::houseCreature(e->getStats()->type) ) { e->getStats()->HP = 0; } }
					me()->x = 5.5 * 16; me()->y = 13.5 * 16; TileEntityList.updateEntity(*me()); st()->MAXHP = st()->HP = 5000; lost = blows = most = 0;
				});
				step([]() { st()->HP = 5000; return elapsed() > 40; });
				once([=]() { Entity* e = which ? spawn(kind, 4 * 16 + 8, 13 * 16 + 8) : guardsOf(0).empty() ? nullptr : guardsOf(0).front(); foe = e ? e->getUID() : 0; if ( e ) { e->monsterAcquireAttackTarget(*me(), MONSTER_STATE_PATH); } });
				step([=]() { const int now = 5000 - st()->HP; if ( now > 0 ) { lost += now; ++blows; most = std::max(most, now); } st()->HP = 5000; if ( Entity* e = uidToEntity(foe) ) { life = e->getStats()->MAXHP; } return elapsed() > 600; });
				once([=]() { say("      %s : %d PV en %d coups, %d au plus ; %d PV, essai %d", which ? monstertypename[kind] : "soldat", lost, blows, most, life, round); if ( which == 0 && guardsOf(0).empty() ) { say("      plus de soldat"); } });
			}
		}
	}
	void scenarioMaison8() // la porte sur plusieurs etages : posee contre un mur, qu'on atteint, avec la bonne main ; ce que vaut le Croupier selon l'etage
	{
		static const int FLOORS[] = { 2, 7, 12, 17, 22, 23, 32, 27 };
		static std::string curve; static int life, rise;
		once([]() { ModClasses::testDoor = 1; rise = 1; life = 0; curve.clear(); });
		for ( const int& floor : FLOORS )
		{
			const int i = (int)(&floor - FLOORS);
			toFloor(floor); clearFloor();
			once([=]() {
				Entity* d = floorDoor();
				say("      etage %d : %s, %d x %d, message : %s", floor, map.name, map.width, map.height, messages(2).c_str());
				check(d && !d->flags[INVISIBLE], f("etage %d : une porte", floor).c_str());
				if ( !d ) { return; }
				int fx_ = 0; const int tx = (int)((d->x + 6 * cos(d->yaw)) / 16), ty = (int)((d->y + 6 * sin(d->yaw)) / 16);
				for ( node_t* n = map.entities->first; n; n = n->next ) { Entity* e = (Entity*)n->element; fx_ += e != d && e->behavior != &ModClasses::actCardDoor && e->sprite != d->sprite && !e->flags[PASSABLE] && (int)(e->x / 16) == tx && (int)(e->y / 16) == ty && e->behavior != &actPlayer; }
				check(!map.tiles[OBSTACLELAYER + ty * MAPLAYERS + tx * MAPLAYERS * map.height] && !fx_, f("etage %d : sa case est libre", floor).c_str(), f("%d %d, %d objets", tx, ty, fx_));
				check(ModClasses::cardDoorText(d) == "Open the House of Cards", f("etage %d : ouverte a tous", floor).c_str(), ModClasses::cardDoorText(d));
				std::vector<int> todo = { (int)(me()->x / 16) * 1000 + (int)(me()->y / 16) }; std::set<int> seen(todo.begin(), todo.end());
				for ( size_t k = 0; k < todo.size(); ++k ) { for ( int side = 0; side < 4; ++side ) { const int x = todo[k] / 1000 + (side == 0) - (side == 1), y = todo[k] % 1000 + (side == 2) - (side == 3); if ( x < 0 || y < 0 || x >= (int)map.width || y >= (int)map.height || map.tiles[OBSTACLELAYER + y * MAPLAYERS + x * MAPLAYERS * map.height] || !seen.insert(x * 1000 + y).second ) { continue; } todo.push_back(x * 1000 + y); } }
				check(seen.count(tx * 1000 + ty), f("etage %d : on y va a pied", floor).c_str());
				frontOfDoor(20);
			});
			safeWait(70); shot(f("maison_porte_etage_%d", floor));
			once([=]() { check(messages(4).find("cards being shuffled") != std::string::npos, f("etage %d : un bruit de cartes le previent", floor).c_str(), messages(4)); });
			if ( i % 2 ) { continue; }
			once([=]() { st()->attributes["mod_house"] = f("%d 0", floor); });
			toFloor(floor);
			step([]() { return (ModClasses::inCardHouse() && me() && me()->ticks > 40) || elapsed() > 600; });
			once([=]() { Entity* d = theDealer(); const int now = d ? d->getStats()->MAXHP : 0; curve += f("etage %d : %d PV, soldat %d PV ; ", floor, now, housed(MONSTER_UNUSED_6).empty() ? 0 : housed(MONSTER_UNUSED_6)[0]->getStats()->MAXHP); if ( now <= life ) { rise = 0; } life = now; st()->attributes["mod_house"] = "0 0"; });
		}
		once([]() { check(rise == 1, "plus l'etage est profond, plus le Croupier a de vie", curve); });
	}
	void hoverBag(ItemType type, const std::string& picture);
	Frame* offerFrame();
	std::string holds(Entity* chest) { std::string text; list_t* in = chest->getChestInventoryList(); for ( node_t* k = in ? in->first : nullptr; k; k = k->next ) { Item* i = (Item*)k->element; text += f("%s%+d%s, ", items[i->type].getIdentifiedName(), i->beatitude, i->identified ? " identifie" : ""); } return text; }
	void passagesFree() // aucun decor devant une herse, une porte, un couloir ou un coffre ; et on atteint tout a pied
	{
		struct Way { const char* name; real_t x0, y0, x1, y1; };
		static const Way WAYS[] = { { "herses du tripot", 15, 9, 17, 12 }, { "entree de la galerie", 15, 21, 17, 24 }, { "chambre du Croupier", 2.2, 5, 6, 6 }, { "sortie du Croupier", 25, 5, 27, 6 }, { "sortie", 15.3, 29, 16.7, 31 }, { "chambre ouest", 4, 23, 5, 26 }, { "chambre est", 27, 23, 28, 26 },
			{ "couloir des piques", 8, 13, 13, 15 }, { "couloir des trefles", 19, 13, 24, 15 }, { "couloir des coeurs", 8, 19, 13, 21 }, { "couloir des carreaux", 19, 19, 24, 21 }, { "tapis de l'entree", 15, 23, 17, 29 }, { "coffre 1", 2, 29, 3, 30 }, { "coffre 2", 7, 29, 8, 30 }, { "coffre 3", 24, 29, 25, 30 }, { "coffre 4", 29, 29, 30, 30 }, { "coffre 5", 2, 2, 3, 3 }, { "coffre 6", 2, 8, 3, 9 } };
		std::string blocked; int props = 0, solids = 0; std::vector<Entity*> opened;
		for ( node_t* n = map.entities->first; n; n = n->next )
		{
			Entity* e = (Entity*)n->element; const bool solid = e->behavior == &actColliderDecoration;
			if ( !e->flags[PASSABLE] && (e->behavior == &actGate || e->behavior == &actMonster || e->behavior == &ModClasses::actCardDoor) ) { opened.push_back(e); } // le temps de la marche
			if ( e->flags[INVISIBLE] || !models[e->sprite] || (!solid && (e->behavior != &ModClasses::actHouseProp || e->z < -6.5 || (e->skill[1] >= 7 && e->skill[1] != 10) || e->y > 30.4 * 16)) ) { continue; } // les enseignes et les lampes sont en l'air ; on marche a travers les cartes du portail, couchees au sol (7 et plus)
			++(solid ? solids : props); const real_t wide = std::max(models[e->sprite]->sizex * fabs(cos(e->yaw)) + models[e->sprite]->sizey * fabs(sin(e->yaw)), 1.0) * e->scalex / 4, deep = std::max(models[e->sprite]->sizey * fabs(cos(e->yaw)) + models[e->sprite]->sizex * fabs(sin(e->yaw)), 1.0) * e->scalex / 4;
			for ( const Way& w : WAYS ) { if ( e->x + wide > w.x0 * 16 + 1 && e->x - wide < w.x1 * 16 - 1 && e->y + deep > w.y0 * 16 + 1 && e->y - deep < w.y1 * 16 - 1 ) { blocked += f("%s : modele %d en %.1f %.1f ; ", w.name, e->sprite - CARD_MODEL, e->x / 16, e->y / 16); } }
		}
		check(solids > 30 && blocked.empty(), "aucun decor devant une entree, une sortie ou un coffre", f("%d decors solides, %d autres ; ", solids, props) + blocked);
		// la marche : tous les quarts de case, avec le test de collision du jeu lui-meme pour le corps du joueur
		for ( Entity* e : opened ) { e->flags[PASSABLE] = true; }
		const int N = 128, STEP = 4; std::vector<char> seen(N * N, 0); std::vector<int> todo = { (16 * 4) + N * (27 * 4) }; seen[todo[0]] = 1;
		for ( size_t k = 0; k < todo.size(); ++k ) { for ( int side = 0; side < 4; ++side ) { const int x = todo[k] % N + (side == 0) - (side == 1), y = todo[k] / N + (side == 2) - (side == 3); if ( x < 0 || y < 0 || x >= N || y >= N || seen[x + N * y] || !barony_clear(x * STEP, y * STEP, me()) ) { continue; } seen[x + N * y] = 1; todo.push_back(x + N * y); } }
		for ( Entity* e : opened ) { e->flags[PASSABLE] = false; }
		std::string lost; for ( const Way& w : WAYS ) { bool there = false; for ( int y = (int)ceil(w.y0 * 4); y <= (int)floor(w.y1 * 4); ++y ) { for ( int x = (int)ceil(w.x0 * 4); x <= (int)floor(w.x1 * 4); ++x ) { there = there || seen[x + N * y]; } } if ( !there ) { lost += std::string(w.name) + " ; "; } }
		int floor_ = 0, walked = 0; for ( int x = 0; x < 32; ++x ) { for ( int y = 0; y < 32; ++y ) { if ( map.tiles[OBSTACLELAYER + y * MAPLAYERS + x * MAPLAYERS * map.height] ) { continue; } ++floor_; bool in = false; for ( int i = 0; i < 4; ++i ) { for ( int j = 0; j < 4; ++j ) { in = in || seen[x * 4 + i + N * (y * 4 + j)]; } } walked += in; } }
		check(lost.empty() && walked > floor_ * 9 / 10, "on atteint chaque passage et chaque coffre a pied", f("%d cases sur %d ; ", walked, floor_) + lost);
	}
	void scenarioMaison9() // les coffres, l'anneau
	{
		static int rings, houses, before; static Item* ring; static std::string kinds;
		clearFloor();
		once([]() { ModClasses::testDoor = 2; setDeck({ S_ + 3 }, { { SPELL_FORCEBOLT, { S_ + 4, H_ + 4 } } }); });
		intoHouse(5);
		once([]() {
			const auto all = chests(); int known = 0, least = 99; std::string text;
			const auto ours = [&](int* seven) { int n = 0; for ( Entity* c : all ) { int here = 0; for ( node_t* k = c->getChestInventoryList()->first; k; k = k->next ) { Item* i = (Item*)k->element; known += i->identified; here += ModClasses::relicIcon(i) || ModClasses::isGamblingRing(i); /* l'anneau inconnu garde l'image du jeu */ if ( seven && ModClasses::isTeethCard(i) ) { ++seven[i->appearance % NUMSTATS]; } } n += here > 1 ? 99 : here; least = std::min(least, (int)list_Size(c->getChestInventoryList()) - here); } return n; };
			for ( Entity* c : all ) { text += f("[%.0f %.0f] ", c->x / 16, c->y / 16) + holds(c) + " "; }
			say("      %s", text.c_str());
			const int first = ours(nullptr);
			check(all.size() == 6 && first >= 1 && first <= 2 && known == 0 && least >= 1, "six coffres, une ou deux affaires du Gambler en tout, des objets du jeu partout, rien d'identifie", f("%d coffres, %d affaires, %d identifies, au moins %d objets du jeu", (int)all.size(), first, known, least));
			int runs = 400, cards = 0, counts[3] = { 0 }, look[NUMSTATS] = { 0 }; bool good = true; for ( int r = 0; r <= runs; ++r ) // sur beaucoup de Maisons : jamais plus de deux, et une sur deux cache le sept entre les dents
			{
				for ( Entity* c : all ) { list_FreeAll(c->getChestInventoryList()); } ModClasses::testVaults(); if ( r == runs ) { break; }
				const int n = ours(look); if ( n == 1 || n == 2 ) { ++counts[n]; } else { good = false; }
			}
			for ( int n : look ) { cards += n; }
			check(good && least >= 1 && counts[1] > runs * 2 / 5 && counts[2] > runs * 2 / 5, "jamais plus de deux affaires du Gambler dans la Maison", f("une seule : %d fois, deux : %d fois", counts[1], counts[2]));
			check(cards > runs * 42 / 100 && cards < runs * 58 / 100 && *std::min_element(look, look + NUMSTATS) > cards / 14, "une Maison sur deux cache un Gritted Seven, attribut au hasard", f("%d Maisons sur %d ; attributs %d %d %d %d %d %d", cards, runs, look[0], look[1], look[2], look[3], look[4], look[5]));
			check(gatesShut(4, 5) == 1 && gatesShut(4, 24) == 1 && gatesShut(27, 24) == 1, "les trois chambres fortes sont fermees");
			ModClasses::testAct = DO_DEAL;
		});
		once([]() { passagesFree(); });
		standAt(4.5, 23, SOUTH); safeWait(20); shot("maison_chambre_fermee");
		once([]() { for ( int suit : { 0, 1 } ) { for ( Entity* e : guardsOf(suit) ) { e->getStats()->HP = 0; } } });
		safeWait(60);
		once([]() { check(gatesShut(4, 24) == 0 && gatesShut(27, 24) == 1, "piques et coeurs tombes : la chambre de l'ouest s'ouvre", messages(3)); });
		standAt(4.5, 25.6, SOUTH); safeWait(15); shot("maison_chambre_ouest");
		once([]() { for ( int suit : { 2, 3 } ) { for ( Entity* e : guardsOf(suit) ) { e->getStats()->HP = 0; } } });
		safeWait(60);
		once([]() { check(gatesShut(27, 24) == 0 && gatesShut(4, 5) == 1, "trefles et carreaux tombes : la chambre de l'est s'ouvre", messages(3)); });
		standAt(27, 25.6, SOUTH); safeWait(15); shot("maison_chambre_est");
		// un coffre s'ouvre comme ceux du jeu
		once([]() { for ( Entity* c : chests() ) { if ( c->x > 23 * 16 && c->y > 24 * 16 ) { me()->x = c->x + 20 * cos(c->yaw); me()->y = c->y + 20 * sin(c->yaw); me()->yaw = c->yaw + PI; me()->pitch = 0.25; TileEntityList.updateEntity(*me()); break; } } });
		safeWait(20); shot("maison_coffre_ferme");
		useHeld(8);
		safeWait(40);
		once([]() { check(openedChest[clientnum] != nullptr, "le coffre s'ouvre"); });
		shot("maison_coffre_ouvert");
		once([]() { players[0]->closeAllGUIs(CLOSEGUI_ENABLE_SHOOTMODE, CLOSEGUI_CLOSE_ALL); });
		safeWait(10); shot("maison_coffre_dedans");
		toTheDealer();
		standAt(3, 5.5, WEST);
		once([]() { theDealer()->getStats()->HP = theDealer()->getStats()->MAXHP / 2 - 1; });
		// l'anneau
		once([]() {
			ring = nullptr;
			Item* made = newItem(RING_RESOLVE, EXCELLENT, 0, 1, ModClasses::testRelic(RING_RESOLVE), false, nullptr);
			itemPickup(0, made); free(made);
			for ( int k = 0; Item* x = find(RING_RESOLVE, k); ++k ) { if ( ModClasses::isGamblingRing(x) ) { ring = x; } }
			check(ring != nullptr, "l'anneau se ramasse");
			players[0]->openStatusScreen(GUI_MODE_INVENTORY, INVENTORY_MODE_ITEM);
		});
		wait(40);
		hoverBag(RING_RESOLVE, "anneau_non_identifie");
		once([]() { ring->identified = true; ring->beatitude = 2; });
		hoverBag(RING_RESOLVE, "anneau_identifie");
		once([]() { players[0]->inventoryUI.itemTooltipDisplay.expanded = true; });
		hoverBag(RING_RESOLVE, "anneau_details");
		once([]() { ring->beatitude = -1; });
		hoverBag(RING_RESOLVE, "anneau_maudit");
		once([]() {
			ring->beatitude = 0;
			const int plain = statGetINT(st(), me()), life = st()->MAXHP;
			st()->ring = ring;
			const int worn = statGetINT(st(), me());
			ring->beatitude = 2; const int blessed = statGetINT(st(), me()); ring->beatitude = 0;
			check(worn == plain + 3 && blessed > worn && st()->MAXHP == life, "l'anneau donne 3 d'INT, plus s'il est beni", f("%d puis %d, beni %d", plain, worn, blessed));
			const auto rate = [](int per, bool on) { st()->ring = on ? ring : nullptr; const int kept = st()->PER; st()->PER = per; int twice = 0; for ( int i = 0; i < 600; ++i ) { Entity* e = spawn(GOBLIN, (long)me()->x + 20, (long)me()->y); if ( !e ) { continue; } Stat* s = e->getStats(); list_FreeAll(&s->inventory); s->GOLD = 10; s->HP = 0; ModClasses::onKill(me(), e); twice += s->GOLD == 20; list_RemoveNode(e->mynode); } st()->PER = kept; return twice; };
			const int none = rate(0, false), low = rate(0, true), high = rate(20, true);
			check(none == 0 && abs(low - 90) < 40 && abs(high - 330) < 60, "or double : 15 %, puis 55 % avec 20 de PER, rien sans l'anneau", f("%d, %d et %d sur 600", none, low, high));
			client_classes[0] = CLASS_WARRIOR; const int other = rate(20, true); client_classes[0] = CLASS_CARDSHARP;
			check(abs(other - 330) < 60, "un Warrior en profite autant", f("%d sur 600", other));
			ring->beatitude = -1; const int cursed_ = rate(20, true); ring->beatitude = 0; check(cursed_ == 0, "maudit, il ne donne rien");
			st()->ring = ring;
		});
		wait(30); shot("anneau_icone_statut");
		once([]() { players[0]->closeAllGUIs(CLOSEGUI_ENABLE_SHOOTMODE, CLOSEGUI_CLOSE_ALL); });
		wait(20); shot("anneau_porte");
	}
	void scenarioMaison11() // un Warrior : la porte, l'etage 23, le croupier qui vend, l'amulette, la sortie au 24
	{
		static int gold, price, doors; static Item* card; static std::string text; static Uint32 foe;
		once([]() { ModClasses::testDoor = 3; });
		toFloor(5); clearFloor();
		once([]() { Entity* d = floorDoor(); check(client_classes[0] != CLASS_CARDSHARP && d && d->flags[INVISIBLE] && messages(4).find("shuffled") == std::string::npos, "la porte des Gamblers reste cachee aux autres", messages(3)); client_classes[0] = CLASS_CARDSHARP; });
		wait(3);
		once([]() { Entity* d = floorDoor(); check(d && !d->flags[INVISIBLE], "un Gambler la voit"); client_classes[0] = CLASS_BARBARIAN; ModClasses::testDoor = 4; });
		toFloor(7); clearFloor();
		once([]() { Entity* d = floorDoor(); check(d && d->flags[INVISIBLE], "plus rare encore : cachee"); st()->playerRace = RACE_CARD_SOLDIER; st()->stat_appearance = 0; });
		wait(3);
		once([]() { Entity* d = floorDoor(); check(d && !d->flags[INVISIBLE], "un Card Soldier la voit"); st()->stat_appearance = 1; });
		wait(3);
		once([]() { Entity* d = floorDoor(); check(d && d->flags[INVISIBLE], "en simple apparence, non"); st()->playerRace = RACE_HUMAN; st()->stat_appearance = 0; ModClasses::testDoor = 1; });
		toFloor(23); clearFloor();
		once([]() { Entity* d = floorDoor(); check(d && !d->flags[INVISIBLE], "etage 23 : la porte est la pour un Warrior", messages(3)); frontOfDoor(18); });
		safeWait(40); useHeld(10); safeWait(50);
		once([]() { Entity* d = floorDoor(); check(d && d->skill[1] == 1, "elle s'ouvre", messages(2)); });
		shot("maison_porte_23");
		clearFloor(); once([]() { frontOfDoor(18); }); wait(5); // un monstre du sol a pu se poser devant
		useHeld(70);
		step([]() { return (ModClasses::inCardHouse() && me() && me()->ticks > 30) || elapsed() > 600; });
		once([]() { check(ModClasses::inCardHouse() && currentlevel == 23, "dans la Maison, toujours a l'etage 23", f("etage %d", currentlevel)); ModClasses::testAct = DO_DEAL; });
		standAt(16, 13.5, NORTH); safeWait(15); shot("maison_herse_ouverte");
		toTheDealer();
		safeWait(30);
		once([]() { check(houseSong(), "la musique de la Maison joue, face au Croupier aussi"); });
		once([]() { ModClasses::testAct = 0; me()->x = 16 * 16; me()->y = 8 * 16; me()->yaw = SOUTH; });
		safeWait(6); shot("maison_herse_or");
		once([]() { me()->x = 6.5 * 16; me()->y = 9.2 * 16; me()->yaw = -0.35; me()->pitch = 0.28; });
		safeWait(6); shot("maison_marbre");
		once([]() { me()->x = 16 * 16; me()->y = 9.6 * 16; me()->yaw = NORTH; me()->pitch = 0.5; });
		safeWait(6); shot("maison_rosace");
		once([]() { ModClasses::testAct = DO_DEAL; theDealer()->getStats()->HP = theDealer()->getStats()->MAXHP / 2 - 1; });
		step([]() { keepAlive(); st()->HP = 5000; return housed(MONSTER_UNUSED_8).size() == 3 || elapsed() > 300; });
		safeWait(420);
		once([]() { for ( Entity* e : housed(MONSTER_UNUSED_8) ) { e->modHP(-5); break; } });
		safeWait(80);
		once([]() { theDealer()->setHP(0); });
		safeWait(30);
		once([]() { check(housed(SHOPKEEPER).empty() && !offerFrame(), "aucune carte permanente pour un Warrior"); });
		step([]() { keepAlive(); return !housed(SHOPKEEPER).empty() || elapsed() > 400; });
		safeWait(20);
		once([]() { auto v = housed(SHOPKEEPER); check(v.size() == 1, "un croupier ouvre boutique", messages(3)); if ( v.empty() ) { return; } text.clear(); int known = 0, n = 0, many = 0, zero = 0; for ( node_t* k = v[0]->getStats()->inventory.first; k; k = k->next ) { Item* i = (Item*)k->element; ++n; known += ModClasses::relicIcon(i) != nullptr; many += i->count > 1; zero += i->buyValue(0) < 50; text += f("%s %+d x%d : %d ; ", items[i->type].getIdentifiedName(), i->beatitude, i->count, i->buyValue(0)); } { int cards = 0; for ( node_t* k = v[0]->getStats()->inventory.first; k; k = k->next ) { Item* i = (Item*)k->element; cards += i->type == SPELLBOOK_9 && i->beatitude == 2 && ModClasses::relicIcon(i) && i->buyValue(0) > 1000; } check(cards == 1, "il vend le livre Meteor Card, beni +2"); } check(n == 24 && known == 9 && many >= 12 && !zero, "un etal varie, en plusieurs exemplaires", f("%d objets, %d du mod, %d en plusieurs ; ", n, known, many) + text); me()->x = v[0]->x; me()->y = v[0]->y + 22; me()->yaw = NORTH; me()->pitch = 0; TileEntityList.updateEntity(*me()); });
		safeWait(30); shot("maison_marchand_1");
		once([]() { auto v = housed(SHOPKEEPER); me()->x = v[0]->x + 30; me()->y = v[0]->y + 34; me()->yaw = atan2(-34, -30); });
		safeWait(10); shot("maison_marchand_2");
		once([]() { auto v = housed(SHOPKEEPER); me()->x = v[0]->x; me()->y = v[0]->y + 20; me()->yaw = NORTH; st()->GOLD = 500; });
		safeWait(10); useHeld(8);
		step([]() { keepAlive(); return players[0]->shopGUI.bOpen || elapsed() > 200; });
		safeWait(50); shot("maison_boutique");
		once([]() {
			card = nullptr; for ( node_t* k = shopInv[0] ? shopInv[0]->first : nullptr; k; k = k->next ) { Item* i = (Item*)k->element; if ( ModClasses::isCardAmulet(i) ) { card = i; } }
			bool all = false; price = card ? card->buyValue(0) : 0;
			check(card && !buyItemFromShop(0, card, all) && st()->GOLD == 500, "trop cher pour 500 pieces", f("%d", price));
			st()->GOLD = gold = 20000; check(card && buyItemFromShop(0, card, all) && st()->GOLD == gold - price && price > 2500, "il achete l'amulette", f("%d puis %d, prix %d", gold, st()->GOLD, price));
		});
		safeWait(30); shot("maison_boutique_achat");
		once([]() { players[0]->closeAllGUIs(CLOSEGUI_ENABLE_SHOOTMODE, CLOSEGUI_CLOSE_ALL); card = nullptr; for ( int k = 0; Item* x = find(AMULET_WATERBREATHING, k); ++k ) { if ( ModClasses::isCardAmulet(x) ) { card = x; } } check(card != nullptr, "elle est dans son sac"); if ( card ) { card->beatitude = 0; } players[0]->openStatusScreen(GUI_MODE_INVENTORY, INVENTORY_MODE_ITEM); });
		safeWait(40);
		hoverBag(AMULET_WATERBREATHING, "amulette_identifiee");
		once([]() { players[0]->inventoryUI.itemTooltipDisplay.expanded = true; });
		hoverBag(AMULET_WATERBREATHING, "amulette_details");
		once([]() { card->beatitude = 2; });
		hoverBag(AMULET_WATERBREATHING, "amulette_benie");
		once([]() { card->beatitude = 0; card->identified = false; });
		hoverBag(AMULET_WATERBREATHING, "amulette_inconnue");
		once([]() { card->identified = true; players[0]->closeAllGUIs(CLOSEGUI_ENABLE_SHOOTMODE, CLOSEGUI_CLOSE_ALL); });
		safeWait(20);
		once([]() { // +1 : un point, +2 : deux ; l'une donne l'Intelligence, l'autre la Dexterite
			st()->GOLD = 0; st()->amulet = nullptr; me()->setEffect(EFF_SLOW, false, 0, false); const int mind = statGetINT(st(), me()), quick = statGetDEX(st(), me()); const Uint32 kept = card->appearance; std::string seen; bool good = true; st()->amulet = card;
			for ( int which = 0; which < 2; ++which ) { card->appearance = ModClasses::testRelic(AMULET_WATERBREATHING) + which; for ( int bless : { -2, 0, 1, 2, 3, 4 } ) { card->beatitude = bless; const int i = statGetINT(st(), me()) - mind, d = statGetDEX(st(), me()) - quick; seen += f("%+d : %+d %+d ; ", bless, i, d); good = good && (which ? d : i) == bless && (which ? i : d) == 0; } }
			check(good, "l'amulette donne INT ou DEX selon sa benediction", seen); card->beatitude = 0; card->appearance = kept; st()->amulet = nullptr;
		});
		// ses critiques : le vrai coup de melee, charge a fond ou non
		once([]() {
			Entity* e = spawn(GOBLIN, (long)me()->x, (long)me()->y + 14); foe = e ? e->getUID() : 0; if ( !e ) { check(false, "une cible"); return; }
			e->setEffect(EFF_PARALYZED, true, 5000, false); Stat* s = e->getStats(); for ( Item** one : { &s->helmet, &s->breastplate, &s->gloves, &s->shoes, &s->shield, &s->cloak, &s->ring, &s->amulet, &s->mask } ) { *one = nullptr; } s->CON = 0;
			me()->yaw = SOUTH; const int kept = st()->STR; st()->STR = 40;
			const auto mean = [&](Item* worn, int draw, bool full, int hits = 60) { st()->amulet = worn; ModClasses::testDraw = draw; double sum = 0; for ( int i = 0; i < hits; ++i ) { s->MAXHP = s->HP = 30000; ++ticks; if ( st()->weapon ) { st()->weapon->status = EXCELLENT; } me()->attack(1, full ? Stat::getMaxAttackCharge(st()) : 0, e); sum += 30000 - s->HP; } ModClasses::testDraw = 0; return sum / hits; };
			const double weak = mean(nullptr, 0, false), weak2 = mean(card, 150, false), before = mean(nullptr, 0, true, 150), best = mean(card, 150, true), worst = mean(card, 50, true), any = mean(card, 0, true, 300), after = mean(nullptr, 0, true, 150), usual = (before + after) / 2; st()->amulet = card;
			text = f("ordinaire %.0f, avec elle %.0f ; critique %.0f (%.0f puis %.0f) ; +50 %% : %.0f, -50 %% : %.0f, au hasard %.0f", weak, weak2, usual, before, after, best, worst, any);
			check(usual > weak * 1.3 && fabs(weak2 / weak - 1) < 0.12 && fabs(best / usual - 1.5) < 0.15 && fabs(worst / usual - 0.5) < 0.12 && fabs(any / usual - 1.0) < 0.15, "les critiques vont de -50 % a +50 %, les autres coups ne changent pas", text);
			int low = 999, high = -999; double sum = 0; for ( int i = 0; i < 3000; ++i ) { ++ticks; const int d = ModClasses::meleeCritical(me(), e, 1000, 500); low = std::min(low, d); high = std::max(high, d); sum += d; }
			card->beatitude = -1; int cursed_ = 0; for ( int i = 0; i < 500; ++i ) { ++ticks; cursed_ = std::max(cursed_, ModClasses::meleeCritical(me(), e, 1000, 500)); }
			card->beatitude = 2; double good = 0; for ( int i = 0; i < 3000; ++i ) { ++ticks; good += ModClasses::meleeCritical(me(), e, 1000, 500); } card->beatitude = 0;
			check(low >= 500 && low < 520 && high > 1490 && high <= 1500 && fabs(sum / 3000 - 1000) < 20 && cursed_ <= 1000 && good / 3000 > 1060, "tirage regulier ; maudite, jamais au-dessus ; benie, un peu mieux", f("de %d a %d, moyenne %.0f ; maudite au plus %d ; +2 : %.0f", low, high, sum / 3000, cursed_, good / 3000));
			st()->STR = kept; st()->amulet = card; ++ticks; ModClasses::testDraw = 142; me()->attack(1, Stat::getMaxAttackCharge(st()), e); ModClasses::testDraw = 0;
		});
		wait(12); shot("amulette_critique");
		once([]() { if ( Entity* e = uidToEntity(foe) ) { e->getStats()->HP = 0; } st()->amulet = nullptr; });
		standAt(25.6, 5.5, EAST); safeWait(40);
		useHeld(70);
		step([]() { return (!ModClasses::inCardHouse() && currentlevel == 24 && me()) || elapsed() > 600; });
		once([]() { check(!ModClasses::inCardHouse() && currentlevel == 24, "sortir de l'etage 23 mene au 24", f("%s, etage %d", map.name, currentlevel)); });
	}
	int crowd() { int n = 0; for ( node_t* k = map.creatures->first; k; k = k->next ) { Entity* e = (Entity*)k->element; n += e->behavior == &actMonster && e->getStats() && e->getStats()->HP > 0 && e->y < 160 && !ModClasses::houseBoss(e->getStats()->type); } return n; }
	void scenarioMaison12() // son bouclier, ses vagues, les degats doubles
	{
		static int before; static Uint32 heart, shot_; static std::string kinds;
		clearFloor();
		once([]() { setDeck({ S_ + 3 }); });
		intoHouse(5);
		once([]() { for ( int s = 0; s < 4; ++s ) { for ( Entity* e : guardsOf(s) ) { e->getStats()->HP = 0; } } });
		toTheDealer();
		step([]() { keepAlive(); st()->HP = 5000; return board(7) >= 2 || elapsed() > 500; });
		for ( int wave_ = 0; wave_ < 2; ++wave_ )
		{
			once([=]() { ModClasses::testAct = wave_ ? DO_DEAL : 0; Stat* s = theDealer()->getStats(); s->HP = s->MAXHP * (wave_ ? 36 : 74) / 100; if ( wave_ ) { ModClasses::testAct = 0; } });
			step([]() { keepAlive(); st()->HP = 5000; return (theDealer()->monsterSpecialState & 15) == 7 || elapsed() > 600; });
			once([=]() { check((theDealer()->monsterSpecialState & 15) == 7, wave_ ? "la seconde vague vient" : "aux trois quarts, il leve son bouclier"); });
			safeWait(55);
			shot(f("dealer_vague_%d", wave_ + 1));
			once([=]() { kinds = ""; for ( node_t* k = map.creatures->first; k; k = k->next ) { Entity* e = (Entity*)k->element; if ( e->behavior == &actMonster && e->y < 160 && !ModClasses::houseBoss(e->getStats()->type) ) { kinds += f("%s ", getMonsterLocalizedName(e->getStats()->type).c_str()); } }
				check(crowd() >= 3, "des monstres se battent pour lui", f("%d : %s", crowd(), kinds.c_str()));
				before = theDealer()->getStats()->HP; theDealer()->modHP(-50); check(theDealer()->getStats()->HP == before, "derriere son bouclier, rien ne le touche");
				me()->x = 256; me()->y = 7 * 16; me()->yaw = NORTH; });
			once([]() { Entity* e = newEntity(166, 1, map.entities, nullptr); e->behavior = &actArrow; e->parent = me()->getUID(); e->x = 256; e->y = 78; e->z = -4; e->yaw = NORTH; e->sizex = e->sizey = 1; e->flags[UPDATENEEDED] = e->flags[PASSABLE] = true; e->arrowSpeed = 4; e->arrowPower = 20; shot_ = e->getUID(); });
			safeWait(12);
			once([]() { check(!uidToEntity(shot_), "une fleche s'arrete sur le bouclier"); before = crowd(); for ( node_t* k = map.creatures->first; k; k = k->next ) { Entity* e = (Entity*)k->element; if ( e->behavior == &actMonster && e->y < 160 && e->getStats() && !ModClasses::houseBoss(e->getStats()->type) ) { e->getStats()->HP = 0; } } });
			safeWait(20);
			once([]() { check((theDealer()->monsterSpecialState & 15) != 7, "tous tombes : il baisse sa garde", f("pose %d", theDealer()->monsterSpecialState & 15)); ModClasses::testAct = DO_DEAL; before = theDealer()->getStats()->HP; theDealer()->modHP(-20); check(before - theDealer()->getStats()->HP == 20, "de nouveau vulnerable", f("%d", before - theDealer()->getStats()->HP)); });
			if ( wave_ ) { break; }
			once([]() { theDealer()->getStats()->HP = theDealer()->getStats()->MAXHP / 2 - 1; });
			step([]() { keepAlive(); st()->HP = 5000; return housed(MONSTER_UNUSED_8).size() == 3 || elapsed() > 300; });
			safeWait(60);
			once([]() { heart = 0; for ( Entity* e : housed(MONSTER_UNUSED_8) ) { if ( e->sprite == CARD_MODEL + 99 + 1 ) { heart = e->getUID(); } } });
			step([]() { keepAlive(); st()->HP = 5000; return elapsed() > 400; });
			shot("dealer_bouclier");
			once([]() { if ( Entity* e = uidToEntity(heart) ) { e->modHP(-5); } });
			step([]() { keepAlive(); st()->HP = 5000; return (theDealer()->monsterSpecialState & 15) == 6 || elapsed() > 200; });
			once([]() { before = theDealer()->getStats()->HP; theDealer()->modHP(-20); check(before - theDealer()->getStats()->HP == 40, "bouclier brise : degats doubles", f("%d", before - theDealer()->getStats()->HP)); });
			safeWait(5); shot("dealer_bouclier_brise"); safeWait(55);
			once([]() { before = theDealer()->getStats()->HP; theDealer()->modHP(-20); check(before - theDealer()->getStats()->HP == 40, "encore doubles apres 1,2 seconde", f("%d", before - theDealer()->getStats()->HP)); });
			safeWait(25);
			once([]() { before = theDealer()->getStats()->HP; theDealer()->modHP(-20); check(before - theDealer()->getStats()->HP == 30, "apres 1,5 seconde, seulement etourdi", f("%d", before - theDealer()->getStats()->HP)); });
			step([]() { keepAlive(); st()->HP = 5000; return (theDealer()->monsterSpecialState & 15) != 6 || elapsed() > 300; });
		}
	}

	void scenarioMaison13() // un Card Soldier chez les siens : la paix, la riposte s'il frappe, un humain toujours attaque, et le Croupier qui appelle le donjon
	{
		static int before; static Uint32 pal;
		const auto hunters = []() { int n = 0; for ( Entity* e : guardsOf(0) ) { n += e->monsterTarget == me()->getUID(); } return n; };
		clearFloor();
		once([]() { st()->playerRace = RACE_CARD_SOLDIER; st()->stat_appearance = 0; });
		intoHouse(5);
		standAt(5.5, 13.5, WEST);
		once([]() { st()->MAXHP = st()->HP = 5000; Entity* e = guardsOf(0)[0]; check(ModClasses::isCardSoldier(0) && !e->checkEnemy(me()) && !me()->checkEnemy(e) && e->checkFriend(me()) && me()->checkFriend(e), "soldats et Card Soldier sont amis"); check(theDealer()->checkEnemy(me()) && me()->checkEnemy(theDealer()), "le Croupier reste un ennemi"); });
		step([]() { keepAlive(); return elapsed() > 400; });
		once([=]() { check(hunters() == 0 && st()->HP == 5000, "huit secondes au milieu d'eux : aucun coup", f("%d cibles, %d PV", hunters(), st()->HP)); });
		once([]() { players[0]->camera().vang = 0; }); shot("soldat_chez_lui");
		once([]() { Entity* e = spawn(GOBLIN, 6 * 16 + 8, 13 * 16 + 8); pal = e ? e->getUID() : 0; if ( e ) { forceFollower(*me(), *e); e->monsterAllyIndex = 0; e->getStats()->MAXHP = e->getStats()->HP = 3000; before = guardsOf(0)[0]->getStats()->HP; } });
		step([]() { keepAlive(); return elapsed() > 250; });
		once([=]() { Entity* e = uidToEntity(pal); check(e && e->getStats()->HP == 3000 && hunters() == 0, "son compagnon est en paix aussi", f("%d PV", hpOf(pal))); if ( e ) { e->getStats()->HP = 0; } });
		once([]() { Entity* e = guardsOf(0)[0]; e->getStats()->setEffectActive(EFF_TABOO, 1 + MAXPLAYERS); check(e->checkEnemy(me()), "Taboo les brouille"); e->getStats()->clearEffect(EFF_TABOO); });
		once([]() { Entity* e = guardsOf(0)[0]; e->getStats()->MAXHP = e->getStats()->HP = 900; me()->x = e->x + 14; me()->y = e->y; me()->yaw = WEST; TileEntityList.updateEntity(*me()); before = 900; });
		wait(3);
		once([]() { hit.entity = nullptr; me()->attack(1, 99, guardsOf(0)[0]); });
		step([=]() { keepAlive(); return hunters() > 0 || elapsed() > 100; });
		once([=]() { check(guardsOf(0)[0]->getStats()->HP < 900 && hunters() > 0, "frappes, ils ripostent", f("%d PV, %d cibles", guardsOf(0)[0]->getStats()->HP, hunters())); });
		once([]() { for ( int s = 0; s < 4; ++s ) { for ( Entity* e : guardsOf(s) ) { e->getStats()->HP = 0; } } });
		toTheDealer();
		step([]() { keepAlive(); st()->HP = 5000; return board(7) >= 2 || elapsed() > 500; });
		once([]() { Stat* s = theDealer()->getStats(); s->HP = s->MAXHP * 74 / 100; });
		step([]() { keepAlive(); st()->HP = 5000; return (theDealer()->monsterSpecialState & 15) == 7 || elapsed() > 600; });
		safeWait(55);
		once([]() { std::string kinds; int angry = 0; for ( node_t* k = map.creatures->first; k; k = k->next ) { Entity* e = (Entity*)k->element; if ( e->behavior == &actMonster && e->y < 160 && !ModClasses::houseBoss(e->getStats()->type) ) { kinds += f("%s ", getMonsterLocalizedName(e->getStats()->type).c_str()); angry += e->checkEnemy(me()); } }
			check(angry >= 3 && housed(MONSTER_UNUSED_6).empty(), "contre l'un des siens, le Croupier appelle le donjon", f("%d : %s", angry, kinds.c_str())); });
	}

	struct View { const char* name; real_t x, y, yaw, tilt; };
	static real_t WINGS_ROW(int suit) { return suit % 2 ? 20.0 : 14.0; }
	void scenarioMaison14() // la visite : les memes yeux aux memes endroits, avant et apres chaque changement de la carte
	{
		static real_t eye = 0;
		struct Post { Uint32 who; real_t x, y; };
		static std::vector<Post> posts[4]; static std::vector<Uint32> out;
		clearFloor();
		once([]() { setDeck({ S_ + 3 }, { { SPELL_FORCEBOLT, { S_ + 4, H_ + 4 } } }); });
		intoHouse(5);
		once([]() { for ( int s = 0; s < 4; ++s ) { posts[s].clear(); std::string at; for ( Entity* e : guardsOf(s) ) { posts[s].push_back({ e->getUID(), e->x, e->y }); at += f("%.1f,%.1f ", e->x / 16, e->y / 16); } say("      gardes %d : %s", s, at.c_str()); } });
		safeWait(40);
		once([]() { eye = players[0]->camera().z; say("      yeux a %.2f, champ %.0f", eye, (double)::fov); me()->x = 19.4 * 16; me()->y = 30.3 * 16; TileEntityList.updateEntity(*me()); });
		static const View VIEWS[] = {
			{ "01_entree", 16, 29.2, NORTH, 0 }, { "02_seuil", 16, 23.6, NORTH, 0 }, { "03_galerie_du_sud", 16, 20.8, NORTH, 0 }, { "04_galerie_du_nord", 16, 11.5, SOUTH, 0 }, { "05_galerie_vers_ouest", 18.6, 16.8, WEST, 0 }, { "06_galerie_vers_est", 13.4, 16.8, EAST, 0 },
			{ "07_porte_piques", 13.3, 14, WEST, 0 }, { "08_porte_coeurs", 13.3, 20, WEST, 0 }, { "09_porte_trefles", 18.7, 14, EAST, 0 }, { "10_porte_carreaux", 18.7, 20, EAST, 0 },
			{ "11_piques", 8.7, 14, WEST, 0 }, { "12_coeurs", 8.7, 20, WEST, 0 }, { "13_trefles", 23.3, 14, EAST, 0 }, { "14_carreaux", 23.3, 20, EAST, 0 },
			{ "15_piques_du_fond", 2.6, 13.6, EAST, 0 }, { "16_coeurs_du_fond", 3.2, 21.4, -0.3, 0 }, { "17_trefles_du_fond", 29.4, 13.6, WEST, 0 }, { "18_carreaux_du_fond", 28.6, 21.4, PI + 0.3, 0 },
			{ "19_tripot", 16, 9.4, NORTH, 0 }, { "20_tripot_du_croupier", 16, 3.3, SOUTH, 0 }, { "21_tripot_de_biais", 6.2, 8.6, -0.5, 0 },
			{ "22_chambre_ouest", 4.5, 25.4, SOUTH, 0 }, { "23_chambre_est", 27.5, 25.4, SOUTH, 0 }, { "24_chambre_du_croupier", 3.4, 1.8, SOUTH + 0.25, 0 },
			{ "25_entree_vers_la_sortie", 16, 24.2, SOUTH, 0 }, { "26_contre_allee_du_jardin", 23.3, 11.5, 0.05, 0 }, { "27_bas_cote_des_piques", 1.6, 11.9, 0.35, 0 }, { "28_divans", 5.5, 22.6, NORTH, 0 }, { "29_dans_le_passage", 11.3, 14, WEST, 0 },
			{ "30_sortie_du_prix", 21.5, 5.6, EAST, 0 }, { "31_galerie_coin", 13.6, 13.6, -2.5, 0 }, { "32_galerie_table", 13.3, 18.9, -2.3, 0.12 }, { "37_table_de_cartes", 18.6, 15.3, 0.75, 0.16 }, { "33_grand_trefle", 27.2, 14, EAST, 0 }, { "34_grand_pique", 4.6, 14, WEST, 0 } };
		static const auto look = [](const View& v) {
			step([v]() {
				nohud = true; me()->skill[3] = 1; st()->HP = st()->MAXHP; st()->HUNGER = 900; UIToastNotificationManager.term(true);
				auto& cam = players[0]->camera(); cam.x = v.x; cam.y = v.y; cam.z = eye; cam.ang = v.yaw; cam.vang = v.tilt; return elapsed() > 70; // la lumiere du jeu s'installe peu a peu
			});
			shot(std::string("visite_") + v.name);
		};
		for ( const View& v : VIEWS ) { look(v); }
		once([]() { nohud = false; me()->skill[3] = 0; for ( int x = 0; x < (int)map.width; ++x ) { for ( int y = 0; y < (int)map.height; ++y ) { minimap[y][x] = map.tiles[OBSTACLELAYER + y * MAPLAYERS + x * MAPLAYERS * map.height] ? 2 : 1; } } });
		safeWait(200); // les messages d'arrivee s'effacent
		shot("visite_plan");
		once([]() { passagesFree(); });
		// chaque garde, remis a son poste, sort de sa salle par ses propres moyens
		for ( int s = 0; s < 4; ++s )
		{
			once([=]() {
				out.clear(); st()->MAXHP = st()->HP = 5000;
				me()->x = (s < 2 ? 12.4 : 19.6) * 16; me()->y = WINGS_ROW(s) * 16; me()->yaw = s < 2 ? WEST : EAST; TileEntityList.updateEntity(*me());
				for ( const Post& one : posts[s] ) { if ( Entity* e = uidToEntity(one.who) ) { e->x = one.x; e->y = one.y; TileEntityList.updateEntity(*e); e->getStats()->MAXHP = e->getStats()->HP = 5000; } }
			});
			step([=]() {
				keepAlive(); st()->HP = 5000; me()->x = (s < 2 ? 12.4 : 19.6) * 16; me()->y = WINGS_ROW(s) * 16;
				for ( const Post& one : posts[s] )
				{
					Entity* e = uidToEntity(one.who); if ( !e || std::find(out.begin(), out.end(), one.who) != out.end() ) { continue; }
					if ( elapsed() % 50 == 2 ) { e->monsterAcquireAttackTarget(*me(), MONSTER_STATE_PATH); }
					if ( s < 2 ? e->x > 9.6 * 16 : e->x < 22.4 * 16 ) { out.push_back(one.who); e->x = one.x; e->y = one.y; TileEntityList.updateEntity(*e); e->getStats()->HP = 0; } // il laisse la place aux autres
				}
				return out.size() >= posts[s].size() || elapsed() > 1500;
			});
			once([=]() { std::string stuck; for ( const Post& one : posts[s] ) { Entity* e = uidToEntity(one.who); if ( e && std::find(out.begin(), out.end(), one.who) == out.end() ) { stuck += f("poste %.1f,%.1f reste en %.1f,%.1f ; ", one.x / 16, one.y / 16, e->x / 16, e->y / 16); } } check(posts[s].size() == 4 && out.size() == 4, f("salle %d : ses quatre gardes sortent jusqu'au passage", s).c_str(), f("%d, %s", (int)out.size(), stuck.c_str())); for ( Entity* e : guardsOf(s) ) { e->getStats()->HP = 0; } });
			safeWait(60);
			if ( s == 0 ) { once([]() { me()->x = 19.4 * 16; me()->y = 30.3 * 16; TileEntityList.updateEntity(*me()); check((board(6) & 1) == 1, "les piques sont perdus", f("masque %d", board(6))); }); look({ "35_pique_eteint", 13.3, 14, WEST, 0 }); look({ "36_salle_eteinte", 8.7, 14, WEST, 0 }); once([]() { nohud = false; me()->skill[3] = 0; }); }
		}
	}
	void scenarioMaison15() // ce que coute la carte : les images par seconde, un court instant sans limite, sur un etage du jeu puis dans la Maison
	{
		static real_t eye = 0, px = 0, py = 0; static Uint32 kept = 60, from = 0, since = 0; static std::vector<double> plain, house;
		static const auto measure = [](const char* name, real_t x, real_t y, real_t yaw, std::vector<double>* into) {
			once([]() { from = 0; kept = fpsLimit; });
			step([=]() {
				nohud = true; me()->skill[3] = 1; st()->HP = st()->MAXHP; st()->HUNGER = 900;
				auto& cam = players[0]->camera(); cam.x = x ? x : px; cam.y = y ? y : py; cam.z = eye; cam.ang = yaw; cam.vang = 0;
				if ( elapsed() < 50 ) { return false; }
				fpsLimit = 1000;
				if ( elapsed() < 60 ) { return false; }
				if ( !from ) { from = cycles; since = SDL_GetTicks(); return false; }
				const Uint32 spent = SDL_GetTicks() - since;
				if ( spent < 1000 ) { return false; }
				into->push_back((double)spent / std::max(1u, cycles - from)); say("      %s : %.2f ms par image", name, into->back()); fpsLimit = kept; return true;
			});
		};
		clearFloor();
		once([]() { plain.clear(); house.clear(); eye = players[0]->camera().z; px = players[0]->camera().x; py = players[0]->camera().y; say("      etage %d, %s", currentlevel, map.name); });
		for ( int i = 0; i < 4; ++i ) { measure("etage du jeu", 0, 0, i * PI / 2, &plain); }
		once([]() { me()->skill[3] = 0; nohud = false; });
		intoHouse(5);
		safeWait(40);
		once([]() { me()->x = 19.4 * 16; me()->y = 30.3 * 16; TileEntityList.updateEntity(*me()); });
		measure("entree", 16, 29.2, NORTH, &house); measure("galerie du sud", 16, 20.8, NORTH, &house); measure("galerie du nord", 16, 11.5, SOUTH, &house); measure("piques", 8.7, 14, WEST, &house); measure("coeurs", 8.7, 20, WEST, &house);
		measure("trefles", 23.3, 14, EAST, &house); measure("carreaux", 23.3, 20, EAST, &house); measure("tripot", 16, 9.4, NORTH, &house); measure("tripot vers la sortie", 16, 3.3, SOUTH, &house); measure("chambre forte", 4.5, 25.4, SOUTH, &house);
		once([]() { me()->skill[3] = 0; nohud = false; const auto mean = [](const std::vector<double>& all) { double sum = 0; for ( double one : all ) { sum += one; } return sum / std::max<size_t>(1, all.size()); }; check(!plain.empty() && !house.empty() && *std::max_element(house.begin(), house.end()) < 1000.0 / 60, "la Maison tient soixante images par seconde", f("etage du jeu %.2f ms, Maison %.2f ms, au pire %.2f ms", mean(plain), mean(house), *std::max_element(house.begin(), house.end()))); });
	}
	void scenarioMaison16() // la sortie du prix : il prend sa carte des que la fenetre s'ouvre, puis s'en va par l'est du tripot
	{
		clearFloor();
		once([]() { setDeck({ S_ + 3 }, { { SPELL_FORCEBOLT, { S_ + 4, H_ + 4 } } }); });
		intoHouse(5);
		once([]() { ModClasses::testAct = DO_DEAL; for ( Entity* e : guardsOf(0) ) { e->getStats()->HP = 0; } });
		safeWait(20);
		toTheDealer();
		once([]() { theDealer()->getStats()->HP = theDealer()->getStats()->MAXHP / 2 - 1; });
		step([]() { keepAlive(); st()->HP = 5000; return housed(MONSTER_UNUSED_8).size() == 3 || elapsed() > 300; });
		safeWait(420);
		once([]() { for ( Entity* e : housed(MONSTER_UNUSED_8) ) { e->modHP(-5); break; } });
		safeWait(80);
		once([]() { theDealer()->setHP(0); });
		safeWait(40);
		once([]() { Entity* d = cardDoor(2); check(!theDealer() && board(7) == 3 && d && d->skill[1] == 1 && !d->flags[INVISIBLE], "vaincu : la sortie de l'est s'ouvre", f("etape %d", board(7))); });
		step([]() { return offerFrame() || elapsed() > 800; });
		wait(20);
		clickOffer(300, 90); clickOffer(300, 308); wait(20);
		once([]() { check(!offerFrame() && lastingCount(deckNow()) == 1, "il prend sa carte permanente", f("%d, %s", lastingCount(deckNow()), st()->attributes["mod_house"].c_str())); });
		standAt(25.6, 5.5, EAST); wait(40); shot("maison_sortie_est"); why(2);
		useHeld(70);
		step([]() { return (!ModClasses::inCardHouse() && currentlevel == 6 && me()) || elapsed() > 500; });
		once([]() { check(currentlevel == 6 && !ModClasses::inCardHouse() && st()->attributes["mod_house"] == "0 0", "la sortie du prix mene a l'etage suivant", f("%s, etage %d, %s", map.name, currentlevel, st()->attributes["mod_house"].c_str())); });
	}
	void scenarioMaison17() // les cordes de velours de l'entree : attachees aux deux poteaux, sous tous les angles ; un poteau casse les fait tomber
	{
		static const int POST = CARD_MODEL + 140, ROPE = POST + 1;
		static real_t eye = 0;
		static const auto named = [](int sprite) { std::vector<Entity*> v; for ( node_t* n = map.entities->first; n; n = n->next ) { Entity* e = (Entity*)n->element; if ( e->sprite == sprite ) { v.push_back(e); } } return v; };
		static const auto look = [](const View& v) {
			step([v]() {
				nohud = true; me()->skill[3] = 1; st()->HP = st()->MAXHP; st()->HUNGER = 900; UIToastNotificationManager.term(true);
				auto& cam = players[0]->camera(); cam.x = v.x; cam.y = v.y; cam.z = eye; cam.ang = v.yaw; cam.vang = v.tilt; return elapsed() > 70;
			});
			shot(std::string("corde_") + v.name);
		};
		clearFloor(); intoHouse(5); safeWait(40);
		once([]() {
			eye = players[0]->camera().z; me()->x = 19.4 * 16; me()->y = 30.3 * 16; TileEntityList.updateEntity(*me());
			const auto posts = named(POST), ropes = named(ROPE); check(posts.size() == 4 && ropes.size() == 2, "quatre poteaux, deux cordes", f("%d, %d", (int)posts.size(), (int)ropes.size()));
			for ( Entity* r : ropes )
			{
				const real_t half = models[r->sprite]->sizey / 4.0; // une case : une demi-unite
				for ( int end = -1; end <= 1; end += 2 )
				{
					real_t best = 999; for ( Entity* p : posts ) { if ( fabs(p->yaw - r->yaw) < 0.01 ) { best = std::min(best, (real_t)hypot(p->x - r->x - half * end * -sin(r->yaw), p->y - r->y - half * end * cos(r->yaw))); } }
					check(best < 0.3 && !r->flags[INVISIBLE], "le bout de la corde est dans l'axe de son poteau", f("ecart %.2f unite", best));
				}
			}
			passagesFree();
		});
		static const View VIEWS[] = { { "1_face_ouest", 16.9, 24.7, WEST, 0.12 }, { "2_face_est", 15.1, 24.7, EAST, 0.12 }, { "3_biais", 15.8, 26.2, -2.35, 0.2 }, { "4_cote", 14.7, 27.4, NORTH, 0.1 }, { "5_dos", 13.1, 23.6, 0.65, 0.2 }, { "6_de_pres_nord", 15.5, 24.0, -2.7, 0.3 }, { "7_de_pres_sud", 15.5, 25.4, 2.7, 0.3 }, { "8_est_biais", 16.2, 26.2, -0.79, 0.2 }, { "9_est_cote", 17.3, 27.4, NORTH, 0.1 } };
		for ( const View& v : VIEWS ) { look(v); }
		once([]() { for ( Entity* p : named(POST) ) { if ( p->x < 256 && p->y < 24.7 * 16 ) { p->colliderCurrentHP = 0; } } });
		look({ "a_poteau_casse", 16.9, 24.7, WEST, 0.12 });
		once([]() { const auto ropes = named(ROPE); int hidden = 0; for ( Entity* r : ropes ) { hidden += r->flags[INVISIBLE]; check(r->flags[INVISIBLE] == (r->x < 256), "seule la corde du poteau casse tombe", f("%d poteaux", (int)named(POST).size())); } check(hidden == 1 && named(POST).size() == 3, "un poteau de moins, une corde de moins", f("%d", hidden)); nohud = false; me()->skill[3] = 0; });
	}
	void scenarioMaison() { if ( duoNumber() == 17 ) { scenarioMaison17(); return; } if ( duoNumber() == 16 ) { scenarioMaison16(); return; } if ( duoNumber() == 15 ) { scenarioMaison15(); return; } if ( duoNumber() == 14 ) { scenarioMaison14(); return; } if ( duoNumber() == 12 ) { scenarioMaison12(); return; } if ( duoNumber() == 13 ) { scenarioMaison13(); return; }  const int n = duoNumber(); n == 2 || n == 10 ? scenarioMaison2() : n == 3 ? scenarioMaison3() : n == 4 ? scenarioMaison4() : n == 5 ? scenarioMaison5() : n == 6 ? scenarioMaison6() : n == 7 ? scenarioMaison7() : n == 8 ? scenarioMaison8() : n == 9 ? scenarioMaison9() : n == 11 ? scenarioMaison11() : scenarioMaison1(); }

	std::string listed(const std::vector<int>& v);
	void scenarioMaison5() // sauvegarder dans la Maison, quitter, reprendre depuis le menu
	{
		static std::string kept; static Uint32 seen;
		clearFloor();
		once([]() { setDeck({ S_ + 3 }, { { SPELL_FORCEBOLT, { S_ + 4, H_ + 4 } } }); });
		intoHouse(5);
		once([]() { kept = deckNow(); const int res = saveGame(); say("      sauvegarde : %d, numero %d, %s", res, savegameCurrentFileIndex, st()->attributes["mod_house"].c_str()); pauseGame(2, 0); });
		wait(30);
		once([]() { MainMenu::beginFade(MainMenu::FadeDestination::RootMainMenu); });
		step([]() { return (intro && MainMenu::main_menu_frame && !ModClasses::inCardHouse()) || elapsed() > 900; });
		wait(120);
		once([]() { int doors = 0; for ( node_t* n = map.entities->first; n; n = n->next ) { doors += ((Entity*)n->element)->behavior == &ModClasses::actCardDoor; } check(intro && !doors, "au menu : aucune porte", map.name); inputs.getVirtualMouse(0)->draw_cursor = false; seen = ticks; });
		once([]() { if ( !findDeep(MainMenu::main_menu_frame, "Play Game") ) { if ( Button* b = findDeep(MainMenu::main_menu_frame, "button") ) { b->activate(); } } });
		click("Play Game"); wait(40); click("continue"); wait(40);
		step([]() { static bool done; Button* b = findDeep(MainMenu::main_menu_frame, f("savegame%d", savegameCurrentFileIndex).c_str()); if ( elapsed() < 5 ) { done = false; } if ( b && !done && elapsed() > 25 ) { inputs.getVirtualMouse(0)->draw_cursor = false; b->activate(); done = true; } return done || elapsed() > 300; });
		wait(40);
		once([]() { std::string b; listButtons(MainMenu::main_menu_frame, b); say("      %s", b.c_str()); });
		for ( const char* yes : { "yes", "okay", "confirm" } ) { once([=]() { if ( Button* b = findDeep(MainMenu::main_menu_frame, yes) ) { say("      reponse %s", yes); b->activate(); } }); }
		wait(90);
		once([]() { std::string b; listButtons(MainMenu::main_menu_frame, b); say("      apres la reponse : intro %d, fondu %d, %s", intro, fadeout, b.c_str()); Input::keys[SDLK_SPACE] = true; });
		wait(6);
		once([]() { Input::keys[SDLK_SPACE] = false; });
		wait(40);
		once([]() { std::string b; listButtons(MainMenu::main_menu_frame, b); say("      salon : %s", b.c_str()); for ( const char* go : { "ready", "Ready", "start" } ) { if ( Button* one = findDeep(MainMenu::main_menu_frame, go) ) { say("      %s", go); one->activate(); break; } } });
		once([]() { seen = 0; });
		step([]() { return (!intro && me() && ModClasses::inCardHouse() && me()->ticks > 60) || ++seen > 3000; }); // le temps repart de zero avec la partie
		once([]() { check(!intro && me() && ModClasses::inCardHouse() && currentlevel == 5 && theDealer() && guardsOf(1).size() == 4, "partie reprise au menu : il revient dans la Maison", f("%s, etage %d", map.name, currentlevel)); check(me() && deckNow().substr(0, 15) == kept.substr(0, 15), "avec le meme paquet", me() ? deckNow() + " / " + kept : ""); });
		shot("maison_reprise");
	}

	// ----- l'hote est Sanctificateur, l'invite Cardsharp : ses cartes, la porte, la Maison, le Croupier, la carte permanente
	int deckCountOf(int player) { const Uint64 all = strtoull(stats[player]->attributes["mod_cards"].substr(0, 13).c_str(), nullptr, 16); int n = 0; for ( int i = 0; i < 52; ++i ) { n += all >> i & 1; } return n; }
	std::vector<int> deckSum(int player) { int a = 7, b = 0; for ( char c : stats[player]->attributes["mod_cards"] ) { a = (a * 31 + (Uint8)c) % 1000003; ++b; } return { a, b }; }
	int cardsOver(Entity* body) { int n = 0; for ( node_t* k = map.entities->first; body && k; k = k->next ) { Entity* e = (Entity*)k->element; n += e->sprite >= CARD_MODEL && e->sprite < CARD_MODEL + 52 && !e->flags[INVISIBLE] && hypot(e->x - body->x, e->y - body->y) < 20 && e->z < body->z; } return n; }
	void bothAlive() { for ( int i = 0; i < 2; ++i ) { if ( stats[i] ) { stats[i]->MAXHP = stats[i]->HP = 5000; stats[i]->HUNGER = 900; } } }
	std::vector<int> houseUids() { std::vector<int> v; for ( int type : { (int)MONSTER_UNUSED_6, (int)MONSTER_UNUSED_7 } ) { long sum = 0; int n = 0; for ( node_t* k = map.entities->first; k; k = k->next ) { Entity* e = (Entity*)k->element; if ( e->behavior == &actMonster && ModClasses::houseMonster(e->sprite) == type ) { ++n; sum += e->getUID(); } } v.push_back(n); v.push_back((int)(sum % 1000003)); } Entity* a = cardDoor(1); Entity* b = cardDoor(2); v.push_back(a ? a->getUID() : 0); v.push_back(b ? b->getUID() : 0); return v; }
	std::string listed(const std::vector<int>& v) { std::string s; for ( int x : v ) { s += f("%d ", x); } return s; }
	void hostAt(real_t x, real_t y, real_t yaw) { standAt(x, y, yaw); }
	void guestTo(int x, int y) { once([=]() { if ( guest() ) { auto& flag = map.flags[MAP_FLAG_GENBYTES3]; const auto kept = flag; flag = 0; guest()->teleport(x, y); flag = kept; } }); }
	void face(real_t yaw, int t = 25) { step([=]() { me()->yaw = yaw; me()->pitch = 0; return elapsed() > (Uint32)t; }); }

	void faceDoor(int t) { step([=]() { if ( Entity* d = floorDoor() ) { me()->yaw = d->yaw + PI; me()->pitch = 0; } return elapsed() > (Uint32)t; }); }

	const int HOUSE_MERCHANT = CARD_MODEL + 149;
	std::vector<int> shopPrices(int player) { std::vector<int> v; list_t* in = shopInv[player]; if ( multiplayer == SERVER ) { auto e = housed(SHOPKEEPER); in = e.empty() ? nullptr : &e[0]->getStats()->inventory; } for ( node_t* n = in ? in->first : nullptr; n; n = n->next ) { v.push_back(((Item*)n->element)->buyValue(player)); } return v; }
	void scenarioHost8()
	{
		static Uint32 prey; static int before, mana; static real_t arrivedX, arrivedY;
		once([]() { ModClasses::testDoor = 2; });
		openHost();
		chooseClass("sanctifier");
		waitGame();
		placeGuest("place");
		await("jeu");
		once([]() { check(client_classes[1] == CLASS_CARDSHARP && heard == deckSum(1), "l'hote et l'invite ont le meme paquet", stats[1]->attributes["mod_cards"]); });
		tell("pioche");
		await("pioche_faite");
		once([]() { check(cardsOver(guest()) > 0, "l'hote voit ses cartes piochees flotter", f("%d", cardsOver(guest()))); });
		shot("duo_cartes_hote");
		once([]() { stats[1]->attributes["mod_cards"] = deckAs({ S_ + 4, H_ + 4, D_ + 9 }); });
		tell("table");
		await("table_faite");
		once([]() { check(heard == deckSum(1) && stats[1]->attributes["mod_cards"].find(f(";%03x", SPELL_CARD_THROW)) != std::string::npos, "la main posee par l'invite arrive chez l'hote", stats[1]->attributes["mod_cards"]); });
		newDummy(&prey, 3, false, 3000);
		once([]() { stats[1]->MP = stats[1]->MAXMP = 60; before = hpOf(prey); });
		tell("sort");
		step([]() { Entity* e = uidToEntity(prey); return (e && e->flags[BURNING]) || elapsed() > 600; });
		once([]() { Entity* e = uidToEntity(prey); mana = 60 - stats[1]->MP; check(hpOf(prey) < before && e && e->flags[BURNING] && mana > 0, "Card Throw avec une paire : touche et met le feu", f("%d degats, %d PM", before - hpOf(prey), mana)); });
		await("sort_fait");
		removeAll();
		// une Quinte royale : une fois, puis d'autres cartes
		once([]() { stats[1]->attributes["mod_cards"] = deckAs({ D_ + 9 }, { { SPELL_CARD_THROW, { H_ + 1, H_ + 13, H_ + 12, H_ + 11 } } }); });
		newDummy(&prey, 3, false, 9000);
		tell("royale");
		await("royale_faite");
		once([]() { const std::string d = stats[1]->attributes["mod_cards"]; int n = 0; const Uint64 all = strtoull(d.substr(0, 13).c_str(), nullptr, 16); for ( int i = 0; i < 52; ++i ) { n += all >> i & 1; }
			check(hpOf(prey) < 9000 && n == 5 && !(all >> (H_ + 13 - 1) & 1) && heard == deckSum(1), "Quinte royale jouee : partie, quatre nouvelles cartes, meme paquet", d); });
		removeAll();
		// cinquieme etage : la porte
		once([]() { ModClasses::testDoor = 1; });
		tell("etage");
		changeFloor(4);
		clearFloor();
		once([]() { arrivedX = me()->x; arrivedY = me()->y; });
		once([]() { bothAlive(); Entity* d = cardDoor(0); check(d && !d->flags[INVISIBLE], "un Cardsharp dans le groupe : la porte est la", d ? f("%.1f %.1f, cap %.2f", d->x / 16, d->y / 16, d->yaw) : ""); frontOfDoor(18); });
		wait(40);
		useHeld(10);
		once([]() { Entity* d = cardDoor(0); check(d && d->skill[1] == 1, "elle s'ouvre a l'hote, qui n'est pas Gambler", messages(3)); stats[1]->attributes["mod_cards"] = deckAs({ D_ + 9 }, { { SPELL_CARD_THROW, { S_ + 4, H_ + 4 } } }); me()->x = arrivedX; me()->y = arrivedY; TileEntityList.updateEntity(*me()); });
		once([]() { Entity* d = cardDoor(0); if ( guest() && d ) { auto& flag = map.flags[MAP_FLAG_GENBYTES3]; const auto kept = flag; flag = 0; guest()->teleport((int)((d->x + 10 * cos(d->yaw)) / 16), (int)((d->y + 10 * sin(d->yaw)) / 16)); flag = kept; } });
		wait(20);
		tell("porte");
		await("porte_ouverte");
		once([]() { Entity* d = cardDoor(0); check(d && d->skill[1] == 1, "elle reste ouverte"); });
		await("seul");
		once([]() { check(!ModClasses::inCardHouse() && !loadnextlevel, "elle attend tout le groupe", messages(3)); frontOfDoor(8, 16); });
		wait(20);
		once([]() { check(!ModClasses::inCardHouse() && !loadnextlevel, "elle attend encore qu'on la passe"); });
		tell("entre");
		step([]() { return (ModClasses::inCardHouse() && guest() && me() && me()->ticks > 100) || elapsed() > 1500; });
		once([]() { check(ModClasses::inCardHouse() && currentlevel == 5 && guest(), "tous deux entrent dans la Maison", f("%s", map.name)); bothAlive(); });
		tell("maison", []() { return houseUids(); });
		await("maison_vue");
		once([]() { bothAlive(); for ( Entity* e : guardsOf(0) ) { e->getStats()->HP = 0; } ModClasses::testAct = DO_DEAL; });
		wait(30);
		// le combat attend le groupe
		hostAt(16, 9, NORTH);
		wait(100);
		once([]() { check(board(7) == 0, "le combat attend l'invite", f("etape %d", board(7))); });
		guestTo(18, 8);
		step([]() { bothAlive(); return board(7) >= 2 || elapsed() > 500; });
		once([]() { check(board(7) == 2, "a deux dans le tripot : il commence", f("etape %d, %d PV", board(7), theDealer() ? theDealer()->getStats()->MAXHP : 0)); });
		wait(90);
		tell("combat");
		step([]() { bothAlive(); return elapsed() > 200; });
		once([]() { ModClasses::testAct = DO_SPADES; before = 0; });
		step([]() { before += 5000 - stats[1]->HP; bothAlive(); return elapsed() > 300; });
		once([]() { check(before > 0, "ses lames blessent aussi l'invite", f("%d PV", before)); before = theDealer()->getStats()->HP; ModClasses::testAct = DO_DEAL; });
		tell("vise", []() { std::vector<int> v; for ( Entity* e : theDealer()->bodyparts ) { v.push_back(e->sprite); } return v; });
		await("vise_fait");
		once([]() { check(theDealer() && theDealer()->getStats()->HP < before, "les cartes de l'invite blessent le Croupier", f("%d puis %d", before, theDealer() ? theDealer()->getStats()->HP : 0)); });
		once([]() { theDealer()->getStats()->HP = theDealer()->getStats()->MAXHP / 2 - 1; });
		step([]() { bothAlive(); return housed(MONSTER_UNUSED_8).size() == 3 || elapsed() > 400; });
		step([]() { bothAlive(); return elapsed() > 60; });
		tell("cartes_montrees");
		step([]() { bothAlive(); return elapsed() > 400; });
		once([]() { for ( Entity* e : housed(MONSTER_UNUSED_8) ) { e->modHP(-5); break; } });
		step([]() { bothAlive(); return elapsed() > 80; });
		once([]() { theDealer()->setHP(0); });
		wait(60);
		once([]() { check(board(7) == 3 && offeredIn(stats[1]->attributes["mod_house"]) == 3, "vaincu : trois cartes proposees a l'invite", stats[1]->attributes["mod_house"]); });
		tell("gagne");
		await("atout_pris", 2500);
		once([]() { const int trumps = lastingCount(stats[1]->attributes["mod_cards"]); check(trumps == 1 && heard == deckSum(1), "sa carte permanente est notee chez l'hote", f("%d", trumps));
			check(!offerFrame() && stats[0]->attributes["mod_house"] == "5 0" && stats[0]->attributes["mod_cards"].empty(), "l'hote, qui n'est pas Gambler, n'a ni table ni carte"); });
		// le croupier marchand : l'invite achete, au prix de la Maison
		step([]() { bothAlive(); return !housed(SHOPKEEPER).empty() || elapsed() > 600; });
		once([]() { stats[1]->GOLD = 20000; stats[1]->MISC_FLAGS[0] = stats[1]->MISC_FLAGS[0]; });
		guestTo(13, 6);
		tell("marchand", []() { return shopPrices(1); });
		await("achete", 2500);
		once([]() { check(stats[1]->GOLD == 20000 - heard[0] && heard[0] > 2000, "l'invite a achete l'amulette : meme prix sur les deux machines", f("%d d'or, prix %d", stats[1]->GOLD, heard[0])); });
		hostAt(25.6, 4.5, EAST);
		guestTo(25, 5);
		wait(30);
		tell("sortie");
		step([]() { return (!ModClasses::inCardHouse() && currentlevel == 6 && guest() && me() && me()->ticks > 60) || elapsed() > 1500; });
		once([]() { check(currentlevel == 6 && !ModClasses::inCardHouse(), "la sortie mene tout le groupe a l'etage 6", f("etage %d", currentlevel)); });
		tell("fin");
		wait(150);
	}
	void scenarioClient8()
	{
		static int before;
		once([]() { ModClasses::testDoor = 2; });
		joinHost();
		chooseClass("cardsharp");
		waitGame();
		takePlace("place");
		wait(60);
		tell("jeu", []() { return deckSum(clientnum); });
		once([]() { check(deckCountOf(clientnum) == 4 && gauge().find("Deck | 4/52") == 0, "l'invite a ses quatre cartes et sa jauge", gauge()); });
		shot("duo_cartes_donne");
		await("pioche");
		wait(150);
		press(SDLK_r);
		wait(20);
		once([]() { check(gauge().find("Drawn ") == 0, "l'invite pioche", gauge()); });
		wait(10); shot("duo_cartes_pioche");
		tell("pioche_faite");
		await("table");
		once([]() { st()->attributes["mod_cards"] = deckAs({ S_ + 4, H_ + 4, D_ + 9 }); });
		openTheTable();
		once([]() { check(cardTable() != nullptr, "sa table s'ouvre"); });
		clickCard(S_ + 4); clickCard(H_ + 4);
		once([]() { check(handOn(SPELL_CARD_THROW) == std::vector<int>({ S_ + 4, H_ + 4 }) && tableWord("hand name") == "Pair", "il pose une paire", tableWord("hand name")); });
		overTable(207, 200, "duo_cartes_table");
		once([]() { Input::keys[SDLK_ESCAPE] = true; }); wait(4); once([]() { Input::keys[SDLK_ESCAPE] = false; }); wait(30);
		tell("table_faite", []() { return deckSum(clientnum); });
		await("sort");
		once([]() { castNowOf(SPELL_CARD_THROW); });
		wait(90);
		shot("duo_cartes_feu");
		tell("sort_fait");
		await("royale");
		once([]() { st()->attributes["mod_cards"] = deckAs({ D_ + 9 }, { { SPELL_CARD_THROW, { H_ + 1, H_ + 13, H_ + 12, H_ + 11 } } }); castNowOf(SPELL_CARD_THROW); });
		wait(14); shot("duo_cartes_royale");
		wait(150);
		once([]() { check(handOn(SPELL_CARD_THROW).size() == 4 && handOn(SPELL_CARD_THROW) != std::vector<int>({ H_ + 1, H_ + 13, H_ + 12, H_ + 11 }), "l'invite voit ses nouvelles cartes", deckNow()); });
		tell("royale_faite", []() { return deckSum(clientnum); });
		once([]() { ModClasses::testDoor = 1; });
		followFloor();
		await("porte");
		faceDoor(40);
		once([]() { Entity* d = cardDoor(0); check(d && !d->flags[INVISIBLE] && d->skill[1] == 1, "l'invite voit la porte ouverte"); });
		shot("duo_porte");
		tell("porte_ouverte");
		faceDoor(20);
		once([]() { Entity* d = cardDoor(0); check(d && players[clientnum]->worldUI.uidForActiveTooltip == d->getUID(), "son invite montre l'entree", d ? ModClasses::cardDoorText(d) : ""); });
		useHeld(30);
		wait(20);
		once([]() { check(!ModClasses::inCardHouse(), "seul, il n'entre pas", messages(2)); });
		tell("seul");
		await("entre");
		faceDoor(10); why(0);
		useHeld(30);
		step([]() { return (ModClasses::inCardHouse() && me() && me()->ticks > 60) || elapsed() > 1500; });
		await("maison");
		wait(30);
		once([]() { check(ModClasses::inCardHouse() && heard == houseUids(), "meme Maison chez l'invite, memes numeros", listed(heard) + " / " + listed(houseUids())); });
		for ( int k = 0; k < 4; ++k ) { once([]() { say("      arrivee : %.1f %.1f, %d ticks, entite %u, camera %.1f %.1f", me()->x / 16, me()->y / 16, me()->ticks, me()->getUID(), cameras[clientnum].x, cameras[clientnum].y); }); shot(f("duo_maison_%d", k)); wait(12); }
		tell("maison_vue");
		await("combat");
		once([]() { check((board(6) & 1) == 1 && board(7) == 2, "l'invite sait la couleur perdue et le combat", f("%d %d", board(6), board(7))); });
		face(atan2(-5.5, -2), 20);
		shot("duo_croupier_1"); face(atan2(-5.5, -2), 40); shot("duo_croupier_2");
		await("vise");
		once([]() { Entity* boss = nullptr; for ( node_t* k = map.entities->first; k; k = k->next ) { Entity* e = (Entity*)k->element; if ( e->behavior == &actMonster && ModClasses::houseMonster(e->sprite) == MONSTER_UNUSED_7 ) { boss = e; } } std::vector<int> parts; if ( boss ) { for ( Entity* e : boss->bodyparts ) { parts.push_back(e->sprite); } } check(boss && parts.size() == heard.size() && parts.size() >= 3 && parts[0] == heard[0], "il voit le Croupier, sa tete et ses mains", listed(heard) + " / " + listed(parts));
			if ( boss ) { me()->yaw = atan2(boss->y - me()->y, boss->x - me()->x); me()->pitch = 0; castSpellInit(me()->getUID(), getSpellFromID(SPELL_CARD_THROW), false, false); } });
		wait(80);
		shot("duo_croupier_3");
		tell("vise_fait");
		await("cartes_montrees");
		once([]() { int n = 0; std::string seen; for ( node_t* k = map.entities->first; k; k = k->next ) { Entity* e = (Entity*)k->element; if ( e->behavior == &actMonster && ModClasses::houseMonster(e->sprite) == MONSTER_UNUSED_8 ) { ++n; seen += f("%d ", e->sprite - CARD_MODEL - 99); } } check(n == 3 && seen.find("1 ") != std::string::npos, "l'invite voit les trois cartes, dont le coeur", seen); });
		face(NORTH, 15); shot("duo_trois_cartes");
		await("gagne");
		step([]() { return offerFrame() || elapsed() > 900; });
		wait(20);
		once([]() { check(offerFrame() != nullptr, "sa fenetre s'ouvre"); });
		clickOffer(300, 90); step([]() { pointOffer(300, 308); return elapsed() > 8; }); shot("duo_atout");
		clickOffer(300, 308);
		wait(40);
		once([]() { const int trumps = lastingCount(deckNow()); check(!offerFrame() && trumps == 1, "il prend sa carte permanente", f("%d", trumps)); });
		tell("atout_pris", []() { return deckSum(clientnum); });
		await("marchand");
		wait(20);
		once([]() { Entity* e = nullptr; for ( node_t* k = map.entities->first; k; k = k->next ) { Entity* x = (Entity*)k->element; if ( x->behavior == &actMonster && x->sprite == 217 ) { e = x; } } std::vector<int> parts; if ( e ) { me()->yaw = atan2(e->y - me()->y, e->x - me()->x); me()->pitch = 0; for ( node_t* n = e->children.first; n; n = n->next ) { parts.push_back(n->element && n != e->children.first && n != e->children.first->next ? ((Entity*)n->element)->sprite : 0); } } check(e && parts.size() > 10 && parts[2] == HOUSE_MERCHANT && parts[10] == HOUSE_MERCHANT + 3, "l'invite voit le croupier dans sa tenue", listed(parts)); });
		wait(20); shot("duo_marchand");
		step([]() { stats[clientnum]->GOLD = 20000; return elapsed() > 5; });
		useHeld(8);
		step([]() { return players[clientnum]->shopGUI.bOpen || elapsed() > 200; });
		wait(50); shot("duo_boutique");
		once([]() {
			std::vector<int> now = shopPrices(clientnum); check(players[clientnum]->shopGUI.bOpen && now == heard, "la boutique montre les prix du serveur", listed(now) + " / " + listed(heard));
			before = 0; bool all = false; for ( node_t* n = shopInv[clientnum] ? shopInv[clientnum]->first : nullptr; n; n = n->next ) { Item* i = (Item*)n->element; if ( ModClasses::isCardAmulet(i) ) { before = i->buyValue(clientnum); buyItemFromShop(clientnum, i, all); break; } }
		});
		wait(40);
		tell("achete", []() { return std::vector<int>{ before }; });
		once([]() { players[clientnum]->closeAllGUIs(CLOSEGUI_ENABLE_SHOOTMODE, CLOSEGUI_CLOSE_ALL); });
		await("sortie");
		face(EAST, 30);
		useHeld(70);
		step([]() { return (!ModClasses::inCardHouse() && currentlevel == 6 && me()) || elapsed() > 1500; });
		await("fin", 2500);
		once([]() { check(currentlevel == 6 && !ModClasses::inCardHouse() && lastingCount(deckNow()) == 1, "l'invite est a l'etage 6, avec sa carte", f("%s, etage %d, %s", map.name, currentlevel, gauge().c_str())); });
		wait(60);
	}
