	// Tournage du teaser : tease1 a tease5, une classe et un decor par partie, sans interface. Inclus par mod_tests.cpp.
	static Uint32 cast1[4]; // les figurants
	static float outsideFov = 48; // champ de vision de la camera exterieure
	static std::map<int, int> onScreen; // modeles vus pendant le plan
	static real_t ax, ay; static Uint32 rolling; // repere fixe du plateau ; debut du plan
	struct Eye { real_t ahead, side, z, atAhead, atSide, tilt; };
	static std::function<Eye(real_t)> rig; // la camera, en fonction du temps du plan (secondes)
	static real_t echoRender = 0; static std::map<Uint32, std::array<real_t, 3>> posed; // figurants tenus en place
	void onSet() // a chaque image : rien que le decor et la camera
	{
		nohud = true; ::fov = outsideFov;
		UIToastNotificationManager.term(true);
		enemyHPDamageBarHandler[0].HPBars.clear();
		std::vector<Entity*> gone;
		for ( node_t* n = map.entities->first; n; n = n->next )
		{
			Entity* e = (Entity*)n->element;
			if ( me() && entityDist(e, me()) < 160 ) { onScreen[e->sprite] = std::max(onScreen[e->sprite], 1); }
			if ( e->behavior == &actDamageGib || e->behavior == &actItem || e->behavior == &actGoldBag ) { gone.push_back(e); } // ni chiffres, ni etiquettes d'objets
			else if ( echoRender > 0 && e->mistformGLRender > 0 && e != me() ) { e->ditheringOverride = 8; } // l'Echo, plus net : la compression video l'effacerait
		}
		for ( Entity* e : gone ) { list_RemoveNode(e->mynode); }
		for ( auto& p : posed ) { if ( Entity* e = uidToEntity(p.first) ) { e->x = p.second[0]; e->y = p.second[1]; e->yaw = p.second[2]; } }
		if ( !me() ) { return; }
		me()->skill[3] = 1;
		const Eye e = rig((ticks - rolling) / 50.0);
		auto& cam = players[0]->camera();
		const real_t dx = (e.atAhead - e.ahead) * wayX - (e.atSide - e.side) * wayY, dy = (e.atAhead - e.ahead) * wayY + (e.atSide - e.side) * wayX;
		cam.x = ax / 16 + e.ahead * wayX - e.side * wayY; cam.y = ay / 16 + e.ahead * wayY + e.side * wayX;
		cam.z = e.z; cam.ang = atan2(dy, dx); cam.vang = e.tilt;
	}
	real_t mix(real_t a, real_t b, real_t k) { k = std::max((real_t)0, std::min((real_t)1, k)); k = k * k * (3 - 2 * k); return a + (b - a) * k; }
	std::function<Eye(real_t)> orbit(real_t cx, real_t cy, real_t r0, real_t r1, real_t a0, real_t a1, real_t z0, real_t z1, real_t tilt, real_t secs)
	{
		return [=](real_t t) { const real_t k = t / secs, r = mix(r0, r1, k), a = a0 + (a1 - a0) * std::min((real_t)1, k); return Eye{ cx + r * cos(a), cy + r * sin(a), mix(z0, z1, k), cx, cy, tilt }; };
	}
	int obstacles(const std::function<Eye(real_t)>& move, int m) // murs et piliers entre la camera et son sujet, d'un cote (0) ou de l'autre (1)
	{
		int bad = 0;
		for ( real_t t = 0; t < 4; t += 0.1 ) { const Eye e = move(t); for ( real_t k = 0; k <= 1; k += 0.1 ) { const real_t a = e.ahead + (e.atAhead - e.ahead) * k, s = (m ? -1 : 1) * (e.side + (e.atSide - e.side) * k); for ( real_t o : { -0.25, 0.25 } ) { bad += wall((int)floor((ax + 16 * (a * wayX - (s + o) * wayY)) / 16), (int)floor((ay + 16 * (a * wayY + (s + o) * wayX)) / 16)); }
			for ( real_t o : { -1.6 * k - 0.2, -0.8 * k - 0.2, 0.8 * k + 0.2, 1.6 * k + 0.2 } ) { bad += wall((int)floor((ax + 16 * ((a + o) * wayX - s * wayY)) / 16), (int)floor((ay + 16 * ((a + o) * wayY + s * wayX)) / 16)); } } }
		return bad;
	}
	void film(const std::string& name, std::function<Eye(real_t)> move)
	{
		once([=]() {
			// du cote ou la camera ne traverse ni mur ni pilier
			const int bad[2] = { obstacles(move, 0), obstacles(move, 1) };
			const bool turn = bad[1] < bad[0];
			say("      %s : obstacles %d / %d", name.c_str(), bad[0], bad[1]);
			rolling = ticks; rig = turn ? std::function<Eye(real_t)>([=](real_t t) { Eye e = move(t); e.side = -e.side; e.atSide = -e.atSide; return e; }) : move;
		}); wait(6);
		once([=]() { rolling = ticks; startFilm("tease_" + name + ".mp4", xres, yres); });
	}
	void cut() { once([]() { stopFilm(); }); }
	void stage(int level, int ahead, int half, std::function<Eye(real_t)> move = nullptr) // move : une camera qui doit voir tout le plateau, d'un cote au moins
	{
		once([=]() { currentlevel = level - 1; });
		nextFloor();
		wait(40);
		once([=]() {
			players[0]->closeAllGUIs(CLOSEGUI_ENABLE_SHOOTMODE, CLOSEGUI_CLOSE_ALL);
			corridor(4);
			int bestScore = -1000, bx = 0, by = 0, bd = 0;
			for ( int x = 2; x < (int)map.width - 2; ++x ) { for ( int y = 2; y < (int)map.height - 2; ++y ) { for ( int d = 0; d < 4 && ground(x, y); ++d )
			{
				const int dx = d == 0 ? 1 : d == 1 ? -1 : 0, dy = d == 2 ? 1 : d == 3 ? -1 : 0; int score = 0; bool lane = true;
				for ( int i = -2; i <= ahead; ++i ) { for ( int j = -half; j <= half; ++j ) { const bool ok = ground(x + dx * i - dy * j, y + dy * i + dx * j); score += ok ? 3 : 0; if ( !ok && abs(j) < 2 ) { lane = false; } } }
				for ( int i = -5; i <= ahead + 3; ++i ) { for ( int j : { half + 1, half + 2, -half - 1, -half - 2 } ) { score += wall(x + dx * i - dy * j, y + dy * i + dx * j); } } // des murs au fond plutot que le vide
				if ( lane ) { const vec4_t& lit = lightmaps[0][y + x * map.height]; score += 60 - (int)std::min(60.f, fabsf((lit.x + lit.y + lit.z) / 3.f - 105.f) * 0.7f) - (int)std::min(40.f, fabsf(lit.x - lit.z) * 0.6f); } // une lumiere douce et neutre
				for ( int i = 0; lane && ahead > 4 && i <= ahead; i += 2 ) { const vec4_t& lit = lightmaps[0][y + dy * i + (x + dx * i) * map.height]; score -= (int)std::min(60.f, fabsf((lit.x + lit.y + lit.z) / 3.f - 105.f) * 0.7f); } // une longue course reste dans la lumiere
				if ( lane && move ) { ax = x * 16 + 8; ay = y * 16 + 8; wayX = dx; wayY = dy; score -= 2 * std::min(obstacles(move, 0), obstacles(move, 1)); }
				if ( lane && score > bestScore ) { bestScore = score; bx = x; by = y; bd = d; }
			} } }
			say("      plateau %d,%d sens %d, note %d", bx, by, bd, bestScore);
			if ( bestScore == -1000 ) { bx = (int)me()->x / 16; by = (int)me()->y / 16; bd = wayX > 0 ? 0 : wayX < 0 ? 1 : wayY > 0 ? 2 : 3; }
			wayX = bd == 0 ? 1 : bd == 1 ? -1 : 0; wayY = bd == 2 ? 1 : bd == 3 ? -1 : 0;
			ax = me()->x = bx * 16 + 8; ay = me()->y = by * 16 + 8; me()->yaw = atan2(wayY, wayX);
			std::vector<Entity*> gone;
			for ( node_t* n = map.entities->first; n; n = n->next ) { Entity* e = (Entity*)n->element; if ( e != me() && !e->getStats() && entityDist(e, me()) < 130 && (e->behavior == &actGib || e->behavior == &actItem || e->behavior == &actGoldBag || e->behavior == &actChest || e->behavior == &actFloorDecoration || e->behavior == &actStalagCeiling || e->behavior == &actStalagFloor || e->behavior == &actStalagColumn || e->behavior == &actColumn || e->behavior == &actFountain || e->behavior == &actSink || e->behavior == &actCampfire || e->behavior == &actBoulder || e->behavior == &actBell || e->sprite == 1231 || e->sprite == 1354 || (e->sprite >= 1475 && e->sprite <= 1478) || (!e->flags[PASSABLE] && e->behavior != &actDoor && e->behavior != &actDoorFrame && e->behavior != &actGate)) ) { gone.push_back(e); } }
			for ( node_t* n = map.entities->first; n; n = n->next )
			{
				Entity* e = (Entity*)n->element; const auto b = e->behavior;
				const bool trap = b == &actTrap || b == &actTrapPermanent || b == &actSpearTrap || b == &actArrowTrap || b == &actMagicTrap || b == &actMagicTrapCeiling || b == &actBeartrap || b == &actSummonTrap || b == &actBoulderTrap || b == &actBoulderTrapHole
					|| b == &actBoulderTrapEast || b == &actBoulderTrapWest || b == &actBoulderTrapSouth || b == &actBoulderTrapNorth;
				if ( (trap || (b == &actLadder && entityDist(e, me()) < 130)) && std::find(gone.begin(), gone.end(), e) == gone.end() ) { gone.push_back(e); }
			}
			for ( Entity* e : gone ) { list_RemoveNode(e->mynode); }
			st()->MAXHP = 200; st()->MAXMP = 100; keepAlive();
		});
		wait(20);
	}
	void extras(Monster kind, std::vector<std::array<real_t, 2>> at, int hp = 3000, bool back = false)
	{
		once([=]() { for ( int i = 0; i < 4; ++i ) { cast1[i] = i < (int)at.size() ? dummy(at[i][0], back, hp, kind, true, at[i][1]) : 0; if ( Entity* e = uidToEntity(cast1[i]) ) { e->getStats()->helmet = nullptr; e->getStats()->cloak = nullptr; } } });
		wait(25);
	}
	void hit1(int pose, int who = 0, bool fatal = false) { once([=]() { Entity* e = uidToEntity(cast1[who]); if ( e && fatal ) { e->getStats()->HP = 1; } if ( e ) { me()->yaw = atan2(e->y - me()->y, e->x - me()->x); } me()->attack(pose, Stat::getMaxAttackCharge(st()), e); }); }
	void home() { once([]() { me()->x = ax; me()->y = ay; me()->yaw = atan2(wayY, wayX); keepAlive(); }); }

	void scenarioTease()
	{
		const int who = atoi(getenv("MODTEST") + strlen("tease"));
		clearFloor();
		if ( who == 6 ) // Gambler : un plan par effet, g01 a g23
		{
			stage(17, 6, 3);
			once([]() { addSpell(SPELL_FORCEBOLT, 0, true); });
			wait(150);
			struct Plan { int spell, hand; };
			std::vector<Plan> plans = { { SPELL_CARD_THROW, 0 }, { SPELL_CARD_FAN, 0 }, { SPELL_CARD_FAN, 11 }, { SPELL_SHOWDOWN, 14 }, { -1, 0 } };
			for ( int k = 1; k <= 17; ++k ) { plans.push_back({ SPELL_FORCEBOLT, k }); }
			int n = 0;
			for ( const Plan plan : plans )
			{
				home(); once([]() { st()->MAXHP = 200; st()->HP = 120; st()->MAXMP = 100; st()->MP = 100; setDraw({}, 0); });
				setPreys();
				once([=]() {
					std::vector<int> pool; for ( int i = 1; i <= 52; i += 3 ) { pool.push_back(i); }
					if ( plan.hand && plan.spell != SPELL_SHOWDOWN ) { setDeck(pool, { { plan.spell, allHands().at(plan.hand) } }); } else if ( plan.hand ) { std::vector<int> all; for ( int i = 1; i <= 52; ++i ) { all.push_back(i); } setDeck(all, { { SPELL_SHOWDOWN, allHands().at(plan.hand) }, { 0xFFC, { C_ + 2, C_ + 5, C_ + 9, C_ + 12 } } }); } else { setDeck(pool); }
					if ( plan.spell == SPELL_SHOWDOWN ) { setDraw({ S_ + 13, H_ + 8, C_ + 3 }); }
				});
				wait(5);
				film(f("g%02d", ++n), [](real_t t) { return Eye{ mix(-1.9, -1.5, t / 4), 0.75, -4.5, 2.8, 0, 0.13 }; });
				wait(25);
				once([=]() {
					keepAlive(); st()->HP = 120;
					if ( plan.spell < 0 ) { clicking = true; } else { castNowOf(plan.spell); }
				});
				wait(plan.spell < 0 ? 75 : 20);
				once([]() { clicking = false; });
				wait(plan.spell < 0 ? 75 : 140);
				cut();
				removeAll(); wait(8);
			}
			return;
		}
		if ( who == 1 ) // Sanctifier, les poings en feu
		{
			stage(17, 3, 2);
			castJudgement();
			home();
			film("sanct_a", orbit(0, 0, 2.3, 1.45, -0.6, 0.7, 0.5, -1.0, 0.0, 3.2)); wait(165); cut();
			extras(SKELETON, { { 1.0, 0 }, { 1.0, 0.95 }, { 1.0, -0.95 } }, 400);
			film("sanct_b", orbit(0.5, 0, 2.3, 1.9, -1.9, -2.5, -2.5, -1.5, 0.05, 4.5)); wait(20);
			hit1(1, 0); wait(24); hit1(2, 0, true); wait(26); hit1(3, 1); wait(24); hit1(1, 1, true); wait(28); hit1(2, 2, true); wait(60); cut();
		}
		else if ( who == 2 ) // Thanaturge et ses deux serviteurs
		{
			stage(27, 4, 2);
			once([]() { st()->INT = 40; st()->MP = st()->MAXMP = 200; }); cast(true); cast(true);
			home();
			once([]() { auto v = summons(); for ( int i = 0; i < (int)v.size() && i < 2; ++i ) { const int s = i ? -1 : 1; posed[v[i]->getUID()] = { me()->x - 4 * wayX - s * 13 * wayY, me()->y - 4 * wayY + s * 13 * wayX, me()->yaw }; v[i]->yaw = v[i]->monsterLookDir = me()->yaw; v[i]->setEffect(EFF_PARALYZED, true, 5000, false); v[i]->setEffect(EFF_STUNNED, true, 5000, false); } });
			film("thana_a", orbit(0, 0, 3.2, 2.2, 0.35, -0.2, 0.5, -1.0, 0.0, 3.4)); wait(175); cut();
			extras(GOBLIN, { { 3.4, 0 }, { 4.3, 0.1 } }, 8);
			film("thana_b", [](real_t t) { return Eye{ mix(-0.4, 2.4, (t - 0.5) / 1.1), 2.3, -1.0, mix(0.2, 2.8, (t - 0.5) / 1.1), 0, 0.02 }; });
			wait(30); once([]() { armMana(); me()->attack(MONSTER_POSE_RANGED_SHOOT1, Stat::getMaxAttackCharge(st()), nullptr); }); wait(110); cut();
			extras(GOBLIN, { { 3.4, 0 } }, 60);
			film("thana_c", orbit(0, 0, 2.6, 2.0, 0.42, 0.28, -0.5, -1.0, 0.0, 2.5));
			wait(30); once([]() { armMana(); me()->attack(MONSTER_POSE_RANGED_SHOOT1, Stat::getMaxAttackCharge(st()), nullptr); }); wait(90); cut();
		}
		else if ( who == 3 ) // Gunslinger
		{
			stage(7, 4, 2);
			home();
			film("fusil_a", orbit(0, 0, 2.3, 1.5, 0.9, -0.3, 0.5, -1.0, 0.0, 3)); wait(155); cut();
			extras(GOBLIN, { { 3.0, 0 }, { 3.6, 0.8 }, { 3.6, -0.8 } }, 40);
			once([]() { st()->MISC_FLAGS[SEAL_FLAG] = (st()->MISC_FLAGS[SEAL_FLAG] & 0x00FF0000) | 6; st()->MISC_FLAGS[CURSE_FLAG] = 0; });
			film("fusil_tir", [](real_t t) { return Eye{ mix(-1.7, -1.3, t / 3), 0.75, -3.5, 1.6, 0, 0.06 }; });
			for ( int i = 0; i < 4; ++i ) { wait(i ? 16 : 20); once([]() { clicking = true; }); wait(4); once([]() { clicking = false; }); }
			wait(60); cut(); removeAll();
			static const int ID[] = { SPELL_PLASMA_BURST, SPELL_SCORCHING_RAILGUN, SPELL_FROST_BOMB };
			static const char* NAMES[] = { "plasma", "railgun", "givre" };
			for ( int i = 0; i < 3; ++i )
			{
				extras(GOBLIN, { { 3.2, 0 }, { 3.9, 0.7 }, { 3.9, -0.7 } }, i == 1 ? 25 : 200);
				home(); once([=]() { st()->MISC_FLAGS[SEAL_FLAG] = 0x000A0000; st()->MISC_FLAGS[CURSE_FLAG] = (i + 1) << 20; st()->INT = 15; });
				film(f("fusil_%s", NAMES[i]), i == 1 ? orbit(1.7, 0, 2.7, 2.4, 1.9, 1.5, -1, -1, 0.02, 3) : orbit(1.6, 0, 2.9, 2.5, 2.3, 1.9, -4, -2, 0.06, 3));
				wait(25); once([=]() { ModClasses::castModSpell(me(), ID[i]); }); wait(115); cut();
				removeAll();
			}
		}
		else if ( who == 4 ) // Assassin
		{
			stage(12, 3, 2);
			once([]() { Item* second = newItem(ANELACE_SWORD, EXCELLENT, 0, 1, st()->weapon->appearance, true, nullptr); itemPickup(0, second); free(second); });
			wait(20);
			once([]() { if ( Item* second = bagged(ANELACE_SWORD) ) { useItem(second, 0); } });
			wait(40);
			home();
			film("assassin_a", orbit(0, 0, 2.2, 1.35, -0.9, 0.4, 0.8, -1.0, 0.0, 3)); wait(155); cut();
			extras(GOBLIN, { { 2.6, 0 }, { 2.9, 0.9 } }, 300, true);
			film("assassin_b", [](real_t t) { return Eye{ mix(1.6, 1.9, t / 2.5), mix(-2.6, -2.1, t / 2.5), -1.5, mix(0.9, 1.7, t / 1.2), 0, 0.02 }; });
			step([]() { if ( elapsed() < 32 && newTick() ) { me()->x += 0.88 * wayX; me()->y += 0.88 * wayY; } return elapsed() > 36; });
			hit1(1, 0); wait(16); hit1(2, 0, true); wait(30); hit1(3, 1, true); wait(60); cut();
		}
		else // Chronomancer et son Echo
		{
			stage(26, 3, 2);
			home();
			film("chrono_a", orbit(0, 0, 2.3, 1.5, 0.8, -0.4, 0.5, -1.0, 0.0, 3)); wait(155); cut();
			wait(170);
			extras(SKELETON, { { 1.1, 0 } }, 400);
			once([]() { echoRender = 0.55; });
			film("chrono_b", orbit(0.2, 0.4, 2.9, 2.6, 1.2, 0.8, -2, -1, 0.02, 5.5));
			wait(15); hit1(1); wait(20);
			step([]() { if ( elapsed() < 30 && newTick() ) { me()->x -= (0.75 * wayY + 0.65 * wayX); me()->y += (0.75 * wayX - 0.65 * wayY); } return elapsed() > 30; });
			once([]() { if ( Entity* e = uidToEntity(cast1[0]) ) { me()->yaw = atan2(e->y - me()->y, e->x - me()->x); } });
			wait(180); cut();
		}
	}
