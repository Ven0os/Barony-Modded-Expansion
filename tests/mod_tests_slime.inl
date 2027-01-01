	// La tenue du Humanoid Slime et la fenetre de Metamorphosis. Inclus par mod_tests.cpp, apres mod_tests_golem.inl.
	const int SUIT_MODEL = 2899;	// tete, manteau, manteau sous une cape, quatre bras, deux mains, deux jambes
	const int HAIR_MODEL = SUIT_MODEL + 17, WOMAN_COAT = HAIR_MODEL + 7;	// les sept autres coiffures, puis les deux manteaux de la femme
	int headOf(const Stat* s) { return s->mod_hair ? HAIR_MODEL + (int)s->mod_hair - 1 : SUIT_MODEL; }
	int coatOf(const Stat* s) { return s->sex == FEMALE ? WOMAN_COAT + (s->cloak != nullptr) : SUIT_MODEL + 1 + (s->cloak != nullptr); }
	const ItemType SUIT_TYPES[3] = { SILVER_BREASTPIECE, SILVER_GAUNTLETS, SILVER_BOOTS };
	Item** suitSlot(int i) { Item** worn[3] = { &st()->breastplate, &st()->gloves, &st()->shoes }; return worn[i]; }
	bool dressed() { for ( int i = 0; i < 3; ++i ) { const Item* p = *suitSlot(i); if ( !p || p->type != SUIT_TYPES[i] || !ModClasses::isSuit(p) ) { return false; } } return true; }
	int suitsOwned() { int n = 0; for ( node_t* node = st()->inventory.first; node; node = node->next ) { n += ModClasses::isSuit((Item*)node->element); } return n; }
	std::string limbsSeen() { std::string all = f("tete %d", me()->sprite); for ( int part = 1; part <= 5; ++part ) { all += f(" %d", limb(me(), part) ? limb(me(), part)->sprite : 0); } return all; }
	bool suitSeen(int coat = 1) { const auto part = [](int i) { return limb(me(), i) ? limb(me(), i)->sprite - SUIT_MODEL : -1; }; return me()->sprite == headOf(st()) && (coat == 2) == (st()->cloak != nullptr) && part(1) == coatOf(st()) - SUIT_MODEL && part(2) == 9 && part(3) == 10 && part(4) >= 3 && part(4) <= 6 && part(5) >= 3 && part(5) <= 6; }
	std::string measures()	// tout ce qu'un equipement peut changer
	{
		Entity* my = me(); Stat* s = st(); int blessed = 0; std::string harm;
		for ( int k = 0; k < 7; ++k ) { harm += f(" %.3f", Entity::getDamageTableMultiplier(my, *s, (DamageTableType)k)); }
		const double hold = Entity::getACEffectiveness(my, s, true, nullptr, nullptr, blessed);
		return f("FOR %d DEX %d CON %d INT %d PER %d CHR %d, CA %d x %.3f (%d benedictions), attaque %d, poids %d, PV %d/%d, PM %d/%d, degats%s", statGetSTR(s, my), statGetDEX(s, my), statGetCON(s, my), statGetINT(s, my), statGetPER(s, my), statGetCHR(s, my), AC(s), hold, blessed, Entity::getAttack(my, s, true), players[0]->movement.getCharacterWeight(), s->HP, s->MAXHP, s->MP, s->MAXMP, harm.c_str());
	}
	std::string nakedMeasures() { Item* kept[3]; for ( int i = 0; i < 3; ++i ) { kept[i] = *suitSlot(i); *suitSlot(i) = nullptr; } const std::string all = measures(); for ( int i = 0; i < 3; ++i ) { *suitSlot(i) = kept[i]; } return all; }
	void givePrey(std::vector<std::pair<int, int>> bodies) { once([=]() { std::string all; for ( auto& b : bodies ) { all += f("%d:%d:12,6,8,3,4,-2;", b.first, b.second); } st()->attributes["mod_prey"] = all; }); }
	void metamorphose() { once([]() { st()->MP = st()->MAXMP; castSpellInit(me()->getUID(), getSpellFromID(SPELL_METAMORPHOSE), false, false); }); wait(60); }
	void chooseBody(int type) { once([=]() { Frame* list = gameUIFrame[0]->findFrame("mod prey list"); Button* b = list ? list->findButton(f("prey %d", type).c_str()) : nullptr; check(b != nullptr, "la liste montre ce corps", f("%d", type)); if ( b ) { b->activate(); } }); wait(60); }
	void slimeView(double turn, const std::string& picture) { once([=]() { auto& cam = players[0]->camera(); const double a = me()->yaw + turn; cam.x = me()->x / 16 + 0.95 * cos(a); cam.y = me()->y / 16 + 0.95 * sin(a); cam.z = 0.9; cam.ang = a + PI; cam.vang = 0.0; }); wait(6); shot(picture); }

	int onFloor() { int n = 0; for ( node_t* k = map.entities->first; k; k = k->next ) { n += ((Entity*)k->element)->behavior == &actItem; } return n; }
	void dragPiece(int piece, bool out, const std::string& picture)	// le vrai geste : prendre la piece sur le portrait, la lacher dans une case vide du sac ou hors de la fenetre
	{
		const auto point = [=](bool there) {
			static const Player::PaperDoll_t::PaperDollSlotType PARTS[3] = { Player::PaperDoll_t::SLOT_BREASTPLATE, Player::PaperDoll_t::SLOT_GLOVES, Player::PaperDoll_t::SLOT_BOOTS };
			SDL_Rect at = weaponSlot(PARTS[piece]);
			if ( there && out ) { at = SDL_Rect{ 800, 300, 0, 0 }; }
			else if ( there )
			{
				int x = 4, y = 3; const auto taken = [&]() { for ( node_t* n = st()->inventory.first; n; n = n->next ) { const Item* i = (Item*)n->element; if ( i->x == x && i->y == y && itemCategory(i) != SPELL_CAT ) { return true; } } return false; };
				while ( y > 0 && taken() ) { if ( --x < 0 ) { x = 4; --y; } }
				if ( Frame* slot = players[0]->inventoryUI.getInventorySlotFrame(x, y) ) { const SDL_Rect pos = slot->getAbsoluteSize(); at = SDL_Rect{ pos.x + pos.w / 2, pos.y + pos.h / 2, 0, 0 }; }
			}
			mousex = omousex = at.x; mousey = omousey = at.y; mousexrel = 1; inputs.getVirtualMouse(0)->draw_cursor = true; inputs.getVirtualMouse(0)->lastMovementFromController = false;
		};
		static int floor0;
		step([=]() { point(false); return elapsed() > 25; });
		once([=]() { floor0 = onFloor(); clicking = true; });
		step([=]() { point(false); return elapsed() > 8; });
		step([=]() { point(true); return elapsed() > 20; });
		once([=]() { check(inputs.getUIInteraction(0)->selectedItem == *suitSlot(piece), "la souris tient la piece", (*suitSlot(piece))->getName()); if ( !picture.empty() ) { pendingShot = "test_" + picture + ".png"; } });
		step([=]() { point(true); return pendingShot.empty() || elapsed() > 100; });
		once([]() { clicking = false; });
		step([=]() { point(true); return elapsed() > 20; });
		once([=]() { check(dressed() && suitsOwned() == 3 && onFloor() == floor0 && !inputs.getUIInteraction(0)->selectedItem, out ? "lachee hors de la fenetre, elle reste sur lui" : "lachee dans le sac, elle reste sur lui", messages(1)); });
	}

	// les coiffures et les deux manteaux, tous en photo, a cote d'humains du jeu
	void scenarioSlimeHair()
	{
		clearFloor();
		once([]() { corridor(6); keepAlive(); });
		wait(60);
		once([]() {
			int spells = 0; for ( node_t* n = st()->inventory.first; n; n = n->next ) { Item* i = (Item*)n->element; if ( itemCategory(i) == SPELL_CAT ) { spell_t* one = getSpellFromItem(0, i, false); spells += one && one->ID == SPELL_ACID_SPRAY; } } check(spells == 1, "il a toujours Acid Spray", f("%d", spells));
			bool kept = true; for ( int look = 0; look < 2; ++look ) { for ( int hair = 0; hair < ModClasses::SLIME_HAIRS; ++hair ) { Stat s(0); s.playerRace = RACE_SLIME; s.stat_appearance = look; s.mod_hair = hair; const Uint32 sent = ModClasses::packedLook(&s); s.mod_hair = 0; s.stat_appearance = sent; ModClasses::unpackLook(&s); kept = kept && sent < 256 && s.mod_hair == (Uint32)hair && s.stat_appearance == (Uint32)look; } }
			for ( int look = 0; look < 18; ++look ) { Stat s(0); s.playerRace = RACE_HUMAN; s.stat_appearance = look; s.mod_hair = 5; kept = kept && ModClasses::packedLook(&s) == (Uint32)look; ModClasses::unpackLook(&s); kept = kept && s.stat_appearance == (Uint32)look && !s.mod_hair; }
			check(kept, "la coiffure voyage avec l'apparence, et les humains ne changent pas");
		});
		outside(true, 0.95);
		for ( int woman = 0; woman < 2; ++woman ) { for ( int hair = 0; hair < ModClasses::SLIME_HAIRS; ++hair )
		{
			once([=]() { st()->sex = woman ? FEMALE : MALE; st()->mod_hair = hair; });
			wait(6);
			once([=]() { check(suitSeen() && ModClasses::isRaceHead(me()->sprite) && ModClasses::isSlime(0), (std::string(ModClasses::hairName(hair)) + (woman ? ", femme" : ", homme")).c_str(), limbsSeen()); });
			const std::string who = f("%s%d", woman ? "f" : "h", hair);
			slimeView(0, "cheveux_" + who + "_face"); slimeView(PI / 2, "cheveux_" + who + "_profil"); slimeView(PI - 0.6, "cheveux_" + who + "_dos");
		} }
		for ( int woman = 0; woman < 2; ++woman ) { for ( int look : { 0, 1, 2 } )
		{
			once([=]() { st()->playerRace = RACE_HUMAN; st()->sex = woman ? FEMALE : MALE; st()->stat_appearance = look; });
			wait(6);
			const std::string who = f("humain_%s%d", woman ? "f" : "h", look);
			slimeView(0, "cheveux_" + who + "_face"); slimeView(PI / 2, "cheveux_" + who + "_profil"); slimeView(PI - 0.6, "cheveux_" + who + "_dos");
		} }
		once([]() { st()->playerRace = RACE_SLIME; st()->stat_appearance = 0; });
		outside(false);
	}

	// au menu : la classe, puis la race, puis les fleches de la ligne Slime, comme un joueur
	void press(const char* name) { once([=]() { Frame* card = findDeepFrame(MainMenu::main_menu_frame, clientnum == 0 ? "card0" : "card1"); Button* b = card ? findDeep(card, name) : nullptr; check(b != nullptr, (std::string("bouton ") + name).c_str()); if ( b ) { b->activate(); } }); wait(20); }
	void arrow(const char* name) // les fleches n'apparaissent qu'une fois la ligne choisie, comme chez les humains
	{
		once([=]() { Frame* card = findDeepFrame(MainMenu::main_menu_frame, clientnum == 0 ? "card0" : "card1"); Frame* list = card ? findDeepFrame(card, "slime_hairs") : nullptr; if ( list && !findDeep(card, name) ) { list->select(); list->activate(); } });
		wait(5); press(name);
	}
	void pickSlime(int hair, bool woman) // dans la fiche de creation, jusqu'au retour a la fiche
	{
		click("class"); click("slime"); wait(20); press("back_button");
		click("race"); wait(20);
		for ( int i = 1; i <= hair; ++i ) { arrow("hair_downarrow"); once([=]() { check(stats[clientnum]->mod_hair == (Uint32)i && stats[clientnum]->stat_appearance == 0, "la fleche change la coiffure", ModClasses::hairName(i)); }); }
		press(woman ? "female" : "male");
	}
	void soloLobby()
	{
		step([]() { return findDeep(MainMenu::main_menu_frame, "button") || findDeep(MainMenu::main_menu_frame, "Play Game") || elapsed() > 1000; }); wait(30);
		once([]() { if ( Button* b = findDeep(MainMenu::main_menu_frame, "button") ) { b->activate(); } }); wait(30);
		once([]() { Frame* prompt = findDeepFrame(MainMenu::main_menu_frame, "binary_prompt"); if ( Button* no = prompt ? findDeep(prompt, "cancel") : nullptr ) { no->activate(); } });
		wait(20); click("Play Game"); wait(60);
		once([]() { if ( Button* b = findDeep(MainMenu::main_menu_frame, "new") ) { b->activate(); } }); wait(80);
		once([]() { for ( auto n : { "local", "singleplayer" } ) { if ( Button* b = findDeep(MainMenu::main_menu_frame, n) ) { b->activate(); break; } } });
		wait(120);
	}
	void scenarioSlimeMenu()
	{
		step([]() { return elapsed() > 100; });
		soloLobby(); login();
		pickSlime(3, true);
		shot("cheveux_menu_race");
		arrow("hair_uparrow"); once([]() { check(stats[0]->mod_hair == 2, "l'autre fleche revient", ModClasses::hairName(2)); });
		arrow("hair_downarrow"); for ( int i = 0; i < 5; ++i ) { arrow("hair_downarrow"); } once([]() { check(stats[0]->mod_hair == 0, "apres la derniere, la premiere"); });
		for ( int i = 0; i < 5; ++i ) { arrow("hair_downarrow"); }
		shot("cheveux_menu_race_rose");
		press("back_button");
		shot("cheveux_menu_fiche");
		once([]() { Entity* body = players[0]->entity; check(stats[0]->mod_hair == 5 && stats[0]->sex == FEMALE && ModClasses::isSlime(0) && body && body->sprite == headOf(stats[0]), "l'apercu porte la coiffure choisie", f("coiffure %d, tete %d", (int)stats[0]->mod_hair, body ? body->sprite : 0)); });
		// revenir au titre puis rouvrir le salon : le dernier personnage revient
		once([]() { MainMenu::beginFade(MainMenu::FadeDestination::RootMainMenu); }); wait(200);
		once([]() { stats[0]->mod_hair = 0; });
		soloLobby(); login(); wait(40);
		once([]() { check(client_classes[0] == CLASS_SLIME && stats[0]->mod_hair == 5 && stats[0]->sex == FEMALE && stats[0]->stat_appearance == 0, "le dernier personnage revient avec sa coiffure", f("classe %d, coiffure %d, apparence %d", client_classes[0], (int)stats[0]->mod_hair, (int)stats[0]->stat_appearance)); });
		shot("cheveux_menu_retour");
		click("race"); wait(20);
		shot("cheveux_menu_race_retour");
	}

	void scenarioSlimeTenue()
	{
		clearFloor();
		once([]() { corridor(6); keepAlive(); });
		wait(80);
		once([]() { st()->sex = FEMALE; st()->mod_hair = 3; }); wait(10); // une autre coiffure et l'autre manteau, tout du long
		once([]() {
			check(client_classes[0] == CLASS_SLIME && ModClasses::isSlime(0), "classe et race Slime", f("%d", client_classes[0]));
			check(me()->sprite == HAIR_MODEL + 2 && limb(me(), 1)->sprite == WOMAN_COAT, "une femme, troisieme coiffure", limbsSeen());
			check(dressed() && suitsOwned() == 3, "la tenue est la des le depart, une piece de chaque", f("%d", suitsOwned()));
			check(suitSeen(), "tete, manteau, manches et bottes sur le corps", limbsSeen());
			const std::string with = measures(), without = nakedMeasures();
			say("      avec : %s", with.c_str());
			check(with == without, "aucune mesure ne change avec la tenue", with == without ? "" : "sans : " + without);
			bool same = true; for ( int bless : { 5, -5 } ) { for ( int i = 0; i < 3; ++i ) { (*suitSlot(i))->beatitude = bless; } same = same && measures() == without; } for ( int i = 0; i < 3; ++i ) { (*suitSlot(i))->beatitude = 0; }
			check(same, "ni benie, ni maudite");
			std::string each; bool nothing = true; for ( int i = 0; i < 3; ++i ) { Item* p = *suitSlot(i); each += f("%s : CA %d, poids %d, valeur %d ; ", p->getName(), p->armorGetAC(st()), p->getWeight(), p->getGoldValue()); nothing = nothing && !p->armorGetAC(st()) && !p->getWeight() && !p->getGoldValue() && !p->canUnequip(st()) && p->status == EXCELLENT; }
			check(nothing, "zero partout, et inseparable", each);
		});
		// on ne peut ni la quitter, ni la jeter, ni mettre une armure a la place
		once([]() {
			for ( int i = 0; i < 3; ++i ) { useItem(*suitSlot(i), 0); }
			check(dressed(), "elle ne s'enleve pas");
			for ( int i = 0; i < 3; ++i ) { dropItem(*suitSlot(i), 0); }
			check(dressed() && suitsOwned() == 3, "elle ne se jette pas");
			Item* plate = newItem(LEATHER_BREASTPIECE, SERVICABLE, 0, 1, 0, true, nullptr); Item* mine = itemPickup(0, plate); free(plate); useItem(mine, 0);
			check(dressed(), "elle ne laisse pas la place a une armure"); if ( mine && mine->node ) { list_RemoveNode(mine->node); }
		});
		wait(10);
		once([]() { say("      messages : %s", messages(4).c_str()); });
		// une partie commencee avant elle la recoit
		once([]() { for ( int i = 0; i < 3; ++i ) { Item* p = *suitSlot(i); *suitSlot(i) = nullptr; if ( p ) { list_RemoveNode(p->node); } } check(suitsOwned() == 0, "(tenue retiree pour le test)"); });
		wait(60);
		once([]() { check(dressed() && suitsOwned() == 3, "une ancienne partie recoit la tenue", f("%d", suitsOwned())); });
		// dehors, de face, de profil, de dos ; puis en marche et sous une cape
		outside(true, 0.95);
		slimeView(0, "slime_tenue_face"); slimeView(0.6, "slime_tenue_trois_quarts"); slimeView(PI / 2, "slime_tenue_profil"); slimeView(PI, "slime_tenue_dos");
		once([]() { Item* made = newItem(CLOAK, SERVICABLE, 0, 1, 0, true, nullptr); Item* mine = itemPickup(0, made); free(made); useItem(mine, 0); });
		wait(30);
		once([]() {
			check(st()->cloak && suitSeen(2), "sous une cape, le manteau se rabat", limbsSeen());
			int drawn = 0, others = 0; for ( int i = 0; i < 400; ++i ) { Item* one = nullptr; st()->pickRandomEquippedItem(&one, false, false, false, false); drawn += one && ModClasses::isSuit(one); others += one == st()->cloak; } check(!drawn && others == 400 && dressed(), "jamais tiree au sort a la place du reste", f("%d, la cape %d sur 400", drawn, others));
		});
		slimeView(PI - 0.7, "slime_tenue_cape"); slimeView(PI / 2, "slime_tenue_cape_profil");
		once([]() { Item* gone = st()->cloak; st()->cloak = nullptr; if ( gone ) { list_RemoveNode(gone->node); } });
		outside(false);
		wait(20);
		shot("slime_tenue_yeux");
		once([]() { clicking = true; }); wait(7); shot("slime_tenue_poing_a"); wait(8); once([]() { clicking = false; }); wait(6); shot("slime_tenue_poing_b"); wait(50);
		once([]() { st()->MP = st()->MAXMP; castSpellInit(me()->getUID(), getSpellFromID(SPELL_FORCEBOLT), false, false); });
		wait(12); shot("slime_tenue_sort"); wait(50);
		once([]() { Item* made = newItem(IRON_SWORD, SERVICABLE, 0, 1, 0, true, nullptr); Item* mine = itemPickup(0, made); free(made); useItem(mine, 0); });
		wait(40); shot("slime_tenue_epee");
		once([]() { Item* gone = st()->weapon; st()->weapon = nullptr; if ( gone ) { list_RemoveNode(gone->node); } });
		once([]() { players[0]->openStatusScreen(GUI_MODE_INVENTORY, INVENTORY_MODE_ITEM); }); wait(40);
		hoverSlot(Player::PaperDoll_t::SLOT_BREASTPLATE, "slime_tenue_manteau"); hoverSlot(Player::PaperDoll_t::SLOT_GLOVES, "slime_tenue_manches"); hoverSlot(Player::PaperDoll_t::SLOT_BOOTS, "slime_tenue_bottes");
		for ( int i = 0; i < 3; ++i ) { dragPiece(i, false, i ? "" : "slime_tenue_tiree"); dragPiece(i, true, i ? "" : "slime_tenue_dehors"); }
		once([]() { players[0]->closeAllGUIs(CLOSEGUI_ENABLE_SHOOTMODE, CLOSEGUI_CLOSE_ALL); });
		// Metamorphosis : elle fond avec lui, puis revient
		givePrey({ { GOBLIN, 2 }, { TROLL, 1 } });
		metamorphose(); chooseBody(GOBLIN);
		once([]() { check(me()->effectPolymorph == GOBLIN && dressed() && limb(me(), 1)->sprite < SUIT_MODEL && limb(me(), 2)->sprite < SUIT_MODEL && limb(me(), 4)->sprite < SUIT_MODEL && me()->sprite < SUIT_MODEL, "forme de gobelin : la tenue ne se voit plus mais reste a lui", limbsSeen()); const std::string with = measures(), without = nakedMeasures(); check(with == without, "et ne change toujours rien", with == without ? "" : with + " / " + without); });
		shot("slime_tenue_gobelin_yeux");
		outside(true, 0.95); slimeView(0.5, "slime_tenue_gobelin"); outside(false);
		metamorphose();
		once([]() { check(me()->effectPolymorph == NOTHING && dressed() && suitsOwned() == 3 && suitSeen(), "de retour en slime, la tenue revient", limbsSeen()); });
		// l'etage suivant
		toFloor(3);
		wait(60);
		once([]() { check(currentlevel == 3 && dressed() && suitsOwned() == 3 && suitSeen(), "a l'etage suivant, toujours habille", limbsSeen()); });
		// sauver, quitter, reprendre depuis le menu
		static Uint32 seen;
		once([]() { const int res = saveGame(); say("      sauvegarde : %d, numero %d", res, savegameCurrentFileIndex); pauseGame(2, 0); });
		wait(30);
		once([]() { MainMenu::beginFade(MainMenu::FadeDestination::RootMainMenu); });
		step([]() { return (intro && MainMenu::main_menu_frame) || elapsed() > 900; });
		wait(120);
		once([]() { inputs.getVirtualMouse(0)->draw_cursor = false; seen = ticks; if ( !findDeep(MainMenu::main_menu_frame, "Play Game") ) { if ( Button* b = findDeep(MainMenu::main_menu_frame, "button") ) { b->activate(); } } });
		click("Play Game"); wait(40); click("continue"); wait(40);
		step([]() { static bool done; Button* b = findDeep(MainMenu::main_menu_frame, f("savegame%d", savegameCurrentFileIndex).c_str()); if ( elapsed() < 5 ) { done = false; } if ( b && !done && elapsed() > 25 ) { inputs.getVirtualMouse(0)->draw_cursor = false; b->activate(); done = true; } return done || elapsed() > 300; });
		wait(40);
		for ( const char* yes : { "yes", "okay", "confirm" } ) { once([=]() { if ( Button* b = findDeep(MainMenu::main_menu_frame, yes) ) { b->activate(); } }); }
		wait(90);
		once([]() { Input::keys[SDLK_SPACE] = true; }); wait(6); once([]() { Input::keys[SDLK_SPACE] = false; });
		wait(40);
		shot("slime_tenue_salon");
		once([]() { for ( const char* go : { "ready", "Ready", "start" } ) { if ( Button* one = findDeep(MainMenu::main_menu_frame, go) ) { one->activate(); break; } } seen = 0; });
		step([]() { return (!intro && me() && me()->ticks > 60) || ++seen > 3000; });
		once([]() { check(!intro && me() && st()->sex == FEMALE && st()->mod_hair == 3 && st()->stat_appearance == 0 && ModClasses::isSlime(0), "partie reprise : meme coiffure, memes pouvoirs", f("coiffure %d, apparence %d", (int)st()->mod_hair, (int)st()->stat_appearance)); check(!intro && me() && dressed() && suitsOwned() == 3 && suitSeen(), "partie reprise au menu : toujours habille", me() ? f("%s, %d pieces, ", limbsSeen().c_str(), suitsOwned()) + measures() : "pas de joueur"); });
		shot("slime_tenue_reprise");
	}

	// la fenetre de Metamorphosis : beaucoup de corps, le clavier, la souris, et une vue d'ecran partage
	std::string chosenCard() { Frame* list = gameUIFrame[0]->findFrame("mod prey list"); const Widget* one = list ? list->findSelectedWidget(0) : nullptr; return one ? one->getName() : ""; }
	std::string cardAt(int i) { static const int TYPES[] = { GOBLIN, TROLL, SPIDER, GHOUL, SKELETON, SCORPION, CREATURE_IMP, GNOME, DEMON, SUCCUBUS, MIMIC, LICH, MINOTAUR, DEVIL, SHOPKEEPER, KOBOLD, SCARAB, CRYSTALGOLEM, INCUBUS, VAMPIRE, SHADOW, COCKATRICE, INSECTOID, AUTOMATON }; return f("prey %d", TYPES[23 - i]); }
	std::string manyPrey(int bodies) { std::string all; for ( int i = bodies - 1; i >= 0; --i ) { all += cardAt(i).substr(5) + f(":%d:12,6,8,3,4,-2;", 1 + (bodies - 1 - i) * 5 % 23); } return all; }
	void fillPrey(int bodies) { once([=]() { st()->attributes["mod_prey"] = manyPrey(bodies); }); }
	void closeList() { once([]() { players[0]->closeAllGUIs(CLOSEGUI_ENABLE_SHOOTMODE, CLOSEGUI_CLOSE_ALL); }); wait(10); }
	void scenarioSlimeUI()
	{
		clearFloor();
		once([]() { corridor(6); keepAlive(); });
		wait(60);
		fillPrey(24); metamorphose();
		once([]() {
			Frame* list = gameUIFrame[0]->findFrame("mod prey list"); int cards = 0;
			for ( int i = 0; list && i < 24; ++i ) { Button* b = list->findButton(cardAt(i).c_str()); cards += b && b->getSize().x >= 0 && b->getSize().y >= 0 && b->getSize().x + b->getSize().w <= list->getSize().w && b->getSize().y + b->getSize().h <= list->getSize().h; }
			check(cards == 24, "vingt-quatre corps, tous dans la fenetre", f("%d, fenetre %d x %d", cards, list ? list->getSize().w : 0, list ? list->getSize().h : 0));
			inputs.getVirtualMouse(0)->draw_cursor = false;
			check(chosenCard() == cardAt(0), "le clavier part de la premiere carte", chosenCard());
		});
		shot("slime_liste_24");
		press(SDLK_RIGHT); once([]() { check(chosenCard() == cardAt(1), "fleche droite : la carte d'a cote", chosenCard()); });
		press(SDLK_DOWN); once([]() { const std::string now = chosenCard(); int at = -1; for ( int i = 0; i < 24; ++i ) { if ( cardAt(i) == now ) { at = i; } } check(at > 2, "fleche bas : la carte d'en dessous", f("%s, %d", now.c_str(), at)); });
		shot("slime_liste_clavier");
		press(SDLK_UP); press(SDLK_LEFT); once([]() { check(chosenCard() == cardAt(0), "haut puis gauche : retour au depart", chosenCard()); });
		for ( int i = 0; i < 12; ++i ) { press(SDLK_DOWN); }
		once([]() { check(chosenCard().find("-1") != std::string::npos || chosenCard() == f("prey %d", (int)NOTHING), "tout en bas : Cancel", chosenCard()); });
		press(SDLK_UP); once([]() { const std::string now = chosenCard(); check(now.size() > 5 && now != f("prey %d", (int)NOTHING), "et on remonte sur une carte", now); });
		closeList();
		// cinq corps a la souris
		fillPrey(5); metamorphose();
		once([]() { if ( Button* b = gameUIFrame[0]->findFrame("mod prey list") ? gameUIFrame[0]->findFrame("mod prey list")->findButton(cardAt(2).c_str()) : nullptr ) { const SDL_Rect at = b->getAbsoluteSize(); mousex = omousex = at.x + at.w / 2; mousey = omousey = at.y + at.h / 2; mousexrel = 1; inputs.getVirtualMouse(0)->draw_cursor = true; inputs.getVirtualMouse(0)->lastMovementFromController = false; } });
		wait(20); shot("slime_liste_souris");
		closeList();
		// un quart d'ecran, comme a quatre joueurs
		fillPrey(9);
		once([]() { auto& cam = players[0]->camera(); cam.winw = xres / 2; cam.winh = yres / 2; });
		once([]() { st()->MP = st()->MAXMP; castSpellInit(me()->getUID(), getSpellFromID(SPELL_METAMORPHOSE), false, false); });
		step([]() { auto& cam = players[0]->camera(); cam.winw = xres / 2; cam.winh = yres / 2; return elapsed() > 60; });
		once([]() { Frame* list = gameUIFrame[0]->findFrame("mod prey list"); check(list && list->getSize().w <= 640 && list->getSize().h <= 360, "en quart d'ecran, la fenetre tient", list ? f("%d x %d", list->getSize().w, list->getSize().h) : "absente"); });
		shot("slime_liste_quart");
		once([]() { auto& cam = players[0]->camera(); cam.winw = xres; cam.winh = yres; });
		closeList();
		// la barre de vie, juste au-dessus du seuil, puis dessous
		static Entity* prey;
		once([]() { prey = spawn(GOBLIN, me()->x + 20 * wayX, me()->y + 20 * wayY); me()->yaw = atan2(wayY, wayX); me()->pitch = 0; prey->setEffect(EFF_PARALYZED, true, 2000, false); Stat* g = prey->getStats(); g->MAXHP = 100; g->HP = 9; updateEnemyBar(me(), prey, "goblin", 9, 100, false, DMG_DEFAULT); });
		step([]() { me()->pitch = 0; return elapsed() > 30; }); shot("slime_barre_dessus");
		once([]() { check(!ModClasses::preyReady(0, 9, 100) && ModClasses::preyReady(0, 5, 100), "9 % : pas encore ; 5 % : mangeable"); prey->getStats()->HP = 5; updateEnemyBar(me(), prey, "goblin", 5, 100, false, DMG_DEFAULT); });
		step([]() { me()->pitch = 0; return elapsed() > 30; }); shot("slime_barre_dessous");
	}

	void scenarioSlimeLieu() // ou le filmer : une image par decor
	{
		clearFloor();
		for ( int level : { 2, 3, 7, 12, 13, 18, 22, 27, 32, 33 } )
		{
			stage(level, 5, 3);
			once([=]() { for ( node_t* n = map.entities->first; n; n = n->next ) { Entity* e = (Entity*)n->element; if ( e != me() && entityDist(e, me()) < 14 ) { say("      %d : modele %d a %.0f %.0f %.0f", level, e->sprite, e->x - me()->x, e->y - me()->y, e->z); } } });
			outside(true, 1.3);
			once([=]() { auto& cam = players[0]->camera(); const double a = me()->yaw + 0.4; cam.x = me()->x / 16 + 1.5 * cos(a); cam.y = me()->y / 16 + 1.5 * sin(a); cam.z = 0.4; cam.ang = a + PI; cam.vang = 0.0; });
			wait(6); shot(f("slime_lieu_%02d", level)); outside(false);
		}
	}

	// ----- hote11 : Barbare ; client11 : Humanoid Slime. La tenue, la barre, le repas et la forme de l'invite, vus des deux cotes
	const int GEL_MODEL = SUIT_MODEL + 11;	// trois cubes, puis trois images d'onde
	int gelSeen() { int n = 0; for ( node_t* k = map.entities->first; k; k = k->next ) { Entity* e = (Entity*)k->element; n += !e->flags[INVISIBLE] && ((e->sprite >= GEL_MODEL && e->sprite < GEL_MODEL + 6) || e->mistformGLRender > 6.9); } return n; }
	int gibsSeen() { int n = 0; for ( node_t* k = map.entities->first; k; k = k->next ) { n += ((Entity*)k->element)->behavior == &actGib; } return n; }
	std::string limbsOfGuest() { std::string all = f("tete %d", guest()->sprite); for ( int part = 1; part <= 5; ++part ) { all += f(" %d", limb(guest(), part) ? limb(guest(), part)->sprite : 0); } return all; }
	bool guestSuit() { return guest()->sprite == headOf(stats[1]) && limb(guest(), 1) && limb(guest(), 1)->sprite == coatOf(stats[1]) && limb(guest(), 2)->sprite == SUIT_MODEL + 9 && limb(guest(), 3)->sprite == SUIT_MODEL + 10 && limb(guest(), 4)->sprite >= SUIT_MODEL + 3 && limb(guest(), 4)->sprite <= SUIT_MODEL + 6; }
	static int gelMost = 0, gibMost = 0; static Uint32 gelSince = 0, mealUid = 0;
	void watchGel(const std::string& picture, Uint32 moment, Uint32 lasts) // attend la gelee, la compte, la photographie
	{
		once([]() { gelMost = gibMost = 0; gelSince = 0; });
		step([=]() {
			const int now = gelSeen(); gelMost = std::max(gelMost, now); gibMost = std::max(gibMost, gibsSeen());
			if ( now && !gelSince ) { gelSince = ticks; }
			if ( gelSince && ticks - gelSince == moment ) { pendingShot = "test_" + picture + ".png"; }
			return (gelSince && ticks - gelSince > lasts && pendingShot.empty()) || elapsed() > 1500;
		});
	}
	void lookAtGuest() { step([]() { me()->yaw = atan2(guest()->y - me()->y, guest()->x - me()->x); me()->pitch = 0; return elapsed() > 12; }); }
	void scenarioHost11()
	{
		openHost();
		chooseClass("barbarian");
		waitGame();
		placeGuest("place");
		once([]() {
			check(client_classes[1] == CLASS_SLIME && ModClasses::isSlime(1), "l'invite est un Humanoid Slime chez l'hote", f("classe %d, race %d", client_classes[1], (int)stats[1]->playerRace));
			check(ModClasses::isSuit(stats[1]->breastplate) && ModClasses::isSuit(stats[1]->gloves) && ModClasses::isSuit(stats[1]->shoes) && guestSuit(), "l'hote voit sa tenue", limbsOfGuest()); check(stats[1]->mod_hair == 5 && stats[1]->sex == FEMALE && guest()->sprite == HAIR_MODEL + 4, "l'hote voit sa coiffure et son manteau", f("coiffure %d, ", (int)stats[1]->mod_hair) + limbsOfGuest());
			stats[1]->MAXHP = stats[1]->HP = 200; stats[1]->MAXMP = stats[1]->MP = 100; serverUpdatePlayerStats();
		});
		lookAtGuest(); shot("duo_slime_hote_tenue");
		once([]() { mealUid = guestDummy(1.4, false, 100); Entity* e = uidToEntity(mealUid); if ( e ) { e->getStats()->HP = 40; } });
		wait(20);
		once([]() { if ( Entity* e = uidToEntity(mealUid) ) { updateEnemyBar(guest(), e, "goblin", 40, 100, false, DMG_DEFAULT); } });
		tell("haut", []() { return std::vector<int>{ (int)mealUid }; });
		await("haut_vu");
		once([]() { if ( Entity* e = uidToEntity(mealUid) ) { e->getStats()->HP = 4; updateEnemyBar(guest(), e, "goblin", 4, 100, false, DMG_DEFAULT); } });
		tell("bas");
		watchGel("duo_slime_hote_avale", 24, 90);
		once([]() { check(gelMost > 10, "l'hote voit la gelee", f("%d morceaux", gelMost)); check(!uidToEntity(mealUid) && atoi(stats[1]->attributes["mod_eaten"].c_str()) == 1, "la proie de l'invite est avalee", stats[1]->attributes["mod_prey"]); check(gibMost == 0, "sans sang ni morceaux chez l'hote", f("%d", gibMost)); });
		once([]() { stats[1]->attributes["mod_prey"] = manyPrey(24); }); // le plus long des envois
		tell("avale");
		lookAtGuest();
		watchGel("duo_slime_hote_forme", 8, 60);
		await("forme");
		once([]() { check(gelMost > 10, "l'hote voit le corps changer", f("%d morceaux", gelMost)); check(guest()->effectPolymorph == GOBLIN && guest()->sprite < SUIT_MODEL && limb(guest(), 1)->sprite < SUIT_MODEL, "l'invite est un gobelin, sans tenue visible", limbsOfGuest()); });
		lookAtGuest(); shot("duo_slime_hote_gobelin"); tell("forme_vue");
		await("retour");
		once([]() { check(guest()->effectPolymorph == NOTHING && guestSuit(), "de retour en slime, habille", limbsOfGuest()); });
		tell("etage");
		changeFloor(-1);
		once([]() { check(guest() && guestSuit() && ModClasses::isSuit(stats[1]->breastplate), "toujours habille a l'etage suivant", limbsOfGuest()); });
		await("fin", 3000);
		wait(60);
	}
	void scenarioClient11()
	{
		joinHost();
		login();
		step([]() { return findDeep(MainMenu::main_menu_frame, "class") || elapsed() > 300; });
		pickSlime(5, true); press("back_button"); // une femme aux cheveux roses, vue de l'hote
		step([]() { return findDeep(MainMenu::main_menu_frame, "ready") || elapsed() > 200; });
		click("ready");
		waitGame();
		takePlace("place");
		once([]() { check(st()->mod_hair == 5 && st()->stat_appearance == 0, "sa coiffure le suit en jeu", f("%d", (int)st()->mod_hair)); check(client_classes[clientnum] == CLASS_SLIME && dressed() && suitsOwned() == 3 && suitSeen(), "l'invite porte sa tenue", limbsSeen() + f(", %d pieces", suitsOwned())); });
		once([]() { const std::string with = measures(), without = nakedMeasures(); check(with == without, "elle ne change rien chez l'invite", with == without ? "" : with + " / " + without); });
		await("haut"); once([]() { mealUid = heard.empty() ? 0 : heard[0]; }); wait(15);
		const auto bar = []() { const auto& all = enemyHPDamageBarHandler[clientnum].HPBars; const auto one = all.find(mealUid); return one == all.end() ? std::make_pair(-1, -1) : std::make_pair((int)one->second.enemy_hp, (int)one->second.enemy_maxhp); };
		once([=]() { const auto b = bar(); check(b.first == 40 && !ModClasses::preyReady(clientnum, b.first, b.second), "l'invite voit la barre, au-dessus du seuil", f("%d/%d", b.first, b.second)); });
		shot("duo_slime_invite_barre_haut"); tell("haut_vu");
		await("bas"); wait(20);
		once([=]() { const auto b = bar(); check(ModClasses::preyReady(clientnum, b.first, b.second), "puis sous le seuil", f("%d/%d", b.first, b.second)); });
		shot("duo_slime_invite_barre_bas");
		wait(150); once([=]() { const auto b = bar(); check(ModClasses::preyReady(clientnum, b.first, b.second), "trois secondes plus tard, la barre est toujours la", f("%d/%d", b.first, b.second)); }); // l'hote la rappelle
		once([]() { castSpellInit(me()->getUID(), getSpellFromID(SPELL_PREDATION), false, false); });
		watchGel("duo_slime_invite_avale", 24, 90);
		once([]() { check(gelMost > 10, "l'invite voit la gelee", f("%d morceaux", gelMost)); check(!uidToEntity(mealUid), "sa proie a disparu"); check(gibMost == 0, "sans sang ni morceaux chez l'invite", f("%d", gibMost)); });
		await("avale");
		once([]() { st()->MP = st()->MAXMP; castSpellInit(me()->getUID(), getSpellFromID(SPELL_METAMORPHOSE), false, false); });
		step([]() { return (gameUIFrame[clientnum]->findFrame("mod prey list") && elapsed() > 60) || elapsed() > 300; });
		shot("duo_slime_invite_liste");
		once([]() { Frame* list = gameUIFrame[clientnum]->findFrame("mod prey list"); Button* b = list ? list->findButton(f("prey %d", (int)GOBLIN).c_str()) : nullptr; check(b != nullptr, "la liste s'ouvre chez l'invite"); check(st()->attributes["mod_prey"] == manyPrey(24), "avec ses vingt-quatre corps", st()->attributes["mod_prey"]); if ( b ) { b->activate(); } });
		watchGel("duo_slime_invite_forme", 10, 60);
		once([]() { check(me()->effectPolymorph == GOBLIN && dressed() && me()->sprite < SUIT_MODEL, "l'invite est un gobelin", limbsSeen()); check(st()->attributes["mod_form"] == f("%d", (int)GOBLIN), "et sa feuille de personnage le sait", st()->attributes["mod_form"] + " ; " + measures()); });
		tell("forme"); await("forme_vue");
		once([]() { st()->MP = st()->MAXMP; castSpellInit(me()->getUID(), getSpellFromID(SPELL_METAMORPHOSE), false, false); });
		wait(90);
		once([]() { check(me()->effectPolymorph == NOTHING && dressed() && suitsOwned() == 3 && suitSeen(), "puis redevient lui-meme, habille", limbsSeen()); });
		tell("retour");
		followFloor();
		wait(60);
		once([]() { check(dressed() && suitsOwned() == 3 && suitSeen(), "toujours habille a l'etage suivant", limbsSeen() + f(", %d pieces", suitsOwned())); });
		tell("fin");
	}
