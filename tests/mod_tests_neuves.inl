	// Scenarios du Fusilier et de l'Assassin. Inclus par mod_tests.cpp, dans son espace de noms anonyme.
	bool sneaking = false;	// barre d'espace tenue
	bool walking = false;	// touche avancer tenue
	void press(SDL_Keycode key)
	{
		once([=]() { Input::keys[key] = true; });
		wait(4);
		once([=]() { Input::keys[key] = false; });
		wait(4);
	}
	int fieldOf(int flag, int shift, int bits) { return ((Uint32)st()->MISC_FLAGS[flag] >> shift) & ((1u << bits) - 1); }
	int wayX = 1, wayY = 0;
	void corridor(int open) // une salle degagee, le joueur au bout, tourne vers elle
	{
		if ( !me() ) { check(false, "le personnage de test est mort, le scenario s'arrete"); current = steps.size(); return; }
		{ std::vector<Entity*> gone; for ( node_t* n = map.entities->first; n; n = n->next ) { Entity* e = (Entity*)n->element; if ( e->behavior == &actFurniture || e->behavior == &actArrowTrap || e->behavior == &actMagicTrap || e->behavior == &actMagicTrapCeiling || e->behavior == &actSpearTrap || e->behavior == &actSummonTrap ) { gone.push_back(e); } } for ( Entity* e : gone ) { list_RemoveNode(e->mynode); } } // tables et chaises : elles genent la cible
		bool found = false;
		for ( int x = 2; x < (int)map.width - 2 && !found; ++x ) { for ( int y = 2; y < (int)map.height - 2 && !found; ++y ) { for ( int d = 0; d < 4 && !found; ++d )
		{
			const int dx = d == 0 ? 1 : d == 1 ? -1 : 0, dy = d == 2 ? 1 : d == 3 ? -1 : 0;
			bool ok = true;
			for ( int i = 0; i < open && ok; ++i ) { ok = ground(x + dx * i, y + dy * i) && ground(x + dx * i + dy, y + dy * i + dx) && ground(x + dx * i - dy, y + dy * i - dx); }
			if ( ok ) { found = true; wayX = dx; wayY = dy; me()->x = x * 16 + 8; me()->y = y * 16 + 8; }
		} } }
		me()->yaw = atan2(wayY, wayX); me()->pitch = 0; me()->skill[3] = 0; me()->vel_x = me()->vel_y = 0; TileEntityList.updateEntity(*me()); // comme une vraie teleportation
		std::vector<Entity*> gone;
		for ( node_t* n = map.entities->first; n; n = n->next ) { Entity* e = (Entity*)n->element; if ( e != me() && !e->getStats() && !e->flags[OVERDRAW] && entityDist(e, me()) < 160 && (e->behavior == &actGib || e->behavior == &actItem || e->behavior == &actGoldBag || e->behavior == &actGate || e->behavior == &actDoor || e->behavior == &actDoorFrame
			|| e->behavior == &actTrap || e->behavior == &actTrapPermanent || e->behavior == &actArrowTrap || e->behavior == &actSpearTrap || e->behavior == &actMagicTrap || e->behavior == &actMagicTrapCeiling || e->behavior == &actSummonTrap
			|| e->behavior == &actBoulder || e->behavior == &actBoulderTrap || e->behavior == &actBoulderTrapHole || e->behavior == &actBoulderTrapEast || e->behavior == &actBoulderTrapSouth || e->behavior == &actBoulderTrapWest || e->behavior == &actBoulderTrapNorth) ) { gone.push_back(e); } } // les pieges de l'etage fausseraient les mesures
		for ( Entity* e : gone ) { list_RemoveNode(e->mynode); }
		check(found, "une salle degagee");
	}
	// une proie a "tiles" cases ; dos : elle regarde dans la meme direction que le joueur
	Uint32 dummy(real_t tiles, bool back, int hp, Monster kind = GOBLIN, bool still = true, real_t aside = 0)
	{
		Entity* e = spawn(kind, (long)(me()->x + 16 * tiles * wayX - 16 * aside * wayY), (long)(me()->y + 16 * tiles * wayY + 16 * aside * wayX));
		if ( !e ) { return 0; }
		Stat* s = e->getStats();
		s->MAXHP = s->HP = hp;
		s->setAttribute("spawn_no_sleep", "1"); // un gobelin sur huit nait endormi : il ne verrait rien
		if ( still ) { e->setEffect(EFF_PARALYZED, true, 5000, false); e->setEffect(EFF_STUNNED, true, 5000, false); }
		e->yaw = atan2(wayY, wayX) + (back ? 0 : PI);
		e->monsterLookDir = e->yaw;
		return e->getUID();
	}
	Item* bagged(ItemType type) // dans le sac, ni dans une main ni dans l'autre
	{
		for ( int i = 0; Item* item = find(type, i); ++i ) { if ( item != st()->weapon && item != st()->shield ) { return item; } }
		return nullptr;
	}
	bool knows(int id) { for ( node_t* n = players[clientnum]->magic.spellList.first; n; n = n->next ) { if ( ((spell_t*)n->element)->ID == id ) { return true; } } return false; }
	std::string wordOf(const char* frame, const char* field) { Frame* fr = shown(frame); Field* t = fr ? fr->findField(field) : nullptr; return t && t->getText() ? t->getText() : ""; }
	bool refilling() { return wordOf("mod rifle gauge", "reload") == "Reloading"; }
	int cartridges() // cartouches pleines affichees
	{
		int n = 0; Frame* fr = shown("mod rifle gauge");
		for ( int i = 0; fr && i < 40; ++i ) { const Frame::image_t* one = fr->findImage(f("round %d", i).c_str()); n += one && one->path.find("cartouche_on") != std::string::npos; }
		return n;
	}
	int hpOf(Uint32 uid) { Entity* e = uidToEntity(uid); return e && e->getStats() ? e->getStats()->HP : 0; }
	void removeAll() { once([]() { std::vector<Entity*> gone; for ( node_t* n = map.creatures->first; n; n = n->next ) { Entity* e = (Entity*)n->element; if ( e->behavior == &actMonster ) { gone.push_back(e); } } for ( Entity* e : gone ) { list_RemoveNode(e->mynode); } }); }
	void keepAlive() { if ( st()->weapon && st()->weapon->type == ANELACE_SWORD ) { st()->weapon->status = EXCELLENT; } st()->HP = st()->MAXHP; st()->MP = st()->MAXMP; st()->HUNGER = 900; }

	SDL_Rect weaponSlot(Player::PaperDoll_t::PaperDollSlotType part = Player::PaperDoll_t::SLOT_WEAPON) // centre de la case de l'arme, sur le portrait
	{
		int x = 0, y = 0;
		players[0]->paperDoll.getCoordinatesFromSlotType(part, x, y);
		Frame* slot = players[0]->inventoryUI.getInventorySlotFrame(x, y);
		const SDL_Rect pos = slot ? slot->getAbsoluteSize() : SDL_Rect{ 0, 0, 0, 0 };
		return SDL_Rect{ pos.x + pos.w / 2, pos.y + pos.h / 2, pos.w, pos.h };
	}

	bool worn(const Item* item, ItemType type) { return item && item->type == type && ModClasses::relicName(item); }
	Entity* barrier(int kind, real_t tiles) // 0 : porte de bois, 1 : porte de fer, 2 : coffre
	{
		const long x = (long)(me()->x + 16 * tiles * wayX), y = (long)(me()->y + 16 * tiles * wayY); Entity* e = nullptr;
		if ( kind == 2 ) { e = summonChest(x, y); if ( e ) { e->x = x; e->y = y; } return e; }
		e = newEntity(kind ? 1162 : 2, 1, map.entities, nullptr);
		e->x = x; e->y = y; e->sizex = wayX ? 1 : 8; e->sizey = wayX ? 8 : 1; e->yaw = wayX ? 0 : -PI / 2; e->doorDir = wayX ? 0 : 1;
		e->behavior = kind ? &actIronDoor : &actDoor;
		return e;
	}

	// son manteau rive, son chapeau, ses seuls sorts, et ce qu'il fait aux portes et aux coffres
	void scenarioFusilierPortes()
	{
		static Uint32 thing; static int before, books, bonus;
		static auto left = []() { Entity* e = uidToEntity(thing); return !e ? 0 : e->behavior == &actChest ? e->chestHealth : e->doorHealth; };
		clearFloor();
		once([]() {
			check(worn(st()->breastplate, TUNIC) && worn(st()->helmet, HAT_FELT) && worn(st()->shoes, LOAFERS), "manteau, chapeau et bottes portes", f("%s, %s, CA %d", st()->breastplate ? st()->breastplate->getName() : "-", st()->helmet ? st()->helmet->getName() : "-", AC(st())));
			check(st()->breastplate && st()->breastplate->armorGetAC(st()) == 3, "le manteau donne 3 d'armure", f("%d", st()->breastplate ? st()->breastplate->armorGetAC(st()) : -1));
			{ // les bottes ne sont que pour l'allure, et rivees comme le manteau
				Item* const boots = st()->shoes; const int own = AC(st()); st()->shoes = nullptr; const int bare = AC(st()); st()->shoes = boots;
				check(boots && boots->armorGetAC(st()) == 0 && own == bare, "les bottes ne donnent aucune armure", f("%d, CA %d avec, %d sans", boots ? boots->armorGetAC(st()) : -1, own, bare));
				useItem(boots, 0); useItem(newItem(STEEL_BOOTS, EXCELLENT, 0, 1, 0, true, &st()->inventory), 0); check(st()->shoes == boots && !dropItem(boots, 0) && st()->shoes == boots, "les bottes ne s'enlevent, ne se changent et ne se jettent pas");
				say("      jambes : %d %d", limb(me(), 2) ? limb(me(), 2)->sprite : 0, limb(me(), 3) ? limb(me(), 3)->sprite : 0);
				boots->status = DECREPIT; boots->beatitude = -2;
			}
			Item* const coat = st()->breastplate;
			useItem(coat, 0); check(st()->breastplate == coat, "le manteau ne s'enleve pas");
			useItem(newItem(LEATHER_BREASTPIECE, EXCELLENT, 0, 1, 0, true, &st()->inventory), 0); check(st()->breastplate == coat, "aucun autre plastron ne prend sa place");
			check(!dropItem(coat, 0) && st()->breastplate == coat, "le manteau ne se jette pas");
			Item* scroll = newItem(SCROLL_ENCHANTARMOR, EXCELLENT, 0, 1, 0, true, &st()->inventory); useItem(scroll, 0);
			check(GenericGUI[0].isGUIOpen() && GenericGUI[0].shouldDisplayItemInGUI(coat) && GenericGUI[0].shouldDisplayItemInGUI(st()->helmet), "un parchemin peut benir le manteau et le chapeau"); GenericGUI[0].closeGUI(); players[0]->closeAllGUIs(CLOSEGUI_ENABLE_SHOOTMODE, CLOSEGUI_CLOSE_ALL);
			check(!GenericGUI[0].isItemSalvageable(coat, 0), "le manteau ne se demonte pas");
			coat->status = DECREPIT; coat->beatitude = -2;
			// aucun sort hors du fusil : ni la race, ni un livre, ni un ancien savoir
			int known = 0; for ( node_t* n = players[0]->magic.spellList.first; n; n = n->next ) { ++known; }
			check(known == 0, "aucun sort au depart", f("%d", known));
			Item* book = newItem(SPELLBOOK_FIREBALL, EXCELLENT, 0, 1, 0, true, &st()->inventory); st()->setProficiency(PRO_SORCERY, 100); st()->INT = 40;
			useItem(book, 0); check(!knows(SPELL_FIREBALL) && find(SPELLBOOK_FIREBALL), "le livre n'apprend rien et reste dans le sac");
			check(!addSpell(SPELL_HEALING, 0, true) && !knows(SPELL_HEALING) && ModClasses::refusesCast(0, SPELL_FORCEBOLT) && ModClasses::refusesCast(0, SPELL_SALVAGE), "aucun autre sort ne s'ajoute ni ne se lance");
			client_classes[0] = CLASS_WIZARD; addSpell(SPELL_HEALING, 0, true); addSpell(SPELL_LIGHT, 0, true); players[0]->magic.equipSpell(getSpellFromID(SPELL_HEALING)); client_classes[0] = CLASS_FUSILIER;
			check(knows(SPELL_HEALING) && knows(SPELL_LIGHT), "partie d'avant la regle : deux sorts connus");
			st()->INT = 0;
		});
		wait(60);
		once([]() {
			books = 0; for ( node_t* n = st()->inventory.first; n; n = n->next ) { books += ((Item*)n->element)->type == SPELL_ITEM; }
			check(!knows(SPELL_HEALING) && !knows(SPELL_LIGHT) && books == 0, "ils sont oublies", f("%d icone", books));
			check(st()->breastplate && st()->breastplate->status == EXCELLENT && st()->breastplate->beatitude == 0, "le manteau se remet a neuf");
			check(st()->shoes && st()->shoes->status == EXCELLENT && st()->shoes->beatitude == 0, "les bottes aussi");
			// une partie d'avant le manteau : il le recoit, avec le chapeau
			for ( Item** slot : { &st()->breastplate, &st()->helmet, &st()->shoes } ) { list_RemoveNode((*slot)->node); *slot = nullptr; }
		});
		wait(60);
		once([]() { check(worn(st()->breastplate, TUNIC) && worn(st()->helmet, HAT_FELT) && worn(st()->shoes, LOAFERS), "une ancienne partie recoit le manteau, le chapeau et les bottes"); });
		shot("portes_tenue");
		// les balles sur les objets
		static const char* const NAMES[] = { "porte de bois", "porte de fer", "coffre" };
		for ( int kind = 0; kind < 3; ++kind ) { for ( int hat = 0; hat < 3; ++hat ) // sans chapeau, avec, avec au dixieme niveau de degats
		{
			once([=]() { corridor(6); st()->MISC_FLAGS[CURSE_FLAG] = hat == 2 ? 10 : 0; keepAlive(); Entity* e = barrier(kind, 2); thing = e ? e->getUID() : 0; if ( !!st()->helmet != !!hat ) { useItem(st()->helmet ? st()->helmet : find(HAT_FELT), 0); } });
			wait(6);
			once([=]() { if ( Entity* e = uidToEntity(thing) ) { if ( kind < 2 ) { e->doorLocked = 1; } (kind == 2 ? e->chestHealth : e->doorHealth) = 200; } me()->yaw = atan2(wayY, wayX); me()->attack(MONSTER_POSE_RANGED_SHOOT1, Stat::getMaxAttackCharge(st()), nullptr); });
			wait(5);
			if ( hat == 1 && kind != 1 ) { shot(kind ? "portes_balle_coffre" : "portes_balle_bois"); }
			wait(8);
			once([=]() { const int want = kind == 1 ? 0 : hat == 2 ? 18 : hat ? 3 : 1; check(!!st()->helmet == !!hat && (hat == 2 ? abs(200 - left() - want) <= 3 * !!want : 200 - left() == want), f("balle sur %s, %s : %d", NAMES[kind], hat == 2 ? "chapeau, degats 10" : hat ? "chapeau" : "sans chapeau", want).c_str(), f("%d", 200 - left())); if ( Entity* e = uidToEntity(thing) ) { list_RemoveNode(e->mynode); } });
		} }
		// les sorts sur une serrure : 100 % puis 5 %
		static const int ID[] = { SPELL_PLASMA_BURST, SPELL_SCORCHING_RAILGUN, SPELL_FROST_BOMB }; static const char* const SPELLS[] = { "salve", "railgun", "bombe" };
		for ( int which = 0; which < 3; ++which ) { for ( int iron = 0; iron < 2; ++iron ) { for ( int sure = 1; sure >= 0; --sure )
		{
			once([=]() {
				st()->MISC_FLAGS[CURSE_FLAG] = (which + 1) << 20; st()->DEX = st()->PER = sure ? (iron ? 200 : 40) : -60;
				corridor(6); keepAlive(); Entity* e = barrier(iron, 2.5); thing = e ? e->getUID() : 0;
			});
			wait(12);
			once([=]() { if ( Entity* e = uidToEntity(thing) ) { e->doorLocked = 1; e->doorHealth = 100; } local_rng.seedBytes(&which, sizeof(which)); me()->yaw = atan2(wayY, wayX); ModClasses::castModSpell(me(), ID[which]); });
			step([=]() { return popup("Breach") != "" || popup("The lock") != "" || elapsed() > 60; });
			wait(4);
			if ( !iron && sure ) { shot(f("portes_%s", SPELLS[which])); }
			wait(30);
			once([=]() {
				Entity* e = uidToEntity(thing); const std::string said = popup("Breach") + popup("The lock");
				if ( sure && !iron ) { check(!e && popup("Breach") != "", f("%s : la porte de bois verrouillee saute", SPELLS[which]).c_str(), said); }
				else if ( sure ) { check(said != "" && (popup("Breach") != "") == !e, f("%s : la porte de fer a sa chance, 50 %% au mieux", SPELLS[which]).c_str(), said + (e ? ", debout" : ", sautee")); }
				else { check(e && popup("The lock").find(iron ? "(2%)" : "(5%)") != std::string::npos, f("%s : la serrure tient, chance affichee", SPELLS[which]).c_str(), said + (e ? ", debout" : ", sautee") + f(", %d PV", e ? (int)e->doorHealth : 0)); }
				if ( e ) { list_RemoveNode(e->mynode); }
			});
			wait(110);
		} } }
		// une porte fermee sans verrou : le sort ne la fait pas sauter
		once([]() { st()->MISC_FLAGS[CURSE_FLAG] = 1 << 20; st()->DEX = st()->PER = 40; corridor(6); Entity* e = barrier(0, 2.5); thing = e->getUID(); });
		wait(12);
		once([]() { if ( Entity* e = uidToEntity(thing) ) { e->doorLocked = 0; e->doorHealth = 200; } me()->yaw = atan2(wayY, wayX); ModClasses::castModSpell(me(), SPELL_PLASMA_BURST); });
		wait(45);
		once([]() { // sa vitesse est celle de n'importe quelle classe
			const double own = players[0]->movement.getSpeedFactor(1.0, 10), heavy = players[0]->movement.getSpeedFactor(0.3, 10); client_classes[0] = CLASS_WARRIOR;
			const double plain = players[0]->movement.getSpeedFactor(1.0, 10), loaded = players[0]->movement.getSpeedFactor(0.3, 10); client_classes[0] = CLASS_FUSILIER;
			check(own == plain && heavy == loaded, "aucun bonus de vitesse", f("%.2f et %.2f, charge %.2f et %.2f", own, plain, heavy, loaded));
		});
		once([]() { check(uidToEntity(thing) && 200 - left() == 49 && popup("Breach") == "", "porte sans verrou : sept tirs l'abiment, sans explosion", f("%d", 200 - left())); if ( Entity* e = uidToEntity(thing) ) { list_RemoveNode(e->mynode); } });
		// infobulles
		once([]() { st()->DEX = 4; st()->PER = 1; st()->MISC_FLAGS[CURSE_FLAG] = 0; });
		wait(30);
		outside(true);
		shot("portes_exterieur");
		outside(false);
		once([]() { players[0]->openStatusScreen(GUI_MODE_INVENTORY, INVENTORY_MODE_ITEM); });
		wait(40);
		for ( int k = 0; k < 2; ++k )
		{
			static const Player::PaperDoll_t::PaperDollSlotType PART[] = { Player::PaperDoll_t::SLOT_HELM, Player::PaperDoll_t::SLOT_BREASTPLATE };
			auto point = [=]() { const SDL_Rect at = weaponSlot(PART[k]); mousex = omousex = at.x; mousey = omousey = at.y; mousexrel = 1; inputs.getVirtualMouse(0)->draw_cursor = true; inputs.getVirtualMouse(0)->lastMovementFromController = false; };
			step([=]() { point(); return elapsed() > 60; });
			once([=]() { pendingShot = k ? "test_portes_manteau.png" : "test_portes_chapeau.png"; });
			step([=]() { point(); return pendingShot.empty() || elapsed() > 100; });
		}
		once([]() { players[0]->closeAllGUIs(CLOSEGUI_ENABLE_SHOOTMODE, CLOSEGUI_CLOSE_ALL); });
	}

	// rien ne passe a travers un mur, une porte fermee, une grille ou une cloison : ni la balle, ni ses effets, ni les sorts
	void scenarioFusilierMurs()
	{
		static Uint32 thing, behind, front;
		static std::vector<std::pair<int, Sint32>> built;	// les cases murees, remises ensuite
		static int fired, hurt;
		static real_t homeX, homeY;
		static auto wall = [](real_t tiles, int wide) {
			for ( int side = -wide; side <= wide; ++side )
			{
				const int x = (int)(me()->x / 16 + tiles * wayX - side * wayY), y = (int)(me()->y / 16 + tiles * wayY + side * wayX), index = OBSTACLELAYER + y * MAPLAYERS + x * MAPLAYERS * map.height;
				built.push_back({ index, map.tiles[index] });
				map.tiles[index] = 1;
			}
		};
		static auto rebuild = []() { for ( const auto& one : built ) { map.tiles[one.first] = one.second; } built.clear(); };
		static auto place = [](int kind, bool guard) {
			corridor(6); keepAlive(); homeX = me()->x; homeY = me()->y; thing = 0; front = 0;
			if ( kind == 3 ) { wall(2, 1); }
			else
			{
				Entity* e = kind == 2 ? newEntity(186, 1, map.entities, nullptr) : barrier(kind, 2);
				if ( kind == 2 ) { e->x = me()->x + 32 * wayX; e->y = me()->y + 32 * wayY; e->sizex = wayX ? 1 : 8; e->sizey = wayX ? 8 : 1; e->skill[28] = 1; e->skill[0] = wayX ? 0 : 1; e->behavior = &actGate; }	// une grille baissee
				thing = e->getUID();
			}
			behind = dummy(3.2, false, 900);
			if ( guard ) { front = dummy(1.2, false, 9000); }
			fired = 0;
		};
		static auto shoot = []() { me()->attack(MONSTER_POSE_RANGED_SHOOT1, Stat::getMaxAttackCharge(st()), nullptr); ++fired; };
		static auto harden = []() { if ( Entity* e = uidToEntity(thing) ) { if ( e->behavior == &actDoor || e->behavior == &actIronDoor ) { e->doorHealth = e->doorMaxHealth = 9000; e->doorLocked = 0; } } for ( Uint32 one : { behind, front } ) { if ( Entity* e = uidToEntity(one) ) { if ( one == front ) { e->getStats()->HP = 9000; } } } keepAlive(); };
		static const char* const NAMES[] = { "porte de bois", "porte de fer", "grille", "mur" };
		// numeros de mod_fusilier.inl : 2 Tesla, 3 Ricochet, 5 Perforante, 6 Explosive
		struct Set { const char* name; int effects; bool guard; };
		static const Set SETS[] = { { "balle nue", 0, false }, { "Tesla, Ricochet, Explosive, une cible devant", 2 | 3 << 4 | 6 << 8, true }, { "Perforante, Ricochet, Tesla, une cible devant", 5 | 3 << 4 | 2 << 8, true }, { "Explosive et guidee", 6 | 10 << 4, false } };
		clearFloor();
		for ( int kind = 0; kind < 4; ++kind ) { for ( int set = 0; set < 4; ++set )
		{
			once([=]() { place(kind, SETS[set].guard); st()->MISC_FLAGS[SEAL_FLAG] = SETS[set].effects; st()->MISC_FLAGS[CURSE_FLAG] = 0; });
			wait(4);
			once([]() { harden(); });
			wait(2);
			for ( int shots = 0; shots < 24; ++shots )
			{
				once([=]() { harden(); const real_t back = (shots % 12) * 0.45, side = (shots % 5 - 2) * 1.5; me()->x = homeX - back * wayX - side * wayY; me()->y = homeY - back * wayY + side * wayX; me()->yaw = atan2(wayY, wayX) + (shots / 12) * 0.04; me()->vel_x = me()->vel_y = 0; shoot(); });
				wait(2);
			}
			wait(8);
			once([=]() {
				check(hpOf(behind) == 900, f("%s, %s : rien ne traverse", NAMES[kind], SETS[set].name).c_str(), f("%d tirs, %d degats derriere, %d devant", fired, 900 - hpOf(behind), front ? 9000 - hpOf(front) : 0));
				if ( Entity* e = uidToEntity(thing) ) { list_RemoveNode(e->mynode); }
				rebuild();
			});
			removeAll();
			wait(2);
		} }
		// la meme balle touche bien sans obstacle, et un coin de mur ne se coupe pas
		once([]() { corridor(6); keepAlive(); homeX = me()->x; homeY = me()->y; st()->MISC_FLAGS[SEAL_FLAG] = 0; behind = dummy(3.2, false, 900); });
		wait(4);
		once([]() { me()->yaw = atan2(wayY, wayX); shoot(); });
		wait(4);
		once([]() { check(hpOf(behind) < 900, "sans obstacle, la balle touche", f("%d", 900 - hpOf(behind))); if ( Entity* e = uidToEntity(behind) ) { e->getStats()->HP = 900; } wall(2, 0); hurt = 0; });
		for ( int shots = 0; shots < 40; ++shots )
		{
			once([=]() { harden(); me()->x = homeX; me()->y = homeY; me()->yaw = atan2(wayY, wayX) + (shots - 20) * 0.02; shoot(); });
			wait(2);
		}
		once([]() { check(hpOf(behind) == 900, "un pan de mur seul abrite tout ce qu'il cache", f("%d degats", 900 - hpOf(behind))); rebuild(); });
		removeAll();
		// embrasure comme au jeu (murs des deux cotes) : des ennemis contre la porte, parfois a cheval sur elle,
		// nes avant elle pour passer les premiers dans la liste du jeu ; on tire de partout, colle, de biais, sur les bords
		{
			static std::vector<Uint32> stuck; static int volleys;
			static const char* const HOW[] = { "contre la porte", "a cheval sur la porte" };
			static const real_t GAP[] = { 5.2, 1.5 };	// du plan de la porte au centre de l'ennemi
			static auto sideways = [](real_t along, real_t side, real_t& x, real_t& y) { x = homeX + along * wayX - side * wayY; y = homeY + along * wayY + side * wayX; };
			for ( int kind = 0; kind < 3; ++kind ) { for ( int how = 0; how < 2; ++how )
			{
				once([=]() {
					corridor(6); keepAlive(); homeX = me()->x; homeY = me()->y; stuck.clear(); volleys = 0;
					for ( real_t side : { -4.0, 0.0, 4.0 } ) { stuck.push_back(dummy((32 + GAP[how]) / 16, false, 9000, GOBLIN, true, side / 16)); }
					Entity* e = kind == 2 ? newEntity(186, 1, map.entities, nullptr) : barrier(kind, 2);
					if ( kind == 2 ) { e->x = homeX + 32 * wayX; e->y = homeY + 32 * wayY; e->sizex = wayX ? 1 : 8; e->sizey = wayX ? 8 : 1; e->skill[28] = 1; e->skill[0] = wayX ? 0 : 1; e->behavior = &actGate; }
					thing = e->getUID();
					for ( int side : { -1, 1 } )
					{
						const int x = (int)(homeX / 16 + 2 * wayX - side * wayY), y = (int)(homeY / 16 + 2 * wayY + side * wayX), index = OBSTACLELAYER + y * MAPLAYERS + x * MAPLAYERS * map.height;
						built.push_back({ index, map.tiles[index] }); map.tiles[index] = 1;
					}
					st()->MISC_FLAGS[SEAL_FLAG] = 0; st()->MISC_FLAGS[CURSE_FLAG] = 0;
				});
				wait(4);
				for ( real_t back : { 5.2, 6.0, 7.3, 9.6, 13.0, 20.5, 31.0, 44.7 } )
				{
					once([=]() {
						harden();
						for ( int lane = -6; lane <= 6; ++lane )
						{
							real_t px, py; sideways(32 - back, lane * 2.9, px, py);
							for ( Uint32 one : stuck ) { if ( Entity* e = uidToEntity(one) ) { for ( real_t edge : { -3.5, 0.0, 3.5 } ) { me()->x = px; me()->y = py; me()->yaw = atan2(e->y + edge * wayX - py, e->x - edge * wayY - px); shoot(); ++volleys; } } }
						}
						me()->x = homeX; me()->y = homeY;
					});
					wait(3);
				}
				wait(6);
				once([=]() {
					int worst = 0; for ( Uint32 one : stuck ) { worst = std::max(worst, 9000 - hpOf(one)); }
					Entity* e = uidToEntity(thing);
					check(worst == 0, f("%s, ennemis %s : rien ne traverse, d'aucun angle", NAMES[kind], HOW[how]).c_str(), f("%d tirs, %d degats au plus sur un ennemi, porte %d", volleys, worst, e && kind < 2 ? 9000 - e->doorHealth : 0));
					if ( e ) { list_RemoveNode(e->mynode); }
					rebuild();
				});
				removeAll();
				wait(2);
			} }
		}
		// les sorts du fusil : de loin, puis colle a l'obstacle
		static const int ID[] = { SPELL_PLASMA_BURST, SPELL_SCORCHING_RAILGUN, SPELL_FROST_BOMB }; static const char* const SPELLS[] = { "salve", "railgun", "bombe" };
		for ( int kind = 0; kind < 4; ++kind ) { for ( int which = 0; which < 3; ++which ) { for ( int near_ = 0; near_ < 2; ++near_ )
		{
			once([=]() {
				place(kind, false); st()->MISC_FLAGS[SEAL_FLAG] = 0; st()->MISC_FLAGS[CURSE_FLAG] = (which + 1) << 20; st()->INT = 40;
				if ( near_ ) { const real_t step = kind == 3 ? 19 : 26; me()->x = homeX + step * wayX; me()->y = homeY + step * wayY; }
			});
			wait(4);
			once([=]() { harden(); me()->yaw = atan2(wayY, wayX); ModClasses::castModSpell(me(), ID[which]); });
			wait(48);
			once([=]() {
				check(hpOf(behind) == 900, f("%s sur %s, %s : rien ne traverse", SPELLS[which], NAMES[kind], near_ ? "colle" : "de loin").c_str(), f("%d degats derriere", 900 - hpOf(behind)));
				if ( Entity* e = uidToEntity(thing) ) { list_RemoveNode(e->mynode); }
				rebuild();
			});
			removeAll();
			wait(2);
		} } }
		// une serrure que le rail fait sauter ne l'arrete plus
		once([]() { place(0, false); st()->MISC_FLAGS[CURSE_FLAG] = 2 << 20; st()->DEX = st()->PER = 60; });
		wait(4);
		once([]() { harden(); if ( Entity* e = uidToEntity(thing) ) { e->doorLocked = 1; } me()->yaw = atan2(wayY, wayX); ModClasses::castModSpell(me(), SPELL_SCORCHING_RAILGUN); });
		wait(48);
		once([]() { check(hpOf(behind) < 900 && popup("Breach") != "", "railgun : la porte verrouillee saute, le rayon continue", f("%d degats", 900 - hpOf(behind))); st()->DEX = 4; st()->PER = 1; st()->INT = 0; });
	}

	void scenarioFusilier()
	{
		static Uint32 prey, other; static int before, shots, t0;
		once([]() {
			check(client_classes[0] == CLASS_FUSILIER, "classe choisie", playerClassLangEntry(client_classes[0], 0));
			check(st()->MAXHP == 25 && st()->HP == 25 && st()->CON < 0 && st()->DEX >= 2, "25 PV, constitution negative, dexterite", f("PV %d, CON %d, DEX %d, FOR %d", st()->MAXHP, st()->CON, st()->DEX, st()->STR));
			check(ModClasses::isRifle(st()->weapon) && worn(st()->helmet, HAT_FELT) && worn(st()->breastplate, TUNIC) && worn(st()->gloves, BRACERS) && worn(st()->shoes, LOAFERS), "fusil en main, chapeau, manteau, gants et bottes", st()->weapon ? st()->weapon->getName() : "");
			useItem(st()->weapon, 0);
			check(ModClasses::isRifle(st()->weapon), "le fusil ne se range pas");
			Item* cap = newItem(LEATHER_HELM, EXCELLENT, 0, 1, 0, true, &st()->inventory);
			Item* blade = newItem(IRON_SWORD, EXCELLENT, 0, 1, 0, true, &st()->inventory);
			useItem(cap, 0); useItem(blade, 0);
			check(worn(st()->helmet, HAT_FELT) && ModClasses::isRifle(st()->weapon), "armure et autre arme refusees");
			{ // la colonne de gauche et les diademes ; tout le reste demeure refuse
				Item* const held = st()->shield;
				std::string no; for ( ItemType t : { IRON_BREASTPIECE, GLOVES, LEATHER_BOOTS, IRON_HELM, HAT_PHRYGIAN, WOODEN_SHIELD } ) { useItem(newItem(t, EXCELLENT, 0, 1, 0, true, &st()->inventory), 0); }
				check(worn(st()->breastplate, TUNIC) && worn(st()->gloves, BRACERS) && worn(st()->shoes, LOAFERS) && worn(st()->helmet, HAT_FELT) && st()->shield == held, "cuirasse, gants, bottes, casque, chapeau et bouclier refuses");
				for ( ItemType t : { RING_STRENGTH, AMULET_WATERBREATHING, CLOAK_PROTECTION, TOOL_GLASSES, HAT_CIRCLET } ) { useItem(newItem(t, EXCELLENT, 0, 1, 0, true, &st()->inventory), 0); }
				check(st()->ring && st()->amulet && st()->cloak && st()->mask && st()->helmet && st()->helmet->type == HAT_CIRCLET && ModClasses::isRifle(st()->weapon), "anneau, amulette, cape, masque et diademe portes",
					f("%d %d %d %d %d", st()->ring != nullptr, st()->amulet != nullptr, st()->cloak != nullptr, st()->mask != nullptr, st()->helmet != nullptr));
			}
			const bool dropped = dropItem(st()->weapon, 0);
			check(ModClasses::isRifle(st()->weapon) && !dropped, "le fusil ne se jette pas");
			if ( !st()->shield ) { useItem(find(TOOL_TORCH), 0); }
			check(st()->shield && st()->shield->type == TOOL_TORCH, "la torche reste permise");
			{ // l'autre main prend tout ce qui n'est pas une arme
				std::set<Item*> before; for ( node_t* n = st()->inventory.first; n; n = n->next ) { before.insert((Item*)n->element); }
				std::string refused; for ( ItemType t : { TOOL_LANTERN, INSTRUMENT_LUTE, TOOL_FRYING_PAN, TOOL_TINKERING_KIT, TOOL_CRYSTALSHARD } ) { Item* it = newItem(t, EXCELLENT, 0, 1, 0, true, &st()->inventory); useItem(it, 0); if ( st()->shield != it ) { refused += f("%d ", (int)t); } }
				check(refused.empty(), "instrument, poele, lumieres et outils se tiennent a gauche", refused);
				Item* const tool = st()->shield;
				for ( ItemType t : { WOODEN_SHIELD, STEEL_SHIELD, CRYSTAL_SHIELD, MIRROR_SHIELD, SCUTUM } ) { useItem(newItem(t, EXCELLENT, 0, 1, 0, true, &st()->inventory), 0); }
				check(st()->shield == tool, "aucun bouclier ne se porte", st()->shield ? st()->shield->getName() : "-");
				Item* const left = st()->shield;
				useItem(newItem(SPELLBOOK_FORCEBOLT, EXCELLENT, 0, 1, 0, true, &st()->inventory), 0); useItem(newItem(TOOL_FOCI_FIRE, EXCELLENT, 0, 1, 0, true, &st()->inventory), 0);
				check(st()->shield == left && ModClasses::isRifle(st()->weapon), "grimoire et catalyseur restent refuses");
				useItem(find(TOOL_TORCH), 0);
				for ( node_t *n = st()->inventory.first, *next = nullptr; n; n = next ) { next = n->next; Item* it = (Item*)n->element; if ( !before.count(it) && it != st()->shield ) { list_RemoveNode(n); } }
			}
			std::string bar; for ( int i = 0; i < NUM_HOTBAR_SLOTS; ++i ) { Item* it = uidToItem(players[0]->hotbar.slots()[i].item); bar += f("[%s] ", it ? it->getName() : "-"); }
			say("      barre : %s", bar.c_str());
			const std::string head = f("%d", limb(me(), 9) ? limb(me(), 9)->sprite : 0);
			say("      corps : torse %d, tete %s", me()->sprite, head.c_str());
		});
		// les gants : aucune armure, aucun effet, rives comme les bottes
		once([]() {
			Item* const gloves = st()->gloves; const int own = AC(st()); st()->gloves = nullptr; const int bare = AC(st()); st()->gloves = gloves;
			check(gloves && gloves->armorGetAC(st()) == 0 && own == bare && gloves->beatitude == 0, "les gants ne donnent aucune armure", f("%d, CA %d avec, %d sans", gloves ? gloves->armorGetAC(st()) : -1, own, bare));
			useItem(gloves, 0); useItem(newItem(GAUNTLETS, EXCELLENT, 0, 1, 0, true, &st()->inventory), 0);
			check(st()->gloves == gloves && !dropItem(gloves, 0) && st()->gloves == gloves, "les gants ne s'enlevent, ne se changent et ne se jettent pas");
			check(!GenericGUI[0].isItemSalvageable(gloves, 0), "les gants ne se demontent pas");
			say("      bras %d %d, main %d", limb(me(), 4) ? limb(me(), 4)->sprite : 0, limb(me(), 5) ? limb(me(), 5)->sprite : 0, ModClasses::handModel(st()));
			list_RemoveNode(gloves->node); st()->gloves = nullptr;
		});
		wait(60);
		once([]() { check(worn(st()->gloves, BRACERS), "une ancienne partie recoit les gants"); });
		// le crochet : il se prend en main, le fusil attend dans le sac
		static Item* gun; static Item* pick;
		once([]() {
			gun = st()->weapon; pick = newItem(TOOL_LOCKPICK, EXCELLENT, 0, 1, 0, true, &st()->inventory); useItem(pick, 0);
			check(st()->weapon == pick && !ModClasses::holdsRifle(0), "le crochet se prend en main", st()->weapon ? st()->weapon->getName() : "-");
		});
		wait(80);
		once([]() {
			int rifles = 0; for ( node_t* n = st()->inventory.first; n; n = n->next ) { rifles += ModClasses::isRifle((Item*)n->element); }
			check(st()->weapon == pick && rifles == 1, "il y reste, et le fusil est dans le sac", f("%d fusil", rifles));
			check(!dropItem(gun, 0) && ModClasses::isRifle(gun), "le fusil du sac ne se jette pas");
			useItem(newItem(IRON_SWORD, EXCELLENT, 0, 1, 0, true, &st()->inventory), 0); useItem(newItem(TOOL_WHIP, EXCELLENT, 0, 1, 0, true, &st()->inventory), 0); useItem(newItem(SHORTBOW, EXCELLENT, 0, 1, 0, true, &st()->inventory), 0); useItem(newItem(MAGICSTAFF_FIRE, EXCELLENT, 0, 1, 0, true, &st()->inventory), 0);
			check(st()->weapon == pick, "epee, fouet, arc et baton restent refuses", st()->weapon ? st()->weapon->getName() : "-");
			Item* dig = newItem(TOOL_PICKAXE, EXCELLENT, 0, 1, 0, true, &st()->inventory); useItem(dig, 0); check(st()->weapon == pick, "la pioche reste refusee", st()->weapon ? st()->weapon->getName() : "-");
			Item* drink = newItem(POTION_WATER, EXCELLENT, 0, 1, 0, true, &st()->inventory); equipItem(drink, &st()->weapon, 0, false); check(st()->weapon == drink, "une potion se prend en main"); useItem(pick, 0); check(st()->weapon == pick, "d'un objet a l'autre");
		});
		shot("fusil_crochet");
		once([]() { useItem(gun, 0); check(st()->weapon == gun, "le fusil revient", st()->weapon ? st()->weapon->getName() : "-"); });
		wait(30);
		once([]() { Item* key = newItem(TOOL_SKELETONKEY, EXCELLENT, -2, 1, 0, true, &st()->inventory); useItem(key, 0); check(st()->weapon == key, "la cle squelette aussi"); useItem(gun, 0); check(st()->weapon == gun, "meme maudite, elle rend sa place au fusil", st()->weapon ? st()->weapon->getName() : "-"); });
		wait(30);
		once([]() { useItem(pick, 0); });
		wait(30);
		once([]() { list_RemoveNode(pick->node); st()->weapon = nullptr; });
		wait(60);
		once([]() { check(ModClasses::isRifle(st()->weapon), "main vide : le fusil revient seul", st()->weapon ? st()->weapon->getName() : "-"); });
		clearFloor();
		once([]() { corridor(7); });
		wait(20);
		shot("fusil_depart");
		once([]() { for ( Item* worn : { st()->ring, st()->amulet, st()->cloak, st()->mask, st()->helmet } ) { if ( worn ) { useItem(worn, 0); } } check(!st()->ring && !st()->amulet && !st()->cloak && !st()->mask && !st()->helmet, "et ils s'enlevent"); useItem(find(HAT_FELT), 0); check(worn(st()->helmet, HAT_FELT), "le chapeau se remet"); });
		wait(10);
		outside(true, 1.15); once([]() { players[0]->messageZone.deleteAllNotificationMessages(); }); once([]() { players[0]->camera().z = 0.5; players[0]->camera().vang = 0.0; }); wait(20); shot("fusil_tenue_face");
		once([]() { players[0]->camera().ang += PI; }); wait(5); shot("fusil_tenue_dos");
		outside(false); wait(10);
		wait(10);
		once([]() { prey = dummy(4, false, 400); before = 400; clicking = true; t0 = ticks; });
		step([]() { return elapsed() > 60; });
		shot("fusil_tir");
		step([]() { return elapsed() > 150; });
		once([]() { clicking = false; check(hpOf(prey) < before && ModClasses::isRifle(st()->weapon), "le vrai clic tire et blesse, sans munitions", f("%d PV perdus en %d ticks", before - hpOf(prey), (int)(ticks - t0))); });
		removeAll();
		outside(true);
		shot("fusil_exterieur");
		dumpScene("fusil");
		outside(false);
		// une seule balle : elle touche dans l'instant et laisse sa trainee
		once([]() { corridor(7); keepAlive(); prey = dummy(6, false, 400); });
		wait(60);
		once([]() { clicking = true; });
		step([]() {
			for ( node_t* n = map.entities->first; n; n = n->next )
			{
				if ( ((Entity*)n->element)->sprite == ModClasses::FIRST_MODEL + 98 ) { return true; }
			}
			return elapsed() > 200;
		});
		once([]() { clicking = false; check(elapsed() <= 200 && hpOf(prey) < 400, "la trainee et les degats arrivent ensemble, a six cases", f("%d PV", hpOf(prey))); });
		shot("fusil_trainee");
		removeAll();
		// portee sans limite : la plus longue ligne droite de l'etage, la proie au bout
		once([]() {
			int far = 0;
			for ( int x = 1; x < (int)map.width - 1; ++x ) { for ( int y = 1; y < (int)map.height - 1; ++y ) { for ( int d = 0; d < 4; ++d )
			{
				const int dx = d == 0 ? 1 : d == 1 ? -1 : 0, dy = d == 2 ? 1 : d == 3 ? -1 : 0;
				int n = 0;
				while ( n < 40 && ground(x + dx * n, y + dy * n) ) { ++n; }
				if ( n > far ) { far = n; wayX = dx; wayY = dy; me()->x = x * 16 + 8; me()->y = y * 16 + 8; }
			} } }
			me()->yaw = atan2(wayY, wayX); me()->pitch = 0; me()->vel_x = me()->vel_y = 0; keepAlive();
			std::vector<Entity*> gone; // grilles, portes et meubles sur la ligne : ils arretent les balles, et c'est normal
			for ( node_t* n = map.entities->first; n; n = n->next )
			{
				Entity* e = (Entity*)n->element;
				const real_t along = (e->x - me()->x) * wayX + (e->y - me()->y) * wayY, aside = fabs((e->x - me()->x) * wayY - (e->y - me()->y) * wayX);
				if ( e != me() && !e->getStats() && !e->flags[PASSABLE] && along > 0 && along < 16 * far && aside < 16 ) { gone.push_back(e); }
			}
			for ( Entity* e : gone ) { list_RemoveNode(e->mynode); }
			shots = far - 1;
			prey = dummy(shots, false, 400);
		});
		wait(60);
		once([]() {
			before = hpOf(prey);
			clicking = true;
		});
		step([]() { return hpOf(prey) < before || elapsed() > 120; });
		once([]() { clicking = false; check(hpOf(prey) < before, "portee : touche au bout de la plus longue ligne droite", f("%d cases, %d degats", shots, before - hpOf(prey))); });
		removeAll();
		// chargeur : quinze tirs, puis plus rien tant que « Reload » n'est pas presse
		once([]() { corridor(7); keepAlive(); prey = dummy(3, false, 5000); shots = 0; });
		press(SDLK_r);
		wait(100);
		once([]() {
			const Uint32 count = numsounds;
			physfsReloadSounds(true); // ce que fait le menu des mods
			check(numsounds == count && sounds[count - 1] != nullptr && sounds[count - 4] != nullptr, "coups de feu toujours la apres un rechargement des sons", f("%d sons", (int)numsounds));
		});
		once([]() { check(cartridges() == 15, "chargeur plein : quinze cartouches", f("%d, %s", cartridges(), wordOf("mod rifle gauge", "reload").c_str())); clicking = true; });
		step([]() { return cartridges() <= 5 || elapsed() > 400; });
		shot("fusil_chargeur");
		step([]() { return cartridges() == 0 || elapsed() > 500; });
		wait(40);
		once([]() { before = hpOf(prey); });
		wait(200); // la detente tenue, puis bien plus que l'ancien delai de repos
		once([]() { check(cartridges() == 0 && !refilling() && hpOf(prey) >= before, "chargeur vide : il ne recharge pas tout seul et ne tire plus", f("%d cartouches, %s, %d puis %d PV", cartridges(), wordOf("mod rifle gauge", "reload").c_str(), before, hpOf(prey))); });
		shot("fusil_vide");
		once([]() { clicking = false; });
		wait(200);
		once([]() { check(cartridges() == 0 && !refilling(), "doigt leve : toujours rien", f("%d", cartridges())); });
		press(SDLK_r);
		wait(4);
		once([]() { t0 = ticks; before = hpOf(prey); check(refilling(), "chargeur vide : la touche Reload le recharge", wordOf("mod rifle gauge", "reload")); clicking = true; });
		wait(24);
		shot("fusil_recharge");
		once([]() { check(hpOf(prey) >= before, "aucun tir pendant le rechargement", f("%d puis %d", before, hpOf(prey))); });
		step([]() { return !refilling() || elapsed() > 200; });
		once([]() { check((int)(ticks - t0) > 30 && (int)(ticks - t0) < 95, "environ 1 s avant que le chargeur neuf soit en place", f("%d ticks", (int)(ticks - t0))); });
		wait(60);
		once([]() { clicking = false; check(hpOf(prey) < before, "puis il tire de nouveau"); });
		wait(10);
		once([]() { shots = cartridges(); });
		wait(260);
		once([]() { check(shots < 15 && cartridges() == shots && !refilling(), "au repos, un chargeur entame reste tel quel", f("%d puis %d", shots, cartridges())); });
		// incassable
		once([]() {
			for ( int i = 0; i < 40; ++i ) { me()->degradeArmor(*st(), *st()->weapon, 1); }
			check(ModClasses::isRifle(st()->weapon) && st()->weapon->status > BROKEN, "quarante coups d'acide : intact", f("etat %d", st()->weapon ? (int)st()->weapon->status : -1));
			st()->weapon->status = BROKEN;
		});
		wait(60);
		once([]() { check(ModClasses::isRifle(st()->weapon) && st()->weapon->status > BROKEN, "casse de force : il se repare", f("etat %d", st()->weapon ? (int)st()->weapon->status : -1)); });
		once([]() { if ( Item* w = st()->weapon ) { st()->weapon = nullptr; list_RemoveNode(w->node); } });
		wait(60);
		once([]() { check(ModClasses::isRifle(st()->weapon), "disparu de force : il revient en main"); });
		removeAll();
		// passifs
		kill();
		wait(20);
		once([]() { check(popup("+") != "" , "tuer rapporte de l'or", popup("+")); });
		once([]() {
			int lost[3], k = 0;
			for ( int gold : { 0, 5000, 90000 } ) { st()->GOLD = gold; int sum = 0; for ( int i = 0; i < 20; ++i ) { sum += -ModClasses::onPlayerDamaged(me(), st(), -100); } lost[k++] = sum / 20; }
			st()->GOLD = 0;
			check(lost[0] == 100 && lost[1] == 98 && lost[2] == 73, "or : -0,3 % de degats par 1000, sans plafond", f("%d, %d, %d", lost[0], lost[1], lost[2]));
		});
		// atelier
		nextFloor();
		nextFloor();
		once([]() { check(fieldOf(SEAL_FLAG, 24, 8) >= 1, "etage termine : une amelioration attend", f("%d", fieldOf(SEAL_FLAG, 24, 8))); });
		step([]() { return players[0]->gui_mode == GUI_MODE_SIGN || elapsed() > 300; });
		wait(40);
		shot("fusil_atelier");
		once([]() { check(players[0]->gui_mode == GUI_MODE_SIGN, "la fenetre s'ouvre d'elle-meme"); });
		press(SDLK_1);
		wait(40);
		once([]() { check(fieldOf(CURSE_FLAG, 0, 12) == 1 && fieldOf(SEAL_FLAG, 24, 8) == 0 && players[0]->gui_mode != GUI_MODE_SIGN, "touche 1 : degats +1, la fenetre se ferme", f("degats %d", fieldOf(CURSE_FLAG, 0, 12))); });
		// effets : un choix entre trois, puis trois effets et un quatrieme
		once([]() { st()->MISC_FLAGS[SEAL_FLAG] = (st()->MISC_FLAGS[SEAL_FLAG] & 0x00FF0000) | (1 << 12); ModClasses::openWorkshop(0); });
		wait(40);
		shot("fusil_effets");
		press(SDLK_2);
		wait(40);
		once([]() { check(fieldOf(SEAL_FLAG, 0, 4) != 0 && fieldOf(SEAL_FLAG, 12, 4) == 0, "un effet choisi", f("effet %d", fieldOf(SEAL_FLAG, 0, 4))); });
		once([]() { st()->MISC_FLAGS[SEAL_FLAG] = (st()->MISC_FLAGS[SEAL_FLAG] & 0x00FF0000) | (1 << 12) | 0x321; ModClasses::openWorkshop(0); });
		wait(40);
		shot("fusil_quatrieme");
		press(SDLK_1);
		wait(40);
		shot("fusil_remplacer");
		press(SDLK_2);
		wait(40);
		once([]() { check(fieldOf(SEAL_FLAG, 0, 4) == 1 && fieldOf(SEAL_FLAG, 4, 4) > 3 && fieldOf(SEAL_FLAG, 8, 4) == 3, "le quatrieme effet remplace le deuxieme", f("%d %d %d", fieldOf(SEAL_FLAG, 0, 4), fieldOf(SEAL_FLAG, 4, 4), fieldOf(SEAL_FLAG, 8, 4))); });
		once([]() { st()->MISC_FLAGS[SEAL_FLAG] = (st()->MISC_FLAGS[SEAL_FLAG] & 0x00FF0000) | (1 << 12) | 0x321; ModClasses::openWorkshop(0); });
		wait(40);
		press(SDLK_4);
		wait(40);
		once([]() { check((st()->MISC_FLAGS[SEAL_FLAG] & 0xFFF) == 0x321 && fieldOf(SEAL_FLAG, 12, 4) == 0, "ou bien il garde les siens"); });
		once([]() { // quinze effets, tous proposes un jour, jamais un qu'il possede deja
			const Sint32 kept[2] = { st()->MISC_FLAGS[SEAL_FLAG], st()->MISC_FLAGS[CURSE_FLAG] };
			std::set<int> met; bool twice = false;
			for ( int floor = 5; floor < 100; floor += 5 )
			{
				st()->MISC_FLAGS[SEAL_FLAG] = (floor << 16) | (1 << 12) | 0x001;
				std::vector<int> three = ModClasses::riflePicks(0);
				twice = twice || three.size() != 3 || std::set<int>(three.begin(), three.end()).size() != 3 || std::count(three.begin(), three.end(), 1);
				met.insert(three.begin(), three.end());
			}
			check(met.size() >= 12 && !twice, "trois effets differents proposes, parmi quinze", f("%d vus en 19 tirages", (int)met.size()));
			st()->MISC_FLAGS[SEAL_FLAG] = kept[0]; st()->MISC_FLAGS[CURSE_FLAG] = kept[1];
		});
		// degats et cadence
		for ( int kind = 0; kind < 3; ++kind )
		{
			once([=]() { corridor(7); keepAlive(); st()->MISC_FLAGS[SEAL_FLAG] &= 0x00FF0000; st()->MISC_FLAGS[CURSE_FLAG] = kind == 1 ? (10 << 12) : kind == 2 ? 5 : 0; prey = dummy(3, false, 3000); shots = 0; clicking = true; t0 = ticks; });
			step([]() { static Uint32 seen = 0; for ( node_t* n = map.entities->first; n; n = n->next ) { Entity* e = (Entity*)n->element; if ( e->behavior == &actArrow && e->getUID() > seen ) { ++shots; seen = e->getUID(); } } return elapsed() > 300; });
			shot(kind == 2 ? "fusil_degats_5" : kind == 1 ? "fusil_cadence" : "fusil_nu");
			once([=]() { clicking = false; say("      %s : %d balles et %d degats en 6 s", kind == 0 ? "fusil nu" : kind == 1 ? "cadence au maximum" : "cinq niveaux de degats", shots, 3000 - hpOf(prey)); });
			removeAll();
		}
		// chargeur sans plafond : trente choix de suite, le reste du fusil ne bouge pas, et une seule balle par tir
		once([]() {
			corridor(7); keepAlive(); st()->MISC_FLAGS[SEAL_FLAG] &= 0x00FF0000; st()->MISC_FLAGS[CURSE_FLAG] = 7 | (4 << 12) | (2 << 20); int taken = 0;
			for ( int i = 0; i < 30; ++i ) { st()->MISC_FLAGS[SEAL_FLAG] = (st()->MISC_FLAGS[SEAL_FLAG] & 0x00FFFFFF) | (1 << 24); taken += ModClasses::rifleChooseTest(0, 0, 2, 0); }
			check(taken == 30 && (st()->MISC_FLAGS[CURSE_FLAG] & 0x3FFFFF) == (7 | (4 << 12) | (14 << 16) | (2 << 20)) && (st()->MISC_FLAGS[CURSE_FLAG] >> 22) == 1, "chargeur : aucun plafond", f("%d choix acceptes", taken));
			st()->MISC_FLAGS[SEAL_FLAG] &= 0x00FFFFFF;
		});
		press(SDLK_r); // le chargeur agrandi se remplit quand il recharge
		wait(270);
		once([]() { check(wordOf("mod rifle gauge", "reload") == "165/165" && cartridges() == 40, "165 cartouches, 40 montrees", wordOf("mod rifle gauge", "reload") + f(", %d", cartridges())); prey = dummy(3, false, 9000); shots = 0; });
		wait(6); // la cible prend sa place avant le tir
		once([]() { clicking = true; });
		step([]() { int now = 0; for ( node_t* n = map.entities->first; n; n = n->next ) { now += ((Entity*)n->element)->sprite == ModClasses::FIRST_MODEL + 98; } shots = std::max(shots, now); return elapsed() > 12; }); // une trainee par balle
		shot("fusil_165");
		once([]() { clicking = false; check(shots == 1, "une seule balle par tir", f("%d trainee", shots)); });
		wait(40);
		once([]() { check(hpOf(prey) < 9000, "la cible est touchee", f("%d degats, %s", 9000 - hpOf(prey), wordOf("mod rifle gauge", "reload").c_str())); });
		removeAll();
		for ( int level : { 1, 3 } ) // 20 puis 30 cartouches : la bande se serre
		{
			once([=]() { st()->MISC_FLAGS[CURSE_FLAG] = level << 16; });
			press(SDLK_r);
			wait(270);
			once([=]() { check(cartridges() == 15 + 5 * level, "la bande suit le chargeur", f("%d cartouches, %s", cartridges(), wordOf("mod rifle gauge", "reload").c_str())); });
			shot(f("fusil_bande_%d", level));
		}
		// infobulle
		once([]() { st()->MISC_FLAGS[CURSE_FLAG] = 7 | (4 << 12) | (2 << 16); st()->MISC_FLAGS[SEAL_FLAG] = (st()->MISC_FLAGS[SEAL_FLAG] & 0x00FF0000) | 0x521; st()->GOLD = 3400; players[0]->openStatusScreen(GUI_MODE_INVENTORY, INVENTORY_MODE_ITEM); });
		wait(40);
		shot("fusil_sac");
		step([]() { const SDL_Rect at = weaponSlot(); mousex = omousex = at.x; mousey = omousey = at.y; mousexrel = 1; inputs.getVirtualMouse(0)->draw_cursor = true; inputs.getVirtualMouse(0)->lastMovementFromController = false; return elapsed() > 60; });
		once([]() { pendingShot = "test_fusil_infobulle.png"; });
		step([]() { const SDL_Rect at = weaponSlot(); mousex = omousex = at.x; mousey = omousey = at.y; mousexrel = 1; return pendingShot.empty() || elapsed() > 100; });
		once([]() { players[0]->closeAllGUIs(CLOSEGUI_ENABLE_SHOOTMODE, CLOSEGUI_CLOSE_ALL); });
	}

	// les quinze effets, sur de vraies cibles
	// la touche Reload, la distance et les squelettes
	void scenarioFusilierRecharge()
	{
		static Uint32 prey; static int before, shots, hp0_;
		clearFloor();
		once([]() { corridor(7); keepAlive(); prey = dummy(3, false, 5000); shots = 0; });
		wait(80);
		// la touche « Reload » : un chargeur neuf quand il veut, meme le doigt sur la detente
		press(SDLK_r);
		wait(4);
		once([]() { check(!refilling() && cartridges() == 15, "chargeur plein : la touche ne fait rien"); clicking = true; });
		step([]() { return cartridges() <= 4 || elapsed() > 400; });
		shot("fusil_touche");
		press(SDLK_r);
		wait(6);
		once([]() { shots = cartridges(); before = hpOf(prey); check(refilling(), "touche Reload : il recharge avec des balles en reserve", f("%d, %s", shots, wordOf("mod rifle gauge", "reload").c_str())); });
		wait(30);
		once([]() { check(hpOf(prey) == before && refilling(), "garder le doigt sur la detente ne l'annule pas"); clicking = false; });
		step([]() { return !refilling() || elapsed() > 200; });
		wait(25);
		once([]() { check(cartridges() >= 14, "le chargeur est de nouveau plein", f("%d", cartridges())); });
		removeAll();
		// aucune creature ne fait ricocher les balles : squelette, goule et golem les encaissent comme un gobelin
		static int hurt[4];
		static const Monster KINDS[] = { GOBLIN, SKELETON, GHOUL, CRYSTALGOLEM };
		static const char* const WHO[] = { "gobelin", "squelette", "goule", "golem de cristal" };
		for ( int k = 0; k < 4; ++k )
		{
			once([=]() { corridor(7); keepAlive(); prey = dummy(3, false, 5000, KINDS[k]); if ( Entity* e = uidToEntity(prey) ) { Stat* s = e->getStats(); s->helmet = s->breastplate = s->gloves = s->shoes = s->shield = s->cloak = nullptr; s->CON = 0; } });
			press(SDLK_r);
			wait(75);
			once([]() { shots = 0; before = hpOf(prey); hp0_ = before; clicking = true; });
			step([=]() { const int now = hpOf(prey); if ( now < before ) { ++shots; before = now; } return shots >= 12 || elapsed() > 300; });
			once([=]() { clicking = false; hurt[k] = shots ? (hp0_ - before) * 100 / shots : 0; });
			removeAll();
		}
		for ( int k = 1; k < 4; ++k ) { once([=]() { check(hurt[0] > 0 && hurt[k] >= hurt[0] * 0.8, f("%s : autant de degats qu'un gobelin", WHO[k]).c_str(), f("%.1f par balle contre %.1f", hurt[k] / 100.0, hurt[0] / 100.0)); }); }
		// une balle qui frole le corps touche ; franchement a cote, non
		static const real_t ASIDE[] = { 0.0, 6.0, -6.0, 9.0, -9.0 };	// unites entre la ligne de tir et le centre du monstre
		for ( int k = 0; k < 5; ++k )
		{
			once([=]() { corridor(7); keepAlive(); prey = dummy(3, false, 900, GOBLIN, true, ASIDE[k] / 16); });
			wait(4);
			once([]() { me()->yaw = atan2(wayY, wayX); me()->attack(MONSTER_POSE_RANGED_SHOOT1, Stat::getMaxAttackCharge(st()), nullptr); });
			wait(5);
			once([=]() { const bool want = fabs(ASIDE[k]) < 8; check((hpOf(prey) < 900) == want, f("tir a %.0f unites du centre : %s", ASIDE[k], want ? "touche" : "rate").c_str(), f("%d degats", 900 - hpOf(prey))); });
			removeAll();
		}
		once([]() { std::string all; for ( int tiles : { 1, 5, 10, 15, 60 } ) { all += f("%d:%.3f ", tiles, ModClasses::rangeFactor(tiles * 16)); } check(all == "1:1.000 5:1.000 10:0.875 15:0.750 60:0.750 ", "distance : pleins degats jusqu'a 5 cases, 75 % des 15 cases, jamais moins", all); });
	}

	// le fusil sous tous ses angles : en main, pendant la recharge, de dehors, au sol, dans le sac ; fusilvue2 : les arbaletes du jeu, au meme endroit
	// tir a la tete : 1 et 2, tous les monstres, viseur au milieu de leur tete ; 3, de vrais tirs
	void scenarioFusilTete()
	{
		const char mode = getenv("MODTEST")[strlen(getenv("MODTEST")) - 1];
		static Entity* foe; static real_t look; static int hp; static std::vector<Monster> all;
		auto quiet = []() { once([]() { players[0]->messageZone.deleteAllNotificationMessages(); UIToastNotificationManager.allNotifications.clear(); keepAlive(); }); };
		auto put = [](Monster kind, real_t tiles) { once([=]() {
			clicking = false;
			if ( foe && uidToEntity(foe->getUID()) == foe ) { list_RemoveNode(foe->mynode); }
			foe = spawn(kind, (long)(me()->x + tiles * 16 * cos(me()->yaw)), (long)(me()->y + tiles * 16 * sin(me()->yaw)));
			if ( foe ) { foe->yaw = me()->yaw + PI; foe->getStats()->setEffectActive(EFF_PARALYZED, 1); foe->getStats()->EFFECTS_TIMERS[EFF_PARALYZED] = -1; } });
			for ( int i = 0; i < 25; ++i ) { once([]() { me()->pitch = 0; if ( foe && foe->getStats() ) { foe->yaw = me()->yaw + PI; foe->getStats()->MAXHP = foe->getStats()->HP = 5000; foe->getStats()->CON = 0; } }); wait(1); } };
		auto window = [](real_t& from, real_t& to) { from = 9; to = -9; const real_t kept = me()->pitch; for ( real_t p = -1.0; p < 1.2; p += 0.005 ) { me()->pitch = p; if ( ModClasses::testAimsAtHead(me(), foe) ) { from = std::min(from, p); to = std::max(to, p); } } me()->pitch = kept; };
		clearFloor(); once([]() { corridor(9); }); wait(60);
		if ( mode != '3' )
		{
			for ( int k = mode == '1' ? 1 : 33; k < (mode == '1' ? 33 : (int)MONSTER_UNUSED_6); ++k )
			{
				const Monster kind = (Monster)k;
				if ( kind == CRAB ) { continue; }
				put(kind, 3); quiet();
				once([=]() {
					if ( !foe || !foe->getStats() ) { say("      %s : pas cree", getMonsterLocalizedName(kind).c_str()); foe = nullptr; look = 0; return; }
					real_t a, b; window(a, b); look = a < 5 ? (a + b) / 2 : 0.1;
					static const std::set<int> NONE = { SLIME, MIMIC, MINIMIMIC, SENTRYBOT, SPELLBOT, GYROBOT, MONSTER_ADORCISED_WEAPON, HOLOGRAM };
					check((a < 5) != (NONE.count(kind) > 0), f("%02d %s : tete", k, getMonsterLocalizedName(kind).c_str()).c_str(), a < 5 ? f("de %.2f a %.2f, modele %d, z %.1f, membres %d", a, b, foe->sprite, foe->z, (int)foe->bodyparts.size()) : "aucune"); });
				for ( int i = 0; i < 3; ++i ) { once([]() { me()->pitch = look; }); wait(1); }
				step([=]() { me()->pitch = look; if ( elapsed() < 1 ) { pendingShot = f("test_tete_%02d.png", k); return false; } return pendingShot.empty() || elapsed() > 60; });
			}
			return;
		}
		auto fire = [=](const char* name, std::function<void()> aim, std::function<void(int)> then) {
			step([=]() { if ( elapsed() > 40 ) { return true; } me()->pitch = 0; return false; });
			once([=]() { aim(); hp = foe && foe->getStats() ? foe->getStats()->HP : 0; me()->pitch = look; });
			static int before; once([]() { before = cartridges(); });
			step([=]() { me()->pitch = look; clicking = cartridges() == before; return !clicking || elapsed() > 100; });
			for ( int i = 0; i < 3; ++i ) { step([=]() { me()->pitch = look; if ( elapsed() < 1 ) { pendingShot = std::string("test_tir_") + name + f("_%d.png", i); return false; } return (pendingShot.empty() && elapsed() >= 3) || elapsed() > 60; }); }
			for ( int i = 0; i < 3; ++i ) { step([]() { me()->pitch = look; return elapsed() >= 1; }); }
			step([=]() { me()->pitch = look; if ( elapsed() < 1 ) { pendingShot = std::string("test_tir_") + name + ".png"; return false; } return pendingShot.empty() || elapsed() > 60; });
			wait(10); once([=]() { then(foe && foe->getStats() ? hp - foe->getStats()->HP : 0); }); quiet(); };
		static int headHit, bodyHit;
		put(GOBLIN, 4);
		fire("tete", [=]() { real_t a, b; window(a, b); look = (a + b) / 2; }, [](int d) { headHit = d; });
		fire("corps", [=]() { real_t a, b; window(a, b); look = b + 0.06; }, [](int d) { bodyHit = d; check(bodyHit > 0 && headHit >= bodyHit * 1.4 && headHit <= bodyHit * 1.62, "la tete fait la moitie de degats en plus que le corps", f("%d contre %d", headHit, bodyHit)); });
		once([]() { st()->MISC_FLAGS[CURSE_FLAG] |= 20; });
		fire("tete_fort", [=]() { real_t a, b; window(a, b); look = (a + b) / 2; }, [](int d) { headHit = d; });
		fire("corps_fort", [=]() { real_t a, b; window(a, b); look = b + 0.06; }, [](int d) { bodyHit = d; check(bodyHit > 20 && headHit >= bodyHit * 1.3 && headHit <= bodyHit * 1.75, "avec un fusil ameliore aussi", f("%d contre %d", headHit, bodyHit)); });
		once([]() { st()->MISC_FLAGS[SEAL_FLAG] |= 12; });
		fire("tete_critique", [=]() { real_t a, b; window(a, b); look = (a + b) / 2; }, [](int d) { check(d > headHit * 1.05 && d < headHit * 1.25, "Critical : +20 % de degats critiques, 170 % au lieu de 150 %", f("%d contre %d", d, headHit)); });
		fire("corps_critique", [=]() { real_t a, b; window(a, b); look = b + 0.06; }, [](int d) { check(d > bodyHit * 0.85 && d < bodyHit * 1.15, "Critical : rien de plus sur le corps", f("%d contre %d", d, bodyHit)); });
		once([]() { st()->MISC_FLAGS[SEAL_FLAG] &= ~15; });
		fire("dessus", [=]() { real_t a, b; window(a, b); look = a - 0.05; }, [](int d) { check(d > 0 && d < headHit * 0.8, "au-dessus de la tete : un coup normal, jamais de critique", f("%d", d)); });
		fire("sol", []() { look = 0.45; }, [](int d) { check(d <= 0, "vise au sol bien avant le monstre : la balle s'y plante", f("%d", d)); });
		put(RAT, 3); fire("rat", [=]() { real_t a, b; window(a, b); look = (a + b) / 2; }, [](int d) { check(d >= bodyHit * 1.2, "un rat vise a la tete", f("%d", d)); });
		put(SLIME, 3); fire("slime", []() { look = 0.3; }, [](int d) { check(d > 0, "un slime est touche, sans critique", f("%d", d)); });
		put(MINOTAUR, 3); once([]() { st()->MAXHP = st()->HP = 9000; check(foe != nullptr, "un Minotaure pose"); }); fire("minotaure", [=]() { real_t a, b; window(a, b); look = (a + b) / 2; }, [](int d) { check(d > 0, "le Minotaure a la tete", f("%d", d)); });
		once([]() { if ( foe ) { list_RemoveNode(foe->mynode); foe = nullptr; } look = 0; me()->pitch = 0; });
		once([]() { players[0]->openStatusScreen(GUI_MODE_INVENTORY, INVENTORY_MODE_ITEM, Player::GUI_t::MODULE_INVENTORY); }); wait(30);
		auto over = []() { const SDL_Rect at = weaponSlot(); mousex = omousex = at.x; mousey = omousey = at.y; mousexrel = 1; inputs.getVirtualMouse(0)->draw_cursor = true; inputs.getVirtualMouse(0)->lastMovementFromController = false; };
		step([=]() { over(); return elapsed() > 60; }); once([]() { st()->GOLD = 0; pendingShot = "test_tir_bulle.png"; }); step([=]() { over(); return pendingShot.empty() || elapsed() > 100; });
		once([]() { consoleCommand("/item_tooltip_max_height 900"); consoleCommand("/item_tooltip_max_height_compact 900"); }); once([]() { st()->GOLD = 3400; }); step([=]() { over(); return elapsed() > 10; }); once([]() { pendingShot = "test_tir_bulle_or.png"; }); step([=]() { over(); return pendingShot.empty() || elapsed() > 100; });
		once([]() { players[0]->inventoryUI.itemTooltipDisplay.expanded = true; }); step([=]() { over(); return elapsed() > 60; }); once([]() { pendingShot = "test_tir_bulle_x.png"; }); step([=]() { over(); return pendingShot.empty() || elapsed() > 100; });
	}

	void scenarioFusilVue()
	{
		const char* mode = getenv("MODTEST"); const bool game = strpbrk(mode, "24") != nullptr, mine = strpbrk(mode, "34") != nullptr; // 3 et 4 : les memes photos dans la mine
		static const ItemType GAME[] = { CROSSBOW, HEAVY_CROSSBOW, BLACKIRON_CROSSBOW };
		auto quiet = []() { once([]() { players[0]->messageZone.deleteAllNotificationMessages(); UIToastNotificationManager.allNotifications.clear(); keepAlive(); }); wait(3); };
		auto look = [](real_t turn, real_t far_, real_t z, real_t down, real_t aside, real_t ahead) { once([=]() {
			auto& cam = players[0]->camera(); const real_t a = me()->yaw + turn, x = me()->x / 16 - aside * sin(me()->yaw) + ahead * cos(me()->yaw), y = me()->y / 16 + aside * cos(me()->yaw) + ahead * sin(me()->yaw);
			me()->skill[3] = 1; cam.x = x + far_ * cos(a); cam.y = y + far_ * sin(a); cam.z = z; cam.ang = a + PI; cam.vang = down; }); wait(4); };
		if ( mine ) { once([]() { currentlevel = 1; loadnextlevel = true; }); step([]() { return (currentlevel == 2 && !loadnextlevel && me() && me()->ticks > 60) || elapsed() > 900; }); if ( !game ) { step([]() { return players[0]->gui_mode == GUI_MODE_SIGN || elapsed() > 300; }); wait(20); press(SDLK_1); wait(20); } }
		clearFloor();
		once([]() { corridor(7); });
		wait(60);
		for ( int k = 0; k < (game ? 3 : 1); ++k )
		{
			const std::string who = (mine ? "mine_" : "") + (game ? f("jeu%d", k + 1) : std::string("fusil"));
			if ( game ) { once([=]() { useItem(newItem(GAME[k], EXCELLENT, 0, 1, 0, true, &st()->inventory), 0); }); wait(70); }
			quiet(); shot("vue_" + who + "_repos");
			if ( !game )
			{
				once([]() { clicking = true; }); step([]() { return cartridges() < 15 || elapsed() > 100; }); shot("vue_" + who + "_flamme"); wait(36); quiet(); shot("vue_" + who + "_tir"); once([]() { clicking = false; }); wait(25);
				press(SDLK_r);
				for ( int t = 0; t < 4; ++t ) { wait(t ? 10 : 12); shot("vue_" + who + f("_recharge%d", t)); }
				step([]() { return !refilling() || elapsed() > 200; }); wait(30);
			}
			look(0.9, 0.95, 0.2, 0.05, 0.15, 0.25); shot("vue_" + who + "_dehors1");
			look(-1.2, 0.85, 0.2, 0.05, 0.15, 0.3); shot("vue_" + who + "_dehors2");
			look(PI / 2, 0.8, 0.0, 0.10, 0.1, 0.3); shot("vue_" + who + "_dehors3");
			look(2.5, 1.0, -1.0, 0.25, 0.1, 0.1); shot("vue_" + who + "_dehors4");
			once([]() { me()->skill[3] = 0; }); wait(10);
			if ( !game ) { continue; } // le fusil ne se lache pas
			once([=]() { // au sol, comme un objet lache
				Item* held = st()->weapon; Entity* e = newEntity(-1, 1, map.entities, nullptr); if ( !e || !held ) { check(false, "l'arme au sol"); return; }
				e->flags[UPDATENEEDED] = true; e->x = me()->x + 14 * wayX; e->y = me()->y + 14 * wayY; e->z = 6; e->sizex = e->sizey = 4; e->yaw = me()->yaw + 2.2; e->flags[PASSABLE] = true; e->behavior = &actItem;
				e->skill[10] = held->type; e->skill[11] = held->status; e->skill[12] = held->beatitude; e->skill[13] = 1; e->skill[14] = held->appearance; e->skill[15] = 1; e->parent = me()->getUID();
				me()->pitch = 0.75; });
			wait(70); quiet(); shot("vue_" + who + "_sol"); once([]() { me()->pitch = 0; }); 
			clearFloor(); wait(5);
		}
		once([]() { players[0]->openStatusScreen(GUI_MODE_INVENTORY, INVENTORY_MODE_ITEM); }); wait(40); shot(game ? "vue_jeu_sac" : "vue_fusil_sac");
		once([]() { players[0]->closeAllGUIs(CLOSEGUI_ENABLE_SHOOTMODE, CLOSEGUI_CLOSE_ALL); });
	}

	void scenarioFusilierEffets()
	{
		static Uint32 prey, other; static int before, best; static real_t far0; static bool seen;
		clearFloor();
		once([]() { corridor(7); });
		static const char* NAMES[] = { "nu", "feu", "tesla", "ricochet", "givre", "perce", "explosion", "acide", "reparation", "vampire", "guide", "executeur", "critique", "impact", "etourdissant", "tambour" };
		for ( int effect = 0; effect <= 15; ++effect )
		{
			if ( effect == 8 || effect == 10 || effect == 11 || effect == 15 ) { continue; }
			once([=]() { st()->MISC_FLAGS[CURSE_FLAG] = effect == 14 || effect == 12 ? 14 << 16 : 0; }); // 85 balles pour les effets tires au sort
			press(SDLK_r); // le chargeur ne se remplit plus tout seul
			wait(90);
			once([=]() {
				corridor(7); keepAlive(); seen = false; best = 0;
				st()->MISC_FLAGS[SEAL_FLAG] = (st()->MISC_FLAGS[SEAL_FLAG] & 0x00FF0000) | effect; st()->MISC_FLAGS[CURSE_FLAG] = effect == 14 || effect == 12 ? 10 << 12 | 14 << 16 : 0;
				if ( effect == 9 ) { st()->HP = 5; st()->MISC_FLAGS[CURSE_FLAG] = 60; }
				prey = dummy(effect == 10 ? 5 : 3, false, effect == 11 || effect == 9 ? 6000 : 900, GOBLIN, effect != 13, effect == 10 ? 0.8 : 0);
				other = effect == 10 || effect == 13 ? 0 : dummy(4.4, false, 900, GOBLIN, true, effect == 5 ? 0 : 0.8);
				Entity* e = uidToEntity(prey);
				if ( !e ) { return; }
				if ( effect == 11 ) { e->getStats()->HP = 1500; }
				if ( effect == 13 ) { e->getStats()->monsterForceAllegiance = Stat::MONSTER_FORCE_PLAYER_ENEMY; }
				if ( effect == 14 ) { e->setEffect(EFF_STUNNED, false, 0, true); }
				far0 = entityDist(e, me()); before = e->getStats()->HP; clicking = true;
			});
			step([=]() {
				if ( effect == 13 ) { st()->HP = st()->MAXHP; }
				Entity* e = uidToEntity(prey); Stat* s = e ? e->getStats() : nullptr;
				if ( s )
				{
					seen = seen || (effect == 14 && s->getEffectActive(EFF_STUNNED)) || (effect == 13 && s->getEffectActive(EFF_KNOCKBACK) && entityDist(e, me()) > far0 + 1) || effect == 12 || (effect == 1 && e->flags[BURNING]) || (effect == 7 && s->getEffectActive(EFF_POISONED));
					if ( before - s->HP > best ) { best = before - s->HP; }
					before = s->HP;
				}
				return elapsed() > 70;
			});
			shot(f("fusil_effet_%s", NAMES[effect]));
			step([=]() {
				if ( effect == 13 ) { st()->HP = st()->MAXHP; }
				Entity* e = uidToEntity(prey); Stat* s = e ? e->getStats() : nullptr;
				if ( s )
				{
					seen = seen || (effect == 14 && s->getEffectActive(EFF_STUNNED)) || (effect == 13 && s->getEffectActive(EFF_KNOCKBACK)) || effect == 12 || (effect == 1 && e->flags[BURNING]) || (effect == 7 && s->getEffectActive(EFF_POISONED));
					if ( before - s->HP > best ) { best = before - s->HP; }
					before = s->HP;
				}
				return effect == 14 || effect == 12 ? (seen && elapsed() > 90) || elapsed() > 1000 : elapsed() > 90; // tire au sort : assez de coups pour ne pas manquer de chance
			});
			once([=]() {
				clicking = false;
				static int plain = 0;
				Entity* e = uidToEntity(prey); Stat* s = e ? e->getStats() : nullptr;
				if ( !s ) { check(false, NAMES[effect], "proie disparue"); return; }
				if ( effect == 0 ) { plain = best; }
				const bool ok = effect == 4 ? s->getEffectActive(EFF_SLOW) != 0 : effect == 2 || effect == 3 || effect == 5 || effect == 6 ? hpOf(other) < 900
					: effect == 9 ? st()->HP > 5 : effect == 11 ? best > plain : effect == 1 || effect == 7 || effect == 12 || effect == 13 || effect == 14 ? seen : s->HP < 900;
				check(ok, f("effet %s", NAMES[effect]).c_str(), f("cible %d PV, voisine %d, plus gros coup %d (nu %d), PV du joueur %d, %d balles, a %.0f unites, %s", s->HP, hpOf(other), best, plain, st()->HP, cartridges(), entityDist(e, me()), wordOf("mod rifle gauge", "reload").c_str()));
				if ( effect == 2 ) { check((900 - hpOf(other)) * 3 <= 900 - s->HP, "Tesla : la voisine prend moins d'un tiers de la cible", f("%d contre %d", 900 - hpOf(other), 900 - s->HP)); }
			});
			removeAll();
			wait(8);
		}
		// executeur : la moyenne des coups sous 30 % de PV, face a la moyenne au-dessus
		static real_t mean[3]; static int hits, total;
		for ( int low = 0; low < 3; ++low ) // 2 : concentration, vingt-quatre coups de suite sur la meme cible
		{
			once([]() { st()->MISC_FLAGS[CURSE_FLAG] = 60 | 10 << 12 | 3 << 16; }); // trente balles : assez pour vingt-quatre coups
			press(SDLK_r);
			wait(90);
			once([=]() {
				corridor(7); keepAlive(); hits = total = 0;
				st()->MISC_FLAGS[SEAL_FLAG] = (st()->MISC_FLAGS[SEAL_FLAG] & 0x00FF0000) | (low == 2 ? 10 : 11); st()->MISC_FLAGS[CURSE_FLAG] = 60 | 10 << 12 | 3 << 16;
				prey = dummy(3, false, 60000, GOBLIN, true, 0);
				if ( Entity* e = uidToEntity(prey) ) { if ( low == 1 ) { e->getStats()->HP = 17000; } before = e->getStats()->HP; }
				clicking = true;
			});
			step([]() { const int hp = hpOf(prey); if ( hp < before ) { ++hits; total += before - hp; before = hp; } return hits >= 24 || elapsed() > 700; });
			once([=]() { clicking = false; mean[low] = hits ? total / (real_t)hits : 0; if ( low == 2 ) { check(mean[2] / mean[0] > 1.1 && mean[2] / mean[0] < 1.27, "effet concentration : jusqu'a +20 %", f("%.1f puis %.1f", mean[0], mean[2])); } if ( low == 1 ) { check(mean[0] > 0 && mean[1] / mean[0] > 1.2 && mean[1] / mean[0] < 1.4, "effet executeur : +30 % sous 30 % de PV", f("%.1f puis %.1f", mean[0], mean[1])); } });
			removeAll();
			wait(8);
		}
		once([]() { keepAlive(); st()->MISC_FLAGS[SEAL_FLAG] = (st()->MISC_FLAGS[SEAL_FLAG] & 0x00FF0000) | 8; st()->MISC_FLAGS[CURSE_FLAG] = 0; best = st()->MAXHP; st()->EXP = 0; }); // pas de passage de niveau pendant la mesure
		press(SDLK_r); wait(100); once([]() { clicking = true; }); step([]() { return cartridges() <= 7 || elapsed() > 500; }); once([]() { clicking = false; }); wait(20);
		once([]() { before = cartridges(); });
		kill();
		wait(10);
		once([]() { check(cartridges() == before + 5 && st()->MAXHP == best && popup("Scavenger") != "", "recuperateur : +5 cartouches par ennemi tue, aucun PV max", f("%d puis %d, %s", before, cartridges(), popup("Scavenger").c_str())); });
		once([]() { st()->MISC_FLAGS[SEAL_FLAG] = (st()->MISC_FLAGS[SEAL_FLAG] & 0x00FF0000) | 15; });
		press(SDLK_r);
		wait(100);
		once([]() { check(cartridges() == 23, "tambour : vingt-trois cartouches", f("%d", cartridges())); });
		shot("fusil_effet_tambour");
	}

	// le sort incruste au dixieme etage
	void scenarioFusilierSorts()
	{
		static Uint32 prey, other; static int before, before2, low[4], high[4];
		clearFloor();
		nextFloor();
		once([]() { check(!knows(SPELL_PLASMA_BURST) && fieldOf(CURSE_FLAG, 20, 2) == 0, "aucun sort avant le dixieme etage"); currentlevel = 9; });
		nextFloor();
		step([]() { return players[0]->gui_mode == GUI_MODE_SIGN || elapsed() > 300; });
		wait(40);
		shot("fusil_sort_choix");
		once([]() { check(currentlevel == 10 && players[0]->gui_mode == GUI_MODE_SIGN, "etage 10 : le choix du sort s'ouvre", f("etage %d", currentlevel)); });
		press(SDLK_2);
		wait(60);
		once([]() { check(fieldOf(CURSE_FLAG, 20, 2) == 2 && knows(SPELL_SCORCHING_RAILGUN) && players[0]->magic.selectedSpell() && players[0]->magic.selectedSpell()->ID == SPELL_SCORCHING_RAILGUN, "Railgun incruste, connu et pret a lancer"); });
		once([]() { check(!ModClasses::rifleChooseTest(0, 2, 1, 0) && fieldOf(CURSE_FLAG, 20, 2) == 2, "ce choix est definitif"); if ( players[0]->gui_mode == GUI_MODE_SIGN ) { players[0]->closeAllGUIs(CLOSEGUI_ENABLE_SHOOTMODE, CLOSEGUI_CLOSE_ALL); } });
		static const char* NAMES[] = { "", "plasma", "railgun", "givre" };
		static const int ID[] = { 0, SPELL_PLASMA_BURST, SPELL_SCORCHING_RAILGUN, SPELL_FROST_BOMB }, COST[] = { 0, 5, 10, 8 }, HOLD[] = { 0, 62, 19, 22 };
		for ( int round = 0; round < 6; ++round )
		{
			const int which = 1 + round % 3; const bool smart = round >= 3;
			once([=]() {
				players[0]->closeAllGUIs(CLOSEGUI_ENABLE_SHOOTMODE, CLOSEGUI_CLOSE_ALL);
				st()->MISC_FLAGS[SEAL_FLAG] = 0x000A0000; st()->MISC_FLAGS[CURSE_FLAG] = which << 20; st()->INT = smart ? 10 : 0; st()->MAXMP = 60; st()->MAXHP = 200; keepAlive();
				corridor(7);
				prey = dummy(3, false, 2000); other = dummy(4.2, false, 2000, GOBLIN, true, which == 3 ? 0.8 : 0);
			});
			press(SDLK_r); // le chargeur entame au tour d'avant ne se remplit plus tout seul
			wait(100);
			once([=]() { corridor(7); keepAlive(); before = hpOf(prey); before2 = hpOf(other); castSpellInit(me()->getUID(), getSpellFromID(ID[which]), false, false); });
			wait(HOLD[which] - 8);
			if ( !smart ) { shot(f("fusil_sort_%s", NAMES[which])); }
			wait(4);
			if ( !smart ) { shot(f("fusil_sort_%s2", NAMES[which])); }
			static bool lit; once([]() { lit = false; });
			step([]() { Entity* e = uidToEntity(prey); lit = lit || (e && e->flags[BURNING]); return elapsed() > 40; }); // le feu s'eteint au hasard
			once([=]() {
				const int one = before - hpOf(prey), two = before2 - hpOf(other);
				(smart ? high : low)[which] = one;
				if ( smart ) { check(high[which] > low[which] * 1.3, f("%s : les degats montent avec l'INT", NAMES[which]).c_str(), f("INT 0 : %d, INT 10 : %d", low[which], high[which])); if ( which == 3 ) { check(low[which] == 27 && high[which] == 57, "bombe : 24 degats de base, et 75 % d'une balle de 4", f("%d et %d", low[which], high[which])); } return; }
				Entity* e = uidToEntity(prey); Stat* s = e ? e->getStats() : nullptr;
				check(one > 0 && st()->MAXMP == st()->MP && cartridges() == 15 - COST[which], f("%s : touche, pour %d balles et sans mana", NAMES[which], COST[which]).c_str(), f("%d et %d degats, %d balles restantes, %d PM", one, two, cartridges(), st()->MAXMP - st()->MP));
				if ( which == 2 ) { check(one >= 60 && popup("Critical") != "", "railgun : critique garanti", f("%d degats, %s", one, popup("Critical").c_str())); }
				if ( which == 2 ) { check(two > 0 && lit, "railgun : perce et brule", f("%d degats derriere, en feu %d", two, lit ? 1 : 0)); }
				if ( which == 3 ) { check(two > 0 && s && s->getEffectActive(EFF_SLOW), "bombe : touche les voisins et ralentit"); }
				check(ModClasses::refusesCast(0, ID[which]), f("%s : en recharge", NAMES[which]).c_str());
			});
			if ( !smart ) { outside(true, 2.4); once([=]() { ModClasses::castModSpell(me(), ID[which]); }); wait(which == 2 ? 18 : 5); shot(f("fusil_sort_%s_dehors", NAMES[which])); outside(false); }
			removeAll();
			wait(480);
		}
		// le plasma se colle, explose, et saute sur le suivant si son hote meurt
		static const auto bolts = []() { int n = 0; for ( node_t* node = map.entities->first; node; node = node->next ) { n += ((Entity*)node->element)->behavior == &actArrow; } return n; };
		static int early, held, crowd;
		once([]() { st()->MISC_FLAGS[CURSE_FLAG] = 1 << 20; st()->INT = 0; corridor(7); keepAlive(); prey = dummy(3, false, 2000); other = dummy(6.5, false, 2000, GOBLIN, true, 0); before = hpOf(prey); before2 = hpOf(other); ModClasses::castModSpell(me(), SPELL_PLASMA_BURST); });
		wait(30);
		once([]() { early = before - hpOf(prey); held = bolts(); });
		shot("plasma_colle");
		wait(6);
		shot("plasma_explose");
		wait(60);
		once([]() { check(held >= 5 && early <= 24 && before - hpOf(prey) >= 56 && before2 == hpOf(other) && bolts() == 0, "plasma : colle d'abord, explose ensuite, sept fois", f("%d colles, %d degats alors, %d a la fin, %d au loin", held, early, before - hpOf(prey), before2 - hpOf(other))); });
		removeAll(); wait(20);
		once([]() { corridor(7); keepAlive(); prey = dummy(3, false, 15); other = dummy(6, false, 2000, GOBLIN, true, 0); before2 = hpOf(other); ModClasses::castModSpell(me(), SPELL_PLASMA_BURST); });
		wait(48);
		shot("plasma_saute");
		wait(80);
		once([]() { check(hpOf(prey) <= 0 && before2 - hpOf(other) >= 40 && bolts() == 0, "plasma : son hote meurt, les autres sautent sur le suivant", f("%d degats au suivant, %d restent", before2 - hpOf(other), bolts())); });
		removeAll(); wait(20);
		once([]() { corridor(7); keepAlive(); prey = dummy(3, false, 15); ModClasses::castModSpell(me(), SPELL_PLASMA_BURST); });
		step([]() { crowd = bolts(); return (elapsed() > 30 && hpOf(prey) <= 0) || elapsed() > 90; });
		wait(3);
		once([]() { check(hpOf(prey) <= 0 && bolts() == 0, "plasma : plus personne autour, tout explose aussitot", f("%d avant, %d apres", crowd, bolts())); });
		removeAll(); wait(20);
		once([]() { st()->MISC_FLAGS[CURSE_FLAG] = 3 << 20; });
		// trop peu de balles : le sort est refuse, et le fusil attend la touche « Reload »
		once([]() { corridor(7); keepAlive(); clicking = true; });
		step([]() { return cartridges() <= 7 || elapsed() > 600; });
		once([]() { clicking = false; });
		wait(10);
		once([]() { check(ModClasses::refusesCast(0, SPELL_FROST_BOMB), "trop peu de balles : la bombe est refusee", f("%d balles", cartridges())); });
		wait(100);
		once([]() { check(!refilling() && cartridges() <= 7, "et le fusil ne recharge pas tout seul", f("%d balles", cartridges())); });
		press(SDLK_r);
		wait(120);
		once([]() { check(cartridges() == 15 && !ModClasses::refusesCast(0, SPELL_FROST_BOMB), "chargeur plein : la bombe repart", f("%d balles", cartridges())); });
		removeAll(); once([]() { st()->MISC_FLAGS[CURSE_FLAG] = 3 << 20 | 20; }); // vingt niveaux de degats : la bombe suit la balle
		wait(480);
		once([]() { corridor(7); keepAlive(); st()->INT = 10; prey = dummy(4, false, 900, GOBLIN, true, 0); before = hpOf(prey); ModClasses::castModSpell(me(), SPELL_FROST_BOMB); });
		wait(60);
		once([]() { check(before - hpOf(prey) >= high[3] + 38, "bombe : elle suit aussi les degats des balles", f("%d avec une balle de 4, %d avec vingt niveaux", high[3], before - hpOf(prey))); });
		once([]() { players[0]->openStatusScreen(GUI_MODE_INVENTORY, INVENTORY_MODE_ITEM); });
		wait(40);
		step([]() { const SDL_Rect at = weaponSlot(); mousex = omousex = at.x; mousey = omousey = at.y; mousexrel = 1; inputs.getVirtualMouse(0)->draw_cursor = true; inputs.getVirtualMouse(0)->lastMovementFromController = false; return elapsed() > 60; });
		once([]() { pendingShot = "test_fusil_sort_infobulle.png"; });
		step([]() { const SDL_Rect at = weaponSlot(); mousex = omousex = at.x; mousey = omousey = at.y; mousexrel = 1; return pendingShot.empty() || elapsed() > 100; });
		once([]() { players[0]->inventory_mode = INVENTORY_MODE_SPELL; });
		wait(30);
		hover(45, 262, "fusil_sort_infobulle2");
		once([]() { players[0]->inventoryUI.itemTooltipDisplay.expanded = true; });
		hover(45, 262, "fusil_sort_details");
		once([]() { players[0]->inventoryUI.itemTooltipDisplay.expanded = false; });
		once([]() { players[0]->inventory_mode = INVENTORY_MODE_ITEM; players[0]->closeAllGUIs(CLOSEGUI_ENABLE_SHOOTMODE, CLOSEGUI_CLOSE_ALL); });
	}

	// mana rendu par les serviteurs, puis fleche et carreau de mana
	void scenarioServiteurs()
	{
		static Uint32 prey; static int mp0, plain[2], hurt[2]; static Item* bow; static Item* cross;
		clearFloor();
		once([]() { corridor(7); st()->INT = 9; st()->MAXMP = 60; keepAlive(); });
		cast(true);
		cast(true);
		once([]() { check(summons().size() == 2, "deux serviteurs", f("%d", (int)summons().size())); });
		shot("serviteurs_neufs");
		auto finish = [=](bool ally, int after, bool paid, const char* name) {
			once([=]() { prey = dummy(4, false, 500); });
			wait(4);
			once([=]() { if ( ally && summons().size() ) { ModClasses::onServantHit(summons()[0], uidToEntity(prey)); } });
			wait(after);
			once([=]() { if ( Entity* e = uidToEntity(prey) ) { e->setHP(1); me()->attack(1, Stat::getMaxAttackCharge(st()), nullptr); st()->MP = mp0 = 20; e->modHP(-50); } }); 
			wait(8);
			once([=]() { check((st()->MP >= mp0 + 2) == paid, name, f("%d puis %d PM ; %s", mp0, st()->MP, popup("Servants").c_str())); });
		};
		finish(true, 4, true, "un serviteur a aide : +3 % du mana max");
		finish(true, 4, false, "moins de 7 s apres : rien");
		wait(350);
		finish(false, 4, false, "sans leur aide : rien");
		finish(true, 120, true, "aide donnee un peu plus tot : +3 %");
		once([]() { while ( summons().size() ) { list_RemoveNode(summons()[0]->mynode); } });
		for ( int k = 0; k < 2; ++k )
		{
			for ( int mana = 0; mana < 2; ++mana )
			{
				once([=]() {
					corridor(7); keepAlive(); st()->INT = 9;
					if ( !cross ) { bow = st()->weapon; cross = newItem(CROSSBOW, EXCELLENT, 0, 1, 0, true, &st()->inventory); }
					st()->weapon = k ? cross : bow;
					prey = dummy(3, false, 3000);
				});
				wait(10);
				once([=]() { if ( mana ) { armMana(); } st()->MP = mp0 = 40; me()->yaw = atan2(wayY, wayX); me()->attack(MONSTER_POSE_RANGED_SHOOT1, Stat::getMaxAttackCharge(st()), nullptr); });
				wait(6);
				if ( mana ) { shot(k ? "serviteurs_carreau" : "serviteurs_fleche"); }
				wait(20);
				once([=]() {
					(mana ? hurt : plain)[k] = 3000 - hpOf(prey);
					if ( !mana ) { return; }
					check(st()->MP >= mp0 && !st()->getEffectActive(EFF_MANA_ARROW) && hurt[k] > plain[k], k ? "le sort arme aussi l'arbalete" : "le sort arme l'arc", f("%d degats contre %d", hurt[k], plain[k]));
					check(ModClasses::manaShredded(uidToEntity(prey)), k ? "le carreau brise les defenses magiques" : "la fleche brise les defenses magiques");
				});
				if ( mana )
				{
					wait(200);
					once([=]() { check(ModClasses::manaShredded(uidToEntity(prey)) , "4 s plus tard : les defenses restent brisees"); });
				}
				removeAll();
				wait(8);
			}
		}
		// trois murs de suite : une fleche en casse un, jamais deux, quelle que soit l'INT
		for ( int INT : { 5, 8, 20 } )
		{
			static std::vector<int> wallsAhead; static std::vector<Sint32> floorsBefore;
			once([=]() {
				corridor(7); keepAlive(); st()->INT = INT; st()->weapon = bow;
				Sint32 brick = 0;
				for ( int x = 1; x < (int)map.width - 1 && !brick; ++x ) { for ( int y = 1; y < (int)map.height - 1 && !brick; ++y ) {
					const Sint32 tile = map.tiles[OBSTACLELAYER + y * MAPLAYERS + x * MAPLAYERS * map.height];
					if ( tile && !swimmingtiles[tile] && !lavatiles[tile] && mapTileDiggable(x, y) ) { brick = tile; }
				} }
				check(brick != 0, "un mur que l'on peut creuser");
				wallsAhead.clear(); floorsBefore.clear();
				for ( int k = 2; k < 5; ++k )
				{
					const int x = (int)(me()->x / 16) + k * wayX, y = (int)(me()->y / 16) + k * wayY;
					wallsAhead.push_back(OBSTACLELAYER + y * MAPLAYERS + x * MAPLAYERS * map.height);
					floorsBefore.push_back(map.tiles[wallsAhead.back()]);
					map.tiles[wallsAhead.back()] = brick;
				}
			});
			wait(4);
			once([]() { armMana(); st()->MP = 40; me()->yaw = atan2(wayY, wayX); me()->attack(MONSTER_POSE_RANGED_SHOOT1, Stat::getMaxAttackCharge(st()), nullptr); });
			wait(60);
			once([=]() {
				int broken = 0;
				for ( size_t k = 0; k < wallsAhead.size(); ++k ) { broken += map.tiles[wallsAhead[k]] == 0; map.tiles[wallsAhead[k]] = floorsBefore[k]; }
				check(broken == (INT < 8 ? 0 : 1), "la fleche de mana casse un mur au plus", f("%d d'INT : %d mur(s) sur 3", INT, broken));
			});
			removeAll();
			wait(8);
		}
		once([]() { st()->weapon = bow; });
	}

	// une arme Giga peut faire saigner
	void scenarioGigaSaigne()
	{
		static Item* blade; static Uint32 prey; static int hit_, after;
		once([]() {
			int gigas = 0, bleeds = 0; blade = nullptr;
			for ( int i = 0; i < 6000; ++i )
			{
				st()->MISC_FLAGS[SEAL_FLAG] = ModClasses::MAX_SEALS;
				Item* x = newItem(IRON_SWORD, EXCELLENT, -1, 1, i, true, nullptr); bless(x);
				const bool giga = ModClasses::isGiga(x), wanted = giga && ModClasses::gigaPerk(x) == ModClasses::PERK_WOUND;
				gigas += giga; bleeds += wanted;
				if ( wanted && !blade ) { blade = newItem(IRON_SWORD, EXCELLENT, x->beatitude, 1, x->appearance, true, &st()->inventory); }
				free(x);
			}
			check(blade && bleeds > gigas * 0.2 && bleeds < gigas * 0.5, "une epee Giga sur trois fait saigner", f("%d sur %d", bleeds, gigas));
			if ( blade ) { say("      %s", ModClasses::itemText(blade).c_str()); }
			corridor(6); keepAlive(); st()->weapon = blade; st()->STR = 60;
			prey = dummy(1.2, false, 5000);
		});
		wait(6);
		once([]() { const int h = hpOf(prey); me()->attack(1, Stat::getMaxAttackCharge(st()), uidToEntity(prey)); hit_ = h - hpOf(prey); after = hpOf(prey); if ( Entity* e = uidToEntity(prey) ) { e->getStats()->clearEffect(EFF_BLEEDING); } /* le Bleed du jeu, une epee sur dix */ });
		wait(170);
		once([]() { const int lost = after - hpOf(prey); check(hit_ > 0 && abs(lost - (int)std::lround(hit_ * 0.12)) <= 1, "Giga : saignement de 12 % du coup en 3 s", f("coup %d, saignement %d", hit_, lost)); if ( blade ) { st()->weapon = nullptr; list_RemoveNode(blade->node); } });
		removeAll();
	}

	void aimedRift(real_t away); // mod_tests_echo.inl
	void scenarioChronomancien()
	{
		static Uint32 prey, other; static int before, dealt, hp0; static real_t x0, y0;
		once([]() {
			check(client_classes[0] == CLASS_CHRONOMANCER, "classe choisie", playerClassLangEntry(client_classes[0], 0));
			check(st()->INT >= 3 && st()->STR >= 1 && st()->DEX >= 1, "FOR 1, DEX 1, INT 3", f("FOR %d DEX %d CON %d INT %d, PV %d PM %d", st()->STR, st()->DEX, st()->CON, st()->INT, st()->MAXHP, st()->MAXMP));
			check(st()->weapon && st()->weapon->type == QUARTERSTAFF && ModClasses::relicName(st()->weapon) && st()->cloak && ModClasses::relicName(st()->cloak), "baton-aiguille et manteau-cadran portes", st()->weapon ? st()->weapon->getName() : "");
			check(knows(SPELL_REWIND) && knows(SPELL_TIME_RIFT) && getCostOfSpell(getSpellFromID(SPELL_REWIND), me()) == 12, "sorts Rembobinage (12 PM) et Time Rift", f("%d PM", getCostOfSpell(getSpellFromID(SPELL_REWIND), me())));
			std::string bar; for ( int i = 0; i < NUM_HOTBAR_SLOTS; ++i ) { Item* it = uidToItem(players[0]->hotbar.slots()[i].item); bar += f("[%s] ", it ? it->getName() : "-"); }
			say("      barre : %s ; attaque %d", bar.c_str(), Entity::getAttack(me(), st(), true));
		});
		clearFloor();
		once([]() { corridor(6); });
		wait(180);
		once([]() { check(shown("mod time gauge") && wordOf("mod time gauge", "echo text").find("55%") != std::string::npos, "jauge : Echo a 55 % avec le baton", wordOf("mod time gauge", "echo text")); });
		// l'Echo refait les coups 0,7 seconde plus tard
		once([]() { prey = dummy(1.1, false, 2000); });
		wait(5);
		once([]() { before = hpOf(prey); me()->attack(1, Stat::getMaxAttackCharge(st()), uidToEntity(prey)); dealt = before - hpOf(prey); before = hpOf(prey); if ( Entity* e = uidToEntity(prey) ) { e->getStats()->clearEffect(EFF_BLEEDING); } }); // une arme d'hast fait saigner une fois sur vingt, regle du jeu : 1/30 des PV max
		step([]() { static int last = 0, first = 0; if ( !first ) { first = 1; last = before; } const int now = hpOf(prey); if ( now != last ) // un degat venu d'ailleurs : dire ce qui se trouvait la
			{
				std::string near; Entity* e = uidToEntity(prey); Stat* s = e ? e->getStats() : nullptr;
				for ( node_t* node = map.entities->first; node && e; node = node->next ) { Entity* o = (Entity*)node->element; if ( o != e && o->sprite > 0 && o->parent != e->getUID() && o->parent != me()->getUID() && entityDist(o, e) < 80 && near.size() < 500 ) { near += f("%d@%.0f%s ", (int)o->sprite, entityDist(o, e), o->behavior == &actMagicMissile ? "sort" : o->behavior == &actArrow ? "fleche" : o->behavior == &actMonster ? "monstre" : ""); } }
				say("      tick %d : %d PV puis %d ; mort par %s ; brule %d saigne %d empoisonne %d ; etat %d ; autour : %s", (int)elapsed(), last, now, s ? s->obituary : "", e ? (int)e->flags[BURNING] : 0, s ? (int)s->getEffectActive(EFF_BLEEDING) : 0, s ? (int)s->getEffectActive(EFF_POISONED) : 0, e ? (int)e->monsterState : -1, near.c_str()); last = now;
			} return elapsed() > 20; });
		once([]() { check(hpOf(prey) == before, "avant 0,7 seconde, rien"); });
		wait(26);
		shot("chrono_echo_frappe");
		once([]() { const int again = before - hpOf(prey); check(dealt > 0 && abs(again - (int)std::lround(dealt * 0.55)) <= 1, "0,7 seconde plus tard, l'Echo frappe a 50 %", f("coup %d, Echo %d", dealt, again)); });
		// il suit le trajet
		once([]() { x0 = me()->x; y0 = me()->y; clicking = true; });
		wait(40);
		once([]() { clicking = false; });
		removeAll();
		step([]() { if ( elapsed() < 60 && newTick() ) { me()->x += 0.9 * wayX; me()->y += 0.9 * wayY; } return elapsed() > 62; });
		once([]() { me()->yaw += PI; });
		wait(10);
		shot("chrono_echo");
		once([]() {
			Entity* echo = nullptr; int parts = 0;
			for ( node_t* n = map.entities->first; n; n = n->next ) { Entity* e = (Entity*)n->element; if ( e->mistformGLRender > 2.9 && !e->flags[INVISIBLE] && e->sprite > 0 ) { ++parts; if ( !echo || e->skill[1] == 0 ) { echo = e; } } }
			check(echo && parts >= 8 && entityDist(echo, me()) > 8 && entityDist(echo, me()) < 48, "l'Echo se tient la ou il etait", f("%d morceaux", parts));
			me()->yaw -= PI;
		});
		outside(true, 2.6);
		shot("chrono_exterieur");
		outside(false);
		// l'Echo refait aussi les coups portes a un coffre et a une porte
		static int first; static Uint32 thing; static bool wood;
		for ( int k = 0; k < 2; ++k )
		{
			once([=]() {
				corridor(6); keepAlive(); wood = k == 1;
				const long x = (long)(me()->x + 16 * wayX), y = (long)(me()->y + 16 * wayY); Entity* e = nullptr;
				if ( wood ) { e = newEntity(2, 1, map.entities, nullptr); e->x = x; e->y = y; e->sizex = wayX ? 1 : 8; e->sizey = wayX ? 8 : 1; e->yaw = wayX ? 0 : -PI / 2; e->doorDir = wayX ? 0 : 1; e->behavior = &actDoor; }
				else { e = summonChest(x, y); if ( e ) { e->x = x; e->y = y; } }
				thing = e ? e->getUID() : 0;
			});
			wait(6);
			once([=]() { if ( Entity* e = uidToEntity(thing) ) { (wood ? e->doorHealth : e->chestHealth) = 200; } st()->STR += 12; });
			once([=]() { Entity* e = uidToEntity(thing); me()->attack(1, Stat::getMaxAttackCharge(st()), nullptr); before = e ? (wood ? e->doorHealth : e->chestHealth) : 0; first = 200 - before; });
			wait(10);
			once([=]() { Entity* e = uidToEntity(thing); check(first > 0 && e && (wood ? e->doorHealth : e->chestHealth) == before, wood ? "porte frappee, l'Echo attend" : "coffre frappe, l'Echo attend", f("%d", first)); });
			wait(26);
			shot(wood ? "chrono_echo_porte" : "chrono_echo_coffre");
			once([=]() { Entity* e = uidToEntity(thing); const int again = before - (e ? (wood ? e->doorHealth : e->chestHealth) : before); check(abs(again - (int)std::lround(first * 0.55)) <= 1, wood ? "l'Echo frappe la porte a 50 %" : "l'Echo frappe le coffre a 50 %", f("coup %d, Echo %d", first, again)); if ( e ) { list_RemoveNode(e->mynode); } st()->STR -= 12; });
		}
		// un allie qui prend la place de la cible ne recoit rien
		once([]() { corridor(6); keepAlive(); prey = dummy(1.1, false, 2000); });
		wait(5);
		once([]() { me()->attack(1, Stat::getMaxAttackCharge(st()), uidToEntity(prey)); if ( Entity* e = uidToEntity(prey) ) { list_RemoveNode(e->mynode); } });
		wait(10);
		once([]() { other = dummy(1.1, false, 500, HUMAN); if ( Entity* e = uidToEntity(other) ) { forceFollower(*me(), *e); } before = hpOf(other); });
		wait(110);
		once([]() { Entity* e = uidToEntity(other); check(e && e->checkFriend(me()) && hpOf(other) >= before && before > 0, "un allie a la place de la cible : l'Echo l'epargne", f("%d puis %d PV", before, hpOf(other))); });
		removeAll();
		// tous les sorts du mod : chaque mot en violet de l'infobulle a sa fiche quand on la deplie
		once([]() {
			std::string missing; int seen = 0;
			for ( int id = SPELL_PUGILIST_JUDGEMENT; id <= SPELL_TIME_RIFT; ++id )
			{
				Item* spell = newItem(SPELL_ITEM, EXCELLENT, 0, 1, id, true, nullptr);
				const std::string more = ModClasses::itemText(spell);
				free(spell);
				const auto entry = ItemTooltips.spellItems.find(id);
				if ( entry == ItemTooltips.spellItems.end() ) { missing += f(" %d:absent", id); continue; }
				std::string shown;
				for ( const char* kind : { "template_icon_", "template_desc_" } ) { for ( const auto& one : ItemTooltips.templates[kind + entry->second.internalName] ) { shown += one + " "; } }
				++seen;
				for ( size_t a = shown.find('['); a != std::string::npos; a = shown.find('[', a + 1) )
				{
					const size_t b = shown.find(']', a);
					if ( b == std::string::npos ) { break; }
					const std::string word = shown.substr(a, b - a + 1);
					if ( word != "[Cast]" && more.find(word + ":") == std::string::npos ) { missing += " " + entry->second.internalName + word; }
				}
				say("      %s | %s | %s", entry->second.internalName.c_str(), shown.c_str(), more.c_str());
			}
			check(missing.empty() && seen == 14, "chaque mot en violet des sorts du mod a sa fiche", f("%d sorts;%s", seen, missing.c_str()));
		});
		// Time Rift : degats selon l'INT, ennemi [Rifted], l'Echo la rouvre a 0,7 s avec +20 %
		static int rift1, rift2;
		once([]() { corridor(6); keepAlive(); st()->MP = st()->MAXMP = 100; prey = dummy(2.0, false, 2000); });
		wait(5);
		aimedRift(32.0);
		once([]() { before = hpOf(prey); clicking = true; });
		wait(6);
		once([]() { clicking = false; });
		step([]() { return hpOf(prey) < before || elapsed() > 200; });
		wait(4);
		once([]() { clicking = false; me()->pitch = 0; });
		shot("chrono_faille");
		once([]() { rift1 = before - hpOf(prey); before = hpOf(prey); Entity* e = uidToEntity(prey); check(rift1 > 0 && e && e->getStats()->getEffectActive(EFF_SLOW), "Time Rift blesse et ralentit", f("%d degats, INT %d", rift1, st()->INT)); });
		wait(45);
		once([]() { rift2 = before - hpOf(prey); const int want = (int)std::lround(std::lround(rift1 * 0.55) * 1.2); check(abs(rift2 - want) <= 2, "l'Echo la rouvre : 50 % et +20 % sur [Rifted]", f("%d puis %d, attendu %d", rift1, rift2, want)); });
		removeAll();
		once([]() { keepAlive(); players[0]->openStatusScreen(GUI_MODE_INVENTORY, INVENTORY_MODE_SPELL); });
		wait(30);
		once([]() { players[0]->inventoryUI.itemTooltipDisplay.expanded = true; });
		hover(45, 262, "chrono_sort_retour");
		once([]() { players[0]->inventoryUI.itemTooltipDisplay.expanded = true; });
		hover(85, 262, "chrono_sort_faille");
		once([]() { players[0]->inventory_mode = INVENTORY_MODE_ITEM; players[0]->closeAllGUIs(CLOSEGUI_ENABLE_SHOOTMODE, CLOSEGUI_CLOSE_ALL); });
		// Rembobinage
		once([]() { corridor(6); keepAlive(); st()->MAXHP = 100; st()->HP = 100; });
		wait(170);
		once([]() { x0 = me()->x; y0 = me()->y; prey = dummy(4.5, false, 3000); });
		step([]() { if ( elapsed() < 50 && newTick() ) { me()->x += 1.0 * wayX; me()->y += 1.0 * wayY; } return elapsed() > 80; });
		once([]() { st()->HP = 70; hp0 = 70; });
		wait(10);
		once([]() { check(wordOf("mod time gauge", "rewind text").find("+30") != std::string::npos, "la jauge annonce les PV rendus", wordOf("mod time gauge", "rewind text")); castSpellInit(me()->getUID(), getSpellFromID(SPELL_REWIND), false, false); });
		wait(3);
		once([]() { int smoke = 0; for ( node_t* n = map.entities->first; n; n = n->next ) { Entity* e = (Entity*)n->element; smoke += e->behavior == &actSprite && e->sprite == 170 && entityDist(e, me()) < 40; } check(smoke == 0, "Rembobinage : aucune fumee devant les yeux", f("%d nuages", smoke)); });
		shot("chrono_rembobinage");
		once([]() {
			check(fabs(me()->x - x0) + fabs(me()->y - y0) < 17 && st()->HP == 100, "Rembobinage : retour en arriere et PV rendus", f("ecart %.0f, %d PV", fabs(me()->x - x0) + fabs(me()->y - y0), st()->HP));
			check(st()->MAXMP - st()->MP == 12, "12 PM", f("%d", st()->MAXMP - st()->MP));
			check(ModClasses::refusesCast(0, SPELL_REWIND) && wordOf("mod time gauge", "echo text").find("100%") != std::string::npos, "en recharge, Echo a 100 %", wordOf("mod time gauge", "echo text") + " | " + wordOf("mod time gauge", "rewind text"));
		});
		wait(8);
		shot("chrono_rembobinage2");
		once([]() { hp0 = atoi(wordOf("mod time gauge", "rewind text").c_str()); check(hp0 >= 15 && hp0 <= 16, "16 s de recharge avec le manteau", f("%d s", hp0)); st()->HP = 10; });
		// une part du coup est rendue, 40 % au plus ; en levitation aussi
		once([]() { st()->INT = 10; });
		wait(820);
		removeAll();
		once([]() { keepAlive(); st()->HP = 100; corridor(6); me()->setEffect(EFF_LEVITATING, true, 400, false); prey = dummy(1.5, false, 3000); });
		wait(170);
		once([]() { st()->HP = 20; });
		wait(3);
		once([]() { castSpellInit(me()->getUID(), getSpellFromID(SPELL_REWIND), false, false); });
		wait(2);
		once([]() { Entity* e = uidToEntity(prey); check(st()->HP == 60, "40 % des PV max au plus, meme en levitation", f("%d PV", st()->HP)); check(e && e->getStats()->getEffectActive(EFF_SLOW), "10 INT : ralentit les ennemis proches"); });
		// Echo mortel
		once([]() { keepAlive(); st()->MP = 20; if ( Entity* e = uidToEntity(prey) ) { e->x = me()->x + 14 * wayX; e->y = me()->y + 14 * wayY; me()->attack(1, Stat::getMaxAttackCharge(st()), e); } });
		wait(20);
		once([]() { if ( Entity* e = uidToEntity(prey) ) { e->getStats()->HP = 1; } before = st()->MP; });
		wait(140);
		once([]() { check(hpOf(prey) <= 0 && st()->MP >= before + 3, "l'Echo tue : +3 PM", f("%d puis %d PM, %s", before, st()->MP, popup("Echo").c_str())); });
		removeAll();
		// infobulles
		once([]() { players[0]->openStatusScreen(GUI_MODE_INVENTORY, INVENTORY_MODE_ITEM); });
		wait(40);
		for ( int k = 0; k < 2; ++k )
		{
			auto point = [=]() { const SDL_Rect at = weaponSlot(Player::PaperDoll_t::SLOT_CLOAK); mousex = omousex = at.x; mousey = omousey = at.y; mousexrel = 1; inputs.getVirtualMouse(0)->draw_cursor = true; inputs.getVirtualMouse(0)->lastMovementFromController = false; };
			step([=]() { if ( k == 0 ) { const SDL_Rect at = weaponSlot(); mousex = omousex = at.x; mousey = omousey = at.y; mousexrel = 1; inputs.getVirtualMouse(0)->draw_cursor = true; inputs.getVirtualMouse(0)->lastMovementFromController = false; } else { point(); } return elapsed() > 60; });
			once([=]() { pendingShot = k ? "test_chrono_infobulle_manteau.png" : "test_chrono_infobulle_baton.png"; });
			step([=]() { if ( k == 0 ) { const SDL_Rect at = weaponSlot(); mousex = omousex = at.x; mousey = omousey = at.y; mousexrel = 1; } else { point(); } return pendingShot.empty() || elapsed() > 100; });
		}
		once([]() { players[0]->inventory_mode = INVENTORY_MODE_SPELL; });
		wait(30);
		hover(45, 262, "chrono_infobulle_sort");
		once([]() { players[0]->inventory_mode = INVENTORY_MODE_ITEM; players[0]->closeAllGUIs(CLOSEGUI_ENABLE_SHOOTMODE, CLOSEGUI_CLOSE_ALL); });
		once([]() {
			savegameCurrentFileIndex = 9;
			const int res = saveGame(9);
			SaveGameInfo info = getSaveGameInfo(true, 9);
			check(res == 0 && !info.players.empty() && info.players[0].char_class == CLASS_CHRONOMANCER, "sauvegarde relue avec la bonne classe");
			deleteSaveGame(SINGLE, 9);
			for ( int i = 0; i < 12; ++i ) { st()->EXP = 100; me()->handleEffects(st()); }
			check(st()->LVL > 5, "montee de niveau", f("niveau %d, FOR %d DEX %d CON %d INT %d PER %d CHR %d", st()->LVL, st()->STR, st()->DEX, st()->CON, st()->INT, st()->PER, st()->CHR));
		});
		nextFloor();
		wait(20);
		clearFloor();
		once([]() { corridor(6); keepAlive(); me()->x += 16 * wayX; me()->y += 16 * wayY; });
		wait(170);
		outside(true, 3.2);
		step([]() { if ( elapsed() < 24 && newTick() ) { me()->x -= 0.75 * wayY; me()->y += 0.75 * wayX; } return elapsed() > 60; });
		shot("chrono_echo_dehors");
		dumpScene("chrono");
		outside(false);
		once([]() { me()->x += 18 * wayY; me()->y -= 18 * wayX; prey = dummy(2.2, false, 2000); });
		wait(170);
		once([]() { Entity* e = uidToEntity(prey); if ( e ) { me()->x += 18 * wayX; me()->y += 18 * wayY; me()->attack(1, Stat::getMaxAttackCharge(st()), e); } });
		step([]() { if ( elapsed() < 40 && newTick() ) { me()->x -= 0.9 * wayX; me()->y -= 0.9 * wayY; } return elapsed() > 89; });
		shot("chrono_echo_coup");
		wait(4);
		shot("chrono_echo_coup2");
		once([]() { players[0]->closeAllGUIs(CLOSEGUI_ENABLE_SHOOTMODE, CLOSEGUI_CLOSE_ALL); });
	}

	void scenarioAssassin()
	{
		static Uint32 prey, other; static int before, slow, fast, pair, hp1, trailSeen; static real_t speed0, widest, veil; static int skilled;
		static const Uint32 HIDDEN = 0x200;
		once([]() {
			check(client_classes[0] == CLASS_ASSASSIN, "classe choisie", playerClassLangEntry(client_classes[0], 0));
			check(st()->STR == -1 && st()->DEX == 2, "FOR -1, DEX 2", f("FOR %d DEX %d CON %d INT %d, PV %d PM %d", st()->STR, st()->DEX, st()->CON, st()->INT, st()->MAXHP, st()->MAXMP));
			check(st()->weapon && st()->weapon->type == ANELACE_SWORD && ModClasses::relicName(st()->weapon) && !st()->shield, "une dague en main, l'autre main libre", st()->weapon ? st()->weapon->getName() : "");
			Item* plain = newItem(ANELACE_SWORD, st()->weapon->status, 0, 1, 0, true, nullptr);
			check(!ModClasses::relicName(plain) && st()->weapon->weaponGetAttack(st()) == plain->weaponGetAttack(st()) && st()->weapon->weaponGetAttack(st()) == 2, "la dague de l'ombre neuve : 2 d'attaque", f("%d contre %d", st()->weapon->weaponGetAttack(st()), plain->weaponGetAttack(st())));
			free(plain);
			check(find(TOOL_TINKERING_KIT) && find(TOOL_METAL_SCRAP) && find(TOOL_METAL_SCRAP)->count >= 6, "kit de bricolage et ferraille", f("%d ferrailles", find(TOOL_METAL_SCRAP) ? find(TOOL_METAL_SCRAP)->count : 0));
			bool dash = false; for ( node_t* n = players[clientnum]->magic.spellList.first; n; n = n->next ) { dash = dash || ((spell_t*)n->element)->ID == SPELL_SHADOW_DASH; }
			check(dash && !knows(SPELL_DASH) && getCostOfSpell(getSpellFromID(SPELL_SHADOW_DASH), me()) == 5, "sort Shadow Dash connu, 5 PM, a part du Dash du jeu", f("%d", getCostOfSpell(getSpellFromID(SPELL_SHADOW_DASH), me())));
			std::string bar; for ( int i = 0; i < NUM_HOTBAR_SLOTS; ++i ) { Item* it = uidToItem(players[0]->hotbar.slots()[i].item); bar += f("[%s] ", it ? it->getName() : "-"); }
			say("      barre : %s ; attaque %d", bar.c_str(), Entity::getAttack(me(), st(), true));
		});
		clearFloor();
		once([]() { corridor(6); });
		wait(20);
		shot("assassin_depart");
		// camouflage : personne ne l'a vu
		once([]() { prey = dummy(3.2, false, 100, GOBLIN, false); sneaking = true; Entity* e = uidToEntity(prey); if ( e ) { e->yaw = atan2(wayY, wayX); } });
		wait(20);
		once([]() { check(st()->MISC_FLAGS[SEAL_FLAG] & HIDDEN, "accroupi sans bouclier : camoufle", f("sneaking %d, drapeaux %x", st()->sneaking, st()->MISC_FLAGS[SEAL_FLAG])); Entity* e = uidToEntity(prey); if ( e ) { e->yaw = atan2(-wayY, -wayX); } });
		step([]() { Entity* e = uidToEntity(prey); if ( e && elapsed() % 25 == 0 ) { e->yaw = atan2(me()->y - e->y, me()->x - e->x); } return elapsed() > 150; });
		shot("assassin_camoufle");
		once([]() { Entity* e = uidToEntity(prey); check(e && e->monsterState != MONSTER_STATE_ATTACK && e->monsterTarget != (Sint32)me()->getUID(), "un ennemi qui le regarde ne le trouve pas", f("etat %d", e ? (int)e->monsterState : -1)); });
		once([]() { before = hpOf(prey); me()->x = uidToEntity(prey) ? uidToEntity(prey)->x - 16 * wayX : me()->x; me()->y = uidToEntity(prey) ? uidToEntity(prey)->y - 16 * wayY : me()->y; me()->attack(1, 0, uidToEntity(prey)); check(hpOf(prey) == before, "camoufle, on ne peut pas frapper"); });
		removeAll();
		once([]() { sneaking = false; });
		wait(20);
		once([]() { check(!(st()->MISC_FLAGS[SEAL_FLAG] & HIDDEN), "debout : plus de camouflage"); });
		// vu en train de se cacher
		for ( int again = getenv("MODTEST_FOIS") ? atoi(getenv("MODTEST_FOIS")) : 1; again > 0; --again )
		{
		once([]() { sneaking = false; }); wait(20);
		once([]() { corridor(6); keepAlive(); prey = dummy(2.5, false, 100, GOBLIN, false); });
		wait(5);
		once([]() { Entity* e = uidToEntity(prey); if ( e && e->getStats() ) { e->getStats()->clearEffect(EFF_ASLEEP); e->getStats()->EFFECTS_TIMERS[EFF_ASLEEP] = 0; } }); // endormi, il ne verrait rien : c'est voulu
		step([]() { Entity* e = uidToEntity(prey); if ( !me() ) { return true; } st()->HP = st()->MAXHP; if ( e && e->getStats() ) { e->getStats()->clearEffect(EFF_ASLEEP); } if ( elapsed() < 10 ) { return false; } if ( e && e->monsterState != MONSTER_STATE_ATTACK && elapsed() % 20 == 0 ) { e->yaw = e->monsterLookDir = atan2(me()->y - e->y, me()->x - e->x); if ( elapsed() > 100 ) { e->monsterAcquireAttackTarget(*me(), MONSTER_STATE_ATTACK); } } return (e && e->monsterState == MONSTER_STATE_ATTACK) || elapsed() > 200; });
		once([]() { Entity* e = uidToEntity(prey); check(e && e->monsterState == MONSTER_STATE_ATTACK, "debout, l'ennemi l'attaque", e ? f("etat %d, cible %d, ecart %.0f, arme %d, special %d, drapeaux %x, invisible %d, t%u", (int)e->monsterState, (int)(e->monsterTarget == (Sint32)me()->getUID()), entityDist(e, me()), e->getStats() && e->getStats()->weapon ? (int)e->getStats()->weapon->type : -1, (int)e->monsterSpecialState, st()->MISC_FLAGS[SEAL_FLAG], (int)me()->flags[INVISIBLE], ticks) : "disparu"); sneaking = true; keepAlive(); });
		wait(15);
		once([]() { const int seen = (st()->MISC_FLAGS[SEAL_FLAG] >> 16) & 0xFF; Entity* e = uidToEntity(prey); check(seen == 1 && e && e->monsterState != MONSTER_STATE_WAIT && e->monsterTarget == (Sint32)me()->getUID(), "celui qui l'a vu se cacher le voit encore", f("%d temoin, drapeaux %x, accroupi %d, defense %d, etat %d, cible %d, ecart %.0f, %s, endormi %d aveugle %d paralyse %d", seen, st()->MISC_FLAGS[SEAL_FLAG], st()->sneaking, (int)st()->defending, e ? (int)e->monsterState : -1, e ? (int)(e->monsterTarget == (Sint32)me()->getUID()) : -1, e ? entityDist(e, me()) : 0.0, st()->shield ? st()->shield->getName() : "main libre", e && e->getStats() ? (int)e->getStats()->getEffectActive(EFF_ASLEEP) : -1, e && e->getStats() ? (int)e->getStats()->getEffectActive(EFF_BLIND) : -1, e && e->getStats() ? (int)e->getStats()->getEffectActive(EFF_PARALYZED) : -1)); keepAlive(); });
		if ( again > 1 ) { removeAll(); }
		}
		shot("assassin_vu");
		removeAll();
		once([]() { sneaking = false; keepAlive(); });
		wait(15);
		// Backstab
		once([]() { corridor(6); keepAlive(); sneaking = true; });
		wait(20);
		once([]() { prey = dummy(1.2, true, 500, GOBLIN); });
		wait(12);
		shot("assassin_invite");
		once([]() { check(shown("mod backstab"), "derriere un ennemi : le bouton Backstab apparait"); before = hpOf(prey); clicking = true; });
		wait(3);
		once([]() { clicking = false; });
		shot("assassin_backstab");
		wait(6);
		once([]() { hp1 = before - hpOf(prey); check(hp1 >= 2 * Entity::getAttack(me(), st(), true), "Backstab : critique qui ignore l'armure", f("%d degats, attaque %d, armure %d", hp1, Entity::getAttack(me(), st(), true), AC(uidToEntity(prey) ? uidToEntity(prey)->getStats() : st()))); });
		once([]() { check(!(st()->MISC_FLAGS[SEAL_FLAG] & HIDDEN), "le Backstab le revele"); });
		wait(160);
		once([]() { check(!(st()->MISC_FLAGS[SEAL_FLAG] & HIDDEN), "pas de camouflage pendant 6 secondes"); });
		shot("assassin_recharge");
		wait(170);
		once([]() { check(st()->MISC_FLAGS[SEAL_FLAG] & HIDDEN, "six secondes plus tard, il se cache a nouveau"); });
		removeAll();
		once([]() { st()->DEX = 10; prey = dummy(1.2, true, 1000, GOBLIN); });
		wait(12);
		once([]() { before = hpOf(prey); clicking = true; });
		wait(3);
		once([]() { clicking = false; });
		wait(6);
		once([]() { const int now = before - hpOf(prey); check(now - hp1 >= 68 && now - hp1 <= 80, "10 DEX : +7 % des PV max de la cible", f("%d contre %d", now, hp1)); });
		removeAll();
		wait(320);
		once([]() { st()->DEX = 2; prey = dummy(1.2, true, 5, GOBLIN); });
		wait(12);
		once([]() { check(st()->MISC_FLAGS[SEAL_FLAG] & HIDDEN, "cache avant le coup fatal"); clicking = true; });
		wait(3);
		once([]() { clicking = false; });
		wait(12);
		once([]() { check(hpOf(prey) <= 0 && (st()->MISC_FLAGS[SEAL_FLAG] & HIDDEN), "cible tuee : la recharge est effacee, toujours camoufle"); });
		shot("assassin_mise_a_mort");
		// tout contre une creature libre de ses mouvements : il la bouscule, elle ne se retourne pas
		static real_t facing, closest; static bool turned; static std::string when; when.clear();
		removeAll();
		once([]() {
			corridor(6); keepAlive(); prey = dummy(1.6, true, 5, GOBLIN, false); facing = atan2(wayY, wayX); closest = 99; turned = false; walking = true;
			if ( Entity* e = uidToEntity(prey) ) { e->getStats()->clearEffect(EFF_ASLEEP); }
		});
		step([]() { if ( Entity* e = uidToEntity(prey) ) { if ( elapsed() < 6 || (!shown("mod backstab") && closest > 98) ) { e->monsterState = MONSTER_STATE_WAIT; e->yaw = e->monsterLookDir = facing; if ( entityDist(e, me()) > 23 ) { return elapsed() > 150; } } const bool now = fabs(remainder(e->yaw - facing, 2 * PI)) > 0.6 || e->monsterState != MONSTER_STATE_WAIT; if ( now && !turned ) { when = f("image %d, etat %d, cible %d (moi %d), cache %d, ecart %.0f, lacet %.2f", (int)elapsed(), (int)e->monsterState, (int)e->monsterTarget, (int)me()->getUID(), (st()->MISC_FLAGS[SEAL_FLAG] & HIDDEN) ? 1 : 0, entityDist(e, me()), fabs(remainder(e->yaw - facing, 2 * PI))); } turned = turned || now; closest = std::min(closest, entityDist(e, me())); } return elapsed() > 150; });
		shot("assassin_colle");
		once([]() { Entity* e = uidToEntity(prey); walking = false; check(e && !turned && closest < 13 && shown("mod backstab"), "tout contre elle : elle ne se retourne pas, le bouton Backstab reste", f("ecart %.0f au plus pres, bouton %d, cache %d, [%s], etat %d, lacet %.2f de trop", closest, shown("mod backstab") ? 1 : 0, (st()->MISC_FLAGS[SEAL_FLAG] & HIDDEN) ? 1 : 0, when.c_str(), e ? (int)e->monsterState : -1, e ? fabs(remainder(e->yaw - facing, 2 * PI)) : 0)); });
		once([]() { if ( Entity* e = uidToEntity(prey) ) { e->yaw = e->monsterLookDir = facing + PI; } clicking = true; }); // elle se retourne pile au moment du clic
		wait(4);
		once([]() { clicking = false; });
		wait(10);
		once([]() { check(hpOf(prey) <= 0 && (st()->MISC_FLAGS[SEAL_FLAG] & HIDDEN), "elle se retourne au moment du clic : le Backstab part quand meme"); });
		removeAll();
		once([]() { corridor(6); keepAlive(); prey = dummy(1.2, true, 900, GOBLIN, false); turned = false; if ( Entity* e = uidToEntity(prey) ) { e->getStats()->clearEffect(EFF_ASLEEP); } });
		wait(14);
		once([]() { before = hpOf(prey); if ( Entity* e = uidToEntity(prey) ) { facing = e->yaw; } clicking = true; });
		step([]() { Entity* e = uidToEntity(prey); if ( e && hpOf(prey) == before ) { facing = e->yaw; } const bool now = e && hpOf(prey) < before && fabs(remainder(e->yaw - facing, 2 * PI)) > 0.6; if ( now && !turned ) { when = f("image %d, etat %d, lacet %.2f", (int)elapsed(), (int)e->monsterState, fabs(remainder(e->yaw - facing, 2 * PI))); } turned = turned || now; if ( elapsed() > 3 ) { clicking = false; } return elapsed() > 18; });
		once([]() { check(hpOf(prey) < before && !turned, "le coup porte : sa victime garde le dos tourne le temps du geste", f("%d degats, %s", before - hpOf(prey), when.c_str())); });
		step([]() { if ( me() ) { st()->HP = st()->MAXHP; } return elapsed() > 60; }); // le gobelin a parfois un baton de feu
		once([]() { Entity* e = uidToEntity(prey); check(e && e->monsterTarget == (Sint32)me()->getUID(), "puis elle se retourne contre lui", e ? f("etat %d", (int)e->monsterState) : ""); sneaking = false; });
		removeAll();
		wait(20);
		// saignement
		once([]() { corridor(6); keepAlive(); prey = dummy(1.0, false, 1000, GOBLIN); });
		wait(6);
		once([]() { before = hpOf(prey); me()->attack(1, Stat::getMaxAttackCharge(st()), uidToEntity(prey)); hp1 = before - hpOf(prey); before = hpOf(prey); });
		wait(12);
		shot("assassin_saignement");
		wait(160);
		once([]() { const int bled = before - hpOf(prey); const int due = std::max(1, (int)std::lround(hp1 * 0.12)); check(hp1 > 0 && bled == due, "saignement : 12 % du coup en 3 s", f("coup %d, saignement %d", hp1, bled)); });
		once([]() { before = hpOf(prey); int sum = 0; for ( int i = 0; i < 6; ++i ) { const int h = hpOf(prey); me()->attack(1, 0, uidToEntity(prey)); hp1 = std::max(i ? hp1 : 0, h - hpOf(prey)); } sum = before - hpOf(prey); before = sum; prey = prey; });
		static int after;
		once([]() { after = hpOf(prey); });
		wait(170);
		once([]() { const int bled = after - hpOf(prey), due = std::max(1, (int)std::lround(hp1 * 0.12)); check(bled == due, "six coups : le saignement ne se cumule pas, le plus fort compte", f("plus fort coup %d, saignement %d", hp1, bled)); });
		removeAll();
		// vitesse des dagues
		once([]() { players[0]->hud.weapon->skill[0] = 0; });
		punchTime(&fast);
		once([]() { Item* plain = newItem(IRON_SWORD, EXCELLENT, 0, 1, 0, true, &st()->inventory); useItem(plain, 0); });
		wait(60);
		punchTime(&slow);
		once([]() { useItem(find(ANELACE_SWORD), 0); });
		wait(60);
		// fabrication de la deuxieme dague
		once([]() {
			Item* kit = find(TOOL_TINKERING_KIT);
			GenericGUI[0].openGUI(GUI_TYPE_TINKERING, kit);
		});
		wait(50);
		shot("assassin_fabrication");
		once([]() {
			Item* model = nullptr; int metal = 0, magic = 0;
			for ( node_t* n = GenericGUI[0].tinkeringTotalItems.first; n; n = n->next ) { Item* i = (Item*)n->element; if ( i && i->type == ANELACE_SWORD ) { model = i; } }
			check(model && GenericGUI[0].tinkeringGetCraftingCost(model, &metal, &magic) && metal == 6 && magic == 0, "la dague est dans la liste du kit", f("%d ferraille, %d magie", metal, magic));
			const int scrap = find(TOOL_METAL_SCRAP) ? find(TOOL_METAL_SCRAP)->count : 0;
			if ( model ) { GenericGUI[0].tinkeringCraftItem(model); }
			Item* made = bagged(ANELACE_SWORD);
			if ( made ) { made->status = EXCELLENT; } if ( st()->weapon ) { st()->weapon->status = EXCELLENT; } // le jeu fabrique parfois un objet use, et les coups usent l'arme
			check(made && made->weaponGetAttack(st()) == 2, "la dague fabriquee aussi", made ? f("%d", made->weaponGetAttack(st())) : "");
			check(made && ModClasses::relicName(made) && scrap - (find(TOOL_METAL_SCRAP) ? find(TOOL_METAL_SCRAP)->count : 0) == 6, "dague fabriquee pour 6 ferrailles", desc(made));
		});
		wait(10);
		once([]() { players[0]->closeAllGUIs(CLOSEGUI_ENABLE_SHOOTMODE, CLOSEGUI_CLOSE_ALL); });
		once([]() { Item* made = bagged(ANELACE_SWORD); if ( made ) { useItem(made, 0); } });
		wait(40);
		once([]() { check(ModClasses::leftDagger(0) && st()->weapon && st()->weapon->type == ANELACE_SWORD && AC(st()) < 9, "la deuxieme dague va dans la main du bouclier", f("%s / %s, CA %d", st()->weapon ? st()->weapon->getName() : "-", st()->shield ? st()->shield->getName() : "-", AC(st()))); });
		once([]() { // la main gauche ajoute son attaque : 2 et 2 font 4
			Item* const left = st()->shield; const int two = Entity::getAttack(me(), st(), true); st()->shield = nullptr; const int only = Entity::getAttack(me(), st(), true); st()->shield = left;
			const std::string rows = ModClasses::itemRows(st()->weapon);
			check(left && left->weaponGetAttack(st()) == 2 && st()->weapon->weaponGetAttack(st()) == 2 && two - only == 2 && ModClasses::offhandAttack(st()) == 2, "deux dagues : 2 d'attaque chacune, 4 a deux", f("attaque %d avec une, %d avec deux", only, two));
			check(rows.find("Off-hand: +2 Sword Damage") != std::string::npos && rows.find("+75% Damage, -5% Attack Speed") != std::string::npos, "l'infobulle dit ce que donne la main gauche", rows);
		});
		shot("assassin_deux_dagues");
		outside(true, 1.2);
		once([]() { // la dague gauche est le reflet de la droite, bras compris
			Entity *r = limb(me(), 6), *l = limb(me(), 7), *ra = limb(me(), 4), *la = limb(me(), 5);
			if ( !r || !l || !ra || !la ) { check(false, "membres de l'Assassin"); return; }
			auto along = [](Entity* e) { return (e->x - me()->x) * cos(me()->yaw) + (e->y - me()->y) * sin(me()->yaw); };
			auto aside = [](Entity* e) { return (e->y - me()->y) * cos(me()->yaw) - (e->x - me()->x) * sin(me()->yaw); };
			auto turn = [](real_t a) { return fabs(remainder(a, 2 * PI)); };
			check(fabs(along(r) - along(l)) < 0.3 && fabs(aside(r) + aside(l)) < 0.3 && fabs(r->z - l->z) < 0.1 && turn(r->yaw - me()->yaw + l->yaw - me()->yaw) < 0.05 && turn(r->pitch - l->pitch) < 0.05,
				"deux dagues symetriques sur le corps", f("droite %.2f %.2f %.2f lacet %.2f tangage %.2f roulis %.2f ; gauche %.2f %.2f %.2f lacet %.2f tangage %.2f roulis %.2f ; bras %.2f et %.2f", along(r), aside(r), r->z, r->yaw - me()->yaw, r->pitch, r->roll, along(l), aside(l), l->z, l->yaw - me()->yaw, l->pitch, l->roll, ra->yaw - me()->yaw, la->yaw - me()->yaw));
		});
		shot("assassin_exterieur");
		// vu de dehors, a l'arret puis en avancant : les deux bras frappent, l'un apres l'autre
		for ( int run = 0; run < 2; ++run )
		{
			static real_t seen[2][2]; static std::vector<real_t> right, left; static real_t walked, x0, y0; static int photo;
			once([=]() { corridor(9); keepAlive(); right.clear(); left.clear(); clicking = true; walking = run; x0 = me()->x; y0 = me()->y; photo = 0; });
			step([=]() {
				if ( !newTick() ) { return false; }
				clicking = elapsed() % 25 < 8;
				Entity *ra = limb(me(), 4), *la = limb(me(), 5);
				if ( !ra || !la ) { return elapsed() > 100; }
				right.push_back(fabs(remainder(ra->pitch, 2 * PI))); left.push_back(fabs(remainder(la->pitch, 2 * PI)));
				if ( !photo && elapsed() > 12 && left.back() > 1.3 ) { photo = 1; pendingShot = f("test_assassin_gauche_%d.png", run); }
				return elapsed() > 100;
			});
			once([=]() {
				walked = hypot(me()->x - x0, me()->y - y0); clicking = walking = false;
				const real_t r = right.empty() ? 0 : *std::max_element(right.begin(), right.end()), l = left.empty() ? 0 : *std::max_element(left.begin(), left.end());
				int hitsR = 0, hitsL = 0;
				for ( size_t i = 1; i < right.size() && i < left.size(); ++i ) { hitsR += right[i] > 1.2 && right[i - 1] <= 1.2; hitsL += left[i] > 1.2 && left[i - 1] <= 1.2; }
				check(r > 1.2 && l > 1.2 && hitsR > 1 && abs(hitsR - hitsL) <= 2 && (!run || walked > 16), run ? "de dehors, en avancant : les deux dagues frappent" : "de dehors, a l'arret : les deux dagues frappent", f("amplitude droite %.2f, gauche %.2f ; coups %d et %d ; %.0f unites parcourues", r, l, hitsR, hitsL, walked));
			});
			wait(30);
			once([=]() { Entity* la = limb(me(), 5); check(la && fabs(remainder(la->pitch, 2 * PI)) < 0.9, "puis le bras gauche se repose", la ? f("%.2f", la->pitch) : ""); });
		}
		dumpScene("assassin");
		outside(false);
		punchTime(&pair);
		once([]() { check(fast < slow && pair <= slow && pair >= fast, "vitesse : dague +30 %, deux dagues 5 % de moins", f("epee %d ticks, dague %d, deux dagues %d", slow, fast, pair)); });
		static int strength;
		once([]() { corridor(6); keepAlive(); strength = st()->STR; st()->STR = 40; prey = dummy(1.0, false, 1000, GOBLIN); }); // de gros coups : le rapport se mesure
		wait(6);
		once([]() { before = hpOf(prey); me()->attack(1, Stat::getMaxAttackCharge(st()), uidToEntity(prey)); hp1 = before - hpOf(prey); before = hpOf(prey); });
		wait(9);
		once([]() { const int second = before - hpOf(prey); check(hp1 >= 10 && second >= hp1 * 0.65 && second <= hp1 * 0.85, "la deuxieme dague frappe a 75 %", f("droite %d, gauche %d", hp1, second)); st()->STR = strength; });
		once([]() { clicking = true; });
		wait(6);
		shot("assassin_frappe_1");
		wait(5);
		shot("assassin_frappe_2");
		once([]() { clicking = false; });
		wait(40);
		once([]() { sneaking = true; });
		wait(15);
		once([]() { const int seen = (st()->MISC_FLAGS[SEAL_FLAG] >> 16) & 0xFF; check((st()->MISC_FLAGS[SEAL_FLAG] & HIDDEN), "deux dagues n'empechent pas le camouflage", f("%d temoin", seen)); sneaking = false; });
		wait(15);
		once([]() { useItem(st()->shield, 0); });
		wait(20);
		once([]() { check(!st()->shield && st()->weapon && bagged(ANELACE_SWORD), "la dague de gauche se range d'un clic"); Item* torch = find(TOOL_TORCH); if ( torch ) { useItem(torch, 0); } sneaking = true; });
		wait(25);
		once([]() { check(st()->shield && !(st()->MISC_FLAGS[SEAL_FLAG] & HIDDEN), "torche en main : pas de camouflage", st()->shield ? st()->shield->getName() : "rien"); sneaking = false; useItem(st()->shield, 0); });
		removeAll();
		wait(20);
		// Dash
		once([]() { corridor(6); keepAlive(); speed0 = me()->x * wayX + me()->y * wayY; castSpellInit(me()->getUID(), getSpellFromID(SPELL_SHADOW_DASH), false, false); });
		step([]() { return st()->MP < st()->MAXMP || elapsed() > 60; });
		wait(3);
		shot("assassin_dash");
		once([]() { trailSeen = 0; widest = veil = 0; });
		step([]() { veil = std::max(veil, (real_t)ModClasses::dashView(0)); trailSeen = std::max(trailSeen, shades()); widest = std::max(widest, kick()); return elapsed() >= 25; });
		once([]() { check(veil > 0.8 && veil <= 1.0 && trailSeen == 0, "dans ses yeux : un voile au bord, jamais sa propre traine", f("%.2f et %d", veil, trailSeen)); check(widest > 3.0 && widest < 6.5, "le champ de vision s'ouvre a peine", f("%.1f degres", widest)); });
		once([]() { check(st()->MAXMP - st()->MP == 5 || st()->MAXMP - st()->MP == 4, "Dash : 5 PM", f("%d PM, deplacement %.0f", st()->MAXMP - st()->MP, fabs(me()->x * wayX + me()->y * wayY - speed0))); check(ModClasses::refusesCast(0, SPELL_SHADOW_DASH), "Dash en recharge"); check(ModClasses::dashSpeed(0) == 1.0, "3 DEX : pas de bonus"); });
		wait(175);
		once([]() { check(shades() == 0 && ModClasses::dashView(0) == 0.f && fabs(kick()) < 0.1, "le Dash fini, plus rien ne reste a l'image", f("%.2f degre", kick())); });
		once([]() { check(!ModClasses::refusesCast(0, SPELL_SHADOW_DASH), "pret apres 4 secondes"); st()->DEX = 10; st()->STR = 60; keepAlive(); corridor(6); prey = dummy(1.0, false, 30000, GOBLIN); }); // de vrais degats, sans arrondi
		wait(5);
		once([]() { int sum = 0; for ( int i = 0; i < 40; ++i ) { const int h = hpOf(prey); me()->attack(1, 0, uidToEntity(prey)); sum += h - hpOf(prey); } hp1 = sum; castSpellInit(me()->getUID(), getSpellFromID(SPELL_SHADOW_DASH), false, false); });
		step([]() { return st()->MP < st()->MAXMP || elapsed() > 60; });
		wait(3);
		once([]() { check(fabs(ModClasses::dashSpeed(0) - 1.15) < 0.001, "10 DEX : vitesse +15 % apres un Dash"); if ( Entity* foe = uidToEntity(prey) ) { const int hard = ModClasses::meleeDamage(st(), foe, 100, false); check(hard == 150, "10 DEX : le coup critique vaut exactement 150 %", f("%d pour 100", hard)); } int sum = 0; Entity* e = uidToEntity(prey); if ( e ) { e->x = me()->x + 14 * wayX; e->y = me()->y + 14 * wayY; } for ( int i = 0; i < 40; ++i ) { const int h = hpOf(prey); me()->attack(1, 0, uidToEntity(prey)); sum += h - hpOf(prey); } check(sum > hp1, "10 DEX : tous les coups sont critiques", f("%d contre %d degats en 40 coups", sum, hp1)); });
		wait(4);
		shot("assassin_critique");
		wait(145);
		once([]() { Entity* foe = uidToEntity(prey); check(ModClasses::dashSpeed(0) == 1.0 && foe && ModClasses::meleeDamage(st(), foe, 100, false) == 150, "apres 3 s : plus de vitesse, les critiques restent"); });
		wait(30);
		once([]() { Entity* foe = uidToEntity(prey); check(foe && ModClasses::meleeDamage(st(), foe, 100, false) == 100, "bonus fini apres 3,33 s"); });
		// le Dash du jeu, s'il l'apprend, reste celui du jeu : ni ombre, ni critiques, ni recharge
		removeAll();
		once([]() { corridor(6); keepAlive(); addSpell(SPELL_DASH, 0, true); check(knows(SPELL_DASH) && knows(SPELL_SHADOW_DASH), "les deux Dash tiennent ensemble dans le grimoire"); trailSeen = 0; veil = 0; });
		wait(10);
		once([]() { speed0 = me()->x * wayX + me()->y * wayY; me()->yaw += PI; });
		wait(5);
		once([]() { skilled = st()->getProficiency(PRO_THAUMATURGY); st()->setProficiency(PRO_THAUMATURGY, 80); castSpellInit(me()->getUID(), getSpellFromID(SPELL_DASH), false, false); }); // assez bon pour ne pas rater le sort
		step([]() { return st()->MP < st()->MAXMP || elapsed() > 250; }); // lui s'incante
		step([]() { veil = std::max(veil, (real_t)ModClasses::dashView(0)); return elapsed() > 40; });
		once([]() { const real_t moved = fabs(me()->x * wayX + me()->y * wayY - speed0); check(moved > 12 && veil == 0 && ModClasses::dashSpeed(0) == 1.0 && !ModClasses::refusesCast(0, SPELL_DASH), "le Dash du jeu marche comme dans le jeu, sans rien du Shadow Dash", f("%.0f unites, voile %.2f", moved, veil)); st()->setProficiency(PRO_THAUMATURGY, skilled); me()->yaw -= PI; st()->DEX = 2; st()->STR = -1; });
		removeAll();
		// infobulles
		once([]() { players[0]->openStatusScreen(GUI_MODE_INVENTORY, INVENTORY_MODE_ITEM); });
		wait(40);
		step([]() { const SDL_Rect at = slotOf(bagged(ANELACE_SWORD)); mousex = omousex = at.x; mousey = omousey = at.y; mousexrel = 1; inputs.getVirtualMouse(0)->draw_cursor = true; inputs.getVirtualMouse(0)->lastMovementFromController = false; return elapsed() > 60; });
		once([]() { pendingShot = "test_assassin_infobulle.png"; });
		step([]() { const SDL_Rect at = slotOf(bagged(ANELACE_SWORD)); mousex = omousex = at.x; mousey = omousey = at.y; mousexrel = 1; return pendingShot.empty() || elapsed() > 100; });
		once([]() { players[0]->inventory_mode = INVENTORY_MODE_SPELL; });
		wait(30);
		hover(45, 262, "assassin_infobulle_dash");
		once([]() { players[0]->inventory_mode = INVENTORY_MODE_ITEM; players[0]->closeAllGUIs(CLOSEGUI_ENABLE_SHOOTMODE, CLOSEGUI_CLOSE_ALL); });
		// marchands : la dague d'ombre +1 ou +2
		static std::vector<Uint32> keepers;
		removeAll();
		once([]() {
			corridor(6); keepers.clear();
			for ( int i = 0; i < 14; ++i ) // armureries (1) et boutiques de chasse (9) en alternance
			{
				const int far = 2 + i % 5, aside = i / 5 - 1;
				Entity* e = spawn(SHOPKEEPER, (long)(me()->x + 16 * far * wayX - 16 * aside * wayY), (long)(me()->y + 16 * far * wayY + 16 * aside * wayX));
				if ( e && e->getStats() ) { e->getStats()->MISC_FLAGS[STAT_FLAG_NPC] = i % 2 ? 9 : 1; keepers.push_back(e->getUID()); }
			}
		});
		wait(10);
		once([]() {
			int open = 0, with = 0, most = 0; bool right = true; std::string seen;
			for ( Uint32 uid : keepers )
			{
				Entity* e = uidToEntity(uid); Stat* s = e ? e->getStats() : nullptr;
				if ( !s || !s->inventory.first ) { continue; }
				++open; int here = 0;
				for ( node_t* n = s->inventory.first; n; n = n->next )
				{
					Item* it = (Item*)n->element;
					if ( it->type != ANELACE_SWORD || !ModClasses::relicName(it) ) { continue; }
					++with; most = std::max(most, ++here);
					int there = 0; for ( node_t* m = s->inventory.first; m; m = m->next ) { there += ((Item*)m->element)->x == it->x && ((Item*)m->element)->y == it->y; }
					right = right && (it->beatitude == 1 || it->beatitude == 2) && it->identified && it->count == 1 && there == 1 && it->x < Player::ShopGUI_t::MAX_SHOP_X && it->y < Player::ShopGUI_t::MAX_SHOP_Y;
					seen += f("+%d a %d or ; ", (int)it->beatitude, it->buyValue(clientnum));
				}
			}
			check(open >= 8 && with >= 1 && most == 1 && right, "des marchands d'armes proposent une dague d'ombre +1 ou +2, a sa place dans la vitrine", f("%d sur %d, %d par boutique au plus : %s", with, open, most, seen.c_str()));
			Entity* first = keepers.empty() ? nullptr : uidToEntity(keepers[0]);
			Stat* s = first ? first->getStats() : nullptr;
			if ( !s ) { check(false, "un marchand de test"); return; }
			auto count = [s](int bonus) { int c = 0; for ( node_t* n = s->inventory.first; n; n = n->next ) { Item* it = (Item*)n->element; c += it->type == ANELACE_SWORD && ModClasses::relicName(it) && it->beatitude == bonus; } return c; };
			const int had1 = count(1), had2 = count(2);
			for ( int i = 0; i < 300; ++i ) { ModClasses::stockShop(0, s, local_rng); }
			const int one = count(1) - had1, two = count(2) - had2;
			check(one + two > 100 && one + two < 200 && one > two && two > 15, "une boutique d'armes sur deux, +2 plus rare que +1", f("%d en +1 et %d en +2 sur 300", one, two));
			for ( int type = 1; type <= 10; ++type ) { for ( int i = 0; type != 8 && i < 30; ++i ) { ModClasses::stockShop(type, s, local_rng); } }
			check(count(1) + count(2) == had1 + had2 + one + two, "les autres boutiques n'en vendent pas");
			client_classes[0] = CLASS_SANCTIFIER;
			for ( int i = 0; i < 100; ++i ) { ModClasses::stockShop(0, s, local_rng); ModClasses::stockShop(8, s, local_rng); }
			client_classes[0] = CLASS_ASSASSIN;
			check(count(1) + count(2) == had1 + had2 + one + two, "sans Assassin dans la partie, aucune");
		});
		removeAll();
		once([]() {
			savegameCurrentFileIndex = 9;
			const int res = saveGame(9);
			SaveGameInfo info = getSaveGameInfo(true, 9);
			check(res == 0 && !info.players.empty() && info.players[0].char_class == CLASS_ASSASSIN, "sauvegarde relue avec la bonne classe");
			deleteSaveGame(SINGLE, 9);
		});
		nextFloor();
		once([]() { check(st()->weapon && ModClasses::relicName(st()->weapon) && bagged(ANELACE_SWORD), "les dagues suivent a l'etage suivant"); });
	}
