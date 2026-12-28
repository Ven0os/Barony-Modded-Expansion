	// Scenarios du Hexeater. Inclus par mod_tests.cpp, dans son espace de noms anonyme.
	const int HEX_HOOD_MODEL = 2572, MAW_MODEL = 2575; // capuche, robe, robe courte, puis trois gueules de deux images
	int hexEaten(int player) { return stats[player]->MISC_FLAGS[CURSE_FLAG]; }
	std::vector<Entity*> maws(Entity* around = nullptr)
	{
		std::vector<Entity*> v;
		for ( node_t* n = map.entities->first; n; n = n->next ) { Entity* e = (Entity*)n->element; if ( e->sprite >= MAW_MODEL && e->sprite < MAW_MODEL + 6 && (!around || entityDist(e, around) < 16 * 9) ) { v.push_back(e); } }
		return v;
	}
	void castHexNow() { st()->MP = st()->MAXMP; castSpellInit(me()->getUID(), getSpellFromID(SPELL_HUNGRY_HEX), false, false); }
	int hexCast[4]; // projectiles vus, le plus grand modele, PM depenses, tics
	void hexShoot() // un lancer normal, jusqu'a la fin des projectiles
	{
		once([]() { hexCast[0] = hexCast[1] = 0; castHexNow(); });
		step([]() { const auto v = maws(); hexCast[0] = std::max(hexCast[0], (int)v.size()); for ( Entity* e : v ) { hexCast[1] = std::max(hexCast[1], (e->sprite - MAW_MODEL) / 2 + 1); } return (hexCast[0] && v.empty()) || elapsed() > 200; });
		once([]() { hexCast[2] = st()->MAXMP - st()->MP; });
		wait(4);
	}
	void setHex(int points) { once([=]() { st()->MISC_FLAGS[CURSE_FLAG] = points; keepAlive(); }); wait(3); }
	Item* cursed(ItemType type, int beatitude, int count = 1) { Item* item = newItem(type, WORN, beatitude, count, 0, true, nullptr); Item* mine = itemPickup(0, item); free(item); return mine; }

	void scenarioHexeater()
	{
		static Uint32 prey, other, third; static int dealt, before;
		once([]() {
			check(client_classes[0] == CLASS_HEXEATER, "classe choisie", playerClassLangEntry(client_classes[0], 0));
			check(st()->MAXHP == 25 && st()->MAXMP == 45, "25 PV, 45 PM", f("FOR %d DEX %d CON %d INT %d PER %d CHR %d, PV %d PM %d", st()->STR, st()->DEX, st()->CON, st()->INT, st()->PER, st()->CHR, st()->MAXHP, st()->MAXMP));
			check(ModClasses::relicName(st()->helmet) && ModClasses::relicName(st()->breastplate), "deux reliques portees", f("%s, %s", st()->helmet ? st()->helmet->getName() : "-", st()->breastplate ? st()->breastplate->getName() : "-"));
			check(knows(SPELL_HUNGRY_HEX) && getCostOfSpell(getSpellFromID(SPELL_HUNGRY_HEX), me()) == 6, "un sort, 6 PM", f("%s, %d PM", getSpellFromID(SPELL_HUNGRY_HEX)->getSpellName(), getCostOfSpell(getSpellFromID(SPELL_HUNGRY_HEX), me())));
			std::string bar; for ( int i = 0; i < NUM_HOTBAR_SLOTS; ++i ) { Item* it = uidToItem(players[0]->hotbar.slots()[i].item); bar += f("[%s] ", it ? it->getName() : "-"); }
			check(bar.find("[spell]") != std::string::npos, "son sort est dans la barre", bar);
			Entity *hat = limb(me(), 9), *coat = limb(me(), 1);
			check(coat && (coat->sprite == HEX_HOOD_MODEL + 1 || coat->sprite == HEX_HOOD_MODEL + 2) && hat && hat->sprite == HEX_HOOD_MODEL, "capuche et robe portees", f("torse %d, tete %d", coat ? coat->sprite : 0, hat ? hat->sprite : 0));
			check(find(IRON_DAGGER) && find(IRON_DAGGER)->beatitude == -1 && find(LEATHER_HELM) && find(LEATHER_HELM)->beatitude == -1, "deux objets maudits pour commencer");
		});
		clearFloor();
		once([]() { corridor(6); keepAlive(); });
		wait(20);
		once([]() { check(wordOf("mod hex gauge", "hex name") == "Hex Bolt" && wordOf("mod hex gauge", "hex count") == "0/9", "jauge", wordOf("mod hex gauge", "hex name") + " | " + wordOf("mod hex gauge", "hex count")); });
		shot("hex_yeux");
		// le bouton du portrait, la fenetre, puis le repas
		once([]() { players[0]->openStatusScreen(GUI_MODE_INVENTORY, INVENTORY_MODE_ITEM); });
		wait(30);
		shot("hex_sac");
		once([]() {
			auto& menu = players[0]->GUI.dropdownMenu; menu.open("paper_doll");
			auto& options = menu.allDropDowns["paper_doll"].options;
			check(!options.empty() && options.front().text == "Devour a Cursed Item", "menu Options a la manette", options.empty() ? "vide" : options.front().text);
			menu.close();
			Frame* bag = players[0]->inventoryUI.frame ? players[0]->inventoryUI.frame->findFrame("mod sanctify") : nullptr;
			Button* button = bag ? bag->findButton("sanctify button") : nullptr;
			check(button && !bag->isDisabled() && !button->isDisabled(), "bouton Devour allume");
			if ( button ) { button->activate(); }
			check(GenericGUI[0].itemfxGUI.bOpen && GenericGUI[0].itemfxGUI.currentMode == GenericGUIMenu::ItemEffectGUI_t::ITEMFX_MODE_MOD_SANCTIFY, "il ouvre la fenetre");
		});
		wait(30);
		step([]() { const SDL_Rect at = slotOf(find(IRON_DAGGER)); mousex = omousex = at.x; mousey = omousey = at.y; mousexrel = 1; inputs.getVirtualMouse(0)->draw_cursor = true; inputs.getVirtualMouse(0)->lastMovementFromController = false; return elapsed() > 40; });
		shot("hex_fenetre");
		once([]() {
			Frame* base = GenericGUI[0].itemfxGUI.itemEffectFrame ? GenericGUI[0].itemfxGUI.itemEffectFrame->findFrame("itemfx base") : nullptr;
			const std::string line = base && base->findField("mod odds 0") ? base->findField("mod odds 0")->getText() : "";
			check(line == "+1 Curse, the item is destroyed", "la fenetre annonce le repas", line);
		});
		step([]() { const SDL_Rect at = slotOf(find(FOOD_BREAD)); mousex = omousex = at.x; mousey = omousey = at.y; mousexrel = 1; return elapsed() > 30; });
		shot("hex_fenetre_refus");
		once([]() {
			Item* bread = find(FOOD_BREAD); check(bread && !bless(bread) && find(FOOD_BREAD) && hexEaten(0) == 0, "un objet normal est refuse");
			GenericGUI[0].executeOnItemClick(find(IRON_DAGGER));
			check(!find(IRON_DAGGER) && hexEaten(0) == 1, "la dague maudite disparait, +1", f("%d", hexEaten(0)));
			GenericGUI[0].closeGUI(); mousex = mousey = omousex = omousey = 0;
			players[0]->closeAllGUIs(CLOSEGUI_ENABLE_SHOOTMODE, CLOSEGUI_CLOSE_ALL);
		});
		wait(4);
		once([]() { check(popup("Devoured") == "Devoured: +1 Curse", "annonce du repas", popup("Devoured")); });
		once([]() {
			check(bless(find(LEATHER_HELM)) && !find(LEATHER_HELM) && hexEaten(0) == 2, "le casque aussi", f("%d", hexEaten(0)));
			Item* stack = cursed(POTION_WATER, -2, 3); check(stack && bless(stack) && find(POTION_WATER) && find(POTION_WATER)->count == 2 && hexEaten(0) == 4, "une pile se mange une par une, -2 vaut 2", f("%d", hexEaten(0)));
			Item* quiver = cursed(QUIVER_SILVER, -1, 5); check(quiver && !bless(quiver) && hexEaten(0) == 4, "un carquois ne nourrit pas");
			// un objet maudit equipe, qu'on ne peut plus retirer
			Item* ring = cursed(RING_STRENGTH, -5); st()->ring = ring;
			check(ring && bless(ring) && !st()->ring && !find(RING_STRENGTH) && hexEaten(0) == 9, "l'anneau maudit coince au doigt se mange, +5", f("%d, anneau %s", hexEaten(0), st()->ring ? "encore la" : "parti"));
		});
		wait(6);
		shot("hex_evolution");
		once([]() {
			check(popup("New form") == "New form: Hex Fork", "annonce de la nouvelle forme", popup("New form"));
			check(wordOf("mod hex gauge", "hex name") == "Hex Fork" && wordOf("mod hex gauge", "hex count") == "9/22", "la jauge suit", wordOf("mod hex gauge", "hex name") + " | " + wordOf("mod hex gauge", "hex count"));
			check(std::string(getSpellFromID(SPELL_HUNGRY_HEX)->getSpellName()) == "Hex Fork" && std::string(ModClasses::spellFormIcon(0, SPELL_HUNGRY_HEX)) == "items/images/spells/hungry_hex_2.png", "le sort change de nom et d'image", getSpellFromID(SPELL_HUNGRY_HEX)->getSpellName());
		});
		// les cinq formes : nombre de gueules, taille, degats
		static const int points[5] = { 0, 9, 22, 42, 75 }, count[5] = { 1, 3, 3, 3, 3 }, size[5] = { 1, 1, 2, 2, 3 };
		for ( int k = 0; k < 5; ++k )
		{
			setHex(points[k]);
			once([]() { prey = dummy(3.5, false, 5000); });
			wait(3);
			hexShoot();
			once([=]() {
				dealt = 5000 - hpOf(prey);
				const int power = (int)std::lround((10 + points[k] / 2) * (1 + 0.04 * std::max(0, (int)statGetINT(st(), me()))));
				check(hexCast[0] == count[k] && hexCast[1] == size[k] && hexCast[2] == 6, f("forme %d : gueules, taille, 6 PM", k + 1).c_str(), f("%d gueules, taille %d, %d PM", hexCast[0], hexCast[1], hexCast[2]));
				check(dealt >= power * 0.6 && dealt <= power * 2.6, f("forme %d : degats", k + 1).c_str(), f("%d recus, infobulle +%d", dealt, power));
			});
			removeAll();
			wait(5);
		}
		// Hex Hunt : une proie decalee est rattrapee ; pas avec Hex Bolt
		for ( int k = 0; k < 2; ++k )
		{
			setHex(k ? 22 : 0);
			once([]() { prey = dummy(4.0, false, 5000, GOBLIN, true, 0.9); });
			wait(3);
			hexShoot();
			once([=]() { check((hpOf(prey) < 5000) == (k == 1), k ? "Hex Hunt rattrape une proie decalee" : "Hex Bolt va tout droit", f("%d degats", 5000 - hpOf(prey))); });
			removeAll();
			wait(5);
		}
		// Hex Burst : l'eclat touche le voisin, pas celui qui est loin
		setHex(42);
		once([]() { prey = dummy(2.5, false, 5000, GOBLIN, true, 0); other = dummy(3.4, false, 5000, GOBLIN, true, 0); third = dummy(5.5, false, 5000, GOBLIN, true, 0); });
		wait(3);
		hexShoot();
		once([]() { check(hpOf(prey) < 5000 && hpOf(other) < 5000 && hpOf(third) == 5000, "Hex Burst eclate a 1,5 case", f("%d, voisin %d, loin %d", 5000 - hpOf(prey), 5000 - hpOf(other), 5000 - hpOf(third))); });
		removeAll();
		wait(5);
		// Hex Maw : devore sous 10 % des PV, rend 3 PM ; pas au-dessus
		setHex(75);
		for ( int k = 0; k < 2; ++k )
		{
			once([=]() { prey = dummy(2.5, false, 5000); if ( Entity* e = uidToEntity(prey) ) { e->getStats()->HP = k ? 480 : 900; } });
			wait(3);
			hexShoot();
			once([=]() { check(k ? hpOf(prey) <= 0 && hexCast[2] == 3 : hpOf(prey) > 500, k ? "Hex Maw devore sous 10 % et rend 3 PM" : "a 18 % des PV, pas de festin", f("%d PV restants, %d PM", hpOf(prey), hexCast[2])); });
			if ( k ) { shot("hex_devore_yeux"); }
			removeAll();
			wait(5);
		}
		// Blight : 35 % avec la capuche, 25 % sans
		once([]() {
			for ( int hood = 1; hood >= 0; --hood )
			{
				Item* hat = st()->helmet; if ( !hood ) { st()->helmet = nullptr; }
				int cursedOnes = 0;
				for ( int i = 0; i < 400; ++i )
				{
					Entity* e = spawn(GOBLIN, (long)(me()->x + 32 * wayX), (long)(me()->y + 32 * wayY));
					if ( !e ) { continue; }
					Stat* s = e->getStats(); list_FreeAll(&s->inventory); s->weapon = newItem(IRON_SWORD, WORN, 0, 1, 0, false, nullptr); s->HP = 0;
					ModClasses::onKill(me(), e);
					cursedOnes += s->weapon && s->weapon->beatitude == -1;
					list_RemoveNode(e->mynode);
				}
				check(abs(cursedOnes - (hood ? 140 : 100)) < 38, hood ? "Blight : 35 % avec la capuche" : "Blight : 25 % sans", f("%d sur 400", cursedOnes));
				st()->helmet = hat;
			}
		});
		wait(10);
		// infobulles, a la forme 3
		setHex(25);
		once([]() { keepAlive(); players[0]->openStatusScreen(GUI_MODE_INVENTORY, INVENTORY_MODE_ITEM); });
		wait(40);
		hoverSlot(Player::PaperDoll_t::SLOT_HELM, "hex_infobulle_capuche");
		hoverSlot(Player::PaperDoll_t::SLOT_BREASTPLATE, "hex_infobulle_robe");
		once([]() { players[0]->inventory_mode = INVENTORY_MODE_SPELL; });
		wait(30);
		hover(45, 262, "hex_infobulle_sort");
		once([]() { players[0]->inventoryUI.itemTooltipDisplay.expanded = true; }); hover(45, 262, "hex_details_sort"); once([]() { players[0]->inventoryUI.itemTooltipDisplay.expanded = false; });
		once([]() { players[0]->inventory_mode = INVENTORY_MODE_ITEM; players[0]->closeAllGUIs(CLOSEGUI_ENABLE_SHOOTMODE, CLOSEGUI_CLOSE_ALL); });
		once([]() {
			savegameCurrentFileIndex = 9;
			const int res = saveGame(9);
			SaveGameInfo info = getSaveGameInfo(true, 9);
			check(res == 0 && !info.players.empty() && info.players[0].char_class == CLASS_HEXEATER && info.players[0].stats.MISC_FLAGS.size() > CURSE_FLAG && info.players[0].stats.MISC_FLAGS[CURSE_FLAG] == 25, "sauvegarde relue : classe et repas");
			deleteSaveGame(SINGLE, 9);
			for ( int i = 0; i < 12; ++i ) { st()->EXP = 100; me()->handleEffects(st()); }
			check(st()->LVL > 5, "montee de niveau", f("niveau %d, INT %d, PV %d PM %d", st()->LVL, st()->INT, st()->MAXHP, st()->MAXMP));
		});
	}

	void scenarioHexeaterVue() // images : chaque forme en vol, son impact, puis la classe de l'exterieur
	{
		clearFloor();
		once([]() { corridor(6); keepAlive(); });
		wait(10);
		static const int points[5] = { 0, 9, 22, 42, 75 };
		for ( int k = 0; k < 5; ++k )
		{
			setHex(points[k]);
			once([=]() { Uint32 id = dummy(3.6, false, 5000); if ( Entity* e = uidToEntity(id) ) { if ( k == 4 ) { e->getStats()->HP = 450; } } });
			wait(4);
			once([]() { castHexNow(); });
			step([]() { return !maws().empty() || elapsed() > 200; });
			wait(3);
			shot(f("hex_vol_%d", k + 1));
			step([]() { return maws().empty() || elapsed() > 60; });
			for ( int i = 1; i <= 3; ++i ) { wait(i < 3 ? 3 : 6); shot(f("hex_choc_%d_%d", k + 1, i)); }
			wait(20);
			removeAll();
		}
		outside(true, 0.85);
		once([]() { players[0]->camera().z = 0.5; players[0]->camera().vang = 0.0; });
		wait(8);
		shot("hex_dehors");
		once([]() { bless(cursed(IRON_SWORD, -2)); st()->MISC_FLAGS[CURSE_FLAG] = 14; bless(cursed(IRON_SWORD, -2)); });
		for ( int i = 1; i <= 4; ++i ) { wait(4); shot(f("hex_repas_%d", i)); }
	}

	// ----- hote6 : Assassin ; client6 : Hexeater. Il se nourrit, son sort evolue, les deux jeux sont d'accord
	void scenarioHost6()
	{
		static Uint32 prey; static int seen, big;
		openHost();
		chooseClass("assassin");
		waitGame();
		placeGuest("place");
		once([]() { Entity* hat = limb(guest(), 9); check(client_classes[1] == CLASS_HEXEATER && hat && hat->sprite == HEX_HOOD_MODEL, "l'hote voit le Hexeater et sa capuche", f("tete %d", hat ? hat->sprite : 0)); });
		tell("mange");
		await("mange_fait");
		once([]() { check(hexEaten(1) == 2, "deux objets du sac devores : l'hote le sait", f("%d", hexEaten(1))); });
		// un objet maudit porte : l'hote doit aussi le retirer
		once([]() { stats[1]->MISC_FLAGS[CURSE_FLAG] = 74; });
		tell("points");
		await("coiffe");
		once([]() { check(stats[1]->helmet && stats[1]->helmet->beatitude == -2, "l'invite porte un casque maudit", stats[1]->helmet ? f("%s %+d", stats[1]->helmet->getName(), stats[1]->helmet->beatitude) : "rien"); });
		tell("croque");
		await("croque_fait");
		once([]() { check(!stats[1]->helmet && hexEaten(1) == 76, "le casque porte est devore chez l'hote aussi", f("%s, %d", stats[1]->helmet ? "encore la" : "parti", hexEaten(1))); prey = guestDummy(3.5, false, 3000); stats[1]->MP = stats[1]->MAXMP; });
		wait(10);
		tell("lance");
		once([]() { seen = big = 0; });
		step([]() { const auto v = maws(guest()); seen = std::max(seen, (int)v.size()); for ( Entity* e : v ) { big = std::max(big, (e->sprite - MAW_MODEL) / 2 + 1); } return (seen && v.empty()) || elapsed() > 400; });
		wait(5);
		once([]() { check(seen == 3 && big == 3 && hpOf(prey) < 3000, "Hex Maw de l'invite : trois gueules, touche chez l'hote", f("%d, taille %d, %d degats", seen, big, 3000 - hpOf(prey))); });
		once([]() { if ( Entity* e = uidToEntity(prey) ) { e->getStats()->HP = 250; } });
		tell("acheve");
		step([]() { return hpOf(prey) <= 0 || elapsed() > 400; });
		once([]() { check(hpOf(prey) <= 0, "il devore la proie affaiblie"); });
		await("vu");
		tell("etage");
		changeFloor(-1);
		tell("fin", []() { return std::vector<int>{ hexEaten(1) }; });
		wait(200);
	}
	void scenarioClient6()
	{
		static int seen, late;
		joinHost();
		chooseClass("hexeater");
		waitGame();
		takePlace("place");
		await("mange");
		once([]() { check(bless(find(IRON_DAGGER)) && bless(find(LEATHER_HELM)) && !find(IRON_DAGGER) && !find(LEATHER_HELM), "ses deux objets maudits disparaissent"); });
		step([]() { late = elapsed(); return hexEaten(clientnum) == 2 || elapsed() > 150; });
		once([]() { check(hexEaten(clientnum) == 2, "l'invite connait son repas", f("%d, %d ticks apres", hexEaten(clientnum), late)); });
		tell("mange_fait");
		await("points");
		once([]() { Item* item = newItem(LEATHER_HELM, WORN, -2, 1, 0, true, nullptr); Item* mine = itemPickup(clientnum, item); free(item); if ( st()->helmet ) { Item* old = st()->helmet; useItem(old, clientnum); } if ( mine ) { useItem(mine, clientnum); } });
		wait(60);
		tell("coiffe");
		await("croque");
		once([]() { Item* worn = st()->helmet; check(worn && worn->beatitude == -2 && bless(worn) && !st()->helmet, "il croque le casque coince sur sa tete"); });
		wait(40);
		tell("croque_fait");
		await("lance");
		once([]() { seen = 0; check(wordOf("mod hex gauge", "hex name") == "Hex Maw" && wordOf("mod hex gauge", "hex count") == "76", "sa jauge a suivi", wordOf("mod hex gauge", "hex name") + " | " + wordOf("mod hex gauge", "hex count")); castSpellInit(me()->getUID(), getSpellFromID(SPELL_HUNGRY_HEX), false, false); });
		step([]() { const auto v = maws(); seen = std::max(seen, (int)v.size()); if ( seen && pendingShot.empty() && elapsed() < 400 && v.size() == 3 && entityDist(v[0], me()) > 14 ) { pendingShot = "test_duo_hex_vol.png"; return true; } return elapsed() > 400; });
		once([]() { check(seen == 3, "l'invite voit ses trois gueules", f("%d", seen)); });
		await("acheve");
		once([]() { castSpellInit(me()->getUID(), getSpellFromID(SPELL_HUNGRY_HEX), false, false); });
		wait(60);
		tell("vu");
		await("etage");
		await("fin", 3000);
		wait(60);
		shot("duo_jauge_etage");
		once([]() { check(heard.size() && hexEaten(clientnum) == heard[0], "le compte tient a l'etage suivant", f("%d", hexEaten(clientnum))); });
		wait(90);
	}
