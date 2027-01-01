	// Scenarios du Cardsharp. Inclus par mod_tests.cpp, dans son espace de noms anonyme.
	const int CARD_MODEL = 2600, CARD_MARK_MODEL = CARD_MODEL + 57, CS_HAT = CARD_MODEL + 60, CS_VEST = CARD_MODEL + 61, CS_CLOAK = CARD_MODEL + 69;
	enum { S_ = 0, H_ = 13, C_ = 26, D_ = 39 }; // pique, coeur, trefle, carreau : S_ + 1 est l'as de pique
	typedef std::map<int, std::vector<int>> Hands;
	std::string deckAs(const std::vector<int>& owned, const Hands& hands = {}, const std::vector<int>& lasting = {}, Uint64 seen = ~0ull) // le texte range avec le personnage, tel que le mod l'ecrit
	{
		Uint64 all = 0; for ( int card : lasting ) { all |= 1ull << (card - 1); } for ( int card : owned ) { all |= 1ull << (card - 1); } for ( const auto& h : hands ) { for ( int card : h.second ) { all |= 1ull << (card - 1); } }
		std::string text = f("%013llx00%016llx%016llxd", (unsigned long long)all, (unsigned long long)seen, (unsigned long long)seen);
		if ( !lasting.empty() ) { text += ";fff"; for ( int card : std::set<int>(lasting.begin(), lasting.end()) ) { text += (char)(card <= 26 ? 'A' + card - 1 : 'a' + card - 27); } }
		for ( const auto& h : hands ) { text += f(";%03x", h.first); for ( int card : h.second ) { text += (char)(card <= 26 ? 'A' + card - 1 : 'a' + card - 27); } }
		return text;
	}
	void setDeck(const std::vector<int>& owned, const Hands& hands = {}, const std::vector<int>& lasting = {}) { st()->attributes["mod_cards"] = deckAs(owned, hands, lasting); }
	int lastingCount(const std::string& text) { const size_t at = text.find(";fff"); return at == std::string::npos ? 0 : (int)(std::min(text.find(';', at + 1), text.size()) - at - 4); }
	std::string deckNow() { return st()->attributes["mod_cards"]; }
	int deckCount() { const Uint64 all = strtoull(deckNow().substr(0, 13).c_str(), nullptr, 16); int n = 0; for ( int i = 0; i < 52; ++i ) { n += all >> i & 1; } return n; }
	std::vector<int> handOn(int spell) // les cartes posees sur ce sort
	{
		std::vector<int> cards; const std::string text = deckNow(), key = f(";%03x", spell); const size_t at = text.find(key);
		if ( at != std::string::npos ) { for ( size_t i = at + 4; i < text.size() && text[i] != ';'; ++i ) { cards.push_back(text[i] <= 'Z' ? text[i] - 'A' + 1 : text[i] - 'a' + 27); } }
		return cards;
	}
	void setDrawOf(int player, const std::vector<int>& cards, int seconds = 20) // sa pioche, par le message que le serveur envoie
	{
		UDPpacket* const kept = net_packet; net_packet = SDLNet_AllocPacket(512);
		int sum = 0; bool ace = false; for ( int card : cards ) { const int rank = (card - 1) % 13 + 1; sum += std::min(10, rank); ace = ace || rank == 1; } if ( ace && sum + 10 <= 21 ) { sum += 10; }
		const int left = seconds * TICKS_PER_SECOND; Uint8* d = net_packet->data;
		memcpy(d, "MODK", 4); d[4] = (Uint8)player; d[5] = 1; d[6] = sum == 21 ? 1 : 0; d[7] = left >> 8; d[8] = left & 255; d[9] = d[10] = 0; d[11] = (Uint8)cards.size();
		for ( size_t i = 0; i < cards.size(); ++i ) { d[12 + i] = (Uint8)cards[i]; }
		net_packet->len = 12 + (int)cards.size();
		ModClasses::clientReceiveCards();
		SDLNet_FreePacket(net_packet); net_packet = kept;
	}
	void setDraw(const std::vector<int>& cards, int seconds = 20) { setDrawOf(0, cards, seconds); }
	std::string gauge() { return wordOf("mod card gauge", "name") + " | " + wordOf("mod card gauge", "side"); }
	std::vector<Entity*> flying(bool spells = false) // cartes en vol, ou projectiles de sort
	{
		std::vector<Entity*> v;
		for ( node_t* n = map.entities->first; n; n = n->next ) { Entity* e = (Entity*)n->element; if ( spells ? e->behavior == &actMagicMissile : e->behavior == &actArrow && ((e->sprite >= CARD_MODEL && e->sprite < CARD_MODEL + 52) || e->sprite == CARD_MARK_MODEL) ) { v.push_back(e); } }
		return v;
	}
	void aim() { me()->yaw = atan2(wayY, wayX); me()->pitch = 0; }
	void castNowOf(int spell, real_t away = 48.0) { ModClasses::testPioche(0); aim(); if ( spell == SPELL_SHOWDOWN || spell == SPELL_METEOR_CARD ) { throwAt = away; throwing = 0; } castSpellInit(me()->getUID(), getSpellFromID(spell), false, false); }
	Uint32 preys[4]; int hp0s[4];
	bool burning(int i) { Entity* e = uidToEntity(preys[i]); return e && e->flags[BURNING]; }
	struct Cast { int mana, first, missiles, cards; bool fire[3]; std::set<Uint32> seenSpells, seenCards; Uint32 at, life; } shotOf; // ce qu'un lancer a fait : PM payes, ticks avant le premier projectile, projectiles vus
	void castAndWatch(int spell, int limit = 220) // un lancer normal, suivi jusqu'a la fin des projectiles
	{
		once([=]() { shotOf = Cast(); keepAlive(); shotOf.at = ticks; shotOf.first = -1; ModClasses::testPioche(0); castNowOf(spell); });
		if ( spell == SPELL_SHOWDOWN ) // sa main vole en images : on compte ce qui est parti
		{
			step([]() { shotOf.mana = std::max(shotOf.mana, st()->MAXMP - st()->MP); return elapsed() > 150; });
			once([]() { shotOf.cards = ModClasses::testDropped(); });
			return;
		}
		step([=]() {
			shotOf.mana = std::max(shotOf.mana, st()->MAXMP - st()->MP);
			for ( int i = 0; i < 3; ++i ) { shotOf.fire[i] = shotOf.fire[i] || burning(i); }
			const auto a = flying(true), b = flying(false);
			{ // la trace d'un sort qui rebondit
				static std::map<Uint32, std::string> path; if ( elapsed() < 2 ) { path.clear(); }
				std::set<Uint32> live;
				for ( Entity* e : a ) { live.insert(e->getUID()); if ( shotOf.seenSpells.size() && *shotOf.seenSpells.begin() != e->getUID() ) { path[e->getUID()] += f(" %.0f,%.0f,%.1f", e->x, e->y, e->z); } }
				for ( auto it = path.begin(); it != path.end(); ) { if ( live.count(it->first) ) { ++it; continue; } std::string who; for ( int i = 0; i < 3; ++i ) { if ( Entity* p = uidToEntity(preys[i]) ) { who += f(" [%.0f %.0f]", p->x, p->y); } } say("      rebond :%s ; cibles%s ; moi %.0f %.0f", it->second.c_str(), who.c_str(), me()->x, me()->y); it = path.erase(it); }
			}
			for ( Entity* e : a ) { shotOf.seenSpells.insert(e->getUID()); } for ( Entity* e : b ) { shotOf.seenCards.insert(e->getUID()); }
			if ( shotOf.first < 0 && (a.size() || b.size()) ) { shotOf.first = ticks - shotOf.at; }
			if ( a.size() || b.size() ) { shotOf.life = ticks; }
			return (shotOf.first >= 0 && ticks - shotOf.life > 30) || elapsed() > (Uint32)limit;
		});
		once([]() { shotOf.missiles = (int)shotOf.seenSpells.size(); shotOf.cards = (int)shotOf.seenCards.size(); });
	}
	void setPreys() // une devant, deux a cote, une loin derriere : 9000 PV, immobiles
	{
		once([]() { preys[0] = dummy(3.0, false, 9000); preys[1] = dummy(3.0, false, 9000, GOBLIN, true, 1.1); preys[2] = dummy(4.6, false, 9000, GOBLIN, true, -1.0); });
		wait(3);
		once([]() { for ( int i = 0; i < 3; ++i ) { hp0s[i] = hpOf(preys[i]); if ( Entity* e = uidToEntity(preys[i]) ) { e->flags[BURNING] = false;
			Stat* worn = e->getStats(); // regle du jeu : un gobelin sur dix porte la cape qui renvoie tout sort ; ici elle fausserait la mesure
			if ( worn->cloak && worn->cloak->type == CLOAK_MAGICREFLECTION ) { say("      cible %d : cape de renvoi, retiree", i); worn->cloak = nullptr; } } } });
	}
	int lost(int i) { return hp0s[i] - hpOf(preys[i]); }

	// --- la table : souris simulee, aux coordonnees de la fenetre
	Frame* cardTable() { Frame* fr = gameUIFrame[clientnum] ? gameUIFrame[clientnum]->findFrame(f("mod card table %d", clientnum).c_str()) : nullptr; return fr && !fr->isDisabled() ? fr->findFrame("window") : nullptr; }
	std::string tableWord(const char* field) { Frame* fr = cardTable(); Field* t = fr ? fr->findField(field) : nullptr; return t && !t->isDisabled() && t->getText() ? t->getText() : ""; }
	void pointTable(int x, int y)
	{
		Frame* fr = cardTable(); if ( !fr ) { return; }
		const SDL_Rect at = fr->getSize();
		mousex = omousex = (at.x + x) * xres / Frame::virtualScreenX; mousey = omousey = (at.y + y) * yres / Frame::virtualScreenY; mousexrel = 1;
		inputs.getVirtualMouse(clientnum)->draw_cursor = true; inputs.getVirtualMouse(clientnum)->lastMovementFromController = false;
	}
	void overTable(int x, int y, const std::string& picture = "")
	{
		step([=]() { pointTable(x, y); return elapsed() > 6; });
		if ( !picture.empty() ) { once([=]() { pendingShot = "test_" + picture + ".png"; }); step([=]() { pointTable(x, y); return pendingShot.empty() || elapsed() > 100; }); }
	}
	void clickTable(int x, int y, bool right = false)
	{
		overTable(x, y);
		once([=]() { if ( right ) { Input::mouseButtons[SDL_BUTTON_RIGHT] = true; } else { clicking = true; } });
		wait(3);
		once([=]() { if ( right ) { Input::mouseButtons[SDL_BUTTON_RIGHT] = false; } else { clicking = false; } });
		wait(4);
	}
	void clickCard(int card) { clickTable(24 + 32 * ((card - 1) % 13) + 15, 292 + 42 * ((card - 1) / 13) + 20); }
	void openTheTable() { once([]() { ModClasses::runBagAction(clientnum, "mod_cards"); }); wait(20); }

	void scenarioCartes2();
	const Hands& allHands();
	void scenarioCartes() // cartes1 : la classe, sa donne, sa pioche, sa table ; cartes2 : ses infobulles, sa sauvegarde, les etages
	{
		static int before, most; static std::string kept;
		if ( duoNumber() == 2 ) { scenarioCartes2(); return; }
		once([]() {
			check(client_classes[0] == CLASS_CARDSHARP, "classe choisie", playerClassLangEntry(client_classes[0], 0));
			check(st()->MAXHP == 25 && st()->MAXMP == 40, "25 PV, 40 PM", f("FOR %d DEX %d CON %d INT %d PER %d CHR %d, PV %d PM %d", st()->STR, st()->DEX, st()->CON, st()->INT, st()->PER, st()->CHR, st()->MAXHP, st()->MAXMP));
			{ const Item* own[3] = { st()->breastplate, st()->gloves, st()->shoes }; int ac[3]; for ( int i = 0; i < 3; ++i ) { ac[i] = own[i] ? own[i]->armorGetAC(st()) : -1; } check(ac[0] == 1 && ac[1] == 1 && ac[2] == 1 && st()->shoes->armorGetAC(nullptr) == 0, "1 d'armure sur le gilet, les gants et les chaussures", f("%d %d %d, %d en tout", ac[0], ac[1], ac[2], AC(st()))); }
			std::string worn; int relics = 0; for ( Item* i : { st()->weapon, st()->helmet, st()->breastplate, st()->gloves, st()->cloak, st()->shoes } ) { worn += f("%s, ", i ? i->getName() : "-"); relics += i && ModClasses::relicName(i); }
			check(relics == 5, "arc, chapeau, gilet, gants et cape a lui", worn);
			check(!find(TOOL_MIRROR), "plus de paquet de cartes dans le sac");
			const int own[4] = { SPELL_CARD_THROW, SPELL_CARD_FAN, SPELL_CARD_FAN, SPELL_SHOWDOWN }, cost[4] = { 5, 16, 16, 18 }; { bool old = false; for ( node_t* n = players[0]->magic.spellList.first; n; n = n->next ) { old = old || ((spell_t*)n->element)->ID == SPELL_MARKED_CARD; } check(!old, "Marked Card a disparu"); }
			for ( int i = 0; i < 4; ++i ) { check(knows(own[i]) && getCostOfSpell(getSpellFromID(own[i]), me()) == cost[i], f("sort %s", getSpellFromID(own[i])->getSpellName()).c_str(), f("%d PM", getCostOfSpell(getSpellFromID(own[i]), me()))); }
			std::string bar; for ( int i = 0; i < NUM_HOTBAR_SLOTS; ++i ) { Item* it = uidToItem(players[0]->hotbar.slots()[i].item); bar += f("[%s] ", it ? it->getName() : "-"); }
			say("      barre : %s", bar.c_str());
			std::string limbs; for ( int i = 1; i <= 10; ++i ) { limbs += f("%d ", limb(me(), i) ? limb(me(), i)->sprite : 0); }
			check(limb(me(), 9) && limb(me(), 9)->sprite == CS_HAT && limb(me(), 1) && (limb(me(), 1)->sprite == CS_VEST || limb(me(), 1)->sprite == CS_VEST + 1) && limb(me(), 8) && limb(me(), 8)->sprite == CS_CLOAK, "chapeau, gilet et cape portes", limbs);
			std::map<int, int> ranks; const Uint64 all = strtoull(deckNow().substr(0, 13).c_str(), nullptr, 16); for ( int i = 0; i < 52; ++i ) { if ( all >> i & 1 ) { ++ranks[i % 13]; } }
			int pairs = 0; for ( auto& r : ranks ) { pairs += r.second == 2; }
			check(deckCount() == 4 && pairs == 1 && ranks.size() == 3, "quatre cartes au depart, dont une paire", deckNow());
		});
		clearFloor();
		step([]() { return deckNow().size() > 47 && deckNow()[47] == 'd' || elapsed() > 200; });
		wait(9); shot("cartes_donne_1"); wait(10); shot("cartes_donne_2"); wait(8); shot("cartes_donne_3");
		once([]() { corridor(6); keepAlive(); });
		wait(230);
		once([]() { check(gauge() == "Deck | 4/52" && !(shown("mod card gain")), "jauge au repos", gauge()); });
		shot("cartes_yeux");
		// la pioche, a la touche Reload
		press(SDLK_r);
		wait(6);
		once([]() { check(gauge().find("Drawn ") == 0 && gauge().find("| 20 s") != std::string::npos, "Reload : une carte piochee", gauge()); });
		press(SDLK_r);
		wait(12);
		shot("cartes_pioche");
		once([]() { before = 0; most = 0; });
		step([]() { // il pioche jusqu'a sauter ou faire 21
			if ( gauge().find("Bust") == 0 || gauge().find("Blackjack") == 0 ) { return true; }
			Input::keys[SDLK_r] = (elapsed() / 5) % 2 == 0;
			return elapsed() > 200;
		});
		once([]() { Input::keys[SDLK_r] = false; check(gauge().find("Bust") == 0 || gauge().find("Blackjack") == 0, "au-dela : Bust ou Blackjack", gauge()); });
		wait(3); shot("cartes_fin_pioche");
		// un « Bust » certain : trois buches, puis le verrou
		once([]() { setDraw({ S_ + 13, H_ + 12, C_ + 2 }); });
		wait(4);
		once([]() { check(gauge() == "Drawn 22 | 20 s", "le chapeau tolere 22", gauge()); });
		step([]() { if ( gauge().find("Bust") == 0 ) { return true; } Input::keys[SDLK_r] = (elapsed() / 5) % 2 == 0; return elapsed() > 60; });
		once([]() { Input::keys[SDLK_r] = false; check(gauge() == "Bust | 10 s" || gauge() == "Bust | 9 s", "Bust : 10 secondes avec la cape", gauge()); check(popup("Bust").size() > 5, "annonce du Bust", popup("Bust")); });
		wait(5); shot("cartes_bust");
		wait(50);
		press(SDLK_r); wait(4);
		once([]() { check(gauge().find("Bust | ") == 0, "pas de pioche pendant le Bust", gauge()); });
		// un Blackjack, et son effet actif
		once([]() { setDraw({ S_ + 1, H_ + 13 }); });
		wait(14);
		once([]() { check(gauge() == "Blackjack | 20 s", "Blackjack", gauge()); say("      %s", statusDesc("Blackjack").c_str()); check(statusDesc("Blackjack").find("+11% Attack Damage") != std::string::npos && statusDesc("Blackjack").find("+10% Spell Lifesteal") != std::string::npos, "as et figures servent aux deux, sans etre doubles", statusDesc("Blackjack")); });
		shot("cartes_blackjack");
		once([]() { players[0]->openStatusScreen(GUI_MODE_INVENTORY, INVENTORY_MODE_ITEM); });
		wait(40);
		shot("cartes_sac");
		hoverStatus("Blackjack", "cartes_effet_actif");
		// le bouton du portrait ouvre la table
		once([]() {
			auto& menu = players[0]->GUI.dropdownMenu; menu.open("paper_doll"); auto& options = menu.allDropDowns["paper_doll"].options;
			check(!options.empty() && options.front().text == "Open the Card Table", "menu Options a la manette", options.empty() ? "vide" : options.front().text); menu.close();
			Frame* bag = players[0]->inventoryUI.frame ? players[0]->inventoryUI.frame->findFrame("mod card table button") : nullptr; Button* button = bag ? bag->findButton("table button") : nullptr;
			check(button && !bag->isDisabled() && !button->isDisabled(), "bouton de la table allume");
			if ( button ) { button->activate(); }
		});
		wait(20);
		once([]() { check(cardTable() != nullptr, "il ouvre la table"); });
		shot("cartes_table_debut");
		once([]() { // un paquet de milieu de partie, et des sorts appris
			for ( int s : { SPELL_FORCEBOLT, SPELL_FIREBALL, SPELL_LIGHT, SPELL_HEALING, SPELL_LIGHTNING } ) { addSpell(s, 0, true); }
			setDeck({ S_ + 1, S_ + 5, S_ + 7, S_ + 11, H_ + 2, H_ + 7, H_ + 11, H_ + 12, H_ + 13, H_ + 1, C_ + 3, C_ + 7, C_ + 9, D_ + 4, D_ + 5, D_ + 6, D_ + 10, D_ + 12 }, { { SPELL_CARD_FAN, { C_ + 10, D_ + 11, S_ + 12, C_ + 13 } }, { SPELL_FORCEBOLT, { S_ + 3, D_ + 3 } } }, { H_ + 5, C_ + 11, D_ + 1 });
		});
		wait(5);
		clickCard(H_ + 7);
		once([]() { check(handOn(SPELL_CARD_THROW) == std::vector<int>({ H_ + 7 }) && tableWord("hand name") == "High Card", "une carte posee : High Card", tableWord("hand name") + " / " + tableWord("hand how") + " / " + tableWord("hand damage")); });
		clickCard(S_ + 7);
		once([]() { check(tableWord("hand name") == "Pair" && tableWord("hand how") == "The spell sets foes on fire", "deux 7 : Pair, le feu", tableWord("hand name") + " / " + tableWord("hand how") + " / " + tableWord("hand damage")); });
		overTable(151, 312, "cartes_table_paire");
		clickCard(C_ + 7);
		once([]() { check(tableWord("hand name") == "Three of a Kind", "trois 7 : Three of a Kind", tableWord("hand how")); });
		clickCard(D_ + 5); clickCard(D_ + 6);
		once([]() { check(handOn(SPELL_CARD_THROW).size() == 4 && tableWord("hint") == "A hand holds 4 cards", "pas de cinquieme carte", tableWord("hint")); });
		clickTable(136 + 62 * 3 + 20, 110); // la quatrieme se reprend
		once([]() { check(handOn(SPELL_CARD_THROW).size() == 3, "une carte posee se reprend"); });
		clickTable(305, 240); // Clear
		once([]() { check(handOn(SPELL_CARD_THROW).empty(), "Clear vide le sort"); });
		clickTable(207, 240); // Best Hand
		once([]() { const auto h = handOn(SPELL_CARD_THROW); std::set<int> s(h.begin(), h.end()); check(s == std::set<int>({ H_ + 1, H_ + 11, H_ + 12, H_ + 13 }) && tableWord("hand name") == "Royal Flush", "Best Hand trouve la Quinte royale", tableWord("hand name") + " / " + tableWord("hand damage")); });
		overTable(540, 60, "cartes_table_royale");
		// un clic sur un sort ouvre tous ses sorts ; on y choisit celui qui prend la place
		clickTable(24 + 20, 48 + 20);
		once([]() { check(tableWord("hint").size() > 0 && cardTable()->findImage("choice 0") && !cardTable()->findImage("choice 0")->path.empty() && tableWord("rank name 0").empty(), "un clic sur un sort ouvre la barre des sorts"); });
		overTable(300, 268, "cartes_table_choix");
		clickTable(428 + 44 * 4 + 20, 48 + 20); // le cinquieme sort
		once([]() { const std::string deck = deckNow(); check(deck.find(";ffe") != std::string::npos && tableWord("spell name") != "Card Throw" && !tableWord("rank name 0").empty(), "le sort choisi prend la place, la barre se referme", tableWord("spell name") + " " + deck.substr(48)); });
		clickTable(24 + 20, 48 + 20); clickTable(428 + 20, 48 + 20); // et Card Throw y revient : les deux s'echangent
		once([]() { check(tableWord("spell name") == "Card Throw", "Card Throw reprend sa place", tableWord("spell name")); });
		clickTable(24 + 20, 48 + 20); clickTable(24 + 20, 48 + 20);
		once([]() { check(!tableWord("rank name 0").empty(), "un second clic referme la barre"); });
		once([]() { // vingt-deux sorts : les derniers appris se choisissent aussi
			for ( int s = 1; s < 60; ++s ) { spell_t* one = getSpellFromID(s); if ( one ) { addSpell(s, 0, true); } } });
		wait(5);
		clickTable(24 + 20, 48 + 20);
		overTable(300, 268, "cartes_table_choix_plein");
		clickTable(536, 236);
		overTable(428 + 20, 68, "cartes_table_choix_page2");
		once([]() { say("      deuxieme page : %s, %s", tableWord("sheet").c_str(), tableWord("hint").c_str()); });
		clickTable(24 + 20, 48 + 20);
		// un sort qui ne vise personne ; une carte prise a un autre sort
		once([]() { for ( int i = 0; i < 10; ++i ) { Frame::image_t* one = cardTable() ? cardTable()->findImage(f("spell %d", i).c_str()) : nullptr; say("      sort %d : %s", i, one ? one->path.c_str() : "-"); } });
		clickTable(24 + 20, 48 + 44 * 3 + 20); // septieme sort : soin
		once([]() { say("      sort choisi : %s", tableWord("spell name").c_str()); });
		clickCard(S_ + 3);
		once([]() { check(handOn(SPELL_FORCEBOLT) == std::vector<int>({ D_ + 3 }) && tableWord("hint").find("Taken from ") == 0, "une carte d'un autre sort change de sort", tableWord("hint") + " ; " + tableWord("hand how")); });
		overTable(90, 190, "cartes_table_soin");
		clickTable(24 + 20, 48 + 20, true); // clic droit : le premier sort rend ses cartes
		once([]() { check(handOn(SPELL_CARD_THROW).empty(), "clic droit : le sort rend ses cartes"); });
		once([]() { // une carte permanente va sur tous les sorts a la fois, une carte d'etage sur un seul
			setDeck({ C_ + 4, D_ + 9 }, { { SPELL_CARD_THROW, { H_ + 5, S_ + 5 } } }, { H_ + 5, C_ + 11, S_ + 1 }); });
		wait(4);
		clickTable(24 + 44 + 20, 48 + 20); // deuxieme sort
		clickTable(528 + 20, 330); // la deuxieme carte permanente : le 5 de coeur
		clickTable(594 + 20, 330); // la troisieme : le valet de trefle
		clickCard(S_ + 5); // la carte d'etage, prise au premier sort
		once([]() { const auto first = handOn(SPELL_CARD_THROW), second = handOn(SPELL_CARD_FAN); check(first == std::vector<int>({ H_ + 5 }) && second == std::vector<int>({ H_ + 5, C_ + 11, S_ + 5 }), "la permanente sert deux sorts, la carte d'etage change de sort", f("%d et %d cartes, %s", (int)first.size(), (int)second.size(), tableWord("hint").c_str())); });
		clickTable(24 + 20, 48 + 20); clickTable(207, 240); // premier sort, Best Hand : les permanentes restent libres
		once([]() { const auto h = handOn(SPELL_CARD_THROW); check(std::find(h.begin(), h.end(), S_ + 5) == h.end() && !h.empty() && handOn(SPELL_CARD_FAN).size() == 3, "Best Hand prend les permanentes sans les retirer ailleurs", tableWord("hand name")); });
		overTable(528 + 20, 330, "cartes_table_atouts");
		once([]() { check(tableWord("hint") == "5 of Hearts: heals you. Permanent: goes on every spell", "l'aide le dit", tableWord("hint")); });
		clickTable(24 + 20, 48 + 20, true); clickTable(24 + 44 + 20, 48 + 20, true);
		once([]() { check(deckNow().find(";fffAR") != std::string::npos && handOn(SPELL_CARD_THROW).empty() && handOn(SPELL_CARD_FAN).empty(), "rendre les mains ne defausse pas les permanentes", deckNow().substr(48)); });
		once([]() { // la Quinte royale : ses cartes d'etage partent, ses permanentes restent
			setDeck({}, { { SPELL_CARD_THROW, { H_ + 1, H_ + 13, H_ + 12, H_ + 11 } }, { SPELL_FORCEBOLT, { H_ + 1 } } }, { H_ + 1, H_ + 12 }); });
		wait(4);
		clickTable(24 + 20, 48 + 20);
		once([]() { check(tableWord("hand damage").find("then 2 new cards") != std::string::npos, "la table annonce deux nouvelles cartes", tableWord("hand damage")); ModClasses::playHand(me(), getSpellFromID(SPELL_CARD_THROW)); });
		wait(4);
		once([]() { const auto h = handOn(SPELL_CARD_THROW); const std::set<int> s(h.begin(), h.end()); check(h.size() == 4 && s.count(H_ + 1) && s.count(H_ + 12) && !s.count(H_ + 13) && !s.count(H_ + 11) && handOn(SPELL_FORCEBOLT) == std::vector<int>({ H_ + 1 }), "jouee, les deux permanentes sont restees", deckNow().substr(48)); });
		once([]() { std::vector<int> many; for ( int i = 0; i < 9; ++i ) { many.push_back(1 + (i * 17) % 52); } setDeck({ S_ + 9 }, { { SPELL_CARD_THROW, { 1, 18 } } }, many); }); // au-dela de six, elles se chevauchent
		overTable(480, 420, "cartes_table_neuf");
		once([]() { std::string old = deckAs({ S_ + 9 }); old.replace(13, 2, "11"); st()->attributes["mod_cards"] = old; }); // une partie commencee avec les atouts
		wait(4);
		clickTable(207, 240);
		once([]() { check(deckNow().find(";fffAZ") != std::string::npos, "les atouts d'avant deviennent un as et un roi", deckNow().substr(48)); });
		for ( int page = 1; page <= 2; ++page ) { once([]() { setDeck({ S_ + 9 }, { { SPELL_CARD_THROW, { S_ + 1, C_ + 1, S_ + 8, C_ + 8 } } }); }); overTable(500, 60, f("cartes_table_mains_%d", page)); clickTable(536, 236); }
		once([]() { setDeck({ S_ + 9 }, { { SPELL_CARD_THROW, { H_ + 2, D_ + 5, H_ + 9, D_ + 12 } } }); });
		overTable(560, 150, "cartes_table_rouge");
		once([]() { Input::keys[SDLK_ESCAPE] = true; });
		wait(4);
		once([]() { Input::keys[SDLK_ESCAPE] = false; });
		wait(6);
		once([]() { check(!cardTable() && players[0]->shootmode, "Echap ferme la table"); });
		// le paquet, par le sac et par la barre de raccourcis
		openTheTable();
		overTable(631, 23, "cartes_table_info");
		once([]() { Frame* w = cardTable(); Frame* s = w ? w->findFrame("suits") : nullptr; const auto word = [&](const char* n) { Field* one = s ? s->findField(n) : nullptr; return std::string(one ? one->getText() : "-"); };
			check(s && !s->isDisabled() && word("suit gift 0") == "+10% card speed" && word("suit gift 1") == "10% of Damage as Healing", "le bouton i montre les couleurs", word("suit gift 0") + " / " + word("suit gift 1") + " / " + word("suit gift 2") + " / " + word("suit gift 3")); });
		once([]() { check(cardTable() != nullptr, "la table s'ouvre sans paquet"); });
		clickTable(662, 22); // la croix
		once([]() { check(!cardTable(), "la croix la ferme"); });
	}
	void scenarioCartes2()
	{
		static int before; static std::string kept;
		clearFloor();
		once([]() { for ( int s : { SPELL_FORCEBOLT, SPELL_FIREBALL } ) { addSpell(s, 0, true); } keepAlive(); });
		wait(150);
		// infobulles
		once([]() { setDeck({ S_ + 9, H_ + 10 }, { { SPELL_CARD_THROW, { S_ + 7, H_ + 7 } }, { SPELL_FIREBALL, { D_ + 2, D_ + 6, D_ + 9, D_ + 12 } } }); players[0]->openStatusScreen(GUI_MODE_INVENTORY, INVENTORY_MODE_ITEM); });
		wait(40);
		hoverSlot(Player::PaperDoll_t::SLOT_WEAPON, "cartes_infobulle_arc");
		hoverSlot(Player::PaperDoll_t::SLOT_HELM, "cartes_infobulle_chapeau");
		hoverSlot(Player::PaperDoll_t::SLOT_BREASTPLATE, "cartes_infobulle_gilet");
		hoverSlot(Player::PaperDoll_t::SLOT_GLOVES, "cartes_infobulle_gants");
		hoverSlot(Player::PaperDoll_t::SLOT_CLOAK, "cartes_infobulle_cape");
		once([]() { players[0]->inventory_mode = INVENTORY_MODE_SPELL; });
		wait(30);
		for ( int i = 0; i < 4; ++i ) { hover(45 + 40 * i, 262, f("cartes_infobulle_sort_%d", i + 1)); }
		once([]() { players[0]->inventoryUI.itemTooltipDisplay.expanded = true; });
		for ( int i = 0; i < 4; ++i ) { hover(45 + 40 * i, 262, f("cartes_infobulle_details_%d", i + 1)); }
		once([]() { players[0]->inventoryUI.itemTooltipDisplay.expanded = false; });
		for ( const auto& one : allHands() ) { const int k = one.first; once([=]() { setDeck({}, { { SPELL_CARD_THROW, allHands().at(k) } }); }); hover(45, 262, f("cartes_main_%d", k)); }
		once([]() { players[0]->inventory_mode = INVENTORY_MODE_ITEM; players[0]->closeAllGUIs(CLOSEGUI_ENABLE_SHOOTMODE, CLOSEGUI_CLOSE_ALL); });
		// la sauvegarde
		once([]() {
			kept = deckNow(); savegameCurrentFileIndex = 9;
			const int res = saveGame(9); SaveGameInfo info = getSaveGameInfo(true, 9); std::string got;
			if ( !info.players.empty() ) { for ( const auto& a : info.players[0].stats.attributes ) { if ( a.first == "mod_cards" ) { got = a.second; } } }
			check(res == 0 && !info.players.empty() && info.players[0].char_class == CLASS_CARDSHARP && got == kept, "sauvegarde relue : cartes et mains", got);
			deleteSaveGame(SINGLE, 9);
			for ( int i = 0; i < 12; ++i ) { st()->EXP = 100; me()->handleEffects(st()); }
			check(st()->LVL > 5, "montee de niveau", f("niveau %d, FOR %d DEX %d CON %d INT %d PER %d CHR %d, PV %d PM %d", st()->LVL, st()->STR, st()->DEX, st()->CON, st()->INT, st()->PER, st()->CHR, st()->MAXHP, st()->MAXMP));
		});
		// un etage de plus, une carte de plus ; le meme etage n'en redonne pas
		once([]() { st()->attributes["mod_cards"] = deckAs({ S_ + 9, H_ + 10 }, { { SPELL_FIREBALL, { D_ + 2, D_ + 6 } } }, {}, 1ull << currentlevel); before = deckCount(); });
		nextFloor();
		step([]() { return deckCount() > before || elapsed() > 200; });
		once([]() { check(deckCount() == before + 1 && handOn(SPELL_FIREBALL).size() == 2, "nouvel etage : une carte de plus, les mains restent", f("%d puis %d", before, deckCount())); });
		wait(40);
		once([]() { Frame* gain = shown("mod card gain"); check(gain && gain->findField("name") && std::string(gain->findField("name")->getText()).find(" of ") != std::string::npos, "la carte trouvee est montree", gain ? gain->findField("name")->getText() : "-"); });
		shot("cartes_trouvee");
		once([]() { before = deckCount(); loadnextlevel = true; skipLevelsOnLoad = -1; loadingSameLevelAsCurrent = true; });
		step([]() { return me() && me()->ticks > 160 && elapsed() > 200; });
		once([]() { check(deckCount() == before, "revenir au meme etage ne donne rien", f("%d", deckCount())); });
	}

	const Hands& allHands() // une main de chaque sorte, de la plus faible a la plus forte
	{
		static const Hands H = { { 1, { S_ + 9 } }, { 2, { S_ + 7, H_ + 7 } }, { 3, { S_ + 2, H_ + 5, C_ + 9, D_ + 12 } }, { 4, { S_ + 2, S_ + 5, C_ + 9, C_ + 12 } }, { 5, { H_ + 2, D_ + 5, H_ + 9, D_ + 12 } }, { 6, { S_ + 5, H_ + 5, S_ + 9, H_ + 9 } },
			{ 7, { S_ + 2, H_ + 4, C_ + 6, D_ + 8 } }, { 8, { S_ + 1, H_ + 13 } }, { 9, { S_ + 4, H_ + 5, C_ + 6, D_ + 7 } }, { 10, { S_ + 11, H_ + 11, C_ + 12, D_ + 13 } }, { 11, { D_ + 2, D_ + 6, D_ + 9, D_ + 12 } }, { 12, { S_ + 13, H_ + 1, C_ + 2, S_ + 3 } },
			{ 13, { S_ + 8, H_ + 8, C_ + 8 } }, { 14, { C_ + 5, C_ + 6, C_ + 7, C_ + 8 } }, { 15, { S_ + 10, H_ + 10, C_ + 10, D_ + 10 } }, { 16, { S_ + 1, C_ + 1, S_ + 8, C_ + 8 } }, { 17, { H_ + 11, H_ + 12, H_ + 13, H_ + 1 } } };
		return H;
	}
	const char* handLabel(int k) { static const char* N[18] = { "aucune main", "High Card", "Pair", "Rainbow", "Black Hand", "Red Hand", "Two Pair", "Skip Straight", "Twenty-One", "Straight", "Blaze", "Flush", "Round the Corner", "Three of a Kind", "Straight Flush", "Four of a Kind", "Dead Man's Hand", "Royal Flush" }; return N[k]; }

	void scenarioCartesSorts3();
	void scenarioCartesSorts4();
	void scenarioZone5();
	void scenarioZone6();
	void scenarioZone7();
	void scenarioZone10();
	void scenarioZone11();
	void scenarioMeteore();
	void scenarioMeteore13();
	void scenarioConfus();
	void scenarioCartesSorts() // 1 et 2 : chaque main sur un vrai sort du jeu, puis ses quatre sorts
	{
		static std::vector<int> royal; static int plain, health, chained; static bool fast, blind, scared;
		once([]() { for ( int s : { SPELL_FORCEBOLT, SPELL_FIREBALL, SPELL_LIGHT, SPELL_HEALING } ) { addSpell(s, 0, true); } for ( int skill : { PRO_SORCERY, PRO_MYSTICISM, PRO_THAUMATURGY } ) { st()->setProficiency(skill, 60); } });
		clearFloor();
		once([]() { corridor(7); keepAlive(); });
		wait(60);
		if ( duoNumber() == 3 ) { scenarioCartesSorts3(); return; }
		if ( duoNumber() == 4 ) { scenarioCartesSorts4(); return; }
		if ( duoNumber() == 10 ) { scenarioZone10(); return; }
		if ( duoNumber() == 11 ) { scenarioZone11(); return; }
		if ( duoNumber() == 12 ) { scenarioMeteore(); return; }
		if ( duoNumber() == 13 ) { scenarioMeteore13(); return; }
		if ( duoNumber() == 14 ) { scenarioConfus(); return; }
		if ( duoNumber() > 4 ) { duoNumber() == 5 || duoNumber() == 8 ? scenarioZone5() : duoNumber() == 6 || duoNumber() == 9 ? scenarioZone6() : scenarioZone7(); return; }
		for ( int k = duoNumber() == 2 ? 9 : 0; k <= (duoNumber() == 1 ? 8 : 17); ++k )
		{
			setPreys();
			once([=]() { if ( k ) { setDeck({ C_ + 2 }, { { SPELL_FORCEBOLT, allHands().at(k) } }); } else { setDeck({ C_ + 2 }); } royal = handOn(SPELL_FORCEBOLT); if ( k == 5 ) { st()->HP = 5; } });
			wait(2);
			once([=]() { health = 0; fast = blind = scared = false; me()->setEffect(EFF_FAST, false, 0, true); });
			castAndWatch(SPELL_FORCEBOLT);
			once([]() { Entity* e = uidToEntity(preys[0]); Stat* s = e ? e->getStats() : nullptr; fast = st()->getEffectActive(EFF_FAST); blind = s && s->getEffectActive(EFF_CONFUSED); scared = s && s->getEffectActive(EFF_FEAR); });
			wait(8);
			once([=]() {
				const int cards = k ? (int)allHands().at(k).size() : 0;
				say("      %-16s : %d PM, depart a %d ticks, %d projectiles du sort, %d cartes, degats %d / %d / %d, en feu %d%d%d", handLabel(k), shotOf.mana, shotOf.first, shotOf.missiles, shotOf.cards, lost(0), lost(1), lost(2), shotOf.fire[0], shotOf.fire[1], shotOf.fire[2]);
				const bool fire = k == 2 || k == 15 || k == 17, bounce = k == 6 || k == 15 || k == 16 || k == 17, quick = k == 9 || k == 14 || k == 17, brand = k == 11 || k == 14 || k == 17, burst = k == 13 || k == 15 || k == 17;
				if ( k == 3 ) { check(lost(1) + lost(2) > lost(0) / 3, "Rainbow : un seul voisin est touche par le saut", f("%d, %d %d", lost(0), lost(1), lost(2))); }
				if ( k == 3 ) { chained = lost(1) + lost(2); if ( Entity* e = uidToEntity(preys[0]) ) { e->modHP(-7); } } if ( !k ) { plain = lost(0); }
				check(shotOf.fire[0] == fire, f("%s : %s", handLabel(k), fire ? "brule" : "ne brule pas").c_str());
				check(shotOf.missiles == (k == 17 ? 6 : bounce ? 3 : k == 12 || k == 3 ? 2 : 1), f("%s : %s", handLabel(k), k == 3 ? "saute sur une autre cible" : k == 12 ? "part deux fois" : bounce ? "rebondit deux fois" : "ne rebondit pas").c_str(), f("%d projectiles", shotOf.missiles));
				static int calm = 41; if ( !k || k == 10 ) { calm = shotOf.first; } check(shotOf.first > 30 && (!quick || shotOf.first <= calm - 2), f("%s : %s", handLabel(k), quick ? "incante 10 %% plus vite, jamais d'un coup" : "incantation normale").c_str(), f("%d ticks, sans la main %d", shotOf.first, calm));
				check(k == 8 ? shotOf.mana <= 5 : shotOf.mana >= 4 && shotOf.mana <= 5, f("%s : %s", handLabel(k), "5 PM").c_str(), f("%d PM", shotOf.mana));
				check(!k || shotOf.cards >= cards, f("%s : ses cartes partent", handLabel(k)).c_str(), f("%d", shotOf.cards));
				{ int marks = 0; for ( node_t* n = map.entities->first; n; n = n->next ) { Entity* e = (Entity*)n->element; marks += e->sprite == CARD_MARK_MODEL && e->parent == preys[0]; } check((marks > 0) == brand, f("%s : %s", handLabel(k), brand ? "marque" : "ne marque pas").c_str(), f("%d", marks)); }
				check(fast == (k == 7 || k == 17), f("%s : %s", handLabel(k), k == 7 || k == 17 ? "il court plus vite" : "ne presse pas").c_str());
				{ check(blind == (k == 4 || k == 17), f("%s : %s", handLabel(k), k == 4 || k == 17 ? "rend confus" : "ne rend pas confus").c_str()); }
				check(scared == (k == 10 || k == 17), f("%s : %s", handLabel(k), k == 10 || k == 17 ? "effraie" : "n'effraie pas").c_str());
				if ( burst && !bounce ) { check(lost(1) > 0, f("%s : le voisin prend l'explosion", handLabel(k)).c_str(), f("%d", lost(1))); }
				if ( !burst && !bounce && k != 3 ) { check(lost(1) + lost(2) <= lost(0) / 3, f("%s : les voisins n'ont presque rien", handLabel(k)).c_str(), f("%d %d", lost(1), lost(2))); }
				if ( k == 17 )
				{
					const auto now = handOn(SPELL_FORCEBOLT); int same = 0; for ( int card : now ) { same += std::count(royal.begin(), royal.end(), card) > 0; }
					check(now.size() == 4 && same == 0 && deckCount() == 5, "Royal Flush : jouee une fois, quatre nouvelles cartes a sa place", deckNow());
					check(popup("Royal") == "Royal Flush!", "annonce", popup("Royal"));
				}
				else if ( k ) { check((int)handOn(SPELL_FORCEBOLT).size() == cards, f("%s : la main reste sur le sort", handLabel(k)).c_str()); }
			});
			if ( k == 3 ) { wait(4); once([]() { check(lost(1) + lost(2) - chained == 7, "Rainbow : 7 degats sur l'un, 7 sur l'autre", f("%d puis %d", chained, lost(1) + lost(2))); }); } removeAll();
			wait(4);
		}
		// un sort qui ne vise personne : ses cartes cherchent l'ennemi le plus proche ; sans ennemi, elles restent
		once([]() { setDeck({}, { { SPELL_HEALING, { S_ + 7, H_ + 7 } } }); });
		castAndWatch(SPELL_HEALING, 130);
		once([]() { check(shotOf.cards == 0, "Soin sans ennemi : aucune carte", f("%d", shotOf.cards)); });
		once([]() { preys[0] = dummy(3.0, false, 9000, GOBLIN, true, 1.0); });
		wait(3); once([]() { hp0s[0] = hpOf(preys[0]); });
		castAndWatch(SPELL_HEALING);
		wait(8);
		once([]() { check(shotOf.cards == 2 && lost(0) > 0 && shotOf.fire[0], "Soin avec un ennemi : ses cartes le trouvent et le brulent", f("%d cartes, %d degats, %d PM payes", shotOf.cards, lost(0), shotOf.mana)); });
		removeAll();
	}
	void scenarioCartesSorts3()
	{
		static int flat, upright; static int plain, tries; static real_t sum;
		// ses quatre sorts, sans main posee ; une seule carte au paquet, on sait donc laquelle part
		struct One { int card; const char* what; };
		static const One suits[4] = { { S_ + 10, "pique" }, { H_ + 10, "coeur" }, { C_ + 10, "trefle" }, { D_ + 10, "carreau" } };
		for ( const One& one : suits )
		{
			setPreys();
			once([=]() { setDeck({ one.card }); setDraw({ one.card, one.card, one.card, one.card }); });
			castAndWatch(SPELL_CARD_THROW);
			once([=]() { const auto* s = uidToEntity(preys[0]) ? uidToEntity(preys[0])->getStats() : nullptr; say("      Card Throw, 10 de %s : %d degats, %d PM, depart a %d ticks, ralenti %d", one.what, lost(0), shotOf.mana, shotOf.first, s ? s->getEffectActive(EFF_SLOW) : -1); check(shotOf.cards == 4 && lost(0) >= 5 && lost(0) <= 13 && shotOf.mana <= 8 && shotOf.mana >= 5, f("Card Throw, %s : quatre cartes", one.what).c_str(), f("%d cartes, %d degats", shotOf.cards, lost(0))); });
			once([=]() { // le cadeau de la couleur, PV et PM entames
				st()->HP = 5; st()->MP = 20; plain = -1;
			});
			if ( &one == &suits[1] ) { once([]() { castNowOf(SPELL_CARD_THROW); }); wait(95); once([]() { st()->MP = 20; }); } // 10 % de 9 degats : le reste passe au lancer suivant
			once([]() { shotOf = Cast(); shotOf.at = ticks; ModClasses::testPioche(0); castNowOf(SPELL_CARD_THROW); });
			wait(95);
			once([=]() {
				const Stat* s = uidToEntity(preys[0]) ? uidToEntity(preys[0])->getStats() : nullptr;
				if ( one.card == H_ + 10 ) { check(st()->HP > 5, "coeur : il se soigne", f("%d PV", st()->HP - 5)); }
				if ( one.card == C_ + 10 ) { check(s && s->getEffectActive(EFF_SLOW), "trefle : l'ennemi est ralenti"); }
				if ( one.card == D_ + 10 ) { check(st()->MP == 20 - 5 + 1, "carreau : +1 PM", f("%d PM", st()->MP)); }
			});
			removeAll();
			wait(3);
		}
		setPreys();
		once([]() { setDeck({ S_ + 6, H_ + 8, C_ + 9, D_ + 4, S_ + 12 }); setDraw({ S_ + 6, H_ + 8, C_ + 9 }); });
		castAndWatch(SPELL_CARD_FAN);
		wait(60);
		once([]() { check(lost(0) > 0 && lost(1) > 0 && lost(2) > 0 && shotOf.mana == 22, "Card Fan : une zone, les trois ennemis prennent une carte", f("%d PM, degats %d / %d / %d", shotOf.mana, lost(0), lost(1), lost(2))); });
		once([]() { for ( int i = 0; i < 3; ++i ) { hp0s[i] = hpOf(preys[i]); } setDeck({ D_ + 3 }, { { SPELL_CARD_FAN, { D_ + 2, C_ + 9, D_ + 13 } } }); aim(); });
		castAndWatch(SPELL_CARD_FAN);
		wait(60);
		once([]() { check(lost(0) > 6 && lost(1) > 6 && lost(2) > 6, "Card Fan avec une main posee : chaque ennemi prend sa carte et la main", f("%d cartes en plus, degats %d / %d / %d", shotOf.cards, lost(0), lost(1), lost(2))); });
		once([]() { for ( int i = 0; i < 3; ++i ) { hp0s[i] = hpOf(preys[i]); if ( Entity* e = uidToEntity(preys[i]) ) { e->flags[BURNING] = false; } } setDeck({ D_ + 3 }, { { SPELL_SHOWDOWN, { D_ + 2, C_ + 2 } } }); setDraw({ H_ + 9, C_ + 10, S_ + 2 }); aim(); });
		castAndWatch(SPELL_SHOWDOWN); wait(20);
		once([]() { check(shotOf.cards == 3 && lost(0) > 0 && !burning(0), "Showdown avec une Pair posee : les cartes piochees seules, sans feu", f("%d cartes, degats %d / %d / %d", shotOf.cards, lost(0), lost(1), lost(2))); });

		once([]() { for ( int i = 0; i < 3; ++i ) { hp0s[i] = hpOf(preys[i]); } setDeck({ D_ + 3 }, { { SPELL_SHOWDOWN, allHands().at(12) } }); setDraw({ H_ + 9, C_ + 10 }); aim(); });
		castAndWatch(SPELL_SHOWDOWN); wait(100);
		once([]() { check(shotOf.cards == 2 && lost(0) > 0 && gauge().find("Deck") == 0, "Showdown avec Round the Corner : un seul lancer", f("%d cartes, %d degats, pioche %s", shotOf.cards, lost(0), gauge().c_str())); });
		removeAll(); wait(4); setPreys();
		// les bonus se partagent entre les quatre cartes : le total monte une fois, pas quatre
		static int bare, laidOn;
		once([]() { hp0s[0] = hpOf(preys[0]); setDeck({ D_ + 3 }); setDraw({ D_ + 3, D_ + 4, D_ + 5, D_ + 7 }); });
		castAndWatch(SPELL_CARD_THROW); wait(40);
		once([]() { bare = lost(0); hp0s[0] = hpOf(preys[0]); setDeck({ D_ + 3 }, { { SPELL_CARD_THROW, { D_ + 2, D_ + 6, D_ + 9, D_ + 12 } } }); });
		castAndWatch(SPELL_CARD_THROW); wait(40);
		once([]() { laidOn = lost(0); check(shotOf.cards == 8 && laidOn > bare && laidOn < bare * 3, "Flush sur Card Throw : ses quatre cartes partent aussi, le bonus reparti", f("%d sans, %d avec, %d cartes", bare, laidOn, shotOf.cards)); });
		once([]() { int marks = 0; for ( node_t* n = map.entities->first; n; n = n->next ) { Entity* e = (Entity*)n->element; marks += e->sprite == CARD_MARK_MODEL && e->parent == preys[0]; } check(marks == 1, "Flush : la marque flotte au-dessus de lui", f("%d", marks)); });
		once([]() { setDeck({ D_ + 3 }); me()->yaw += 0.42; shotOf = Cast(); hp0s[0] = hpOf(preys[0]); castSpellInit(me()->getUID(), getSpellFromID(SPELL_CARD_THROW), false, false); });
		wait(150);
		once([]() { check(lost(0) > bare / 2, "Card Throw a cote : les cartes rejoignent l'ennemi marque", f("%d degats", lost(0))); for ( int i = 0; i < 3; ++i ) { hp0s[i] = hpOf(preys[i]); } setDeck({ D_ + 3 }, { { SPELL_CARD_THROW, { D_ + 2, D_ + 6, D_ + 9, D_ + 12 } } }); aim(); });
		castAndWatch(SPELL_CARD_THROW); wait(20);
		once([]() { for ( int i = 0; i < 3; ++i ) { hp0s[i] = hpOf(preys[i]); } });
		castAndWatch(SPELL_CARD_FAN);
		wait(60);
		once([]() { check(shotOf.cards >= 3 && lost(0) > lost(1) && lost(1) > 0, "Card Fan : les cartes libres se guident vers l'ennemi marque", f("%d cartes guidees, degats %d / %d / %d", shotOf.cards, lost(0), lost(1), lost(2))); aim(); });
		wait(5);
		// un humain paisible, puis fache : les cartes le touchent comme les sorts du jeu ; un compagnon reste a l'abri
		removeAll(); wait(4);
		for ( int k = 0; k < 4; ++k )
		{
			static Uint32 man; static int full; static const char* const WHAT[4] = { "Card Throw sur un humain paisible", "Card Fan sur un humain paisible", "Showdown sur un humain fache", "Card Throw sur un compagnon" };
			once([=]() { corridor(6); keepAlive(); setDeck({ D_ + 3 }); man = dummy(3.0, true, 900, HUMAN); if ( Entity* e = uidToEntity(man) ) { e->getStats()->monsterForceAllegiance = Stat::MONSTER_FORCE_ALLEGIANCE_NONE; if ( k == 2 ) { e->monsterAcquireAttackTarget(*me(), MONSTER_STATE_PATH); } if ( k == 3 ) { forceFollower(*me(), *e); } } });
			wait(5);
			once([=]() { full = hpOf(man); aim(); if ( k == 2 ) { setDraw({ H_ + 9, C_ + 10 }); } castNowOf(k == 1 ? SPELL_CARD_FAN : k == 2 ? SPELL_SHOWDOWN : SPELL_CARD_THROW); });
			step([]() { static std::set<Uint32> known; if ( elapsed() < 2 ) { known.clear(); } for ( Entity* e : flying(false) ) { if ( known.insert(e->getUID()).second ) { Entity* m = uidToEntity(man); say("      carte a %.1f, cap %.2f, humain a %.1f au cap %.2f", hypot(e->x - me()->x, e->y - me()->y), e->yaw, m ? hypot(m->x - me()->x, m->y - me()->y) : 0.0, m ? atan2(m->y - me()->y, m->x - me()->x) : 0.0); } } return elapsed() > 120; });
			once([=]() { Entity* e = uidToEntity(man); check(k == 3 ? hpOf(man) >= full : hpOf(man) < full && e && e->monsterTarget == (Sint32)me()->getUID(), WHAT[k], f("%d puis %d PV", full, hpOf(man))); });
			removeAll(); wait(4);
		}
		once([]() { corridor(6); keepAlive(); preys[0] = dummy(3.0, false, 9000); setDeck({ D_ + 3 }, { { SPELL_FORCEBOLT, { S_ + 8, H_ + 8, C_ + 8 } } }); });
		wait(4); once([]() { hp0s[0] = hpOf(preys[0]); preys[1] = preys[2] = 0; });
		castAndWatch(SPELL_FORCEBOLT); wait(6);
		once([]() { check(shotOf.fire[0] && lost(0) > 0, "Three of a Kind sur un ennemi seul : l'explosion le brule", f("%d degats", lost(0))); });
		removeAll(); wait(4);
		setPreys();
		// Card Throw : chaque carte part de la ou il est et ou il regarde ; celles en vol gardent leur ligne. Sans bouger, puis en tournant et en marchant, puis une autre classe
		static real_t worst, drift, off, spread; static std::map<Uint32, real_t> born;
		for ( int k = 0; k < 3; ++k )
		{
			static int was;
			once([=]() { corridor(6); keepAlive(); setDeck({ D_ + 3 }); setDraw({ D_ + 3, D_ + 4, D_ + 5, D_ + 7 }); worst = drift = off = spread = 0.0; born.clear(); castNowOf(SPELL_CARD_THROW); was = client_classes[0]; if ( k == 2 ) { client_classes[0] = CLASS_BARBARIAN; } });
			step([=]() {
				for ( Entity* e : flying(false) )
				{
					if ( born.count(e->getUID()) ) { drift = std::max(drift, (real_t)fabs(remainder(e->yaw - born[e->getUID()], 2 * PI))); continue; }
					worst = std::max(worst, (real_t)fabs(remainder(e->yaw - me()->yaw, 2 * PI)));
					off = std::max(off, (real_t)hypot(e->x - me()->x, e->y - me()->y));
					for ( const auto& one : born ) { spread = std::max(spread, (real_t)fabs(remainder(e->yaw - one.second, 2 * PI))); }
					born[e->getUID()] = e->yaw;
				}
				if ( k ) { me()->yaw += 0.02; me()->x -= 0.3 * wayX; me()->y -= 0.3 * wayY; } // le regard tourne, il recule
				return elapsed() > 110;
			});
			once([=]() { client_classes[0] = was; check(born.size() == 4 && worst < 0.05 && off < 14 && drift < 0.005 && (k ? spread > 0.3 : spread < 0.005), k == 0 ? "Card Throw sans bouger : quatre cartes sur la meme ligne" : k == 1 ? "Card Throw en tournant et en reculant : chaque carte suit le lanceur" : "Card Throw d'une autre classe : les quatre cartes suivent aussi", f("%d cartes, ecart au regard %.3f, a %.1f du lanceur, eventail %.2f, derive en vol %.4f", (int)born.size(), worst, off, spread, drift)); });
			removeAll(); wait(4);
		}
		// l'onde du lancer reste a ses pieds
		static real_t loose; static int waves;
		once([]() { corridor(6); keepAlive(); setDeck({ D_ + 3 }, { { SPELL_CARD_THROW, { S_ + 7, H_ + 7 } } }); setDraw({ D_ + 3, D_ + 4 }); loose = 0.0; waves = 0; castNowOf(SPELL_CARD_THROW); });
		step([]() {
			for ( node_t* n = map.entities->first; n; n = n->next ) { Entity* e = (Entity*)n->element; if ( e->flags[NOUPDATE] && e->skill[10] == 1 && e->parent == me()->getUID() && !e->flags[INVISIBLE] && e->fskill[6] < 0.1 && e->z > 6.5 && e->z < 7.5 ) { ++waves; loose = std::max(loose, (real_t)hypot(e->x - me()->x, e->y - me()->y)); } }
			me()->yaw += 0.02; me()->x -= 0.3 * wayX; me()->y -= 0.3 * wayY; return elapsed() > 110;
		});
		once([]() { check(waves > 5 && loose < 1.5, "l'onde du lancer suit le lanceur", f("%d releves, %.2f au plus", waves, loose)); });
		removeAll(); wait(4);
		// Card Fan : le lanceur tourne et recule pendant l'incantation ; l'eventail s'ouvre autour de son regard du moment
		once([]() { corridor(6); keepAlive(); setDeck({ D_ + 3 }); setDraw({ D_ + 3, D_ + 4, D_ + 5 }); worst = off = 0.0; born.clear(); castNowOf(SPELL_CARD_FAN); });
		step([]() {
			for ( Entity* e : flying(false) ) { if ( born.count(e->getUID()) ) { continue; } born[e->getUID()] = remainder(e->yaw - me()->yaw, 2 * PI); off = std::max(off, (real_t)hypot(e->x - me()->x, e->y - me()->y)); }
			me()->yaw += 0.02; me()->x -= 0.3 * wayX; me()->y -= 0.3 * wayY; return elapsed() > 110;
		});
		once([]() { real_t sum_ = 0; for ( const auto& one : born ) { sum_ += one.second; worst = std::max(worst, (real_t)fabs(one.second)); } check(born.size() == 3 && fabs(sum_ / 3) < 0.05 && worst > 0.95 && worst < 1.06 && off < 14, "Card Fan en tournant et en reculant : l'eventail part du lanceur, autour de son regard", f("%d cartes, milieu %.3f, bord %.2f, a %.1f", (int)born.size(), sum_ / std::max(1, (int)born.size()), worst, off)); });
		removeAll(); wait(4); once([]() { corridor(6); });
		removeAll(); wait(4);
		setPreys();
		// un carquois en main : les sorts lancent toujours des cartes, jamais ses fleches
		static Item* held; static int arrows, before;
		once([]() { held = st()->shield; st()->shield = newItem(QUIVER_FIRE, EXCELLENT, 0, 20, 0, true, nullptr); before = st()->shield->count; arrows = 0; hp0s[0] = hpOf(preys[0]); setDeck({ D_ + 3 }); setDraw({ D_ + 3, D_ + 4, D_ + 5, D_ + 7 }); aim(); shotOf = Cast(); castNowOf(SPELL_CARD_THROW); });
		step([]() { for ( Entity* e : flying() ) { shotOf.seenCards.insert(e->getUID()); } for ( node_t* n = map.entities->first; n; n = n->next ) { Entity* e = (Entity*)n->element; arrows += e->behavior == &actArrow && e->sprite >= 924 && e->sprite <= 930; } return elapsed() > 130; });
		once([]() { check(!arrows && shotOf.seenCards.size() == 4 && st()->shield && st()->shield->count == before && !burning(0), "carquois equipe : quatre cartes, aucune fleche", f("%d cartes, %d fleches, %d dans le carquois", (int)shotOf.seenCards.size(), arrows, st()->shield ? st()->shield->count : -1)); free(st()->shield); st()->shield = held; });
		// Showdown : refuse sans cartes, puis d'autant plus fort que la main est haute
		once([]() { keepAlive(); setDraw({}, 0); aim(); throwAt = 48.0; throwing = 0; castSpellInit(me()->getUID(), getSpellFromID(SPELL_SHOWDOWN), false, false); });
		wait(70); once([]() { throwAt = 0.0; clicking = false; me()->pitch = 0; });
		once([]() { check(st()->MP == st()->MAXMP, "Showdown sans cartes : refuse, rien n'est paye", f("%d", st()->MP)); });
		static const std::vector<int> draws[3] = { { S_ + 5, H_ + 7 }, { H_ + 9, C_ + 10 }, { H_ + 13, C_ + 1 } };
		for ( int i = 0; i < 3; ++i )
		{
			once([]() { for ( int p = 0; p < 3; ++p ) { hp0s[p] = hpOf(preys[p]); } });
			once([=]() { setDraw(draws[i]); });
			castAndWatch(SPELL_SHOWDOWN);
			once([=]() { check(shotOf.cards == (int)draws[i].size() && shotOf.mana == 18 && gauge().find("Deck") == 0, f("Showdown a %d", i == 0 ? 12 : i == 1 ? 19 : 21).c_str(), f("%d cartes, degats %d / %d / %d, %s", shotOf.cards, lost(0), lost(1), lost(2), gauge().c_str())); });
		}
		// ce que donnent les cartes piochees : les noires aux attaques, les rouges aux sorts, figures et as aux deux
		once([]() {
			Entity* prey = uidToEntity(preys[0]);
			const auto bonus = [&](bool spell) { return (int)std::lround(100 * ModClasses::hitBonus(prey, me(), spell ? DAMAGE_TABLE_MAGIC : DAMAGE_TABLE_RANGED, nullptr, spell ? SPELL_FORCEBOLT : 0)); };
			setDeck({});
			setDraw({ S_ + 8 }); const int a = bonus(false), b = bonus(true);
			setDraw({ S_ + 12 }); const int c = bonus(false), d = bonus(true);
			setDraw({ S_ + 1, S_ + 13 }); const int e = bonus(false), g = bonus(true);
			setDraw({ H_ + 8 }); const int h = bonus(false), i = bonus(true);
			check(a == 8 && b == 0 && c == 10 && d == 10 && e == 21 && g == 46 && h == 0 && i == 0, "bonus de degats des piques", f("8: %d/%d, dame: %d/%d, blackjack: %d/%d, coeur: %d/%d", a, b, c, d, e, g, h, i));
			setDraw({}, 0);
		});
		once([]() { // rate : un quart de degats en moins ; son chapeau : la moitie d'un rocher, un cran d'usure ; ses vetements s'usent moins
			Entity* prey = uidToEntity(preys[0]);
			check(ModClasses::hitForce(prey, me()) == 1.0, "sans Bust, pas de malus");
			setDraw({ S_ + 13, S_ + 12, H_ + 13 }, 0); ModClasses::testBust(0, 100); check(ModClasses::hitForce(prey, me()) == 0.70, "Bust : 30 % de degats en moins", f("%.2f", ModClasses::hitForce(prey, me()))); ModClasses::testBust(0, 0);
			const auto crushed = [&]() { Entity* rock = newEntity(245, 1, map.entities, nullptr); rock->behavior = &actBoulder; rock->sizex = 7; rock->sizey = 7; rock->flags[PASSABLE] = true; rock->x = me()->x; rock->y = me()->y; rock->z = 0; st()->HP = 5000; boulderCheckAgainstEntity(rock, me(), true); return 5000 - st()->HP; }; // le rocher se brise sur un survivant : un neuf a chaque fois
			Item* kept = st()->helmet; kept->status = EXCELLENT; const int max = st()->MAXHP; st()->MAXHP = 5000; st()->helmet = nullptr; const int bare = crushed(); st()->helmet = kept; const int half = crushed(); st()->MAXHP = max; st()->HP = max;
			check(bare > 0 && half > 0 && abs(2 * half - bare) <= 2 && kept->status == SERVICABLE, "rocher : moitie des degats avec le chapeau, un cran d'usure", f("%d sans, %d avec, etat %d", bare, half, (int)kept->status));
			int hold[4] = { 0 }; Item* worn[4] = { st()->helmet, st()->breastplate, st()->gloves, st()->shoes }; for ( int i = 0; i < 6000; ++i ) { for ( int k = 0; k < 4; ++k ) { hold[k] += worn[k] && ModClasses::armorHolds(me(), worn[k]); } }
			check(abs(hold[0] - 2000) < 200 && abs(hold[1] - 1000) < 160 && abs(hold[2] - 1000) < 160 && abs(hold[3] - 1000) < 160, "usure : +50 % pour le chapeau, +20 % pour le reste", f("%d %d %d %d coups gratuits sur 6000", hold[0], hold[1], hold[2], hold[3])); st()->helmet->status = SERVICABLE;
		});
		// l'arc : ses fleches sont des cartes
		once([]() { Entity* e = uidToEntity(preys[0]); Stat* bare = e->getStats(); say("      gobelin : %d CA, %.0f %.0f ; moi %.0f %.0f, cap %.2f", AC(bare), e->x, e->y, me()->x, me()->y, me()->yaw); bare->CON = 0; bare->shield = bare->helmet = bare->breastplate = bare->gloves = bare->shoes = nullptr; aim(); setDeck({ H_ + 6 }); keepAlive(); st()->HP = 10; hp0s[0] = hpOf(preys[0]); tries = 0; clicking = true; });
		once([]() { flat = upright = 0; });
		step([]() { const auto all = flying(); for ( Entity* e : all ) { if ( e->ticks > 1 ) { (fabs(e->pitch - 1.2) < 0.01 ? flat : upright)++; if ( flat == 2 && pendingShot.empty() ) { pendingShot = "test_cartes_tir_vol.png"; } } } tries = std::max(tries, (int)all.size()); return elapsed() > 150; });
		once([]() { check(flat > 0 && !upright, "les cartes de l'arc volent a plat", f("%d a plat, %d dressees", flat, upright)); });
		once([]() { clicking = false; check(tries > 0 && lost(0) > 0 && st()->HP > 10, "Fan Bow : des cartes a la place des fleches, le coeur soigne", f("%d en vol, %d degats, +%d PV", tries, lost(0), st()->HP - 10)); });
		wait(20);
		// une autre classe avec l'arc : des carreaux seulement, dix pour cent de moins, un PM par touche
		once([]() { client_classes[0] = CLASS_BARBARIAN; tries = 0; st()->MP = 5; hp0s[0] = hpOf(preys[0]); flat = upright = 0; aim(); clicking = true; });
		step([]() { for ( Entity* e : flying() ) { if ( e->ticks > 1 ) { const int card = ModClasses::testArrowCard(e); (card >= 40 && card <= 52 ? flat : upright)++; if ( card && uidToEntity(preys[0]) ) { sum = ModClasses::hitBonus(uidToEntity(preys[0]), me(), DAMAGE_TABLE_RANGED, e, 0); } } } return elapsed() > 260; });
		once([]() { clicking = false; check(flat > 0 && !upright && lost(0) > 0 && st()->MP > 5, "Fan Bow d'un Warrior : que des Diamonds, et du mana", f("%d images de carreaux, %d d'autres, %d degats, %d PM", flat, upright, lost(0), st()->MP)); check(fabs(sum + 0.10) < 0.001, "Fan Bow d'un Warrior : 10 % de degats en moins", f("%.2f", sum)); client_classes[0] = CLASS_CARDSHARP; });
		wait(20);
		// degats moyens sur un vrai paquet, pour juger l'equilibre
		once([]() { std::vector<int> all; for ( int i = 1; i <= 52; ++i ) { all.push_back(i); } setDeck(all); st()->INT = 2; });
		for ( int s : { SPELL_CARD_THROW, SPELL_CARD_FAN, SPELL_FORCEBOLT, SPELL_FIREBALL } )
		{
			once([]() { sum = 0; });
			for ( int i = 0; i < 4; ++i ) { once([]() { hp0s[0] = hpOf(preys[0]); hp0s[1] = hpOf(preys[1]); hp0s[2] = hpOf(preys[2]); if ( Entity* e = uidToEntity(preys[0]) ) { e->flags[BURNING] = false; } }); castAndWatch(s); once([]() { sum += lost(0) + lost(1) + lost(2); }); }
			once([=]() { say("      %s : %.1f degats en moyenne, %d PM, %d ticks", getSpellFromID(s)->getSpellName(), sum / 4, shotOf.mana, shotOf.first); });
		}
		removeAll();
	}

	void scenarioCartesSorts4() // les effets des nouvelles mains
	{
		static int plain, tries; static real_t sum;
		// ce que les images seules ne disent pas : le vol de vie, la main du mort, les maux, la chance, la seconde salve
		once([]() { // chaque main est reconnue
			std::string wrong; for ( const auto& one : allHands() ) { std::vector<Uint8> cards(one.second.begin(), one.second.end()); const int is = ModClasses::testHand(cards); if ( is != one.first ) { wrong += f("%s vaut %d ; ", handLabel(one.first), is); } }
			check(wrong.empty(), "les dix-sept mains sont reconnues", wrong);
			check(ModClasses::testHand({ S_ + 10, H_ + 11, C_ + 1 }) == 8 && ModClasses::testHand({ S_ + 5, H_ + 6, C_ + 10 }) == 8 && ModClasses::testHand({ S_ + 5, H_ + 6 }) == 1, "Twenty-One : l'as vaut un ou onze");
		});
		for ( int k : { 5, 16 } )
		{
			setPreys();
			once([=]() { setDeck({}, { { SPELL_FORCEBOLT, allHands().at(k) } }); st()->MAXHP = 200; st()->MP = st()->MAXMP; hp0s[0] = hpOf(preys[0]); if ( k == 16 ) { Stat* s = uidToEntity(preys[0])->getStats(); s->MAXHP = 9000; s->HP = 2200; } plain = -1; shotOf = Cast(); shotOf.at = ticks; st()->HP = 50; castNowOf(SPELL_FORCEBOLT); });
			step([]() { plain = std::max(plain, st()->HP); return elapsed() > 130; });
			once([=]() {
				if ( k == 5 ) { check(plain > 50, "Red Hand : les degats le soignent", f("%d PV rendus pour %d degats", plain - 50, lost(0))); }
				else { check(hpOf(preys[0]) <= 0, "Dead Man's Hand : un ennemi sous le quart de sa vie tombe", f("%d PV", hpOf(preys[0]))); }
			});
			removeAll(); wait(3);
		}
		setPreys();
		once([]() { tries = 0; sum = 0; setDeck({}, { { SPELL_FORCEBOLT, allHands().at(8) } }); });
		for ( int i = 0; i < 12; ++i ) { castAndWatch(SPELL_FORCEBOLT, 120); once([]() { ++tries; sum += shotOf.mana == 0 || st()->MP == st()->MAXMP; }); }
		once([]() { check(sum >= 1 && sum <= 9, "Twenty-One : parfois gratuit", f("%.0f sur %d", sum, tries)); });
		removeAll(); wait(3);
	}

	void scenarioCartesVise() // l'Arc-eventail : la carte arrive ou pointe le viseur, comparee a l'arc du jeu
	{
		static Item* mine = nullptr; static real_t look, off[2], lastZ; static Uint32 uid; static real_t px, py, pz, eye;
		clearFloor(); wait(200);
		once([]() { corridor(9); keepAlive(); mine = st()->weapon; });
		wait(5);
		for ( int plain = 0; plain < 2; ++plain )
		{
			once([=]() { if ( plain ) { st()->weapon = newItem(SHORTBOW, EXCELLENT, 0, 1, 0, true, &st()->inventory); } });
			wait(10);
			for ( real_t p : { 0.0, 0.05, 0.12, 0.3, -0.05 } )
			{
				once([=]() { look = p; uid = 0; px = 0; clicking = true; aim(); });
				step([]() { aim(); me()->pitch = look; for ( node_t* n = map.entities->first; n; n = n->next ) { Entity* e = (Entity*)n->element; if ( e->behavior == &actArrow && e->parent == me()->getUID() && e->skill[0] == 0 && e->ticks < 6 ) { uid = e->getUID(); } } return uid || elapsed() > 150; });
				step([]() { clicking = false; aim(); me()->pitch = look; Entity* e = uidToEntity(uid); if ( e && !(look < 0 && pz <= -6.99 && e->z <= -6.99) ) { px = e->x; py = e->y; pz = e->z; } return !e || e->skill[0] != 0 || elapsed() > 120; });
				if ( !plain && (p == 0.0 || p == 0.12) ) { shot(p == 0.0 ? "cartes_vise_droit" : "cartes_vise_bas"); }
				once([=]() {
					eye = (cameras[0].z - 1) / 2; const real_t dx = px - me()->x, dy = py - me()->y, away = sqrt(dx * dx + dy * dy);
					real_t side = atan2(dy, dx) - me()->yaw; side = atan2(sin(side), cos(side)) * 180 / PI; const real_t up = (atan2(pz - eye, away) - look) * 180 / PI;
					say("      %s, regard %.2f : arrivee a %.0f, %.1f deg de cote, %.1f deg trop bas (z %.1f)", plain ? "arc du jeu" : "Fan Bow", look, away, side, up, pz);
					if ( !plain ) { check(px != 0 && fabs(side) < 0.6 && fabs(up) < 1.5, "la carte arrive au viseur", f("regard %.2f : %.1f et %.1f degres d'ecart", look, side, up)); }
				});
				wait(25);
			}
		}
		once([]() { st()->weapon = mine; });
		// un ennemi au bout du viseur, puis regard a ses pieds : touche les deux fois
		for ( real_t p : { 0.03, 0.13 } )
		{
			once([=]() { look = p; preys[0] = dummy(4.0, false, 9000); });
			wait(3); once([]() { hp0s[0] = hpOf(preys[0]); clicking = true; });
			step([]() { aim(); me()->pitch = look; return elapsed() > 130; });
			once([=]() { clicking = false; check(lost(0) > 0, "un ennemi au viseur est touche", f("regard %.2f : %d degats", look, lost(0))); });
			wait(20); removeAll(); wait(3);
		}
		once([]() { // la machine d'un autre joueur : meme ligne droite, avec la pente envoyee
			Entity* e = newEntity(CARD_MODEL + 40, 1, map.entities, nullptr); e->x = me()->x; e->y = me()->y; e->z = -1; e->yaw = me()->yaw; e->flags[PASSABLE] = true; e->vel_z = 0.125; e->vel_x = 7 * cos(e->yaw); e->vel_y = 7 * sin(e->yaw); e->arrowShotByWeapon = SHORTBOW; e->behavior = &actArrow;
			const int kept = multiplayer; multiplayer = CLIENT; for ( int i = 0; i < 8; ++i ) { actArrow(e); } multiplayer = kept; lastZ = e->z; list_RemoveNode(e->mynode);
			check(fabs(lastZ - 0.0) < 0.02, "vu par un autre joueur, la carte vole droit aussi", f("hauteur %.2f apres huit pas", lastZ));
		});
	}

	void scenarioCartesVue() // images : la classe de l'exterieur, ses sorts en vol, les effets des mains
	{
		if ( duoNumber() == 5 ) { scenarioCartesVise(); return; }
		clearFloor();
		once([]() { for ( int s : { SPELL_FORCEBOLT, SPELL_FIREBALL } ) { addSpell(s, 0, true); } });
		wait(230);
		once([]() { corridor(7); keepAlive(); });
		wait(10);
		shot("cartes_vue_arc"); once([]() { clicking = true; }); wait(16); shot("cartes_vue_arc_tendu_1"); wait(22); shot("cartes_vue_arc_tendu_2");
		once([]() { setDeck({ S_ + 1 }); clicking = false; });
		step([]() { return flying(false).size() || elapsed() > 60; });
		for ( int k = 1; k <= 4; ++k ) { shot(f("cartes_tir_%d", k)); wait(1); }
		wait(60); shot("cartes_tir_plantee");
		once([]() { // la meme carte, arretee devant ses yeux pour juger son sens
			for ( int k = 0; k < 2; ++k ) { Entity* e = newEntity(CARD_MODEL, 1, map.entities, nullptr); e->flags[PASSABLE] = true; e->yaw = me()->yaw; e->behavior = nullptr; const real_t far_ = 14, side = k ? 5 : -5; e->x = me()->x + far_ * cos(e->yaw) - side * sin(e->yaw); e->y = me()->y + far_ * sin(e->yaw) + side * cos(e->yaw); e->z = me()->z + 2; e->scalex = e->scaley = e->scalez = 0.46; if ( k ) { ModClasses::layCard(e); } } });
		wait(2); shot("cartes_tir_sens");
		if ( duoNumber() != 2 ) // le meme regard avec l'arc du jeu, pour comparer la taille
		{
			static Item* own = nullptr;
			once([]() { own = st()->weapon; st()->weapon = newItem(LONGBOW, EXCELLENT, 0, 1, 0, true, &st()->inventory); });
			wait(20);
			shot("cartes_vue_arc_du_jeu"); once([]() { clicking = true; }); wait(16); shot("cartes_vue_arc_du_jeu_tendu_1"); wait(22); shot("cartes_vue_arc_du_jeu_tendu_2"); once([]() { clicking = false; }); wait(30);
			once([]() { Item* bow = st()->weapon; st()->weapon = own; list_RemoveNode(bow->node); });
			wait(20);
		}
		if ( duoNumber() != 2 )
		{
		outside(true, 1.0);
		once([]() { players[0]->camera().z = -1.0; players[0]->camera().vang = 0.0; });
		wait(6);
		shot("cartes_vue_face");
		once([]() { setDraw({ S_ + 1, H_ + 5, C_ + 4 }); });
		wait(12);
		shot("cartes_vue_pioche");
		once([]() { auto& cam = players[0]->camera(); cam.x = me()->x / 16 - 1.0 * cos(me()->yaw); cam.y = me()->y / 16 - 1.0 * sin(me()->yaw); cam.ang = me()->yaw; });
		wait(6);
		shot("cartes_vue_dos");
		once([]() { auto& cam = players[0]->camera(); cam.x = me()->x / 16 + 1.0 * cos(me()->yaw + 1.2); cam.y = me()->y / 16 + 1.0 * sin(me()->yaw + 1.2); cam.ang = me()->yaw + 1.2 + PI; });
		wait(6);
		shot("cartes_vue_cote");
		once([]() { setDraw({}, 0); });
		outside(false);
		removeAll();
		}
		struct Look { const char* name; int spell, hand, first, frames, pace; };
		static const Look looks[] = { { "lancer", SPELL_CARD_THROW, 0, 2, 6, 5 }, { "eventail", SPELL_CARD_FAN, 0, 2, 6, 6 }, { "marque", SPELL_CARD_FAN, 11, 10, 6, 6 }, { "guidee", SPELL_CARD_FAN, 0, 2, 9, 4 }, { "abattre", SPELL_SHOWDOWN, 0, 14, 9, 4 },
			{ "feu", SPELL_FORCEBOLT, 2, 4, 4, 4 }, { "rebond", SPELL_FORCEBOLT, 6, 4, 5, 4 }, { "suite", SPELL_FORCEBOLT, 9, 4, 4, 4 }, { "explosion", SPELL_FORCEBOLT, 13, 3, 9, 3 }, { "royale", SPELL_FORCEBOLT, 17, 3, 9, 4 } };
		for ( const Look& look : looks )
		{
			if ( (&look - looks < 5) == (duoNumber() == 2) ) { continue; }
			setPreys();
			once([=]() { keepAlive(); std::vector<int> pool; for ( int i = 1; i <= 52; i += 3 ) { pool.push_back(i); } if ( look.hand ) { setDeck(pool, { { look.spell, allHands().at(look.hand) } }); } else { setDeck(pool); } if ( look.spell == SPELL_SHOWDOWN ) { setDraw({ S_ + 13, H_ + 6, C_ + 5 }); } });
			wait(3);
			if ( !strcmp(look.name, "guidee") )
			{
				once([]() { std::vector<int> pool; for ( int i = 1; i <= 52; i += 3 ) { pool.push_back(i); } setDeck(pool, { { SPELL_CARD_THROW, allHands().at(11) } }); castNowOf(SPELL_CARD_THROW); });
				wait(130);
			}
			once([=]() { castNowOf(look.spell); });
			step([=]() { return look.spell == SPELL_CARD_FAN ? elapsed() > 42 : flying(true).size() || flying(false).size() || elapsed() > 200; });
			wait(look.first);
			for ( int i = 1; i <= look.frames; ++i ) { shot(f("cartes_%s_%d", look.name, i)); wait(look.pace); }
			wait(30);
			removeAll();
			wait(6);
		}
	}
