	// Tenue noire de l'Assassin, dagues vues de dehors, Backstab x3, armes legendaires. Inclus par mod_tests.cpp.
	void lookFrom(real_t far_, real_t angle, real_t height = 0.0) // camera libre autour du joueur : 0 = de face
	{
		once([=]() {
			me()->skill[3] = 1;
			auto& cam = players[0]->camera();
			const real_t a = me()->yaw + angle;
			cam.x = me()->x / 16 + far_ * cos(a); cam.y = me()->y / 16 + far_ * sin(a);
			cam.z = me()->z * 2 - 2 - height; cam.ang = a + PI; cam.vang = 0.1 + height * 0.04;
		});
		wait(6);
	}
	void hoverBag(ItemType type, const std::string& picture) // un exemplaire pose dans le sac, survole
	{
		static ItemType t; static std::string p;
		once([=]() { t = type; p = picture; });
		step([]() { const SDL_Rect at = slotOf(bagged(t)); mousex = omousex = at.x; mousey = omousey = at.y; mousexrel = 1; inputs.getVirtualMouse(0)->draw_cursor = true; inputs.getVirtualMouse(0)->lastMovementFromController = false; return elapsed() > 45; });
		once([]() { pendingShot = "test_" + p + ".png"; });
		step([]() { const SDL_Rect at = slotOf(bagged(t)); mousex = omousex = at.x; mousey = omousey = at.y; mousexrel = 1; return pendingShot.empty() || elapsed() > 100; });
	}

	void scenarioTenue()
	{
		static Uint32 prey; static int before, plain, deadly;
		once([]() {
			Item* const worn[5] = { st()->helmet, st()->breastplate, st()->gloves, st()->shoes, st()->cloak };
			const int due[5] = { 1, 2, 1, 1, 1 };
			std::string names; bool all = true; int ac = 0;
			for ( int i = 0; i < 5; ++i ) { all = all && worn[i] && ModClasses::relicName(worn[i]) && worn[i]->armorGetAC(st()) == due[i]; ac += worn[i] ? worn[i]->armorGetAC(st()) : 0; names += f("%s (%d) ", worn[i] ? worn[i]->getName() : "-", worn[i] ? worn[i]->armorGetAC(st()) : 0); }
			check(all && ac == 6, "tenue noire portee : 1 CA partout, 2 pour le plastron", names);
			check(st()->STR == -1 && st()->DEX == 2 && st()->CON == -1 && st()->CHR == -1 && st()->INT == 0 && st()->PER == 0, "DEX 2, FOR -1, CON -1, CHR -1, rien d'autre", f("%d %d %d %d %d %d", st()->STR, st()->DEX, st()->CON, st()->INT, st()->PER, st()->CHR));
			check(statGetDEX(st(), me()) == 4, "+1 DEX sur la capuche et sur le plastron", f("%d", statGetDEX(st(), me())));
			check(ModClasses::hiddenIdentity(0) == ModClasses::HOOD_IDENTITY, "la capuche cache l'identite");
			Item* hood = st()->helmet; st()->helmet = nullptr;
			check(ModClasses::hiddenIdentity(0) == 0 && statGetDEX(st(), me()) == 3, "sans la capuche : reconnu, 3 DEX");
			st()->helmet = hood;
			Item* second = newItem(ANELACE_SWORD, EXCELLENT, 0, 1, st()->weapon->appearance, true, nullptr);
			itemPickup(0, second); free(second); // comme un vrai ramassage : elle recoit son apparence propre
		});
		clearFloor();
		once([]() { corridor(5); keepAlive(); });
		wait(30);
		once([]() { if ( Item* second = bagged(ANELACE_SWORD) ) { useItem(second, 0); } });
		wait(40);
		shot("tenue_premiere_personne");
		once([]() { check(ModClasses::leftDagger(0), "deux dagues en main"); });
		static const char* const SIDES[] = { "face", "trois_quarts", "profil_droit", "dos", "profil_gauche" };
		static const real_t ANGLES[] = { 0.0, 0.7, PI / 2, PI, -PI / 2 };
		for ( int i = 0; i < 5; ++i ) { lookFrom(1.05, ANGLES[i]); shot(f("tenue_%s", SIDES[i])); }
		for ( int i = 0; i < 3; ++i ) // pendant les coups
		{
			lookFrom(1.05, i == 1 ? PI / 2 : 0.5);
			once([=]() { me()->attack(i + 1, 0, nullptr); });
			wait(4);
			shot(f("tenue_frappe_%d", i + 1));
			wait(25);
		}
		once([]() { me()->skill[3] = 0; players[0]->openStatusScreen(GUI_MODE_INVENTORY, INVENTORY_MODE_ITEM); for ( Item* i : { st()->helmet, st()->breastplate } ) { newItem(i->type, SERVICABLE, 0, 1, i->appearance, true, &st()->inventory); } });
		wait(40);
		step([]() { static int again = 0; return ++again > 1; });
		once([]() { for ( node_t* n = st()->inventory.first; n; n = n->next ) { Item* i = (Item*)n->element; if ( i == st()->helmet || i == st()->breastplate ) { continue; } } });
		for ( ItemType t : { HAT_HOOD_RED, SILVER_DOUBLET } )
		{
			step([=]() { Item* i = nullptr; for ( int k = 0; Item* x = find(t, k); ++k ) { if ( x != st()->helmet && x != st()->breastplate ) { i = x; } } const SDL_Rect at = slotOf(i); mousex = omousex = at.x; mousey = omousey = at.y; mousexrel = 1; inputs.getVirtualMouse(0)->draw_cursor = true; inputs.getVirtualMouse(0)->lastMovementFromController = false; if ( elapsed() == 45 ) { pendingShot = t == HAT_HOOD_RED ? "test_tenue_infobulle_capuche.png" : "test_tenue_infobulle_plastron.png"; } return elapsed() > 60; });
		}
		once([]() { players[0]->closeAllGUIs(CLOSEGUI_ENABLE_SHOOTMODE, CLOSEGUI_CLOSE_ALL); });
		wait(20);
		// Backstab : x2 a 20 DEX, x3 a 21 (la tenue en donne deux)
		for ( int pass = 0; pass < 2; ++pass )
		{
			once([=]() { corridor(5); keepAlive(); st()->STR = 60; st()->DEX = pass ? 19 : 18; sneaking = true; });
			wait(pass ? 330 : 30);
			once([]() { prey = dummy(1.2, true, 1000, GOBLIN); });
			wait(12);
			once([]() { before = hpOf(prey); clicking = true; });
			wait(3);
			once([]() { clicking = false; });
			wait(8);
			once([=]() { (pass ? deadly : plain) = before - hpOf(prey) - 70; }); // sans les 7 % des PV max
			removeAll();
		}
		once([]() { check(plain > 60 && fabs(deadly / (real_t)plain - 1.5) < 0.05, "21 DEX : le critique du Backstab passe de x2 a x3", f("%d puis %d degats, hors 7 %% des PV max", plain, deadly)); sneaking = false; });
		wait(20);
		nextFloor();
		once([]() { check(st()->breastplate && ModClasses::relicName(st()->breastplate) && ModClasses::hiddenIdentity(0) != 0, "la tenue suit a l'etage suivant"); });
	}

	static bool has(Uint32 uid, int effect) { Entity* e = uidToEntity(uid); return e && e->getStats()->getEffectActive(effect); }
	static bool dazed(Uint32 uid) { Entity* e = uidToEntity(uid); const int left = e ? e->getStats()->EFFECTS_TIMERS[EFF_STUNNED] : 0; return left > 0 && left <= 100; } // les cibles d'essai sont deja figees, pour bien plus longtemps
	static int powerOf(Uint32 uid) { Entity* e = uidToEntity(uid); return e ? Entity::getAttack(e, e->getStats(), false) : 0; }

	// Gambanteinn : ordinaire il lance la foudre, Giga sanctifie il ouvre le Maelstrom
	void scenarioBaton()
	{
		static Uint32 prey, side[2]; static int before; static real_t apart; static Item* arm;
		const auto gap = []() { Entity* a = uidToEntity(side[0]); Entity* b = uidToEntity(side[1]); return a && b ? hypot(a->x - b->x, a->y - b->y) : 0.0; };
		clearFloor();
		once([=]() {
			arm = nullptr;
			const Uint32 look = ModClasses::testRelic(MAGICSTAFF_LIGHTNING);
			for ( int i = 0; i < 6000 && !arm; ++i )
			{
				st()->MISC_FLAGS[SEAL_FLAG] = ModClasses::MAX_SEALS; Item* x = newItem(MAGICSTAFF_LIGHTNING, EXCELLENT, 0, 1, look, true, nullptr); bless(x);
				if ( ModClasses::isGiga(x) ) { arm = newItem(MAGICSTAFF_LIGHTNING, EXCELLENT, x->beatitude, 1, x->appearance, true, &st()->inventory); }
				free(x);
			}
			check(arm && ModClasses::legendStaff(arm), "Gambanteinn Giga obtenu");
			corridor(8); keepAlive(); st()->shield = nullptr; st()->GOLD = 0;
			st()->weapon = newItem(MAGICSTAFF_LIGHTNING, EXCELLENT, 0, 1, look, true, &st()->inventory);
			prey = dummy(3.0, false, 1000);
			side[0] = dummy(3.0, false, 1000, GOBLIN, true, 1.1); side[1] = dummy(3.0, false, 1000, GOBLIN, true, -1.1);
		});
		wait(300);
		shot("baton_main");
		once([=]() { before = hpOf(prey); apart = gap(); me()->attack(1, 0, nullptr); });
		wait(60);
		once([=]() { check(hpOf(prey) < before && popup("Maelstrom") == "", "baton ordinaire : la foudre, pas de tourbillon", f("%d degats", before - hpOf(prey))); st()->weapon = arm; before = hpOf(prey); apart = gap(); });
		wait(40);
		once([=]() { me()->attack(1, 0, nullptr); });
		wait(20);
		shot("baton_maelstrom_1");
		wait(30);
		shot("baton_maelstrom_2");
		wait(70);
		once([=]() {
			check(before - hpOf(prey) >= 120, "Maelstrom : quatre fois 3 % des PV max", f("%d degats", before - hpOf(prey)));
			check(gap() < apart - 4.0, "les ennemis sont tires vers le centre", f("%.1f puis %.1f", apart, gap()));
			check(popup("Maelstrom") != "", "annonce du total", popup("Maelstrom"));
			check(st()->weapon && st()->weapon->status == EXCELLENT, "le baton ne s'use pas");
		});
		once([]() { players[0]->openStatusScreen(GUI_MODE_INVENTORY, INVENTORY_MODE_ITEM); st()->weapon = nullptr; });
		wait(40);
		step([=]() { const SDL_Rect at = slotOf(arm); mousex = omousex = at.x; mousey = omousey = at.y; mousexrel = 1; inputs.getVirtualMouse(0)->draw_cursor = true; inputs.getVirtualMouse(0)->lastMovementFromController = false; if ( elapsed() == 45 ) { pendingShot = "test_baton_infobulle.png"; } return elapsed() > 60; });
	}

	void scenarioLegendes()
	{
		struct One { ItemType type; const char *file, *say; int percent; const char* fr; };
		static const One ALL[5] = { { ARTIFACT_SPEAR, "gungnir", "Wormhole", 12, "Trou de ver" }, { ARTIFACT_SWORD, "dyrnwyn", "Pillar of Light", 8, "Pilier de lumière" }, { ARTIFACT_MACE, "sharur", "Thunderclap", 8, "Coup de tonnerre" }, { ARTIFACT_AXE, "parashu", "Sundering Cleave", 10, "Fendoir divin" }, { ARTIFACT_BOW, "khryselakatos", "Falling Star", 10, "Étoile filante" } };
		static Uint32 prey, side[2]; static int before, first, second, beside[2], hp0, exp1, exp2, force[2]; static Item* arm;
		clearFloor();
		const int only = atoi(getenv("MODTEST") + strlen("legendes")); // legendes1 a legendes5 : une arme par partie, en parallele
		for ( int k = 0; k < 5; ++k )
		{
			if ( only && k != only - 1 ) { continue; }
			const One one = ALL[k];
			const bool bow = one.type == ARTIFACT_BOW;
			once([=]() {
				arm = nullptr;
				for ( int i = 0; i < 6000 && !arm; ++i )
				{
					st()->MISC_FLAGS[SEAL_FLAG] = ModClasses::MAX_SEALS;
					Item* x = newItem(one.type, EXCELLENT, 1, 1, i, true, nullptr); bless(x);
					if ( ModClasses::isGiga(x) && ModClasses::sanctifiedEffect(x) != ModClasses::SANCT_FERVOR ) { // Ferveur soigne aussi : il fausserait la mesure
					 arm = newItem(one.type, EXCELLENT, x->beatitude, 1, x->appearance, true, &st()->inventory); }
					free(x);
				}
				check(arm && arm->beatitude == 6, f("%s : version Giga obtenue, +1 devient +6", one.file).c_str(), f("+%d", arm ? arm->beatitude : 0));
				corridor(6); keepAlive(); st()->STR = 5; st()->DEX = 5; st()->EXP = 0;
				Item* plain = newItem(one.type, EXCELLENT, 0, 1, 0, true, &st()->inventory);
				st()->weapon = plain; if ( st()->shield ) { st()->shield = nullptr; }
				st()->GOLD = 0;
				prey = dummy(bow ? 1.5 : 1.2, false, 1000);
				side[0] = dummy(bow ? 1.5 : 1.2, false, 1000, GOBLIN, true, 0.9); side[1] = dummy(bow ? 1.5 : 1.2, false, 1000, GOBLIN, true, -0.9);
				turbo = 7;
			});
			wait(300); // l'annonce de la version Giga s'efface
			once([]() { turbo = 0; });
			wait(10);
			auto strike = [=]() { bow ? me()->attack(MONSTER_POSE_RANGED_SHOOT1, Stat::getMaxAttackCharge(st()), nullptr) : me()->attack(1, Stat::getMaxAttackCharge(st()), uidToEntity(prey)); };
			once([=]() { before = hpOf(prey); strike(); });
			wait(bow ? 16 : 3);
			once([=]() { check(popup(one.say) == "" && popup(one.fr) == "" && hpOf(prey) < before, f("%s ordinaire : aucun pouvoir", one.file).c_str(), f("%d degats", before - hpOf(prey))); st()->weapon = arm; keepAlive(); st()->MAXHP = 100; hp0 = st()->HP = 10; before = hpOf(prey); force[0] = powerOf(prey); for ( int i = 0; i < 2; ++i ) { beside[i] = hpOf(side[i]); } });
			wait(40);
			once([=]() { strike(); });
			if ( bow ) { step([=]() { return hpOf(prey) < before - 60 || elapsed() > 40; }); }
			wait(4);
			shot(f("legende_%s_1", one.file));
			wait(5);
			shot(f("legende_%s_2", one.file));
			if ( bow ) // l'etoile bondit, puis eclate
			{
				once([=]() { check(popup(one.say) + popup(one.fr) == "", "l'annonce attend la fin des rebonds"); });
				wait(6);
				shot("legende_khryselakatos_confettis_1");
				wait(8);
				shot("legende_khryselakatos_confettis_2");
				wait(14);
				shot("legende_khryselakatos_confettis_3");
			}
			once([=]() {
				first = before - hpOf(prey);
				const int due = 1000 * one.percent / 100;
				const std::string said = popup(one.say) + popup(one.fr);
				check(first > due && said != "", f("%s : %s, %d %% des PV max en plus du coup", one.file, one.say, one.percent).c_str(), f("%d degats, annonce « %s »", first, said.c_str()));
				const int a = beside[0] - hpOf(side[0]), b = beside[1] - hpOf(side[1]);
				const bool pillar = one.type == ARTIFACT_SWORD;
				const int healed = st()->HP - hp0, bled = has(prey, EFF_BLEEDING) ? 1000 / 30 : 0, owed = pillar ? 10 : (first + a + b - bled) * 3 / 100; // le saignement du jeu de base ne vient pas du pouvoir
				check(healed >= owed && healed <= owed + 2, pillar ? "soigne de 10 % des PV max" : "soigne de 3 % des degats", f("+%d PV pour %d degats", healed, first + a + b));
				if ( bow ) { check(a == 50 && b == 50, "l'etoile rebondit : 5 % des PV max a chacun, une seule fois", f("%d et %d", a, b)); }
				else { check(pillar ? a >= due && b >= due : a < due && b < due, pillar ? "les voisins sont touches aussi" : "seule la cible est touchee", f("%d et %d", a, b)); }
				force[1] = powerOf(prey);
				const bool weak = has(prey, EFF_WEAKNESS) && has(side[0], EFF_WEAKNESS) && has(side[1], EFF_WEAKNESS), stun = dazed(prey);
				check(weak == pillar && stun == (one.type == ARTIFACT_MACE), pillar ? "toute la zone est affaiblie" : stun ? "la cible est etourdie" : "ni affaiblie, ni etourdie", f("Weakness %d, Stun %d", weak, stun));
				if ( pillar ) { check(fabs(force[1] / (real_t)std::max(1, force[0]) - 0.7) < 0.08, "un ennemi affaibli frappe 30 % moins fort", f("%d puis %d", force[0], force[1])); }
				if ( stun ) { check(!dazed(side[0]) && !dazed(side[1]), "un seul ennemi est etourdi"); }
			});
			wait(12);
			shot(f("legende_%s_3", one.file));
			if ( one.type == ARTIFACT_MACE )
			{
				wait(95);
				once([=]() { check(!has(prey, EFF_STUNNED), "l'etourdissement cesse apres 2 s"); });
			}
			wait(20);
			once([=]() { check(shown("mod legend") && wordOf("mod legend", "legend text").find(" s") != std::string::npos, "recharge affichee", wordOf("mod legend", "legend text")); if ( Entity* e = uidToEntity(prey) ) { e->getStats()->clearEffect(EFF_BLEEDING); e->flags[BURNING] = false; } before = hpOf(prey); strike(); });
			wait(bow ? 16 : 3);
			once([=]() { second = before - hpOf(prey); check(second < first - 1000 * one.percent / 200, "pas de second pouvoir avant 12 s", f("%d puis %d", first, second)); });
			removeAll();
			once([]() { turbo = 7; });
			wait(610);
			once([=]() { turbo = 0; check(wordOf("mod legend", "legend text") == "" && shown("mod legend"), "pret apres 12 s"); });
			if ( !bow ) // l'experience n'est comptee qu'une fois
			{
				once([=]() { corridor(6); keepAlive(); st()->LVL = 1; st()->EXP = 0; prey = dummy(1.2, false, 1000); });
				wait(8);
				once([=]() { if ( Entity* e = uidToEntity(prey) ) { e->getStats()->HP = 60; } strike(); });
				wait(10);
				once([=]() { exp1 = st()->EXP + 100 * (st()->LVL - 1); st()->LVL = 1; st()->EXP = 0; prey = dummy(1.2, false, 1000); });
				wait(8);
				once([=]() { if ( Entity* e = uidToEntity(prey) ) { e->getStats()->HP = 1; } strike(); });
				wait(10);
				once([=]() { exp2 = st()->EXP + 100 * (st()->LVL - 1); check(exp1 > 0 && exp1 < exp2 * 1.4, "tue par le pouvoir : l'experience d'un seul ennemi", f("%d contre %d", exp1, exp2)); });
				removeAll();
				once([]() { turbo = 7; });
				wait(610);
				once([]() { turbo = 0; });
			}
			once([=]() { st()->weapon = nullptr; players[0]->openStatusScreen(GUI_MODE_INVENTORY, INVENTORY_MODE_ITEM); });
			wait(40);
			step([=]() { const SDL_Rect at = slotOf(arm); mousex = omousex = at.x; mousey = omousey = at.y; mousexrel = 1; inputs.getVirtualMouse(0)->draw_cursor = true; inputs.getVirtualMouse(0)->lastMovementFromController = false; if ( elapsed() == 45 ) { pendingShot = f("test_legende_%s_infobulle.png", one.file); } return elapsed() > 60; });
			once([]() { players[0]->closeAllGUIs(CLOSEGUI_ENABLE_SHOOTMODE, CLOSEGUI_CLOSE_ALL); while ( Item* i = find(arm->type) ) { list_RemoveNode(i->node); if ( i == arm ) { break; } } });
			wait(15);
		}
	}
