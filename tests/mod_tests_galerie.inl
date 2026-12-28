	// Galerie des sorts : galerie1 a galerie5, une classe par partie. Chaque sort est filme deux fois, par les yeux du lanceur
	// puis de l'exterieur, avec son vrai son (voir isolation.cpp). Inclus par mod_tests.cpp, apres mod_tests_tease.inl.
	static float eyesFov = 0; // champ de vision des reglages du joueur
	bool galleryWants(const char* name) { const char* only = getenv("MODTEST_SORT"); return !only || !*only || strstr(only, name); } // pour ne refilmer qu'un sort
	void soundState(const char* when)
	{
		int all = -1, real = -1; float v[3] = { -1, -1, -1 }; bool mute = false, paused = false; FMOD::ChannelGroup* master = nullptr;
		fmod_system->getChannelsPlaying(&all, &real); fmod_system->getMasterChannelGroup(&master);
		if ( master ) { master->getVolume(&v[0]); master->getMute(&mute); master->getPaused(&paused); }
		sound_group->getVolume(&v[1]); music_group->getVolume(&v[2]);
		say("      son %s : %d canaux, %d reels, volumes %.2f %.2f %.2f, muet %d, pause %d, no_sound %d, menu %.2f sfx %.2f", when, all, real, v[0], v[1], v[2], (int)mute, (int)paused, (int)no_sound, (float)MainMenu::master_volume, (float)sfxvolume);
	}
	static int filmTick = 0; static std::map<FMOD::Channel*, std::pair<FMOD::Sound*, unsigned>> hearing;
	static void noteSounds() // a chaque image filmee
	{
		std::map<FMOD::Channel*, std::pair<FMOD::Sound*, unsigned>> now; int n = 0; ++filmTick;
		sound_group->getNumChannels(&n);
		for ( int i = 0; i < n; ++i )
		{
			FMOD::Channel* c = nullptr; FMOD::Sound* s = nullptr; unsigned at = 0; float loud = 0;
			if ( sound_group->getChannel(i, &c) != FMOD_OK || !c || c->getCurrentSound(&s) != FMOD_OK || !s ) { continue; }
			c->getPosition(&at, FMOD_TIMEUNIT_MS); c->getAudibility(&loud);
			const auto known = hearing.find(c);
			if ( known == hearing.end() || known->second.first != s || known->second.second > at )
			{
				int id = -1; for ( int k = 0; k < (int)numsounds && id < 0; ++k ) { if ( sounds[k] == s ) { id = k; } }
				if ( (id >= 117 && id <= 131) || (id >= 156 && id <= 161) || id == 179 || id == 185 || id == 186 ) { c->stop(); continue; } // la voix d'Herx
				if ( at < 100 ) { say("      entendu %d : son %d, volume %.2f", filmTick, id, loud); }
			}
			now[c] = { s, at };
		}
		hearing.swap(now);
	}
	static void hushMonsters() // ni cri de rencontre, ni grognement d'attente : seulement le sort et ses coups
	{
		for ( node_t* n = map.creatures->first; n; n = n->next )
		{
			Entity* e = (Entity*)n->element;
			if ( e->behavior == &actMonster ) { e->skill[11] = e->skill[19] = -1; e->skill[12] = 1; if ( e->getStats() ) { e->getStats()->monster_idlevar = 1; } }
		}
	}
	static void stayPut() { for ( auto& p : posed ) { if ( Entity* e = uidToEntity(p.first) ) { e->x = p.second[0]; e->y = p.second[1]; e->yaw = p.second[2]; } } }
	void hold(int time) { step([=]() { stayPut(); return elapsed() >= time; }); }
	void tidy() // ni sang ni debris du plan precedent, ni monstre de passage
	{
		clearFloor();
		once([]() {
			std::vector<Entity*> gone;
			for ( node_t* n = map.entities->first; n; n = n->next )
			{
				Entity* e = (Entity*)n->element; const int s = e->sprite;
				if ( e->behavior == &actGib || s == 160 || s == 203 || (s >= 212 && s <= 214) || s == 681 || s == 682 || (s >= 1398 && s <= 1400) ) { gone.push_back(e); }
			}
			for ( Entity* e : gone ) { list_RemoveNode(e->mynode); }
		});
	}
	void spellFilm(const std::string& name, std::function<Eye(real_t)> eye, int before, int after, std::function<void()> prepare, std::function<void()> act)
	{
		if ( !galleryWants(name.c_str()) ) { return; }
		for ( int view = 0; view < 2; ++view )
		{
			if ( const char* one = getenv("MODTEST_VUE") ) { if ( *one && atoi(one) != view ) { continue; } }
			home();
			tidy();
			prepare();
			once([]() { hushMonsters(); });
			if ( view ) { film(name + "_dehors", eye); }
			else
			{
				once([]() { rig = nullptr; nohud = true; if ( eyesFov > 0 ) { ::fov = eyesFov; } me()->skill[3] = 0; });
				wait(14);
				once([=]() { UIToastNotificationManager.term(true); setGlobalVolume(1.0, 0.0, 1.0, 0.0, 0.0, 0.0); startFilm("tease_" + name + "_yeux.mp4", xres, yres); });
			}
			once([=]() { onScreen.clear(); filmTick = 0; hearing.clear(); sound_group->stop(); hushMonsters(); say("      plan %s_%s", name.c_str(), view ? "dehors" : "yeux"); });
			hold(before);
			act();
			hold(after);
			cut();
			once([]() { walking = false; });
			once([=]() { std::string all; for ( auto& p : onScreen ) { all += " " + std::to_string(p.first); } if ( view ) { say("      modeles %s :%s", name.c_str(), all.c_str()); } });
			once([]() { rig = nullptr; posed.clear(); if ( me() ) { me()->skill[3] = 0; } });
			removeAll();
			wait(10);
		}
	}
	void spellFilm(const std::string& name, Eye eye, int before, int after, std::function<void()> prepare, std::function<void()> act) // camera fixe
	{
		spellFilm(name, std::function<Eye(real_t)>([=](real_t) { return eye; }), before, after, prepare, act);
	}
	void castFor(int id) // la vraie incantation, gestes et cout compris
	{
		once([=]() { st()->MP = st()->MAXMP; castSpellInit(me()->getUID(), getSpellFromID(id), false, false); });
	}
	void letGo() // un tir a l'arc, corde tendue comme avec la souris
	{
		static std::vector<Uint32> flying;
		auto count = []() { int n = 0; for ( node_t* a = map.entities->first; a; a = a->next ) { n += ((Entity*)a->element)->behavior == &actArrow; } return n; };
		once([]() { clicking = true; });
		step([=]() { return count() > 0 || elapsed() > 200; });
		once([]() { clicking = false; });
	}

	// --- le film de la Maison des cartes (galerie9) -------------------------------------------------------------------
	void rec(const std::string& name) // a travers ses yeux, avec ses barres
	{
		once([]() { rig = nullptr; nohud = false; if ( eyesFov > 0 ) { ::fov = eyesFov; } if ( me() ) { me()->skill[3] = 0; } players[0]->closeAllGUIs(CLOSEGUI_ENABLE_SHOOTMODE, CLOSEGUI_CLOSE_ALL); });
		wait(3);
		once([=]() { UIToastNotificationManager.term(true); setGlobalVolume(1.0, 0.0, 1.0, 0.0, 0.0, 0.0); hearing.clear(); startFilm("tease_" + name + ".mp4", xres, yres); });
	}
	void uncut() { cut(); once([]() { rig = nullptr; if ( me() ) { me()->skill[3] = 0; } }); wait(4); }
	void fight(int time, int act, real_t x = 16, real_t y = 8.6, int suit = -1) // le Croupier fait son geste, le Gambler riposte avec ses cartes et son arc
	{
		once([=]() { if ( act ) { ModClasses::testAct = act; } if ( me() ) { me()->x = x * 16; me()->y = y * 16; } });
		step([=]() {
			const int n = (int)elapsed();
			if ( me() ) { st()->HP = st()->MAXHP = 200; st()->MP = st()->MAXMP = 100; st()->HUNGER = 900; st()->EFFECTS_TIMERS[EFF_CONFUSED] = 0; st()->clearEffect(EFF_CONFUSED); }
			Entity* aim = suit < 0 ? theDealer() : nullptr; if ( !aim ) { auto v = suit < 0 ? housed(MONSTER_UNUSED_6) : guardsOf(suit); for ( Entity* e : v ) { if ( e->getStats()->HP > 0 && (!aim || entityDist(e, me()) < entityDist(aim, me())) ) { aim = e; } } }
			if ( me() && aim ) { const real_t want = atan2(aim->y - me()->y, aim->x - me()->x) + 0.07 * sin(n / 37.0), off = atan2(sin(want - me()->yaw), cos(want - me()->yaw)); me()->yaw += off * 0.12; }
			if ( me() && (n % 150 == 20 || n % 150 == 95) ) { castSpellInit(me()->getUID(), getSpellFromID(n % 150 == 20 ? SPELL_CARD_FAN : SPELL_CARD_THROW), false, false); }
			clicking = n % 45 < 30 && (n % 150 > 135 || n % 150 < 8 || (n % 150 > 50 && n % 150 < 90));
			walking = suit < 0 && n % 260 > 200;
			return n >= time;
		});
		once([]() { clicking = false; walking = false; ModClasses::testAct = 0; });
	}
	void filmHouse()
	{
		static real_t dx, dy, dyaw;
		clearFloor();
		once([]() { setDeck({ S_ + 3, H_ + 9, C_ + 10, D_ + 11, S_ + 12, H_ + 13, C_ + 1 }, { { SPELL_FORCEBOLT, { S_ + 4, H_ + 4 } }, { SPELL_CARD_THROW, { D_ + 9, H_ + 9 } } }); ModClasses::testDoor = 1; });
		toFloor(5); clearFloor();
		once([]() { if ( Entity* d = cardDoor(0) ) { dx = d->x; dy = d->y; dyaw = d->yaw; } if ( me() ) { me()->x = dx + 46 * cos(dyaw); me()->y = dy + 46 * sin(dyaw); me()->yaw = dyaw + PI; me()->pitch = 0; } st()->MAXHP = st()->HP = 200; st()->MAXMP = st()->MP = 100; });
		wait(60);
		rec("a_porte");
		step([]() { walking = me() && hypot(me()->x - dx, me()->y - dy) > 19 && elapsed() < 120; return elapsed() > 110; });
		once([]() { walking = false; });
		useHeld(10);
		wait(70);
		once([]() { me()->pitch = 0.3; }); wait(150); once([]() { me()->pitch = 0; }); wait(10);
		useHeld(70);
		uncut();
		step([]() { return (ModClasses::inCardHouse() && me() && me()->ticks > 60) || elapsed() > 500; });
		once([]() { st()->MAXHP = st()->HP = 200; st()->MAXMP = st()->MP = 100; });
		wait(40);
		standAt(16, 27, NORTH); wait(30);
		rec("b_entree");
		step([]() { walking = me() && me()->y > 16 * 16; return elapsed() > 250; });
		once([]() { walking = false; });
		step([]() { me()->yaw = 3 * PI / 2 + 0.9 * sin(elapsed() / 38.0); return elapsed() > 240; });
		uncut();
		standAt(10.5, 14, WEST); wait(10);
		rec("c_piques");
		fight(420, 0, 10.2, 14, 0);
		once([]() { for ( Entity* e : guardsOf(0) ) { e->getStats()->HP = 0; } });
		wait(110);
		uncut();
		once([]() { for ( int s : { 1, 3 } ) { for ( Entity* e : guardsOf(s) ) { e->getStats()->HP = 0; } } });
		standAt(21.5, 14, EAST); wait(20);
		rec("d_trefles");
		fight(330, 0, 21.8, 14, 2);
		uncut();
		once([]() { for ( int s = 0; s < 4; ++s ) { for ( Entity* e : guardsOf(s) ) { e->getStats()->HP = 0; } } });
		standAt(16, 9.5, NORTH); wait(4);
		rec("e_arrivee");
		step([]() { walking = me() && me()->y > 8.4 * 16 && elapsed() < 60; keepAlive(); return (board(7) >= 2 && elapsed() > 190) || elapsed() > 400; });
		once([]() { walking = false; });
		wait(120);
		uncut();
		// le Croupier vu de cote
		once([]() { ax = 16 * 16; ay = 9 * 16; wayX = 0; wayY = -1; outsideFov = 62; posed.clear(); });
		film("f_croupier", [](real_t t) { return Eye{ mix(0.4, 3.2, t / 4), mix(2.6, -1.4, t / 4), -1.4, 4.6, 0, 0.04 }; });
		once([]() { ModClasses::testAct = DO_DEAL; });
		wait(200);
		uncut();
		struct Act { const char* name; int act, time, share; };
		static const Act acts[] = { { "g_donne", DO_DEAL, 260, 95 }, { "h_poing", DO_SLAM, 250, 90 }, { "i_lames", DO_SPADES, 260, 84 }, { "j_rangee", DO_DIAMONDS, 260, 78 }, { "k_coeur", DO_HEARTS, 280, 72 }, { "l_renforts", DO_CLUBS, 260, 66 }, { "m_relance", DO_RAISE, 250, 60 }, { "n_roulette", DO_ROULETTE, 320, 54 } };
		for ( const Act& one : acts )
		{
			once([=]() { if ( Entity* d = theDealer() ) { d->getStats()->HP = d->getStats()->MAXHP * one.share / 100; } });
			rec(one.name);
			fight(one.time, one.act);
			uncut();
			once([]() { for ( Entity* e : housed(MONSTER_UNUSED_6) ) { e->getStats()->HP = 0; } });
			wait(30);
		}
		// a mi-vie : la dame
		once([]() { ModClasses::testAct = DO_DEAL; theDealer()->getStats()->HP = theDealer()->getStats()->MAXHP / 2 - 1; });
		rec("o_dame");
		standAt(16, 9.4, NORTH);
		step([]() { keepAlive(); return housed(MONSTER_UNUSED_8).size() == 3 || elapsed() > 300; });
		safeWait(460);
		once([]() { for ( Entity* e : housed(MONSTER_UNUSED_8) ) { e->modHP(-5); break; } });
		safeWait(110);
		uncut();
		once([]() { theDealer()->getStats()->HP = theDealer()->getStats()->MAXHP / 4 - 1; });
		step([]() { keepAlive(); return (theDealer()->monsterSpecialState >> 4 & 3) == 3 || elapsed() > 700; });
		rec("p_tapis");
		fight(420, DO_DEAL);
		once([]() { if ( Entity* d = theDealer() ) { d->getStats()->HP = 1; d->setHP(0); } });
		step([]() { keepAlive(); return offerFrame() || elapsed() > 500; });
		wait(60);
		step([]() { pointOffer(300, 90); return elapsed() > 100; });
		uncut();
	}

	void filmMagic() // galerie8 : ce que font ses sorts en touchant
	{
		static std::vector<Uint32> foes;
		struct Shot { const char* name; int spell, hand; };
		static const Shot shots[] = { { "a_feu", SPELL_CARD_THROW, 2 }, { "b_explose", SPELL_CARD_THROW, 13 }, { "c_carre", SPELL_CARD_THROW, 15 }, { "d_rebond", SPELL_CARD_THROW, 6 }, { "e_eventail", SPELL_CARD_FAN, 0 }, { "f_showdown", SPELL_SHOWDOWN, 0 }, { "g_soif", SPELL_CARD_THROW, 5 }, { "h_peur", SPELL_CARD_THROW, 10 } };
		clearFloor();
		once([]() { corridor(7); st()->MAXMP = st()->MP = 200; });
		for ( const Shot& one : shots )
		{
			once([=]() { for ( Uint32 u : foes ) { if ( Entity* e = uidToEntity(u) ) { e->removeMonsterDeathNodes(); list_RemoveNode(e->mynode); } } foes.clear(); foes.push_back(dummy(3.0, false, 4000)); foes.push_back(dummy(5.0, false, 4000, GOBLIN, true, 14)); foes.push_back(dummy(5.0, false, 4000, GOBLIN, true, -14));
				Hands hands; if ( one.hand ) { hands[one.spell] = allHands().at(one.hand); } setDeck({ S_ + 3, D_ + 9 }, hands); if ( one.spell == SPELL_SHOWDOWN ) { setDraw({ H_ + 9, C_ + 10, S_ + 2 }); } keepAlive(); st()->MP = 200; aim(); });
			wait(20);
			rec(std::string("m_") + one.name);
			wait(10);
			once([=]() { castSpellInit(me()->getUID(), getSpellFromID(one.spell), false, false); });
			wait(130);
			uncut();
			wait(60);
		}
	}
	void filmGuard() // galerie7 : le bouclier, la vague, les trois cartes
	{
		clearFloor();
		once([]() { setDeck({ S_ + 3, H_ + 9 }); });
		intoHouse(5);
		once([]() { st()->MAXHP = st()->HP = 200; for ( int s = 0; s < 4; ++s ) { for ( Entity* e : guardsOf(s) ) { e->getStats()->HP = 0; } } });
		standAt(16, 9.5, NORTH);
		step([]() { keepAlive(); return board(7) >= 2 || elapsed() > 500; });
		once([]() { Stat* s = theDealer()->getStats(); s->HP = s->MAXHP * 74 / 100; });
		rec("n_vague1"); fight(260, 0, 16, 9.4); uncut();
		once([]() { for ( Entity* e : housed(MONSTER_UNUSED_6) ) { e->getStats()->HP = 0; } ModClasses::testAct = DO_DEAL; });
		wait(40);
		once([]() { theDealer()->getStats()->HP = theDealer()->getStats()->MAXHP / 2 - 1; });
		standAt(16, 9.4, NORTH);
		step([]() { keepAlive(); return housed(MONSTER_UNUSED_8).size() == 3 || elapsed() > 300; });
		rec("o_cartes"); safeWait(400);
		once([]() { for ( Entity* e : housed(MONSTER_UNUSED_8) ) { if ( e->sprite >= 0 ) { e->modHP(-5); break; } } });
		safeWait(150); uncut();
		once([]() { ModClasses::testAct = 0; theDealer()->getStats()->HP = theDealer()->getStats()->MAXHP * 36 / 100; });
		step([]() { keepAlive(); return (theDealer()->monsterSpecialState & 15) == 7 || elapsed() > 500; });
		rec("p_vague2"); fight(240, 0, 16, 9.4); uncut();
	}

	void scenarioGalerie()
	{
		const int who = atoi(getenv("MODTEST") + strlen("galerie"));
		once([]() { eachFilmFrame = &noteSounds; eyesFov = ::fov; say("      champ de vision %.0f", eyesFov); setGlobalVolume(1.0, 0.0, 1.0, 0.0, 0.0, 0.0); soundState("au depart"); }); // seulement les sons du jeu : ni musique, ni ambiance
		if ( who == 9 ) { filmHouse(); return; } if ( who == 8 ) { filmMagic(); return; } if ( who == 7 ) { filmGuard(); return; }
		clearFloor();
		auto nothing = []() {};
		outsideFov = 62;
		if ( who == 1 ) // Sanctifier
		{
			stage(17, 3, 2);
			spellFilm("judgement", Eye{ 1.0, 2.3, -3.4, 0.75, 0, 0.12 }, 12, 95,
				[]() { once([]() { me()->setEffect(EFF_PUGILIST_JUDGEMENT, false, 0, true); }); extras(SKELETON, { { 2.6, 0.75 }, { 2.6, -0.75 } }, 400); wait(20); },
				[]() { castFor(SPELL_PUGILIST_JUDGEMENT); });
			spellFilm("sanctify", Eye{ 0.4, 2.2, -3.0, 0.3, 0, 0.10 }, 12, 80, []() { once([]() { me()->setEffect(EFF_PUGILIST_JUDGEMENT, false, 0, true); st()->MISC_FLAGS[SEAL_FLAG] = ModClasses::MAX_SEALS; }); wait(20); },
				[]() { once([]() { check(bless(newItem(IRON_BOOTS, WORN, 0, 1, 7, true, nullptr)), "objet sanctifie devant la camera"); }); });
		}
		else if ( who == 2 ) // Thanaturge
		{
			stage(17, 4, 2);
			spellFilm("mana_arrow", Eye{ 1.35, 2.4, -2.6, 1.35, 0, 0.06 }, 12, 90,
				[]() { extras(GOBLIN, { { 2.5, 0 }, { 3.3, 0.1 } }, 900); once([]() { me()->setEffect(EFF_MANA_ARROW, false, 0, true); st()->INT = 15; if ( st()->shield ) { st()->shield->count = 50; } }); },
				[]() { castFor(SPELL_MANA_ARROW); wait(75); letGo(); });
			spellFilm("soul", Eye{ 1.1, 2.4, -2.8, 1.1, 0, 0.07 }, 12, 85,
				[]() { extras(GOBLIN, { { 2.2, 0.2 } }, 1); once([]() { me()->setEffect(EFF_MANA_ARROW, false, 0, true); }); },
				[]() { once([]() { me()->attack(MONSTER_POSE_RANGED_SHOOT1, Stat::getMaxAttackCharge(st()), nullptr); }); });
			spellFilm("servant_heal", Eye{ 0.9, 2.5, -2.8, 0.9, 0, 0.07 }, 5, 80,
				[]() {
					once([]() { st()->INT = 40; st()->MP = st()->MAXMP = 200; });
					step([]() { return elapsed() > 5; });
					once([]() { if ( summons().empty() ) { castSpellInit(me()->getUID(), getSpellFromID(SPELL_SUMMON), false, false); } });
					step([]() { return !summons().empty() || elapsed() > 250; });
					wait(30);
					once([]() { auto v = summons(); for ( int i = 0; i < (int)v.size() && i < 2; ++i ) { posed[v[i]->getUID()] = { me()->x + 28 * wayX - (i ? -8 : 8) * wayY, me()->y + 28 * wayY + (i ? -8 : 8) * wayX, me()->yaw + PI }; v[i]->x = me()->x + 28 * wayX - (i ? -8 : 8) * wayY; v[i]->y = me()->y + 28 * wayY + (i ? -8 : 8) * wayX; } });
				},
				[]() { once([]() { st()->HP = st()->MAXHP / 3; }); step([]() { static int hp; stayPut(); if ( elapsed() < 2 ) { hp = st()->HP; } return st()->HP > hp || elapsed() > 220; }); });
		}
		else if ( who == 3 ) // Gunslinger
		{
			stage(17, 4, 2);
			static const int ID[] = { SPELL_PLASMA_BURST, SPELL_SCORCHING_RAILGUN, SPELL_FROST_BOMB };
			static const char* NAMES[] = { "plasma", "railgun", "frost" };
			for ( int i = 0; i < 3; ++i )
			{
				spellFilm(NAMES[i], i == 2 ? Eye{ 1.5, 2.6, -4.6, 1.6, 0, 0.17 } : Eye{ 1.5, 2.5, -2.8, 1.5, 0, 0.07 }, 12, i == 0 ? 100 : 95,
					[=]() { extras(GOBLIN, { { 2.6, 0 }, { 3.2, 0.7 }, { 3.2, -0.7 } }, 900); once([=]() { st()->MISC_FLAGS[SEAL_FLAG] = 0x000A0000; st()->MISC_FLAGS[CURSE_FLAG] = (i + 1) << 20; st()->INT = 15; }); },
					[=]() { once([=]() { ModClasses::castModSpell(me(), ID[i]); }); });
			}
		}
		else if ( who == 4 ) // Assassin
		{
			stage(17, 6, 2);
			spellFilm("dash", std::function<Eye(real_t)>([](real_t t) { real_t k = std::max(0.0, std::min(1.0, (t - 0.4) / 1.0)); k = k * k * (3.0 - 2.0 * k); if ( getenv("MODTEST_COTE") ) { const real_t s = mix(0.8, 3.6, k); return Eye{ 0.9, s, -2.7, -1.6, s, 0.07 }; } const real_t a = getenv("MODTEST_SUR_PLACE") ? mix(-1.4, -4.6, k) : mix(0.3, 4.6, k); return Eye{ a, 2.4, -2.7, a, 0, 0.07 }; }), 2, 58, []() { once([]() { static int lit = -1; if ( lit != currentlevel ) { lit = currentlevel; for ( int i : { 0, 7 } ) { lightSphereShadow(0, ax / 16 + i * wayX, ay / 16 + i * wayY, 9, 0.28f, 0.27f, 0.25f, 0.f, 0.7f); } } me()->x = ax - 26 * wayX; me()->y = ay - 26 * wayY; }); }, // il court, comme en jeu, puis se rue
				[]() { once([]() { walking = !getenv("MODTEST_SUR_PLACE"); }); wait(26); once([]() { st()->MP = st()->MAXMP; castSpell(me()->getUID(), getSpellFromID(SPELL_SHADOW_DASH), true, false); }); }); // sans attendre sa recharge
			if ( const char* only = getenv("MODTEST_SORT") ) { if ( !strcmp(only, "dash") ) { once([]() { ::fov = eyesFov; nohud = false; }); return; } }
			stage(17, 4, 2);
			spellFilm("shade", Eye{ 1.8, 1.4, -2.8, 0.1, 0, 0.10 }, 12, 90, []() { once([]() { sneaking = false; }); wait(30); },
				[]() { once([]() { sneaking = true; }); wait(80); once([]() { sneaking = false; }); });
			spellFilm("backstab", Eye{ 0.6, 1.8, -2.7, 0.6, 0, 0.09 }, 8, 80, []() { extras(GOBLIN, { { 0.95, 0 } }, 900, true); once([]() { sneaking = true; }); step([]() { return ModClasses::camouflaged(me()) || elapsed() > 900; }); wait(30); },
				[]() { once([]() { clicking = true; }); wait(4); once([]() { clicking = false; }); wait(20); once([]() { sneaking = false; Entity* e = uidToEntity(cast1[0]); check(e && e->getStats()->HP < 900, "l'attaque dans le dos touche", f("%d PV", e ? e->getStats()->HP : -1)); }); });
		}
		else if ( who == 6 ) // Colossus : les coups pleuvent sur la statue, puis elle eclate
		{
			stage(17, 4, 2);
			spellFilm("stone_form", Eye{ 1.9, 1.35, -1.9, 0.15, 0, 0.06 }, 12, 165,
				[]() { once([]() { turbo = 7; }); wait(820); once([]() { turbo = 0; }); extras(GOBLIN, { { 1.4, -0.75 }, { 0.2, -1.5 }, { 1.9, -1.9 } }, 900); once([]() { st()->MAXHP = st()->HP = 120; }); },
				[]() { castFor(SPELL_STONE_FORM); step([]() { return ModClasses::stoneForm(st()) || elapsed() > 200; }); for ( int i = 0; i < 5; ++i ) { wait(i ? 17 : 26); once([]() { me()->modHP(-24); }); } wait(14); once([]() { clicking = true; }); wait(4); once([]() { clicking = false; }); });
		}
		else // Chronomancer
		{
			stage(17, 4, 2);
			spellFilm("rewind", Eye{ 1.1, 2.5, -3.2, 1.1, 0, 0.10 }, 0, 95,
				[]() { extras(SKELETON, { { 3.6, 0.6 } }, 400); once([]() { st()->INT = 15; }); wait(160); },
				[]() { step([]() { if ( elapsed() < 75 && newTick() ) { me()->x += 0.5 * wayX; me()->y += 0.5 * wayY; } return elapsed() > 80; }); once([]() { st()->HP = st()->MAXHP / 2; st()->MP = st()->MAXMP; castSpell(me()->getUID(), getSpellFromID(SPELL_REWIND), true, false); }); });
			spellFilm("echo", Eye{ 0.6, 2.0, -2.8, 0.6, 0, 0.08 }, 5, 60,
				[]() { extras(SKELETON, { { 1.1, 0 } }, 900); wait(160); },
				[]() { hit1(1); wait(158); });
		}
		once([]() { ::fov = eyesFov; nohud = false; });
	}
