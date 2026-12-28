	// L'Echo des tirs et des sorts, Time Rift pose au sol, et ce que l'Assassin cache peut faire. Inclus par mod_tests.cpp, dans son espace de noms anonyme.
	real_t floorPitch(real_t away) { return atan((7.5 - me()->z) / away); }	// regarder le sol a cette distance

	void aimedRift(real_t away) // le vrai geste : incanter, viser le sol, attaquer
	{
		once([=]() { me()->pitch = floorPitch(away); castSpellInit(me()->getUID(), getSpellFromID(SPELL_TIME_RIFT), false, false); });
		step([=]() { me()->pitch = floorPitch(away); return cast_animation[0].spellWaitingAttackInput() || elapsed() > 200; });
	}

	void scenarioChronoTir()
	{
		static Uint32 prey, other; static int before, first, second, third; static Uint32 at1, at2; static Item* kept;
		clearFloor();
		once([]() {
			corridor(9);
			Item* plain = newItem(QUARTERSTAFF, st()->weapon->status, 0, 1, 0, true, nullptr);
			check(st()->weapon->weaponGetAttack(st()) == 6 && plain->weaponGetAttack(st()) == 4, "le Clockhand Staff : 6 d'attaque, un baton ordinaire en garde 4", f("%d et %d", st()->weapon->weaponGetAttack(st()), plain->weaponGetAttack(st())));
			free(plain);
			kept = st()->weapon;
		});
		wait(60);
		for ( int k = 0; k < 4; ++k ) // arc, arme de jet, sort, et le sort baton en main
		{
			static const char* const NAMES[] = { "fleche", "arme de jet", "sort", "sort, baton en main" };
			static const int SHARE[] = { 45, 45, 45, 55 };	// le chapeau : +5
			once([=]() {
				keepAlive(); st()->MP = st()->MAXMP = 100; me()->pitch = 0; st()->setProficiency(PRO_SORCERY, 60);
				prey = dummy(3.5, false, 3000);
				if ( Entity* e = uidToEntity(prey) ) { e->getStats()->shield = e->getStats()->cloak = e->getStats()->amulet = nullptr; } // rien pour renvoyer un sort
				st()->weapon = k == 0 ? newItem(SHORTBOW, EXCELLENT, 0, 1, 0, true, nullptr) : k == 1 ? newItem(IRON_DAGGER, EXCELLENT, 0, 5, 0, true, nullptr) : k == 2 ? nullptr : kept;
				before = first = second = third = 0; at1 = at2 = 0;
			});
			wait(8);
			once([=]() { before = hpOf(prey); if ( k < 2 ) { me()->attack(k ? 1 : 0, Stat::getMaxAttackCharge(st()), nullptr); } else { castSpell(me()->getUID(), getSpellFromID(SPELL_FORCEBOLT), false, false); } });
			step([=]() {
				if ( Entity* e = uidToEntity(prey) ) { e->getStats()->clearEffect(EFF_BLEEDING); }
				const int now = hpOf(prey);
				if ( now < before )
				{
					(at1 == 0 ? first : at2 == 0 ? second : third) += before - now;
					if ( !at1 ) { at1 = ticks; } else if ( !at2 ) { at2 = ticks; }
					before = now;
				}
				if ( at1 && !at2 && ticks - at1 == 32 && pendingShot.empty() ) { pendingShot = f("test_chronotir_%d.png", k); }
				return elapsed() > 260;
			});
			once([=]() {
				const int want = std::max(1, (int)std::lround(first * SHARE[k] / 100.0));
				check(first > 0 && abs(second - want) <= 1 && at2 - at1 >= 34 && at2 - at1 <= 37 && third == 0, f("l'Echo refait : %s", NAMES[k]).c_str(), f("%d puis %d (attendu %d) apres %d ticks, ensuite %d", first, second, want, (int)(at2 - at1), third));
				st()->weapon = kept;
			});
			removeAll();
		}
		// la cible tuee : l'Echo prend la plus proche
		once([]() { keepAlive(); st()->INT = 10; prey = dummy(3.0, false, 1); other = dummy(3.0, false, 900, GOBLIN, true, 0.9); before = hpOf(other); castSpell(me()->getUID(), getSpellFromID(SPELL_FORCEBOLT), false, false); });
		wait(90);
		once([]() { check(hpOf(prey) <= 0 && hpOf(other) < before, "cible deja morte : l'Echo vise la plus proche", f("%d PV puis %d", before, hpOf(other))); });
		removeAll();
		// Time Rift, pose au sol
		for ( int k = 0; k < 3; ++k )
		{
			static const real_t WHERE[] = { 32.0, 58.0, 200.0 };	// deux cases, presque quatre, et bien trop loin
			once([=]() { corridor(9); keepAlive(); st()->INT = 3; st()->MP = st()->MAXMP = 100; prey = dummy(k == 0 ? 2.0 : 3.7, false, 3000); other = dummy(k == 0 ? 5.0 : k == 1 ? 1.2 : 6.5, false, 3000); });
			wait(6);
			aimedRift(WHERE[k]);
			wait(6);
			once([=]() {
				const spellcasting_animation_manager_t& cast = cast_animation[0]; const Entity* mark = players[0]->hud.magicRangefinder;
				const real_t away = hypot(cast.target_x - me()->x, cast.target_y - me()->y);
				check(cast.spellWaitingAttackInput() && mark && !mark->flags[INVISIBLE] && away <= 65.5 && (k == 2 || fabs(away - WHERE[k]) < 9), f("Time Rift : le cercle du jeu suit le regard (%.0f)", WHERE[k]).c_str(), f("a %.0f unites, marque %d", away, mark ? (int)!mark->flags[INVISIBLE] : -1));
				check(hpOf(prey) == 3000, "rien ne part avant d'attaquer");
				pendingShot = f("test_chronotir_vise%d.png", k); // le cercle au sol
			});
			wait(6);
			once([]() { clicking = true; });
			wait(6);
			once([]() { clicking = false; });
			step([]() { return hpOf(prey) < 3000 || hpOf(other) < 3000 || elapsed() > 100; });
			wait(3);
			once([=]() { pendingShot = f("test_chronotir_faille%d.png", k); });
			once([=]() { first = 3000 - hpOf(prey); check(first > 0 && hpOf(other) == 3000, k == 2 ? "vise trop loin : elle s'ouvre a quatre cases, pas plus" : "la faille s'ouvre la ou il vise, pas sur le premier ennemi", f("%d degats, l'autre %d PV, %d PM", first, hpOf(other), st()->MP)); });
			wait(50);
			once([=]() { const int again = 3000 - hpOf(prey) - first, want = (int)std::lround(std::lround(first * 0.55) * 1.2); check(abs(again - want) <= 2, "l'Echo la rouvre au meme endroit", f("%d, attendu %d", again, want)); me()->pitch = 0; });
			removeAll();
		}
		// une demande truquee venue d'un invite ne passe ni la portee ni un mur
		once([]() {
			corridor(9); keepAlive(); prey = dummy(7.0, false, 3000);
			CastSpellProps_t aim; aim.caster_x = me()->x; aim.caster_y = me()->y; aim.target_x = me()->x + 112 * wayX; aim.target_y = me()->y + 112 * wayY;
			castSpell(me()->getUID(), getSpellFromID(SPELL_TIME_RIFT), false, false, false, &aim);
		});
		wait(60);
		once([]() { check(hpOf(prey) == 3000, "le serveur garde la portee de quatre cases", f("%d PV", hpOf(prey))); });
		removeAll();
		aimedRift(40.0); // le cercle seul, sans personne devant
		wait(12);
		once([]() { pendingShot = "test_chronotir_cercle.png"; });
		wait(4);
		once([]() { clicking = true; });
		wait(6);
		once([]() { clicking = false; });
		wait(60);
		once([]() { me()->pitch = 0; });
		once([]() { players[0]->openStatusScreen(GUI_MODE_INVENTORY, INVENTORY_MODE_SPELL); });
		wait(30);
		once([]() { players[0]->inventoryUI.itemTooltipDisplay.expanded = true; });
		hover(85, 262, "chronotir_infobulle_faille");
		once([]() { players[0]->inventory_mode = INVENTORY_MODE_ITEM; });
		wait(20);
		for ( int k = 0; k < 2; ++k )
		{
			once([=]() { players[0]->inventoryUI.itemTooltipDisplay.expanded = k == 1; });
			step([=]() { const SDL_Rect at = weaponSlot(); mousex = omousex = at.x; mousey = omousey = at.y; mousexrel = 1; inputs.getVirtualMouse(0)->draw_cursor = true; inputs.getVirtualMouse(0)->lastMovementFromController = false; if ( elapsed() == 60 ) { pendingShot = f("test_chronotir_infobulle_baton%d.png", k); } return elapsed() > 75; });
		}
		once([]() { players[0]->closeAllGUIs(CLOSEGUI_ENABLE_SHOOTMODE, CLOSEGUI_CLOSE_ALL); });
	}

	void scenarioChronoTenue() // chapeau +5 %, robe : l'Echo lance les sorts appris, gants et bottes : 1 d'armure
	{
		static Uint32 prey; static int before, first, second, third; static Uint32 at1, at2; static Item* robe;
		once([]() {
			const auto is = [](const Item* i, int type) { return i && i->type == type && ModClasses::relicName(i); };
			check(is(st()->helmet, HOOD_TEAL) && is(st()->breastplate, TUNIC_BLOUSE) && is(st()->gloves, GAUNTLETS) && is(st()->shoes, STEEL_BOOTS) && is(st()->cloak, CLOAK), "la tenue entiere est portee");
			check(st()->helmet->armorGetAC(st()) == 0 && st()->breastplate->armorGetAC(st()) == 0 && st()->gloves->armorGetAC(st()) == 1 && st()->shoes->armorGetAC(st()) == 1, "gants et bottes : 1 d'armure chacun", f("%d %d %d %d", st()->helmet->armorGetAC(st()), st()->breastplate->armorGetAC(st()), st()->gloves->armorGetAC(st()), st()->shoes->armorGetAC(st())));
			robe = st()->breastplate;
		});
		clearFloor();
		once([]() { corridor(9); });
		wait(60);
		once([]() { check(wordOf("mod time gauge", "echo text").find("55%") != std::string::npos, "jauge : Echo a 55 %", wordOf("mod time gauge", "echo text")); });
		outside(true, 2.6); shot("tenue_dos"); once([]() { me()->yaw += PI; }); wait(10); shot("tenue_face"); once([]() { me()->yaw -= PI; }); outside(false);
		static const int CAST[] = { SPELL_FORCEBOLT, SPELL_FORCEBOLT, SPELL_FIREBALL, SPELL_FORCEBOLT, SPELL_FORCEBOLT };
		for ( int k = 0; k < 5; ++k ) // avec la robe, puis sans, puis a cote : l'Echo relance meme un sort qui n'a rien touche
		{
			once([=]() {
				if ( !me() ) { check(false, "mort pendant le test"); current = steps.size(); return; }
				keepAlive(); st()->MP = st()->MAXMP = 100; me()->pitch = 0; for ( int p : { PRO_SORCERY, PRO_MYSTICISM, PRO_THAUMATURGY } ) { st()->setProficiency(p, 60); }
				st()->breastplate = k == 3 ? nullptr : robe;
				prey = dummy(3.0, false, 3000);
				if ( Entity* e = uidToEntity(prey) ) { e->getStats()->shield = e->getStats()->cloak = e->getStats()->amulet = nullptr; }
				before = 3000; first = second = third = 0; at1 = at2 = 0;
			});
			wait(8);
			once([=]() {
				if ( Entity* e = uidToEntity(prey) ) { e->getStats()->shield = e->getStats()->cloak = e->getStats()->amulet = nullptr; } castSpell(me()->getUID(), getSpellFromID(CAST[k]), false, false, false, nullptr);
				before = hpOf(prey);
			});
			step([=]() {
				Entity* e = uidToEntity(prey);
				if ( e ) { e->flags[BURNING] = false; e->getStats()->clearEffect(EFF_BLEEDING); }
				const int now = hpOf(prey);
				if ( now < before ) { (at1 == 0 || ticks - at1 < 12 ? first : at2 == 0 || ticks - at2 < 12 ? second : third) += before - now; if ( !at1 ) { at1 = ticks; } else if ( !at2 && ticks - at1 >= 12 ) { at2 = ticks; } before = now; }
				if ( elapsed() == 42 ) { pendingShot = f("test_tenue_sort%d.png", k); }
				return elapsed() > 200;
			});
			once([=]() { if ( !first ) { Entity* e = uidToEntity(prey); Stat* s = e ? e->getStats() : nullptr; say("      rate : cible %d, %.1f cases, %d PV, casque %d, plastron %d, arme %d, masque %d", e != nullptr, e ? hypot(e->x - me()->x, e->y - me()->y) / 16 : -1.0, hpOf(prey), s && s->helmet ? s->helmet->type : -1, s && s->breastplate ? s->breastplate->type : -1, s && s->weapon ? s->weapon->type : -1, s && s->mask ? s->mask->type : -1); } });
			once([=]() { const int want = (int)std::lround(first * 0.55); check(first > 0 && abs(second - want) <= std::max(2, want / 5) && third == 0, f("%s%s : l'Echo le relance a 55 %%", getSpellFromID(CAST[k])->getSpellName(), k == 3 ? ", sans la robe" : "").c_str(), f("%d puis %d (attendu %d) apres %d ticks, ensuite %d, %d PM", first, second, want, (int)(at2 - at1), third, st()->MP)); });
			removeAll();
		}
		static int sums[4]; // sorts de zone : meme total avec la robe (l'Echo relance) que sans (l'Echo refait les degats)
		once([]() { sums[0] = sums[1] = sums[2] = sums[3] = 0; });
		for ( int k = 0; k < 12; ++k )
		{
			const int kind = k % 4;
			once([=]() {
				if ( !me() ) { check(false, "mort pendant le test"); current = steps.size(); return; }
				keepAlive(); st()->HP = st()->MAXHP = 500; st()->MP = st()->MAXMP = 100; st()->breastplate = kind % 2 ? nullptr : robe;
				prey = dummy(3.0, false, 3000); before = 3000;
				CastSpellProps_t aim; aim.caster_x = me()->x; aim.caster_y = me()->y; aim.target_x = me()->x + 48 * wayX; aim.target_y = me()->y + 48 * wayY;
				castSpell(me()->getUID(), getSpellFromID(kind < 2 ? SPELL_LIGHTNING : SPELL_METEOR), false, false, false, &aim);
			});
			step([]() { if ( Entity* e = uidToEntity(prey) ) { e->flags[BURNING] = false; } return elapsed() > 170; });
			once([=]() { sums[kind] += 3000 - hpOf(prey); say("      %s, %s : %d degats, moi %d PV", kind < 2 ? "Lightning" : "Meteor", kind % 2 ? "sans robe" : "robe", 3000 - hpOf(prey), st() ? st()->HP : -1); });
			removeAll();
		}
		for ( int k = 0; k < 2; ++k ) { once([=]() { const double ratio = sums[2 * k + 1] ? (double)sums[2 * k] / sums[2 * k + 1] : 0; check(ratio > 0.75 && ratio < 1.3, k ? "Meteor : meme force avec la robe" : "Lightning : meme force avec la robe", f("%d contre %d", sums[2 * k], sums[2 * k + 1])); }); }
		for ( int k = 0; k < 2; ++k ) // un soin : seulement avec la robe
		{
			once([=]() { st()->breastplate = k ? nullptr : robe; st()->MAXHP = 500; st()->HP = 100; st()->MP = st()->MAXMP = 100; first = second = 0; before = 100; castSpell(me()->getUID(), getSpellFromID(SPELL_HEALING), false, false); });
			step([]() { const int now = st()->HP; if ( now > before ) { (elapsed() < 25 ? first : second) += now - before; } before = now; return elapsed() > 80; });
			once([=]() { check(first > 0 && (k ? second <= 2 : abs(second - (int)std::lround(first * 0.55)) <= 3), k ? "sans la robe, le soin ne repart pas" : "avec la robe, l'Echo soigne aussi, a 55 %", f("%d puis %d", first, second)); });
		}
		once([]() { st()->breastplate = robe; check(!ModClasses::testEchoLearns(SPELL_REWIND) && !ModClasses::testEchoLearns(SPELL_TIME_RIFT) && !ModClasses::testEchoLearns(SPELL_LIGHT) && !ModClasses::testEchoLearns(SPELL_SUMMON) && ModClasses::testEchoLearns(SPELL_FIREBALL) && ModClasses::testEchoLearns(SPELL_SPEED), "ni ses sorts de classe, ni les sorts entretenus, ni les serviteurs"); });
		static std::vector<int> all; static size_t at; static int casts; // tous les autres, a la file : rien ne doit planter
		once([]() { all.clear(); for ( int id = 1; id < NUM_SPELLS; ++id ) { if ( ModClasses::testEchoLearns(id) && getSpellFromID(id) ) { all.push_back(id); } } at = 0; casts = 0; });
		step([]() {
			if ( !me() ) { check(false, "mort pendant la file de sorts"); current = steps.size(); return true; }
			if ( elapsed() % 7 != 1 || !newTick() ) { return at >= all.size() && elapsed() > 7 * all.size() + 80; }
			keepAlive(); st()->HP = st()->MAXHP; st()->MP = st()->MAXMP = 100;
			if ( hpOf(prey) <= 0 ) { prey = dummy(3.0, false, 3000); }
			if ( at < all.size() )
			{
				CastSpellProps_t aim; aim.caster_x = me()->x; aim.caster_y = me()->y; aim.target_x = me()->x + 48 * wayX; aim.target_y = me()->y + 48 * wayY; aim.targetUID = prey;
				say("      sort %d %s", all[at], getSpellFromID(all[at])->getSpellName());
				castSpell(me()->getUID(), getSpellFromID(all[at]), false, false, false, &aim); ++at; ++casts;
			}
			return false;
		});
		once([]() { check(casts > 60 && st()->HP > 0, "tous les sorts relancables passent", f("%d sorts", casts)); });
		clearFloor();
		once([]() { corridor(6); keepAlive(); });
		wait(60);
		once([]() { players[0]->openStatusScreen(GUI_MODE_INVENTORY, INVENTORY_MODE_ITEM); });
		wait(40);
		for ( int k = 0; k < 5; ++k ) // chapeau, robe, gants, bottes, puis la robe depliee
		{
			once([=]() { players[0]->inventoryUI.itemTooltipDisplay.expanded = k == 4; });
			step([=]() { SDL_Rect at = weaponSlot(); mousex = omousex = at.x; mousey = omousey = at.y - (k == 4 ? 3 : 4 - k) * 40 * yres / Frame::virtualScreenY; mousexrel = 1; inputs.getVirtualMouse(0)->draw_cursor = true; inputs.getVirtualMouse(0)->lastMovementFromController = false; if ( elapsed() == 60 ) { pendingShot = f("test_tenue_info%d.png", k); } return elapsed() > 66; });
		}
		once([]() { players[0]->inventoryUI.itemTooltipDisplay.expanded = false; players[0]->closeAllGUIs(CLOSEGUI_ENABLE_SHOOTMODE, CLOSEGUI_CLOSE_ALL); });
	}

	void scenarioAssassinPiege()
	{
		static const Uint32 HIDDEN = 0x200;
		static Uint32 prey; static int before;
		clearFloor();
		static const Monster WHO[] = { HUMAN, SHOPKEEPER, HUMAN };
		for ( int k = 0; k < 3; ++k )
		{
			once([=]() { corridor(6); keepAlive(); sneaking = true; prey = dummy(1.2, true, 900, WHO[k]); Entity* e = uidToEntity(prey); if ( e ) { e->getStats()->monsterForceAllegiance = Stat::MONSTER_FORCE_ALLEGIANCE_NONE; if ( k == 2 ) { forceFollower(*me(), *e); } } });
			step([]() { return ((st()->MISC_FLAGS[SEAL_FLAG] & HIDDEN) && elapsed() > 25) || elapsed() > 340; });
			wait(6);
			once([=]() {
				Entity* e = uidToEntity(prey);
				if ( e ) { e->yaw = e->monsterLookDir = atan2(wayY, wayX); }
				before = hpOf(prey);
				check(e && !me()->checkEnemy(e), k == 0 ? "un humain paisible" : k == 1 ? "un marchand" : "un compagnon", f("%d PV", before));
			});
			wait(4);
			once([=]() { check((shown("mod backstab") != nullptr) == (k < 2), k < 2 ? "dans son dos : le bouton Backstab apparait" : "dans le dos d'un compagnon : pas de bouton"); clicking = true; });
			wait(3);
			once([]() { clicking = false; });
			shot(k == 0 ? "assassinpiege_humain" : k == 1 ? "assassinpiege_marchand" : "assassinpiege_compagnon");
			wait(40);
			once([=]() {
				Entity* e = uidToEntity(prey);
				check(k < 2 ? hpOf(prey) < before : hpOf(prey) >= before, k < 2 ? "le Backstab porte" : "le compagnon n'a rien", f("%d puis %d PV", before, hpOf(prey)));
				if ( k < 2 ) { check(e && e->monsterTarget == (Sint32)me()->getUID(), "il se retourne contre lui, comme apres tout coup", f("etat %d", e ? (int)e->monsterState : -1)); }
				if ( k == 2 ) { sneaking = false; }
			});
			removeAll();
		}
		// une plaque, des fils, un lance-fleches dans le mur ; puis la meme plaque sans piege au bout
		static Uint32 plate, wire; static int arrows; static bool withTrap, hidden;
		for ( int k = 0; k < 3; ++k )
		{
			once([=]() { withTrap = k < 2; hidden = k != 1; corridor(6); keepAlive(); sneaking = hidden; arrows = 0; });
			step([]() { return ((st()->MISC_FLAGS[SEAL_FLAG] & HIDDEN) != 0) == hidden || elapsed() > 340; });
			wait(6);
			once([=]() {
				const auto make = [](void (*act)(Entity*), int tx, int ty, int power) { Entity* e = newEntity(-1, 1, map.entities, nullptr); e->x = tx * 16 + 8; e->y = ty * 16 + 8; e->sizex = e->sizey = 2; e->behavior = act; e->flags[PASSABLE] = true; e->flags[INVISIBLE] = true; e->flags[NOUPDATE] = true; e->skill[28] = power; return e; };
				int tx = (int)(me()->x / 16) + wayX, ty = (int)(me()->y / 16) + wayY;
				const int px = tx, py = ty;
				plate = make(&actTrap, tx, ty, 0)->getUID();
				do { tx += wayY; ty += wayX; if ( ground(tx, ty) ) { wire = make(&actCircuit, tx, ty, 1)->getUID(); } } while ( ground(tx, ty) );
				if ( withTrap ) { map.tiles[OBSTACLELAYER + ty * MAPLAYERS + tx * MAPLAYERS * map.height] = 1; Entity* trap = make(&actArrowTrap, tx, ty, 1); trap->sizex = trap->sizey = 4; trap->skill[1] = QUIVER_SILVER; }
				say("      plaque en %d,%d, bout des fils en %d,%d", px, py, tx, ty);
			});
			wait(3);
			once([]() { me()->x += 16 * wayX; me()->y += 16 * wayY; });
			step([]() { for ( node_t* n = map.entities->first; n; n = n->next ) { Entity* e = (Entity*)n->element; arrows += e->behavior == &actArrow && e->ticks < 2; } return elapsed() > 40; });
			once([=]() {
				Entity* p = uidToEntity(plate); Entity* w = uidToEntity(wire);
				const bool on = p && p->skill[0] == 1, current = w && w->skill[28] == 2, seen = !(st()->MISC_FLAGS[SEAL_FLAG] & HIDDEN);
				const std::string state = f("plaque %d, courant %d, fleches %d, cache %d", (int)on, (int)current, arrows, (int)!seen);
				if ( k == 0 ) { check(!on && !current && arrows == 0 && !seen, "cache, il marche sur la plaque d'un piege : rien ne part", state); }
				if ( k == 1 ) { check(on && current && arrows > 0 && seen, "visible, le meme piege tire", state); }
				if ( k == 2 ) { check(on && current && !seen, "cache, une plaque sans piege marche toujours", state); }
			});
			once([]() { std::vector<Entity*> gone; for ( node_t* n = map.entities->first; n; n = n->next ) { Entity* e = (Entity*)n->element; if ( e->behavior == &actTrap || e->behavior == &actCircuit || e->behavior == &actArrowTrap || e->behavior == &actArrow ) { gone.push_back(e); } } for ( Entity* e : gone ) { list_RemoveNode(e->mynode); } keepAlive(); });
		}
		once([]() { sneaking = false; });
	}
